system | 2026-10-21 15:09:09 UTC | #1

### Agenda

– Clients updates
– Informed diffusion (Csaba)
– Decoupled consensus updates (Sukun)
– 8334 discussions
– "snap" ENR entry discussions

**Meeting Time:** Wednesday, October 21, 2026 at 15:30 UTC (60 minutes)


[GitHub Issue](https://github.com/ethereum/pm/issues/2274)

-------------------------

system | 2026-10-21 18:06:45 UTC | #2

### Meeting Summary:
This meeting focused on client updates and protocol discussions for the Ethereum network. Daniel reported that Lighthouse finally enabled partial messages on mainnet by default on Monday, which should increase usage rates without breaking the network. Chase raised concerns about ENR (Ethereum Node Record) SNAP key implementation across different clients, noting that Geth is the only client publishing an empty array for this field, and requested guidance on whether SNAP should be included in ENR records and how it should be valued. Sukun presented simulation results for decoupled consensus, proposing to separate head votes from finality votes to potentially improve time to finality by 4x, though the current network is close to capacity limits and would benefit from EIP-8334 for bundle attestation implementation. Csaba introduced CCAST (fast and lean broadcast for Ethereum), a combination of networking techniques including segmentation, batch publishing, and azure coding that significantly improves latency and bandwidth efficiency compared to current GossipSub implementation, with formal verification work ongoing to ensure Byzantine resilience.

<details>
<summary>Click to expand detailed summary</summary>

Kamil led a discussion about scheduling PTP calls, noting the current time of 8:30 PM was inconvenient for some participants, particularly those in different time zones including America, Europe, and Central Asia. Chase mentioned having an appointment and limited availability, while another participant suggested moving the calls to an earlier time, especially considering someone's upcoming travel to Australia. The conversation ended with Kamil proposing to create a poll in the Telegram group to decide on timing changes and moving on to client updates, specifically starting with Lighthouse.

Daniel reported that partial messages were finally enabled on mainnet by default on Monday, with no issues reported so far. Csaba mentioned implementing message prioritization in Goalie P2P and preparing slides for presentation at the next occasion. FLCL discussed plans for a light client and asked about the consensus layer plugin, which Daniel explained relates to partial data columns and blob retrieval efficiency improvements.

Chase raised a discussion about the implementation of SNAP keys in ENR records across different Ethereum clients, noting that Geth is the only client publishing an empty array while others do not specify it. He proposed three options for handling SNAP in ENR and requested guidance on the best approach. Kamil agreed to bring the issue to the dev team for further discussion and decision-making to unify client behavior.

Sukun presented a proposal for simulating decoupled consensus, which aims to separate head votes from attestation votes to improve time to finality by 4x. The proposal involves using 64 committees over 64 subnets with 2,500 validators per subnet, compared to the current 500 voters per committee. Sukun explained the test network setup using 500 cloud nodes and described the slot structure, including the staggered voting process and proposed timing for different vote types.

Sukun explained that there was a bug in the voting system where payloads needed to arrive by 6 seconds and votes were due by 9 seconds, clarifying the timing requirements. The team simulated the system with around 300 slots and found it generally worked well, though there was a bug in the aggregate logic that affected propagation speed. Sukun presented data showing the system's current bandwidth usage at approximately 440 M bits per second against available capacity of 25 M bits per second, and outlined plans to implement EIP8334 to bundle attestation votes, which could reduce data usage by nearly half.

Sukun presented simulation results showing improved performance with the implementation of EIP 8334, which reduced attestation traffic and data usage significantly. The results demonstrated that goldfish votes propagated faster by over 20% in the new system, and the total data usage was well within the 25-mbit limit. Sukun also explained the benefits of scheduling three committees in a single subnet, which allows for decoupling of finality and availability chains, though this aspect was not fully detailed in the transcript.

Sukun presented simulation results showing network performance with different publishing scenarios, demonstrating that while current systems can handle the load, implementing topic priority or EIP8334 would improve performance by reducing burst effects and enabling completely decoupled system design. The discussion focused on comparing staggered publishing versus multiple committees approaches, with Sukun emphasizing the need to define specific properties before making design decisions. The team agreed to focus on understanding scaling behavior rather than running simulations at specific large scales, and Anton requested to review Sukun's detailed charts for comparison with his own simulations.

Csaba presented CCAST, a new protocol for fast and lean broadcast on Ethereum that combines techniques from existing research to improve performance over current solutions like GossipSub. The protocol demonstrates significant gains in both latency and bandwidth utilization, achieving sub-700 millisecond performance with only slightly more than twice the bandwidth utilization compared to current methods. Csaba explained that CCAST could be integrated into existing networking stacks like libp2p or implemented as a separate protocol, with potential for future iterations to include formal verification and additional optimizations.

Csaba explained that the current dissemination strategy focuses on sampled and non-sampled diffusion rather than attestation aggregation, which requires a different approach due to its network computation nature. He clarified that while the protocol can be parameterized for various use cases, attestation aggregation would likely require a separate protocol name like ESP2P. Anton asked about Byzantine properties testing, and Csaba confirmed he had tested six different attacker models but acknowledged that formal verification would be needed to fully address potential vulnerabilities, particularly regarding malicious node behavior.
</details>

### Next Steps:
- Kamil: Create a poll in the Telegram group to decide if the PTP call should be moved to an earlier time.
- Daniel: Look at mainnet metrics for partial messages usage and post interesting findings.
- Daniel: Talk about partial messages in the next network call.
- Kamil: Bring up the ENR SNAP key issue with the execution client team to get feedback or a decision on whether SNAP should be in the ENR record and how it should be valued.
- Sukun: Share the slides from the decoupled consensus simulation presentation with the group.
- Sukun: Discuss the decoupled consensus proposal with the CLs personally since they were not on the call.
- Sukun: Fix the bug in the aggregate logic where at least one aggregate per subnet should be forwarded.
- Sukun: Continue iterating on the decoupled consensus design, specifically comparing staggered publishing versus multiple committees and deciding on the desired properties.
- Csaba: Continue testing and exploring the CCAST protocol, including tying it into testbeds or DevNets for comparison with other solutions.
- Csaba: Work on the formal verification of the CCAST protocol, specifically focusing on the peer calling aspect and malicious node behavior.

### Recording Access:
- [Join Recording Session](https://ethereumfoundation.zoom.us/rec/play/Y26Ey9m32eNqcFJFq_GHXzjNnyq-wBkVve6qFV0zGhbxnzR93wzagyB9sPHCSG38WQkwe39_DmolqFbA.gxYzbshwn5rrxKWv?pwd=DAyrkCgo-IMNP4jcOQAAIAAAAJz_VEh_bLFD4fo9d9_9d8v2jkD1U1U_xXewV3o84-4Pv9gkKLTMcSqgxDK6HsgqSDAwMDAwNA)
- [Download Transcript](https://ethereumfoundation.zoom.us/rec/download/mEfWSSYY7h_ngbbsiCFL-dk-jfEHI5t3a9WMKPDD0_mDC4L0rnjvWWcoD1mMFp25UCNKqcPkD9g0ErEp.vatekNQkDNl5iXyn?pwd=DAyrkCgo-IMNP4jcOQAAIAAAAJz_VEh_bLFD4fo9d9_9d8v2jkD1U1U_xXewV3o84-4Pv9gkKLTMcSqgxDK6HsgqSDAwMDAwNA) (Passcode: `KFP&95P.`)
- [Download Chat](https://ethereumfoundation.zoom.us/rec/download/xB94B_8_t4GCe0B3-IxK2jFs4bXkwV3Ee2wQ6YtwHx_YqxdKGqLG49pY7zaOVj4uZfEgPp0EAQCjWJoK.5cPgf1YBZ5demGFg?pwd=DAyrkCgo-IMNP4jcOQAAIAAAAJz_VEh_bLFD4fo9d9_9d8v2jkD1U1U_xXewV3o84-4Pv9gkKLTMcSqgxDK6HsgqSDAwMDAwNA) (Passcode: `KFP&95P.`)
- [Download Audio](https://ethereumfoundation.zoom.us/rec/download/IdLuAXGu-XalkeoOuSJX66l6qZdPdu0zjTFHR6-EtwldAY0P0ey9fFq_442dxikPZ1_zCnBol8QI8yHd.qisqQUYtj7tAPotW?pwd=DAyrkCgo-IMNP4jcOQAAIAAAAJz_VEh_bLFD4fo9d9_9d8v2jkD1U1U_xXewV3o84-4Pv9gkKLTMcSqgxDK6HsgqSDAwMDAwNA) (Passcode: `KFP&95P.`)

-------------------------

system | 2026-10-21 18:07:05 UTC | #3

YouTube recording available: https://youtu.be/iNig7M-Ay8U

-------------------------

fevofuga | 2026-11-18 10:20:55 UTC | #4

Reviving this thread because I want to see how the recent devnet benchmarks turned out for those peer scoring updates. Have any client teams run into unexpected churn or false positives while testing GossipSub tweaks under heavy load? I would love to check out any public dashboards or notes if you tested DoS defenses across different setups.

-------------------------

