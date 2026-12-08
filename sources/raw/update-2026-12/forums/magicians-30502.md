marchhill | 2026-11-26 15:07:20 UTC | #1

Discussion thread for https://github.com/ethereum/EIPs/pull/12713

-------------------------

Zealynx | 2026-11-27 19:19:20 UTC | #2

@marchhill one mismatch between the announce and fetch rules at 6ff3bef. A sender SHOULD announce a mode 1 aggregate to a peer that only knows mode 0 coverage of the same transactions, and the third integration case asks for exactly that. On the receiving side, NewProofWrapperHashes lets a requester skip the fetch when deps-hash and txs-hash both match a held, validated wrapper, without looking at mode. An aggregate of those transactions carries the same deps triples, so it matches the mode 0 wrapper the peer already has and can be skipped. The checker does the same: the mode 0 and mode 1 fixtures share envelopes and deps, and `may_skip_fetch` only checks mode on the `needs_direct` path, so a held mode 0 wrapper is enough to skip the mode 1 offer.

A node that skips it can't relay the aggregate or hand it to a builder, so the aggregate stops at the first peer that already had the direct witnesses. Saying that held mode 0 coverage doesn't suppress a mode 1 fetch, the mirror of what the announce rule already says for mode 0 offers, would line the two up, and a checker case with a held mode 0 wrapper and a mode 1 offer would pin it.

-------------------------

