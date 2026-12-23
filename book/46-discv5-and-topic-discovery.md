# Chapter 46. discv5 in full, and topic discovery

> **In one paragraph.** Chapter 8 showed how an Ethereum node finds its first peers and gave the main ideas of the Node
> Discovery Protocol v5 (discv5). This chapter opens the protocol completely. Part A rebuilds discv5 from the record to
> the lookup: what every node stores, the distance and the table, the packet with its masking and encryption, the
> handshake with every input of its key derivation and signature, the messages, the lookup, the attacks and the
> versions. A small experiment decodes the specification's own test vectors, so you can follow a real handshake byte by
> byte. Part B treats topic discovery (TopDisc), the extension that lets a node find peers that offer one particular
> service. It explains the problem, the three designs of the last ten years, the design merged in June 2026, and the
> large rewrite proposed in an open pull request of 13 December 2026. After the chapter you can implement discv5 and
> TopDisc from the text, compute a TopDisc waiting time by hand, and say why each rule exists and what is still open.

**You need:** Chapter 4 (Kademlia, Sections 4.4 to 4.9), Chapter 8 (Sections 8.4 and 8.6 to 8.10), and for the
cryptography Chapter 45 (SHA-256, HMAC and HKDF, Sections 45.4 to 45.7).  **You will meet again:** Chapter 18 (how the
consensus layer uses discv5), Chapter 38 (post-quantum discovery), Chapter 43 (open problems), Chapter 44 (exercises,
Section 44.9).

## 46.1 The problem, and how to read this chapter

A node that starts with nothing must find a few dozen useful peers among about ten thousand. Chapter 8 told that
story at the level of design: why discv4 was replaced, what an Ethereum Node Record (ENR) is, why discv5 masks its
packets and runs a challenge-response handshake. That level is enough to use a client. It is not enough for three
tasks that a protocol engineer meets:

1. **Implementing or debugging the protocol.** Two clients disagree about a packet. Which byte is wrong? You need
   the exact inputs of every key derivation and signature, and a real example to compare against.
2. **Judging an attack.** Can an attacker with one server and a few hundred node IDs fill a node's table, or the
   advertisement cache of a topic registrar? You need the table rules, the limits and the admission formula.
3. **Following the specification as it changes.** The discv5 text received three merged pull requests on 11 December
   2026 (#297, #320 and #329), and a rewrite of topic discovery that adds 1,438 lines was opened on 13 December 2026.
   You need to know which text is the specification and which is a proposal.

This chapter therefore keeps three layers apart everywhere:

- **The merged specification.** The repository formerly called `ethereum/devp2p` now redirects to
  `ethereum/network-specs`. On 4 December 2026 a commit by Felix Lange ("all: move execution specs into place",
  `f64ab67`) moved the discv5 files from `discv5/` to `discovery/discv5/`. We cite the state of `master` at commit
  `9a2eb4d` of 11 December 2026. On 23 December 2026 `master` is at `42ceb27` of 22 December, with no change to the
  discovery files since then. The date of the rename of the repository was not found.
- **Open pull requests.** Each one is named with its number, its author's GitHub name, its date and its review state,
  and is presented as a proposal. Section 46.25 lists all of them.
- **Implementations.** We describe only code we read: upstream go-ethereum at commit `6fe8b63` (27 November 2026),
  and the TopDisc forks `datahop/go-ethereum` (branch `topdisc`) and `datahop/discv5` (branch `topdisc`), as of
  1 December 2026. Their one later commit that we saw, of 15 December, renames the capability key to `ng`. We also
  read the description of the upstream go-ethereum pull request for TopDisc (Section 46.24.1).

> **Status (23 December 2026).** discv5 v5.1 is Mainnet on the consensus layer since 2020 and on the execution layer
> beside discv4. TopDisc is Specified: merged on 15 June 2026 (PR #270), not deployed in any released client. Open
> PR #338 (opened 13 December 2026, ready for review since 15 December, no review yet) proposes to rewrite most of
> TopDisc; it is Proposed. An open go-ethereum pull request implements it (Section 46.24.1). The v5.2 draft
> (PR #227) is Proposed and has been open since March 2023.

The experiment of this chapter lives in `experiments/discv5/`. It is written in plain Python with no dependencies.
`packets.py` decodes the specification's wire test vectors; `topdisc.py` computes waiting times and simulates
registrars and searches. Every number in this chapter that comes from the experiment says so, and the files in
`experiments/discv5/results/` hold the full output.

```mermaid
flowchart TD
    A["<b>Part A: discv5</b>"] --> B["record and node ID<br/>(46.3)"]
    B --> C["distance and table<br/>(46.4)"]
    C --> D["packet and masking<br/>(46.5)"]
    D --> E["handshake and keys<br/>(46.6)"]
    E --> F["messages (46.7)"]
    F --> G["lookup (46.8)"]
    G --> H["<b>Part B: TopDisc</b><br/>(46.11 to 46.25)"]
    H --> I["registration and<br/>waiting time"]
    H --> J["search"]
```

The diagram shows the order of the chapter. Each box of Part A uses the boxes above it. Part B uses all of Part A:
TopDisc messages travel in discv5 packets, and TopDisc tables are built from the discv5 table.

# Part A. discv5 in full

## 46.2 Who holds what

discv5 has no servers and no clients. Every node runs the same code and plays two roles at different moments. The
**initiator** is the node that sends the first packet to a peer with which it has no session. The **recipient** is
the node that receives it. In the specification and in this chapter, node A is the initiator and node B the
recipient. A node can be initiator towards one peer and recipient towards another at the same time.

Table 46.1 lists what every discv5 node stores. Nothing in the protocol is stored outside a node.

Table 46.1 - The state of one discv5 node

| What | Contents | Lifetime | Secret? |
|---|---|---|---|
| Static private key | a secp256k1 scalar, 32 bytes (identity scheme "v4") | as long as the node keeps its identity | yes |
| Local record (ENR) | signed record: `seq`, `id`, `secp256k1`, `ip`, `udp`, others | until the next change, then `seq` + 1 | no |
| Node table | up to 16 records per distance bucket, with liveness data | soft state, refreshed | no |
| Session cache | per (node ID, IP, port): `initiator-key`, `recipient-key`, nonce counter | until evicted or replaced | yes |
| Pending requests | request ID, message, nonce of the packet, timer | until answered or timed out | no |
| Pending challenges | the WHOAREYOU sent to an endpoint (its `challenge-data`) | about one handshake timeout | no |
| Endpoint statements | the addresses that peers report in PONG | minutes | no |

Three operations use this state:

- **Sending a request** reads the session cache. If there is a session, the node encrypts with its write key. If
  there is none, it starts a handshake.
- **Receiving a packet** reads the session cache, the pending challenges and, for responses, the pending requests.
- **Table maintenance** sends PING and FINDNODE on its own schedule and updates the node table.

The static private key is the only long-term secret. The session keys are short-term secrets derived from it. Every
other item is public or can be learned by asking.

## 46.3 The record fields the handshake needs

Chapter 8 (Section 8.4) explained the Ethereum Node Record. Here we need only the fields that discv5 reads. The
record is the RLP list

```text
record    = [signature, seq, k1, v1, k2, v2, ...]   sorted keys, <= 300 B
content   = [seq, k1, v1, k2, v2, ...]
signature = 64-byte r || s ECDSA over keccak256(rlp(content))   ("v4" scheme)
```

The fields discv5 uses are:

- `id` = `"v4"`: the **identity scheme**, which says how to verify the signature and how to compute the node ID.
- `secp256k1`: the 33-byte compressed public key.
- `ip` and `udp` (IPv4), `ip6` and `udp6` (IPv6): the endpoint to which packets go.
- `seq`: the sequence number. A node raises it whenever it changes its record.

The **node ID** in scheme "v4" is `keccak256(x || y)`, where `x || y` is the 64-byte uncompressed public key. The
handshake depends on this binding: a node proves that it owns a node ID by signing with the key whose hash is that
ID.

> **Example.** The experiment checks the binding on the test keys of the specification. `node-a-key` gives the node
> ID `aaaa8419...56a69fbb` and `node-b-key` gives `bbbb9d04...5de64db9` (`python selftest.py`, section `packets`).
> The leading `aaaa` and `bbbb` are not a property of the hash: the authors of the test vectors searched for keys
> whose IDs start that way, to make the vectors easier to read.

**Port numbers.** EIP-778 and `enr.md` do not say how many bytes a port may have. Issue #273 reported that
implementations disagree about records with port values above 65535. Open PR #337 by `rorupuntou` (12 December
2026, review required) proposes two rules. In `enr.md`: ports are 16-bit numbers, and values outside 0 to 65535
SHOULD be rejected. In `discv5-wire.md`: a node that receives NODES validates each record on its own and skips a bad
one instead of dropping the whole response. The second rule matters for robustness: one malformed record from a
third party should not make a node discard fifteen good ones.

## 46.4 Distance, buckets and the node table

### 46.4.1 XOR distance and log distance

discv5 uses the Kademlia metric of Chapter 4. The **distance** of two node IDs `a` and `b` is `a XOR b`, read as a
256-bit unsigned integer. The **log distance** is the number of the highest bit in which they differ. The merged text
defines it as

```text
logdistance(a, b) = log2(distance(a, b))
```

That formula is not precise: `log2` of most integers is not an integer, and it is undefined for distance 0. Every
implementation uses the bit length of `a XOR b`. Open PR #312 by `tcoratger` (22 November 2026, updated 8 December
2026) proposes to write it down:

```text
logdistance(a, b) = floor(log2(a XOR b)) + 1     if a != b
logdistance(a, a) = 0
```

So the log distance is 256 when the IDs differ in the first bit, and 1 when they differ only in the last bit. PR #312
also numbers the buckets `1 <= i <= 256` to match.

> **Example.** For the two test IDs, `aaaa... XOR bbbb...` begins with the byte `0x11` = `0001 0001`. The first three
> bits are zero, so the highest differing bit is bit 253 (counting the last bit as 1), and
> `logdistance(A, B) = 253`. Half of all IDs lie at distance 256 from any node, a quarter at 255, and in general a
> share of `2^-(257-d)` at distance `d`. With 10,000 nodes, the nearest one is expected near
> `256 - log2(10,000) = 242.7` (Chapter 8, Section 8.9.2).

### 46.4.2 Buckets, replacement and liveness

The node table groups records by log distance from the local node ID into **k-buckets** (Chapter 4). The theory
document sets `k = 16` and gives these rules; the rationale adds the reasons:

1. Within a bucket, records are sorted by the time they were last seen, the least recently seen first.
2. When a new node arrives for a full bucket, the least recently seen entry must be revalidated. If it does not
   answer, it is removed and the new node takes its place. But "checking node liveness whenever a node is to be added
   to a bucket is impractical and creates a DoS vector" (theory). So liveness checks run asynchronously, and the
   rationale recommends a schedule "independent of incoming requests", so that an attacker cannot empty a table by
   sending traffic.
3. A node must not relay a record whose liveness it has not verified: "When a node is added to the Kademlia table, it
   must pass at least one check on the IP declared in the node record before it can be returned in a NODES
   response." (rationale, "On Amplification and Replay"). The theory suggests one flag per entry: has it ever
   answered a PING?
4. Implementations "should favor long-lived nodes" (rationale). The number of past liveness checks of an entry is a
   measure of its age.

The spares form a **replacement cache**: a short list per bucket of nodes that were seen but did not fit. When a
bucket entry fails its liveness check, one of the replacements takes its place (go-ethereum picks one at random).

go-ethereum shows how these rules become numbers. In `p2p/discover/table.go` at commit `6fe8b63`:

- `bucketSize = 16` and `maxReplacements = 10`;
- `nBuckets = hashBits / 15 = 17`, with `bucketMinDistance = hashBits - nBuckets = 239`: all distances up to 239
  share the first bucket, because in a network of tens of thousands of nodes those buckets are almost always empty;
- `bucketIPLimit = 2` and `bucketSubnet = 24`: at most 2 records from one /24 network per bucket;
  `tableIPLimit = 10`: at most 10 from one /24 in the whole table;
- revalidation runs from `table_reval.go` with two lists, a fast one for new entries and a slow one for established
  ones, at a `PingInterval` of 3 s for the fast list and three times that, 9 s, for the slow
  one; `RefreshInterval` is 30 minutes, after which the table runs random lookups.

### 46.4.3 Learning one's own endpoint

A node behind a home router does not know its public IP address and port. discv5 tells it. A PONG carries
`recipient-ip` and `recipient-port`: the address from which the PING arrived, as the PONG's sender saw it. A node
that collects such statements from several peers can put the agreed address into its own record and raise `seq`.

The theory document mentions this use of PONG and also UPnP or NAT-PMP. It does not say how many statements are
enough. go-ethereum's answer is in `p2p/enode/localnode.go`: it predicts its endpoint when at least
`iptrackMinStatements = 10` statements within `iptrackWindow = 5 minutes` agree. It keeps one statement per reporting
host and picks the endpoint named most often. It also remembers its own contacts for 10 minutes, to tell whether the
router lets in packets from hosts it never contacted (full-cone NAT, Chapter 8). A single peer cannot change another
node's record this way: it would need statements from at least ten different hosts.

> **Common mistake.** "The `ip` in my record is what other nodes use to reach me, so they will reply there." No.
> The wire specification says: "When responding to a request, the response should be sent to the UDP envelope
> address of the request." The record is used to start contact; replies go to where the packet came from. A node
> with a wrong `ip` in its record can still query others. It cannot be found by them.

## 46.5 The packet

### 46.5.1 The layout

Every discv5 packet has the same three parts (`discv5-wire.md`, "Protocol Header"):

```text
packet        = masking-iv || masked-header || message
masked-header = aesctr_encrypt(masking-key, masking-iv, header)
masking-key   = dest-id[:16]
masking-iv    = uint128, random, unique per packet                    16 B
header        = static-header || authdata
static-header = protocol-id || version || flag || nonce || authdata-size
  protocol-id   = "discv5"                                             6 B
  version       = 0x0001                                               2 B
  flag          = uint8: 0 ordinary, 1 WHOAREYOU, 2 handshake          1 B
  nonce         = uint96, unique per message packet                   12 B
  authdata-size = uint16                                               2 B
message       = aesgcm_encrypt(key, nonce, message-pt, message-ad)
message-pt    = message-type || message-data        (message-data: RLP)
message-ad    = masking-iv || header
```

The **masking-iv** is the 16-byte initial counter block of the masking cipher. The **static header** is the fixed
23-byte start of every header. The **authdata** is the variable part of the header, whose layout depends on the
`flag` (Table 46.2). All integers are big-endian; PR #320 by `tcoratger`, merged on 11 December 2026, added this
to the notation section: `uintN` "is an unsigned integer of N bits, encoded as N/8 bytes in big-endian order".

Table 46.2 - The three packet kinds of discv5 v5.1 (identity scheme "v4")

| `flag` | Packet | `authdata` | `authdata-size` | Message |
|---|---|---|---|---|
| 0 | ordinary message | `src-id` | 32 | encrypted |
| 1 | WHOAREYOU | `id-nonce` (16) `\|\|` `enr-seq` (8) | 24 | none |
| 2 | handshake message | `src-id \|\| sig-size \|\| eph-key-size \|\| id-signature \|\| eph-pubkey \|\| record` | 34 + 64 + 33 + len(record) | encrypted |

The rules for the fields are short:

- **`nonce`.** The sender generates a new 96-bit value for every packet except WHOAREYOU. In WHOAREYOU, the `nonce`
  "must be set to the `nonce` of the message packet that caused the WHOAREYOU response". The nonce has two jobs: it is
  the AES-GCM nonce of the message, and it lets node A match a WHOAREYOU to the request that caused it.
- **`src-id`.** The sender's node ID, in clear inside the masked header. The recipient needs it before it can
  decrypt anything: it selects the session keys by it.
- **The message.** It is encrypted with AES-128-GCM under the sender's write key. GCM appends a 16-byte tag. The
  **associated data** `message-ad` is everything before the message, unmasked. It is authenticated but not encrypted,
  so a change to any header byte breaks the tag.

**Sizes.** "The maximum size of any packet is 1280 bytes." The minimum is 63 bytes, the size of a WHOAREYOU: 16 + 23 +
24 = 63. "Implementations should reject packets smaller than this size." The value 1,280 is also the smallest MTU that
an IPv6 link may have, and this is probably where the number comes from (our reading; the specification gives no
reason). But the two do not match exactly. The 1,280 bytes of discv5 are the UDP payload, and an IPv6 header (40 bytes)
and a UDP header (8 bytes) come on top. A full packet is therefore 1,328 bytes on the wire. Only a discv5 packet of at
most 1,232 bytes is sure to pass every IPv6 path in one piece.

### 46.5.2 Decoding a packet byte by byte

The recipient reads a packet in four steps:

1. Take the first 16 bytes as `masking-iv`. Build AES-128-CTR with the key `dest-id[:16]` (its own node ID) and the
   counter block `masking-iv`.
2. Decrypt the next 23 bytes: the static header. If the first six bytes are not `discv5`, stop: "Implementations
   should not respond to packets with mismatching `protocol-id`."
3. Read `authdata-size` and decrypt that many more bytes from the same key stream. That is the authdata.
4. The rest of the packet is the message. Choose the key from the session cache by `src-id` and the sender's address,
   and open it with AES-GCM, using `nonce` and `masking-iv || header` as associated data.

> **Example.** The first packet vector of the specification is a PING from A to B, 95 bytes long. The experiment
> unmasks it with B's ID and prints every field (`python packets.py`, file `results/packet_ping.txt`):

```text
  masking-iv   bytes 0-15    00000000000000000000000000000000
  masking-key  dest-id[:16]  bbbb9d047f0488c0b5a93c1c3f2d8baf
  masked header, bytes 16-70 (55 bytes), unmasked with AES-CTR:
  unmasked static header (23 bytes):
   off len field
    16   6 protocol-id    646973637635 = "discv5"
    22   2 version        0001 = 1
    24   1 flag           00 = 0 (ordinary message)
    25  12 nonce          ffffffffffffffffffffffff
    37   2 authdata-size  0020 = 32
    39  32 authdata = src-id
            aaaa8419e9f49d0083561b48287df592939a8d19947d8c0ef88f2a4856a69fbb
  message, bytes 71-94 (24 bytes = 8 ciphertext + 16 tag):
            b84102ed931f66d1492acb308fa1c6715b9d139b81acbdcc
```

The vector uses a key of sixteen zero bytes in place of a session key. With it, the 24-byte message opens to the
8-byte plaintext `01 c6 84 00000001 02`:

- `01` is the message type, PING;
- `c6` is an RLP list header for 6 bytes of payload;
- `84 00000001` is the request ID, a 4-byte string;
- `02` is `enr-seq` = 2.

So the packet costs 16 + 23 + 32 + 8 + 16 = 95 bytes. The experiment then encodes the decoded fields again and gets
the vector back byte for byte. The masking-iv of the vector is all zeros, which makes it easy to read. A real
implementation must draw it at random for every packet.

### 46.5.3 Masking

The masking key is the first half of the *recipient's* node ID. Anyone who knows that ID can unmask the header, and
the ID is in the recipient's public record. So masking hides nothing from an observer who watches a known node.
Chapter 8 (Section 8.7.2) gives its purpose in the words of the specification: "to avoid static identification of the
protocol by firewalls". The experiment shows what masking leaves visible to an observer who knows B's ID
(`results/eavesdropper.txt`):

```text
  PING           flag 0, src-id aaaa8419...56a69fbb
  WHOAREYOU      flag 1, enr-seq 0
  handshake+ENR  flag 2, src-id aaaa8419...56a69fbb, record (127 bytes:
      id/ip/secp256k1)
```

Such an observer learns the packet kind, the sender's node ID and, in a handshake, the sender's full record. It does
not learn the message: the requested distances, the returned records, the TALKREQ payload. An observer who does not
know the recipient's ID sees 16 random bytes followed by bytes that look random. The experiment tries to unmask with
a wrong ID and the check of `protocol-id` fails.

> **Design decision: the masking key is the recipient's node ID**
>
> - **The question.** Under which key should the header be masked? The header must be readable by the recipient
>   before it knows who sent the packet, because `src-id` is in the header. Settled with the v5.1 format (proposed
>   May 2020, merged 2020-10-07); Chapter 8 treats the choice of a masked format as such.
> - **The options.** (a) No masking. (b) Masking under a constant key written in the specification. (c) Masking
>   under a key that only the recipient and its contacts know without a session: its own node ID. (d) Encrypting the
>   header with the session keys.
> - **The choice and the reason.** (c). The key must be known to the recipient before any session exists, which
>   rules out (d) for the first packet and for WHOAREYOU. The rationale states the goal as obfuscation "to prevent
>   accidental packet mangling or trivial sniffing" and to "avoid inclusion of obvious markers to prevent naive
>   blocking". With (c), a firewall that wants to detect discv5 must know the ID of the node behind each address and
>   run AES for each packet; a fixed byte pattern no longer works.
> - **If we had chosen differently.** With (a), every packet carries `discv5 00 01` at byte 16, and a single
>   pattern blocks discovery for every Ethereum node. With (b), the same pattern is one AES call away: a vendor adds
>   the published key to its product once. With (d), the first packet of every contact would need its own masking,
>   which leads back to (c). The cost of (c) is 16 bytes of IV per packet (1.25 % of a full packet) and one AES-CTR
>   call. Its limit: an observer who crawls the network learns the IDs of nodes at known addresses and can unmask
>   their traffic. Defence against "advanced traffic analysis" is, in the rationale's words, "a secondary concern".
> - **Status.** Mainnet since v5.1 (2020). The v5.2 draft (Section 46.10) keeps the masking.

### 46.5.4 Nonces and the session counter

AES-GCM fails badly if one key encrypts two messages under the same nonce: an attacker can then compute the XOR of
the two plaintexts and forge tags. The theory document therefore asks every node to count the messages it sends in a
session and "strongly" recommends this nonce layout:

```text
nonce = uint32(outgoing message count) || 64 random bits
```

The counter makes nonces unique within a session even with a weak random number generator. The 64 random bits
keep them unique if the counter ever repeats a value under the same key, for example through a bug. A 32-bit counter
allows about four billion messages per session key, far more than a discovery session carries.

## 46.6 The handshake, step by step

### 46.6.1 The five steps

Node A wants to send FINDNODE (or any request) to node B. A has B's record; B may or may not have A's. The theory
document describes five steps. The diagram shows them; the paragraphs below give every computation.

```mermaid
sequenceDiagram
    participant A as Node A (initiator)
    participant B as Node B (recipient)
    autonumber
    A->>B: ordinary packet (flag 0)<br/>random message
    Note over B: no session for (A, address):<br/>store challenge
    B-->>A: WHOAREYOU (flag 1)<br/>id-nonce, enr-seq
    Note over A: ECDH, HKDF, id-signature
    A->>B: handshake packet (flag 2)<br/>request, encrypted
    Note over B: verify, derive keys, decrypt
    B-->>A: ordinary packet (flag 0)<br/>response, encrypted
```

Solid arrows come from A, dashed arrows from B. The numbers on the arrows are the step numbers used in the text
below.

**Step 1: A sends an ordinary packet.** If A has session keys for B at B's endpoint, it encrypts the request and the
exchange is over. If it has none, "it initiates the handshake by sending an ordinary message packet with random
message content". A remembers the request and the packet's `nonce`.

**Step 2: B answers with a challenge.** B unmasks the header, reads `src-id`, and looks up a session for that node ID
*and* the packet's source IP and port. If there is none, or if decryption fails, B "must initiate a handshake" with
WHOAREYOU:

- `nonce` = the nonce of A's packet;
- `id-nonce` = 16 fresh random bytes;
- `enr-seq` = the sequence number of the copy of A's record that B holds, or 0 if B has none.

B "must also store the A's record and the WHOAREYOU challenge for a short duration", because it needs both in step 4.

**Step 3: A processes the challenge.** A matches the WHOAREYOU to its request by `nonce`. Then it computes, in this
order:

```text
challenge-data = masking-iv || static-header || authdata   (of the WHOAREYOU,
                                                             unmasked, 63 B)
ephemeral-key  = new random secp256k1 private key
eph-pubkey     = ephemeral-key * G, compressed                          33 B
secret         = ecdh(dest-pubkey, ephemeral-key)                       33 B
kdf-info       = "discovery v5 key agreement" || node-id-A || node-id-B
prk            = HKDF-Extract(salt = challenge-data, IKM = secret)
key-data       = HKDF-Expand(prk, kdf-info, 32)                         32 B
initiator-key  = key-data[:16]          recipient-key = key-data[16:]
id-signature-input = "discovery v5 identity proof" || challenge-data
                     || eph-pubkey || node-id-B                        155 B
id-signature   = id_sign(sha256(id-signature-input))     64 B, r || s
```

Here `dest-pubkey` is B's static public key from B's record. `ecdh(pubkey, privkey)` multiplies the point by the
scalar and outputs the 33-byte compressed point: `0x02` if its y coordinate is even, `0x03` if odd, then its x
coordinate. HKDF is the RFC 5869 construction with HMAC-SHA-256 (Chapter 45, Section 45.8). The argument order of
`HKDF-Extract` was wrong in the theory text until PR #271 by `pavvan` ("fix HKDF-Extract argument order in key
derivation", merged 8 June 2026); since then it says that "the salt is `challenge-data` and the input keying
material is `secret`". The old line read `HKDF-Extract(secret, challenge-data)`. Read with RFC 5869's order (salt
first), it gives keys that do not match the test vectors, which always used `challenge-data` as the salt (our
experiment reproduces them that way).

