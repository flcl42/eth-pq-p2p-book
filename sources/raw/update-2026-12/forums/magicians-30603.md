frisitano | 2026-12-04 14:17:35 UTC | #1

Discussion topic for [EIP-8531: EL-Triggered Validator Voluntary Exits](https://github.com/ethereum/EIPs/pull/12807). The number is provisional.

The proposal replaces the separate CL signed voluntary-exit operation and gossip topic with an EL system contract. Anyone can submit an XMSS exit authorization, paying transaction gas and a request fee. The contract verifies it and queues the public key; the CL retains authority, eligibility and exit-churn checks.

The request follows the current PQ consensus proposal's key-only shape. It has no signed earliest-valid epoch. Feedback from staking providers on the implications for presigned exits and existing operational workflows would be particularly helpful.

#### Update Log

* 2026-12-04: Initial discussion draft, [EIP PR #12807](https://github.com/ethereum/EIPs/pull/12807).

#### External Reviews

No independent external review is recorded in this topic yet.

#### Outstanding Issues

* [ ] Assess the operational implications of omitting an earliest-valid epoch, particularly for presigned exits.
* [ ] Finalize generic reserved-leaf XMSS verification and its integration with EIP-8483.
* [ ] Finalize contract address, deployment/runtime details, request pricing and activation integration.

-------------------------

