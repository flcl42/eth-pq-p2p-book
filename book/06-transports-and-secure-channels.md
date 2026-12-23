# Chapter 6. Transports and secure channels

> **In one paragraph.** Discovery (Chapter 4) ends with an address and a public key. This chapter covers everything
> between "I know your address" and "we exchange protocol messages". It explains what TCP, UDP and QUIC each deliver
> and what they leave to the application: message boundaries, separate streams, head-of-line blocking, round trips,
> connection migration. It then defines what a secure channel must provide and why a public blockchain encrypts its
> traffic at all. It compares the three handshake families that Ethereum uses (ECIES in RLPx, Noise XX in libp2p,
> TLS 1.3 in QUIC), then treats multiplexing, protocol negotiation and reachability behind home routers as general
> problems. Chapters 9 and 17 then follow the concrete protocols byte by byte.

**You need:** Chapter 2 (key agreement, signatures, authenticated encryption), Chapter 4 (node IDs, NAT basics).
**You will meet again:** Chapter 8 (discovery over UDP), Chapter 9 (RLPx), Chapter 17 (libp2p, Noise, QUIC),
Chapter 18 (reachability rules of consensus clients), Chapter 24 (privacy and deanonymisation), Chapter 32 (ethp2p,
a QUIC-only stack), Chapter 38 (secure channels after elliptic curves).

## 6.1 From an address to a conversation

Return to the home node in Lisbon. Discovery has given it a record for a node in a Frankfurt data centre: an IP
address, a few port numbers and a secp256k1 public key. The home node wants to ask that peer for its chain head, and
later to receive blocks and attestations from it for hours. What must happen before the first protocol message can
travel?

List the problems first, before any protocol name:

1. **Delivery.** Packets on the Internet get lost, duplicated and reordered. Somebody must detect the loss and send
   the data again, and somebody must slow down when the path is full.
2. **Boundaries.** The application thinks in messages: a `Status`, a block, an attestation. The network moves
   packets of about 1,200 to 1,500 bytes. Somebody must cut messages into packets and put them back together.
3. **Who is on the other end.** The record says that the peer holds a certain private key. Nothing yet proves that
   the machine which answers at that address holds it.
4. **Secrecy and integrity.** Routers between Lisbon and Frankfurt can read and change bytes.
5. **Several conversations at once.** Gossip, requests, responses and keep-alive messages share one peer. A large
   response should not stop a small, urgent vote.
6. **A common language.** The two clients may support different protocols and versions. They must agree on what the
   next bytes mean.
7. **Reachability.** The home node sits behind a router that drops unsolicited inbound packets (Chapter 4). Some
   peers can only be dialled in one direction, and some not at all.

A **transport** is the protocol that solves problems 1 and 2, more or less completely: TCP, UDP or QUIC. A **secure
channel** solves 3 and 4: it is a connection on which both sides know who the other is, and on which nobody else can
read or change the data. **Multiplexing** solves 5, **protocol negotiation** solves 6, and **NAT traversal** works on
7. Ethereum assembles these pieces in three different ways, shown side by side in Figure 6.1.

Figure 6.1 - Three stacks between an address and a protocol message

```mermaid
flowchart LR
    subgraph EL["Execution layer (Ch. 9)"]
        direction TB
        E1["eth, snap"] --- E2["msg-ID offsets<br/>(no streams)"]
        E2 --- E3["RLPx frames<br/>ECIES handshake"] --- E4["TCP"]
    end
    subgraph CT["Consensus, TCP fallback"]
        direction TB
        T1["gossipsub, req/resp"]
        T1 --- T2["multistream-select<br/>yamux or mplex<br/>multistream-select"]
        T2 --- T3["Noise XX<br/>multistream-select"] --- T4["TCP"]
    end
    subgraph CQ["Consensus, QUIC primary"]
        direction TB
        Q1["gossipsub, req/resp"]
        Q1 --- Q2["multistream-select<br/>QUIC streams<br/>+ TLS 1.3"] --- Q4["UDP"]
    end
    EL ~~~ CT ~~~ CQ
```

Each column is one stack: the execution layer (Chapter 9), the consensus layer over TCP, its fallback, and the
consensus layer over QUIC, its primary transport (both in Chapter 17). The application protocols are at the top and
the packets leave at the bottom.

The figure already shows the main lesson of this chapter. Each problem in the list must be solved *somewhere*. If
the transport does not solve it, a layer above must. The three stacks differ mainly in *where* each problem is solved
and how many round trips that costs.

A **round trip time (RTT)** is the time a packet needs to reach the peer plus the time the answer needs to come back.
Between Lisbon and Frankfurt we use 100 ms, at the low end of the reference network (one-way latency 50-100 ms).
Between continents the reference network gives one-way latencies of 150-200 ms, so an RTT of 300-400 ms. Most costs
in this chapter are counted in RTTs, because a handshake step cannot start before the previous answer has arrived.

## 6.2 What TCP gives, and what it does not

### 6.2.1 The service

The **Transmission Control Protocol (TCP)** is the default transport of the Internet. The consensus specification
describes it in one line: "TCP is a reliable, ordered, full-duplex, congestion-controlled network protocol that powers
much of the Internet as we know it today." Take the words one by one:

- **Reliable**: the receiver acknowledges data; the sender retransmits what was not acknowledged.
- **Ordered**: the receiving application gets the bytes in exactly the order they were sent, without gaps.
- **Full-duplex**: both sides send at the same time.
- **Congestion-controlled**: the sender limits how much unacknowledged data it keeps in flight, and reduces that
  amount when it sees signs of a full path, such as lost packets. The rule that decides how fast to send is the
  **congestion controller**.

Before any data flows, TCP runs a three-message handshake: SYN, SYN-ACK, ACK. The client can send its first data
together with the ACK, so the handshake costs one round trip before the first application byte. Both timelines of
Chapters 9 and 17 start with this one RTT.

### 6.2.2 What TCP leaves to the application

TCP delivers a **byte stream**, not messages. If Alice writes a 300-byte message and then a 50-byte message, Bob
may read 350 bytes at once, or 120 bytes and then 230. The application must mark where each message ends, usually
with a length prefix. RLPx puts a 3-byte size into each frame header (Chapter 9); libp2p protocols use varint
length prefixes (Chapter 3).

TCP has **no encryption and no authentication**. Anybody on the path can read the bytes, and an attacker who can
see the connection can inject or change them. A TCP connection is identified only by two IP addresses and two ports.

TCP has **one stream per connection**. To run several protocols on one TCP connection, the application must
interleave them itself (Section 6.7).

### 6.2.3 Head-of-line blocking

The last gap is the subtle one. Because TCP delivers bytes strictly in order, one lost packet holds back every byte
behind it, even bytes that already arrived. The receiver's operating system keeps them in a buffer until the
retransmission fills the hole. This is **head-of-line blocking**: the first item in the queue blocks all the others.

> **Example. A vote behind a block.** The home node in Lisbon receives a 2 MiB block response from Frankfurt over
> one TCP connection. Halfway through, a packet is lost. Right behind that packet, the same connection carries a
> 240-byte attestation that the home node must forward within the next second or two. The attestation's bytes reach
> Lisbon on time, but TCP does not hand them to the client. First the sender must notice the loss: it learns about it
> from acknowledgements that come back, so not earlier than one RTT after it sent the packet. Then the retransmission
> needs another one-way trip. So the attestation waits at least one extra RTT: about 100 ms from Frankfurt, 300-400
> ms from another continent, and more if the loss is detected only by a timeout.

Notice that the attestation and the block have nothing to do with each other. Only the shared ordered byte stream
links them. Any multiplexer built *on top of* TCP inherits this problem, because all its streams share the one TCP
byte order underneath. Section 6.7 returns to this.

### 6.2.4 Why TCP is still everywhere

TCP has two strong properties that QUIC must still earn. It works on almost every network, including networks whose
firewalls block UDP. And it is implemented in the operating system of every platform, with decades of tuning. The
libp2p QUIC specification states the limit of the alternative directly: "UDP is blocked in a small fraction of
networks, therefore it is RECOMMENDED that libp2p nodes offer a TCP-based connection option as a fallback."

## 6.3 What UDP gives

The **User Datagram Protocol (UDP)** gives almost nothing, and that is its value. An application hands UDP a
**datagram**, a single packet of bytes with a destination address and port. UDP adds port numbers and a checksum, and
sends it. There is no handshake, no acknowledgement, no retransmission, no ordering and no congestion control. A
datagram arrives once, or never, or occasionally twice. It also has a size limit in practice: a datagram larger than
the path's maximum packet size is fragmented by IP or dropped, and a lost fragment loses the whole datagram.

For a peer-to-peer network UDP has three attractions:

- **No connection state.** One UDP socket can talk to thousands of peers. Discovery needs this: a Kademlia lookup
  sends short queries to many nodes that it will never contact again (Chapter 4). The discv5 rationale gives the
  file-descriptor cost of TCP as one reason to use UDP for discovery.
- **No round trip before the first message.** A query can go out in the first packet.
- **Easier NAT traversal.** The discv5 rationale says: "UDP is fundamentally easier to work with when it comes to NAT
  traversal. No explicit hole-punching is required if the NAT setup is capable of full-cone translation". Section 6.9
  explains why.

The price is that every service TCP provides must be rebuilt by the application if it needs it. discv5 limits its
packets to 1,280 bytes so that they are rarely fragmented, adds its own request IDs and timeouts, and builds its own
handshake and encryption (Chapter 8). A UDP protocol must also protect others: since there is no handshake, an
attacker can send a small request with a forged source address and let the server send a large reply to a victim.
This is an **amplification attack**. Every UDP protocol in this book has a rule against it.

## 6.4 What QUIC adds

