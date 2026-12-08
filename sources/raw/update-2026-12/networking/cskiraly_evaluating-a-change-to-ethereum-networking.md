# Evaluating a change to Ethereum networking

*Csaba Kiraly · draft v02*

> *These are my own views, and the note is opinionated. It is a proposal, not a standard: reaching a common one needs further iteration with the people who run and use these studies.*

Gossip, broadcast, sampling, the mempool and discovery **decide how fast data reaches every node** and what each node pays to pass it on. These protocols **underpin consensus and largely determine the system's safety and liveness in practice**, even under theoretical consensus guarantees. One wrong choice can let a DoS attack block liveness. Another can make large reorgs cheap to trigger. Consensus models often abstract away these details.

Evidence for a networking change has to account for mainnet's scale, its nodes diversity and distribution, and attackers. This note compares methods and explains when to use each. Not all the examples are mine, some of them come from the collaborative work in P2P networking and PQ-CL calls of 2026 and from published studies.

**TL;DR**

- Could it work? How does it perform in the happy case? How robust is it? Answer in that order. A decision made before robustness is quantified is greedy. It need not yield an optimal or even a good solution.
- Simulation covers scale and the parameter space. Small devnets check the simulation. Match results at the devnet's size, extrapolate in simulation, and reserve a large devnet for the final design.
- Fixed, named scenarios build confidence by enabling cross-checks. Test in isolation, in traffic context, under mainnet-like conditions, at the declared minimum requirements (EIP-7870), under stress and against attackers.
- Derive pass criteria from consensus. What is the probability that the slot gets what it needs in time? How many nodes must an attacker take down to break each criterion?
- Cross-check every result once using two simulators, two implementations, or a simulator and a devnet.
- Charge CPU. A clean-machine benchmark gives a best case. Budget with headroom.

## What to do

Research comes first and continues throughout. Simulate today's protocol to understand it and see where its time goes. Use mainnet measurements as inputs. Try many candidate mechanisms, drop most, and build the simulator and scenarios along the way. Findings can change the mechanism. In [Informed Diffusion, measured](https://notes.ethereum.org/@cskiraly/informed-diffusion-measured), §4, an attack on a push rule led to a design change.

Make runs reproducible at least statistically, label exploratory results, and record why each candidate was dropped. Dropping a candidate or choosing a starting point is provisional until a gate confirms the decision. Recording the reason lets the decision be reopened.

Each gate states what evidence a claim needs whenever it is made. The linked sections explain why.

**"It could work"**