A then decides whether to include its record. Here the merged text contradicts itself. The wire specification says:
"If `enr-seq` is zero, the record must be sent", and it may be omitted only when `enr-seq` "matches the current
sequence number of the sending node". The theory document says only: "If the sequence number in the challenge is
lower, it includes its record". Zero is lower than any real sequence number, so both readings send the record in the
case that matters most. But a reader of the theory text alone could think that a node with `seq` 0 never sends its
record. Open PR #313 by `tcoratger` (22 November 2026, updated 11 December 2026, review required) changes the theory
sentence to "zero or lower".

Finally A re-sends its request in a handshake message packet, encrypted with `initiator-key`, and stores the session.

**Step 4: B checks the handshake.** B loads the stored challenge and A's record. If it had no record of A, the packet
must contain one. B then:

1. verifies the record's signature, if a record is present, and checks that the record's node ID equals `src-id`;
2. verifies `id-signature` against the public key in A's record, over the `challenge-data` that B itself sent;
3. computes `secret = ecdh(eph-pubkey, B's static private key)`, which is the same point that A computed;
4. derives the same `initiator-key` and `recipient-key`;
5. decrypts the request with `initiator-key`. If the GCM tag verifies, the session is valid, and B answers with
   `recipient-key`.

**Step 5: A receives the response.** If A can decrypt it with `recipient-key`, B is authenticated: only the holder of
B's static private key could have computed `secret`. Note the asymmetry. A proves its identity with a signature. B
proves its identity by being able to answer.

### 46.6.2 The handshake byte by byte

The specification's fourth packet vector is A's handshake packet with record, 321 bytes. B's challenge had
`enr-seq` 0. The experiment plays node B (`results/packet_handshake_enr.txt`). First the unmasked header and
authdata:

```text
  authdata, 258 bytes = 34 + 64 + 33 + 127 (record):
    39  32 src-id
            aaaa8419e9f49d0083561b48287df592939a8d19947d8c0ef88f2a4856a69fbb
    71   1 sig-size       64
    72   1 eph-key-size   33
    73  64 id-signature (r || s)
            a439e69918e3f53f555d8ca4838fbe8abeab56aa55b056a2ac4d49c157ee7192
            40a93f56c9fccfe7742722a92b3f2dfa27a5452f5aca8adeeab8c4d5d87df555
   137  33 eph-pubkey
            039a003ba6517b473fa0cd74aefe99dadfdb34627f90fec6362df85803908f53
            a5
   170 127 record (ENR, RLP):
```

Two more inputs are needed to repeat the computation. The `challenge-data` is the unmasked WHOAREYOU packet that B sent
before (63 bytes: a zero masking IV, the static header, the id-nonce and the zero `enr-seq`), and `node-b-key` is B's
static private key:

```text
  challenge-data =
        00000000000000000000000000000000
        6469736376350001010102030405060708090a0b0c0018
        0102030405060708090a0b0c0d0e0f10 0000000000000000
  node-b-key     =
        66fb62bfbd66b9177a138c1e5cddbe4f7c30c343e94e68df8769459cb1cde628
```

Then B's computation, step by step:

```text
  3. secret = ecdh(eph-pubkey, node-b-key) =
        03a3817f091ce7b59d9407fd83146054ce18c174318efebd1bb683ada2c2369c
        18
  4. prk = HKDF-Extract(salt = challenge-data, IKM = secret) =
        d6b0dd60c0ea44b5318ffcc8f8acf14be566dd22904f6e070f4f96eb3342af3f
     key-data = HKDF-Expand(prk, "discovery v5 key agreement"
                || src-id || dest-id, 32) =
        53b1c075f41876423154e157470c2f48a481e0236e0cc759796a55562a812182
     initiator-key = 53b1c075f41876423154e157470c2f48  A writes, B reads
     recipient-key = a481e0236e0cc759796a55562a812182  B writes, A reads
     initiator-key = the vector's read-key 53b1c075f41876423154e157470c2f48
  5. the record: seq 1, id=v4, ip=127.0.0.1
```

The record's signature verifies, and the hash of its public key equals `src-id`. The id-signature input has
27 + 63 + 33 + 32 = 155 bytes, and the signature verifies with A's key. The message opens to a PING with request ID
`00000001` and `enr-seq` 1. The experiment then plays node A with the vector's ephemeral key: it gets the same
33-byte secret from the other side, and its signature, made with deterministic nonces (RFC 6979) and the low-s rule,
equals the one in the packet bit for bit. So the whole 321-byte packet re-encodes exactly.

The third packet vector is the same handshake for a challenge with `enr-seq` 1. A's record has `seq` 1, so A leaves
the record out and the packet has 194 bytes. Its challenge-data ends in `0000000000000001` instead of eight zero
bytes, so every derived value differs: its `initiator-key` is `4f9fac6de7567d1e3b1241dffe90f662`. One changed byte of
the challenge changes all keys, which is what binds the session to this one challenge.

> **Try it.** Run `python packets.py` in `experiments/discv5/`. Change one byte of `HANDSHAKE_ENR_CHALLENGE` and run
> again: the derived key no longer matches, the id-signature no longer verifies, and the GCM tag fails. Then change
> one byte of the masked header of `PING_PACKET`: unmasking still works, but GCM rejects the message, because the
> header is associated data (`python packets.py --selftest` runs this check).

The specification also gives vectors for each primitive. All four come out exactly (`results/crypto.txt`). For AES-GCM
the experiment prints the intermediate values, so you can follow the mode (NIST SP 800-38D):

```text
  key 9f2d77db7004bf8a1a85107ac686990b  nonce 27b5af763c446acd2749fe8e
  pt  01c20101 = PING: type 01, rlp list [req-id 01, enr-seq 01]
  H   = AES(key, 0^128)          700363692e2f082e96c696ee582a5517
  J0  = nonce || 00000001        27b5af763c446acd2749fe8e00000001
  ciphertext (4 bytes)           a5d12a2d
  S   = GHASH_H(ad, ct, lengths) 159494a64631d3511dfed690d9a6ab4a
  tag = AES(key, J0) xor S       94b8ccb3ba55558229867dc13bfa3648
  ct || tag = a5d12a2d94b8ccb3ba55558229867dc13bfa3648
```

`H` is the hash key of GCM's polynomial MAC, called **GHASH**. `J0` is the first counter block. The plaintext is
encrypted with the counter blocks after `J0`; GHASH runs over the associated data, the ciphertext and their lengths;
and the tag is GHASH's output masked with the encryption of `J0`.

### 46.6.3 Sessions, lost sessions and concurrency

The session cache maps (node ID, IP, port) to the two keys and a message counter. The theory document says "it is
sufficient to store a limited number of sessions in an in-memory LRU cache", and that the key must include the
endpoint: "To prevent IP spoofing attacks, implementations must ensure that session secrets and the handshake are
tied to a specific UDP endpoint." go-ethereum keeps 1,024 sessions (`NewSessionCache(1024)` in
`p2p/discover/v5wire`) and allows 1 s for a handshake (`handshakeTimeout`).

A session can be lost on either side: the cache evicts it, the node restarts, or the peer moves to a new address. The
protocol needs no special message for this. The side that lost the keys cannot decrypt the next packet and answers
WHOAREYOU; the other side runs step 3 again. A roaming node needs no effort either: in the theory document's words,
roaming "requires no effort on behalf of the roaming node", because its peers refuse to decrypt packets from the new
endpoint and reply with WHOAREYOU.

Two cases need care, and both come from real bugs (Chapter 8, Section 8.8.3):

- **Several requests in flight.** If A sent FINDNODE, PING and TOPICQUERY before the WHOAREYOU arrived, "all buffered
  requests can be considered invalid" and only the request named by the WHOAREYOU `nonce` is re-sent as a handshake.
  The others go out after the session exists. A WHOAREYOU that matches no pending request is ignored.
- **A packet while a challenge is pending.** If B receives another ordinary packet from A while its WHOAREYOU is
  unanswered, B "should re-send the challenge which is already in progress" instead of making a new one. A new
  challenge would invalidate the handshake that A may already be sending. PR #278 by Akihito Nakano, merged on 17
  August 2026, added this rule.

> **Design decision: a challenge first, keys second**
>
> - **The question.** Should the first packet of a contact already carry the key agreement and the signature, or
>   should the recipient first send a fresh challenge? Settled with the v5 handshake (2019-2020).
> - **The options.** (a) A one-packet handshake: A sends its ephemeral key, a signature over a timestamp and an
>   encrypted request in its first packet (a pattern like Noise IK with early data). (b) A stateful connection
>   protocol over UDP, as in DTLS or QUIC with a full handshake for every contact. (c) The WHOAREYOU challenge: the
>   first packet is cheap and unauthenticated; B answers with a fresh `id-nonce`; A's handshake signs it.
> - **The choice and the reason.** (c). The rationale lists the goals: no replay of the handshake (1.2.1),
>   replay protection "independent of the clock" (1.1.7), and no amplification (1.2.7). A fresh nonce from B gives
>   replay protection without clocks. WHOAREYOU is 63 bytes, never larger than the packet that triggers it, so a
>   spoofed source gains nothing. And B does no public-key operation before A has invested one: the handshake "costs
>   as much to create as it costs to verify and cannot be replayed".
> - **If we had chosen differently.** With (a), the first packet saves one round trip (about 100 ms on a typical
>   path). But replay protection then needs timestamps, the same thing whose clock problems discv4 users complained
>   about. And B must run ECDH and a signature check (about 500 µs) for every spoofed first packet before it knows
>   whether the sender exists. With (b), each of the hundreds of contacts per minute needs a multi-packet handshake
>   and connection state, which the rationale's "Why UDP?" section rejects for discovery. The cost of (c): one extra
>   round trip per new contact, a small stored challenge per endpoint, and careful code for concurrent requests.
> - **Status.** Mainnet since 2020. The v5.2 draft keeps it and adds hole punching on top (Section 46.10).

### 46.6.4 What an eavesdropper and an active attacker learn

An **eavesdropper** who records all traffic of node B but knows nothing else learns, after unmasking with B's public
ID: the node IDs of B's contacts, the packet kinds, the timing and sizes, and every record sent in a handshake. It
does not learn the requests or responses. That protection is weak in one specific way. The handshake is "not
forward-secure" (rationale): `secret` depends on A's ephemeral key and B's *static* key. Anyone who later obtains B's
static private key can compute `secret` from a recorded `eph-pubkey`, derive both keys and decrypt the session. A
quantum computer that solves the elliptic-curve discrete logarithm can do the same from B's public key alone
(Section 46.9.5).

An **active attacker** gains little from tampering. Any change to a header byte or the message breaks the GCM tag. A
replayed handshake fails, because B's stored challenge contains a new `id-nonce`. A replayed response inside a session
fails if the node checks the request ID against its pending requests. But an active attacker who asks learns
everything that discv5 publishes: the rationale says that "active protocol participants can access node information"
by asking for it. Records and tables are public data by design.

## 46.7 The messages

### 46.7.1 The six base messages

Every message is `message-type || rlp(message-data)`, and `message-data` is an RLP list whose first element is the
**request ID**: "an RLP byte array of length <= 8 bytes", chosen by the requester and mirrored in every response.
Table 46.3 lists the six base messages of the merged specification. Section 46.20 treats the four TopDisc messages
0x07 to 0x0A.

Table 46.3 - The base messages of discv5 v5.1 (`discovery/discv5/discv5-wire.md`, 11 December 2026)

| Type | Message | `message-data` | Answered by |
|---|---|---|---|
| 0x01 | PING | `[request-id, enr-seq]` | one PONG |
| 0x02 | PONG | `[request-id, enr-seq, recipient-ip, recipient-port]` | - |
| 0x03 | FINDNODE | `[request-id, [distance₁, ..., distanceₙ]]` | one or more NODES |
| 0x04 | NODES | `[request-id, total, [ENR, ...]]` | - |
| 0x05 | TALKREQ | `[request-id, protocol, request]` | one TALKRESP |
| 0x06 | TALKRESP | `[request-id, response]` | - |

The details that matter for an implementation:

- **PING and PONG** carry `enr-seq`, the sender's current record version. A node that sees a higher `enr-seq` than the
  copy in its table fetches the new record. PONG adds `recipient-ip` (4 or 16 bytes) and `recipient-port` ("a
  16-bit integer"): the address from which the PING arrived (Section 46.4.3).
- **FINDNODE** asks for records at the listed log distances from the *recipient's* ID. "When distance `0` is
  requested, the result set should contain the recipient's current record." That sentence came with PR #297 by
  `tcoratger`, merged on 11 December 2026. It writes down what clients already did: go-ethereum's `appendBucketNodes`
  returns `tab.self()` for distance 0, and its `RequestENR` asks for `[]uint{0}` and expects exactly one record. The
  recommended result limit is 16 records.
- **NODES** carries the records. `total` is the number of NODES messages that make up the answer, so that the
  requester knows when it has them all. "Implementations may place a limit on the allowed maximum for `total`."
  When NODES answers FINDNODE, "the recipient should verify that the received nodes match the requested distances".
- **TALKREQ and TALKRESP** carry opaque requests for another protocol named by `protocol`. The recipient "must
  respond", with an empty `response` if it does not know the protocol (Chapter 8, Section 8.9.4).

### 46.7.2 Splitting NODES over packets

A record may have up to 300 bytes, and FINDNODE may return 16 of them: at least 4,800 bytes, but a packet holds 1,280.
So NODES is split over several messages. The experiment computes how many maximal records fit into one packet
(`results/sizes.txt`):

```text
Fixed overhead of an ordinary packet: 16 (iv) + 23 (static) + 32 (src-id)
  + 16 (tag) = 87 bytes
Room for NODES message-data: 1280 - 87 - 1 (message-type) = 1192 bytes
  3 records of 300 bytes: message-data   916 bytes -> fits
  4 records of 300 bytes: message-data  1216 bytes -> too big
At most 3 maximal records fit in one NODES packet, so 16 maximal records
take 6 packets (16 / 3, rounded up).
```

The 916 bytes include an 8-byte request ID, `total`, and the RLP list headers. With the typical record of about
167 bytes, seven fit in one packet and 16 records take three (Chapter 8, Section 8.9.3).

go-ethereum does not compute the exact size. Its `packNodes` adds records to a message while their encoded sizes sum
to at most 1,000 bytes, which "leaves 200 bytes for other fields". Three maximal records (900 bytes) fit and a fourth
does not, so for maximal records geth splits exactly where the arithmetic says. For typical records it is more careful
than necessary: six records of 167 bytes make 1,002 bytes, so geth sends five per packet, and 16 records take four
packets instead of three. On the receiving side geth reads at most `totalNodesResponseLimit = 5` messages per request,
whatever `total` says. So if an answer takes six packets, because all 16 records are maximal, geth never sees the last
one.

**One bad record.** What should a node do if one record in a NODES message is invalid? The merged text does not say.
Open PR #337 proposes that each record is validated on its own and a bad one skipped. go-ethereum, as we read it,
does both, depending on the error. A record that fails RLP decoding or exceeds 300 bytes makes the whole message fail
to decode, because `Nodes` is decoded as a list of `*enr.Record` and the size check is in `decodeRecord`. A record
that decodes but fails a later check (an invalid signature, a distance that was not requested, a UDP port of 1,024 or
lower, a duplicate, a relay address that the sender's network may not announce) is skipped by `verifyResponseNode`,
and the other records are kept.

A record can also arrive inside a handshake packet. Until December 2026 go-ethereum added such a record to the table
without the three address checks of NODES responses: the relay address, the `--netrestrict` list and the UDP port
above 1,024. Commit `42da9ad` (PR #36332, 10 December 2026, after the commit that this chapter reads) applies the
same checks to both paths. The handshake itself still succeeds; only the table entry is refused. The commit does
not require the record's address to equal the packet's source, "since nodes behind NAT legitimately announce a
different address".

A comment in issue #294 by `MysticRyuujin` (9 December 2026) reports the same
whole-message behaviour for oversized records in geth, sigp/discv5, ChainSafe's discv5 and bootnodoor, and per-record
skipping only in Nethermind. We did not check the other clients.

> **Design decision: FINDNODE by distance**
>
> - **The question.** Should a lookup request name a target ID or a set of distances? Chapter 8 (Section 8.9.2)
>   gives the debate of March 2020 (devp2p issue #141) in full; here we add what the choice means for an
>   implementer.
> - **The options.** (a) A target ID, as in discv4. (b) One log distance (v5.0). (c) A list of log distances (v5.1).
> - **The choice and the reason.** (c). The requester can check every returned record: its log distance from the
>   responder must be one of the requested values. go-ethereum's `verifyResponseNode` drops records that fail this
>   test. The target stays hidden from the responder, which serves goal 1.1.2. A list instead of a single value
>   lets one request cover the sparse buckets near the target.
> - **If we had chosen differently.** With (a), a malicious responder can return invented IDs close to the target
>   and end a lookup early with a chosen result; nothing in the answer can be checked against the request. With (b),
>   a lookup near the target asks mostly empty buckets and needs more round trips. The price of (c): the requester
>   must translate a target into distances itself, and the responder returns whole buckets, not the closest nodes,
>   so a reply carries some records that are further from the target than necessary. It does not stop a liar who
>   returns real, live, far-away nodes at the requested distance.
> - **Status.** Mainnet since v5.1 (2020).

### 46.7.3 Request IDs and timeouts

The request ID ties a response to a request. It is the main defence against replayed or unsolicited responses within
a session: "The `request-id`, mirrored in response packets, prevents replay of responses within a session"
(rationale). An implementation must therefore keep a table of pending requests, keyed by peer and request ID, and
drop any response that matches none. Its value is up to the implementation; it may be a counter or random.

UDP loses packets. The wire specification says: "Implementations should not re-send packets if the recipient doesn't
respond", and gives "500ms for a single request/response and 1s for the handshake" as good timeout values. go-ethereum
uses 700 ms (`V5RespTimeout`) and 1 s (`handshakeTimeout`). A lookup that sees a timeout moves on to another node
instead of retrying.

## 46.8 The lookup, and what it costs

A **lookup** finds the 16 nodes closest to a target ID. The theory document gives the algorithm (Section "Lookup"):

1. Take the closest known nodes to the target from the local table.
2. Send FINDNODE to `α` of them that have not been asked yet. `α` is "an implementation-defined concurrency
   parameter, typically 3". For each node B, the distances are computed from `d = logdistance(B, target)`.
3. Sort all records received by distance to the target and keep the 16 closest.
4. Repeat step 2 with the closest records not yet asked.
5. Stop "when the initiator has queried and gotten responses from the `k` closest nodes it has seen".

The theory document also describes the **disjoint-path lookup** of S/Kademlia (Chapter 4): the first candidates are
split among several paths that never share intermediate results.

go-ethereum's version (`p2p/discover/lookup.go` and `v5_udp.go`) keeps three requests in flight (`alpha = 3`). For
each node it asks three distances, `d`, `d + 1` and `d - 1` in that order (`lookupRequestLimit = 3`; for `d = 255` the
list is `[255, 256, 254]`). It accepts at most 16 records per answer and stops when every one of the 16 closest
records seen has been asked. It does not implement disjoint paths.

**Cost in rounds and messages.** The `kademlia-sim` experiment of Chapter 4 runs this lookup on ideal tables. With
16 records per bucket and `α = 3`, a lookup needs 6.4 to 7.5 rounds and 18 to 21 FINDNODE messages for 1,000 to
100,000 nodes; most of them confirm the result rather than find it (Chapter 4, Section 4.5.4). From those numbers we
estimate the packets of one lookup on discv5. This is the book's own arithmetic, not a measurement:

- each FINDNODE is answered by 3 NODES packets with typical records (4 from geth) and up to 6 with maximal ones (Section
  46.7.2);
- if the node has no session with the 20 nodes it asks, each contact adds a WHOAREYOU and turns the request into a
  handshake packet.

So about 20 × (1 + 3) = 80 packets with sessions, and 20 × (2 + 1 + 3) = 120 packets without. With typical records the
bytes are dominated by NODES: 20 × about 2,980 = about 60 KB. The handshakes add 20 × (63 + about 370) = about 9 KB.
The CPU cost is small: about 500 µs per handshake (rationale), so 10 ms for twenty.

**Cost in time.** With 7 rounds of about 100 ms each, a lookup takes about 0.7 s when every node answers. Every
round that includes a timeout waits 700 ms in go-ethereum. With 25 % stale entries, the `kademlia-sim` runs need 2 to
2.5 rounds more and waste about 6 messages on timeouts.

## 46.9 Security

The rationale lists ten security goals (1.2.1 to 1.2.10). This section groups them by attack and says which
mechanism answers each.

### 46.9.1 Amplification

An attacker sends small requests with a spoofed source address, so that the node sends large responses to a victim.
discv5 has two answers:

- **Against spoofed requests.** A request from an endpoint without a session gets a WHOAREYOU of 63 bytes. The
  smallest packet that can trigger it is an ordinary packet: 16 + 23 + 32 = 71 bytes of headers plus a message. So
  "the adversary's packet is always larger than the WHOAREYOU response". The large responses (NODES, up to six
  packets) are sent only inside a session, and a session needs a completed handshake from the real address, because
  sessions are keyed by IP and port.
- **Against installed victims.** An attacker could put a record with the victim's address into the network, so that
  other nodes send traffic there. The rule that a node relays only records whose liveness it has verified at the
  record's own IP stops this: the victim does not run discv5, so it never answers.

### 46.9.2 Handshake flooding

A recipient does public-key work only when it receives a handshake packet: one ECDH and up to two signature
verifications (record and id-signature). To make it, the attacker must have done one ECDH and one signature itself,
and the handshake must answer a fresh challenge that the recipient sent to the attacker's real address. So the work is
symmetric, and a handshake "costs as much to create as it costs to verify and cannot be replayed". What an attacker
can still do is send many cheap first packets from many addresses. Each one makes the recipient send a WHOAREYOU and
store a challenge. The specification limits neither; the session cache is an LRU cache, and go-ethereum keeps 1,024
entries. An attacker who completes many handshakes can evict honest sessions, and the evicted peers must handshake
again: a cost in CPU and round trips, not a break.

### 46.9.3 Table poisoning and eclipse

An **eclipse attack** fills a node's table with attacker nodes so that every lookup stays inside the attacker's part
of the network (Chapter 4, Section 4.9). discv5 makes it harder in four ways:

1. **IP limits.** The rationale recommends limiting each bucket to two nodes per /24 and the whole table to ten.
   go-ethereum does exactly this (Section 46.4.2). An attacker with one /24 can hold at most 10 of the 16 × 17 = 272
   table places.
2. **Checked answers.** FINDNODE by distance lets the requester discard invented positions (Section 46.7.2).
3. **No new members on incoming contact.** The rationale: "implementations of the Kademlia table should avoid taking
   on new members on incoming contact unless the table is well-stocked from outbound queries".
4. **Long-lived nodes first.** Liveness checks run on their own schedule, and old entries are preferred, so an attacker
   cannot replace good entries by flooding.

The rationale rejects proof-of-work on node IDs: devices with little power "may not be able to solve the
computational puzzle in time", and hashing hardware improves faster than thresholds can follow. It notes that a new
identity scheme could add such a constraint later. Chapter 24 measures how many attacker nodes it takes to eclipse
real clients.

### 46.9.4 Replay

- A replayed **handshake** fails because its signature covers B's fresh `id-nonce`; B has a new challenge for every
  handshake (goal 1.2.1).
- A replayed **packet from an old session** fails because the keys are gone; the recipient answers WHOAREYOU.
- A replayed **response within a session** (NODES or PONG, goals 1.2.2 and 1.2.3) is dropped because its request ID
  matches no pending request. An implementation that forgets this check is open to it; the GCM tag alone does not
  help, because the replayed packet is authentic.

No timestamps are used anywhere, so a wrong clock cannot break discv5 (goal 1.1.7).

### 46.9.5 Post-quantum

Every security property of discv5 rests on secp256k1. The record's signature, the node ID, the ECDH of the handshake
and the id-signature all fall to a quantum computer that can compute discrete logarithms. Such an attacker could forge
records, impersonate nodes and, because the handshake uses the recipient's static key, decrypt recorded sessions.
Chapter 38 (Section 38.1.3) treats the replacement. In issue #294 ("Post-quantum ENR/discv5", 20 November 2026) Felix
Lange proposes to remove the record signature, put the hash of a post-quantum public key in its place, and move
discv5 onto QUIC datagrams with a TLS handshake using ML-KEM-768. He gives his reason in a comment of 3 December 2026:
"I don't want to design a PQ-Noise handshake just for this protocol". The issue is a discussion, not a specification.

## 46.10 Versions: v5.0, v5.1 and the v5.2 draft

**v5.0** (2019) put a 32-byte `tag` in front of every packet: the XOR of the sender's ID and the hash of the
recipient's ID. A `magic` value marked WHOAREYOU. An implementer found a confusion between WHOAREYOU and a handshake
attempt (devp2p issue #131, December 2019). **v5.1** replaced the format with the masked header of Section 46.5. It
was merged on 7 October 2020 (PR #157) and is the version in use (Chapter 8, Section 8.6).

**v5.2** exists only as a draft. PR #227 by `fjl` ("discv5: protocol version v5.2") was opened on 31 March 2023. It is
a draft with review state "review required". One account approved it on 8 August 2023, `emhane` left a review
comment on 22 February 2024, and it was last updated on 29 July 2025. Its changes, as we read the branch:

- `version = 0x0002`, with the same masked header;
- a fourth packet kind, the **session message packet** (`flag = 3`): a packet that is only valid inside an
  existing session. A recipient that cannot decrypt it drops it instead of answering WHOAREYOU;
- NAT hole punching, with two new messages: RELAYINIT (0x07) and RELAYMSG (0x08);
- a new ENR entry, `d5`, for the version;
- the topic text removed ("discv5: remove topic stuff (for now)", commit `3269915`, 31 March 2023).

The hole-punching design (v5.2 theory, "Hole-punching Asymmetric NATs") lets Alice reach Bob, who is behind a NAT,
through a Relay that has a session with Bob and that Bob contacted in the last 20 seconds or so. Alice's FINDNODE to
Bob times out, but it opened a mapping for Bob in Alice's own NAT. Alice then sends RELAYINIT to the Relay with the
nonce of the lost request, her record and Bob's node ID. The Relay sends RELAYMSG to Bob. Bob answers Alice directly
with a WHOAREYOU that carries that nonce, which opens a mapping for Alice in Bob's NAT, and the normal handshake
follows. PR #231 by `emhane` (14 April 2023, based on the v5.2 branch) adds text around it: the roles initiator,
target and relay; that a node behind NAT should keep its holes open with periodic packets; how a node can detect that
it is behind a NAT; and a limit on sessions with unreachable peers. On 25 April 2023 Felix Lange asked in a comment
for a section that states "the rules for NAT traversal initiator, relay, and recipient" separately; the author
answered two days later that it was done. The PR has no formal review and was last updated on 29 July 2025. The
v5.2 text assumes "a common lower bound on lifetime of NAT mappings is 20 seconds" and says that the mechanism "does
not work for 'symmetric' NAT where every destination host has a unique mapping".

Note the collision. v5.2 assigns 0x07 and 0x08 to RELAYINIT and RELAYMSG. The merged TopDisc text, written three years
later on top of v5.1, assigns 0x07 and 0x08 to REGTOPIC and REGCONFIRMATION. Neither text resolves it. Whichever
merges second will have to renumber.

# Part B. Topic discovery

## 46.11 The problem: finding the few nodes that offer a service

The discv5 table finds *random* nodes, and finds every node eventually. Many nodes need *specific* ones: servers for
light clients, nodes that serve a particular snapshot protocol, members of a small test network, nodes of one
consensus-layer subnet. Chapter 8 (Section 8.10.1) states the problem with numbers. If 1 % of 10,000 nodes offer a
service, a node that samples random records must look at about 100 records per useful peer. At 0.1 % it is 1,000.

Three obvious repairs fail, and the rationale explains each (Section "Why Not ..."):

- **Separate discovery networks** per service: "New or small services would have few participants and would
  therefore be easier to isolate or eclipse."
- **Random sampling only**: secure in one respect, because "the search is spread across the global discovery
  network", but "inefficient when the target topic is supported by only a small fraction of nodes".
- **Advertisements at the nodes closest to the topic ID**, as a classic DHT stores values: efficient, but it
  "concentrates load and trust near the topic identifier". An attacker "could generate node IDs close to a chosen
  topic identifier".

A fourth, used today on the consensus layer, is to write service membership into the record: the `attnets` and
`syncnets` bitfields (Chapter 18, Section 18.5.5). It works for a few well-known facts, but the record has 300 bytes.

Topic discovery is the attempt to get the efficiency of the third repair with the security of the second. In this
chapter a **topic** and a **service** are the same thing: a 32-byte identifier in the node ID space that names a
service. The merged text uses both words; PR #338 says so explicitly: "In this document *service* and *topic* name
the same thing".

## 46.12 Three designs in ten years

```mermaid
flowchart TD
    A["<b>2016</b><br/>LES topics in geth"] --> B["<b>2019</b><br/>topic queues, radius"]
    B --> C["<b>2020</b><br/>v5.1: not final"]
    C --> D["<b>2023</b><br/>removed in v5.2 draft"]
    D --> E["<b>2024</b><br/>DISC-NG paper"]
    E --> F["<b>June 2026</b><br/>TopDisc merged"]
    F --> G["<b>December 2026</b><br/>PR 338 rewrite"]
```

The chain lists, from top to bottom, the steps that this section explains. LES is the Light Ethereum Subprotocol,
the light-client protocol of the execution layer; v5.1 and v5.2 are the protocol versions of Section 46.10.

### 46.12.1 2016: topic discovery for light clients

The idea is older than the specification. In 2016 two go-ethereum pull requests by `zsfelfoldi` (#3232 and #3248)
added topic discovery to an experimental package, `p2p/discv5`, for the light client, so that light clients could
find servers of the Light Ethereum Subprotocol (LES). That package was never a devp2p specification. We did not read
its code for this chapter and cite the pull requests only to date the start of the idea.

### 46.12.2 2019: topic queues and the topic radius

The 2019 specification (devp2p commit `0dfc043` and the v5.1 text of 2020) described a complete design. We describe
it from the theory document of that time because its failure explains the shape of TopDisc.

- **Topic table.** Every node stores ads for any number of topics in a "topic table", one FIFO "topic queue" per
  topic. "Reasonable limits are 100 ads per queue and 50000 ads across all queues", about 15 MB at 300 bytes per
  record.
- **Waiting.** Ads "should remain in the queue for a constant amount of time, the `target-ad-lifetime`" of 15
  minutes. A new registrant waits until a slot frees: if the queue is full, "`target-ad-lifetime -
  oldest-ad-lifetime`".
- **Tickets.** The registrar hands out an opaque ticket, for example
  `aesgcm_encrypt(ticket-key, ticket-nonce, [src-node-id, src-ip, topic, req-time, wait-time, cum-wait-time], '')`,
  and the registrant presents it when its wait is over.
- **Registration window.** A ticket is valid for 10 seconds after its wait. Because all waits end when a slot opens,
  several tickets arrive in the same window; the registrar keeps a "next ticket" per queue and picks the winner by
  "an implementation-defined metric such as the cumulative wait time".
- **Topic radius.** Ads for topic `T` go to nodes whose IDs are within a "topic radius" of `sha256(T)`. Advertisers
  start with the whole ID space and shrink the radius until registration takes about `target-ad-lifetime / 2`.
  Searchers estimate the radius from the number of results they get, and run lookups for random IDs inside it.
- **Messages.** REGTOPIC, TICKET, REGCONFIRMATION and TOPICQUERY, with the warning that they were "not final".

The design has a feedback loop at its centre: each advertiser estimates the radius from its own waiting times,
and each searcher estimates it from its own results. Felix Lange wrote in August 2020: "The algo in the spec doesn't
really work, which is why we're not using it (in eth2)" (Chapter 8, Section 8.10.2). The specification does not say
which part failed, and we found no written analysis of the failure. The DISC-NG paper's design removes exactly the
two parts that depend on estimates: the topic radius and the winner selection inside a window.

### 46.12.3 2020 to 2024: research, removal and DISC-NG

From 2021 a research group simulated alternatives (the repositories `harnen/p2p-service-discovery` and later
`datahop/p2p-service-discovery`, created on 15 February 2021, with a geth-based testbed). The sigp/discv5 Rust library
had topic code in several pull requests (#106 by `emhane`, 2022, closed; #126, closed) and removed it in May 2023
(#183 and #186, "Remove topics"); a later "Tickets v2" attempt (#228, 2024) was closed. In the devp2p repository the
v5.2 branch removed the topic text on 31 March 2023 ("discv5: remove topic stuff (for now)").

The research ended in a paper: Michał Król, Onur Ascigil, Sergi Rene, Alberto Sonnino, Matthieu Pigaglio, Ramin
Sadre, Felix Lange and Etienne Rivière, "DISC-NG: Robust Service Discovery in the Ethereum Global Network", IEEE
EuroS&P 2024, pages 193 to 215. Its conclusion says that "DISC-NG is scheduled for deployment in future versions of
devp2p". We read the accepted version in full.

### 46.12.4 2026: TopDisc merged, and a rewrite proposed

PR #270 by Sergi Rene (`srene`), "discv5: topic discovery spec", was opened on 15 May 2026 and merged on 15 June 2026.
It added the TopDisc sections to the theory, wire and rationale documents and a new ENR entry. Its review state on
GitHub stayed "review required"; the merge came after a series of commits by Felix Lange on the same day ("discv5:
update topdisc theory" and several link fixes). PR #272 by Onur Ascigil (`oascigil`), "discv5: add admission-control
parameter rationale", added a separate document with the parameter study (opened 6 July, merged 19 August 2026;
`harnen` left a review comment on 21 July).

On 13 December 2026 Sergi Rene opened PR #338, "discovery/discv5: topic discovery spec update", as a draft. On
15 December he marked it ready for review. On 23 December it adds 1,438 lines, removes 692 and has no review yet.
The same day, 15 December, he opened a pull request that implements it in upstream go-ethereum (Section 46.24.1).
The next sections describe the merged text first and PR #338 second, in every section.

> **Design decision: why topics are not stored at the closest nodes**
>
> - **The question.** Where should the advertisements for a topic live? Open since the first designs; the answer
>   of the merged text dates from June 2026.
> - **The options.** (a) At the `k` nodes closest to the topic ID, as a DHT stores values. (b) Anywhere, found by
>   random sampling. (c) In a region around the topic ID whose size each node estimates (2019, topic radius).
>   (d) At registrars in every distance band from the topic ID, a fixed number per band (DISC-NG, TopDisc).
> - **The choice and the reason.** (d). The rationale: (a) "concentrates load and trust near the topic identifier";
>   advertisers in (d) "maintain placements across buckets of a topic-centred table", and discoverers start far from
>   the topic and move closer, which "keeps discovery distributed while still ensuring that advertiser and
>   discoverer walks converge toward the topic identifier when more search effort is needed". DISC-NG measured the
>   load: with a Distributed Hash Table (DHT) baseline, nodes near popular topic IDs are overloaded, while DISC-NG
>   spreads the load more evenly.
> - **If we had chosen differently.** With (a), an attacker who generates 16 IDs closer to a topic ID than any honest
>   node owns that topic. By the arithmetic of Chapter 4 (Section 4.9.1), 16 IDs at depth 16 cost about 2.1 million
>   hashes, about one minute on a laptop. DISC-NG's eclipse experiment gives the effect: up to 59.7 % of lookups
>   eclipsed with the DHT baseline, against about 0 % with DISC-NG (Section 46.22). With (b), a rare service costs
>   hundreds of probes per peer. With (c), the radius estimate never worked in practice. The price of (d):
>   an advertiser keeps registrations at dozens of registrars instead of 16, and a registrar stores ads for topics
>   far from its own ID.
> - **Status.** Specified (June 2026); not deployed.

## 46.13 Who holds what in TopDisc

TopDisc has three roles. A node can hold all of them at once, for any number of services:

- A **registrar** is a TopDisc-capable node that accepts registrations, keeps admitted advertisements in its ad
  cache and returns them to discoverers. In the merged text, every node that publishes the capability entry "acts
  as a registrar, subject to local policy and resource limits".
- An **advertiser** registers advertisements for a service it takes part in.
- A **discoverer** queries registrars for the advertisements of a service.

An **advertisement** (ad) is the pair `ad = [topic, ENR]`: "the node identified by an ENR participates in a
service". Table 46.4 lists what each role stores. The merged text and PR #338 agree on the structure and differ in
details, which the table marks.

Table 46.4 - TopDisc state per role

| Role | Stores | Lifetime |
|---|---|---|
| every TopDisc node | the ordinary discv5 node table; its own record with the capability entry | as in Part A |
| registrar | the **ad cache**: up to `C` = 1,000 ads, each with its expiry; an **IP similarity tree** over the ads' addresses; lower-bound state per service and per tree vertex; a secret key for tickets | ads: `E` = 15 min each |
| registrar (PR #338 only) | the set of tickets already credited, up to 16,384 entries for 15 s each | 15 s per entry |
| advertiser | per advertised service, a **service table** `B(s)` (the registration table); per registrar in it, the state of the attempt and the latest ticket | as long as it advertises |
| discoverer | per searched service, a **service table** `B(s)` (the search table); sets of registrars that answered or failed; in PR #338 also yield samples and a result filter | per lookup or pass |

Three properties of this state matter for the security analysis later:

1. A registrar's storage is bounded by `C`, whatever the attacker does.
2. A registrar keeps no state per *pending* registration. The pending state travels in the ticket, which the
   advertiser carries.
3. Every timing value is local. "TopDisc does not require clock synchronisation between advertisers and registrars."

## 46.14 Service identifiers and the capability entry

### 46.14.1 The service identifier

A **service identifier** `s` is a 32-byte value in the node ID space, so the XOR distance of Part A applies between a
service and a node.

- **Merged text.** "This document does not define a canonical derivation rule for service identifiers. The
  application can choose its identifiers freely." Examples of inputs are a protocol name, a network name or a fork
  identifier.
- **PR #338** fixes one rule: `s = SHA-256(service-string)`, where the input is "the UTF-8 encoding of the string,
  with no length prefix, terminator or normalisation, so strings that differ in case are different services". Its
  test vectors use `SHA-256("example-service")`, which begins `acac0a3c` (our experiment reproduces it,
  `results/pr338_vectors.txt`).

A fixed rule matters for interoperability. Two clients that derive the identifier of the same service in different
ways build service tables around different points and never meet. Chapter 8 mentions that Nethermind offered to test
TopDisc with `topic = keccak(rlp([fork_hash, fork_next]))`; under PR #338 that would become a service string chosen by
the application, hashed with SHA-256.

### 46.14.2 The capability entry, and its rename

A node signals TopDisc support with an entry in its record. Only nodes with a supported version are put into service
tables or sent TopDisc requests. The merged text is inconsistent about the key:

- the theory document says "A node indicates support for service discovery messages by including the [ng ENR entry]",
  `ng = <version>`;
- the entry file it links to, `enr-entries/ng.md`, defines the key `topic-discovery`, with `topic-discovery = 1`.

So two implementers who follow the merged text can publish different keys and never find each other. PR #338 settles
this with `ng`: the entry file `enr-entries/ng.md` defines `ng = 1`, "an RLP-encoded unsigned integer in canonical
form, not a list", and every document uses `ng`. The pull request first proposed the key `td`; the author changed it
on 15 December 2026. The open go-ethereum pull request and both datahop forks use `ng` (Section 46.24).

The key length matters for the 300-byte limit of Section 46.3. Our arithmetic: the entry `ng = 1` costs 3 bytes of RLP
(`0x82 'n' 'g'`) plus 1 byte for the value, 4 bytes in all. `topic-discovery = 1` costs 16 + 1 = 17 bytes. Issue #294
reports 605 of 13,342 consensus-layer records that would exceed 300 bytes if a 36-byte entry were added, so 13 bytes
are not nothing for those records.

## 46.15 Service tables

### 46.15.1 A table centred on the service

A **service table** `B(s)` is a table of registrars, built like the node table but centred on the service
identifier `s` instead of the local node ID. A node `n` goes into the bucket `logdistance(s, n)`.

- **Merged text.** 256 buckets, `bᵢ(s) = { n | logdistance(s, n) = i }`. One table per service serves the advertiser
  as an "advertise table" and the discoverer as a "search table". No bucket size is given.
- **PR #338.** Two kinds of table with 18 buckets each, indexed from 0 (farthest from `s`) to 17 (closest). Bucket
  `i < 17` holds topic-distance `256 - i`; bucket 17 holds every distance of 239 and below. Table 46.5 gives the
  differences.

Table 46.5 - The two service tables of PR #338 (proposal)

| | Registration table | Search table |
|---|---|---|
| Used by | advertiser, while it advertises `s` | discoverer, filled afresh for each search pass |
| Bucket contents | up to `K_register` = 10 waiting or registered registrars, plus standby candidates up to 20 | up to 8 candidates |
| Limit per /24 prefix | 1 registrar | 2 candidates |
| Topic-distances requested | every bucket with space | the active bucket and its neighbours |

Why 18 buckets? The closest bucket covers `2^-17` of the ID space. PR #338's rationale computes that it "reaches
`K_register` registrars only at about 1.3 million nodes", so at today's network size a deeper table would add only
empty buckets. Check the number: 10 registrars in `2^-17` of the space need `10 × 2^17` = 1,310,720 nodes.

The /24 limit applies to the node's **endpoint address**: "the more global of the `ip` and `ip6` addresses in its
ENR", where the order from least to most global is unspecified, loopback, link-local, private, other. An
IPv4-mapped IPv6 address (`::ffff:a.b.c.d`) counts as the IPv4 address it contains. Without that rule, the
rationale notes, all mapped addresses would share one /24 and an attacker could move its addresses out of the limits.
LAN addresses (loopback, private, link-local) are exempt.

### 46.15.2 Bootstrapping and maintenance

A service table is never built from nothing. The node first joins discv5 and fills its node table. Then:

- **Merged text.** Take the nodes of the node table; discard those without a supported TopDisc version, those
  "whose liveness has not been verified", and those excluded by local policy; insert the rest. Later, newly verified
  TopDisc nodes and auxiliary ENRs (below) are added.
- **PR #338.** The same, but "No liveness check is made: a node that does not answer a TopDisc request is excluded
  for `E` through the failed sets of the operation."

A node that times out or misbehaves is excluded for a while. The merged text calls this "temporary exclusion", "not a
permanent blacklist". PR #338 makes it concrete: a registrar that times out or rejects a registration goes into the
advertiser's **failed set** for `E`, and a timeout of REGTOPIC before REGCONFIRMATION also "counts as one liveness
failure towards the ordinary node table".

### 46.15.3 Auxiliary ENRs

The node table is centred on the local ID, so it holds few nodes in the buckets of `B(s)` that are close to `s`. Close
to `s` is exactly where those buckets need nodes. TopDisc fills them through its own responses. A REGTOPIC or
TOPICQUERY lists the **topic-distances** at which the requester's table has space, and the registrar answers with
**auxiliary ENRs**: records of TopDisc nodes at those distances from `s`, sent in NODES messages. They are "routing
information", "not lookup results".

The selection rule is the same in both texts: at most one ENR per requested distance, chosen pseudo-randomly. The
rationale: one per distance "keeps responses compact" and "limits the ability of a malicious responder to flood the
requester's service table with many ENRs from one distance". The differences:

- **Merged text.** The cap on the number of auxiliary ENRs per response is "implementation-defined". The registrar
  may take them from any local source.
- **PR #338.** `AuxENRLimit = 8`: a registrar serves at most the first 8 listed distances. It takes ENRs from its
  ordinary node table, and "Unlike [FINDNODE] responses, these ENRs are not restricted to nodes whose liveness the
  registrar has verified." It also applies the **relay rule**: it does not pass a loopback or LAN address to a peer
  outside that network. A discoverer asks for the active bucket and its neighbours only (`SearchAuxRadius = 1`).
  The rationale reports the effect in one 30,000-node simulation: total TOPICQUERY requests fell from 35.4 million,
  with auxiliary ENRs for every bucket with space, to 2.7 million.

## 46.16 Registration and tickets

### 46.16.1 One registration, step by step

An advertiser A wants registrar R to store its advertisement for service `s`. Both texts give the same skeleton:

1. A sends REGTOPIC with `s`, its current record, an empty ticket, and the topic-distances at which its table has
   space.
2. R computes a **waiting time** `w` from the state of its ad cache (Section 46.17). If the remaining wait is small
   enough, R admits the ad and answers REGCONFIRMATION with an empty ticket and the ad's lifetime. Otherwise R
   answers REGCONFIRMATION with a **ticket** and the time to wait. R may add NODES messages with auxiliary ENRs.
3. A waits for the quoted time on its own timer and sends REGTOPIC again with the ticket.
4. R checks the ticket, recomputes `w` from the *current* cache, and subtracts the time A has already waited. It
   admits the ad or issues a new ticket. Steps 3 and 4 repeat until admission or until A gives up.

The waiting time in a ticket "is not binding". The registrar recomputes it on each retry, because the cache may have
changed. What carries over from one attempt to the next is the time already waited.

```mermaid
sequenceDiagram
    participant A as Advertiser A
    participant R as Registrar R
    A->>R: REGTOPIC (s, ENR, no ticket)
    Note over R: w = 258 s: not admitted
    R-->>A: REGCONFIRMATION (ticket, 258 s)
    Note over A: waits 258 s
    A->>R: REGTOPIC (s, ENR, ticket)
    Note over R: waited 258 s >= new w
    R-->>A: REGCONFIRMATION (no ticket, 900 s)
```

The example uses case B of Section 46.17.3 under the merged text: the first quote is 258 s; if the cache has not
changed, the retry finds that A has waited long enough, and the ad is stored for `E` = 900 s. The dashed arrows are
the registrar's answers.

### 46.16.2 What a ticket proves, and how it is checked

A **ticket** is a registrar-authenticated record of a pending registration. It lets the registrar keep no state for
the advertisers that are waiting: "If an advertiser never returns, the registrar does not need to clean up
per-request state for that advertiser" (rationale). Both texts list the same fields:

```text
ticket fields (both texts)
  binding  merged: adDigest = H([topic, ENR])
           PR #338: service identifier and advertiser node ID
  tinit    registrar-local time at which the ticket was first issued
  tmod     registrar-local time at which the ticket was last modified
  twait    the remaining waiting time reported to the advertiser
  auth     registrar authentication over the ticket (signature or MAC)
```

The registrar alone writes and reads a ticket, so its format can be private. The two texts differ on that point:

- **Merged text.** "The exact ticket encoding, digest function, authentication mechanism, signature format, and
  signature domain are specified in the wire-format document." The wire document says only "opaque byte array". So
  the merged text leaves `H` and the encoding undefined in both documents. Because the format is private, this gap
  does not break interoperability, but the reference is circular.
- **PR #338.** "Only the issuing registrar reads a ticket, so its encoding and authentication are implementation
  choices and not part of the wire format; for example, an HMAC-SHA256 tag of the ticket body followed by the body."
  The ticket is bound to the registrar, the service and the advertiser's node ID, and not to the ENR: "an advertiser
  that changes its ENR under the same node ID keeps its ticket".

Our experiment uses PR #338's example: a 32-byte HMAC-SHA256 tag followed by a packed body, 120 bytes in all
(`TicketBox` in `topdisc_core.py`).

**The registration window.** A ticket may be redeemed only around the time it names. Let `start = tmod + twait` be
the moment the wait ends, by the registrar's clock.

- **Merged text.** A retry is valid if `tmod + twait ≤ now ≤ tmod + twait + δ`, where `δ` is the **registration
  window**. The parameter table leaves its value to be determined. The credited wait is `waited = now - tinit`. An
  early, late or invalid ticket makes the registrar "reject the request or treat it as a new registration attempt".
- **PR #338.** `δ = 5 s`, plus a late grace `ε = 10 s`. The registrar classifies every authenticated ticket into four
  cases, and answers each:

Table 46.6 - Ticket timing in PR #338 (proposal), with `start = tmod + twait`

| Case | Condition | Registrar's action |
|---|---|---|
| early | `now < start` | returns the same ticket bytes with wait `start - now`; nothing recomputed |
| on time | `start ≤ now < start + δ` | credits `waited = now - tinit` |
| late | `start + δ ≤ now < start + δ + ε` | credits `waited = start - tinit`, the wait it was scheduled to have |
| expired | `now ≥ start + δ + ε` | a new attempt: `waited = 0`, `tinit = now` |

> **Example.** A ticket issued at `tmod = tinit = 1,000 s` with `twait = 120 s` has `start = 1,120 s`. The experiment
> classifies four retries (`results/waiting_time.txt`):

```text
  retry at 1100 s -> early: same ticket back, wait 20 s
  retry at 1122 s -> on time: waited = now - tinit = 122 s
  retry at 1128 s -> late: waited = start - tinit = 120 s
  retry at 1140 s -> expired: new attempt, waited = 0
```

Why the late grace? PR #338's rationale reports a 25,000-node testbed run in which registrars answered nothing to a
ticket outside its window. There, "96 % of the ticket retries arrived after the 5 s window and were dropped without
an answer; these made up 76 % of all REGTOPIC timeouts", and TopDisc searchers found a median of 35.7 % of their
service's providers against 72.3 % with plain discv5. The retries that did arrive in time were late relative to the
window's start by 50 ms at the median and 3.8 s at the 99th percentile. So PR #338 answers every request, and
credits a slightly late retry with its scheduled wait. 

Why were so many retries late? The advertiser caused it itself. PR #338's rationale explains: "With a single sender per
advertised topic, a due retry waits behind every first contact ahead of it, each of which can take a 700 ms timeout when
the registrar is dead, and misses its window." So the pull request also gives the advertiser rules for the order of its
requests:

- a due retry does not wait until a request to another registrar is finished, so there are several senders;
- when several buckets have something to send, they take turns, one request per bucket, starting with the farthest;
- inside a bucket, a due retry goes before a first contact, because its window is about to pass.

> **Design decision: answer every registration request, with a late grace (PR #338)**
>
> - **The question.** What should a registrar do with a retry that arrives outside the ticket's window, or with a
>   ticket it cannot use? Proposed on 13 December 2026 in PR #338.
> - **The options.** (a) Drop it without an answer. The merged text is not clear here. Its theory document lets the
>   registrar "reject the request or treat it as a new registration attempt"; its wire document says that REGTOPIC is
>   "always answered" and defines no message for a rejection. (b) Answer every decoded request, and credit a slightly
>   late retry with its scheduled wait.
> - **The choice and the reason.** (b). "An advertiser cannot tell a silent registrar from a dead one": a dropped
>   request ends as a timeout, the registrar goes into the failed set for `E` and takes a liveness failure, "and the
>   advertiser loses a working registrar" (PR #338 rationale). In the testbed run above, where registrars dropped
>   such retries, the dropped retries made up 76 % of all REGTOPIC timeouts.
> - **If we had chosen differently.** With (a), a registrar that is merely strict about timing looks dead to the
>   advertisers it serves, and ordinary delays of a few seconds destroy earned waiting time. The costs of (b): the
>   registrar must remember credited tickets (up to 16,384 for 15 s) so that a late grace cannot be used twice, and an
>   early ticket must be returned unchanged so that it does not become a second valid ticket.
> - **Status.** Proposed (open PR #338).

**Single use.** Under PR #338 a registrar remembers each ticket it credits for `UsedTicketTTL = δ + ε` = 15 s, up to
`UsedTicketLimit = 16,384` tickets, and treats a second presentation as a new attempt. Otherwise "an advertiser
whose advertisement was removed could present the ticket that admitted it again and obtain a full lifetime without
waiting". The rationale computes the memory: 16,384 entries cover "about 1,090 credited tickets per second", against
about 1.1 admissions per second for a full cache (1,000 ads every 900 s), in about 0.7 MB. The merged text has no
single-use rule; the 2019 design required that a ticket "can't be used more than once".

### 46.16.3 The registrar's checks before admission

Must the address in the advertised record be the address that the request comes from? Two attacks depend on this. In the
first, an advertiser registers a record that points at somebody else's address, so that discoverers send traffic to a
victim. The rationale lists this threat ("Advertisement Redirection") and relies on record signatures. A signature
proves that the record's owner wrote the address; it does not prove that the address is the owner's. Issue #279 by `fjl`
(18 August 2026) asks for a check, "topic index should check ENR endpoint is equal to source IP of reg traffic", because
of the second attack: nodes could "submit multiple ENRs with different IPs to work around the address restrictions in
the ad cache". The same check also limits the first attack.

- **Merged text.** No such check. The IP score uses "the advertiser's IP (ad.IP) in the advertised ENR", so an
  advertiser can also choose the address on which it is scored.
- **Open PR #335** by `rorupuntou` (12 December 2026, review required): the registrar MUST check that the record's
  `ip` and `udp` equal the source IP address and port of the REGTOPIC packet.
- **PR #338**: the registrar MUST reject a request if the record is invalid, if its node ID is not the sender's, if
  it has no entry for the packet's address family, if that entry's address differs from the packet's source IP, or
  if its entry for the other family holds an unspecified, special-purpose or LAN address. "Only IP addresses are
  compared: the UDP port is ignored." So the two proposals overlap, and only PR #335 also checks the port.

The difference between the two proposals is the port. A node behind a NAT that rewrites ports would fail PR #335's
check if its record carries its local port. Neither proposal states this trade-off; it is our reading.

PR #338 also fixes the processing order, so that two implementations answer the same request the same way:

1. Check the advertised ENR; reject if a check fails.
2. Authenticate and classify the ticket; return an early ticket unchanged.
3. Credit an on-time or late ticket that it does not remember, and remember it.
4. If the cache already holds an ad with the same node ID and service, answer "admitted" (with `wait-time = E`,
   leaving the stored ad and its expiry unchanged).
5. Compute the waiting time; admit or issue a ticket.

A rejection is a REGCONFIRMATION with no ticket, `wait-time = 0` and no auxiliary ENRs. "Every decoded registration
request is answered."

### 46.16.4 When an ad expires: renewal

An ad lives for `E` = 15 minutes, and an advertiser that wants to stay visible must register again. The two texts
disagree about when.

- **Merged text.** "Advertisers should renew advertisements before expiry, or continuously maintain enough active and
  pending registrations". What a registrar does with a second registration of an ad that it still holds is left open:
  it "may treat the request as a renewal or ignore it".
- **PR #338.** The advertiser registers again only **after** the expiry. A registrar "does not refresh the expiry of an
  advertisement it already holds": it answers such a request as admitted and changes nothing. When an ad expires, its
  registrar leaves the bucket and the next standby candidate takes the slot. The old registrar can come back later as an
  ordinary candidate.

The price of the second rule is a gap. Until the new registration is admitted, the bucket holds one ad fewer than
`K_register`, and the new registration waits like any other. The gain, in the words of the rationale, is that renewal
"spreads an advertiser's advertisements over more registrars across successive lifetimes".

## 46.17 The waiting-time function

### 46.17.1 The merged form

The registrar computes the waiting time of an incoming advertisement `ad` for service `s` from four quantities:
`c`, the number of ads in its cache; `c(s)`, the number of those for service `s`; `score(ip)`, the IP similarity of
the advertiser's address (Section 46.17.4), between 0 and 1; and the parameters `E`, `C`, `Pocc` and `G`. The merged
formula is

```text
w(ad) = E * 1 / (1 - c/C)^Pocc * ( c(s)/c + score(ip) + G )
```

with the service term defined as 0 when `c = 0`. The defaults are `E` = 900 s, `C` = 1,000, `Pocc` = 10 and
`G = 10^-7`. Each factor has a job (rationale):

- The **occupancy factor** `1/(1 - c/C)^Pocc` grows as the cache fills: 1 when empty, 1,024 when half full, 10^10 at
  90 %. It limits the rate at which a registrar admits ads. The **occupancy exponent** `Pocc` sets how sharply.
- The **service term** `c(s)/c` is the share of the cache that the service already holds. It "prevents popular
  topics from crowding out less represented topics".
- The **IP term** `score(ip)` grows when the advertiser's address prefix is overrepresented in the cache.
- The **safety constant** `G` keeps the wait above zero for an ad of a new service from a diverse address, so
  that ads "that appear diverse only because they use random topic identifiers or diverse IP prefixes" still pay.

A returning advertiser is admitted when `tremaining = w(current cache, ad) - (now - tinit) ≤ 0`.

### 46.17.2 The form proposed in PR #338

PR #338 keeps the shape and changes four details:

```text
base(c) = Wbase * E / (1 - c/C)^Pocc            Wbase = 0.1
w(ad)   = base(c) * c(s)/(c + 1) + base(c) * score(ip) + base(c) * G
```

1. **`Wbase = 0.1`**, so that "an empty cache charges at most `E / 10` for a fully similar advertisement".
2. **`c + 1` instead of `c`** in the service term, "which defines it for an empty cache without a special case".
3. **Lower bounds** on the service and IP components only (Section 46.17.5); `G` has none.
4. **Limits.** `w` is capped at `maxWaitTime = 24 h`, and an ad is admitted when `tremaining ≤ W_min`, with
   `W_min = 1 s`. A registrar "SHOULD NOT quote a waiting time below `W_min`", and the wire value is rounded up to the
   next millisecond. The cap exists because "the waiting time reaches about `3 * 10^10` seconds at 86 % occupancy,
   out of range for a 64-bit nanosecond duration. An overflowing conversion can turn a long wait into an immediate
   admission".

The advertiser side changes too. Under the merged text "a single waiting interval SHOULD NOT exceed `E`" and "the
protocol does not define a fixed maximum total duration". Under PR #338 the advertiser "SHOULD abandon an attempt
when a single quoted waiting time, or the sum of the waiting times quoted in the attempt, exceeds `RegAttemptBudget =
1.5 * E`" (1,350 s), and puts the registrar into an overloaded set for `E`.

### 46.17.3 Computing waiting times by hand

Here are three cases computed by hand, then checked against the experiment (`python topdisc.py waiting`, file
`results/waiting_time.txt`, which adds two more). No lower bounds apply: each cache is seen for the first time. This
is the book's own arithmetic.

**Case B: a cache of 100 ads, 10 of them for this service, a diverse address (score 0).**

- Occupancy factor: `1 - 100/1000 = 0.9`, and `0.9^10 = 0.34868`, so the factor is `1/0.34868 = 2.86797`.
- Merged: `900 × 2.86797 × (10/100 + 0 + 10^-7) = 2,581.17 × 0.1000001 = 258.118 s`. A ticket for 258 s; if the
  cache does not change, the retry is admitted.
- PR #338: `base = 0.1 × 900 × 2.86797 = 258.117 s`. Service component `258.117 × 10/101 = 25.556 s`; safety
  component `258.117 × 10^-7 = 0.0000258 s`; total `25.556 s`. Above `W_min`, so a ticket for 25.556 s.

**Case C: a half-full cache, 500 ads, 100 of this service, score 0.25 (a crowded prefix).**

- Occupancy factor: `1/0.5^10 = 1,024`.
- Merged: `900 × 1,024 × (100/500 + 0.25 + 10^-7) = 921,600 × 0.4500001 = 414,720 s`, about 115 hours. Each single
  quote is capped at `E` in our model (from the "SHOULD NOT exceed `E`" rule), so the advertiser collects
  about 461 tickets of up to 900 s and is admitted after 115.2 hours, if it is patient and the cache does not
  change.
- PR #338: `base = 92,160 s`. Service `92,160 × 100/501 = 18,395.2 s`; IP `92,160 × 0.25 = 23,040 s`; total
  `41,435.2 s`. That exceeds `RegAttemptBudget` = 1,350 s, so the advertiser abandons this registrar for `E`.

**Case E: a cache 90 % full, a new service from a diverse address.**

- Occupancy factor: `1/0.1^10 = 10^10`.
- Merged: `900 × 10^10 × 10^-7 = 900,000 s`, 250 hours.
- PR #338: `0.1 × 900 × 10^10 × 10^-7 = 90,000 s`, capped at 86,400 s; the advertiser abandons.

The experiment prints the same values:

```text
B: c = 100, c(s) = 10, score 0
  merged      2.86797    258.117          0  0.000258     258.118
         -> ticket for 258.118 s, admitted on the retry
  pr338       2.86797    25.5562          0  2.58e-05     25.5562
         -> ticket for 25.5562 s

C: c = 500, c(s) = 100, score 0.25
  merged         1024     184320     230400    0.0922      414720
         -> tickets of at most E each; admitted after 115.2 h
  pr338          1024    18395.2      23040   0.00922     41435.2
         -> ticket; the advertiser abandons (w > 1.5 E)
```

The columns are the occupancy factor, the service, IP and safety components in seconds, and the total.

Two more cases from the file show the behaviour at the low end. With an empty cache (case A), the merged formula gives
`900 × 1 × 10^-7 = 0.00009 s`. That is above 0, so the merged registrar issues a ticket even for the first ad of an
empty cache, and admits it on the retry: two round trips where one would do. PR #338's `W_min` removes that round
trip. With 300 ads and a new service (case D), the merged wait is 0.0032 s, again one extra round trip.

**Where does the safety term alone become large?** Solve `base × G = x` for the occupancy. The experiment computes:

```text
Occupancy at which the safety term alone reaches x (solve base * G = x):
  W_min = 1 s     merged  60.6%   pr338  68.7%
  E = 900 s       merged  80.0%   pr338  84.2%
  1.5 E = 1350 s  merged  80.8%   pr338  84.8%
```

Check one by hand: for PR #338, `0.1 × 900 × 10^-7 / (1 - c/C)^10 = 900` gives `(1 - c/C)^10 = 10^-8`, so
`1 - c/C = 10^-0.8 = 0.1585` and `c/C = 84.2 %`. PR #338's rationale states the same figures: below `W_min` "while
the cache is less than about 69 % full", reaching `E` "at about 84 % occupancy and `RegAttemptBudget` at about 85 %".
So above about 85 % occupancy, no advertiser that keeps to the budget gets a new ad in. An attacker who ignores the
budget can still wait, up to 24 hours for one ad. That is the intended flow control: "an attacker fills at most about
85 % of the cache this way" (rationale, "Admission Near Full Occupancy").

> **Design decision: waiting time and tickets for admission**
>
> - **The question.** How should a registrar with a bounded cache decide which ads to admit, when an attacker can
>   send unlimited registrations? Settled in DISC-NG (2024) and the merged text (June 2026).
> - **The options.** (a) First come, first served, with eviction of the oldest ad (FIFO or LRU). (b) A
>   proof-of-work puzzle per registration. (c) The 2019 design: wait until a slot frees, then pick a winner among
>   tickets. (d) A waiting time computed from occupancy, service share and IP similarity, with the wait carried by a
>   ticket.
> - **The choice and the reason.** (d). The rationale: "If registrars used only policies such as
>   least-recently-used replacement, an attacker could repeatedly send new advertisements to evict honest ones. With
>   waiting-time admission, the attacker must pay the cost of waiting before advertisements are admitted." Waiting
>   costs the attacker time, a resource that does not scale with hardware, and the formula makes the wait longest for
>   the ads that would reduce diversity. Tickets keep the registrar stateless for pending requests. The discv5
>   rationale rejects proof-of-work for node IDs because weak devices "may not be able to solve the computational
>   puzzle in time"; the same argument applies to ads.
> - **If we had chosen differently.** With (a), arrival order decides, so the attacker's share of the cache follows
>   its share of the requests. The merged parameter study's closest baseline, admission by occupancy alone, left an
>   attacker with four times the honest request rate about 80 % of the cache. The same study shows what (a) does
>   better: in an honest-only run with half of the load on one topic, a FIFO cache gave that topic a p95 delay of
>   about 0.75 h, against about 4.5 h under the waiting-time function (Section 46.22.2). With (b), an attacker with a
>   GPU outpaces phones by orders of magnitude. With (c), all waits end at the same moment and the registrar needs a
>   winner rule; it also needs per-queue state during the window. The costs of (d): an advertiser needs at least two
>   round trips per registrar when the cache is busy, honest advertisers of popular services wait longer (that is the
>   service term's purpose), and the parameters have no clear optimum: the merged study calls them "pragmatic defaults
>   rather than universal optima".
> - **Status.** Specified (June 2026); PR #338 keeps the mechanism and changes the formula's constants (proposal).

### 46.17.4 The IP similarity tree

The **IP similarity score** measures how much an address's prefixes are overrepresented in the cache. The registrar
keeps an **IP similarity tree**: a binary tree in which each edge is one bit of an address and each vertex counts
the cached addresses that pass through it. The root counts all `N` addresses. A prefix of length `k` is
overrepresented if its counter exceeds what "a perfectly balanced tree" would hold, `N / 2^k`.

- **Merged text.** 32 levels for IPv4, counters updated on admission and expiry, score "normalised to the interval
  `[0, 1]`". The text does not give the exact rule. The DISC-NG paper does: walk the 32 levels of the address, add a
  point at every vertex whose counter is above the balanced value, and divide by 32. Our model's `merged` variant
  uses that rule. The merged parameter study did not: its simulator "only evaluates prefix levels while the expected
  balanced bucket occupancy is at least one", the rule that PR #338 writes down.
- **PR #338.** Score only the prefix lengths `k ≥ 1` with `2^k ≤ N`; let `D` be their number. `score = points / D`.
  An insertion updates only the vertices down to depth `K`, the largest `k` with `2^k ≤ N` before the insertion.
  "A vertex counter is therefore a count of the addresses whose insertion reached that vertex, not the exact number
  sharing its prefix." Separate IPv4 and IPv6 trees; with two addresses, the larger score counts. A LAN address
  scores 0.

> **Example.** A cache of `N` = 500 ads. Under PR #338, `D` = 8, because `2^8 = 256 ≤ 500 < 512`. An address
> scores a point at depth `k` if its prefix counter exceeds `500 / 2^k`: 250 at depth 1, 125 at depth 2, down to
> about 1.95 at depth 8. Suppose 150 of the 500 ads come from one attacker /24, 45.67.89.0/24, and 350 from random
> addresses. A new address in that /24 shares all 8 prefixes with 150 attacker ads. That is more than the threshold
> from depth 2 on. At depth 1 about half of the random addresses count too, about 150 + 175 = 325 against 250. So it
> scores 8/8 = 1.0. So does 45.0.0.1: its first 8 bits equal the attacker's.

The experiment builds both trees for this cache (`results/ip_tree.txt`):

```text
  probe                                        merged          pr338
  fresh random address                  0.094 ( 3/32)  0.375 ( 3/ 8)
  an honest address already cached      0.875 (28/32)  0.500 ( 4/ 8)
  new address in the attacker /24       1.000 (32/32)  1.000 ( 8/ 8)
  45.67.0.1 (same /16 as attacker)      0.531 (17/32)  1.000 ( 8/ 8)
  45.0.0.1 (same /8 as attacker)        0.281 ( 9/32)  1.000 ( 8/ 8)
```

Two differences stand out. First, PR #338 looks only at the first 8 bits here, so it cannot tell the attacker's /24
from its /8: every address in 45.0.0.0/8 gets the attacker's full score. The merged parameter study observed the same
of its simulator: with `C` = 1,000 "the score mainly captures coarse prefix concentration, rather than
distinguishing deeply between `/8`, `/16`, and `/24` structure". PR #338's rationale says it for IPv6: "Two IPv6
addresses are therefore compared only on their first `9` bits." Second, the threshold `N / 2^k` is the
*mean* count of a random prefix, so a random honest address exceeds it at a good share of the prefixes by chance.
The experiment measures this in a cache of honest addresses only:

```text
      N  merged fresh  merged cached  pr338 fresh  pr338 cached
    100         0.118          0.922        0.222         0.308
    500         0.173          0.901        0.366         0.459
   1000         0.181          0.881        0.340         0.425
```

Under PR #338 an honest advertiser from a random address carries a score of about 0.34 to 0.46 in a cache of 500 to
1,000 honest ads. Its IP component is then a third or more of `base(c)`: at `c = 500` that is
`0.366 × 92,160 = about 33,700 s`, far above `RegAttemptBudget`. Under the 32-level tree a fresh address scores
about 0.17, but an address that is already in the cache scores about 0.9, because every deep vertex on its path
holds 1 against a threshold far below 1. So the merged construction penalises a second ad from the same address
heavily, and PR #338 hardly distinguishes it. This is a property of our model of the two rules, with uniformly
random honest addresses. Real addresses cluster in hosting networks; the merged study drew its honest addresses from
the crawled node list `all.json` for that reason, and with such addresses the scores would differ. PR #338's
parameter study measures the price that honest advertisers pay: "The IP term also has a cost for honest advertisers,
because real honest addresses are not spread evenly over the address space either." With no attacker, uniform topics
and a cache about 30 % full, the 95th percentile of the honest delay is 9,940 s with the IP score and 7,431 s without
it, and 82 % of honest registrations wait longer than 2`E`, against 49 %.

> **Design decision: IP similarity as a score, not a limit**
>
> - **The question.** How should a registrar stop one operator with many node IDs on a few addresses from filling its
>   cache? Settled in DISC-NG; the merged text and PR #338 keep the idea.
> - **The options.** (a) No IP rule. (b) A hard limit, for example one ad per /24. (c) A score from a prefix tree
>   that raises the waiting time gradually as a prefix becomes overrepresented.
> - **The choice and the reason.** (c). The rationale: "This approach is more flexible than a fixed rule such as
>   'only one node per prefix'. Fixed prefix limits can harm honest users behind NATs, shared hosting providers, or
>   other common infrastructure. A similarity score instead increases cost gradually as concentration increases."
> - **If we had chosen differently.** With (a), the merged parameter study measured the effect: without the IP score
>   an attacker from one /24 held 82 % of the cache, against 36 % with it (Section 46.22.2). With (b), honest
>   advertisers who share a cloud provider's /24 compete for one slot, while an attacker with 100 /24 networks gets
>   100 slots. The costs of (c): the score depends on the tree's construction, and our model shows that PR #338's
>   construction gives honest random addresses a substantial score, and that at `N` = 500 it cannot separate a /24
>   from its /8, which the merged study also observed (above). An attacker with addresses spread over many prefixes
>   defeats any IP score; the merged study measured about 80 % attacker share for such a "diverse" attacker.
> - **Status.** Specified (June 2026), with the exact score left open; PR #338 defines it (proposal).

### 46.17.5 Lower bounds

Without a further rule, an advertiser that received a long quote could ask again a moment later and hope that the
cache has changed in its favour. The **waiting-time lower bound** removes the incentive: "a new waiting time cannot
improve on the old one by more than the elapsed time" (merged rationale).

A registrar cannot keep a bound per pending advertiser, since it keeps no per-request state. So both texts keep
bounds only in bounded structures: one per service present in the cache, and one per IP-tree vertex, "at the IP-tree
vertex corresponding to the longest prefix match already present in the tree", aggregated by maximum.

PR #338 adds the mechanics. A bound records a value `v` at time `t`; at time `now` it is worth `max(0, v - (now -
t))`, so "it decays one second per second". When the registrar issues a ticket, it raises each bound to the
component it has computed, if that is larger. The charged service component is the larger of the computed value
and the service's bound; the charged IP component is the larger of the computed value and the largest bound on the
address's path. A service's bound disappears with the service's last ad, and a vertex's bound with the vertex. The
merged text does not say when a bound is raised; our model uses PR #338's rule for both variants and lists this as a
model choice.

> **Example.** At `t = 0` a registrar quotes 400 s of service component to advertiser A for service `s`, and raises
> the bound of `s` to 400 s. At `t = 100 s` an ad for `s` expires, and the computed service component for a new
> request falls to 250 s. Advertiser B asks for `s` at `t = 100 s`. The bound is worth `400 - 100 = 300 s`, more than
> 250 s, so B is charged 300 s. B gains nothing over A by arriving later and asking again: A, who has waited 100 s, has
> 300 s left. This is the book's own example.

## 46.18 Ad lifetime and cache size

Every admitted ad lives for `E` = 15 minutes in both texts, and every registrar holds at most `C` = 1,000 ads. The
two values decide how much a registrar stores, how stale its answers are, and how often advertisers must come back.

**Storage.** 1,000 ads with records of at most 300 bytes make at most 300 KB per registrar, plus the IP tree and the
bounds. The 2019 design allowed 50,000 ads, "approximately 15MB". So TopDisc bounds registrar memory about fifty times
tighter. This is the book's own arithmetic from the stated limits.

**Can an attacker fill the cache?** DISC-NG (Lemma 10 in the accepted version) argues that the cache never reaches
`C` under the merged formula: keeping 999 ads in it needs "|Xj| ≈ 10^25" requests per lifetime, a bandwidth far above
any link. The argument rests on the safety term alone, the worst case in which every request has zero service and IP
similarity. PR #338 caps quotes at 24 hours and lets advertisers abandon above 1.5 `E`, so the bound becomes "at
most about 85 % of the cache" for diverse ads (Section 46.17.3), and a full cache is handled by an explicit rule:
it quotes `maxWaitTime` minus the credit, or the time to the next expiry if the advertiser has nearly earned
admission.

**Staleness.** An ad points at its advertiser until it expires, even if the advertiser has left. (PR #338 adds one
exception: a registrar that also has the advertiser in its node table should remove the ads when the liveness checks
of that table drop the node.) PR #338's rationale
uses a 24-hour crawl of the discv5 network, in which "nodes left at 1.7 to 3.4 % per hour". With continuous renewal,
"that leaves 0.2 to 0.4 % of advertisement time pointing at a departed node at 15 minutes, against 0.8 to 1.2 % at
60 minutes". In a 25,000-node testbed run with churn, "59 of 85.7 million search results pointed at nodes that had
been down longer than `E`".

> **Design decision: a 15-minute lifetime and a 1,000-ad cache**
>
> - **The question.** How long should an ad live, and how many may a registrar hold? DISC-NG (2024) used `E` = 15 min
>   and `C` = 1,000; the merged text (June 2026) and PR #338 keep both.
> - **The options.** For `E`: 5, 15, 30 or 60 minutes. For `C`: 100 to 5,000 (the range of the merged study).
> - **The choice and the reason.** 15 minutes and 1,000. PR #338's rationale: a 5-minute lifetime "would save under
>   0.3 percentage points" of stale ad time and "about triple renewal traffic"; it also admits that "30 minutes
>   also stays under 1 % across all nodes, at about half the renewal traffic", and calls 15 minutes "not an optimum".
>   For `C`, the merged study found that a larger cache lowers honest delay but raises the attacker's share: at
>   `C` = 100, 1,000 and 5,000 the honest p95 delay was about 57,600, 20,825 and 8,140 s, and the attacker's cache
>   share about 21, 36 and 52 %. It chose 1,000 as a "resource-sizing parameter rather than a direct security
>   parameter". PR #338 adds a 25,000-node simulation with no attacker: going from 5,000 to 1,000 cut the ads held by
>   the busiest registrar from 1,011 to 233 and its REGTOPIC requests from 68,800 to 50,500, at the price of t90 rising
>   from 109 s to 116 s and more abandonments (131 per advertiser against 23).
> - **If we had chosen differently.** With `E` = 60 minutes, renewal traffic falls to a quarter and stale ad time
>   rises to about 1 %. With `E` = 5 minutes, renewal triples for almost no gain in freshness. With `C` = 5,000, the
>   attacker share in the merged study rose to 52 %. With `C` = 100, honest p95 delay rose to 16 hours.
> - **Status.** Specified (June 2026); the same values in PR #338 (proposal).

## 46.19 Search

### 46.19.1 The merged lookup

A discoverer looking for service `s` builds its search table `B(s)` and then:

1. starts at the bucket farthest from `s` and moves towards `s`, one bucket at a time;
2. in each bucket, queries up to `K_lookup` = 5 registrars with TOPICQUERY;
3. collects the advertisements from the TOPICNODES answers, validates them and removes duplicates by advertiser;
4. adds auxiliary ENRs from NODES answers to `B(s)`;
5. stops when it has `F_lookup` distinct advertisers, "or when no unqueried registrars remain".

`F_lookup` "is determined by the application, service binding, or local implementation policy"; the parameter table
gives 30 as a default. A registrar returns at most `F_return` = 10 ads per query, "a pseudo-random subset" when it
holds more, and never an expired one.

Why from far to near? A popular service has ads at registrars in every bucket, so a discoverer finds 30 advertisers
in the first buckets and never loads the registrars near `s`. A rare service has ads mainly near `s`, because each
bucket closer to `s` holds about half as many registrars as the one before, while each advertiser places the same
`K_register` ads per bucket. So the discoverer walks inward until it finds them. DISC-NG's evaluation, with 300
services of Zipf-distributed popularity in a 25,000-node network, reports that discoverers found close to 30
advertisers per lookup, near the DHT baseline, while the random-walk baseline (plain discv5) found fewer than 5.

### 46.19.2 The adaptive search of PR #338

PR #338 replaces the fixed walk with an **adaptive search** that steers by the number of ads that registrars return.
Its rationale: "Always searching close to the service identifier concentrates lookup traffic and trust on a small
registrar population. Remaining too far away makes sparse services difficult to discover. A fixed number of queries
at every distance cannot adapt to differing service popularity."

The search runs in **passes**. Each pass fills a fresh search table from the node table and sends one query at a
time. It keeps an **active bucket** `a`, starting at 0 (the farthest). Each query picks a random unqueried registrar
from the active bucket, or from the nearest populated bucket on either side if the active one is empty.

Each complete answer gives a **yield sample**: the number of ads in it, after validation and the `F_return` cap and
before the discoverer's own filtering. Each bucket keeps its last 4 samples. Once the responding bucket `b` has at
least 2 samples, let `lower` and `upper` be the two middle values of its sorted samples (both equal the median for
an odd count), `F = SearchYieldFloor = 8`, `F_return = 16`, and `last = 17` the closest bucket:

```text
if lower >= F_return:  next = max(0, b - 1)        full answers: move out
elif upper >= F:       next = b                    enough: stay
elif upper == 0:       next = min(last, b + 4)     nothing: jump in by 4
else:                  next = min(last, b + min(ceil(log2(F / upper)), 4))
```

The jump size comes from the halving argument: "advertisements per registrar roughly double with each bucket
inward", so a bucket that yields `upper` ads is about `log2(F / upper)` buckets farther out than the first bucket
expected to reach the floor (rationale). The active bucket moves to `next` only if `b` is within one bucket of `a`,
or if the sample contradicts the expected density (low yield closer in, or enough yield farther out).

> **Example.** A search for a mid-sized service sits at active bucket 3. Two answers from bucket 3 carried 1 and 3
> ads. Sorted samples `[1, 3]`: `lower = 1`, `upper = 3`. Neither full (`lower < 16`) nor enough (`upper < 8`) nor
> empty. `log2(8/3) = 1.415`, rounded up 2, so `next = min(17, 3 + 2) = 5`. The search jumps two buckets inward.
> Two answers from bucket 5 carry 9 and 12 ads: `upper = 12 ≥ 8`, so the search stays at 5. This is the book's own
> example.

A pass ends after 32 queries, or when the active bucket has no unqueried candidate and has at least 2 samples, or when
no bucket holds a candidate. The next pass starts at the active bucket, with three exceptions. A pass at the closest
bucket that found nothing restarts at bucket 0, so that "a lookup finds the first advertisers of a service that had
none". If every query to the active bucket failed, the next pass tries the same bucket once more. If the candidates ran
out before the active bucket could decide, the next pass starts one bucket closer. Passes that deliver nothing new are
spaced from 2 s, doubling up to 60 s. The search continues "until the caller closes the lookup"; PR #338 removes
`F_lookup` from the protocol and leaves the target to the caller.

Around this core PR #338 adds rules for safety and efficiency:

- **Answered and failed sets**, each for `E`: a registrar that answered is not asked again in later passes, except one
  "spare" re-ask per pass; a failed one is not put back into the table.
- **SearchSubnetLimit = 10**: at most 10 distinct registrars per /24 in one lookup, each counted for `E`. A
  per-bucket limit alone "has no memory": the table is rebuilt each pass, so "an attacker with a few /24 networks
  can present new node IDs on each pass". In one 30,000-node simulation with an attacker on two /24 networks, the
  per-bucket limit alone left 92.1 % of queries going to sybils; with the limit of 10 per search, 0.63 %.
- **Result filter**: an advertiser is delivered to the caller once per `E`, plus once more if its record's `seq`
  rises.
- **Mixing**: results are released only after 10 registrars have answered with results, or after 5 s, in rounds of
  one result per registrar. "Without mixing, a caller that stops after its first few results would depend on a
  single registrar". In a 30,000-node simulation, mixing "cut the share of searches whose first results were all
  sybils from 21.3 % to 0.15 %".

The query outcomes are defined precisely: a query is **complete** when all packets of the announced `total` arrive,
**partial** when it ends early after at least one valid record, and **failed** otherwise. Only complete answers give
yield samples (a partial one counts only if it already reaches `F`), because a partial count "can show that a bucket
is dense enough, but not that it is sparse".

> **Design decision: an adaptive search instead of a fixed walk (PR #338)**
>
> - **The question.** How should a discoverer choose which distance from `s` to query next? Proposed on 13 December
>   2026 in PR #338; not reviewed.
> - **The options.** (a) The merged walk: every bucket from far to near, `K_lookup` queries each, stop at `F_lookup`.
>   (b) Always query near `s`. (c) An adaptive search that moves by the observed yield, in passes, with a result
>   filter and mixing.
> - **The choice and the reason.** (c), argued with simulations. In a 30,000-node simulation of one large service,
>   floors of 2 and 4 "took 1,330 s and 1,297 s to find 90 % of the service's providers", floors of 8 and 12 took 377 s
>   and 352 s, "against 401 s with no floor, with half of its queries"; with a floor of 8 "the busiest registrar
>   received about 2,000 queries, against about 150,000 with no floor". Back-off cut the queries at the busiest
>   registrar from 2,806 to 565. The authors state the limits too: "Lookup does not enforce a minimum number of
>   distinct responding registrars: one registrar may supply all the usable results."
> - **If we had chosen differently.** With (a), a popular service is found fast, but a rare service costs 5 queries
>   in every bucket on the way in. With (b), the registrars near `s` carry all lookups and are the attacker's first
>   target. Our own network model compares (a) and a simplified (c): over 5,000 nodes, the median lookup used 46
>   TOPICQUERY messages and 5.04 s under (a), and 11 messages and 1.20 s under (c), but the slowest 5 % of lookups
>   took 17.97 s under (c) against 6.36 s under (a) (Section 46.23). The costs of (c): many more rules and state
>   (yield windows, two sets, a filter, a mixer), harder interoperability testing, and a lookup with no natural end.
> - **Status.** Proposed (open PR #338, 13 December 2026). The open go-ethereum pull request #36426 and the datahop
>   forks implement the PR.

## 46.20 The wire messages

### 46.20.1 The four TopDisc messages

TopDisc adds four messages to Table 46.3 and reuses NODES for auxiliary ENRs. Table 46.7 gives the merged
encodings and marks the changes of PR #338.

Table 46.7 - TopDisc messages: merged text (11 December 2026) and the changes proposed in PR #338

| Type | Message | Merged `message-data` | PR #338 (proposal) |
|---|---|---|---|
| 0x07 | REGTOPIC | `[request-id, topic, ENR, ticket, [topic-distance, ...]]` | `[request-id, topic, ticket, ENR, [topic-distance, ...]]` |
| 0x08 | REGCONFIRMATION | `[request-id, total, ticket, wait-time]` | same fields; a third role: rejected = empty ticket, `wait-time` 0 |
| 0x09 | TOPICQUERY | `[request-id, topic, [topic-distance, ...]]` | same |
| 0x0A | TOPICNODES | `[request-id, total, [ENR, ...]]` | same; an empty reply carries `total` = 1 |
| 0x04 | NODES | auxiliary ENRs in answer to REGTOPIC and TOPICQUERY | same |

The field meanings (merged wire text):

- `topic` is the 32-byte service identifier.
- `ticket` is an "opaque byte array"; empty (`0x80`) on the first attempt.
- `topic-distance` values are log distances from `topic` "where the sender's service table `B(topic)` still has
  space". PR #338 adds that the list is in priority order and that the closest bucket is named by 239, "`257 - depth`
  for a table of `depth` buckets".
- `total` counts all responses to the request, so a registrar that sends one REGCONFIRMATION and two NODES sets
  `total = 3`.
- `wait-time` is in milliseconds. With a non-empty ticket it is the time to wait; with an empty ticket it is the ad's
  lifetime.

REGTOPIC "is always answered with a single REGCONFIRMATION response", optionally followed by NODES. TOPICQUERY is
answered by zero or more TOPICNODES and NODES.

PR #338 swaps `ENR` and `ticket` in REGTOPIC. Its text gives no reason for the swap that we found. The effect is
that a merged implementation and a PR #338 implementation cannot decode each other's REGTOPIC. The swap is a
wire-incompatible change under the same message type and the same version number 1. A merged implementation that
follows the theory document publishes `ng = 1`, as PR #338 does. So the two would put each other in their tables and
then fail to decode the requests. This is our reading; neither text discusses it.

### 46.20.2 PR #338's test vectors

PR #338 adds TopDisc test vectors to `discv5-wire-test-vectors.md`. They are message plaintexts
(`message-type || rlp(message-data)`), not whole packets. The experiment decodes all eight and encodes them again
(`python topdisc.py vectors`, file `results/pr338_vectors.txt`). The experiment holds the vectors as first published
on 13 December, when the entry was still `td`, and its output says so:

```text
TopDisc message encodings from open PR #338 (draft, 13 December 2026):
a proposal, not the specification. Plaintext = message-type ||
    rlp(message-data).

ENR (138 bytes): seq 1, id=v4, ip=127.0.0.1, td=1, udp=30303
  signature valid: True; node ID aaaa8419... (= node A of the wire vectors:
      True)
  re-signing the same fields with node-a-key gives the same bytes: True
topic = SHA-256("example-service") = acac0a3cfc659b93... matches: True

REGTOPIC, first request (no ticket): 188 bytes, type 0x07 (REGTOPIC)
  req-id          00000001
  topic           acac0a3cfc659b93... (32 bytes)
  ticket          (empty)
  ENR             138-byte record
  topic-distances [256, 255, 254]
```

The rename of 15 December changed the record inside three of the vectors. It now carries `ng = 1`, placed before
`secp256k1` because the keys are sorted, and therefore has a new signature. We checked the new vectors with the
experiment's functions: the record's signature verifies, signing the same fields with node A's key gives the same
bytes, and all eight messages decode and encode again. All sizes are unchanged, and the other vectors are identical.

Count the 188 bytes by hand. The RLP list holds:

- the request ID `00000001`: `84` plus 4 bytes, 5 bytes;
- the topic: `a0` plus 32 bytes, 33 bytes;
- the empty ticket: `80`, 1 byte;
- the record: an RLP list of 136 payload bytes with the header `f8 88`, 138 bytes;
- the distance list: 256 needs two bytes, so it encodes as `82 01 00` (3 bytes); 255 and 254 fit in one byte but are
  above 127, so they encode as `81 ff` and `81 fe` (2 bytes each); with the list header `c7` that is 8 bytes.

The payload is 5 + 33 + 1 + 138 + 8 = 185 bytes. A list longer than 55 bytes gets a two-byte header (`f8 b9`), so the
list is 187 bytes, and the message-type byte `07` makes 188. The retry vector adds a 16-byte ticket, which costs 17
bytes instead of 1: 188 + 16 = 204 bytes, as the experiment prints.

The REGCONFIRMATION vectors show the three roles: admitted (13 bytes, empty ticket, `wait-time` 900,000 ms), ticket
issued (28 bytes, a 16-byte ticket, 12,345 ms), and rejected (10 bytes, empty ticket, 0 ms). The TOPICNODES vectors
are 149 bytes with one record and 9 bytes empty.

### 46.20.3 Limits

The merged text says that responses "may be split across multiple packets" and gives no numbers beyond the 1,280-byte
packet. PR #338 fills in the limits (Table 46.8).

Table 46.8 - Message limits proposed in PR #338

| Limit | Value | Meaning |
|---|---|---|
| `RespTimeout` | 700 ms | wait per response packet; the timer restarts at each packet |
| `ENRsPerPacket` | 3 | records per NODES or TOPICNODES packet |
| `RegRespLimit` | 8 | most packets an advertiser waits for per REGTOPIC |
| `QueryRespLimit` | 24 | most packets a discoverer waits for per TOPICQUERY (`F_return` + `AuxENRLimit`) |
| `AuxENRLimit` | 8 | auxiliary ENRs per request |
| `MaxTopicDistances` | 256 | entries in a topic-distance list |
| `MaxTopicNodes` | 16 | records in one TOPICNODES |

`ENRsPerPacket = 3` is the result of Section 46.7.2: "Four ENRs take 1,200 bytes, which leaves 80 for a header and
authentication tag of at least 87 bytes." Our `sizes.txt` agrees: 3 maximal records leave a message of 916 bytes,
4 need 1,216 of the 1,192 available. A Nethermind development branch was reported to use the same cap of 3 for NODES
(Chapter 8, Section 8.9.3).

## 46.21 The parameters

Table 46.9 collects every TopDisc parameter. "Merged" means the theory document at commit `9a2eb4d` (11 December
2026). "PR #338" means open PR #338 as of 23 December 2026, a proposal. An empty cell means the text does not name
the parameter.

Table 46.9 - TopDisc parameters, merged and proposed

| Parameter | Meaning | Merged | PR #338 (proposed) |
|---|---|---|---|
| `E` | ad lifetime | 15 min | 15 min |
| `C` | ad cache capacity | 1,000 | 1,000, a hard limit |
| `Pocc` | occupancy exponent | 10 | 10 |
| `G` | safety constant | 10^-7 | 10^-7, no lower bound |
| `Wbase` | base factor of the waiting time | (1 implied) | 0.1 |
| `δ` | registration window | TBD | 5 s |
| `ε` | late grace | | 10 s |
| `W_min` | admission slack, minimum quote | | 1 s |
| `maxWaitTime` | cap on a quote and on bounds | | 24 h |
| `K_register` | registrations per bucket | 5 | 10 |
| `K_lookup` | queries per bucket in a lookup | 5 | (replaced by adaptive search) |
| `F_return` | most ads per TOPICQUERY answer | 10 | 16 |
| `F_lookup` | advertisers to collect | 30 | (removed; the caller decides) |
| `RegTableDepth`, `SearchTableDepth` | buckets per service table | (256) | 18 |
| `RegStandbyLimit` | standby candidates per bucket | | 20 |
| `SearchBucketSize` | candidates per search bucket | | 8 |
| `RegAttemptBudget` | single or total quote before abandoning | | 1.5 `E` = 22.5 min |
| `OverloadedTTL`, `AskedFailedTTL` | exclusion times | | `E` |
| `RegRefillInterval` | refill check of the registration table | | 60 s |
| `SearchSubnetLimit` | registrars per /24 in one lookup | | 10 |
| `SearchYieldFloor` | yield that keeps the search in place | | 8 |
| `SearchYieldWindow`, `SearchMinSamples` | yield samples kept, needed | | 4, 2 |
| `SearchMaxJump` | largest inward jump | | 4 buckets |
| `SearchAuxRadius` | buckets around the active one for auxiliary ENRs | | 1 |
| `SearchPassQueries` | queries per pass | | 32 |
| `SearchPassGap`, `SearchPassBackoff` | pass spacing | | 2 s, up to 60 s |
| `SearchMixRegistrars`, `SearchMixWait` | release thresholds of the mixer | | 10, 5 s |
| `AuxENRLimit` | auxiliary ENRs per request | (implementation-defined) | 8 |
| `UsedTicketTTL`, `UsedTicketLimit` | memory of credited tickets | | 15 s, 16,384 |
| `RespTimeout`, `ENRsPerPacket`, `RegRespLimit`, `QueryRespLimit` | message limits | | 700 ms, 3, 8, 24 |
| `MaxTopicDistances`, `MaxTopicNodes` | decoding limits | | 256, 16 |

The three values that change between the texts and matter most are `K_register` (5 to 10), `F_return` (10 to 16) and
`Wbase` (1 to 0.1).

- **`K_register` = 10.** PR #338's rationale gives a 50,000-node simulation with "the service sizes of a discv5 crawl",
  averaged over two runs (Table 46.10). "Discovery improves most up to 10. At 16 it improves by a further 6 %, while
  the load grows by about 65 %."
- **`F_return` = 16**, "the same limit discv5 applies to a FINDNODE result". The rationale reports the risk: without
  mixing, in a 30,000-node simulation with 10 % sybil nodes, "an `F_return` of 16 eclipsed 10.4 % of searchers,
  against 0.3 % with an `F_return` of 6". It argues that mixing makes 16 acceptable, and that 6 raised t90
  "from 348 s to 1,006 s". It also warns: "Mixing does not remove the eclipse risk of a large `F_return`".
- **`Wbase` = 0.1** divides every merged waiting time by ten (Section 46.17.3).

Table 46.10 - `K_register` in PR #338's rationale (50,000-node simulation, `C` = 1,000, no attackers, two runs)

| `K_register` | Registrars per advertiser (median) | REGTOPIC per registrar, median / p99 | Median admission wait | t90, services with 1,000+ advertisers |
|---:|---:|---:|---:|---:|
| 3 | 24 | 140 / 5,000 | 0.06 s | 396 s |
| 5 | 36 | 242 / 7,900 | 0.18 s | 328 s |
| 10 | 60 | 512 / 15,300 | 1.2 s | 246 s |
| 16 | 82 | 844 / 22,700 | 4.3 s | 232 s |

Here **t90** is the time until a searcher has found 90 % of its service's providers, as PR #338's rationale defines
it.

## 46.22 Security analysis

### 46.22.1 The threats

The merged rationale lists six threats specific to TopDisc. Table 46.11 pairs each with its main defence.

Table 46.11 - TopDisc threats and defences (merged rationale)

| Threat | What the attacker does | Main defence |
|---|---|---|
| Advertisement flooding | fills registrar caches with its own ads | bounded cache; waiting time grows with occupancy and similarity |
| Registrar resource exhaustion | sends many registrations, retries, malformed requests | no per-request state (tickets); local rate limits |
| Service censorship | keeps honest ads of one service from being found | placement in every bucket at many registrars; lookups across buckets |
| Service eclipse | makes discoverers receive only its own ads | ads from several registrars; diversity in caches; `F_return` |
| Service-table poisoning | returns misleading auxiliary ENRs | validation, capability check, liveness checks, exclusion |
| Advertisement redirection | advertises a record that points at a victim | record signatures; application-level checks (PR #335 and PR #338 add a source check) |

The last row is weaker in the merged text than it looks. A record's signature proves who wrote it, not that its
address belongs to the writer. Issue #279 asks registrars to compare the record's address with the packet's source.
Its reason is another attack, many records with invented addresses against the IP score, but the check helps here too.
PR #335 and PR #338 propose it (Section 46.16.3).

### 46.22.2 What the merged parameter study found

The merged document `admission_parameter_rationale.md` (PR #272) studies one registrar with a discrete-event
simulator. Every figure below holds only under its conditions: one registrar, 24-hour runs, honest registrations at
0.05 per second, attacker registrations at 0.2 per second (four times the honest rate), attacker addresses in one
/24 unless varied, honest addresses drawn from the crawled node list `all.json`, and an ad counted as "starved" if
not admitted within `2E` = 1,800 s. Two attacks are studied: a **target-topic attack** on one service, and a **cache
occupation attack** spread over many random topics.

- **Q1, `Pocc`.** Under cache occupation, the attacker's share of the cache was about 52, 36 and 27 % at `Pocc` = 1,
  10 and 32, and cache utilisation about 85, 28 and 11 %. Under the target-topic attack the attacker's share of the
  target was about 53, 35 and 24 %, and the honest p95 delay for the target topic about 15,300, 33,300 and 46,800 s.
  With admission by occupancy alone the attacker held about 80 % in both attacks, "consistent with the honest to
  attacker request-rate ratio of 1:4".
- **FIFO baseline.** In an honest-only run with half of the load on one topic, a FIFO cache gave that topic a p95
  delay of about 0.75 h, against about 4.5 h with admission control at `Pocc` = 10. The study concludes that the long
  delays of popular honest topics "are a consequence of the diversity-based waiting-time function", a deliberate
  trade-off.
- **Q2, `C`.** Covered in Section 46.18: larger caches lower honest delay and raise the attacker's share.
- **Q3, the IP score.** Against a /24 attacker the attacker's share was about 36 % with the IP score and 82 % without,
  and the attacker needed about 85 attempts per admission instead of 14. Against "a genuinely diverse attacker" the
  share was about 80 % even with the score.
- **Q4, the service term.** With 90 % of honest demand on one topic and no attacker, that topic's p95 delay was
  about 16,023 s with the service term and 13,972 s without, and its cache share 79 % against 90 %.
- **Q5, attack intensity.** At attacker rates of 0.02, 0.2 and 0.4 per second, the attacker held about 18, 36 and
  41 % of the cache, at about 19, 85 and 146 attempts per admission.

The study's own summary: admission control is "a cost-imposition mechanism rather than an absolute exclusion
mechanism", and "`Pocc = 10` and `C = 1000` should be understood as pragmatic defaults rather than universal optima".
PR #338 rewrites this document with new runs, and states for example that its "results do not establish 10 over
lower values" for `Pocc`. Those figures belong to the proposal, and we do not mix them with the merged ones here.

### 46.22.3 What DISC-NG found

The DISC-NG paper compares four designs in a simulator: DISC-NG; DISCv5, a random walk over the discv5 table;
DHT, which stores ads at the 16 nodes closest to the topic with least-recently-used replacement; and DHTTicket,
which adds DISC-NG's admission control to DHT. "The devp2p team reviewed our baseline implementations." The default
setup has 25,000 nodes (up to 50,000), 300 services with Zipf popularity (exponent 1.0), one simulated hour and one
lookup per node. The parameters are those of the merged text: `C` = 1,000, `E` = 15 min, `G` = 10^-7, `Pocc` = 10
("empirically"), `K_register` = `K_lookup` = 5, `F_lookup` = 30 and `F_return` = 10.

- **Eclipse.** With sybil nodes making up 20 % to 50 % of the network, DISC-NG kept the lookup eclipse rate at about
  0 %. DISCv5 reached "up to 17.8 %", DHT "up to 59.7 %", and DHTTicket stayed below 6.5 %. When the attacker used
  more distinct IP addresses, DISC-NG's eclipse rate rose but stayed "< 0.5 %".
- **Load.** DHT overloads the nodes near popular topic IDs; DISC-NG spreads registrations more evenly. With service
  1 a hundred times more popular than service 2, the registrar of service 1 "receives only 1.6 times more requests".
- **Formal argument.** The paper proves validity and liveness for advertisers and discoverers after a global
  stabilisation time (Theorems 1 to 3) and argues that the cache never reaches `C` (Lemma 10, Section 46.18).

These results are for the design with `F_return` = 10 and without PR #338's search. They do not transfer to PR #338
automatically.

### 46.22.4 What our model shows

Our single-registrar model (`python topdisc.py registrar`, `results/registrar.txt`) is coarser than either study. It
runs one registrar for 6 hours with a closed population: 800 honest advertisers over 60 topics, and in the attack
rows 800 attacker identities advertising one spam topic, either from one /24 or from random addresses. Everyone keeps
trying to hold one ad at this registrar. It is a model, not a measurement:

```text
  variant attack   occup.  sybil    honest delay s req/adm   adm. aband.
                     mean  share   median      p95  honest honest honest
  merged  none        215   0.0%     2601     4443     4.4   4698      0
  merged  slash24     243  16.3%     2562     5402     4.6   4447      0
  merged  spread      238  23.7%     2702     5404     5.1   3900      0
  pr338   none        244   0.0%     1064     1324     2.8   5355   3544
  pr338   slash24     244   1.7%     1074     1326     2.8   5289   3589
  pr338   spread      248  20.9%     1080     1329     2.7   4346   4922
  pr338   slash24p    286  27.3%      918     1307     2.7   4487   6253
```

The columns are the mean cache occupancy, the attacker's share of the cache, the honest delay from the first request
of the successful attempt to admission, REGTOPIC requests per honest admission, honest admissions, and honest attempts
abandoned. In the row `slash24p` the /24 attacker ignores PR #338's budget and waits out every quote.

Four observations, each limited to this model:

1. **The cache stays far from full** in every row (215 to 286 of 1,000 ads), as both texts intend.
2. **A /24 attacker** gets 16.3 % of the cache under the merged rules and 1.7 % under PR #338, because under PR #338
   its long quotes exceed the budget and it abandons like everyone else. A /24 attacker that does not follow the
   budget (`slash24p`) gets 27.3 %. The budget is advice to honest advertisers; an attacker is free to ignore it.
   The study in PR #338 shows the same effect with its workload: the attackers hold 40 % of the cache when everybody
   waits out every quote, 49 % when only the honest advertisers give up, and 6 % when the attackers give up too. An
   attacker with addresses spread over many prefixes gets about a fifth of the cache under both rules (23.7 % and 20.9
   %).
3. **Honest advertisers abandon often under PR #338**: 3,544 abandoned attempts against 5,355 admissions, without
   any attacker. The quotes exceed 1,350 s because the occupancy factor at about 244 ads is about 16, so `base` is
   about 1,480 s, and the IP component of a random honest address is a third or more of that (Section 46.17.4).
   PR #338's own 25,000-node simulation also reports frequent abandonment ("131 times per advertiser" at
   `C` = 1,000), with a different workload.
4. **Delays are shorter under PR #338** (median 1,064 s against 2,601 s) mainly because `Wbase` divides quotes by
   ten, and because abandoned attempts are not counted in the delay.

### 46.22.5 Open security questions

- **Diverse attackers.** Every study agrees that an attacker with addresses in many prefixes defeats the IP score
  (merged study: about 80 % of the cache). The remaining defences are the occupancy factor and the number of
  registrars an attacker must fill.
- **One registrar can supply all results.** PR #338: "Lookup does not enforce a minimum number of distinct responding
  registrars". Mixing makes it unlikely, not impossible.
- **Unverified auxiliary ENRs** (PR #338). A malicious registrar can hand out dead or hostile candidates; each costs
  the requester a timeout and then goes into the failed set. The limit is one candidate per bucket from a single reply.
- **Ticket transfer under one node ID** (PR #338): a ticket "is not bound to the advertised ENR", so an advertiser can
  change its record during an attempt and keep the credited wait; the required wait is still recomputed from the new
  record.
- **IPv6.** Neither /24 rule matches an operator's IPv6 allocation, and the IP tree compares only about 9 bits.
- **Post-quantum.** TopDisc inherits the record signatures and the handshake of discv5. Whatever replaces them
  (Section 46.9.5) must also carry TopDisc's messages.

## 46.23 Costs

**Per registration.** A REGTOPIC with a typical record costs about the 188 bytes of the PR #338 vector plus 87 bytes of
packet overhead, about 275 bytes. A REGCONFIRMATION is 10 to 30 bytes of message plus 87 of overhead. Each attempt
can add up to `AuxENRLimit` = 8 auxiliary ENRs in NODES packets, 3 per packet. This is the book's arithmetic from the
vectors and Section 46.7.2.

**Per advertiser.** An advertiser keeps up to `K_register` registrations in every bucket of its registration table that
holds registrars, and replaces each one after it expires, that is, every 15 minutes. In a network of 5,000 nodes the
nearest node to a service is expected at about distance `256 - log2(5,000) = 243.7`, so only the outer 12 or 13 buckets
hold anyone, and the inner ones hold fewer than `K_register`. Our network model measures the result (`python topdisc.py
network`, `results/network.txt`): 5,000 nodes, 500 advertisers, 20 services, 30 minutes of registration, then 150
lookups.

Table 46.12 - Registration and search in our network model (5,000 nodes; a model, not a measurement)

| Measure | merged | PR #338 |
|---|---|---|
| REGTOPIC per advertiser in 1,800 s | 278 | 567 |
| NODES packets (auxiliary ENRs) in 1,800 s | 243,783 | 519,075 |
| Registrars holding an advertiser's ad (median) | 35 | 96 |
| First REGTOPIC to admission, median / p95 | 115 s / 1,150 s | 49 s / 221 s |
| REGTOPIC received per registrar, mean / max | 28.3 / 2,137 | 56.8 / 2,694 |
| Ads held per registrar, mean / max | 4.7 / 70 | 9.8 / 131 |
| TOPICQUERY per lookup, median / p95 | 46 / 56 | 11 / 73 |
| Time per lookup, median / p95 | 5.04 s / 6.36 s | 1.20 s / 17.97 s |
| Lookups that reached 30 advertisers (or all providers) | 141 of 150 | 150 of 150 |
| Rare-service lookups that found every provider | 57 of 63 | 63 of 63 |

Read it with the model's simplifications in mind: ideal node tables, no churn, no packet loss, sessions already set
up, and a simplified version of PR #338's search with no mixer. Under these conditions PR #338 roughly doubles the
registration traffic, which follows from doubling `K_register`, and makes the typical lookup cheaper and faster. Its
slowest lookups are slower, because a search that steps into empty buckets waits for its passes. The auxiliary ENRs
dominate the packet count in both variants: about 1.75 NODES packets per REGTOPIC under the merged rules and 1.83
under PR #338, because our model's registrars always answer the requested distances in full.

**For the network.** In our model, 500 advertisers sent 139,111 REGTOPIC in 1,800 s under the merged rules, about
77 per second, and 283,451 under PR #338, about 157 per second. Spread over 5,000 registrars, that is on average one
REGTOPIC per registrar every 64 s (merged) or 32 s (PR #338). The load is uneven: the busiest registrar received
about 75 times the mean under the merged rules (2,137 against 28.3) and about 47 times under PR #338 (2,694 against
56.8). PR #338's rationale reports the same shape in its own simulations: the traffic of a larger `K_register` "falls
on the peak registrars nearest the service identifier".

**For a registrar.** At most 1,000 ads (300 KB of records), an IP tree of at most a few tens of thousands of
vertices, one bound per service and per vertex, and under PR #338 a used-ticket memory of about 0.7 MB. CPU per
request: one MAC check, one tree walk of at most 32 steps, a few floating-point operations.

## 46.24 TopDisc in Ethereum

### 46.24.1 Implementations

We read the code of two forks, and there is now one pull request to an upstream client. On 23 December 2026 none of
the three is merged into an upstream client.

- **go-ethereum PR #36426** by `srene`, "p2p/discover, cmd/devp2p: add topic discovery", opened 15 December 2026,
  open and without review on 23 December. It implements PR #338. By its description, every discv5 node would act as
  a registrar "with no flag or configuration". Only the `devp2p` tool registers or searches, with the flags
  `--topic-register` and `--topic-search`; "`geth` never registers or searches". In its code the key is `ng`, the
  version 1, the lifetime 15 minutes, the cache 1,000 ads, the registration bucket 10 and the base factor 0.1.

- **`datahop/go-ethereum`, branch `topdisc`.** The package `p2p/discover/topicindex` holds the registrar and the tables.
  Its constants match PR #338: `occupancyExp = 10`, `waitTimeSafety = 1e-7`, a base modifier of 0.1, `maxWaitTime = 24 *
  time.Hour`; the waiting time is `chargedService + chargedIP + baseTime*waitTimeSafety`, the form of Section 46.17.2.
  Tickets are HMAC-sealed, with keys that live 6 hours (`ticketKeyLifetime`), so a ticket older than that fails
  authentication. The ENR key is `"ng"` since 15 December 2026. Its IP tree (`go_iptree.go` in our copy) uses the
  balanced-depth rule that our model implements as `pr338`.
- **`datahop/discv5`, branch `topdisc`** (Rust). `params.rs` lists every value of Table 46.9 for PR #338, plus local
  values such as `SEARCH_FILTER_LIMIT = 50_000`. Its test data include the message encodings that PR #338 publishes as
  test vectors.

The `master` branch of upstream go-ethereum (23 December 2026) has no TopDisc code. We saw no TopDisc pull request in
the upstream sigp/discv5 library, which removed its topic code in May 2023. A search of our clones of Nethermind, Besu,
Erigon and Reth of 23 December found no REGTOPIC or TopDisc code either. Erigon's documentation is
misleading here: it says that the flag `--discovery.v5` (also `--v5disc`) enables discv5 "for managed ENRs and topic
discovery". Its code has no topic discovery.

### 46.24.2 Against the ENR bitfields of the consensus layer

The consensus layer finds subnet peers today with bitfields in the record: `attnets` for attestation subnets,
`syncnets` for sync-committee subnets, and `cgc` for data-column custody (Chapter 18, Section 18.5.5). A node that
needs peers for subnet 17 runs random lookups and filters records whose `attnets` bit 17 is set. Table 46.13 compares
the two mechanisms. The comparison is our own, from the texts.

Table 46.13 - ENR bitfields and TopDisc for finding subnet peers

| | ENR bitfields | TopDisc |
|---|---|---|
| Where membership is stored | in the member's own signed record | in ads at registrars |
| Cost of a change | a new record, `seq` + 1, propagated by PING/PONG | a registration per registrar, repeated every 15 min anyway |
| Size limit | a share of the 300-byte record; 64 bits for 64 subnets | none per service; 4 bytes for the `ng` entry |
| Search for a rare property | random walk, about 1/p records per hit | lookup towards the service ID |
| Who can lie | only the member, about itself | registrars can withhold or choose ads; advertisers can flood |
| Privacy | anyone can read the bitfield of any record | anyone can query a service; ads list members |
| Deployment | mainnet since 2020 | specified, not deployed |

For 64 attestation subnets with hundreds of members each, bitfields work: a random record has a good chance of
matching. TopDisc pays off for properties that only a few nodes have, which is where random sampling is slowest:
"1/p records per hit" means 1,000 records for a property of 0.1 % of nodes. The consensus-layer specification itself
calls the bitfields temporary ("ENRs should ultimately not be used for this purpose", quoted in Chapter 18).

The set of bitfields will shrink. The fork Izar, which has no date, brings PQ Orbit (Section 31.6). Its
specification has one attestation subnet, to which every node subscribes, and removes the sync committees. So
`syncnets` leaves the node record, and `attnets` no longer tells one node from another. The custody of data columns
(`cgc`) is not affected. Until Izar, the comparison above holds as written.

As of 23 December 2026, our clones of the consensus specifications and of the network specifications contain no
reference to TopDisc outside the discv5 documents themselves. We found no proposal to use it for a particular Ethereum
service, beyond the Nethermind remark of Chapter 8 (Section 8.10.2) about a fork-ID topic.

## 46.25 Open pull requests and issues

Table 46.14 lists every open pull request in `ethereum/network-specs` that touches discv5 or TopDisc on 23 December
2026, and the open issues that this chapter uses. About 15 older issues on discv5 are open too, most of them design
discussions of 2019 to 2023. PRs #330 and #331 are listed because they were closed, not
merged, on 11 December 2026, and two small problems they addressed remain in the merged text.

Table 46.14 - Open and recently closed discv5 pull requests and issues (state of 23 December 2026)

| Number | Author | Opened | State | Subject | In this chapter |
|---|---|---|---|---|---|
| #227 | `fjl` | 2023-03-31 | open, draft, review required | discv5 v5.2: session packets, hole punching, topics removed | 46.10 |
| #231 | `emhane` | 2023-04-14 | open, no review state | text around NAT hole punching (on the v5.2 branch) | 46.10 |
| #273 (issue) | `MysticRyuujin` | 2026-07-06 | open | the ENR port range and the tolerance for a bad record in NODES are not specified | 46.3, 46.7.2 |
| #279 (issue) | `fjl` | 2026-08-18 | open | registrar should check the ENR endpoint against the packet source | 46.16.3 |
| #285 | `fselmo` | 2026-09-29 | open, review required | pins a dead link to the discv4 DNS lists | not treated |
| #294 (issue) | `fjl` | 2026-11-20 | open | post-quantum ENR and discv5 | 46.7.2, 46.9.5 |
| #312 | `tcoratger` | 2026-11-22 | open, review required | log distance as the bit length of the XOR | 46.4.1 |
| #313 | `tcoratger` | 2026-11-22 | open, review required | send the record when the challenge's `enr-seq` is zero | 46.6.1 |
| #330 | `tcoratger` | 2026-11-30 | closed 2026-12-11, not merged | name `id-signature-input` in the identity-specific section | below |
| #331 | `tcoratger` | 2026-11-30 | closed 2026-12-11, not merged | say that the masking key is the first 16 bytes of `dest-id` | below |
| #335 | `rorupuntou` | 2026-12-12 | open, review required | REGTOPIC ENR endpoint must match the source address and port | 46.16.3 |
| #337 | `rorupuntou` | 2026-12-12 | open, review required | 16-bit ENR ports; per-record NODES tolerance | 46.3, 46.7.2 |
| #338 | `srene` | 2026-12-13 | open, review required | TopDisc rewrite, `ng` entry, test vectors | 46.13 to 46.24 |

The two closed PRs point at small inconsistencies that remain in the merged theory document: it calls the signed
text `id-signature-input` in the handshake steps but `id-sig-input` in the section "Identity-Specific Cryptography in
the Handshake"; and the masking key `dest-id[:16]` is defined in the wire document only. Neither affects the bytes on
the wire.

Three conflicts between open proposals need a decision before any of them merges:

1. **Message types 0x07 and 0x08**: TopDisc (merged) against RELAYINIT and RELAYMSG (#227).
2. **The source check**: #335 checks address and port; #338 checks the address only.
3. **The REGTOPIC field order**: #338 swaps `ENR` and `ticket` relative to the merged text, under the same version
   number of the capability entry.

One pull request outside this repository belongs to the list: go-ethereum #36426, the implementation of #338
(Section 46.24.1).

## 46.26 Back to the problem

The chapter opened with three tasks. For implementing and debugging, Part A gave every field, every key-derivation
input and the specification's own vectors, and the experiment reproduces all of them byte for byte. For judging
attacks, the table rules, the IP limits and the handshake properties of Section 46.9 hold for discv5 as deployed. For
TopDisc, the answer is less settled. The merged design bounds registrar storage and makes flooding expensive, and a
peer-reviewed paper supports it. The text that would be implemented next, PR #338, changes the waiting-time
constants, the IP score, the search and the wire order of REGTOPIC. It has an open implementation in go-ethereum,
but no review yet. For following the
specification, Section 46.25 lists what is open on 23 December 2026.

The new problem is the one Section 46.9.5 named: every property in this chapter rests on secp256k1. Chapter 38 asks
what replaces the record signature and the handshake when that curve is no longer safe. Whatever replaces them must
also carry the four TopDisc messages.

## Summary

- discv5 v5.1 sends three kinds of packet. Each is a 16-byte masking IV, a header masked with AES-CTR under the
  first 16 bytes of the recipient's node ID, and (except WHOAREYOU) a message encrypted with AES-128-GCM whose
  associated data is the IV and the unmasked header. Packets are 63 to 1,280 bytes.
- Masking keeps fixed byte patterns off the wire; it hides nothing from an observer who knows the recipient's ID, who
  can read the sender's node ID, the packet kind and any record sent in a handshake.
- The handshake answers an unreadable first packet with a 63-byte WHOAREYOU challenge. The initiator derives
  `initiator-key` and `recipient-key` with ECDH against the recipient's static key and HKDF salted with the
  challenge, and signs the challenge, its ephemeral key and the recipient's ID. This gives replay protection without
  clocks and no amplification, but no forward secrecy.
- FINDNODE asks for log distances, so every returned record can be checked against the request; NODES splits answers
  over packets, at most 3 maximal records per packet. Request IDs stop replayed responses within a session.
- Tables hold 16 records per bucket, with IP limits of 2 per /24 per bucket and 10 per table in go-ethereum, liveness
  checks on their own schedule, and a rule never to relay a record whose liveness is unverified.
- TopDisc lets advertisers register ads at registrars chosen in every distance band of a service-centred table, and
  lets discoverers search from far to near. It avoids storing ads only at the nodes closest to the service ID, which
  an attacker could take with cheaply generated IDs.
- A registrar admits an ad after a waiting time that grows with cache occupancy, with the service's share of the
  cache and with the IP similarity of the advertiser. Tickets carry the time already waited, so the registrar keeps
  no state per pending request. Ads live 15 minutes in a cache of at most 1,000.
- The merged study and DISC-NG show that waiting-time admission imposes cost rather than excluding attackers: about
  36 % attacker share for a /24 attacker at four times the honest rate, about 80 % for an attacker with diverse
  addresses, and lookup eclipse rates below 0.5 % in DISC-NG's network simulations with 20 % to 50 % sybil nodes.
- Open PR #338 names the capability entry `ng`, fixes the service ID as SHA-256 of a string, divides the base
  of the waiting time by ten, sets `δ` = 5 s with a 10 s grace, doubles `K_register`, replaces the lookup with an
  adaptive search with mixing, and swaps two REGTOPIC fields. Our model finds that its IP score gives honest random
  addresses a substantial score.
- On 23 December 2026 no released client implements TopDisc; two research forks and an open go-ethereum pull request
  implement PR #338's version.

## Check yourself

1. A packet arrives with 70 bytes. Can it be a valid discv5 packet? What is the smallest ordinary message packet
   that carries an empty RLP list as its message?
2. Why is the masking key the recipient's node ID and not the sender's? What would break if it were the sender's?
3. The WHOAREYOU in a test vector carries `enr-seq` = 1, and the initiator's record has `seq` 1. How long is the
   handshake packet for a 24-byte encrypted PING, and why?
4. Change one byte of the `id-nonce` in a WHOAREYOU. Which values of step 3 of the handshake change, and why does
   this protect against replay?
5. An attacker records a complete handshake and the session that follows. A year later it steals the recipient's
   static private key. What can it decrypt, and what would it need to decrypt if it had stolen the initiator's key
   instead?
6. Node A sends FINDNODE, PING and TALKREQ to B at once, with no session, and receives one WHOAREYOU whose nonce
   matches the PING. What does A do with each of the three requests?
7. A responder returns a record whose log distance from the responder is 251 to a FINDNODE for `[254, 255, 253]`.
   What does go-ethereum do with this record, and with the other records in the same NODES message?
8. How many NODES packets does a FINDNODE answer of 16 records take if each record has 250 bytes? Use the 1,192
   bytes of Section 46.7.2 and assume an 8-byte request ID.
9. Why do TopDisc advertisers place ads in every bucket of the service table instead of only near the service ID?
   Give the attack that the alternative invites and its approximate cost.
10. Compute the merged waiting time for an ad of a new service (`c(s)` = 0) from an address with score 0.5, when the
    cache holds 200 ads. Then compute PR #338's value. Is the ad admitted at once under PR #338?
11. A registrar using PR #338 issued a ticket at `tinit = tmod = 5,000 s` with `twait = 60 s`. The advertiser retries
    at 5,068 s. What waiting time is credited? What if it retries at 5,080 s?
12. Why does a registrar need a lower bound on waiting times, and why can it not keep one bound per pending
    advertiser?
13. With 1,000 ads in the IP tree, which prefix lengths does PR #338 score? What does that mean for two addresses
    that share their first 10 bits but not their /24?
14. Under PR #338's adaptive search, the active bucket is 4, and bucket 4 has yield samples `[0, 2, 3]`. What is the
    next active bucket? What if the samples are `[16, 16]`?
15. Why does PR #338 mix results across registrars before releasing them, and what does mixing not prevent?
16. A merged implementation and a PR #338 implementation meet. Name three reasons why TopDisc fails between them.
17. When does TopDisc beat the ENR bitfields of the consensus layer, and when do the bitfields suffice?

### Answers

1. No. The minimum is 63 bytes (a WHOAREYOU), but a WHOAREYOU is exactly 63 bytes, and an ordinary packet needs
   16 + 23 + 32 = 71 bytes of headers before its message. An empty list is `c0`, so the plaintext is 2 bytes
   (type and `c0`), plus a 16-byte tag: 71 + 18 = 89 bytes. A 70-byte packet with flag 0 is too short to hold its
   authdata, and with flag 1 it is too long; it is invalid either way.
2. The recipient must unmask the header before it knows who sent it, because `src-id` is inside the header. Its own
   ID is the one key it is sure to know. With the sender's ID as key, the recipient would have to try the IDs of all
   possible senders.
3. 194 bytes: 16 + 23 + authdata 131 (32 + 1 + 1 + 64 + 33) + 24. The challenge's `enr-seq` equals A's current
   `seq`, so B has A's current record and A may omit it (Section 46.6.2).
4. `challenge-data` changes, so `prk`, `key-data`, both session keys, `id-signature-input` and the signature all
   change. An old handshake was made for an old `id-nonce`; B's current challenge differs, so the old signature does
   not verify and the old keys do not match (Section 46.6.2).
5. It can compute `secret = ecdh(eph-pubkey, B's static key)` from the recorded ephemeral public key, derive both
   keys and decrypt the whole session in both directions: no forward secrecy. With A's static key alone it can forge
   A's id-signature for new handshakes, but it cannot compute the old `secret`, which needs A's ephemeral key or B's
   static key.
6. It re-sends the PING as a handshake packet, because the nonce names it. FINDNODE and TALKREQ are considered lost
   (B could not decrypt them) and are re-sent after the session exists (Section 46.6.3).
7. `verifyResponseNode` rejects it ("does not match any requested distance") and skips it; the other valid records
   of the same message are kept. Only a record that fails RLP decoding or exceeds 300 bytes makes the whole message
   fail (Section 46.7.2).
8. Each record costs 250 bytes plus a little list overhead, so 4 records take about 1,000 bytes plus the request ID,
   `total` and headers, about 1,016 bytes, which fits in 1,192; 5 records take about 1,266, which does not. So 4 per
   packet and 16 / 4 = 4 packets. go-ethereum's 1,000-byte rule gives the same: 4 × 250 = 1,000 ≤ 1,000. This is our
   arithmetic.
9. Storing ads only at the closest nodes lets an attacker generate IDs closer to the service ID than any honest node
   and take over the service's ads. By Chapter 4's arithmetic, 16 IDs at depth 16 cost about 2.1 million hashes,
   about a minute on a laptop. Ads at many registrars in every band force the attacker to win admission at many
   unrelated registrars (Section 46.12.4).
10. Occupancy factor `1/0.8^10 = 1/0.10737 = 9.3132`. Merged: `900 × 9.3132 × (0 + 0.5 + 10^-7) = 4,190.9 s`. PR #338:
    `base = 0.1 × 900 × 9.3132 = 838.19 s`; IP component `0.5 × 838.19 = 419.1 s`; safety `0.00008 s`; total about
    419.1 s. That is above `W_min` = 1 s, so PR #338 issues a ticket for about 419 s; it is within the 1,350 s budget,
    so the advertiser waits.
11. `start = 5,060 s`. At 5,068 s the retry is late (`start + δ = 5,065 ≤ 5,068 < 5,075`), so it is credited with the
    scheduled wait, `start - tinit = 60 s`. At 5,080 s it is expired (`≥ 5,075`): a new attempt with `waited = 0`
    (Table 46.6).
12. Without a bound an advertiser could ask again and again, hoping for a shorter quote after the cache changes; the
    bound removes the incentive because a new quote cannot improve by more than the elapsed time. A registrar keeps
    no state per pending request by design (tickets carry it), so it keeps bounds only per service in the cache and
    per IP-tree vertex, which are bounded structures (Section 46.17.5).
13. `2^k ≤ 1,000` gives `k` = 1 to 9, so `D` = 9. Two addresses that share their first 10 bits share all scored
    prefixes, so the tree cannot tell them apart: they get the same score whether or not they share a /24.
14. Sorted `[0, 2, 3]`, `m = 3`: `lower = upper = 2`. Not full, not `≥ 8`, not zero; `ceil(log2(8/2)) = 2`, so
    `next = min(17, 4 + 2) = 6`. With `[16, 16]`: `lower = 16 ≥ F_return`, so `next = max(0, 4 - 1) = 3`, one bucket
    farther out.
15. A caller that stops after its first few results would otherwise depend on the first registrar that answered,
    which an attacker could fill with sybil ads; mixing releases results only after 10 registrars answered or 5 s
    passed, one per registrar per round. It does not enforce a minimum number of distinct registrars: if only one
    registrar answers, its results are released after 5 s anyway.
16. Any three of: a merged implementation that follows the entry file looks for `topic-discovery` while PR #338 uses
    `ng`, so neither puts the other in its service table; the REGTOPIC field order differs (`ENR, ticket` against
    `ticket, ENR`), so requests do not decode; service IDs may be derived differently; the merged side has no defined
    `δ`; the PR #338 side rejects records whose address differs from the packet source.
17. TopDisc pays off for rare properties, where a random walk needs about 1/p records per hit (1,000 records for
    0.1 % of nodes) and where the record has no room for another field. Bitfields suffice for a few common, stable
    properties, such as the 64 attestation subnets, where a random record often matches and the record stays the
    single signed source of truth (Section 46.24.2).

## Terms introduced

- **masking-iv** - the 16 random bytes at the start of every discv5 packet, used as the counter block of the header
  masking.
- **static header** - the fixed 23-byte start of a discv5 header: `"discv5"`, version, flag, nonce and
  `authdata-size`.
- **authdata** - the variable part of a discv5 header, whose layout depends on the packet's flag.
- **challenge-data** - the unmasked WHOAREYOU packet (IV, static header and authdata, 63 bytes), used as the HKDF salt
  and signed in the handshake.
- **id-signature** - the initiator's 64-byte signature over `"discovery v5 identity proof"`, the challenge-data, its
  ephemeral public key and the recipient's node ID.
- **GHASH** - the polynomial MAC inside AES-GCM, computed over the associated data and the ciphertext with a key
  derived from the AES key.
- **session cache** - a node's in-memory cache of discv5 session keys, keyed by node ID and IP address and port.
- **replacement cache** - a short list per k-bucket of recently seen nodes that did not fit, used to refill the
  bucket when an entry fails its liveness check.
- **session message packet** - a fourth discv5 packet kind (`flag = 3`) in the v5.2 draft, valid only inside an
  existing session and dropped instead of answered with WHOAREYOU.
- **service identifier** - the 32-byte identifier of a service in TopDisc, in the node ID space; in PR #338 the
  SHA-256 of a service string.
- **advertisement (ad)** - in TopDisc, the pair `[topic, ENR]` stating that the record's node takes part in a service.
- **service table** - a per-service table of registrars whose buckets are numbered by log distance from the service
  identifier instead of from the local node ID.
- **registration table / search table** - the two kinds of service table in PR #338, used by an advertiser to place
  ads and by a discoverer to choose registrars to query.
- **topic-distance** - the log distance from a service identifier to a node ID; it names a bucket of a service table.
- **auxiliary ENR** - a record returned in NODES with a TopDisc response to help the requester fill its service
  table; routing information, not a search result.
- **ad cache** - a registrar's bounded store of admitted ads, at most `C` entries, each expiring after `E`.
- **waiting time** - the time a registrar requires an advertiser to wait before admitting its ad, computed from
  occupancy, service share, IP similarity and a safety constant.
- **occupancy factor** - the term `1/(1 - c/C)^Pocc` of the waiting time, which grows as the ad cache fills; `Pocc`
  is the occupancy exponent.
- **safety constant** - the small constant `G` added in the waiting time so that no ad is admitted for free, even for
  a new service from a diverse address.
- **IP similarity score** - a number between 0 and 1 that measures how overrepresented an advertiser's address
  prefixes are among the addresses in a registrar's ad cache.
- **IP similarity tree** - the binary prefix tree of counters over the ad cache's addresses from which a registrar
  computes IP similarity scores.
- **waiting-time lower bound** - a value per service or per IP-tree vertex, decaying one second per second, below
  which a new quote's component may not fall.
- **registration window** - the interval `δ` after a ticket's waiting time in which a retry is credited; 5 s in PR
  #338, not fixed in the merged text.
- **late grace** - in PR #338, the 10 s after the registration window in which a retry is still credited with its
  scheduled wait.
- **adaptive search** - PR #338's lookup, which moves its active bucket by the number of ads registrars return.
- **active search bucket** - the bucket of the search table from which an adaptive search currently prefers
  registrars.
- **yield sample** - the number of ads in one complete TopDisc answer, recorded per bucket to steer the adaptive
  search.
- **result mixing** - releasing search results in rounds of one per registrar, after enough registrars answered, so
  that a caller does not depend on the first registrar.
- **relay rule** - PR #338's rule that a node does not pass a loopback or LAN address to a peer outside that network.
- **endpoint address** - in PR #338, the more global of the `ip` and `ip6` addresses of a record, used for /24 limits.
- **t90** - the time until a searcher has found 90 % of its service's providers, the speed measure of PR #338's
  simulations.

## Sources and further reading

Specifications (ethereum/network-specs, formerly ethereum/devp2p)

- The repository, read at commit `9a2eb4d` (11 December 2026; discovery files unchanged on 23 December) through
  `sources/_clones/devp2p`:
  https://github.com/ethereum/network-specs
- discv5 wire protocol, with the TopDisc messages:
  https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-wire.md
- discv5 theory, with TopDisc: https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-theory.md
- discv5 rationale: https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-rationale.md
- Wire test vectors: https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-wire-test-vectors.md
- Admission-control parameter rationale (PR #272):
  https://github.com/ethereum/network-specs/blob/master/discovery/discv5/admission_parameter_rationale.md
- ENR specification: https://github.com/ethereum/network-specs/blob/master/discovery/enr.md
- RFC 5869 (HKDF): https://www.rfc-editor.org/rfc/rfc5869

Pull requests and issues (read-only)

- PR #270, TopDisc spec (merged 2026-06-15): https://github.com/ethereum/network-specs/pull/270
- PR #272, admission parameter rationale (merged 2026-08-19): https://github.com/ethereum/network-specs/pull/272
- PR #271, HKDF-Extract argument order (merged 2026-06-08): https://github.com/ethereum/network-specs/pull/271
- PR #278, re-send the existing WHOAREYOU (merged 2026-08-17): https://github.com/ethereum/network-specs/pull/278
- PR #297, distance 0 in FINDNODE (merged 2026-12-11): https://github.com/ethereum/network-specs/pull/297
- PR #320, big-endian integers (merged 2026-12-11): https://github.com/ethereum/network-specs/pull/320
- PR #157, discv5 v5.1 (merged 2020-10-07): https://github.com/ethereum/network-specs/pull/157
- Open: PR #227 (v5.2) https://github.com/ethereum/network-specs/pull/227; PR #231 (NAT text)
  https://github.com/ethereum/network-specs/pull/231; PR #285 https://github.com/ethereum/network-specs/pull/285;
  PR #312 https://github.com/ethereum/network-specs/pull/312; PR #313
  https://github.com/ethereum/network-specs/pull/313; PR #335 https://github.com/ethereum/network-specs/pull/335;
  PR #337 https://github.com/ethereum/network-specs/pull/337; PR #338
  https://github.com/ethereum/network-specs/pull/338
- Closed unmerged: PR #330 https://github.com/ethereum/network-specs/pull/330; PR #331
  https://github.com/ethereum/network-specs/pull/331
- Issues: #279 (registration source check) https://github.com/ethereum/network-specs/issues/279; #294
  (post-quantum ENR and discv5, with crawl and handshake measurements in the comments)
  https://github.com/ethereum/network-specs/issues/294

Research

- M. Król, O. Ascigil, S. Rene, A. Sonnino, M. Pigaglio, R. Sadre, F. Lange, E. Rivière, "DISC-NG: Robust Service
  Discovery in the Ethereum Global Network", IEEE EuroS&P 2024, pp. 193-215.
  https://doi.org/10.1109/EuroSP60621.2024.00019; accepted version https://eprints.lancs.ac.uk/218598/3/main.pdf
  (landing page https://eprints.lancs.ac.uk/id/eprint/218598)
- The simulations and testbed runs that PR #338's rationale cites: https://github.com/datahop/topdisc-sim and
  https://github.com/datahop/topdisc-testbed (we read the figures as quoted in the PR, not the repositories in full)

Implementations

- go-ethereum, `p2p/discover` and `p2p/discover/v5wire`, read at commit `6fe8b63` (27 November 2026):
  https://github.com/ethereum/go-ethereum
- go-ethereum PR #36332 (address checks for handshake records, commit `42da9ad`):
  https://github.com/ethereum/go-ethereum/pull/36332
- go-ethereum PR #36426 (TopDisc, open): https://github.com/ethereum/go-ethereum/pull/36426
- The TopDisc forks, branch `topdisc`: https://github.com/datahop/go-ethereum and https://github.com/datahop/discv5
- sigp/discv5, the Rust library used by Lighthouse: https://github.com/sigp/discv5

Experiment

- `experiments/discv5/`: AES-128 with CTR and GCM, secp256k1 ECDH and RFC 6979 signing, the decoding and re-encoding
  of all discv5 wire test vectors, the TopDisc waiting-time functions, an IP similarity tree in two forms, a
  single-registrar model and a network model, and the decoding of PR #338's message vectors. Its README lists the
  commands, the model's simplifications and the results.
- Research notes for this chapter: `sources/notes/discv5-topic-discovery.md`; source excerpts in
  `sources/raw/discv5-topic-discovery/`.
