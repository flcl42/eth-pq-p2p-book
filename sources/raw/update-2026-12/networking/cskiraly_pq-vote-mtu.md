# The MTU budget for post-quantum votes

*Code, measurements and the list of pinned sources: [`vote-mtu/` in cskiraly/eth-networking-studies, tag `vote-mtu`](https://github.com/cskiraly/eth-networking-studies/tree/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu), commit 1949be1982. Paths in this note are relative to that folder.*

The note treats the signature size σ as the free variable. For each vote type, transport and path it gives the largest σ that lets one vote travel in one packet and in two. The two sizes in play are reference points only: 2,404 B (`XMSS_SIGNATURE_SIZE` on consensus-specs `pq`) and 1,556 B (leanVM 0.21's single-tree leanXMSS, and [consensus-specs PR #5936](https://github.com/ethereum/consensus-specs/pull/5936), open as of 2026-12-07, whose head f1065e6fb0 sets `XMSS_SIGNATURE_SIZE` to 1,556: `cs-pr5936-pq-beacon-chain-f1065e6fb0.md` line 431).

[budget.py](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/budget.py) computes every budget below from the per-layer counts of sections 3 to 7; section 10 gives the commands. The specifications are pinned in [refs/](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/refs/README.md). The measurements are in [measure/](https://github.com/cskiraly/eth-networking-studies/tree/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure), with their outputs in [measure/out/](https://github.com/cskiraly/eth-networking-studies/tree/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/out).

## 1. What a packet is: MTUs, the margin, Tor

### 1.1 MTU, path MTU and how a sender finds them

This subsection explains the terms the rest of the note uses. Each claim cites an RFC pinned in [refs/](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/refs/README.md).

**The MTU and the path MTU.** A link's MTU (maximum transmission unit) is the largest IP packet, headers included, that the link carries in one piece (RFC 8201 lines 267-269). A packet between two nodes crosses many links, and the path MTU is the smallest of their MTUs (RFC 1191 lines 93-94, RFC 8201 lines 274-275). So one narrower link anywhere on the way, a tunnel say, sets the limit for the whole path, and a node knows its own link's MTU but not the path's.

**What is left for the transport.** The IP and transport headers come out of the MTU. RFC 9000 counts base IP headers, 20 B for IPv4 or 40 B for IPv6, plus 8 B of UDP, so a 1,280-byte packet carries 1,252 or 1,232 B of UDP payload (lines 4601-4606). TCP's counterpart is the MSS (maximum segment size), the most data one segment carries. A side should announce its receive MSS in its SYN when it differs from the default, and may always do so; without one, TCP assumes 536 = 576 − 40 B for IPv4 and 1,220 = 1,280 − 60 B for IPv6, the IP and TCP headers taken out (RFC 9293 lines 1737-1743). The MSS leaves options out, so a segment that carries options carries that much less data (lines 1775-1779). The captured Linux connections negotiated TCP timestamps (both SYNs carry the option); it then takes 12 B of every data segment, which leaves 1,448 B of data over IPv4 and 1,428 B over IPv6 on a 1,500-byte path (section 7.2, and measured in section 7.4); the model counts these 12 B as an allowance, and the table in section 1.2 calls the resulting effective send MSS the MSS.

**Fragments and floors: IPv4 (1981) and Ethernet (1984).** IPv4 (RFC 791, September 1981) lets a router cut a packet that is too large for the next network into fragments (lines 1715-1722), unless the sender set the DF ("Don't Fragment") bit (lines 1685-1686). It also sets two floors: every host must accept datagrams of 576 octets (lines 961-962), and every internet module must forward 68 octets without further fragmentation, a 60-octet header plus the smallest 8-octet fragment (lines 1669-1671). RFC 894 (April 1984) then fixed "the maximum length of an IP datagram sent over an Ethernet" at 1,500 octets (lines 36-38; the same sentence calls 1,500 the "minimum" length of the data field, where the maximum is meant), and 1,500 is still the common MTU. Every encapsulation takes its headers out of it: PPPoE (RFC 2516, February 1999) puts a 6-octet PPPoE header and a 2-octet PPP protocol id inside Ethernet's 1,500, so its MTU "MUST NOT be greater than 1492" (lines 373-376).

**Path MTU discovery with ICMP (1990).** RFC 1191 (November 1990) calls it "usually preferable" to send the largest datagrams that need no fragmentation anywhere on the path (lines 89-92), and gives IPv4 a way to find that size. The sender sets DF on every packet. A router that cannot forward one drops it and returns an ICMP "fragmentation needed and DF set" message, which RFC 1191 calls Datagram Too Big (lines 133-143). The sender then lowers its estimate to the Next-Hop MTU that the message carries (lines 190-192).

**IPv6: a 1,280-byte floor and no fragmenting routers.** IPv6 (RFC 8200, July 2017, which obsoletes RFC 2460 of December 1998, line 20) lets only the source fragment, never a router (lines 817-819). It also requires every link to have an MTU of 1,280 octets or more, "the IPv6 minimum link MTU"; a link that cannot carry 1,280 B in one piece must fragment and reassemble below IPv6 (lines 1378-1382), and recommends that links with a configurable MTU be set to 1,500 or more so that tunnels fit (lines 1384-1388). Nodes should run path MTU discovery to use more than 1,280, and a minimal node may simply never send more (lines 1393-1398). IPv6's discovery (RFC 8201, July 2017, which obsoletes RFC 1981 of August 1996) works as IPv4's does, with ICMPv6 "Packet Too Big" messages (RFC 8201 lines 308-315).

**Black holes.** Both schemes depend on the ICMP message coming back. Routers rate-limit ICMP, and a firewall can block it (RFC 8899 lines 172-179). The sender then never learns of the smaller link, and its large packets vanish: an ICMP black hole (RFC 8899 lines 371-383). RFC 8201 points to probing, below, as the robust alternative (lines 795-800).

**Discovery by probing (2007, 2020).** Packetization Layer PMTUD (PLPMTUD, RFC 4821, March 2007) moves the search into the transport, which probes the path "with progressively larger packets" (lines 29-31) and works without ICMP (lines 123-131). Datagram PLPMTUD (DPLPMTUD, RFC 8899, September 2020) brings the same to datagram transports such as UDP (lines 19-30).

**QUIC's 1,200-byte floor (2021).** QUIC (RFC 9000, May 2021) never lets IP fragment its datagrams, and sets DF over IPv4 where possible (lines 4628-4630). It "MUST NOT be used if the network path cannot support a maximum datagram size of at least 1200 bytes" (lines 4598-4599), and a client pads every datagram that carries an Initial packet to at least 1,200 B of UDP payload (lines 2231-2233), so a path that cannot carry 1,200 B fails at the handshake. Larger sizes come from PMTUD or DPLPMTUD (lines 4615-4618). quic-go and quinn run probing searches of their own: on a 1,500-byte path quic-go settles at 1,441 B and quinn at 1,452 B (section 7.1).

**What this means for a vote.** IP does not cut a vote into packets; its transport does. TCP cuts its byte stream into segments of at most the MSS, and QUIC fills each packet up to the size its search found, so every packet stays within the path MTU and no router has to fragment it. A "packet" in this note is one such TCP segment or QUIC packet. The rest of section 1 lists the paths, Tor, and what each leaves for the vote.

### 1.2 Which path MTUs to design for

| path | MTU | QUIC packet (UDP payload) | TCP MSS (v4 / v6) | why it is on the list |
|---|---|---|---|---|
| Ethernet, most of the Internet | 1,500 | 1,441 (quic-go), 1,452 (quinn) | 1,448 / 1,428 | the common case; QUIC's implementations cap at 1,452 |
| PPPoE (many DSL and fibre homes) | 1,492 | 1,441 over IPv4 and IPv6 (path limit 1,464 / 1,444) | 1,440 / 1,420 | home stakers |
| WireGuard tunnel | 1,420 | about 1,371 to 1,392 over IPv4 | 1,368 / 1,348 | VPNs; 1,392 is the path limit, and quic-go's search may stop up to 21 B short |
| IPv6's minimum | 1,280 | 1,230 (quinn's search settles there; the path limit is 1,232); quic-go cannot start | 1,228 / 1,208 | the floor IPv6 guarantees; Tailscale uses it |
| QUIC's minimum datagram | (1,228 / 1,248) | 1,200 | n/a | every QUIC path must carry it (RFC 9000 section 14) |
| Tor, from the node to its guard | any of the above | none: Tor carries TCP only | 2 cells of 488 B of stream data in one packet, 5 in two (MSS 1,428) | nodes that hide their address |

PPPoE's 1,492 is RFC 2516's limit (section 1.1). Over PPPoE, TCP over IPv6 (MSS 1,420) leaves PQ-Gasper's attestation 1,063 / 2,483 B, 8 B and 16 B under the 1,500-byte figures of section 2 (1,420 − 64 − 293 = 1,063; each segment carries 1,428 − 1,420 = 8 B less). The MTU values for WireGuard and Tailscale are the tools' defaults as commonly configured, not read from a source here; no data was found on how many beacon nodes sit behind each.

### 1.3 Tor

Tor tunnels "TCP connections ("Streams")" across circuits (`torspec-tor-spec-relay-cells` lines 5-8), so a node behind Tor runs libp2p over TCP, with its own Noise and yamux inside the Tor stream (section 7.2), and never QUIC. On an existing channel to its guard, the node's bytes travel in fixed-size cells over TLS over TCP (`torspec-tor-spec-channels` line 10), all at torspec main 5e9c29cfc2 (2026-11-25). C tor allows TLS 1.2 and later, and caps a connection at TLS 1.2 when it detects OpenSSL bug 7712 (`tor-src-lib-tls-tortls_openssl.c` lines 457-461 and 690-694); which version a channel negotiates was not checked. The model:

- a cell is 514 B: a 4-byte circuit id, a 1-byte command and a 509-byte body (`torspec-tor-spec-preliminaries` lines 44-50, link protocol 4 and later);
- a relay cell's body starts with an 11-byte header (command 1, recognized 2, stream id 2, digest 4, length 2), so a cell carries at most 509 − 11 = 498 B of stream data, padded to the full cell (`torspec-tor-spec-relay-cells` lines 17-27);
- a TLS 1.3 record adds 22 B: a 5-byte header, a 1-byte inner content type and a 16-byte AEAD tag, with no record padding (RFC 8446 section 5.2, not pinned here; the padding is this note's assumption). A TLS 1.2 record with AES-GCM adds 29 B (an 8-byte explicit nonce in place of the content type) and gives the same cell counts below: 2 × 514 + 29 = 1,057 ≤ 1,428 and 5 × 514 + 29 = 2,599 ≤ 2,856, or 2 and 5 at one 543-byte record a cell.

**What tor's code does.** C tor's main branch at 7102877824 (2026-12-05), pinned as `refs/tor-*`, changes the count in three ways and confirms one assumption:

- **Cells carry 488 B on exit streams.** Tor also implements a newer relay cell format, v1, whose header with a stream id is 16 + 1 + 2 + 2 = 21 B (`tor-src-core-or-or.h` lines 529, 563, 569), so a data cell carries 509 − 21 = 488 B (`tor-src-core-or-relay_msg.h` lines 76-86). A client uses v1 on each hop that negotiates Counter Galois Onion encryption with congestion control (`tor-src-core-or-circuitbuild.c` lines 2825-2830), and since tor 0.4.9.15 (2026-10-28) the directory authorities list that encryption as required of relays (`tor-ReleaseNotes-lines1-120` lines 83, 89-93). A node that reaches its peers through an exit therefore gets 488 B a cell. An onion service's own hop stays at v0's 498 B (`tor-src-feature-hs-hs_circuit.c` lines 113-114).
- **A cell can be 20 B short.** Tor counts down 50 to 99 cells; when the count reaches zero and no cell since the last reset carried enough padding, it cuts that cell's data by 4 + 16 B to carry random bytes (`tor-src-core-or-relay.c` lines 2239-2244, 2260-2276, 2293-2307). A vote's partial last cell usually carries that padding, so the cut is rare; the worst framing subtracts 20 B once per vote.
- **The vote's cells can go out together.** With enough flow-control credit, one read callback packages the full cells and the partial last cell (`relay.c` lines 2280-2288, 2312-2317, 2358-2367; `tor-src-core-mainloop-connection.c` lines 4342-4355). If the cells sit in one buffer chunk and are flushed together, they go to OpenSSL in one `SSL_write` (`tor-src-lib-tls-buffers_tls.c` lines 125, 150-160; `tor-src-lib-tls-tortls_openssl.c` line 862), so one TLS record; tor's KIST scheduler flushes cells to the channel one at a time (`src/core/or/scheduler_kist.c` lines 649-668 at 7102877824, not pinned here), so the records can also be smaller. The budget takes the worse of one record for all cells and one record a cell. arti, the Rust client, may flush cells separately, depending on its tasks' timing (read from arti's code by a subagent, not checked line by line here).
- **TCP cuts the TLS stream, not the records.** Cells may go in TLS records of any size or be split across records (`torspec-tor-spec-cell-packet-format` lines 11-13). The link to the guard is ordinary TCP, so k packets carry k × MSS bytes of the TLS stream, whatever the record boundaries. Over IPv6 on a 1,500-byte path (MSS 1,428), one packet holds 2 cells (2 × 514 + 22 = 1,050 B; 3 cells are 1,564 B), and two packets hold 5 (5 × 514 + 22 = 2,592 ≤ 2,856 B; 6 cells are 3,106 B). A record for every cell (536 B) gives the same counts: 2 in 1,428 B, 5 in 2,856 B. The note's first count, two cells a packet and so four in two packets, was wrong for two packets. `budget.py` takes the worse of the two record layouts.
- **Nagle's algorithm stays on.** C tor sets no `TCP_NODELAY` (`git grep TCP_NODELAY 7102877824 -- src/` finds nothing), so the kernel may hold a vote's last, partial segment until the guard acknowledges the one before it: a vote of two packets can wait a round trip to the guard. This costs time, not bytes, and was not measured.

For PQ-Gasper's attestation, one packet leaves σ ≤ 2 × 488 − 20 short cell − 64 margin − 30 yamux and Noise − 57 gossip framing − 5 snappy − 144 fields = 656 B (its data stays under 1,000 B, so no IDONTWANT, gossipsub's "don't send me this" notice of section 6.2, goes first). Two packets leave σ ≤ 5 × 488 − 20 − 64 − 27 IDONTWANT − 30 its yamux and Noise − 30 − 57 − 5 − 144 = 2,063 B. 1,556 B then fits two packets, and 2,404 B needs three. On a 1,280-byte path (MSS 1,208), one packet still holds 2 cells and two packets hold 4 (4 × 514 + 22 = 2,078 ≤ 2,416 B), which leaves σ ≤ 1,575 for two.

This is read from the specification and from tor's code, not measured. It counts only the node's own packets: each relay repacks the cells into its own channel, and the far peer receives ordinary TCP from the exit. If the IDONTWANT reaches tor in a read of its own, it takes a cell of its own; whether it also takes a record and a packet of its own depends on when the channel flushes and how TCP cuts the stream.

### 1.4 The design point and the margin

**Design one-packet votes for 1,500-byte paths, at the tightest of quic-go, quinn and TCP.** The primary design point is a 1,500 B path. Which stacks the design covers gives three limits for PQ-Gasper's attestation (one packet / two packets, from section 2's table):

