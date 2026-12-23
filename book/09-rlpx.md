# Chapter 9. RLPx: the devp2p transport

> **In one paragraph.** Discovery (Chapter 8) gives a node an address and a public key. That is not yet a
> connection. Before two execution clients can exchange a single `eth` message, they must prove who they are, agree on
> secret keys, cut a TCP byte stream into protected messages, and agree on which application protocols they both speak.
> RLPx does all of this. This chapter follows one RLPx connection byte by byte: the `auth` and `ack` handshake, the key
> derivation, the frames and their unusual MAC, the `Hello` message, message-ID offsets, Snappy compression, and the
> keep-alive messages. It then judges the design: its known flaws, the replacements that were proposed, and why none has
> shipped. Chapter 10 builds the `eth` protocol on top of it.

**You need:** Chapter 2 (ECDH, ECDSA, Keccak-256, AES), Chapter 3 (RLP, Snappy), Chapter 6 (what a secure channel must
provide), Chapter 8 (node identity, enode URLs, ENRs).  **You will meet again:** Chapter 10 (the `eth` messages that
travel in RLPx frames), Chapter 12 (large sync responses), Chapter 17 (libp2p's answers to the same problems), Chapter
32 (ethp2p and QUIC), Chapter 38 (a post-quantum RLPx handshake).

## 9.1 Two strangers on a TCP connection

Return to the home node in Lisbon. Its discovery table (Chapter 8) contains a peer in a Frankfurt data centre. For that
peer it knows three things: an IP address, a TCP port, and a 64-byte secp256k1 public key, the peer's **node ID** in the
form RLPx uses. The home node opens a TCP connection to that address. Now it has a byte pipe. What must happen before it
can ask the Frankfurt node for block headers?

Try the simplest thing first: send RLP-encoded `eth` messages in clear text over the TCP connection. This breaks in
four ways.

1. **Wrong peer.** Anybody on the path can answer the TCP connection. Mallory, who controls a router between Lisbon and
   Frankfurt, can pretend to be the Frankfurt node. The home node expected a specific public key, but nothing on the
   wire proves that the other end holds the matching private key. Chapter 4 explained why this matters: an eclipse
   attack starts by controlling the peers of a victim.
2. **Tampering.** Even when the right peer answers, Mallory can change bytes in flight: drop a transaction
   announcement, change a header, cut the connection in the middle of a message.
3. **No boundaries.** TCP delivers a stream of bytes, not messages. The receiver needs to know where one message ends
   and the next begins, and which protocol each message belongs to.
4. **No common language.** The home node may speak `eth/72` and `snap/1`; the Frankfurt node may speak `eth/71`,
   `eth/72` and `snap/2`. They must agree which versions to use, and how to tell an `eth` message from a `snap` message.

**RLPx** is the TCP-based transport of the execution layer that solves these four problems. The specification says:
"RLPx is named after the RLP serialization format. The name is not an acronym and has no particular meaning." It is
part of **devp2p**, the execution layer's network suite (discovery, node records, RLPx and the application protocols).

RLPx has four layers. We will meet them in this order.

```mermaid
flowchart TD
    subgraph R["RLPx"]
        direction TB
        C["<b>capabilities</b><br/>p2p (Hello, Disconnect,<br/>Ping, Pong),<br/>eth, snap, ..."]
        M["<b>message-ID offsets</b><br/>+ Snappy compression<br/>of payloads"]
        F["<b>frames</b><br/>AES-256-CTR encryption<br/>+ running Keccak MAC"]
        H["<b>handshake</b><br/>auth / ack (ECIES,<br/>secp256k1) → secrets"]
        C ~~~ M ~~~ F ~~~ H
    end
    T["TCP"]
    R ~~~ T
```

Each box is a layer that runs on the one below it, with TCP at the bottom. We start with the handshake (Sections
9.2-9.5) and go up: frames (9.6, 9.7), message-ID offsets and compression (9.9, 9.10), and the capabilities (9.8,
9.11).

The current version of the protocol is **5**. The cryptography has not changed since Frontier: EIP-8 (December 2015)
changed only the encoding of the handshake, and version 5 (EIP-706, September 2017) only added compression.

> **Status (23 December 2026).** RLPx version 5 is **Mainnet**: every connection between execution clients uses it. A
> QUIC transport for browsers is specified since 8 December 2026; a QUIC transport between nodes is an open draft (see
> 9.13). Nothing in RLPx is post-quantum.
>
> The specification is the file `transport/rlpx.md` of `ethereum/network-specs`, the new name of the
> `ethereum/devp2p` repository. This chapter calls it `rlpx.md`. Its index calls RLPx "the legacy transport of the
> execution layer".

> **History.** Alex Leverington wrote the RLPx specification in 2014 (the file carries "Copyright © 2014 Alex
> Leverington"). Frontier launched with it on 30 July 2015. The devp2p README notes that libp2p "was started at about
> the same time as devp2p": the two stacks that Ethereum runs today began in parallel. The consensus layer, launched in
> 2020, chose the other one (Chapter 17).

## 9.2 The building block: ECIES

The home node has one big advantage over a web browser that opens an HTTPS connection: it already knows the public key
of the node it dials. Discovery delivered the key together with the address. So the home node can encrypt its very
first message to that key. Only the holder of the private key can read it. This is the idea on which the whole RLPx
handshake rests.

Encrypting a message to a public key is the job of **ECIES (Elliptic Curve Integrated Encryption Scheme)**: public-key
encryption built from an elliptic-curve Diffie-Hellman exchange, a key derivation function, a symmetric cipher and a
MAC. RLPx fixes the parts as follows (`rlpx.md`, "ECIES Encryption"):

- the curve secp256k1 with generator `G`;
- `KDF(k, len)`: the NIST SP 800-56 Concatenation Key Derivation Function;
- `MAC(k, m)`: HMAC with SHA-256;
- `AES(k, iv, m)`: AES-128 in CTR mode.

Alice wants to encrypt a message `m` to Bob's static public key `K_B`. She proceeds in five steps.

1. She picks a fresh random number `r` and computes the one-time public key `R = r·G`.
2. She computes the point `r·K_B` and takes its x coordinate as the shared secret `S`. Bob can compute the same point
   as `k_B·R`, because `k_B·R = k_B·r·G = r·K_B`.
3. She derives 32 bytes of key material, `kE || kM = KDF(S, 32)`: 16 bytes of encryption key and 16 bytes of MAC key.
4. She picks a random 16-byte `iv` and encrypts: `c = AES(kE, iv, m)`.
5. She computes the tag `d = MAC(sha256(kM), iv || c || AUTHDATA)` and sends `R || iv || c || d`.

`AUTHDATA` is data that is authenticated by the tag but is not encrypted and not part of the ciphertext. RLPx uses it
for one thing: the 2-byte length prefix of the handshake packet (9.4). The prefix travels in clear, and the tag makes
sure that Mallory cannot change it.

The ECIES ciphertext as RLPx sends it:

```mermaid
flowchart LR
    R["<b>R</b><br/>65 B<br/>0x04 || x || y"]
    IV["<b>iv</b><br/>16 B"]
    C["<b>c</b><br/>same size as m<br/>AES-128-CTR"]
    D["<b>d</b><br/>32 B<br/>HMAC-SHA-256"]
    R ~~~ IV ~~~ C ~~~ D
```

The four fields are sent from left to right. Only `c` grows with the message, so the overhead is fixed:

```text
overhead = 65 + 16 + 32 = 113 bytes
```

The 113 bytes appear in go-ethereum as `eciesOverhead = 65 /* pubkey */ + 16 /* IV */ + 32 /* MAC */`. Bob decrypts in
the reverse order, and he checks the tag before he decrypts.

ECIES gives Alice two guarantees: only Bob can read `m`, and nobody can change `m` without Bob noticing. It does not
tell Bob who Alice is. Anybody can encrypt to Bob's public key, because the key is public. RLPx must add sender
authentication separately, and it does so with a trick we will see in the next section.

## 9.3 The handshake: auth and ack

The two sides of a connection have names in the specification. The **initiator** is the node that opened the TCP
connection (the dialer). The **recipient** is the node that accepted it. Every node has a **static key**: a long-lived
secp256k1 key pair that "is saved and restored between sessions" (`rlpx.md`, "Node Identity"). For each new connection
each side also creates an **ephemeral key**: a fresh key pair used for this connection only and then thrown away.

The handshake has two messages. The initiator sends `auth`; the recipient answers with `ack`. Here they are in the
notation of the specification (EIP-8 format, current version):

```text
auth          = auth-size || enc-auth-body
auth-size     = size of enc-auth-body, encoded as a big-endian 16-bit integer
auth-vsn      = 4
auth-body     = [sig, initiator-pubk, initiator-nonce, auth-vsn, ...]
enc-auth-body = ecies.encrypt(recipient-pubk, auth-body || auth-padding,
                              auth-size)
auth-padding  = arbitrary data

ack           = ack-size || enc-ack-body
ack-size      = size of enc-ack-body, encoded as a big-endian 16-bit integer
ack-vsn       = 4
ack-body      = [recipient-ephemeral-pubk, recipient-nonce, ack-vsn, ...]
enc-ack-body  = ecies.encrypt(initiator-pubk, ack-body || ack-padding,
                              ack-size)
ack-padding   = arbitrary data
```

The `...` means that a newer version may add list elements; an implementation "must ignore any additional list
elements". Public keys here are 64 bytes (`x || y`, without the `0x04` prefix), nonces are 32 random bytes, and `sig` is
a 65-byte recoverable ECDSA signature.

### 9.3.1 The `auth` message and its signature

Look at what `auth-body` does not contain: the initiator's ephemeral public key. The recipient needs that key to compute
the session secret. Where is it?

It is hidden in the signature. The initiator computes the **static shared secret**, an ECDH result between its own
static private key and the recipient's static public key:

```text
static-shared-secret = ecdh.agree(initiator-static-privkey, recipient-pubk)
```

It then signs the 32-byte value `static-shared-secret ^ initiator-nonce` (XOR) with its **ephemeral** private key. The
recipient computes the same static shared secret from its own private key and the `initiator-pubk` in the message. It
XORs the nonce in, and it runs ECDSA public-key recovery on `sig`. Recovery returns the public key that made the
signature: the initiator's ephemeral public key. In go-ethereum this is two lines of `handleAuthMsg`:

```go
signedMsg := xor(token, h.initNonce)           // token = static-shared-secret
remoteRandomPub, err := crypto.Ecrecover(signedMsg, msg.Signature[:])
```

The specification text does not define `sig` at all. Its step list even says that the recipient "checks that recovery
of signature == `keccak256(ephemeral-pubk)`", which describes the format before EIP-8 (9.4). The definition above comes
from the implementations (go-ethereum `makeAuthMsg`: "Sign known message: static-shared-secret ^ nonce").
network-specs issue #218, "sig missing from handshake's auth spec", has been open since 2022.

> **Common mistake.** "The `auth` signature proves the initiator's identity, because it is an ECDSA signature." The
> signature is made with the *ephemeral* key, not with the static key. Any key can make a valid signature. What
> authenticates the initiator is the signed *value*: to compute `static-shared-secret` you need either the initiator's
> static private key or the recipient's. So a signature over that value ties three things together: the initiator's
> static key, its ephemeral key, and its nonce. The recipient's own key is the only other way to build the value, and
> the recipient does not attack itself. Note that recovery never "fails": for any 65 bytes it returns some public key. A
> forger who does not know the signed value gets back a key whose private key nobody knows. The forgery is therefore not
> rejected at this point; it is detected later, because the forger cannot compute the session keys (9.3.3).

### 9.3.2 The `ack` message

The recipient generates its own ephemeral key pair and nonce, and puts them in `ack-body`. It encrypts `ack-body` with
ECIES to `initiator-pubk`, the static key it has learned from `auth`. No signature is needed. Now both sides hold the
same four values: both ephemeral public keys and both nonces. Section 9.5 turns them into session keys.

The whole exchange, with the sizes of go-ethereum's packets (derived in 9.4):

```mermaid
sequenceDiagram
    participant I as Initiator (Lisbon)
    participant R as Recipient (Frankfurt)
    Note over I,R: TCP connection (SYN, SYN-ACK, ACK)
    I->>R: auth (to recipient key, 384-483 B)
    Note right of R: 2. decrypt auth,<br/>recover eph. key
    Note right of R: 3. build ack
    R-->>I: ack (to initiator key, 317-416 B)
    Note right of R: 4. derive secrets
    R->>I: first frame: Hello
    Note left of I: 5. derive secrets
    I->>R: 6. first frame: Hello
    Note right of R: 7. check MAC of Hello
    Note left of I: 8. check MAC of Hello
    Note over I,R: frames: AES-256-CTR + Keccak MAC
```

The numbered notes and the number on the initiator's `Hello` are steps 2 to 8 of the nine steps of `rlpx.md`. Step 9
says: "cryptographic handshake is complete if MAC of first encrypted frame is valid on both sides." The handshake proper
costs one round trip after TCP. The recipient does not wait for anything after `ack`: it sends its `Hello` frame right
behind it.

### 9.3.3 What each side has proven

Now we can say exactly what the handshake achieves.

- **The recipient knows the initiator.** As shown above, only the owner of `initiator-pubk` (or the recipient itself)
  knows the signed value, so only that owner can make the signature recover to an ephemeral key whose private key it
  holds. Tectonic Labs count this as explicit authentication of the initiator. In practice the recipient has no check
  that can fail before it answers: a forger's `auth` still yields some key, and the forgery shows only when the
  initiator's first frame fails the MAC check.
- **The initiator knows the recipient, but only later.** The `ack` message proves nothing: anybody can encrypt a fresh
  key and nonce to the initiator's public key. The proof comes one step later and is indirect. To compute the session
  secrets, the recipient needs the initiator's ephemeral public key and nonce. Those travelled inside `auth`, encrypted
  to the recipient's static key. So only the true recipient can produce a correct MAC on the first frame. This is
  **implicit authentication**: only the right peer *can* know the key, but nothing proves that it *does* until a
  protected message arrives. The Tectonic Labs analysis of 2026 says that RLPx gives "only implicit authentication for
  the recipient". In another sentence it goes further and says that RLPx does not provide even recipient implicit key
  authentication, because "the initiator does not check whether the recipient was able to decrypt the initiator's
  ephemeral public key". Inside the two handshake messages that is true; the check comes only with the first frame's
  MAC (step 9 of `rlpx.md`).
- **Forward secrecy.** The session secret comes from ECDH between the two ephemeral keys, which are deleted after use.
  If Mallory steals both static private keys next year, she can decrypt a recorded `auth` and `ack`. She then learns
  both ephemeral *public* keys and both nonces, but not the ephemeral *private* keys. So she still cannot compute the
  session secret. Old traffic stays private against a classical attacker, as long as ECDH on secp256k1 is classically
  hard. Every published attack leaves it hard. On 3 December 2026 Justin Drake of the Ethereum Foundation said that an
  improved classical attack on elliptic curves exists, but it is not published (Section 25.9.3, the account of December
  2026). Section 9.14 shows why this protection is lost against a quantum computer.
- **No identity in clear.** A passive observer sees two ECIES ciphertexts. The ephemeral keys, the nonces and the
  initiator's static key are all encrypted. Only the 2-byte size prefixes travel in clear.

What happens if Mallory sits in the middle? If she answers in Frankfurt's place, she cannot decrypt `auth`, because she
lacks Frankfurt's private key. She can send a fake `ack`, but she cannot compute the secrets, so her first frame fails
the MAC check and the home node disconnects. If she replays an old `auth` to Frankfurt, Frankfurt answers with an `ack`
encrypted to the home node; Mallory cannot read it and cannot produce a valid frame either.

> **Design decision: a custom handshake instead of TLS (2014-2015)**
>
> - **The question.** How should execution clients encrypt and authenticate their TCP connections, at a time when every
>   peer identity was a bare secp256k1 key with no certificate?
> - **The options.** (This list is ours; the sources do not say which alternatives the designers considered.)
>   (a) No encryption, as in Bitcoin's original transport (Bitcoin added the encrypted BIP324 transport much later);
>   (b) TLS, the standard secure channel of the web, built around X.509 certificates and certificate authorities;
>   (c) a custom handshake built from the primitives the clients already had: secp256k1, Keccak-256 and AES.
> - **The choice and the reason.** Option (c). *Documented:* the RLPx specification dates from 2014 (Alex
>   Leverington); it builds the handshake on ECIES to the secp256k1 node key; the same key signs discovery packets and,
>   later, ENRs (Chapter 8). *Not documented:* the reasoning. We found no decision record or rationale from 2014-2015,
>   and `rlpx.md` does not mention TLS at all. *Our reconstruction from the design itself:* the main requirement seems
>   to be that the identity *is* the node key that discovery returns, and the dialer knows that key before it connects.
>   ECIES uses this directly. The first message is already encrypted to the expected key, the handshake takes one round
>   trip, and no certificate is needed. So one key and one curve serve the whole stack. This is an inference, not a
>   quoted rationale.
> - **If we had chosen differently.** With (a), Ethereum would have no peer authentication: Mallory on the path could
>   impersonate any node and rewrite messages, and any reputation a node keeps about its peers would mean little. With
>   (b), every client would have to wrap its node key into a self-signed certificate and check a custom binding, because
>   no certificate authority vouches for node IDs. libp2p later did exactly this with a certificate extension (Chapter
>   17). The gain would have been large: a heavily analysed protocol, maintained libraries, and today hybrid
>   post-quantum key exchange for free (Chapter 38). The custom design instead carries the flaws of 9.7 and stays
>   entirely on secp256k1.
> - **Status.** Mainnet since Frontier (30 July 2015); its cryptography is unchanged since then (EIP-8 changed only the
>   encoding).

## 9.4 EIP-8: making the handshake extensible

### 9.4.1 The problem: a handshake that could not change

Before Homestead, `auth` and `ack` had a fixed layout with no length prefix. In the old format the plaintext of `auth`
was `sig (65) || keccak256(ephemeral-pubk) (32) || initiator-pubk (64) || nonce (32) || token-flag (1)` = 194 bytes,
and ECIES added 113 bytes: 307 bytes on the wire. The old `ack` plaintext was `ephemeral-pubk (64) || nonce (32) ||
token-flag (1)` = 97 bytes, so 210 bytes on the wire. The test vectors in EIP-8 have exactly these sizes.

At the same time, clients checked versions strictly. EIP-8 quotes the Python client:

```python
# pydevp2p/p2p_protocol.py
if data['version'] != proto.version:
    ...
    return proto.send_disconnect(reason=reasons.incompatible_p2p_version)
```

Together, these two facts froze the protocol. A client that sent a higher version, or a longer packet, was disconnected
by every old client. EIP-8 explains that discussions of an "RLPx v5" handshake ("chunked packets, change to key
derivation") "have faltered in part because the v4 handshake encoding provides only one in-band way to add a version
number: shortening the random portion of the nonce."

### 9.4.2 The repair: Postel's law, everywhere

EIP-8 ("devp2p Forward Compatibility Requirements for Homestead", Felix Lange, created 2015-12-18, Final) applied one
rule to all devp2p protocols, the robustness principle known as **Postel's law**: "Be conservative in what you do, be
liberal in what you accept from others." Concretely:

- `Hello`: ignore the version number of the peer; send the highest version you support; ignore extra list elements at
  the end.
- Discovery: do not validate the version in `ping`; ignore extra list elements and trailing data; silently drop unknown
  packet types (Chapter 8).
- RLPx handshake: the four changes in the EIP's own words: "Adding the length of the ciphertext as a plaintext header.
  Encoding the body of the handshake as RLP. Adding a version number to both packets in place of the token flag
  (unused). Removing the hash of the ephemeral public key (it is redundant)."

The hash was redundant because the recipient recovers the ephemeral key from the signature anyway (9.3.1). The version
number in the new packets is still 4: EIP-8 changed the *encoding* of the version-4 handshake and kept the number.
(The changelog of `rlpx.md` lists "Version 4 (EIP-8, December 2015)", although version 4 is older than EIP-8: the EIP
itself calls the format it replaces "the v4 handshake encoding". Version 5 came with EIP-706 in 2017.)

How could a recipient accept both formats during the transition? The new packets had to be distinguishable from the
old ones. So EIP-8 *requires* padding: "implementations should pad `auth-body` with at least 100 bytes of junk data.
Adding a random amount in range [100, 300] is recommended". A new packet is therefore always longer than 307 bytes.
EIP-8 gives the detection logic:

```go
packet = read(307, connection)
if decrypt(packet) {
    // process as old format
} else {
    size = unpack_16bit_big_endian(packet)
    packet += read(size - 307 + 2, connection)
    if !decrypt(packet) {
        // error
    }
    // process as new format
}
```

The first byte also helps a human reader of a packet dump. An old-format packet starts with `0x04`, the prefix of the
uncompressed ECIES key `R`. A new one starts with its size: `01 b3` in EIP-8's test vector (Auth₂), which is 435 bytes
of ciphertext.

The transition is long over. In go-ethereum's code of November 2026, `readMsg` always reads the 2-byte prefix and then
that many bytes. There is no old-format path any more. The same function rejects any handshake message with
`size > 2048`.

> **Example. The size of a handshake today.** We compute go-ethereum's packets from the field sizes. RLP encodes the
> 65-byte `sig` with a 2-byte prefix (67 bytes), the 64-byte key with a 2-byte prefix (66), the 32-byte nonce with a
> 1-byte prefix (33), and the version 4 as one byte. That is 67 + 66 + 33 + 1 = 167 bytes of list payload, plus a 2-byte
> list prefix: `auth-body` = 169 bytes. go-ethereum then appends `mrand.Intn(100) + 100` zero bytes, so 100 to 199 bytes
> of padding. ECIES adds 113 bytes, and the size prefix adds 2.
>
> - `auth` = 169 + (100 to 199) + 113 + 2 = **384 to 483 bytes**.
> - `ack-body` = 66 + 33 + 1 = 100 bytes of payload + 2 = 102 bytes, so `ack` = 102 + (100 to 199) + 115 = **317 to
>   416 bytes**.
> - Together: **701 to 899 bytes** for the whole handshake.
>
> Check against the test vectors of EIP-8: Auth₂ is 437 bytes on the wire, so it carries 437 − 2 − 113 − 169 = 153 bytes
> of padding, inside the recommended [100, 300]. Ack₂ is 492 bytes, so 490 − 113 − 102 = 275 bytes of padding. The
> old-format vectors Auth₁ and Ack₁ are exactly 307 and 210 bytes. The text of the Tectonic Labs post of 2026 rounds
> today's handshake to "800 B", the middle of our range; its Fig. 4 labels the messages 385-485 and 312-412 bytes
> (697-897 in total), a few bytes off go-ethereum's real sizes (Chapter 38).

Note that go-ethereum's padding (100-199 bytes) is smaller than EIP-8's recommended range [100, 300] and that it pads
with zeros. Both are allowed: the padding is "arbitrary data", and it is inside the ECIES encryption, so on the wire it
looks random anyway.

> **Design decision: forward compatibility by Postel's law (EIP-8)**
>
> - **The question.** How can a network of independent clients change its wire protocols without a flag day, when old
>   clients disconnect anything they do not recognise? Decided for Homestead, 2015-2016.
> - **The options.** (a) Keep strict version checks and coordinate every change as a hard switch; (b) redesign the
>   handshake once more ("RLPx v5": chunked packets, new key derivation), which had stalled; (c) make every message
>   extensible: ignore unknown versions and extra list elements, and add an explicit length and version to the
>   handshake.
> - **The choice and the reason.** Option (c), proposed by Felix Lange in EIP-8. The argument of the EIP: as long as
>   newer versions stay backwards-compatible, a newer node can "simply send a packet with higher version and possibly
>   additional list elements"; an older node "will blindly assume that the remote end is backwards-compatible". The
>   change rode on the Homestead upgrade so that "all client software in use" would accept later upgrades.
> - **If we had chosen differently.** With (a), every later change in this book, from Snappy (EIP-706) to new `eth`
>   versions, would have needed all clients to switch at the same moment, and a node that missed the switch would lose
>   all peers. With (b), the next change would have hit the same wall, because the fixed-size packet left no room. The
>   cost of (c) is real. The plaintext size prefix is, in the EIP's own words, "perhaps the most controversial aspect":
>   it helps a censor who wants to recognise RLPx. EIP-8 answers that random padding defeats simple pattern matching and
>   that a serious censor can recognise RLPx from discovery traffic anyway. A second cost: tolerant parsing lets old
>   fields live for ever (the `listenPort` of `Hello` is still sent, 9.8).
> - **Status.** Final; Mainnet since Homestead. All later devp2p upgrades deploy by adding list elements.

## 9.5 From handshake values to session secrets

After `auth` and `ack`, each side holds its own ephemeral private key, the other side's ephemeral public key, and both
nonces. The specification derives everything else from these values:

```text
static-shared-secret = ecdh.agree(privkey, remote-pubk)     (only in auth)
ephemeral-key        = ecdh.agree(ephemeral-privkey, remote-ephemeral-pubk)
shared-secret        = keccak256(ephemeral-key ||
                                 keccak256(recipient-nonce || initiator-nonce))
aes-secret           = keccak256(ephemeral-key || shared-secret)
mac-secret           = keccak256(ephemeral-key || aes-secret)
```

In the third line the recipient's nonce comes first (go-ethereum: `Keccak256(h.respNonce, h.initNonce)`). Each output
is 32 bytes. Read the chain from top to bottom:

- `ephemeral-key` is the only secret input. It is the x coordinate of the ECDH point of the two ephemeral keys, so it is
  fresh for every connection and gives forward secrecy.
- Both nonces enter `shared-secret`. Even if both sides reused their ephemeral keys by mistake, a fresh nonce from
  either side would still make the secrets new.
- `aes-secret` and `mac-secret` are separate keys derived from the same root, one for encryption and one for the MAC.

Frames are then encrypted with **AES-256-CTR** keyed with the 32-byte `aes-secret`. Note the change from the AES-128 of
ECIES: 32 bytes of key mean AES-256. The initial counter block (IV) is all zeros, and each side keeps the cipher state
from one frame to the next. go-ethereum's comment explains: "we
use an all-zeroes IV for AES because the key used for encryption is ephemeral". Both directions use the same key and the
same zero IV. Remember this detail; it is the main flaw of RLPx (9.7.3).

Finally each side starts two running Keccak-256 states for the MACs. The initiator's states are:

```text
egress-mac  = keccak256.init((mac-secret ^ recipient-nonce) || auth)
ingress-mac = keccak256.init((mac-secret ^ initiator-nonce) || ack)
```

and the recipient's are the same two states with the roles swapped. "keccak256.init(x)" means: a fresh Keccak-256
state that has absorbed `x` and has not been finalised. `auth` and `ack` are the full packets as sent on the wire,
including the size prefix. So every MAC computed later on this connection depends on the whole handshake transcript.

> **Try it.** The EIP-8 test vectors give the private keys and nonces of a sample handshake between node A (initiator)
> and node B (recipient), together with the expected secrets. The short Python program below recomputes them from B's
> side. It needs only `pycryptodome` for Keccak-256; the elliptic-curve arithmetic is written out.
>
> ```python
> from Crypto.Hash import keccak
> P = 2**256 - 2**32 - 977                      # secp256k1 field prime
> G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
>      0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
> def add(a, b):
>     if a is None: return b
>     if b is None: return a
>     if a[0] == b[0] and (a[1] + b[1]) % P == 0: return None
>     l = (3*a[0]*a[0] * pow(2*a[1], -1, P) if a == b
>          else (b[1]-a[1]) * pow(b[0]-a[0], -1, P)) % P
>     x = (l*l - a[0] - b[0]) % P
>     return (x, (l*(a[0]-x) - a[1]) % P)
> def mul(k, p):
>     r = None
>     while k:
>         if k & 1: r = add(r, p)
>         p, k = add(p, p), k >> 1
>     return r
> def k256(*parts):
>     h = keccak.new(digest_bits=256)
>     for x in parts: h.update(x)
>     return h.digest()
> h2i = lambda s: int(s, 16)
> # ephemeral private keys and nonces of nodes A and B (EIP-8 test vectors)
> eph_a = h2i("869d6ecf5211f1cc60418a13b9d870b2"
>             "2959d0c16f02bec714c960dd2298a32d")
> eph_b = h2i("e238eb8e04fee6511ab04c6dd3c89ce0"
>             "97b11f25d584863ac2b6d5b35b1847e4")
> nonce_a = bytes.fromhex("7e968bba13b6c50e2c4cd7f241cc0d64"
>                         "d1ac25c7f5952df231ac6a2bda8ee5d6")
> nonce_b = bytes.fromhex("559aead08264d5795d3909718cdd05ab"
>                         "d49572e84fe55590eef31a88a08fdffd")
> # B computes ecdh(own ephemeral private key, A's ephemeral public key)
> ek = mul(eph_b, mul(eph_a, G))[0].to_bytes(32, "big")
> shared = k256(ek, k256(nonce_b, nonce_a))   # recipient nonce first
> aes_secret = k256(ek, shared)
> mac_secret = k256(ek, aes_secret)
> print("aes-secret", aes_secret.hex())
> print("mac-secret", mac_secret.hex())
> ```
>
> It prints:
>
> ```text
> aes-secret 80e8632c05fed6fc2a13b0f8d31a3cf645366239170ea067065aba8e28bac487
> mac-secret 2ea74ec5dae199227dff1af715362700e989d889d7a493cb0639691efb8e5f98
> ```
>
> Both values equal the ones printed in EIP-8. If you also absorb `(mac-secret ^ nonce_b)`, then the 437 bytes of the
> test packet Auth₂, then the string `foo` into a Keccak-256 state, you obtain EIP-8's
> `ingress-mac("foo") = 0c7ec634...ddc86db5`; we checked this too. Swapping the two nonces in `shared`, a common bug,
> gives different secrets and a connection that fails at the first MAC.

## 9.6 Frames: cutting the stream into protected messages

### 9.6.1 The layout

After the handshake, everything travels in **frames**. A frame carries exactly one message of one capability
(capabilities are the application protocols, 9.8). The specification defines it as follows:

```text
frame             = header-ciphertext || header-mac ||
                    frame-ciphertext || frame-mac
header-ciphertext = aes(aes-secret, header)
header            = frame-size || header-data || header-padding
header-data       = [capability-id, context-id]
capability-id     = integer, always zero
context-id        = integer, always zero
header-padding    = zero-fill header to 16-byte boundary
frame-ciphertext  = aes(aes-secret, frame-data || frame-padding)
frame-padding     = zero-fill frame-data to 16-byte boundary
```

and the content of a frame is

```text
frame-data = msg-id || msg-data                  (Hello)
frame-data = msg-id || snappyCompress(msg-data)  (all later messages)
frame-size = length of frame-data, as a 24-bit big-endian integer
```

where `msg-id` is the message number as an RLP integer and `msg-data` is the RLP-encoded message. In bytes:

```mermaid
flowchart LR
    H["<b>header</b><br/>16 B<br/>3 B frame-size<br/>3 B c2 80 80<br/>10 B zero padding"]
    HM["<b>header-mac</b><br/>16 B"]
    F["<b>frame-data</b><br/>n, padded to 16 B<br/>msg-id || msg-data<br/>+ 0-15 B zero padding"]
    FM["<b>frame-mac</b><br/>16 B"]
    H ~~~ HM ~~~ F ~~~ FM
```

The four parts of a frame go on the wire from left to right, and under each name stands the size of the part. The
header and the frame data with its padding are encrypted; their boxes also show what they contain.

The header is a single 16-byte AES block. Its 3 bytes of `header-data` are the RLP list `[0, 0]`; go-ethereum writes the
constant `zeroHeader = []byte{0xC2, 0x80, 0x80}`. The two fields have never been used (9.9). Because `frame-size` has 24
bits, no frame can carry more than 2²⁴ − 1 = 16,777,215 bytes, one byte less than 16 MiB.

The fixed cost of a frame is 16 (header) + 16 (header MAC) + 16 (frame MAC) = 48 bytes, plus 0 to 15 bytes of padding:
48 to 63 bytes in total.

### 9.6.2 Two frames, byte by byte

> **Example. The `Hello` frame.** The script `experiments/wire-formats/rlp.py` builds a sample `Hello` message (client
> ID `Geth/v1.16.0-stable/linux-amd64/go1.24`, capabilities `eth/68`, `eth/69`, `snap/1`, and a placeholder 64-byte key)
> and reports: "devp2p Hello-like list: 129 bytes". The message ID of `Hello` is 0, and RLP encodes the integer 0 as the
> single byte `0x80`.
>
> - `frame-data` = 1 + 129 = 130 bytes, so `frame-size` = 130 = `0x000082`.
> - Plaintext header: `00 00 82 c2 80 80` followed by 10 zero bytes.
> - 130 is not a multiple of 16; the next multiple is 144, so 14 bytes of padding.
> - Frame on the wire: 16 + 16 + 144 + 16 = **192 bytes**, of which 62 bytes are transport overhead.
>
> **The `Ping` frame.** `Ping` has ID `0x02` and the empty list `[]` as content, which RLP encodes as the single byte
> `0xc0`. `Ping` comes after `Hello`, so its payload is Snappy-compressed. For such a tiny input Snappy writes a length
> byte, a literal tag and the data byte, so by the Snappy format rules the payload becomes 3 bytes (`01 00 c0`). Then
> `frame-data` = 1 + 3 = 4 bytes, padded to 16, and the frame is 16 + 16 + 16 + 16 = **64 bytes** for 4 bytes of
> content.

The overhead matters only for small messages. A 100 KiB block body pays the same 48 to 63 bytes as a `Ping`, which is
less than 0.1 %.

### 9.6.3 Reading a frame

The receiver cannot decrypt a frame before it knows how long the frame is, and it must not trust the length before it
has checked the MAC. go-ethereum's `readFrame` therefore works in this order:

1. Read 32 bytes: header ciphertext and header MAC. Check the header MAC.
2. Decrypt the 16-byte header and read `frame-size`. Round it up to a multiple of 16.
3. Read that many bytes, then the 16-byte frame MAC. Check the frame MAC over the ciphertext.
4. Decrypt the frame and cut off the padding.

The MAC is always checked on the ciphertext, before decryption ("This should be done before decrypting", `rlpx.md`).
This order, called encrypt-then-MAC, means that a forged frame is rejected before any of its content is processed.

## 9.7 The MAC: a running Keccak state

### 9.7.1 How it works

Most protocols compute a MAC over each message on its own and add a sequence number, so that a replayed or reordered
message fails. RLPx does something else. Each side keeps two Keccak-256 states, one per direction, that are never reset.
Every frame header and every frame ciphertext is absorbed into them, so each MAC depends on everything sent before it
in that direction, back to the handshake packets.

For the header MAC, the sender takes the current digest of `egress-mac`, encrypts its first 16 bytes with AES-256 under
`mac-secret` (the single 16-byte block, no chaining), XORs the result with the 16-byte header ciphertext, absorbs that,
and takes the first 16 bytes of the new digest:

```text
header-mac-seed = aes(mac-secret, keccak256.digest(egress-mac)[:16])
                  ^ header-ciphertext
egress-mac      = keccak256.update(egress-mac, header-mac-seed)
header-mac      = keccak256.digest(egress-mac)[:16]
```

For the frame MAC, the sender first absorbs the whole frame ciphertext, then repeats the same seed step with the digest
itself in place of the header:

```text
egress-mac      = keccak256.update(egress-mac, frame-ciphertext)
frame-mac-seed  = aes(mac-secret, keccak256.digest(egress-mac)[:16])
                  ^ keccak256.digest(egress-mac)[:16]
egress-mac      = keccak256.update(egress-mac, frame-mac-seed)
frame-mac       = keccak256.digest(egress-mac)[:16]
```

The receiver runs the same steps on its `ingress-mac` state and compares. "Digest" here means: compute the hash of
everything absorbed so far *without* closing the state, so that absorption can continue.

```mermaid
flowchart TD
    I["<b>egress-mac state</b><br/>initiator<br/>init: (mac-secret ^<br/>recipient-nonce) || auth"]
    A1["absorb seed(header 1)"]
    A2["absorb frame 1<br/>ciphertext"]
    A3["absorb seed(frame 1)"]
    A4["absorb seed(header 2)"]
    E["...<br/>never reset while<br/>the connection lives"]
    I --> A1 --> A2 --> A3 --> A4 --> E
    A1 -.-> HM1(["header-mac 1"])
    A3 -.-> FM1(["frame-mac 1"])
    A4 -.-> HM2(["header-mac 2"])
```

The solid arrows are the life of one Keccak state, from the handshake down. Each dashed arrow is a MAC that the
sender reads from the state at that point and puts on the wire. A digest read from a Keccak sponge shows only part of
its state, which is why such digests cannot be extended the way SHA-256 digests can (Sections 45.7 and 45.12.3).

### 9.7.2 What the construction achieves

Judge it by what it must prevent.

- **Forgery.** Without `mac-secret` and the handshake transcript, Mallory cannot predict any digest, so she cannot
  produce a valid 16-byte MAC.
- **Replay and reordering.** A frame's MAC depends on the whole history of its direction. A frame replayed later, or two
  frames swapped, produce MACs that no longer match. No sequence numbers are needed.
- **Reflection.** Mallory could try to send the home node's own frames back to it. But the two directions start from
  different states: one is seeded with `recipient-nonce` and `auth`, the other with `initiator-nonce` and `ack`. A
  reflected frame fails.
- **Binding to the handshake.** The states absorbed `auth` and `ack`. If a man in the middle altered any handshake
  byte, the first frame would fail.

The specification sums up reviewers' opinion: the construction is "an uncommon and overly complex way to perform message
authentication but can be considered safe". go-ethereum's own comment above `compute` is less polite: "This MAC
construction is a horrible, legacy thing." The sources we read report no attack on it. The cost is elsewhere: every
implementer must reproduce an unusual design exactly, no standard library provides it, and the sources contain no
security proof for it.

### 9.7.3 The flaw: one keystream for both directions

The encryption, not the MAC, is broken. The specification lists it first among its known issues:

> "The frame encryption/MAC scheme is considered 'broken' because `aes-secret` and `mac-secret` are reused for both
> reading and writing. The two sides of a RLPx connection generate two CTR streams from the same key, nonce and IV. If
> an attacker knows one plaintext, they can decrypt unknown plaintexts of the reused keystream."

CTR mode encrypts by XOR with a **keystream**: the sequence of AES encryptions of counter blocks 0, 1, 2, and so on.
Here both directions start at counter 0 with the same key. So byte number *p* sent by the initiator and byte number *p*
sent by the recipient are XORed with the same keystream byte `k[p]`:

```text
  initiator ciphertext  c1[p] = m1[p] ^ k[p]
  recipient ciphertext  c2[p] = m2[p] ^ k[p]
  observer computes     c1[p] ^ c2[p] = m1[p] ^ m2[p]        (k cancels out)
```

> **Example. What a passive observer learns.** The first 16 bytes each side encrypts are its first frame header:
> 3 bytes of size, then `c2 80 80`, then 10 zero bytes. An observer who XORs the two first header ciphertexts gets the
> XOR of the two headers: 13 bytes of zeros and the XOR of the two `Hello` sizes. That is harmless. Now take the next
> 144 or so bytes: the two `Hello` frames. The recipient's `Hello` is largely predictable: protocol version 5, its
> 64-byte node key (in its enode URL, and derivable from its ENR), and a client ID and capability list that crawlers
> record. Wherever the
> observer guesses `m2[p]` correctly, it learns `m1[p]` = `c1[p] ^ c2[p] ^ m2[p]`. In this way it can read parts of the
> initiator's `Hello`, including the initiator's node key, which the handshake had carefully kept encrypted. The same
> works later in the connection wherever one side's plaintext is known, for example a transaction that the observer
> itself injected into the network. (This walk-through is our illustration of the specification's sentence.)

The fix is old and simple: derive one key (or one IV) per direction. It would change the wire protocol, so every client
would have to deploy it, with a new version negotiated in `Hello`. It has never been done (9.13).

> **Design decision: protect frames with AES-CTR and a running Keccak MAC**
>
> - **The question.** How to encrypt and authenticate each message after the handshake (2014).
> - **The options.** (a) A standard authenticated encryption mode such as AES-GCM, with one key and nonce sequence per
>   direction; (b) AES-CTR plus a standard HMAC with sequence numbers; (c) AES-CTR plus a MAC built from a running
>   Keccak-256 state and AES, with one key for both directions.
> - **The choice and the reason.** Option (c). The sources record no rationale. The specification says only that frames
>   "yield reasonable demarcation points for message authentication codes", and it cites the SPDY draft among its
>   references. Keccak-256 was the hash that Ethereum used everywhere, and the running state gives replay and order
>   protection without sequence numbers.
> - **If we had chosen differently.** With (a), each frame would carry one 16-byte tag instead of two (16 bytes saved
>   per frame), implementations could use audited library code, and the keystream reuse of 9.7.3 could not happen,
>   because GCM requires a unique nonce per key. With (b), the design would also be standard and the two-direction flaw
>   easy to avoid. The one real advantage of the custom design, binding every MAC to the handshake, is also available in
>   standard designs: TLS 1.3 and Noise hash the handshake transcript into their keys (Chapter 6).
> - **Status.** Mainnet since 2015; described by the specification as "considered 'broken'" because of the keystream
>   reuse; unchanged as of November 2026.

## 9.8 Capabilities and the `Hello` message

### 9.8.1 What a capability is

The secure channel now works, but the two nodes do not yet know what to say to each other. In devp2p, an application
protocol is called a **capability**: a short ASCII name of at most eight characters plus a version number, such as
`eth/72` or `snap/1`. Capability names are case-sensitive. A connection can carry "any number of capabilities"
at the same time. One capability is always present: **`p2p`**, the base protocol of RLPx itself. It has four messages.

Table 9.1 - The `p2p` capability (`rlpx.md`)

| ID | Message | Content | Purpose |
|---|---|---|---|
| `0x00` | `Hello` | `[protocolVersion: P, clientId: B, capabilities, listenPort: P, nodeKey: B_64, ...]` | first message, sent once by each side |
| `0x01` | `Disconnect` | `[reason: P]` | announce that the connection will close |
| `0x02` | `Ping` | `[]` | ask for an immediate `Pong` |
| `0x03` | `Pong` | `[]` | answer a `Ping` |

After the cryptographic handshake, "both sides of the connection must send either `Hello` or a `Disconnect` message".
"No other messages may be sent until a `Hello` is received."

### 9.8.2 The fields of `Hello`

- `protocolVersion`: the version of the `p2p` capability, **5**. Following EIP-8, a node must ignore a difference in
  this number. "When communicating with a peer of lower version, implementations should try to mimic that version."
  In practice that means one thing: Snappy is used only if both sides announce version 5 or higher (9.10).
- `clientId`: a human-readable string naming the client software, for example `Geth/v1.16.0-stable/linux-amd64/go1.24`.
  It is not verified in any way; crawlers record it to estimate how many nodes run each client.
- `capabilities`: the list `[[cap1, capVersion1], [cap2, capVersion2], ...]`.
- `listenPort`: "(legacy)". It once told the peer which TCP port to dial back. Today "this field should be ignored"; the
  sample below sends 0. It is a fossil kept alive by the tolerant parsing of EIP-8.
- `nodeKey`: the 64-byte secp256k1 public key of the sender. It must equal the static key that the sender used in the
  RLPx handshake. If it does not, the recipient disconnects with reason `0x09` (unexpected identity). Without this rule
  a peer could prove one key in the handshake and then claim another one to the layers above. Geth enforces it in
  `p2p/server.go`.
- `...`: "Implementations must ignore any additional list elements in `Hello` because they may be used by a future
  version."

Look at the `Hello` from 9.6.2 as the experiment decodes it (abridged):

```text
    0  f8 7f                    Hello: list, 127 B payload
    2  05                         protocolVersion: int 5
    3  [a6] 47 65 74 68 2f ..     clientId: "Geth/v1.16.0-stable/..." (38 B)
   42  d3                         capabilities: list, 19 B payload
   43  c5                           cap: [ "eth", 68 ]
   49  c5                           cap: [ "eth", 69 ]
   55  c6                           cap: [ "snap", 1 ]
   62  [80]                       listenPort (0 = unused)
   63  [b8 40] 00 01 02 03 ..     nodeKey: 64 bytes
```

The 64-byte key is half of the message. go-ethereum also caps every `p2p` message at `baseProtocolMaxMsgSize = 2 * 1024`
bytes, so a `Hello` with a huge capability list is refused.

### 9.8.3 Choosing the shared capabilities

Each side now compares the two lists. The rules of `rlpx.md` are short:

1. A capability is **shared** if both sides list the same name with the same version ("equal-version, equal-name").
2. "Capabilities which are not shared are ignored."
3. "If multiple versions are shared of the same (equal name) capability, the numerically highest wins, others are
   ignored."

> **Example.** The home node in Lisbon announces `eth/71`, `eth/72` and `snap/1`. The Frankfurt node announces `eth/70`,
> `eth/71`, `eth/72`, `snap/1` and `snap/2`. Shared are `eth/71`, `eth/72` and `snap/1`. For `eth` the highest shared
> version wins, so the connection uses `eth/72` and `snap/1`. If the home node had announced only `eth/69`, the two
> nodes would share no `eth` version. The connection would carry nothing useful, and one side would normally disconnect;
> reason `0x03` ("Useless peer") exists for such cases.

No message announces the result. Each side computes it from the same two lists, so both arrive at the same answer. The
same principle drives the next step.

## 9.9 One stream, many protocols: message-ID offsets

### 9.9.1 The rule

Every frame starts with a message ID. But `eth` and `snap` both number their messages from `0x00`. How does the
receiver know whether `0x03` means `GetBlockHeaders` of `eth` or `StorageRanges` of `snap`? The numbers collide.

The frame header has a field for this, `capability-id`, but RLPx does not use it: "multiplexing relies purely on the
message ID". The ID space is shared out instead:

- IDs `0x00` to `0x0f` belong to `p2p` (it uses only four of them; go-ethereum's `baseProtocolLength = 16`).
- From `0x10` upwards, each shared capability gets a contiguous block of IDs, "in alphabetic order" of the capability
  names.
- "All such capabilities must statically specify how many message IDs they require." The size of each block is
  therefore part of the definition of a capability version.

A capability's own message number plus the start of its block (its **offset**) gives the number on the wire.

> **Example. The offset table of the Lisbon-Frankfurt connection.** The shared capabilities are `eth/72` and `snap/1`.
> Alphabetically, `eth` comes before `snap`. The `eth/72` specification numbers its messages from `0x00` (`Status`) to
> `0x15` (`Cells`), so it needs 22 IDs. `snap/1` numbers its messages from `0x00` to `0x07`, so it needs 8. (`eth/72`
> is the current specification; it ships with Glamsterdam, which runs on Sepolia and, since 15 December 2026, on Hoodi,
> and is scheduled on mainnet for 26 January 2027.)
>
> Table 9.2 - Message IDs on the wire for `eth/72` and `snap/1`
>
> | Capability | Own IDs | Offset | IDs on the wire | Example |
> |---|---|---|---|---|
> | `p2p` | `0x00`-`0x0f` | `0x00` | `0x00`-`0x0f` | `Ping` = `0x02` |
> | `eth/72` | `0x00`-`0x15` (22) | `0x10` | `0x10`-`0x25` | `GetBlockHeaders` `0x03` → `0x13`; `Receipts` `0x10` → `0x20` |
> | `snap/1` | `0x00`-`0x07` (8) | `0x26` | `0x26`-`0x2d` | `GetAccountRange` `0x00` → `0x26` |
>
> Check: `0x10` + 22 = `0x26`, and `0x26` + 8 = `0x2e`, so the last `snap` ID is `0x2d`.

go-ethereum implements the rule in `matchProtocols`: it sorts the remote capabilities, starts with
`offset := baseProtocolLength`, and for each match assigns the current offset and adds the protocol's `Length`. When a
higher version of a name it has already matched comes along, it first takes back the older version's block (`offset -=
old.Length`). A message for a capability is sent with `msg.Code += rw.offset`, and an incoming code is routed to the
capability whose block contains it.

> **Common mistake.** "Message IDs are fixed numbers, so `GetBlockHeaders` is always `0x13`." The wire ID depends on
> which capabilities this particular connection shares. If both sides also shared a capability whose name sorts before
> `eth` (the retired `bzz` of Swarm, for example), every `eth` ID on that connection would move up. Packet dissectors
> and debugging tools must rebuild the offset table from the two `Hello` messages. A second trap: if two clients
> disagree on how many IDs a capability version needs, every capability after it is shifted on that connection, and
> messages arrive at the wrong protocol.

> **Design decision: multiplex capabilities by message-ID offsets**
>
> - **The question.** How can several application protocols share one RLPx connection (2014-2015)?
> - **The options.** (a) Use the `capability-id` field of the frame header, as the SPDY-inspired frame format intended;
>   (b) give each capability a separate block of the message-ID space, computed by both sides from `Hello`; (c) one
>   connection per capability.
> - **The choice and the reason.** Option (b). It needs no extra bytes and no extra messages: both sides already know
>   both capability lists after `Hello`, so they "are able to form consensus over the composition of message ID space"
>   without talking. The sources contain no record of why the header field was abandoned; the specification only notes
>   that "the current version of RLPx doesn't use that field".
> - **If we had chosen differently.** With (a), a message's protocol would be explicit in every frame, and the offset
>   table, with its mistakes above, would not exist; the cost would be one more RLP integer per frame header, which
>   still fits in the 16-byte block. With (c), every capability would need its own TCP connection and its own handshake:
>   with 100 peers and two capabilities, 200 connections instead of 100, each with its own 701 to 899 bytes of
>   handshake. On the other hand (c) would remove the head-of-line problem of the next decision.
> - **Status.** Mainnet since 2015. The `capability-id` and `context-id` fields remain zero and are listed under "Known
>   Issues". The QUIC transports of 9.13 give capabilities their own streams.

### 9.9.2 No real multiplexing

Message-ID offsets share the *ID space*. They do not share the *connection*. RLPx sends frames one after another on one
TCP stream, and a frame carries a whole message. So while one large message is being sent, nothing else can pass in that
direction: not an `eth` transaction announcement, not a `snap` reply, not a `Pong`. This is **head-of-line blocking**:
the first item in the queue holds up all the items behind it.

> **Example. A large response from the home node.** `eth` responses may be up to about 10 MiB (the `eth` specification
> says practical limits are "typically 10 MiB"). Suppose the home node in Lisbon answers a `GetReceipts` request with a
> 10 MiB `Receipts` message. Its upload is 20 Mbit/s:
>
> 10 MiB = 10,485,760 bytes × 8 = 83,886,080 bits; 83,886,080 / 20,000,000 bit/s ≈ **4.2 s**.
>
> For 4.2 seconds, everything else the home node wants to send to that peer waits. If a new transaction appears, its
> announcement waits too. The data-centre node in Frankfurt, at 1 Gbit/s, sends the same message in about 0.08 s.

Early RLPx had a plan for this: the `context-id` field in the frame header and the "chunked packets" mentioned in EIP-8
were meant to split messages and interleave them. Neither shipped. Clients work around the problem instead: they keep
messages below soft limits, and the `eth` protocol itself was changed so that big answers can be split (Chapter 10
explains partial receipts in eth/70).

> **Design decision: one ordered stream with whole messages, no stream multiplexer**
>
> - **The question.** Should messages of different capabilities, or different requests, be interleaved on one
>   connection, with flow control per stream?
> - **The options.** (a) Whole messages in sequence on one TCP stream; (b) chunked frames with `context-id`, as early
>   RLPx designs intended; (c) a standard stream multiplexer such as yamux over TLS (network-specs issue #71,
>   "TLS+yamux", 2019);
>   (d) QUIC streams.
> - **The choice and the reason.** Option (a), by default rather than by an explicit decision: the chunked design
>   stalled (EIP-8: discussions "have faltered"), and, between nodes, the later proposals (c) and (d) never got past
>   discussion or draft. Option (a) is the simplest to specify and to implement in many clients.
> - **If we had chosen differently.** With (b) or (c), the 10 MiB response above would share the line with small
>   messages, and an announcement would not wait 4.2 s. A multiplexer also brings costs: per-stream windows, more state
>   and more code. The consensus layer shows these costs in practice: its specification still requires the simpler
>   mplex, not yamux, for TCP (Chapter 17). With (d), streams would also avoid TCP's own head-of-line blocking after a
>   lost packet (Chapter 6).
> - **Status.** Mainnet since 2015; a QUIC transport between nodes with named streams is an open draft (network-specs
>   PR #340).

## 9.10 Snappy compression (EIP-706)

In 2017, devp2p sent everything uncompressed. EIP-706 (Péter Szilágyi, created 2017-09-07, Final) measured what that
cost. Synchronising mainnet to block 4,248,000 with go-ethereum's fast sync downloaded 33.59 GB. With every message
payload compressed by **Snappy**, a fast compression format from Google (Chapter 3), the same sync downloaded 13.46 GB.
13.46 / 33.59 = 0.40, so compression saved 60 % of the download. On the Rinkeby test network, 2.51 GB became 463.65 MB,
a saving of about 82 %. The EIP sums this up as "60-80%" less traffic for initial sync.

The rules:

- A node that supports Snappy announces `p2p` version 5 in `Hello`. Compression is used only if the peer also announces
  version 5 or higher; with a version-4 peer, nothing changes.
- `Hello` is "**never** compressed, since it is needed to negotiate the common version".
- Only `msg-data` is compressed; the message ID stays plain. Compression happens before encryption, because encrypted
  data looks random and does not compress.
- Snappy's framing format is not used, "since the DEVp2p protocol already message oriented". Each message is one raw
  Snappy block.

Compression creates a new attack. A small compressed message can expand into a huge one, so Mallory could send a few
kilobytes that ask the receiver to allocate gigabytes: a **compression bomb**. EIP-706 uses a property of the Snappy
format: every block starts with the uncompressed length as a varint. So the receiver can read the claimed size *before*
it decompresses. The rule: "Messages carrying uncompressed data larger than 16 MiB should be rejected by closing the
connection." The limit is the same as the old 24-bit frame limit, so application protocols see no change. go-ethereum
calls `snappy.DecodedLen` first and rejects anything above `maxUint24` (16,777,215 bytes) before it allocates a buffer.

> **Design decision: compress at the devp2p layer, with Snappy**
>
> - **The question.** How to cut the bandwidth of initial sync and normal operation (2017)?
> - **The options.** From EIP-706's own list: (a) compress inside each protocol (`eth`, `les`, `shh`, `bzz`); (b) add
>   compressed variants of each capability (`xyz-compressed`); (c) compress every message payload in the base protocol;
>   and, as a sub-question, limit only the compressed size instead of the decompressed size.
> - **The choice and the reason.** Option (c), with a 16 MiB limit on the decompressed size. Doing it at the devp2p
>   level "would enable compression for all sub-protocols (eth, les, bzz) seamlessly". Option (a) "mixes in transport
>   layer encoding into application layer logic" and requires coordination "on every single protocol"; option (b)
>   "litters the network with client specific protocol announces". Limiting only the compressed size would push size
>   checks into every upper protocol and need lazy decompression.
> - **If we had chosen differently.** With (a), each of the four protocols of 2017 would have needed its own EIP and its
>   own rollout, and a forgotten one would still waste up to 60-80 % of its traffic. On the other hand, (a) could skip
>   compression for data that does not compress, such as hashes and signatures; (c) compresses everything, and EIP-706
>   notes that Snappy "usually detects" incompressible data and stores it as literals. Chapter 3 compares Snappy with
>   other compression formats.
> - **Status.** Final; Mainnet since 2017 (`p2p` version 5).

## 9.11 Keeping and ending a session: `Ping`, `Pong`, `Disconnect`

### 9.11.1 Is the peer still there?

A TCP connection can stay "open" for a long time after the other side has crashed or its router has dropped the state.
RLPx detects dead peers with `Ping` and `Pong`. A `Ping` "requests an immediate reply of `Pong`". The specification does
not say how often to ping. go-ethereum sends a `Ping` every 15 s (`pingInterval = 15 * time.Second`) and answers every
`Ping` it receives. It does not keep a separate timer for the `Pong`. Instead, every read has a deadline,
`frameReadTimeout = 30 * time.Second`, which the code describes as "effectively the amount of time a connection can be
idle". A live peer pings every 15 s and answers pings, so it always sends something within 30 s. A dead one does not,
and the read fails.

> **Example. The cost of keep-alive.** Each `Ping` or `Pong` frame is 64 bytes (9.6.2). A node with the reference 100
> peers sends, every 15 s, 100 pings of its own and 100 pongs to its peers' pings: 200 × 64 = 12,800 bytes per 15 s,
> about 850 bytes per second, or 6.8 kbit/s. That is 0.03 % of the home node's 20 Mbit/s upload, before TCP and IP
> headers.

### 9.11.2 Saying goodbye

`Disconnect` carries an optional reason. "If received, a peer should disconnect immediately." The sender should "give
their peers a fighting chance (read: wait 2 seconds) to disconnect" before it closes the TCP connection itself.

Table 9.3 - Disconnect reasons (`rlpx.md`)

| Reason | Meaning |
|---|---|
| `0x00` | Disconnect requested |
| `0x01` | TCP sub-system error |
| `0x02` | Breach of protocol, e.g. a malformed message, bad RLP, ... |
| `0x03` | Useless peer |
| `0x04` | Too many peers |
| `0x05` | Already connected |
| `0x06` | Incompatible P2P protocol version |
| `0x07` | Null node identity received - this is automatically invalid |
| `0x08` | Client quitting |
| `0x09` | Unexpected identity in handshake |
| `0x0a` | Identity is the same as this node (i.e. connected to itself) |
| `0x0b` | Ping timeout |
| `0x10` | Some other reason specific to a subprotocol |

The reasons are advisory. network-specs issue #221 (2023, still open) records that clients use them inconsistently, so a
reason is a hint for logs and peer management, not a reliable signal. A typical use of `0x04`: a node whose peer slots
are full completes the handshake, then sends `Disconnect` with "Too many peers" in place of `Hello`.

> **Common mistake.** "The reason is a bare integer." The layout is the list `[reason: P]`. go-ethereum's decoder
> accepts both forms, and its comment explains why: "some implementations, including geth, used to send the disconnect
> reason as a byte array by accident." A strict decoder that accepts only the list form will misread such messages.

### 9.11.3 The whole connection on a timeline

Put the pieces together for the home node dialling Frankfurt. Assume a one-way latency of 50 ms, the low end of the
reference network, so one round trip (RTT) is 100 ms.

```mermaid
sequenceDiagram
    participant L as Lisbon (initiator)
    participant F as Frankfurt (recipient)
    Note left of L: t = 0 ms
    L->>F: TCP SYN
    F-->>L: SYN-ACK
    Note left of L: t = 100 ms
    L->>F: ACK + auth
    Note right of F: t = 150 ms:<br/>auth arrives
    F-->>L: ack + Hello (frame 1)
    Note left of L: t = 200 ms:<br/>ack + Hello arrive,<br/>derives secrets,<br/>checks MAC
    L->>F: Hello + Status
    Note right of F: t = 250 ms:<br/>Hello + Status arrive
    F->>L: Status
    Note left of L: t = 300 ms:<br/>Status arrives,<br/>eth session ready
```

Time runs from top to bottom; the notes give the time at which a packet leaves or arrives. Each crossing of the
picture takes 50 ms.

So about three round trips pass, 300 ms here, before both `eth` `Status` messages (Chapter 10) have been exchanged.
TCP costs one round trip, the RLPx handshake one, and the `p2p` and `eth` handshakes the third, because a node must
receive the peer's `Hello` before it may send anything else. Chapter 6 compares this with Noise and QUIC.

## 9.12 Known weaknesses and the wish list

We have met the flaws one by one. Table 9.4 collects them, together with the problems that later proposals tried to
solve.

Table 9.4 - Weaknesses of RLPx v5 (December 2026)

| Weakness | Consequence | Source | Status |
|---|---|---|---|
| Same AES key and zero IV in both directions | known plaintext in one direction decrypts the other | `rlpx.md` Known Issues | unfixed |
| Custom Keccak/AES MAC | no library support, no proof in the sources; "can be considered safe" | `rlpx.md` Known Issues | unchanged |
| Unused `capability-id`, `context-id` | dead bytes in every header; offset table instead of explicit protocol tags | `rlpx.md` Known Issues | unchanged |
| Whole messages on one stream | head-of-line blocking: 4.2 s for 10 MiB at 20 Mbit/s | 9.9.2 | worked around |
| Recipient authenticated only implicitly | the initiator learns that the peer is genuine only at the first MAC | Tectonic Labs 2026 | by design |
| Plaintext 2-byte size prefix | helps recognise RLPx traffic | EIP-8 | accepted |
| TCP only | no browser access; NAT traversal as for any TCP service | QUIC drafts | browser transport specified |
| Specification text incomplete (`sig` not defined) | implementers copy go-ethereum | issue #218 (2022) | open |
| Disconnect reasons used inconsistently | reasons are hints only | issue #221 (2023) | open |
| Everything rests on secp256k1 | broken by a quantum computer (9.14) | Chapter 25 | open |

Over the years several replacements were proposed. In 2015, "RLPx v5" with chunked packets and a new key derivation
stalled (EIP-8). network-specs issue #45 asked for integration with libp2p, and issue #71 (2019) proposed TLS with the
yamux multiplexer; neither progressed. In 2025 a PSE blog post (Adria Bienvenido and Guorong Du, "Towards a
Quantum-Safe P2P for Ethereum") recommended replacing RLPx with QUIC and a post-quantum Noise handshake. In 2026
Tectonic Labs proposed a signature-free post-quantum handshake (9.14). On 2026-07-23 Felix Lange opened PR #276 of the
same repository, a first draft of a QUIC transport. In December 2026 that line of work split into the two
specifications of 9.13.

## 9.13 Why RLPx was never replaced (so far)

The keystream flaw has been documented for years. A fix is easy to describe. Why does every execution client still
speak the 2017 protocol? The sources contain no single decision record. They do give the arguments, and they fit
together.

- **Most of the content is public.** Blocks, receipts and most transactions become public anyway. The secrecy that the
  keystream flaw weakens protects little: mainly which peer sent which transaction first, and metadata such as client
  versions. Authentication and integrity, which matter more, are intact.
- **Every change needs every client.** A new frame format must be implemented by all execution clients and negotiated
  per connection (Chapter 1: client diversity). A transport change competes for the same few engineers as forks that
  users can see.
- **The hot path moved.** Since the Merge in September 2022, blocks and votes travel on the consensus layer's libp2p
  network (Chapter 13). The execution-layer network carries transactions, sync data and blobs, where a few hundred
  milliseconds of transport cost matter less. This is our inference, not a quoted argument.
- **A replacement must be better at more than crypto.** A new transport is a chance to fix multiplexing, browser access
  and post-quantum security together. The QUIC drafts try exactly that, and so they are larger than a patch.

Two texts show what a replacement looks like in December 2026. Both run on **QUIC**, a transport over UDP with TLS 1.3
and many independent streams built in (Chapter 6).

**WebTransport, for browsers (specified).** `transport/webtransport.md` was merged on 8 December 2026. It exists "to
enable connectivity from browsers", using **WebTransport**, the browser interface to QUIC. It does not connect two
nodes.

- The node makes a self-signed TLS certificate that lives two weeks, and puts the SHA-256 hash of the current
  certificate, and of the next one, into its ENR under the key `qh`. The browser pins the certificate by that hash.
- The browser lists its capabilities when it opens the session; the node answers with the chosen ones on the first
  stream.
- A message is `msg-id || frame-size || snappyCompress(msg-data)`: 1 byte, 3 bytes and the compressed data. More than
  16 MiB after decompression closes the connection.
- The one capability so far is **`webtx/1`** (`execution/webtx.md`): the browser sends 1 to 16 signed transactions
  (at most 256 KiB, no blob transactions), the node adds them to its pool, answers with one result code each and
  closes. A web page can thus submit a transaction without a JSON-RPC provider.

Geth's main branch has an experimental server for it, off unless the operator sets `--quic.port`.

**QUIC between nodes (open draft).** PR #340, opened on 15 December 2026, would add `transport/quic.md`. Parts of its
text are still marked as undecided.

- Both nodes present a TLS certificate whose key is a new node key of the post-quantum signature scheme **ML-DSA-44**.
  The key exchange must include the hybrid `X25519MLKEM768`, which combines X25519 with the post-quantum ML-KEM-768.
- The connection names the protocol `ethp2p/1` in **ALPN**, the TLS field that selects a protocol. The two sides
  exchange node records during the handshake, and check the certificate against the `qh` hash of the record.
- A `Hello` message carries the client name and the capabilities. Each protocol then gets its own named stream, so a
  large message no longer blocks the others.

No client team in our sources has proposed to deprecate RLPx.

> **Design decision: patch RLPx, replace it, or leave it alone**
>
> - **The question.** What to do with a transport whose encryption is documented as "broken" (repeatedly asked since
>   about 2019, still open in December 2026)?
> - **The options.** (a) Patch: derive separate keys or IVs per direction in a new RLPx version; (b) replace with an
>   established secure channel: TLS with yamux (issue #71), libp2p (issue #45), or QUIC (PR #340); (c) leave it alone.
> - **The choice and the reason.** So far (c). The sources give no explicit decision; the arguments above (public
>   content, the cost of coordinating all clients, other priorities) are the inferred reasons. PSE (2025) and Tectonic
>   Labs (2026) both argue that the post-quantum transition will force a change anyway, and that it should be a
>   replacement rather than a patch.
> - **If we had chosen differently.** A patch (a) in, say, 2019 would have removed the keystream flaw with a small
>   change negotiated in `Hello`, but it would have left multiplexing, browser access and the post-quantum problem
>   untouched. A replacement (b) by TLS 1.3 or QUIC would today give execution clients the hybrid X25519MLKEM768 key
>   exchange that consensus-layer QUIC connections already negotiate when both sides support it (Chapter 38), at the
>   cost of a large migration with two transports running side by side for years. Choice (c) has cost little so far,
>   because the data is mostly public; its cost grows with the quantum threat.
> - **Status.** Under debate. RLPx v5 is Mainnet. WebTransport for browsers is Specified (PR #276, merged 8 December
>   2026). QUIC between nodes is Proposed (PR #340, open on 23 December 2026). No EIP.

## 9.14 What changes in the post-quantum era

A cryptographically relevant quantum computer can run Shor's algorithm and compute a secp256k1 private key from its
public key (Chapter 25). Symmetric primitives survive: Grover's algorithm only halves their security in bits. Table 9.5
goes through RLPx step by step.

Table 9.5 - Which steps of RLPx rely on secp256k1

| Step | Primitive | Depends on secp256k1? | What a quantum attacker can do |
|---|---|---|---|
| Node identity | static key, public in ENR and enode URL | yes | compute any node's private key; impersonate any node |
| ECIES of `auth` and `ack` | ECDH with the static key and the one-time key `R` (in clear) | yes | decrypt both handshake packets from a recording |
| `auth` signature | ECDSA by the ephemeral key over `static-shared-secret ^ nonce` | yes | forge `auth` for any identity |
| Session secret | ECDH of the two ephemeral keys | yes | compute `ephemeral-key`, then `aes-secret` and `mac-secret` |
| ECIES symmetric part | AES-128-CTR, HMAC-SHA-256 | no | Grover lowers AES-128 to about 64 bits in theory |
| Frames | AES-256-CTR, Keccak-256 MAC | no | nothing beyond the classical keystream flaw |
| `Hello`, offsets, Snappy, `Ping` | no cryptography | no | nothing |

Two attacks follow.

- **Harvest now, decrypt later.** Mallory records RLPx connections today. Once she has a quantum computer, she breaks
  the one-time ECIES key `R` (or the recipient's static key) and decrypts `auth`. That gives her the initiator's nonce
  and, by recovery from the signature, its ephemeral public key. She does the same for `ack`. One more discrete
  logarithm on an ephemeral key gives `ephemeral-key`, and from it every frame key of the session. The forward secrecy
  of 9.3.3 does not help, because it rests on the hardness of the same problem. What she learns is mostly public chain
  data, but also which peer sent which transaction first, and the metadata of each connection.
- **Impersonation.** With a quantum computer working in real time, Mallory can compute the private key of any node from
  its public node ID, answer as that node, and pass every check of 9.3. Eclipse attacks (Chapter 4) then need no Sybil
  tricks at all.

The symmetric half of RLPx (frames, MAC, offsets, Snappy) could stay. The concrete post-quantum design for the execution
layer, Tectonic Labs' "Exploring Signature-Free Post-Quantum RLPx Handshake" (ethresear.ch, 2026-03-17), replaces
only the handshake: "Once the session is established, symmetric encryption takes over." Its node identity is a hash of
a key-encapsulation (KEM) public key, and its recommended "explicit AKE" version uses the hybrid KEM X-Wing (X25519
plus ML-KEM-768). The cost is size and round trips: the post's text says "7–8 KB" in four messages. The message sizes
in its figure (as quoted in the thread) add up to 7,552 bytes, and a reader's correction gives 7,136 bytes, against
701 to 899 bytes in two messages today. A drop-in design
with post-quantum signatures would be larger still: PSE estimated "~20 KB" of extra handshake bytes. On 23 December
2026 no merged specification of the execution layer contains anything post-quantum. The open QUIC draft (PR #340, 9.13)
takes the other route: it leaves RLPx as it is and puts post-quantum key exchange and node signatures into the TLS
handshake of a new transport. Chapter 38 explains these designs and their trade-offs.

## 9.15 Back to the two strangers

We started with four problems on a bare TCP connection. RLPx solves each of them. The **wrong peer** is stopped because
`auth` is encrypted to the key that discovery returned, and only the true owner of that key can produce the first valid
frame. **Tampering** is stopped by the running Keccak MAC, which also catches replays, reordering and reflection. The
**missing boundaries** are supplied by frames with a 24-bit length. The **missing common language** is negotiated in
`Hello` and turned into a message-ID offset table that both sides compute without another message.

The solutions have costs that the rest of the book will meet again. The encryption reuses one keystream in both
directions. One large message blocks a whole connection. And every step that proves an identity or creates a secret
rests on secp256k1, which a quantum computer breaks. The connection is now open, and the next question is what the two
nodes say to each other. Chapter 10 answers it with the `eth` protocol, starting with its own handshake message,
`Status`.

## Summary

- RLPx is the TCP transport of every execution-layer connection; version 5 has been on mainnet since EIP-706 (2017), and
  its cryptography has not changed since Frontier (2015).
- The handshake takes one round trip: the initiator sends `auth`, ECIES-encrypted to the recipient's static key that it
  learned from discovery, and the recipient answers with `ack`, encrypted to the initiator's static key.
- The initiator signs `static-shared-secret ^ initiator-nonce` with its *ephemeral* key; the recipient recovers the
  ephemeral key from the signature, and the static shared secret ties it to the initiator's identity.
- The recipient is authenticated only implicitly: the initiator knows it reached the right node when the first frame's
  MAC checks out.
- Session keys come from ECDH of the two ephemeral keys and both nonces, through a chain of Keccak-256 hashes, which
  gives forward secrecy against classical attackers, as long as secp256k1 ECDH resists them (Section 9.3, Forward
  secrecy).
- EIP-8 (2015) made the handshake and `Hello` extensible by Postel's law: a plaintext length prefix, RLP bodies, version
  fields, mandatory padding, and the rule to ignore unknown versions and extra list elements.
- Frames add 48 to 63 bytes to each message and are protected by AES-256-CTR plus a running Keccak-256 MAC; because both
  directions share one key and a zero IV, the encryption is documented as "broken" for known-plaintext attackers.
- Capabilities are negotiated in `Hello` and multiplexed by contiguous message-ID blocks from `0x10` in alphabetical
  order; there is no stream multiplexing, so one large message blocks the connection.
- Snappy compresses every payload after `Hello`, saving 60-80 % of sync traffic in 2017, with a 16 MiB limit checked
  from the Snappy length header before decompression.
- A quantum computer breaks every secp256k1 step of the handshake, both for recorded traffic and for live
  impersonation; the symmetric frame layer could survive, and Chapter 38 covers the proposed replacements.

## Check yourself

1. Mallory controls a router between Lisbon and Frankfurt and answers the home node's TCP connection in Frankfurt's
   place. At which exact step does the connection fail, and why can she not get further?
2. A colleague says: "The `auth` signature is made with the ephemeral key, so it proves nothing about the initiator."
   Explain what it does prove.
3. Compute the size on the wire of a go-ethereum `auth` packet whose random padding is 150 bytes.
4. A frame carries a message whose `frame-data` is 1,000 bytes. How many bytes does the frame occupy on the wire?
5. Two nodes share `eth/72`, `snap/1` and a hypothetical capability `abc/1` that defines 5 messages. What is the wire ID
   of `eth` `GetBlockHeaders` (`0x03`) on this connection?
6. Why does the RLPx MAC not need sequence numbers to detect a replayed frame?
7. Explain in two sentences why reusing the CTR keystream in both directions leaks plaintext, and what the simplest fix
   would be.
8. Why must a receiver check the Snappy length header before decompressing, and what limit does it apply?
9. The home node answers a 5 MiB response at 20 Mbit/s. How long are its transaction announcements to that peer
   delayed in the worst case?
10. Which values must a quantum attacker compute to decrypt a recorded RLPx session, and why does forward secrecy not
    protect it?

### Answers

1. Mallory cannot decrypt `auth`, because it is ECIES-encrypted to Frankfurt's static key. She can send an `ack`, but
   she does not know the initiator's ephemeral public key or nonce, so she cannot compute `aes-secret` and `mac-secret`.
   Her first frame (`Hello`) fails the MAC check, and the home node disconnects.
2. The signed value is `static-shared-secret ^ initiator-nonce`. Computing `static-shared-secret` needs the initiator's
   static private key (or the recipient's). Only the owner of the static key named in `auth` can make the signature
   recover to an ephemeral key it actually holds, so the signature binds the static key to the ephemeral key and the
   nonce. A forger's signature recovers to a useless key, and its first frame then fails the MAC check.
3. 169 bytes of RLP body + 150 padding + 113 ECIES overhead + 2 size prefix = 434 bytes.
4. 1,000 is not a multiple of 16; padded to 1,008. Frame = 16 + 16 + 1,008 + 16 = 1,056 bytes.
5. Alphabetical order puts `abc` first: `abc/1` gets `0x10`-`0x14` (5 IDs), so `eth/72` starts at `0x15`.
   `GetBlockHeaders` is `0x15` + `0x03` = `0x18`.
6. Each MAC is computed from a Keccak state that has absorbed every earlier header and frame of that direction. A frame
   replayed later meets a different state, so its MAC no longer matches.
7. Both directions XOR their plaintext with the same keystream bytes at the same positions, so XORing the two
   ciphertexts cancels the keystream and leaves the XOR of the plaintexts; known plaintext on one side reveals the
   other. The fix is to derive a separate key or IV for each direction.
8. A small compressed message can claim a huge uncompressed size and exhaust the receiver's memory (a compression bomb).
   The receiver reads the varint length first and closes the connection if it exceeds 16 MiB.
9. 5 MiB = 5,242,880 bytes × 8 = 41,943,040 bits; / 20,000,000 bit/s ≈ 2.1 s.
10. She must break the ECIES keys of `auth` and `ack` (or the static keys) to learn the ephemeral public keys and
    nonces, then compute one ephemeral private key to get `ephemeral-key`, from which `aes-secret` and `mac-secret`
    follow. Forward secrecy rests on the hardness of the elliptic-curve discrete logarithm, which Shor's algorithm
    removes.

## Terms introduced

- **RLPx** - the encrypted, authenticated TCP transport of devp2p, named after RLP; current version 5.
- **devp2p** - the execution layer's network suite: discovery, node records, RLPx and the capabilities that run over it.
- **Initiator / recipient** - the node that opened the TCP connection / the node that accepted it.
- **Static key** - a node's long-lived secp256k1 key pair; its 64-byte public key is the node ID used by RLPx.
- **Ephemeral key** - a key pair created for one connection and deleted afterwards; the source of forward secrecy.
- **ECIES (Elliptic Curve Integrated Encryption Scheme)** - public-key encryption from ECDH, a KDF, AES and a MAC; in
  RLPx it adds 113 bytes to each handshake message.
- **`auth` / `ack`** - the two handshake messages of RLPx, sent by the initiator and the recipient.
- **Static shared secret** - the ECDH result of the two static keys; signed (XORed with the nonce) in `auth`.
- **`aes-secret` / `mac-secret`** - the 32-byte session keys for frame encryption and the frame MAC.
- **Implicit authentication** - assurance that only the right peer *can* compute the session key, without proof that it
  did until a protected message arrives.
- **Postel's law** - "be conservative in what you do, be liberal in what you accept"; the basis of EIP-8.
- **Frame** - the unit of RLPx transmission: encrypted header, header MAC, encrypted message, frame MAC.
- **WebTransport** - the browser interface to QUIC; the execution layer specifies it for connections from web pages.
- **`webtx`** - the capability with which a browser submits transactions to a node over WebTransport.
- **Keystream** - the byte sequence that CTR mode XORs with the plaintext; reusing it leaks plaintext.
- **Capability** - an application protocol identified by a name of up to eight ASCII characters and a version, such as
  `eth/72`.
- **`p2p` capability** - the base protocol present on every connection: `Hello`, `Disconnect`, `Ping`, `Pong`.
- **`Hello`** - the first message of each side, listing its protocol version, client ID, capabilities and node key.
- **Offset** - the first wire message ID of a capability's block; the capability's own message number is added to it.
- **Head-of-line blocking** - delay of later messages behind a large message that must be sent first.
- **Compression bomb** - a small compressed message that expands to an amount of data large enough to harm the receiver.

## Sources and further reading

Primary sources:

- "The RLPx Transport Protocol", <https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md> - the
  specification:
  ECIES, handshake, secrets, framing, MAC, capability messaging, `p2p` messages, known issues and change log.
- EIP-8, "devp2p Forward Compatibility Requirements for Homestead", <https://eips.ethereum.org/EIPS/eip-8> - the
  EIP-8 handshake format, the rationale for Postel's law, and the handshake test vectors used in 9.4 and 9.5.
- EIP-706, "DEVp2p snappy compression", <https://eips.ethereum.org/EIPS/eip-706> - the bandwidth measurements, the
  16 MiB rule, and the discarded alternatives.
- go-ethereum, <https://github.com/ethereum/go-ethereum> - `p2p/rlpx/rlpx.go` (handshake, padding, frames, MAC),
  `p2p/peer.go` (ping interval, offsets in `matchProtocols`, disconnect decoding), `p2p/server.go` (timeouts).
- Snappy compressed format description, <https://github.com/google/snappy/blob/master/format_description.txt> - the
  length header that makes the 16 MiB check possible.
- network-specs (formerly devp2p), <https://github.com/ethereum/network-specs> - issues #45, #71, #218 and #221 cited
  in this chapter; `transport/webtransport.md` and `execution/webtx.md`, the browser transport.
- PR #276, <https://github.com/ethereum/network-specs/pull/276> - the history of the browser transport and its review.
- PR #340, <https://github.com/ethereum/network-specs/pull/340> - the open draft of QUIC between nodes.

Research and discussion:

- M. B. Santos and D. Ferrin (Tectonic Labs), "Exploring Signature-Free Post-Quantum RLPx Handshake", 2026-03-17,
  <https://ethresear.ch/t/24413> - security properties of today's handshake and three KEM-based designs (Chapter 38).
- A. Bienvenido and G. Du, "Towards a Quantum-Safe P2P for Ethereum", PSE blog, 2025-04-22,
  <https://pse.dev/blog/towards_a_quantum-safe_p2p_for_ethereum> - size estimates for drop-in post-quantum handshakes.
- E. Allman, "The Robustness Principle Reconsidered", 2011, <https://queue.acm.org/detail.cfm?id=1999945> - cited by
  EIP-8 as a perspective on Postel's law.
