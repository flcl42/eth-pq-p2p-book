# Chapter 27. Aggregation without BLS: proofs of many signatures

> **In one paragraph.** On today's beacon chain, thousands of votes collapse into one 96-byte BLS signature, and that
> single fact holds up the whole attestation network of Chapter 21. Hash-based signatures (Chapter 26) are about 24
> times larger and cannot be added together. This chapter explains the replacement: a short cryptographic proof that
> says "I know valid signatures from these validators on this message". You will learn what the prover and the
> verifier each do, why the proof stays at a few hundred KiB whether it covers 125 or 20,800 signatures, what proving
> costs in seconds, cores and memory, how proofs of proofs work, how secure a proof is compared with the signatures it
> replaces, and how all these numbers moved between June and December 2026. The first post-quantum fork of the beacon
> chain, Izar, does without such proofs, because it lets few validators vote. Proofs are the technique for the step
> after it, when all validators shall vote again, and for transactions and blobs. Chapter 28 then places these proofs
> in the network and in the slot.

**You need:** Chapter 2 (hashes, Merkle trees, signatures), Chapter 21 (BLS aggregation on the wire), Chapter 26
(hash-based signatures and leanXMSS). **You will meet again:** Chapter 28 (where aggregation happens and how long it
may take), Chapter 29 (how proofs enter lean blocks), Chapter 30 (the lean devnets), Chapter 31 (PQ Orbit, which needs
no proofs, and PQ-Gasper and PQ-DC, which do), Chapter 39 (the same proof machine for transactions), Chapter 40 (the
same machine for data availability).

## 27.1 Votes that no longer add up

Start with slot N on mainnet, 18 November 2026. There are 786,795 active validators, and each one votes once per
epoch of 32 slots, so about 24,600 votes are produced in slot N (786,795 / 32 = 24,587). Chapter 21 showed how the
network carries them. Each vote is gossiped on one of 64 subnets. A few aggregators per committee add the signatures
of their committee into one **BLS aggregate**: a single 96-byte signature that is checked against the sum of the
signers' public keys. A bitfield, one bit per committee member, says who signed. The proposer of slot N + 1 packs
these aggregates into its block, and every node checks each one with two pairings.

Three properties of BLS made this cheap:

1. **Constant size.** The aggregate of 10,000 signatures is still 96 bytes.
2. **Anyone can aggregate.** Adding two signatures is an addition of two curve points. It needs no secret and takes
   microseconds, so aggregation can be a random duty of ordinary validators.
3. **Aggregates combine further.** Two aggregates with disjoint bitfields add into a third.

One estimate in the sources puts the whole job at "10ms (just 10k G_1 additions)" to aggregate 10,000 signatures and
"1ms (essentially two pairings)" to verify them (a reply in ethresear.ch post 22282, May 2025; an estimate, not a
measurement).

A quantum computer breaks BLS (Chapter 25). Its replacement is a hash-based signature, **leanXMSS** (Chapter 26),
Scheduled for the fork Izar since 22 December 2026. A leanXMSS signature is 2,264 bytes and a public key 40 bytes
(Section 26.8.4). The scheme has these sizes since 14 December 2026, and the specification of Izar and the draft
branch `pq` use them. They are not final: the scheme is under audit and may still change. The older version in the
lean specification (often called leanSig) has a 2,536-byte signature and a 52-byte key; the later lean devnets ran a
third, smaller instance of about 1.17 KiB (Chapter 26). Either way a signature is a list of hash values. For leanXMSS
these are 80 chain values from a Winternitz-style one-time signature and the 32 sibling hashes of a Merkle path, 20
bytes each, plus a random value and the number of the one-time key. The verifier checks the signature by recomputing
hashes. This costs 126 calls of Keccak-f, the permutation inside Keccak-256.

There is no operation that takes two such lists and produces a third, shorter list that still verifies. The hash
function destroys all structure on purpose. EIP-8292 says it directly: "there is no cheap way to combine many
signatures into one short object ... N signatures cost roughly N times as much." Chapter 26 explains why, and
`experiments/hash-sigs` lets you see it on a toy scheme.

So what is the simplest thing that could work? Send every signature.

> **Example.** *Slot N with every signature sent.* 24,600 votes × 2,264 bytes = 55,694,400 bytes, about 56 MB of
> signatures per slot, before any gossip duplicates. If the block carries them, the block is 56 MB. The design
> assumption of one million validators gives 31,250 votes per slot and
> 31,250 × 2,264 = 70,750,000 bytes, about 71 MB. Verification is also linear: with
> the measured leanSig verification time of 0.4 ms (Apple M1 Max, leanBench, 11 June 2026), 24,600 signatures cost
> 24,600 × 0.4 ms = 9.8 s of one CPU core on every node, every slot.

The lean devnets tried exactly this. In pq-devnet-1 (completed 20 January 2026), blocks carried concatenated
signatures. A Shadow simulation by the Qlean team showed median block propagation of 52 ms at 128 nodes but 2,948 ms
at 256 nodes, with a 99th percentile of 7.7 s; doubling the bandwidth did not fix it. Its conclusion: "deploying
networks larger than 128 nodes in devnet-1 is challenging due to network congestion, likely caused by large blocks
propagation". Chapter 30 tells the devnet story in full.

There are only three ways out:

- **Fewer signatures.** Let fewer validators vote in each slot. This is a consensus decision, and Ethereum took it for
  its first post-quantum fork. In PQ Orbit, Scheduled for Izar, 256 validators vote in a slot. Their signatures, 256 ×
  2,264 = 579,584 bytes, go into the next block as they are (Section 31.6).
- **A different signature scheme that aggregates.** Lattice-based schemes can be aggregated, at a cost (section 27.7).
- **Compress the signatures by proving them.** Keep hash-based signatures, but replace the pile of signatures with a
  short proof that the pile was valid. This is the plan for a chain in which all validators vote, and the rest of the
  chapter explains it.

> **Status (23 December 2026).** No scheduled fork aggregates signatures by proofs. Izar takes the first way out. The
> third way stays important for three reasons. PQ Orbit pays with security: only about 7,000 validators stand behind
> finality, and its EIP calls it "an interim design that can ship before proof aggregation is ready and is to be
> replaced once it is" (EIP-8558). The drafts for the time after Izar, PQ-Gasper and PQ-DC, both need proofs. And the
> same proof system is planned for the signatures of transactions (EIP-8288, Chapter 39) and for blobs (Chapter 40).

## 27.2 Aggregation as a proof

### 27.2.1 The statement

The idea is old in cryptography and new in Ethereum's consensus. Instead of showing the signatures, an aggregator
shows a **proof** of the following statement:

> For each public key in this list, I know a signature that is valid for this message.

The list of keys and the message are the **public input**: everybody knows them or can derive them. The signatures
themselves are the **witness**: the private data that only the aggregator holds and that it never sends. Each
signature names its own leaf index, the one-time key it was made with (Chapter 26, Section 26.6), so the leaf
travels inside the witness.
A **succinct argument** is a proof system in which the proof is much shorter than the witness and much faster to
check than redoing the work. The family used here is often called a **STARK**: a succinct argument that uses only
hash functions, so it remains secure against quantum computers. The consensus-specs branches call the object a "STARK
proof"; leanSpec and leanVM call it an "aggregate" or a "proof". In this chapter, **aggregate proof** means such a
proof over many signatures. (leanSpec, the specification of lean consensus, was archived on 29 November 2026 in
favour of EthLib. What this chapter quotes from it stays true as the record of the lean devnets.)

Two remarks keep the picture honest. First, these proofs are not zero-knowledge: the leanVM documentation says so,
and nothing in consensus needs to hide the signatures. The word SNARK, common in the sources, means the same kind of
succinct proof; "zk" in "zkVM" is a habit of naming, not a property used here. Second, the proof says "a valid
signature exists and the prover knew it". It does not say who sent which vote over the network. That is not a loss:
BLS aggregates do not say it either.

PQ-Gasper is the draft that keeps the vote of every validator and compresses the votes by proofs (Section 31.4). It is
in no fork, but it is the most complete specification of such proofs for the beacon chain. (EIP-8530 described it at
first. Since December 2026 that EIP is the signature part of Izar, and the open pull request EIPs #13019 removes the
aggregation from it.) The draft writes the statement as a small data class (branch `pq`,
`specs/_features/pq/beacon-chain.md`, commit `4aa9b2e`, 15 December 2026):

```python
@dataclass
class XMSSAggregateStatement:
    pubkeys: Sequence[XMSSPubkey]   # 40 bytes each
    message: Bytes40                # the signing root of the vote
```

The comments are ours. A signing root has only 32 bytes, and leanXMSS signs exactly 40. So the branch appends 8 zero
bytes to the root (Section 43.2.4 explains what this means for security).

The branch also gives three functions in a `stark` module:

```text
ProveAggregates(statements, signatures) -> AttestationProof
MergeProofs(proofs)                     -> AttestationProof
VerifyAggregates(statements, proof)     -> bool
```

The wrapper `stark_verify_aggregates` states the contract: "Return `True` only if `proof` proves, for each of
`statements` and each of its public keys, a signature that `xmss_verify(pubkey, statement.message, signature)`
accepts." And `xmss_verify` accepts a signature "at the leaf that `signature` carries". These two sentences are the
whole contract. Note what is missing: the signatures. The verifier never sees them.

A block makes one statement per committee, not one per message. The function `get_attestation_statements` walks through
the committees that an attestation names. The set bits of the bitfield select members of each committee, and their keys
stand in the statement in committee order. `process_stark` puts the statements of all attestations into one list, in
the order of the block, and checks the single proof of the block against this list. A block without attestations must
carry an empty proof.

The branch is honest about the box it leaves open. Its reference module proves "by concatenation, a stand-in for a
STARK" (`tests/core/pyspec/eth_consensus_specs/utils/stark.py`). A proof may have at most `MAX_STARK_PROOF_SIZE` =
1,048,576 bytes, so this stand-in fits at most 1,048,576 // 2,264 = 463 signatures (our arithmetic). In other words,
the specification fixes the interface now and leaves the proof system as a box to be filled later.

> **Design decision: the aggregate statement names no leaf**
>
> - **The question.** Must all signatures in one aggregate statement come from the same one-time leaf, so that the
>   leaf is public input? Decided in the `pq` branch on 4 December 2026 (commit `9e6a7e4`) and discussed on the
>   PQ-CL breakout call of the same day.
> - **The options.** (a) The statement fixes one leaf index for all its signers, and the protocol says which leaf each
>   message must use (the November 2026 draft, and still the text of EIP-8530 on 23 December). (b) The statement holds
>   only keys and message; each signature carries its own leaf, verification accepts any leaf, and the signer alone
>   makes sure that it never uses a leaf twice.
> - **The choice and the reason.** (b). On the call, a participant said: "for attestation, I believe we shouldn't
>   enforce the index", and the answer was "I think then we should just remove it" (the call's machine-made
>   transcript). The reason given there was distributed validators: fixed leaf rules make their signing harder, and
>   they want a dense layout, because a fixed layout wastes leaves that a distributed validator must generate in a
>   costly multi-party computation. Our own remark: a verifier cannot detect that a signer reused a leaf; it can
>   only refuse a wrong one. The commit adds: "Honest signers still follow the leaf layout so that they
>   never reuse a leaf"; one day later a leaf counter replaced that layout (Section 26.6.4).
> - **If we had chosen differently.** With (a), a leaf that leaked by a double signature could forge only messages
>   of its own slot or epoch, an argument also made on the call. The one-time rule of the key and the slashing rule
>   of the protocol would forbid the same act. But one proof could then cover only signers who used the same leaf.
>   And a distributed validator would pay for unused leaves. Obol's analysis of 7 December 2026 counts about 322
>   trees of 65,536 one-time keys per key per year for 8 fixed leaves per slot. With dense leaves, one per signature,
>   it is about 1.3 trees.
> - **Status.** Specified in branch `pq` (`specs/_features/pq/` and `specs/_features/eip8453/`) since 4 December 2026,
>   in no fork. The rule that a signature carries its own leaf and that any leaf is valid holds for Izar too
>   (Scheduled).

### 27.2.2 What the prover does

Here is the prover's work, without the mathematics.

1. **Run the checks.** The aggregator runs an ordinary program: for each signature, verify it against its public key
   and message, exactly as a node would. In leanVM this program runs inside a small virtual machine.
2. **Record everything.** The virtual machine writes down every step: each instruction, each memory access, each hash
   call. This record is the **execution trace**. For 1,300 leanXMSS signatures it has about 1.1 million VM steps
   (1,105,309 in the leanVM README of 22 December 2026).
3. **Encode and commit.** The prover encodes the trace with an error-correcting code (a Reed-Solomon code, the same
   family that protects blobs in Chapter 23). The code stretches the data, for example to four times its length. The
   prover then builds Merkle trees over the encoded data and publishes their roots. A root is a **commitment**: the
   prover cannot change the trace afterwards without changing the root.
4. **Answer random questions.** The prover hashes the roots to derive random positions in the encoded trace (this
   trick of deriving "random challenges" from a hash of what was committed is called **Fiat-Shamir**). For each
   position it reveals the values and their Merkle paths, plus a few small algebraic summaries that tie the positions
   together.
