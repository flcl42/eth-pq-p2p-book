# Ethereum's PQ P2P

*Ethereum networking, from devp2p to the post-quantum era.* How the execution and consensus networks work,
why they were built this way, and what changes when elliptic curves stop being safe. State of the world:
November 2026, checked again on 7 and 23 December 2026.


## Orientation

- [Preface: how to use this book](00-preface.md) - 2,482 words
- [Chapter 1. The map: two networks, one chain](01-the-map.md) - 7,246 words

## Part I - Foundations

- [Chapter 2. Cryptography for network engineers](02-cryptography-for-network-engineers.md) - 13,435 words
- [Chapter 3. Encodings: RLP, SSZ, Protobuf, Snappy](03-encodings.md) - 12,836 words
- [Chapter 4. Finding peers: overlays, Kademlia, Sybil and eclipse](04-finding-peers.md) - 15,226 words
- [Chapter 5. Spreading messages: flooding, gossip, trees, coding](05-spreading-messages.md) - 14,222 words
- [Chapter 6. Transports and secure channels](06-transports-and-secure-channels.md) - 14,101 words
- [Chapter 7. Consensus basics for network engineers](07-consensus-basics.md) - 10,827 words

## Part II - The execution-layer network

- [Chapter 8. Discovery on the execution layer: discv4, ENR, DNS, discv5](08-el-discovery.md) - 15,187 words
- [Chapter 9. RLPx: the devp2p transport](09-rlpx.md) - 13,724 words
- [Chapter 10. The `eth` protocol, version by version](10-eth-protocol.md) - 45,467 words
- [Chapter 11. Transactions and blobs in the pool](11-transactions-and-blobs-in-the-pool.md) - 13,453 words
- [Chapter 12. Synchronisation and history: full, fast, snap, expiry, Portal](12-sync-and-history.md) - 15,760 words
- [Chapter 13. The Merge and the Engine API](13-the-merge-and-the-engine-api.md) - 11,519 words

## Part III - Consensus: what the network carries

- [Chapter 14. Gasper I: slots, committees, votes, LMD-GHOST](14-gasper-1-lmd-ghost.md) - 12,628 words
- [Chapter 15. Gasper II: Casper FFG, finality, attacks and repairs](15-gasper-2-casper-ffg.md) - 14,678 words
- [Chapter 16. The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots](16-the-slot-as-a-schedule.md) - 17,650 words

## Part IV - The consensus-layer network

- [Chapter 17. libp2p as Ethereum uses it](17-libp2p.md) - 15,944 words
- [Chapter 18. Discovery and peer management on the consensus layer](18-cl-discovery-and-peers.md) - 14,565 words
- [Chapter 19. Gossipsub I: the mesh](19-gossipsub-1-the-mesh.md) - 15,409 words
- [Chapter 20. Gossipsub II: scoring, attacks and evolution](20-gossipsub-2-scoring-and-evolution.md) - 16,356 words
- [Chapter 21. Attestations on the wire: subnets and BLS aggregation](21-attestations-and-bls-aggregation.md) - 13,047 words
- [Chapter 22. Request/response, sync and light clients](22-reqresp-sync-light-clients.md) - 16,792 words
- [Chapter 23. Blobs and data availability: from sidecars to PeerDAS and beyond](23-blobs-and-data-availability.md) - 15,802 words
- [Chapter 24. Attacks, privacy and measurement](24-attacks-privacy-measurement.md) - 14,979 words

## Part V - The post-quantum era

- [Chapter 25. The quantum threat and Ethereum's exposure](25-the-quantum-threat.md) - 22,439 words
- [Chapter 26. Hash-based signatures, from zero to leanSig](26-hash-based-signatures.md) - 72,913 words
- [Chapter 27. Aggregation without BLS: proofs of many signatures](27-aggregation-without-bls.md) - 18,238 words
- [Chapter 28. The attestation pipeline, redesigned](28-the-pq-attestation-pipeline.md) - 22,620 words
- [Chapter 29. Lean consensus: 3SF-mini and the lean chain](29-lean-consensus.md) - 13,236 words
- [Chapter 30. Lean networking: specification and devnets](30-lean-networking.md) - 13,774 words
- [Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and PQ Orbit](31-roads-to-pq-finality.md) - 23,143 words
- [Chapter 32. ethp2p I: a network stack built for Ethereum](32-ethp2p-1-architecture.md) - 11,557 words
- [Chapter 33. ethp2p II: erasure-coded broadcast](33-ethp2p-2-coded-broadcast.md) - 20,173 words
- [Chapter 34. Waggle: a pubsub for objects made of pieces](34-waggle.md) - 35,981 words
- [Chapter 35. Informed diffusion and SEACAST: push a little, ask for the rest](35-informed-diffusion-and-seacast.md) - 28,958 words
- [Chapter 36. Post-quantum votes on the wire: what the simulations found](36-pq-votes-on-the-wire.md) - 37,532 words
- [Chapter 37. Choosing the broadcast layer](37-choosing-the-broadcast-layer.md) - 35,265 words
- [Chapter 38. Secure channels and node identity after elliptic curves](38-pq-channels-and-identity.md) - 18,013 words
- [Chapter 39. Post-quantum transactions and the execution-layer network](39-pq-transactions.md) - 27,915 words
- [Chapter 40. Data availability after KZG](40-pq-data-availability.md) - 14,417 words
- [Chapter 41. Migration: changing the engine in flight](41-migration.md) - 21,116 words

## Part VI - Synthesis

- [Chapter 42. The decision catalogue](42-decision-catalogue.md) - 60,700 words
- [Chapter 43. Open problems and how to follow the research](43-open-problems.md) - 20,785 words
- [Chapter 44. Laboratory: experiments you can run](44-laboratory.md) - 19,221 words

## Part VII - Deep dives

- [Chapter 45. The hash functions in full: SHA-2, Keccak and SHA-3](45-hash-functions-in-full.md) - 33,686 words
- [Chapter 46. discv5 in full, and topic discovery](46-discv5-and-topic-discovery.md) - 28,557 words

## Appendices

- [Appendix A. Glossary](A-glossary.md)
- [Appendix B. Fork and upgrade timeline](B-timeline.md)
- [Appendix C. Message catalogues](C-message-catalogues.md)
- [Appendix D. Parameters and constants](D-parameters.md)
- [Appendix E. EIP index](E-eip-index.md)
- [Appendix F. Sources: forums, repositories, calls](F-sources.md)
- [Appendix G. The Discord record](G-discord-record.md)

Chapters: 47. Words in chapters: 973,574. The whole book in one file: [BOOK.md](BOOK.md).
Experiments: `../experiments/`. Sources and research notes: `../sources/`.
