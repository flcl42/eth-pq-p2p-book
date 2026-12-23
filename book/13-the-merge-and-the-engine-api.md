# Chapter 13. The Merge and the Engine API

> **In one paragraph.** Since September 2022 every Ethereum node is two programs, and neither can follow the chain
> alone. The consensus client knows which block is canonical but cannot execute transactions; the execution client can
> execute them but no longer learns new blocks from its own network. This chapter explains the seam between them. It
> shows what the Merge moved from the execution-layer network to the consensus layer, what kind of interface the
> Engine API is, and which calls cross it, with their sizes, when the home node receives a block and when it proposes
> one. It ends with the failure modes of the seam and with the question of what one unified network would need.
> This closes Part II; Part III (Chapters 14-16) explains the consensus protocol that now drives the execution layer.

**You need:** Chapter 1 (the map), Chapter 10 (the `eth` protocol, in particular Section 10.8), Chapter 11 (the
transaction pool). **You will meet again:** Chapter 16 (when each call happens in the slot, and how Glamsterdam changes
it), Chapter 22 (sync on the consensus layer), Chapter 23 (blob data and `getBlobs`), Chapter 32 (ethp2p and the wish
for one network), Chapter 38 (two handshakes to migrate).

## 13.1 Two halves of one decision

Bob runs the home node in Lisbon. At about t = 1.8 s of slot N, a new beacon block arrives at his consensus client on
the gossip topic `beacon_block`. Inside it is an **execution payload**: the list of transactions, the new state root,
the gas used, and the other fields that a proof-of-work block header used to carry. Bob's validator must vote by
t = 4 s, and it may vote for this block only if the block is valid.

Look at what each of Bob's two programs knows at this moment.

The **consensus client** knows the proposer's signature, the votes that point to the parent, and the fork choice. It
can say "this block extends the chain I consider canonical". But it has no account state and no virtual machine. It
cannot say whether the 300 transactions in the payload are valid or whether the state root in the payload is correct.

The **execution client** has the state and the virtual machine. It can run the transactions and compare the result
with the state root. But it cannot say whether the payload belongs to the canonical chain. It does not see the
proposer's signature or the votes. And since the Merge its own peers do not send it new blocks at all (Chapter 10).

Each program holds half of one decision. So the two halves must talk, many times per slot, inside a deadline.

What is the simplest arrangement? Two ideas come to mind, and both fail.

**Naive idea 1: let the execution client keep its old job.** Before the Merge, the execution client learned new blocks
from its devp2p peers through `NewBlock` and decided the head by total difficulty. Keep that, and let the consensus
client only confirm. This fails because the execution network can no longer judge blocks. A proof-of-stake block is
valid only if the right validator signed it and the fork choice prefers it, and none of that information exists on
devp2p. A node that forwarded blocks on devp2p would forward blocks that it cannot check, which turns every peer into
an amplifier for invalid data. EIP-3675 says it directly: block gossip on `eth` "will become unsafe".

**Naive idea 2: merge the two programs into one.** One process with the state, the virtual machine, the beacon state
and the fork choice could decide everything internally. This is a good design on paper, and some teams ship such
binaries today. But in 2022 it meant rewriting either five execution clients or six consensus clients before the most
dangerous upgrade in Ethereum's history, and choosing which network survives. Section 13.2 shows why the Merge did not
do this, and Section 13.8 returns to the question.

The real design sits between the two ideas. The two programs stay separate, each on its own network. The consensus
client becomes the driver; the execution client becomes an **execution engine**, a program that executes and builds
payloads only when it is told to. The **Engine API** is the set of calls through which the driver tells it.

## 13.2 What the Merge moved

### 13.2.1 Before and after

Before 15 September 2022 the execution client was a complete node. It found peers with discv4, connected over RLPx,
received blocks and transactions through `eth`, checked the proof-of-work seal, chose the heaviest chain by total
difficulty, and, on a mining node, built blocks for the miner. The beacon chain had run beside it since 1 December 2020,
on its own libp2p network, with no effect on the execution chain.

The Merge (EIP-3675, "Upgrade consensus to Proof-of-Stake") joined the two. The switch was not set at a block number but
at a quantity of work: the first proof-of-work block whose total difficulty reached `TERMINAL_TOTAL_DIFFICULTY`, set
for mainnet to 58,750,000,000,000,000,000,000, was the last one. The EIP explains why: with a fixed block number, "an
attacker may use a minority of hash power to build a malicious chain fork that would satisfy the block height
requirement", and the first proof-of-stake block could then be built on the attacker's fork. Total difficulty cannot be
reached cheaply on a minority fork.

Table 13.1 lists what each layer does for the chain, before and after.

Table 13.1 - Who does what for the execution chain, before and after the Merge

| Job | Before the Merge (proof-of-work) | After the Merge (since 15 September 2022) |
|---|---|---|
| Spread new blocks | execution client, `NewBlock (0x07)` and `NewBlockHashes (0x01)` on `eth` | consensus client, the payload inside the beacon block on gossip topic `beacon_block` |
| Decide the head | execution client, heaviest chain by total difficulty | consensus client (LMD-GHOST and Casper FFG); the execution client follows `engine_forkchoiceUpdated` |
| Validate a block | execution client: seal, header rules, execution | consensus client: signature, slot, consensus rules; execution client: header rules and execution, through `engine_newPayload` |
| Build a block | execution client of a miner | execution client, when the consensus client asks (`payloadAttributes`), or an outside builder |
| Spread transactions and blob transactions | execution client, `eth` | unchanged |
| Serve history and state for sync | execution client, `eth` and `snap` | unchanged on the wire; the consensus client tells the execution client which head to sync to |
| Find peers | execution client, discv4 (later also discv5) | unchanged; the consensus client runs its own discv5 |

Three rows changed owner. Four rows stayed where they were. That ratio is the whole idea of the Merge.

### 13.2.2 The rules that EIP-3675 wrote for the execution side

EIP-3675 is short about the network. It contains three rules for devp2p and one sentence that protects everything
else:

- A node "**SHOULD NOT** send" `NewBlockHashes (0x01)` or `NewBlock (0x07)` for descendants of a terminal proof-of-work
  block.
- From the first finalized block on, it "**MUST** discard" these messages when they arrive; from the next finalized
  block on, it "**MUST** remove the handlers"; peers that keep sending them "**SHOULD** be disconnected".
- "The logic of message handlers that are not affected by this section **MUST** remain unchanged."

Chapter 10 (Section 10.8) tells what happened to the two message codes afterwards: no new `eth` version, codes still
assigned in eth/72. Here the last rule matters more. Transactions, headers, bodies, receipts and state kept flowing on
devp2p exactly as before. The execution-layer network lost one task and kept all others.

