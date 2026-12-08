ManuNLP | 2026-11-27 13:56:42 UTC | #1

This ERC defines the keystore of the post-quantum keys of an Ethereum validator or builder.

-------------------------

Zealynx | 2026-11-27 19:19:01 UTC | #2

The checksum covers the password and the ciphertext, as in ERC-2335, but not pubkey, so an edited pubkey is caught only by regenerating the key from the decrypted seed, and before a registration that check is a SHOULD. Adding pubkey, scheme and path to the checksum pre-image would make the password check catch an edited pubkey too, and the check before registration could then be a MUST without costing seconds per key. Version 5 already changes the slice and dklen, so tools touch that code anyway.

The signing history rule needs a format to be usable. A tool that imports the keystore MUST NOT sign without the history, but nothing says what the history looks like, so the portability the Motivation asks for stops at the first change of signer. An EIP-3076 style interchange keyed by the 32-octet pubkey, listing the leaves signed at, would let it move with the keystore. With leanXMSS it matters more than slashing protection does for BLS, since a leaf used for two messages can let others forge at that leaf.

-------------------------

douglasborthwick-cry | 2026-12-03 18:00:22 UTC | #3

The Scheme section says the VRF tree is generated "as EthLib specifies", and the consensus-specs `pq` branch defines a different tree. EthLib has `VRF_TREE_HEIGHT = 32`, leaves hashed with a `PQ_VRF_LEAF` prefix over the secret alone, and nodes hashed with a `PQ_VRF_NODE` prefix. The `pq` spec has `VRF_TREE_DEPTH = 31`, leaves `keccak256(b"VRF_LEAF" + secret + uint_to_bytes(index))`, and nodes `keccak256(left + right)`. As the two stand today (EthLib at commit `8c6429ad8a`, the `pq` branch at commit `66f143ec87`), a root built the EthLib way cannot pass `is_valid_vrf_proof`, and the `pq` validator guide says a validator's VRF root cannot be changed. A validator whose tool follows this ERC would register through EIP-8483 a root that no proof can match after the fork. Nothing checks the root at registration. It can be overwritten before the fork, but the eip8483 consensus spec ignores a new registration whose leanXMSS key is already registered, so correcting the root also takes a new key. Could the ERC name the tree definition it means, pinned to a version, until the two are aligned?

-------------------------

Zealynx | 2026-12-04 10:54:13 UTC | #4

@douglasborthwick-cry the scheme field could carry that pin. A tool MUST refuse a scheme it doesn't know, and the Rationale already says changed parameters get a new identifier. If "leanxmss" names one tree at one version, a tool built on the other tree has to write another identifier, and a signer that doesn't know it refuses the keystore instead of loading it.

Without that, nothing in the keystore catches the mismatch. The MUST check at load rebuilds only the leanXMSS key and compares it with pubkey, and the keystore neither stores nor rebuilds the VRF root, so a seed whose root was registered from the other tree passes every check in this ERC. The pq validator guide says the root can't be changed and a validator whose proofs fail has invalid blocks, so the first sign would be its first proposal after the fork.

-------------------------