5. **Ship the answers.** The proof is the roots, the revealed values, their Merkle paths and the summaries.

Steps 2 and 3 touch the whole trace, so their cost grows with the number of signatures. That is why proving takes
around a second and needs several gigabytes of memory.

### 27.2.3 What the verifier does

The verifier does three things:

1. Rebuild the public input. It reads the bitfield of signers, finds the members behind the bits in the committee of
   that slot, and looks up their public keys in the registry in its own state. The message is the signing root of the
   vote, which the verifier computes itself. (In generation 1 the slot is an input too.)
2. Recompute the random positions from the committed roots, as the prover did.
3. Check each revealed value against its Merkle root, and check that the revealed values satisfy the rules of the
   program at those positions.

It never runs the signature checks. If the trace contained one wrong step, the error-correcting code spreads that
error over a large part of the encoded data, so random queries hit it with high probability. The number of queries is
set by the security level, not by the number of signatures.

> **Analogy.** An auditor certifies that every invoice in a large box is correct. A reader of the certificate does not
> reopen the box; checking the auditor's stamp is enough. Where the analogy stops: here the "stamp" is checked by
> mathematics, not trust, and an auditor who lies is caught with overwhelming probability. Also, the reader still
> needs the list of names on the invoices, which is the bitfield.

### 27.2.4 Why the proof grows so slowly

The proof is made of a fixed number of query answers. Each answer carries a Merkle path whose length is the logarithm
of the size of the encoded trace. Doubling the number of signatures doubles the trace, which adds one hash to each
Merkle path. So the proof grows with the logarithm of the number of signatures, while the raw data grows linearly. One
leanVM developer put it as "O(log n · log log n)" on Discord (24 June 2026).

The measurements agree. EIP-8292 (Draft, 7 June 2026) quotes, for the generation-1 leanVM at its production setting:

Table 27.1 - Aggregate proof size against number of signatures (EIP-8292, June 2026, generation-1 signatures)

| Signatures | Proof size | Raw signatures (2,536 B each) | Raw ÷ proof |
|---:|---:|---:|---:|
| 125 | ~185 KiB | 310 KiB | 1.7 |
| 250 | ~194 KiB | 619 KiB | 3.2 |
| 500 | ~206 KiB | 1,238 KiB | 6.0 |
| 1,000 | ~227 KiB | 2,477 KiB | 10.9 |

Eight times more signatures cost about 23 % more proof bytes (227 / 185 = 1.23). The raw column is our arithmetic:
125 × 2,536 = 317,000 bytes = 310 KiB.

Read the table backwards and you find a fact that matters for network design: **for small groups, raw signatures are
cheaper than a proof.** A proof of about 185 KiB (189,440 bytes) equals 189,440 / 2,536 ≈ 75 raw signatures. With the
current sizes the point is higher: a proof of 252 KiB is 258,048 bytes, and 258,048 / 2,264 ≈ 114 signatures (our
arithmetic). Below that number, sending the signatures themselves costs fewer bytes and no proving time. The point
moves whenever the signature or the proof changes; during 2026 it was between about 75 and 135. This is why a small
group of voters can do without proofs. An idea of June 2026 was a "heartbeat committee" of about 256 voters: "2Kb x
256 = ~0.5Mb" (Discord). PQ Orbit, chosen in December, has the same 256 votes per slot. Section 27.7.3 returns to it.

> **Common mistake.** "A proof is a compressed signature, so it should be small, like BLS." It is not small: 252 KiB
> is roughly 2,700 times a 96-byte BLS aggregate. A proof is small only *relative to the pile it replaces*. For 1,300
> signatures it is about 11 times smaller than the pile (1,300 × 2,264 = 2,943,200 bytes against 258,048); below about
> 114 signatures it is larger.

### 27.2.5 The size knob: the code rate

The prover's error-correcting code has a **rate**: the ratio of original to encoded length. A rate of 1/4 stretches
the trace four times. A lower rate (more stretching) means each query catches cheating more often, so fewer queries,
so a smaller proof; but the prover must encode and hash more data (twice as much for each halving of the rate), so
proving is slower. leanSpec sets the parameter in its aggregation container (the comment line is ours):

```python
# rate 1/2 in tests, rate 1/4 in production  (our comment)
LOG_INVERSE_RATE: int = 1 if LEAN_ENV == "test" else 2
```

A leanVM developer summarised the trade on Discord (24 June 2026): an aggregate is "≈ 256 KiB. If you are fine
waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB". The key-registry post
(ethresear.ch 25040, June 2026) gives "roughly 128 KiB to 350 KiB depending on the PCS rate". For the network, the
rate is a dial between bytes on the wire and milliseconds of proving on the critical path. Both are scarce, and
Chapter 28 shows which is scarcer.

### 27.2.6 What stays outside the proof

A proof that contains its own list of public keys would grow by 40 bytes per signer and duplicate data every node
already has. So the designs keep the identity of the signers outside the proof. leanSpec's single-message aggregate
(`spec/forks/lstar/containers/aggregation.py`, commit of 2 September 2026) is:

```text
SingleMessageAggregate                # one message, many signers
  participants: AggregationBits       # BitList, one bit per validator
  proof:        ByteList512KiB        # "compact public-key-free
                                      #  representation"

MultiMessageAggregate                 # several messages, one proof
  proof:        ByteList512KiB
```

Its comment: "The message and slot stay outside the proof. The verifier rederives them from the block body it already
trusts." In leanVM itself, a commit of 8 November 2026 removed the last serialized list of claims from the proof,
"since in practice Ethereum uses bitvectors to communicate the validator pubkeys".

The `ByteList512KiB` type sets a hard upper bound of 512 KiB (524,288 bytes) on any proof in lean consensus. The
PQ-Gasper branch uses `MAX_STARK_PROOF_SIZE = 2**20` (1 MiB).

> **Design decision: signers named by a bitfield and the registry, not inside the proof**
>
> - **The question.** How does a verifier learn whose signatures a proof covers? Decided in leanSpec's devnet line
>   (2025-2026) and kept in the PQ-Gasper branch (November 2026).
> - **The options.** (a) Put the public keys, or their hash, into the proof. (b) Send a bitfield next to the proof and
>   let the verifier look up keys in its own copy of the validator registry. (c) Send the list of validator indices.
> - **The choice and the reason.** (b). Consensus needs exact participation anyway, for rewards, fork choice and
>   slashing, and the registry is already in every node's state. One bit per validator is the cheapest possible
>   description of a set. This is also how BLS aggregates work today (`aggregation_bits`).
> - **If we had chosen differently.** With (a), a proof over 1,300 signers would carry 1,300 × 40 = 52,000 bytes of
>   keys (about 51 KiB, a fifth of the proof) that every node already holds. With (c), 1,300 indices of 8 bytes cost
>   10,400 bytes against 163 bytes for a 1,300-bit field.
>   Option (a) would have one advantage: a node without the current registry (for example, a light client) could
>   check the proof alone.
> - **Status.** Devnet (pq-devnet-3 onward, `AggregationBits`); Specified in the PQ-Gasper and PQ-DC drafts. Izar uses
>   a bitfield too, next to the list of signatures (Scheduled).

> **Design decision: aggregate by proof rather than send every signature**
>
> - **The question.** With signatures that cannot be added, how do the votes of a slot reach every node? The lean
>   research programme took a direction in 2025, written down in EIP-8292 (June 2026). For the first fork of the
>   beacon chain it was answered differently on 22 December 2026.
> - **The options.** (a) Gossip and include every signature. (b) Keep hash-based signatures and replace them with a
>   proof of their validity. (c) Use an aggregatable lattice scheme instead (section 27.7). (d) Let far fewer
>   validators sign per slot, so that raw signatures fit.
> - **The choice and the reason.** (d) for the first fork, and (b) for the time after it. (d) needs no new proof
>   system, so Izar does not wait for leanVM (Section 31.6.1). (b) is the only way in which all validators can vote.
>   The registry post (ethresear.ch 25040) computes that with about one million validators each sending about 3.1 KiB,
>   aggregators would need "3 GiB per slot". A proof is "broadly constant regardless of how many attestations were
>   aggregated" (EIP-8292), and verification stays at a few milliseconds for everyone.
> - **If we had chosen differently.** With (a), slot N would carry about 56 MB of signatures and cost every node about
>   10 s of single-core verification (section 27.1); devnet-1 already failed at 256 nodes. With (b) at once, the fork
>   would have to wait until the prover is audited and fast enough. The honest cost of (d): the protocol gives up, for
>   a time, the large voting set that today's security rests on (Section 31.6.6). The honest cost of (b): someone must
>   spend about a second of a many-core CPU per proof, which creates a new role (section 27.6). The proof is still
>   about 2,700 times larger than a BLS aggregate, and it is weaker than the signatures it replaces (section 27.4.6).
> - **Status.** Devnet (lean devnets pq-devnet-2 to pq-devnet-5, generation-1); (d): Scheduled for Izar (PQ Orbit,
>   EIP-8558). (b): Specified as an aggregator role in EIP-8292 (Draft) and for the beacon chain in the PQ-Gasper and
>   PQ-DC drafts, in no fork.

## 27.3 The proving machine: leanVM

### 27.3.1 Why a virtual machine

An aggregator must prove three different kinds of work. It checks raw signatures. It checks other aggregators' proofs,
when it merges them (section 27.5). In the newest design it may also check that blob data is correctly encoded
(Chapter 40). One could build a separate fixed circuit for each task. The lean team chose instead one small
**zkVM**: a virtual machine whose every execution can be proven. The checks are then ordinary programs, and one
program can call itself recursively.

The folding design study by Coratger and Setty (ethresear.ch 23639, December 2025) explains the reason. A verifier for
a modern proof system is "a sophisticated sequence of cryptographic operations" that becomes "a massive and highly
intricate constraint system. Building, auditing, and maintaining such a circuit by hand is practically infeasible and
extremely error-prone." A virtual machine lets developers write the verifier as a program and lets the proof system
handle the rest. The same study names the price: the prover must prove "the correctness of the virtual machine's
execution itself", which costs time on the critical path.

The lean answer to that price is to keep the machine **minimal**. leanVM has six instruction
tables, visible in its benchmark output: `XOR`, `MUL`, `SET`, `DEREF`, `JUMP` and `KECCAK`. The last is a
**precompile**: one instruction that performs a whole Keccak-f permutation, proven by a specialised sub-proof instead
of step by step. Signature verification is mostly hashing, so a hash instruction is the natural centre of such a
machine. In the benchmark of 1,300 signatures the `KECCAK` table holds 15.4 % of all VM steps (README of 22 December
2026).

> **Design decision: a minimal purpose-built zkVM**
>
> - **The question.** What machine proves the aggregation? Chosen when the leanMultisig repository started (created
>   16 July 2025; code copied from the Whirlaway zkVM on 29 August 2025, first "XMSS aggregation pass" on 2 September
>   2025).
> - **The options.** (a) A fixed circuit per task (signature batch, merge). (b) A general-purpose zkVM that proves
>   programs for a standard processor such as RISC-V. (c) A minimal VM with a small instruction set and a hash
>   precompile, designed for this one job.
> - **The choice and the reason.** (c). A fixed circuit for "verify a proof inside a proof" is too complex to build and
>   audit by hand (23639). A general-purpose VM carries the overhead of fetching, decoding and executing a full
>   instruction set at every step, and that overhead lands on the slot's critical path. A minimal VM keeps the program
>   model and cuts the overhead. EIP-8292 describes leanVM as "a minimal virtual machine purpose-built for proofs
>   aggregation".
> - **If we had chosen differently.** With (a), every change to the signature scheme or the hash (and there were three
>   hash changes in 2026, section 27.3.3) would mean a new hand-built circuit, and recursion would need yet another one.
>   With (b), Ethereum would reuse the tooling of the zkEVM world, but the sources contain no measurement of a
>   general-purpose zkVM on this workload, so its cost cannot be stated; the design study only says the VM overhead
>   "directly translates to higher latency". A minimal VM has its own cost: a new compiler, a new instruction set and a
>   new security proof, all written by a small team.
> - **Status.** leanVM is used by all lean devnets since pq-devnet-2 (January 2026); its README says "leanVM is not
>   (yet) production ready" (22 December 2026).

### 27.3.2 The parts of the proof system, at the level you need

A network engineer does not need the algebra, but should know the names, because they appear in every discussion and
every benchmark line.

- **Field.** All arithmetic in the proof happens over a finite field. Generation 1 used **KoalaBear**, the 31-bit prime
  field with p = 2³¹ − 2²⁴ + 1; four bytes per element fit well in CPU vector registers. Generation 2 uses **binary
  fields**: the trace is written in GF(2⁶⁴), and the random challenges come from an extension of degree 3, GF(2¹⁹²).
  In a binary field, addition is XOR, which suits hash functions like Keccak that are built from XOR and bit rotations.
  The extension must be large because a cheating prover may be lucky with a challenge. The leanVM documentation bounds
  each such chance by a small number divided by the size of the field, so a larger field makes luck less likely
  (section 27.4.6).