The second change is in the fork choice, and it is stricter than it looks. From the first `POS_FORKCHOICE_UPDATED` event
(the EIP's abstract name for what the Engine API calls `engine_forkchoiceUpdated`), the execution client must take its
head only from the consensus client: "'Optimistic' updates to the head **MUST NOT** be made. That is -- if a new
block is processed on top of the current head block, this new block becomes the new head if and only if an
accompanying `POS_FORKCHOICE_UPDATED` event occurs."

> **Common mistake.** "The execution client imports a valid block, so the block becomes its head." No. After the Merge
> an execution client may validate and store a payload and still not move its head. The head moves only when the
> consensus client says so. This is why a user who asks the execution client's JSON-RPC for `latest` sees the block
> the consensus client chose, not the last block that was executed.

The third change concerns history. EIP-3675's security section notes that under proof-of-stake "historical blocks
beyond weak subjectivity checkpoint are no longer a requisite for determining the canonical blockchain". This sentence
opened the road to history expiry on the execution network (Chapter 12).

> **Design decision: keep the execution clients and their network, and add an engine interface**
>
> - **The question.** In 2021-2022, how should the running proof-of-work chain, with five execution clients and a
>   devp2p network of thousands of nodes, be joined to the beacon chain, which had its own clients and its own libp2p
>   network since December 2020?
> - **The options.** (a) One integrated client per team and one network that carries everything. (b) Keep both client
>   families and both networks; turn the execution client into an engine driven by the consensus client through a new
>   local interface. (c) Keep both client families but carry the consensus messages on devp2p, as new `eth` messages,
>   and retire the libp2p network. (d) The opposite of (c): move transactions and sync onto libp2p and retire devp2p.
> - **The choice and the reason.** Option (b). The EIP's rationale names the goal: "a minimal requisite set of consensus
>   and client software modifications to safely replace the existing proof-of-work consensus algorithm", designed "to
>   minimize the complexity of hot-swapping the live consensus", with "both the safety of the operation and time to
>   production" in mind. The beacon chain had run "without failure" since December 2020 (EIP-3675, Motivation), so its
>   network was proven. The execution clients held years of tuned code for state, sync, the transaction pool and the
>   user-facing JSON-RPC. Option (b) changed the execution network by one rule (stop gossiping blocks) and added one
>   interface. Every other part of both stacks kept working, and every pair of execution and consensus client could be
>   tested against one written interface.
> - **If we had chosen differently.** (a) would have required each team to write the other half, or new teams to merge.
>   That is ten or more large rewrites before the Merge, and the client diversity of Chapter 1 would have shrunk to the
>   few teams able to do both. In exchange, today's node would have one identity, one discovery table, one set of
>   peers, one handshake to make post-quantum, and no interface whose bugs can stop a validator. (c) would have put
>   the attestation flood (about 24,600 votes per slot today, Chapter 1) on a transport without topics, subnets or
>   peer scoring, and would have thrown away two years of running beacon network. (d) would have forced every
>   execution client to adopt libp2p at the same moment as the consensus change; the risk of the Merge would have
>   doubled. The cost of (b) is paid every day: two networks of different machines (8,115 consensus-layer and 9,546
>   execution-layer nodes counted on 17 November 2026), blob data that is announced on one network and needed on the
>   other (Section 13.6), and every transport change made twice (Section 13.9).
> - **Status.** Mainnet since the Merge, 15 September 2022. Unification is on the strawmap for L* (Section 13.8).

## 13.3 What kind of interface the Engine API is

### 13.3.1 Not a network protocol

The word "API" hides how different the Engine API is from everything else in Part II. devp2p connects strangers. Its
protocols must handle discovery, untrusted peers, spam, eclipse attacks and peers that speak older versions. The Engine
API connects two programs of **one operator**, normally on one machine. There is no discovery: the consensus client is
configured with a URL. There are no peers to score: there is exactly one counterpart. There is no gossip, no relaying
and no Sybil problem.

Trust follows from this. The consensus client believes the execution client's verdict "valid" without proof. The
execution client follows the consensus client's head without question. A discussion in the client developers' interop
channel in November 2021 put the attitude in one phrase: checks on the execution side are "sanity checks on input
validations from the trusted CL". If one of the two programs lies, the node is broken, and no protocol rule can repair
it. This is acceptable only because both programs belong to the same person.

Table 13.2 compares the Engine API with the two peer-to-peer stacks of the node.

Table 13.2 - The Engine API next to the two peer-to-peer stacks

| Property | devp2p (`eth`) | libp2p (consensus layer) | Engine API |
|---|---|---|---|
| Who talks | strangers, about 50 peers | strangers, about 100 peers | two programs of one operator |
| How the counterpart is found | discv4, discv5, DNS lists | discv5 | a configured URL, default port 8551 |
| Transport | RLPx over TCP | TCP with Noise, or QUIC | HTTP (or WebSocket, or IPC) |
| Authentication | secp256k1 node keys, ECIES handshake | secp256k1 keys, Noise or TLS 1.3 | HMAC-SHA256 token (JWT), shared 32-byte secret |
| Confidentiality | yes (AES-CTR) | yes | no (plain HTTP) |
| Encoding | RLP with Snappy | SSZ with Snappy | JSON-RPC, every byte as hexadecimal text |
| Pattern | request/response and announcements | gossip and request/response | remote procedure calls, always started by the consensus client |
| Version negotiation | capabilities in `Hello` | multistream-select, fork digest in topics | one version number per method (`V1` to `V6`), `engine_exchangeCapabilities` |

The last column is the subject of this section.

### 13.3.2 The wire: JSON-RPC over HTTP, with a token

The execution client "**MUST** expose Engine API at a port independent from JSON-RPC API". The default port is 8551,
and the methods live in the `engine` namespace (`execution-apis/src/engine/common.md`). Each call is a JSON-RPC 2.0
request in an HTTP POST. On the same port the execution client must also serve a short list of `eth` methods
(`eth_blockNumber`, `eth_call`, `eth_chainId`, `eth_getCode`, `eth_getBlockByHash`, `eth_getBlockByNumber`,
`eth_getLogs`, `eth_sendRawTransaction`, `eth_syncing`), so that the consensus client can read state and logs over the
same connection.

Every HTTP request carries a **JSON Web Token (JWT)**: a short text that says when it was made and is signed with a
shared secret (`authentication.md`). The rules are few:

- The algorithm is `HS256`, which is HMAC with SHA-256. The execution client "**MUST** reject the `alg` `none`".
- The secret is a 256-bit key, stored hex-encoded in a file. Clients accept a `jwt-secret` path; if none is given,
  the execution client "**SHOULD** generate such a token" and store it as `jwt.hex`, so the operator can give the same
  file to the consensus client.
- The only required claim is `iat`, the time of issue. The execution client "**SHOULD** only accept `iat` timestamps
  which are within +-60 seconds from the current time".
- Over HTTP, every request is authenticated. Over WebSocket, only the opening handshake is. Over IPC (a local socket
  file), nothing is, because a process that can open the socket "is already sufficiently permissioned".

> **Example.** One `forkchoiceUpdated` call as it leaves Bob's consensus client (hashes shortened to keep the lines
> short; on the wire each is 66 characters, `0x` plus 64 hexadecimal digits):
>
> ```text
> POST / HTTP/1.1
> Host: 127.0.0.1:8551
> Content-Type: application/json
> Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
>                eyJpYXQiOjE3NjM1MDAwMDB9.A1b5VZQUGHvJrn30UbIXj2t5Gc2V4As1c1INcKGtOpg
>
> {"jsonrpc":"2.0","id":7,"method":"engine_forkchoiceUpdatedV3",
>  "params":[{"headBlockHash":"0x3b8f...","safeBlockHash":"0x91c0...",
>             "finalizedBlockHash":"0x5e2a..."}, null]}
> ```
>
> The token has three base64url parts. The first, 36 characters, encodes `{"alg":"HS256","typ":"JWT"}`. The second,
> 24 characters, encodes `{"iat":1763500000}`. The third, 43 characters, is the 32-byte HMAC over the first two. In
> total 105 characters, sent with every call. The second parameter is `null` because Bob is not asking for a block to
> be built.

What does the token protect against? The specification lists two threats: an "RPC port exposed towards the internet"
and an "RPC port exposed towards the browser, allowing malicious webpages to submit messages". The second is the
subtle one. A web page in the operator's browser can send HTTP requests to `127.0.0.1`; without a secret it could
call `engine_forkchoiceUpdated` and move the node's head. The specification is equally clear about what the token does
not do: it is "_not_ designed to" stop an attacker who can read the traffic from reading it, or from "performing
replay-attacks of earlier messages". A sniffed token stays usable for the 60-second window. On one machine this does not
matter. Across a network, the operator must add a secure channel.

> **Design decision: an authenticated local RPC between the two clients**
>
> - **The question.** In 2021-2022, how should the consensus client and the execution client of one node exchange
>   payloads, verdicts and head updates?
> - **The options.** (a) In one process, by function calls (an integrated binary). (b) Over a peer-to-peer link, for
>   example a libp2p connection with node keys. (c) JSON-RPC over HTTP, which every execution client already served
>   to users, on a separate port with a shared-secret token. (d) A binary RPC with a dense encoding from the start.
>   (e) IPC only, with no network socket at all.
> - **The choice and the reason.** (c), with WebSocket and IPC as permitted variants. Every execution client had a
>   mature JSON-RPC server, and every consensus client already spoke JSON-RPC to an execution node, because before the
>   Merge it read deposit logs from one. A text protocol can be tested with `curl`, which mattered during a year of
>   interop devnets between many client pairs. Separate processes keep client diversity: any consensus client
>   can drive any execution client. Authentication came late. JWT entered with the Kiln specification v2, and the
>   first JWT link between a consensus client and an execution client was reported working in the interop channel on
>   17 February 2022, seven months before the Merge. HMAC was chosen because "an EL does not need to be provisioned
>   with individual keys for each consensus layer client" (`authentication.md`).
> - **If we had chosen differently.** (a) removes the serialisation cost and the failure modes of Section 13.7, but
>   ties one consensus client to one execution client inside one team's code. (b) would bring node keys, a handshake
>   and encryption to a link that has one trusted counterpart: complexity with no gain on one machine, though it would
>   give remote setups confidentiality for free. (d) would have saved a factor of two in bytes on every payload from
>   day one (Section 13.7.5); in 2022 payloads were small and blobs did not exist, so the saving looked minor. (e)
>   would have excluded the common setup with the two clients in separate containers or on two machines. The costs of
>   (c): hexadecimal text doubles every byte, the token gives no confidentiality and no protection against replay, and
>   a shared HMAC key means that several consensus clients that use one execution client "will be able to ...
>   impersonate each other".
> - **Status.** Mainnet since the Merge (2022-09-15). A binary transport is a draft (Section 13.7.5).

