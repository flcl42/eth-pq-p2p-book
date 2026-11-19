# ethPandaOps investigations (Xatu data) - extraction

Fetched 2026-11-18 via WebFetch (tool extraction, not full copy).

## Block Size vs. Propagation on Mainnet
URL: https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation/ - Sam Calder-Mason, 2026-05-06. Window 2026-04-25..2026-05-02, 50,318 mainnet blocks.
- Measures gossipsub dissemination; origin t_first = earliest sighting by any Xatu sentry. Node count not stated.
- MEV-Boost blocks 95% of window. Local blocks median 70 KB pre-snappy / 11M gas; MEV-Boost 165 KB / 30M gas.
- From slot start: 9 KB block reaches median node at 1505 ms, 238 KB at 2122 ms (~3.7 ms per post-snappy KB at p50, includes builder release timing).
- Dispersion from first sighting: median 104 ms (9 KB) to 348 ms (~238 KB); p99 427 ms to 1248 ms. Fits: p50 ~ 132 + 0.93*KB ms; p99 ~ 655 + 3.66*KB ms. Slopes 0.9 ms/KB p50, 2.5 ms/KB p95, 3.7 ms/KB p99.
- Most variance from per-pair conditions (peering, geography, link latency), not size. MEV-Boost and local blocks disperse identically; relays show no head start.
- Conclusion: 4 s attestation deadline not at risk; p99 dispersion of largest bin (224+ KB post-snappy) < 1.3 s after first sighting.

## Bimodal Aggregate Attestations
URL: https://investigations.ethpandaops.io/2026-02/bimodal-aggregate-attestations/ - published 2026-02-06; data 2026-02-05T00:00Z..2026-02-06T00:00Z.
- Block delivery: "p50 = 1.9s, p99.9 = 3.8s", "99.94% of blocks arriving within 4s".
- Aggregates published ~8 s (2/3 slot); main peak 8-9 s, second peak 14-16 s; tail ~28% of observations; 95.2% of tail observations share message_id with an earlier peak observation.
- Hypothesis: Prysm nodes missing the referenced block queue aggregates (ValidationIgnore) and republish via Broadcast() when the block arrives; tail-to-next-block correlation r = 0.91. Prysm ~51% of relayed tail messages; Teku <1%, Lighthouse ~1%.

## ProbeLab Ethereum overview
URL: https://probelab.io/ethereum/ - snapshot 2026-11-17 22:00 UTC: consensus network size (discv5 crawl) 8,115 nodes (-1% w/w); execution 9,546 nodes; most common CL client Lighthouse, EL client Geth, most common country United States (percentages not in fetched text).
