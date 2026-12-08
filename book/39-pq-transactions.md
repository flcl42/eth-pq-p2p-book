# Chapter 39. Post-quantum transactions and the execution-layer network

> **In one paragraph.** Every transaction on Ethereum carries a 65-byte ECDSA signature, and every rule of the
> transaction pool was tuned for objects of a few hundred bytes. A post-quantum signature is ten to a hundred times
> larger. This chapter follows those bytes through the execution-layer network. We compare the candidate signature
> schemes, explain how accounts can switch schemes through frame transactions, and redo the pool arithmetic for each
> candidate: bytes per transaction, pool memory, gossip upload per node, block size. Then we study the proposed
> answer, EIP-8288: aggregate the signatures into one proof while the transactions travel. You will be able to say
> what that proof costs in upload, proving time and delay, what a node must still verify, and what remains open.

**You need:** Chapter 10 (The `eth` protocol), Chapter 11 (Transactions and blobs in the pool), Chapter 25 (The
quantum threat), Chapter 26 (Hash-based signatures), Chapter 27 (Aggregation without BLS).
**You will meet again:** Chapter 40 (Data availability after KZG), Chapter 41 (Migration), Chapter 42 (The decision
catalogue), Chapter 43 (Open problems).

## 39.1 The problem: a 65-byte field becomes an 8-kilobyte field

Alice wants to send 1 ETH to Bob. Today her wallet builds a transaction of about 265 bytes, signs it with her
secp256k1 key and hands it to a node. Of those bytes, 65 are the signature: `v` (1 byte), `r` (32 bytes) and `s`
(32 bytes). Alice does not send her public key. Every node recovers it from the signature and the signed hash, then
hashes it to get her address. The format is compact because elliptic-curve signatures allow this recovery.

The 265 bytes are an average, and we derive it once because the whole chapter uses it. In October 2026 a mainnet
block at the 60M gas limit carried on average 305 transactions in 79.0 KiB of snappy-compressed execution payload
(the block-access-list analysis behind EIP-7928). So:

```text
79.0 KiB × 1,024 / 305 transactions ≈ 265 bytes per transaction (compressed)
```

Chapter 25 explained why this signature has to go. A quantum computer running Shor's algorithm computes the private
key from the public key, and the public key is visible from Alice's first transaction onwards. The account then stays
exposed "at rest" for as long as it holds funds. The replacement signature that the execution-layer community chose
in 2026, **leanSPHINCS**, is 7,740 bytes long in its November 2026 parameters (leanVM specification). Since
5 December 2026 that size is also written into the frame-transaction EIP (Section 39.3.2). That is 119 times the
ECDSA signature.

Chapters 10 and 11 showed how the pool moves transactions, and nearly every rule there contains a size:

- Geth pushes a transaction in full to ⌈√peers⌉ peers only if it is at most 4,096 bytes (`txMaxBroadcastSize`);
  larger transactions are only announced, and each peer fetches them.
- A fetch request asks for at most 256 transactions or 128 KiB (`maxTxRetrievals`, `maxTxRetrievalSize`).
- Geth's legacy pool counts space in slots of 32 KiB (`txSlotSize`), holds 4,096 + 1,024 slots (`GlobalSlots`) and
  refuses any transaction over 128 KiB (`txMaxSize`).
- The calldata floor of EIP-7976 charges 64 gas per byte of transaction data in the worst case.

So three questions arrive together, and they are the plan of this chapter:

1. **Which signature?** What are the candidates, and how many bytes does each put on the wire? (Section 39.2)
2. **How do accounts switch?** An account is bound to its ECDSA key today. What lets it change scheme without a new
   transaction type for every scheme? (Section 39.3)
3. **What does the network carry?** With each candidate, what happens to pool memory, gossip upload, propagation
   delay and block size (Section 39.4)? And if the answer is "too much", what does the proposed repair, in-mempool
   aggregation, cost in turn (Sections 39.5 and 39.6)?

Two shorter sections follow: what happens to keys that are already exposed (Section 39.7), and how the leanSPHINCS
parameters are being chosen (Section 39.8).

> **Common mistake.** "Post-quantum transactions are a cryptography problem; the network only has to carry slightly
> larger packets." The size change is large enough to move transactions from one propagation path to another
> (push to announce-and-fetch), to change what limits a block (gas for calldata instead of execution), and in the
> proposed design to turn the mempool into a network of provers. Every one of these is a networking decision.

## 39.2 The candidates and their bytes

### 39.2.1 What a transaction must carry

A verifier needs three things: the message, the signature and the public key. ECDSA lets the public key be derived
from the signature, so only the signature travels. No post-quantum candidate allows that. The public key must
therefore either travel with each transaction, or be stored once in the account's state and read from there.