- **Commitment scheme.** The part that turns the encoded trace into Merkle roots and answers queries (steps 3 and 4 of
  section 27.2.2). leanVM uses **WHIR** (ePrint 2024/1586), also known as Ligerito; for the codes that leanVM uses the
  two schemes are the same. Most of a proof's bytes are WHIR's Merkle openings: the README's stand-alone Keccak
  benchmark of November 2026 produced a 281.3 KiB proof, of which "254.4 KiB of Merkle openings".
- **Hash.** Used twice: inside the signatures that are being checked, and inside the proof system for its Merkle
  trees. Generation 1 used Poseidon, a hash designed to be cheap to prove over prime fields. Generation 2 uses
  Keccak-256, Ethereum's ordinary hash.
- **GKR.** A technique to prove a large batch of identical computations cheaply. leanVM proves its Keccak calls with
  it. The README measures 700,527 Keccak-f permutations proven per second on an Apple M4 Max (22 December 2026). With
  the smaller field of 7 December it was 890,745 per second.

### 27.3.3 Two generations, one year

The proving stack changed more in 2026 than any other part of the post-quantum design. Because benchmark numbers
belong to one stack, you must know which one a number came from.

Table 27.2 - How the aggregation stack changed (leanVM commit history and posts, as summarised in the research notes)

| Date | Change |
|---|---|
| 2025-07-16 | Repository leanMultisig created |
| 2026-02-04 | "Compression everywhere (Poseidon2)" |
| 2026-03-27 to 04-02 | Poseidon2 replaced by Poseidon1 after new cryptanalysis (ePrint 2026/306) |
| 2026-05-29 | leanMultisig renamed **leanVM** |
| 2026-06-30 | leanVM-b, a binary-field rewrite, created |
| 2026-09-02 | Last leanSpec commit: still KoalaBear, Poseidon1, 2,536-byte signatures |
| 2026-09-03 | leanVM-b merged: "leanVM now uses binary fields by default" (hash: BLAKE2s) |
| 2026-10-23 | BLAKE2s replaced by Keccak-256 |
| 2026-11-08 | Claims no longer serialized with the proof (bitfields carry them) |
| 2026-11-13 | "128 bits field" (challenge field reduced from GF(2¹⁹²) to GF(2¹²⁸)) |
| 2026-12-05 | "leanXMSS is one tree of height 32" (`2af6d8f4`); "proofs as bytes, with pruned Merkle openings" (`efe5a080`) |
| 2026-12-11 | Signatures with 18-byte hash values, 144 bits (`ae8153db`) |
| 2026-12-13 | "192-bit field, plain WHIR, 128-bit security" (`c2ca69cb`); this takes back the field change of 13 November |
| 2026-12-15 | "leanXMSS and leanSPHINCS at 160 bits" (`f8e8dad1`): 20-byte hash values |
| 2026-12-16 | "one prover" (`1dc25498`): the experimental prover becomes the only one, the older stable prover is deleted |

Table 27.3 - The two generations side by side

| | Generation 1 (devnets, mid-2026) | Generation 2 (leanVM main, 22 December 2026) |
|---|---|---|
| Signature name | leanSig / XMSS in leanSpec | leanXMSS |
| Signature, public key | 2,536 B, 52 B | 2,264 B, 40 B |
| Hash in signatures | Poseidon1 over KoalaBear | Keccak-256, cut to 20 bytes |
| Proof field | KoalaBear (31-bit prime) | GF(2⁶⁴), GF(2¹⁹²) |
| Where it runs | pq-devnet-2 to pq-devnet-5, leanSpec | leanVM repository; PQ-Gasper and PQ-DC branches use its signature size |
| Stated security of the proof | "roughly 124-bit classical and 62-bit quantum" (EIP-8292, June 2026) | "128-bit ROM (64-bit QROM) soundness" (README, 22 December 2026) |

NIST's lowest level asks for 128-bit classical and 64-bit quantum security. Generation 1 stayed a little below it,
which EIP-8292 acknowledged as "ongoing work". Generation 2 states exactly this level (README, 22 December 2026);
section 27.4.6 explains the words ROM, QROM and soundness. EIP-8292 adds a third signature
size: "the instance currently used by the leanVM aggregation engine is about 1.17 KiB". That was probably a
single-layer test instance in June 2026, but the sources do not confirm it. When you read a signature size, ask which
instance it belongs to.

> **Design decision: the hash and the field inside the prover**
>
> - **The question.** Which hash should the signatures and the proof system use, and over which field should the
>   prover compute? Revisited three times in 2026.
> - **The options.** (a) An algebraic hash (Poseidon2, then Poseidon1) over a small prime field (KoalaBear). (b) A
>   traditional hash (SHA-256, BLAKE2s/BLAKE3, Keccak-256) proven over binary fields. (c) A larger prime field such as
>   Goldilocks.
> - **The choice and the reason.** (a) first, because an algebraic hash is cheap to prove: it uses the field's own
>   operations. Then (b). The registry post (June 2026) wrote that "recent cryptanalysis ... (ePrint 2026/306) are
>   forcing us to reconsider relying solely on Poseidon2". Binary fields with GKR-proven Keccak removed the need for an
>   algebraic hash and also raised throughput: about 1,743 signatures per second on an M4 Max (README, 22 December
>   2026) against "~1k/s" quoted in June. The leanVM README lists "a traditional hash function (Keccak-256)" as a
>   security feature. The registry post judged (c) about 2 times slower.
> - **If we had chosen differently.** Staying with Poseidon would have kept leanSpec, the devnets and the test keys
>   valid, but would have rested the safety of every vote on a young hash family under active attack. KoalaBear also
>   carried hard caps ("capping leanVM at roughly 16M cycles and 2M Poseidons", registry post) that limit how many
>   signatures one proof may hold. The cost of the switch is real: the public key changed from 52 to 40 bytes,
>   leanSpec (last commit 2 September 2026) no longer matches leanVM, devnet keys are obsolete, and the key registry
>   must now be "hash-agile" (Chapter 41).
> - **Status.** Keccak and binary fields in leanVM main (since autumn 2026); leanSpec and the devnets still on
>   generation 1; the final choice is open.

## 27.4 The numbers, and how they moved

This section gives the four numbers a network engineer needs: proof size, proving time, verification time and memory.

**The current numbers first.** On an Apple M4 Max laptop, a proof of 1,300 leanXMSS signatures has 252.2 KiB. Making it
takes 0.746 s and 4.8 GiB of memory, and checking it takes 7.8 ms (leanVM README, 22 December 2026). A merge of 16 such
proofs into one gives 358 KiB and takes 1.2 to 1.9 s with 8 threads, depending on the machine. From these figures the
book takes two reference sizes: **252 KiB (258,048 bytes) for one aggregate and 358 KiB (366,592 bytes) for a merge of
16**. Section 27.4.5 has the full tables.

The subsections before it show how the numbers moved during 2026. You need them to read older posts and simulations,
which used the values of their month. Every number carries its machine and date. Do not mix rows from different tables:
they come from different code, different hardware and sometimes a different number of signatures.

### 27.4.1 Mid-2026: generation 1 on cloud machines

The leanBench harness ran the generation-1 prover (leanMultisig pin `9d53d2db`, the devnet-5 version, rate 1/4) on
Google Cloud c4 machines with Intel Xeon Platinum 8581C processors on 18 June 2026. Time is the median (p50) to
produce one single-message aggregate.

Table 27.4 - Generation-1 proving time and proof size, leanBench, 18 June 2026

| Machine (physical cores / threads, RAM) | 125 sigs | 250 sigs | 500 sigs | 1,000 sigs |
|---|---:|---:|---:|---:|
| c4-standard-4 (2 / 4, 14.6 GB) | 1.32 s | 2.46 s | 4.86 s | 9.93 s |
| c4-standard-8 (4 / 8, 29.4 GB) | 0.76 s | 1.41 s | 2.76 s | 5.63 s |
| c4-standard-16 (8 / 16, 58.9 GB) | 0.45 s | 0.87 s | 1.67 s | 3.26 s |
| c4-standard-32 (16 / 32, 117.9 GB) | 0.35 s | 0.63 s | 1.20 s | 2.44 s |
| Proof size | 188-189 KiB | 196-197 KiB | 207-209 KiB | 229-231 KiB |

Three facts stand out.

- **Proving time is linear in the number of signatures.** On c4-standard-16, 1,000 signatures take 7.2 times as long
  as 125 (3.26 / 0.45). That is about 3.3 ms of machine time per signature.
- **Cores help, but less and less.** Going from 2 to 16 physical cores (8 times more) cut the 1,000-signature time by
  4.1 times (9.93 / 2.44).
- **Proof size hardly moves**, as section 27.2.4 predicted.

EIP-8292 quotes the same suite with slightly different values: 1,000 signatures in "~11.0 s" (2 cores), "~3.7 s"
(8 cores) and "~2.6 s" (16 cores), with memory from "~1.5 GiB" to "~6.6 GiB". The EIP says only that its figures
come from "the leanSig/leanVM benchmark suite"; they are most likely other runs or other pins of the same benchmark.
The differences (about 7-14 %) show how far such numbers can move. leanBench labels c4-standard-8 the "Full
Node tier" and c4-standard-16 the "Attester tier".

The same month shows how fast the code moved. On 9 June 2026, an older pin on an older machine type (n1-standard-4,
two cores) needed 33.2 s for 500 signatures. On 18 June, the devnet-5 pin on c4-standard-4 (also two cores, a newer
processor) needed 4.86 s. Part of that factor of 6.8 is hardware, part is code. One more run helps to split them:
on 18 June the same n1-standard-4 machine type, with the leanMultisig main branch of that day (pin `3b246355`),
needed 12.6 s. So the code changes gave about a factor of 2.6 (33.2 / 12.6) on the same machine type, and the newer
processor, together with the different pin, about another 2.6 (12.6 / 4.86). This split is our arithmetic, and only
approximate, because the pins differ.

### 27.4.2 November 2026: generation 2

The leanVM README, read on 18 November 2026, reports one machine: an Apple M4 Max laptop (12 performance and 4
efficiency cores, 48 GB, CPU only), with the experimental prover.

Table 27.5 - Generation-2 leanVM, Apple M4 Max, README of 18 November 2026

| Workload | VM steps | Proof | Proving | Peak memory | Verifying |
|---|---:|---:|---:|---:|---:|
| 1,400 leanXMSS, rate 1/4 | 1,147,761 | 209.4 KiB | 0.885 s | 5.0 GiB | 4.522 ms |
| 2-to-1 merge of two 1,400-signature proofs, rate 1/2 | 431,087 | 270.5 KiB | 0.146 s | 0.9 GiB | 6.921 ms |

The project website (benchmark file of commit `29077b733`, 17 November 2026) measures one scenario on four machines:
one aggregate of 1,400 leanXMSS signatures (209 KiB), and one merge of 16 such aggregates into one (303 KiB). It
frames the scenario as 716,800 validators = 32 slots × 16 subnets × 1,400 signatures: every validator votes once per
32 slots, so each slot has 16 aggregates to make and one merge.

Table 27.6 - Generation-2 proving time on four machines, leanVM website, 17 November 2026 (all threads)

| Machine (cores / threads) | Aggregate 1,400 sigs | Merge 16 → 1 | Peak RAM |
|---|---:|---:|---:|
| Apple M4 Max (16 / 16) | 0.748 s | 0.829 s | 5.0-5.2 GB |
| Hetzner AX42, AMD Ryzen 7 PRO 8700GE (8 / 16) | 1.121 s | 1.333 s | 3.4-3.6 GB |
| Hetzner EX63, Intel Core Ultra 7 265 (20 / 20) | 0.871 s | 1.047 s | 3.1-3.4 GB |
| AMD EPYC 9355P server (32 / 64) | 0.242 s | 0.366 s | 3.4-3.7 GB |

With only 4 threads the times are 1.08-1.98 s for the aggregate and 1.23-2.26 s for the merge. The M4 Max row (0.748 s)
and the README (0.885 s) differ. The sources do not explain why; they come from different commits a day apart and
from different runs.

Tables 27.5 to 27.7 keep the numbers of 17-18 November, because the simulations of that month used them as input.
Section 27.4.5 gives the current numbers.

One more data point shows how numbers move even inside November. A measurement post using leanVM commit `df7d122`
(6 November 2026) reproduced the README of that time "exactly": 1,500 signatures, 1,227,023 VM steps and a 265.1 KiB
proof (ethresear.ch 26227). Twelve days later the README shows 1,400 signatures and 209.4 KiB. The step counts fit the
same cost formula (section 27.5.2). Most of the difference comes from the smaller challenge field: with that commit
(13 November), the proof of 1,400 signatures on the project website fell from 248 to 209 KiB.

### 27.4.3 What changed between June and November

No machine was measured in both June and November, so a clean comparison does not exist. The closest pair is two
8-core, 16-thread servers.