### 13.3.3 Versions, capabilities and timeouts

The Engine API has no version as a whole. Each method and each structure has its own number, and the number "**MUST**
be incremented by one" whenever its parameters, response, behaviour or fields change (`common.md`, "Versioning"). Most
forks therefore add a new version of the three central methods. Each version accepts payloads of its own forks only;
called with a payload of another fork, it returns error `-38005: Unsupported fork`.

Table 13.3 lists the methods by fork. The status column follows the book's labels.

Table 13.3 - Engine API methods by fork (execution-apis, December 2026)

| Fork (EL name) | New or changed methods | What changed | Status |
|---|---|---|---|
| Paris (the Merge) | `newPayloadV1`, `forkchoiceUpdatedV1`, `getPayloadV1`, `exchangeTransitionConfigurationV1` | the base set; the last one checked that both clients agreed on the terminal total difficulty, polled every 60 s | Mainnet 2022-09-15; transition check deprecated in Cancun |
| Shanghai | V2 of the three; `getPayloadBodiesByHashV1`, `getPayloadBodiesByRangeV1` | withdrawals in the payload; the consensus client can fetch payload bodies (at least 32 per call) | Mainnet since April 2023 |
| Cancun | `newPayloadV3`, `forkchoiceUpdatedV3`, `getPayloadV3`, `getBlobsV1` | blob versioned hashes and parent beacon block root; `getPayload` returns a `blobsBundle`; blobs from the pool | Mainnet since 2024-03-13 (`getBlobsV1` added after Cancun, 2024) |
| Prague | `newPayloadV4`, `getPayloadV4` | `executionRequests`: requests triggered on the execution layer for the consensus layer (EIP-7685) | Mainnet since 2025-05-07 |
| Osaka | `getPayloadV5`, `getBlobsV2`, `getBlobsV3` | 128 cell proofs per blob for PeerDAS; `getBlobsV2` all-or-nothing, `getBlobsV3` partial; `newPayloadV4` and `forkchoiceUpdatedV3` continue | Mainnet since 2025-12-03 (V3 specified, partly implemented) |
| Amsterdam | `newPayloadV5`, `getPayloadV6`, `forkchoiceUpdatedV4`, `getBlobsV4`, `getPayloadBodiesBy...V2` | block access list and slot number in the payload; `slotNumber` and `targetGasLimit` in the payload attributes, `custodyColumns` in the fork-choice call; cells instead of blobs | Scheduled: mainnet 2027-01-26; on Sepolia since 2026-10-06 and Hoodi since 2026-12-15 |
| Bogota | `newPayloadV6`, `forkchoiceUpdatedV5`, `getInclusionListV1` | inclusion lists (FOCIL) | Specified (draft), with no fork: FOCIL was declined for Hegotá on 2026-12-10 |
| all forks | `engine_exchangeCapabilities`, `engine_getClientVersionV1` | list of supported methods; client name and version for diversity statistics | Mainnet |

Two mechanisms keep the pair in step. With `engine_exchangeCapabilities`, the consensus client sends the names of the
methods it supports and the execution client answers with its own list. Unlike the devp2p `Hello`, nothing is
negotiated: each side only learns what the other can do.

The second mechanism is the **timeout**. Most methods carry one, and the rule is unusual: "Consensus Layer client
software **MUST** wait for a specified `timeout` before aborting the call", and "**MAY** wait for response longer". A
timeout is a promise of patience by the caller, not a deadline for the callee. Table 13.4 lists the values.

Table 13.4 - Engine API timeouts (execution-apis, December 2026)

| Method | Timeout | Note |
|---|---|---|
| `engine_newPayloadV1` to `V4` | 8 s | V4 is the mainnet version (Prague and Osaka) |
| `engine_newPayloadV5`, `V6` | 6 s | Amsterdam and Bogota, after ePBS gives execution its own window (Chapter 16) |
| `engine_forkchoiceUpdatedV1` to `V5` | 8 s | |
| `engine_getPayload` (all versions) | none | "served immediately"; must return the best payload so far "and **MUST NOT** delay the response"; the timeout definition was removed in October 2026 (execution-apis PR #958) |
| `engine_getBlobsV1` to `V4` | 1 s | |
| `engine_getInclusionListV1` | 1 s | Bogota draft |
| `engine_getPayloadBodiesBy...` | 10 s | Shanghai and Amsterdam versions |
| `engine_exchangeCapabilities`, `engine_getClientVersionV1` | 1 s | |

Keep the 8 s of `newPayload` in mind. On today's mainnet, Bob must vote by 4 s. Section 13.4 shows what that means.

## 13.4 One slot at the seam: Bob receives a block

We now follow slot N on mainnet (Fulu/Osaka, since 3 December 2025) at the resolution of single calls. Bob is not the
proposer. His validator is one of the about 24,600 that attest in this slot. The block of slot N carries 21 blobs, the
maximum since 7 January 2026 (`BLOB_SCHEDULE` in the mainnet configuration). Figure 13.1 shows the calls. Times after
1.8 s are schematic: they depend on the hardware and on the block.

Figure 13.1 - Bob receives block N (Fulu, mainnet)

```mermaid
sequenceDiagram
    participant C as consensus client<br/>(libp2p gossip)
    participant E as execution client<br/>(devp2p, pool)
    Note over C: t = 1.8 s: block N arrives,<br/>gossip checks, forwarded<br/>to mesh peers
    C->>E: getBlobsV2(21 versioned hashes)<br/>about 1.5 KB
    E-->>C: 21 × {blob, 128 proofs} or null<br/>about 5.8 MB (timeout 1 s)
    Note over C: if all present: build and<br/>publish own columns
    Note over C: state transition of block N
    C->>E: newPayloadV4(payload, hashes,<br/>parentBeaconBlockRoot, requests)<br/>a few hundred KB
    Note over E: executes the block
    E-->>C: {status: VALID, latestValidHash}<br/>about 200 B (timeout 8 s)
    Note over C: columns available?<br/>fork choice
    C->>E: forkchoiceUpdatedV3(state, null)<br/>300-600 B
    E-->>C: {VALID, payloadId: null}<br/>about 200 B
    Note over C: t < 4.0 s: attestation<br/>for block N published
```

Time runs from top to bottom. Each solid arrow is a call and each dashed arrow its answer, with the size of the
message; the answers of `getBlobsV2` and `newPayloadV4` also show the timeout of their call.

**Step 1: gossip checks, before any call.** The consensus client checks the block as Chapter 19 describes: slot,
proposer, signature. For the payload it checks only that `execution_payload.timestamp` matches the slot and that the
parent's payload was not found invalid (`specs/bellatrix/p2p-interface.md`). It does not wait for the execution client
before it forwards the block. Execution takes far longer than a signature check, and a block that waited for execution
at every hop would lose that time again at each of about seven hops. The price is that a block with an invalid payload
can travel through the whole mesh. Only the validator chosen for the slot can sign such a block, so the attacker is
known and limited to its own slots; the specification calls this denial-of-service risk "tolerable" (Section 13.7.1).

**Step 2: blobs from the pool.** The block lists 21 KZG commitments. Bob's consensus client converts them to versioned
hashes and asks its own execution client whether its pool already holds the blobs. The request is 21 × 32 = 672 bytes
of hashes, about 1.5 KB as JSON text. The answer, if all 21 blobs are there, is 21 objects of one 131,072-byte blob and
128 cell proofs of 48 bytes each: 21 × (131,072 + 6,144) = 2,881,536 bytes, about 2.9 MB, or about 5.8 MB as
hexadecimal text. If even one blob is missing, `getBlobsV2` answers `null` for the whole request. With the blobs in
hand, the consensus client computes the columns itself and publishes those of its own subnets, without waiting for the
proposer's copy. Chapter 23 explains this "distributed blob publishing" and its numbers; Section 13.6 looks at what it
means for the seam.

**Step 3: execution.** During the beacon state transition, the consensus specification calls
`verify_and_notify_new_payload`, which becomes one `engine_newPayloadV4` call with four parameters:

- `executionPayload`: an `ExecutionPayloadV3`, with 17 fields from `parentHash` to `excessBlobGas`, including all
  transactions as opaque byte strings and up to 16 withdrawals (`MAX_WITHDRAWALS_PER_PAYLOAD`);
- `expectedBlobVersionedHashes`: the 21 hashes from the beacon block, which the execution client must compare with the
  hashes inside the blob transactions of the payload;
- `parentBeaconBlockRoot`: the 32-byte root of the parent beacon block;
- `executionRequests`: the requests that transactions on the execution layer triggered for the consensus layer, as
  typed byte strings (EIP-7685), which the execution client must fold into the `blockHash` check.

Before it executes anything, the execution client checks that every transaction is non-empty and that `blockHash`
equals `Keccak256(RLP(ExecutionBlockHeader))` of the header rebuilt from the payload fields. It "**MUST** run this
validation in all cases even if this branch or any other branches of the block tree are in an active sync process".
Then it executes. The answer is a `PayloadStatusV1`: a `status`, the `latestValidHash`, and an optional
`validationError` text. The status has five possible values (Table 13.5).

Table 13.5 - The answers of `engine_newPayload` (`paris.md`, "Payload validation")

| Status | Meaning | What the consensus client does |
|---|---|---|
| `VALID` | executed and valid; `latestValidHash` = the payload's own hash | imports the block as fully verified |
| `INVALID` | executed and invalid; `latestValidHash` = the last valid ancestor | rejects the block and its descendants |
| `SYNCING` | data needed for validation is missing (for example the parent state) | may import the block optimistically (Section 13.7.1) |
| `ACCEPTED` | hash and ancestry are fine, but the payload is on a side branch and was not executed | the same as `SYNCING` |
| `INVALID_BLOCK_HASH` | the `blockHash` check failed (V1 only; later versions answer `INVALID`) | rejects the block |

How big is the request? The payload's Snappy-compressed size averages 79.0 KiB at the 60M gas limit (October 2026,
Chapter 16). Uncompressed it is larger, and JSON text doubles every byte, so a typical call is a few hundred kilobytes.
The sources give no mainnet measurement of the JSON size. On a test network with high load, an engineer measured
`newPayload` requests of 1.4 KB to 92 KB as JSON, and estimated about 200-400 KB in a binary encoding for a mainnet
block of about 1,500 transactions (ethresear.ch topic 24324, March 2026). The answer is about 200 bytes.