### 6.4.1 A transport built on UDP

**QUIC** (RFC 9000) is a transport protocol that runs over UDP and rebuilds what TCP offers, plus several things TCP
cannot offer. The consensus specification lists its properties: QUIC is "reliable, ordered, multiplexed, natively
secure (TLS 1.3), reduces connection establishment latency vs. TCP, offers stream-level flow control (thus removing
head-of-line blocking), 0-RTT connection establishment, and endpoint migration". We take these one at a time.

Why build on UDP rather than change TCP? Routers and firewalls on the Internet inspect TCP headers and often drop
packets with unfamiliar options, so a new TCP feature cannot spread. UDP passes through unchanged. QUIC encrypts its
payload, including its own control information such as acknowledgements, and protects its packet numbers; little more
than the connection IDs stays visible. Middleboxes therefore cannot inspect QUIC's internals and cannot come to depend
on their details. The cost of
this choice is that QUIC usually lives in a library inside the application rather than in the operating system.

### 6.4.2 Streams inside one connection

A QUIC connection carries many **streams**. A stream is an ordered, reliable byte sequence, like a small TCP
connection, but it costs no handshake: a peer opens one by sending data on a new stream number. Ordering holds
*within* a stream, not between streams. If a packet with bytes of stream 4 is lost, only stream 4 waits for the
retransmission. Bytes of stream 8 in later packets go straight to the application.

Redo the example of Section 6.2.3 with QUIC. The block response travels on one stream and the attestation on
another. The lost packet delays the block by one RTT, but the attestation is delivered as soon as it arrives. The
head-of-line blocking between unrelated messages is gone.

It is not gone *inside* a stream. A presentation at the Cambridge workshop of October 2026 on post-quantum
networking made the point for attestations: QUIC "packs bytes, not messages", so a message can straddle two packets,
and "Loss stalls ordered delivery on the same stream. Missing earlier bytes delay later messages; other streams can
progress." If a node sends all its gossip on one long-lived stream per peer, as gossipsub does (Chapter 19), a lost
packet still delays every gossip message behind it on that stream.

### 6.4.3 One handshake for transport and security

QUIC has no unencrypted mode. Its handshake *is* a TLS 1.3 handshake (Section 6.6.4), carried in QUIC packets. The
first packet from the client carries the TLS `ClientHello`, and the server's first answer carries everything the
client needs to derive keys and check the server's identity. So the transport handshake and the security handshake
together cost one round trip. On TCP the same result needs one RTT for TCP and at least one more for the secure
channel.

One rule of this handshake shows how QUIC deals with UDP's amplification problem. RFC 9000 requires that "UDP
datagrams containing Initial packets have UDP payloads of at least 1200 bytes", and until the server has validated
the client's address, it "MUST NOT send more than three times as many bytes as the number of bytes they have
received". The client pads its first datagram to 1,200 bytes. The server may then answer with up to 3 × 1,200 =
3,600 bytes, enough for its certificate and handshake messages, and an attacker with a forged source address gains
at most a factor of three. (The server must pad as well: RFC 9000, Section 14.1, requires every server datagram that
carries an ack-eliciting Initial packet to be at least 1,200 bytes.)

### 6.4.4 Connection IDs and migration

A TCP connection is named by its two addresses and two ports. If one of them changes, the connection is dead. This
happens more often than one might think: a home router may assign a new external port to a connection that was idle
for a while, which is called **NAT rebinding**, and a laptop may move from Wi-Fi to a mobile network.

QUIC names connections differently. Each packet carries a **connection ID** chosen by the receiving endpoint. RFC
9000 explains: "The primary function of a connection ID is to ensure that changes in addressing at lower protocol
layers (UDP, IP) do not cause packets for a QUIC connection to be delivered to the wrong endpoint." When the address
of one side changes, the other side still recognises the packets, checks the new path, and continues. This is
**connection migration**. For a validator in a data centre it rarely matters. For the home node, whose router may
rebind ports, it saves a full reconnection with its handshake and its lost gossip state.

### 6.4.5 0-RTT resumption

When two peers have talked before, TLS 1.3 lets the client keep a secret from the earlier session and use it to
encrypt data in its *first* packet of a new connection. This is **0-RTT data**: application data with zero round
trips of handshake in front of it. A libp2p developer described the attraction in 2025: "with QUIC session resumption
and 0-RTT we can bypass the handshake and just send a message".

The TLS 1.3 specification (RFC 8446) warns that 0-RTT data has weaker security. It "is not forward secret, as it is
encrypted solely under keys derived using the offered PSK", and "There are no guarantees of non-replay between
connections": an attacker can record the first flight and send it to the server again. For a request that changes
state, replay is dangerous. For gossip it is less dangerous, because gossip already handles duplicates, but a
replayed request still makes the server do work.

> **Design decision: 0-RTT resumption on peer-to-peer connections**
>
> - **The question.** Should Ethereum nodes that reconnect to a known peer use TLS 1.3 session resumption and 0-RTT
>   data, to send a message before the handshake completes? Raised in libp2p and ethp2p discussions in 2025-2026.
> - **The options.** (a) Full handshake on every connection. (b) Resumption with a full certificate check skipped, but
>   no early data. (c) Resumption with 0-RTT data.
> - **The choice and the reason.** No consensus-specs text addresses resumption, so libp2p clients follow their
>   libraries. The ethp2p transport specification (Chapter 32) chose (a) explicitly: an endpoint "MUST NOT enable
>   session tickets, resumption or 0-RTT, so every connection runs the full certificate check." The identity of the
>   peer is the reason: in these stacks the peer's identity is proven by its certificate in each handshake (Section
>   6.6.4), and a resumed session would rest on a secret from an earlier connection instead. Earlier ethp2p material
>   listed "0-RTT resumption" as a goal, so the position moved during 2026.
> - **If we had chosen differently.** With (c), a reconnecting node would save one RTT: about 100 ms within Europe and
>   300-400 ms between continents, on every reconnection. The cost would be replayable first messages without forward
>   secrecy, a resumption secret to store per peer, and a second authentication path that every client must implement
>   correctly. Since a node reconnects to the same peer rarely compared with the hours that a connection lasts, the
>   saving is small in total but can matter at the moment a node needs a specific peer quickly.
> - **Status.** Under debate. ethp2p: Specified as forbidden (2026). libp2p consensus clients: no Ethereum rule; not
>   required by any specification as of December 2026.

### 6.4.6 Datagrams inside QUIC

RFC 9221 adds a fourth service to QUIC: unreliable **QUIC datagrams**. They travel inside the encrypted QUIC
connection, under its congestion control, but they are not retransmitted and not ordered. The Cambridge presentation
lists their properties for attestations: "Lost DATAGRAMs are not retransmitted by QUIC; later messages do not wait
for missing stream bytes", "QUIC cannot fragment a DATAGRAM; oversized messages need application handling or a
fallback", and they are "Still congestion-controlled".

So a QUIC datagram is UDP's service, but with QUIC's encryption, authentication and congestion control. That fits a
message that is small, urgent and already sent redundantly: a gossiped vote that reaches each node from several peers
does not need every copy to arrive.

### 6.4.7 Why the transport matters for small urgent messages: one measurement