> **Example.** *Throughput on 8 physical cores.* June 2026, generation 1, c4-standard-16: 1,000 signatures in 3.26 s,
> that is 1,000 / 3.26 ≈ 307 signatures per second. November 2026, generation 2, Hetzner AX42: 1,400 signatures in
> 1.121 s, that is 1,400 / 1.121 ≈ 1,249 signatures per second. The ratio is about 4.1. This is our comparison across
> different machines: the processors differ (an Intel Xeon Platinum 8581C cloud VM versus a dedicated AMD Ryzen 7 PRO
> 8700GE desktop), and so does the instance (2,536-byte Poseidon signatures versus 2,404-byte Keccak leanXMSS
> signatures, and 1,000 versus 1,400 per proof). Read it as "about four times faster", not as a precise figure. On the
> 32-core EPYC, the November code reaches 1,400 / 0.242 ≈ 5,800 signatures per second.

For context, the team's own target in October 2025 was "1000 signatures aggregated per second", which then needed a
6× improvement (Discord, 11 October 2025). The devnet-2 plan in December 2025 sized its validator count at about 400
from the throughput of that time. On 18 November 2026 a laptop reached about 1.6 times the original target
(1,581 / 1,000). On 22 December, with wider hash values in the signatures, it reaches about 1.7 times (1,743 / 1,000).

Table 27.7 - The four network-relevant quantities, mid-2026 versus November 2026

| Quantity | Mid-2026 (generation 1) | November 2026 (generation 2) |
|---|---|---|
| Proof, about 1,000-1,400 signatures | 229-231 KiB for 1,000 (rate 1/4, leanBench) | 209.4 KiB for 1,400 (rate 1/4) |
| Proving, 8 physical cores | 3.26 s for 1,000 (c4-standard-16) | 1.12 s for 1,400 (AX42) |
| Proving, laptop | 14.8 s for 1,000 (M1 Max, older devnet-4 pin, 11 June) | 0.885 s for 1,400 (M4 Max) |
| Verification | not measured in the sources read | 4.5 ms (aggregate), 6.9 ms (2-to-1 merge) |
| Peak memory | ~1.5-6.6 GiB (EIP-8292) | 3.1-5.2 GB |

The laptop row mixes a jump of three generations of Apple processors with a code change; we show it because it is
what was measured, not as a fair ratio.

For a sense of how far the field has come: in May 2025, the hash-based comparison column of the lattice post
(ethresear.ch 22282) listed 8,192 signatures with a 1.7 MB proof, 5 s of proving on 4 threads and 106 ms of
verification.

### 27.4.4 Verification and hardware

**Verification** is the number that every node pays, and it is small. On the M4 Max it takes 7.8 ms for an aggregate
and 12.3 ms for a 2-to-1 merge (README, 22 December 2026). A node that receives 16 subnet aggregates and one merged
proof per slot spends about 16 × 7.804 + 12.327 ≈ 137 ms of one core on them. The verification time of a 16-to-1 merge
is not published, so this is an estimate. The asymmetry is the point of the design: one machine works for about a
second so that ten thousand machines work for a few milliseconds.

**Proving hardware** is the number that decides who can aggregate. The sources give these anchors:

- EIP-8292 (June 2026): aggregators at least at the EIP-7870 full-node baseline; "core count, more than clock speed,
  governs whether an aggregator meets its slot budget".
- Lean devnet-4 (May 2026): "8-core aggregator hardware identified as insufficient; 16-core minimum recommended".
- A leanVM developer (Discord, 29 June 2026): aggregation is CPU-based, so "the aggregator role just requires you to
  buy a laptop".
- No GPU is used in any of the measurements above.

> **Example.** *Could the home node in Lisbon aggregate one subnet?* Assume an 8-core desktop like the AX42 of
> Table 27.9. It proves 1,300 signatures in about 1.0 s with 8 threads. Receiving them: 1,300 × 2,264 bytes =
> 2,943,200 bytes; at 100 Mbit/s (12.5 MB/s) that is about 0.24 s, plus gossip duplicates. Sending the 252 KiB proof
> (258,048 bytes) to 8 mesh peers is 2,064,384 bytes; at 20 Mbit/s upload (2.5 MB/s) that is about 0.83 s. So the home
> node could aggregate one subnet, but sending the proof takes almost as long as proving it. A faster prover would not
> help much, because the upload link is then the limit. Chapter 28 does this arithmetic properly, with duplicates and
> deadlines.

### 27.4.5 December 2026: the current numbers

Three changes in December moved the numbers, and they pull in different directions.

- **The signature became cheaper to check.** On 5 December leanXMSS became one Merkle tree of height 32. A check fell
  from 186 to 100 Keccak-f permutations (Section 26.9.3).
- **Then the signature became wider.** Between 11 and 15 December its hash values grew from 16 to 20 bytes, for a
  higher security level (Section 25.4.4). A check now costs 126 permutations (Section 26.8.4).
- **The proof system moved to a larger field.** On 13 December the field of the random challenges grew from 128 to 192
  bits, for a higher security level of the proof (section 27.4.6).

Table 27.8 - leanVM README benchmarks on an Apple M4 Max: now and before

| Workload | 22 December 2026 | 7 December 2026 | 18 November 2026 |
|---|---|---|---|
| leanXMSS aggregation, rate 1/4 | 1,300 signatures: proof 252.2 KiB, 0.746 s, 4.769 GiB, 1,742.96 signatures/s, verifying 7.804 ms | 1,300 signatures: proof 204.4 KiB, 0.382 s, 2.715 GiB, 3,399.74 signatures/s, verifying 5.163 ms | 1,400 signatures: proof 209.4 KiB, 0.885 s, 4.995 GiB, 1,581.591 signatures/s, verifying 4.522 ms |
| Recursion 2 → 1, rate 1/2 | 321.4 KiB, 0.158 s, 1.065 GiB, verifying 12.327 ms | 247.0 KiB, 0.118 s, 0.685 GiB, verifying 7.913 ms | 270.5 KiB, 0.146 s, 0.9 GiB, verifying 6.921 ms |
| leanSPHINCS aggregation, 500 signatures, rate 1/2 | 362.0 KiB, 1.238 s, 7.389 GiB, 403.884 signatures/s, verifying 8.312 ms | 282.9 KiB, 0.723 s, 5.437 GiB, 691.462 signatures/s, verifying 6.173 ms | 294.1 KiB, 0.986 s, 4.574 GiB, 507.34 signatures/s, verifying 5.341 ms |

Within two weeks the throughput for leanXMSS fell to about half: 1,742.96 / 3,399.74 ≈ 0.51. The proof grew by 23 %.
Which change caused what? The README was updated after each step, so the steps can be compared:

```text
README of     signature   field      proof       proving   signatures/s
7 December    128 bits    128 bits   204.4 KiB   0.382 s   3,399.74
11 December   144 bits    128 bits   202.2 KiB   0.627 s   2,072.64
13 December   144 bits    192 bits   239.1 KiB   0.662 s   1,963.42
22 December   160 bits    192 bits   252.2 KiB   0.746 s   1,742.96
```

Compare the second line with the third: only the field changed. The proof grew by 18 % (239.1 / 202.2 ≈ 1.18), and the
throughput fell by 5 %. Now compare the lines where only the signature changed. The first step cost 39 % of the
throughput, the second 11 %, and the proof hardly moved (−1 % and +5 %). So **the larger field costs bytes, and the
wider signatures cost time**. The time does not follow the count of permutations alone, which grew only from 100 to 126.
The virtual machine must also move longer values around: its steps per signature grew from about 533 to about 850
(693,523 and 1,105,309 steps for 1,300 signatures). The comparison of the steps is ours; the README gives the raw
figures.

The project website measures the same scenario on four machines. It frames one slot as "665,600 validators = 32 slots ×
16 subnets × 1,300 signatures". So each slot has 16 aggregates of 1,300 signatures and one merge of the 16. The
aggregate has 251 KiB, the merge 358 KiB.

Table 27.9 - leanVM on four machines, leanVM website, commit `f8e8dad18` (15 December 2026)

| Machine (cores / threads) | Aggregate 1,300 sigs, 4 / 8 threads | Merge 16 → 1, 4 / 8 threads | Peak RAM, aggregate / merge (8 threads) |
|---|---:|---:|---:|
| ASUS NUC 14 Pro, Intel Core Ultra 7 155H (16 / 22) | 2.467 / 1.588 s | 2.798 / 1.878 s | 5.2 / 7.1 GB |
| Apple M4 Max (16 / 16) | 2.148 / 1.121 s | 2.356 / 1.281 s | 4.8 / 6.6 GB |
| Hetzner AX42, AMD Ryzen 7 PRO 8700GE (8 / 16) | 1.508 / 1.007 s | 1.838 / 1.335 s | 5.1 / 7.1 GB |
| Hetzner EX63, Intel Core Ultra 7 265 (20 / 20) | 1.585 / 0.944 s | 1.869 / 1.186 s | 5.1 / 7.1 GB |

The M4 Max needs 1.121 s here and 0.746 s in the README, because the README uses all 16 cores. The website counts one
thread per physical core, so the AX42 row with 8 threads already uses all cores of that machine.

> **Example.** *The 8-core desktop.* The AX42 proves 1,300 signatures in 1.007 s with 8 threads: 1,300 / 1.007 ≈ 1,291
> signatures per second. In November it reached about 1,249 per second with all 16 threads (section 27.4.3). So the
> gain from the one-tree signature was mostly spent on security. A committee of 1,537 signatures would take about
> 1,537 / 1,291 ≈ 1.19 s (our linear scaling).

The proof saves bytes from about 114 signatures on (258,048 / 2,264; section 27.2.4). The merged proof of 358 KiB is
366,592 bytes, as many as about 162 signatures.

