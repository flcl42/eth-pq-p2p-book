# Chapter 38. Secure channels and node identity after elliptic curves

> **In one paragraph.** Every connection between two Ethereum nodes starts with a handshake built on elliptic curves:
> ECIES in RLPx, ECDH and ECDSA in discv5, X25519 and secp256k1 signatures in libp2p's Noise and TLS. A quantum computer
> breaks all of them, but in two different ways and on two different clocks. This chapter first sorts the attacks:
> reading recorded sessions later, and pretending to be another node now. It then introduces the replacement tools
> (key encapsulation, hybrid key exchange, authentication by key encapsulation, large signatures) and redoes each
> protocol of Chapters 6, 8, 9 and 17 with them, counting bytes and round trips. For the execution layer and for
> discovery it follows the drafts of November and December 2026: QUIC with post-quantum node keys, and node records
> without a signature. It ends with the order of migration and its reasons, which Chapter 41 places into the larger
> migration plan.

**You need:** Chapter 6 (Transports and secure channels), Chapter 8 (Discovery on the execution layer), Chapter 9
(RLPx), Chapter 17 (libp2p as Ethereum uses it), Chapter 25 (The quantum threat). **You will meet again:** Chapter
32 (ethp2p I), Chapter 41 (Migration), Chapter 42 (The decision catalogue), Chapter 43 (Open problems).

## 38.1 What a quantum attacker can do to each handshake

### 38.1.1 Alice, Bob and an observer with a long memory

Alice runs the home node in Lisbon. Her execution client dials Bob's node in Frankfurt over RLPx, and her consensus
client opens a QUIC connection to Carol. Between them sits Mallory. Mallory is an internet provider, or a state, on
the path of the packets. Today she cannot read the encrypted sessions, and she cannot pretend to be Bob. She records
everything anyway, because disks are cheap.

Chapter 25 introduced a **cryptographically relevant quantum computer (CRQC)**: a quantum computer large enough to run
Shor's algorithm against 256-bit elliptic-curve keys. With a CRQC, a public key gives the private key. Chapter 25 also
separated the two threats that follow. Here we need them in a sharper form, because a handshake uses both kinds of
key at once:

- **Recorded-traffic decryption**, also called **harvest now, decrypt later (HNDL)**. Mallory stores a session today.
  Years later she breaks the key agreement of its handshake, derives the session keys and reads the session. This is
  a *passive* attack on *confidentiality*. It works on sessions recorded before Q-day, the day a CRQC exists.
- **Live impersonation.** Mallory computes the private key of a node's long-term identity and then answers handshakes
  as that node, or sits between two nodes as a **man in the middle (MITM)**: she runs one handshake with Alice while
  claiming to be Bob, and another with Bob while claiming to be Alice. This is an *active* attack on *authenticity*.
  It needs the private key at the time of the attack. Past handshakes are not affected.

The two attacks need different keys. Decryption needs the keys that produced the session secret. Impersonation needs
the identity key. Let us go through each handshake of Part II and Part IV and see which key gives what.

### 38.1.2 RLPx: one recording, several discrete logarithms

Chapter 9 explained the RLPx handshake. The initiator sends `auth`, encrypted with ECIES to the recipient's static
secp256k1 key. The recipient answers with `ack`, encrypted with ECIES to the initiator's static key. Each side
contributes an ephemeral key, and the session secrets come from the ECDH of the two ephemeral keys:

```text
ephemeral-key = ecdh.agree(ephemeral-privkey, remote-ephemeral-pubk)
shared-secret = keccak256(ephemeral-key ||
                          keccak256(nonce || initiator-nonce))
aes-secret    = keccak256(ephemeral-key || shared-secret)
mac-secret    = keccak256(ephemeral-key || aes-secret)
```

Mallory has the recording of Alice dialing Bob. Here is what she does with a CRQC, step by step:

1. Bob's public key is his node ID, published in his ENR. Shor gives her Bob's static private key.
2. With it she decrypts the ECIES layer of `auth`. Now she has Alice's static public key, Alice's nonce and the
   signature `sig`.
3. She computes `static-shared-secret = ecdh(Bob's private key, Alice's public key)` and recovers Alice's ephemeral
   public key from `sig`, exactly as Bob did (Chapter 9).