**Step 4: data availability and fork choice.** The block can enter the fork choice only when its payload is valid and
its sampled columns are available (Chapter 23). Then the consensus client runs LMD-GHOST, finds that block N is the
new head, and tells its execution client with `engine_forkchoiceUpdatedV3`. The first parameter is a
`ForkchoiceStateV1` of three 32-byte hashes: `headBlockHash`, `safeBlockHash` (the head of the chain that is safe
"under certain synchrony and honesty assumptions") and `finalizedBlockHash`. The second parameter is `null`, because
Bob does not propose in slot N+1. The request is 300-600 bytes of JSON, the answer about 200 bytes (same measurement).

The execution client applies the update atomically. Block N becomes `latest` for every application that reads the
node's JSON-RPC. The transactions of block N leave the pool, and the pool re-checks the remaining transactions against
the new state (Chapter 11). The head that the execution client reports to its devp2p peers moves too. The order
matters: the consensus client "**MUST** respect the order of the corresponding fork choice update events", and the
execution client "**MUST** process `engine_forkchoiceUpdated` method calls in the same order as they have been
received" (`common.md`, "Message ordering"). Two head updates that overtook each other would leave the execution layer
on an old head.

> **Example.** What crossed Bob's seam in slot N? About 5.8 MB of blobs (if the pool had them all), a few hundred
> kilobytes of payload, and less than 1 KB of head update. That is about 6 MB of local traffic for one block whose
> execution part is about 79 KiB on the network after Snappy compression (the mean execution block, not the whole
> beacon block), plus the columns of Bob's own subnets. On a loopback
> interface the bytes cost nothing. The cost is in encoding and decoding text (Section 13.7.5).

> **Example.** How much time does the seam have? The median node sees the block at about 1.8 s (Chapter 1). The vote
> is due at 4 s. So the state transition, `getBlobsV2`, `newPayloadV4`, the column check and `forkchoiceUpdatedV3` share
> about 2.2 s. The `newPayload` timeout is 8 s, almost four times as long. The timeout does not protect the vote; it
> only stops the consensus client from giving up too early on a slow but healthy execution client. If `newPayload` is
> still running at 4 s, Bob's head is still block N-1, and he votes for it. A slow execution client therefore never
> shows up as an error. It shows up as votes for the wrong head and lower rewards.

## 13.5 One slot at the seam: Bob proposes a block

Now Bob is the proposer of slot N+1. Proposing uses the same three methods, in a different order, and adds the
largest object that crosses the seam.

Figure 13.2 - Bob proposes block N+1 (Fulu, local building)

```mermaid
sequenceDiagram
    participant C as consensus client
    participant E as execution client
    Note over C,E: slot N
    Note over C: block N imported<br/>(Figure 13.1)
    C->>E: forkchoiceUpdatedV3(state, PayloadAttributesV3)<br/>a few KB
    Note over E: starts a build
    E-->>C: {VALID, payloadId}<br/>8-byte id
    Note over C: head changes? call again
    Note over E: empty payload first,<br/>then refilled from the pool
    Note over C,E: slot N+1, t = 0 s
    C->>E: getPayloadV5(payloadId)<br/>about 100 B
    E-->>C: payload, blockValue, blobsBundle,<br/>executionRequests, shouldOverrideBuilder
    Note over C,E: the answer with 21 blobs: about<br/>2.9 MB raw, 5.8 MB as JSON
    Note over C: validator client signs,<br/>block goes to beacon_block
    Note over C: 128 column sidecars<br/>computed and published
    C->>E: newPayloadV4(own payload)
    E-->>C: VALID
    C->>E: forkchoiceUpdatedV3(head N+1)
```

The upper part happens in slot N, the lower part from t = 0 of slot N+1. As in Figure 13.1, solid arrows are calls
and dashed arrows are answers.

**Step 1: start the build in slot N.** As soon as Bob's consensus client knows the parent of its future block, it
calls `engine_forkchoiceUpdatedV3` with a second parameter that is not `null`: a `PayloadAttributesV3` with five
fields.

- `timestamp`: the start time of slot N+1;
- `prevRandao`: 32 bytes of beacon-chain randomness for the new payload;
- `suggestedFeeRecipient`: the 20-byte address that should receive the fees;
- `withdrawals`: up to 16 validator withdrawals that the beacon state requires in this block;
- `parentBeaconBlockRoot`: 32 bytes.

With 16 withdrawals as JSON objects, the request is a few kilobytes. The execution client first applies the head update
and only then looks at the attributes. If they are valid, it starts a **payload build process** and returns its
identifier, `payloadId`, 8 bytes. The specification describes the build: the execution client "**SHOULD** build the
initial version of the payload which has an empty transaction set", then keeps "the transaction set up-to-date with the
state of local mempool", and stops when `getPayload` is called or 12 s after `timestamp` (`paris.md`, "Payload
building"). The validator guide recommends calling "as soon as input parameters become known", and again whenever they
change (`specs/bellatrix/validator.md`). If a late block changes the head, Bob's consensus client calls again with new
attributes, and the execution client starts a new build with a new identifier.