**Why one tree.** Aggregation speed won. The **maximum transmission unit (MTU)** is the largest packet a network
path carries, usually 1,500 bytes. On the PQ-CL breakout call of 4 December 2026 the author of leanVM described two
options (the call's machine-made transcript). A signature below one MTU, about 1,200 bytes, would give "25% faster
aggregation"; a signature "slightly bigger than MTU" would make aggregation "almost 2x faster". The call took the
second. Our arithmetic gives the same order: 186 / 100 = 1.86 times fewer permutations per check. The wider hash values
came later, for security and not for speed. Section 26.9.3 records what the signer paid for one tree, above all a much
longer key generation.

**leanSPHINCS is no rival for aggregation.** leanSPHINCS is the stateless hash-based scheme for accounts
(Section 26.11.2). In Table 27.8 the prover handles 404 of its signatures per second, about a quarter of the leanXMSS
rate (403.884 / 1,742.96 ≈ 0.23). The reason is the work per check: 920 permutations against 126. Its proof for 500
signatures is also larger than the leanXMSS proof for 1,300, partly because the README uses a different code rate for
it. On 4 December 2026 Justin Traglia, an author of EIP-8530, wrote on Ethereum Magicians that a hybrid with
leanSPHINCS was considered, "but leanSPHINCS aggregates (with STARK proofs) were slower to produce & larger than
leanXMSS". For transactions there is no choice, because leanXMSS needs a signer with a counter. There the proof pays
off early: 362.0 KiB are 370,688 bytes, as many as about 55 raw signatures of 6,772 bytes. LambdaClass measured the
same workload in November with the 7,740-byte draft (ethresear.ch 26304; AMD Ryzen 9 9950X3D, leanVM commit `92a97c9`)
and found about 383-423 signatures per second. Chapter 39 follows the proofs into the transaction pool.

### 27.4.6 A proof is weaker than the signatures it replaces

The signatures aim at 160 bits (Section 25.4.4). The proof that stands for them in a block aims at 128 bits. The leanVM
README states it as "128-bit ROM (64-bit QROM) soundness". This subsection explains the words and the consequence.

**The words.** **Soundness** means that nobody can make an accepted proof of a false statement, except with a very small
probability. **ROM** is the **random oracle model**: a proof of security that treats the hash function as a random
function and counts the attacker's calls to it. **QROM** is the same with a quantum attacker, who may ask for many
inputs in superposition. The formal statement in the leanVM repository uses the closely related random permutation
model of Section 25.4.4. An attacker who makes Q calls of Keccak-f gets a false proof accepted with probability at most

```text
(Q + 2^14) / 2^128  +  (Q + 2^14)^2 / 2^255
```

The first term is luck with the random challenges: each try succeeds with probability about 2^-128. The second term
covers collisions among the 32-byte hashes of the proof's Merkle trees. Both terms reach about 1/2 when Q is near 2^127.
Against a quantum attacker the README claims half the bits, because a quantum search needs only about the square root of
the tries (Section 25.4). The formal part of leanVM covers classical attackers only (`formal/LIMITATIONS.md`), so no
formal proof stands behind the 64 bits. The README warns that its formal statements are "still under review".

The formula has one more limit, and it matters for blocks. It covers one proof. The proof in a block is made by
recursion: it proves that 16 other proofs are valid (Section 27.4.5). The formal part of leanVM covers one such step for
one node of the tree, and its README says plainly: "soundness across recursion levels is not proved". So for the merged
proof, 128 bits are the design goal of the authors and not yet a theorem.

**The consequence.** After aggregation, a block carries the proof and not the signatures. Suppose that Mallory wants a
block with votes that the validators never made. She has two ways. She can forge the signatures, which takes about
2^159 calls of Keccak-f. Or she can forge one proof, which takes about 2^127. She takes the cheaper way. So inside a
block, votes are protected at the level of the proof, about 128 bits, whatever the signatures offer.

The 160 bits still count wherever a signature is checked by itself: a vote on its subnet, the proposer's signature
on a block, a key registration in the deposit or registration contract (Chapter 41). And they protect the key. One limit
remains even there: the signing root of a vote has only 32 bytes, so finding two votes with the same root takes about
2^128 tries (Section 43.2.4).

**Why this is acceptable for now.** The sources give no explicit reason for stopping at 128 bits. Three observations are
ours:

1. **A key lives for years, a proof for minutes.** The public key stands in the registry, and an attacker can work on it
   as long as the validator exists. A forged proof is useful only while its votes still count for the fork choice or
   for finality.
2. **Proofs are easier to replace than keys.** A fork can switch the proof system for everybody at once. To replace the
   signature scheme, every owner must make and register a new key (Chapter 41).
3. **A stronger proof is larger.** The cost of a proof grows with the square of the security level, says the post on the
   160-bit level. From 128 to 160 bits that is a factor of up to 1.5625, so 252 KiB would become about 394 KiB (our
   estimate). The Merkle hashes inside the proof would also have to grow from 32 to 40 bytes.

> **Common mistake.** "The signatures have 160 bits, so an aggregate of them has 160 bits." A chain of checks is as
> strong as its weakest link. The verifier of a block never sees the signatures, so the strength of the block's votes
> is the strength of the proof.

> **Design decision: a 192-bit field and 128-bit soundness for aggregate proofs**
>
> - **The question.** How strong should an aggregate proof be when the signatures under it become stronger? Decided in
>   leanVM on 13 December 2026 (commit `c2ca69cb`), during the move of the signatures from 128 to 160 bits.
> - **The options.** (a) Keep the 128-bit field with its claim of "125-bit ROM (62-bit QROM)". (b) A 192-bit field with
>   128-bit soundness. (c) 160-bit soundness, to match the signatures.
> - **The choice and the reason.** (b). The post on the 160-bit level names leanVM as the first other component that
>   must follow, "because the higher security level requires it to bump up to a larger field size". With 128 and 64 bits
>   the proof reaches the usual lowest target for post-quantum security. Option (a) and generation 1 miss it by a few
>   bits.
> - **If we had chosen differently.** (a) would have kept proofs about 15 % smaller and proving about 5 % faster. (c)
>   would remove the difference to the signatures, but it would make every proof on the network up to 1.56 times
>   larger, and it would need wider Merkle hashes.
> - **Status.** Implemented in leanVM main, not production ready. The same post sees 160 bits as the goal for all of
>   Ethereum "over the next few years", so (c) may come later.

## 27.5 Recursion: aggregate versus merge

### 27.5.1 Proofs of proofs

One aggregator cannot hear all 24,600 votes of slot N in time, and cannot prove them all in time either (the decision
box in section 27.5.3 does the arithmetic). The work must be split: many aggregators each prove a part, and the parts
are combined. With BLS, combining is addition. With proofs, combining is **recursion**: a new proof whose program
verifies other proofs.

The lean team named the two operations in October 2025, and the folding design study uses the same words:

- **Aggregate**: raw signatures in, one proof out. Also called a **leaf** proof.
- **Merge**: several proofs in, one proof out. The program runs the proof verifier of section 27.2.3 on each child
  proof, inside the VM, and proves that it did so.

In leanVM both are the same guest program (`guests/lean_ethereum.py`). It accepts any mix of raw signatures and child
proofs of itself, and publishes claims that they support. A node has a size budget of 200,000 units: a child costs
8,200, each claim of a child 1, and each raw leanXMSS signature 16. So one leaf holds at most 12,500 signatures. One
merge takes at most 24 children, or 21 children of 1,300 signatures each (our arithmetic). A **claim** says who signed
what. It is
80 bytes long: the 20-byte root and the 20-byte public parameter of the key, then the 40-byte message. The number of
the one-time key is not part of the claim, because each signature carries it.

How is this statement bound to the proof? The public input is one Keccak-256 hash of 32 bytes, however long the list of
claims is. It covers five parts: a value that names the guest program and the version of the proof system, a digest of
the leanXMSS claims, a digest of the leanSPHINCS claims, a digest for blobs, and one evaluation of the program's
bytecode that the proof leaves open. The verifier gets the claims separately, or rebuilds them from a bitfield. It
makes three checks. Each list of claims must be strictly sorted, so that no claim counts twice. The proof must be valid
for this public input. And the open evaluation of the bytecode must be correct; the verifier computes it itself.

The
leanVM documentation (section "Ethereum use cases", December 2026) states the rule: "A node may publish any subset of
the signature claims supported by its raw signatures and verified children. The default is their sorted, deduplicated
union. The essential condition is coverage: every published claim must be justified, either directly at this node or
recursively through a child."

Three consequences matter for the network.

1. **Overlap is allowed.** Two partial aggregates that share signers can still be merged: the duplicate claims are
   verified and then counted once. BLS cannot do this: adding two aggregates that both contain Alice's signature
   counts her signature twice, and the result no longer matches a bitfield with one bit for Alice. So BLS aggregates
   combine only when their bitfields are disjoint. With proofs, an aggregator can merge whatever partial results it
   receives, without checking who overlaps with whom. The PQ-Gasper draft does not use this freedom. Its `MergeProofs`
   proves the lists of statements of its inputs one after another, and a proposer can include only one aggregate per
   committee.
2. **Different messages can be merged.** A merge may cover several attestation messages (several heads or targets) in
   one proof. leanSpec calls this a `MultiMessageAggregate`. A related operation, `split_by_message`, recovers the
   proof for one message from a block-level proof ("proof disaggregation", adopted for devnet-5 in April 2026).
3. **A signature cannot be taken out, but a claim can be carried over.** Suppose that a block with Bob's vote is
   reorged away. A later proposer cannot get Bob's signature out of the old proof. In leanVM it can make a new proof
   instead: the old proof becomes the child, and the new node publishes only Bob's claim. This costs one recursion
   step, and the result is again a proof of hundreds of KiB, even for one vote. The software of generation 1 offers
   only a split by message (`split_by_message`), and the PQ-Gasper draft has no function to narrow a proof. Today's
   fork choice relies on re-including votes after reorgs, and the lean devnet notes call the "repacking mechanism
   TBD". With BLS nobody can remove a signature from an aggregate either, a consensus developer pointed out.

### 27.5.2 What a merge costs

A measurement post by Arian Araghi (ethresear.ch 26227, 9 November 2026; leanVM commit `df7d122`, Apple M2 with 8 GB)
gives a cost model in VM steps, which do not depend on the machine:

```text
leaf of N signatures: ≈ 18.5k + 805.7 × N steps  (186.5 Keccak calls per sig.)
merge of n children:  ≈ 19.4k + 186.8k × n steps (children of 250 sigs)
```

Check the first line against the README: 18,500 + 805.7 × 1,400 = 1,146,480 steps, against 1,147,761 measured. So
one child inside a merge costs as many steps as about 186,800 / 805.7 ≈ 232 signatures. More than half of that
(55 %) is checking the child's WHIR commitment openings. By this model a merge of 16 children is about
19,400 + 16 × 186,800 ≈ 3.0 million steps, about 2.6 times the 1.15 million steps of a 1,400-signature leaf. Yet
Table 27.6 shows the 16-to-1 merge only 11-51 % slower than the aggregate. Steps are therefore not a uniform measure
of proving time across different kinds of job (a leaf's steps include many Keccak precompile calls, which are proven
separately); compare step counts only between jobs of the same kind. Note also that the model was fitted on children
of 250 signatures at an older commit, and on the signature of November. By chance the current signature costs about
the same: the README of 22 December gives 1,105,309 steps for 1,300 signatures, about 850 per signature with the fixed
part included, against 1,147,761 / 1,400 ≈ 820 in November (our arithmetic). A merge of two children takes 459,609
steps now. The model gives 19,400 + 2 × 186,800 = 393,000, so a child costs somewhat more than in the model. If the
fixed parts are unchanged, one child now costs as many steps as about 263 signatures (our arithmetic).

The merged proof grows only little with the number of children: 321.4 KiB for 2-to-1 at rate 1/2 (README, 22 December)
and 358 KiB for 16-to-1 (website, 15 December). In June, leanBench trees at rate 1/4 ended in root proofs of
192-230 KiB for fan-in 2 to 8.

Merge times moved even faster than leaf times.

Table 27.10 - Time to merge proofs, as reported over 2026

| When | Source | Machine | Merge | Time |
|---|---|---|---|---:|
| January 2026 | lean call notes | not stated | 2 → 1 | 1.3 s |
| June 2026 | registry post 25040 | not stated | 2 → 1 | "less than a second" |
| June 2026 | leanBench, derived (see below) | c4-standard-16, 8 cores | 2 → 1 / 4 → 1 / 8 → 1 | 0.95 / 1.90 / 3.80 s |
| June-July 2026 | devnet-5 call notes | 8-core machines | block-level proof | 2.5-2.8 s |
| July 2026 | lean call notes | not stated | 2 → 1 | about 500 ms |
| October 2026 | talk at a Cambridge workshop (K. Salakhiev), slide "Assumptions" | not stated; assumed values, not a measurement | 2 → 1 / 4 → 1 / 8 → 1 | 0.3 / 0.6 / 1.2 s |
| November 2026 | leanVM README | M4 Max | 2 → 1 | 0.146 s |
| November 2026 | leanVM website | AX42, 8 cores / EPYC, 32 cores | 16 → 1 | 1.333 s / 0.366 s |
| 5-7 December 2026 | leanVM README; website | M4 Max; AX42, 8 threads | 2 → 1; 16 → 1 | 0.118 s; 0.920 s |
| 15 December 2026 | leanVM website | four machines, 8 threads | 16 → 1 | 1.186-1.878 s (AX42 1.335 s) |
| 22 December 2026 | leanVM README | M4 Max | 2 → 1 | 0.158 s |

The June leanBench row is our derivation. leanBench reports the time of a whole tree, leaves included. On
c4-standard-16, a tree of 8 leaves of 500 signatures took 17.18 s and one 500-signature leaf 1.67 s, so the merge alone
took about 17.18 − 8 × 1.67 = 3.8 s. This assumes that the tree time is the sum of leaves proved one after another
plus the merge; the summary says only that tree times include the leaves. The same method gives
4.29 − 2 × 1.67 = 0.95 s for fan-in 2 and 8.59 − 4 × 1.67 = 1.9 s for fan-in 4. The trees with smaller leaves give
similar merge times (for fan-in 8: 7.27 − 8 × 0.45 ≈ 3.7 s with leaves of 125), which supports the assumption.

> **Example.** *One merge, June against November, on 8 cores.* June: merging 8 children of 500 generation-1 signatures cost
> about 3.8 s on c4-standard-16 (our derivation above), so about 0.47 s per child. November: merging 16 children costs
> 1.333 s on the AX42, about 0.08 s per child. That is about six times less per child, on a comparable machine class.
> The current figure, 1.335 s with 8 threads, is almost the same, although the proofs have become larger.

The same post found a trap that a linear cost model cannot see. The prover pads each table of the trace to a power of
two. When the total committed size of a merge crosses 2²⁵ words into 2²⁶, the proving time jumps by 1.4-1.8 times
for about 3 % more data (on the 8 GB M2). The practical rule: choose leaf size and fan-in so that the merge stays
below the step. For 1,500 signatures, five leaves of 300 instead of six of 250 cut the time to the final proof from
3.11 s to 2.24 s, with no protocol change. The post notes that leanBench's topology explorer, which predicts
feasibility from linear fits, smooths over this step. For network designers the lesson is simple: the shape of the
aggregation tree (how many signatures per aggregator, how many children per merge) changes the proving time by tens of
percent, so it must be chosen with the prover, not only with the gossip topology.

### 27.5.3 Three levels

EIP-8292 names three levels of aggregation and gives them to two roles:

- **Leaf (signature) aggregation**, by an aggregator, per attestation message.
- **Recursive (proof) aggregation** of partial aggregates of the same message, by aggregators.
- **Block-level proof aggregation**, "performed by the proposer, not by aggregators": the proposer folds the
  per-message aggregates into one block proof that covers at most `MAX_ATTESTATIONS_DATA = 8` distinct attestation
  messages.

In lean consensus (leanSpec, devnet-5 onward) the block carries exactly one proof, `SignedBlock.proof` of type
`MultiMessageAggregate`, which covers all included attestations **and** the proposer's own signature over the block
(Chapter 29). In the PQ-Gasper draft the block body carries one `proof: AttestationProof`, which the proposer builds
with `stark.MergeProofs`; there a block may hold up to `MAX_ATTESTATIONS_PQ = 16` attestations. A block of Izar has
none of the three levels: it carries the signatures themselves.

```mermaid
flowchart TD
    subgraph votes["raw votes on one subnet"]
        direction LR
        V1["V1"] ~~~ V2["V2"] ~~~ V3["V3"] ~~~ VD["..."] ~~~ V1300["V1300"]
    end
    A["<b>aggregator: Aggregate</b><br/>leaf proof, ~252 KiB<br/>0.94-1.59 s, 8 threads"]
    L["16 leaf proofs,<br/>one per subnet"]
    M["<b>Merge 16 → 1</b><br/>~358 KiB<br/>1.19-1.88 s, 8 threads"]
    P["<b>including proposer</b><br/>block-level merge,<br/>≤ 8 messages"]
    B(["<b>block proof</b><br/>lean:<br/>MultiMessageAggregate,<br/>≤ 512 KiB"])
    votes -- "2,264 B signature each,<br/>gossiped on the<br/>attestation subnet" --> A
    A --> L --> M
    M -- "lean: slot N+1<br/>PQ-Gasper since 18 Nov:<br/>slot N+2" --> P
    P --> B
```

The picture follows one attestation message of slot N from the raw votes to the block; of the 16 subnets, only one is
drawn. Sizes and proving times are those of the website benchmark of 15 December 2026 (Table 27.9, 8 threads). The
proposer that includes the votes is the proposer of slot N+1 in lean consensus, and of slot N+2 in PQ-Gasper since 18
November.

Who performs the 16-to-1 merge, and when, is a topology question that the website benchmark leaves open; Chapter 28
discusses the candidates. In devnet-5, the last step was the slowest: the call notes record that the "root cause of
finality lag" was "recursive proof aggregation during block proposal, not XMSS row signatures".

> **Design decision: recursion depth and who merges**
>
> - **The question.** How many levels of proofs between raw votes and the block, and which role proves each level?
>   Worked out through the lean devnets (December 2025 to June 2026) and written down in EIP-8292 (June 2026).
> - **The options.** (a) Flat: one prover proves all of a slot's signatures, no recursion. (b) Leaf proofs only; the
>   block carries several proofs side by side (devnet-3: the proposer concatenated subnet aggregates). (c) Leaf proofs
>   plus one merge per message, plus one block-level merge by the proposer (devnet-5, EIP-8292). (d) Deeper trees, for
>   example binary-tree propagation among aggregators (planned for devnet-5, then replaced).
> - **The choice and the reason.** (c). Each level adds one proving step (0.16-1.9 s in December 2026) and one gossip
>   hop to the critical path, so the tree should be as shallow as the work allows. One block-level proof keeps the
>   block small and gives every node exactly one proof to verify. Proof disaggregation ("removes binary tree
>   complexity", call notes, April 2026) made the deeper tree of (d) unnecessary.
> - **If we had chosen differently.** (a) For the 20,800 signatures of the December website scenario (16 × 1,300),
>   one AX42 at about 1,291 signatures per second would need about 16 s, longer than a slot. leanVM does not even
>   allow it: one proof takes at most 12,500 raw signatures (section 27.5.1). That one node would also have to
>   receive 20,800 × 2,264 bytes ≈ 47.1 MB first. (b) Eight separate proofs of 252 KiB make about 2.1 MB of
>   proofs per block, against at most 512 KiB for one merged proof; a client developer estimated "2 MB" for 8
>   aggregates before learning that they can be merged. (d) Each extra level costs at least another 0.16-1.9 s plus a
>   hop. The honest price of (c): the proposer must prove on its own critical path, which took
>   2.5-2.8 s on 8-core machines in devnet-5, and to repack one vote after a reorg costs one more recursion step.
> - **Status.** Devnet (pq-devnet-5, generation 1); Specified as levels in EIP-8292 (Draft); the PQ-Gasper draft uses
>   per-committee aggregates plus one `MergeProofs` by the proposer (Specified, in no fork). The aggregates of one
>   committee ran in the devnets of 8 to 12 December (Section 27.8).

## 27.6 Who proves: the aggregator role

BLS aggregation is so cheap that the beacon chain hands it to randomly chosen ordinary validators, who prove their
selection with a signature (Chapter 21). Proof-based aggregation breaks both halves of that arrangement. Izar needs no
such role: PQ Orbit has no aggregators, and the topic for aggregates is removed. The question returns with the design
after it.

First, proving is heavy. EIP-8292 states the problem: proving is "heavier than a typical home-staking machine should
be expected to do on the slot's critical path. If every validator (or every committee aggregator) had to prove, the
network would either centralize proving onto whoever has the hardware or miss slots." Second, the beacon chain's
secret selection uses the fact that a BLS signature on a given message is unique. A hash-based signature is not
unique, so a validator could try several signatures until one "selects" it. For the same reason, Izar replaces the
signature-based RANDAO with a separate commitment, as PQ-Gasper did before it (Section 31.6.5).

The designs on the table:

- **Opt-in aggregators (EIP-8292, Draft, June 2026).** Any node may set an `is_aggregator` flag. It must subscribe to
  at least one subnet, prove one aggregate per distinct message, and gossip it. It should finish the proof within
  leanSpec's aggregation interval; a later one is of no use to the proposer.
  A node whose validators hold at least `SUBNET_COMMITTEES * 32 ETH` "SHOULD act as a *super-aggregator*" and cover
  all subnets, by analogy with PeerDAS super-nodes. There are no explicit rewards yet. The lean devnets use this model
  with a static flag.
- **Sampled aggregation committees (PQ-Gasper branch, November 2026).** `AGGREGATORS_PER_COMMITTEE = 4`, chosen in
  advance by effective balance for each of 16 committees, so at most 64 proofs per slot instead of up to 1,024 BLS
  aggregates. The four take turns. An aggregator does not broadcast its aggregate if it has already received one that
  contains all of its attesters. A gossip rule that forwarded only the aggregate with the most attesting balance was
  in the
  branch for one day (17-18 November) and was abandoned (Chapter 28, Section 28.8.1).
- **Partly decided (PQ-DC).** Decoupled consensus, EIP-8453, has been a feature on top of PQ-Gasper in branch `pq`
  since 29 November 2026. There the aggregators of finality votes are the aggregation committee, four per committee.
  For head votes the text still says "*TODO*: Specify aggregator selection for head votes." The earlier branch
  `pq-dc` (17 November) left both open.

The role has opponents. A consensus client developer wrote on Discord (29 June 2026): "my main concern is the new
aggregator role. I dislike the fact that offchain forkchoice may have a different view than onchain forkchoice and
therefore finality because of aggregators only including some attestations". The defenders answer that proving needs
only commodity CPUs ("buy a laptop") and that several aggregators per subnet remove any single point of failure.

> **Design decision: a dedicated proving role**
>
> - **The question.** Who turns raw signatures into proofs? Debated from the first devnets; drafted in EIP-8292 (7
>   June 2026); answered differently by the PQ-Gasper draft (17 November 2026); avoided by PQ Orbit (22 December
>   2026).
> - **The options.** (a) Every committee member may aggregate, as with BLS. (b) The proposer aggregates everything
>   (devnet-2). (c) An opt-in role for nodes with enough hardware (EIP-8292). (d) A small committee sampled by balance
>   (PQ-Gasper). (e) No aggregators at all: keep BLS for votes with short-lived keys certified by post-quantum
>   signatures (section 27.7.4). (f) No aggregators, because few validators vote (PQ Orbit).
> - **The choice and the reason.** (f) for Izar, because it can ship without a prover. For a chain in which everybody
>   votes: (c) in the lean line, (d) in PQ-Gasper. Both follow from the asymmetry of section 27.4.4: proving costs
>   about a second of a many-core machine, verifying costs milliseconds. EIP-8292: "keeps the expensive work where the
>   hardware is, while signature *verification* stays inexpensive for everyone else".
> - **If we had chosen differently.** (a) A home node with 2 cores would need about 9.9 s for 1,000 generation-1
>   signatures (June 2026), far beyond any aggregation window; random duties would land on such machines and slots
>   would miss. (b) The proposer would receive every raw signature (about 56 MB in slot N) and prove for tens of
>   seconds; the devnet-2 plan called it a "good stepping stone", not a goal. (e) avoids the role entirely, but its
>   own costs are large (section 27.7.4). The honest cost of (c) and (d): liveness and inclusion now depend on a
>   smaller set of better equipped nodes, and EIP-8292 calls "prover centralization" "the principal open risk". Known
>   aggregators in (d) are also known targets for denial of service.
> - **Status.** Specified as a role in EIP-8292 (Draft); devnet (static flag); Specified in the PQ-Gasper draft, in no
>   fork; open for head votes in EIP-8453. (f) is Scheduled for Izar. Incentives, selection details and failure
>   handling are in Chapter 28.

## 27.7 Alternatives

### 27.7.1 Folding instead of full verification

Full-verifier recursion is expensive: section 27.5.2 showed that checking one child costs as much as about 232
signatures. **Folding**, also called **accumulation**, is a different trick. Instead of fully verifying a child proof,
the merging node combines the child's pending claim with its own into one new pending claim, using a cheap step. Only
at the end does one prover, the **decider**, produce a real proof of the last claim. The folding design study
(23639, December 2025) called full recursion "Path A" and folding "Path B", and gave no numbers.

For the network the key difference is what travels. A folding step needs the children's **witnesses**, the large
internal data, not only their short proofs. The design study says this plainly: Path B "pushes complexity out of the
cryptographic core and into the P2P protocol layer", which must solve "witness data availability".

The measurement post of November 2026 (26227) tested three folding designs inside one aggregator, against leanVM:

- Folding the leanXMSS verifications directly: about 1.9 s per signature with the WARP research code, against about
  4.1 ms in leanVM, so about 450 times slower (the post marks this ratio as inferred from measured rates).
- Folding the whole leanVM step relation: 260 ns per witness element against leanVM's 55 ns per committed word, 4.7
  times slower before the final decider is even counted.
- Accumulating the children's commitment openings across merges: each step spends about 57,000 VM steps to save at
  most 46,000.

And the network cost: "An accumulator would have to carry its leaf's witness (about 1 GiB at 1,500 signatures)
instead of a 265 KiB proof."

> **Design decision: full-verifier recursion rather than folding**
>
> - **The question.** How should a merge combine child proofs? Framed in December 2025 (23639), measured in November
>   2026 (26227).
> - **The options.** (a) Full-verifier recursion in a zkVM (Path A, leanVM). (b) Lattice-based folding (for example
>   Neo). (c) Hash-based accumulation (WARP, Arc), with a final decider.
> - **The choice and the reason.** (a). It is general: the same program verifies leanXMSS, leanSPHINCS, blob encodings
>   and any child proof. Every gossiped object is a complete, self-standing proof. The November measurements found no
>   case where (c) beats it inside an aggregator, and (b) would bring lattice assumptions back into a design built to
>   avoid them.
> - **If we had chosen differently.** With (c), every merge across the network would need the children's witnesses:
>   about 1 GiB for a 1,500-signature leaf instead of a 265 KiB proof, which no gossip network can move within a
>   slot. Folding would at best be an optimisation between proofs that one machine already holds. The honest case for
>   folding: the design study expected it to be faster per merge, and the post itself lists folding over small and
>   binary fields as unexplored; a better scheme could change the constants (but not the witness-size argument).
> - **Status.** Path A in use (devnets, leanVM); Path B Proposed and, as of November 2026, disfavoured by
>   measurement.

### 27.7.2 Lattice-based aggregation

Lattice signatures such as Falcon have algebraic structure, so they can be aggregated with lattice-specific proof
systems. The best-documented result (Nevado, Kim and Stopar, ethresear.ch 22282, May 2025) aggregates 10,000
Falcon-512 signatures with LaBRADOR into a 74.07 KB proof, in 5.95 s of proving and 2.65 s of verification, on one
thread of a laptop processor. The proof is less than a third of a leanVM proof. But verification takes 2.65 s on every
node, against about 8 ms; the authors themselves wrote that "the verification time stands out as the biggest obstacle
for adoption". Ethereum's choice of hash-based signatures over lattices (Chapter 26) also rests on the
conservativeness of hash assumptions, so lattice aggregation would reopen that decision. Status: Proposed (research),
not pursued for consensus as of December 2026.

### 27.7.3 Fewer signatures per slot

If fewer validators sign in each slot, there is less to aggregate, or nothing at all. This was the alternative that
won for the first fork. Four versions appear in the sources:

- **Rotation.** The leanVM website scenario lets each validator vote once per 32 slots, so 665,600 validators make
  20,800 signatures per slot, as today's beacon chain does with epochs.
- **A small heartbeat committee.** About 256 validators vote on the head in each slot, with signatures sent raw
  (256 × about 2 KB, about 0.5 MB, as stated on Discord in June 2026; 256 × 2,264 = 579,584 bytes today). The full set
  votes for finality in the background. Below the crossover of section 27.2.4 (about 114 signatures) raw signatures are
  cheaper than a proof. At 256 they cost 2.2 times the bytes of a proof, but no proving time. They also keep the full
  160-bit level of the signatures, which a proof does not (section 27.4.6).
- **PQ Orbit (EIP-8558).** This is the version Scheduled for Izar. In each epoch 7,168 core validators and 1,024 others
  vote, so a slot has 256 votes. All votes of a slot are 616,448 bytes on the wire, and the largest block carries 1,024
  signatures, 2,318,336 bytes. Only the core counts for finality. Section 31.6 describes the design and its price.
- **Decoupled consensus with post-quantum signatures (PQ-DC, EIP-8453).** A small group of head votes per slot on
  the critical path, and a finality gadget in which every validator votes once per 8-slot round, off the critical
  path. The commit message of the first draft (17 November 2026) gives the motive: "The aggregation load of PQ-Gasper
  looks infeasible within a slot." In the version in branch `pq`, a validator learns from a private lottery whether it
  holds a ticket to vote in a slot. 512 tickets are expected per slot, "an expectation, not a bound". Each head vote
  also carries a VRF proof of its ticket: a 40-byte secret value and 32 sibling hashes of 40 bytes, 1,320 bytes in
  total. So the whole message has 3,633 bytes, and 512 of them cost 1,860,096 bytes, about 1.9 MB, if sent raw (our
  arithmetic).

These are consensus designs, and Chapter 31 compares them. For this chapter the point is that proofs and fewer signers
complete each other. With 256 votes a slot, a chain works without proofs. If all validators shall vote again, it needs
them.

### 27.7.4 Short-lived BLS keys

In June 2026 a consensus client developer proposed on Discord to keep BLS for votes. Every epoch, each validator would
derive a fresh BLS key from its post-quantum secret, announce it with a post-quantum signature and a proof of correct
derivation, and then vote with BLS, so that "anyone can aggregate" again. A quantum attacker would need to break each
short-lived key within its short life.

Two objections came back. A leanVM developer computed that every validator would have to download about one million
derivation proofs of about 128 KiB per epoch, about 128 GiB (about 10 GiB even with a 10 KiB proof). Earlier, in May
2026, Justin Drake had noted that ephemeral keys interfere with slashing and that "re-registration ... every few
minutes would be expensive", while allowing that ephemeral keys "may work as a temporary solution for the p2p layer".
The proposer of the idea later reported that other cryptographers claimed a way to do it "without a ZK Snark and with
less than 1Kb per message"; no written design was found in the sources. Status: Idea.

## 27.8 What changes in the post-quantum era: status and open questions

This whole chapter describes the post-quantum replacement, so this section does what the others do in a sentence:
it says what is real, what is moving, and what to re-check.

Table 27.11 - Status of the mechanisms in this chapter (23 December 2026)

| Mechanism | Status |
|---|---|
| BLS aggregation of attestations | Mainnet since Phase 0 (December 2020); breaks under a quantum computer (Chapter 25) |
| Votes without aggregation: 256 per slot, signatures in the block (PQ Orbit, EIP-8558) | Scheduled for Izar (22 December 2026); first devnet, orb-devnet-0 |
| Proof-based aggregation, generation 1 (leanMultisig/leanVM, KoalaBear, Poseidon) | Devnet: the lean devnets pq-devnet-2 to pq-devnet-5 (January to July 2026) |
| Proof-based aggregation, generation 2 (leanVM, binary fields, Keccak) | Implemented in the leanVM repository, not in leanSpec or a lean devnet, in no fork; "not (yet) production ready" |
| leanXMSS at the 160-bit level (2,264-byte signature, 126 permutations per check) | Specified: `ethereum/lean-xmss` since 14 December 2026, leanVM main since 15 December 2026, `specs/izar/`; Scheduled for Izar; under audit |
| Aggregate proofs with 128-bit soundness over a 192-bit field | Implemented in leanVM main since 13 December 2026; formal statements "under review" |
| Recursive merge per message, one proof per block, `MAX_ATTESTATIONS_DATA = 8` | Devnet (pq-devnet-4 and pq-devnet-5); in leanSpec |
| Aggregator role, super-aggregator | Specified: EIP-8292 (Draft, 7 June 2026) |
| `stark.ProveAggregates` / `MergeProofs` / `VerifyAggregates`, 4 aggregators per committee | Specified: consensus-specs branch `pq` (PQ-Gasper), in no fork; statements without a leaf index since 4 December 2026; reference code concatenates signatures |
| Folding / accumulation for merges | Proposed; measured and disfavoured (November 2026) |
| Lattice aggregation (LaBRADOR) | Proposed (research, May 2025) |
| Short-lived BLS keys certified by PQ signatures | Idea (Discord, June 2026) |

**Does aggregation have to come first? No longer.** Until December 2026 every plan for post-quantum votes had the
proof system on its critical path. The roadmap on pq.ethereum.org (June 2026) placed "PQ attestations, real-time CL
proofs, leanVM" together at fork L*. PQ-Gasper would have brought votes and proofs forward together. On 22 December
2026, on the call ACDC #194, the developers chose PQ Orbit for Izar. Izar needs only the signature scheme, which is
much smaller and easier to audit than a prover.

The readiness of leanVM was one reason. On the call ACDC #193 (10 December) the statements differed widely. Ben
Edgington reported that Justin Drake "is, very bullish on LeanVM being production-ready by March the 1st" (01:18:09).
Kevaundray Wedderburn said: "LeanVM's not going to be ready for Q1" (01:18:42). Another participant named "maybe July"
for a rushed schedule (01:16:59). Tom Wambsgans, the author of leanVM, expected "extreme confidence" in the correctness
of the specification "by 31 January", because it is written and checked in the proof language Lean (01:20:53). For the
fast prover in Rust they saw "a little more unknowns" (01:21:40). These are opinions, not a
schedule. (The transcripts are made by machine.) The plan of the EF's post-quantum team, a review draft of 23
December, says that leanVM is ready at the end of July 2027 (pq.ethereum.org/plan).

**What aggregation is for now.** First, it is the way back to a chain in which every validator votes. EIP-8558 wants
to be replaced when aggregation is ready. The EF's plan speaks of "a later fork" and leaves the choice between
PQ-Gasper and PQ-DC open. In the chat of ACDC #194 one participant wrote "J* headliner: leanVM and remove orbit",
where J* is the fork after Izar. That is an idea, not a decision. Second, the execution layer needs proofs for the
large signatures of transactions (EIP-8288, Section 39.5), and that work does not depend on the design of the votes.
Third, blobs may use the same machine (Chapter 40).

Work on the network side goes on as well. Between 8 and 12 December 2026 three devnets sent aggregates for the first
time in a beacon chain with post-quantum votes, with 65,536 validators on 182 validator nodes. They are called
pq-devnet-2 to pq-devnet-4, but they are not the lean devnets of the same names (Chapter 36). A slot carried 1 to 16
proofs of about 175 to 213 KB. With 16 committees and gossipsub, the 95th percentile of the time until a node held the
aggregate of a committee was 0.5 s for supernodes and 12.3 s for small nodes with 15 Mbit/s of upload (Kamil
Salakhiev, "Devnets 2-4 networking report"). So the proof is only half of the problem: a few hundred KB must also
reach everybody in time. Chapters 28 and 35 treat this.

Open questions to follow:

1. **Whether the parameters survive the audit.** leanSpec and the lean devnets use generation 1, leanVM uses
   generation 2. The leanXMSS repository warns that its parameters "may change for security reasons". A change of the
   signature changes most sizes and times in this chapter.
2. **Security level of the proof.** The signatures aim at 160 bits, the aggregate proof at 128 (section 27.4.6).
   Nobody has published what a 160-bit proof costs in bytes and seconds.
3. **Signatures per aggregator, fan-in and depth.** The measurement post asked leanSpec directly: "what aggregation
   interval and how many signatures per aggregator should we target?" `SUBNET_COMMITTEES` in EIP-8292 is "TBD".
4. **Hardware minimum and incentives** for aggregators (EIP-8292 open questions).
5. **Repacking votes after reorgs.** leanVM can publish chosen claims of an old proof in a new one, at the price of a
   recursion step. No consensus draft says who does this, and when.
6. **Proof size against proving time**: the rate setting, and whether 128 KiB proofs are worth 300 ms more on the
   critical path.

What to re-check when you read this chapter later? First, the leanVM README benchmarks: they changed twice in November
2026 and four times in December. Next, the headline feature of the fork after Izar. Then the `LOG_INVERSE_RATE` and
proof cap in leanSpec, and `MAX_STARK_PROOF_SIZE` in the consensus-specs branch `pq`.

Return now to the problem of section 27.1, for a chain in which every validator votes. There, slot N's 24,600 votes no
longer need 56 MB of signatures in a block and 10 s of verification on every node. They can become a handful of proofs
of about 252 KiB each, merged into one block proof of at most 512 KiB, which every node checks in about ten
milliseconds. That part is solved, at least in benchmarks. A new problem has taken its place. Someone must first
collect about 2.3 KB per vote (a leanXMSS signature). Then it must spend about a second of a many-core machine per
proof, gossip a 252 KiB object, possibly merge again, and hand the result to the next proposer. All of this happens
inside a slot whose deadlines were set for 96-byte signatures. Where those aggregators sit in the network, how the raw
signatures reach them, and whether the clock is long enough, is the subject of Chapter 28.

## Summary

- Hash-based signatures cannot be combined by arithmetic: N leanXMSS signatures cost N × 2,264 bytes and N
  separate verifications. Slot N with 24,600 votes would carry about 56 MB of signatures.
- The first post-quantum fork, Izar, avoids the problem: in PQ Orbit 256 validators vote in a slot, and the block
  carries their signatures (579,584 bytes). No scheduled fork needs aggregate proofs.
- For a chain in which all validators vote, the replacement is a succinct hash-based proof of the statement "for each
  of these public keys I know a valid signature on this message". Each signature carries its own leaf, which is not
  public input. The verifier rederives keys from a bitfield and the registry and never sees the signatures.
- The prover runs all signature checks inside a small virtual machine, commits to the execution trace with Merkle
  trees and answers random queries; the proof grows roughly with the logarithm of the number of signatures, so 125 to
  1,000 signatures move it only from about 185 to 227 KiB (June 2026).
- Below about 114 signatures, raw signatures are smaller than a 252 KiB proof. For 1,300 signatures a proof is about
  11 times smaller than the raw signatures, but still about 2,700 times a BLS aggregate.
- Proving time is linear in the number of signatures and is the expensive part. In December 2026, 1,300 signatures take
  0.746 s on an M4 Max laptop (1,743 per second) and about 1.0 s on the 8-core AX42 with 8 threads, with about 5 GB of
  memory. Verification takes about 8 ms. In June 2026 an 8-core machine needed about 3.3 s for 1,000 signatures.
- Two changes for security made the proofs of December larger and slower. The larger field of the proof system costs
  bytes, and the wider hash values of the signatures cost time.
- An aggregate proof aims at 128-bit security and the signatures at 160 bits. The votes in a block are only as safe as
  the proof. The 160 bits protect the long-lived keys and every signature that is checked by itself.
- Between June and November 2026 the stack moved from a 31-bit prime field and Poseidon to binary fields and
  Keccak-256, and throughput on comparable 8-core machines rose about four times (our estimate across different
  machines and signature instances); leanSpec and the devnets have not
  followed yet.
- Recursion merges proofs into proofs of similar size. Merges may overlap and may span several messages. A signature
  cannot be extracted, but in leanVM a new proof can publish chosen claims of an old one. One child costs about as many
  steps as 232 signatures, and padding to powers of two makes proving time jump at size thresholds.
- Three levels exist: leaf aggregation and same-message merges by aggregators, and one block-level merge (at most 8
  messages in lean consensus) by the proposer.
- Because proving is heavy and hash-based signatures are not unique, aggregation by proofs needs an opt-in or sampled
  role (EIP-8292, PQ-Gasper) instead of a secret random duty; centralisation and incentives are open.
- Folding was measured and lost inside an aggregator and would need about 1 GiB of witness per hop; lattice
  aggregation verifies too slowly; reducing the number of signers is the way of the first fork, at the price of less
  stake behind finality.

## Check yourself

1. Using the December 2026 numbers (252 KiB proof, 2,264-byte signature), compute the number of signatures at which
   a proof and the raw signatures have the same size. What does this suggest for a committee of 256?
2. Why does doubling the number of signatures add only a few KiB to the proof, but double the proving time?
3. Alice and Bob are both in two partial BLS aggregates. Why can these two aggregates not be added, and why can two
   leanVM proofs with the same overlap still be merged?
4. A proof arrives without its bitfield. What can a verifier do with it, and why did the designs not put the public
   keys inside the proof instead?
5. In June 2026 the home node in Lisbon has 2 cores. Using Table 27.4, could it aggregate 1,000 signatures within the
   0.8 s aggregation interval of lean consensus? How many cores would the December 2026 code need, roughly, by the
   numbers in Table 27.9?
6. Using the cost model of section 27.5.2, compare in VM steps one leaf of 1,500 signatures with six leaves of 250
   signatures plus one 6-to-1 merge. Why would anyone choose the second?
7. Why is folding not used to merge proofs that arrive from other aggregators over gossip?
8. A colleague quotes "a 1,500-signature proof is 265 KiB" and another "a 1,400-signature proof is 209 KiB". Both
   cite the leanVM README. How can both be right, and what must you ask before using either number?
9. A block in slot N + 1 included Bob's vote in its block proof and was then reorged away. Why can the next proposer
   not simply copy Bob's vote into its own block, and what can it do instead?
10. A leanXMSS signature aims at 160-bit security and an aggregate proof at 128 bits. How strong are the votes inside a
    block, and what do the 160 bits still protect?

### Answers

1. 252 KiB = 258,048 bytes; 258,048 / 2,264 ≈ 114 signatures. A 256-member committee's raw signatures (256 × 2,264 =
   579,584 bytes) are about 2.2 times one proof, but need no proving time and no aggregator. PQ Orbit takes this side
   of the trade: it sends its 256 signatures raw.
2. The proof is a fixed number of query answers, each with a Merkle path whose length is the logarithm of the trace
   size, so doubling the trace adds one hash per path. Proving must encode and hash the whole trace, which is linear in
   the number of signatures.
3. A BLS aggregate is a sum; adding the two counts Alice's and Bob's signatures twice, and the sum no longer matches a
   bitfield with one bit each. A leanVM merge verifies both children and publishes the deduplicated union of their
   claims; duplicates are checked and counted once.
4. Nothing useful: without the bitfield the verifier cannot rebuild the public input (keys and message), so it cannot
   check the proof. Keys inside the proof would cost 40 bytes per signer (about 51 KiB for 1,300 signers) that every
   node already holds in its registry; a bitfield costs one bit per validator.
5. No: 9.93 s on c4-standard-4 is more than 12 times the window. In December 2026, 8 threads prove 1,300 signatures in
   0.94-1.59 s. Scaled linearly to 1,000 signatures, that is 0.73-1.22 s. So about 8 fast desktop cores are the
   minimum, with almost no margin, and the network transfer must fit in the same window. The interval was never met in
   multi-subnet devnets.
6. One leaf: 18,500 + 805.7 × 1,500 ≈ 1.23 million steps. Six leaves: 6 × (18,500 + 805.7 × 250) ≈ 1.32 million,
   plus the merge 19,400 + 6 × 186,800 ≈ 1.14 million, so about 2.46 million in total. Splitting costs about twice the
   work. It is chosen when the signatures arrive at different nodes (subnets), when proving should start before all
   signatures have arrived, or when several machines share the load; the deadline then depends on one leaf plus the
   merge, not on the sum.
7. A folding step needs the children's witnesses, about 1 GiB for a 1,500-signature leaf (measured estimate, November
   2026), instead of a 265 KiB proof. No gossip network can move that within a slot; folding could only help between
   proofs one machine already holds, and even there it was slower.
