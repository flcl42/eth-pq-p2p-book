etan-status | 2026-11-30 17:31:32 UTC | #1

Discussion topic for [EIP-8526](https://eips.ethereum.org/EIPS/eip-8526)

#### Update Log 

* 2026-11-30: initial draft https://github.com/ethereum/EIPs/pull/12774/changes

#### External Reviews

None as of 2026-11-30.

#### Outstanding Issues 

None as of 2026-11-30.

-------------------------

Zealynx | 2026-11-30 22:09:11 UTC | #2

The test vector never pads. The list has capacity one and the element is exactly two chunks, so `merkleize` never fills up to a limit, and implementations are likely to slip in the padding. remerkleable and fastssz both pad from one zero-hash table built with SHA-256 when they load, so a keccak list padded from that table would still pass this vector, and so would a SHA-256 list of keccak elements padded with keccak zero hashes. `List(hash=keccak256)[Bytes32, 4]` with one element, the same type empty, and `List[ByteVector(hash=keccak256)[64], 4]` with one element would catch both.

For proofs, a generalized index doesn't say which hash each level uses, so a verifier that hardcodes gindices, like the contracts that check validator fields against EIP-4788 roots, needs a second constant per path. A helper next to `get_generalized_index` that returns the hash function of each level for `(typ, *path)` would let them derive it from the type instead. Under a `Union` the selector is the sibling at the mix-in position, so a single-branch proof already carries the chunk the verifier needs to pick the hash below it.

-------------------------