**Step 2: fetch at t = 0.** At the start of slot N+1 the consensus client calls `engine_getPayloadV5(payloadId)`. The
execution client "**MUST** return the most recent version of the payload" and "**MUST NOT** delay the response to
continue the build process". The answer has five parts:

- `executionPayload`, the same structure that other nodes will receive in `newPayload`;
- `blockValue`, the fees that the fee recipient would earn, in wei;
- `blobsBundle`, a `BlobsBundleV2`: the commitments (48 bytes each), the blobs (131,072 bytes each) and 128 cell
  proofs per blob (48 bytes each);
- `executionRequests`;
- `shouldOverrideBuilder`, a hint from the execution client to use this local payload instead of one from an outside
  builder.

This is the largest object on the seam. With 21 blobs, the bundle alone is 21 × (48 + 131,072 + 128 × 48) = 2,882,544
bytes, about 2.9 MB, and about 5.8 MB as text, before the payload is added. The benchmark of Section 13.7.5 confirms
the arithmetic: at 24 blobs it measured about 3.3 MB in binary form, and the formula gives 24 × 137,264 = 3,294,336
bytes.

**Step 3: decide, sign, publish.** Most proposers also run MEV-Boost (Chapter 16). In parallel with `getPayload`, the
consensus client asks the relays for a header and compares the builder's bid with the local `blockValue`. The
`shouldOverrideBuilder` flag lets the execution client argue for the local payload; the specification leaves its
heuristics open and says that without one the flag "**SHOULD** be set to `false`". Then the validator client signs the
block, and the consensus client publishes it on `beacon_block`. With a local block, the consensus client also computes
the cells of every blob and publishes the 128 column sidecars. The execution client supplied the cell proofs, because
since Osaka the sender of a blob transaction computes them (Chapter 23).

**Step 4: import your own block.** Bob's node now treats its own block like any other: the consensus client imports it
through the state transition, which calls `engine_newPayloadV4`, and then moves the head with `forkchoiceUpdatedV3`.
The execution client built this payload itself, but the protocol does not skip the call.

Table 13.6 collects the calls of one slot for both roles.

Table 13.6 - Engine API calls in one mainnet slot (Fulu/Osaka), with 21 blobs

| Call | Who calls it | When | Request (JSON) | Response (JSON) | Timeout |
|---|---|---|---|---|---|
| `engine_getBlobsV2` | every node | on a valid block or column | about 1.5 KB | up to about 5.8 MB, or `null` | 1 s |
| `engine_newPayloadV4` | every node | during block import | a few hundred KB | about 200 B | 8 s |
| `engine_forkchoiceUpdatedV3` | every node | after fork choice | 300-600 B | about 200 B | 8 s |
| `engine_forkchoiceUpdatedV3` with attributes | next proposer | slot before its own | a few KB | about 200 B, with `payloadId` | 8 s |
| `engine_getPayloadV5` | proposer | t = 0 of its slot | about 100 B | about 5.8 MB plus the payload | none |
| `engine_newPayloadV4`, then `engine_forkchoiceUpdatedV3` | proposer | after publishing its own block | the payload; 300-600 B | about 200 B each | 8 s |

This is the book's full table of the Engine API calls in one slot. Chapter 16 places the same calls in the slot
schedule (Tables 16.2 and 16.3) and refers back here. Under Glamsterdam the list changes as Section 13.5.1 describes:
`engine_newPayloadV5` (timeout 6 s) is called when the payload envelope arrives, after the vote at 3 s, and
`engine_forkchoiceUpdatedV4` and `engine_getPayloadV6` replace V3 and V5.

> **Design decision: start the build early, fetch the result immediately**
>
> - **The question.** How does the consensus client obtain a block from its execution client, in a slot where every
>   second before the block leaves counts?
> - **The options.** (a) One blocking call at t = 0: "build a block on this parent now". (b) Start a build in advance;
>   both clients compute the build identifier from the attributes. (c) Start a build in advance through the
>   fork-choice call; the execution client returns the identifier; `getPayload` returns the best version at once.
> - **The choice and the reason.** (c). A build means executing transactions, which takes time; with (a) that time
>   would sit on the proposer's critical path at the start of the slot. Starting early also lets the execution client
>   keep improving the payload until the last moment. The identifier first followed (b): both layers calculated it.
>   A breaking change during the Kintsugi devnets of November 2021 made `forkchoiceUpdated` return "the `payloadId`
>   rather than both layers calculating it" (interop channel, 2021-11-08). Two independent implementations of the
>   same derivation are two chances for a mismatch.
> - **If we had chosen differently.** With (a), every block would leave later by the build time, which adds to the
>   1.8 s that the median node already waits. With (b), a one-bit difference in how two clients encoded the
>   attributes would have made the proposer ask for a build that does not exist, error `-38001: Unknown payload`, and
>   a missed slot. The cost of (c): execution clients build payloads that are often thrown away, because a builder's
>   bid wins; and a `getPayload` that waited for a better payload would delay the block. In October 2026 the
>   timeout definition was removed from every `getPayload` version, because "EL should respond immediately, not delay
>   for better block" (execution-apis PR #958, reported at All Core Devs testing call #102, 2026-10-26).
> - **Status.** Mainnet since the Merge (2022-09-15).

### 13.5.1 What Glamsterdam changes at the seam

Glamsterdam is not yet on mainnet. It runs on Sepolia since 6 October 2026 and on Hoodi since 15 December 2026, and is
scheduled on mainnet for 26 January 2027. Chapter 16 gives its schedule; three changes concern the seam. First, the
payload travels in a separate envelope, due at 6 s, so Bob calls `engine_newPayloadV5` when the envelope arrives, with
a 6 s timeout, and his vote at 3 s no longer waits for it. Second, `ExecutionPayloadV4` adds the `blockAccessList`,
about 92.1 KiB compressed on average at today's gas limit. Third, the fork-choice call carries policy:
`PayloadAttributesV4.targetGasLimit` hands the gas limit chosen on the consensus layer to the execution client, and
`engine_forkchoiceUpdatedV4` adds `custodyColumns` (Section 13.6). Outside builders build with `engine_getPayloadV6` on
their own execution clients. A further draft, `bogota.md`, adds `engine_getInclusionListV1` (timeout 1 s, at most 8,192
bytes of transactions) and `engine_newPayloadV6`, which reports whether a payload satisfied the inclusion lists. These
calls were written for FOCIL, inclusion lists enforced by fork choice. FOCIL was declined for Hegotá on 10 December
2026, after its champions had withdrawn it, so the draft has no fork.

## 13.6 Blobs and history across the seam

Since Cancun the seam also carries data that arrived on the *other* network. Blob transactions travel on devp2p
(Chapters 10 and 11); the beacon block that includes them travels on libp2p. When the block arrives, the blobs are
usually already in the execution pool: about 82 % of blob transactions were public before their slot (March 2025),
and `getBlobsV1` returned every blob of a block in 76.6 % of cases in under 100 ms (May 2025; both in Chapter 23). So
the consensus layer reads the execution pool through the seam. Table 13.7 shows how the call evolved.

Table 13.7 - `getBlobs` versions (timeout 1 s for all; at least 128 hashes per request)

| Version | Fork document | Returns | When something is missing | Status |
|---|---|---|---|---|
| `getBlobsV1` | Cancun | per hash, `BlobAndProofV1 {blob, proof}` | `null` at that position | Mainnet since 2024; returns `-38005` after Osaka |
| `getBlobsV2` | Osaka | per hash, `BlobAndProofV2 {blob, proofs[128]}` | `null` for the whole request | Mainnet since 2025-12-03 |
| `getBlobsV3` | Osaka | as V2 | `null` only at the missing positions | Specified; partly implemented |
| `getBlobsV4` | Amsterdam | per hash, `BlobCellsAndProofsV1`: only the cells selected by a 16-byte `indices_bitarray` | `null` per missing blob and per missing cell | Devnet: on Sepolia with Glamsterdam's sparse blobpool; not on mainnet |

Two facts matter for the seam; Chapter 23 owns the rest, including the decision box "rely on the execution-layer pool
for blob data".

First, the direction of dependence changed. Before 2024 the consensus layer needed nothing from the execution network
except the payloads inside its own blocks. Now its data-availability path is fastest when the execution network has
done its job in advance. A node whose execution client has few devp2p peers, or a pool that dropped the blobs, still
works: it falls back on column gossip. But it publishes later and its columns arrive later.