8. They are different snapshots: the first is the README of about 6 November 2026 (commit `df7d122`, 192-bit
   challenge field), the second the README of 18 November, after the change to a 128-bit field. Since 13 December the
   field has 192 bits again, and the proof is 252 KiB. Ask for the commit, the date, the number of signatures, the rate
   and the machine.
9. The block carries one proof for many votes, and Bob's signature is not in it. The proposer can merge the whole old
   proof, if its message is still useful, or obtain Bob's raw signature again. With leanVM it can also make a new proof
   with the old one as its child, and publish only Bob's claim. That costs a recursion step, and no consensus draft
   specifies it yet.
10. About 128 bits: the verifier of the block sees only the proof, so a forged proof is enough to fake every vote in it.
    The 160 bits protect signatures that are checked by themselves (raw votes on a subnet, the proposer's signature, a
    key registration). They also protect the key, which stays in the registry for years, while a proof system can be
    replaced for everybody in one fork.

## Terms introduced

- **Aggregate proof** - a succinct proof that valid signatures exist for a list of public keys on one or more
  messages; the post-quantum replacement for a BLS aggregate.
- **Public input** - the data that both prover and verifier know and that the proof is about: public keys (via the
  bitfield) and message.
- **`XMSSAggregateStatement`** - the PQ-Gasper statement that an aggregate proof proves: a list of public keys and one
  message. It has no leaf index, because each signature carries its own.
