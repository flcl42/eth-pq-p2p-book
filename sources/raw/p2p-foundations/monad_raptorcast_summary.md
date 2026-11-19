# Monad RaptorCast - extraction from official docs

Source: https://docs.monad.xyz/monad-arch/consensus/raptorcast (fetched 2026-11-18 via WebFetch; the text below is the fetch tool's extraction with short quotes, not a full copy).

- Code: "a variant of the Raptor code documented in RFC 5053", modified for small messages (better encoding efficiency, less encoding complexity, slightly more decoding complexity).
- Redundancy: chosen by originator from expected loss; configurable; example: 20% loss and up to 33% faulty nodes -> ~87% extra chunks; current redundancy factor 2.5.
- Framing: default MTU 1480 bytes; after RaptorCast header at Merkle depth 6 about 1220 bytes of Raptor payload per packet. A 2 MB block (10,000 tx x 200 B) -> 1,640 source chunks, ~4,100 encoded chunks at 2.5x.
- Primary RaptorCast: leader = root; level 1 = every other validator; chunks assigned to first-hop validators in proportion to stake (example 100 equal-stake validators -> each of 99 gets ~41 chunks, contiguous range); each level-1 validator forwards its chunks to all others. Breaks down when few chunks are needed (e.g. 12 chunks for 100 validators) - "being addressed".
- Secondary RaptorCast: each validator roots its own tree to full nodes (prioritized or public-mode); full nodes get equal chunk counts; validator upload stays constant regardless of number of full nodes.
- Authentication: originator signs every encoded chunk; contiguous chunk ranges grouped in variable-depth Merkle trees with one signature per root. Message encodes K; indices accepted 0..7K-1 (max 7x redundancy) to bound spam.
- Guarantee: reliable delivery if "a `2/3` supermajority of the stake weight is non-faulty (honest and online)". Upload per validator linear in message size, independent of validator count with roughly equal stake.
- Latency: worst case about twice the one-way latency between the two most distant nodes (~1 RTT).
- Transport: "runs directly over UDP, with a single message chunk per UDP packet"; unidirectional, no retransmission; redundancy instead.
- Rationale: direct leader sends need too much leader upload; multi-hop relaying adds latency and Byzantine-loss risk.
