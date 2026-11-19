# #EIP-8025_-_initial_sourcing_of_proofs

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**ladidan** 07:48
<@688748669268132001> asks

> I'm integrating EthProofs into Lighthouse as part of EIP-8025 (Optional Execution Proofs). Initially I would like to use EthProofs as middleware to source proofs into the p2p network. The current API does not offer any type of feed and polling yields proofs too late (minutes after block). At least from the teams achieving real time proving I would need some way to access that proof binary with the least latency possible

cc: <@402080271563751435> <@824439091004309535>

**dapplion** 07:51
In chats with Zisk team for them to seed p2p directly, but would be great for ethproofs to participate as well and offer an alternative for proving teams that do not want to run a proof seeder (yet), which requires an active validator as of today

**fbwoolf** 12:42
We did a demo for this at Devconnect, so there is an api exposed to download proofs.

**fbwoolf** 12:46
https://github.com/kevaundray/lighthouse/pull/17


### 2026-10-06

**dapplion** 07:40
I tested what you expose in ethproofs and the proofs come very late. Do you have internal metrics and how timely do zk teams submit their proofs?

**fbwoolf** 11:58
There will always be latency issues with Ethproofs bc of the upload/download time. The demo was just ok with them being late.


### 2026-10-07

**dapplion** 14:43
I am happy to collaborate on making ethproofs capable of serving proofs instantly

**fbwoolf** 16:03
For sure, please feel free to put up a PR when you can or open an issue. It is an open-source project! cc <@293496799854067712>

**_pablop** 19:29
hey <@688748669268132001> thanks for offering to help. Curious to know how you're thinking about doing this. Something like a websocket feed or webhooks? what latency are you aiming for?


### 2026-10-08

**taulepton_** 19:54
The zkEVM team is working on deployment of a prover on sepolia and will gossip directly over p2p

