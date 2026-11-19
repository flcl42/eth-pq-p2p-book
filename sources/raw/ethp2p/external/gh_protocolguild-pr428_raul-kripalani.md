# protocolguild/documentation PR #428: Add Raúl Kripalani from EF P2P team
created 2025-10-02T16:50:11Z merged 2025-10-10T08:34:16Z

Name: Raúl Kripalani
Team: P2P Network Team
Start time: 2025-04
Weight: 1

Eligibility: Raul has joined the EF P2P Network team in April, 2025. He is the team lead of the p2p network team at the EF. He contributed on a lot of things as you can see in the list below, especially on the leadership tasks.

cc: @ralexstokes

List of some of his contributions are as follows:

#### Data availability

- [DAS vision and roadmap](https://blog.ethereum.org/2025/08/22/protocol-update-002)
- (Co-)driving PeerDAS v1.x and PeerDAS v2 projects.
- [EIP-7892: Blob Parameter Only forks](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7892.md)
- [engine_getBlobsV3 to enable cell-level reconciliation](https://github.com/ethereum/execution-apis/pull/674), paused until Gossipsub partial messages is introduced.
- [PeerDAS hardening and edge case analysis](https://www.notion.so/efdn/Fusaka-PeerDAS-Hardening-230d989555418086be04e0127b2b8a11)
- Sparse blobpool design and prototyping, rooted in the early [cell staging sketch](https://efdn.notion.site/Cell-staging-sparse-blobpool-200d989555418022b42ef9f4ad36745d) (now deprecated). Upcoming EIP + post.
- Gossipsub partial messages design with @marcopolo.
- DAS tooling work, e.g. eth-das-guardian, upcoming dasmon (continuous custody monitor), column checkpointing, bandwidth estimation.

#### L1 broadcast work

- [Analyzing and driving next steps for erasure-coded broadcast](https://ethresear.ch/t/faster-block-blob-propagation-in-ethereum/21370/55?u=raulk) => framework and benchmarks in progress :rocket:
- [Attestation propagation analysis and optimizations](https://www.notion.so/efdn/Attestation-propagation-networking-perspective-247d9895554180d2991fd8602d5bb472)
- Go Gossipsub performance engineering

#### General

- Leading the p2p networking team @ Ethereum Foundation.
- [p2p networking roadmap](https://docs.google.com/presentation/d/1Ek38ZSiKMCZtBDl9RQrO28BhKwDnLfGaox3pHXG7phU)
- Coordinating with client teams around networking stack upgrades (e.g. QUIC, TLS v1.3, early muxer negotiation, etc.)
- Running weekly P2P Networking Collaborators call (invite-only for now, but several PG members attend).
- Setting up and organizing go-minp2p (a minimal libp2p-compatible networking library for Ethereum).
- [Improving our metrics and telemetry](https://hackmd.io/vj4bnI21SpOiqT8v4NhpOw) (in collaboration with EthPandaOps)
- [Turbine and Alpenglow analysis](https://docs.google.com/presentation/d/1wPXwxtMtACPUdkLoGPcM9mSrZj5j4KIs0NJ-WVSUDRM/edit)

#### Future

- Starting early R&D for ethp2p: the next-gen networking stack purpose-built for Ethereum.