The same presentation reports a simulation that makes the abstract points concrete. In a simulated network of 1,024
nodes, every node published 1,400-byte messages. This size models a post-quantum vote that fits one packet: the
presentation assumes a signature of "~1 MTU" (the instances of Chapter 26 range from about 1.2 to 2.5 KB). The metric is
a coverage milestone: "time until 95% of nodes each receive 90% of other nodes' messages". The authors varied three
things: the congestion controller, streams against datagrams, and 0% or 1% packet loss (the slides say "1% configured
loss" and do not describe the loss model further). Two congestion controllers appear. **CUBIC** is a loss-based
controller: it treats a lost packet as a sign of congestion and cuts its sending rate. **BBR** (in versions v1 and v3)
is a model-based controller: it estimates the bottleneck bandwidth and the round-trip time and sends at that rate, so a
random loss does not cut its rate in the same way.

Table 6.1 - Coverage milestone p95 in ms, 1,024-node simulation, 1,400-byte messages (Salakhiev, Cambridge, October
2026)

| Controller | Stream, 0% loss | Datagram, 0% loss | Stream, 1% loss | Datagram, 1% loss |
|---|---|---|---|---|
| CUBIC | 1,698 | 1,593 | 2,875 | 2,784 |
| BBRv1 | 1,732 | 1,675 | 1,987 | 1,678 |
| BBRv3 | 1,728 | 1,650 | 1,980 | 1,660 |

Read the table in three steps.

1. **Without loss, the choices hardly matter.** All six values lie between 1,593 and 1,732 ms.
2. **With 1% loss, the congestion controller matters most.** On streams, CUBIC goes from 1,698 to 2,875 ms: 1,177
   ms slower, or 69% (2,875 / 1,698 = 1.69). BBRv1 goes from 1,732 to 1,987 ms, only 255 ms slower. Every loss cuts
   CUBIC's rate; with thousands of small messages on many links, losses are frequent, so CUBIC is often slow.
3. **Datagrams remove the remaining head-of-line wait.** With BBRv1 and 1% loss, datagrams reach the milestone at
   1,678 ms against 1,987 ms on streams, 309 ms earlier, and only 3 ms later than without loss. With BBRv3 the
   datagram value moves by 10 ms (1,650 to 1,660). With CUBIC the datagram gain is small (91 ms), because the
   controller's slowdown dominates.

The same presentation also compared message sizes: 1,500-byte messages reached the 50% milestone at 991 ms and
1,400-byte messages at 945 ms, so "6.7% fewer bytes → 4.6% lower p50", with "No observed latency cliff between these
two sizes in this setup".

Treat these numbers as what they are: one simulation, with one topology and one loss model, presented as research.
They do not describe mainnet, where gossipsub runs on QUIC streams or on TCP. But they show the shape of the problem.
For a large message such as a block, throughput dominates, and a loss costs one retransmission among many packets.
For thousands of small votes in a tight time budget (Chapter 16), what matters is how each loss is handled: whether
it cuts the sending rate, and whether it blocks the messages behind it. TCP gives no choice in either. QUIC lets the
application choose both the controller and, with datagrams, the reliability.

> **Design decision: streams or datagrams for small urgent gossip**
>
> - **The question.** Should votes and other small, redundant gossip messages travel on reliable QUIC streams, as
>   all Ethereum gossip does today, or in unreliable QUIC datagrams? Raised in post-quantum networking research in
>   2025-2026, because post-quantum signatures make each vote one or two packets (Chapter 28).
> - **The options.** (a) Reliable streams (today). (b) Datagrams for messages that fit one packet, streams for the
>   rest. (c) Datagrams with application-level erasure coding, as suggested in the 2025 RLNC research for block
>   chunks (Chapter 33).
> - **The choice and the reason.** None yet. Streams are what gossipsub and every client implement. The ethp2p
>   transport enables datagrams in every handshake "before they are used", so that "the datagram protocol [can]
>   start later without a new application protocol name", but notes that "nothing sends datagrams yet".
> - **If we had chosen differently.** With (b) the simulation above suggests up to about 300 ms less delay at the p95
>   milestone under 1% loss with BBR, which is a large part of an 800 ms interval in lean consensus (Chapter 29).
>   The costs: a message that does not fit one packet needs a fallback; a lost copy is not repaired, so the gossip
>   protocol's redundancy must cover it; and every client must implement a second delivery path.
> - **Status.** Proposed (research and simulation, 2026). Not specified for the beacon chain or lean consensus as of
>   November 2026.

## 6.5 What a secure channel must provide

### 6.5.1 Four properties

Put Mallory on the path between Lisbon and Frankfurt. She controls a router; she can read, drop, change and insert
packets. What should the home node demand from the channel before it trusts what arrives? The consensus
specification's rationale ("Why are we using encryption at all?") gives a list. Four entries matter for every design
in this book:

1. **Confidentiality.** "No observer can eavesdrop on the content of our messages." Mallory sees ciphertext only.
2. **Integrity.** "The data has not been tampered with by a third-party while in transit." If Mallory changes,
   inserts, reorders or replays a record, the receiver detects it and drops the connection.
3. **Peer authentication.** "The peer I'm talking to is really who they claim to be and who I expect them to be." The
   home node expected the Frankfurt key; the channel proves that the other end holds the matching private key.
4. **Forward secrecy.** "In the case that a peer key is compromised, the content of a past conversation will not be
   compromised." If Mallory records the session today and steals the Frankfurt node's private key next year, she
   still cannot decrypt the recording.

Two further properties appear in the comparison below. **Identity hiding** means that a passive observer, or an
active attacker who is not the intended peer, does not learn the identities in the handshake. **Key confirmation**
means that each side learns, before it relies on the channel, that the other side really derived the same keys.

### 6.5.2 The building blocks

Every secure channel in this book builds these properties from the same three primitives of Chapter 2.

- **Ephemeral key agreement** gives confidentiality and forward secrecy. Each side creates a fresh key pair for this
  connection only, the two sides run Diffie-Hellman (DH) on the fresh keys, and both obtain the same shared secret.
  After the handshake both delete the fresh private keys. A later theft of long-term keys cannot recover a secret
  that no longer exists anywhere.
- **A key derivation function** turns the shared secret into several keys: one for each direction, and sometimes
  separate keys for encryption and for authentication tags.
- **Authenticated encryption with associated data (AEAD)**, such as ChaCha20-Poly1305 or AES-GCM, gives
  confidentiality and integrity for every record. Each record carries a 16-byte tag; a record whose tag does not
  verify is rejected.

Ephemeral key agreement alone authenticates nobody. Mallory can run one DH with Lisbon and another with Frankfurt and
relay between them: a **man-in-the-middle attack**. The handshake must therefore tie the shared secret to the
long-term identity key that the dialer expected. There are two ways to do this, and the three families of Section 6.6
use both:

- **Static key agreement.** Include a DH with the peer's long-term key in the derivation. Only the holder of that
  private key can compute the session keys. The proof is *implicit*: it becomes visible when the peer sends the first
  record that verifies.
- **A signature.** The peer signs data that is unique to this handshake, such as its ephemeral key or a hash of all
  handshake messages so far (the **transcript**). The proof is *explicit* and arrives with the signature.

A third ingredient protects the handshake itself. TLS 1.3 and Noise both hash the whole handshake transcript into their
keys or into a final check. In TLS 1.3 the `Finished` message carries `HMAC(finished_key, Transcript-Hash(...))` over
every handshake message sent before it (RFC 8446, Section 4.4.4). Noise keeps a running hash of all handshake messages,
including the clear-text keys of message 1, and uses it as associated data for every encrypted handshake item, so each
encrypted item authenticates everything sent before it. Neither hash covers what was negotiated before the handshake
began, such as libp2p's clear-text choice of `/noise` (Section 6.8.3). If Mallory changed any byte of an earlier
handshake message, for example to remove a strong algorithm from an offer, the check fails. Chapter 9 shows that RLPx's
custom construction lacks some of this protection.

### 6.5.3 Authentication without certificate authorities

On the web, a browser authenticates `example.com` through a certificate signed by a certificate authority that the
browser trusts. A permissionless network has no such authority. Who would certify the node key of a home validator?

Ethereum uses **self-certifying identities** instead. The identity of a node *is* its public key, or a hash of it:
the node ID of Chapter 4 and the peer ID of Chapter 17. The dialer learns the expected key from discovery, inside a
signed node record. Authentication then answers exactly one question: does the other end hold the private key for
this public key? It does not say that the peer is honest, unique or long-lived. Anyone can create a million keys
(Chapter 4). Authentication makes a key *meaningful*, so that behaviour can be attributed to it: a peer score, a ban,
a record of good service. It does not make keys scarce.

> **Common mistake.** "The transport gives non-repudiation, so a log of a peer's messages proves what it sent." The
> consensus specification does list "Non-repudiation: the originating peer cannot dispute that they sent the
> message" among the properties of transport encryption. The secure channels in this book do not give it. After the
> handshake, every record is protected with symmetric keys that *both* sides hold, so either side could have produced
> any record. A recording proves nothing to a third party. Non-repudiation comes only from signatures on the objects
> themselves: a block signed by its proposer, an attestation signed by its validator. That is application-level
> cryptography, which the same rationale section mentions separately.

### 6.5.4 Why encrypt the gossip of a public chain?

Everything in a block becomes public a few seconds after it is proposed. Attestations are public. Transactions are
public as soon as they enter a mempool. So why do Ethereum nodes pay for handshakes and encryption at all? There are
three good reasons, and it is important to see what each one buys.

**Identity.** Peer scoring, peer limits per identity and every defence against eclipse attacks (Chapter 4) assume
that "peer X" means the same thing tomorrow as today. Without authentication, Mallory on the path could answer in
the name of any node. A secure channel binds the connection to the key from the node record.

**Tamper resistance.** Signed objects are protected anyway: Mallory cannot forge a block. But much of what travels
is not signed by its sender: transaction announcements, request and response framing, `Status` messages, lists of
hashes, the choice of which messages to forward. An on-path attacker on a plaintext connection could drop selected
announcements, rewrite a peer's `Status` so that it looks like it is on the wrong fork, or cut a large response in
the middle. Integrity turns all of these into a detected failure and a closed connection.

**Privacy against observers on the path.** Content becomes public, but *who sent what first* does not. Bitcoin's
BIP324 states the problem for its own unencrypted protocol: a "global passive attacker eavesdropping on all Bitcoin
P2P connections can trivially identify the source and timing of a transaction". The same holds for the first
appearance of an Ethereum transaction or attestation. Encryption forces such an attacker to become active: to run
nodes and get honest nodes to connect to them, which costs more and can be noticed.

What encryption does *not* give is just as important:

- **No protection from your peers.** A peer decrypts everything you send it. In May 2024 Heimbach et al. ran four
  ordinary nodes for three days and located more than 15% of validators by watching which attestations arrived
  from which peer. That research is the subject of Chapter 24. Encryption on the path was irrelevant to it.
- **No hiding of the protocol.** RLPx handshake messages have recognisable sizes; a libp2p TCP connection starts
  with the clear-text string `/multistream/1.0.0` (Chapter 17); a libp2p QUIC handshake sends the application
  protocol name `libp2p` in clear. An observer knows that you run an Ethereum node, even if not what you say.
- **No hiding of metadata.** IP addresses, packet sizes and timing remain visible.

> **Design decision: encrypt peer-to-peer traffic at all**
>
> - **The question.** Should connections between nodes of a public blockchain be encrypted and authenticated, when
>   the data they carry is public anyway? Decided separately by each stack: devp2p in 2014-2015, the beacon chain in
>   2019, Bitcoin much later with BIP324.
> - **The options.** (a) Plaintext, as Bitcoin's original (v1) protocol still is. (b) Encryption without peer
>   authentication (Bitcoin's BIP324). (c) Encryption with authentication to the node key (every Ethereum stack).
> - **The choice and the reason.** (c). The consensus rationale gives the properties: authentication,
>   confidentiality, integrity and, depending on the mechanism, forward secrecy, "useful for privacy, safety, and
>   censorship resistance". For the execution layer no decision record from 2014 survives; Chapter 9 reconstructs it
>   from the design: the dialer already knows the node key from discovery, so authentication costs almost nothing.
> - **If we had chosen differently.** With (a), Mallory on the path could impersonate any node, rewrite unsigned
>   messages and drop chosen announcements without detection. Peer scores would attach to IP addresses rather than
>   keys. A passive observer on a large network link could map who sends which transaction first. The saving would
>   be small: the handshakes of Table 6.2 cost one or two round trips and some hundreds of bytes per connection. One
>   honest advantage of (a): plaintext lets operators debug traffic with standard tools, and lets researchers
>   measure the network passively.
> - **Status.** Mainnet: RLPx since Frontier (30 July 2015); Noise on the beacon chain since genesis (December 2020);
>   TLS 1.3 on QUIC, the primary consensus transport since 6 July 2026.

> **Design decision: authenticate every connection to a node key, or encrypt without authentication**
>
> - **The question.** Should the secure channel prove the peer's long-term identity in every handshake, or only
>   encrypt and leave identity to other mechanisms?
> - **The options.** (a) Authenticated handshakes bound to a persistent node key (Ethereum). (b) Unauthenticated,
>   opportunistic encryption with a pseudorandom byte stream (Bitcoin's BIP324, status Deployed).
> - **The choice and the reason.** Ethereum chose (a), because its node identity is used everywhere above the
>   transport: discovery tables, node records, peer scoring. Bitcoin chose (b) and explained why in BIP324: "Due to
>   Bitcoin's permissionless nature, authentication will always be restricted to specific scenarios", so it "should
>   be addressed separately (if desired)". BIP324 exports a **session ID** for that purpose: two operators can compare
>   it, or a later protocol can authenticate it (**channel binding**). An active man-in-the-middle is then "forced to
>   incur a risk of being detected". BIP324 rejected TLS and Noise because neither offers "a sufficiently modular
>   treatment of encryption and authentication", a pseudorandom byte stream, or secp256k1.
> - **If we had chosen differently.** With (b), an Ethereum handshake would reveal nothing to an observer: BIP324
>   sends a 64-byte ElligatorSwift-encoded key that looks like random bytes, followed by up to 4,095 bytes of random
>   "garbage", so even the first message has no fixed size. Ethereum's handshakes are recognisable. But an Ethereum
>   node could no longer know that the peer in its table is the peer on the connection. Every defence that keys on
>   identity, from eclipse limits to peer scores, would rest on IP addresses alone. The cost of (a) appears in
>   Section 6.10: every persistent identity key is a signature or static key that must be replaced when elliptic
>   curves fall, while BIP324 only needs a new key exchange.
> - **Status.** (a) Mainnet on both Ethereum layers. (b) Deployed in Bitcoin; not considered for Ethereum in the
>   sources.

## 6.6 Three handshake families

### 6.6.1 The common shape

An **authenticated key exchange** is the short protocol at the start of a secure channel that produces the session
keys and the proof of identity. All three families in Ethereum have the same skeleton:

```mermaid
sequenceDiagram
    participant D as Dialer (Alice)
    participant L as Listener (Bob)
    D->>L: my ephemeral key [+ identity, if safe]
    L-->>D: my ephemeral key + my identity proof
    D->>L: my identity proof [+ first data]
    Note over D,L: records under AEAD keys, one per direction
```

Square brackets mark optional parts. After the three handshake messages, the two sides send records.

They differ in four choices:

1. **Must the dialer know the listener's key in advance?** If yes, the first message can already be encrypted to
   it, and the handshake can be shorter.
2. **How is identity proven?** By static key agreement (implicit) or by a signature (explicit).
3. **Who reveals their identity first?** The first to reveal it reveals it to an unauthenticated party.
4. **Are the algorithms fixed or negotiated?**

### 6.6.2 ECIES: the RLPx handshake

**ECIES** (Elliptic Curve Integrated Encryption Scheme) is public-key encryption built from one DH: the sender
creates a fresh key pair, runs DH with the recipient's public key, and uses the result to encrypt and authenticate a
message that only the recipient can open. RLPx builds its whole handshake from two ECIES messages (Chapter 9):

```mermaid
sequenceDiagram
    participant I as Initiator (Lisbon)
    participant R as Recipient (Frankfurt)
    I->>R: auth: ECIES to recipient's static key<br/>(signature, initiator static key, nonce)
    Note right of R: 384-483 B
    R-->>I: ack: ECIES to initiator's static key<br/>(recipient ephemeral key, nonce)
    Note right of R: 317-416 B
    Note over I,R: frames: AES-256-CTR + Keccak-256 MAC
```

The note under each arrow gives the size of that message.

Now apply the four choices. (1) The initiator must know the recipient's static key: it comes from the node record,
and RLPx has no way to work without it. (2) The `auth` message carries a signature and the initiator's static key,
encrypted to the recipient. Chapter 9 explains why only the holder of the initiator's static key can make that
signature recover to an ephemeral key it controls. But the recipient has no check that can fail before it answers:
a forged signature still recovers to *some* key, so a forgery shows only when the initiator's first frame fails its
MAC check. Both sides are therefore authenticated only when the first frames arrive. The recipient's proof is implicit:
the session keys depend on the contents of `auth`, which only the true recipient could decrypt. The initiator learns
that it talks to the right peer when the first frame's MAC verifies. (3) A passive observer sees two ciphertexts and
learns neither identity. (4) Nothing is negotiated: secp256k1, AES and Keccak-256 are fixed.

Forward secrecy comes from a DH between the two ephemeral keys, which travel inside the ECIES messages. The cost is
one round trip after TCP and, with go-ethereum's random padding, 701 to 899 bytes for both messages together.

The design is compact, and the first message is already confidential. Its weaknesses are those of a custom protocol:
Chapter 9 shows a keystream that both directions share and an unusual MAC construction, and the handshake has no
way to change its algorithms without a new protocol version.

### 6.6.3 Noise: patterns of DH operations

**Noise** is a framework for building handshakes out of DH operations. A **handshake pattern** is a short script.
Each message lists tokens: `e` (send a fresh ephemeral key), `s` (send my static key, encrypted if a key already
exists), and `ee`, `es`, `se`, `ss` (run a DH between my and your ephemeral or static keys and mix the result into
the running key). Two patterns matter here.

```text
  XX (no static key known before)    IK (responder static key known)
                                       <- s    (before the handshake)
    -> e                               ...
    <- e, ee, s, es                    -> e, es, s, ss
    -> s, se                           <- e, ee, se
```

**XX** needs three messages, 1.5 round trips. The dialer can send encrypted data together with message 3, so it waits
one round trip before it can send. **IK** needs two messages and one round trip, and the initiator's first message is
already encrypted to the responder, as in RLPx. But IK needs the responder's *Noise static key* in advance.

libp2p, and therefore the beacon chain on TCP, uses XX with the fixed suite `Noise_XX_25519_ChaChaPoly_SHA256`. The
Noise static key is an X25519 key, while the node's identity is a secp256k1 key, and Noise can only run DH on its own
curve. So each side signs its Noise static key with its identity key and sends the signature in the encrypted payload.
With secp256k1 identities the three messages are 34, 210 and 178 bytes including 2-byte length prefixes: 422 bytes in
total, for a typical 71-byte signature and no extensions (Chapter 17). The listener reveals its identity in message 2,
before it knows who dials; the dialer reveals its identity in message 3, only after it has authenticated the listener.

Why not IK, since an Ethereum dialer knows the listener's record? The record carries the secp256k1 identity key, not
the X25519 Noise static key. libp2p once specified "Noise Pipes" (IK with an XX fallback) and removed it in 2020
because it was "determined to add too much complexity to be worth the benfit [sic]". Other networks make the
opposite choice when the key is known in advance: the Aptos validator network uses IK, because the responder's
static key is known from the on-chain validator set.

### 6.6.4 TLS 1.3: negotiated, certificate-based, inside QUIC

**TLS 1.3** (RFC 8446) is the secure channel of the web. Its handshake in the form QUIC uses:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello: key shares, offered groups,<br/>cipher suites, ALPN (#quot;libp2p#quot;)
    S-->>C: ServerHello: chosen group + key share
    S-->>C: EncryptedExtensions, CertificateRequest,<br/>Certificate, CertificateVerify, Finished
    C->>S: encrypted: Certificate, CertificateVerify,<br/>Finished [+ first application data]
```

The two arrows from the server travel together, in one flight. Everything after `ServerHello` is encrypted: the
rest of the server's flight and the client's second flight.

The `ClientHello` offers algorithms and already carries a key share for the group the client expects the server to
pick. The server picks one, answers with its own share, and from then on everything is encrypted. `CertificateVerify`
is a signature over the transcript with the certificate's key; `Finished` is a MAC over the transcript. On the web
only the server is authenticated; libp2p requires a client certificate too (`CertificateRequest`), so both sides are.
**ALPN** (Application-Layer Protocol Negotiation) is the TLS extension that names the application protocol; libp2p
sends the value `libp2p`, in clear.

A peer-to-peer node has no certificate authority, so libp2p uses a **self-signed certificate** with a fresh key and
binds it to the node identity with an X.509 extension that carries the identity key and its signature over the
certificate key. The certificate in the libp2p test vector is 446 bytes. Inside QUIC the whole exchange takes one
round trip together with the transport handshake. In bytes it is the largest of the three. The TLS messages of both
sides, with the two certificates, are about 1.7 KB. On the wire the handshake is about 3 to 3.6 KB, because RFC 9000
pads every datagram that carries an Initial packet (the client's first, the server's first, and the client's second
when it acknowledges the server's Initial packet) to 1,200 bytes (Chapter 17).

The order of identity disclosure is the same as in XX: the server sends its certificate before it knows the client;
the client sends its certificate only after it has checked the server's.

### 6.6.5 Side by side

Table 6.2 compares the three families as Ethereum uses them. The handshake figures come from Chapters 9 and 17, which
derive them byte by byte; the RTT counts assume RTT = 100 ms between Lisbon and Frankfurt. "First answer" means the
first response of the application protocol: the `eth` `Status` on RLPx and a req/resp `Status` on libp2p.

Table 6.2 - The three handshake families in Ethereum (derived from the specifications in Chapters 9 and 17; not
measured)

| | ECIES (RLPx) | Noise XX (libp2p on TCP) | TLS 1.3 (libp2p on QUIC) |
|---|---|---|---|
| Transport below | TCP | TCP | QUIC over UDP |
| Handshake messages | 2 | 3 | 3 flights |
| Handshake RTT on top of the transport | 1 | 1.5 (dialer sends after 1), plus 1 to negotiate `/noise` | 0: shares QUIC's 1 RTT |
| Handshake bytes | 701-899 B | 422 B (+ 56 B negotiation in clear) | about 1.7 KB of TLS messages; about 3-3.6 KB on the wire with padding |
| RTT to first answer | 3 (300 ms) | 6 (600 ms); 4 with both optimisations | 3 (300 ms); 2 with optimistic negotiation |
| Listener's key needed in advance | yes | no | no |
| How identity is proven | ECIES to static keys + signature | identity-key signature over Noise static key | identity-key signature over certificate key, then `CertificateVerify` |
| Identities visible to a passive observer | neither | neither | neither (certificates encrypted) |
| Forward secrecy | yes (ephemeral ECDH) | yes (`ee`) | yes (ephemeral key shares) |
| Algorithms | fixed | fixed suite | negotiated (groups, cipher suites) |
| Overhead per record | 48-63 B per frame | 18 B per Noise message (2 length + 16 tag) | QUIC headers + 16 B tag |

Three lessons follow from the table.

First, **bytes do not decide; round trips do.** TLS in QUIC sends the most bytes and is among the fastest. Chapter 17
puts it plainly: "For a connection that will carry megabytes of gossip, neither number matters. The round trips do."

Second, **the cost of a connection is mostly above the handshake.** Noise XX itself costs 1.5 RTT, but the TCP path
of libp2p spends one more RTT to choose Noise, one to choose a multiplexer and one to choose the protocol on each new
stream (Sections 6.7 and 6.8). RLPx needs none of these steps, which is why its simple design reaches the first
answer in three round trips.

Third, **negotiation is a security property.** Only TLS can change its key exchange without a new protocol. This
matters for the post-quantum transition (Section 6.10).

Figure 6.2 - Time to first application answer, Lisbon-Frankfurt, RTT 100 ms

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %L ms
    tickInterval 100millisecond
    section RLPx
    TCP         :0, 100
    auth/ack    :100, 200
    Status      :200, 300
    section TCP + Noise
    TCP         :0, 100
    /noise      :100, 200
    Noise XX    :200, 300
    muxer       :300, 400
    stream      :400, 500
    Status      :500, 600
    section QUIC
    QUIC+TLS    :0, 100
    stream      :100, 200
    Status      :200, 300
```

Each bar is one round trip of 100 ms. RLPx sends Hello and Status in its third round trip (Chapter 9).

> **Design decision: a fixed cipher suite, or negotiated algorithms**
>
> - **The question.** Should a handshake fix its algorithms, or let the peers negotiate them in each handshake?
>   Decided for RLPx in 2014-2015 and for libp2p Noise in 2019-2020; TLS 1.3 arrived with QUIC.
> - **The options.** (a) One fixed suite, changed only by a new protocol version (RLPx; Noise with
>   `Noise_XX_25519_ChaChaPoly_SHA256`). (b) Negotiation inside the handshake, protected by the transcript (TLS 1.3).
> - **The choice and the reason.** Both stacks chose (a) where they could. libp2p fixed one suite because negotiation
>   is "a huge source of incidental complexity" (Chapter 17), and a fixed suite cannot be downgraded. On QUIC,
>   Ethereum took TLS 1.3 because QUIC requires it, not because negotiation was wanted.
> - **If we had chosen differently.** The post-quantum transition is the clearest test. TLS libraries added the
>   hybrid group X25519MLKEM768, and consensus clients on QUIC started to use it with no change to any Ethereum
>   specification (Section 6.10). Noise needs a new protocol name, a new libp2p specification and a choice between
>   old and new names in clear text, which an on-path attacker can use to force the old suite. RLPx needs a new
>   handshake design and a coordinated rollout across all execution clients. In return, a negotiating protocol
>   carries code for algorithms that nobody should use, and its negotiation must itself be protected: TLS 1.3 does
>   this with the transcript hash in `Finished`.
> - **Status.** Mainnet: fixed suites in RLPx (since 2015) and Noise (since December 2020); negotiation in TLS 1.3 on
>   QUIC (primary consensus transport since 6 July 2026).

## 6.7 Stream multiplexing

### 6.7.1 The problem

One peer connection carries several conversations at once. On the consensus layer a single peer may, in the same
second, send gossip on about 70 topics, answer a request for blocks, send a `Ping` and ask for metadata. On the
execution layer `eth` and `snap` share a connection. **Multiplexing** means carrying several independent
conversations over one connection, so that each behaves as if it had the connection to itself.

The naive answer is one connection per conversation. It fails on cost. Every connection pays the full handshake of
Table 6.2, keeps its own state in the operating system and, behind a home router, its own NAT mapping. Chapter 9
makes the count for RLPx: with 100 peers and two protocols, separate connections would mean 200 connections, each
with its own 701 to 899 bytes of handshake. For request/response protocols that open a conversation per request, a
new connection per request would add several round trips to every request. And separate TCP connections to the same
peer compete with each other for the same path, each with its own congestion controller.

So all three stacks put many conversations on one connection. They do it at three different heights, and the height
decides which kind of head-of-line blocking remains.

### 6.7.2 Three designs

**Tag each message, one stream.** RLPx gives each protocol a range of message IDs on the single RLPx stream
(Chapter 9). This is cheap: no extra bytes, no extra messages. But messages cannot be interleaved. A message is
written whole, so a large message blocks everything behind it, even on a perfect network. This is head-of-line
blocking *in the application*.

> **Example.** The home node in Lisbon serves a 10 MiB response to a peer over RLPx with its 20 Mbit/s upload
> (Chapter 9). 10 MiB = 10,485,760 bytes × 8 = 83,886,080 bits; at 20,000,000 bit/s that takes about 4.2 s. Any
> transaction announcement for the same peer waits behind it for up to 4.2 s. No packet was lost.

**A multiplexer above TCP.** mplex and yamux, the libp2p multiplexers on TCP, cut each stream's data into frames
that carry a stream ID, and interleave frames of different streams (Chapter 17). A small message waits for at most
one frame of the large one, not for all of it. A good multiplexer also needs per-stream **flow control**: a limit on
how much unread data the sender may push into one stream. Without it, a reader that is slow on one stream forces the
receiver either to buffer without limit or to stop reading the whole connection. yamux gives each stream a receive
window of 256 KiB; mplex has no flow control. A client developer argued in 2025 that this is "mostly a theoretical
issue" for Ethereum, because a peer stuck on one stream "is likely dead/useless and can be disconnected anyway".

But all frames still share one TCP byte stream. A lost TCP packet stops every stream until the retransmission
arrives (Section 6.2.3). The multiplexer removes head-of-line blocking in the application and keeps it in the
transport.

**Streams in the transport.** QUIC's streams are part of the transport. Frames of different streams share packets,
but loss recovery and flow control work per stream. A lost packet delays only the streams whose bytes it carried.

Table 6.3 - Where head-of-line blocking remains

| Design | Example | Blocked by a large message? | Blocked by a lost packet? | Extra round trips to set up |
|---|---|---|---|---|
| Tagged messages, one stream | RLPx message-ID offsets | yes (4.2 s for 10 MiB at 20 Mbit/s) | yes, every protocol | 0 |
| Multiplexer above TCP | mplex, yamux | no (one frame) | yes, every stream | 1 (choose the multiplexer) |
| Streams in the transport | QUIC | no | only the affected stream | 0 |

> **Design decision: QUIC as the primary consensus transport, and why TCP stays**
>
> - **The question.** Which transport should consensus clients prefer, and should TCP remain? The multiplexer
>   problem forced the question: libp2p deprecated mplex, yamux never became mandatory in every client, and in
>   2024 the clients agreed "to move straight to QUIC" instead of migrating to yamux. Decided on 6 July 2026.
> - **The options.** (a) TCP with a multiplexer only. (b) QUIC primary, TCP as a required fallback. (c) QUIC only.
> - **The choice and the reason.** (b), by consensus-specs PR #5330. The new rationale names exactly the properties
>   of this chapter: "native stream multiplexing, built-in TLS 1.3 security, lower connection-establishment latency
>   (including 0-RTT), and superior NAT-traversal properties". TCP stays "as a fallback for environments where QUIC or
>   UDP is unavailable or blocked". Both transports are MUST in the merged text.
> - **Why TCP stays.** One reviewer wanted TCP because "ocassionally middleboxes block UDP traffic". A Nimbus developer
>   answered that "we already have a de-facto hard requirement on UDP working (discv5)": a node whose UDP is blocked
>   cannot discover peers anyway. The stronger argument came from Teku: some users have broken UDP port forwarding and
>   "can rely on the MPLEX fallback and might not even know they have some issue with their UDP config". Removing TCP
>   would cut those users off silently.
> - **If we had chosen differently.** With (a), the consensus layer would keep a multiplexer that its own library
>   maintainers deprecated, plus three negotiation round trips per connection (6 RTT to the first answer, against 3 on
>   QUIC). With (c), the stack would lose a whole column of Figure 6.1 (Noise, mplex, yamux, two negotiations), and the
>   classical-only Noise handshake would disappear from the post-quantum work list (Section 6.10). The price would be
>   the users whose UDP does not work, who would lose all inbound and some outbound connectivity at once. Chapter 17
>   gives the full history.
> - **Status.** Mainnet specification since 6 July 2026; client defaults differ (Nimbus had not enabled QUIC by default
>   in June 2026; Teku added QUIC in September 2026).

## 6.8 Protocol negotiation

### 6.8.1 The problem

After the secure channel is up, the next bytes must go to the right code. A gossip frame given to the request
parser, or `eth/71` bytes given to an `eth/72` decoder, produce errors or, worse, wrong behaviour. The peers must
agree on *which protocol and version* each piece of data belongs to. This is **protocol negotiation**. It is the
place where a network adds new versions without a flag day, so it decides how a network evolves.

### 6.8.2 Four ways to do it

1. **Exchange lists once, then use fixed tags.** Each side sends the list of protocols and versions it supports;
   both compute the common set by the same rule; every later message carries a short tag. RLPx does this with
   `Hello` and message-ID offsets (Chapter 9). It costs one message per side, which RLPx sends right behind the
   handshake, and nothing per message.
2. **Name the protocol on every new stream.** The opener proposes a protocol by name; the other side echoes it or
   refuses. libp2p's multistream-select does this (Chapter 17), and on TCP it also uses it to choose the security
   protocol and the multiplexer. Proposing `/noise` costs 28 bytes:
   `/multistream/1.0.0\n` with its length byte (20 bytes) and `/noise\n` with its length byte (8 bytes). The cost in
   time is one round trip per negotiation, unless the opener sends its data **optimistically** behind the proposal,
   which works only if the proposal is accepted.
3. **Negotiate inside the handshake.** TLS carries the application protocol in ALPN, and libp2p's Noise payload can
   list the supported multiplexers ("inlined muxer negotiation", Chapter 17). The choice costs no extra round trip,
   and the transcript protects it.
4. **Announce in advance.** The node record lists what a node supports: separate ports for `tcp` and `quic`, the
   `eth` fork ID, the subnets a node serves (Chapters 8 and 18). The dialer chooses before it connects, so nothing is
   negotiated on the connection.

> **Example. Negotiation that costs more than the message.** A consensus client opens a new stream for a `Status`
> request. Multistream-select sends 20 bytes of header and 44 bytes for the protocol name
> `/eth2/beacon_chain/req/status/2/ssz_snappy`, and the responder echoes 64 bytes. The `Status` message itself is 92
> bytes of SSZ. One round trip of negotiation precedes a request that fits in one packet (Chapter 17).

### 6.8.3 Negotiation is a security question

A negotiation that happens *before* the secure channel exists runs in clear text. An attacker on the path can then
change it. The post-quantum work on Noise shows the danger. libp2p chooses the security protocol by multistream-select
in clear text, so when a node proposes a new hybrid Noise variant, an attacker can answer "na" (not available) in
the listener's name. Both peers fall back to classical `/noise` and neither notices. A reviewer demonstrated this
downgrade with two js-libp2p nodes in 2026 (Chapter 17).

The rule that follows: negotiate either *inside* the secure channel, or in a way that the handshake transcript
covers, so that a changed offer makes the handshake fail. TLS 1.3 follows it for algorithms and ALPN. Negotiation in
clear text also makes the connection easy to fingerprint, as Section 6.5.4 noted for multistream-select and ALPN.

## 6.9 Reachability behind home routers

### 6.9.1 The problem in numbers

Chapter 4 explained what a NAT router does: it creates a mapping when a node inside sends a packet out, and drops
packets from outside that match no mapping. The home node can dial anybody, but nobody can dial it. In May 2024
Heimbach et al. saw about 16,500 IP addresses per day in consensus-layer discovery, but only about 8,100 per day
that answered: 8,100 / 16,500 ≈ 49%. Roughly half of the nodes cannot be dialled.

> **Example. Who carries the inbound connections?** Take the reference network of 10,000 nodes, each wanting about
> 100 peers, and assume that half of the nodes accept no inbound connections. Every connection needs at least one
> reachable end. The 5,000 unreachable nodes want 5,000 × 100 = 500,000 connections, and all of them must land on the
> 5,000 reachable nodes: 100 inbound connections each, before the reachable nodes have connected to *each other*.
> So either reachable nodes keep about twice the peer count, or unreachable nodes end with fewer peers than they want,
> or both. In practice peer limits cap the reachable nodes, so the unreachable ones accept smaller peer sets, and the
> reachable ones, often in data centres like Frankfurt, carry everybody's inbound load. Chapter 18 shows how clients
> handle this imbalance.

### 6.9.2 Four techniques

**Port mapping.** The owner forwards a port on the router by hand, or the client asks the router to open one with
the UPnP or NAT-PMP protocols. go-ethereum's `--nat` flag does this; no Ethereum specification describes it. It
works only when the router supports the protocol and has it enabled, and when the home router is the only NAT on the
path. A client developer summed up why the consensus layer never made inbound reachability a hard rule: because of
ISPs and VPNs, "we can't make this a hard requirement without cutting off a non trivial amount of node operators".

**Learning your own address and reachability.** A node behind NAT does not know its public address. Peers tell it:
discovery replies report the address at which a packet was seen (Chapter 4), and libp2p's identify protocol carries
an `observedAddr` (Chapter 17). Whether that address can be *dialled* is a different question. libp2p's **AutoNAT**
answers it: the node asks other peers to dial it back. In AutoNAT v2 the node sends a list of addresses and a nonce;
the server dials exactly one address and must return the nonce over that new connection. Version 2 tests each address
separately and adds a defence against amplification when the address to test differs from the requester's observed
IP address.

**Hole punching.** Two nodes behind NAT can often still connect directly. Each sends a packet to the other's public
address at about the same moment. Alice's outgoing packet creates a mapping in her router that lets Bob's packet in,
and the same happens in Bob's router. The libp2p specification of DCUtR describes the limits: the technique "works
well for UDP, and reasonably well for TCP", it does not work every time, and it needs "rendezvous and
synchronization", usually through signalling servers.

**Relays.** A third node with a public address forwards traffic between two nodes that cannot reach each other.
This always works, but the DCUtR specification calls relayed connections "high-latency, low-bandwidth" and relays
"expensive to scale and maintain if they have to carry all the NATed node traffic in the network". libp2p's circuit
relay v2 therefore offers limited relaying: a relayed connection has a maximum duration and a data cap in each
direction.

libp2p combines the last two in **DCUtR** (Direct Connection Upgrade through Relay). Two nodes first connect through
a relay. Then:

```mermaid
sequenceDiagram
    participant B as B (behind NAT,<br/>opened relayed conn)
    participant A as A
    B->>A: Connect: my observed addresses
    Note left of B: B starts an RTT timer
    A-->>B: Connect: my observed addresses
    Note left of B: B now knows the RTT
    B->>A: Sync
    Note left of B: B waits RTT / 2
    Note right of A: A dials on receiving Sync
    Note over B,A: both dial at the same moment
    alt TCP
        Note over B,A: simultaneous open
    else QUIC
        A->>B: A dials
        loop every 10-200 ms, to open B's mapping
            B->>A: UDP packet of random bytes
        end
    end
```

The box at the bottom shows how "both dial" works on each transport: TCP or QUIC.

Waiting half a round trip after `Sync` makes the two dials meet in the middle. If a direct connection forms, the
nodes move new streams to it and close the relay connection. If not, they keep the relay.

### 6.9.3 Why UDP and QUIC help

The consensus specification states it directly: "UDP also has better NAT traversal properties than TCP—something we
desperately pursue in peer-to-peer networks." Three reasons appear in this chapter. A UDP mapping is created by any
outgoing packet, and with a permissive router one packet to anyone opens the port for everyone (the full-cone case
of Chapter 4). TCP hole punching needs both sides to open at the same instant, which DCUtR reports as less reliable.
And QUIC's connection IDs let a connection survive when the router changes its mapping (Section 6.4.4), where TCP
would have to start again.

### 6.9.4 What Ethereum does

Ethereum uses almost none of these techniques. The consensus specification requires: "All listening endpoints must be
publicly dialable, and thus not rely on libp2p circuit relay, AutoNAT, or AutoRelay facilities. (Usage of circuit
relay, AutoNAT, or AutoRelay will be specifically re-examined soon.)" That sentence has been in the specification
since genesis. Hole punching for discv5 was proposed in the discv5 v5.2 work, but is not in the main specification
(Chapter 8). Execution clients map ports with UPnP or NAT-PMP where they can.

> **Design decision: require public reachability instead of relays and hole punching**
>
> - **The question.** How should nodes behind NAT take part: by making themselves reachable, or with help from the
>   network (relays, coordinated hole punching, dial-back tests)? Decided in the consensus specification of 2019-2020;
>   unchanged since.
> - **The options.** (a) Require publicly dialable endpoints and leave port mapping to the operator. (b) Use libp2p
>   circuit relay v2, DCUtR and AutoNAT. (c) Add hole punching to discovery only.
> - **The choice and the reason.** (a). A relay is a third party on the path of time-critical messages: it adds a hop
>   and its latency, it must be trusted to forward, it concentrates traffic, and someone must pay for its bandwidth.
>   Discovery also assumes that nodes meet "on equal footing" (discv5 rationale). The requirement is a MUST in the
>   text but cannot be enforced, and client developers refused to make it a hard check.
> - **If we had chosen differently.** With (b), the home node in Lisbon could accept peers through a relay and often
>   upgrade them to direct connections, so the inbound load of Section 6.9.1 would spread more evenly. But each
>   relayed gossip message would take an extra hop, relays would see the traffic pattern of every node behind them,
>   and an attacker who runs many cheap relays would gain a position on many paths, which is the start of an eclipse
>   attack (Chapter 4). Relays with data caps would also fail exactly when a large block or column must pass. With
>   (c), discovery could find NATed nodes, but connections over TCP would still fail; it would help QUIC more.
> - **Status.** Mainnet rule since genesis (December 2020); "will be specifically re-examined soon" in the text;
>   discv5 hole punching Proposed (discv5 v5.2 branch) as of December 2026.

## 6.10 What changes in the post-quantum era

Every handshake in this chapter rests on elliptic curves. A quantum computer that runs Shor's algorithm (Chapter 25)
solves the discrete logarithm on these curves, and that breaks two different things:

- **Key agreement**, which gives confidentiality and forward secrecy: the ephemeral X25519 keys of Noise and TLS, the
  ephemeral and static secp256k1 keys of RLPx's ECIES. An attacker who *records* a handshake today can compute the
  session keys later and decrypt the whole session. This is **harvest now, decrypt later**. Forward secrecy does not
  help, because the attacker recovers the ephemeral private key from the recorded ephemeral public key.
- **Authentication**: the secp256k1 identity signatures in Noise and in the libp2p certificate, the ECDSA certificate
  keys, the signature and static key in RLPx. An attacker can compute any node's private key from its published
  node ID and impersonate it. But this works only *live*: a forged handshake is useful only while the forger talks to
  a victim, so it becomes a threat only once a quantum computer exists.

This description assumes that these curves resist classical attackers, as far as published attacks show. On
3 December 2026 Justin Drake of the Ethereum Foundation said that an improved classical attack on elliptic curves
exists, but no details are public and no attack is published. Section 25.9.3, the account of December 2026, gives the
statements and what they do not establish. None of them says that a recorded session can be read today.

So the transition starts with key exchange, and it has started unevenly, as the fixed-suite decision of Section
6.6.5 predicts:

- **TLS 1.3 on QUIC: hybrid already deployed.** TLS negotiates its key-exchange group, so libraries could add
  **X25519MLKEM768**, a hybrid group that combines X25519 with ML-KEM-768 and stays secure if either part holds
  (a property of the construction; it does not make X25519 the part to rely on, see the paragraph above).
  go-libp2p uses Go's TLS defaults, which offer it; rust-libp2p switched to a provider that supports it in July 2026.
  At All Core Devs consensus call (ACDC) #191 (2026-11-12) it was said, according to the call summary, that "~80% of
  CL network already uses hybrid key exchange via go-libp2p". That was an oral estimate. In December one mainnet node
  measured it for a day: 96 % of its inbound and 76 % of its outbound QUIC connections were hybrid (Chapter 38,
  Section 38.6.1). The group is negotiated only when both sides support it. The key shares grow from 32 to 1,216
  bytes from the client and from 32 to 1,120 bytes from the server: 1,216 + 1,120 − 64 = 2,272 bytes more (if the
  client sends only the hybrid share), so the `ClientHello` no longer fits in one 1,200-byte Initial datagram. No
  round trip is added. Status: Mainnet through library defaults, with no change to any Ethereum specification.
- **Noise on TCP: classical.** A hybrid suite needs a new protocol ID. The proposal adds an ML-KEM-768 encapsulation
  to XX; with empty payloads the three messages become 1,216, 1,200 and 64 bytes. It keeps the secp256k1 identity
  signatures, and it suffers from the clear-text downgrade of Section 6.8.3. Status: Proposed (open libp2p pull
  requests, November 2026).
- **RLPx: classical.** Its cryptography has not changed since Frontier in 2015 (EIP-8 changed only the encoding).
  The only concrete post-quantum design is the signature-free, KEM-based "Tectonic" proposal (2026), at about
  7,100-7,550 bytes in four messages against 701 to 899 bytes in two today (Chapter 9). The other road is to
  leave RLPx. A draft of 15 December 2026 (`transport/quic.md`, pull request #340 of `ethereum/network-specs`)
  describes QUIC between Ethereum nodes: TLS 1.3 must support X25519MLKEM768, and both nodes sign the handshake with
  ML-DSA-44, a lattice signature. The node key itself would then be post-quantum. Status: Proposed (Chapter 38).
- **Bitcoin's BIP324** is ECDH-based too, and it reserved an upgrade path for a "PQC handshake upgrade".

Identity is the harder half. Post-quantum signatures and keys are large, and no post-quantum signature fits the
300-byte limit of the Ethereum Node Record. Chapter 38 (Secure channels and node identity after elliptic curves)
derives the sizes, compares hybrid against pure post-quantum key exchange, and discusses KEM-based authentication
instead of large signatures.

## 6.11 Back to the opening question

"I know your address: what must happen before we can exchange protocol messages?" We can now answer for all seven
problems of Section 6.1:

- **Delivery and boundaries**: TCP or QUIC; on TCP the application adds length prefixes or frames.
- **Who is on the other end**: a handshake that binds fresh session keys to the node key from discovery, by ECIES,
  by a signed Noise static key, or by a signed TLS certificate.
- **Secrecy and integrity**: AEAD records under keys from an ephemeral key agreement, with forward secrecy.
- **Several conversations**: message tags (RLPx), a multiplexer above TCP (mplex, yamux) or QUIC streams; only QUIC
  removes head-of-line blocking both in the application and in the transport.
- **A common language**: lists and tags, per-stream names, ALPN, or records announced in advance; safe only when the
  transcript protects it.
- **Reachability**: mostly the operator's job in Ethereum; relays and hole punching exist but are not used.

The costs are round trips: three to the first answer on RLPx and on QUIC, up to six on libp2p over TCP.

A new problem has appeared. Two nodes can now talk securely, but the messages they exchange only matter because of
what the protocol does with them and *when*. A vote that arrives after its deadline is worth nothing, however secure
its channel. Chapter 7 (Consensus basics for network engineers) explains why network delay is a consensus parameter,
and why a slot is a promise about how fast these connections deliver.

## Summary

- TCP gives a reliable, ordered, congestion-controlled byte stream after one round trip, but no message boundaries,
  no encryption, no authentication and only one stream, so one lost packet delays every byte behind it.
- UDP gives single datagrams with no state, no ordering and no retransmission; discovery uses it for its low cost
  per peer and its easier NAT traversal, and must rebuild everything else, including defences against amplification.
- QUIC rebuilds reliability over UDP and adds independent streams, a combined transport and TLS 1.3 handshake of one
  round trip, connection IDs that survive address changes, optional 0-RTT data and unreliable datagrams.
- A secure channel provides confidentiality, integrity, peer authentication and forward secrecy; it does not provide
  non-repudiation, because both sides hold the same session keys.
- Ethereum encrypts public data for three reasons: to bind connections to node identities, to detect tampering with
  unsigned messages, and to hide who sent what first from observers on the path; it does not hide data from peers,
  hide the protocol, or hide metadata.
- The three handshake families differ in what they need in advance and how they prove identity: ECIES needs the
  recipient's key and costs 1 RTT and 701-899 bytes; Noise XX costs 1.5 RTT and 422 bytes; TLS 1.3 in QUIC shares one
  RTT with the transport and sends about 3-3.6 KB, nearly half of it padding.
- Round trips, not bytes, decide connection cost: the first answer arrives after 3 RTT on RLPx and QUIC and after 6 RTT
  on libp2p over TCP, because of negotiation steps above the handshake.
- Multiplexing above TCP removes head-of-line blocking in the application but not in the transport; only streams in
  the transport remove both.
- Negotiation in clear text can be downgraded and fingerprinted; negotiation covered by the handshake transcript
  cannot be changed without detection.
- Ethereum requires publicly dialable endpoints and does not use relays, hole punching or AutoNAT, so about half of
  the nodes are unreachable and reachable nodes carry the inbound load.

## Check yourself

1. A node sends an attestation on the same TCP connection as a large block response, and one packet of the block is
   lost. Why does the attestation wait, and for how long at least, between Lisbon and a node with RTT 350 ms?
2. Would running yamux over TCP solve the problem of question 1? Would QUIC with one stream for all gossip solve it?
3. Mallory records a Noise XX session today and steals the listener's secp256k1 identity key next year. Can she
   decrypt the recording with a classical computer? With a quantum computer?
4. A colleague says: "Our transport logs prove which peer sent an invalid message, so we can publish them as
   evidence." What is wrong?
5. Why can an Ethereum dialer not use Noise IK, although it knows the listener's node record? Why can the Aptos
   validator network use it?
6. Compute the time to the first `Status` answer from Lisbon to a peer with RTT 300 ms on RLPx, on libp2p TCP without
   optimisations, and on QUIC.
7. Why did hybrid post-quantum key exchange reach QUIC connections without a specification change, while Noise
   needs a new protocol ID? What attack does the new protocol ID invite?
8. In the simulation of Table 6.1, which change helps more under 1% loss: CUBIC to BBRv1 on streams, or streams to
   datagrams under CUBIC? Give both numbers.
9. In a network where 60% of nodes accept no inbound connections, each wanting 100 peers, how many inbound
   connections from unreachable nodes must each reachable node accept on average?

### Answers

1. TCP delivers bytes strictly in order, so the attestation's bytes wait in the receive buffer until the lost packet
   is retransmitted. The sender learns of the loss from acknowledgements at the earliest one RTT after sending, so
   the delay is at least about one RTT: 350 ms, more if a timeout is needed.
2. No: yamux streams share the one TCP byte stream, so a lost TCP packet blocks all of them. QUIC with one gossip
   stream separates gossip from the block response, but a lost packet still blocks later gossip on that same stream;
   only separate streams or datagrams remove that.
3. Classically no, as far as published attacks show (Section 6.10): the session keys come from the ephemeral `ee` DH,
   and the identity key only signs. With a quantum computer yes: she computes the ephemeral private keys from the
   recorded public keys. Stealing the identity key is not even needed.
4. Transport records are protected with symmetric keys that both sides hold, so the logging node could have made
   them up. Only signatures on the messages themselves (blocks, attestations) prove authorship to a third party.
5. IK needs the responder's Noise static key (X25519) in advance; the record carries only the secp256k1 identity key.
   Aptos validators' network keys are in the on-chain validator set, so the responder's static key is known.
6. RLPx 3 RTT = 900 ms; libp2p TCP 6 RTT = 1.8 s; QUIC 3 RTT = 900 ms (600 ms with optimistic stream negotiation).
7. TLS 1.3 negotiates its key-exchange group inside a transcript-protected handshake, so a library update could add
   X25519MLKEM768. Noise fixes its suite, so a hybrid suite needs a new name chosen by multistream-select in clear
   text; an on-path attacker can refuse the new name and force classical `/noise`.
8. CUBIC to BBRv1 on streams: 2,875 to 1,987 ms, 888 ms better. Streams to datagrams under CUBIC: 2,875 to 2,784 ms,
   91 ms better. The controller matters far more.
9. 0.6 / 0.4 × 100 = 150 inbound connections each, on top of their connections to each other.

## Terms introduced

- **transport** - the protocol that moves data between two endpoints and handles delivery and packet boundaries, such
  as TCP, UDP or QUIC.
- **secure channel** - a connection on which both sides know who the other is and no third party can read or change
  the data.
- **round trip time (RTT)** - the time for a packet to reach a peer plus the time for the answer to come back.
- **TCP (Transmission Control Protocol)** - the reliable, ordered, congestion-controlled byte-stream transport of the
  Internet.
- **byte stream** - a transport service that delivers bytes in order without message boundaries.
- **congestion controller** - the rule by which a sender decides how much data to keep in flight, reducing it when the
  path seems full.
- **head-of-line blocking** - the delay of later data behind an earlier lost or large item that must be delivered
  first.
- **UDP (User Datagram Protocol)** - a transport that sends single datagrams with no handshake, ordering or
  retransmission.
- **datagram** - a single self-contained packet of data sent without a connection.
- **amplification attack** - an attack in which a small request with a forged source address makes a server send a
  large reply to a victim.
- **QUIC** - a transport over UDP (RFC 9000) with independent streams, built-in TLS 1.3 and connection IDs.
- **stream (QUIC)** - an ordered, reliable byte sequence inside a QUIC connection, independent of other streams.
- **NAT rebinding** - a change of the external address or port that a NAT router uses for an existing flow.
- **connection ID** - an identifier in QUIC packets that lets a connection survive changes of IP address or port.
- **connection migration** - continuing a QUIC connection on a new network path.
- **0-RTT data** - application data sent in the first packet of a resumed TLS 1.3 session, without forward secrecy
  or replay protection.
- **QUIC datagram** - an unreliable, unordered message inside an encrypted QUIC connection (RFC 9221).
- **CUBIC** - a loss-based congestion controller that cuts its sending rate when it detects packet loss.
- **BBR** - a model-based congestion controller that estimates bottleneck bandwidth and round-trip time and sends at
  that rate.
- **confidentiality** - the property that no observer can read the content of messages.
- **integrity** - the property that any change to the data in transit is detected.
- **peer authentication** - the proof that the other end holds the private key of the expected identity.
- **forward secrecy** - the property that a later compromise of long-term keys does not reveal past sessions.
- **identity hiding** - the property that observers, or attackers who are not the intended peer, do not learn the
  identities in a handshake.
- **key confirmation** - the assurance that the other side derived the same session keys.
- **AEAD (authenticated encryption with associated data)** - encryption that also authenticates each record with a
  tag, such as ChaCha20-Poly1305 or AES-GCM.
- **man-in-the-middle attack** - an attack in which a party on the path runs separate key exchanges with both sides
  and relays between them.
- **transcript** - the sequence of all handshake messages, hashed into the keys or a final check so that changes are
  detected.
- **self-certifying identity** - an identity that is a public key or its hash, so that no authority is needed to bind
  name and key.
- **session ID** - a value derived from a handshake that names the channel, used by BIP324 for later channel binding.
- **channel binding** - authenticating a session ID after an encrypted channel exists, to detect a man in the middle.
- **authenticated key exchange** - the handshake that derives session keys and proves identities.
- **ECIES** - public-key encryption built from one ephemeral Diffie-Hellman with the recipient's static key; the basis
  of the RLPx handshake.
- **Noise** - a framework for building handshakes from Diffie-Hellman operations described by handshake patterns.
- **handshake pattern** - a Noise script of tokens (`e`, `s`, `ee`, `es`, `se`, `ss`) that defines a handshake.
- **TLS 1.3** - the IETF secure channel protocol (RFC 8446) with negotiated algorithms and certificate-based
  authentication.
- **ALPN** - the TLS extension that names the application protocol; sent in clear.
- **self-signed certificate** - a certificate signed by its own key, used by libp2p to carry the node identity
  without a certificate authority.
- **multiplexing** - carrying several independent conversations over one connection.
- **flow control** - a limit on how much unread data a sender may push to a receiver, per stream or per connection.
- **protocol negotiation** - the agreement between peers on which protocol and version the following data belongs to.
- **optimistic negotiation** - sending data right behind a protocol proposal, before it is accepted, to save a round
  trip.
- **port mapping** - opening a port on a NAT router by hand or with UPnP or NAT-PMP so that inbound connections pass.
- **AutoNAT** - a libp2p protocol in which peers dial a node back to test whether its addresses are reachable.
- **hole punching** - two nodes behind NAT sending packets to each other at the same moment so that both routers
  create mappings.
- **relay** - a public node that forwards traffic between two nodes that cannot reach each other.
- **DCUtR (Direct Connection Upgrade through Relay)** - libp2p's protocol that uses a relayed connection to
  synchronise hole punching and then moves to a direct connection.
- **harvest now, decrypt later** - recording encrypted traffic today in order to decrypt it with a future quantum
  computer.
- **X25519MLKEM768** - a hybrid TLS key-exchange group combining X25519 and ML-KEM-768, secure if either part holds.

## Sources and further reading

Primary sources:

- Ethereum consensus specifications, phase0 networking, sections "Transport" and "Design decision rationale" (clone
  `2ea9d96`, 2026-11-17): https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md -
  the transport rules, "Why are we using encryption at all?", the advantages of TCP and QUIC, why QUIC is primary,
  and the reachability requirement.
- RFC 9000, QUIC: https://www.rfc-editor.org/rfc/rfc9000 - streams, connection IDs (Section 5.1), migration, address
  validation and the anti-amplification limit (Section 8).
- RFC 9221, unreliable datagrams in QUIC: https://www.rfc-editor.org/rfc/rfc9221 - the datagram extension.
- RFC 8446, TLS 1.3: https://www.rfc-editor.org/rfc/rfc8446.html - the handshake, `Finished`, and the 0-RTT warnings
  (Sections 2.3 and 8).
- devp2p RLPx specification: https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md - the ECIES handshake and frames.
- discv5 rationale: https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-rationale.md - why discovery uses UDP,
  and NAT traversal.
- libp2p TLS specification: https://github.com/libp2p/specs/blob/master/tls/tls.md - the self-signed certificate and
  the identity extension.
- libp2p specifications at commit `c750236` (2026-10-09): `noise/README.md` (XX, identity binding, early data),
  `relay/DCUtR.md` (hole punching through a relay), `relay/circuit-v2.md` (limited relays), `autonat/autonat-v2.md`
  (dial-back tests), in https://github.com/libp2p/specs.
- The Noise Protocol Framework: http://www.noiseprotocol.org - handshake patterns and tokens.
- BIP324, Version 2 P2P Encrypted Transport Protocol: https://github.com/bitcoin/bips/blob/master/bip-0324.mediawiki -
  the best written argument for unauthenticated encryption, and why TLS and Noise were rejected.
- ethp2p transport specification, "QUIC and TLS" (copy in `sources/raw/ethp2p/site-branch-specs/`) - a QUIC-only
  profile that enables datagrams and forbids 0-RTT.

Pull requests, posts and talks:

- consensus-specs PR #5330 "Mandate QUIC as primary transport": https://github.com/ethereum/consensus-specs/pull/5330 -
  the 2026 decision and the arguments for keeping TCP.
- `ethereum/network-specs` pull request #340, draft of a QUIC transport between nodes:
  https://github.com/ethereum/network-specs/pull/340 - a possible successor to RLPx. The related pull request #276,
  merged on 8 December 2026, specifies WebTransport over QUIC for connections from browsers.
- libp2p specs PR #727: https://github.com/libp2p/specs/pull/727 - hybrid ML-KEM Noise and the downgrade discussion.
- PSE, "Towards a quantum-safe P2P for Ethereum" (2025): https://pse.dev/blog/towards_a_quantum-safe_p2p_for_ethereum -
  sizes of post-quantum handshakes and the case for QUIC.
- Tectonic Labs, "Exploring Signature-Free Post-Quantum RLPx Handshake" (2026): https://ethresear.ch/t/24413 - the only
  concrete post-quantum RLPx design.
- Kamil Salakhiev, "PQ Networking", slides for the Cambridge workshop, October 2026 (copy in
  `sources/raw/consensus-evolution/hackmd_kamil_pq_networking_cambridge.md`) - QUIC streams against datagrams and CUBIC
  against BBR under loss.
- Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer, "Deanonymizing Ethereum Validators: The P2P Network Has a
  Privacy Issue" (arXiv 2409.04366) - reachability numbers and what peers can learn despite encryption.