| design for | stack that binds | limit |
|---|---|---|
| QUIC only | quic-go, the same over IPv4 and IPv6 (it settles at 1,441 B on both) | 1,102 / 2,501 |
| QUIC and TCP, IPv4 only | TCP over IPv4 for one packet, quic-go for two | 1,091 / 2,501 |
| QUIC and TCP, IPv4 and IPv6 | TCP over IPv6, whose IP header is 20 B longer | 1,071 / 2,499 |

QUIC is my main target, but every client also runs TCP. I chose to design for the tightest, 1,071 / 2,499: the three differ by at most 31 B for one packet (1,102 − 1,071) and 2 B for two (2,501 − 2,499), and the 64 B margin they would trade against is itself a bet (below), so the tightest costs little and holds on every stack. A vote sized for QUIC alone would take two packets over TCP whenever its σ falls between the TCP limit (1,071 over IPv6, 1,091 over IPv4) and 1,102. Neither 1,280-byte paths nor Tor sets the limit. This too is my choice, and a bet: that beacon nodes on paths below 1,500 B (a tunnel at IPv6's 1,280-byte minimum, say) or behind Tor stay few. No count of them was found (section 11). If the bet is lost, those nodes still receive every vote, in one packet more than the design gives. A 1,280-byte design would cost PQ-Gasper's attestation another 180 B of σ (1,071 on the tightest 1,500-byte path, against 891 for QUIC at 1,280; TCP over IPv6 at 1,280 would leave 851, or 874 for a go-libp2p sender, whose IDONTWANT starts at σ = 875). Section 2 lists the 1,280-byte and Tor budgets so that the cost of the bet stays visible.

**A margin of 64 B, on top of the worst framing.** It reserves 24 B for an ACK frame that quic-go may place ahead of stream data (its fields are variable-length integers, so its size varies; 24 B holds one with ECN counts and two gaps at typical values), 32 B for a root a later fork may add to the vote, and 8 B for one more field (EIP-8453 added an 8-byte `round` to the attestation). 24 + 32 + 8 = 64. The 64 B are my choice, and also a bet: that later forks add no more to a vote than one root and one 8-byte field, and that no larger ACK frame shares the vote's packet. A vote sized to the budget that loses the bet takes one packet more; it is still delivered, at the costs section 2 lists under "Whether one packet matters". The worst-framing allowance already covers an 8-byte stream offset, a 4-byte packet number and an 8-byte connection id (section 7.1); IDONTWANT is counted as framing, not margin. `budget.py --margin` takes any other value.

With the typical framing and no margin, the one-packet budget of PQ-Gasper's attestation is 1,179 B on quic-go (1,206 without IDONTWANT) and 1,135 B on TCP over IPv6 (1,192 without IDONTWANT) (`measure/out/budget-typical-margin0*.md`).

### 1.5 The arithmetic of the headline number

PQ-Gasper's attestation, one packet, worst framing, margin 64. On quic-go: 1,441 − 29 header and tag − 13 STREAM frame − 64 margin = 1,335 B of stream data; − 27 IDONTWANT = 1,308 B of RPC; − 57 gossip framing = 1,251 B of snappy output; − 5 snappy = 1,246 B of SSZ; − 144 fields = σ ≤ 1,102 B. On TCP over IPv6, where the IDONTWANT and the vote each pay 30 B of yamux and Noise (section 7.2): 1,428 − 64 − 30 − 27 − 30 − 57 − 5 − 144 = 1,071 B. On TCP over IPv4 the MSS is 20 B larger: 1,448 − 64 − 30 − 27 − 30 − 57 − 5 − 144 = 1,091 B.

## 2. The answer

**The budgets.** These are the largest σ, in bytes, that fit in this note's model: the path limits of section 1.2, the 64-byte margin of section 1.4, the worst-framing allowances of section 7 (a model of the widest fields, not a bound on every stack) and snappy's single literal (section 5), over gossipsub as clients run it today. The first column is the tightest of the four 1,500-byte cases (QUIC with quic-go or quinn, TCP over IPv4 or IPv6): TCP over IPv6, for one packet and for two; its MSS and its 30 B per RPC were measured (section 7.4), and the rest is the model. The next two columns are section 1.4's other design points: the 1,500-byte paths without IPv6 (TCP over IPv4 binds one packet, quic-go two), and QUIC alone (quic-go, on either IP version). The 1,280-byte column is QUIC (quinn) at IPv6's minimum MTU, which a tunnel can leave; the last is TCP over Tor (an exit stream, from a node on a 1,500-byte IPv6 path to its guard). Each cell reads one packet / two packets.

| vote (container, source) | 1,500-byte paths | of them, IPv4 only | of them, QUIC (quic-go, 1,441) | 1,280-byte path | Tor |
|---|---|---|---|---|---|
| today's attestation, Electra `SingleAttestation` (BLS, σ = 96) | 1,071 / 2,499 | 1,091 / 2,501 | 1,102 / 2,501 | 891 / 2,079 | 656 / 2,063 |
| PQ-Gasper attestation, `pq` `SingleAttestation` | 1,071 / 2,499 | 1,091 / 2,501 | 1,102 / 2,501 | 891 / 2,079 | 656 / 2,063 |
| PTC (payload timeliness committee) vote, `pq` `PayloadAttestationMessage` | 1,159 / 2,587 | 1,179 / 2,589 | 1,190 / 2,589 | 979 / 2,167 | 744 / 2,151 |
| decoupled consensus's FG (finality gadget) attestation, EIP-8453 `SingleAttestation` | 1,117 / 2,545 | 1,137 / 2,547 | 1,148 / 2,547 | 937 / 2,125 | 702 / 2,109 |
| decoupled consensus's head vote, EIP-8453 `HeadVoteMessage` | 154 / 1,582 | 174 / 1,584 | 185 / 1,584 | none / 1,162 | none / 1,146 |
| the same, as the older `pq-dc` branch has it (no VRF proof) | 1,178 / 2,606 | 1,198 / 2,608 | 1,209 / 2,608 | 998 / 2,186 | 763 / 2,170 |
| the lean consensus line's `SignedAttestation` (leanSpec) | 1,077 / 2,505 | 1,097 / 2,507 | 1,108 / 2,507 | 897 / 2,085 | 662 / 2,069 |

These are packed-byte budgets: the model puts an IDONTWANT (a gossipsub control message that names a vote the sender already has) ahead of a vote whose snappy data is 1,000 B or more, a shortcut for the clients' slightly different rules (section 6.2), and counts both in the same packets. When the IDONTWANT leaves in a packet of its own, as it did 4 times of 6 in one of the QUIC runs (section 7.3) and in all 30 trials of a TCP capture on an idle connection (section 7.4), it adds a small packet and frees room in the vote's: one packet for the vote alone then holds σ ≤ 1,128 B on TCP over IPv6 and 1,129 B on quic-go, for PQ-Gasper's attestation.

Today's attestation and PQ-Gasper's share a container, so they share a budget: the BLS signature takes 96 B of it, and today's vote uses one packet with at least 975 B to spare (1,071 − 96; 1,033 B on TCP over IPv6, since today's vote sends no IDONTWANT: 1,428 − 64 − 331).