Both options cost something. A public key in every transaction adds bytes to every hop. A public key in state costs
storage and a one-time registration. For ML-DSA-44, a team at Fireblocks reported that registering the expanded key
(about 20 KB stored on chain) costs about 4M gas (transaction-signature call PQTS #14, 2026-09-02). Hash-based
schemes avoid the dilemma: their public key is 32 bytes, so it can travel in every transaction for almost nothing.

### 39.2.2 The candidates

Two families are left after Chapter 25. **Lattice signatures** rest on hard problems in module lattices: ML-DSA
(FIPS 204, formerly Dilithium) and Falcon (FN-DSA). **Hash-based signatures** rest only on the security of a hash
function (Chapter 26). For accounts, the hash-based candidates are **stateless**: the signer keeps no memory of which
one-time keys it has used. SLH-DSA (FIPS 205, the standard form of SPHINCS+) is the standard one; **leanSPHINCS** is
Ethereum's own Keccak-based parameterisation; and there are lighter "few-time" or "one-time" constructions built
from the same parts (FORS, WOTS) for wallets that rotate keys often.

Table 39.1 - Candidate account signatures. Sizes in bytes; gas as stated by the source.

| Scheme | Family | Public key (B) | Signature (B) | Verification cost | Source |
|---|---|---|---|---|---|
| ECDSA secp256k1 (today) | elliptic curve | recovered (0 on wire) | 65 | 3,000 gas (`SECP256K1_VERIFIER`; 2,800 in the November text) | EIP-8141 |
| Falcon-512 | lattice | 896 (897 with the header byte, as in Chapter 38) | 666 | 3,000 gas as precompile | EIP-8052 |
| ML-DSA-44 | lattice | 1,312 | 2,420 | 6,500 gas as precompile; 1.2M gas in pure EVM | EIP-8355; PQTS #14 |
| ML-DSA-65 | lattice | 1,952 | 3,309 | 9,000 gas as precompile | EIP-8355 |
| ML-DSA-87 | lattice | 2,592 | 4,627 | 13,500 gas as precompile | EIP-8355 |
| SLH-DSA-128s | stateless hash | 32 | 7,856 | 145,000-155,000 gas in EVM for the 2^24-signature variant SLH-DSA-SHA2-128-24 | FIPS 205, Table 2; EIPs PR #12644 |
| leanSPHINCS (EIP-8141 since 2026-12-05) | stateless hash, Keccak | 32 | 7,740 | 13,200 gas native (`LEANSPHINCS_VERIFIER`) | EIP-8141; earlier EIPs PR #12616 (12,600 gas) |
| leanSPHINCS, design of October 2026 (leanVM `990b935`, replaced on 2026-11-04) | stateless hash | 32 | 4,276 | - | leanVM history; ethresear.ch 26263 |
| FORS ephemeral keys | few-time hash | - | about 2,400 | about 35,000 gas | PQTS #9 |
| WOTS ephemeral keys | one-time hash | - | 460 | 93,000 gas | PQTS #7 |

Three remarks make the table readable.

First, the leanSPHINCS gas figure is derived, not measured. EIP-8141, in its text of 5 December 2026, states that a
verification "takes a constant 515 Keccak-f[1600] permutations" and charges each 136-byte permutation 25.5 gas,
the rate at which the `KECCAK256` opcode hashes (6 gas per 32-byte word):

```text
136 / 32 × 6 gas            = 25.5 gas per permutation
515 × 25.5 gas              = 13,132.5 gas  -> rounded up to 13,200
earlier: 492 × 25.5 gas     = 12,546 gas    -> rounded up to 12,600
```

The last line is the older figure of pull request #12616, opened on 4 November 2026 with the 492 permutations of
the leanVM specification of that day (commit `1753fde3`). Four days later the specification moved "closer to
FIPS205" (commit `5e3ade21`), and a verification took 515 permutations (Section 26.11.2). The merged text uses the
newer count. The two counts are two versions of one scheme, and the difference is 5 %.

Second, the two leanSPHINCS rows are two designs of a scheme that is still moving. The 4,276-byte row is the design
that leanVM had on 29 October 2026: one Merkle tree of one-time keys, each signing a few-time key made of small
WOTS keys, with 267 permutations to verify and "up to 1.3B signatures" per key. On 4 November it was replaced by the
present design, the 7,740-byte row: FORS under a hypertree of three layers, as in SLH-DSA, with at most 2^30
signatures per key. So the two rows have almost the same lifetime (about a billion signatures); they differ in the
few-time part and in the shape of the tree. Since 4 November no code in leanVM uses the 4,276-byte design. We keep
the row because Kiraly's simulations (Section 39.6) used its prices, and because it shows how much the bytes depend
on choices that are not final. Sections 26.10 and 26.11 explain the parts; Section 39.8 follows the debate.

Third, the one-time and few-time constructions are small, but only because the wallet changes its key often:
"Q=1", one key per transaction, was accepted in PQTS #9 (2026-05-27) as a valid default for hardware and browser
wallets. The key change must then be part of every transaction, which only an account with programmable validation
can do. That is the first hint that the migration path is account abstraction (Section 39.3).

### 39.2.3 Why stateless, and why hash-based

Chapter 26 chose stateful XMSS for validators because the slot number serves as the counter: a validator signs once
per slot, and signing twice is already slashable. A user has no such clock. A custodian such as Circle signs 30,000
to 70,000 transactions a day from hot wallets and rejected stateful schemes outright (PQTS #13); a person with a
phone and a laptop cannot keep one counter in sync across devices. So the transaction-signature calls decided on
2026-05-13 (PQTS #8) that the consensus layer uses stateful XMSS and the execution layer a stateless SPHINCS+-based
scheme.

The step from "stateless" to "hash-based rather than lattice" took longer, and it is recorded as a sequence of
call decisions:

- **PQTS #1 (2026-02-04).** "Account abstraction is the foundational layer for all PQ transaction work"; "support
  multiple PQ signature schemes simultaneously". ML-DSA and Falcon precompiles (EIP-8051, EIP-8052) were presented.
- **PQTS #3 to #6 (March-April 2026).** A number-theoretic-transform precompile (EIP-7885) brought Falcon
  verification in EVM from 1.5M to 400k gas, but "calldata cost remains dominant". A hardware wallet with 64 KB of
  RAM at 70 MHz fits Falcon-512 barely, needs more than 5 s for ML-DSA and 6 minutes for SLH-DSA (PQTS #5). PQTS #6
  concluded that the generic "NTT/LEGO abstraction approach doesn't work for PQ signatures".
- **PQTS #13 (2026-08-19).** "Community sentiment across 13 PQTS calls has moved away from lattice-based schemes and
  precompiles toward hash-based (stateless) transaction signatures; no formal protocol decision yet."
- **PQTS #14 (2026-09-02).** "Lean SPHINCS chosen as PQ replacement for ECDSA; no cryptographic precompiles will be
  shipped". The same call heard that ML-DSA-44 verification in pure EVM had dropped from about 8M to 1.2M gas.
- **ACDE #247 (2026-10-08).** The All Core Devs call declined EIP-8355 (ML-DSA precompiles) for the Hegotá fork:
  "no consensus on lattice schemes; zkEVM cost concerns; hash-based approach preferred".
- **PQTS #18 (2026-11-11).** "Ethereum L1 PQTS remains committed to hash-based signatures; Falcon tracked for
  ecosystem awareness only".

The calls are breakout calls. They prepare decisions; the formal decisions about forks are made in All Core Devs
calls. In November 2026 the only formal fork decision in this list is the declined ML-DSA precompile.

> **Design decision: stateless hash-based signatures (leanSPHINCS) for accounts**
>
> - **The question.** Which post-quantum signature family should Ethereum accounts use by default? Discussed in the
>   PQTS breakout series from February to November 2026.
> - **The options.** (a) Lattice signatures behind precompiles: Falcon-512 (EIP-7619, EIP-8052) or ML-DSA (EIP-8051,
>   EIP-8355). (b) NIST's stateless hash-based SLH-DSA. (c) An Ethereum-specific stateless hash-based scheme,
>   leanSPHINCS. (d) Stateful XMSS as for validators. (e) One-time or few-time keys (WOTS, FORS) rotated per
>   transaction.
> - **The choice and the reason.** (c), with (e) still allowed as a wallet choice. The arguments recorded in PQTS #14
>   and ACDE #247: one hash-based family across consensus, transactions and data availability; assumptions that
>   rest only on a hash; cheap aggregation inside leanVM for Keccak-based schemes; and no precompile that a future
>   zkEVM would have to prove. (d) fails for hot wallets and multi-device users (PQTS #8, #13).
> - **If we had chosen differently.** With (a) and Falcon, each transaction would carry 666 bytes of signature
>   instead of 7,740, about 11.6 times less, and Table 39.3 shows that today's pool rules would hardly notice. The
>   ML-DSA camp also had a real argument: cloud key management services and hardware security modules already sign
>   with ML-DSA (EIP-8355 motivation), and a hash-only path "risks non-compliance with HSMs and Web2 infrastructure"
>   (PQTS #10). The price would be a second cryptographic family next to the hash-based consensus layer, younger
>   assumptions, and a lattice verifier inside every zkEVM. With (b), signers would use a standard but slow scheme
>   (6 minutes on the hardware wallet of PQTS #5) with no gain in size.
> - **Status.** Rough consensus in the breakout calls (PQTS #14, #18). The strawmap of November 2026 placed it in
>   fork I* ("leanSPHINCS PQ transactions"). Since 5 December 2026 the leanSPHINCS verifier is part of the EIP-8141
>   Draft text (**Specified**, Section 39.3.2), and EIP-8141 is Scheduled for Inclusion in Hegotá, whose final scope
>   is due on 17 December 2026. The parameters are not final (Section 39.8).

## 39.3 How accounts switch: account abstraction and frame transactions

### 39.3.1 The problem: a transaction type that names one scheme

Today the signature scheme is part of the transaction format. A type-2 transaction has fields `y_parity`, `r` and
`s`, and the protocol knows only one way to check them. To add Falcon, a fork would add a transaction type; to add
ML-DSA, another fork and another type; to move from one leanSPHINCS parameter set to the next, a third. Each
transaction type then needs its own pool rules, its own announcement handling and its own client code. EIP-7932
(secondary signature algorithms), EIP-8197 (cryptographically agile transactions) and EIP-8202 (scheme-agile
transactions) are drafts in this style: one transaction format with a field that names the scheme.

The second half of the problem is the account. An ordinary account (an externally owned account, EOA) is its ECDSA
key: the address is a hash of the key, and whoever can sign with the key controls the account. Even if a new scheme
exists, the old key keeps working, and a quantum attacker can use it.

**Account abstraction** is the general answer: the account itself defines, in EVM code, what counts as a valid
authorisation. The protocol then only needs a way to run that code before it accepts a transaction.

### 39.3.2 Frame transactions (EIP-8141)

**EIP-8141, "Frame Transaction"** (created 2026-01-29) is the account-abstraction design that Ethereum scheduled. A
**frame transaction** (`FRAME_TX_TYPE = 0x06`) is a list of calls, called frames, that run in order. In the Draft
text of 5 December 2026 its payload is the RLP serialisation of:

```text
[chain_id, nonce, sender, frames, fees, blob_versioned_hashes]

frames = [[mode, flags, target, limits, value, data], ...]   (≤ 64 frames)
limits = [execution, state]
fees   = [max_fee, max_priority_fee_per_gas]
```

A frame has a **mode**: `DEFAULT` (0), `VERIFY` (1), `SENDER` (2) or `PROOF` (3). The `VERIFY` frames decide
whether the account (and a possible separate payer) approves the transaction; the `SENDER` frames then act on behalf
of the account. The account's validation logic is its own code, so an account can change scheme by changing its code.
In the words of the EIP, "accounts are unlinked from their ECDSA keys, allowing native key rotation".

The `PROOF` frames are the part that matters for this chapter. They were added on 5 December 2026 (EIPs pull request
#12714), and they replaced a separate list of signatures that the November text had (see the History box below). A
**proof frame** asserts a **claim** `(verifier, key, msg)`: the verifier, which is the frame's `target`, attests that
`key` authorises `msg`. For a signature, `key` names the signer and `msg` is the signed digest. The frame's `data`
holds the claim and the proof:

```text
data = key (32 bytes) || msg (32 bytes) || proof
```

A zero `msg` stands for the transaction's own signature hash, `compute_sig_hash(tx)`, because a transaction cannot
contain its own hash. Three rules make proof frames work:

- **Proof frames come first.** They precede all other frames, so "every claim is verified before any other frame
  executes". If one claim does not hold, the whole transaction is invalid.
- **Code tests claims, it does not read proofs.** The new opcode **`HASCLAIM`** (`0xb4`, 3 gas) takes a verifier, a
  key and a message and returns 1 if some proof frame proved that claim. "No frame can read the `data` of a proof
  frame: only its verifier receives the proof."
- **The verifier is an address.** It is either one of three **protocol verifiers**, reserved "claim-only" addresses
  that every client evaluates natively, or a contract. A contract verifier runs in a **pure context**: it sees only
  `key || msg || proof` and its gas limit, and may call only precompiles.

Table 39.2 - Protocol verifiers in EIP-8141 (Draft text of 5 December 2026; the addresses are "provisional devnet
assignments").

| Verifier | Address | `key` | `proof` | Gas |
|---|---|---|---|---|
| `SECP256K1_VERIFIER` | `0x81a1` | signer address, padded to 32 B | 65 B (`v ‖ r ‖ s`) | 3,000 |
| `P256_VERIFIER` | `0x81a2` | address of the P-256 key, padded | 128 B (`r ‖ s ‖ qx ‖ qy`) | 6,900 |
| `LEANSPHINCS_VERIFIER` | `0x81a3` | 32-byte public key | 7,740 B (input exactly 7,804 B) | 13,200 |

An account without code still works: the protocol's **default code** approves a `VERIFY` frame if the transaction
proves the claim `(SECP256K1_VERIFIER, the account's address, compute_sig_hash(tx))`. A leanSPHINCS account has code
that stores its public key and tests `HASCLAIM(LEANSPHINCS_VERIFIER, stored_public_key, TXPARAM(0x08))`, where
`TXPARAM(0x08)` returns the signature hash (an example in the EIP). The key of a leanSPHINCS claim is the full public
key, not an address, because "an address would reduce the binding between claim and key to 160 bits". Beyond its
verification, a proof frame costs 475 gas per frame plus a warm access to the protocol verifier: 575 gas in total.

Two details were written for a future in which signatures leave the transaction:

- No EVM code can read a proof. So a block can later drop the proof and carry an aggregate proof instead, without
  changing what any contract sees. The EIP's own words: "A proof can therefore move out of the transaction without
  changing what was signed or how the transaction executes, as long as its claim is still proved and its length and
  any committed digest are retained." This goes back to a decision of PQTS #4 (2026-03-18): "Verify frame data
  aliased from introspection to enable future aggregation". A contract verifier's proof is different: validators
  run the contract on it, so it "cannot leave".
- The signature hash leaves out each proof and commits to its length (and, if the frame sets `PROOF_COMMIT_FLAG`,
  to its Keccak-256 digest), and the gas for those bytes is computed from the length alone. The cost of a
  transaction is therefore fixed before anyone sees the signature. The EIP also defines an identifying transaction
  hash that adds the Keccak-256 digest of each proof, so that replacing a proof changes the ID while stripping it and
  keeping its digest does not.

> **History.** In November 2026, and until 4 December, EIP-8141 carried signatures in a separate list,
> `signatures = [[scheme, signer, msg, signature], ...]`, between `frames` and `fees`. Each entry named a scheme by
> number: `0x0` `ARBITRARY` (any bytes, 100 gas), `0x1` `SECP256K1` (2,800 gas) and `0x2` `P256` (6,700 gas). Pull
> request #12616 (opened 2026-11-04) proposed `0x3` `LEANSPHINCS` at 12,600 gas. The protocol checked the numbered
> schemes natively. For `ARBITRARY` it checked nothing: the account's `VERIFY` frame read the bytes with the
> `SIGDATACOPY` instruction, and so they "cannot be aggregated in the future". The EIP's rationale now compares the
> two designs line by line: the scheme byte became a verifier address, the signer a 32-byte key, `ARBITRARY` a
> contract verifier in the pure context, and reading an entry by its index became `HASCLAIM`. The secp256k1 and
> P-256 verifiers now charge "200 gas more than the signature list did". Pull requests #12616 and #12668 were still
> open on 7 December 2026, but they target the removed list.

Here is Alice's transfer as a frame transaction with a leanSPHINCS signature, field by field. The body sizes are
approximate; the signature, key, message and verifier address are exact.

```mermaid
flowchart TD
    T(["<b>frame transaction</b><br/>type 0x06<br/>EIP-8141, 5 Dec 2026"])
    subgraph head["plain fields"]
        direction LR
        h1["chain_id, nonce,<br/>sender (20 B), fees<br/>~60 B"]
    end
    subgraph frames["frames, in order"]
        direction LR
        f0["<b>PROOF frame</b><br/>target: 0x81a3<br/>data: see below<br/>~7,840 B"]:::shown
        f1["<b>VERIFY frame</b><br/>target: Alice's account<br/>HASCLAIM test<br/>~30 B"]
        f2["<b>SENDER frame</b><br/>target: Bob<br/>value 1 ETH<br/>~60 B"]
        f0 ~~~ f1 ~~~ f2
    end
    subgraph pdata["data of the PROOF frame"]
        direction LR
        p1["<b>key</b><br/>leanSPHINCS<br/>public key<br/>32 B"]
        p2["<b>msg</b><br/>zero: sign<br/>the tx hash<br/>32 B"]
        p3["<b>proof</b><br/>signature<br/>7,740 B"]
        p1 ~~~ p2 ~~~ p3
    end
    T ~~~ head ~~~ frames ~~~ pdata
    classDef shown stroke-width:4px
```

The picture shows the transaction in three parts: the plain fields, the three frames, and the data of the proof
frame (thick border). A size with "~" is approximate. Together the parts make about 7,990 bytes. LambdaClass measured
7,947 bytes for the same kind of transfer in its prototype of the proof-frame design (ethresear.ch 26304, Section
39.4.3).

Throughout the chapter we write the non-signature part of a transaction as about 200 bytes (265 bytes on average
today, minus the 65-byte ECDSA signature). A leanSPHINCS transfer is then 200 + 32 + 7,740 = 7,972 bytes. This
working estimate leaves out the proof frame's 32-byte `msg` and 20-byte target; the measured 7,947 bytes show that
the error is under 1 %.

### 39.3.3 Validation in the public mempool

A node that relays a frame transaction must first decide that it is valid, which now means running the `VERIFY`
frames in the EVM. This is a networking question as much as an execution one. A peer that sends transactions whose
validation is expensive and then fails can make every relaying node work for nothing. EIP-8141 therefore bounds the
**validation prefix**, the frames up to the account's approval, in the public mempool: at most `MAX_VERIFY_GAS =
100_000` gas and `MAX_VERIFY_STATE_GAS = 500_000`, with rules inspired by ERC-7562 but without staking.

Proof frames always belong to the validation prefix, and "their verification counts against `MAX_VERIFY_GAS` like
the execution of any other frame in it". A leanSPHINCS proof frame (13,200 gas) fits easily. A node may also check
a prefix made only of protocol-defined frames (protocol verifiers, the default code and two canonical contracts) by
"direct evaluation", without running the EVM, under the same limits.

Post-quantum signatures checked in EVM code break this bound in two ways, and two pull requests, open in November
2026, address them:

- **PR #12617** excludes calldata cost from `MAX_VERIFY_GAS`. Otherwise a post-quantum signature exceeds 100,000 gas
  "just from their size".
- **PR #12644** raises `MAX_VERIFY_GAS` to 300,000, because hash-based verifiers written in EVM code need
  101,000-223,000 gas (SPHINCS- variants 101,000-112,000; SLH-DSA-SHA2-128-24 145,000-155,000; plain SPHINCS+ with
  2^20 signatures 209,000-223,000).

Until 5 December 2026 the choice of verifier appeared as two competing pull requests. PR #12616 made leanSPHINCS a
protocol scheme, verified natively and aggregatable. PR #12668 showed that SPHINCS accounts already worked through
`ARBITRARY` and `SIGDATACOPY`, at the price of an EVM verifier of 100,000 gas or more and bytes that could never be
aggregated. The merged proof frames contain both roads in one design: the `LEANSPHINCS_VERIFIER` for 13,200 gas, or
any contract verifier in the pure context, whose proof the EIP says "cannot leave while validators execute the
contract". Other designs for the same job had been built and measured before the merge.

> **Design decision: how post-quantum signatures enter EIP-8141**
>
> - **The question.** How does a frame transaction declare a post-quantum signature, and where do the 7,740 bytes
>   travel? Open from the leanSPHINCS pull request of 4 November 2026 until the merge of PR #12714 on
>   5 December 2026.
> - **The options.** (A1) EIP-8504 (PR #12672): a non-executable frame with EIP-8288's 96-byte dependency triples;
>   the signature travels beside the transaction (a segregated witness). (A2) Inline proof frames: claim and proof
>   inside the transaction, the verifier named by its address. (A3) The November signature list, extended for
>   leanSPHINCS, with a separate witness (a note by Toni Wahrstätter). (A4) Declarative claims in the transaction body
>   plus a versioned `claim_witnesses` field and `HASCLAIM` (Kevaundray Wedderburn's pull request). LambdaClass
>   implemented all four in one execution client and measured them (ethresear.ch 26304, 2026-11-27).
> - **The choice and the reason.** (A2), merged into the Draft on 5 December 2026. The EIP's rationale: proof frames
>   "provide the same inputs without a second list and also cover bespoke signature schemes and proof systems such
>   as STARKs", and a new scheme "does not change the transaction format". Before the merge, the pull request
>   replaced its own `PROOFPARAM` with `HASCLAIM` and made the protocol verifiers claim-only (commit messages of
>   `7188434`), two features that LambdaClass's table lists for A4. The EIP does not cite the measurement, but in it
>   A2 had the smallest code change in the execution client (+991 / −588 production lines for the first milestone)
>   and needed no consensus-layer or Engine API change.
> - **If we had chosen differently.** Without aggregation the four designs carry about the same bytes: 7,921 to
>   8,073 bytes per transaction between peers, so segregating the witness saves no bandwidth. A 200M-gas block held
>   383 (A1, A3), 385 (A2) or 270 transfers (A4, stopped by its 2 MiB witness limit at 9 % of the block's gas). With
>   one builder proof per block, A1, A3 and A4 reached 3,541, 3,591 and 2,989 transfers, but building the block took
>   7.6-9.3 s. A2 stayed at 385, because its stripped proofs still pay their calldata floor (Section 39.4.3). The
>   segregated designs kept the transaction hash across aggregation; A2's prototype changed it. A4's versioned
>   container would let the witness format change without another payload change, a property the authors call
>   "worth preserving". All numbers come from prototypes on one client and one machine, each with its own provisional
>   gas schedule; the authors say an independent reproduction is outstanding.
> - **Status.** Specified: EIP-8141 Draft since 5 December 2026, verifier addresses provisional. EIP-8141 is
>   Scheduled for Inclusion in Hegotá, whose final scope is due on 17 December 2026; none of the alternatives is
>   scheduled. Still open: the merged text binds each proof's digest into the transaction hash, but it "does not
>   define a stripped transaction encoding" or a lower price for a stripped proof. EIP-8288 is being adapted to proof
>   frames (PR #12787, open), and no source yet says what happens to EIP-8504.

### 39.3.4 The migration path for existing accounts

Frame transactions serve new accounts and accounts that move to code-based validation. Existing EOAs need a way to
turn off their ECDSA key. The pieces, with their status in November 2026 and the changes of early December:

- **EIP-7702** (Final, on mainnet since Pectra) lets an EOA delegate to contract code, but the ECDSA key keeps full
  control: PQTS #10 called it the "7702 revert-to-ECDSA attack vector".
- **EIP-8151** (Account Code Restricted ecRecover) makes `ecRecover` return nothing for accounts that have code
  other than a delegation indicator, and **EIP-8298** (`SETCODEFROM`) lets an account install code by reference.
  ACDE #247 (2026-10-08) made both Considered for Inclusion in Hegotá as the "PQ EOA migration path". At ACDE #250
  (2026-12-03) `SETCODEFROM` stayed in the scope of the bogota-devnet-3 test network, with the remark "this is not a
  decision at all about its fate for the fork". EIP-8151 was contested on the same call: one of the `SETCODEFROM`
  authors warned that "thousands and thousands of ETH" would be locked in contracts. No decision was taken.
- **Set-key** (EIPs pull request #12803, opened 2026-12-03 by Toni Wahrstätter) is a smaller alternative inside
  EIP-8141. One frame transaction, signed by the old and the new key, makes the default code store a key ID and write
  a 23-byte "default-code indicator" into the account's code. The indicator locks the old key out of ordinary
  transactions (EIP-3607) and of EIP-7702 delegations. A `SETCODEFROM` co-author argued on 6 December that set-key
  is "the simplest thing on the table, and the fastest to implement and ship inside frames" (ethresear.ch 26356).
- **EIP-7851** (Code-Controlled EOA Delegation) was declined for Hegotá, but it came up again at ACDE
  #250: a `SETCODEFROM` co-author called it "maybe ... slightly simpler", without arguing for either. Its text was
  updated on 4 December. Wahrstätter closed his own extension of it
  (PR #12797) on 5 December "in favour of set-key". The permanent opt-out from delegation, pull request #12600, was
  merged on 27 November as **EIP-8476** (Draft). **EIP-8164** proposes a native key delegation that embeds an
  ML-DSA-44 key.
- **EIP-8130** (Keystore Accounts, Coinbase) is a competing account-abstraction design. ACDE #244 recorded a
  collaboration between the EIP-8141 and EIP-8130 authors.

None of these roads retires the old key inside contracts that call `ecrecover` themselves. A probe of 6-7 December
2026 found that 359 of 406 permit-capable tokens accept an ECDSA permit from an account that has code (ethresear.ch
26358). Chapter 41 treats the migration of accounts in full.

For the network, all of these converge on one fact: post-quantum transactions arrive as frame transactions, type
`0x06`, with proof frames that the pool must parse and, for protocol verifiers, verify natively.

> **Design decision: scheme agility through account abstraction, not one enshrined scheme**
>
> - **The question.** How should the transaction format support post-quantum signatures? Settled in principle in
>   PQTS #1 (2026-02-04) and in practice when EIP-8141 was scheduled (ACDE #244, 2026-08-27).
> - **The options.** (a) One enshrined post-quantum scheme in a new transaction type, as ECDSA is enshrined today.
>   (b) A scheme-agile transaction type with a scheme field (EIP-7932, EIP-8197, EIP-8202). (c) Native key delegation
>   for EOAs (EIP-8164). (d) Smart-contract wallets through ERC-4337. (e) Native account abstraction: frame
>   transactions (EIP-8141), or Keystore Accounts (EIP-8130).
> - **The choice and the reason.** (e), EIP-8141: until 4 December 2026 with a short numbered registry of
>   protocol-validated schemes, since 5 December with protocol verifiers at reserved addresses (Section 39.3.2).
>   Accounts change their validation logic without a fork; key rotation is native; and proofs stay hidden from the
>   EVM so that they can be aggregated later (EIP-8141 rationale; PQTS #4). ERC-4337 demonstrations of ML-DSA cost
>   about $2 per transaction but are front-runnable, which is why the calls asked for native account abstraction
>   (PQTS #1). When a wallet team asked at ACDE #250 (2026-12-03) for "a new transaction type that uses SPHINCS",
>   a Geth developer answered that frames are "strictly better", because such a type would have to be redone if a
>   problem with SPHINCS turned up later.
> - **If we had chosen differently.** With (a), each change of scheme or parameter set (and the leanSPHINCS lifetime
>   is still open) would need a fork and a new transaction type, each with its own pool and propagation rules. With
>   (b), the format would be agile but the account would still be bound to one key. With (d), every post-quantum user
>   would pay for an EVM verifier of 100,000 to 1.2M gas and depend on bundlers outside the public pool. The cost of
>   (e) is complexity: the pool must run EVM code to validate, so it needs the validation budget of Section 39.3.3,
>   and EOAs need extra EIPs to kill their ECDSA keys.
> - **Status.** EIP-8141 is **Scheduled** for Hegotá (Scheduled for Inclusion at ACDE #244; "spec changes remain
>   possible"). It had been dropped as headliner in April (PQTS #6) and came back. At ACDE #250 (2026-12-03) frame
>   transactions formed the core of the minimal post-quantum scope under discussion; the final Hegotá scope is due on
>   17 December 2026. The leanSPHINCS verifier is in the Draft text since 5 December 2026 (**Specified**).

## 39.4 The pool arithmetic, scheme by scheme

### 39.4.1 The baseline

We need four reference values. All are dated, because all of them move.

- **Transaction rate.** Mainnet averaged 21.3 transactions per second over the 30 days to 10 November 2026 and
  23.3 over the last seven of those days (Xatu data quoted in ethresear.ch 26263). We use 23.3 tx/s.
- **Transaction size.** About 265 bytes on average, of which 65 are the ECDSA signature (Section 39.1). We take the
  rest of a transaction as 200 bytes for every scheme. This is a working assumption: a frame transaction has a
  slightly different body, and calldata-heavy transactions are much larger.
- **Pool capacity.** Geth's legacy pool: 4,096 + 1,024 = 5,120 slots for executable transactions, one slot per
  started 32 KiB.
- **Propagation rule.** Geth: push transactions of at most 4,096 bytes to ⌈√peers⌉ peers (8 of the default 50) and
  announce them to the rest; announce larger transactions to all peers, and let each peer fetch one copy.

On the average node, every transaction is downloaded once and uploaded about once: a node that receives a
transaction passes it on to roughly one peer that does not yet have it. Pushing to ⌈√peers⌉ peers adds duplicates on
top of that. Chapter 11 explains why Geth accepts these duplicates for small transactions: a push saves the round trip
of an announcement and a request.

### 39.4.2 Bytes per transaction, pool memory and upload

Table 39.3 applies these rules to each candidate. Read it row by row: one row is one future in which every
transaction uses that scheme.

Table 39.3 - Pool arithmetic per signature scheme (our arithmetic; body 200 B; 23.3 tx/s; Geth's rules).

| Scheme | Tx size (B) | Today's rule | Tx per 128 KiB fetch | Pool of 5,120 tx (MB) | Upload, one copy (Mbit/s) | Upload, 8 pushes (Mbit/s) |
|---|---|---|---|---|---|---|
| ECDSA (today) | 265 | push | 256 (count cap) | 1.4 | 0.05 | 0.40 |
| Falcon-512, key in state | 866 | push | 151 | 4.4 | 0.16 | 1.29 |
| Falcon-512, key in tx | 1,762 | push | 74 | 9.0 | 0.33 | 2.63 |
| ML-DSA-44, key in state | 2,620 | push | 50 | 13.4 | 0.49 | 3.91 |
| ML-DSA-44, key in tx | 3,932 | push | 33 | 20.1 | 0.73 | 5.86 |
| ML-DSA-65, key in state | 3,509 | push | 37 | 18.0 | 0.65 | 5.23 |
| leanSPHINCS, design of October 2026 | 4,508 | announce | 29 | 23.1 | 0.84 | - |
| leanSPHINCS, 7,740-byte signature | 7,972 | announce | 16 | 40.8 | 1.49 | - |
| SLH-DSA-128s | 8,088 | announce | 16 | 41.4 | 1.51 | - |

The formulas behind each column, shown for the row of the 7,740-byte leanSPHINCS signature:

```text
tx size        = 200 + 32 (public key) + 7,740 (signature)   = 7,972 B
today's rule   = 7,972 > 4,096                                -> announce only
per fetch      = ⌊131,072 / 7,972⌋                            = 16 tx
pool memory    = 5,120 × 7,972 B                              = 40.8 MB
one copy       = 23.3 tx/s × 7,972 B × 8 bit                  = 1.49 Mbit/s
```

Five observations follow from the table.

**1. Pool memory grows, but the worst case does not.** A pool full of leanSPHINCS transactions holds about 41 MB
instead of 1.4 MB, 30 times more. But Geth counts space in 32 KiB slots, and every row of the table fits in one slot.
The pool's worst case, 5,120 transactions of 32 KiB each (160 MiB), was already planned for. The admission rules that
exist for network reasons (price bump, per-account limits, nonce-gap handling, Chapter 11) work on counts, so they
are unchanged. What changes is the average memory of a node, and the share of the worst case that honest traffic
uses.

**2. Upload stays small at today's rate.** One copy of each leanSPHINCS transaction costs about 1.5 Mbit/s, which is
7.5 % of the 20 Mbit/s upload of the home node in Lisbon. A simulation by Csaba Kiraly (ethresear.ch 26263,
2026-11-18) checks this: at 15 tx/s with announce-and-fetch, nodes other than the builder uploaded 0.39-0.40 Mbit/s
with 2,560-byte signatures and 0.99-1.01 Mbit/s with 7,740-byte signatures. Our formula gives 15 × 7,972 × 8 =
0.96 Mbit/s for the larger size; the small difference is the body size and announcement traffic. Kiraly's summary:
"Post-quantum signatures alone don't force this on the network ... today's mempool can carry today's load with them."

**3. The push threshold sorts the schemes by accident.** Every lattice row is below 4,096 bytes, so today's rule would
push those transactions to 8 peers and multiply their upload by about 8: up to 5.9 Mbit/s for ML-DSA-44 with the key
in the transaction. Every hash-based row is above 4,096 bytes and would be announced and fetched. The threshold was
set in 2023 for blob transactions (Chapter 10); nobody chose it for post-quantum signatures. Kiraly expects clients
"to retune the limit for post-quantum signatures and fetch transactions at either size, at a cost of one copy per
node".

**4. Announce-and-fetch costs time.** A fetched transaction waits for the announcement, then 500 ms
(`txArriveTimeout`, the time a node waits for a direct push before it requests), then a round trip. In Kiraly's
runs with Geth's rules, 2,560-byte signatures were pushed and waited 6.5-7.7 s for inclusion; 7,740-byte signatures
were announced and waited 8.5-9.4 s on 100 nodes and 11.1-11.7 s on 10,000 nodes, against an ideal of 6 s (half a
12 s slot). The model has 6 peers per node, which puts more hops between a transaction and the builder than 50 peers
would, so the absolute values are high; the difference between push and fetch is the point.

**5. Fetch batches shrink.** A 128 KiB request holds 16 leanSPHINCS transactions instead of 256 small ones. After a
burst of announcements, a node needs about 16 times more requests to catch up, and each request is a round trip to
one peer (Chapter 10).

> **Example.** Alice's leanSPHINCS transfer (7,972 bytes) leaves her wallet at t = 0 s in slot N and reaches node A.
> A validates it: it parses the frames, runs the `VERIFY` frame within the validation budget, and checks the
> signature natively (at most a few hundred Keccak permutations, well under a millisecond). Because 7,972 > 4,096, A
> announces the hash, type and size to all its peers. Peer C receives the announcement, waits up to 500 ms in case
> someone pushes the transaction, then requests it from A: one more round trip of 100-200 ms on the reference
> network (50-100 ms each way), plus 7,972 × 8 / 20,000,000 ≈ 3.2 ms of transmission on A's 20 Mbit/s uplink. Each
> hop costs about 0.7 s instead of about 0.1 s for a pushed transaction. Five hops to the builder cost about 3.5 s.

### 39.4.3 The block

The network is the smaller problem. The block is the larger one, because EIP-8141 prices signature bytes with the
calldata floor of EIP-7976: 16 gas per token, 4 tokens per byte, so 64 gas per byte. A proof is priced "as if all
non-zero", by its length alone. Take Alice's leanSPHINCS transfer of Section 39.3.2, with its three frames (proof,
`VERIFY`, `SENDER`) and one value transfer. With the constants of the EIP-8141 text of 5 December 2026, the floor
formula `calldata_floor_gas` binds (our arithmetic):

```text
FRAME_TX_INTRINSIC_COST                                 12,000
3 frames × FRAME_TX_PER_FRAME_COST                       1,425
TX_VALUE_COST                                            6,000
floor: (32 + 32 + 7,740) bytes × 4 tokens × 16 gas     499,456
-------------------------------------------------------------
calldata_floor_gas                                     518,881 gas
```

The 13,200 gas of verification is execution gas. It counts in the standard formula, which stays far below the floor
(about 160,000 gas before the account's own `VERIFY` code, our estimate), so it adds nothing here. The November
text of this chapter used the signature-list design of pull request #12616 and arrived at about 529,000 gas, close
to Kiraly's "about 0.53M gas". So, for leanSPHINCS transfers:

```text
60M gas block  / 518,881 gas = 115 transfers   (115 × 7,972 B ≈ 0.92 MB)
200M gas block / 518,881 gas = 385 transfers   (385 × 7,972 B ≈ 3.07 MB)
```

A measurement now exists for the second line. LambdaClass built the proof-frame design into the ethrex client and
filled 200M-gas blocks with single-signature transfers (ethresear.ch 26304, 2026-11-27). The fullest block held
385 transfers at 519,009 gas each, 2.920 MiB (about 3.06 MB) in total. The other three designs of Section 39.3.3
held 383 (A1, A3) and 270 (A4). Our estimate and their measurement agree to within one transfer. The measurement
comes from one client on one machine, with the provisional gas schedule of each design. Their baseline, the same
transfer authorised by a secp256k1 signature on the `bogota-devnet-2` code (the signature-list design, before proof
frames), cost 26,038 gas, so 7,677 transfers fitted in the block. A
leanSPHINCS transfer costs about 20 times as much gas (519,009 / 26,038 ≈ 19.9).

The median mainnet block that was at least 95 % full carried about 390 transactions over one day of blocks in
November 2026 (ethresear.ch 26263). At today's 60M gas limit, post-quantum signatures would cut the number of simple
transfers per block to less than a third. At the 200M limit that Glamsterdam aims for (Sepolia runs it since
2026-10-06), the block would hold about as many transfers as a full block today, and all the extra gas would be spent
on carrying signatures. In Kiraly's words: "On chain, a signature costs more to carry than to check": 13,200 gas to
verify (12,600 in the design he used) against about 499,000 gas of data.

The block also grows in bytes. A block of 115 leanSPHINCS transfers is about 0.92 MB of transaction data, against an
average execution payload of 79.0 KiB compressed today, and signatures do not compress. At 200M gas it would be about
3.1 MB. Both fit under the 10 MiB gossip limit, but every byte must reach every node within the slot's deadlines
(Chapters 16 and 33).

So the pool can carry post-quantum signatures at today's load, and the block can carry them only by spending most of
its gas on them. There is a third class of object that neither can carry: zero-knowledge proofs for privacy
protocols. A hash-based STARK takes "over 128 kB, or as much as 512 kB if fast generation is a goal" (EIP-8288).
Geth's legacy pool refuses transactions over 128 KiB. At 64 gas per byte, the data of a 256 KiB proof alone costs
262,144 × 64 = 16,777,216 gas, which is the whole per-transaction gas cap of EIP-7825, with nothing left for the
intrinsic cost or the verification. These facts together are the motivation for the next section.

## 39.5 Signatures out of the block: in-mempool aggregation (EIP-8288)

### 39.5.1 Three naive answers

Chapter 27 showed that hash-based signatures cannot be added together like BLS signatures. The only way to compress
many of them is a proof: "I have seen valid signatures for these (public key, message) pairs". A STARK of that
statement costs a few hundred kilobytes, whatever the number of signatures. The question is where in the life of a
transaction the proof is made. Three simple answers come first.

**Keep signatures in the block.** This is Section 39.4: it works on the network and costs most of the block's gas.

**Strip signatures after validation.** Nodes check signatures in the pool, and blocks carry transactions without
them, made trustworthy by a proof of block validity (the "detached signatures" idea of ethresear.ch 21763 and the
signature stripping that EIP-8197 enables). Blocks become small. But every signature still crosses every hop of the
pool, and a privacy proof of 256 KiB still cannot travel as a transaction.

**Let the builder aggregate.** Signatures and privacy proofs travel raw to the builder, which folds them into one
block proof. This is the smallest change. Kiraly simulated it: a single builder with ordinary peer connections, a
25 Mbit/s uplink and leanVM proving prices held 15 signature transactions per second, but only 3-9 privacy
transactions per second on top of them. The builder had to receive every 256 KiB witness through its six peers and
prove each one; its prover was 84-95 % busy and the other nodes' uplinks 87-96 % busy. A prover a thousand times
faster gained one load step at most. And a design in which only builders can turn witnesses into proofs gives those
builders one more reason to be few.

### 39.5.2 The idea: every mempool node folds what it holds

Vitalik Buterin proposed the alternative in "Recursive-STARK-based bandwidth-efficient mempool" (ethresear.ch
23838, 2026-01-12). Users send objects with direct proofs of validity. Then:

> Every tick (eg. 500ms), they generate a recursive STARK proving validity of all still-valid objects they know
> about. They forward this proof to their peers, along with sending each peer any objects (without proofs) they have
> not yet sent to that peer.

A **recursive STARK** is a proof that can verify other proofs of the same kind inside itself. So node B can take node
A's proof that transactions {1, 2} are valid, add transaction 3 with its signature, and produce one new proof for
{1, 2, 3}. A proof grows in what it covers, not in bytes. The post computes the cost: "with 8 peers and 500ms ticks,
that's 128 kB * 8 / 0.5 = 2 MB/sec. This is constant, and does not increase as the number of objects that users send
in grows."

This idea turns the mempool into what Kiraly calls a **proving network**. Today a node passes on what it receives,
unchanged. A node in this design combines what it receives and passes on the result. Network engineers know this as
**in-network aggregation** from sensor networks and data centres. Two things are new here: merging two partial
results costs a recursive proof of hundreds of milliseconds, not an addition; and transaction bodies and their
proofs travel on different paths, which must meet at the builder.

### 39.5.3 The mechanism

**EIP-8288, "In-mempool signature and proof aggregation"** (Vitalik Buterin, Thomas Coratger; Draft, created
2026-06-03) turns the idea into a specification on top of frame transactions. It has four parts.

**1. Dependencies instead of signatures.** A new frame mode `DEP_VERIFY_FRAME_MODE = 5` (4 until 5 December 2026,
when EIP-8141's `PROOF` frames took mode 3 and EIP-7906's `ASSERT` frames moved to 4) declares the transaction's
**dependencies**: things that must be proven valid, but not inside the EVM. Its `data` is a concatenation of 96-byte
triples:

| Field of the triple | Size | With `LEANSPHINCS_SCHEME = 0x10` | With `LEANSTARK_SCHEME = 0x11` (reserved until `get_deps_hash` is defined for it) |
|---|---|---|---|
| `scheme` | 32 B: 31 zero bytes + 1 scheme byte | `0x10` | `0x11` |
| `data_hash` | 32 B | message hash | public-input hash |
| `verification_key_hash` | 32 B | leanSPHINCS public key | hash of the STARK verification key |

The three fields of 32 bytes make one dependency triple of 96 bytes. The last two columns show what the fields hold
for each of the two schemes.

A `data_hash` of 32 zero bytes means "this transaction's own signature hash", because a transaction cannot contain
its own hash. A frame holds 1 to `MAX_DEPENDENCIES_PER_FRAME = 256` triples. The account's `VERIFY` frame can read
the triples with `FRAMEDATACOPY` and check that the declared public key is the account's key. The signature itself
is not in the transaction at all.

Since 5 December 2026 EIP-8141 states the correspondence itself: "for a signature, its `(scheme, data_hash,
verification_key_hash)` triple is a proof frame's `(verifier, msg, key)`, down to the zero `data_hash`". A pull
request opened on 1 December (#12787, open on 7 December) adapts EIP-8288 to the merged proof frames, so that
"blocks and mempool aggregates may strip those proofs to `[claim, proof_length]`".

**2. One proof per block.** The block header gains two 32-byte fields: `dependency_proof_hash`, the Keccak-256 hash
of the block's recursive STARK, and `block_deps_hash`. The proof itself travels beside the block, as a field of the
execution payload in the Engine API. `block_deps_hash` is a hash over the sorted, deduplicated dependencies of all
transactions in the block, and the
proof must verify against it and a fixed protocol constant `AGGREGATED_VK` (the verification key of the aggregation
program). A block is valid only if the proof verifies. The circuit "does not understand the structure of
transactions or blocks": it sees a flat list of triples, their witnesses (signatures or STARKs), nested recursive
proofs, and a list of discards for transactions that are no longer valid.

**3. Gas.** A dependency frame costs `LEANSPHINCS_VERIFICATION_GAS = 3,000` per signature triple (or
`LEANSTARK_VERIFICATION_GAS = 30,000` per STARK triple), and each triple also pays `LEANSTARK_VERIFICATION_GAS` for
its share of the block proof. In Kiraly's summary, a transaction "carries a 96-byte reference and pays a fixed
33,000 gas".

**4. Wrappers in the mempool.** Transactions travel inside **wrapper objects**:

```text
wrapper = [transactions, mode, content]
  transactions : frame transactions, or their hashes if already sent
  mode 0       : content = [deps, proofs]          direct proofs (users)
  mode 1       : content = [deps, recursive_stark] one proof for all (nodes)
```

Users send mode 0 wrappers: the transaction plus its signature. A mempool node validates what it receives, and
"every `AGGREGATION_INTERVAL` milliseconds" (1,000 ms in the EIP) it builds a new mode 1 wrapper with all still-valid
transactions and one recursive STARK over all their dependencies, and forwards it to its peers, "replacing any
transaction that they already sent previously with its hash". If proving time is short, the node folds inputs in
this order: (1) its own previous aggregate, (2) removals, (3) peers' aggregates, those adding the most new
transactions first, (4) users' transactions by priority fee. A node whose pool holds only signatures may instead
forward them concatenated in mode 0, which the EIP says is smaller than a proof "up to about a hundred leanSPHINCS
signatures".

The limits of the draft are tight: `MAX_SIGS_PER_TX = 16`, `MAX_STARKS_PER_TX = 1`, and per wrapper
`MAX_LEANSIG_DEPS_PER_WRAPPER = 16` and `MAX_LEANSTARK_DEPS_PER_WRAPPER = 1`. The EIP's argument is that with these
limits "the worst-case mempool DoS vector of this scheme is equivalent to the situation if the same data were sent in
the clear". It also admits that "an increase in mempool DoS exposure still exists", because the objects are larger
and costlier to verify than elliptic-curve ones.

Figure 39.1 follows Alice's transaction through the scheme.

Figure 39.1 - One transaction through an EIP-8288 mempool

```mermaid
sequenceDiagram
    participant Alice
    participant A as node A
    participant B as node B
    participant Bu as builder
    Alice->>A: mode 0: tx + signature (~8 KB)
    Note over A: verify, keep
    Note over A: tick: fold own aggregate<br/>+ Alice's tx
    A->>B: mode 1: tx body + proof {tx1..txk}<br/>(224-262 KiB)
    Note over B: verify proof (~9 ms)
    Note over B: tick: fold A's proof<br/>+ own aggregate
    B->>Bu: mode 1: proof {tx1..txm}
    Note over Bu: select txs, fold one<br/>block proof, header<br/>commits to its hash
```

Time runs from top to bottom. Each node verifies what it receives and, at its next tick, folds it into its own
aggregate before it sends a mode 1 wrapper onwards.

The builder does the same job as every mempool node, with a different scope: it folds the proofs that cover the
transactions it chose into the block proof, and discards the rest. The EIP stresses that "the job of a mempool actor
aggregating to reforward, a FOCIL creator aggregating to generate a FOCIL, and a builder aggregating to include, are
exactly the same task".

### 39.5.4 What the block gains

Back to the block arithmetic of Section 39.4.3, now with EIP-8288. A transfer has a dependency frame of 96 bytes and
pays 33,000 gas for it instead of the 499,456 gas of floor that the proof frame's data costs. By our arithmetic, with
three frames (`VERIFY`, `SENDER` and the dependency frame) and the floor price on the 96 bytes:

```text
12,000 + 3 × 475 + 33,000 + 6,000 + 96 × 64 ≈ 58,600 gas
                         (before the gas of the account's own VERIFY code)
60M gas block  / 58,600 ≈ 1,020 transfers
200M gas block / 58,600 ≈ 3,410 transfers
```

LambdaClass measured the same idea with one proof made by the builder, not by the mempool (ethresear.ch 26304). In
their prototypes of EIP-8504 (A1) and the extended signature list (A3), which take EIP-8288's 30,000-gas
declaration charge, a transfer cost 56,444 and 55,664 gas, and a 200M-gas block held 3,541 and 3,591 transfers.
That is close to our 3,410. But the builder needed 8.9-9.3 s to prove such a block, longer than a slot. The merged
proof-frame design (A2) stayed at 385 transfers, because EIP-8141 keeps charging a stripped proof's bytes through
the calldata floor. Capacity grows with aggregation only if a later EIP prices a stripped proof lower.

The block carries one proof of 224-262 KiB (leanVM prices, ethresear.ch 26263; Kiraly quotes the EIP as "a fixed ~256
kB per
`AGGREGATION_INTERVAL`", a phrase that the EIP text of November 2026 no longer contains) instead of
7,676 extra bytes per transaction (7,772 bytes of key and signature minus the 96-byte triple). The break-even point:

```text
262,144 B / 7,676 B per transaction ≈ 34 transactions
```

A block with more than about 34 leanSPHINCS transactions is smaller with the proof. With 2,560-byte signatures the
break-even would be 262,144 / 2,560 ≈ 102, which matches the EIP's "about a hundred": the EIP's figure assumes the
"~2-3 kB" signatures of its motivation, not the 7,740 bytes of leanSPHINCS. For 390 transactions the block carries about
390 × 296 B + 256 KiB ≈ 0.38 MB instead of 390 × 7,972 B ≈ 3.1 MB. LambdaClass's measurements agree with this
break-even: at WHIR rate 1/2 the aggregate was smaller than the raw signatures from 35 signatures upwards, and from
17 at rate 1/16, which costs much longer proving. For a single signature an aggregated block grew from about 8.6 KB
to over 200 KB.

Privacy transactions would gain the most: a 256 KiB user STARK becomes a 96-byte reference that pays 30,000 + 30,000
= 60,000 gas, instead of being impossible to include. In the current EIP text this is still a plan:
`LEANSTARK_SCHEME` is "reserved", and a frame that uses it "is invalid until `get_deps_hash` is defined for it".

### 39.5.5 The wire protocol

EIP-8288 describes wrappers and an algorithm, not messages. Two Draft EIPs add the messages, and open pull requests
change EIP-8288 itself (Chapter 10 lists the versions in full). Until mid-November 2026 three drafts claimed the name
`eth/73`; on 23 November 2026 the versions were chained, each extending the one before.

- **EIP-8437, "eth/75 - Proof Wrapper Propagation"** (PR #12423, opened 2026-10-05 as an `eth/73` draft, moved to
  `eth/75` and merged as a Draft on 2026-11-23): `NewProofWrapperHashes` announces wrappers with mode, length, hash
  and two digests of their coverage; `GetProofWrappers` and `ProofWrappers` fetch them, with a `compact` flag;
  canonical wrappers are at most 2 MiB. Its message IDs are `0x18` to `0x1c`, and the EIP calls the version and the
  IDs "provisional".
- **EIP-8512, "eth/74 - Dependency Proof Exchange"** (PR #12551, opened 2026-10-20 under the number EIP-8498, merged
  as EIP-8512 on 2026-11-23) adds `GetDependencyProofs` (`0x16`) and `DependencyProofs` (`0x17`) to fetch the
  block-level proof. It extends `eth/73`, which is EIP-8408's indexed cell requests.
- Open updates to EIP-8288 itself: **#12590** lets a node split its pool across several wrappers and limits each
  wrapper and each block to 256 dependencies including at most 16 STARKs; **#12595** lets an aggregator reuse an
  existing proof of the same dependencies; **#12664** batches generic proof dependencies.

> **Design decision: aggregate in the mempool rather than in the block or at the builder**
>
> - **The question.** Where should post-quantum signatures and privacy proofs be compressed into one proof? Posed in
>   January 2026 (ethresear.ch 23838) and specified in June 2026 (EIP-8288).
> - **The options.** (a) Carry signatures in the block (Section 39.4). (b) Strip signatures after validation, with a
>   validity proof for the block. (c) Raw signatures and witnesses travel to the builder, which proves alone. (d)
>   Lattice signatures with lattice-native aggregation (Falcon with LaBRADOR, ethresear.ch 24431). (e) Every mempool
>   node folds what it holds into a recursive STARK on a fixed tick.
> - **The choice and the reason.** (e). STARK witnesses of 128-512 kB cannot be gossiped per transaction under
>   any pool rule in use; the proving overhead per peer is constant in the number of transactions; the block
>   carries one proof; inclusion lists (FOCIL) can carry the same proof format; and the circuit is the one the
>   consensus layer will use for its
>   own signatures (EIP-8288 rationale: the use case "is almost identical to the consensus layer's use case").
> - **If we had chosen differently.** With (a), a 60M-gas block holds about 115 transfers instead of about 1,020,
>   and privacy proofs do not fit in a transaction at all; but no node has to prove anything, and Kiraly's runs show
>   the pool carries today's signature load at about 1 Mbit/s per node, an order of magnitude below the standing cost
>   of (e) (Section 39.6.1). With (b), blocks are small but every hop still carries every signature, and privacy
>   proofs still cannot travel. With (c), the network change is smallest, but one builder held only 3-9 privacy
>   transactions per second in simulation, and proving power concentrates at builders. With (d), signatures would be
>   smaller, but Ethereum would run a second cryptographic family and its verifiers.
> - **Status.** EIP-8288 is a Draft EIP (**Specified**), not scheduled for any fork; the strawmap places it with
>   "leanSPHINCS PQ transactions" in fork I*. Prototypes exist in ethrex (branch `eip-8288`) and Nethermind; the
>   daisugi testnet v0.3 ran one transaction with a STARK over 20 SPHINCS signatures (PQTS #17, 2026-10-28), aggregating
>   once per block rather than per interval (PQTS #16 decision) (**Devnet**). Its wire protocol exists as two Draft
>   EIPs merged on 2026-11-23, EIP-8512 (`eth/74`) and EIP-8437 (`eth/75`) (**Specified**), with provisional message
>   IDs.

> **Design decision: a frame mode for dependencies, not an EVM opcode**
>
> - **The question.** How does a transaction declare what the block proof must cover? Decided by the EIP-8288
>   authors (June 2026).
> - **The options.** (a) An opcode that creates a dependency during execution. (b) The same opcode, callable only in
>   a `VERIFY` frame. (c) A static frame mode whose data lists the dependencies.
> - **The choice and the reason.** (c). A pool node must know all dependencies of a transaction before it accepts it,
>   and must be sure that later execution will not create new, unproven ones. With a static list it can check the
>   dependencies "in parallel with EVM execution" and needs no special case for a dependency created and then
>   reverted (EIP-8288 rationale).
> - **If we had chosen differently.** With (a), a node could accept a transaction and discover during execution that
>   it depends on a proof nobody has: an easy way to fill pools with transactions that can never be included. Option
>   (b) is "viable" in the EIP's words, but forces EVM execution and dependency validation to run one after the other.
> - **Status.** Part of the EIP-8288 Draft (**Specified**).

## 39.6 What aggregation costs the network

EIP-8288 moves bytes out of the block and moves work into the mempool. This section prices that work along four
lines: upload, proving, verification and delay, and then asks what it does to censorship resistance. Almost all
measured numbers come from one source, Kiraly's discrete-event simulation of EIP-8288 (ethresear.ch 26263,
2026-11-18; simulator `stark-mempool-sim`, branch `netsim/v2`). Its reference network has 1,000 nodes, 6 peers each,
25 Mbit/s uplinks and 100 ms links; proving prices come from leanVM commit `990b935` (28 October 2026), timed on a
laptop-class Ryzen 9 8945HS and scaled to leanVM's M4 Max benchmark machine. The author states the limits: no
adversaries, no execution, no FOCIL, and "We haven't checked the model's predictions against an execution client or a
testnet." Treat the numbers as the best published estimate, not as measurements of a real network.

### 39.6.1 Upload: a standing cost set by the number of peers

A node that pushes one fresh wrapper to each of its aggregation peers every interval uploads, while its pool holds
any transactions:

```text
upload ≥ peers × proof size ÷ interval
```

The cost does not depend on the number of transactions, which was the point of the design. But it is also not
small:

```text
6 peers × 256 KiB × 8 bit ÷ 1 s = 12.6 Mbit/s
8 peers × 256 KiB × 8 bit ÷ 1 s = 16.8 Mbit/s
Buterin's example: 8 peers × 128 kB ÷ 0.5 s = 2 MB/s = 16 Mbit/s
```

Kiraly checked the formula in simulation: wrapper bytes on each link matched it within 2 % at 4, 6 and 8 peers. With
proofs of 224-262 KiB, six peers cost 11-13 Mbit/s and eight cost 15-17 Mbit/s. At 2 transactions per second, push
still cost 10.5 Mbit/s, because each interval produces a new proof even if it adds only one transaction.

Compare this with the budget. EIP-7870 recommends 15 Mbit/s for a full node, 25 Mbit/s for a validator's whole node
(both clients) and 50 Mbit/s for a local block builder. The home node in Lisbon has 20 Mbit/s up. With 8 push peers,
the mempool alone would use the full-node budget. And Section 39.4.2 showed that the same node carries today's
signature load raw for about 1.5 Mbit/s. Pushed proofs cost more than raw signatures until:

```text
12.6 Mbit/s ÷ (7,972 B × 8 bit per transaction) ≈ 197 transactions per second
```

about eight times today's rate (our arithmetic, 6 peers). Below that rate, aggregation buys block space and privacy
transactions; it does not save bandwidth in the pool.

The alternative is to fetch proofs instead of pushing them. In Kiraly's **design 4 ("coverage")**, a node announces
which transactions each proof covers, and a peer fetches a proof 400 ms before its own fold only if that fold would
take it. Table 39.4 compares the five designs he simulated, all with every node aggregating.

Table 39.4 - Upload per node and mean inclusion delay, every node aggregating (ethresear.ch 26263, Table 3; 15
signature tx/s over 100 and 1,000 nodes; 2 tx/s at 1,000 nodes only).

| Design | Raw transactions | Proofs | Upload at 15 tx/s (Mbit/s) | Upload at 2 tx/s (Mbit/s) | Mean delay at 15 tx/s (s) |
|---|---|---|---|---|---|
| 1, push | push to every peer | push every interval | 13.2-13.3 | 10.5 | 7.0-7.4 |
| 2, pull | announce, fetch (500 ms timeout) | push | 12.5 | - | 8.9-10.5 |
| 3, keep | aggregators keep them; relays announce and fetch | push | 11.9-12.1 | - | 10.3-12.3 |
| 4, coverage | as 3, wait 3 s, fetch only if no proof covers it | announce coverage, fetch if needed | 7.9-8.1 | 2.4 | 10.3-12.5 |
| 5, Geth's rules | push ≤ 4,096 B to 3 of 6 peers, announce larger | push | 12.6 | - | 8.1-9.4 |

With fetching, upload follows demand: from 8 Mbit/s at 15 tx/s down to 2.4 Mbit/s at 2 tx/s. With a quarter of the
nodes aggregating, design 4 used 2.9-3.0 Mbit/s against 11.7-12.5 for the push designs. At 10,000 nodes the numbers
were much the same. Kiraly's first recommendation: "EIP-8288 should specify a small number of peers to push proofs
to", a degree for wrapper exchange separate from the transaction peer set, "as gossipsub does for its mesh", and
EIP-8437 "should say when a node fetches a proof". The current EIP-8437 announcement carries two digests of
coverage, which "can't tell a node how many new transactions an overlapping proof adds"; Kiraly proposed
per-transaction coverage metadata in a pull request to the EIP-8437 authors' fork.

> **Design decision: push proofs every interval, or announce coverage and fetch**
>
> - **The question.** How do aggregated proofs travel between mempool nodes? Open in November 2026; EIP-8288 describes
>   push, EIP-8437 announce-and-fetch.
> - **The options.** (a) Push one wrapper to every peer every interval (EIP-8288 text). (b) Push to a small fixed
>   number of aggregation peers. (c) Announce wrappers by hash and digests and let peers fetch (EIP-8437). (d)
>   Announce per-transaction coverage and fetch only proofs that the next fold would use (Kiraly's design 4).
> - **The choice and the reason.** None yet. The argument is the triangle of Chapter 5 again. Push minimises delay
>   (7.0-7.4 s mean in Table 39.4) and pays a standing 11-17 Mbit/s. Coverage-based fetching cuts upload to
>   2.4-8 Mbit/s and pays 3-5 s of extra delay when raw transactions must travel to an aggregator.
> - **If we had chosen differently.** If (a) is kept with 50 transaction peers, upload would be 50 × 256 KiB × 8 / 1 s
>   ≈ 105 Mbit/s, impossible for any home node: so (a) cannot survive unchanged. With (d), honest nodes save
>   bandwidth, but a node that skips fetching a raw transaction because someone announced a covering proof can be
>   misled: Kiraly notes that "an announced proof that the node never requests can still hold back the raw fetch",
>   and that the expiry and limits this needs are untested.
> - **Status.** (c) is **Specified**: EIP-8437 was merged as a Draft on 2026-11-23 as `eth/75`, with Kiraly among
>   its authors; its announcement now also lists per-transaction metadata for wrappers of at most 17 transactions.
>   Design 4 is **Proposed** (a forum post and a pull request). Under debate.

### 39.6.2 Who proves, and how often

In EIP-8288 every mempool node proves, every 1,000 ms. To merge its own aggregate with the aggregates of six peers, a
node needs seven nested proofs per interval. Kiraly's model charges 25.9 ms per proof, 108.2 ms per nested proof and
1.667 ms per leanSPHINCS signature folded in, on the M4 Max:

```text
                          2→1 fold   7-proof merge   share of 1,000 ms
fast prover (M4 Max)       303 ms       783 ms            78 %
four Ryzen cores (laptop)  871 ms     2,252 ms           225 %
```

On the fast prover, every load tested (up to 60 tx/s, up to half of them privacy transactions) was included at all
three fold timings, and the prover was 37-41 % busy at 20-30 signature tx/s. On four Ryzen cores, the EIP's 1,000 ms
tick held signature-only traffic up to 60 tx/s but "held none of the privacy loads"; a 1,000 ms fold had room for the
node's own aggregate and one peer's. More bandwidth did not help ("Uplinks ten times as fast also fell behind"), and
letting folds run past the interval made things worse. A 2,000 ms tick reached the same inclusion as the 1,000 ms tick
on the fast prover with half the proofs and half the CPU (17-18 % busy), and mean delay did not grow (7.4-7.5 s against
7.7-8.3 s). Kiraly's third recommendation: "EIP-8288 should say which prover its interval is set for."

Two other figures bound the prover's speed. The leanVM README of 23 November 2026 (commit `f9182f4f`) reports 500
leanSPHINCS signatures proven in 0.722 s (692 signatures per second) on the M4 Max, with a proof of 285.6 KiB; five
days earlier the same benchmark read 0.986 s (507 per second) and 294.1 KiB. At commit `b813e679` (6 December
2026, the state of 7 December) it read 0.723 s (691 per second) and 282.9 KiB, and the README still calls the
leanSPHINCS parameters
"not the definitive parameter set". LambdaClass measured about 383-423 signatures per second on a 16-core AMD Ryzen 9
9950X3D (leanVM commit `92a97c9`): 256 signatures fit a 1 s proving budget, 512 a 2 s budget, and 4,096 took
10.6 s (ethresear.ch 26304). The transaction-signature call PQTS #16 (2026-09-30) reported about
280 signatures per second with the upstream leanSPHINCS parameters and about 20 per second with the parameters then
used on the testnet: a factor of 14 from the choice of parameters alone. A newer leanVM benchmark (11 November)
reports a 2→1 fold in 154 ms in a different configuration; Kiraly did not recalibrate against it. Proving speed is
moving fast, and the interval should be set against a named machine class.

Not every node has to prove. On earlier proving prices, a tenth of the nodes aggregating included at least 96.9 % of
transactions at the loads tried. But once only some nodes prove, a transaction that enters at a non-aggregating node
must travel raw to one that does, and the transport design decides capacity: with a quarter of the nodes aggregating,
privacy capacity ranged from 6 to at least 72 transactions per second depending on the design, against at least 72
for every design when all nodes aggregate. The EIP does not say who aggregates or why: the model "leaves out
incentives to aggregate".

### 39.6.3 What a node must still verify

Aggregation does not remove verification; it changes what is verified and where. A mempool node:

- **checks each transaction body** as for any frame transaction: nonce, balance and fees, and the `VERIFY` frames
  within the validation budget of Section 39.3.3;
- **for a mode 0 wrapper**, checks the deps list against the transactions and verifies each signature directly
  (natively, a few hundred Keccak permutations each) or each user STARK;
- **for a mode 1 wrapper**, checks that the proof's public input equals the hash of the deps list, verifies one
  recursive STARK (9.2 ms in Kiraly's prices), and checks the per-wrapper limits.

With six peers each sending one proof per second, verification costs 6 × 9.2 ms = 55 ms per second, about 5.5 % of
one core. A node never sees the signatures of transactions that reached it inside a proof; it trusts the proof
instead.

At block import, a node checks that `block_deps_hash` equals the hash of the block's dependencies and verifies the
one block proof against `AGGREGATED_VK`. The EIP lists what this trust rests on: the soundness of the leanVM
circuits, of the hash used for the dependency digest (`DEPS_HASH`, BLAKE2s in the current tooling, with BLAKE3 the
leading replacement), and of recursion itself ("a STARK of a STARK of ... of a STARK must be sound").

One structural fact makes the builder's job harder: bodies and proofs travel separately. A builder can include a
proof only if it holds all the bodies it covers, and needs the proof for every body it includes. Transaction hashes
connect the two paths; Kiraly suggests announcements might also carry the sender and nonce that EIP-8077 adds.

> **Design decision: where the signature is verified**
>
> - **The question.** Who checks a post-quantum transaction signature, and in what form? This runs through all the
>   2026 decisions: PQTS #6 and #14, ACDE #247, PR #12616, the proof frames of PR #12714 and EIP-8288.
> - **The options.** (a) A precompile per scheme (EIP-7619, EIP-8051, EIP-8052, EIP-8355). (b) A generic
>   arithmetic precompile (EIP-7885, "NVMPI"). (c) EVM code: an `ARBITRARY` entry (PR #12668) or, since
>   5 December 2026, a contract verifier in a proof frame. (d) Natively by every node: first proposed as scheme
>   `0x3` (PR #12616), merged as the claim-only `LEANSPHINCS_VERIFIER` of EIP-8141. (e) Off chain: mempool nodes and
>   builders verify, and blocks carry a recursive proof (EIP-8288).
> - **The choice and the reason.** (d) as the near-term step and (e) as the goal; (a) and (b) were rejected. The
>   protocol verifiers are claim-only, not precompiles, so that "every leanSPHINCS verification goes through a proof
>   frame, which an aggregate can stand in for" (EIP-8141 rationale). PQTS #6:
>   the "NTT/LEGO abstraction approach doesn't work for PQ signatures". PQTS #14: "No cryptographic precompiles ... to
>   be shipped". ACDE #247 declined EIP-8355 with "zkEVM cost concerns". The cost that dominates is carrying the bytes,
>   not checking them (PQTS #3; Section 39.4.3), and only (e) removes the bytes from the block.
> - **If we had chosen differently.** With (a), verification would cost 3,000-13,500 gas instead of 13,200, a small
>   gain, while every ML-DSA transaction still paid about 150,000-300,000 gas for its signature data at 64 gas per
>   byte, and every future zkEVM would have to prove a lattice verifier. With (c) alone, every account pays an EVM
>   verifier of 100,000 gas or more and its bytes can never be aggregated; a Solidity verifier of SLH-DSA-SHA2-128s
>   published on 5 December 2026 needed at least 812,127 gas per call (ethresear.ch 26347, unaudited). The honest
>   case for (a): ML-DSA keys
>   already live in cloud key services and hardware security modules, and a precompile would let accounts use them
>   directly (EIP-8355 motivation).
> - **Status.** EIP-8355 **Declined** for Hegotá (ACDE #247, 2026-10-08); other precompile EIPs are inactive Drafts,
>   and EIP-8800 (SLH-DSA precompiles, 2026-12-05) is a new forum draft (**Proposed**). Option (d) is in the EIP-8141
>   Draft since 5 December 2026 (**Specified**). EIP-8288 is a Draft (**Specified**), not scheduled.

### 39.6.4 What happens to propagation delay

In today's pool a transaction waits for propagation and for the next block. In an EIP-8288 pool it also waits for
folds: a node folds it at the next tick, the aggregate travels one hop, the next node folds it again at its next tick.
"Each hop can cost up to one fold interval."

Kiraly's results, mean delay from entry to the selection of the block (so execution, block proving and block
delivery come on top):

- Today-like baseline (raw transactions announced and fetched, one builder proves): 7.4-8.0 s at 1,000 nodes,
  7.9-8.4 s at 10,000.
- EIP-8288 on the fast prover, 20-30 signature tx/s: 7.7-8.3 s at 1,000 nodes; 81-86 % of transactions included
  within 12 s and all within 24 s. At 10,000 nodes: 8.3-8.9 s.
- With privacy traffic: 12.1-13.4 s, and only 38-49 % within 12 s.
- On four Ryzen cores, signature traffic only: 9.7-10.3 s. On the fast prover with 7,740-byte signatures instead of
  2,560: 8.5-9.4 s.
- One builder with coverage-based fetching (design 4): 15.2 s at 100 nodes and 20.1 s at 1,000.

The ideal is 6 s (half a 12 s slot). So aggregation adds about 0.3-0.9 s on a fast prover, several seconds under
privacy load or on slow provers, and much more when proving is concentrated. The block proof itself is not in these
numbers: the builder must fold the proofs of the transactions it selects into one more proof before it can publish
the block, which takes at least one recursive fold (303 ms on the fast prover) out of the slot's time budget
(Chapter 16).

### 39.6.5 Censorship resistance and attacks

The EIP claims that recursive aggregation "preserves FOCIL's censorship resistance properties". **FOCIL**
(fork-choice enforced inclusion lists, EIP-7805) lets a committee of validators publish lists of transactions that
the next block must include (Chapter 16). In November 2026 it was the headliner of Hegotá on the consensus side. On
3 December 2026, at ACDE #250, its two champions withdrew their support for FOCIL as headliner, and all six
execution-layer client teams on the call agreed with its removal. The formal consensus-layer decision is due at
ACDC #193 on 10 December, and the final Hegotá scope on 17 December 2026. Chapter 25, the account of December 2026,
tells the events behind this turn. Under EIP-8288 an inclusion
list becomes `[transactions, recursive_stark]`, and attesters "must validate all transactions in each FOCIL, and
verify their dependencies by verifying the recursive proof in that FOCIL". Four consequences follow, and the EIP
states only the first:

1. **Inclusion-list members must prove.** Building an inclusion list now means producing a recursive STARK. A
   validator that wants to force a transaction into a block needs a prover, or a mempool node's proof that covers
   exactly the transactions it wants. A validator on a slow machine is in the position of Kiraly's four-core node.
2. **Attesters verify more.** Each inclusion list carries one proof to verify, about 9 ms each at Kiraly's prices.
3. **The bytes do not fit yet.** EIP-7805 allows 8,192 bytes of transactions per inclusion list
   (`MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST`), so a list holds one leanSPHINCS transaction of about 7,950 bytes.
   A forum analysis (ethresear.ch 26292, 2026-11-25) computes that 16 lists, each with a recursive proof, need
   42.88 Mbit/s of download if they must arrive within 1 s, and calls propagation within 3 s "difficult"; it suggests
   enforcing the lists one slot later or halving the committee to 8.
4. **The status is uncertain.** ACDC #191 (2026-11-12) recorded that FOCIL's status is "contested ... PQ interaction
   and DC compatibility unclear". Since 3 December its removal from Hegotá is pending (see above).

Inside the mempool, the fold order matters for censorship. A node short of proving time takes its own aggregate
first, then peers' aggregates, then users' transactions "in descending order of priority fee". Under load, low-fee
transactions wait; that is the same as today's fee priority. But a node can also leave a transaction out of its
aggregate, and its peers cannot tell whether it was out of time or chose to. The repair is redundancy: the same raw
transaction normally reaches several aggregators. Designs that keep a raw transaction at its entry node (Kiraly's
designs 3 and 4) remove that redundancy: "Only the entry node can first prove the transaction. That dependence
matters if nodes can be slow or hostile, neither of which we tested here."

Mallory has new options too:

- **Announce and withhold.** In a coverage-based design, Mallory announces a proof that claims to cover Alice's
  transaction and never serves it. Peers that trust the announcement delay fetching the raw transaction. Kiraly's
  runs drop an announcer after one request timeout, but did not test adversaries.
- **Fill the dependency budget.** The open update #12590 limits each block to 256 dependencies including at most 16
  STARKs. A block could then include "at most 16 privacy transactions, or 1.3 per second". A sender who fills those
  16 places with cheap privacy transactions crowds out others; the fee market is the only defence, and the cap is a
  censorship surface of its own.
- **Make nodes prove for nothing.** Every mode 0 wrapper with a STARK costs a nested proof to fold. The per-wrapper
  and per-transaction limits and the gas cost bound this, and the EIP accepts that DoS exposure still grows.

Finally, the centralisation argument cuts both ways. The EIP says the scheme "does not introduce new centralization
pressures beyond those already present in FOCIL". That holds if ordinary nodes can afford to aggregate. If the
interval is set for an M4 Max and home nodes cannot keep up, proving moves to the nodes that can, and the network
drifts towards Kiraly's single-builder scenario, the one with the lowest capacity and the longest delays.

## 39.7 Exposed keys and emergency plans

Everything so far assumes that accounts migrate before a quantum computer exists. Chapter 25 explained why some will
not: lost keys, dormant accounts, slow custodians. The EF post-quantum team estimates that long-dormant funds with
exposed keys are "closer to 0.1%" of the ETH supply. Two proposals prepare for the rest, and both have a network side.

**The recovery fork (Buterin, ethresear.ch 18901, 2024-03-09).** If large-scale theft starts suddenly, the chain
would hard-fork: revert the blocks after the theft began, disable ECDSA transactions, and add a transaction type in
which a user proves with a STARK that they know the hash preimage (for example the BIP-32 seed) behind their key,
without revealing it. The key observation is that "most users' private keys are themselves the result of a bunch of
hash calculations", and hashes survive Shor. For gas efficiency the post allows a batch proof, "a STARK-of-STARKs
rather than a direct proof of multiple claims, because each user's `x` needs to be kept private from the aggregator".
That is the same recursive aggregation as EIP-8288, two years earlier.

**EIP-8425, "Quantum Freeze and Account Recovery"** (Liyi Guo; Draft, created 2026-09-27, rewritten on 27 and
29 November 2026). It prepares the rules in advance. Before the freeze, owners move to quantum-resistant wallet code
at the same address through EIP-8298. From `QUANTUM_FREEZE_TIME` (still "TBD"), nodes reject every transaction that
carries a protocol-validated secp256k1 signature, including EIP-7702 transactions, and the `ecRecover` precompile is
removed. The time can be scheduled in advance or brought forward "in an emergency". The motivation is the
network's: specifying the response early lets clients "implement, test and audit it before an emergency". The draft
adds that "whether to activate this response, when to do so, or whether to choose another course remains a separate
decision".

Recovery has one path since 27 November 2026: a proof of knowledge of the wallet seed. The earlier draft also allowed
a recovery commitment registered before `SAFE_RECOVERY_TIME`; the rewrite removed that path. A recovery is a frame of
the new mode `RECOVER` (`0x07`), the last frame of an EIP-8141 transaction. Its data is exactly 222,760 bytes: a
92-byte header and a 222,668-byte RISC Zero STARK that proves the BIP-32 derivation from the seed to the account.
Verification costs `SEED_PROOF_GAS` = 2,000,000 gas and took a median of 11.66 ms on an Apple M2 Max; proving one
two-step path took 17 min 38 s and 6.96 GiB. One detail is already out of date: the freeze rule still names
EIP-8141's `signatures` list, which EIP-8141 removed on 5 December 2026.

The network consequences are ours to derive; the text discusses only part of them.

- **Recovery transactions are proof-sized.** A `RECOVER` frame of 222,760 bytes is larger than Geth's 128 KiB
  (131,072-byte) transaction limit, so it cannot travel through today's public pool. Its calldata floor is
  222,760 × 4 × 16 = 14,256,640 gas, which leaves 2,520,576 gas under the 16,777,216-gas transaction cap. The draft
  gives 14,269,590 gas as the floor of a minimal `VERIFY` + `RECOVER` transaction "before sponsor data and signature
  charges", so a 60M-gas block holds at most 4 recoveries and a 200M-gas block at most 14 (our arithmetic:
  60,000,000 / 14,269,590 ≈ 4.2). The draft's rationale names a later path: a port to leanVM, where `RECOVER` could
  require a leanSTARK dependency (EIP-8288's `LEANSTARK_SCHEME`); the proof could then be folded like a signature
  (our reading). Earlier provers shown in PQTS #15
  (2026-09-16) produced proofs of 1.2 MB to about 1 GB.
- **Migration transactions are themselves exposed.** An account that migrates sends a last ECDSA-signed transaction.
  Chapter 25 explained that an "on-spend" attack, which must break the key within the 12-second settlement window,
  is out of reach of early machines. The freeze date is the day when that assumption stops being needed.
- **A freeze is a flag day for the pool.** At `QUANTUM_FREEZE_TIME`, every pending ECDSA transaction becomes invalid at
  once. Pools must drop them; wallets must already have moved to frame transactions.

> **Design decision: prepare freeze and recovery rules in advance**
>
> - **The question.** What should Ethereum do for accounts that have not migrated when a quantum computer appears?
>   Raised in 2024 (ethresear.ch 18901), drafted in September 2026 (EIP-8425), rewritten in November 2026.
> - **The options.** (a) Nothing: unmigrated funds are at risk. (b) An emergency fork designed at the time, with
>   rollback and proof-of-seed recovery. (c) Rules written in advance: a freeze time that can be scheduled or
>   brought forward, plus recovery by a proof of the seed. (d) Rules written in advance with pre-registered recovery
>   commitments, alone or beside the seed proof.
> - **The choice and the reason.** EIP-8425 takes (c). Until 27 November 2026 it offered (d) as a second path; the
>   rewrite kept only the seed proof. Its rationale says that "starting from the seed supports all BIP-39 word lists
>   and passphrases with one circuit"; it gives no reason for dropping the commitments. The freeze also removes
>   `ecRecover`, and the draft warns that "contracts relying on
>   `ecRecover` must handle empty return data".
> - **If we had chosen differently.** With (a), the EF's estimate of about 0.1 % of supply in dormant exposed accounts
>   would be at risk, and so would every slow custodian. With (b), client teams would write, test and ship a fork
>   under attack, and a rollback would undo honest transactions as well. With (d), an owner who registered a
>   commitment could recover without a 222,760-byte proof, but only owners who acted early would be covered. The
>   cost of (c): owners "with only a leaf private key or an extended private key, or whose wallet uses another
>   derivation scheme, must migrate before the freeze", and every contract whose only withdrawal path uses
>   `ecRecover` breaks.
> - **Status.** EIP-8425 Draft (**Specified**); `QUANTUM_FREEZE_TIME` TBD; not considered for any fork. The seed
>   proof is a RISC Zero STARK with a reference verifier and measured proving times.

## 39.8 The leanSPHINCS parameters and the sig.golf competition

Every number in Sections 39.4 to 39.6 scales with two properties of the signature: its size in bytes, and the work
to verify it. The bytes set pool memory, gossip upload and, without aggregation, block gas. The verification work sets
the native verification cost and, with aggregation, the proving price per signature folded into a recursive STARK
(1.667 ms per leanSPHINCS signature in Kiraly's model). Neither is fixed yet.

**The lifetime debate.** A stateless hash-based key is parameterised for a maximum number of signatures, its
**signature lifetime**. A larger lifetime means a larger tree of trees, so larger or slower signatures. In November
2026 two values compete (PQTS #17, 2026-10-28, and #18, 2026-11-11):

- **2^24 (about 16.8 million signatures).** Argued by Project 11 for hardware wallets and multi-party signing: going
  to 2^32 "is a make-or-break difference at the MPC layer, and rules out fast SPHINCS-G signing on a Ledger Nano S".
  A custodian signing 30,000-70,000 transactions a day (about 2^15 to 2^16) from one key would exhaust 2^24
  signatures after 8 to 18 months (16.8 million / 70,000 ≈ 240 days; / 30,000 ≈ 560 days);
  five exchanges surveyed said rotation is "trivially automatable".
- **2^30 or more.** Argued for simpler communication to users, alignment with Bitcoin's SPHINCS work at 2^40, and
  room to lower the value later.

PQTS #17 decided to adopt the sphincs.art parameter set (a tool that explores lifetime, tree shape, hash and few-time
scheme) for the next testnet, "starting conservatively high (2^30–2^32)". PQTS #18 recorded: "No final decision on
Lean SPHINCS lifetime parameter; both 2^24 and 2^30 remain under consideration pending benchmarks."

Signing speed is the other constraint. A NIST draft of April 2026 (SP 800-230) limits a key to 2^24 signatures and
so cuts the signature from 7,856 to 3,856 bytes (Section 26.11.2), but signing then needs 1.45 billion hashes, which no
hardware wallet can do (PQTS #14). Riva Labs reported 1.5 s
signing on a Ledger Nano S Plus at a 2^24 budget through precomputation and grinding (PQTS #14); the daisugi testnet
measured
about 60 ms in a software wallet and 10-12 s on a Ledger Flex once a proof of correct grinding was added (PQTS #15).

**sig.golf.** The leanEthereum organisation prepares a competition to choose the scheme in public. Its repository
(`leanEthereum/sig.golf-dev`) asks: "Which stateless hash-based signature should a quantum-resistant Ethereum account
use?" Each entry must be a complete stateless scheme with a machine-checked proof in Lean that it is strongly
unforgeable in the random-oracle model, with:

- 32-byte public keys;
- 124 bits of security at up to 2^20 signing requests and 100 bits at up to 2^32;
- latency targets of 1.5 s for signing and 60 s for key generation, with 64 KiB of working memory.

Entries are scored by **signature bytes times worst-case verification work**. For a network engineer, that score is
well chosen: it multiplies the two quantities that the pool and the prover pay for. In November 2026 the competition
is not open. Admission is "closed" until launch gates are met, the service "is not deployed yet", and the latency
rules are not yet bound by the formal statement. Its first baseline is meant to be a SPHINCS⁻ variant. A related
competition, ots.golf, scores one-time signatures.

> **Status (7 December 2026).** leanSPHINCS is specified in the leanVM repository: FORS under a hypertree of three
> layers, 7,740-byte signatures, at most 2^30 signatures per key, 515 permutations to verify. Since 5 December 2026
> EIP-8141 contains it as the `LEANSPHINCS_VERIFIER`, priced with the 515 permutations (13,200 gas). The EIP pins the
> scheme to a commit of the EthLib repository (`f0e41b61`); EthLib removed its leanSPHINCS module on 4 December
> because the formalisation "now lives in leanEthereum/leanVM", so the module survives in EthLib only at earlier
> commits such as the pinned one. The leanVM README of 7 December still calls the parameters "not the definitive
> parameter set". At ACDE #250 (3 December) a Geth developer said the scheme had been "two weeks out" from freezing
> for "6 to 8 weeks". A cryptography researcher answered that "most of the parameters are frozen at this point",
> with a few open, and noted that Zcash had just frozen its own signature scheme with parameters different from
> Ethereum's defaults. The 4,276-byte design of October is no longer in
> leanVM. The testnet ran an intermediate parameter set chosen by Project 11 and will move to the sphincs.art set.
> The specification says 2^30, but no call recorded a decision on the lifetime by 2 December: PQTS #18
> (11 November) left it open, and the public record of PQTS #19 (25 November) is only its agenda. Any change to the
> parameters changes Tables 39.1 and 39.3 in proportion.

## 39.9 What changes in the post-quantum era

This chapter is itself about the post-quantum era, so this section collects the status of each piece and closes the
loop.

Table 39.5 - Status of the post-quantum transaction pieces (November 2026, with the changes up to 7 December 2026).

| Piece | What it does | Status |
|---|---|---|
| EIP-8141 frame transactions | account abstraction; proof frames and protocol verifiers (since 2026-12-05); proofs hidden from the EVM | **Scheduled** for Hegotá (ACDE #244, 2026-08-27); final Hegotá scope due 2026-12-17 |
| `LEANSPHINCS_VERIFIER` in EIP-8141 | leanSPHINCS as a protocol verifier, 7,740 B, 13,200 gas | in the Draft since 2026-12-05 (**Specified**); PR #12616 (12,600 gas) still open but targets the removed list |
| EIP-8504 (PR #12672) | dependency frame with a segregated witness for leanSPHINCS | open pull request (**Proposed**); relation to the merged proof frames not stated |
| PRs #12617, #12644 | validation budget for post-quantum verifiers | open pull requests (**Proposed**) |
| EIP-8151 + EIP-8298 | migration path for EOAs | Considered for Inclusion in Hegotá (ACDE #247); EIP-8151 contested at ACDE #250 (2026-12-03) |
| Set-key (PR #12803) | EOA swaps its ECDSA key inside EIP-8141 | open pull request since 2026-12-03 (**Proposed**) |
| EIP-8355 ML-DSA precompiles | lattice verification | **Declined** for Hegotá (ACDE #247, 2026-10-08) |
| leanSPHINCS as the account scheme | stateless hash-based signatures | rough consensus in PQTS #14 and #18; in the EIP-8141 Draft (**Specified**); parameters not final |
| EIP-8288 in-mempool aggregation | dependency frames, block proof, wrappers | Draft EIP (**Specified**); strawmap I*; daisugi testnet v0.3 (**Devnet**) |
| EIP-8512 (eth/74) and EIP-8437 (eth/75) | wire messages for block proofs and wrappers | Draft EIPs merged 2026-11-23 (**Specified**); version numbers and message IDs provisional; open PR #12784 (2026-12-01) would make EIP-8437 an aggregate-only transport |
| EIP-8425 freeze and recovery | rules for unmigrated accounts; seed-proof recovery only since 2026-11-27 | Draft EIP (**Specified**), freeze time TBD |
| sig.golf | public choice of the scheme | repository public, competition not open |

Return to Alice's transfer. Its signature grows from 65 to 7,740 bytes. The pool can carry that at today's rate for
about 1.5 Mbit/s per node, if clients retune the push threshold; the block can carry it only at about 0.52M gas per
transfer, 385 transfers in a 200M-gas block, as one client's prototype measured. EIP-8288 takes the signature out of
the block and puts a 96-byte reference in its place, and in exchange
every mempool node becomes a prover with a standing upload of 8-17 Mbit/s and a proving job every second that a
laptop cannot yet do under privacy load.

So one problem is solved on paper and a new one has appeared: the execution-layer mempool becomes a second
aggregation network, next to the consensus layer's (Chapters 27 and 28), with the same circuit, the same proof sizes
and similar questions about who proves and how many peers receive each proof. The same proof will also carry data:
EIP-8479, the draft for post-quantum data availability, folds a LeanDA proof of correct blob encoding into the EIP-8288
block proof. Chapter 40 continues there. Chapter 38 covers the other half of the execution-layer network, the RLPx
handshake and node identity, which this chapter has left untouched. Chapter 41 asks in which order all of this can be
deployed.

## Summary

- An ECDSA signature is 65 bytes and lets nodes recover the public key; every post-quantum candidate needs the key
  delivered or stored, and its signature is 666 bytes (Falcon-512) to 7,856 bytes (SLH-DSA-128s).
- The transaction-signature calls chose stateless hash-based leanSPHINCS (7,740 bytes) for accounts in September
  2026, and All Core Devs declined the ML-DSA precompile for Hegotá on 2026-10-08.
- Frame transactions (EIP-8141, Scheduled for Hegotá) are the migration path: accounts define their own validation.
  Since 5 December 2026 signatures travel in `PROOF` frames, checked by protocol verifiers (leanSPHINCS: 13,200 gas)
  or contract verifiers, and no EVM code can read a proof, so that proofs can be aggregated later.
- Four designs for carrying the signature were measured in one client before the merge; without aggregation all
  carry about 8 KB per transaction between peers, so segregating the witness saves no bandwidth.
- With leanSPHINCS, a transaction grows from about 265 to about 7,970 bytes, a full pool from 1.4 MB to 41 MB, and
  one copy of each transaction at 23.3 tx/s costs about 1.5 Mbit/s of upload per node; Geth's 32 KiB slots mean
  the pool's worst case does not change.
- Today's 4,096-byte push threshold would push lattice-signed transactions to 8 peers and announce hash-signed ones,
  which adds about 0.5 s per hop for the latter; clients are expected to retune it.
- The binding cost without aggregation is the block: at 64 gas per byte a leanSPHINCS transfer costs about
  519,000 gas, so a 60M-gas block holds about 115 of them and a 200M-gas block 385, the number LambdaClass measured,
  against the 390 transactions of a full 60M-gas block today.
- EIP-8288 replaces each signature in the block with a 96-byte dependency and 33,000 gas, and adds one recursive STARK
  of about 256 KiB per block; it is smaller from about 34 leanSPHINCS transactions per block upwards.
- In exchange, every mempool node proves every 1,000 ms and pushes proofs costing peers × proof size ÷ interval,
  11-13 Mbit/s with 6 peers whatever the load; fetching proofs by coverage cuts this to 2.4-8 Mbit/s at more delay.
- Simulation shows the 1,000 ms interval works on a fast prover and fails under privacy load on four laptop cores;
  mean inclusion delay rises from a 6 s ideal to about 8 s, and much more under privacy load or with one builder.
- EIP-8288 claims FOCIL compatibility, but inclusion lists must then carry proofs, nodes can silently omit
  transactions from aggregates, and the wire protocol, push degree, interval and prover class are all still open.

## Check yourself

1. Why does no post-quantum candidate allow the "send only the signature" format of ECDSA, and what are the two ways
   to deliver the public key? Which one suits hash-based schemes and why?
2. Compute the size, pool memory for 5,120 transactions and one-copy upload at 23.3 tx/s of an ML-DSA-65
   transaction that carries its public key. Would today's Geth push it?
3. Geth's pool counts slots of 32 KiB. Why does that make the worst-case pool memory independent of the signature
   scheme, and what does change?
4. A colleague says: "EIP-8288 saves bandwidth in the mempool." At what transaction rate is that true with 6 push
   peers and 7,972-byte transactions, and what does EIP-8288 actually save at today's rate?
5. Why is the EIP's statement that mode 0 concatenation is smaller than a proof "up to about a hundred leanSPHINCS
   signatures" not true for the 7,740-byte instance? Compute the break-even.
6. A home node with four laptop cores runs an EIP-8288 mempool with the 1,000 ms interval and six peers. What fails
   first under privacy load, and why does a faster uplink not help?
7. Why did the EIP-8288 authors choose a static frame mode rather than an opcode for dependencies?
8. In design 4, how can Mallory delay Alice's transaction without sending any invalid data?
9. Why does it matter for EIP-8288 that no EVM code can read the proof of an EIP-8141 proof frame?
10. Why can a proof-of-seed recovery transaction not travel through today's public pool, and what would let it?

### Answers

1. ECDSA allows public-key recovery from the signature; lattice and hash-based schemes do not. The key travels in
   each transaction or is stored once in the account's state. Hash-based keys are 32 bytes, so sending them every
   time costs almost nothing and avoids registration (about 4M gas for an expanded ML-DSA key).
2. 200 + 1,952 + 3,309 = 5,461 bytes; 5,120 × 5,461 ≈ 28.0 MB; 23.3 × 5,461 × 8 ≈ 1.02 Mbit/s. It exceeds
   4,096 bytes, so Geth would announce it, not push it.
3. A transaction up to 32 KiB uses one slot, and the pool holds 5,120 slots, so the worst case (5,120 × 32 KiB =
   160 MiB) was planned for already. What changes is the average memory of honest traffic (1.4 MB to about 41 MB)
   and the number of round trips needed to fetch it.
4. Pushed proofs cost about 12.6 Mbit/s; one raw copy per transaction costs 7,972 × 8 bits, so the break-even is
   about 197 tx/s, eight times today. At today's rate EIP-8288 saves block space (about 1,020 instead of 115
   transfers per 60M block) and makes privacy proofs includable; it costs pool bandwidth.
5. The break-even is proof size ÷ bytes saved per signature: 262,144 / 2,560 ≈ 102 for the EIP's 2-3 kB
   signatures, but 262,144 / 7,676 ≈ 34 for the 7,740-byte instance (7,772 bytes of key and signature minus the
   96-byte triple).
6. Proving: a 2→1 fold takes 871 ms, so a 1,000 ms fold has room for the node's own aggregate and one peer's, and
   nearly all folds stop early; privacy witnesses each cost a nested proof. The limit is proving time per interval,
   not bandwidth, so ten times faster uplinks also fell behind in simulation.
7. A pool must know every dependency before it accepts a transaction and be sure execution cannot add unproven ones;
   a static list also lets it validate dependencies in parallel with EVM execution and avoids reverted-dependency
   cases.
8. By announcing a proof that claims to cover Alice's transaction and never serving it. Nodes that skip the raw
   fetch because a covering proof was announced wait until their request times out. Kiraly's design drops the
   announcer after a timeout, but adversaries were not tested.
9. If no contract can read the proof, a block can drop it and carry an aggregate proof instead without changing any
   execution result; code sees only the claim, through `HASCLAIM`. A contract verifier reads its proof as input, so
   that proof (like an `ARBITRARY` entry of the November text) cannot leave the transaction.
10. EIP-8425's `RECOVER` frame carries 222,760 bytes, over Geth's 131,072-byte transaction limit, and its
    calldata floor of 14,256,640 gas nearly fills the 16,777,216-gas transaction cap. A port of the proof to leanVM,
    entering through EIP-8288's `LEANSTARK_SCHEME`, would let it travel in a wrapper and leave the block as a
    96-byte reference.

## Terms introduced

- **Account abstraction** - a design in which an account defines in its own code what counts as a valid
  authorisation, instead of the protocol fixing one signature scheme.
- **Frame transaction** - the EIP-8141 transaction type `0x06`, a list of frames (`PROOF`, `VERIFY`, `SENDER`,
  `DEFAULT`) that run in order, scheduled for Hegotá.
- **Frame mode** - the field of an EIP-8141 frame that says whether it validates (`VERIFY`, 1), acts for the sender
  (`SENDER`, 2), runs normally (`DEFAULT`, 0), proves a claim (`PROOF`, 3, since 5 December 2026) or, under EIP-8288,
  declares dependencies (`DEP_VERIFY_FRAME_MODE` = 5, 4 before 5 December 2026).
- **Proof frame** - an EIP-8141 frame of mode `PROOF` that asserts a claim `(verifier, key, msg)` and carries the
  proof, which only its verifier reads; proof frames precede all other frames.
- **Claim** - the statement `(verifier, key, msg)` of a proof frame: the verifier attests that `key` authorises `msg`;
  a zero `msg` stands for the transaction's signature hash.
- **Protocol verifier** - a reserved claim-only address whose verification every client runs natively; EIP-8141
  defines `SECP256K1_VERIFIER`, `P256_VERIFIER` and `LEANSPHINCS_VERIFIER` (13,200 gas).
- **`HASCLAIM`** - the EIP-8141 opcode `0xb4` (3 gas) that tests whether the transaction proved a given claim.
- **Pure context** - the restricted execution of a contract verifier in a proof frame: it sees only its input and gas
  limit and may call only precompiles, so its result cannot change with state.
- **Signature list** - the `[scheme, signer, msg, signature]` list of EIP-8141 before 5 December 2026, with numbered
  schemes (`ARBITRARY`, `SECP256K1`, `P256`, proposed `LEANSPHINCS`); replaced by proof frames.
- **`ARBITRARY` signature** - a signature-list entry of the pre-December EIP-8141 that the protocol did not check;
  the account's code read it with `SIGDATACOPY`, so it could never be aggregated.
- **Set-key** - a proposal (EIPs pull request #12803) by which an EOA stores a key ID and a 23-byte default-code
  indicator, so the protocol's default code authenticates it with a new key instead of ECDSA.
- **Validation prefix** - the frames of a frame transaction up to the account's approval; the public mempool bounds
  its cost with `MAX_VERIFY_GAS`.
- **leanSPHINCS** - Ethereum's stateless hash-based signature on Keccak-256 for accounts, 32-byte public key,
  7,740-byte signature; a protocol verifier of EIP-8141 since 5 December 2026.
- **Signature lifetime** - the maximum number of signatures a stateless hash-based key is parameterised for, such as
  2^24 or 2^30.
- **Dependency** - in EIP-8288, a 96-byte `(scheme, data_hash, verification_key_hash)` triple that a transaction
  declares and that the block's recursive STARK must prove valid.
- **Recursive STARK** - a STARK that can verify other STARKs of the same program inside itself, so that proofs can be
  merged without growing.
- **Wrapper object** - the EIP-8288 mempool message `[transactions, mode, content]`: mode 0 with direct proofs from
  users, mode 1 with one recursive STARK from nodes.
- **Aggregation interval** - the period after which an EIP-8288 mempool node folds what it holds into a new proof;
  `AGGREGATION_INTERVAL = 1000` ms in the draft.
- **Proving network** - Kiraly's name for a mempool in which nodes merge proofs and forward the result instead of
  forwarding what they receive.
- **Coverage** - the set of transactions a recursive proof proves valid.
- **Quantum freeze** - in EIP-8425, the time after which transactions with protocol-validated secp256k1 signatures
  are rejected and `ecRecover` is removed.
- **Proof of seed** - a zero-knowledge proof that the sender knows the hash preimage, such as a BIP-32 seed, behind an
  exposed ECDSA key, used for recovery.
- **sig.golf** - a planned competition, run in the leanEthereum organisation, that ranks proved-secure stateless
  signature schemes by signature bytes times worst-case verification work.

## Sources and further reading

Primary sources:

- EIP-8141, Frame Transaction - https://eips.ethereum.org/EIPS/eip-8141 - transaction format, proof frames,
  protocol verifiers, gas formulas, transaction hash, mempool validation rules (copy of 7 December 2026, EIPs commit
  `b7d5b74`: `sources/raw/update-2026-12/ecosystem/eip-8141-2026-12-07.md`; the November text with the signature
  list: `sources/raw/pq-transport/eips/eip-8141.md`).
- EIPs pull request #12714 (proof frames, merged 2026-12-05 as commit `7188434`) -
  https://github.com/ethereum/EIPs/pull/12714 - the change from the signature list to proof frames.
- EIP-8288, In-mempool signature and proof aggregation - https://eips.ethereum.org/EIPS/eip-8288 - dependency frames,
  block proof, wrappers, fold order, FOCIL extension, DoS limits.
- EIPs pull request #12616 (leanSPHINCS in EIP-8141's signature list, open) -
  https://github.com/ethereum/EIPs/pull/12616
  - the earlier 12,600-gas derivation.
- EIPs pull request #12672 (EIP-8504, proof frames for leanSPHINCS signatures, open) -
  https://github.com/ethereum/EIPs/pull/12672 - the segregated-witness alternative (A1).
- EIPs pull request #12803 (set-key, open) - https://github.com/ethereum/EIPs/pull/12803 - key replacement inside
  EIP-8141.
- EIPs pull request #12423 (EIP-8437, eth/75 proof wrapper propagation; opened as eth/73, merged 2026-11-23) -
  https://github.com/ethereum/EIPs/pull/12423 - the proposed wire messages.
- EIPs pull request #12551 (EIP-8512, eth/74 dependency proof exchange; opened as EIP-8498, merged 2026-11-23) -
  https://github.com/ethereum/EIPs/pull/12551 - the block-proof messages.
- EIPs pull requests #12590 and #12595 (EIP-8288 updates) - https://github.com/ethereum/EIPs/pull/12590 and
  https://github.com/ethereum/EIPs/pull/12595 - wrapper splitting, dependency caps, proof reuse.
- EIP-8355, Precompiles for ML-DSA Verification - `sources/raw/pq-transport/eips/eip-8355.md` - ML-DSA sizes and the
  case for lattice verification.
- EIP-8052 (Falcon) and EIP-8051 (ML-DSA) precompile drafts - `sources/raw/pq-transport/eips/` - earlier lattice
  proposals and their sizes.
- EIP-8425, Quantum Freeze and Account Recovery - EIPs clone, `git -C sources/_clones/EIPs show
  upd-new:EIPS/eip-8425.md` (state of 29 November 2026: seed-proof recovery only; the September text:
  `sources/raw/pq-transport/eips/eip-8425.md`).
- EIP-8151 and EIP-7702 - `sources/raw/pq-transport/eips/` - the EOA migration path.
- leanEthereum `sig.golf-dev` README - `sources/_clones/lean/sig.golf-dev/README.md` - competition rules and status.

Forum posts and calls:

- LambdaClass (ilitteri), "Paths to post-quantum execution in Hegotá: an experimental comparison" -
  https://ethresear.ch/t/26304 (2026-11-27), report at https://github.com/lambdaclass/pq-hegota-comparison - four
  designs for leanSPHINCS in frame transactions, measured in one client: bytes, block capacity, proving time.
- Jihoon Song, "FOCIL and Ethereum's PQ transition" - https://ethresear.ch/t/26292 (2026-11-25) - inclusion-list
  bandwidth with post-quantum signatures and proofs.
- CPerezz, "A plausible, much faster path towards PQ-EL key rotation exists" - https://ethresear.ch/t/26356
  (2026-12-06) - set-key against `SETCODEFROM`.
- VanshSahay, "In-place account migration leaves ECDSA authority alive" - https://ethresear.ch/t/26358 (2026-12-06)
  - the permit measurement.
- bernalli, "A standalone SLH-DSA verifier and a dormant post-quantum reserve" - https://ethresear.ch/t/26347
  (2026-12-05) - the gas of an SLH-DSA verifier in Solidity.
- Csaba Kiraly, "EIP-8288: the networking side of recursive aggregation" - https://ethresear.ch/t/26263 - the
  simulation behind Section 39.6; read it for the five transport designs and the four questions for the EIPs.
- Simulator - https://github.com/cskiraly/stark-mempool-sim/tree/netsim/v2 - to rerun those experiments.
- Vitalik Buterin, "Recursive-STARK-based bandwidth-efficient mempool" - https://ethresear.ch/t/23838 - the original
  idea and the constant-overhead argument.
- Vitalik Buterin, "How to hard-fork to save most users' funds in a quantum emergency" -
  https://ethresear.ch/t/18901 - the proof-of-seed recovery fork.
- "Post quantum TXs in The Verge" - https://ethresear.ch/t/21763 - detached signatures.
- "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers" - https://ethresear.ch/t/26003 - the case for
  lattices.
- PQTS breakout calls #1-#18 (2026-02-04 to 2026-11-11), forkcast digests - `sources/raw/pq-transport/calls/
  forkcast_pqts_tldr_digest.md` - the decision sequence of Section 39.2.3 and the lifetime debate.
- ACDE #244 (2026-08-27) and #247 (2026-10-08), forkcast artifacts - `sources/_clones/ethereum_forkcast/public/
  artifacts/acde/` - the scheduling of EIP-8141 and the decline of EIP-8355.
- ACDE #250 (2026-12-03), call record `acde/2026-12-03_250` in `sources/_clones/pm` (`.github/ACDbot/artifacts/`) -
  FOCIL withdrawn as headliner, the minimal Hegotá scope, EIP-8151 and `SETCODEFROM`, leanSPHINCS parameters.

