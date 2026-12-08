quantova-inc | 2026-12-05 07:54:45 UTC | #1

Ethereum has a draft verifier for the lattice signature family. EIP-8355 adds precompiles for ML-DSA under FIPS 204. It has no verifier for the hash based family. This EIP adds three precompiles for SLH-DSA under FIPS 205, the stateless hash based standard, so a contract verifies a hash based signature in a single call rather than tens of thousands of hash compressions in the EVM, which is not affordable on chain.

SLH-DSA rests on the security of its hash functions alone, with no number theoretic or lattice assumption, which is the most conservative basis a signature can have. It is the family the United States CNSA 2.0 suite names for software and firmware signing. A chain that carries only a lattice verifier has no second family to fall back to if the lattice assumption is ever weakened, and these two families share no hard problem.

What the draft specifies

* Three precompiles at new addresses, one per parameter set, covering the SHA2 small signature sets so the verifier reduces to hash functions the EVM already exposes.
* SLH-DSA-SHA2-128s at level 1, public key 32 bytes, signature 7856 bytes. SLH-DSA-SHA2-192s at level 3, 48 bytes and 16224 bytes. SLH-DSA-SHA2-256s at level 5, 64 bytes and 29792 bytes.
* Each takes a single concatenated input pubkey ++ signature ++ message with no length prefixes, the same shape EIP-8355 uses, and returns a 32 byte word that is one on a valid signature and zero otherwise.
* The gas cost is a fixed base calibrated from a native benchmark dominated by the SHA2 compressions, plus a per word charge over the input.

Reference material

* A reference library that performs SLH-DSA keygen, signing and verification and the matching ML-DSA and ML-KEM operations, published as @quantovainc/pq-ethereum on npm and open at github.com/Quantova/pq-ethereum under Apache 2.0.
* Cross checked test vectors for each parameter set, acceptance and the FIPS 205 reject categories.

Open questions

* Gas calibration. What corpus and client set should the base cost be fixed against before a fork is scheduled.
* Small against fast variant. The draft takes the small signature sets, since on chain the signature is calldata every node stores and verification is far more frequent than signing. Is there an application that needs the fast variant enough to warrant a second set of addresses.
* Address assignment. The draft reserves three addresses adjacent to the ML-DSA set.
* Pairing with EIP-8355. The two are meant to be read together as the lattice and hash based halves of one migration.

Review of the specification, the gas approach and the security considerations is welcome.

-------------------------

Zealynx | 2026-12-05 21:39:47 UTC | #2

Two things in the PR at 63dadb7.

The address table puts SLH-DSA-SHA2-128s at `0x14`, which EIP-8355 already gives to `VERIFY_MLDSA87` (its table is `0x12`, `0x13`, `0x14`). The reference `PQVerifier` uses `0x15` to `0x17`, which matches "adjacent to the ML-DSA set" in your post, so the EIP table looks one slot early.

The Test Cases list "a non canonical encoding and an out of range value" among the FIPS 205 reject categories, but SLH-DSA verification has neither. `slh_verify_internal` only checks the signature length, and `idx_tree` and `idx_leaf` are taken mod a power of two, so any byte string of the right size is a signature to check. What a client can get wrong here is the message wrapping, so the vectors that matter are a signature over the same message made with a non empty context, one made through the internal interface, and a HashSLH-DSA one, each of which has to return 0 under the pure, empty context rule.

-------------------------

ja7ad | 2026-12-06 05:42:07 UTC | #3

While SLH-DSA provides a conservative cryptographic foundation, introducing a verification precompile does not resolve its scalability limitations. Signatures range from approximately 7.9 to 29.8 KB for the proposed parameter sets, creating substantial calldata and bandwidth overhead. More importantly, gas pricing requires worst-case execution benchmarks across Ethereum clients to ensure denial-of-service resistance. The reported precompile address conflict and incorrect assumptions regarding FIPS 205 signature encoding further indicate insufficient specification maturity.

-------------------------

quantova-inc | 2026-12-06 05:53:11 UTC | #4

The sizes are the FIPS 205 small sets, 7856 to 29792 bytes, and the ERC says so plainly. Small is the deliberate pick, because the signature is calldata every node stores, so you trade size against signing time on purpose.

Gas has to come from a worst case verification benchmark on the actual clients, not a nominal figure. The EIP already ties the base gas to a native benchmark taken before the fork is scheduled, and I will pin that to worst case across clients and publish the numbers.

The addresses are placeholders until an editor assigns them, so they get deconflicted against the ML-DSA precompile EIP and anything else in flight, and the conflict goes away at that point. On encoding, the precompile verifies the pure variant with an empty context, laid out as FIPS 205 specifies. If you have a specific byte where you read a different assumption, point to it and I will fix it against the standard in the same pass.

-------------------------

ja7ad | 2026-12-06 06:00:41 UTC | #5

**Encoding / test vectors.** The test cases list "non-canonical encoding" and "out of range value" as FIPS 205 reject categories. SLH-DSA verification has neither: `slh_verify_internal` checks only the signature length, and `idx_tree/idx_leaf` are reduced modulo a power of two. The real risk is message wrapping. Please add vectors that MUST return 0 under the pure, empty-context rule:

* a signature made with a non-empty context over the same message
* a signature made through the internal interface (slh_sign_internal)
* a HashSLH-DSA signature

Address. This is more than a placeholder issue. The PR (63dadb7) gives SLH-DSA-SHA2-128s 0x14, which EIP-8355 already uses for VERIFY_MLDSA87. Your reference PQVerifier uses 0x15–0x17. Aligning the EIP table with that now would avoid confusion during review.

Size. I agree that "small" is the right choice. Still, it would help to state the calldata cost per verification next to the precompile gas. Calldata alone is roughly 126k gas for 128s and roughly 477k for 256s at 16 gas/byte, and more under the EIP-7623 floor. Integrators will see that number before the verification cost.

-------------------------

quantova-inc | 2026-12-06 06:03:12 UTC | #6

Encoding and vectors. SLH-DSA verification has no non canonical or out of range reject. slh_verify_internal checks the signature length and nothing else, and idx_tree and idx_leaf reduce modulo a power of two, so there is no out of range state to catch. Those two categories come out of the set. The rejects that matter are domain and variant, so the pure empty context precompile returns 0 for a signature that carries a non empty context, a signature produced through slh_sign_internal, and a HashSLH-DSA signature. Those three go in as vectors that MUST return 0.

Address. The 0x14 assignment collides with VERIFY_MLDSA87 in EIP-8355. The reference PQVerifier already sits at 0x15 to 0x17, so the EIP table moves to 0x15, 0x16 and 0x17 to match the reference in this revision rather than wait for assignment.

Size. Stating calldata cost next to the precompile gas is worth doing, since the integrator meets that number first. 128s is about 126k gas of calldata and 256s about 477k at 16 gas per byte, and higher under the EIP-7623 floor. Those figures go in the table beside the verification gas.

-------------------------

ja7ad | 2026-12-06 06:09:45 UTC | #7

@quantova-inc A few questions that would help reviewers:

1. **Reproducible vector:** Could you post one full 128s vector in hex (public key, message, the non-empty-context signature, expected output `0`), generated with `@quantovainc/pq-ethereum`? That way anyone can check it against an independent FIPS 205 implementation.
2. **What the per-word charge is for:** SLH-DSA verification does a fixed amount of hashing per parameter set, and only the message hash grows with input. So what worst case is the per-word charge guarding against? Should it apply to the message only, not to the whole input?
3. **Defend one choice:** Why SHA2 over SHAKE? And among my earlier suggestions, which one would you push back on, and why?
4. **Hybrid cost:** If an ERC-8801 account requires both ML-DSA (EIP-8355) and SLH-DSA, what is the total cost of one UserOp, calldata plus verification? Is that viable on L1, or is this realistically L2-only?

-------------------------

quantova-inc | 2026-12-06 06:30:42 UTC | #8

Reproducible vector. The reject corpus in pq-sign-vectors already covers the empty context cases. I will add the full 128s vector there, the public key, the message, the signature made under a non empty context, and the expected 0, with the generator beside it so anyone can run it against their own FIPS 205 build. It fails closed because the pure rule hashes the message with an empty context prefix, the signature was made under a different one, and the hypertree root never reconstructs.

Per word charge. SLH-DSA verification is a fixed number of hashes for a given parameter set, so that cost belongs in the base gas and does not scale with input. The one part that does scale is the message hash, so the per word charge should price the message and nothing else on the compute side. The signature and the public key are fixed length and only cost the copy into memory. For reference, our own verify benchmark runs ML-DSA-44 at 0.039 ms, ML-DSA-65 at 0.064 ms and ML-DSA-87 at 0.108 ms, each flat across message size, with SLH-DSA in the low millisecond range. The base gas in the EIP is not that figure. It comes from the worst case across clients, measured before the fork.

SHA2 over SHAKE. Every client already ships SHA-256 and SHA-512, already optimised, often on hardware, and already audited. A SHAKE set drags a fresh Keccak primitive onto a consensus path for nothing, because both sets land at the same security level. SHA2 reuses what the ecosystem has already hardened.

The one I would push back on. Making ERC-7739 a flat MUST for every account. Once an account folds its own address and the chain id into the EIP-712 domain, a signature cannot be replayed onto another account, with no nested rehashing needed. 7739 is the right answer only when one credential signs for several accounts or across nested contracts. Required there, recommended everywhere else, not mandatory across the board.

Hybrid cost. Calldata is 16 gas a byte, so the numbers are fixed. ML-DSA-65 lands around 84k, SLH-DSA-128s around 126k, and an account that demands both pays roughly 210k in calldata before the EIP-7623 floor, with the two verification charges small on top. That is fine on L1 for the things you do rarely and care about, setup, recovery, a large transfer. Anything high frequency wants L2 or a cheaper data path. The ERC never forces both. One scheme is the default and the dual hedge is a choice.

-------------------------

