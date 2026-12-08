vbuterin | 2026-12-01 02:09:09 UTC | #1

Yesterday, [we saw](https://github.com/anthropics/formal-math/tree/main/lattices) some for now galactic, but nevertheless serious quantum attacks on many types of lattice assumptions. Specifically, [ring LWE](https://people.csail.mit.edu/vinodv/6876-Fall2018/RingLWEclass.pdf), and its generalization module LWE, get hit, but regular LWE remaind untouched. From the FHE perspective, all the efficient algos (BFV, CKKS...) are hit, but the super-inefficient one (GSW) relies only on plain LWE and so is still untouched.

Maybe we'll see some or all lattices fall further in the future; I have no idea. But we know enough to know that we desperately need alternative programmable-cryptography-friendly primitives to build on, at least as a backup. In this post I will share my thoughts on a direction for what those might look like, that I am at least instinctively quite optimistic about.

### We should be more open-minded about inventing new cryptographic primitives

Inventing a cryptographic _scheme_ is a formalizable math problem: build a scheme that does your desired thing, and make a formal mathematical proof that if you can break the scheme, then some widely-accepted cryptographic assumption must be false.

But creating new _cryptographic primitives_ that these assumptions are based around is an art, not a science. Basically, someone asserts "I think this problem is hard". If people are convinced that you would be able to do interesting things if that problem is actually hard, they will try to attack it, applying a whole host of known existing tools as well as intuition specific to the problem. And if enough people try and fail for a long enough time, we start believing that it's probably actually hard. Getting this confidence takes decades.

Recent AI developments change this:

* We can speedrun much of a cryptanalysis pipeline with modern AI
* We are getting more and more abstract complexity theory insights that can help us better aim at which types of problems might still be hard
* There is the possibility that we will actually figure out how to prove lower bounds on computational complexity of problems. We saw lower bounds _on arithmetic circuits_ for [FFTs / integer multiplication](https://binaryverseai.com/fft-complexity-openai-proof/) and [matrix multiplication](https://www.alphaxiv.org/abs/2611.matrix-multiplication-exponent-lower-bound). This could accelerate further.

All of this means that working on new cryptographic assumptions is more viable than before. Roughly, working on a new cryptographic assumption family in 2027 is like launching a new Voyager 3 when [Voyager 2](https://en.wikipedia.org/wiki/Voyager_2) is already past the heliopause ... except now you have nuclear-powered engines that can fly 10x faster.

### The specific region of primitives I'm optimistic about: batched hiding inside massive objects

Here is the solution path that I predict will get us to viable and secure not just FHE, but also obfuscation (I don't say iO, in part because it's not even clear to me that indistinguishability is the right definition, as opposed to some flavor of VBB-lite): 

1. Find a way to hide arithmetic or logic gates inside of a giant (think: 1 GB) mathematical object, in a way that you can compute on. As long as you can defend against $\le O(N^4)$ attackers, you're fine.
2. Find a way to batch (1), so you can do this hiding to a huge number of objects in parallel - essentially, they all get broken up into being noise that hide each other.

The two constructions that come to mind as existing examples in this direction are:

* Local mixing: https://vitalik.eth.limo/general/2026/08/21/obfuscation_part_iii_local_mixing.html
* Obfuscation using tensor products (2018): https://eprint.iacr.org/2018/756

The general pattern that these schemes follow is roughly as follows:

* You're hiding some object $X$, inside a bigger object $Y$
* At the k'th step, your state $Y_k = enc_k(X_k)$
* Say the underlying instruction at the k'th step is $f_k(X_k) = X_{k+1}$. Then, you publish in the clear the instruction $enc_{k+1}(f_k(enc^{-1}_k(X)))$, in some format that "mangles" these three parts together in a way that cannot feasibly be split apart.

If the total size of $Y$ is huge, and your hiding method is reasonably protective, then it is plausibly secure. Notice that **we are in a "bigkey cryptography" setting**: if $Y$ is of size $2^{30}$, then you only need to be secure against attackers with computational power $\le |Y|^{4}$. Even a Gaussian elimination against the second tensor power of $Y$ takes more than this. **Security comes from "width", not "depth".**

The next step is to hide a huge number of $X$ values inside of $Y$ at the same time, so that a single "step" on $Y$ moves forward many hidden computations in parallel. Instead of hiding one unit of "plaintext work" in $2^{30}$ "cover work", hide eg. $2^{20}$ units of plaintext work, and they all help cover each other, with only $2^{10}$ x overhead.

Tensor product obfuscation does this because the $X$ it's hiding is itself a vector. Local mixing does this because the encoded transformation takes hundreds of steps, and you can "smear" the steps corresponding to all non-mutually-interfering plaintext gates across each other to make it hard to tell which belongs to which. There may be more constructions that have a similar property; we should work hard to find all of them.

## Why obfuscation as the direct target

Obfuscation is the most natural primitive to build powerful cryptographic applications on, if it can be made to work. We see some evidence of this with the existing ecosystem of people building TEE-based applications, because TEEs are basically obfuscation (plus no-cloning) based on a hardware trust assumption (again: notice that these developers are implicitly "assuming" VBB-lite, not iO).

Meanwhile, two decades of trying to build iO on top of FHE-like primitives keeps running into galactic overhead that is proving very hard to dislodge. My hypothesis is that this is a byproduct of the "iO on top of FHE" pathway, and not something fundamental.

And on the other hand, my instinct is that the fundamental difficulty of getting to obfuscation, making the latch that lets you decrypt only after executing one specific program and not any other program, is something specific to the lattice setting, which has a clear duality between "in-the-ciphertext" and "in-the-plaintext" where it's extremely easy to move within either domain (and hard to prevent such movement), and the only thing you can restrict is moving between the two domains.

Obfuscation also gives us _extremely_ efficient forms of all other cryptography. Notably:

* ZK-SNARKs as big as a signature (though this requires trusted setup)
* Public key encryption with ciphertexts that are as small and as easy to decrypt as symmetric ciphertexts
* All the FHE applications that today rely on threshold committees, without the threshold committees

Hence I think we should just directly "go for the gold", and try to design primitives with obfuscation as the end state.

The main bullet we should embrace biting in order to make achieving security more realistic is large (~1 GB) obfuscated programs, and similarly large runtimes. I think this is actually totally fine, because (i) mostly it's not _programs_ that move around the network, it's _their inputs and outputs_, and those would continue to be small, and (ii) we're getting better at doing intensive computation locally, in part due to demand for local AI inference.

-------------------------

siriusthemaster | 2026-12-01 12:26:52 UTC | #2

thanks for writing this up Vitalik

two comments from the payment-privacy side, where the same lattice news already forces a design choice.

first, i agree the right posture is to have a backup, but for key encapsulation we already have one: plain LWE. the new algorithm hits ring-LWE and module-LWE at galactic sizes and leaves plain LWE untouched, which is why GSW still stands and why a conservative plain-LWE KEM such as FrodoKEM is a natural second suite next to ML-KEM-768. in a hybrid stealth-address scheme (ERC-8441), the payment secret is SHA3-256 over a domain separator, the secp256k1 ECDH secret, the ML-KEM-768 shared secret and the public transcript, so a module-LWE break alone still gives a classical observer nothing new. 

that is a reason to write suite agility into the draft now, not a reason to wait for a new primitive family. the cost is size: even the smallest parameter set, standard FrodoKEM-640, has 9,616-byte public keys and 9,752-byte ciphertexts, so an on-chain announcement sits far above the 69,330 gas measured for schemeId 3 with ML-KEM-768.

second, on going directly for obfuscation via batched hiding in roughly 1 GB objects: that seems like a reasonable long-range research bet for programmable cryptography, especially if the lattice duality between in-the-ciphertext and in-the-plaintext is what makes the "decrypt only after this program" latch hard. 

for on-chain applications, though, the constraint is the opposite of bigkey cryptography: announcements have to stay small. so even if obfuscation eventually gives tiny ciphertexts, the near-term ETH need is a plain-LWE suite that can be registered next to a module-LWE one, with wallets picking the strongest suite both sides support. 

Happy to add a gas estimate for that to my independent implementation (erc8441-ts) if useful, cheers.

-------------------------

vbuterin | 2026-12-01 13:25:04 UTC | #3

Short term, I agree, I'm generally in favor of:

1. If you can, move encrypted data flows offchain rather than onchain (eg. sender sends payment message to recipient out-of-band, recipient claims)
2. If you can't, use conservative algos over conservative params (I would even go with 512 bit or more)

The conservatism here because you have to remember that you are securing against what attackers will have decades from now; there are users of privacy for whom even being unmasked after a decade or two is a big problem. And if data is being published in the open, you don't have "most counterparties in reality are honest and nice" as a second layer of defense, as you do in a "send direct to recipient" setting - if it's onchain, everyone can read it.

Longer term, I actually think that if you walk through onchain FHE / PKE / obfuscation apps, you'll find that you can avoid putting programs or pubkeys onchain in almost all cases, you can put them on IPFS if needed, it's the sender's responsibility to download the key as the first step before encrypting to it, the chain would just store the hash of the key. Ciphertexts have to be small, but if obfuscation-based FHE and PKE can be done at all, then you can make ciphertexts symmetric size (ie. 48-96 bytes depending on your level of security paranoia)

-------------------------

siriusthemaster | 2026-12-01 15:50:35 UTC | #4

Agreed on both

Out-of-band delivery is the zero-ciphertext default whenever sender and recipient already share a channel. The gap is the non-interactive case (first payment, recipient offline, no channel), which is why ERC-5564 announcements exist at all, so that path is where the conservative KEM has to live

Your key-on-IPFS point already matters short term, because it unlocks Classic McEliece. The ERC-6538 entry holds a 32-byte SHA-256 of the key, and since the mceliece8192128 key (1,357,824 B) fits in one raw IPFS block (Bitswap supports up to 2 MiB), that digest is also its CIDv1 multihash. Putting the key itself on chain cannot work: its calldata floor alone is 54.2M gas, above the 2^24 tx cap.

Measured gasUsed against the canonical ERC-5564 and ERC-6538 bytecode on a local Osaka node, hybrid with secp256k1 as in ERC-8441, 1-byte view tag:

| mode | key in registry | KEM ct | announce gas | register gas |
|----|----|----|----|----|
| out-of-band | none | 0 | 0 (payment only) | 0 |
| ML-KEM-768 (ERC-8441) | 1,184 B | 1,088 B | 69,330 | 964,737 |
| FrodoKEM-640 | 9,616 B | 9,752 B | 414,630 | 7,002,945 |
| FrodoKEM-1344 | 21,520 B | 21,696 B | 891,130 | 15,543,862 |
| mceliece8192128 | 32 B hash | 208 B | 33,970 | 138,269 |

So the most conservative option is also the cheapest PQ one per payment: half of ML-KEM-768, 1.2x classical schemeId 1. 8192128 is Category 5 under both free-memory and realistic-memory cost models (6688128 and 6960119 drop to 4 with free memory). Nothing standardized gets near 512 bits: the lowest estimate in the submission's own security table for 8192128 is 2^275.6.

Two open issues before proposing it:

1. Availability. Senders fetch 1.36 MB once per recipient and check the hash. Someone has to pin it, and an unpinned recipient is unpayable.
2. Anonymity. A ciphertext must not reveal its recipient. ML-KEM (Maram and Xagawa) and FrodoKEM (Grubbs, Maram and Paterson) have anonymity proofs. For Classic McEliece it is only conditional on an extra pseudorandomness assumption (Xagawa), and its designers call cross-key distinguishability open. Scanners also decapsulate every announcement: 67 µs with AVX2, 492 µs portable bitsliced, 94 ms in naive C, so browser wallets need vectorized code.

Next: a draft content-addressed key pointer for ERC-6538 and a McEliece suite in erc8441-ts. 

Script and raw numbers here: https://github.com/siriusthemaster/erc8441-ts/blob/bench/pq-kem-gas/bench/PQ-KEM-GAS.md

-------------------------

siriusthemaster | 2026-12-02 11:41:23 UTC | #6

Following up on the key-on-IPFS point with the draft and code I said was next.

Draft: a content-addressed key pointer for ERC-6538. The registry entry is 98 bytes: spending_pk (33) || viewing_pk_ec (33) || SHA-256(kem_pk) (32). The KEM key lives off chain as one raw IPFS block (CIDv1, raw codec, sha2-256), so the digest is already the multihash and the sender derives the CID from the entry alone. Sender flow: read the entry, fetch the block from any source (own node, trustless gateway, mirror), check length, SHA-256 and the KEM input check, cache by digest, otherwise fall back to another schemeId. Every source is untrusted. An unpinned key makes the recipient unpayable, not robbable.

Reference code: pointer and CID helpers plus a Classic McEliece hybrid suite in erc8441-ts, all five Round 4 parameter sets behind a caller-supplied backend. Tests use PQClean through a small shim, 201 of 201 pass. Vectors cover CID known answers cross-checked with multiformats, one KEM vector per parameter set, and a full mceliece8192128 payment (derive, publish pointer, resolve from a block store, pay, scan, spend).

Cost on the canonical ERC-5564 and ERC-6538 bytecode, same benchmark as above: register 138,269 gas (98 B entry), announce 33,970 gas (241 B field: 33 B epk plus 208 B ciphertext). ERC-8441 schemeId 3 is 964,737 and 69,330.

Still open, and written up as such in the draft:

1. Ciphertext anonymity for McEliece is only conditional on an extra pseudorandomness assumption, so the suite is marked experimental.
2. Fetch privacy: asking a gateway or the DHT for a CID tells them a sender is interested in that recipient. Mitigations: own node, prefetch and cache, or sharing the key block directly.
3. Scanning needs vectorized code (67 µs AVX2, 94 ms naive C). WASM SIMD is not measured.

Feedback welcome, especially on whether the pointer belongs in ERC-6538 as a new schemeId or in a separate ERC.

Draft: https://github.com/siriusthemaster/erc8441-ts/blob/d74f33ff4364ebfa73cd250d13e32d7dca474645/docs/erc-6538-key-pointer.md
Commit: https://github.com/siriusthemaster/erc8441-ts/commit/d74f33f
Bench script and raw numbers: https://github.com/siriusthemaster/erc8441-ts/blob/bench/pq-kem-gas/bench/PQ-KEM-GAS.md

-------------------------