**What that means for the two sizes in play.**

- **1,556 B fits in two packets** for every vote on the 1,500-byte paths, with 943 B to spare for PQ-Gasper's attestation (2,499 − 1,556) and 26 B for EIP-8453's head vote (1,582 − 1,556). At 1,280 B and over Tor, EIP-8453's head vote takes three; the other votes still fit two. 1,556 B never fits in one packet: PQ-Gasper's attestation would need σ ≤ 1,071.
- **2,404 B fits in two packets** on the 1,500-byte paths for every vote but EIP-8453's head vote, which takes three, with 95 B to spare for PQ-Gasper's attestation (2,499 − 2,404). At 1,280 B and over Tor every vote takes three, and EIP-8453's head vote four.
- **EIP-8453's head vote fits one packet only with a signature of 154 B or less.** After its fixed fields and its 1,024-byte VRF proof, the one-packet model leaves 154 B for σ on the 1,500-byte paths, far below any hash-based signature here; the container requires its `XMSSSignature`.
- **Without the VRF proof, the head vote is the smallest vote.** The older `pq-dc` branch draws a public head vote committee and sends no proof (section 4), so its head vote is 49 + σ and leaves 1,178 B for σ in one packet on every 1,500-byte path, 1,209 B on quic-go. The proof costs the head vote 1,024 B of its budget (1,178 − 154).

**A signature of about 1,200 B.** leanVM's size formula gives 16 × (42 + 32) + 20 = 1,204 B for w = 3 with a tree of height 32 (section 9.1), a set leanVM's pin does not build. For PQ-Gasper's attestation over quic-go, the model fits 1,204 B in one packet only with the typical framing (not the worst), without gossipsub's IDONTWANT, and with at most 2 B of margin: that budget is 1,206 B. As clients run gossipsub, the synthetic 1,353 B payload (σ = 1,204 in the model) took two packets in 5 trials of 5 with IDONTWANT, and six slightly larger payloads split too; with the IDONTWANT threshold raised it took one packet in 2 trials of 2 (section 7.3): it sits just at the one-packet edge. Without the VRF proof, `pq-dc`'s head vote carries 1,204 B in one packet on QUIC (quic-go's 1,209 leaves 5 B), but not on TCP (1,198 over IPv4, 1,178 over IPv6).

**What fits one packet with the margin.** For PQ-Gasper's attestation, σ ≤ 1,071 B on every 1,500-byte path, and σ ≤ 1,102 B on QUIC alone. Of leanXMSS's parameter sets (section 9), w = 4 with a tree of height 32 gives 1,044 B, which fits both. w = 3 with height 24 gives 1,075 B (a 3-byte leaf index), which fits QUIC but misses TCP over IPv6 by 4 B (1,075 − 1,071). leanVM's code builds neither: its pin builds only w = 2, h = 32 (section 9.1). Both cost verification and aggregation work, and height 24 also limits a key to 2^24 slots, 6.4 years at 12 s slots and 2.1 years at 4 s. Section 9 gives what is known of the cost.

**Whether one packet matters.** It matters for a vote that travels alone: under the typical framing, a lone vote in two packets pays a second packet's 52 to 77 B of headers (quic-go 29 + UDP and IP 28 or 48; TCP and IP 52 or 72; quinn's 34 would make it up to 82), waits for both, and is exposed to the loss of either. On a busy stream votes do not start at packet boundaries: quic-go and the TCP stack pack the stream's bytes back to back, so a vote costs its bytes divided by about 1,412 B a packet (1,414 on a fresh stream), with no step at the MTU (section 8). A hard one-packet limit comes only with a transport that does not split messages, such as QUIC datagrams, which no client uses today (rust-libp2p switches them off, section 7.1).

## 3. Every layer's bytes

The first table counts PQ-Gasper's attestation at the two reference sizes and today's attestation, from the signature out to the wire. The rows follow the formats named; the measured rows say so, and the rows that rest on a model say which.

