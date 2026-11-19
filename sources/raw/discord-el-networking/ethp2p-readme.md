# ethp2p

ethp2p is a next-generation p2p networking stack purpose-built for Ethereum. Its design principles are vertical integration, mechanical sympathy, zero idle resources, privacy by default, and the conviction that in a time-critical protocol, consistent performance _is_ an essential part of correctness.

ethp2p replaces generic sequential store-and-forward propagation with object-specific broadcast. For large objects like execution payloads, we adopt erasure-coded broadcast; for smaller objects (e.g. attestations), we design specialized broadcast strategies that leverage the inherent properties of the data. We replace reactive peering with duty-aware proactive connections, full network awareness, and rapid session resumption. We leverage the full potential of QUIC standards to saturate network links and maximize Ethereum's goodput. We thread the fine needle between latency and anonymity to boost network privacy. We grease the critical path per-slot by prioritizing network flows, shaping traffic, and coordinating bandwidth between the consensus and execution layers.

ethp2p is constrained by [EIP-7870 (Hardware and Bandwidth Recommendations)](https://eips.ethereum.org/EIPS/eip-7870). While requirements may adjust in lockstep with the evolution of bandwidth distribution around the world, we are committed to keeping Ethereum universally accessible everywhere. Frugality and efficiency are our best bet at ensuring that everyone can run an Ethereum node while upholding censorship resistance, openness, privacy, and security. That is the job of the networking layer: making Ethereum a World Computer, and not just a Computer.

<img width="1024" height="792" alt="image" src="https://github.com/user-attachments/assets/ee3f0878-123b-410b-9caf-6b15b2b10cc0" />

## Layers

Layering is the bread and butter of networking stacks, and ethp2p couldn't break that tradition. ethp2p comprises five layers:

| Layer     | Notions                                                                                 | Status         |
| --------- | --------------------------------------------------------------------------------------- | -------------- |
| Transport | QUIC-native streams, TLS 1.3 + ECH, BBRv3 congestion control, TCP/QMux fallback         | 🌗 Designing   |
| Peering   | Duty-aware peer selection, composite scoring, supernode emergence, connection pooling   | 🌗 Designing   |
| Broadcast | Erasure-coded parallel dissemination, pluggable coding strategies, per-object protocols | 🌕 Implemented |
| Privacy   | 2-hop mixnet, RLN spam resistance, proof of validator, decoy traffic                    | 🌑 Research    |
| Control   | Slot-phase traffic shaping, duty scheduling, EL coordination, circuit breakers          | 🌗 Designing   |

The first priority is the broadcast layer: an erasure-coded broadcast engine with Ethereum-optimized schemes, a minimal QUIC-based transport, a simulation framework, and a high-performance graphical visualizer.

The transport, peering, and control layers follow. In parallel, we are researching privacy and scrutinizing design decisions to ensure we only advance. See [001-ethp2p](specs/001-ethp2p.md) for the full architecture and design rationale.

## Specs

| Spec                                                     | Description                                                              |
| -------------------------------------------------------- | ------------------------------------------------------------------------ |
| [ethp2p](specs/001-ethp2p.md)                            | Architecture, design rationale, layer responsibilities                   |
| [Broadcast framework](specs/002-ec-broadcast.md)         | Wire protocol, session lifecycle, stream types, Strategy interface       |
| [Reed-Solomon strategy](specs/003-ec-broadcast-rs.md)    | Per-chunk hash verification, bitmap routing, consistent-hash relay dedup |
| [RLNC strategy](specs/004-ec-broadcast-rlnc.md)          | Ristretto255 arithmetic, rank-based routing, subspace fingerprinting     |

When working on specs, run:

```bash
just specs
```

This installs `rumdl` if needed and formats files under `specs/`.

## Transport

🌗 Designing.

- QUIC (RFC 9000) primary: native stream multiplexing, 0-RTT resumption, datagram support (RFC 9221)
- TLS 1.3 with Encrypted Client Hello (ECH) for content and metadata privacy
- BBRv3 congestion control; Prague CC / L4S for ECN-capable paths
- Stream prioritization to favor critical-path traffic during congestion
- Pacing and flow control signals for intelligent load balancing across peers
- Multipath QUIC (RFC 9443) for bandwidth aggregation across interfaces
- MASQUE: QUIC-native proxy protocol, privacy building block and potential relay transport
- TCP/QMux (draft-opik-quic-qmux) fallback for environments where QUIC is blocked
- Censorship resistance: QUIC + TLS 1.3 + ECH traffic indistinguishable from ordinary HTTPS

## Peering

🌗 Designing.