- **Witness** - the private data the prover uses and does not send; here, the signatures themselves.
- **Succinct argument** - a proof system whose proofs are much shorter than the witness and much faster to check than
  redoing the computation.
- **STARK** - a succinct argument built only from hash functions and error-correcting codes, believed secure against
  quantum computers; the consensus-specs branches call aggregate proofs "STARK proofs".
- **Execution trace** - the full record of every step a virtual machine took while running a program; the object the
  prover commits to.
- **Commitment** - a short value (here a Merkle root) that binds the prover to data it cannot change later.
- **Fiat-Shamir** - deriving the verifier's random challenges by hashing what the prover has already committed, so
  that no interaction is needed.
- **Code rate** - the ratio of original to encoded length in the prover's Reed-Solomon code; a lower rate gives a
  smaller proof and slower proving (`LOG_INVERSE_RATE = 2` means rate 1/4).
- **zkVM** - a virtual machine whose executions can be proven; used here without the zero-knowledge property.
- **leanVM** - the minimal zkVM and prover built for post-quantum Ethereum aggregation (named leanMultisig until May
  2026).
- **Precompile** - a single VM instruction for an expensive primitive, here one Keccak-f permutation, proven by a
  dedicated sub-proof.
- **KoalaBear** - the 31-bit prime field p = 2³¹ − 2²⁴ + 1 used by generation-1 leanVM and leanSig.
- **Binary field** - a finite field of 2ⁿ elements, such as GF(2⁶⁴), in which addition is XOR; used by generation-2
  leanVM, with random challenges from GF(2¹⁹²).
