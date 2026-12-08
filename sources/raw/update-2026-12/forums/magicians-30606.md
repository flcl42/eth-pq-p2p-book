aelowsson | 2026-12-04 16:42:04 UTC | #1

Discussion topic for [EIP-0000: Finality participation cap]() ([PR](https://github.com/ethereum/EIPs/pull/12809)).

#### Description

Limit finality duties to the largest validators up to a cap, while all validators keep their other duties.

#### Relevant resources

TODO

### Abstract

This EIP caps the number of validators with finality duties, so that the network load from carrying and aggregating finality votes stays bounded. It builds on post-quantum [Decoupled Consensus](https://github.com/ethereum/consensus-specs/blob/66f143ec87da07452e3059b0954584014043125e/specs/_features/eip8453/beacon-chain.md), which separates finality voting from voting on the available chain. The finality set holds the validators with the largest effective balances, up to the cap. Validators outside the finality set do not cast finality attestations or earn finality voting rewards, but keep their stake and all other duties, such as block proposals, head votes in the available chain and data availability custody. The stake that enters or is displaced from the finality set is charged to a separate churn balance, replenished each epoch by the activation churn limit.

-------------------------

Zealynx | 2026-12-04 20:05:54 UTC | #2

A non-member consolidating into a compounding member brings its stake into finality voting without touching `finality_balance_to_consume`. `process_pending_consolidations` moves the balance, `process_effective_balance_updates` raises the member's effective balance in the same epoch, and members keep their seats, so `process_finality_set_updates` charges nothing. That path is paced by `get_consolidation_churn_limit`, which in Gloas is total active balance over `2**16` with no cap, so about 671 ETH an epoch at your 44M ETH example against 256 ETH of finality churn. The text says later balance changes use no churn, but this is stake that was active and outside the set, so the comparison with the active set doesn't cover it. Is the idea to charge these to the finality churn, or to count them in the safety analysis?

In `lowest()` every slashed member gets the key `len(ranked)`, so `max` picks the first one in list order, the lowest index. With a large and a 32 ETH slashed member, that order decides whether anyone moves this epoch or the churn carries over. Could the prose state it, with a test vector that has two slashed members?

-------------------------

