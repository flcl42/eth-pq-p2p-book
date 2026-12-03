system | 2026-11-18 14:01:48 UTC | #1

### Agenda

– Clients updates
– Networking specs (Felix)
– XMSS signatures broadcast simulations (Kamil)
– 8411, waggle discussions

**Meeting Time:** Wednesday, November 18, 2026 at 15:30 UTC (60 minutes)


[GitHub Issue](https://github.com/ethereum/pm/issues/2302)

-------------------------

system | 2026-11-18 19:03:31 UTC | #2

### Meeting Summary:
This was the first P2P (Peer-to-Peer) call after DEF CON, where team members provided updates on their ongoing work and discussed networking specifications. Client updates included continued research on Waggle implementation by Joel and the team, with EIP 8411 being implemented in Lighthouse and reviewed for integration with Waggle by Arash from Prism. FLCL reported improvements to libp2p in .NET and interest in EIP 8411-related protocols, while Felix presented a new shared specification repository that unifies execution and consensus layer networking specs, addressing versioning challenges and providing a framework for tracking both current and experimental protocol versions. Bosul demonstrated the WebTX protocol, which allows browsers to connect directly to the Ethereum network for transaction submission using WebTransport and CAIC, with the protocol currently merged and available for testing. Kamil presented simulations exploring bandwidth optimization techniques for attestation message propagation, including reducing mesh sizes and implementing turn-taking approaches to reduce duplicate messages and improve efficiency. The conversation ended with a brief discussion about the status of EIP 8411 implementation and its potential integration with Waggle.

<details>
<summary>Click to expand detailed summary</summary>

The team provided updates on various client implementations and networking developments. Joel and Arash reported ongoing work on EIP 8411 implementation using Waggle, with Arash planning to review Daniel's PR for integration. Felix shared updates on mempool improvements and work on a shared specification repository documenting the ETH P2P stack components. Cayman announced a new networking stack in Zig tailored for Ethereum workloads, while Vlad and Pablo discussed their recent client announcements including Silver and a Bitcoin Chain client for PQ signature experiments. The conversation ended with a discussion about potentially moving the meeting time 5 hours earlier to better accommodate global participants, though some team members expressed concerns about the proposed change.

Felix presented a new demo repository aimed at bringing the consensus layer and execution layer PDP specifications closer together by addressing versioning and structure issues. The proposed repository would include current and legacy versions of specifications, allowing for easier tracking of protocol updates and in-progress specifications. Felix outlined a workflow for introducing new protocol versions through either EIPs or draft files, with plans to integrate additional specifications like Waggle and QUIC transport in the future. The team discussed the importance of getting buy-in from consensus layer developers for the proposed changes and debated the best approach for handling networking specifications within the repository.

Felix and Matthew discussed the challenges of maintaining a complete specification for the networking stack, particularly regarding fork-based versioning and its impact on message types and validation rules. Felix clarified that while fork-based versioning will continue to be used for certain aspects, there is a need to specify networking elements that are independent of forks to achieve greater flexibility, similar to the execution layer. jxs highlighted the importance of clarifying how network changes for CLs are managed and suggested moving specifications into a unified Ethereum ecosystem repo. The group also discussed the current use of libp2p and QUIC, with jxs emphasizing that TCP will not be deprecated due to its ongoing utility and reliability, while Felix expressed interest in exploring QUIC's potential for addressing security concerns like post-quantum threats.

Felix proposed merging the specification repository to gain full control over the libp2p components they currently use, with the intention to gradually migrate away from libp2p over time. The team discussed whether to copy and paste relevant parts of the libp2p spec into their own spec, but concerns were raised about potentially forking the ecosystem unnecessarily. The group agreed to continue this discussion in future P2P calls and on the Discord channel in the Ethereum community, rather than on ACD, with Kamil suggesting a more gradual approach to the proposed changes.

Bosul presented a new software called WebPX that allows browsers to connect to the Ethereum network without using RPC endpoints for transaction submission. The protocol runs on top of WebTransport and CAIC, with new features including certificate hashing for certificate pinning and ID proof verification. The team discussed limitations on browser connections, including a 10-second connection time limit and restrictions on reconnection attempts after sending invalid transactions. Felix clarified that the current implementation focuses on transaction submission rather than chain reading due to security and resource requirements, and noted that testing can be done on mainnet with Geth.

Kamil presented research on optimizing bandwidth usage for signature propagation in peer-to-peer networks, focusing on reducing message duplicates and improving efficiency. He demonstrated that decreasing mesh size and implementing a turn-taking approach based on peer ID hashing could significantly reduce bandwidth usage while maintaining network reliability. Mikel raised concerns about the resilience of these approaches during network disruptions, suggesting the need for additional simulations under more challenging conditions. The discussion also touched on the relevance of EIP-7870 in current network conditions, with Kamil noting that most validators report higher bandwidth throughput than assumed in the EIP.
</details>

### Next Steps:
- ashah: Review the PR opened by Daniel to integrate EIP 8411 with Waggle for Prism.
- FLCL: Check EIP 8411 in detail this week.
- Felix: Share details about the transition to CAIC on the EL.
- Felix: Post the plan for the transition to post-quantum ENRs and Discovery Version 5 in the Discord in the next few days.
- Kamil: Update the meeting invite to move the call approximately 5 hours earlier.
- Felix: Share the demo repository for the new networking specs repository in the Discord/Etherendia channel.
- Kamil: Discuss the new networking specs repository and the proposed workflow for drafts/EIPs in the Discord channel.
- Bosul: Add instructions on how to find the ENR to the WebTX implementation/documentation.
- Bosul: Experiment with how PQTLS can be used with the WebTX protocol.
- Kamil: Run simulations to explore the resilience of GossipSub and Waggle under network churn and other non-ideal conditions.
- Kamil: Run simulations for the proposed duplicate reduction strategy using EIP 770-like assumptions.
- CL developers: Review the Lighthouse implementation of EIP 8411 using Waggle to assess implementation complexity.

### Recording Access:
- [Join Recording Session](https://ethereumfoundation.zoom.us/rec/play/Zo95lhcTH2FW9uKyhQxWFqomUuLdDpamnZSPIyNcs6G25Zdx_P9uUo7fJoRFLWsn-9OoqimOx9J7bU3X.jD-pqM9AShYuYlZU?pwd=DBmSIi8rl-ECQUCC-gAAIAAAACGHi8WVwkLSaGaLmCkQZAm3ZXbHNBWIUYAREJmIgvhjubnKxcYq-UbRPJUX91vqITAwMDAwNA)
- [Download Transcript](https://ethereumfoundation.zoom.us/rec/download/4BjvRliEzGkAIQ90GNN9WODMcdhr8fGhyK7EQeeul6aHIzWJOco96e9eZa23IAY4E7-I0HGE9_KIWfA0.MHzfhLxBA0SY9ZQ4?pwd=DBmSIi8rl-ECQUCC-gAAIAAAACGHi8WVwkLSaGaLmCkQZAm3ZXbHNBWIUYAREJmIgvhjubnKxcYq-UbRPJUX91vqITAwMDAwNA) (Passcode: `T$@4zyTk`)
- [Download Chat](https://ethereumfoundation.zoom.us/rec/download/MyJCW4PcuxqiG07nVa0lzUmhYOc0ZrSEtlcGDKIE-IU7qaxUzFmbonBoe4vBZDxGlclz48qW80sfDGxE.B-SiYX93TZGEFcsU?pwd=DBmSIi8rl-ECQUCC-gAAIAAAACGHi8WVwkLSaGaLmCkQZAm3ZXbHNBWIUYAREJmIgvhjubnKxcYq-UbRPJUX91vqITAwMDAwNA) (Passcode: `T$@4zyTk`)
- [Download Audio](https://ethereumfoundation.zoom.us/rec/download/YpnWKOwqogcyoNuvj0O_DnQCe7lBNZ-VeuKpwnWs9eFwEWI8FqOCpuzldQWRX9mPU3DHhR2AILZXwJw.H-RvJBLFP31TKDPh?pwd=DBmSIi8rl-ECQUCC-gAAIAAAACGHi8WVwkLSaGaLmCkQZAm3ZXbHNBWIUYAREJmIgvhjubnKxcYq-UbRPJUX91vqITAwMDAwNA) (Passcode: `T$@4zyTk`)

-------------------------

system | 2026-11-18 19:03:52 UTC | #3

YouTube recording available: https://youtu.be/0igAIWi840o

-------------------------

