# Ethereum's PQ P2P for Cavemen

*Ethereum networking, from devp2p to the post-quantum era.* How the execution and consensus networks work,
why they were built this way, and what changes when elliptic curves stop being safe. State of the world:
November 2026.


## Orientation

- [Preface: how to use this book](00-preface.md) - 2,009 words
- [Chapter 1. The map: two networks, one chain](01-the-map.md) - 6,720 words

## Part I - Foundations

- [Chapter 2. Cryptography for network engineers](02-cryptography-for-network-engineers.md) - 12,308 words
- [Chapter 3. Encodings: RLP, SSZ, Protobuf, Snappy](03-encodings.md) - 12,595 words
- [Chapter 4. Finding peers: overlays, Kademlia, Sybil and eclipse](04-finding-peers.md) - 14,921 words
- [Chapter 5. Spreading messages: flooding, gossip, trees, coding](05-spreading-messages.md) - 13,654 words
- [Chapter 6. Transports and secure channels](06-transports-and-secure-channels.md) - 13,781 words
- [Chapter 7. Consensus basics for network engineers](07-consensus-basics.md) - 10,114 words

## Part II - The execution-layer network

- [Chapter 8. Discovery on the execution layer: discv4, ENR, DNS, discv5](08-el-discovery.md) - 14,562 words
- [Chapter 9. RLPx: the devp2p transport](09-rlpx.md) - 13,085 words
- [Chapter 10. The `eth` protocol, version by version](10-eth-protocol.md) - 14,475 words
- [Chapter 11. Transactions and blobs in the pool](11-transactions-and-blobs-in-the-pool.md) - 12,918 words
- [Chapter 12. Synchronisation and history: full, fast, snap, expiry, Portal](12-sync-and-history.md) - 15,217 words
- [Chapter 13. The Merge and the Engine API](13-the-merge-and-the-engine-api.md) - 11,316 words

## Part III - Consensus: what the network carries

- [Chapter 14. Gasper I: slots, committees, votes, LMD-GHOST](14-gasper-1-lmd-ghost.md) - 11,959 words
- [Chapter 15. Gasper II: Casper FFG, finality, attacks and repairs](15-gasper-2-casper-ffg.md) - 13,147 words
- [Chapter 16. The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots](16-the-slot-as-a-schedule.md) - 14,130 words

## Part IV - The consensus-layer network

- [Chapter 17. libp2p as Ethereum uses it](17-libp2p.md) - 15,086 words
- [Chapter 18. Discovery and peer management on the consensus layer](18-cl-discovery-and-peers.md) - 14,115 words
- [Chapter 19. Gossipsub I: the mesh](19-gossipsub-1-the-mesh.md) - 14,488 words
- [Chapter 20. Gossipsub II: scoring, attacks and evolution](20-gossipsub-2-scoring-and-evolution.md) - 15,412 words
- [Chapter 21. Attestations on the wire: subnets and BLS aggregation](21-attestations-and-bls-aggregation.md) - 11,808 words
- [Chapter 22. Request/response, sync and light clients](22-reqresp-sync-light-clients.md) - 15,375 words
- [Chapter 23. Blobs and data availability: from sidecars to PeerDAS and beyond](23-blobs-and-data-availability.md) - 14,846 words
- [Chapter 24. Attacks, privacy and measurement](24-attacks-privacy-measurement.md) - 13,284 words

## Part V - The post-quantum era

- [Chapter 25. The quantum threat and Ethereum's exposure](25-the-quantum-threat.md) - 14,308 words
- [Chapter 26. Hash-based signatures, from zero to leanSig](26-hash-based-signatures.md) - 14,680 words
- [Chapter 27. Aggregation without BLS: proofs of many signatures](27-aggregation-without-bls.md) - 12,787 words
- [Chapter 28. The attestation pipeline, redesigned](28-the-pq-attestation-pipeline.md) - 14,650 words
- [Chapter 29. Lean consensus: 3SF-mini and the lean chain](29-lean-consensus.md) - 12,474 words
- [Chapter 30. Lean networking: specification and devnets](30-lean-networking.md) - 13,427 words
- [Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and their relatives](31-roads-to-pq-finality.md) - 10,767 words
- [Chapter 32. ethp2p I: a network stack built for Ethereum](32-ethp2p-1-architecture.md) - 14,812 words
- [Chapter 33. ethp2p II: erasure-coded broadcast](33-ethp2p-2-coded-broadcast.md) - 16,053 words
- [Chapter 34. Secure channels and node identity after elliptic curves](34-pq-channels-and-identity.md) - 13,191 words
- [Chapter 35. Post-quantum transactions and the execution-layer network](35-pq-transactions.md) - 14,179 words
- [Chapter 36. Data availability after KZG](36-pq-data-availability.md) - 11,721 words
- [Chapter 37. Migration: changing the engine in flight](37-migration.md) - 12,128 words

## Part VI - Synthesis

- [Chapter 38. The decision catalogue](38-decision-catalogue.md) - 42,184 words
- [Chapter 39. Open problems and how to follow the research](39-open-problems.md) - 11,728 words
- [Chapter 40. Laboratory: experiments you can run](40-laboratory.md) - 9,932 words

## Appendices

- [Appendix A. Glossary](A-glossary.md)
- [Appendix B. Fork and upgrade timeline](B-timeline.md)
- [Appendix C. Message catalogues](C-message-catalogues.md)
- [Appendix D. Parameters and constants](D-parameters.md)
- [Appendix E. EIP index](E-eip-index.md)
- [Appendix F. Sources: forums, repositories, calls](F-sources.md)
- [Appendix G. The Discord record](G-discord-record.md)

Chapters: 41. Words in chapters: 560,346. The whole book in one file: [BOOK.md](BOOK.md).
Experiments: `../experiments/`. Sources and research notes: `../sources/`.
