# Brief: experiments/wire-formats

Build `experiments/wire-formats/`: small, readable Python tools that let a reader see Ethereum's wire encodings and
identifiers byte by byte. Standard library plus `numpy`; `Crypto` (pycryptodome) is installed and may be used for
Keccak-256 (`Crypto.Hash.keccak`). Write any elliptic-curve arithmetic you need (secp256k1 point decompression) in a few
lines of pure Python. You may use curl at authoring time to fetch public test vectors (EIPs, consensus-specs), but the
scripts must run offline: save the vectors you use into the folder. Cloned specs may already exist under
`sources/_clones/` (`consensus-specs`, `devp2p`) and raw EIPs under `sources/raw/el-networking/` - use them.

## Parts

1. **RLP**: encoder and decoder (strings and lists, the five length-prefix cases) with an "explain" mode that prints the
   encoding of a value annotated byte by byte. Examples: small integers, a 55/56-byte boundary string, a nested list, a
   devp2p `Hello`-like list, an `eth` `Status`-like list. Check against the examples in the Ethereum RLP specification.
2. **SSZ**: serialisation for basic types, fixed and variable containers (4-byte offsets), lists, bitlists/bitvectors;
   and `hash_tree_root` (chunking, padding to a power of two, mix-in length). An "explain" mode that prints fixed part,
   offsets and variable part, and draws the Merkle tree of a small container in text. Examples: a `Checkpoint`, an
   `AttestationData`, an attestation-like container with a bitlist, a `Status` req/resp message. Check against known
   values from `ethereum/consensus-specs` or the SSZ spec test vectors where you can get them; otherwise check internal
   consistency and say so.
3. **RLP versus SSZ** on the same data: encoded size, whether fields can be located without parsing everything, whether
   a Merkle proof of one field is possible; print a comparison table with real byte counts for three sample objects.
4. **Ethereum Node Records (EIP-778)**: decode a real ENR text (`enr:-...`, base64url RLP) into its key/value pairs; show
   `seq`, `id`, `secp256k1`, `ip`, `udp`, `tcp` and the consensus-layer fields `eth2`, `attnets`, `syncnets` (and `cgc`,
   `nfd`, `quic` if present); compute the node ID as keccak256 of the uncompressed public key; print the record size and
   compare it with the 300-byte limit. Take two or three real bootnode ENRs for mainnet from public configuration (for
   example the `eth-clients/mainnet` metadata repository or the consensus client sources) and save them with their
   origin in a text file. Signature verification is optional; if you implement ECDSA verification in pure Python, verify
   the record signature too. Add a small calculation: how large would the record be if the 33-byte secp256k1 key and
   64-byte signature were replaced by post-quantum ones (use FIPS 204 ML-DSA-44 sizes 1,312 B key / 2,420 B signature and
   Falcon-512 897 B / about 666 B as reference values) - to show why the 300-byte limit matters.
5. **Distances and identifiers**: XOR log-distance between two node IDs; the execution-layer fork identifier of EIP-2124
   (CRC32 of genesis hash and fork block numbers/timestamps) reproduced against the EIP's test vectors; the
   consensus-layer fork digest (first 4 bytes of the hash tree root of `ForkData(current_version,
   genesis_validators_root)`) for mainnet forks, using values from the consensus specs configuration (save the values
   and their source); show how the fork digest appears inside a gossip topic name such as
   `/eth2/<digest>/beacon_block/ssz_snappy`. If the newest forks changed the fork digest computation (EIP-7892
   blob-parameter-only forks mix the blob schedule into the digest), read the current Fulu spec and implement and
   explain the new rule as well.
6. **Snappy** (optional, only if it stays small): a minimal pure-Python snappy block decompressor plus the framing
   format header, to show what `ssz_snappy` means on the wire; otherwise explain the two formats in the README with byte
   layouts taken from the snappy format descriptions.

## Deliver

Code, self-tests against published vectors, and the README with real output and precise plain-English interpretation.