| layer | today (σ = 96) | PQ-Gasper, σ = 1,556 | PQ-Gasper, σ = 2,404 | rule, and source |
|---|---|---|---|---|
| SSZ `SingleAttestation` | 240 | 1,700 | 2,548 | 8 committee index + 8 attester index + 128 `AttestationData` + σ (section 4) |
| snappy, single literal | 244 | 1,705 | 2,553 | + varint length (2 B) + one literal tag (2 B up to 256 B, 3 B above); measured 5 to 44 B smaller than the SSZ for attestations; the encoder can exceed it (section 5) |
| gossipsub RPC with its length prefix | 301 | 1,762 | 2,610 | + 57 B: topic 47 B + protobuf tags and lengths 10 B (section 6) |
| IDONTWANT ahead of it | none | + 27 | + 27 | its own RPC, sent by a node to its mesh before its own copy of a large vote; the model counts it from 1,000 B of snappy data (section 6.2 has each client's rule) |
| bytes on the stream | 301 | 1,789 | 2,637 | |
| **QUIC (quic-go), per packet** | 7 + 16 + 6 | same | same | short header 1 + connection id 4 + packet number 2 (quic-go sends 2 to 4); AEAD tag 16; STREAM frame 1 + stream id 1 + offset 4 (section 7.1) |
| QUIC packets for one lone vote | 1 | 2, or 3 if the IDONTWANT goes alone | 2, or 3 | 1,441 − 29 = 1,412 stream bytes a packet with the typical framing (4-byte stream offset); 1,414 measured on a fresh stream (2-byte offset, section 7.3); 1,399 with the worst framing (1,441 − 29 − 13) |
| QUIC bytes inside the UDP payloads | 330 | 1,847, or 1,876 | 2,695, or 2,724 | stream bytes + 29 per packet |
| UDP + IPv4 / IPv6 per packet | 28 / 48 | 28 / 48 | 28 / 48 | UDP 8, IPv4 20, IPv6 40 |
| **TCP, per RPC** | 30 | 30 + 30 | 30 + 30 | yamux header 12 + Noise length 2 + Noise tag 16, for the vote's RPC and again for the IDONTWANT's (section 7.2) |
| TCP segments for one lone vote (MSS 1,448 / 1,428) | 1 | 2 | 2 | 1,500 − IP 20 or 40 − TCP 20 − timestamps 12; with the two RPCs' bytes packed, and one segment more if the IDONTWANT leaves alone |
| TCP + IP per segment | 52 / 72 | 52 / 72 | 52 / 72 | |
| **Tor packets for one lone vote** | 1 (1 cell) | 2 (4 cells) | 3 (6 cells) | the TCP stream bytes (+ 30 per RPC) in cells of 488 B; one packet holds 2 cells and two hold 5 at MSS 1,428 (section 1.3) |

The message id (20 B, consensus-specs phase0 p2p-interface line 571) is not on the wire with the message: a node computes it. It travels only in control messages (IHAVE, IWANT, IDONTWANT).

## 4. The votes

All consensus-specs containers are read at `pq` 3105519e7b (2026-12-06 02:12 UTC), the branch's head on 2026-12-07. EIP-8453 lives on that branch in `specs/_features/eip8453/`, with `pq` as its previous fork; the older `pq-dc` branch (bde2349e1e, 2026-11-17, still its head on 2026-12-07) gets its own row where its vote differs. Every container below encodes as its fields in order, with no offsets; leanSpec's signature keeps three offsets inside its own 2,536 B.

| vote | gossip topic | fields | bytes | source |
|---|---|---|---|---|
| today's attestation | `beacon_attestation_{0..63}` | committee_index 8, attester_index 8, `AttestationData` 128, BLS signature 96 | 240 | `cs-electra-beacon-chain` line 449; `AttestationData` `cs-phase0-beacon-chain` line 758 (slot 8, index 8, root 32, source and target `Checkpoint` of 40, line 736) |
| PQ-Gasper attestation | `beacon_attestation_{0..15}` | the same with `XMSSSignature` σ | 144 + σ | `cs-pq-beacon-chain` line 963; 16 subnets, `cs-pq-p2p-interface` line 59 and 869 |
| PTC vote | `payload_attestation_message` | validator_index 8, `PayloadAttestationData` 42 (root 32, slot 8, two booleans), σ | 50 + σ | `cs-pq-beacon-chain` line 892; `cs-gloas-beacon-chain` line 708 |
| FG attestation (EIP-8453) | `attestation_{0..15}` | committee_index 8, attester_index 8, `AttestationData` 81 (target `HeightCheckpoint` 40, timeout 1, finality `HeightCheckpoint` 40), σ, round 8 | 105 + σ | `cs-eip8453-beacon-chain` lines 746, 591, 763; topics `cs-eip8453-p2p-interface` lines 315-320 |
| head vote (EIP-8453) | `head_vote` | validator_index 8, `HeadVoteData` 41 (slot 8, root 32, `PayloadStatus` 1), σ, `VRFProof` 1,024 | 1,073 + σ | `cs-eip8453-beacon-chain` lines 809, 831; `VRFProof` is `VRF_TREE_DEPTH + 1` = 32 roots of 32 B, `cs-pq-beacon-chain` lines 274, 438; `PayloadStatus` is a `Uint8`, `cs-gloas-fork-choice` line 79 |
| head vote (`pq-dc`) | `head_vote` | validator_index 8, `HeadVoteData` 41, σ | 49 + σ | `cs-pqdc-pq-beacon-chain` lines 1170, 1148; topic `cs-pqdc-pq-p2p-interface` line 514 |
| lean attestation | `attestation_{n}` under `/leanconsensus/` | validator_index 8, `AttestationData` 128 (slot 8, head, target and source checkpoints of 40), `Signature` σ inline | 136 + σ | leanSpec 657c740fab, `leanspec-containers-attestation` lines 12-25, `leanspec-containers-checkpoint` lines 16-51; no offset for the signature, see below |

**The two head votes.** EIP-8453 at 3105519e7b picks its head voters by a secret lottery with a target committee size of 512 (`HEAD_VOTE_COMMITTEE_SIZE`, line 480, which scales each validator's ticket draw, lines 983-1019). The lottery's input is each voter's secret RANDAO value for the slot: "an AC [available chain] vote reveals the voter's RANDAO secret for that slot", and its `VRFProof` authenticates it (lines 1628-1632). `pq-dc` samples a public head vote committee of 1,024 by effective balance (`cs-pqdc-pq-beacon-chain` line 239; `HEAD_VOTE_COMMITTEE_SIZE`, `cs-pqdc-mainnet-pq` line 20), and its vote carries no proof. Its other votes are the same bytes as at 3105519e7b: the FG attestation is 105 + σ (lines 1086 and 782), and the PTC vote 50 + σ (line 1027). The `decoupled-consensus` branch (d36376e1dc, 2026-11-30), EIP-8453 on today's BLS chain, has `pq-dc`'s shapes with σ = 96: a head vote of 49 + σ with no VRF proof, and an FG attestation of 105 + σ with an `epoch` where the PQ branches have `round` (`cs-dc-eip8453-beacon-chain` lines 479, 491, 511). Sync committee messages, a vote of today's chain, are gone from both PQ branches: "Sync committees are removed in PQ" (`cs-pq-p2p-interface` lines 50, 580, 983; `pq-dc`'s `cs-pqdc-pq-p2p-interface` lines 58, 670, 1052).

**The lean signature has no offset.** The lean line signs with its own XMSS instance (Poseidon2 over KoalaBear), whose `Signature` holds two lists and so three offsets inside it, 2,536 B in all (section 9.2). leanSpec declares that size fixed: "Fixed size on the wire", `fixed_size()` returning `SIGNATURE_LENGTH_BYTES` (`leanspec-xmss-containers` lines 40-64, 95-99). Its SSZ library, ssz-specs (`eth-ssz-specs>=0.1.0,<0.2`, `leanspec-pyproject.toml` line 32), counts a type as fixed-size when `fixed_size()` is not None (`ssz-specs-src-ssz-ssz_base.py` lines 168-175, v0.1.0), and a container writes a fixed-size field inline, with no offset (`ssz-specs-src-ssz-container.py` lines 146-148 set the slot's width, lines 175-176 write the field inline). So `SignedAttestation` is 8 + 128 + 2,536 = 2,672 B.

Aggregates are outside this note's scope. Electra's aggregate carries one BLS signature (`cs-electra-beacon-chain` lines 493-499). `pq`'s carries an `AttestationProof`, a STARK proof whose limit, `MAX_STARK_PROOF_SIZE`, is a 1 MiB placeholder (`cs-pq-beacon-chain` lines 288-293 and 498-502), and leanSpec's proof field is a `ByteList512KiB` (`leanspec-containers-aggregation` line 49). leanVM's own benchmark at the pinned commit aggregates 1,300 leanXMSS signatures into a proof of 204.4 KiB with its experimental prover (`leanvm-README.md` lines 87-94): about 148 packets at quic-go's 1,412 B of stream data a packet (204.4 × 1,024 / 1,412 = 148.2).

**Measured.** [measure/encode](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/encode/main.go) builds 200 samples of each vote with these layouts and checks each length against the table (`ssz` column of [measure/out/encode.tsv](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/out/encode.tsv)).

## 5. Compression

Gossip payloads are SSZ compressed with snappy's block format (`cs-phase0-p2p-interface` lines 1129-1138). A signature, a hash or a VRF branch is close to random, so snappy cannot shorten it. Encoded as one literal, the block format adds its length varint and the literal's tag: 4 B for 128 to 256 B, 5 B for 257 to 16,383 B, 6 B for 16,384 to 65,536 B (the Go encoder's largest block; it splits longer input). The budget counts this single-literal size and no gain.

Snappy is not optional. Every gossip topic ends in an encoding, `ssz_snappy` is the only one the consensus specs define, and "Implementations MUST use a single encoding for gossip" (`cs-phase0-p2p-interface` lines 1123-1142); the message-id of a valid snappy payload also hashes the decompressed data (lines 574-580). The pq and EIP-8453 forks keep it: "Topics follow the same specification as in prior upgrades" (`cs-pq-p2p-interface` line 272, `cs-eip8453-p2p-interface` line 304). leanSpec rejects a topic with any other encoding (`leanspec-gossipsub-topic` lines 86, 214-215). Dropping snappy for vote topics would take a new encoding that the participating clients coordinate on, and would move the budget little: with the topic and the framing unchanged, the worst case would gain the literal's 5 B (PQ-Gasper's one-packet σ on TCP over IPv6 would go from 1,071 to 1,076), and a typical PQ-Gasper attestation would grow by the 14 B median that snappy now saves (the table below).

It is not a strict bound. The encoder documents an upper bound of 32 + n + n/6 (`MaxEncodedLen`, golang/snappy `encode.go` lines 74-103), and a chance 4-byte match inside random bytes splits the literal into two plus a copy. [measure/snappyrepeat](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/snappyrepeat/main.go) planted one repeated 4-byte run in each of 2,000 random 2,548-byte inputs: 6 of them encoded 6 B longer, the rest at most 5 B. 20,000 inputs of plain random bytes never went past 5 B ([measure/out/snappyrepeat/run.txt](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/out/snappyrepeat/run.txt), a rerun of 2026-12-07 that gave the same counts as the first, unsaved run). A match more than 2,047 B back makes it +7 B: the 2-byte copy tag holds an 11-bit offset, so such a copy takes 3 B, and with both literals over 256 B (a 3-byte tag each) the split costs 2 + 3 + 3 + 3 − 4 = 7 B over the input (golang/snappy `encode_other.go` lines 25-42 and 77-87). No vote sample here came out more than 4 B longer. The margin (section 1.4) sets no bytes aside for this: one or two extra bytes would come out of its parts.

**Measured** with the encoder Prysm pins, golang/snappy at `v1.0.1-0.20260716114414-9ae09f520e93` (upstream Prysm's `develop` at e8a4d5eb82, `prysm-go.mod-e8a4d5eb82` line 29; a research build of Prysm pins the same), on 200 samples of each vote and size (`measure/out/encode.tsv`). Every row but today's attestation (σ = 96) and the lean attestation (σ = 2,536) pools σ = 1,556 and 2,404, 400 samples:

| vote | snappy − SSZ: min / median / max (B) | why |
|---|---|---|
| today's attestation | −44 / −15 / −9 | zero high bytes of the uint64 fields; the largest savings in samples whose head and target roots are equal (the harness makes them equal in every 32nd) |
| PQ-Gasper attestation | −44 / −14 / −5 | the same 144 B of fields (−44 at σ = 2,404, −43 at σ = 1,556) |
| FG attestation | −7 / −5 / −3 | fewer integer fields |
| PTC vote | +1 / +3 / +4 | 18 B of compressible fields cannot pay for the 5 B |
| head vote (EIP-8453) | +1 / +3 / +3 | the VRF branch is random too |
| head vote (`pq-dc`) | +1 / +3 / +3 | the PTC vote's shape: one index, 41 B of data |
| lean attestation | −15 / −12 / −7 | KoalaBear elements are below 2^31 but still random to snappy |

**Real signatures compress like random bytes.** [measure/realsig.py](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/realsig.py) signed 200 random 32-byte messages with leanXMSS from py-lean-pq 0.21.0, leanVM's Python bindings, under a key pruned to 200 leaves at a mainnet-like slot (its signatures have the specification's layout; its public key is not the full key's, leanVM `lib.rs` lines 6-8). All 200 signatures were 1,556 B and verified, at about 8 ms each (the run's stdout was not saved); their first 4 bytes are the leaf index. It also made 200 VRF proofs of 1,024 B, all verified. The encoder's `real_*` rows carry them in place of random bytes ([measure/out/realsig/](https://github.com/cskiraly/eth-networking-studies/tree/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/out/realsig)). At σ = 1,556 every vote compressed about the same in these samples with real bytes as with random ones (min / median / max equal, except PQ-Gasper's maximum, −6 against −5): the gain sits in the vote's fields. The real and random rows draw their vote fields separately (`measure/encode/main.go` lines 235-258), so this compares samples, not the same vote with its signature swapped. Rust and C++ encoders were not measured.

## 6. The gossip layer

### 6.1 gossipsub

Ethereum's gossipsub sends each message as `Message {data, topic}`: the `from`, `seqno`, `signature` and `key` fields are left out by the `StrictNoSign` policy (`cs-phase0-p2p-interface` line 565). The topic is `/eth2/{fork digest as 8 hex}/{name}/ssz_snappy` (line 546), which is 47 B for `beacon_attestation_15`, 53 B for `payload_attestation_message`, 40 B for `attestation_15` and 35 B for `head_vote`. A lean topic is `/leanconsensus/{8 hex}/attestation_{n}/ssz_snappy`, 48 or 49 B (`leanspec-gossipsub-topic` lines 79-106, 176).

One RPC carrying one message is, for data from 128 B to 16,322 B (above that the nested lengths cross 16,384 before the data does): `varint(RPC) 2 + publish tag 1 + varint(Message) 2 + data tag 1 + varint(data) 2 + data + topic tag 1 + varint(topic) 1 + topic`, which is data + topic + 10. **Measured** with go-libp2p-pubsub v0.18.0's own protobuf types on every sample: 45 B for `head_vote`, 49 to 50 B for the FG attestation's topics, 56 to 57 B for the attestation's, 58 B for the sampled lean topic and 63 B for the PTC vote's, equal to the formula (`rpc_framed − snappy` in `encode.tsv`; `budget.py`'s `gossipsub_len` reproduces it).

A node may batch several messages, or piggyback control messages, in one RPC. Both are optional; the budget counts one vote alone in its RPC.

### 6.2 IDONTWANT, 27 B for one id in an RPC of its own, ahead of a large vote

Both implementations can send a standalone IDONTWANT, an RPC of its own naming the message's 20-byte id, just before their own copy of a large message:

- **go-libp2p-pubsub** when the snappy data is at least 1,024 B (`GossipSubIDontWantMessageThreshold`, `gossipsub.go` line 82 in v0.18.0, which the harnesses use, and in v0.19.0, which upstream Prysm pins with no replace, `prysm-go.mod-e8a4d5eb82` line 50; line 83 in the fork that replaces v0.17.0 in a research build of Prysm), on publish and on forward, to the mesh peers that support IDONTWANT, less the one it came from and those using partial messages on the topic (v0.18.0 `gossipsub.go` lines 873-907, `topic.go` lines 359-362, `pubsub.go` lines 1574-1581, all three files byte-identical in v0.19.0); it can put several ids in one RPC, but a lone vote's IDONTWANT names one;
- **rust-libp2p** on receipt of a message it has not seen whose protobuf is over 1,000 B, to its mesh peers and the peers with outstanding gossip promises for it, less the sender and the source, and only to peers that speak gossipsub 1.2 or later; on publish only if configured, which it is not by default (`rust-libp2p-gossipsub-config` lines 565-566, `-behaviour` lines 711-724, 1966-1992 and 3165-3167, master 3c5302e127). Lighthouse's own setting was not checked.

The IDONTWANT RPC is 27 B on the stream (measured). `budget.py` approximates both thresholds with one shortcut, data of at least 1,000 B: the first σ it counts IDONTWANT for is 851 B for PQ-Gasper's attestation (1,000 − 5 − 144), against 875 B in Go and 800 B in Rust. All the reference post-quantum sizes are above all three. The budget counts the 27 B as part of gossipsub's framing (`budget.py --no-idontwant` leaves it out), packed with the vote, and on TCP adds its own 30 B of yamux and Noise (section 7.2). Section 7.3 shows it is what splits a vote with a 1,204-byte signature into two packets.

### 6.3 Waggle

Waggle opens one stream per topic and sends the topic once, when the stream opens (libp2p/specs PR #732, open, `pubsub/waggle.md` at its head 9328b68f, 2026-08-06, sections Topic Membership and Wire Format, lines 48-54 and 91-105: [permalink](https://github.com/libp2p/specs/blob/9328b68f8375c54dbe197e1814014a9c916ca5a4/pubsub/waggle.md), pinned as `libp2p-specs-pubsub-waggle.md-9328b68f83`). Its pieces are opaque to it, so how votes are framed is the application's choice. The only vote framing written down so far is go-waggle's attestation simulation, in my fork `cskiraly/go-waggle` (of `sukunrt/go-waggle`) at 7c26a9dc20: 128 B of shared attestation data, then a 4-byte validator id and a signature per vote (`waggle/attestation_test.go` lines [38-41](https://github.com/cskiraly/go-waggle/blob/7c26a9dc20d119683c6d318381e4aea4ea9b02e4/waggle/attestation_test.go#L38-L41) and [1313-1322](https://github.com/cskiraly/go-waggle/blob/7c26a9dc20d119683c6d318381e4aea4ea9b02e4/waggle/attestation_test.go#L1313-L1322)), in an `ObjectPieces` message with a 32-byte object id, after a length prefix (`waggle/waggle.go` lines [754-769](https://github.com/cskiraly/go-waggle/blob/7c26a9dc20d119683c6d318381e4aea4ea9b02e4/waggle/waggle.go#L754-L769)). For one vote with σ bytes of signature that is 171 + σ B.

The budget's Waggle column frames a vote the same way but with the full uncompressed SSZ vote in place of the shared data, plus the 4-byte id: SSZ + 43 B (**measured** with go-waggle's own protobuf types: varint 2 + object id 34 + pieces tag 1 + length 2 + vote id 4). For PQ-Gasper's attestation that is 187 + σ, 16 B more than the simulation's, which leaves out the two indices; gossipsub's framing is 61 to 62 B without IDONTWANT and 88 to 89 B with it, counting snappy's single literal. Several votes on the same data can share one message, at 4 + σ each after the first.

SEACAST's own Waggle binding uses its own envelope: a 35-byte group id as the object id, and a chunk's kind byte in `PiecesMetadata` (`cskiraly/seacast-go` at 4c3d8d9f7c, `bindings/waggle/waggle.go` lines [34-36](https://github.com/cskiraly/seacast-go/blob/4c3d8d9f7c58a323773d6e801be43be30c9f47a5/bindings/waggle/waggle.go#L34-L36) and [894-913](https://github.com/cskiraly/seacast-go/blob/4c3d8d9f7c58a323773d6e801be43be30c9f47a5/bindings/waggle/waggle.go#L894-L913)). The Waggle column is the simulation's framing as an example, not SEACAST's and not a specification.

## 7. libp2p and the transport

### 7.1 QUIC

go-libp2p uses quic-go; rust-libp2p (Lighthouse, Grandine) uses quinn. The measurements here and a research build of Prysm use go-libp2p v0.48.0 with quic-go v0.59.0, and the table cites v0.59.0's lines. Upstream Prysm's `develop` at e8a4d5eb82 pins go-libp2p v0.51.0 and quic-go v0.64.1 (`prysm-go.mod-e8a4d5eb82` lines 48 and 253), which keep every value the table uses (checked on 2026-12-07): the constants in `params.go`, `protocol.go` and `mtu_discoverer.go` are the same, as are the AEAD suites, the MTU search and the omitted length of a packet's last STREAM frame; `packet_number.go`, `stream_frame.go` and go-libp2p's `quicreuse/config.go` are byte-identical. The libp2p configurations set stream counts, flow-control windows and keep-alives, and keep the QUIC libraries' defaults for the connection id length and the packet sizes (go-libp2p `p2p/transport/quicreuse/config.go` lines 9-19; `rust-libp2p-quic-config` lines 100, 147-154 keep quinn's MTU discovery and switch QUIC datagrams off).

| | quic-go v0.59.0 | quinn-proto 0.11.19 | source |
|---|---|---|---|
| short header | 1 + connection id 4 + packet number 2 (2 to 4 B sent) | 1 + 8 + 1 (1 to 4 B) | quic-go `internal/protocol/params.go` line 130 (`DefaultConnectionIDLength`), `internal/protocol/packet_number.go` lines 43-56; quinn's default generator is the hashed one, 8 B (`config/mod.rs` lines 53-61, `cid_generator.rs` lines 158-168), `packet.rs` lines 690-703 |
| AEAD tag | 16 | 16 | RFC 9001 (TLS 1.3's AEADs: AES-GCM, ChaCha20-Poly1305; not pinned here); quic-go `internal/handshake/cipher_suite.go` lines 26-37 |
| STREAM frame | type 1, stream id (a varint), offset (none at 0, else 1, 2, 4 or 8 B at the 64 / 16,384 / 2^30 cutoffs), length (a varint) omitted in the packet's last frame | the same, with the length unless the frame fills the packet | quic-go `internal/wire/stream_frame.go` line 94, `framer.go` lines 147-150; quinn `connection/send_buffer.rs` lines 93-134 |
| first datagrams | 1,280 B of UDP payload before discovery: the client pads its Initial to it; the protocol's minimum is 1,200 | 1,200 B | quic-go `internal/protocol/params.go` lines 11-12, `internal/protocol/protocol.go` lines 119-120; quinn `config/transport.rs` line 385 |
| largest packet | 1,452 B | 1,452 B (MTU discovery's upper bound) | quic-go `protocol.go` line 114; quinn `config/transport.rs` line 750 |
| where MTU discovery settles on a clean 1,500-byte path | **1,441 B on loopback (measured)**, and 1,441 B on a clean 1,500-byte path in a replay of the same search: 1,280 → 1,366 → 1,409 → 1,430 → 1,441 | 1,452 B (its search, replayed): 1,200 → 1,326 → 1,389 → 1,420 → 1,452 | quic-go stops within 21 B of the cap (`mtu_discoverer.go` lines 26, 138); quinn's minimum change is 20 B, and it probes the cap last (`config/transport.rs` lines 747-753, `connection/mtud.rs` lines 309-348) |
| on a 1,280-byte path | cannot start (its first datagram is 1,328 B in IPv6) | settles at 1,230 B: 1,326 and 1,262 fail, 1,230 passes, 1,261 fails | the same; read from the code, not tested |

A STREAM frame's offset takes no bytes at 0, 1 B from 1 to 63, 2 B from 64 to 16,383, 4 B from 16,384 to 2^30 − 1, and 8 B beyond. A node's long-lived gossip stream to a peer passes 16 KiB in seconds, so the typical framing counts 4 B and the worst 8 B. The connection id may be up to 20 B (RFC 9000); the defaults checked here are 4 B (quic-go) and 8 B (quinn).

**Typical framing** (used in the tables marked so): quic-go 7 + 16 + 6 = 29 B a packet, quinn 10 + 16 + 8 = 34 B. **Worst framing** (section 2's tables): a modeled allowance of 1 + 8 + 4 + 16 = 29 B of header and tag (8-byte connection id, 4-byte packet number) and a STREAM frame of 1 + 2 + 8 + 2 = 13 B (2-byte stream id, 8-byte offset, 2-byte length), so 42 B a packet. quic-go omits the length of the packet's last STREAM frame, so with these widths it uses 40 B.

### 7.2 TCP with Noise and yamux

go-libp2p-pubsub writes each RPC to the stream with a write of its own (`comm.go` lines 219-237), so the IDONTWANT and the vote are two writes. A write of a vote's size becomes one yamux data frame, header and body in one buffer (go-yamux v5.0.1 `session.go` lines 521-523, 12-byte header `const.go` lines 198-207; v5.1.0, which upstream Prysm pins, `prysm-go.mod-e8a4d5eb82` line 201, has the same `const.go`, `mux.go` and lines, and changes only an RTT accessor's name; go-libp2p v0.51.0's Noise `rw.go` is byte-identical to v0.48.0's); yamux splits a write only at the stream's send window, 256 KiB at the start, or at its 64 KiB message size (`stream.go` lines 130-185, `const.go` line 181, `mux.go` line 82), so a vote is split only when the receiver has let the window run down to less than the vote. Yamux writes each frame to the connection alone: "Write coalescing is disabled for now" (`session.go` lines 593-596). Each frame then becomes one Noise message: a 2-byte length, the ciphertext and a 16-byte Poly1305 tag (go-libp2p `p2p/security/noise/rw.go` lines 11-21, 91-124). So TCP costs 30 B per RPC: 30 B for a vote alone, 60 B for a vote with its IDONTWANT.

The effective send MSS on a 1,500-byte path is 1,448 B over IPv4 and 1,428 B over IPv6: the announced 1,460 and 1,440 B, less Linux's 12-byte timestamp option (section 7.4 measured both). Go's net package disables Nagle's algorithm by default (TCP_NODELAY; Go 1.25.7 `net/tcpsock.go` lines 259-262 and 290), so each write is handed to TCP at once; where the segment boundaries fall is still TCP's choice (a full congestion window can make it hold and merge writes). In the capture, the IDONTWANT's 57 B left in a segment of their own, ahead of the vote, in all 30 trials (section 7.4). rust-libp2p's setting was not checked.

### 7.3 Measured: one vote, two go-libp2p hosts, QUIC, qlog

[measure/quic](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/quic/main.go) runs two go-libp2p hosts on the loopback over QUIC, with gossipsub framed as Ethereum frames an unsigned publish (StrictNoSign, no author) and a message id of Ethereum's 20-byte width, taken from the first 20 bytes of the payload's SHA-256 (Ethereum prefixes a domain and hashes the decompressed bytes for valid snappy, or the raw bytes with a different domain otherwise, `cs-phase0-p2p-interface` lines 571-580; that changes the id's value but not its size), lets the mesh form and MTU discovery finish, and publishes random payloads of given sizes on a 46-byte topic, 1.5 s apart. The payload stands for a vote's snappy output; the σ each size stands for comes from the model. quic-go writes a qlog of every packet. Three runs on 2026-12-07 from 11:55 CET; the publisher's packets are in `measure/out/run{1,2,3}-publisher-packets.txt`, the qlogs beside them.

- **Per packet.** Every 1-RTT packet had 7 B of header (1 + 4 + 2). A full packet was 1,441 B with 1,414 B of stream data: 1,441 − 7 − 16 tag − 4 STREAM header (1 + 1 + 2-byte offset, no length) = 1,414. The runs' streams were fresh: their application stream data stayed below 16 KiB (run 2 ended at stream offset 15,969). Past 16 KiB the offset takes 4 B and a packet carries 1,412, the typical framing of sections 3 and 8.
- **IDONTWANT first.** Every payload of 1,024 B or more was preceded on the stream by 27 B (the publisher's IDONTWANT). In run 1 it left in a packet of its own 4 times of 6 (all four then took three datagrams) and shared the vote's first packet twice; in run 2 it shared it all 11 times.
- **The 1,353 B payload (σ = 1,204 B in the model, PQ-Gasper's attestation).** With IDONTWANT (run 2): two packets in 5 trials of 5, 1,414 B and 22 B of stream data (27 + 1,409 = 1,436 = 1,414 + 22); the 1,357 B and 1,358 B payloads (3 trials each) split the same way, with 26 and 27 B in the second packet. With the IDONTWANT threshold raised (run 3): one packet of 1,436 B in 2 trials of 2.
- **The edge.** In run 3 data of 1,358 B filled the packet to 1,441 B exactly (1,414 stream bytes = 1,358 + 56 of RPC with a 46-byte topic); the 1,355 B payload took 1,438 B. On a fresh stream with a 46-byte topic that is σ ≤ 1,209; `budget.py`'s typical framing (4-byte offset, 47-byte topic) gives 1,206, the same within those 3 B.

### 7.4 Measured: one vote, two go-libp2p hosts, TCP, tcpdump

[measure/tcp/main.go](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/tcp/main.go) is the TCP twin of section 7.3's program. It runs two go-libp2p v0.48.0 hosts over TCP with Noise and yamux, and gossipsub v0.18.0 framed as Ethereum frames it, on the same 46-character topic (56 B of gossip framing, one less than a two-digit subnet's 57). [measure/tcp/capture.sh](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/tcp/capture.sh) ran it on 2026-12-07 in a throwaway Alpine 3.24 Docker container whose loopback MTU it set to 1,500 B. It also turned off TCP and generic segmentation offload (each run's `lo.txt` records both off), so that tcpdump sees the segments a 1,500-byte link would carry. An earlier IPv4 run without that step, whose `lo.txt` records no offload state, shows why: tcpdump saw the two larger payloads as single super-segments of 1,791 and 2,639 B (`measure/out/tcpcap-ip4-offload-on/`). Each size was published 5 times, one vote at a time, 1.5 s apart, over IPv4 and over IPv6 (`measure/out/tcpcap-ip4/`, `tcpcap-ip6/`; `segments.txt` in each is [measure/tcp/segments.py](https://github.com/cskiraly/eth-networking-studies/blob/1949be1982c2d7101d4976baac9f6dc4d173777a/vote-mtu/measure/tcp/segments.py)'s summary). All 5 trials of each size gave the same segments:

| snappy payload (B) | PQ-Gasper σ (B) | IPv4: data segments (B) | IPv6: data segments (B) |
|---|---|---|---|
| 900 | 751 | 986 | 986 |
| 1,220 | 1,071 | 57, 1,306 | 57, 1,306 |
| 1,705 | 1,556 | 57, 1,448, 343 | 57, 1,428, 363 |
| 2,553 | 2,404 | 57, 1,448, 1,191 | 57, 1,428, 1,211 |

- **The MSS.** The SYNs announce 1,460 B over IPv4 and 1,440 B over IPv6, and a full segment carries 1,448 B and 1,428 B of data, as section 7.2 counts with the 12-byte timestamp option.
- **30 B per RPC.** The IDONTWANT's segment is 27 + 30 = 57 B, and a vote's segments carry its data + 56 + 30 B: 986 = 900 + 86; 1,306 = 1,220 + 86; 1,448 + 343 = 1,791 = 1,705 + 86; 1,448 + 1,191 = 2,639 = 2,553 + 86.
- **The IDONTWANT leaves alone.** In all 30 trials of 1 KB or more (15 over each IP version) it left in a segment of its own, 19 to 281 µs before the vote's first segment (and in all 15 of the earlier run). Pubsub writes each RPC separately and Go sets TCP_NODELAY (section 7.2), and in these trials TCP sent the IDONTWANT in a segment of its own; writes that queue behind unacknowledged data can share a segment.
- **What fits.** On an idle connection, then, only the vote's own segment has to fit. The 1,220-byte payload, the packed budget's σ = 1,071, took one segment of 1,306 B, 122 B short of IPv6's 1,428: the 64 B margin, the 57 B the packed budget kept for the IDONTWANT, and the topic's missing digit (64 + 57 + 1 = 122). A lone vote holds σ ≤ 1,128 on TCP over IPv6 (section 2).

The capture does not cover a busy stream: when earlier bytes still wait (for the congestion window, or in the host's queues), the kernel sends queued writes together in full segments, and the IDONTWANT then shares the vote's bytes, as section 8 counts. Nor does it cover a real network card's queues, loss or delay, or rust-libp2p's TCP.

## 8. Packets per vote on a busy stream

On a stream, quic-go packs the next message's bytes into the space the last one left, and TCP does the same. When votes queue, as they do around the attestation deadline, a vote costs (its bytes on the stream) / 1,412 packets on quic-go, with no step at the MTU. 1,412 is the stream data of a 1,441-byte packet on a long-lived stream (typical framing: 4-byte offset); the measured 1,414 was on a fresh one. For PQ-Gasper's attestation with IDONTWANT:

| σ (B) | bytes on the stream | packets, alone | packets, packed (/1,412) |
|---|---|---|---|
| 96 (today) | 301 | 1 | 0.21 |
| 1,044 (w = 4) | 1,277 | 1 | 0.90 |
| 1,204 (w = 3) | 1,437 | 2 | 1.02 |
| 1,556 (leanVM 0.21) | 1,789 | 2 | 1.27 |
| 2,404 (`pq` today) | 2,637 | 2 | 1.87 |

So fitting one packet saves the most for votes that travel alone (the first vote of a burst on each link, or a quiet link), for loss (a vote needs every one of its packets), and for any datagram transport. Under load the cost is in bytes. With quic-go's or TCP's typical framing, a second packet's headers add 52 to 77 B to a lone vote of about 1,500 B: 52 / 1,500 = 3.5 % to 77 / 1,500 = 5.1 %.

## 9. The signature side

### 9.1 leanXMSS (leanVM)

leanVM's leanXMSS at main b813e6792f (2026-12-07) is "one XMSS tree of height 32 over WOTS+C keys" (`leanvm-crates-lean_xmss-src-lib.rs` line 1). Its signature size is a constant of the code:

```text
SIG_SIZE = LEAF_INDEX_SIZE + RANDOMIZER_LEN + V * N + LOG_LIFETIME * N        (lib.rs line 67)
```

and the specification writes the same bytes as "4 + 16(1 + v + h) = 1556" (`leanvm-doc-lean_xmss-main.tex` line 228: the leaf index, the randomizer ρ, the v chain values, the h path nodes). With the constants filled in:

```text
σ = 16 × (v + h) + 20
```

| bytes | constant | what it is | source |
|---|---|---|---|
| 4 | `LEAF_INDEX_SIZE` | the leaf index, a `u32` | lib.rs line 65 (`size_of::<LeafIndex>()`), line 53 |
| 16 | `RANDOMIZER_LEN` | the randomness: the randomizer the message digest is computed under | lib.rs lines 76-77 |
| 16 × v | `V * N` | one N-byte digest per chain | lib.rs line 85 (`V = 8 * N / W`), line 81 (`W = 2`) |
| 16 × h | `LOG_LIFETIME * N` | one N-byte digest per tree level | lib.rs line 61 (`LOG_LIFETIME = 32`) |

N = 16 is the hash length, "hash value and Merkle node length, in bytes" (`leanvm-crates-lean_xmss-src-hash.rs` lines 19-20): Keccak-256 truncated to 16 B (hash.rs lines 1-2 and 86-89). The randomizer's 16 B is its own constant, not N. So the 20 B are the leaf index and the randomness, and every other byte is a hash. The digit size w sets v = 8N / w = ⌊128 / w⌋ chains of length 2^w, and h is the tree's height, so a key signs 2^h messages. At w = 2, h = 32: 16 × (64 + 32) + 20 = 1,556.

A signer may also require z digits to be zero and drop their chains, so v becomes ⌊128 / w⌋ − z. The two-layer version did (z = 6: `ZERO_DIGITS: usize = 6` at [line 51](https://github.com/leanEthereum/leanVM/blob/324c10bd3ecfc33375e53e3a4d8573fed145f381/crates/lean_xmss/src/lib.rs#L51) of `lib.rs` at 324c10bd3e, pinned as `leanvm-crates-lean_xmss-src-lib.rs-324c10bd3e`; leanVM PR #1019, commit 2af6d8f490, made it one tree and removed the constant: [compare](https://github.com/leanEthereum/leanVM/compare/324c10bd3ecfc33375e53e3a4d8573fed145f381...2af6d8f490ec198bed25d87948c89bd896b87832)); the current one does not (z = 0). Each chain dropped saves 16 B; a given uniform w-bit digit is zero with probability 2^−w before any target-sum condition, so each such digit multiplies the signer's expected trials by about 2^w.

| w | chain length | v | h | index (B) | σ (B) | built by the pin | h meets lib.rs:120's index rule | key lifetime at one leaf a slot, 12 s / 4 s slots | PQ-Gasper, 1 packet, 1,500-byte paths (≤ 1,071) | the same, QUIC (≤ 1,102) | FG attestation, 1 packet (≤ 1,117) | 2 packets (≤ 2,499) | at 1,280 B, 1 packet (≤ 891) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 4 | 64 | 32 | 4 | **1,556** (leanVM 0.21) | yes | yes | 1,633 / 544 years | no | no | no | yes | no |
| 2 | 4 | 64 | 24 | 3 | 1,427 | no | yes | 6.4 / 2.1 years | no | no | no | yes | no |
| 3 | 8 | 42 | 32 | 4 | **1,204** | no | yes | 1,633 / 544 years | no | no | no | yes | no |
| 3 | 8 | 42 | 28 | 4 | 1,140 | no | no | 102 / 34 years | no | no | no (QUIC: ≤ 1,148, yes) | yes | no |
| 3 | 8 | 42 | 24 | 3 | 1,075 | no | yes | 6.4 / 2.1 years | no | yes | yes | yes | no |
| 4 | 16 | 32 | 32 | 4 | 1,044 | no | yes | 1,633 / 544 years | yes | yes | yes | yes | no |
| 4 | 16 | 32 | 24 | 3 | 915 | no | yes | 6.4 / 2.1 years | yes | yes | yes | yes | no |
| 8 | 256 | 16 | 32 | 4 | 788 | no | yes | 1,633 / 544 years | yes | yes | yes | yes | yes |

**The pin builds one set.** leanVM at b813e6792f asserts `V == 64` and `SIG_SIZE == 1556` (lib.rs lines 116-117) and `W == 2` (`wots.rs` line 78), so it builds only w = 2, h = 32; every other row is a hypothetical set that needs code changes. Three of them are known. First, the hash address keeps a chain step in 3 bits ("at chain step `step < 8`", `tw.step << 5` in its eighth byte, hash.rs lines 55-71), enough for chains of length 8 (w = 3) but not 16 or 256. Second, lib.rs line 120 asserts `LOG_LIFETIME == 8 * LEAF_INDEX_SIZE` ("A leaf index is a leaf of the tree"), and the pin's index is a 4-byte `u32` at height 32. The hypothetical rows give the index ⌈h / 8⌉ bytes: height 24 assumes a new 3-byte encoding, so its σ is 1 B less than 16 × (v + h) + 20, namely 16 × (v + 24) + 19; height 28 keeps 4 bytes and needs that equality changed. Third, the same line 78 of `wots.rs` asserts `W * V == 128`, every digest bit in a digit, which w = 4 meets (4 × 32) and w = 3 does not (3 × 42 = 126). The lifetime column is 2^h slots: 2^32 × 12 s = 5.15 × 10^10 s = 1,633 years; 2^24 × 12 s = 2.01 × 10^8 s = 6.4 years, and 2.1 years at 4 s (years of 365.25 days).

The old two-layer scheme's 2,404 B is `4 + 2 × (16 + 58 × 16 + 16 × 16)` (w = 2, two trees of height 16, z = 6). leanVM reads each digit as w bits of the digest, so a chain's length is 2^w, always a power of 2 (`CHAIN_LEN = 1 << W`, lib.rs lines 80-85). leanVM computes v with integer division, so w = 3 has 42 chains (126 bits of digest in digits); whether that keeps the security level is the scheme's authors' question.

**What each lever costs**, from the leanXMSS specification (main.tex lines 47-52, 228, 236-242, 249-255, 277):

- **Security.** N = 16 targets NIST level 1. For w = 2, h = 32, T = 133 the specification proves in Lean, "byte for byte", a classical bound of (q + 2^10 − 1) / 2^127 in its random-oracle model, and expects about 64 quantum bits. No other set is covered by that proof; w and T change the encoding the proof is about.
- **Verification and aggregation.** One verification costs 1 + (v(2^w − 1) − T) + (⌊(32 + 16v) / 136⌋ + 1) + h permutations of Keccak-f, the third term the one-time leaf, whose hash input carries a 16-byte parameter and a 16-byte address before its 16v bytes (hash.rs lines 75-78, lib.rs lines 113-114): 1 + 59 + 8 + 32 = 100 at w = 2 with T = 133. The target sum T of another w is not specified. With T at the mean digit sum, a verification would take about 186 permutations at w = 3 (1 + 42 × 7 / 2 + 6 + 32) and 278 at w = 4 (1 + 32 × 15 / 2 + 5 + 32), against 100 at w = 2; a T above the mean, as at w = 2, lowers both and raises the signer's grinding. These are this note's estimates, not leanVM's figures.
- **Key lifetime (h).** Each level less saves 16 B and halves the leaves. Key generation costs about 233 × 2^h permutations at w = 2: 62 minutes for h = 32 at 2^28 a second (main.tex line 58), 15 s for h = 24. A key of height 24 signs 2^24 = 16.8 million messages. If its leaves are tied to slots, one a slot, it lasts 6.4 years at 12 s slots and 2.1 years at 4 s (2^24 × 4 s = 6.7 × 10^7 s), against 1,633 and 544 years at height 32; at one signature an epoch of 32 slots of 12 s it lasts 204 years (2^24 × 384 s). A validator then has to register a new key before its last leaf, a cost h = 32 does not have within any planning horizon. The pinned `pq` does not tie leaves to slots: the validator picks each leaf so that it never signs at one twice, and verification accepts any leaf (`cs-pq-validator` lines 69-72, `cs-pq-beacon-chain` lines 170-174), so a key's life is counted in signatures.
- **Signing.** Grinding is about 2^17.1 randomizer trials a signature at w = 2 (line 51); other sets were not given.

### 9.2 leanSpec's XMSS (the lean consensus line)

leanSpec 657c740fab signs with an XMSS over Poseidon2 and the KoalaBear field, 4 B an element (`leanspec-xmss-constants` lines 91-134):

```text
σ = 4 × HASH_LEN × (LOG_LIFETIME + DIMENSION) + 4 × RAND_LEN + 12
```

with `PROD_CONFIG` HASH_LEN 8, LOG_LIFETIME 32, DIMENSION 46 (BASE 8), RAND_LEN 7: 4 × 8 × 78 + 28 + 12 = 2,536 B, the 12 B being the offsets inside the signature (section 4). Its digests are 32 B where leanXMSS's are 16 B, so each chain or level costs twice as much: one packet with the margin on every 1,500-byte path (σ ≤ 1,077) would need 32 × (LOG_LIFETIME + DIMENSION) + 40 ≤ 1,077, so LOG_LIFETIME + DIMENSION ≤ 32 (33 on QUIC alone, σ ≤ 1,108), against 78 in `PROD_CONFIG`.

## 10. How to rerun

From the folder that holds `budget.py` (every path below is relative to it):

```sh
uv run --no-project python budget.py                                # section 2 (worst framing, margin 64)
uv run --no-project python budget.py --margin 0 --framing typical  # section 1.4's typical numbers
uv run --no-project python budget.py --margin 0 --framing typical --no-idontwant  # the same without IDONTWANT
uv run --no-project python budget.py --sigma 1556 --vote pq_att    # one vote's layers
```

The vote containers, topics and path limits are the `VOTES` and `PATHS` lists at the top of `budget.py`; a changed field, path MTU or margin reruns in one command. The outputs as of this version are in `measure/out/budget-*.md`.

The real signatures come from py-lean-pq on PyPI, run through uv. A new run signs new random messages; the signatures the encoder read are in `measure/out/realsig/`:

```sh
uv run --no-project --with 'py-lean-pq==0.21.0' python -I measure/realsig.py /tmp/realsig 200
```

The measurements need Go 1.26.6 or later for `encode`, which imports go-waggle, and Go 1.25.7 or later for the others; Go's default `GOTOOLCHAIN=auto` fetches the version a `go.mod` names. Offline, from a module cache that holds the modules, set `GOTOOLCHAIN=local GOPROXY=file://$HOME/go/pkg/mod/cache/download GOSUMDB=off` and put a matching `go` first on `PATH`.

```sh
go -C measure/encode build -o /tmp/encode . && REAL_DIR=measure/out/realsig /tmp/encode > /tmp/encode.tsv
go -C measure/quic build -o /tmp/quic . && mkdir /tmp/qlog && QLOGDIR=/tmp/qlog /tmp/quic 1353 1358
mkdir /tmp/qlog3 && QLOGDIR=/tmp/qlog3 IDW_THRESHOLD=100000 /tmp/quic 1353 1353 1355 1357 1357 1358 1358   # run 3: IDONTWANT threshold raised
python3 -I measure/qlogpkts.py /tmp/qlog/*_server.sqlog   # the publisher's qlog, the one *_server.sqlog of a fresh directory
CGO_ENABLED=0 go -C measure/tcp build -o /tmp/tcpvote .
bash measure/tcp/capture.sh /tmp/tcpvote /tmp/tcpcap-ip4 900 1220 1705 2553   # ADDR=/ip6/::1/tcp/0 for IPv6; needs Docker
python3 -I measure/tcp/segments.py /tmp/tcpcap-ip4
```

`encode` takes an optional kind prefix and then prints only those rows. The snappy repeat test runs the same way (`go -C measure/snappyrepeat run .`; its saved output is `measure/out/snappyrepeat/run.txt`). Each run takes seconds.

## 11. Open points

- **TCP on the wire.** Captured on an idle loopback connection with a 1,500-byte MTU, inside a container (section 7.4): the MSS, the 30 B per RPC and the IDONTWANT's own segment match the count. A busy stream, a real network card's queues and rust-libp2p's TCP were not captured.
- **Tor on the wire.** Read from torspec and C tor's code, not measured (section 1.3). arti's records depend on its tasks' timing (the budget takes the worse layout), and Nagle's delay on the guard link is unmeasured; a capture through a real circuit would settle both.
- **rust-libp2p's packets.** quinn's framing is read from its code; no quinn connection was measured.
- **Where nodes are.** No data was found on the share of beacon nodes behind PPPoE, tunnels, Tor or 1,280-byte paths, the counts section 1.4's bet rests on. The crawler's TCP handshakes could show advertised MSS values; not tried.
- **Parameter sets other than w = 2, h = 32** need their security and cost from leanVM's authors, and code changes to build (section 9.1).

**Cite as.** Csaba Kiraly, "The MTU budget for post-quantum votes", notes.ethereum.org, 7 December 2026, <https://notes.ethereum.org/@cskiraly/pq-vote-mtu>. Model and measurements: <https://github.com/cskiraly/eth-networking-studies>, tag `vote-mtu`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026votemtu,
  author       = {Kiraly, Csaba},
  title        = {The {MTU} budget for post-quantum votes},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-vote-mtu},
  note         = {Model and measurements: \url{https://github.com/cskiraly/eth-networking-studies}, tag vote-mtu}
}
```

</details>
