# wire-formats: Ethereum encodings and identifiers, byte by byte

## Question

What exactly goes on the wire when Ethereum nodes talk: how RLP and SSZ lay out bytes, how a node
record (ENR) and a node ID are built, how peers recognise "the same chain" (EIP-2124 fork ID,
consensus fork digest), and what `ssz_snappy` adds? And how much room is left in a 300-byte node
record for post-quantum keys and signatures (answer: none)?

## Model

There is no simulation here. These are small reference implementations that print annotated
encodings of example values, plus self-tests against published vectors.

| script | what it does | checked against |
|---|---|---|
| `rlp.py` | RLP encoder/decoder (the five prefix cases, strict canonical decoding), byte-by-byte "explain" mode | 21 RLP vectors (Ethereum RLP spec examples and the `rlptest.json` cases reproduced in leanSpec's `test_rlp.py`), 3 EIP-2124 forkid encodings |
| `ssz.py` | SSZ serialise/deserialise for uintN, boolean, ByteVector, Bitvector, Bitlist, Vector, List, Container; `hash_tree_root`; single-field Merkle proofs; text drawing of the Merkle tree | zero-hash and `ForkData` known answers (the phase0 mainnet digest `b5303f2a`, also seen in real bootnode ENRs); the 26 Fulu fork digest vectors of consensus-specs (via `identifiers.py`); otherwise internal consistency (round trips, proof verification, a naive full-padding Merkle root against the zero-subtree shortcut) |
| `compare.py` | the same field values in RLP and in SSZ: size, how to find a field, whether a one-field proof exists | positions and proofs verified by the script |
| `enr.py` | ENR text -> RLP -> key/value pairs; node ID = keccak256(uncompressed key); pure-Python secp256k1 point decompression and ECDSA verification; size with post-quantum keys | EIP-778 test vector (node ID, key derived from the published private key, signature); 18 real mainnet consensus bootnode records (all signatures verify) |
| `identifiers.py` | XOR log-distance; EIP-2124/6122 fork ID with the validation rules; consensus fork digest including the Fulu (EIP-7892) blob-parameter mask; gossip topic names | 54 fork-ID cases from EIP-2124 and EIP-6122, 15 EIP-2124 validation cases, mainnet Osaka/BPO1/BPO2 fork IDs from EIP-7607, 26 Fulu digest vectors from consensus-specs, 3 fork digests observed on mainnet |
| `snappy.py` | minimal snappy block compressor/decompressor, framing format with masked CRC32C, req/resp chunk layout, gossip message-id | CRC-32C check value, hand-assembled streams, round trips (no published snappy vectors in the cloned sources) |

Saved inputs (`vectors/`, each with its origin inside the file):

* `rlp_vectors.json` - from `sources/_clones/leanEthereum_leanSpec` commit `0b7d33ec`.
* `forkid_vectors.json` - EIP-2124, EIP-6122, EIP-7607 from `sources/_clones/EIPs` commit `3db38a37`.
* `cl_mainnet_forks.json` - fork versions/epochs, blob schedule, `genesis_validators_root` and the
  Fulu digest test vectors from `sources/_clones/consensus-specs` commit `2ea9d96a`.
* `enr_eip778.txt` - the EIP-778 test record.
* `mainnet_cl_bootnodes.yaml` - `eth-clients/mainnet` `metadata/bootstrap_nodes.yaml`, commit
  `8cad4805`, fetched 2026-11-18 (the only file downloaded; everything runs offline).

Simplifications: no SSZ unions/progressive types; the snappy compressor is a short greedy matcher
(valid output, slightly worse ratio than Google's); example SSZ objects use placeholder roots
(sha256 of a label) and made-up but plausible numbers; the signature of the synthetic "full Fulu"
ENR is not recomputed (only its size is used). There are no random choices, so no seed is needed:
every run prints the same bytes.

## How to run

Python 3.13; standard library plus `pycryptodome` (Keccak-256 for node IDs and ENR signatures).

```
cd experiments/wire-formats
python run_all.py                 # all self-tests, then every demo into results/*.txt
python rlp.py --selftest          # each script also runs alone, with or without --selftest
python rlp.py --hex c7c0c1c0c3c0c1c0          # explain any RLP bytes
python enr.py enr:-IS4QHCYrYZb...             # decode any node record
```

Measured run time: `python run_all.py` 1.9 s on the authoring laptop (each script about 0.5 s).

`run_all.py` printed:

```
rlp selftest OK: 21 RLP vectors + 3 EIP-2124 forkid encodings + 6 rejection cases
ssz selftest OK: zero-hash/Checkpoint/ForkData known answers, phase0 mainnet digest b5303f2a, bit packing, list mix-in, naive-vs-shortcut Merkle root, 4 round trips + Merkle proofs, offset rejection
compare selftest OK: positions, generalized indices and proofs verified for 3 objects
enr selftest OK: EIP-778 node ID, seq, ip/udp, key from published private key, signature valid, tampered record rejected, 18 mainnet bootnode signatures valid and <= 300 B
identifiers selftest OK: 54 EIP-2124/6122 fork-id cases, 15 validation cases, 8 epoch->UTC checks, 3 EIP-7607 mainnet fork IDs, 26 Fulu digest vectors, 4 mainnet digests (b5303f2a + 3 observed)
snappy selftest OK: CRC32C check value, varint, hand-assembled literal/copy elements, round trips (block and framed, up to 100 kB)
all self-tests passed; demo outputs written to results/ (1.9 s)
```

## Results

Full outputs are in `results/`; the parts below are copied from them.

### 1. RLP (`results/rlp.txt`)

```
== 55-byte string (last short string): 56 bytes
    0  [b7] 4c 6f 72 65 6d ..     "Lorem ipsum dolor sit amet, consectetur adipisicing eli"  (short string, prefix 0xb7 = 0x80+55)

== 56-byte string (first long string): 58 bytes
    0  [b8 38] 4c 6f 72 65 6d ..  "Lorem ipsum dolor sit amet, consectetur adipisicing elit"  (long string, prefix 0xb8 = 0xb7+1 length bytes, length 56)

== devp2p Hello-like list: 129 bytes
    0  f8 7f                      Hello: list (long list, 0xf8 = 0xf7+1 length bytes, length 127 B payload)
    2  05                           protocolVersion: int 5  (byte < 0x80 is its own encoding)
    3  [a6] 47 65 74 68 2f ..       clientId: "Geth/v1.16.0-stable/linux-amd64/go1.24"  (short string, prefix 0xa6 = 0x80+38)
   42  d3                           capabilities: list (short list, 0xd3 = 0xc0+19 B payload)
   43  c5                             cap: list (short list, 0xc5 = 0xc0+5 B payload)
   44  [83] 65 74 68                    name: "eth"  (short string, prefix 0x83 = 0x80+3)
   48  44                               version: int 68  (byte < 0x80 is its own encoding)
   ...
   62  [80]                         listenPort (0 = unused): empty (= int 0)  (short string, prefix 0x80 = 0x80+0)
   63  [b8 40] 00 01 02 03 04 ..    nodeKey (secp256k1 pubkey x||y): 64 bytes  (long string, prefix 0xb8 = 0xb7+1 length bytes, length 64)

== eth/69 Status-like list (placeholder head): 83 bytes
    0  f8 51                      Status: list (long list, 0xf8 = 0xf7+1 length bytes, length 81 B payload)
    2  45                           version: int 69  (byte < 0x80 is its own encoding)
    3  01                           networkid: int 1  (byte < 0x80 is its own encoding)
    4  [a0] d4 e5 67 40 f8 ..       genesis: 32 bytes  (short string, prefix 0xa0 = 0x80+32)
   37  c6                           forkid: list (short list, 0xc6 = 0xc0+6 B payload)
   38  [84] 07 c9 46 2e               fork-hash: int 130631214 (0x07c9462e)  (short string, prefix 0x84 = 0x80+4)
   43  [80]                           fork-next: empty (= int 0)  (short string, prefix 0x80 = 0x80+0)
   44  [80]                         earliest: empty (= int 0)  (short string, prefix 0x80 = 0x80+0)
   45  [84] 01 6b 28 c0             latest: int 23800000 (0x016b28c0)  (short string, prefix 0x84 = 0x80+4)
   50  [a0] aa aa aa aa aa ..       latestHash: 32 bytes  (short string, prefix 0xa0 = 0x80+32)
```

RLP spends one prefix byte on every short item and 1 + (length of the length) bytes on items of 56
bytes or more; that is why 55 bytes of text cost 56 bytes and 56 bytes cost 58. Integers carry no
width: 69 costs one byte, 23,800,000 costs five, and zero is the empty string `0x80`. The Status
message is 83 bytes, of which 64 are the two block hashes; the forkid `07c9462e` is the real mainnet
value after BPO2 (EIP-7607), while `latest`/`latestHash` are placeholders. To reach `latestHash` a
reader must parse the headers of every earlier field - there is no index.

### 2. SSZ (`results/ssz.txt`)

```
Attestation: 299 bytes = fixed part 236 B + variable part 63 B
   off  field                    type                   bytes
     0  aggregation_bits         offset (uint32 LE)     ec 00 00 00 -> 236
     4  data                     AttestationData        20 14 cd 00 00 00 00 00 .. (128 B)
   132  signature                Bytes96                b0 00 00 00 00 00 00 00 .. (96 B)
   228  committee_bits           Bitvector[64]          20 00 00 00 00 00 00 00
   236  aggregation_bits [var]   Bitlist[131072]        49 92 24 49 92 24 49 92 .. (63 B)
  hash_tree_root = 59c975f9bcea7dfe5f5245188bbc5633378946788a96a1fb4868a721195ff3ae

hash_tree_root(AttestationData) - generalized index g: node g has children 2g and 2g+1
  depth 0: g1:968dd0ea
  depth 1: g2:9ba84f02  g3:d46efbcc
  depth 2: g4:69089c97  g5:65725d41  g6:4cf38a8f  g7:f5a5fd42
  depth 3: g8:2014cd00  g9:00000000  g10:9f2e6d33  g11:f96899d2  g12:c628df4a  g13:00000000  g14:00000000  g15:00000000
  leaf g8   slot                 2014cd0000000000000000000000000000000000000000000000000000000000
  leaf g9   index                0000000000000000000000000000000000000000000000000000000000000000
  leaf g10  beacon_block_root    9f2e6d33a3717ee826353a404ba4618d1aeeb6879ad7936bce8ed5f46814924d
  leaf g11  source               f96899d278ac4e1ce357e728428e919af6d745cae18ec4fe2efb1bdaa9ff4e3c
  leaf g12  target               c628df4a9cb1dd5287f9f9305c9ca7a4e8a1aacd10472056644edff75bd931ab
  leaf g13  (zero pad)           0000000000000000000000000000000000000000000000000000000000000000
  ...
  proof of 'target': gindex 12, 3 sibling hashes (96 B), verifies: True
```

The Electra `Attestation` (example: a 500-member committee, every third validator set) is a
236-byte fixed part - one 4-byte offset (`ec 00 00 00` = 236) standing in for the variable
`aggregation_bits`, then the fixed `data`, `signature`, `committee_bits` - followed by the 63-byte
bitlist (500 bits plus the delimiter bit = 501 bits = 63 bytes). Every fixed field sits at an offset
the schema alone determines. The tree for `AttestationData` has five field roots padded to eight
leaves; node g7 is `f5a5fd42..`, the hash of two zero chunks, because the three padding leaves are
zero. A proof that `target` belongs to the root needs only the three siblings g13, g7, g2 (96 B).
`StatusV2` (Fulu req/resp Status) is 92 bytes and `AttestationData` 128 bytes, all fixed.

### 3. RLP versus SSZ (`results/compare.txt`)

```
  object            SSZ B  RLP B  field          SSZ: where                 RLP: where                   SSZ proof of field       RLP proof
  AttestationData     128    116  target.epoch   byte 88 (schema only)      byte 79 (7 headers parsed)   gindex 24, 128 B         whole object, 116 B
  Attestation         299    291  signature      byte 132 (schema only)     byte 184 (4 headers parsed)  gindex 6, 64 B           whole object, 291 B
  StatusV2             92     85  head_slot      byte 76 (schema only)      byte 77 (6 headers parsed)   gindex 12, 96 B          whole object, 85 B
```

On the same values RLP is 3-10 % smaller here because its integers have no fixed width (the
example slot number takes 4 bytes with its prefix instead of 8; a zero takes 1 instead of 8), and these objects are mostly
32-byte hashes that cost the same in both. SSZ finds a field from the schema alone, while RLP must
parse 4-7 headers first. SSZ can prove one field with a few sibling hashes, RLP cannot (its only
commitment is the hash of the whole encoding) - but note that for objects this small the SSZ proof
(64-128 B) is about as large as the whole RLP object; proofs pay off for large objects such as a
beacon state or block body, where a proof grows with log2 of the size.

### 4. Ethereum Node Records (`results/enr.txt`)

```
== EIP-778 example record (sources/_clones/EIPs/EIPS/eip-778.md)
  RLP size 134 B (limit 300 B, 166 B spare)   seq = 1
  signature: 7098ad865b00a582... (64 B)   valid: True
  id           6 B  "v4"
  ip           8 B  127.0.0.1
  secp256k1   44 B  03ca634cae0d49acb401d8a4c6b6fe8c55b70d115bf400769cc1400f3258cd3138 (compressed, 33 B)
  udp          7 B  30303
  node ID = keccak256(uncompressed pubkey) = a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7

== 18 mainnet consensus-layer bootnode records (eth-clients/mainnet bootstrap_nodes.yaml)
  origin                                                size          seq  sig  keys
  Teku team: 3.147.37.0 | aws-us-east-2-ohio             141            1  ok   id,ip,secp256k1,tcp,udp
  Prylab team: 18.223.219.100 | aws-us-east-2-ohio       173            1  ok   attnets,eth2,id,ip,secp256k1,udp
  Lighthouse team: 172.105.173.25 | linode-au-sydney     185            2  ok   eth2,id,ip,ip6,secp256k1,udp,udp6
  EF: 212.99.218.66 | colo-dcl1                          163            1  ok   id,ip,ip6,secp256k1,udp,udp6
  Nimbus team: 3.120.104.18 | aws-eu-central-1-frankfu   180            1  ok   attnets,eth2,id,ip,secp256k1,tcp,udp
  Lodestar team: 160.119.254.161 | hostafrica-southafr   134            1  ok   id,ip,secp256k1,udp
  ... (18 rows in results/enr.txt)
  sizes: min 134 B, max 185 B, mean 167 B; all signatures valid: True

== Detail: Lighthouse team: 172.105.173.25 | linode-au-sydney
  RLP size 185 B (limit 300 B, 115 B spare)   seq = 2
  eth2        22 B  ENRForkID(fork_digest=b5303f2a, next_fork_version=01000000, next_fork_epoch=74240)
  id           6 B  "v4"
  ip           8 B  172.105.173.25
  ip6         21 B  2400:8907::f03c:92ff:fe6b:a13
  secp256k1   44 B  031c00f624a61ebf1f3d5b409c149162b2475c133907fd676ff625b8daa2caefd3 (compressed, 33 B)
  udp          7 B  9000
  udp6         8 B  9090
  node ID = keccak256(uncompressed pubkey) = 97209eae44c2d45dce2f9d949f33105891c0694a7d1f5f1783c43adce3a3f82e

== Synthetic record: Lighthouse bootnode + eth2/attnets/syncnets/cgc/nfd/quic of a Fulu node: 234 B

== Record size if the identity key and signature were post-quantum (limit 300 B, discv5 packet limit 1280 B)
  record                                 secp256k1 (today)            Falcon-512  ML-DSA-44 (FIPS 204)
  (key B / signature B)                            33 / 64             897 / 666           1312 / 2420
  EIP-778 test vector                         134 B (0.4x)         1604 B (5.3x)        3773 B (12.6x)
  Lighthouse bootnode                         185 B (0.6x)         1655 B (5.5x)        3824 B (12.7x)
  Nimbus bootnode                             180 B (0.6x)         1650 B (5.5x)        3819 B (12.7x)
  EF bootnode                                 163 B (0.5x)         1633 B (5.4x)        3802 B (12.7x)
  synthetic full Fulu node record             234 B (0.8x)         1704 B (5.7x)        3873 B (12.9x)
  largest bootnode (185 B)                    185 B (0.6x)         1655 B (5.5x)        3824 B (12.7x)
```

Real mainnet consensus bootnode records are 134-185 bytes; the key (44 B with its key name) and
the signature (66 B with prefix) are about 110 of those bytes. The bootnodes still advertise the
phase0 digest `b5303f2a` (or, for the Prysm nodes, `f5a5fd42` = the digest of an all-zero
`ForkData`): they only serve discovery and are never updated, so a client must not use a
bootnode's `eth2` field to judge the chain. A record carrying every current consensus field (`eth2`,
`attnets`, `syncnets`, `cgc`, `nfd`, `quic`) is about 234 bytes - 66 bytes below the limit. Replacing
only the key and signature with Falcon-512 gives about 1.6-1.7 kB (5.5x the limit), with ML-DSA-44
about 3.8-3.9 kB (12.7x the limit), and three times the 1,280-byte discv5 packet: such a record could
not even be carried in one discv5 NODES packet, let alone 16 of them, or in a DNS TXT record.
Post-quantum node identity therefore needs a protocol change (e.g. hash-based node IDs with keys
fetched separately, or a different record transport), not just a new identity scheme name.

### 5. Distances and identifiers (`results/identifiers.txt`)

```
== 2. EIP-2124 fork identifier, mainnet (CRC32 over genesis hash and passed forks)
  fork            activation  FORK_HASH  FORK_NEXT   RLP([hash, next])
  (genesis)                0  fc64ec04
  Homestead          1150000  97c2c34c   1920000     c98497c2c34c831d4c00
  ...
  GrayGlacier       15050000  f0afd0e3   1681338455  ca84f0afd0e38464373057
  Shanghai        1681338455  dce96c2d   1710338135  ca84dce96c2d8465f1b057
  Cancun          1710338135  9f3d2254   1746612311  ca849f3d225484681b3057
  Prague          1746612311  c376cf8b   1764798551  ca84c376cf8b846930b057
  Osaka           1764798551  5167e2a6   1765290071  ca845167e2a68469383057
  BPO1            1765290071  cba2a1c0   1767747671  ca84cba2a1c084695db057
  BPO2            1767747671  07c9462e   0           c68407c9462e80

== 3. Consensus-layer fork digests, mainnet
  genesis_validators_root = 4b363db94e286120d76eb905340fdd4e54bfe9f06bf33ff6cf5ad27f511bfe95
  fork                   epoch version   digest    observed  gossip topic for blocks
  phase0                     0 00000000  b5303f2a  -         /eth2/b5303f2a/beacon_block/ssz_snappy
  altair                 74240 01000000  afcaaba0  -         /eth2/afcaaba0/beacon_block/ssz_snappy
  bellatrix             144896 02000000  4a26c58b  -         /eth2/4a26c58b/beacon_block/ssz_snappy
  capella               194048 03000000  bba4da96  -         /eth2/bba4da96/beacon_block/ssz_snappy
  deneb                 269568 04000000  6a95a1a9  -         /eth2/6a95a1a9/beacon_block/ssz_snappy
  electra               364032 05000000  ad532ceb  ad532ceb  /eth2/ad532ceb/beacon_block/ssz_snappy
  fulu                  411392 06000000  cc2c5cdb  cc2c5cdb  /eth2/cc2c5cdb/beacon_block/ssz_snappy
  BPO 1 (15 blobs)      412672 06000000  cb0d1acc  cb0d1acc  /eth2/cb0d1acc/beacon_block/ssz_snappy
  BPO 2 (21 blobs)      419072 06000000  8c9f62fe  -         /eth2/8c9f62fe/beacon_block/ssz_snappy

  Fulu rule (EIP-7892): digest = (fork_data_root XOR sha256(le64(epoch) || le64(max_blobs)))[:4]
    fork_data_root(06000000, gvr) = 82fae541f8a3db43adb5e7997ac5f562cf682ce6bc41b8ec28ba1a07413b840b  (unmasked prefix 82fae541)
    Fulu (Electra blob params)  mask = sha256(le64(364032) || le64( 9)) = 4ed6b99a..  -> cc2c5cdb
    BPO 1                       mask = sha256(le64(412672) || le64(15)) = 49f7ff8d..  -> cb0d1acc
    BPO 2                       mask = sha256(le64(419072) || le64(21)) = 0e6587bf..  -> 8c9f62fe
```

The execution-layer fork ID is a running CRC32: each passed fork appends its block number (before
the Merge) or timestamp (after, EIP-6122) as 8 big-endian bytes. The mainnet timestamps were derived
from the consensus fork epochs (genesis 1606824023 + epoch x 384 s), and the resulting Osaka, BPO1
and BPO2 hashes match the values published in EIP-7607 exactly - so the two layers' schedules agree.
The Merge itself is absent because it was triggered by total difficulty. On the consensus side every
fork gets a new 4-byte digest that appears in every gossip topic, so nodes on different forks simply
do not share topics. Since Fulu the digest also changes at blob-parameter-only forks, although the
fork version stays `06000000`: the 32-byte fork data root is XOR-ed with a hash of the active blob
schedule entry. Note that even at the Fulu fork itself the mask applies (with the Electra blob
parameters 364032/9), so the real Fulu digest is `cc2c5cdb`, not the unmasked `82fae541` - a Prysm
log of 2025-12-03 in `sources/discord/archive/fusaka-upgrade.md` shows the topic
`/eth2/cc2c5cdb/data_column_sidecar_82/ssz_snappy`.

Log-distance: two IDs that differ in the first bit are at distance 256, in the last bit at 1. Half of
the ID space is at distance 256 from any node, so with 10,000 nodes the nearest node is expected at
about distance 243, and buckets below about 238 are almost always empty (expected occupancy
10,000 x 2^-18 = 0.04).

### 6. Snappy (`results/snappy.txt`)

```
== Gossip: SingleAttestation as a snappy BLOCK (240 B SSZ -> 231 B)
  topic /eth2/8c9f62fe/beacon_attestation_17/ssz_snappy
     0  f0 01                            varint: uncompressed length 240
     2  04 05 00                         literal, 2 B
     5  16 01 00                         copy 6 B from 1 B back
     ...
   101  f0 7f 34 a0 40 05 bc af 20 6e .. literal, 128 B
  message-id = SHA256(MESSAGE_DOMAIN_VALID_SNAPPY || le64(len(topic)) || topic || ssz)[:20] (Altair+)
             = 31dbd7550e0d1f8885bf99c55b428390a51090d6

== Req/resp response chunk for Status: result + varint + snappy FRAMES (112 B on the wire)
     0  00                               result code 0 = success
     1  5c                               varint: SSZ length 92
     2  ff 06 00 00 73 4e 61 50 70 59    stream identifier: type ff, length 6, "sNaPpY"
    12  01 60 00 00 97 7c 27 3d          uncompressed chunk: type 01, length 96, masked CRC32C 3d277c97

== Compression on typical payloads (this simple compressor)
  payload                                            raw   block  framed
  StatusV2 (92 B, mostly hashes)                      92      92     110
  SingleAttestation (240 B)                          240     231     249
  Attestation (299 B, bitlist + sparse sig)          299     147     165
  4096 zero bytes (empty block fields)              4096     196     214
  4096 random bytes (hashes, signatures, blobs)     4096    4101    4114
```

Gossip uses the bare snappy block format: a varint length, then literals and back-references. The
attestation shrinks only from 240 to 231 bytes - the zero bytes of the 8-byte integers compress, the
hashes and the 96-byte signature do not. Req/resp uses the framing format: a 10-byte stream
identifier and an 8-byte chunk header (type, 3-byte length, masked CRC32C) per 64 KiB, so a small
Status response costs 112 bytes for 92 bytes of SSZ; incompressible chunks are sent as type `01`
(uncompressed). Random data (hashes, signatures, blob contents) does not compress at all; the
"Attestation" row compresses well only because its example signature is mostly zero bytes - a
real BLS signature would not.

## What to try next

1. In `rlp.py`, add the integers 255 and 256, a 255-byte and a 256-byte string to `run_examples()`:
   the length of the length grows from one to two bytes (`b8 ff` -> `b9 01 00`).
2. In `ssz.py`, raise the committee size in `sample_objects()` from 500 to 2,048: the bitlist
   grows (63 -> 257 B), the offset stays 236, and the Merkle tree of the
   bitlist keeps its fixed depth (limit 131,072 bits = 512 chunks), so proofs do not grow.
3. In `enr.py`, add SLH-DSA-128s (32 B key / 7,856 B signature) to `PQ_SCHEMES`: the record grows
   to 7,978 B for the Lighthouse bootnode, 27x the limit - small keys do not help when the
   signature is large.
4. In `vectors/cl_mainnet_forks.json`, add a third blob schedule entry: a new digest appears for it
   even though the fork version does not change; in `identifiers.py`, compute a fork ID for a
   hypothetical new timestamp fork and see FORK_NEXT announce it beforehand.

## Limits

* These are encodings, not a network: nothing here measures latency, bandwidth or peer behaviour.
* Example SSZ/RLP objects use placeholder hashes and invented slot numbers; their sizes are exact
  for the given types, but compression ratios depend on the real content.
* The snappy compressor is simpler than Google's; real clients may compress a little better. The
  framing/block layouts are exact.
* The RLP-vs-SSZ comparison maps containers to lists; real RLP messages (e.g. eth Status) have their
  own schemas, and the execution layer commits to structures with Merkle-Patricia tries, not
  with SSZ-style trees.
* The post-quantum ENR sizes swap only the key and signature lengths; a real post-quantum identity
  scheme might also change the node-ID derivation and key names. Falcon-512 signatures vary in
  length (666 B is the usual padded size).
* Mainnet constants are as of consensus-specs `2ea9d96a` (BPO2 is the latest scheduled fork; Gloas
  is not scheduled).