- [ ] Specify a runnable mechanism. State what a node sends, to whom, when, and how it handles what it receives ([From ideas to methods](#From-ideas-to-methods)).
- [ ] Do the napkin math. Compare bytes per node with uplink capacity and hops with the deadline. State the bound ([The questions](#The-questions-in-order)).

**"It beats today's protocol"**

- [ ] Fix the scenario set, metrics and pass criteria before the confirming runs. Record the set's version ([Key scenarios](#Key-scenarios), [Metrics and pass criteria](#Metrics-and-pass-criteria)).
- [ ] Run every scenario against today's protocol and the bound. Report the spread across seeds ([Reporting](#Reporting)).
- [ ] Charge CPU using benchmarks that report threads, load and spread ([Charging CPU](#Charging-CPU)).
- [ ] Cross-check once with a second simulator or implementation ([Cross-checking simulators](#Cross-checking-simulators)).

**"It is robust"**

- [ ] Run stress and adversarial scenarios to the breaking point. Bound the worst case or verify the rules formally. For each pass criterion, report how many nodes an attacker must DoS to break it ([Robustness before the decision](#Robustness-before-the-decision)).

**"It is worse than another candidate"**

- [ ] As for the two preceding claims, cover robustness and the happy case on the fixed set, with one cross-check. Rankings flip. In a second simulator, the slowest segmented variant became one of the fastest. On the same parameter combinations, the whole message ran up to 36 % faster. The order of a node's uplink queue explains the whole message's gap and about half the variant's gain ([EIP-8411 cross-check, §3–4](https://notes.ethereum.org/@cskiraly/EIP-8411-shadow-cross-check)). Implementation differences confound comparisons too.

**"It is ready for a devnet"**

- [ ] Establish that the candidate could work, beats today's protocol and is robust. Write down what the devnet is to show ([From ideas to methods](#From-ideas-to-methods)).
- [ ] Mark starting parameters as provisional. They tend to stay ([From ideas to methods](#From-ideas-to-methods)).

**"It holds on real clients"**

- [ ] Run today's protocol as the baseline on the same nodes. Shape the links, mix in weak nodes and use one measurement spec on every node ([Devnets for comparing protocols](#Devnets-for-comparing-protocols)).
- [ ] Run the simulator with the devnet's setup and size. If results differ, find the cause and explain the mismatch ([Calibrating](#Calibrating-the-simulation-against-a-devnet)).

**"It is ready to propose for a fork"**

- [ ] Meet the pass criteria at the declared minimum requirements ([Key scenarios](#Key-scenarios)).
- [ ] Report every scenario on the same metrics. Include versions, measured and assumed inputs, and a snapshot that reproduces the results ([Reporting](#Reporting)).

**"It is ready to schedule"** requires an end-to-end check of the final design on a large devnet. **After the fork,** measure mainnet against the prediction and feed the measurements back into research ([Methods](#Methods-and-why-not-large-devnets-for-everything)).

## The questions, in order

1. **Could it work at all?** Compare the bytes each node must send with its uplink capacity and the hops with the deadline. Does the protocol always complete? Establish the bound, the best any protocol could do on these links.
2. **How does it perform in the happy case?** Measure time until a relevant share of nodes (e.g. 99 %) holds the message, bytes per node, peak load on the source's uplink and CPU per message. Compare each with today's protocol and the bound.
3. **How robust is it?** Test loss, churn, slow and distant nodes, and partitions. Test a withholding source, nodes that drop, delay or corrupt messages, spam and eclipse attacks. The protocol should degrade gracefully and at worst be no slower than today's protocol.

Unfortunately, most published results answer only the second question. Section 6 of [Informed Diffusion, measured](https://notes.ethereum.org/@cskiraly/informed-diffusion-measured) tests one protocol with uplinks down to 10 Mbps, with loss, and with five kinds of withholders at shares up to half the network. Section 4 shows the attack a push rule allows and the safer form adopted in response. Behaviour under pressure matters because a system without feedback is prone to congestion collapse ([Elastic Ethereum](https://ethresear.ch/t/elastic-ethereum/26236)).

## Methods, and why not large devnets for everything

Choose the least costly method that can answer the question.

![Figure 1: the ways to study a protocol, from the analytic model to mainnet](https://notes.ethereum.org/_uploads/BkhqrrexQe.png)

*Figure 1. Up the staircase, more of the system is real. Down it, the experimenter can control and repeat more. No method has both. Adapted from slide 6 of my talk *Transforming Kademlia code to large-scale DAS simulation* at [KademliaCon 2023](https://hackmd.io/@matt/kadcon2023), where the emulation step was the Nimbus discv5 DHT run over a simulated network.*

| | Analysis | Simulation | Emulation | Devnet | Testnet | Mainnet |
| --- | --- | --- | --- | --- | --- | --- |
| **What is real** | the assumptions | the protocol's logic | the implementation | clients, OS, kernel stack | also other people's nodes and the Internet | everything, including value at stake |
| **Nodes** | a model | any mix from measured distributions | any mix that fits in memory | uniform cloud machines, many validators per host | real, mostly unlike mainnet's | mainnet's, seen from a few vantage points |
| **Bandwidth, latency** | parameters | modelled rates, queues and latency matrix | modelled | datacentre or shaped | real, with a different mix from mainnet | real |
| **CPU** | a modelled cost, if any | absent or a calibrated delay | real computation takes no virtual time | real if each node has its own cores | real | real |
| **Scale** | any | thousands of nodes and the scaling law | hundreds to thousands of nodes | up to about a thousand nodes for hours or days | the testnet's | the network |
| **Parameter space** | all of it in closed form | sweeps, with designs paired on the same seeds | tens to hundreds of parameter combinations | a few points | one point per fork | natural variation and staged steps |
| **Attackers** | the worst case | any fraction and placement | any, through real code paths | a modified client for each | none on purpose | only as attacks happen |
| **Repeatability** | exact | exact per seed | topology repeats per seed, timing varies | one wall-clock sample per run | none | none |
| **A result can claim** | a bound and why it holds | how designs rank under the model | the code does what the model assumed | that clients interoperate, what a node pays and whether the simulation holds | the releases and operators are ready | what happens today and after the fork |

Here, *emulation* runs real code on a simulated network. The term also covers network emulation, where real hosts or containers run in wall-clock time. Software or a commercial emulator device imposes a link's rate, delay and loss on their traffic. Examples include `tc`/`netem`, Mininet and, on Kurtosis, [ethereum-kurtosis-tc](https://github.com/cskiraly/ethereum-kurtosis-tc) and [Disruptoor](https://github.com/ethpandaops/disruptoor). This note calls that a devnet with shaped links.

Each step up costs more per experiment and per change. Simulations take CPU time and devnets tie up machines for hours of wall-clock time. A testnet fork needs a release from every client team. Mainnet needs a hard fork.

- **Cost limits a devnet's size and lifetime.** Cost limited the planned run of a 1,000-node non-finality devnet to a day or a day and a half. The pq-devnet-2 estimate was about $40,000 a month. Loading post-quantum validator keys capped the validator count while cloud budget was still available.
- **Devnets of any size lack mainnet's home nodes, datacentre distribution and bottlenecks.** Testnets lack them too. With nothing at stake, timing games are unlikely there.
- **A simulation gains credibility** through calibration against a small devnet ([below](#Calibrating-the-simulation-against-a-devnet)), cross-checks against a second simulator ([below](#Cross-checking-simulators)), and a scaling law. Understanding how behaviour scales from 1,000 to 2,000 nodes leaves no surprise at 10,000.
- **A large devnet checks the final design end to end with real clients.** Choose the design beforehand. PQ-CL call participants argued for a devnet of at least 1,000 nodes to test viability.
- **Mainnet measurements feed the simulation.** After the fork, compare new measurements with its prediction. Blob parameters were raised in steps, each measured before the next.

## From ideas to methods

Some questions need only a byte count. Start with napkin math or more complex analysis.

- Define a runnable mechanism for each idea. Specify what a node sends, to whom, when, and how it handles what it receives.
- Use a bound and a timing budget for feasibility. Check completion on small instances with model checking. Use simulation for the happy case and parameter sweeps. Use emulation, then a devnet, for what the model leaves out.
- Add mechanisms one at a time and compare each step with the previous one. Run competing designs in the same simulator on the same links.
- Account for testing costs. Keeping today's protocol leaves less to test.
- Before starting a devnet, state what it is to show. Starting parameters tend to stay. For example, devnets started with four aggregators without measurements to support that choice.

## Key scenarios

Fix the scenario set before seeing results.

| Scenario | What it shows | Example |
| --- | --- | --- |
| In isolation | the protocol alone, for comparing designs | [SEACAST, §3](https://notes.ethereum.org/@cskiraly/seacast) |
| In traffic context | contention with the slot's other traffic and whether priority or pacing is needed | 22 MB in 4 s uses about all of a node's bandwidth |
| Mainnet-like | measured links, latencies, peers and home/datacentre share, including a home source | the home uplink available after other duties |
| At the declared minimum requirements | every node at EIP-7870's figures, testing Ethereum as a protocol independently of mainnet's deployed mix | every node on a 50 Mbit/s uplink. Include nodes at EIP-7870's figures in every comparison |
| Stress | thinner uplinks, larger payloads, and many large aggregates at once, e.g. 32 to 64 of 200 kB each. A missed slot with every message at the deadline. A full slot with CPU contention | uplinks down to 10 Mbps, payloads to 2 MiB ([Informed Diffusion, measured, §6](https://notes.ethereum.org/@cskiraly/informed-diffusion-measured)) |
| Adversarial | a growing fraction of attackers up to the breaking point, with random and targeted placement | the catalog's adversarial scenarios (Appendix) |

- Poor results at the declared minimum requirements are grounds to change them openly. Raising them requires numbers showing that the goal fails at the current requirements.
- Report every scenario on the same metrics and version the set (Appendix). The shared Kurtosis configurations of *From idea to mainnet* form the devnet half of the set.

## Metrics and pass criteria

Express pass criteria as probabilities derived from consensus properties.

- **Time for the message to reach a chosen share of nodes** (e.g. 99 %). Use the same quantile in every scenario. The mean cannot replace it.
- **Bytes per node and duplicates per message.**
- **Peak load on the source's uplink.**
- **CPU in core time.** A slot fraction misses the hardware question. For example, assess 162 ms of recovery on minimum hardware.
- **Elasticity.** Under a bandwidth limit, delay may grow but bytes must not explode.
- **Spill-over.** Trouble in one slot must not overflow into the next. Run several slots and show recovery.

For decoupled consensus, proposed criteria cover progress and fairness. Do enough attestations arrive in time to move on? With one honest aggregator, is every on-time attestation included? For each criterion, report how many nodes an attacker must DoS to break it. When several designs pass, first write down the properties that determine the choice. Consider latency, bandwidth, tolerance to Sybils, DoS and slow nodes, and implementation complexity.

## Calibrating the simulation against a devnet

1. Calibrate at sizes both can reach, such as 100, 200 and 300 nodes.
2. Give the simulator the devnet's node count, shaped links, inter-region latencies, validators per node, protocol version and parameters.
3. Fix the metrics before either runs.
4. Compare distributions over seeds and repeated runs. Single numbers are insufficient.
5. If results match, extrapolate in simulation only. If they differ, the mismatch is the finding. Find its cause with the cheaper method.

Matching a small devnet proves more than matching mainnet numbers. The simulation then tells as much about mainnet as that devnet setup would at scale.

Scaling down to fewer subnets with as many validators per subnet preserves per-node load and message rates. It loses traffic such as aggregation across many subnets. Scaling down is easy. Interpreting the results is hard.

## Cross-checking simulators

Cross-check each result once.

| Check | Example |
| --- | --- |
| Run the same parameter combinations in a second simulator | The slowest segmented variant became one of the fastest. The whole message ran up to 36 % faster. Uplink queue order explains the whole message's gap and part of the variant's gain ([EIP-8411 cross-check, §3–4](https://notes.ethereum.org/@cskiraly/EIP-8411-shadow-cross-check)). Elsewhere, changing the queue moved today's gossipsub result by 21 % without changing the ranking ([SEACAST, §3](https://notes.ethereum.org/@cskiraly/seacast)) |
| Check simulator primitives against a reference | A large transfer and small-network gossip matched Shadow to about 1 % |
| Compare two implementations of the same protocol | JVM and Rust gossipsub differ in ways that matter. Implementation differences confounded a comparison |
| Share specs and a scenario document across all simulators | Without specs, a comparison can match designs by name only |
| Publish results with a versioned snapshot that reproduces them | Exact reproduction up to statistical variance |

## Charging CPU

- Computation takes no time in a virtual-time simulator. Clients can sleep for a configured interval at heavy operations such as signature aggregation. This can also simulate a target speed before the code reaches it.
- Base those intervals on benchmarks run beside a busy execution layer. State its load, the thread count and core split, and the spread across runs. One benchmark reported ±29.8 %. Use only instructions validators have. That permits AVX2 and rules out AVX-512.
- A benchmark is a best case. Production nodes run many duties in a less clean environment. Leave headroom and avoid basing the protocol budget on tuned core allocations.

## Devnets for comparing protocols

- Run today's protocol first, with the same nodes, validators and features as the candidate.
- Run both stacks at once and expose arrival times, or relaunch the same nodes with each stack.
- Rotate committee geometries every eight epochs to get several data points from one devnet ([consensus-specs #5879](https://github.com/ethereum/consensus-specs/pull/5879)).
- Use a permissioned deposit contract to keep a control set.
- Use one measurement spec on every node. A few sentries are insufficient ([ethDreamer/pq-measurement-spec](https://github.com/ethDreamer/pq-measurement-spec)).
- Mix in weak nodes, including those with fewer cores or capped links, and nodes at home.
- Run single-client Kurtosis tests before a shared devnet.

## Robustness before the decision

- Verify the rules formally. Passing 10 or 20 runs against an attacker of the experimenter's design gives little evidence that no attack exists.
- Delay is failure. An attacker can cause it without dropping messages or sending spam.
- A node can follow the wire protocol and still cause harm by behaving differently from the clients.
- Compare an attacker's cost with its gain. Excluding a misbehaving node's own attestation can be a small penalty relative to the attack's effect.
- Account for Sybils. A "best message" rule invites a stream of slightly better messages or many identities.

## Reporting

- Report the same metrics for every scenario in the set fixed in advance.
- Give the spread across seeds and runs.
- Record the scenario set and simulator versions, client commits, and any devnet's network and machine configuration. An unshaped cloud devnet can hide optimisations that act through latency, such as IDONTWANT.
- Identify measured and assumed inputs. For each measurement, give the method and source.
- Describe attacker behaviour. Names such as "withholder" and "malicious" refer to different behaviours across studies.
- Give the attacker's share and specify whether it counts nodes, connections or stake.

## Appendix: the scenario catalog

*TODO. I'm building the catalog and reviewing it: the scenarios published studies run, a common set proposed for every change, and those no study runs yet, such as churn, partitions, mixed clients, partial adoption, and attacks on discovery and on DAS custody and sampling.*