4. She decrypts `ack` the same way (Alice's static key is now known, so one more Shor run gives its private key) and
   learns Bob's ephemeral public key and nonce.
5. One more Shor run on either ephemeral public key gives `ephemeral-key`, then `aes-secret` and `mac-secret`. Every
   frame of the session is now readable.

The static keys in steps 1 and 4 are broken once per node and then reused for every recorded session of that node.
The ephemeral key in step 5 must be broken once per session. This is what forward secrecy means against a quantum
attacker: it does not prevent decryption, it only makes Mallory pay one Shor run per session instead of one per node.

> **Common mistake.** "RLPx has forward secrecy, so recorded sessions are safe." Forward secrecy protects past
> sessions when a *long-term* key is stolen later. It assumes that the *ephemeral* keys cannot be computed from their
> public values. Shor computes them. Against a CRQC, a classical forward-secret handshake protects nothing; it only
> raises the cost per session.

### 38.1.3 discv5: the session key from one packet

The discv5 handshake (Chapter 8) is cheaper to break. Node A sends its ephemeral public key in the handshake packet
(`eph-pubkey`, 33 bytes), behind a mask that anyone who knows B's node ID can remove. A derives the session keys from
the ECDH of that ephemeral key with B's static key:

```text
secret   = ecdh(dest-pubkey, ephemeral-key)
prk      = HKDF-Extract(salt = challenge-data, IKM = secret)
key-data = HKDF-Expand(prk,
             "discovery v5 key agreement" || node-id-A || node-id-B)
```

One Shor run on the ephemeral key, or one on B's static key, gives `secret`. Mallory also needs B's node ID and static
public key, which are in B's public ENR; everything else is in the recording.
The discv5 rationale already says that "the handshake is not forward-secure": B's static key alone opens every past
session with B. What Mallory learns is which node looked up which distances, which records were returned, and any
`TALKREQ` content. Chapter 46 (Section 46.6) traces this key derivation byte by byte with the specification's test
vectors.

### 38.1.4 Noise XX and TLS 1.3: the ephemeral key shares

libp2p's Noise XX (Chapter 17) starts with `-> e`: the initiator's 32-byte X25519 ephemeral key in clear. The
responder answers with its own ephemeral key and then sends its static key and identity payload encrypted. One Shor
run on the initiator's ephemeral key gives the `ee` and `es` secrets, which open the responder's static key and
identity. The last secret, `se`, protects the initiator's identity and enters the transport keys. It needs a second
run, on the responder's ephemeral key. So two Shor runs per session open the whole handshake. Mallory learns both peer
IDs (Noise hides them from a passive observer today) and all gossip on the connection.

TLS 1.3 on QUIC needs only one run. The `key_share` values are sent in clear: 32 bytes each for X25519. One Shor run on
either share gives the handshake and traffic secrets. There is one exception, and it matters: if the two peers
negotiated a hybrid group such as X25519MLKEM768 (Section 38.2.2), Mallory must also break a lattice problem that Shor
does not solve.

### 38.1.5 Live impersonation: the identity keys are public long before the attack

Now turn to the active attack. Mallory wants Alice to believe that Mallory is Bob. In every Ethereum handshake,
Bob's identity rests on one long-lived secp256k1 key:

- in RLPx, the static key of the ECIES encryption and of the static ECDH inside `auth`;
- in discv5, the static key behind the node ID and the ENR signature;
- in Noise and libp2p TLS, the identity key that signs the session's static key or certificate key.

These public keys are published in ENRs and peer IDs, often for years. Mallory can therefore compute Bob's private key
at leisure, long before the attack. During the attack she needs only a classical computer. A slow CRQC is enough; it
does not need to finish within a handshake timeout (1 s in discv5, 5 s by default in quic-go, the QUIC library of
go-libp2p and ethp2p). With the private keys of both Alice and Bob, Mallory can run two ordinary handshakes and relay
between them, a complete MITM.

Breaking an *ephemeral* key during a live handshake is a different matter. That would need a CRQC that finishes within
the timeout. We do not need to assume such a machine, because the static keys already give everything.

### 38.1.6 What matters for a public blockchain

Chapter 25 (Table 25.3) concluded that, for the chain itself, forgery is the threat, and for encrypted sessions, HNDL is
the threat. For the network layer we can be more precise.

**What a decrypted recording reveals.** Blocks, transactions, attestations and blobs are public anyway. The recording
adds metadata: which peer first sent a transaction to Alice (and so, often, the IP address of its sender), which
subnets Alice's beacon node subscribes to (a hint that it hosts validators), which peers looked for which node IDs in
discovery, and, for Noise, the peer IDs behind an encrypted connection. Much of this an observer can already estimate
today from timing, without any decryption (Chapter 24). And every peer of Alice sees the plaintext anyway, because
the channel only protects the link. So HNDL against gossip has a real but small value.

**What impersonation allows.** Impersonating an arbitrary node gains little: node IDs are free to create (the Sybil
problem of Chapter 4), and the defences already assume that many peers are hostile. Impersonating a *specific* node is
worth much more:

- the bootnodes whose keys are hard-coded into every client;
- the signing key of a DNS discovery tree (EIP-1459): one forged tree can send every new node to Mallory's peers;
- the static or trusted peers that an operator configured, for example the sentry nodes in front of a validator;
- the peers of a specific victim, to isolate it in an eclipse attack (Chapter 4).

So the two threats order themselves in two different ways:

Table 38.1 - Two orderings of the network threats

| Ordering by | First | Second | Reason |
|---|---|---|---|
| Damage | identity (impersonation) | confidentiality (HNDL) | impersonation of bootnodes and trusted peers enables eclipse attacks; HNDL reveals metadata only |
| Deadline | confidentiality (HNDL) | identity (impersonation) | recordings made before the fix stay readable forever; a forgery needs the CRQC at attack time |

This is the key result of the section, and the rest of the chapter returns to it. Authenticity of identities matters
more than confidentiality of gossip. But the confidentiality fix has the earlier deadline, and, as we will see, it is
also much cheaper. The two facts together explain the order of migration in Section 38.9.

Both orderings assume that only a CRQC can compute a private key from a curve's public key. In December 2026 that
assumption was publicly questioned, although no attack was published. Section 38.9.4 asks what would change if it
failed.

## 38.2 The tools

### 38.2.1 Key encapsulation instead of Diffie-Hellman

Every classical handshake in this book uses **Diffie-Hellman (DH)**: Alice and Bob each publish a public value, and
each combines its own private value with the other's public value to get the same secret. DH has a property that
handshake designers use everywhere: it is a **non-interactive key exchange (NIKE)**. If Alice knows Bob's static public
key, she can compute a secret shared with Bob without any message from Bob. RLPx's `auth` and discv5's handshake
packet both rely on this.

The standard post-quantum replacement is a **key encapsulation mechanism (KEM)**, a set of three functions:

```text
KeyGen()       -> (pk, sk)       Bob makes a key pair
Encaps(pk)     -> (ct, k)        Alice makes a secret k and a ciphertext ct
Decaps(sk, ct) -> k              Bob recovers k from ct
```

A KEM is not a NIKE. Bob's secret depends on a ciphertext that only Alice can produce, so Bob must receive something
from Alice before he knows the secret, and for a secret that both sides contribute to, each side must encapsulate to
the other. The PSE survey of 2025 states the consequence for Ethereum directly: the KEM-based construction "is not a
NIKE, so it requires roundtrips".

**ML-KEM** is the lattice-based KEM that NIST standardised in FIPS 203 (it was called Kyber before). Its sizes are
much larger than those of X25519:

Table 38.2 - Key exchange sizes (bytes)

| Scheme | Public key (encapsulation key) | Ciphertext | Shared secret |
|---|---|---|---|
| X25519 (DH) | 32 | 32 (the other side's public key) | 32 |
| ML-KEM-512 | 800 | 768 | 32 |
| ML-KEM-768 | 1,184 | 1,088 | 32 |
| ML-KEM-1024 | 1,568 | 1,568 | 32 |
| X25519 + ML-KEM-768 (X-Wing, X25519MLKEM768) | 1,216 | 1,120 | 32 |

The ML-KEM-768 row is the one that matters in practice: every proposal in this chapter uses it. One key exchange with
ML-KEM-768 costs 1,184 + 1,088 = 2,272 bytes, against 32 + 32 = 64 bytes with X25519, about 35 times more. Note
what does *not* grow: the shared secret stays 32 bytes, so everything after the handshake (AES-256, ChaCha20, the
frame MACs) stays as it is. As a client developer put it in the post-quantum Discord channel in April 2026, "PQC only
matters during the handshake, AES (at 256 bits) is already quantum secure".

### 38.2.2 Hybrid key exchange

ML-KEM is young compared with elliptic curves. When the proposals of this chapter were written, in 2025 and 2026,
that was the doubt: if a classical attack on ML-KEM appeared, a pure ML-KEM handshake would be weaker than today's.
A **hybrid key exchange** removes that risk: it runs a classical DH and a post-quantum KEM side by side and derives
the session key from both secrets. The result is secure if *either* part holds. The risk can come from either side,
and in December 2026 public doubt turned to the classical side (see below).

Two hybrids matter in this chapter. Both combine X25519 with ML-KEM-768, and both have the sizes of the last row of
Table 38.2:

- **X25519MLKEM768** is the TLS 1.3 key-exchange group. The client's `key_share` is the ML-KEM-768 encapsulation key
  plus an X25519 public key: 1,184 + 32 = 1,216 bytes. The server's share is the ML-KEM ciphertext plus its X25519
  public key: 1,088 + 32 = 1,120 bytes.
- **X-Wing** (Barbosa et al., eprint 2024/039) packages the same two parts as one KEM with the standard
  `KeyGen`/`Encaps`/`Decaps` interface: public key 1,216 bytes, ciphertext 1,120 bytes. The Tectonic RLPx proposal of
  Section 38.3 uses it.

**Both halves under doubt (December 2026).** Chapter 25, the account of December 2026, tells who said what and when.
For the hybrid argument, three groups of statements matter.

- *The lattice half.* On 30 November 2026 Anthropic published four papers with a formalisation in the Lean proof
  assistant. The main result is a quantum algorithm for **search Module-LWE**: recovering the secret of a Module
  Learning With Errors instance, the problem under ML-KEM and ML-DSA. For every fixed rank the algorithm runs in
  quasi-polynomial time. The README of the formalisation states its limit: "The results are asymptotic, and the
  algorithms are not practical for the parameter sets of ML-KEM and ML-DSA." Cloudflare (1 December) called it a
  **galactic algorithm**: faster in theory than the alternatives, but slower for every input size of practical
  interest. Its estimate for ML-DSA is a cost "of the order of 2^x, for values of x greater than a thousand", against
  a target of 2^128.
- *The elliptic-curve half.* On 3 December 2026, on the All Core Devs execution call #250 (ACDE #250), Justin Drake of
  the Ethereum Foundation said: "We're looking at classical attack, so no quantum computer required on elliptic
  curves." On X the same day he wrote that secp256k1 "can no longer be considered unconditionally safe" and that "the
  attack runtime is not public". On 2 December the cryptographer Filippo Valsorda read an advisory of the US National
  Security Agency (NSA). His conclusion: "256-bit elliptic curves (P-256 and Curve25519/X25519/Ed25519) are likely
  broken or significantly weaker than we thought", while "ML-DSA and ML-KEM are doing fine". He calls this "reading
  between the lines". We could not read the advisory itself (its server refused our requests), so its wording reaches
  us only through his quotations.
- *The AI laboratories.* On 5 December Anthropic and OpenAI wrote that they had found "weaknesses in some of the
  cryptography that protects the internet". These "do not affect NIST's post-quantum standards", and they are
  "unrelated to Anthropic's recent papers on lattice cryptography".

On ACDE #251 (17 December) Drake added an update. A team of seven cryptanalysts now works on the question with him. He
spoke of "generic baseline results that apply to all of the curves", which are "quite scary from an asymptotic
standpoint" (00:08:29), and said: "we have some results that beat the public state of the art" (00:09:36). He published
no attack and no number.

On 23 December 2026 we know of no published attack on elliptic curves and of no broken key. The lattice attack that was
published is far from practical. So the two halves now carry doubts of different kinds. Against the lattice half there
is a published quantum algorithm that does not work at real sizes; against the curve half there is an announced
classical attack that nobody can examine. The property "secure if either part holds" does not change. What changes is
which part a designer may treat as the safe one. The proposals of 2025-2026 treated X25519 as the proven half and
ML-KEM as the new half that needed a backup. A reader in December 2026 must allow for the opposite case as well, and a
hybrid covers both.

One more idea came from the lattice side. Vitalik Buterin wrote on 1 December that ring LWE and module LWE "get hit,
but regular LWE remaind [sic] untouched". A reply to his post, written about stealth addresses, proposed FrodoKEM,
a KEM built on plain LWE, as a backup suite next to ML-KEM-768. Its price is size: FrodoKEM-640 has 9,616-byte
public keys and 9,752-byte ciphertexts, about eight and nine times the ML-KEM-768 sizes (9,616 / 1,184 ≈ 8.1;
9,752 / 1,088 ≈ 9.0). No proposal in this chapter includes it.

> **Design decision: hybrid or pure post-quantum key exchange**
>
> - **The question.** When a handshake adds ML-KEM, should it keep the classical X25519 (or secp256k1) exchange next
>   to it? Every proposal of 2025-2026 had to answer this. The statements of December 2026 asked the question again
>   from the other side: is the classical half still worth keeping?
> - **The options.** (a) Pure ML-KEM. (b) Hybrid: classical DH plus ML-KEM, secret derived from both. (c) Pure
>   classical until a CRQC is near.
> - **The choice and the reason.** (b), everywhere. TLS libraries ship X25519MLKEM768; the libp2p Noise proposal
>   (libp2p/specs#723, June 2026) mixes ML-KEM-768 into the Noise chain "alongside the X25519 DHs" and "stays secure if
>   either primitive holds"; the Tectonic RLPx proposal uses X-Wing "to provide hybrid security"; the draft for QUIC
>   between nodes (December 2026, Section 38.3.6) requires support of X25519MLKEM768. The PSE survey of
>   2025 calls composite (hybrid) keys "a strong recommendation from the IETF pquip team", because "PQ algorithms are
>   still under scrutiny and may be vulnerable". December 2026 did not change the choice, because a hybrid also covers
>   the new direction of doubt: if X25519 is weaker than believed, the ML-KEM half still protects the session.
>   On 2 December Valsorda quoted the NSA: "If needing a hybrid key exchange, configure according to IETF RFC 10024
>   specifications." RFC 10024 (August 2026) is the standard that defines X25519MLKEM768 for TLS 1.3. He reads this as
>   saying "that you can use the X25519MLKEM768 hybrid key exchange since it's the most widely available solution", and
>   his own advice is: "get your TLS connections to X25519MLKEM768".
> - **If we had chosen differently.** (a) would gain simplicity: one primitive to implement and audit, 64 bytes less
>   on top of about 2,272, and no dependence on a curve whose classical strength was publicly questioned in December
>   2026. Tectonic's own third protocol (Section 38.3.4) is "quantum only", and the NSA's CNSA 2.0 suite, as Valsorda
>   describes it, requires ML-KEM-1024. But (a) would lose the second line of defence: every session would rest on
>   module-LWE alone, the problem that the galactic algorithm of 30 November attacks in theory. With (c), every
>   session recorded until the switch stays exposed to a future CRQC, and its whole protection rests on the curve
>   half, the half that was publicly doubted in December 2026.
> - **Status.** Hybrid TLS: on mainnet consensus-layer QUIC connections where both peers' libraries support it
>   (Section 38.6). Hybrid Noise, hybrid RLPx and QUIC between execution nodes: proposed. No proposal dropped the
>   classical half after the statements of December (checked on 23 December 2026).

### 38.2.3 Authentication with a KEM

A handshake must also authenticate: Alice must know that she talks to Bob. Classical handshakes do this in two ways.
RLPx and discv5 do it partly with static DH: only Bob's static private key can compute the secret, so only Bob can
read Alice's message. Noise and TLS do it with signatures: Bob's identity key signs something bound to the session.

A KEM can do the first job. If Alice encapsulates a secret to Bob's long-term KEM public key, only Bob can
decapsulate it. The Tectonic proposal uses two precise terms for what this gives, from the framework of Guilhem et al.
(2019):

- **Implicit key authentication**: "Only the intended peer *could* compute the session key (because only they hold the
  private key). However, you have no proof that they actually did."
- **Explicit key authentication**: "You obtain evidence that the peer *has* computed the same session key." This comes
  from **key confirmation**: one side sends a MAC computed with the session key, and the other side checks it.

The composition rule is short: implicit authentication plus key confirmation gives explicit authentication. The cost
of KEM-based authentication is a round trip and a known key. Alice can encapsulate to Bob only if she already has
Bob's public key, and that key is now 1,216 bytes instead of 64. Section 38.4 shows why this collides with discovery.

### 38.2.4 Large signatures

The other way to authenticate is to keep signatures and make them post-quantum. Table 38.3 lists the candidates that
appear in the networking discussions. Chapters 26 and 39 explain how these schemes work; here only their sizes matter.

Table 38.3 - Signature sizes against today's secp256k1 (bytes)

| Scheme | Public key | Signature | Key + signature | Source of the sizes |
|---|---|---|---|---|
| secp256k1 ECDSA (today) | 33 (compressed) | 64-65 | 97-98 | devp2p specs |
| Falcon-512 (FN-DSA) | 897 (with the header byte) | 666 (padded) | 1,563 | PSE 2025 |
| ML-DSA-44 | 1,312 | 2,420 | 3,732 | libp2p/specs PR #710, EIP-8355 |
| ML-DSA-65 | 1,952 | 3,309 | 5,261 | same |
| ML-DSA-87 | 2,592 | 4,627 | 7,219 | same |
| leanXMSS (consensus drafts, Chapter 26) | 40 | 2,264 | 2,304 | `ethereum/lean-xmss`, state of 22 December 2026 |
| leanSPHINCS (EIP-8141, Chapter 39) | 40 | 6,772 | 6,812 | EIP-8141 Draft, `LEANSPHINCS_VERIFIER`, state of 22 December 2026 |

Two facts stand out. First, the smallest post-quantum key plus signature, Falcon-512 at 1,563 bytes, is 16 times
today's 98 bytes. Second, the hash-based schemes that Ethereum prefers for validators and accounts are poor candidates
for a handshake, although their keys have only 40 bytes. leanSPHINCS has the largest signature of the table. leanXMSS
is smaller than ML-DSA-44, but it is stateful and has a limited number of one-time leaves, and a node signs a
handshake for every connection; that would turn connection churn into key exhaustion. A leanSPHINCS key is limited
too: 130,687 signing requests in its standard profile (Section 39.8), which a node with 1,000 new connections a day
would use up in about 131 days (our arithmetic). Both schemes are under audit. A survey of consensus-layer networking
by the Nyx Foundation (ethresear.ch, October 2026) observes the result: "the size limits of the P2P layer make
lattice-based schemes the de facto standard candidates for networking", while hash-based schemes are promoted for
consensus signatures.

> **Design decision: KEM-based authentication or large signatures**
>
> - **The question.** How should a post-quantum handshake prove a node's identity? Open for devp2p since the PSE
>   survey (April 2025); asked again for libp2p in 2026, and for both layers in December 2026.
> - **The options.** (a) Replace each ECDSA signature by a post-quantum signature. (b) Bind node identity to a
>   long-term KEM key and authenticate by encapsulation plus key confirmation, with no signatures at all (Tectonic Labs,
>   March 2026). (c) Keep classical signatures for now and fix only the key exchange (libp2p proposals of 2026).
> - **The choice and the reason.** Not decided, but the newest drafts of both layers take (a) with ML-DSA inside TLS
>   1.3 (Sections 38.3.6 and 38.6.2). The reason is reuse: TLS defines the whole flow, and libraries implement it. Felix
>   Lange (Geth) wrote about discovery: "I don't want to design a PQ-Noise handshake just for this protocol". Tectonic's
>   argument for (b): a KEM is needed for key exchange anyway, so using it also for authentication avoids a second
>   large primitive; their recommended handshake is about 7 KB. The libp2p argument for (c): authentication "cannot be
>   broken retroactively", so it can wait.
> - **If we had chosen differently.** (a) is the largest: about 18.6 KB were measured for a full handshake with
>   ML-DSA-44. (b) is smaller and needs one primitive, but it costs a round trip, it needs the peer's 1,216-byte KEM key
>   before the handshake, and it gives up something signatures give for free: a record or packet signed once can be
>   checked by anyone later, a KEM proof convinces only the peer in the session. TLS has no standard for (b); a draft
>   (AuthKEM) exists. (c) costs nothing now and leaves the whole identity problem for later.
> - **Status.** (c) is the de facto state of libp2p on mainnet. (a) is proposed for QUIC between nodes (network-specs PR
>   #340, ML-DSA-44) and for libp2p peer IDs (libp2p/specs PR #710, ML-DSA). (b) is proposed for RLPx only.

## 38.3 RLPx

### 38.3.1 Today: about 800 bytes in one round trip

Chapter 9 followed the RLPx handshake byte by byte. Its size is dominated by ECIES and by the random padding of EIP-8.
ECIES adds 65 + 16 + 32 = 113 bytes (ephemeral public key, IV, MAC) to each message. go-ethereum adds 100 to 199
bytes of padding. With a 2-byte size prefix and the RLP bodies of Chapter 9, the arithmetic is:

```text
auth = 2 + 113 + 169 (RLP body) + 100..199 (padding) = 384..483 B
       (body: sig 65, pubkey 64, nonce 32, version)
ack  = 2 + 113 + 102 (RLP body) + 100..199 (padding) = 317..416 B
       (body: ephemeral pubkey 64, nonce 32, version)
```

Together that is 701 to 899 bytes, the figure of Chapter 9. The text of the Tectonic Labs post (Section 38.3.3)
says "800 B"; its Fig. 4 labels the messages 385-485 and 312-412 bytes (697-897 in total), a few bytes off
go-ethereum's real sizes. Call it **about 800 bytes in two messages**. The handshake takes one round trip after the
TCP connection is open, and the first `Hello` frame can follow the `ack` immediately.

Two properties of today's handshake matter for the comparison (Chapter 9 has the details). First, it hides the
initiator's identity from a passive observer: Alice's public key travels inside the ECIES encryption. Second, its
authentication is asymmetric. The `sig` field is made with the initiator's *ephemeral* key over
`static-shared-secret XOR initiator-nonce`, so only the holder of Alice's static key can make a signature that
recovers to an ephemeral key it controls. The Tectonic post counts this as explicit authentication of the initiator.
In practice the recipient has no check that can fail before it answers: a forged `auth` still recovers to *some*
key, and the forgery shows only when the initiator's first frame fails the MAC check. The recipient proves itself
even later. The post calls this "only implicit authentication for the recipient" in one sentence, and in another
says that RLPx does not give even implicit recipient authentication, because "the initiator does not check whether
the recipient was able to decrypt the initiator's ephemeral public key". Inside the two handshake messages that is
true: the first valid frame MAC from the recipient is the only evidence.

### 38.3.2 The drop-in replacement: about 20 KB

The PSE survey of April 2025 sketched the obvious repair: replace each signature by FN-DSA (Falcon) and each ECDH by
ML-KEM, "2 × FN-DSA + ML-KEM + 2 × ML-KEM", and estimated "~20 KB additional overhead". The post does not show the
arithmetic. The estimate is still useful as an upper reference point: it is the price of keeping the structure of
RLPx and changing only the primitives.

### 38.3.3 A signature-free design: identity is a KEM key

In March 2026, Manuel B. Santos and Danno Ferrin of Tectonic Labs asked a different question on ethresear.ch: "can we
remove signatures from the execution P2P layer entirely?" Their answer starts with identity. A node's long-term key
becomes a KEM key pair (X-Wing), and its node ID becomes a hash of the public key:

```text
nodeId = Keccak512(ID-HASH-DOMAIN || pk_KEM)        64 bytes
```

The hash keeps the ID at 64 bytes "regardless of the KEM type", which matters for UDP discovery (Section 38.4). The
post describes today's ID as `Keccak512(x || y)` of the secp256k1 key. That is not what the devp2p specifications say:
in RLPx and discv4 the node ID is the raw 64-byte public key, and in discv5 it is `keccak256(x || y)` (Chapter 8). The
change is therefore bigger than the post suggests: the RLPx node ID stops being a public key at all.

The consequence is immediate. Today Alice reads Bob's public key from his node ID and can encrypt `auth` to it at
once. With a hashed ID she knows only the hash. She must first obtain Bob's 1,216-byte KEM public key and check it
against the ID. In all three Tectonic protocols, Bob sends it as the first message, `init`, and Alice checks
`Keccak512(ID-HASH-DOMAIN || r_pk) == r_id`.

The post then builds three handshakes. Its figures contain size slips that a reader pointed out on the thread in
August 2026 (still without an answer on 23 December 2026); we recompute every message from the field sizes of Table
38.2 (X-Wing public key 1,216 bytes, ciphertext 1,120 bytes, nonce 32 bytes, HMAC-Keccak256 tag 32 bytes).

### 38.3.4 Three KEM handshakes

**Protocol 1: implicit authenticated key exchange (AKE).** An **authenticated key exchange (AKE)** is a handshake that
both agrees on a key and authenticates the peers. In Protocol 1, each side encapsulates to the other's long-term key,
and the session key combines the two secrets `k_i || k_r`.

```mermaid
sequenceDiagram
    participant Alice as Alice (initiator)
    participant Bob as Bob (recipient)
    Bob->>Alice: init = r_pk (1,216 B)
    Alice->>Bob: auth = i_pk || ctxt_i || nonce_i (2,368 B)
    Bob-->>Alice: ack = ctxt_r || nonce_r (1,152 B)
    Note over Alice,Bob: total 4,736 B
```

Bob speaks first: his `init` carries the KEM public key that Alice needs. Each arrow gives the fields of the message
and its size.

`auth` = 1,216 + 1,120 + 32 = 2,368 bytes and `ack` = 1,120 + 32 = 1,152 bytes (the figure says 1,153 and 4,737).
The authors list its weaknesses themselves: "no forward secrecy, since the shared secrets are directly encapsulated
using long-term static keys", and "only implicit authentication". With Bob's static secret key, every recorded
session with Bob opens, the same weakness as discv5 today.

**Protocol 2: explicit AKE.** This follows NIST SP 800-227 (Fig. 11). Alice adds an ephemeral KEM key pair for forward
secrecy, and both sides add key confirmation:

```mermaid
sequenceDiagram
    participant Alice as Alice (initiator)
    participant Bob as Bob (recipient)
    Bob->>Alice: init = r_pk (1,216 B)
    Note over Alice: check Keccak512(ID-HASH-DOMAIN || r_pk) == r_id
    Note over Alice: KeyGen -> (e_i_sk, e_i_pk)<br/>Encaps(r_pk) -> (ctxt_i, k_i)
    Alice->>Bob: auth = i_pk || e_i_pk || ctxt_i || nonce_i<br/>(3,584 B)
    Note over Bob: Decaps -> k_i<br/>Encaps(i_pk) -> (ctxt_r, k_r)
    Note over Bob: Encaps(e_i_pk) -> (e_ctxt_r, e_k_r)
    Note over Bob: tag_r = HMAC-Keccak256(k_i,<br/>[i_id, r_id, r_pk, auth])
    Bob-->>Alice: ack = ctxt_r || e_ctxt_r || tag_r || nonce_r<br/>(2,304 B)
    Note over Alice: check tag_r<br/>(Bob is explicitly authenticated)
    Note over Alice: tag_i = HMAC-Keccak256(mac-secret,<br/>[.., auth, ack])
    Alice->>Bob: conf = tag_i (32 B)
    Note over Alice,Bob: RLPx frames, as today (AES-256-CTR)
    Note over Alice,Bob: total 7,136 B
```

The notes are the computations of each side between two messages. After `conf`, both sides hold the session
secrets and switch to the RLPx frames of today.

The arithmetic:

```text
auth  = 1,216 + 1,216 + 1,120 + 32  = 3,584 B  (figure: 3,552)
        i_pk  e_i_pk  ctxt_i  nonce
ack   = 1,120 + 1,120 + 32 + 32     = 2,304 B  (figure: 2,528)
        ctxt_r e_ctxt_r tag_r nonce
conf  = tag_i                       =    32 B  (figure: 256)
total = 1,216 + 3,584 + 2,304 + 32  = 7,136 B  (figure: 7,552)
```

The figure counts each 256-bit tag as 256 bytes, and its `auth` is 32 bytes short (either the nonce is missing or the
ephemeral key was counted as a bare ML-KEM key of 1,184 bytes). The reader's corrected total of 7,136 bytes agrees
with our count.

The session secret is `ephemeral-key = keccak256(k_i || k_r || e_k_r)`, and from there the post's Fig. 6 continues
the RLPx chain of Section 38.1.2 unchanged (`shared-secret`, `aes-secret`, `mac-secret`). The post does not discuss
the frame layer; since it derives the same two secrets, we read it as keeping the frame layer of Chapter 9, with its
known flaws. The ephemeral secret `e_k_r` gives forward secrecy; the two tags give explicit authentication of both
sides. No signature appears anywhere.

**Protocol 3: explicit deniable AKE (DAKE) with a double-KEM.** A **double-KEM** encapsulates one secret to two public
keys (here the long-term and the ephemeral key) in one compressed ciphertext. The authors take the Maul construction
(Beguinet et al., eprint 2025/1755), Category 3: public key 1,240 bytes, ciphertext 1,440 bytes. The flow is that of
Protocol 2 with `ctxt_r || e_ctxt_r` replaced by one ciphertext:

```text
init = 1,240
auth = 1,240 + 1,240 + 1,440 + 32 = 3,952 B
ack  = 1,440 + tag 32 + nonce 32  = 1,504 B   (figure, 256-B tag: 1,728)
conf = 32 B                                    (figure: 256)
total = 1,240 + 3,952 + 1,504 + 32 = 6,728 B   (figure: 7,176)
```

The correction of Protocol 3 is our arithmetic, by the same rule as the reader's correction of Protocol 2. Maul has
no implementation. The authors benchmarked a similar construction, Rebar, against two ML-KEM-512 operations: key
generation 135.09 µs against 15.22 µs, encapsulation 159.01 µs against 16.85 µs, decapsulation 172.86 µs against 19.85
µs, about 9 times slower. Protocol 3 is also "quantum only": it is not hybrid.

Table 38.4 - RLPx handshakes compared (sizes in bytes, recomputed from field sizes)

| Handshake | Messages | Round trips after TCP | Bytes | Forward secrecy | Initiator auth | Recipient auth |
|---|---|---|---|---|---|---|
| RLPx today (secp256k1) | 2 | 1 | ~700-900 | classical only | explicit (checked at the first frame MAC) | none inside the handshake; first frame MAC |
| PSE drop-in (Falcon + ML-KEM) | not given | not given | ~20 KB extra (estimate) | yes | explicit | not given |
| Tectonic P1, implicit AKE (X-Wing) | 3 | 1.5 | 4,736 | no | implicit | implicit |
| Tectonic P2, explicit AKE (X-Wing) | 4 | 2 | 7,136 | yes | explicit | explicit |
| Tectonic P3, explicit DAKE (Maul) | 4 | 2 | ~6,728 | yes | explicit | explicit |

> **Design decision: which KEM handshake for RLPx**
>
> - **The question.** Of the three signature-free handshakes, which one should replace RLPx's `auth`/`ack`? Asked by
>   the Tectonic Labs post, March 2026.
> - **The options.** Protocol 1 (implicit, 3 messages, about 4.7 KB), Protocol 2 (explicit with an ephemeral KEM, 4
>   messages, about 7.1 KB), Protocol 3 (double-KEM, 4 messages, about 6.7 KB, no implementation).
> - **The choice and the reason.** The authors recommend Protocol 2: it "achieves all the desired security properties
>   (forward secrecy + explicit key authentication) while relying only on standard, well-understood hybrid KEM
>   constructions". The extra round trip is accepted because "the handshake occurs only once per peer connection and
>   Ethereum nodes maintain long-lived peer connections". Protocol 3's savings are "relatively modest" given "lack of
>   mature implementations, and non-trivial computational overhead".
> - **If we had chosen differently.** Protocol 1 saves 2,400 bytes and one message, but a node whose static key leaks
>   (or is broken later) exposes every recorded session, which is exactly the HNDL problem the migration is meant to
>   solve. Protocol 3 would save about 400 bytes per handshake (7,136 - 6,728), which for a node with 100 peers is
>   about 40 KB per full rebuild of its peer set, at roughly 9 times the KEM computation and without the hybrid
>   protection.
> - **Status.** Proposed (ethresear.ch post; no EIP and no pull request in the network-specs repository on 23 December
>   2026). The size figures in the post still contain the errors corrected above.

### 38.3.5 What the extra round trip and the extra bytes cost

Use the reference network. Alice in Lisbon dials Bob in Frankfurt; take one round trip as 100 ms, and between
continents up to about 400 ms (twice the one-way latency of the reference network). Count from the moment Alice
sends her TCP `SYN`:

```text
              today                         Tectonic Protocol 2
t = 0 RTT     SYN ->                        SYN ->
t = 1 RTT     <- SYN-ACK; auth ->           <- SYN-ACK; ACK ->
t = 1.5 RTT                                 (Bob sends init on accept)
t = 2 RTT     <- ack; Hello ->              <- init; auth ->
t = 3 RTT                                   <- ack; conf, Hello ->
```

Alice's first `eth` message leaves one round trip later: 100 ms in Europe, up to about 400 ms across continents. For
a connection that lives for hours, that is negligible. The bytes are small too. Rebuilding a peer set of 100 peers
costs 100 × 7,136 ≈ 714 KB instead of 100 × 800 = 80 KB. Each side sends about half; at the home node's 20 Mbit/s
upload, 357 KB take about 0.14 s.

The design has two costs that the post does not discuss; both are our own reading of its message layouts. First,
`auth` carries `i_pk` in clear, so a passive observer learns which node is dialing, which today's ECIES encryption
hides. Second, the dialer's identity cannot be checked until `conf`, so Bob performs two encapsulations and one
decapsulation for anyone who opens a TCP connection. ML-KEM is fast (about 8-10 µs per ML-KEM-512 operation, by the
Rebar benchmark's baseline of 15-20 µs for two operations), so this is not a serious denial-of-service lever, but it
is a change from today.

### 38.3.6 The other road: QUIC with post-quantum node keys

A second option leaves the RLPx handshake behind. Felix Lange's first QUIC draft (pull request #276, July 2026) became
a transport for browsers, WebTransport, and was merged on 8 December (Chapter 9). For connections between nodes there
is a second draft, `transport/quic.md`: pull request #340 of `ethereum/network-specs` (the new name of the devp2p
repository), opened on 15 December 2026. Felix Lange and Bosul Mun presented it on the P2P networking call #13 the next
day, as a direction to agree on for the execution and the consensus layer. It is an early text with several open points.

- **Identity.** The node key is an ML-DSA-44 key. The node ID "is computed by hashing the ML-DSA public key". During a
  transition the ENR keeps the "v4" scheme with secp256k1 and also carries the hash of the node's TLS certificate, in
  the entry `qh`.
- **Key exchange.** TLS 1.3, with support of X25519MLKEM768 required.
- **Authentication.** Both nodes present a self-signed certificate, and the key in it is the ML-DSA-44 node key itself.
  Each side signs the handshake with this key (TLS `CertificateVerify`) and compares the hash of the other side's
  certificate with the `qh` entry of that node's ENR.
- **Record exchange.** The client writes its own node ID and the hash of the server's ENR that it knows into the first
  TLS message. The server sends its current ENR if this hash is old. The place is unusual: an extra entry in the list
  of application protocols (ALPN). Lange explained why: it is "the only point where we can actually tunnel some
  information inside of the TLS handshake" (01:13:00).

The last point has a price that the draft does not discuss (our reading). The first TLS message is not protected
against an observer on the path. So an observer learns which node is dialing, which RLPx hides today.

The sizes follow from Table 38.3. Each side sends one key and two signatures, the self-signature of the certificate and
the one over the handshake: 1,312 + 2 × 2,420 = 6,152 bytes. With both sides and the hybrid key shares of 2,336 bytes
this makes 14,640 bytes. The user `MysticRyuujin` measured such handshakes with quic-go and Go 1.27 (issue #294, 7
December 2026) on one machine, with certificates on both sides, 1,280-byte datagrams and 50 ms of added round-trip time.
The bytes are UDP payload, so certificate fields, QUIC headers and padding, and acknowledgements come on top of our
14,640 bytes:

| Configuration | Client to server | Server to client | Round trips until the client is done |
|---|---|---|---|
| ECDSA P-256 + X25519 | 2.6 KB | 1.3 KB | 1 |
| ML-DSA-44 + X25519MLKEM768 | 10.5 KB | 8.1 KB | 2 |
| the same, resumed session | 7.7 KB | 1.6 KB | 1 |

The second round trip comes from a rule of QUIC. Before a server has verified the client's address, it may send at most
three times the bytes that it received. Two datagrams of 1,280 bytes allow 3 × 2,560 = 7,680 bytes, and the server's
answer needs 8,100. Three remedies were tested: a token from an earlier connection, a resumed session, and slightly
larger first datagrams (1,350 bytes, which completed 548 of 550 dials to real nodes). After the handshake, Go's default
session ticket adds 4 to 6 KB more, because it contains the client's certificate.

Compare this with Tectonic's Protocol 2. The QUIC handshake is 18.6 / 7.1 = 2.6 times larger, but it is faster: 1 or 2
round trips in all, against one for TCP and two for the handshake. It also brings separate streams and a standard key
exchange. No client ships it, and no fork depends on it: the node keys of today stay in Izar.

## 38.4 Discovery and the Ethereum Node Record

The handshakes of Section 38.3 are TCP conversations: a few kilobytes more cost a little time. Discovery is
different. It runs over UDP in packets of at most 1,280 bytes, and the record it distributes, the **Ethereum Node
Record (ENR)**, may be at most 300 bytes. These two limits, not cryptography, decide what is possible.

### 38.4.1 discv4: a signature on every packet

Every discv4 packet (Chapter 8) starts with `hash (32) || signature (65) || packet-type (1)`. The 65-byte signature is
recoverable: the receiver computes the sender's public key, and so its node ID, from the signature itself. A
post-quantum signature cannot be recovered that way, so the key must travel too. With Falcon-512 the header alone
becomes:

```text
hash 32 + Falcon key 897 + Falcon signature 666 + type 1
                                             = 1,596 B  >  1,280 B
```

The packet overflows before it carries any data. The Tectonic post takes the other road and removes the signature:

```text
packet-header = hash (32) || nodeId (64) || packet-type (1)
              = 97 B (today: 98 B)
hash          = Keccak256(nodeId || packet-type || packet-data)
```

The hash is now only an integrity check; anyone can compute it. In the post's words: "Anyone can forge a discovery
packet claiming any nodeId." The ENR request and response messages of discv4 are dropped as well.

### 38.4.2 discv5: the handshake packet budget

discv5 signs only once per session, in the handshake packet. Its size is fixed by the specification: a 16-byte masking
IV, a 23-byte static header, `authdata` of `34 + sig-size + eph-key-size + len(record)` bytes, and the encrypted
message with its 16-byte AES-GCM tag. For the "v4" identity scheme, `sig-size = 64` and `eph-key-size = 33`. Assume a
FINDNODE message of about 20 bytes:

```text
today, no record:      16 + 23 + 34 + 64 + 33 + 20 + 16       =   206 B
today, 300-byte ENR:   206 + 300                               =   506 B
X-Wing, no signature:  16 + 23 + 34 + 0 + 1,120 + 20 + 16      = 1,229 B
X-Wing + Falcon sig:   1,229 + 666                           = 1,895 B > 1,280
```

A KEM ciphertext in the place of the ephemeral key still fits the packet, with 51 bytes to spare. It does not fit the
packet format: `sig-size` and `eph-key-size` are one byte each, so today's header can announce at most 255 bytes, and
a post-quantum handshake needs a new packet version. The ciphertext gives a session key that
only B can derive, so B is implicitly authenticated. But A is not authenticated at all: today's `id-signature` has no
room. Authenticating A with a KEM would need B to encapsulate to A's key, and A's 1,216-byte key does not fit in the
same packet either (1,229 + 1,216 = 2,445 bytes).

There is a second, less obvious limit; it is our own observation, not a statement from the sources. discv5 protects
against traffic amplification by answering unknown senders with a WHOAREYOU packet of 63 bytes, smaller than the
packet that triggered it. Any design in which B must send its 1,216-byte KEM key or a 1,120-byte ciphertext to an
unverified sender turns a small request into a response about 20 times larger (1,216 / 63 ≈ 19). So B's key must be
known to A *before* the first packet. Today it is, because the key is in B's ENR. With a post-quantum key it is not,
as the next section shows.

### 38.4.3 The 300-byte record

EIP-778 limits an ENR to 300 bytes because "records are relayed frequently and may be included in size-constrained
protocols such as DNS". Count a typical execution-layer record in RLP:

```text
signature 64 (+2)                             66
seq                                            1
"id" "v4"                              3 +  3 =  6
"ip" <4 bytes>                         3 +  5 =  8
"secp256k1" <33-byte compressed key>  10 + 34 = 44
"tcp" <port>  "udp" <port>             4 +  3 + 4 + 3 = 14
list header                                    2
total                                        141 B
```

Real records agree. The EIP-778 test record (without `tcp`) is 134 bytes, and the 18 mainnet consensus-layer
bootnode records measured in `experiments/wire-formats` are 134 to 185 bytes. A record with every current
consensus-layer entry (`eth2`, `attnets`, `syncnets`, `cgc`, `nfd`, `quic`) is about 234 bytes, 66 bytes below the
limit. A crawl of mainnet on 7 December 2026 (issue #294) found execution-layer records of at most 205 bytes; 4.5 % of
the 13,342 consensus-layer records had less than 36 bytes left. The identity part, key plus signature, is
33 + 64 = 97 bytes. Now swap it for each post-quantum candidate (sizes from Table 38.3; one or two RLP length bytes
more per field are ignored):

Table 38.5 - An execution-layer ENR with a post-quantum identity (bytes)

| Identity in the record | Identity bytes | Record size (141 - 97 + identity) | Fits 300? | Fits one 1,280-byte packet? |
|---|---|---|---|---|
| secp256k1 key + ECDSA (today) | 97 | 141 | yes | yes |
| Falcon-512 key + signature | 1,563 | ~1,607 | no | no |
| leanXMSS key + signature | 2,304 | ~2,348 | no | no |
| ML-DSA-44 key + signature | 3,732 | ~3,776 | no | no |
| leanSPHINCS key + signature | 6,812 | ~6,856 | no | no |
| X-Wing KEM key, no signature | 1,216 | ~1,260 | no | barely, with nothing else |
| hash of a key, no signature | 32 | ~76 | yes | yes, but the record is not authenticated |
| hash of a key and two certificate hashes, no signature (Section 38.4.4) | 96 | 135 (exact) | yes | yes, but the record is not authenticated |

(The PSE survey gives "~1.4 KB" for a Falcon record; it seems to count the key and signature as 1,328 bytes "for
transport". Our field count gives about 1.6 KB. Neither fits.)

> **Try it.** `experiments/wire-formats/enr.py` decodes real records and recomputes their size with post-quantum
> identities. Its measured output (`results/enr.txt`): the EIP-778 test record grows from 134 B to 1,604 B with
> Falcon-512 and to 3,773 B with ML-DSA-44; the synthetic full Fulu record grows from 234 B to 1,704 B and 3,873 B,
> three times the 1,280-byte discv5 packet. These agree with Table 38.5 within a few RLP length bytes.

The ENR format foresaw a change of key type. The mandatory `id` key names the **identity scheme**, the set of rules
for keys, signatures and node IDs, and new schemes "need implementation consensus" through an EIP (Chapter 8). Only
"v4" is specified. The mechanism is there, but no record that signs itself with a scheme of the sizes above fits
through it. The first concrete proposal, of 20 November 2026, therefore drops the signature (Section 38.4.4).

The effects reach beyond one record:

- **NODES responses.** A FINDNODE answer returns up to 16 records. Today they are already split over several packets
  (16 × 300 = 4,800 bytes > 1,280). With 1.6-3.8 KB records, a single record does not fit one packet, so UDP
  fragmentation or a new transfer method would be needed.
- **Crawling and a full network view.** Today the records of 10,000 peers need about 2 MB, so a node can store a full
  view of the network. With ML-DSA-44 records it would be 10,000 × 3,776 bytes ≈ 38 MB, before any crawl
  traffic. The devp2p networking call of 7 October 2026 recorded that "post-quantum ENR growth motivates moving away
  from full-network crawl assumption", one argument for the topic-based discovery (TopDisc) merged in June 2026.
- **DNS discovery.** EIP-1459 trees carry ENRs in DNS TXT records, which was one reason for the 300-byte limit; the
  tree root itself is signed with a secp256k1 key. A root signed with ML-DSA-44 is 3,311 characters long instead of
  171. In a test of December 2026 such roots resolved through two common resolvers, over TCP (issue #294).
- **Two identities on the consensus layer.** Consensus clients derive both the discv5 node ID and the libp2p peer ID
  from one secp256k1 key. The Nyx Foundation's inventory (October 2026) warns that if a post-quantum design separates
  them, "the node-ID-to-Peer-ID mapping must be authenticated and normative; client-local conventions would create
  identity-substitution and interoperability risks".

> **Design decision: node IDs as hashes of large keys**
>
> - **The question.** When the identity key grows to kilobytes, what is the node ID? It is the Kademlia position in
>   discovery, the value in an enode or a static-peer list, and the thing a dialer checks in the handshake.
> - **The options.** (a) The key itself, as in RLPx and discv4 today (64 bytes). (b) A hash of the key, as in discv5
>   (`keccak256(x || y)`, 32 bytes), libp2p for keys over 42 bytes (a SHA-256 multihash), the Tectonic proposal
>   (`Keccak512`, 64 bytes) and the QUIC draft of December 2026 (a hash of the ML-DSA key). (c) A short ID assigned by
>   a registry, for example a smart contract that stores public keys, which the PSE survey mentions as a way to
>   transmit "only the signature".
> - **The choice and the reason.** (b) in every post-quantum proposal. A post-quantum key cannot serve as a Kademlia
>   position or fit an enode string, and a hash keeps the XOR distance metric of Chapter 4 unchanged. libp2p already
>   does this: the ML-DSA peer-ID proposal notes that "Because all ML-DSA public key encodings are much larger than 42
>   bytes, ML-DSA peer IDs always use SHA-256 multihash."
> - **If we had chosen differently.** With (a), node IDs of 1,216-2,592 bytes would make every routing-table entry,
>   FINDNODE target and enode kilobytes long. With (c), identity would depend on chain state, which a node that is
>   still syncing does not have, and registration would cost gas. The honest cost of (b): a hash cannot be used to
>   encrypt or verify, so the full key must be delivered separately before authentication. That is the `init`
>   message and the extra round trip of Section 38.3.4, and the reason discovery cannot authenticate in one packet.
> - **Status.** Hashes are mainnet practice in discv5 and libp2p; hashes of KEM keys (Tectonic, March 2026) and of
>   ML-DSA keys (network-specs PR #340, December 2026) are proposed.

### 38.4.4 The proposal of November 2026: a record without a signature

On 20 November 2026 Felix Lange, the author of the ENR and main author of discv5, opened issue #294 in the network-specs
repository, "Post-quantum ENR/discv5". It answers the size problem of this section with three changes. It is a
proposal under discussion, not a specification.

**1. The record loses its signature.** A 32-byte hash of the node's post-quantum public key takes the place of the
signature. Compare the example record of the issue with today's:

```text
today                               issue #294
[ <64-byte signature>,              [ <32-byte public-key hash>,
  1,                                  1,
  "id",        "v4",                  "id",   "mlk7",
  "secp256k1", <33-byte key>,         "qh",   <64 bytes: two hashes>,
  "ip",        ...,                   "ip",   ...,
  "udp",       ... ]                  "udp",  ... ]
```

`qh` holds the hashes of the current and the next TLS certificate. Counted like the record of Section 38.4.3, the new
record has 135 bytes, 6 fewer than today.

**2. discv5 moves into QUIC datagrams.** Without a key in the record, the ECDH of today's discv5 handshake is
impossible. A TLS 1.3 handshake with ML-KEM-768 replaces it, the same as in the QUIC draft of Section 38.3.6. So a node
that meets a peer in discovery and later connects to it pays for one handshake only.

**3. Records are only as good as their source.** Nobody can check an unsigned record that a third node passes on. An
attacker could take Bob's record, change the address and increase the sequence number. Lange's rule is that a node
accepts a new version of Bob's record only from Bob, over a connection that has checked Bob's key. He argues that this
costs little, because discv5 already requires a node to contact Bob and see him alive before it passes his record on.

The discussion of the issue found four difficulties:

- **Filtering before dialing.** A consensus client reads `eth2` and `attnets` in a record to choose whom to dial. In an
  unsigned record these entries are only hints, and a wrong hint costs a dial.
- **Removal.** The bootnode program bootnodoor removes and bans a node when a relayed record shows the wrong fork. With
  unsigned records, any relaying node could trigger this against a healthy node. The rule "updates only from
  source" must cover removals too.
- **The transition.** Lange's first step keeps the signed "v4" record and adds the hash of the new key, 36 bytes. This
  is safe as long as the old signature is. But 605 of 13,342 consensus-layer records would then exceed 300 bytes, and
  geth, sigp/discv5, ChainSafe's discv5 and bootnodoor drop a whole NODES answer if one record in it is too large.
- **Load on bootnodes.** A discv5 handshake is a few hundred bytes today, and a full post-quantum one is about 18.6 KB.
  One mainnet bootnode completed 64 inbound handshakes per second. With Go's session tickets that would be about 0.8
  to 0.9 MB/s of upload. Nearly all of these handshakes came from nodes that it had met in the hours before. With room
  for 32,768 sessions instead of 1,024 the number fell to 5.4 per second, so a large cache of TLS sessions solves most
  of this.

> **Design decision: discovery without signatures**
>
> - **The question.** If no post-quantum signature fits a discovery packet or a 300-byte record, should discovery
>   still authenticate anything?
> - **The options.** (a) Post-quantum signed packets and records, with fragmentation or larger limits. (b) Unsigned,
>   hash-committed packets and records over UDP as today; the real identity check happens in the connection handshake
>   (Tectonic). (c) Unsigned records, but a discovery protocol that runs over QUIC, where kilobytes are cheap and every
>   contact authenticates the node (issue #294). (d) Reduce what discovery must carry: topic discovery instead of full
>   crawls.
> - **The choice and the reason.** Not decided, but (c) is where the work goes: the author of discv5 proposes it, and
>   his QUIC draft is made to carry discovery later. All designs agree that the record loses its signature. Tectonic's
>   reason: "an adversary can already locally generate many key pairs" (Marcus et al., 2018), so a signature in
>   discovery proves little. Lange's reason: the liveness check visits the node anyway. The PSE survey had already
>   concluded that "Discv5 over UDP appears impractical due to oversized ENRs and fragmented handshakes", and that
>   "perhaps QUIC could help".
> - **If we had chosen differently.** (a) multiplies discovery traffic: a NODES answer of 16 ML-DSA-44 records is
>   about 60 KB instead of at most 4.8 KB, and every forged packet costs a signature verification. With (b), Mallory
>   can fill routing tables with false addresses for real node IDs at no cost; each such entry costs a victim one
>   failed dial before it is discarded. Today Mallory can only add entries under her own IDs. (c) closes this for the
>   nodes that a node has contacted itself, but it gives up the advantages of plain UDP that Chapter 8 explained: one
>   socket without state per peer, and small packets. Lange named this as the hard part in software (P2P call #13,
>   01:18:55).
> - **Status.** (b) is proposed for discv4 (Tectonic, March 2026). (c) is proposed for discv5 and the ENR (issue #294,
>   open on 23 December 2026; no specification text). (d) is Specified in the discv5 documents (Chapter 46).

## 38.5 libp2p Noise

### 38.5.1 Today: 422 bytes in 1.5 round trips

Consensus clients that connect over TCP secure the connection with `Noise_XX_25519_ChaChaPoly_SHA256` (Chapter 17).
The three messages carry X25519 keys, and the identity payload carries the secp256k1 identity key and its signature
over `"noise-libp2p-static-key:" || noise_static_pubkey`. Table 17.2 counted 34 + 210 + 178 = 422 bytes with length
prefixes. Section 38.1.4 showed what a CRQC does to a recording of it: two Shor runs, one for each ephemeral key, open
everything, including the encrypted identities.

### 38.5.2 Hybrid Noise: a second protocol, not a new `/noise`

In June 2026, libp2p/specs issue #723 proposed "a new, separately negotiated handshake (not a change to `/noise`)",
and draft specification PR #727 (July 2026) made it concrete. It uses the XX pattern with Noise **Hybrid Forward
Secrecy (HFS)**, an extension of the Noise framework that mixes a KEM secret into the handshake next to the DH
secrets. The first message adds the initiator's ephemeral ML-KEM-768 encapsulation key (1,184 bytes). The second
message adds the responder's ML-KEM ciphertext (1,088 bytes), encrypted, so with a 16-byte tag. The third message is
unchanged. "Identity payload and signature are unchanged. Authentication stays classical (it cannot be broken
retroactively); only confidentiality is HNDL-sensitive."

Measured sizes, reported on PR #727 by an implementer, are "1,216, 1,200 and 64 bytes with an empty payload", and
1,306 bytes for message 2 with an Ed25519 identity payload. With Ethereum's secp256k1 payload of about 112 bytes:

```text
msg 1: 32 + 1,184                                + 2 = 1,218 B  (now   34)
msg 2: 32 + (1,088+16) + (32+16) + (112+16)      + 2 = 1,314 B  (now  210)
msg 3: (32+16) + (112+16)                        + 2 =   178 B  (now  178)
total                                                  2,710 B  (now  422)
```

The difference is 2,288 = 1,184 + 1,088 + 16 bytes, and the round trips stay at 1.5. Nothing crosses a 1,500-byte
packet, as the implementer noted. The computing cost is also small: the same implementer measured the hybrid
handshake at 1.24 times the classical one in Rust, 1.13 in Nim and 1.51 in JavaScript (10.7 in Python).

Getting there has taken care with details. The Noise protocol name is hashed into the handshake state, so two
implementations that spell it differently cannot finish a handshake. The name is
`Noise_XXhfs_25519+MLKEM768_ChaChaPoly_SHA256`, without hyphens in `MLKEM768`, because the Noise
naming rules allow only alphanumerics and `/`. By September 2026, four independent implementations (Rust, TypeScript,
Python, Nim, with four different ML-KEM libraries) completed 48 of 48 cross-implementation runs; a Go prototype
followed in December. The protocol id is still provisional: `/noise-mlkem768-hfs/0.1.0` in the draft, `0.2.0` in most
implementations after the rename. The Rust implementation (rust-libp2p PR #6481, off by default) pins a patched copy of
the `snow` Noise library until ML-KEM support ships in a `snow` release.

The lattice result of 30 November reached this draft too. An implementer measured what the next larger parameter set,
ML-KEM-1024, would cost: 3,344 instead of 2,480 bytes with empty payloads, and two TCP segments instead of one for the
first and the second message. The same comment advises to keep the draft at ML-KEM-768 and to give a 1024 suite its own
name.

### 38.5.3 The downgrade problem

A separate protocol id has a price. libp2p chooses the security protocol with multistream-select (Chapter 17), which
runs in plaintext before any handshake. A node offers `/noise-mlkem768-hfs/...` first and `/noise` second. An on-path
attacker can corrupt the first offer; the listener answers `na`, and both peers complete a normal classical `/noise`
handshake. An implementer demonstrated this with two js-libp2p nodes in September 2026 and checked that nothing
detects it afterwards: the chosen encrypter is "recorded locally on each side and never transmitted".

This is exactly the attack Mallory needs for HNDL: she does not have to break anything today, only make sure that the
session she records is classical. The only complete mitigation is a mode in which "`/noise` is neither offered nor
accepted", which the draft now recommends with a SHOULD. A weaker one was suggested in December: a node remembers which
peers have completed a hybrid handshake before and reports a later classical session with them. The general fix, an
identity signature that covers the handshake hash and the offered protocols, would be a change to `/noise` itself.

> **Design decision: a new Noise protocol beside `/noise` instead of changing `/noise`**
>
> - **The question.** How should libp2p add ML-KEM to Noise without a network-wide switch day? Raised in libp2p/specs
>   #723, June 2026.
> - **The options.** (a) A new, separately negotiated protocol id with one fixed hybrid suite, offered before
>   `/noise`. (b) Change `/noise` itself, for example by negotiating the KEM inside the handshake. (c) Leave Noise
>   classical and move consensus clients to QUIC, where TLS already negotiates hybrid groups.
> - **The choice and the reason.** (a), "keeping the spec's 'one id, one fixed suite' design": libp2p chose Noise in
>   2019 partly because it has no cipher negotiation (Chapter 17), and a new id keeps that property. Mixed fleets
>   fall back with "no flag day".
> - **If we had chosen differently.** (b) would break every deployed `/noise` peer, or it would reintroduce in-band
>   negotiation, the complexity that Noise was chosen to avoid. (c) costs nothing in Noise, but it leaves TCP
>   connections classical until TCP is retired or carries TLS; Ethereum is moving in this direction (Section 38.5.5).
>   The weakness of (a) is the silent downgrade of Section 38.5.3: until classical `/noise` is refused, an active
>   attacker can decide which sessions stay classical.
> - **Status.** Proposed: libp2p/specs PR #727 (open) and rust-libp2p PR #6481 (draft), both checked on 23 December
>   2026. We found no Ethereum client that uses hybrid Noise.

### 38.5.4 Post-quantum identities in Noise

For identity, libp2p/specs PR #710 (April 2026, open) proposes ML-DSA keys for peer identities: a new key type
`MLDSA = 4`, a one-byte prefix for the parameter set (`0x01` ML-DSA-44, `0x02` ML-DSA-65, `0x03` ML-DSA-87), and peer
IDs as SHA-256 multihashes. A competing pull request, #711, would instead add a generic PKIX key type. The Noise
pattern does not change; only the identity payload grows. Count it for ML-DSA-44 (key with its protobuf framing about
1,321 bytes, signature field about 2,423 bytes, so a payload of about 3,744 bytes):

```text
message 1:  1,218 B                                   (hybrid, as above)
message 2:  32 + 1,104 + 48 + (3,744 + 16) + 2  = 4,946 B
message 3:  48 + (3,744 + 16) + 2                = 3,810 B
total                                              9,974 B
```

With ML-DSA-65 (payload about 5,273 bytes) the same count gives about 13,000 bytes. A comment on PR #710 estimates
"XXhfs + ML-DSA-65 both sides ~9,400 B"; our field-by-field count is higher. The comment's own breakdown, "1,952 B
public key + 3,309 B signature + overhead, per side", already gives more than 10,500 bytes for the two identities
alone, so its total looks too low. Either way, identity costs three to four and a half times as many bytes as hybrid
key exchange, and the round trips stay at 1.5. Language support was a brake: PR #710 (April 2026) notes that Go had "no
public API" for ML-DSA as of Go 1.26. Go 1.27 can use ML-DSA-44 certificates in TLS (the measurement of Section 38.3.6).

Is a post-quantum Noise static key needed too? The libp2p authors first argued no: "in libp2p the Noise static key
doesn't prove who you are, the identity key signs it for that". A comment on PR #727 of 3 December 2026 found a gap.
The identity key signs only the static key, nothing of the session. If Mallory computes a node's X25519 static key, she
can replay the old signature and pass as this node for as long as the identity key lives. As long as identities are
elliptic-curve keys, this adds nothing, because she can compute the identity key as well. With post-quantum identities
it "becomes the weakest part of authentication". The fix is the one of Section 38.5.3: the signature must cover the
session.

### 38.5.5 How long does Ethereum need Noise?

Perhaps not long. The consensus specification still requires TCP with Noise as a fallback on 23 December 2026. On the
P2P networking call #13 (16 December) Lucas Saldanha (Teku) recalled the plan: support of QUIC is mandatory for
Glamsterdam, which reaches mainnet on 26 January 2027, "so eventually, in the next fork, we can deprecate" mplex and
the rest of the TCP stack (01:20:51). He added that this plan is older than the post-quantum work and must be looked at
again. Three opinions were on the table:

- Keep a TCP fallback, because some networks block or slow down UDP. Lighthouse would like to keep TCP with yamux.
- Give the TCP fallback TLS instead of Noise. Then the post-quantum work is done once: Lange said that "we can kind of
  do the same things for PQ that we want to do on the quick" (QUIC, 01:25:16). Lighthouse and Prysm can already use
  TLS over TCP.
- Design a post-quantum Noise handshake. Lange sees its advantage, free choice of the message pattern, but QUIC forces
  every client to solve the problem for TLS anyway (01:33:52).

No decision was taken. If TCP goes or changes to TLS, hybrid Noise will never be needed on Ethereum's consensus layer.

## 38.6 libp2p TLS on QUIC

### 38.6.1 Key exchange: hybrid when both sides support it

QUIC has been the primary consensus-layer transport since 6 July 2026 (Chapter 17). Its TLS 1.3 handshake chooses
the key-exchange group inside the handshake, so a TLS library can add a group without any change to libp2p. That is
what happened:

- go-libp2p uses Go's `crypto/tls` without setting the curve preferences, so it inherits Go's defaults. rust-libp2p
  PR #6568 states that "go-libp2p's tls implementation advertises hybrid X25519MLKEM768 key exchange in client hello"
  (the Go 1.24 release notes confirm that X25519MLKEM768 "is enabled by default when `Config.CurvePreferences` is
  nil", for modules that declare Go 1.24 or later).
- rust-libp2p PR #6568 (merged 31 July 2026) switched to rustls with the AWS-LC provider and `prefer-post-quantum`, to
  put X25519MLKEM768 first "while keeping interoperability with X25519". Lighthouse supports the group from version
  8.3.0.

How much of the network uses it? In November a client developer estimated "approximately 80%" on a call. In December
there was a measurement. `MysticRyuujin` ran one go-libp2p node on mainnet for just under 24 hours and recorded the
group of every QUIC connection (issue #294, 9 December 2026). Of the inbound connections, 96 % used X25519MLKEM768, and
of the outbound ones 76 %. The clients differ:

| Client | QUIC connections with X25519MLKEM768 |
|---|---|
| Prysm | 100 % |
| Caplin | 99 % |
| Lodestar | 97 % |
| Lighthouse | 57 % |
| Teku | 0 % |

Teku's transport library does not negotiate the group; the issue is open on 23 December 2026 (Teku #11932). The result
of one node is a sample, not a census, but it suggests that most of the consensus layer's QUIC traffic is already safe
from a later decryption. The hybrid group added about 1 ms at the median.

The bytes: the `key_share` values grow from 32 + 32 = 64 bytes to 1,216 + 1,120 = 2,336 bytes, 2,272 bytes more.
Chapter 17 counted the classical TLS messages of both sides at about 1.7 KB (libp2p's design notes say "less than 900
bytes", which fits one flight), and the whole QUIC handshake at about 3 to 3.6 KB on the wire, because RFC 9000
requires datagrams that carry Initial packets to be padded to 1,200 bytes. With the hybrid group the TLS messages
grow to about 4 KB. On the wire the growth is a little smaller than 2,272 bytes, because the larger ClientHello fills
padding that was sent anyway (it then needs two Initial datagrams); our rough estimate is 5 to 6 KB. The round trips
stay at one. The hybrid groups for TLS 1.3 are an IETF standard since August 2026 (RFC 10024).

Unlike Noise, the group choice is part of the TLS handshake transcript, which both sides check at the end, so an
on-path attacker cannot quietly strip the hybrid group from an offer between two peers that support it. What remains
is the fallback to X25519 for peers that do not; refusing those, as a client developer wrote in April 2026, means you
"limit your accepted suites to prevent protocol downgrade by your counterpart".

### 38.6.2 Authentication: three signatures to replace

The libp2p handshake (Chapter 17) needs three signatures from each side. The Nyx inventory names the first and the
third and stresses that "PQ key exchange changes neither":

1. **Peer-identity binding.** The secp256k1 identity key, which libp2p calls the host key, signs
   `"libp2p-tls-handshake:" || certificate public key`; the result travels in an X.509 extension.
2. **The certificate's own signature.** The certificate is self-signed with the certificate key (usually P-256).
3. **TLS `CertificateVerify`.** The certificate key signs the handshake transcript.

Both keys are elliptic-curve keys, even on a connection whose key exchange is hybrid. P-256 is one of the curves
that Valsorda's reading of the NSA advisory names (December 2026, Section 38.2.2); Section 38.9.4 asks what that
means for identities.

A complete post-quantum version needs both keys to change. With ML-DSA-44 for both, each side sends two keys and three
signatures: 2 × 1,312 + 3 × 2,420 = 9,884 bytes. Both sides and the hybrid 4 KB together make about 24 KB of TLS
messages (our arithmetic). A server's first answer alone is then about 12 KB, far over QUIC's limit for unverified
clients, so a second round trip follows unless the client brings a token from an earlier connection or resumes a
session. ML-DSA in TLS 1.3
is not a standard yet; the draft `draft-ietf-tls-mldsa` is in the queue of the RFC editor (23 December 2026).

Two proposals of December 2026 say how the identity should change:

> **Design decision: one node key in the certificate, or a host key that signs a TLS key**
>
> - **The question.** When node identities become ML-DSA keys, does the node key itself sign the TLS handshake? Asked
>   in issue #294 on 3 December 2026.
> - **The options.** (a) One key: the certificate contains the node key (network-specs PR #340). (b) Two keys, as in
>   libp2p today: a long-lived host key signs a TLS key that the node can replace (Shouki Tsuda, Nyx Foundation,
>   ethresear.ch 26386, 9 December 2026).
> - **The choice and the reason.** Not decided. For (a): one key and one signature fewer per side, 6,152 instead of
>   9,884 bytes, and no libp2p. Sukun Tarachandani put it as about 8 KB against 12 KB on the P2P call of 16 December
>   (01:07:05). Nobody on the call defended the current libp2p handshake, but a Lighthouse developer pointed to ongoing
>   work on libp2p itself. For (b): the key that signs every connection can be changed without a new identity, and
>   libp2p's checks stay as they are.
> - **If we had chosen differently.** With (a), a stolen TLS key means a new node ID, and with it new subnets and
>   custody columns (Chapter 18). With (b), every handshake pays for the second key. If the ENR then holds the hash of
>   the host key in libp2p's encoding, a dialer can compute the expected peer ID before it connects, as today.
> - **Status.** Proposed, both. PR #340 is an early draft; the post is a research proposal. Izar needs neither.

One intermediate step follows from Section 38.1.5 (our reasoning): if the identity key becomes post-quantum but the
certificate key stays classical and is new for every connection, an attacker must break the certificate key *during*
the handshake, which needs a much faster CRQC than breaking a key that is public for years. The libp2p TLS
specification allows a new certificate key per connection; go-libp2p's certificates, and ethp2p's, are valid for
100 × 365 days (Section 38.7).

## 38.7 ethp2p and the lean clients

ethp2p (Chapters 32 and 33) can share the QUIC connection with libp2p, and it uses the libp2p certificate unchanged: a
self-signed certificate for a fresh P-256 key, with the secp256k1 identity signing it. Session tickets, resumption and
0-RTT are disabled "so every connection completes full identity verification".

Since December 2026 its key exchange is hybrid by an explicit setting. The classical profile prefers X25519MLKEM768 and
allows X25519; the profile named PQAI requires X25519MLKEM768 on ethp2p connections. Its identity is still secp256k1.
The code contains one building block for later, a 32-byte commitment to a larger public key
(`Keccak-256(scheme_byte || raw_public_key)`), so that "larger post-quantum public keys" can "be addressed later without
exceeding compact discovery size limits". No message uses it yet; post-quantum signatures, such records and a protocol
name `ethp2p_1pq` are listed as future work (repository at `22d4397`, 17 December 2026). The certificate is valid from
one hour in the past to 100 × 365 days ahead, so the certificate key of a node that runs for a long time, not only its
identity key, is public long enough for the slow attack of Section 38.1.5.

The lean consensus devnets, the clean-slate post-quantum chain of Chapters 29 and 30, show the same picture. The
devnet-0 networking specification reads "Transport: QUIC on IPv4, secured by TLS 1.3 with `secp256k1` identities",
and each ENR must carry the 33-byte compressed secp256k1 key. There is no discovery at all: nodes read each other's
ENRs from a `nodes.yaml` file, and discv5 was removed from the lean specification in May 2026. So the chain designed to
survive a quantum computer still identifies its nodes with an elliptic-curve key. The two lean clients that run ethp2p
experimentally (zeam and ethlambda, July 2026) use their own TLS setups; zeam's path has "no peer auth".

## 38.8 Before and after, in one table

Table 38.6 - Handshakes and records before and after post-quantum changes (bytes; RTT = round trips after the
transport connection exists; for QUIC, all round trips)

| Protocol | Today | Post-quantum version | Change | Status (23 Dec 2026) |
|---|---|---|---|---|
| RLPx handshake | 701-899 B, 1 RTT | Tectonic P2 (X-Wing): 7,136 B, 2 RTT | ~9×, +1 RTT | Proposed |
| RLPx replaced by QUIC | 701-899 B, 1 RTT plus 1 for TCP | network-specs PR #340 (ML-DSA-44): ~18.6 KB on the wire (measured), 1-2 RTT | ~23×, no more RTT | Proposed (early draft) |
| discv4 packet header | 98 B, signed | 97 B, hash commitment, unauthenticated | none in size; loses authentication | Proposed |
| discv5 handshake | packet of 206-506 B | in one UDP packet: ~1,229 B with a KEM ciphertext, initiator unauthenticated; as TLS over QUIC datagrams: ~18.6 KB | does not fit one packet with authentication | Proposed (issue #294) |
| ENR | 134-234 B (≤ 300) | 1.6-6.9 KB with PQ key + signature; 135 B with hashes and no signature | 5 to 23 times the 300-byte limit, or unsigned | Proposed (issue #294, unsigned) |
| libp2p Noise XX | 422 B, 1.5 RTT | XXhfs: 2,710 B; + ML-DSA-44 identities: 9,974 B; 1.5 RTT | +2,288 B; +9,552 B | Proposed (hybrid); Proposed (ML-DSA ids) |
| libp2p TLS 1.3 / QUIC | TLS messages ~1.7 KB (3-3.6 KB on the wire with QUIC padding), 1 RTT | X25519MLKEM768: TLS messages ~4 KB (~5-6 KB on the wire), 1 RTT; + ML-DSA-44 for both keys: ~24 KB, 1-2 RTT | +2,272 B of TLS messages; +~20 KB | Mainnet by library default (hybrid); identity: Proposed |
| ethp2p | libp2p TLS, secp256k1, hybrid by default | identity: a commitment primitive only | as TLS | hybrid shipped in the code; identity: Idea |

The table shows the pattern of the whole chapter. Key exchange costs about 2.3 KB and no extra round trip in every
protocol that has a handshake with room for it. Identity costs about 7 to 20 KB more per handshake with signatures, or
a round trip and new key rules without them. And the two UDP objects, the discovery packet and the ENR, cannot hold any
post-quantum identity at all, only its hash.

> **Try it.** The arithmetic of Tables 38.4 to 38.6 fits in a few lines of Python. Save this as `sizes.py` and run
> `python sizes.py`:
>
> ```python
> X25519, PK, CT, TAG = 32, 1184, 1088, 16          # ML-KEM-768 sizes
> XPK, XCT = PK + X25519, CT + X25519               # X-Wing / X25519MLKEM768
> def noise(kem=False, payload=112):        # 2-byte prefix per message
>     a = X25519 + (PK if kem else 0)
>     b = (X25519 + ((CT + TAG) if kem else 0)
>          + (X25519 + TAG) + (payload + TAG))
>     c = (X25519 + TAG) + (payload + TAG)
>     return a + 2, b + 2, c + 2
> p2 = (XPK, XPK + XPK + XCT + 32, XCT + XCT + 32 + 32, 32)
> for name, s in [("Noise XX", noise()), ("Noise XXhfs", noise(True)),
>                 ("XXhfs + ML-DSA-44", noise(True, 3744)),
>                 ("Tectonic P2", p2)]:
>     print(f"{name:18s} {s} total {sum(s):,}")
> ```
>
> Output:
>
> ```text
> Noise XX           (34, 210, 178) total 422
> Noise XXhfs        (1218, 1314, 178) total 2,710
> XXhfs + ML-DSA-44  (1218, 4946, 3810) total 9,974
> Tectonic P2        (1216, 3584, 2304, 32) total 7,136
> ```

## 38.9 The order of migration, and why

### 38.9.1 What the sources agree on

Every source in this chapter orders the work the same way: hybrid key exchange first, identity later. The PSE survey
(2025) reports that, for large companies, "migrating communication cryptography is more urgent than authentication",
and calls authentication and node-ID generation "not immediately urgent". The libp2p proposals keep classical
authentication because it "cannot be broken retroactively". The Nyx inventory: "Hybrid key exchange can therefore
precede a complete PQ identity design, but it is not a complete P2P migration." All these sources assume that the
classical identity keys cannot be broken before Q-day; Section 38.9.4 asks what happens if that assumption fails.

Three reasons support this order:

1. **Deadline.** Table 38.1: recordings made before the fix stay readable forever, while a forgery needs the CRQC at
   attack time.
2. **Cost.** Hybrid key exchange adds about 2.3 KB per handshake, no round trip, and, for TLS, no protocol change at
   all. Identity needs new key types, new peer-ID and node-ID rules, a new record format and a new discovery design,
   agreed by every client.
3. **Dependencies.** A new identity key touches discovery, the ENR, the libp2p peer ID, the TLS certificate and the
   handshake at the same time. The Nyx inventory proposes a division of labour: the Ethereum side plans discv5, the
   libp2p side everything else, and "The overall migration cannot be completed without cooperation from the client
   teams." Lange's drafts go another way: one QUIC transport without libp2p for both layers and for discovery. In issue
   #294 he calls changes to libp2p "a non-goal for me".

This order is the reverse of the order by damage (Table 38.1). That is not a contradiction. It is the result of
doing the cheap, urgent fix now and the expensive, important fix before Q-day.

### 38.9.2 The two layers are at different points

In key exchange the consensus layer is ahead by accident: QUIC made TLS the handshake, and TLS libraries went hybrid
on their own. The execution layer has no TLS to inherit. RLPx, discv4, discv5 and the ENR are unchanged on 23 December
2026. In identity the execution layer's people lead: issue #294 and pull request #340 are the first texts that say what
a post-quantum node key, record and handshake look like. On the consensus call of 12 November Lange still placed this
work below user accounts and validators in priority, and no fork has a place for it. Hegotá changes the signatures of
accounts, Izar those of validators, and neither changes a node key.

> **Design decision: upgrade RLPx in place or move the execution layer to QUIC**
>
> - **The question.** How should devp2p's transport become post-quantum? Open since 2025.
> - **The options.** (a) A KEM-based RLPx handshake (Tectonic Protocol 2), keeping RLPx framing. (b) A QUIC transport
>   with TLS 1.3 and an ML-DSA-44 node key (network-specs PR #340). (c) Move to QUIC with a post-quantum Noise, as the
>   PSE survey suggested ("Transitioning to QUIC combined with a PQ-Noise approach ... appears promising as a
>   replacement for RLPx").
> - **The choice and the reason.** Not decided formally, but only (b) is being written as a specification. On the P2P
>   call of 16 December Lange said about the execution layer: "we for sure know that we have to replace the protocol
>   there" (01:05:53). (b) solves other long-standing RLPx problems too (head-of-line blocking, the reused keystream of
>   Chapter 9), it can be shared with the consensus layer, and discovery can run on the same connections.
> - **If we had chosen differently.** (a) is the smallest change to clients and its handshake has 7.1 KB instead of
>   18.6 KB. But it keeps the frame layer that the devp2p specification itself calls "broken" because both directions
>   reuse one AES-CTR keystream, and it needs its own new identity type in discovery anyway. (c) would avoid TLS's fixed
>   order of messages, which Lange dislikes, but it has no specification at all. The price of (b) is a much larger
>   engineering change for five execution clients.
> - **Status.** (a) Proposed (ethresear.ch, March 2026). (b) Proposed (draft PR #340, opened 15 December 2026). (c)
>   Idea.

### 38.9.3 Ephemeral identity keys: a stopgap?

One more idea appeared in chat. On 4 May 2026, Justin Drake wrote in the `#cryptography` channel of the Ethereum R&D
Discord that "ephemeral keys may work as a temporary solution for the p2p layer". The idea, discussed there for
validators, is to keep fast classical keys but replace them often and certify each new key with a post-quantum
signature made outside the hot path. Applied to node identity, a classical identity key would then be public only for a
short time, which defeats the slow, precomputed attack of Section 38.1.5. In the same message, Drake warned that
ephemeral keys are "on somewhat shaky foundations because quantum computers may eventually run faster than we
expect". No written design exists for the p2p layer.

> **Design decision: when to migrate (key exchange now, identity before Q-day)**
>
> - **The question.** In what order, and how early, should the network's cryptography change? Discussed since the
>   PSE survey (April 2025); stated on All Core Devs in November 2026.
> - **The options.** (a) Wait for a clear quantum signal, then change everything. (b) Hybrid key exchange now,
>   post-quantum identity later (before Q-day). (c) Change both at once, as one project.
> - **The choice and the reason.** (b) on the consensus layer, in practice: TLS became hybrid through library defaults,
>   and identity proposals are early. The arguments are the deadline, cost and dependency reasons of Section 38.9.1. The
>   execution layer is on its way to (c): its QUIC draft brings hybrid key exchange and ML-DSA identities together,
>   because it replaces the transport anyway. Expert timelines also shortened: on the consensus call of 12 November
>   2026, a report from the October 2026 Cambridge workshop said the experts' expected Q-day had moved from 2032 to
>   2029 within a year (Chapter 25 treats the estimates).
> - **If we had chosen differently.** (a) leaves every session recorded until the change readable after Q-day, and
>   gives the identity redesign, which needs all clients and a new discovery protocol, no time. (c) delays the cheap fix
>   until the identity design is finished; for the execution layer this is the price today. The honest weakness of (b):
>   until classical fallback is refused, an active attacker can force classical sessions (Section 38.5.3), and a hybrid
>   key exchange does nothing against impersonation. (b) also assumes that identity keys stay safe until close to Q-day.
>   If the classical attack on elliptic curves announced in December 2026 is real, that assumption fails first (Section
>   38.9.4).
> - **Status.** Hybrid TLS on mainnet consensus-layer QUIC connections where both sides support it; everything else is
>   classical. Post-quantum node keys are Proposed for all protocols (Table 38.6) and Scheduled for none. Chapter 41
>   places this in the overall fork plan.

### 38.9.4 December 2026: what if the curves fail before Q-day?

Every argument of this section assumes that only a CRQC can compute a curve's private key. The deadline row of
Table 38.1 says so directly: "a forgery needs the CRQC at attack time". In December 2026 that assumption was
publicly questioned (Section 38.2.2; Chapter 25, the account of December 2026, gives the full record). Justin Drake
named secp256k1, BLS12-381 and BN254. Valsorda's reading of the NSA advisory names P-256 and X25519. Nobody named a
runtime, and no attack is published. So we do not know whether anything has changed. We can say which parts of the
network would be affected if a classical attack on 256-bit curves did exist.

Table 38.7 - Which network keys rest on elliptic curves alone (state of 23 December 2026)

| Part of the network | Curve | Also protected by ML-KEM? | Curve named in December 2026 by |
|---|---|---|---|
| Session keys of TLS on QUIC with X25519MLKEM768 | X25519 | yes | Valsorda's reading (X25519) |
| Session keys of TLS with the X25519 fallback, and of Noise over TCP | X25519 | no | Valsorda's reading (X25519) |
| RLPx handshake (ECIES and ECDH) | secp256k1 | no | Drake (secp256k1) |
| discv4 and discv5 handshakes, ENR signatures | secp256k1 | no | Drake (secp256k1) |
| Node IDs, libp2p peer IDs and identity signatures | secp256k1 | no | Drake (secp256k1) |
| libp2p and ethp2p TLS certificate keys | P-256 | no | Valsorda's reading (P-256) |

The first row is the only one that does not depend on a curve alone. For **confidentiality**, a hybrid session would
keep its protection through ML-KEM whatever happens to X25519. Every classical session in the other rows would rest
on a curve whose strength is in question. Whether recorded classical sessions would be at risk depends on the cost
of the attack, and nobody has published that cost. For **identity**, the effect would be larger. Table 38.1 lets
identity wait because a forgery needs a CRQC. With a classical attack, impersonating a bootnode or forging a DNS tree
signature would be a question of computing cost, not of waiting for new hardware. Drake's own estimate for secp256k1
is about 85 bits under one possible attack, which he calls "speculative best guesses".

The December statements therefore raise questions that nobody has answered yet:

- Does the order "key exchange first, identity later" still hold? The deadline argument for key exchange is
  unchanged. The argument that identity can wait until close to Q-day would become weaker.
- If identities must move earlier, the unsigned records and the QUIC discovery of Section 38.4.4 must move earlier with
  them. They are an issue and an early draft today. The transition step of the proposal, a signed "v4" record that
  contains the hash of the new key, would lose its protection together with secp256k1.
- Do short-lived classical keys still help? A new certificate key per connection (Section 38.6.2) and ephemeral
  identity keys (Section 38.9.3) defeat a slow attack on a key that is public for years. Against a classical attack
  of unknown speed, nobody knows how short "short-lived" must be.

The calls of December spent their time on forks, validator signatures and proof broadcast. The exception was the P2P
networking call #13 of 16 December, which discussed the QUIC draft for half an hour. Nobody there proposed a date for
post-quantum node keys. The Ethereum Foundation's warning of 6 December says that BN254 "should now be treated as
insecure" and that "Ethereum L1 is not at risk". It does not mention the network layer.

## 38.10 What is decided and what is open

Decided, in the sense of deployed or agreed:

- Hybrid X25519 + ML-KEM-768 is the key exchange everywhere; no proposal uses pure ML-KEM except Tectonic's rejected
  Protocol 3.
- Node IDs and peer IDs of post-quantum keys will be hashes.
- No post-quantum signature fits a 300-byte ENR or a 1,280-byte discovery packet; the experiments and every source
  agree. All proposals drop the signature of the record.

Open on 23 December 2026:

- Which identity key: ML-DSA-44 in TLS certificates (network-specs PR #340, the Nyx proposal, libp2p PR #710) or a KEM
  key with signature-free authentication (Tectonic)? The drafts lean to ML-DSA.
- One node key in the certificate, or a host key that signs replaceable TLS keys (Section 38.6.2)? With it goes the
  question whether the consensus layer keeps libp2p's handshake or takes the new QUIC transport.
- The rules for unsigned records: which entries may be used before a node is contacted, and who may remove a node from
  a table. And a format for DNS lists, which Lange is still thinking about.
- What happens to the TCP fallback: retirement, TLS over TCP, or hybrid Noise (Section 38.5.5).
- The fork or the date for any of this.
- Whether the announced classical attack on elliptic curves, if it is confirmed, makes post-quantum identities urgent
  before Q-day (Section 38.9.4).

What would settle them: a specification text for the record and for discovery over QUIC with measured lookup costs on a
large simulated network, a reference implementation of the QUIC draft, which Lange announced as the next step after
the text (P2P call #13, 01:13:38), and a decision of the consensus clients on libp2p.

The opening problem was Mallory, recording today and impersonating tomorrow. The first half is mostly solved where
TLS carries the session, and solvable for a few kilobytes elsewhere. The second half is not solved anywhere, but since
December 2026 it has a design on paper. Its hard core is not the handshake but discovery: a node must be found before it
can be authenticated, and the record that lets it be found has room for 300 bytes. The answer of the drafts is to put
only a hash there and to ask the node itself for everything else. Chapter 39 turns to the other large post-quantum
object on the execution-layer network, the signed transaction.

## Summary

- A CRQC gives two attacks on the network: decryption of recorded sessions (passive, works on recordings made before
  the fix) and live impersonation (active, needs the identity private key at attack time).
- Classical forward secrecy does not protect against Shor; it only forces at least one Shor run per recorded session
  (two for Noise XX) instead of one per node.
- Identity keys are public for years in ENRs and peer IDs, so an attacker can break them slowly in advance; live
  impersonation does not need a fast quantum computer.
- For a public chain, impersonation of specific nodes (bootnodes, DNS tree keys, trusted peers) does more damage than
  decryption of gossip metadata, but decryption has the earlier deadline and the cheaper fix.
- A KEM replaces Diffie-Hellman but is not non-interactive; ML-KEM-768 costs 1,184 + 1,088 bytes per exchange, and the
  hybrid X25519MLKEM768 / X-Wing costs 1,216 + 1,120 bytes and is secure if either part holds.
- The hybrid covers doubt in both directions: the proposals were written against a break of ML-KEM, while in
  December 2026 public doubt turned to the curves (an announced but unpublished classical attack), and the published
  quantum attack on module-LWE is not practical at ML-KEM's sizes.
- The signature-free RLPx proposal binds identity to a KEM key; its recommended explicit handshake is 7,136 bytes in
  four messages (the published 7,552 bytes count 32-byte tags as 256 bytes), one round trip more than today's
  701-899 bytes.
- The execution layer's draft of December 2026 takes another road: QUIC with TLS 1.3, X25519MLKEM768 and an ML-DSA-44
  node key in the certificate. A full handshake was measured at about 18.6 KB and one or two round trips.
- No post-quantum key plus signature fits the 300-byte ENR or a 1,280-byte discv5 packet. Issue #294 therefore proposes
  a record without a signature, which holds only hashes, and discovery over QUIC datagrams. A record can then be
  trusted only if it comes from the node itself.
- Hybrid Noise adds 2,288 bytes and no round trip, but as a separate protocol id it can be silently downgraded until
  classical `/noise` is refused. Ethereum may never need it: QUIC is mandatory from Glamsterdam, and the TCP fallback is
  planned to go or to change after it.
- Consensus-layer QUIC connections negotiate hybrid key exchange when both sides support it: 96 % of the inbound and
  76 % of the outbound connections of one measuring node in December 2026. Devp2p, Noise over TCP and all node
  identities, also those of ethp2p and of the lean devnets, are still classical.

## Check yourself

1. Mallory recorded an RLPx session in 2026 and gets a CRQC in 2032. Which keys must she break to read it, and which
   of those breaks can she reuse for other sessions?
2. Why does a slow CRQC suffice for impersonating a bootnode, but not for a real-time MITM that breaks ephemeral keys?
3. Compute the size of Tectonic Protocol 2's `auth` and `ack` from the X-Wing sizes. Where does the published figure
   of 7,552 bytes go wrong?
4. Why does a hashed node ID cost a round trip in a KEM-based handshake?
5. A designer proposes a discv5 handshake in which B answers a first packet with its X-Wing public key. What
   discv5 rule does this break, and by what factor? What happens to the same problem in QUIC?
6. Using Table 38.5, explain why a new ENR identity scheme name alone cannot make discovery post-quantum. What does
   issue #294 give up to make the record fit?
7. An on-path attacker wants to record a classical session between two libp2p nodes that both support hybrid Noise
   over TCP. How can she do it today, and what stops her on QUIC?
8. Why is the order "key exchange first, identity later" not in conflict with the statement that identity matters
   more than confidentiality?
9. In December 2026 the doubt moved from ML-KEM to the elliptic curves. Why does this not change the choice of a
   hybrid key exchange, and which keys of a hybrid TLS connection still rest on curves alone?

### Answers

1. Bob's static key (from his public node ID) to decrypt `auth`; Alice's static key to decrypt `ack`; one ephemeral
   key to get `ephemeral-key` and the session secrets. The two static keys serve every recorded session of those
   nodes; the ephemeral key serves one session only.
2. The bootnode's identity key is public for years, so it can be computed in advance and used later with a classical
   computer. Ephemeral keys exist only during the handshake and would have to be broken within its timeout (1 s in
   discv5, 5 s in quic-go).
3. `auth` = 1,216 + 1,216 + 1,120 + 32 = 3,584 B; `ack` = 1,120 + 1,120 + 32 + 32 = 2,304 B; with `init` 1,216 B and
   `conf` 32 B the total is 7,136 B. The figure counts each 256-bit tag as 256 bytes and gives `auth` 32 bytes less.
4. Encapsulation needs the full public key, and a hash does not give it. The recipient must first send its 1,216-byte
   key (`init`), and the initiator checks it against the ID.
5. The rule that an unknown sender gets only a WHOAREYOU smaller than its packet (63 bytes), which prevents
   amplification. A 1,216-byte answer is about 19 times larger. QUIC allows a server three times the bytes that it
   received. The first answer of an ML-DSA-44 server, about 8.1 KB, is over 3 × 2,560 = 7,680 bytes, so it waits one
   round trip, unless the client brings a token or sends more first.
6. The scheme name changes the rules, not the size limits. Every post-quantum key plus signature makes the record
   1.6-6.9 KB, over the 300-byte limit and over one 1,280-byte packet; only hashes without a signature fit. Issue #294
   gives up the property that a relayed record can be checked: a new version counts only if it comes from the node.
7. She corrupts the hybrid protocol id during the plaintext multistream-select negotiation; both peers fall back to
   `/noise` without noticing. On QUIC the group choice is inside the TLS handshake transcript, which both sides check,
   so stripping it breaks the handshake.
8. The orders answer different questions. By damage, identity comes first; by deadline and cost, confidentiality
   comes first, because recordings made today stay exposed and the fix costs about 2.3 KB. Identity must still be
   fixed before Q-day.
9. A hybrid is secure if either part holds, so it protects the session whether ML-KEM or X25519 turns out to be the
   weaker half; dropping X25519 would save only 64 bytes. The hybrid covers only the key exchange: the secp256k1
   identity key and the P-256 certificate key are still elliptic-curve keys (Table 38.7).

## Terms introduced

- **Cryptographically relevant quantum computer (CRQC)** - a quantum computer able to run Shor's algorithm against
  256-bit elliptic-curve keys.
- **Recorded-traffic decryption / harvest now, decrypt later (HNDL)** - recording encrypted sessions today to decrypt
  them after a CRQC exists; an attack on confidentiality.
- **Live impersonation** - answering handshakes as another node with its computed private key; an attack on
  authenticity that needs the key at the time of the attack.
- **Man in the middle (MITM)** - an attacker who runs separate handshakes with two peers while each believes it talks
  to the other.
- **Non-interactive key exchange (NIKE)** - a key agreement in which each side computes the shared secret from its
  own private key and the other's public key, without messages; Diffie-Hellman is one.
- **Key encapsulation mechanism (KEM)** - three functions (`KeyGen`, `Encaps`, `Decaps`) that let a sender create a
  secret and a ciphertext that only the holder of the private key can turn back into the secret.
- **ML-KEM** - the lattice-based KEM standardised by NIST in FIPS 203 (formerly Kyber); ML-KEM-768 has a 1,184-byte
  public key and a 1,088-byte ciphertext.
- **Hybrid key exchange** - a key exchange that combines a classical DH and a post-quantum KEM and stays secure if
  either holds.
- **X25519MLKEM768** - the hybrid TLS 1.3 key-exchange group of X25519 and ML-KEM-768 (key shares of 1,216 and 1,120
  bytes).
- **X-Wing** - a hybrid KEM of X25519 and ML-KEM-768 with a standard KEM interface (public key 1,216 bytes,
  ciphertext 1,120 bytes).
- **Authenticated key exchange (AKE)** - a handshake that agrees on a session key and authenticates the peers.
- **Implicit key authentication** - only the intended peer could compute the session key, without proof that it did.
- **Explicit key authentication** - evidence that the peer has computed the session key, usually from key
  confirmation.
- **Key confirmation** - a MAC computed with the new session key and checked by the other side.
- **Double-KEM** - a KEM that encapsulates one secret to two public keys in one compressed ciphertext.
- **Noise Hybrid Forward Secrecy (HFS)** - a Noise extension that mixes a KEM secret into the handshake next to the DH
  secrets.
- **Downgrade attack** - an active attack that makes two peers use a weaker protocol than both support.
- **Identity scheme (ENR)** - the named set of rules for keys, signatures and node IDs in an ENR; only "v4" is
  specified, and issue #294 proposes one without a signature.
- **Host key (libp2p)** - the long-lived identity key of a libp2p node; it signs the key of the TLS certificate or the
  static key of Noise, and the peer ID is derived from it.
- **Search Module-LWE** - recovering the secret of a Module Learning With Errors instance, the problem under ML-KEM
  and ML-DSA; a quantum algorithm for it, asymptotic and impractical at real parameters, was published on 30 November
  2026.
- **Galactic algorithm** - an algorithm that is faster than the alternatives in theory but slower for every input size
  of practical interest (Cloudflare's term for the lattice algorithm of 30 November 2026).

## Sources and further reading

Specifications and standards
- RLPx specification - https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md - the handshake, secrets
  and the "Known Issues" of the frame layer. (`ethereum/network-specs` is the new name of `ethereum/devp2p`.)
- ENR specification - https://github.com/ethereum/network-specs/blob/master/discovery/enr.md - the 300-byte limit and
  identity schemes.
- discv5 wire specification - https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-wire.md -
  the handshake packet layout used in Section 38.4.2.
- network-specs PR #340, QUIC between nodes (draft, opened 15 December 2026) -
  https://github.com/ethereum/network-specs/pull/340 - ML-DSA-44 certificates, record exchange, `ethp2p/1`.
- network-specs issue #294, "Post-quantum ENR/discv5" (20 November 2026) -
  https://github.com/ethereum/network-specs/issues/294 - the unsigned record, and in its comments the measurements of 7
  and 9 December: record sizes, handshake sizes, bootnode load, and hybrid key exchange per client.
- RFC 10024, hybrid key agreement for TLS 1.3 (August 2026) - https://www.rfc-editor.org/rfc/rfc10024 - and the draft
  "Use of ML-DSA in TLS 1.3", https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/.
- FIPS 203 (ML-KEM) - https://csrc.nist.gov/pubs/fips/203/final - the KEM behind every proposal here.
- NIST SP 800-227 - https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-227.pdf - the KEM-based
  authenticated key exchange that Tectonic's Protocol 2 follows (Fig. 11).
- X-Wing, Barbosa et al. - https://eprint.iacr.org/2024/039 - the hybrid KEM used for RLPx.
- Maul double-KEM, Beguinet et al. - https://eprint.iacr.org/2025/1755 - the basis of Tectonic's Protocol 3.
- Noise Hybrid Forward Secrecy - https://github.com/noiseprotocol/noise_wiki/wiki/Hybrid-Forward-Secrecy - the
  extension used by hybrid libp2p Noise.
- libp2p/specs PR #727 - https://github.com/libp2p/specs/pull/727 - hybrid Noise draft, wire sizes, the downgrade
  demonstration.
- libp2p/specs issue #723 - https://github.com/libp2p/specs/issues/723 - the original proposal and the argument for
  classical authentication.
- libp2p/specs PR #710 - https://github.com/libp2p/specs/pull/710 - ML-DSA peer identities and the size estimate.
- rust-libp2p PR #6481 - https://github.com/libp2p/rust-libp2p/pull/6481 - reference implementation of hybrid Noise
  and the interop reports. rust-libp2p PR #6568 (AWS-LC, X25519MLKEM768 for TLS/QUIC) is copied in
  `sources/raw/pq-transport/libp2p/`.

Forum posts, surveys and calls
- Santos and Ferrin (Tectonic Labs), "Exploring Signature-Free Post-Quantum RLPx Handshake", with the August 2026
  correction - https://ethresear.ch/t/24413 - read for the three KEM handshakes.
- Bienvenido and Du (PSE), "Towards a Quantum-Safe P2P for Ethereum", April 2025 -
  https://pse.dev/blog/towards_a_quantum-safe_p2p_for_ethereum - the first survey and the drop-in estimates.
- Nyx Foundation, "Inventory of PQ P2P migrations in the consensus layer", October 2026 -
  https://ethresear.ch/t/inventory-of-pq-p2p-migrations-in-the-consensus-layer/26183 - the two TLS bindings and
  the consensus-layer migration targets.
- Shouki Tsuda (Nyx Foundation), "Identifying nodes with post-quantum keys", 9 December 2026 -
  https://ethresear.ch/t/26386 - the ML-DSA host key, the TLS key and the commitment in the ENR.
- "Achieving quantum safety through ephemeral key pairs and account abstraction" - https://ethresear.ch/t/24273 - the
  ephemeral-key idea cited for the p2p layer.
- pq.ethereum.org - https://pq.ethereum.org - the Ethereum Foundation post-quantum team's view of HNDL and priorities.
- All Core Devs consensus call #191 (12 November 2026) and devp2p networking call #9 (7 October 2026), in the
  forkcast artifacts under `sources/_clones/ethereum_forkcast/` - the 80 % estimate, the execution-layer plans and the
  ENR-growth remark.
- P2P networking call #13 (16 December 2026), record `p2pnetworking/2026-12-16_013` in the `ethereum/pm` clone, from
  01:01:01 on - the QUIC draft, mandatory QUIC, and the future of Noise and TCP.
- ethp2p at `22d4397` (17 December 2026), `specs/00-foundations/02-identity-and-profiles.md` and
  `specs/01-transport/01-quic-and-tls.md`, https://github.com/ethp2p/ethp2p - the two profiles and the key commitment.
- `experiments/wire-formats` - real ENR sizes and their growth with post-quantum identities.

The statements of December 2026 (Chapter 25 gives the full account)
- Anthropic, lattice papers and Lean formalisation (30 November 2026) -
  https://github.com/anthropics/formal-math/tree/main/lattices - the search Module-LWE algorithm and its stated
  limits.
- Cloudflare, "Post-quantum cryptography is still safe" (1 December 2026, update of 3 December) -
  https://blog.cloudflare.com/pq-is-still-safe/ - why the lattice algorithm is "galactic", and the 2^x estimate.
- Filippo Valsorda, "What to Make of the NSA Advisory" (2 December 2026) - https://words.filippo.io/nsa-advisory/ -
  his reading of the advisory, the quotations of it, and the hybrid advice. The advisory itself was not readable to
  us.
- Anthropic and OpenAI, joint statement (5 December 2026) -
  https://www.anthropic.com/news/joint-statement-cryptography - the weaknesses that "do not affect NIST's
  post-quantum standards".
- Justin Drake, post on X (3 December 2026) - https://x.com/drakefjustin/status/2128545577956782355 (read through a
  mirror) - the statement on secp256k1 and the "speculative" runtime guesses.
- All Core Devs execution calls #250 (3 December 2026) and #251 (17 December 2026), records `acde/2026-12-03_250` and
  `acde/2026-12-17_251` in the `ethereum/pm` clone (`sources/_clones/pm`) - Drake's spoken statements.
- Vitalik Buterin, FHE predictions "given recent lattice news" (1 December 2026) - https://ethresear.ch/t/26316 - ring
  and module LWE against plain LWE, and the FrodoKEM reply.
- Ethereum Foundation, "A security warning about the BN254 curve" (6 December 2026) -
  https://blog.ethereum.org/2026/12/06/bn254-security-warning.
