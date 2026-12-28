# Chapter 39. Post-quantum transactions and the execution-layer network

> **In one paragraph.** Every transaction on Ethereum carries a 65-byte ECDSA signature, and every rule of the
> transaction pool was tuned for objects of a few hundred bytes. A post-quantum signature is ten to a hundred times
> larger. This chapter follows those bytes through the execution-layer network. We compare the candidate signature
> schemes, explain how accounts can switch schemes through frame transactions, and redo the pool arithmetic for each
> candidate: bytes per transaction, pool memory, gossip upload per node, block size. Then we study the proposed
> answer, EIP-8288: aggregate the signatures into one proof while the transactions travel. The last part follows one
> leanSPHINCS key through its life in a wallet: from the recovery phrase, through a limited number of signatures, to
> its replacement. You will be able to say what a post-quantum transfer costs, what the aggregation proof costs in
> upload, proving time and delay, what a wallet must count, and what remains open.

**You need:** Chapter 10 (The `eth` protocol), Chapter 11 (Transactions and blobs in the pool), Chapter 25 (The
quantum threat), Chapter 26 (Hash-based signatures), Chapter 27 (Aggregation without BLS).
**You will meet again:** Chapter 40 (Data availability after KZG), Chapter 41 (Migration), Chapter 42 (The decision
catalogue), Chapter 43 (Open problems).

## 39.1 The problem: a 65-byte field becomes a 7-kilobyte field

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
exposed "at rest" for as long as it holds funds. The replacement signature that the execution-layer community chose in
2026, **leanSPHINCS**, is 6,772 bytes long, about 104 times the ECDSA signature. This is the state of 23
December 2026. Two texts fix the size: the scheme's own repository, `ethereum/lean-sphincs`, and the frame-transaction
EIP, which pins a commit of that repository (Section 39.3.2). The scheme is under audit and may still change. Until 7
December its draft had 7,740-byte signatures, and some measurements in this chapter were made with that size; the text
says so each time.

Chapters 10 and 11 showed how the pool moves transactions, and nearly every rule there contains a size:

- Geth pushes a transaction in full to ⌈√peers⌉ peers only if it is at most 4,096 bytes (`txMaxBroadcastSize`);
  larger transactions are only announced, and each peer fetches them.
- A fetch request asks for at most 256 transactions or 128 KiB (`maxTxRetrievals`, `maxTxRetrievalSize`).
- Geth's legacy pool counts space in slots of 32 KiB (`txSlotSize`), holds 4,096 + 1,024 slots (`GlobalSlots`) and
  refuses any transaction over 128 KiB (`txMaxSize`).
- The calldata floor of EIP-7976 charges 64 gas per byte of transaction data in the worst case. For the bytes of a
  leanSPHINCS signature EIP-8141 lowered this price to 48 gas on 19 December 2026 (Section 39.4.3).

So three questions arrive together, and they are the plan of this chapter:

1. **Which signature?** What are the candidates, and how many bytes does each put on the wire? (Section 39.2)
2. **How do accounts switch?** An account is bound to its ECDSA key today. What lets it change scheme without a new
   transaction type for every scheme? (Section 39.3)
3. **What does the network carry?** With each candidate, what happens to pool memory, gossip upload, propagation
   delay and block size (Section 39.4)? And if the answer is "too much", what does the proposed repair, in-mempool
   aggregation, cost in turn (Sections 39.5 and 39.6)?

