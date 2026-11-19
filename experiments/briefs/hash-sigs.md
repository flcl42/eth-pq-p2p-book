# Brief: experiments/hash-sigs

Build `experiments/hash-sigs/`: small, readable Python implementations of hash-based signatures, so the book can teach
them from zero and show exactly where the signature sizes come from. Use SHA-256 from the standard library (truncate
outputs to n bytes where the scheme needs it). These are teaching toys, not secure implementations - say so clearly.

Implement, each as its own short module with keygen / sign / verify and a size report:

1. **Lamport one-time signature** (256-bit message digest: 2 x 256 secrets). Demonstrate key reuse: sign two different
   messages with one key, then show how an attacker who saw both can forge a signature on a third message of the
   attacker's choice with measurable probability (do the forgery in code).
2. **Winternitz one-time signature (WOTS)** with the classic checksum, for chunk width w = 2, 4, 8 bits (base 4, 16,
   256): show the chains, the checksum and why it is needed (demonstrate the forgery that works WITHOUT a checksum), and
   the size/time trade-off: number of chains, signature bytes, hash calls for keygen/sign/verify.
3. **Target-sum Winternitz**: the variant without checksum chains, where the message encoding (with a random salt) is
   retried until the chunk values sum to a fixed target; show the expected number of retries for different targets, why
   a fixed sum makes the checksum unnecessary, and that verification cost becomes constant. (This is the idea behind the
   encoding used in Ethereum's leanSig. If `sources/notes/pq-signatures-aggregation.md` exists, read its leanSig section
   and add a table of the real leanSig parameter sets taken from there, clearly separated from your toy parameters.)
4. **Merkle tree of one-time keys (an XMSS-like many-time scheme)**: a tree of height h over 2^h one-time public keys; a
   signature = leaf index + one-time signature + authentication path; show size = one-time signature + h x n bytes.
   Demonstrate statefulness: the signer must never reuse a leaf index; show what a state rollback (restoring a backup)
   leads to. Derive one-time secrets from a seed with a PRF so the private key is small. Include a table "key lifetime":
   with one signature per slot, how long does a tree of height h last for slot times of 12 s, 6 s and 4 s (h from 10 to
   32) - and how long key generation takes in your toy for h up to about 16, with an extrapolation, to explain why key
   generation cost is a real operational issue.
5. A **comparison table generator** that prints signature and public-key sizes of your toy parameter sets next to
   reference values for ECDSA secp256k1 (64-65 B signature, 33 B compressed key), BLS12-381 (96 B signature, 48 B key),
   and the NIST standards (ML-DSA-44: 2,420 B signature, 1,312 B key; Falcon-512: about 666 B signature, 897 B key;
   SLH-DSA-128s: 7,856 B signature, 32 B key). Keep reference values in one clearly marked table in the code with the
   name of the standard they come from (FIPS 204, FIPS 205, the Falcon specification); verify them against the standards
   if you can reach them with curl, and mark any you could not verify.
6. A short demo of **why hash-based signatures do not aggregate**: verify 1,000 signatures and show total bytes and
   time, next to the BLS numbers from the literature (one 96-byte aggregate plus a bitfield) - as an arithmetic table,
   no BLS code needed.

## Deliver

Code, self-tests (round trips, known forgeries succeed only where expected, tampered signatures fail), and the README
with real result tables and precise plain-English interpretation.