- **Soundness** - the property that nobody can make an accepted proof of a false statement, except with a very small
  probability; "128-bit soundness" means about 2¹²⁷ hash calls for an even chance.
- **WHIR** - the polynomial commitment scheme (also known as Ligerito) that produces most of a leanVM proof's bytes.
- **GKR** - a proof technique for large batches of identical computations; leanVM uses it to prove Keccak calls.
- **Recursion** - proving that one has verified other proofs, so that proofs can be combined into one.
- **Aggregate (leaf proof)** - the operation that turns raw signatures into a proof.
- **Merge** - the operation that turns several proofs into one proof covering the union of their claims.
- **Coverage** - leanVM's rule that every claim a proof publishes must be supported by a raw signature or a verified
  child proof.
- **Claim (leanVM)** - 80 bytes that say who signed what: the root and the public parameter of a key, and the message.
- **`SingleMessageAggregate`** - leanSpec's proof over many signers of one message, with a participant bitfield.
- **`MultiMessageAggregate`** - leanSpec's merged proof over several distinct messages; the block-level proof.
- **Proof disaggregation** - recovering the proof for one message from a multi-message proof (`split_by_message`).
- **Folding (accumulation)** - combining pending proof claims without full verification, with a final decider proof;
  requires the children's witnesses.
- **Decider** - the final prover in a folding scheme that turns the last accumulated claim into a real proof.
- **Aggregator (post-quantum)** - an opt-in or sampled node that proves aggregate proofs; different from today's
  randomly selected BLS aggregator.
- **Super-aggregator** - in EIP-8292, a node with at least `SUBNET_COMMITTEES * 32 ETH` of stake that is expected to
  aggregate all subnets.

## Sources and further reading

Primary sources

- EIP-8292, "Post-Quantum Attestation Aggregators" (Draft, 2026-06-07), https://eips.ethereum.org/EIPS/eip-8292 -
  the aggregator role, the three levels, size and time targets, open questions. Discussion:
  https://ethereum-magicians.org/t/eip-8292-pq-attestation-aggregators/28778
- leanVM repository and README (read 2026-11-18 at `fa4b4393`, 2026-12-07 at `b813e679`, 2026-12-22 at `652b0d5b` and
  2026-12-23 at `521e2b25`; the last two have the same benchmarks), https://github.com/leanEthereum/leanVM - the
  November and December 2026 benchmarks (Tables 27.2, 27.3, 27.5 and 27.8), security claims;
  `formal/Security/LeanVmSoundness.lean` for the bound in section 27.4.6. Documentation:
  https://github.com/leanEthereum/leanVM/releases/download/doc-latest/leanVM.pdf (section "Ethereum use cases":
  claims, coverage, deferred evaluation).
- leanVM website benchmarks (<https://leanvm.org/benchmarks.json>; file `doc/site/benchmarks.json`, measured at
  `f8e8dad18`, 15 December 2026) - the measurements on four machines in Table 27.9.
- leanXMSS specification, https://github.com/ethereum/lean-xmss-specs (commit `d0c79c5`, 22 December 2026) - 2,264 bytes, 126
  Keccak permutations per verification, the 159-bit security statement. leanSPHINCS:
  https://github.com/ethereum/lean-sphincs-specs (commit `c0a5af0`, 22 December 2026).
- "Why 160 bits should be Ethereum's long-term security level" (Vitalik Buterin, 14 December 2026),
  https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775 - why the signatures
  became wider, why leanVM needed a larger field, and how costs grow with the level.
- leanSpec, https://github.com/leanEthereum/leanSpec (commit of 2026-09-02) - `spec/forks/lstar/containers/aggregation.py`
  (`SingleMessageAggregate`, `MultiMessageAggregate`, `LOG_INVERSE_RATE`) and `spec/forks/lstar/aggregation.py`.
- consensus-specs branch `pq` (PQ-Gasper), https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq -
  `XMSSAggregateStatement`, the `stark` functions, `MAX_STARK_PROOF_SIZE`, aggregation committees; read at commit
  `4aa9b2e` (15 December 2026), with the leaf removal in `9e6a7e4` (4 December). EIP-8530 (Draft) began as the EIP
  form of this branch and is now the signature part of Izar; the open pull request
  https://github.com/ethereum/EIPs/pull/13019 removes the aggregation from it. PQ-DC on the same branch (EIP-8453):
  https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453 - the private lottery and the
  aggregation committees for finality votes. Branch `pq-dc` (the 17 November 2026 version):
  https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq
- EIP-8558, "PQ Orbit", https://eips.ethereum.org/EIPS/eip-8558, and `specs/izar/` in consensus-specs (master,
  `b0ed6f5`) - the first fork without aggregation.
- PQ-CL Breakout #7 (4 December 2026), chat, summary and machine-made transcript in the `ethereum/pm` repository,
  `.github/ACDbot/artifacts/pqcl/2026-12-04_007/` - the one-tree decision and the removal of the leaf from the
  statement.
- Obol, "pqdv: post-quantum distributed validators", https://github.com/ObolNetwork/pqdv (README at `ea41e3d7`) - the
  cost of enforced leaves for distributed validators.
- Kamil Salakhiev, "Devnets 2-4 networking report" (December 2026), https://notes.ethereum.org/@kamilsa/rJc7jEKxQg -
  the first devnets of the beacon chain with aggregates.
- leanBench, https://github.com/leanEthereum/leanBench - the June 2026 generation-1 measurements; topology explorer at
  https://bench.leanroadmap.org/topology.html
- WHIR, https://eprint.iacr.org/2024/1586 - the commitment scheme, for readers who want the mathematics.

Forum posts and papers

- Coratger and Setty, "Post Quantum Signature Aggregation: a Folding Approach" (2025-12-11),
  https://ethresear.ch/t/post-quantum-signature-aggregation-a-folding-approach/23639 - Path A against Path B, the
  zkVM argument, witness availability as a network problem.
- Araghi, "Folding vs full-verifier recursion for PQ signature aggregation in leanVM" (2026-11-09),
  https://ethresear.ch/t/26227 - cost model, merge costs, the power-of-two step, negative results for folding. Data:
  https://github.com/aryaethn/leanvm-accum-study
- Coratger et al., "Exploring the Design Space for a Post-Quantum Public Key Registry for Ethereum Validators"
  (June 2026), https://ethresear.ch/t/25040 - generation-1 parameters, the Poseidon cryptanalysis concern, prover
  limits.
- Nevado, Kim and Stopar, "Lattice-based signature aggregation" (2025-05-07), https://ethresear.ch/t/22282 -
  LaBRADOR numbers and a 2025 hash-based comparison.
- "Skipping Class" (ePrint 2026/306), https://eprint.iacr.org/2026/306 - the Poseidon2 cryptanalysis that triggered the
  hash change.
- "From Aggregate Signatures to Aggregate Proofs" (survey, August 2026), https://hackmd.io/@goatresearch/H1G2tOCwGx -
  lists aggregation-tree construction as an open problem (not read in full for this chapter).
- pq.ethereum.org, https://pq.ethereum.org - the roadmap of June 2026, which placed PQ attestations and leanVM at fork
  L*; <https://pq.ethereum.org/plan/> is the plan of 23 December 2026 that replaces it.
- EIP-8530 discussion (December 2026), https://ethereum-magicians.org/t/30592 - Traglia on why leanSPHINCS does not
  replace leanXMSS for validators.
- ilitteri (LambdaClass), "Paths to PQ execution in Hegotá" (2026-11-27), https://ethresear.ch/t/26304 - leanSPHINCS
  aggregation throughput measured on one machine.

Discussions

- Eth R&D Discord `#post-quantum` (archive in `sources/discord/archive/post-quantum.md`): 2025-10-09/11 (Aggregate
  and Merge, the 1,000 signatures per second target), 2026-06-24 to 07-01 (proof sizes, the aggregator role, short-lived
  BLS keys); `#cryptography` 2026-05-04 (ephemeral keys and slashing).
- All Core Devs Consensus calls #193 (10 December 2026) and #194 (22 December 2026), machine-made transcripts in
  https://github.com/ethereum/pm - the statements about leanVM and the choice of PQ Orbit.
- Experiment: `experiments/hash-sigs` (table 4) - why 1,000 hash-based signatures do not shrink without a proof.