Two more sections follow: what happens to keys that are already exposed (Section 39.7), and how a leanSPHINCS key
lives in a wallet (Section 39.8). The second one explains the reasons for the parameters, the way from a recovery
phrase to a key, the limit on signatures, and what a wallet does when the limit comes near.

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
(about 20 KB stored on chain) costs about 4M gas (transaction-signature call PQTS #14, 2026-09-02). Hash-based schemes
avoid the dilemma: their public keys have 32 to 64 bytes, 40 for leanSPHINCS, so a key can travel in every transaction
for almost nothing. It is also cheap to store: a leanSPHINCS key with its label fits in two 32-byte storage slots
(Section 39.3.2).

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
| SLH-DSA-128s | stateless hash | 32 | 7,856 | 230,000 gas as precompile (base price in the draft, not yet benchmarked); 145,000-155,000 gas in EVM for the 2^24-signature variant SLH-DSA-SHA2-128-24 | FIPS 205, Table 2; EIP-8538 (Draft); EIPs PR #12644 |
| leanSPHINCS (state of 23 December 2026) | stateless hash, Keccak | 40 | 6,772 | 23,500 gas native (`LEANSPHINCS_VERIFIER`) | EIP-8141; `ethereum/lean-sphincs` |
| FORS ephemeral keys | few-time hash | - | about 2,400 | about 35,000 gas | PQTS #9 |
| WOTS ephemeral keys | one-time hash | - | 460 | 93,000 gas | PQTS #7 |

Three remarks make the table readable.

First, the leanSPHINCS gas figure is derived, not measured. The unit of work is one call of the permutation
Keccak-f[1600], the core of Keccak-256 (Chapter 45). EIP-8141 counts the calls of a full verification and charges each
of them 25.5 gas. That is the rate at which the `KECCAK256` opcode hashes long inputs: 6 gas per 32-byte word, and 136
bytes per permutation.

```text
message digest                                    1
FORS, the few-time signature                    190
WOTS+C, three one-time signatures               699
Merkle paths of the three layers                 30
                                              -----
permutations per verification                   920

136 / 32 × 6 gas                     = 25.5 gas per permutation
920 × 25.5 gas                       = 23,460 gas, rounded up to 23,500
```

Section 26.11.2 explains the four parts and their counts. The EIP leaves out the 30 gas that the opcode charges per
call, and it warns: "This is not a native client benchmark." One set of timings supports the price. Its author
compared leanSPHINCS with `ECRECOVER` (3,000 gas) on several processors and found 21,800 to 26,500 gas with the best
Keccak library for each machine, and up to 42,800 with others (andreolf, ethereum-magicians.org topic 30776, December
2026).

Second, the size of the signature moved several times before it reached 6,772 bytes, and the measurements that we
quote were made on the way. Kiraly's simulations (Section 39.6) used 2,560 and 7,740 bytes. LambdaClass measured
blocks with 7,740 bytes (Section 39.4.3). We keep the original size with each measurement and add our own estimate for
6,772 bytes where it matters. Section 39.8.1 gives the reasons for the present parameters, and Section 26.11.2 the
full history.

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
> - **If we had chosen differently.** With (a) and Falcon, each transaction would carry 666 bytes of signature instead
>   of 6,772, about 10 times less, and Table 39.3 shows that today's pool rules would hardly notice. The ML-DSA camp
>   also had a real argument: cloud key management services and hardware security modules already sign with ML-DSA
>   (EIP-8355 motivation), and a hash-only path "risks non-compliance with HSMs and Web2 infrastructure" (PQTS #10).
>   The price would be a second cryptographic family next to the hash-based consensus layer, younger assumptions, and
>   a lattice verifier inside every zkEVM. With (b), signers would use a standard but slow scheme (6 minutes on the
>   hardware wallet of PQTS #5). Its signature is larger (7,856 bytes) at a lower security level (128 bits against
>   160).
> - **Status.** The leanSPHINCS verifier is part of the EIP-8141 Draft text since 5 December 2026 (**Specified**,
>   Section 39.3.2), and EIP-8141 is Scheduled for Inclusion in Hegotá. The scheme is under audit. Whether the fork
>   also gets a second verifier for users who need a NIST standard is not settled: on 17 December 2026 ACDE #251
>   declined further verifiers by default and left one last discussion for 29 December. Three open pull requests
>   propose such verifiers: ML-DSA-44 (EIPs PR #12902), SLH-DSA (EIP-8562, PR #12945) and the larger classical curves
>   P-384 and P-521 (PR #12955). Section 39.3.3 explains what the call prefers instead.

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
**frame transaction** (`FRAME_TX_TYPE = 0x06`) is a list of calls, called frames, that run in order. We follow the
Draft text as it stands on 23 December 2026 (EIPs commit `3c628d5`). The payload of the transaction is the RLP
serialisation of:

```text
[chain_id, nonce_keys, nonce, sender, frames, fees, blob_versioned_hashes]

nonce_keys = []                                    (reserved, must be empty)
frames = [[mode, flags, target, limits, value, data], ...]   (≤ 64 frames)
limits = [execution, state]
fees   = [max_fee, max_priority_fee_per_gas]
```

A frame has a **mode**: `DEFAULT` (0), `VERIFY` (1), `SENDER` (2) or `PROOF` (3). The `VERIFY` frames decide whether
the account (and a possible separate payer) approves the transaction; the `SENDER` frames then act on behalf of the
account. The account's validation logic is its own code, so an account can change scheme by changing its code. In the
words of the EIP, "accounts are unlinked from their ECDSA keys, allowing native key rotation".

**Claims and proofs.** The `PROOF` frames are the part that matters for this chapter. A **proof frame** asserts a
**claim** `(verifier, key, msg)`: the verifier, which is the frame's `target`, attests that `key` authorises `msg`.
For a signature, `key` names the signer and `msg` is the signed digest. The frame's `data` holds the claim, with two
length bytes in front, and then the proof:

```text
claim = k (1 byte) || m (1 byte) || key (k bytes) || msg (m bytes)
data  = claim || proof

leanSPHINCS   0x28 || 0x28 || key (40) || msg (40) || signature (6,772)
              1 + 1 + 40 + 40 + 6,772 = 6,854 bytes
secp256k1     0x20 || 0x20 || address, padded (32) || msg (32) || v, r, s (65)
              1 + 1 + 32 + 32 + 65    =   131 bytes
```

The lengths `k` and `m` lie between 32 and 64. (`0x28` is 40, `0x20` is 32.) They are part of the claim because the
same bytes could otherwise be cut into a key and a message in two ways. A `msg` of exactly 32 or 40 zero bytes stands
for the transaction's own signature hash of that length, because a transaction cannot contain its own hash.

Three rules make proof frames work:

- **Proof frames come first.** They precede all other frames, so "every claim is verified before any other frame
  executes". If one claim does not hold, the whole transaction is invalid.
- **Code tests claims, it does not read proofs.** The new opcode **`HASCLAIM`** (`0xb4`) takes a verifier and a piece
  of memory that holds a claim. It returns 1 if some proof frame proved exactly this claim. It costs 3 gas plus 3 gas
  per started 32-byte word: 12 gas for the 82 bytes of a leanSPHINCS claim. "No frame can read the `data` of a proof
  frame: only its verifier receives the proof."
- **The verifier is an address.** It is either one of two **protocol verifiers**, reserved "claim-only" addresses that
  every client evaluates natively, or a contract. A contract verifier runs in a **pure context**: it sees only the
  claim, the proof and its gas limit, and may call only precompiles.

Table 39.2 - Protocol verifiers in EIP-8141 (Draft text of 23 December 2026; the addresses are "provisional devnet
assignments").

| Verifier | Address | `key` | `msg` | `proof` | Gas |
|---|---|---|---|---|---|
| `SECP256K1_VERIFIER` | `0x81a1` | signer address, padded to 32 B | 32 B | 65 B (`v ‖ r ‖ s`) | 3,000 |
| `LEANSPHINCS_VERIFIER` | `0x81a3` | public key, 40 B (`PK.seed ‖ PK.root`, 20 B each) | 40 B | 6,772 B | 23,500 |

Beyond its verification, a proof frame for a protocol verifier costs 475 gas per frame plus 100 gas for a warm access:
575 gas in total.

**What Alice signs: 40 bytes of SHAKE256.** The **signature hash** is the message under the signature. A wallet
computes it in three steps:

1. It writes the whole transaction, with every frame, but it leaves the proofs out. The data of each proof frame
   becomes the claim followed by the length of the missing proof (4 bytes, most significant byte first), and the
   frame's `flags` become `0x40` (`ELIDED_FLAG`).
   A signature cannot sign itself, so its bytes must be left out; its length stays in, so nobody can lengthen a proof
   later and make Alice pay for the bytes.
2. It hashes the type byte `0x06` and the RLP of this shortened transaction with **SHAKE256** and takes 40 bytes of
   output, `compute_sig_hash_40(tx)`.
3. For leanSPHINCS all 40 bytes are the message. For secp256k1 the message is the first 32 of them.

Why 40 bytes? Mallory has an attack that never touches the signature scheme. She searches for two transactions with
the same hash, a harmless one and one that empties the account. She asks Alice to sign the first and attaches the
signature to the second. Such a pair is a **collision**, and in a hash of n bits it takes about 2^(n/2) tries (the
birthday bound, Section 2.9):

```text
32-byte hash:  256 bits  ->  about 2^128 tries
40-byte hash:  320 bits  ->  about 2^160 tries
```

A leanSPHINCS signature aims at 160 bits. Over a 32-byte hash the whole construction would be worth only 128 bits,
whatever the signature costs. The loss cannot be repaired afterwards: "Padding or rehashing a 32-byte digest would
preserve every collision in it." So the first hash over the transaction must already give 40 bytes. Keccak-256 stops
at 32. SHAKE256 is the standard function of the same family whose output can have any length (FIPS 202; Section
45.11), so clients "compute it with an existing library rather than reading past the end of a Keccak-256 digest". The
verifier for its part accepts only 40-byte messages. This prevents "a signature over a padded short message from also
proving a different, longer claim".

**Two hashes name one transaction.** The rule matters for the network:

- The **transaction hash** is the first 32 bytes of the signature hash. A wallet knows it before it signs. It does not
  change when a proof is replaced by another valid proof of the same length, or is removed later by an aggregator.
- The **payload hash** is `keccak256(0x06 || payload)` over the exact bytes, proofs included. Nodes must use it
  "wherever they track a frame transaction by hash to decide whether to request, validate, or relay it": in
  announcements, in requests, in the list of what a peer already knows, and in the list of rejected transactions.

The second hash stops a cheap attack. Mallory receives Alice's transaction, changes one byte of the signature and
sends the copy to node A. The copy has the same transaction hash and an invalid proof. If A remembered rejected
transactions by transaction hash, A would then refuse the good version too. With the payload hash the two versions are
two objects: "Rejecting one variant does not reject another."

> **Design decision: a 40-byte signature hash, taken with SHAKE256**
>
> - **The question.** Which hash of the transaction does a 160-bit signature sign? Decided in EIP-8141 on 17 December
>   2026 and presented at ACDE #251 on the same day.
> - **The options.** (a) The 32-byte Keccak-256 hash, as for every transaction type before. (b) The same hash, padded
>   or hashed again to 40 bytes. (c) 40 bytes read from the Keccak-256 sponge, 8 more than the function normally gives
>   (the first version of that day). (d) 40 bytes of SHAKE256.
> - **The choice and the reason.** (d). A collision in the hash moves Alice's signature to another transaction, so the
>   hash needs the strength of the signature: 320 bits of output for 160 bits against collisions. (b) keeps every
>   collision of the 32-byte hash. (c) is as strong as (d), but it is no standard function, and clients would have to
>   change their Keccak code.
> - **If we had chosen differently.** With (a), wallets, libraries and hardware could keep their hash code, and the
>   transaction signature would be worth 128 bits instead of 160 against an attacker who can choose what Alice signs.
>   The cost of (d) is that every program that builds a frame transaction needs a second hash function, and that the
>   hash does not fit in one 32-byte EVM word. That is why code names it by 40 zero bytes.
> - **Status.** Specified (EIP-8141 Draft). A client developer proposes to hash an SSZ tree instead of the RLP bytes;
>   ACDT #108 put this off until hegota-devnet-2.

**Which key belongs to an account.** The protocol has a built-in program for accounts without their own validation
code, the **default code**. It approves a `VERIFY` frame if the transaction proves the account's key over the
signature hash. There are three cases:

1. **An account without code**, such as every ordinary account today. Its key is the pair (`SECP256K1_VERIFIER`, its
   own address).
2. A **keyed account**, added to the EIP on 21 December 2026. Its code is a 23-byte marker, `0xef0101` followed by the
   reserved address `DEFAULT_ACCOUNT` (`0x8141`). The marker means: the ECDSA key is off, and the default code reads
   the key from the account's own storage. From the fixed position `KEY_SLOT` the storage holds the verifier's address
   (20 bytes), the key length (1 byte) and the key. For leanSPHINCS that is 20 + 1 + 40 = 61 bytes, which fits in two
   slots of 32 bytes.
3. **An account with its own wallet code.** The code stores the key where it likes and tests the claim itself. In the
   EIP's example the memory holds `0x2828 || stored_key || 40 zero bytes`, and the code requires
   `HASCLAIM(LEANSPHINCS_VERIFIER, 0, 82)`.

Two properties were written for a future in which signatures leave the transaction:

- No EVM code can read a proof. So a block can later drop the proof and carry an aggregate proof instead, without
  changing what any contract sees: "A proof can therefore move out of the transaction without changing what was signed
  or how the transaction executes, as long as its claim is still proved and its length is retained." This goes back to
  a decision of PQTS #4 (2026-03-18): "Verify frame data aliased from introspection to enable future aggregation". A
  contract verifier's proof is different: validators run the contract on it, so it "cannot leave".
- The gas for the proof bytes is computed from the length alone, and the signature hash fixes the length. The cost of
  a transaction is therefore known before anyone sees the signature. The EIP defines the shortened form only for
  hashing. It does not yet accept a transaction whose proof is missing.

**What a later fork may change.** Since 22 December the EIP lists the parts on which wallets and contracts must not
rely ("Forward Compatibility"). A later fork may add protocol verifiers and signature schemes for the default code,
fill the reserved nonce keys, remove proofs from transactions, change the gas prices and limits, give a meaning to
unused frame modes and flags, and raise the limit of 64 frames. Two of these points are traps for wallet code. A
wallet that inspects the frames before it approves "should reject any mode or flag bit it does not recognize". And a
wallet that looks only at the first 64 frames "could then approve `SENDER` frames it never looked at".

Two open pull requests of 22 December, #13011 and #13013, would move the scheme and its verifier out of EIP-8141 into
EIPs of their own, with the same address, size and price.

Here is Alice's transfer as a frame transaction with a leanSPHINCS signature, field by field. The sizes are the exact
RLP sizes of a transfer of 1 ETH by our count, with the fee and nonce fields of the EIP's own size example.

```mermaid
flowchart TD
    T(["<b>frame transaction</b><br/>type 0x06<br/>EIP-8141, 23 Dec 2026"])
    subgraph head["plain fields"]
        direction LR
        h1["chain_id, nonce,<br/>sender (20 B), fees<br/>49 B"]
    end
    subgraph frames["frames, in order"]
        direction LR
        f0["<b>PROOF frame</b><br/>target: 0x81a3<br/>data: see below<br/>6,889 B"]:::shown
        f1["<b>VERIFY frame</b><br/>target: Alice's account<br/>tests the claim<br/>11 B"]
        f2["<b>SENDER frame</b><br/>target: Bob<br/>value 1 ETH<br/>39 B"]
        f0 ~~~ f1 ~~~ f2
    end
    subgraph pdata["data of the PROOF frame"]
        direction LR
        p0["<b>lengths</b><br/>0x28 0x28<br/>2 B"]
        p1["<b>key</b><br/>leanSPHINCS<br/>public key<br/>40 B"]
        p2["<b>msg</b><br/>zero: sign<br/>the tx hash<br/>40 B"]
        p3["<b>proof</b><br/>signature<br/>6,772 B"]
        p0 ~~~ p1 ~~~ p2 ~~~ p3
    end
    T ~~~ head ~~~ frames ~~~ pdata
    classDef shown stroke-width:4px
```

The picture shows the transaction in three parts: the plain fields, the three frames, and the data of the proof frame
(thick border). The sizes add up as follows:

```text
PROOF frame    data 6,854 + its RLP prefix 3 + target 21
               + mode, flags, limits, value 8 + list prefix 3    = 6,889 B
VERIFY frame                                                          11 B
SENDER frame                                                          39 B
plain fields   type, chain ID, nonce, sender, fees, prefixes          49 B
                                                                  --------
whole transaction                                                  6,988 B
```

The small fields follow fixed rules. In a proof frame, `flags`, `value` and the state limit are 0. Its execution limit
must cover the verifier and the access, 23,500 + 100 = 23,600 gas, and the sender pays the whole limit. The `VERIFY`
frame has `flags = 0x3`, which permits it to approve both execution and payment. Its target is empty, and an empty
target means the sender; with Alice's address written out the frame would have 31 bytes instead of 11. `max_fee` is
the most that Alice pays for the whole transaction, in wei. It is not a price per gas.

Throughout the chapter we write the non-signature part of a transaction as about 200 bytes (265 bytes on average
today, minus the 65-byte ECDSA signature). A leanSPHINCS transfer is then 200 + 40 + 6,772 = **7,012 bytes**. This
working estimate differs from the exact 6,988 bytes by less than 1 %. It is the size we use below. LambdaClass
measured 7,947 bytes for the same kind of transfer in its prototype with the earlier 7,740-byte signature
(ethresear.ch 26304, Section 39.4.3).

### 39.3.3 Validation in the public mempool

A node that relays a frame transaction must first decide that it is valid. This can mean running `VERIFY` frames in
the EVM, so it is a networking question as much as an execution one. A peer that sends transactions whose validation
is expensive and then fails can make every relaying node work for nothing. EIP-8141 therefore restricts what may
travel through the public mempool. The rules concern relay only: a block may contain any valid frame transaction, and
a node may accept others locally or privately, but it "MUST NOT propagate them through the public mempool".

Since 21 December 2026 (EIPs pull request #12991) the public mempool admits one shape. The frames up to the account's
approval, the **validation prefix**, must be, in this order:

1. any number of `PROOF` frames, each for one of the two protocol verifiers;
2. optionally one frame that sets an expiry time;
3. optionally, for a new account, one **deploy frame** that creates the sender's own code (see below);
4. one `VERIFY` frame for the sender's own account, which approves both the execution and the payment.

After the prefix, the `SENDER` frames may do what they like. The gas limits of the prefix may add up to at most
`MAX_VERIFY_GAS = 100_000` of execution gas and `MAX_VERIFY_STATE_GAS = 500_000` of state gas. The price of the
transaction's bytes does not count toward these limits (pull request #12617). Otherwise "a large proof such as a
post-quantum signature could be read as using up the limit by its size alone". A leanSPHINCS proof frame needs 23,600
gas, so a prefix has room for four of them (94,400 gas).

Here is what node A does with Alice's transaction from a keyed account:

1. **Without any state.** A checks the encoding, the chain ID, the static rules and the shape of the prefix. If the
   pool already holds a validated transaction with the same transaction hash, A drops the new one.
2. **Still without state.** A verifies the proofs in order: 920 Keccak permutations for Alice's signature. A failed
   proof ends the check, and A "MUST disconnect" the peer that sent it, because an honest node would have found the
   error too.
3. **With Alice's account.** A checks that the nonce is the account's current nonce and that the balance covers
   `max_fee`.
4. **The approval.** A runs the `VERIFY` frame. For a keyed account this is the default code: read the key from the
   two storage slots, and look for a proven claim with this key over the signature hash. A does not run the `SENDER`
   frame.
5. **Admission.** A keeps at most one pending frame transaction per sender. A replacement needs the same nonce and by
   default 10 % more on both fee fields.
6. **Relay.** A announces the payload hash (Section 39.3.2) to its peers.

A failure in step 3 or 4 is not a reason to disconnect. Alice may have spent her balance in a block that the peer has
not seen yet, so nodes only limit the rate of such failures per peer.

**Self-paying senders.** In EIP-8141 the account that pays may differ from the account that acts: a sponsor or a
**paymaster** can approve the payment. The public mempool no longer relays such transactions. The EIP gives the
reason: "A shared payer can invalidate many senders' transactions by spending its balance." Suppose 5,000 pending
transactions name one sponsor. The sponsor spends its ETH in one cheap transaction, and all 5,000 become invalid at
once, after every node has validated, stored and relayed them. If each sender pays for itself and has one pending
transaction, one balance check per transaction is enough. The consequences for wallets are direct:

- a sponsored transaction (fees paid in a token, for example) must go to a builder or relayer by a private route;
- a new account may create its own code in its first transaction, but only in one narrow form (next paragraph); a
  deployment paid by somebody else needs a private route;
- a wallet that uses its own signature scheme through a contract verifier, or that is a proxy with a `DELEGATECALL`
  during validation, is not relayed publicly either.

**The first transaction of a new account.** Alice can create an address that never had an ECDSA key. The address is a
hash of the code that installs her leanSPHINCS key, so it can receive ETH before any code exists there. Since 24
December 2026 the public pool accepts the transaction that wakes such an account up (EIPs #13028, merged). The deploy
frame calls one fixed contract, the factory of EIP-7997, with a salt and the creation code. A node computes the
resulting address from the frame alone and checks that it is the sender. The nonce must be 0, the account must have no
code yet, and the creation code must follow the rules of a `VERIFY` frame, so nobody can make the result change later.
The prefix with a leanSPHINCS key needs about 64,000 of the 100,000 execution gas and 231,030 of the 500,000 state gas.
Mallory can copy the deploy frame and create the account first. That makes Alice's pending transaction invalid but does
her no harm: the account is hers, and she sends the transaction again without the frame.

So a frame transaction in the public network carries secp256k1 or leanSPHINCS signatures for its validation, and nothing
else. An open pull request (#12644) wants `MAX_VERIFY_GAS` at 300,000, because hash-based verifiers written in
EVM code need 101,000-223,000 gas (SPHINCS- variants 101,000-112,000; SLH-DSA-SHA2-128-24 145,000-155,000; plain
SPHINCS+ with 2^20 signatures 209,000-223,000). A higher limit would not help them as long as contract verifiers are
excluded. The execution-layer call on post-quantum topics of 8 December wants worst-case benchmarks before any
increase.

**Users who need a NIST standard.** Some custodians must keep their keys in certified hardware, and that hardware
implements ML-DSA and SLH-DSA, not leanSPHINCS. At ACDE #251 Mira Belenkiy of Circle said that it "takes 3 to 5 years
to manufacture any new HSM" for a new scheme (17 December 2026, 01:05:37). An HSM is a hardware security module, a
device that signs without giving out the key. Two kinds of help are proposed:

- **More protocol verifiers.** EIP-8562 (open pull request #12945) adds SLH-DSA with SHAKE256 at NIST category 5, in
  two sizes: 29,792 bytes of signature for 215,700 gas, or 49,856 bytes for 447,500 gas. Both exceed
  `MAX_VERIFY_GAS`, so the public mempool would refuse them until its limit rises. The verifiers for ML-DSA-44, P-384
  and P-521 (Section 39.2.3) have the same purpose.
- **One general instruction.** EIP-8563 (open pull request #12961) adds the opcode `KECCAKF1600` (`0x21`): one
  permutation Keccak-f[1600] over 200 bytes of memory for 60 gas. Contracts could then compute SHAKE256 and all other
  functions of the family, which `KECCAK256` cannot do, and verify such signatures with less gas.

The call took the opcode as "default in" and the verifiers as "default DFI", which means declined unless somebody
changes the decision (01:20:49). Neither is final: the last discussion is planned for 29 December, and the opcode is
not Scheduled for Inclusion yet. A contract that uses the opcode is still a contract verifier, so its transactions
need a private route.

> **Design decision: the public mempool relays only self-paying senders**
>
> - **The question.** Which frame transactions may a node gossip, when the payer can be another account than the
>   sender? Decided in the EIP-8141 text on 21 December 2026 (pull request #12991).
> - **The options.** (a) Any payer, with reputation or stake for contracts that pay for many (the ERC-7562 rules of
>   ERC-4337 bundlers). (b) The rule of early December: a standard "canonical paymaster" whose balance nodes reserve,
>   and at most one pending transaction for any other paymaster. (c) Only senders that approve and pay for themselves,
>   one pending transaction each, with proofs from protocol verifiers only.
> - **The choice and the reason.** (c). A shared payer lets one change of state invalidate many pending transactions.
>   "Requiring the sender to pay and admitting only one transaction per sender makes a single balance check
>   sufficient. Restricting proofs to protocol verifiers lets nodes check them before reading any account state."
> - **If we had chosen differently.** With (b), users without ETH could send through the public pool, but every node
>   would need the paymaster code, its balance reservations and a second set of rules. With (a), nodes would keep
>   reputation tables, as ERC-4337 bundlers do. The price of (c): sponsored transactions and new signature schemes
>   depend on private routes, which are less resistant to censorship.
> - **Status.** Specified (EIP-8141 Draft since 21 December 2026).

Proof frames cover two cases in one design: the `LEANSPHINCS_VERIFIER`, whose proofs can be aggregated later, or any
contract verifier in the pure context, whose proof the EIP says "cannot leave while validators execute the contract".
Other designs for the same job had been built and measured before the merge.

> **Design decision: how post-quantum signatures enter EIP-8141**
>
> - **The question.** How does a frame transaction declare a post-quantum signature, and where do its 7 kilobytes
>   travel? Open from the leanSPHINCS pull request of 4 November 2026 until the merge of PR #12714 on 5 December 2026.
> - **The options.** (A1) EIP-8504 (PR #12672): a non-executable frame with EIP-8288's 96-byte dependency triples; the
>   signature travels beside the transaction (a segregated witness). (A2) Inline proof frames: claim and proof inside
>   the transaction, the verifier named by its address. (A3) The November signature list, extended for leanSPHINCS,
>   with a separate witness (a note by Toni Wahrstätter). (A4) Declarative claims in the transaction body plus a
>   versioned `claim_witnesses` field and `HASCLAIM` (Kevaundray Wedderburn's pull request). LambdaClass implemented
>   all four in one execution client and measured them (ethresear.ch 26304, 2026-11-27).
> - **The choice and the reason.** (A2), merged into the Draft on 5 December 2026. The EIP's rationale: proof frames
>   "provide the same inputs without a second list and also cover bespoke signature schemes and proof systems such as
>   STARKs", and a new scheme "does not change the transaction format". Before the merge, the pull request replaced
>   its own `PROOFPARAM` with `HASCLAIM` and made the protocol verifiers claim-only (commit messages of `7188434`),
>   two features that LambdaClass's table lists for A4. The EIP does not cite the measurement, but in it A2 had the
>   smallest code change in the execution client (+991 / −588 production lines for the first milestone) and needed no
>   consensus-layer or Engine API change.
> - **If we had chosen differently.** Without aggregation the four designs carry about the same bytes: 7,921 to 8,073
>   bytes per transaction between peers, measured with 7,740-byte signatures. So segregating the witness saves no
>   bandwidth. A 200M-gas block held 383 (A1, A3), 385 (A2) or 270 transfers (A4, stopped by its 2 MiB witness limit
>   at 9 % of the block's gas). With one builder proof per block, A1, A3 and A4 reached 3,541, 3,591 and 2,989
>   transfers, but building the block took 7.6-9.3 s. A2 stayed at 385, because its stripped proofs still pay their
>   calldata floor (Section 39.4.3). The segregated designs kept the transaction hash across aggregation, and A2's
>   prototype changed it. The EIP has since repaired this: on 19 December the transaction hash became the signature
>   hash, which contains no proof. A4's versioned container would let the witness format change without another
>   payload change, a property the authors call "worth preserving". All numbers come from prototypes on one client and
>   one machine, each with its own provisional gas schedule; the authors say an independent reproduction is
>   outstanding.
> - **Status.** Specified: EIP-8141 Draft since 5 December 2026, verifier addresses provisional. EIP-8141 is Scheduled
>   for Inclusion in Hegotá; none of the alternatives is scheduled. Still open: the EIP defines the form of a
>   transaction without its proofs for hashing only, "it does not accept it in a transaction", and it sets no lower
>   price for a removed proof. The adaptation of EIP-8288 to proof frames (PR #12787) and EIP-8504 (PR #12672) are
>   open pull requests on 23 December 2026.

### 39.3.4 The migration path for existing accounts

New accounts can start with a post-quantum key. Existing EOAs need a way to turn off their ECDSA key and keep their
address, because balances, approvals and names all point to that address. Since December 2026 the path is part of
EIP-8141 and three smaller EIPs. First the path, on Alice's account; then the pieces and their status.

1. **A new key.** Alice's wallet makes a leanSPHINCS key pair (Section 39.8.2). Nothing on the chain has changed yet.
2. **One transaction with two signatures.** The wallet builds a frame transaction with four frames: a proof with the
   old secp256k1 key, a proof with the new leanSPHINCS key, the `VERIFY` frame, and a `SENDER` frame to the account
   itself. The data of the last frame is the byte `0x01` (the selector of the **set-key operation**), the address of
   the verifier and the new 40-byte key.
3. **The check.** The default code tests that both keys have signed this transaction. The proof of the new key
   prevents an accident: no transaction can install a key that cannot sign, or one with a mistyped byte.
4. **The switch.** The default code writes the 23-byte marker into the account's code and the verifier and key into
   its storage. The account is now a keyed account (Section 39.3.2). From this moment the ECDSA key can send no
   transaction and sign no EIP-7702 delegation for the account on this chain, and nothing can turn it on again.
5. **Afterwards.** Each transaction carries one leanSPHINCS proof. The same four frames, with the current key in the
   first proof, replace the key by the next one.

The price of the switch, by our arithmetic from the EIP's constants (Section 39.4.3 explains the floor):

```text
frames: 164 + 6,889 + 11 + 77 B   = 7,141 B, of which 6,837 B are proofs
floor: 9,000 + 304 × 64 + 6,837 × 48                  = 356,632 gas
new state: (23 B marker + 2 slots × 64 B) × 1,530     = 231,030 gas
                                                        -----------
total                                                 ≈ 588,000 gas
```

A later replacement of the key carries two leanSPHINCS proofs, about 13.9 kB, and creates no new state: about 680,000
gas. These two numbers return in Section 39.8.5.

The pieces and their status on 23 December 2026:

- **EIP-7702** (Final, on mainnet since Pectra) lets an EOA delegate to contract code, but the ECDSA key keeps full
  control: PQTS #10 called it the "7702 revert-to-ECDSA attack vector".
- **EIP-7851** adds the instruction `SETSELFDELEGATE` (`0xA7`). An account that already runs delegated code uses it to
  write the marker `0xef0101 || delegate`: the delegation stays, and the ECDSA key is off. A contract may also use it
  while it is being created. ACDE #251 (17 December) moved the EIP from Declined to Scheduled for Inclusion in Hegotá.
- **The default-code operations of EIP-8141** do the same for accounts without code: the **set-delegate** operation
  (since 10 December) moves an account to a wallet contract, and the **set-key** operation (since 21 December, pull
  request #12975) makes it a keyed account. The idea of set-key came from Toni Wahrstätter's pull request #12803 of 3
  December, which is still open.
- **EIP-8151** changes the precompile `ecRecover`: it returns nothing for an account whose code is anything else than
  empty or an EIP-7702 delegation. Without it, a contract that calls `ecRecover` would still accept the old key.
  ACDE #251 moved it to Scheduled for Inclusion.
- **EIP-8565** (`VOUCH`, created on 17 December) repairs a side effect of EIP-8151. Some contracts, for example a
  multisig with a fixed list of owner addresses, accept only `ecRecover` and cannot be changed. The account's code, or
  the **vouch operation** of the default code, can name one exact ECDSA signature for which `ecRecover` returns the
  address after all. The permission ends with the transaction. ACDT #108 (21 December) added the EIP to the test
  network hegota-devnet-1; it is **Proposed** for the fork.
- **EIP-4758** (`SELFDESTRUCT` only moves the balance) closes a replay hole of frame transactions. Today an account
  that is created and destroyed in one transaction loses its code and its nonce returns to zero, so the same
  transaction could be included again and again. With the EIP nothing is deleted. ACDC #194 (22 December) moved it to
  Scheduled for Inclusion, although at least one application breaks and the analysis goes on.
- **EIP-8298** (`SETCODEFROM`), the main candidate until early December, was declined for Hegotá at ACDE #251.
  **EIP-8476** (a permanent opt-out from delegation), **EIP-8164** (native delegation to an ML-DSA-44 key) and
  **EIP-8130** (Keystore Accounts) remain Drafts outside the fork.

The fork's list, EIP-8081, does not show these decisions yet on 23 December. The update is the open pull request
#12989.

**What breaks.** A **permit** is a signed message by which a token owner lets somebody else move tokens. Many tokens
check it with `ecRecover` alone. A probe of 6-7 December 2026 found that 359 of 406 permit-capable tokens accept an
ECDSA permit from an account that has code (ethresear.ch 26358). That is a hole today, because the old key keeps this
power, and EIP-8151 closes it. The price of closing it was measured on hegota-devnet-0 on 15 December
(ethereum-magicians.org topic 30787): for a migrated payer, permits in the ERC-2612 form and ERC-3009 transfers in
contracts that only use `ecRecover` revert. Paths that ask the account's code through ERC-1271, such as Permit2, still
settle if the wallet answers. A vouch repairs an `ecRecover` path only if the payer's own code or frame runs first in
the same transaction, so a relayer cannot submit such a permit alone. The keyed account has one more gap: it has no
contract code that could answer ERC-1271 calls or accept an ERC-721 token by its receiver function. The client teams
asked for ERC-1271 support in it (ACDE #251), and the text of 21 December does not have it yet.

**Other designs.** Three posts of December 2026 argue for different roads. Babel and Camenisch propose to store the keys
in one protocol **keystore** and to leave the account without code (ethresear.ch 26508). A new account would take its
address from a hash of verifier and key, EIP-7702 delegations would keep working, and `ecRecover` itself would look for
a proven claim. bernalli simulated a migration at the same address that installs two replacement keys and checks four
SLH-DSA signatures. The estimate is 4,112,212 gas before refunds: 4,078,112 measured on a local machine plus the fixed
transaction costs. The code is unaudited, and there is no result from a test network (ethresear.ch 26490). E-SHRINCS
replaces most signatures by small one-time signatures (Section 39.8.4). A related Draft, EIP-8571 ("Minimal Ethereum
Keystore", merged into the EIP repository on 23 December), keeps the keys of all accounts as rows in one shared
contract, so that an account can change its key or its wallet code and keep its address. It is in no fork.

Chapter 41 treats the migration of accounts in full. For the network, all of these converge on one fact: post-quantum
transactions arrive as frame transactions, type `0x06`, with proof frames that the pool must parse and, for protocol
verifiers, verify natively.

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
> - **If we had chosen differently.** With (a), each change of scheme or parameter set would need a fork and a new
>   transaction type, each with its own pool and propagation rules. (The leanSPHINCS set changed three times between
>   7 and 14 December 2026.) With (b), the format would be agile but the account would still be bound to
>   one key. With (d), every post-quantum user would pay for an EVM verifier of 100,000 to 1.2M gas and depend on
>   bundlers outside the public pool. The cost of (e) is complexity: the pool must run EVM code to validate, so it
>   needs the validation budget of Section 39.3.3, and EOAs need extra EIPs to kill their ECDSA keys.
> - **Status.** EIP-8141 is **Scheduled** for Hegotá (Scheduled for Inclusion at ACDE #244; "spec changes remain
>   possible"). It had been dropped as headliner in April (PQTS #6) and came back. EIP-7851 and EIP-8151 are Scheduled
>   for Inclusion since ACDE #251 (17 December 2026). The scheme inside the protocol verifier is not agile: a verifier
>   is bound to one parameter set. The EIP says that a change before activation "requires an explicit specification
>   update". A commenter asked for a new address for every parameter set after activation, because a change in place
>   would lock every account that stores an old key (ethereum-magicians.org topic 30775).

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
| leanSPHINCS | 7,012 | announce | 18 | 35.9 | 1.31 | - |
| SLH-DSA-128s | 8,088 | announce | 16 | 41.4 | 1.51 | - |

The formulas behind each column, shown for the leanSPHINCS row:

```text
tx size        = 200 + 40 (public key) + 6,772 (signature)   = 7,012 B
today's rule   = 7,012 > 4,096                                -> announce only
per fetch      = ⌊131,072 / 7,012⌋                            = 18 tx
pool memory    = 5,120 × 7,012 B                              = 35.9 MB
one copy       = 23.3 tx/s × 7,012 B × 8 bit                  = 1.31 Mbit/s
```

Five observations follow from the table.

**1. Pool memory grows, but the worst case does not.** A pool full of leanSPHINCS transactions holds about 36 MB
instead of 1.4 MB, 26 times more. But Geth counts space in 32 KiB slots, and every row of the table fits in one slot.
The pool's worst case, 5,120 transactions of 32 KiB each (160 MiB), was already planned for. The admission rules that
exist for network reasons (price bump, per-account limits, nonce-gap handling, Chapter 11) work on counts, so the
size of a signature does not change them. (The new transaction type does: a pool keeps one pending frame transaction
per sender and accepts no nonce gap, Section 39.3.3.) What changes is the average memory of a node, and the share of
the worst case that honest traffic uses.

**2. Upload stays small at today's rate.** One copy of each leanSPHINCS transaction costs about 1.3 Mbit/s, which is
6.5 % of the 20 Mbit/s upload of the home node in Lisbon. A simulation by Csaba Kiraly (ethresear.ch 26263,
2026-11-18) checks the formula: at 15 tx/s with announce-and-fetch, nodes other than the builder uploaded 0.39-0.40
Mbit/s with 2,560-byte signatures and 0.99-1.01 Mbit/s with 7,740-byte signatures. For the larger size (7,972 bytes
per transaction with the 32-byte key of that design) our formula gives 15 × 7,972 × 8 = 0.96 Mbit/s; the small
difference is the body size and announcement traffic. With today's 6,772 bytes it gives 0.84 Mbit/s. Kiraly's summary:
"Post-quantum signatures alone don't force this on the network ... today's mempool can carry today's load with them."

**3. The push threshold sorts the schemes by accident.** Every lattice row is below 4,096 bytes, so today's rule would
push those transactions to 8 peers and multiply their upload by about 8: up to 5.9 Mbit/s for ML-DSA-44 with the key
in the transaction. Every hash-based row is above 4,096 bytes and would be announced and fetched. The threshold was
set in 2023 for blob transactions (Chapter 10); nobody chose it for post-quantum signatures. Kiraly expects clients
"to retune the limit for post-quantum signatures and fetch transactions at either size, at a cost of one copy per
node".

**4. Announce-and-fetch costs time.** A fetched transaction waits for the announcement, then 500 ms
(`txArriveTimeout`, the time a node waits for a direct push before it requests), then a round trip. In Kiraly's runs
with Geth's rules, 2,560-byte signatures were pushed and waited 6.5-7.7 s for inclusion; 7,740-byte signatures were
announced, as 6,772-byte ones would be, and waited 8.5-9.4 s on 100 nodes and 11.1-11.7 s on 10,000 nodes, against an
ideal of 6 s (half a 12 s slot). The model has 6 peers per node, which puts more hops between a transaction and the
builder than 50 peers would, so the absolute values are high; the difference between push and fetch is the point.

**5. Fetch batches shrink.** A 128 KiB request holds 18 leanSPHINCS transactions instead of 256 small ones. After a
burst of announcements, a node needs about 14 times more requests to catch up, and each request is a round trip to one
peer (Chapter 10).

> **Example.** Alice's leanSPHINCS transfer (7,012 bytes) leaves her wallet at t = 0 s in slot N and reaches node A. A
> validates it in the order of Section 39.3.3: static checks, then the signature (920 Keccak permutations, well under
> a millisecond), then nonce and balance, then the `VERIFY` frame. Because 7,012 > 4,096, A announces the payload
> hash, type and size to all its peers. Peer C receives the announcement, waits up to 500 ms in case someone pushes
> the transaction, then requests it from A: one more round trip of 100-200 ms on the reference network (50-100 ms each
> way), plus 7,012 × 8 / 20,000,000 ≈ 2.8 ms of transmission on A's 20 Mbit/s uplink. Each hop costs about 0.7 s
> instead of about 0.1 s for a pushed transaction. Five hops to the builder cost about 3.5 s.

### 39.4.3 The block

The network is the smaller problem. The block is the larger one, because a transaction pays gas for its bytes.
EIP-8141 computes two amounts and charges the larger one:

- the **standard cost**: base cost, 16 gas per non-zero byte of data (4 per zero byte), and the gas that the frames
  execute;
- the **calldata floor**: base cost plus a higher price per byte, and nothing for execution. The floor exists to bound
  the size of a block. A transaction that is mostly bytes pays it. EIP-7976 sets it at 64 gas per byte, and EIP-8141
  applies it to every byte of every frame.

A signature is mostly bytes, so the floor decides. On 19 December 2026 EIP-8141 gave the proof bytes of its two
protocol verifiers a lower floor price, `PROOF_FLOOR_GAS_PER_BYTE = 48`. The reason: the price of 64 does two jobs. It
"bounds the bytes of a block and also keeps arbitrary data out of calldata", where cheap data would compete with
blobs. A leanSPHINCS signature has one fixed length and must be valid, so nobody can hide other data in it, and only
the first job remains. The lower rate raises the largest possible block by about 3 %. The key and message of the claim
stay at 64 gas per byte, and so does every proof for a contract verifier.

Now Alice's transfer of Section 39.3.2, with the exact frame sizes 6,889 + 11 + 39 = 6,939 bytes, of which 6,772 are
the signature (our arithmetic from the EIP's formula):

```text
floor
  FRAME_TX_INTRINSIC_COST                                9,000
  frame bytes outside the proof   167 B × 64 gas        10,688
  signature                     6,772 B × 48 gas       325,056
                                                       -------
                                                       344,744 gas

standard cost
  base 9,000 + 3 frames × 475 + value transfer 6,000    16,425
  data: claim 832 gas, signature 6,772 × 16 gas        109,184
  proof frame: 23,500 + 100 for the access              23,600
                                                       -------
                                                       149,209 gas
  plus the gas of the VERIFY and SENDER frames (a few thousand)
```

The floor is more than twice the standard cost, so Alice pays about **345,000 gas**, 16 times the 21,000 gas of a
classical transfer. The 23,500 gas of verification disappears under the floor: Alice would pay the same if
verification were free. An analysis of 21 December puts it as a threshold: the verification charge of a leanSPHINCS
proof would start to matter only above 216,704 gas, that is 32 gas per signature byte (andreolf, ethresear.ch 26501).
The same post counts one proof frame and the base cost alone at 334,056 gas, or 179 per 60M-gas block. At the old
uniform price of 64 gas the transfer would cost 453,000 gas.

Two warnings about sources. The rationale of EIP-8141 still says on 23 December that the floor of a simple leanSPHINCS
transfer is "about 290,000" gas, and "about 380,000" at the old rate. These figures fit the 5,646-byte signature of 9
to 14 December. They were not updated for 6,772 bytes. And the test network hegota-devnet-1 still charges a base cost
of 12,000 gas. The new value of 9,000 waits for benchmarks and for hegota-devnet-2 (its specification, 22 December),
so a transfer costs 3,000 gas more there.

So, for leanSPHINCS transfers:

```text
60M gas block  / 344,744 gas = 174 transfers   (174 × 6,988 B ≈ 1.22 MB)
200M gas block / 344,744 gas = 580 transfers   (580 × 6,988 B ≈ 4.05 MB)
```

A measurement of an earlier state supports the method. LambdaClass built the proof-frame design into the ethrex client
and filled 200M-gas blocks with single-signature transfers (ethresear.ch 26304, 2026-11-27). At that time the
signature had 7,740 bytes, all bytes paid 64 gas, and the base cost was 12,000. The fullest block held 385 transfers
at 519,009 gas each, 2.920 MiB (about 3.06 MB) in total. The formula with those constants gives 386:
12,000 + (167 + 7,740) × 64 = 518,048 gas for each. The
other three designs of Section 39.3.3 held 383 (A1, A3) and 270 (A4). The measurement comes from one client on one
machine, with the provisional gas schedule of each design. Their baseline, the same transfer authorised by a secp256k1
signature, cost 26,038 gas, so 7,677 transfers fitted in the block. Nobody has published a measurement with the
constants of 23 December yet, as far as we know.

The median mainnet block that was at least 95 % full carried about 390 transactions over one day of blocks in November
2026 (ethresear.ch 26263). At today's 60M gas limit, post-quantum signatures would cut the number of simple transfers
per block to less than half of that. Glamsterdam raises the limit to 200M on 26 January 2027 (Sepolia runs it since 6
October 2026, Hoodi since 15 December). Then the block would hold about one and a half times as many transfers as a
full block today, and nearly all the extra gas would be spent on carrying signatures. In Kiraly's words: "On chain, a
signature costs more to carry than to check": 23,500 gas to verify against 325,056 gas of data.

The block also grows in bytes. A block of 174 leanSPHINCS transfers is about 1.2 MB of transaction data, against an
average execution payload of 79.0 KiB compressed today, and signatures do not compress. At 200M gas it would be about
4 MB. Both fit under the 10 MiB gossip limit, but every byte must reach every node within the slot's deadlines
(Chapters 16 and 33).

> **Design decision: a lower floor price for the bytes of a protocol proof**
>
> - **The question.** What should one byte of a post-quantum signature cost in a block? Decided in EIP-8141 on 19
>   December 2026 (pull request #12919), after a discussion at ACDE #251.
> - **The options.** (a) 64 gas, as for all calldata since EIP-7976. (b) A lower rate, 48 or 50, for proofs that can
>   carry nothing but a valid signature. (c) No floor for such proofs, only 16 gas per byte and the verification.
> - **The choice and the reason.** (b) with 48 gas. The proof "cannot be padded or chosen freely", so it cannot carry
>   smuggled data, but it still takes space in the block. A simple transfer falls from about 453,000 to about 345,000
>   gas, a quarter less.
> - **If we had chosen differently.** With (a), a 60M-gas block would hold 132 transfers instead of 174. With (c), a
>   transfer would cost about 150,000 gas and the block would hold up to 400 of them, but 60M gas would then buy about
>   2.8 MB of signatures, more than twice the bytes that the floor allows today.
> - **Status.** Specified (EIP-8141 Draft). An EIP that adds another verifier must state its own rate.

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
its own hash. A frame holds 1 to `MAX_DEPENDENCIES_PER_FRAME = 256` triples. Its target is empty, its `flags`,
`value` and state limit are 0, and its execution limit is exactly the sum of the prices of its triples (3,000 gas for
a signature). The account's `VERIFY` frame can read
the triples with `FRAMEDATACOPY` and check that the declared public key is the account's key. The signature itself
is not in the transaction at all.

The idea and the proof frames of EIP-8141 fit together: a triple `(scheme, data_hash, verification_key_hash)` is a
claim `(verifier, msg, key)`, down to the zero message. The field sizes do not fit any more. EIP-8288 has not changed
since 5 December 2026. It still describes a leanSPHINCS key as "`PK.seed` (16 bytes) || `PK.root` (16 bytes)"
and gives each field 32 bytes. EIP-8141 says so itself: "its scheme identifier is not a verifier address and its
32-byte fields cannot hold the 40-byte leanSPHINCS key and message". So EIP-8288 needs a new layout before it can work
with today's signature. A layout with the full claim, for example, would take 20 + 82 = 102 bytes per signature
instead of 96 (our example, not a proposal of the authors). An open pull request of 1 December (#12787) adapts
EIP-8288 to proof frames: "Blocks may strip eligible proofs to `[claim, proof_length]`". It still has the older sizes,
a 64-byte claim and a 7,740-byte proof. The mempool side is in #12784.
We keep the 96 bytes of the draft in the arithmetic below; a few bytes more change no conclusion.

**2. One proof per block.** The block header gains two 32-byte fields: `dependency_proof_hash`, the Keccak-256 hash
of the block's recursive STARK, and `block_deps_hash`. The proof itself travels beside the block, as the field
`dependency_proof` of the execution payload, at most 1 MiB (`MAX_DEPENDENCY_PROOF_BYTES`). `block_deps_hash` is a hash
over the sorted, deduplicated dependencies of all transactions in the block, and the proof must verify against it and
a fixed protocol constant `AGGREGATED_VK` (the verification key of the aggregation program). A block is valid only if
the proof verifies. The circuit "does not understand the structure of transactions or blocks": it sees a flat list of
triples, their witnesses (signatures or STARKs), nested recursive proofs, and a list of discards for transactions that
are no longer valid.

**3. Gas.** A dependency frame costs `LEANSPHINCS_VERIFICATION_GAS = 3,000` per signature triple (or
`LEANSTARK_VERIFICATION_GAS = 30,000` per STARK triple), and each triple also pays `LEANSTARK_VERIFICATION_GAS` for
its share of the block proof. In Kiraly's summary, a transaction "carries a 96-byte reference and pays a fixed
33,000 gas".

**4. Wrappers in the mempool.** Transactions travel inside **wrapper objects**:

```text
wrapper = [transactions, mode, content]
  transactions : frame transactions, or their hashes if already sent
  mode 0       : content = [deps, proofs]           direct proofs (users)
  mode 1       : content = [deps, dependency_proof] one proof for all (nodes)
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

These limits contradict another sentence of the same draft: per interval, a node "broadcasts exactly one wrapper
containing all currently active transactions". If a wrapper holds at most 16 leanSPHINCS dependencies, one node can
forward at most 16 signature transactions per second, fewer than the 23.3 of today's mainnet. So the caps must change
before the scheme can carry today's load (our conclusion). Kiraly's simulation (Section 39.6) runs without them: "We
lift the per-wrapper caps in EIP-8288's text on master."

Figure 39.1 follows Alice's transaction through the scheme.

Figure 39.1 - One transaction through an EIP-8288 mempool

```mermaid
sequenceDiagram
    participant Alice
    participant A as node A
    participant B as node B
    participant Bu as builder
    Alice->>A: mode 0: tx + signature (~7 KB)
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
pays 33,000 gas for it, instead of 325,056 gas for the bytes of the signature. The 30,000 gas for the block proof also
counts in the floor, but few bytes are left: 9,000 + 30,000 + (109 + 11 + 39) × 64 ≈ 49,200 gas. So the floor no longer
decides, and the standard cost counts:

```text
9,000 + 3 × 475 + 6,000 + 33,000 + 96 × 16   ≈ 51,000 gas
                         (before the gas of the VERIFY and SENDER frames)
60M gas block  / 51,000 ≈ 1,180 transfers    (174 without aggregation)
200M gas block / 51,000 ≈ 3,920 transfers    (580 without aggregation)
```

LambdaClass measured the same idea with one proof made by the builder, not by the mempool (ethresear.ch 26304). In
their prototypes of EIP-8504 (A1) and the extended signature list (A3), which take EIP-8288's 30,000-gas declaration
charge, a transfer cost 56,444 and 55,664 gas with the base cost of that time (12,000). A 200M-gas block held 3,541
and 3,591 transfers. That is close to our estimate once the `VERIFY` code and the older base cost are added. But the
builder needed 8.9-9.3 s to prove such a block, which leaves almost nothing of a 12 s slot. The merged proof-frame
design (A2) stayed at 385 transfers, because EIP-8141 keeps charging a stripped proof's bytes through the calldata
floor. Capacity grows with aggregation only if a later EIP prices a stripped proof lower.

The block carries one proof instead of 6,716 extra bytes per transaction (6,812 bytes of key and signature minus the
96-byte triple). How large is the proof? Kiraly's model used 224-262 KiB, and we compute with 256 KiB, as he does. The
leanVM of 23 December makes larger proofs, because its field and its soundness target grew: its README reports 362.0
KiB for 500 leanSPHINCS signatures (Section 39.6.2). The break-even point moves with the proof:

```text
256 KiB:    262,144 B / 6,716 B per transaction ≈ 39 transactions
362.0 KiB:  370,688 B / 6,716 B per transaction ≈ 55 transactions
```

A block with more leanSPHINCS transactions than that is smaller with the proof. With 2,560-byte signatures the
break-even would be 262,144 / 2,560 ≈ 102, which matches the EIP's "about a hundred": the EIP's figure assumes the
"~2-3 kB" signatures of its motivation, not the 6,772 bytes of leanSPHINCS. For 390 transactions the block carries
about 390 × 296 B + 256 KiB ≈ 0.38 MB (0.49 MB with the larger proof) instead of 390 × 7,012 B ≈ 2.7 MB. LambdaClass's
measurements, made with 7,740-byte signatures, show the same picture: at WHIR rate 1/2 the aggregate was smaller than
the raw signatures from 35 signatures upwards, and from 17 at rate 1/16, which costs much longer proving. For a single
signature an aggregated block grew from about 8.6 KB to over 200 KB.

Privacy transactions would gain the most: a 256 KiB user STARK becomes a 96-byte reference that pays 30,000 + 30,000
= 60,000 gas, instead of being impossible to include. In the current EIP text this is still a plan:
`LEANSTARK_SCHEME` is "reserved", and a frame that uses it "is invalid until `get_deps_hash` is defined for it".

### 39.5.5 The wire protocol

EIP-8288 describes wrappers and an algorithm, not messages. Two Draft EIPs add the messages, and open pull requests
change EIP-8288 itself (Chapter 10 lists the versions in full). Each `eth` version extends the one
before.

- **EIP-8437, "eth/75 - Proof Wrapper Propagation"** (PR #12423, opened 2026-10-05 as an `eth/73` draft, moved to
  `eth/75` and merged as a Draft on 2026-11-23): `NewProofWrapperHashes` announces wrappers with mode, length, hash
  and two digests of their coverage; `GetProofWrappers` and `ProofWrappers` fetch them, with a `compact` flag;
  `GetProofWrapperManifests` and `ProofWrapperManifests` fetch only the metadata of their transactions. Canonical
  wrappers are at most 2 MiB. A transaction with a dependency frame travels in wrappers only: a node must not send it
  in `Transactions` or `PooledTransactions`. The five message IDs are `0x18` to `0x1c`, and the EIP calls the version
  and the IDs "provisional".
- **EIP-8512, "eth/74 - Dependency Proof Exchange"** (PR #12551, opened 2026-10-20 under the number EIP-8498, merged
  as EIP-8512 on 2026-11-23) adds `GetDependencyProofs` (`0x16`) and `DependencyProofs` (`0x17`) to fetch the
  block-level proof. It extends `eth/73`, which is EIP-8408's indexed cell requests.
- Updates to EIP-8288 itself were proposed and not merged. **#12595** (closed 25 November) would have let an
  aggregator reuse an existing proof of the same dependencies. **#12590** (closed 1 December) would have let a node
  split its pool across several wrappers, with at most 256 dependencies per wrapper and per block, including at most
  16 STARKs. **#12664**, which batches generic proof dependencies, **#12787**, which adapts EIP-8288 to proof frames,
  and **#12784**, which would reduce EIP-8437 to aggregates only, are open on 23 December 2026.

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
>   carries one proof; inclusion lists (FOCIL) could carry the same proof format; and aggregated validator
>   signatures need almost the same circuit (EIP-8288 rationale: the use case "is almost identical to the consensus
>   layer's use case"). The last argument became weaker on 22 December 2026: the first post-quantum consensus fork,
>   Izar, will not aggregate at all (Section 31.6).
> - **If we had chosen differently.** With (a), a 60M-gas block holds about 174 transfers instead of about 1,180,
>   and privacy proofs do not fit in a transaction at all; but no node has to prove anything, and Kiraly's runs show
>   the pool carries today's signature load at about 1 Mbit/s per node, an order of magnitude below the standing cost
>   of (e) (Section 39.6.1). With (b), blocks are small but every hop still carries every signature, and privacy
>   proofs still cannot travel. With (c), the network change is smallest, but one builder held only 3-9 privacy
>   transactions per second in simulation, and proving power concentrates at builders. With (d), signatures would be
>   smaller, but Ethereum would run a second cryptographic family and its verifiers.
> - **Status.** EIP-8288 is a Draft EIP (**Specified**) and not scheduled for any fork on 23 December 2026. On 15
>   December Vitalik Buterin wrote in the chat of the PQAI community call: "tentative internal plan is to do 8288 in
>   I* and make I* also a really quick single-issue fork that can happen very soon after H*" (00:20:35). I* is the old
>   name of Izar, the fork after Hegotá. One week later ACDC #194 made PQ Orbit the main feature of Izar, and no call
>   has placed EIP-8288 in a fork since. Prototypes exist in ethrex (branch `eip-8288`) and Nethermind; the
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
>   dependencies in parallel with EVM execution and needs no special case for a dependency created and then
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
signature load raw for about 1.3 Mbit/s. Pushed proofs cost more than raw signatures until:

```text
12.6 Mbit/s ÷ (7,012 B × 8 bit per transaction) ≈ 224 transactions per second
```

about ten times today's rate (our arithmetic, 6 peers). Below that rate, aggregation buys block space and privacy
transactions; it does not save bandwidth in the pool.

These numbers use proofs of 256 KiB. The leanVM of 23 December 2026 reports 321.4 KiB for a proof that merges two
others (Section 39.6.2). With that size the same formula gives 15.8 Mbit/s for 6 peers and 21.1 Mbit/s for 8, more
than the home node in Lisbon has. The simulation has not been repeated with the new sizes, so the results below are
those of November.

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
EIP-8437 "should say when a node fetches a proof". The announcement of EIP-8437 carries two digests of coverage, which
"can't tell a node how many new transactions an overlapping proof adds". For that the merged EIP has per-transaction
metadata, which a peer can request for every announced wrapper before it downloads the proof. The rule when to fetch
is still missing.

> **Design decision: push proofs every interval, or announce coverage and fetch**
>
> - **The question.** How do aggregated proofs travel between mempool nodes? Open in November 2026; EIP-8288 describes
>   push, EIP-8437 announce-and-fetch.
> - **The options.** (a) Push one wrapper to every peer every interval (EIP-8288 text). (b) Push to a small fixed
>   number of aggregation peers. (c) Announce wrappers by hash and digests and let peers fetch (EIP-8437). (d)
>   Announce per-transaction coverage and fetch only proofs that the next fold would use (Kiraly's design 4).
> - **The choice and the reason.** None yet. The argument is the triangle of Chapter 5 again. Push minimises delay
>   (7.0-7.4 s mean in Table 39.4) and pays a standing 11-17 Mbit/s. Coverage-based fetching cuts upload to
>   2.4-8 Mbit/s, with a mean delay of 10.3-12.5 s. The fetching of proofs is not the reason: design 3 pushes them
>   and was at most 0.2 s faster. The delay comes from the way the raw transactions travel. When only a quarter of
>   the nodes aggregates, design 4 adds 3.9-5.4 s to design 3.
> - **If we had chosen differently.** If (a) is kept with 50 transaction peers, upload would be 50 × 256 KiB × 8 / 1 s
>   ≈ 105 Mbit/s, impossible for any home node: so (a) cannot survive unchanged. With (d), honest nodes save
>   bandwidth, but a node that skips fetching a raw transaction because someone announced a covering proof can be
>   misled: Kiraly notes that "an announced proof that the node never requests can still hold back the raw fetch",
>   and that the expiry and limits this needs are untested.
> - **Status.** (c) is **Specified**: EIP-8437 was merged as a Draft on 2026-11-23 as `eth/75`, with Kiraly among
>   its authors. Its announcement lists per-transaction metadata for mode 0 wrappers of at most 17 transactions. For
>   every other wrapper, so for every aggregate, a peer requests this list with `GetProofWrapperManifests`.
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

Two other sources bound the prover's speed. The first is the README of leanVM, which reports 500 leanSPHINCS
signatures proven on an M4 Max laptop:

Table 39.5 - 500 leanSPHINCS signatures in one leanVM proof (leanVM README, M4 Max, CPU only).

| State | Signature (B) | Permutations to verify | Proving time | Signatures per second | Proof | Verifying the proof |
|---|---|---|---|---|---|---|
| 7 December 2026 | 7,740 | 515 | 0.723 s | 691 | 282.9 KiB | 6.2 ms |
| 23 December 2026 | 6,772 | 920 | 1.238 s | 404 | 362.0 KiB | 8.3 ms |

Proving became 1.7 times slower for two reasons. Each signature needs 1.8 times as many permutations. And leanVM moved
to a larger field (192 bits) and to 128-bit soundness on 13 December, which makes the proof system itself slower and
its proofs larger. So a prover of this class folds about 400 fresh signatures per second, against 23.3 transactions
per second on today's mainnet. Merging two proofs into one took 0.158 s, gave a proof of 321.4 KiB, and that proof
took 12.3 ms to verify. The proofs still aim at 128 bits, not at the 160 bits of the signatures.

The second source is LambdaClass, with the 7,740-byte signature: about 383-423 signatures per second on a 16-core AMD
Ryzen 9 9950X3D (leanVM commit `92a97c9`). 256 signatures fit a 1 s proving budget, 512 a 2 s budget, and 4,096 took
10.6 s (ethresear.ch 26304). The parameters of the scheme matter as much as the machine: the transaction-signature
call PQTS #16 (2026-09-30) reported about 280 signatures per second with one parameter set and about 20 per second
with the set then used on the testnet, a factor of 14. Proving speed is moving fast, and the interval should be set
against a named machine class. Kiraly's model above has not been recalibrated for either change.

Not every node has to prove. On earlier proving prices, a tenth of the nodes aggregating included at least 96.9 % of
transactions at the loads tried. But once only some nodes prove, a transaction that enters at a non-aggregating node
must travel raw to one that does, and the transport design decides capacity: with a quarter of the nodes aggregating,
privacy capacity ranged from 6 to at least 72 transactions per second depending on the design, against at least 72
for every design when all nodes aggregate (on the small network of 100 nodes, push held only 36-54). The EIP does not
say who aggregates or why: the model "leaves out incentives to aggregate".

### 39.6.3 What a node must still verify

Aggregation does not remove verification; it changes what is verified and where. A mempool node:

- **checks each transaction body** as for any frame transaction: nonce, balance and fees, and the `VERIFY` frames
  within the validation budget of Section 39.3.3;
- **for a mode 0 wrapper**, checks the deps list against the transactions and verifies each signature directly
  (natively, 920 Keccak permutations each) or each user STARK;
- **for a mode 1 wrapper**, checks that the proof's public input equals the hash of the deps list, verifies one
  recursive STARK (9.2 ms in Kiraly's prices; 12.3 ms in the leanVM README of 23 December), and checks the per-wrapper
  limits.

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
> - **If we had chosen differently.** With (a), verification would cost 3,000-13,500 gas instead of 23,500. The gain
>   would be hidden under the calldata floor, and every ML-DSA transaction would still pay about 150,000-300,000 gas
>   for its signature data at 64 gas per byte, and every future zkEVM would have to prove a lattice verifier. With (c)
>   alone, every account pays an EVM verifier of 100,000 gas or more and its bytes can never be aggregated; a Solidity
>   verifier of SLH-DSA-SHA2-128s published on 5 December 2026 needed at least 812,127 gas per call (ethresear.ch
>   26347, unaudited). The honest case for (a): ML-DSA keys already live in cloud key services and hardware security
>   modules, and a precompile would let accounts use them directly (EIP-8355 motivation).
> - **Status.** EIP-8355 **Declined** for Hegotá (ACDE #247, 2026-10-08). EIP-8538 (SLH-DSA-SHA2 precompiles, 230,000
>   to 710,000 gas) is a Draft of December 2026 without a place in a fork. Further protocol verifiers, such as EIP-8562
>   for SLH-DSA, are declined by default until the call of 29 December; for (c), the opcode `KECCAKF1600` is planned by
>   default (Section 39.3.3). Option (d) is in the EIP-8141 Draft since 5 December 2026 (**Specified**). EIP-8288 is a
>   Draft (**Specified**) and not scheduled for any fork (Section 39.5.5).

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
the next block must include (Chapter 16). No scheduled fork contains it. It was the headliner of Hegotá on the
consensus side until its champions withdrew it, and ACDC #193 declined it on 10 December 2026 (Chapter 25 tells the
events behind this turn). The two designs could still meet in a later fork, so the consequences are worth knowing.
Under EIP-8288 an inclusion list becomes `[transactions, deps_hash, dependency_proof]`, and attesters "must validate
all transactions in each FOCIL, and verify their dependencies by verifying the recursive proof in that FOCIL". Three
consequences would follow, and the EIP states only the first:

1. **Inclusion-list members must prove.** Building an inclusion list now means producing a recursive STARK. A
   validator that wants to force a transaction into a block needs a prover, or a mempool node's proof that covers
   exactly the transactions it wants. A validator on a slow machine is in the position of Kiraly's four-core node.
2. **Attesters verify more.** Each inclusion list carries one proof to verify, about 9 ms each at Kiraly's prices.
3. **The bytes do not fit yet.** EIP-7805 allows 8,192 bytes of transactions per inclusion list
   (`MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST`), so a list holds one leanSPHINCS transaction of about 7,000 bytes.
   A forum analysis (ethresear.ch 26292, 2026-11-25) computes that 16 lists, each with a recursive proof, need
   42.88 Mbit/s of download if they must arrive within 1 s, and calls propagation within 3 s "difficult"; it suggests
   enforcing the lists one slot later or halving the committee to 8.

Without FOCIL, a transaction that builders ignore has no protocol rule on its side, with or without aggregation.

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
- **Fill the dependency budget.** An update that was closed on 1 December (#12590) wanted to limit each block to 256
  dependencies including at most 16 STARKs. A block could then include "at most 16 privacy transactions, or 1.3 per
  second". A sender who fills those 16 places with cheap privacy transactions crowds out others; the fee market is the
  only defence, and the cap is a censorship surface of its own.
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

**EIP-8425, "secp256k1 Retirement and Account Recovery"** (Liyi Guo; Draft, created 2026-09-27 as "Quantum Freeze and
Account Recovery", rewritten in November and renamed in December 2026). It prepares the rules in advance. Before the
retirement, owners move to quantum-resistant wallet code at the same address through EIP-7851 (Section 39.3.4). From
`SECP256K1_RETIREMENT_TIME` (still "TBD"), nodes reject every transaction that carries a protocol-validated secp256k1
signature. That covers the older transaction types, EIP-7702 transactions, and frame transactions with a proof frame
for `SECP256K1_VERIFIER`. The `ecRecover` precompile is removed. The time can be scheduled in advance or brought
forward "in an emergency". The motivation is the network's: specifying the response early lets clients "implement,
test and audit it before an emergency". The draft adds that "whether to activate this response, when to do so, or
whether to choose another course remains a separate decision".

Recovery has one path since 27 November 2026: a proof of knowledge of the wallet seed. The earlier draft also allowed
a recovery commitment registered before a certain date; the rewrite removed that path. A recovery is a frame of the
new mode `RECOVER` (`0x08`), the last frame of an EIP-8141 transaction. Its data is exactly 222,728 bytes: a 60-byte
header and a 222,668-byte RISC Zero STARK that proves the BIP-32 derivation from the seed to the account. The frame
then sets the marker `0xef0101` with the address of a wallet, so the account leaves ECDSA in the same step.
Verification costs `SEED_PROOF_GAS` = 2,000,000 gas and took a median of 10.97 ms on an Apple M2 Max; proving one
two-step path took 12 min 13 s and 9.15 GiB. If the danger comes before the proof system is ready, the draft allows a
fork in two parts: first the retirement, later the recovery.

The network consequences are ours to derive; the text discusses only part of them.

- **Recovery transactions are proof-sized.** A `RECOVER` frame of 222,728 bytes is larger than Geth's 128 KiB
  (131,072-byte) transaction limit, so it cannot travel through today's public pool. Its bytes add 222,728 × 64 =
  14,254,592 gas to the calldata floor, which leaves 2,522,624 gas under the 16,777,216-gas transaction cap. Somebody
  must also pay for the transaction and sign for that, after the retirement with leanSPHINCS: 6,772 more signature
  bytes. Together that is about 14.6M gas, so a 60M-gas block holds at most 4 recoveries and a 200M-gas block at most
  13 (our arithmetic). The draft's rationale names a later path: a port to leanVM, where `RECOVER` could require a
  leanSTARK dependency (EIP-8288's `LEANSTARK_SCHEME`); the proof could then be folded like a signature (our reading).
  Earlier provers shown in PQTS #15 (2026-09-16) produced proofs of 1.2 MB to about 1 GB.
- **Migration transactions are themselves exposed.** An account that migrates sends a last ECDSA-signed transaction.
  Chapter 25 explained that an "on-spend" attack, which must break the key while the transaction waits for its block,
  is out of reach of early machines. A paper of 8 December 2026 makes the margin smaller. Its authors, among them
  Craig Gidney and Martin Ekerå, split the work over several machines and do most of it before the key is known. They
  estimate that 13 fast-clock machines with quantum links between them, or 37 with ordinary links, need about 21
  seconds after they see a secp256k1 key (Khattar et al., arXiv 2612.13694). No such machine exists, and 21 seconds
  are still more than one slot, but a transaction that waits two slots would be in danger. The retirement date is the
  day when the assumption stops being needed.
- **The retirement is a flag day for the pool.** At `SECP256K1_RETIREMENT_TIME`, every pending ECDSA transaction
  becomes invalid at once. Pools must drop them; wallets must already have moved to frame transactions.

> **Design decision: prepare freeze and recovery rules in advance**
>
> - **The question.** What should Ethereum do for accounts that have not migrated when a quantum computer appears?
>   Raised in 2024 (ethresear.ch 18901), drafted in September 2026 (EIP-8425), rewritten in November 2026.
> - **The options.** (a) Nothing: unmigrated funds are at risk. (b) An emergency fork designed at the time, with
>   rollback and proof-of-seed recovery. (c) Rules written in advance: a retirement time that can be scheduled or
>   brought forward, plus recovery by a proof of the seed. (d) Rules written in advance with pre-registered recovery
>   commitments, alone or beside the seed proof.
> - **The choice and the reason.** EIP-8425 takes (c). Until 27 November 2026 it offered (d) as a second path; the
>   rewrite kept only the seed proof. Its rationale says that "starting from the seed supports all BIP-39 word lists
>   and passphrases with one circuit"; it gives no reason for dropping the commitments. The retirement also removes
>   `ecRecover`, and the draft warns that "contracts relying on `ecRecover` must handle empty return data".
> - **If we had chosen differently.** With (a), the EF's estimate of about 0.1 % of supply in dormant exposed accounts
>   would be at risk, and so would every slow custodian. With (b), client teams would write, test and ship a fork
>   under attack, and a rollback would undo honest transactions as well. With (d), an owner who registered a
>   commitment could recover without a 222,728-byte proof, but only owners who acted early would be covered. The cost
>   of (c): owners "with only a leaf private key or an extended private key, or whose wallet uses another derivation
>   scheme, must migrate before activation" unless they have another way to spend, and every contract whose only
>   withdrawal path uses `ecRecover` breaks.
> - **Status.** EIP-8425 Draft (**Specified**); `SECP256K1_RETIREMENT_TIME` TBD; not considered for any fork. The seed
>   proof is a RISC Zero STARK with a reference verifier and measured proving times.

## 39.8 The life of a leanSPHINCS key: parameters, wallet and limit

Sections 39.4 to 39.6 followed the signature through the network. This section stays with its owner. An ECDSA key can
sign without end, and a 12-word phrase is enough to restore it. A leanSPHINCS key differs in both points: it may sign
a limited number of times, and its phrase has 24 words. A wallet must know why, must count, and must replace the key
in time.

Two owners serve as examples: Alice, a person with a hardware wallet and a phone, and a custodian that signs 30,000 to
70,000 transactions a day (the numbers of Circle in Section 39.2.3). Chapter 26 explains the mathematics (Sections
26.10 and 26.11.2). From there we need three facts:

- A leanSPHINCS key is a large tree of trees. At the bottom sit many **few-time keys** (FORS keys).
- The signer does not choose the few-time key for a message. A hash of the message chooses it. So the signer needs no
  memory of earlier signatures: the scheme is stateless.
- Each signature opens 17 secret values of its few-time key. Now and then two messages meet at the same few-time key,
  and an attacker then knows more of its secrets. The more signatures a key makes, the more often this happens, and
  the weaker the key becomes. That is the reason for the limit.

### 39.8.1 How the parameters were chosen

**The debate.** The maximum number of signatures for which a key is built is its **signature lifetime**. A longer
lifetime needs a larger tree, so signatures become larger or slower. In October and November 2026 the calls had two
values on the table (PQTS #17 and #18):

- **2^24, about 16.8 million signatures.** Project 11 argued for it with hardware wallets and multi-party signing in
  mind: going to 2^32 "is a make-or-break difference at the MPC layer, and rules out fast SPHINCS-G signing on a
  Ledger Nano S". A custodian would use up such a key in 8 to 18 months, but five exchanges said that a key change is
  "trivially automatable".
- **2^30 or more.** The arguments were simple communication to users, Bitcoin's work with 2^40, and room to lower the
  value later.

Both sides looked for one number for all users. The testnet was told to start "conservatively high (2^30–2^32)", and
no call decided the question.

**The outcome.** It came with the new repository `ethereum/lean-sphincs` in December, and it is lower than both
proposals: **130,687** signatures for a person's key. As we read the sources, three things ended the debate.

1. *One lifetime became two.* The same signature format now serves two kinds of keys, a small one for people and a
   large one for services that sign automatically (33,981,680 signatures). Section 39.8.3 explains them.
2. *Security falls slowly above the limit.* A key that signs ten times more often than allowed loses about 15 to 20 of
   its 160 bits (Section 39.8.6). So the limit could be set near real use, without a large reserve.
3. *Bytes counted more than hashes.* Vitalik Buterin describes the rule of the core developers: "compute is cheapest,
   data bandwidth is medium and permanent storage is most expensive, so we make more tradeoffs to save data at the
   expense of compute" than Zcash does. So the set accepts 920 permutations per verification instead of 515, and saves
   bytes.

The numbers were found with sphincs.art, a public page that computes size, cost and lifetime for a choice of tree
heights and chain lengths. PQTS #17 had already chosen it as the source for the parameters. The size went from 7,740
bytes (16-byte values, 7 December) to 5,646 (18-byte values, 9 December) and to 6,772 (20-byte values, 14 December).
Section 26.11.2 has the full history.

**Why 160 bits.** Buterin gave the reasons on 14 December 2026 (ethereum-magicians.org topic 30775):

- *More than 128*, because of "the need to be really sure about security for a long period of time, in the face of
  great uncertainty about AI cryptanalysis capabilities on hashes". Hardware wallets, bridges and contracts without an
  owner cannot be upgraded later.
- *Not 144.* A change of the 32-byte hash width touches many places in Ethereum, and it is paid once. "Going to 144
  bits is too small, going to 160 bits is a significant gain that is worth it."
- *Not 192.* He names "diminishing returns", and the address format: an address has 20 bytes, and "we don't have a
  nice way" to change that.

The price is known: a signature grows with the square of the security level, (160/128)² ≈ 1.56 times.

**What is still discussed.** A forum proposal of mid-December wants 18 FORS trees instead of 17 and a tree of 16+6+6
levels instead of 20+5+5. The author measured the effects (ethresear.ch 26451). The signature would grow by 180 bytes
(2.7 %), and signing would be slower. In exchange, a full key would be 16 times cheaper to make, and a standard key
would live about twice as long. It was not adopted by 23 December. Zcash (Bonsai, about 2.92 million signatures) and
Bitcoin (the candidate SHRINCS, 2^40 signatures at 128 bits) use other sets of the same family.

A competition was meant to choose the scheme in public. The repository `leanEthereum/sig.golf-dev` scores complete,
proven schemes by **signature bytes times worst-case verification work**, the two quantities that the pool and the
prover pay for. Its rules (32-byte keys, 124 bits of security at 2^20 requests, 100 bits at 2^32) are older than the
decision for 160 bits. In its last state (22 September 2026) admission was closed and the service was not deployed.

### 39.8.2 From the recovery phrase to the key

Alice's wallet shows her a list of words, the **recovery phrase**. Every key of the wallet is computed from it, so the
words on paper are the backup of everything. For today's keys the rules are BIP-39 (phrase to seed) and BIP-32 (seed
to a tree of keys). leanSPHINCS needs a secret of 32 bytes, the seed S for key generation, and a rule that makes the
same S in every wallet. The repository has such a rule since 18 December 2026 (`wallet/key-derivation.md`).

The rule uses one tool, **HMAC-SHA512**: a hash function with a secret key and 64 bytes of output (Section 45.8
explains HMAC). The output is always cut into two halves: k, the secret of this step, and c, the **chain code**, which
is the HMAC key of the next step. Here is the computation with the public test phrase, "abandon" 23 times and then
"art":

1. **Phrase to B.** The wallet runs PBKDF2-HMAC-SHA512 with 2,048 rounds over the phrase and an optional passphrase,
   exactly as BIP-39 says. The result B has 64 bytes.
2. **Root.** I = HMAC-SHA512(key = "leanSPHINCS seed", data = B). The first 32 bytes are k, the last 32 are c.
3. **Five steps down.** For each number i of the path, I = HMAC-SHA512(key = c, data = one zero byte ‖ k ‖ (2^31 + i)
   in 4 bytes, most significant byte first). Again the halves are the new k and c.
4. **The seed.** S is k after the fifth step.
5. **The key.** Key generation turns S and the profile (Section 39.8.3) into the 40-byte public key.

```text
path  m / 44' / 1272979177' / account' / 0' / index'
      here with account 0 and index 0

B              408b285c12383600 ... afb290d399480840     (64 bytes)
root           k = cee7c02f5bdd4a5f...   c = 52e65ac205e56972...
44'            k = 8dad7a730b610b01...
1272979177'    k = b1a10d89e664baa2...
0' (account)   k = 80669c3442812c02...
0' (always 0)  k = 8b938bf88f72f20d...
0' (index)     k = ad9076460962590fbd4e39a378989107
                   97be2eec6f54bbb63e0e3ade003e9b31 = S  (32 bytes)
public key         356e036346283a7a775fce6000660fae57caa28a
                   0eb83c7389e31ed651ff0bd4dd4e9227bbd63004
                   (standard profile, 40 bytes)

index 1 instead of 0:  S = 24d62e53ffc5d114eb1e59cba841cb93...
```

```mermaid
flowchart TD
    P(["<b>recovery phrase</b><br/>24 words, on paper"])
    B["<b>B</b>, 64 bytes<br/>BIP-39"]
    O["<b>old tree</b><br/>HMAC key:<br/>Bitcoin seed<br/>gives ECDSA keys"]
    N["<b>new tree</b><br/>HMAC key:<br/>leanSPHINCS seed"]:::shown
    S0["<b>S, index 0</b><br/>first key<br/>130,687 requests"]
    S1["<b>S, index 1</b><br/>next key<br/>130,687 requests"]
    S2["<b>S, index 2</b><br/>and so on"]
    A["<b>Alice's account</b><br/>stores one public key"]
    P -- "PBKDF2, 2,048 rounds" --> B
    B --> O
    B --> N
    N -- "five steps" --> S0
    N -- "five steps" --> S1
    N -- "five steps" --> S2
    S0 -- "key 0, now" --> A
    S1 -. "key 1, later" .-> A
    classDef shown stroke-width:4px
```

The picture shows what one phrase produces. The same 64 bytes B feed the old tree and the new one (thick border). The
new tree gives as many seeds as the wallet needs, and the account stores the public key of one of them at a time.

We recomputed B and every k with a short program of our own; the public key is the one printed in the repository. The
number 1272979177 is a checksum (CRC-32) of the name "leanSPHINCS". The last number, the index, counts the keys of an
account: 0 for the first key, 1 for its successor.

Each part of the rule has a reason:

- **Only a hash, no elliptic curve.** In BIP-32 a node of the tree also has a public point on the curve, and some
  steps compute a child from the parent's public point. Wallets export such a point as the **extended public key**, so
  that a server can watch all addresses. A quantum computer turns an exported point back into its secret, and then
  computes every key below it. In the new tree no node has a public point.
- **Every step is hardened.** Hardened means: a child is computed from the parent's secret, never from something
  public. The mark ' stands for it, and the 2^31 in the formula encodes it. Somebody who learns one S can compute
  neither its parent nor its siblings.
- **A tree of its own.** The old tree starts from the same B with the HMAC key "Bitcoin seed". The two trees share the
  phrase and nothing else. If all of Alice's old keys were broken, the new ones would stay secret.
- **24 words.** A phrase of 12 words carries 128 bits of randomness, one of 24 words 256 bits. "A shorter phrase caps
  every derived key ... at its own entropy." An attacker would guess the phrase instead of attacking the 160-bit
  signature. A wallet that sees the phrase must refuse any other length. So a user with 12 words needs a new phrase
  before the migration. The account can keep its address, because it only stores a new key (Section 39.3.4).

The document also gives rules that a wallet developer must follow:

- The path has exactly these five levels, all hardened, with 0 at the fourth. Account and index are below 2^31. An
  implementation must refuse any other path, so that no two wallets make different keys from one phrase.
- B and every k and c are as secret as the key. They must not leave the wallet, and no other scheme may use them as a
  key. A further signature scheme must take its own HMAC string and its own number in the path.
- The profile is not part of the path. One S gives a different public key for each profile, so the wallet should store
  the profile next to the index, or try both after a restore (the second half is our conclusion).
- An implementation may refuse a k of 32 zero bytes, as the sign of a derivation that did not run.

On some hardware wallets the operating system holds the phrase and computes S for the app. The document notes two
limits: the app then cannot check the number of words, and nobody has confirmed on a device that such a system accepts
the string "leanSPHINCS seed". The derivation is outside the scope of the audit and of the machine-checked proof.

### 39.8.3 Two profiles and one limit

When a wallet makes the key, it chooses a **profile**. The choice cannot be changed later, and the same S gives a
different public key for each profile.

Table 39.6 - The two profiles of a leanSPHINCS key (`ethereum/lean-sphincs`, 23 December 2026).

| | Standard profile | Automated profile |
|---|---|---|
| Made for | people | services: exchanges, custodians, relayers |
| Branches of the top tree that are built | the first 2^10 = 1,024 | all 2^20 = 1,048,576 |
| Few-time keys below them | 2^20, about 1 million | 2^30, about 1.07 billion |
| **Signing requests per key** | **130,687** | **33,981,680** |
| Key generation | 628,748 permutations | 643,825,664 permutations |
| One signature, average | about 84,883 permutations | about 83,860 permutations |
| Memory for the top tree | about 40 KiB (41,140 bytes) | 40 MiB |
| Public key, signature, verification, gas | 40 B, 6,772 B, 920 permutations, 23,500 | the same |

Both keys have the same shape, a top tree with 20 levels. The standard profile leaves most of the top tree empty: it
builds one part in 1,024. This makes key generation about 1,000 times cheaper. The signer must then take care that
each message lands in the part that exists. It adds a random-looking value R to the hash of the message and counts R
upwards until the hash points to a branch that exists, after 1,024 tries on average. An attacker who wants to forge
must find such an R too. So these 1,024 cheap tries give the key 10 bits of security, and the short signature stays at
160 bits. The price is the limit: there are fewer few-time keys to share the signatures. (In the automated profile the
first R always works.)

How long does a key last? (Our arithmetic.)

```text
key        signatures a day
standard           10        130,687 / 10           ≈ 35.8 years
standard          100        130,687 / 100          ≈  3.6 years
standard       30,000        130,687 / 30,000       ≈  4.4 days
automated      30,000        33,981,680 / 30,000    ≈  3.1 years
automated      70,000        33,981,680 / 70,000    ≈  1.3 years
```

Alice takes a standard key and will probably never reach its limit. The custodian takes an automated key, or several,
and plans a key change every year.

> **Design decision: two key profiles with their own limits, one signature format**
>
> - **The question.** How many signatures should one account key be able to make? Debated in PQTS #17 and #18 (October
>   and November 2026) and settled by the parameters of `ethereum/lean-sphincs` in December 2026.
> - **The options.** (a) One lifetime of 2^24. (b) One lifetime of 2^30 or more. (c) Two profiles, 130,687 and
>   33,981,680, chosen when the key is made. (d) A stateful scheme, or a stateful key with a stateless backup
>   (E-SHRINCS), which has small signatures but must never reuse a one-time key.
> - **The choice and the reason.** (c). Most accounts sign rarely and on weak devices, and a few sign all day on
>   servers. The profile changes only the work of the signer. The verifier, the signature size and the gas are the
>   same, so the protocol needs no second scheme. Security falls slowly above the limit, so a tight limit is
>   acceptable.
> - **If we had chosen differently.** With (b) as one full tree for everybody, a Ledger Nano S Plus would need about
>   31 hours to make a key (Section 39.8.4). Bitcoin's candidate SHRINCS shows the other price of a long life: it
>   allows 2^40 signatures, but it has 128 bits of security, and its signatures are still "only slightly smaller"
>   (ethereum-magicians.org topic 30776). With (d), an everyday signature could have 606 bytes, but two signatures
>   with the same one-time key would let an attacker forge a third after about 2^39 hashes. The price of (c): every
>   wallet must count, and users must learn that a key wears out.
> - **Status.** Specified in the scheme's repository and named in EIP-8141; the audit asks whether the limits fit "the
>   intended use, transaction signing on Ethereum".

### 39.8.4 Signing: what counts, on one device and on several

**What a signature needs.** The signer has S, the stored top tree and the 40-byte message. It derives the start value
of R from a secret and the message, then opens the few-time key and climbs the three layers. It reads no counter, and
the same message always gives the same signature. A crash or a restored backup between two signatures does no harm.
The XMSS keys of validators are different: two signatures with the same leaf let an attacker forge (Section 26.5.5).

**What counts against the limit.** The EIP says: "Every request counts, including repeats and requests that return no
signature." The security proof is made for a number of requests, so the wallet counts what it is asked, not what it
sends. For Alice these are:

- every transaction;
- every replacement of a pending transaction with a higher fee, because its hash is new;
- every signed message outside a transaction: a login, an order, a permit;
- every request for another chain, if the same key controls an account there;
- every repeated request, for example after a lost connection to the hardware wallet, although the signature is the
  same as before.

The chain cannot do the counting. The account's nonce counts the transactions that were included, and nothing else in
this list. The counter is a number in the wallet, and nobody checks it.

**Several devices.** Alice's phone and her hardware wallet hold the same phrase, so they hold the same key. With a
stateful scheme this would be dangerous. Here the devices need no common index, but the limit belongs to the key:
"Devices sharing a key need no per-signature index, but must coordinate their signing budgets." The simplest
coordination is a fixed share. Three devices could take 130,687 / 3 ≈ 43,562 requests each and never talk to each
other. The other way is one key per device in a wallet contract that accepts any of them (both are our examples; no
text prescribes a method).

**How long it takes.** The time is the number of permutations divided by the speed of the device:

```text
                      permutations      making a         one signature
                      per second        standard key
Ledger Nano S Plus       5,800          108 s            14.6 s
Trezor Safe 3           14,400           44 s             5.9 s

example:  628,748 / 5,800 ≈ 108 s      84,883 / 5,800 ≈ 14.6 s
```

The speeds are in the data file of sphincs.art, marked as measured; we did not measure. Kevaundray Wedderburn gave the
same picture at ACDT #107 (14 December): "still around 15 seconds" for a signature and "around 1.8 minutes" for the
key on the Nano S Plus, the slowest device tested. An automated key would take 643,825,664 / 5,800 ≈ 31 hours there
and 40 MiB of memory, so it is made on a server. On one core of an Apple M2 Pro a signature took 29 ms, a standard key
0.21 s and an automated key 218 s (ethresear.ch 26451, the author's measurement).

Fifteen seconds is longer than a slot. If the fee turns out too low, a replacement costs Alice another 15 s at the
device, one more request and 10 % more on both fees. So a wallet with a slow signer should offer a fee with some
reserve (our conclusion).

**An alternative with a small state.** E-SHRINCS (ethereum-magicians.org topic 30740, 12 December 2026) gives an
account two keys: a leanSPHINCS key that never changes, and a small one-time key that is replaced in every
transaction. An everyday transaction then carries 606 bytes for authorisation, and the large signature is only for the
first transaction and for emergencies such as a restored phone. It is a forum proposal with its own transaction path
beside frame transactions (**Proposed**).

### 39.8.5 Replacing the key

A wallet moves to the next key in three situations: the counter comes near the limit, the phrase was restored on a new
device, or somebody may know the old key. For a keyed account (Section 39.3.2) it goes like this:

1. The wallet derives S for the index n + 1 from the same phrase and makes the new key.
2. It builds a frame transaction with two leanSPHINCS proofs, one with key n and one with key n + 1, and a set-key
   frame with the new key.
3. The default code checks both proofs against the same signature hash and overwrites the two storage slots.
4. The wallet waits until the block is final, then signs only with key n + 1. The new counter starts at zero. The
   address, the balances and the approvals stay as they are.

The transaction has about 13.9 kB and costs about 680,000 gas (Section 39.3.4). Spread over 130,687 signatures this is
about 5 gas per signature. An account with its own wallet contract does the same through the contract's code.

**After a restore.** The phrase restores the keys, but not the count. The new device cannot know how often key n has
signed. The rule of the derivation document is simple: "with its next signature the wallet moves to the key of index
n + 1". The change itself still needs one signature with key n, because the account accepts a new key only with a
proof of the current one. One more request on a key of unknown age is acceptable, because security falls slowly. How
does the wallet find n? The account stores its key in full, so the wallet can derive the keys 0, 1, 2 and so on and
compare each with the stored one, for each of the two profiles if it does not know which one it used (our reading of
the two texts). On a slow hardware wallet every try costs the time of a key generation.

**Other chains.** A replacement happens on one chain. If the same key controls accounts on several chains, each needs
its own transaction. And an account whose address was computed from its first key can be created on a further chain
only with that first key, so the wallet must be able to derive all earlier keys. The phrase makes that possible.

**If the key is lost.** There is no second way in: "If the key is lost, the account is lost." The old ECDSA key is off
and does not help.

### 39.8.6 What happens above the limit

Nothing visible happens. Signature number 130,688 verifies like all others: "Neither the verifier nor the protocol
enforces it." The key gets weaker step by step, because the attacker collects more opened secrets from the public
chain:

```text
                       standard           automated
at the limit           159 bits           159 bits             proved
10 times the limit     about 141 bits     about 144 bits       estimate
128 bits are left at   3,875,911          1,818,003,893        estimate
                       30 × the limit     53 × the limit
```

The first line is the theorem of the repository, for a classical attacker in a model where Keccak-f[1600] is a random
permutation (Section 26.11.6 explains the claim). It says nothing about keys above the limit. The second line comes
from a computation in the forum (ethresear.ch 26451), and Buterin's summary has the same size: "if you exceed the
lifetime by an entire 10x, security only drops from ~160 bits to ~144 bits". The third line is the data file of
sphincs.art, "from the best known attack (not proved)".

So a wallet that loses count by some thousands has no emergency. It should replace the key, because the proof no
longer covers it. Other schemes forgive less: one repeated random number in ECDSA reveals the key, and one reused
one-time key of a stateful scheme lets an attacker forge.

### 39.8.7 A signature is not a name for a message

The proof covers **unforgeability**: without Alice's secret nobody can make a new valid signature for her key, not
even a second one for a message that she has signed. People often expect one more property, **message binding**: that
a signature belongs to one message only, even if the signer herself is dishonest. leanSPHINCS does not promise it. The
repository warns that "an attacker can use a collision search to break MBS", message-bound signatures, "with effort
significantly below `2^100`".

What could Mallory do with it? She makes a key pair of her own and searches for two messages for which one and the
same signature is valid. She cannot touch Alice's account. She can fool software that treats the signature as the name
of a message:

- a database that files signed orders under the signature or its hash, because two orders then fall on one entry;
- an auditor who takes the signature as evidence for one text only.

The reverse does not hold either. A signer who does not follow the rule for R can make many valid signatures for one
message, and the verifier cannot tell. So a contract that blocks replays by remembering signatures does not notice
when Mallory repeats her message with a new signature (our reading).

The EIP's rule for accounts is: "Accounts must check the expected key and the full message, not use a signature as an
identifier." EIP-8141 follows it in its own design. The transaction hash covers the claim with key and message and
leaves the signature out (Section 39.3.2), and contracts can only test whole claims. An application should name a
message by a hash of the message.

### 39.8.8 What the limit and the profiles do to the network

- **Transaction size.** Both profiles have the same signature, so every leanSPHINCS transfer has about 7,000 bytes,
  and no node can or must treat them differently.
- **Pool.** The public pool holds one pending frame transaction per sender. Requests that never reach the chain, such
  as replaced transactions, still cost their owner a part of the limit and the network a full propagation.
- **Key changes.** A change costs two signatures in one transaction, 13.9 kB. For Alice it happens every few decades,
  or after a restore. A custodian with one automated key adds one such transaction a year to more than ten million
  others. In normal times the limit adds no measurable load.
- **The migration wave.** Moving an existing account costs one transaction of about 7.2 kB and 356,632 gas of the
  block's execution space (plus state gas, which blocks count separately). A 200M-gas block holds 560 of them:

```text
1 million accounts     1,000,000 / 560 = 1,786 blocks × 12 s ≈ 6 hours
10 million accounts   10,000,000 / 560 = 17,858 blocks × 12 s ≈ 2.5 days
```

These are full blocks with nothing else in them (our arithmetic). The bytes are the same as for ordinary leanSPHINCS
traffic, about 4 MB per block. Real migrations will share the blocks with normal use and will take months; Chapter 41
plans them.

> **Status (23 December 2026).** leanSPHINCS is **Specified** in `ethereum/lean-sphincs` (FORS with 17 trees under a
> hypertree of 20+5+5 levels, 6,772-byte signatures, 920 permutations). The normative text is a Lean program with a
> machine-checked proof of 159 bits for one user. It is "under audit" and "may change for security reasons. Do not use
> in production." EIP-8141 pins commit `27c690a` of the repository; the newest commit that we read is `395169f`, and
> the scheme itself did not change between them. The earlier Ethereum variant SPHINCS- is "now sunset"
> (ethereum-magicians.org topic 30776). The test network hegota-devnet-0 (14 December) runs the 144-bit set.
> Hegota-devnet-1 has the 160-bit set; its launch was planned for 22 to 23 December. If the audit changes the
> parameters, Tables 39.1, 39.3 and 39.6 change with them.

## 39.9 What changes in the post-quantum era

This chapter is itself about the post-quantum era, so this section collects the status of each piece and closes the
loop. Two forks matter. **Hegotá** is the first fork with post-quantum signatures for accounts. It has no date yet;
its specification freeze is planned for 29 December 2026. **Izar**, the fork after it, brings post-quantum votes of
validators (PQ Orbit, Section 31.6) and has no date either. The aggregation of transaction signatures is in neither.

Table 39.7 - Status of the post-quantum transaction pieces (23 December 2026).

| Piece | What it does | Status |
|---|---|---|
| EIP-8141 frame transactions | account abstraction; proof frames and protocol verifiers; proofs hidden from the EVM; 40-byte signature hash | **Scheduled** for Hegotá (ACDE #244, 2026-08-27); the text still changes, spec freeze planned for 2026-12-29 |
| `LEANSPHINCS_VERIFIER` in EIP-8141 | leanSPHINCS as a protocol verifier, 6,772 B, 40-byte key and message, 23,500 gas | in the Draft (**Specified**); hegota-devnet-0 runs the older 144-bit set (**Devnet**), hegota-devnet-1 gets the 160-bit set; open PRs #13011 and #13013 would give scheme and verifier their own EIPs |
| leanSPHINCS as the account scheme | stateless hash-based signatures, 160 bits, two key profiles | **Specified** in `ethereum/lean-sphincs`; under audit |
| Keyed account, set-key and set-delegate in EIP-8141 | an EOA keeps its address and changes from ECDSA to a stored key or a wallet | in the Draft since 2026-12-21 and 2026-12-10 (**Specified**) |
| EIP-7851 + EIP-8151 | the marker that turns ECDSA off; `ecRecover` obeys it | **Scheduled** for Hegotá (ACDE #251, 2026-12-17) |
| EIP-4758 | `SELFDESTRUCT` deletes nothing, so no frame transaction can be replayed after it | **Scheduled** for Hegotá (ACDC #194, 2026-12-22); its effect on applications is still studied |
| EIP-8565 `VOUCH` | one old-style signature at a time for contracts that know only `ecRecover` | in hegota-devnet-1 (ACDT #108, 2026-12-21); **Proposed** |
| EIP-8298 `SETCODEFROM` | earlier migration path | **Declined** for Hegotá (ACDE #251) |
| EIP-8504 (PR #12672) | dependency frame with a segregated witness for leanSPHINCS | open pull request (**Proposed**) |
| Further verifiers: SLH-DSA (EIP-8562, PR #12945), ML-DSA-44 (PR #12902), P-384 and P-521 (PR #12955) | alternatives for users who need NIST standards | open pull requests (**Proposed**); declined by default at ACDE #251, last discussion on 2026-12-29; the ML-DSA precompiles of EIP-8355 were declined on 2026-10-08 |
| EIP-8563 `KECCAKF1600` (PR #12961) | the bare permutation as an opcode, 60 gas; cheaper SHAKE256 in contracts | open pull request (**Proposed**); "default in" for Hegotá at ACDE #251, not Scheduled for Inclusion yet |
| Wallet key derivation | 24 words to a leanSPHINCS seed with HMAC-SHA512 | document in `ethereum/lean-sphincs` since 2026-12-18 (**Specified**), outside the audit |
| EIP-8288 in-mempool aggregation | dependency frames, block proof, wrappers | Draft EIP (**Specified**), still with 32-byte keys; not scheduled for any fork; daisugi testnet v0.3 (**Devnet**) |
| EIP-8512 (eth/74) and EIP-8437 (eth/75) | wire messages for block proofs and wrappers | Draft EIPs merged 2026-11-23 (**Specified**); version numbers and message IDs provisional; open PR #12784 (2026-12-01) would make EIP-8437 an aggregate-only transport |
| EIP-8425 retirement of secp256k1 and recovery | rules for unmigrated accounts; seed-proof recovery only since 2026-11-27 | Draft EIP (**Specified**), activation time TBD |

Return to Alice's transfer. Its signature grows from 65 to 6,772 bytes. The pool can carry that at today's rate for
about 1.3 Mbit/s per node, if clients retune the push threshold. The block can carry it only at about 345,000 gas per
transfer, 174 transfers in a 60M-gas block and 580 in one of 200M. EIP-8288 takes the signature out of the block and
puts a 96-byte reference in its place, and in exchange every mempool node becomes a prover with a standing upload of
8-17 Mbit/s and a proving job every second that a laptop cannot yet do under privacy load. Alice herself gets a new
duty: her wallet counts signatures, and it replaces the key before number 130,687.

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
- The transaction-signature calls chose stateless hash-based signatures in September 2026. leanSPHINCS now has
  6,772-byte signatures and 40-byte keys at 160 bits of security, and it is under audit.
- Frame transactions (EIP-8141, Scheduled for Hegotá) are the migration path: accounts define their own validation.
  Signatures travel in `PROOF` frames, checked by two protocol verifiers (leanSPHINCS: 23,500 gas) or by contract
  verifiers, and no EVM code can read a proof, so that proofs can be aggregated later.
- Alice signs 40 bytes of SHAKE256 over the transaction without its proofs. A 32-byte hash would limit the whole
  construction to 128 bits, because collisions in the hash would then be easier than forgeries.
- An existing account switches in one transaction with two signatures, about 588,000 gas. It becomes a keyed account:
  the address stays, the ECDSA key is off, and the new key is in the account's storage.
- The public mempool relays only transactions whose sender pays for itself and whose proofs belong to a protocol
  verifier. Sponsored transactions need a private route.
- With leanSPHINCS, a transaction grows from about 265 to about 7,010 bytes, a full pool from 1.4 MB to 36 MB, and one
  copy of each transaction at 23.3 tx/s costs about 1.3 Mbit/s of upload per node; Geth's 32 KiB slots mean the pool's
  worst case does not change.
- Today's 4,096-byte push threshold would push lattice-signed transactions to 8 peers and announce hash-signed ones,
  which adds about 0.5 s per hop for the latter; clients are expected to retune it.
- The binding cost without aggregation is the block. Proof bytes pay a floor of 48 gas, other frame bytes 64. A
  leanSPHINCS transfer costs about 345,000 gas, so a 60M-gas block holds 174 of them and a 200M-gas block 580, against
  the 390 transactions of a full 60M-gas block today.
- EIP-8288 replaces each signature in the block with a 96-byte dependency and 33,000 gas, and adds one recursive STARK
  per block. The block is smaller from about 39 transactions upwards with a proof of 256 KiB, and from 55 with the 362
  KiB of the current leanVM. The EIP still assumes 32-byte keys and must be adapted.
- In exchange, every mempool node proves every 1,000 ms and pushes proofs costing peers × proof size ÷ interval, 11-13
  Mbit/s with 6 peers whatever the load; fetching proofs by coverage cuts this to 2.4-8 Mbit/s at more delay.
- Simulation shows the 1,000 ms interval works on a fast prover and fails under privacy load on four laptop cores;
  mean inclusion delay rises from a 6 s ideal to about 8 s, and much more under privacy load or with one builder. The
  proof system has become slower since that simulation.
- EIP-8288 is not scheduled for any fork. Its wire protocol, push degree, interval and prover class are still open,
  and a node can silently leave a transaction out of an aggregate. Inclusion lists (FOCIL), which could force a
  transaction into a block, are declined for Hegotá.
- A leanSPHINCS key may answer 130,687 signing requests (standard profile) or 33,981,680 (automated). The wallet
  counts, nobody checks, and security falls slowly above the limit: about 141 to 144 bits at ten times the limit.
- All keys come from one 24-word phrase by HMAC-SHA512 alone. The phrase does not restore the count, so after a
  restore the wallet moves to the next key.

## Check yourself

1. Why does no post-quantum candidate allow the "send only the signature" format of ECDSA, and what are the two ways
   to deliver the public key? Which one suits hash-based schemes and why?
2. Compute the size, pool memory for 5,120 transactions and one-copy upload at 23.3 tx/s of an ML-DSA-65
   transaction that carries its public key. Would today's Geth push it?
3. Geth's pool counts slots of 32 KiB. Why does that make the worst-case pool memory independent of the signature
   scheme, and what does change?
4. A colleague says: "EIP-8288 saves bandwidth in the mempool." At what transaction rate is that true with 6 push
   peers, proofs of 256 KiB and 7,012-byte transactions, and what does EIP-8288 actually save at today's rate?
5. Why is the EIP's statement that mode 0 concatenation is smaller than a proof "up to about a hundred leanSPHINCS
   signatures" not true for the 6,772-byte signature? Compute the break-even for proofs of 256 KiB and of 362 KiB.
6. A home node with four laptop cores runs an EIP-8288 mempool with the 1,000 ms interval and six peers. What fails
   first under privacy load, and why does a faster uplink not help?
7. Why did the EIP-8288 authors choose a static frame mode rather than an opcode for dependencies?
8. In design 4, how can Mallory delay Alice's transaction without sending any invalid data?
9. Why does it matter for EIP-8288 that no EVM code can read the proof of an EIP-8141 proof frame?
10. Why can a proof-of-seed recovery transaction not travel through today's public pool, and what would let it?
11. leanSPHINCS signs a 40-byte message. Why must a wallet not hash a transaction to 32 bytes and add 8 zero bytes?
12. Alice loses her phone and restores her 24 words on a new one. What does the new wallet know, what does it not
    know, and what happens with her next signature?
13. A custodian signs 50,000 transactions a day. Compute how long a key lasts in each profile. What happens if it
    forgets to change the key?

### Answers

1. ECDSA allows public-key recovery from the signature; lattice and hash-based schemes do not. The key travels in each
   transaction or is stored once in the account's state. Hash-based keys have 32 to 40 bytes, so sending them every
   time costs almost nothing and avoids registration (about 4M gas for an expanded ML-DSA key).
2. 200 + 1,952 + 3,309 = 5,461 bytes; 5,120 × 5,461 ≈ 28.0 MB; 23.3 × 5,461 × 8 ≈ 1.02 Mbit/s. It exceeds 4,096 bytes,
   so Geth would announce it, not push it.
3. A transaction up to 32 KiB uses one slot, and the pool holds 5,120 slots, so the worst case (5,120 × 32 KiB = 160
   MiB) was planned for already. What changes is the average memory of honest traffic (1.4 MB to about 36 MB) and the
   number of round trips needed to fetch it.
4. Pushed proofs cost about 12.6 Mbit/s; one raw copy per transaction costs 7,012 × 8 bits, so the break-even is about
   224 tx/s, about ten times today. At today's rate EIP-8288 saves block space (about 1,180 instead of 174 transfers
   per 60M-gas block) and makes privacy proofs includable; it costs pool bandwidth.
5. The break-even is proof size ÷ bytes saved per signature: 262,144 / 2,560 ≈ 102 for the EIP's 2-3 kB signatures.
   leanSPHINCS saves 6,812 bytes of key and signature minus the 96-byte triple = 6,716 bytes. That gives 262,144 /
   6,716 ≈ 39 for a proof of 256 KiB and 370,688 / 6,716 ≈ 55 for one of 362 KiB.
6. Proving: a 2→1 fold takes 871 ms, so a 1,000 ms fold has room for the node's own aggregate and one peer's, and
   nearly all folds stop early; privacy witnesses each cost a nested proof. The limit is proving time per interval,
   not bandwidth, so ten times faster uplinks also fell behind in simulation.
7. A pool must know every dependency before it accepts a transaction and be sure execution cannot add unproven ones; a
   static list also lets it validate dependencies in parallel with EVM execution and avoids reverted-dependency cases.
8. By announcing a proof that claims to cover Alice's transaction and never serving it. Nodes that skip the raw fetch
   because a covering proof was announced wait until their request times out. Kiraly's design drops the announcer
   after a timeout, but adversaries were not tested.
9. If no contract can read the proof, a block can drop it and carry an aggregate proof instead without changing any
   execution result; code sees only the claim, through `HASCLAIM`. A contract verifier reads its proof as input, so
   that proof cannot leave the transaction.
10. EIP-8425's `RECOVER` frame carries 222,728 bytes, over Geth's 131,072-byte transaction limit, and the 14,254,592
    gas of its bytes nearly fill the 16,777,216-gas transaction cap. A port of the proof to leanVM, entering through
    EIP-8288's `LEANSTARK_SCHEME`, would let it travel in a wrapper and leave the block as a 96-byte reference.
11. Mallory would look for two transactions with the same 32-byte hash, which takes about 2^128 tries. Eight zero
    bytes are the same for both, so the padded messages collide too, and Alice's signature on one is valid for the
    other. The first hash over the transaction must already give 40 bytes, so that a collision takes about 2^160
    tries.
12. It knows all her keys, because each follows from the phrase. By reading the account it finds which key is in use
    (index n). It does not know how many requests key n has answered. So the next signature goes into a key change:
    one proof with key n and one with key n + 1, about 13.9 kB and 680,000 gas. The count of the new key starts at
    zero.
13. Standard: 130,687 / 50,000 ≈ 2.6 days. Automated: 33,981,680 / 50,000 ≈ 680 days, almost two years. If the
    custodian goes on, all its signatures stay valid and nobody warns it. The proven bound no longer applies, and the
    best known attack gets cheaper: about 2^144 work at ten times the limit, 2^128 at 53 times.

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
- **Claim** - the statement `(verifier, key, msg)` of a proof frame, with two length bytes in front: the verifier
  attests that `key` authorises `msg`; a `msg` of 32 or 40 zero bytes stands for the transaction's signature hash.
- **Signature hash** - the hash that the signers of a frame transaction sign: 40 bytes of SHAKE256 over the
  transaction with its proofs left out; secp256k1 signs the first 32 bytes, which are also the transaction hash.
- **Payload hash** - Keccak-256 over the exact bytes of a frame transaction, proofs included; nodes use it to
  announce, request and reject transactions.
- **Protocol verifier** - a reserved claim-only address whose verification every client runs natively; EIP-8141
  defines `SECP256K1_VERIFIER` (3,000 gas) and `LEANSPHINCS_VERIFIER` (23,500 gas).
- **Proof floor** - the price of 48 gas per byte, `PROOF_FLOOR_GAS_PER_BYTE`, that the calldata floor charges for the
  proof of a protocol verifier, instead of 64 for other bytes.
- **`HASCLAIM`** - the EIP-8141 opcode `0xb4` (3 gas plus 3 gas per started 32-byte word) that tests whether the
  transaction proved a given claim.
- **Pure context** - the restricted execution of a contract verifier in a proof frame: it sees only its input and gas
  limit and may call only precompiles, so its result cannot change with state.
- **Default code** - the protocol's built-in program for accounts without their own validation code; it approves a
  transaction that proves the account's key.
- **Keyed account** - an account whose code is the marker `0xef0101 || DEFAULT_ACCOUNT`: its ECDSA key is off, and the
  default code reads its key from the account's storage (EIP-8141, since 21 December 2026).
- **Set-key operation** - the operation of the default code that stores a new key in the account; it needs a proof of
  the current key and a proof of the new one.
- **Vouch** - in EIP-8565, a permission for one transaction by which an account names an exact ECDSA signature that
  `ecRecover` accepts for it.
- **Validation prefix** - the frames of a frame transaction up to the account's approval; the public mempool bounds
  its cost with `MAX_VERIFY_GAS`.
- **Self-paying sender** - an account that approves both the execution and the payment of its transaction; since 21
  December 2026 the public mempool relays frame transactions only from such senders.
- **leanSPHINCS** - Ethereum's stateless hash-based signature on Keccak-256 for accounts, with a 40-byte public key, a
  40-byte message and a 6,772-byte signature; a protocol verifier of EIP-8141 since 5 December 2026.
- **Signature lifetime** (signing limit) - the maximum number of signing requests for which the security of a
  stateless hash-based key is claimed; every request counts, also repeats.
- **Standard profile, automated profile** - the two kinds of leanSPHINCS keys: 130,687 requests with a key that a
  hardware wallet can make, and 33,981,680 requests with a key 1,000 times more expensive to make.
- **Recovery phrase** - the 24 (or, for older keys, 12) words from which a wallet computes all its keys.
- **Hardened derivation** - a step in a tree of keys that computes a child from the parent's secret and never from
  something public.
- **Message binding** - the property that a signature is valid for one message only, even if the signer is dishonest;
  leanSPHINCS does not promise it.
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
- **Quantum freeze** - the moment after which the protocol rejects secp256k1 signatures; EIP-8425 now calls it the
  retirement of secp256k1, and also removes `ecRecover`.
- **Proof of seed** - a zero-knowledge proof that the sender knows the hash preimage, such as a BIP-32 seed, behind an
  exposed ECDSA key, used for recovery.
- **sig.golf** - a planned competition, run in the leanEthereum organisation, that ranks proved-secure stateless
  signature schemes by signature bytes times worst-case verification work.

## Sources and further reading

Primary sources:

- EIP-8141, Frame Transaction - https://eips.ethereum.org/EIPS/eip-8141 - transaction format, claims, signature hash,
  protocol verifiers, default code, gas formulas, signing limit, mempool rules. We used the text of 23 December 2026
  (commit `3c628d5`; in the EIPs clone: `git -C sources/_clones/EIPs show upd-1223:EIPS/eip-8141.md`). Older states: 7
  December 2026 in `sources/raw/update-2026-12/ecosystem/eip-8141-2026-12-07.md`, and the November text with the
  signature list in `sources/raw/pq-transport/eips/eip-8141.md`.
- The leanSPHINCS repository - https://github.com/ethereum/lean-sphincs-specs (commit `395169f`) - the scheme as a Lean
  program, the security theorem, the two profiles; `audit/` on what the proof does not cover, and
  `wallet/key-derivation.md` for the path from the phrase to the key, with test vectors.
- sphincs.art - https://sphincs.art/ and https://sphincs.art/data.json - the parameter page: costs per profile, speeds
  of hardware wallets, estimates above the limit.
- leanVM - https://github.com/leanEthereum/leanVM - the README's benchmark table behind Table 39.5 (states of 7 and 23
  December 2026).
- EIP-8562, SLH-DSA protocol verifiers (open pull request) - https://github.com/ethereum/EIPs/pull/12945 - sizes and
  gas of the standard hash-based scheme in a proof frame.
- EIP-8563, Keccak-f[1600] Permutation Opcode (open pull request) - https://github.com/ethereum/EIPs/pull/12961 - the
  opcode `0x21`; discussion at https://ethereum-magicians.org/t/add-eip-keccak-f-opcode/30827.
- EIPs pull request #12989 (EIP-8081 after ACDE #251, open) - https://github.com/ethereum/EIPs/pull/12989 - the list
  of scheduled and declined EIPs of Hegotá.
- EIPs pull request #12714 (proof frames, merged 2026-12-05 as commit `7188434`) -
  https://github.com/ethereum/EIPs/pull/12714 - the change from the signature list to proof frames.
- EIP-8288, In-mempool signature and proof aggregation - https://eips.ethereum.org/EIPS/eip-8288 - dependency frames,
  block proof, wrappers, fold order, FOCIL extension, DoS limits.
- EIPs pull request #12616 (leanSPHINCS in EIP-8141's signature list, open) -
  https://github.com/ethereum/EIPs/pull/12616
  - the earlier 12,600-gas derivation.
- EIPs pull request #12672 (EIP-8504, proof frames for leanSPHINCS signatures, open) -
  https://github.com/ethereum/EIPs/pull/12672 - the segregated-witness alternative (A1).
- EIPs pull request #12803 (set-key, open) - https://github.com/ethereum/EIPs/pull/12803 - the first proposal of key
  replacement inside EIP-8141.
- EIPs pull requests #12975 (keyed accounts) and #12991 (self-paying senders), both merged 2026-12-21, and #12919
  (floor price of proofs, merged 2026-12-19) - https://github.com/ethereum/EIPs/pull/12975,
  https://github.com/ethereum/EIPs/pull/12991, https://github.com/ethereum/EIPs/pull/12919 - the late changes with
  their discussions.
- EIPs pull request #12423 (EIP-8437, eth/75 proof wrapper propagation; opened as eth/73, merged 2026-11-23) -
  https://github.com/ethereum/EIPs/pull/12423 - the proposed wire messages.
- EIPs pull request #12551 (EIP-8512, eth/74 dependency proof exchange; opened as EIP-8498, merged 2026-11-23) -
  https://github.com/ethereum/EIPs/pull/12551 - the block-proof messages.
- EIPs pull requests #12590 and #12595 (EIP-8288 updates, both closed without a merge) -
  https://github.com/ethereum/EIPs/pull/12590 and https://github.com/ethereum/EIPs/pull/12595 - wrapper splitting,
  dependency caps, proof reuse.
- EIP-8355, Precompiles for ML-DSA Verification - `sources/raw/pq-transport/eips/eip-8355.md` - ML-DSA sizes and the
  case for lattice verification.
- EIP-8052 (Falcon) and EIP-8051 (ML-DSA) precompile drafts - `sources/raw/pq-transport/eips/` - earlier lattice
  proposals and their sizes.
- EIP-8425, secp256k1 Retirement and Account Recovery - EIPs clone, `git -C sources/_clones/EIPs show
  upd-1223:EIPS/eip-8425.md` (the September text: `sources/raw/pq-transport/eips/eip-8425.md`).
- EIP-7851 (turning off ECDSA), EIP-8151 (`ecRecover` obeys it), EIP-8565 (`VOUCH`) and EIP-8538 (SLH-DSA
  precompiles) - EIPs clone at `upd-1223`, `EIPS/eip-7851.md` and so on - the migration path and the NIST alternative.
  EIP-7702: `sources/raw/pq-transport/eips/`.
- leanEthereum `sig.golf-dev` README - `sources/_clones/lean/sig.golf-dev/README.md` - competition rules and status.

Forum posts and calls:

- LambdaClass (ilitteri), "Paths to post-quantum execution in Hegotá: an experimental comparison" -
  https://ethresear.ch/t/26304 (2026-11-27), report at https://github.com/lambdaclass/pq-hegota-comparison - four
  designs for leanSPHINCS in frame transactions, measured in one client: bytes, block capacity, proving time.
- Jihoon Song, "FOCIL and Ethereum's PQ transition" - https://ethresear.ch/t/26292 (2026-11-25) - inclusion-list
  bandwidth with post-quantum signatures and proofs.
- Vitalik Buterin, "Why 160 bits should be Ethereum's long-term security level" -
  https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775 (2026-12-14) - the
  reasons of Section 39.8.1.
- Vitalik Buterin, "Notes on comparison between leanSPHINCS vs Bonsai vs SHRINCS" -
  https://ethereum-magicians.org/t/notes-on-comparison-between-leansphincs-vs-bonsai-vs-shrincs/30776 (2026-12-14) -
  why the sets of Ethereum, Zcash and Bitcoin differ, and what exceeding the limit costs.
- CruzMolina, on 160-bit leanSPHINCS parameters -
  https://ethresear.ch/t/160-bit-leansphincs-parameter-cliffs-17-vs-18-fors-trees-16-6-6-hypertrees-and-the-5x-calldata-floor-overhang/26451
  (2026-12-16) - the proposal with 18 trees, laptop timings, security at ten times the limit.
- andreolf, "What does a post-quantum transfer cost under EIP-8141, and how much of it is verification?" -
  https://ethresear.ch/t/what-does-a-post-quantum-transfer-cost-under-eip-8141-and-how-much-of-it-is-verification/26501
  (2026-12-21) - floor against standard cost for each scheme.
- jcp, "E-SHRINCS: Ephemeral-Key Post-Quantum Accounts for Ethereum" -
  https://ethereum-magicians.org/t/e-shrincs-ephemeral-key-post-quantum-accounts-for-ethereum/30740 (2026-12-12) -
  one-time keys with a leanSPHINCS backup.
- mortezashojaei, "Relayed token signatures after migration to post-quantum accounts" -
  https://ethereum-magicians.org/t/relayed-token-signatures-after-migration-to-post-quantum-accounts-results-from-hegota-devnet-0/30787
  (2026-12-15) - which permits break.
- Babel and Camenisch, "Post-quantum codeless EOAs and a simple, clean migration path for existing accounts" -
  https://ethresear.ch/t/post-quantum-codeless-eoas-and-a-simple-clean-migration-path-for-existing-accounts/26508
  (2026-12-21) - the keystore design.
- bernalli, "Same-address post-quantum migration on Hegotá" -
  https://ethresear.ch/t/same-address-post-quantum-migration-on-hegota-eip-7851-eip-8151-eip-8565-eip-8141-and-eip-8563/26490
  (2026-12-21) - a migration with SLH-DSA.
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
- PQ-EL call #1 (2026-12-08), ACDT #107 (2026-12-14), ACDE #251 (2026-12-17) and ACDT #108 (2026-12-21), records
  `pqel/2026-12-08_001`, `acdt/2026-12-14_107`, `acde/2026-12-17_251` and `acdt/2026-12-21_108` in the same folder at
  `upd-1223` - limits of validation gas, times on hardware wallets, EIP-7851 and EIP-8151 scheduled, the scope of
  hegota-devnet-1.
- ACDC #193 (2026-12-10) and #194 (2026-12-22), records `acdc/2026-12-10_193` and `acdc/2026-12-22_194` in the same
  folder - FOCIL declined for Hegotá, PQ Orbit as the main feature of Izar, EIP-4758 scheduled.
- PQAI community call (2026-12-15), record `one-off-2343/2026-12-15_001` in the same folder -
  https://ethereum-magicians.org/t/pqai-community-call-app-and-wallet-impact-december-15-2026/30723 - effects on
  applications and wallets, and the plan for EIP-8288 in the chat.
- Khattar, Zalcman, Ekerå, Babbush, Gidney, "Quantum attacks on elliptic curve cryptography within the block times of
  most cryptocurrencies" - https://arxiv.org/abs/2612.13694 (2026-12-08) - on-spend attacks with several machines.

