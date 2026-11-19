luca_zanolini | 2026-03-18 00:47:10 UTC | #1

*Author: [Luca Zanolini](https://x.com/luca_zanolini)*


*Huge thanks to [Ben](https://x.com/benjaminion_xyz), [Francesco](https://x.com/fradamt), [Joachim](https://x.com/jneu_net), [Justin](https://x.com/drakefjustin), [Mikhail](https://x.com/mkalinin2), [Roberto](https://x.com/robsaltini), [Thomas](https://x.com/tcoratger), [Vitalik](https://x.com/vitalikbuterin), and [Yann](https://x.com/yannvon) for their feedback.*

We are working on a proposal for the next consensus protocol for Ethereum. A central piece of the new design is a two-layer architecture: a fast available chain --- the *heartbeat* --- produced by a small randomly-sampled committee, and a separate finality mechanism that trails behind, finalizing blocks the heartbeat has already produced --- crucially, with the two layers fully **decoupled**, unlike the current [Gasper](https://arxiv.org/abs/2003.03052) design where LMD-GHOST and Casper FFG interact in ways that have [proven difficult to reason about](https://arxiv.org/abs/2110.10086). Vitalik outlined this direction in a recent [post](https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856).

This post focuses on the first layer --- the heartbeat --- and on a property we believe should be a strict requirement for it: **dynamic availability**.

## Why dynamic availability matters

Ethereum has never gone offline[^offline]. Through [the Merge](https://ethereum.org/en/roadmap/merge/), through client bugs, through cloud provider outages --- the chain has **kept producing blocks**. This is not an accident. It is a consequence of how the protocol handles fluctuating participation, and it is a property the next consensus design should strengthen, not compromise.

[^offline]: We refer to block production, not finality. Finality [has been temporarily disrupted](https://beaconcha.in/charts/network_liveness) --- most notably during the [May 2023 consensus clients incident](https://medium.com/offchainlabs/post-mortem-report-ethereum-mainnet-finality-05-11-2023-95e271dfd8b2) --- but the chain never stopped producing blocks. The [daily block proposal chart](https://beaconcha.in/charts/blocks) shows that even during this incident, over 90% of slots received a proposed block. This was a joint consequence of client diversity (Lighthouse, Nimbus, and Lodestar were unaffected by the Prysm/Teku bug) and dynamic availability (the protocol kept producing blocks with the validators that remained awake, rather than halting because total participation fell below an absolute threshold).

![](upload://i6VBS0h1BYsEj18XIxVnV0UoM2L.png)
Figure 1. *History of daily block proposals on the Ethereum Beacon Chain ([source](https://beaconcha.in/charts/blocks)). Green represents slots in which a block was proposed, orange represents missed slots, grey represents orphaned blocks. The lowest recorded proposal rate was ~90% during the [May 2023 consensus client incident](https://medium.com/offchainlabs/post-mortem-report-ethereum-mainnet-finality-05-11-2023-95e271dfd8b2). The rate has never approached zero.*


**Dynamic availability** is the formalization of this property: a protocol is dynamically available if it remains safe and live as long as a majority of the *currently awake*[^awake] stake is honest. Not a majority of all registered validators --- a majority of the awake ones. The chain keeps going regardless of how many validators are asleep, as long as the ones that are awake are mostly honest.

[^awake]: We use "awake" in the sense of the [sleepy model](https://eprint.iacr.org/2016/918): a validator is awake if it is actively participating in the protocol, and asleep otherwise. This is a protocol-level notion, distinct from network connectivity.

Why should this be a strict requirement?

**Resilience and self-recovery.** When validators go offline --- due to a consensus client bug, a cloud provider outage, or a regional network disruption --- a dynamically available protocol continues producing blocks. In the common case, recovery is straightforward: the affected operators fix the bug, the data center comes back online, and participation returns to normal. *The chain never stopped, so there is nothing to restart*. If participation does not recover --- if a large fraction of validators remains offline indefinitely --- Ethereum has a fallback: the [inactivity leak](https://eth2book.info/latest/part2/incentives/inactivity/), a mechanism that gradually penalizes inactive validators, reducing their effective stake until the finality gadget can resume operation, without out-of-band coordination. There is a class of chains --- typically optimized for throughput --- that implicitly rely on a responsive social layer for recovery from extreme events: the chain halts, a small group of stakeholders gets on a call to coordinate, and validators restart in unison. When decentralization is not the primary constraint, this approach is efficient. It is **not** compatible with Ethereum's design philosophy.

These are not hypothetical scenarios. In May 2023, bugs in the Prysm and Teku consensus clients (together running over 50% of validators) caused Ethereum's [first mainnet inactivity leak](https://www.coindesk.com/tech/2023/05/17/ethereums-loss-of-finality-what-happened). In November 2020, a consensus bug in Geth [caused a small portion of the network to split off](https://www.coindesk.com/tech/2020/11/11/ethereums-unannounced-hard-fork-was-trying-to-prevent-the-very-disruption-it-caused), disrupting services that relied on affected nodes, including Infura, MetaMask, MakerDAO, and Uniswap. When a majority client forks, dynamic availability ensures both forks continue to operate. Individual operators can identify and switch to the correct fork well before network-wide convergence.

**Censorship resistance.** If an adversary with majority stake begins censoring, the honest minority needs to mount a response. A dynamically available chain allows them to begin building an alternative fork, even with a small number of validators, and grow it as others recognize the situation and join.

**Application-layer continuity.** DeFi protocols, rollups, and bridges all depend on a functioning L1. A halted base layer freezes composable DeFi simultaneously (liquidations cannot execute, oracle prices become stale, positions accumulate unmanageable risk), stalls rollup operations (batch posting, fraud proofs, validity proofs), and forces bridges into ambiguous states. This is not theoretical: during Solana's [February 2024 halt](https://blockworks.co/news/solana-price-dips-outage-restart), the chain stopped producing blocks for five hours --- DeFi protocols were completely inoperable, positions could not be adjusted, and risk accumulated with no mechanism to manage it. By contrast, during Ethereum's May 2023 finality disruption, blocks kept being produced and [transactions continued to process normally](https://medium.com/offchainlabs/post-mortem-report-ethereum-mainnet-finality-05-11-2023-95e271dfd8b2) --- the application layer was largely unaffected because the available chain never stopped. Final settlement still requires the finality layer, but operational continuity depends on the heartbeat continuing to produce blocks.

There is a [unifying principle](https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856/6) behind these points: 

> it’s better to give people as much information about the future state of the chain as possible.
 
This is the same principle that makes shorter finality times preferable to longer ones, and finality preferable to purely probabilistic confirmation. When finality is interrupted, a dynamically available chain provides partial but useful information about the likely future state. A halted chain provides none.


## The world BFT assumes is not the world Ethereum lives in

Most consensus protocols you've heard of --- [PBFT](https://css.csail.mit.edu/6.824/2014/papers/castro-practicalbft.pdf), [Tendermint](https://arxiv.org/abs/1807.04938), [HotStuff](https://arxiv.org/abs/1803.05069) --- assume a fixed set of validators that are reliably awake. Under that model, safety is provable, but liveness typically fails if too many validators go offline (often around $\ge \frac{1}{3}$). That tradeoff is unavoidable.

Ethereum has [thousands of independently operated nodes](https://www.ethernets.io/?synced=all), and even well-incentivized operators go offline: upgrades, cloud and ISP incidents, hardware failures, misconfigurations, ordinary human error. Designing a protocol that needs "near-perfect participation" for liveness is designing for a world that doesn't exist.

The [sleepy model](https://eprint.iacr.org/2016/918) takes (some aspects of) the real world seriously: honest validators can be awake or asleep, and that can change over time. In this setting, a protocol is *dynamically available* if it remains safe and live as long as a majority of the *currently awake* stake is honest. Sleeping validators are not counted against *any* fault budget --- neither Byzantine nor crash. This matters in practice: real-world outages have [pushed participation down to around 33%](https://eprint.iacr.org/2023/1211.pdf) (Figure 10), a level that would exceed the fault tolerance of any protocol that accounts for offline validators as faulty.

Put differently:

> Ethereum should keep producing a coherent chain as long as most of the stake that is actually awake is honest.

## You cannot avoid the two-layer split

One might ask: why not build a single protocol that is both dynamically available and provides finality? Put differently: why do we need a trailing finality mechanism on top? The answer is that this is impossible.

The [availability-finality dilemma](https://arxiv.org/abs/2009.04987) --- a blockchain-specific form of the CAP theorem --- proves that no single protocol can guarantee both:

- **Liveness under dynamic participation**: the chain continues to grow even as the set of awake validators fluctuates.
- **Safety under network partitions**: once a transaction is confirmed, it cannot be reverted even if the network temporarily splits. 

In other terms, dynamically available protocols must assume synchrony.

BFT protocols achieve partition safety but halt when participation drops. Longest-chain protocols, e.g., Bitcoin's consensus protocol, achieve dynamic availability but offer only probabilistic confirmation --- and must assume synchrony to do so. [No protocol can do both at once](https://decentralizedthoughts.github.io/2020-11-01-ebb-and-flow-protocols-a-resolution-of-the-availability-finality-dilemma/). This is a fundamental limitation.

The architectural implication is direct: any protocol that aims to never halt *and* to provide irreversible finality must have a dynamically available component. The heartbeat layer is not an optimization --- it is a structural necessity imposed by the impossibility result.

## From property to protocol

Saying the heartbeat must be dynamically available still leaves open what protocol to use. The requirement rules out off-the-shelf BFT (which halts under dynamic participation), but it also rules out naive adaptations of LMD-GHOST. While Gasper functions well in practice under varying participation levels, LMD-GHOST cannot be *proven* dynamically available: Neu, Tas, and Tse [demonstrated](https://arxiv.org/abs/2009.04987) adversarial strategies that violate safety and liveness of LMD-GHOST in the synchronous model, and subsequent patches [have not closed the gap](https://ethresear.ch/t/balancing-attack-lmd-edition/11853). A protocol is dynamically available by definition only if it satisfies both safety and liveness in the sleepy model --- the existence of these attacks means LMD-GHOST does not meet this bar.

[Goldfish](https://eprint.iacr.org/2022/1171) was designed to close this gap. It is a propose-and-vote protocol --- structurally closer to BFT than to longest chain --- that achieves dynamic availability with:

- **Constant expected confirmation latency**: the time to confirm does not grow with the target security level. This is the key separation from longest-chain protocols.
- **Reorg resilience**: blocks proposed by honest proposers are guaranteed to remain in the canonical chain. This property, absent in LMD-GHOST, eliminates a class of [attacks](https://arxiv.org/abs/2110.10086) that have plagued Ethereum's current fork-choice rule.
- **Subsampling**: the protocol can run with a randomly selected committee of ~256 validators per slot, keeping per-slot communication $O(1)$ relative to the total validator set.
- **Composability**: Goldfish can serve as the available-chain component in an [ebb-and-flow](https://arxiv.org/abs/2009.04987) protocol, pairing with a finality gadget.


## What this buys in practice: slot times

The current Ethereum slot structure requires aggregating ~30,000 attestations per slot. If Ethereum moves to single-slot epochs, this number rises by default to the full active validator set --- currently around one million. Any future reduction of the 32 ETH deposit minimum would push it even higher. Because these numbers far exceed what a single subnet can propagate, attestations pass through multiple aggregation rounds before reaching the global network. As [Vitalik observes](https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856):

$\text{aggregation time} \approx \log_C(\text{validator count})$

where $C$ is the per-subnet capacity (hundreds to low thousands of signatures), and the aggregation time is measured in network rounds, each taking roughly $\Delta$[^delta]. With the full validator set on the critical path, each slot requires between $3\Delta$ and $4\Delta$.

[^delta]: $\Delta$ denotes the assumed upper bound on network message delivery time between any two honest validators.

A dynamically available protocol with ~256 subsampled validators fits within a single subnet broadcast. No aggregation rounds are needed. This removes the aggregation overhead entirely, leaving only the time for block propagation and committee voting on the critical path.[^goldfish]

[^goldfish]: The precise slot structure depends on the protocol. Goldfish, for example, uses $3\Delta$ slots (proposal, vote buffering, voting) or $4\Delta$ if *fast confirmations* are implemented. 

Finality still involves the full validator set, but it proceeds *in parallel* with the dynamically available component, off the critical path. The two layers do not compete for the same latency budget.

## A near-term benefit: post-quantum readiness and post-quantum heartbeat

The transition to post-quantum cryptography is an [ongoing concern](https://strawmap.org) for [Ethereum](https://ethereum.org/roadmap/future-proofing/). A major obstacle is signature aggregation: Ethereum currently relies on BLS signatures, which can be efficiently and easily aggregated, but no post-quantum signature scheme offers comparable aggregation properties at practical sizes.

A dynamically available heartbeat with a small subsampled committee sidesteps this problem. With ~256 validators per slot, signatures do not need to be aggregated at all --- they can be naively concatenated. Post-quantum signature sizes vary by scheme; with a scheme [at ~3 KB per signature, 256 signatures amount to ~768 KB](https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856). [leanMultisig](https://github.com/leanEthereum/leanMultisig) --- a minimal zkVM targeting XMSS signature aggregation and recursion --- can compress this further: early benchmarks show aggregation of over a thousand signatures with proof sizes in the 300--500 KB range, approaching the cost of naive concatenation. These results currently rely on a conjectured security assumption; provably secure parameters are in progress.

This means a **post-quantum heartbeat** --- a dynamically available protocol running with post-quantum signatures --- could be deployed significantly sooner than a full post-quantum decoupled protocol, which would additionally require post-quantum signature aggregation for the finality layer's full validator set. The heartbeat-finality decoupling makes this incremental deployment path possible: upgrade the heartbeat to post-quantum first, address finality-layer signatures separately as post-quantum aggregation techniques mature.

Without this decoupling, post-quantum migration becomes an all-or-nothing problem: you cannot upgrade Ethereum's signatures until you have a PQ aggregation scheme that scales to the full validator set --- [an active area of research](https://ethresear.ch/t/post-quantum-signature-aggregation-a-folding-approach/23639). The two-layer architecture turns this into two independent problems, one of which (~256 concatenated signatures) is solvable [with existing schemes today](https://eprint.iacr.org/2025/055.pdf).

## What we are building

The target architecture:

1. **Heartbeat**: a dynamically available protocol (Goldfish/[RLMD-GHOST](https://arxiv.org/abs/2302.11326) family) with ~256 randomly sampled validators per slot --- small enough to operate with concatenated post-quantum signatures, enabling a post-quantum heartbeat as an early deployment milestone.
2. **Trailing finality gadget**: a separate mechanism using the full active validator set, finalizing the heartbeat's chain head.

The two layers are fully decoupled. This yields fast slots, flexibility in choosing the finality mechanism, a clean separation during inactivity leaks, and reduced complexity relative to [Gasper](https://arxiv.org/abs/2003.03052).

A detailed treatment of the finality layer will follow in a subsequent post.

-------------------------

maxper | 2026-03-19 12:50:52 UTC | #2

This two layer architecture is neat.

However the properties expected for the heartbeat layer are unclear to me and I don’t understand why dynamic availability is the targeted condition for such protocol to be live and safe: if the heartbeat is expected to just produce an ever growing chain (subject to reordering before being finalized by the upper layer), then there are protocols working even in asynchrony and without assumptions on the proportion of faults. A simple example is to apply a function to the currently received blocks to produce a speculative order.

Depending on the function applied, the protocol can even add more guarantee to the speculative order, for instance that a prefix stabilizes over time. I believe this give people as much information about the future state of the chain as possible, even in the worst conditions ever.

We named this problem *eventual state machine replication* and details can be found in our paper “*Kuznetsov, Perion & Tucci-Piergiovanni. (2025). Wait-free Replicated Data Types and Fair Reconciliation”*.

-------------------------

latifkasuli | 2026-03-20 00:01:31 UTC | #3

The PQ section is the most compelling near-term argument in the post. If the heartbeat runs with ~256 validators and concatenated PQ signatures, then at ~3 KB/signature the data is only ~768 KB, so the heartbeat itself no longer looks like a recursive aggregation transport problem.

The more interesting open question is whether the **finality layer** inherits a PQ transport bottleneck. A quick back-of-the-envelope model suggests maybe not: under a Path A / self-contained-recursion assumption, with ~350 KiB proof objects, 1M validators, a 48s finality budget, and a simple two-layer topology (1024 local aggregates -> 32 regional aggregators -> root), peak per-node ingress stays in the single-digit Mbps range even after deducting illustrative prover latencies. In one representative configuration I get 6.6 Mbps peak ingress (9.8 Mbps with 50% retry overhead).

If that rough envelope is directionally right, then transport may not be the finality-side bottleneck either; proving cost and vote-accounting / bitfield structure may dominate instead.

Looking forward to the follow-up on the finality layer, because that seems like the place where the real PQ systems question now lives.

-------------------------

luca_zanolini | 2026-03-20 02:02:34 UTC | #4

> subject to reordering before being finalized by the upper layer

We do not want that. If synchrony holds, the chain output by the heartbeat is reorg-resilient: honest proposals do not get reorged. This is a concrete security property, it means MEV extraction through reordering of honestly proposed blocks is not possible at the heartbeat layer, which is a strictly stronger guarantee than "a prefix stabilizes over time." In our case, under synchrony, the prefix does not need to stabilise over time: it is always stable. 

I understand you might say "true, but under asynchrony you lose safety guarantees on the heartbeat", but that is precisely why we have a two-layer approach: at most you lose an unfinalized suffix. The finalized prefix remains safe under all network conditions. The difference is that under synchrony (which is the common case) you get the best of all worlds: dynamic availability, reorg resilience, fast confirmation, and optimal fault tolerance for synchronous protocols. You only lose something during network partitions or asynchronous periods, and even then the damage is bounded to the unfinalized suffix. (And even here, we have a solution for that, in case of short periods of asynchrony. You can have a look at the RLMD-GHOST paper, but we will talk about this more in future posts.)

With the approach you describe, you appear to get weaker guarantees under synchrony (no reorg resilience, no fast confirmation with constant latency) in exchange for graceful degradation under asynchrony. But correct me if I'm wrong, I haven't had the time to review the paper you mentioned.

One requirement for us I believe is very important is that the heartbeat keeps producing blocks regardless of the participation rate, as long as a majority of the awake stake is honest. This cannot be achieved in asynchrony: a protocol cannot distinguish between low participation and a network partition, which is precisely why the availability-finality dilemma holds.

-------------------------

maxper | 2026-03-20 13:30:42 UTC | #5

To sum up, a safety property of the heartbeat would be:

[quote="luca_zanolini, post:4, topic:24418"]
honest proposals do not get reorged.

[/quote]

after receiving a “fast confirmation”.

A protocol can then be the classic approach of “one proposer per unit of synchronous time (slot) and the confirmed block for a given slot is the one getting a bigger quorum (votes from a majority) before the next slot”—hence the requirement of a majority of honest stake awake.

That’s more clear, thanks!

Safety would indeed be lost if the network conditions are bad, but is there a way to still keep the unfinalized suffix and not waste these blocks? This could be done by taking into account “old references” accessible from finalized blocks, like “weak edges” in DAG-Rider, at the expense of orphan blocks being potentially reorged.

This raise a follow-up question: is there a plan for a “DAG-based” protocol? DAGs would bring a degree of parallelism for proposers.

[quote="luca_zanolini, post:4, topic:24418"]
With the approach you describe, you appear to get weaker guarantees under synchrony (no reorg resilience, no fast confirmation with constant latency) in exchange for graceful degradation under asynchrony.

[/quote]

If the network is synchronous then all the “conflicting blocks” are received within a round and are reorg resilient (the prefix is always stable) starting from the next round, without using a majority. However, this paper considered a crash fault model so the prefix may not be stable if a byzantine node equivocates (proposes two different blocks), even if the network is synchronous. Preventing equivocation would indeed require a honest majority. The algorithm from the paper is a sort of multiple proposer version, in crash, of the protocol I described higher.

-------------------------