Second, the seam now carries network policy in the other direction. With `custodyColumns` in
`engine_forkchoiceUpdatedV4`, the consensus client tells the execution client which columns to sample from its devp2p
peers, so that the cells the execution client fetches are the cells the consensus client will need. If the set grows,
the execution client "**SHOULD** issue new sampling requests for the delta"; if it shrinks, it may prune, but only
"after a delay of 2 slots" following an updated `NewPooledTransactionHashes` announcement, so that its devp2p peers do
not see an availability fault. Here one layer's peer-to-peer behaviour is configured by the other layer, through a call
that was designed to move the head.

History crosses the seam too. Since Shanghai, `engine_getPayloadBodiesByHashV1` and `...ByRangeV1` return payload
bodies, the transactions and withdrawals of past blocks, at least 32 per call. The specification maps them to the
consensus-layer requests `BeaconBlocksByRoot` and `BeaconBlocksByRange`. A consensus client can therefore keep beacon
blocks without their payloads and rebuild full blocks from its execution client when a libp2p peer asks for them
(Chapter 22). The data then exists once on disk, and the seam joins the two halves on demand. The Amsterdam versions
add the block access list, or `null` "if the block access list has been pruned".

## 13.7 When the seam fails

A peer-to-peer protocol is built to survive bad peers: a node drops one and dials another. The Engine API has one
counterpart, so every failure of the seam is a failure of the node. This section lists the failure modes, from the
one the protocol designed for to the ones it leaves to the operator.

### 13.7.1 The execution client is not ready: optimistic import

Bob restarts his node after a week offline. His consensus client syncs quickly from its libp2p peers (Chapter 22).
His execution client must first catch up, by snap sync over devp2p (Chapter 12), which takes hours. For every new
block, `engine_newPayload` answers `SYNCING`: the execution client lacks the parent state and cannot execute.

The naive rule is lockstep: the consensus client imports a block only after a `VALID`. It fails on a circular
dependency. The execution client learns where to sync only from the consensus client: a `forkchoiceUpdated` whose
`headBlockHash` is unknown "**MAY** initiate a sync process" toward that head. If the consensus client stopped at the
first `SYNCING`, it would never send the head that the execution client needs to finish syncing.

The repair is **optimistic import** (`specs/bellatrix/optimistic-sync.md`). The consensus client imports blocks whose
payload status is still `NOT_VALIDATED`, keeps running the fork choice, and keeps sending head updates so that the
execution client can sync toward them. When the execution client later answers `VALID` for a descendant, the
ancestors become valid too; when it answers `INVALID`, the consensus client removes those blocks from its fork choice.
A node whose head is not yet fully verified is an **optimistic node**, and the specification is strict about what it
may do: it "is *not* a full node". An optimistic validator "**MUST NOT** produce a block", "**MUST NOT** participate in
attestation", and "**MUST NOT** participate in sync committees".

Optimistic import has a cost on the network. An optimistic node must still forward gossip blocks, "otherwise, they'd be
censoring", and must serve them over request/response. So blocks with invalid payloads can reach peers from honest
nodes. The specification therefore says that transmitting an invalid execution payload over request/response "**SHOULD
NOT** cause a node to be down-scored or disconnected" and admits that this "does open the network to some DoS
attacks from invalid execution payloads", limited to validators who can sign blocks. During the transition itself, a
second danger existed: an attacker could build a block on a proof-of-work parent that does not exist and poison the
fork choice of optimistic nodes. The parameter `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY` = 128 slots limited when the
transition block could be imported optimistically, and clients must let the operator change it by a command-line
flag "to assist with manual disaster recovery".

> **Design decision: optimistic import instead of lockstep verification**
>
> - **The question.** In 2021-2022: what should the consensus client do with blocks while its execution client cannot
>   yet verify them?
> - **The options.** (a) Lockstep: import nothing without `VALID`. (b) Optimistic import with restrictions: follow the
>   chain, drive the execution client's sync, but do not sign anything. (c) Optimistic import without restrictions:
>   behave as a full node and repair later.
> - **The choice and the reason.** (b). The Engine API "is attempted to be designed to be agnostic to how an EL node is
>   managed/optimized during sync and failure recovery", as a consensus-spec editor wrote in the interop channel in
>   2021: the consensus client keeps giving head information, and the execution client decides how to reach it. That
>   requires the consensus client to keep moving. Forbidding signatures keeps the safety of full verification for
>   everything that enters consensus.
> - **If we had chosen differently.** With (a), a node with a syncing execution client would stall, because the
>   execution client would never receive the head it should sync to; recovery would need a second, out-of-band
>   channel for the head. With (c), a node could attest to blocks that later turn out invalid, and many such nodes
>   after a client bug could finalise an invalid chain. The cost of (b): a restarted validator earns nothing until its
>   execution client is synced, and honest nodes forward unverified payloads, so peers may not punish them.
> - **Status.** Mainnet since the Merge (2022-09-15).

### 13.7.2 The execution client is slow

Section 13.4 showed the arithmetic: a slow execution client produces votes for an older head and late proposals, not
errors. Slowness can also be caused from outside: on a Glamsterdam development network in November 2026, malicious
payloads caused execution times of up to 12 s (Chapter 16). The fix is in the slot design, not in the seam.

### 13.7.3 The link is broken

Several plain operational faults stop a node completely, because the consensus client can import no block without a
verdict:

- **The execution client is down or unreachable.** Peers notice nothing; the node keeps forwarding gossip that passes
  the consensus-layer checks, but its validator misses every duty.
- **The secrets differ, or a call goes out without the token.** Every such request is rejected. During the first JWT
  tests in March 2022, a consensus client got "Forbidden: missing token" because it attached the token to its
  `engine_` calls but not to its `eth_` calls on the same port (interop channel, 2022-03).
- **The clocks differ.** A drift of more than 60 s between the two programs breaks every call through the `iat`
  check, and looks like an authentication problem.
- **Only one side was upgraded for a fork.** At the fork's timestamp, the old method versions answer `-38005:
  Unsupported fork`, and a missing new method answers `-32601: Method not found`. Both programs must be upgraded
  before every fork; `engine_exchangeCapabilities` lets the consensus client detect the problem early, if it calls it.
- **The reorg is deeper than the execution client allows.** `forkchoiceUpdated` may answer `-38006: Too deep reorg`;
  the limit is "specific to the client software".

### 13.7.4 Configurations at the edge of the specification

The specification supports one consensus client driving several execution clients, "because the Consensus Layer
drives the Execution Layer and thus can drive many of them independently". The reverse, several consensus clients on
one execution client, has "undefined behavior" unless only one of them calls `engine_forkchoiceUpdated`: the execution
client has one head, and two drivers would fight over it. With HMAC, all consensus clients that share the secret look
identical to the execution client; they "will be able to ... impersonate each other".

For two programs on different machines, the specification offers only the token. The plain HTTP traffic can be read,
and a captured request can be replayed within the 60-second window, so the operator must add a secure channel.

### 13.7.5 The cost of text

The Engine API encodes every `DATA` field as a hexadecimal string with a `0x` prefix (`common.md`, "Encoding"), so
every byte becomes two characters. The consensus client holds the payload as SSZ, converts it to JSON text, and the
execution client parses the text back to bytes and then to its own structures. A draft that proposes to replace this
calls the conversion "pure overhead" and "a recurring source of subtle field-encoding bugs" (`refactor.md`).

The benchmark mentioned in Section 13.4 measured the cost on a devnet with 72 blobs per block and twelve pairs of
clients. A `getPayloadV5` response was about 9.9 MB in SSZ and 19.9 MB in JSON. The worst encoding time observed over
17 hours was 5-36 ms in SSZ and 63-446 ms in JSON, depending on the pair (ethresear.ch topic 24324, March 2026).

> **Example.** What does this mean for Bob's proposal at today's 21 blobs? The JSON answer is about 5.8 MB, against
> 19.9 MB in the benchmark. If encoding time grows linearly with size (an assumption, not a measurement), the worst
> JSON encoding is 5.8 / 19.9 × 63-446 ms ≈ 18-130 ms, and SSZ would take about 1-10 ms. The difference is spent at
> t = 0 of Bob's slot, before his block can leave, and it grows with every increase of the blob count.

The draft adds two more complaints: every changed field forces a new method name, and for stateless validators and
provers an execution witness arrives as "a ~500 MB hex-JSON blob" per block.

> **Design decision: text encoding on the seam, and the move to binary**
>
> - **The question.** Should the Engine API keep JSON-RPC with hexadecimal text, chosen in 2021, now that payloads and
>   blob bundles reach megabytes?
> - **The options.** (a) Keep JSON-RPC. (b) Add an opt-in SSZ transport next to JSON-RPC on the same port 8551:
>   JSON-RPC stays at `POST /` with `application/json`, and SSZ bodies (`application/octet-stream`) go to REST routes
>   `POST /engine/v{N}/{resource}`, with the same JWT (EIP-8178, execution-apis PR #764). (c) Replace JSON-RPC with
>   a REST API with SSZ bodies as the Amsterdam Engine API: routes such as `/engine/v1/...`, an
>   `Eth-Execution-Version` header instead of method suffixes, HTTP/2, and the same JWT (`refactor.md`, with the SSZ
>   containers sketched in `refactor-ssz.md`). (d) RLP, the execution layer's own encoding.
> - **The choice and the reason.** Open. JSON-RPC was the natural choice in 2021: every execution client served it,
>   every consensus client spoke it, and payloads were small. The binary proposals argue from the measurements above
>   and from alignment: SSZ "is already what consensus-specs uses to define `ExecutionPayload`". The draft rejects RLP
>   because the consensus side would need a second encoding for the same structures.
> - **If we had chosen differently.** With SSZ from the start, the 72-blob payload of the benchmark would have been
>   10 MB smaller per slot on the link, and the proposer's encoding time an order of magnitude shorter. The honest case
>   for (a): small calls such as `forkchoiceUpdated` gain almost nothing (100-200 bytes in SSZ, 300-600 bytes in JSON,
>   below 1 µs to encode either way),
>   and a text protocol is easy to debug with `curl`. Running two transports in parallel also costs: participants of
>   the SSZ breakout calls noted "the challenges of maintaining parity with JSON-RPC".
> - **Status.** JSON-RPC: Mainnet since the Merge. Binary transport: **Specified**, not scheduled. EIP-8178 is a
>   Draft, created 2026-03-01. `refactor.md` is merged in execution-apis as a "Draft / discussion document" whose
>   text targets Amsterdam, and `refactor-ssz.md` calls itself a "Sketch" with placeholder constants. The SSZ breakout calls (machine-made
>   summaries) discussed opt-in, experimental use in Glamsterdam and possibly a mandatory switch in Hegotá; on 23
>   December 2026 the list of Hegotá's EIPs (EIP-8081) does not contain EIP-8178. The
>   Amsterdam specification in the same repository still defines the JSON-RPC methods. Implementation pull requests
>   exist for seven clients (Geth, Erigon, Nethermind, Prysm, Lighthouse, Teku, Lodestar). Re-check this status.

## 13.8 Why two networks remain, and what one network would need

The Merge joined two programs, not two networks. Every full node still runs two discovery tables, two handshakes, two
sets of peers and two encodings. Joining the programs does not change this: Erigon ships an embedded consensus client,
Caplin (announced in 2023), which appears on libp2p as an ordinary peer with the agent string `erigon/caplin` while its
execution half runs devp2p. One process, two networks. The costs appeared throughout this chapter:

- **Data crosses the network twice.** Blob data is replicated in the execution pools on devp2p and then dispersed as
  columns on libp2p. On a Fusaka devnet at high blob counts, the execution layer's average download was about 4-5
  times that of the consensus layer (EIP-8070, Motivation; Chapter 23).
- **Two stacks share one uplink without talking.** The ethp2p design documents put it bluntly: "The EL and CL share the
  bandwidth envelope defined in EIP-7870, yet today they do not coordinate... Neither knows what the other is doing, and
  neither yields." On Bob's 20 Mbit/s uplink, a burst of transaction relaying on devp2p competes with his attestation
  and his columns on libp2p.
- **Every transport change is made twice.** QUIC took years on the consensus layer. On the execution layer only a
  transport for browsers is specified, and QUIC between nodes is an open draft (network-specs PR #340). The
  post-quantum migration of handshakes and node identities must be designed twice (Section 13.9).

What would one network need? The sources contain no specification of a unified Ethereum network, only pieces and
wishes. Collecting them gives six requirements.

1. **A forwarding rule for every message that one node can check.** This is the hard one. A node must judge a message
   cheaply before it forwards it (Chapter 1, constraint 4). A transaction is judged against execution state: nonce,
   balance, fee. A block or a vote is judged against beacon state. In one network, the relaying logic would need both
   halves for every message type, so the calls that cross the seam today would sit on the forwarding path of the
   network. `getBlobs` shows the price: on devnets the call took 100-500 ms, against about 1 ms in an in-memory
   benchmark (Chapter 23).
2. **One identity and one handshake.** Both layers already use secp256k1 node keys. The ethp2p project shares one QUIC
   connection between ethp2p and libp2p ("one handshake, one congestion controller, one set of NAT mappings"), and the
   execution-layer QUIC draft (network-specs PR #340) names its protocol `ethp2p/1`; it would also give execution nodes
   a second, post-quantum node key. The open question was asked in the ethp2p discussions: "Can we merge both these
   connection handshakes?"
3. **One discovery.** Both layers already speak discv5, while the execution layer also keeps discv4 alive (Chapter 8).
   One table would need one record format that says which services a node offers on each layer.
4. **One encoding.** RLP on one side, SSZ on the other. The execution layer is moving toward SSZ piece by piece
   (Chapter 3), and the binary Engine API proposals of Section 13.7.5 are one of these pieces.
5. **One controller for bandwidth and time.** ethp2p's design includes a "control" layer with an "EL/CL conductor" for
   slot-phase traffic shaping. As of November 2026, nothing of that layer is implemented.
6. **A path that keeps client diversity.** The Engine API's greatest strength is that any of five execution clients
   works with any of six consensus clients through one written interface. A unified network must keep that property,
   which means a single networking specification that every team implements. The ethp2p team announced a single
   website for the networking specifications of both layers ("netspecs") in 2026 (Chapter 32).

> **Status (December 2026).** A unified network is **Proposed** at most. The strawmap of 14 December 2026
> lists "p2p unification" for the fork it calls L*, around the middle of 2029 (Chapter 32). No EIP exists. The seam of
> this chapter will stay, in some form, for every fork before that.

## 13.9 What changes in the post-quantum era

The seam itself is safe. The Engine API's only cryptography is HMAC-SHA256 with a 256-bit shared key. A symmetric
construction is not broken by Shor's algorithm, and Grover's algorithm leaves it with about 128 bits of security
(Chapter 25). An operator who runs the two programs on different machines through TLS or a VPN must make that channel
post-quantum separately; the Engine API does not care.

What crosses the seam will change, because the objects change:

- **Payloads grow.** Post-quantum transactions are planned as hash-based leanSPHINCS signatures inside frame
  transactions, with signatures aggregated in the pool and proofs carried in block bodies (EIP-8288; the devp2p draft
  for the block bodies, PR #288, is closed).
  Every such byte crosses the seam in `newPayload` and `getPayload`, twice as text while JSON remains (Chapter 39).
- **Blob commitments change.** KZG commitments and proofs rest on pairings, which a quantum computer breaks. The draft
  EIP-8479 replaces them with Merkle commitments plus a LeanDA proof. Every structure that carries a 48-byte
  `KZGProof` today, `BlobsBundleV2` and the `getBlobs` responses, would need a new version (Chapter 40).
- **Validator signatures do not cross the seam.** The Engine API carries no BLS signature. Under PQ Orbit (EIP-8558),
  scheduled for Izar, the much larger leanXMSS signatures of validators travel on the consensus layer only, and are not
  aggregated (Section 31.6).

The largest post-quantum effect of this chapter is indirect. Because the Merge kept two networks, the post-quantum
work on transports must be done twice: RLPx, discv4 and discv5 on the execution side, Noise, QUIC/TLS and discv5 on the
consensus side. Chapter 38 shows that the two are at different stages, and that a unified network would migrate once.

## Summary

- The Merge (EIP-3675, 15 September 2022) moved block propagation and fork choice to the consensus layer and left
  transactions, sync and discovery on devp2p; it changed the execution network by one rule: stop gossiping blocks.
- An execution client cannot judge a proof-of-stake block, and a consensus client cannot execute one, so each block
  needs both halves; the execution client may move its head only when the consensus client says so.
- The Engine API is not a network protocol: it is JSON-RPC over HTTP between two programs of one operator, on port
  8551, authenticated by an HS256 token with a shared 256-bit secret, without confidentiality or replay protection.
- When a node receives a block on today's mainnet, three calls cross the seam: `getBlobsV2` (up to about 5.8 MB as
  text at 21 blobs), `newPayloadV4` (the payload, a few hundred kilobytes) and `forkchoiceUpdatedV3` (under 1 KB).
- A proposer starts the build a slot early with `forkchoiceUpdatedV3` and payload attributes, and fetches the best
  payload at t = 0 with `getPayloadV5`, whose answer with 21 blobs is the largest object on the seam.
- Engine API timeouts (8 s for `newPayloadV4`) are longer than the time to the 4 s vote, so a slow execution client
  shows up as votes for an older head, not as errors.
- Optimistic import lets a consensus client follow the chain while its execution client syncs, but forbids it to
  propose or attest, and forces the network to tolerate invalid payloads from honest nodes.
- The seam now carries data from the other network (`getBlobs`) and network policy (`custodyColumns` in Amsterdam), so
  the two layers depend on each other more than the Merge planned.
- A unified network would need one forwarding rule that checks both execution and beacon state, one handshake, one
  discovery, one encoding, one bandwidth controller, and a path that keeps client diversity; as of December 2026 it
  is a strawmap item for L*.

## Check yourself

1. After the Merge, why would it be harmful for an execution client to keep forwarding `NewBlock` messages, even
   if every block it forwards is a valid execution block?
2. Bob's execution client has validated the payload of block N but has received no `forkchoiceUpdated` for it. A user
   asks Bob's JSON-RPC for the `latest` block. Which block does the user get, and which rule decides?
3. Compute the size of a `getBlobsV2` response for a block with 15 blobs, in bytes of raw data, and estimate its size
   as JSON text.
4. Block N reaches Bob at 3.1 s, and his execution client needs 1.2 s for `newPayload`. What does Bob's validator vote
   for, and does the consensus client report an error?
5. Why does the build identifier come back from `forkchoiceUpdated` instead of being computed by both clients?
6. A node's execution client answers `SYNCING` for every block. Why would lockstep verification never recover, and
   what does an optimistic node give up?
7. An operator puts the execution client on a second machine and connects over plain HTTP across the home network.
   Name two things an attacker on that network could do, and one thing the token still prevents.
8. Why does merging the consensus client and the execution client into one binary not give a unified network?

### Answers

1. The execution network has no information to judge proof-of-stake validity: not the proposer's signature, not the
   votes, not the fork choice. Forwarding unverifiable blocks turns every peer into an amplifier for invalid or
   unwanted data. EIP-3675 called this gossip "unsafe" and noted the load it adds.
2. The user gets the previous head. EIP-3675 forbids "optimistic" head updates: a new block becomes the head only with
   an accompanying `POS_FORKCHOICE_UPDATED` event, that is, an `engine_forkchoiceUpdated` call.
3. 15 × (131,072 + 128 × 48) = 15 × 137,216 = 2,058,240 bytes, about 2.06 MB; as hexadecimal text about twice that,
   about 4.1 MB, plus a little JSON syntax.
4. Bob's head at 4 s is still block N-1, because the import of block N ends at about 4.3 s, so his validator attests
   for N-1. No error: the `newPayload` timeout is 8 s and the call succeeds, only too late for the vote.
5. Two independent derivations of the same identifier are two chances to disagree; a mismatch makes `getPayload` fail
   with `-38001: Unknown payload` and costs a slot. The Kintsugi change of November 2021 made the execution client the
   only source of the identifier.
6. The execution client learns where to sync only from the head that the consensus client sends; a consensus client
   that stops at the first `SYNCING` never sends it. An optimistic node keeps following and sending heads, but must not
   propose, attest or take part in sync committees until its head is verified.
7. The attacker can read all traffic, including payloads and head updates, and can replay a captured request within the
   60-second `iat` window. Without the secret, the attacker still cannot create new valid requests.
8. Because the networks are separate protocols with separate peers. Erigon's embedded Caplin runs in one process but
   joins libp2p as a consensus peer and devp2p as an execution peer. Unifying the networks needs one forwarding rule,
   handshake, discovery and encoding, not one process.

## Terms introduced

- **Engine API** - the set of JSON-RPC methods, authenticated by a shared-secret token, through which a consensus
  client drives its own execution client.
- **Execution engine** - the role of the execution client after the Merge: it executes and builds payloads when the
  consensus client asks, and follows the head that the consensus client chooses.
- **Execution payload** - the execution-layer part of a beacon block: transactions, withdrawals and the fields of the
  former proof-of-work header.
- **JSON Web Token (JWT)** - a short signed text; in the Engine API, an HS256 token with an `iat` claim, sent with every
  HTTP request.
- **Optimistic import** - importing a beacon block whose execution payload is not yet verified, to keep following the
  chain while the execution client syncs.
- **Optimistic node** - a node whose head is not yet fully verified by its execution client; its validators must not
  propose, attest or join sync committees.
- **Payload attributes** - the parameters (`timestamp`, `prevRandao`, `suggestedFeeRecipient`, withdrawals, parent
  beacon block root, and later more) that ask the execution client to start building a payload.
- **Payload build process** - the execution client's ongoing construction of a payload, started by
  `engine_forkchoiceUpdated` with payload attributes and identified by an 8-byte `payloadId`.
- **Payload status** - the answer to `engine_newPayload`: `VALID`, `INVALID`, `SYNCING`, `ACCEPTED` or
  `INVALID_BLOCK_HASH`, with the latest valid ancestor.
- **Terminal total difficulty** - the total difficulty at which proof-of-work ended on mainnet,
  58,750,000,000,000,000,000,000.
- **Timeout (Engine API)** - the minimum time the consensus client must wait before it aborts a call; not a deadline for
  the execution client.

## Sources and further reading

- Engine API specification, <https://github.com/ethereum/execution-apis> - `src/engine/common.md` (transport, ordering,
  errors, timeouts, encoding), `authentication.md` (JWT), and one file per fork from `paris.md` to `amsterdam.md` and
  `bogota.md` for methods, structures and timeouts. Read `paris.md` "Payload validation" and "Payload building" first.
- EIP-3675, "Upgrade consensus to Proof-of-Stake", <https://eips.ethereum.org/EIPS/eip-3675> - the Merge: the rules for
  devp2p, the fork-choice rule without optimistic head updates, and the rationale for a minimal change.
- Consensus specifications, <https://github.com/ethereum/consensus-specs> - `specs/bellatrix/optimistic-sync.md`
  (optimistic import and its restrictions), `specs/bellatrix/p2p-interface.md` (gossip checks on the payload, why
  invalid payloads are tolerated), `specs/bellatrix/validator.md` (`prepare_execution_payload`, `get_payload`).
- Network specifications (formerly devp2p), <https://github.com/ethereum/network-specs> - `execution/eth.md` for what
  the Merge removed from `eth`; pull request 340, <https://github.com/ethereum/network-specs/pull/340>, for the
  execution-layer QUIC draft.
- G. Rebuffo, "Binary SSZ Transport for the Engine API: An initial benchmark on a live network with Kurtosis",
  <https://ethresear.ch/t/24324> - sizes and encoding times of the Engine API calls, JSON against SSZ.
- SSZ transport specification draft, <https://github.com/ethereum/execution-apis/pull/764>, and the EIP-8178 discussion,
  <https://ethereum-magicians.org/t/eip-8178-ssz-rest-engine-api-transport/27891> - the binary proposals.
- ProbeLab, `getBlobs` hit rates on mainnet, <https://ethresear.ch/t/22475> - why the consensus layer reads the
  execution pool.
- ethp2p, <https://github.com/ethp2p/ethp2p> - design documents on shared connections and the EL/CL "conductor";
  Chapter 32 summarises them.
- The strawmap, <https://strawmap.org> - "p2p unification" in L* (version of 14 December 2026).
