# #l1-zkevm-protocol

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-12-18

**trent_vanepps** 14:17
cc. <@427491045308235776>

**kevaundray** 14:18
cc <@944007601400741989>  and <@466102668138512394> can move the zkboost conversations to here

Also cc <@902806914252021830> and <@510413979080720385> can move the nimbus-EL discussions here, along with CL discussions

**kevaundray** 14:19
link to zkboost thread for reference: https://discord.com/channels/595666850260713488/1448035580809183242/1450865225397178519

link to nimbus-EL thread for reference: https://discord.com/channels/595666850260713488/1446186281544716418/1451010703157760136


### 2025-12-19

**developeruche** 08:53
Hey <@466102668138512394>, please could you review this PR? 

https://github.com/eth-act/zkboost/pull/14

**jsign** 21:42
Sharing two docs to kick off conversations around the EL guest program—especially on specs and potential standardization (prob suggest reading in this order):
- [Minimal execution witness format](https://hackmd.io/@jsign/zkvm-eth-minimal-execution-witness)
- [Guest program API standardization exploration](https://hackmd.io/@jsign/zkvm-eth-guest-program-api-standarization)
Comments in the docs are very welcome—especially from folks working on specs or core EL guest program development.


### 2026-01-04

**junsong_eth** 12:07
Hey all, I'd like to inform that we achieved all tasks in the [initial TODO list](https://hackmd.io/@junsong/SyKN0UFZZg) in Prysm. 

Working branch with <@944007601400741989>:

https://github.com/developeruche/prysm/tree/poc/optional-proofs

There are several ethereum-package scripts here that work well, including interop test with Lighthouse (<@427491045308235776> 's implementation)

**kevaundray** 12:56
Cross posting for visibility https://discord.com/channels/595666850260713488/874767108809031740/1457355922027315315 from <@402080271563751435>


### 2026-01-05

**kevaundray** 09:03
<@543071464212004864> for testing in Kurtosis, could we use https://github.com/ethpandaops/dummy-el ?

This is for zk attester nodes that do not require an el (but we still want to satisfy the 1 cl to 1 el rule in kurtosis) 

Cc <@402080271563751435> and <@944007601400741989> for visibility

**junsong_eth** 09:39
Sounds nice. I've been building a local `dummy_el` image in my local environment while testing with [Kurtosis](https://github.com/developeruche/prysm/tree/poc/optional-proofs/kurtosis#running-scripts-with-local-images). It's nice to have a common image for testing. I'll update my custom scripts to use `ethpandaops/dummy-el`. Thanks!

**kevaundray** 22:23
CL optional proof branches


### 2026-01-08

**kevaundray** 15:50
zkboost in Kurtosis

**kevaundray** 17:20
Payload consistency check

**kevaundray** 18:38
Block hash vs block header

**kevaundray** 22:16
EL guest program branches


### 2026-01-12

**kevaundray** 12:09
Consistent API between consensus specs and execution specs

**kevaundray** 21:09
Gossiping optional proofs


### 2026-01-13

**qu0b** 14:31
<@774033563732541451> have you figured out why there is such a performance drop when going from 3 GPUs to 8 GPUS with zisk?


### 2026-01-14

**developeruche** 13:59
Reproducible EL guest program elf compilation using a Dockerfile


### 2026-01-15

**taulepton_** 14:34
What is the status of this - https://eips.ethereum.org/EIPS/eip-7864 ?  cc: <@774033563732541451> <@427491045308235776>

**kevaundray** 15:17
Binar tree status

**kevaundray** 16:23
BALs and zkEVMs

**codygunton** 18:46
I just inaugurated our new ZKVM verifier specs repo with an issue recording an observation for my first attempt at making specs of the PCS verifier in pil2-proofman. Will share more on that project once it's in a better place, but for now, here's the issue for those who might be interested https://github.com/eth-act/zkvm-verifier-specs/issues/1


### 2026-01-16

**jsign** 13:41
hey, I wanted to share a PR just opened: https://github.com/eth-act/ere-guests/pull/7
It implements EIP-8025 current expectations for guest programs. For now, ere-guests supports Reth and Ethrex, but the important part is the guest api -- so sharing since might be useful for other ELs to skim the code a bit. I also wrote a long-ish PR description that can help get 80% of what is important without reading the code.


### 2026-01-20

**kevaundray** 22:06
engine_newPayloadWithWitness


### 2026-01-22

**oghma48** 14:48
Hi!
I’m trying to run https://github.com/eth-act/zkevm-benchmark-workload using the exact same block set as the proving runs here: https://eth-act.github.io/zkevm-benchmark-runs/benchmarks/?mode=proving.

The rpc provider that I'm using doesn’t expose `debug_executionWitnessByBlockHash`. Do you already have those blocks saved somewhere and can share them? (if possible I would avoid to spin up a reth node)

**kevaundray** 15:48
Zilkworm (C++) readiness


### 2026-01-23

**manunlp** 08:44
With EIP-8025, will beacon nodes with staking duties be allowed to be stateless nodes?
(for attestations, sync committee and block proposals)

Currently, when proposing a block, a node opting-in for external block building (MEV) also builds a local block, and uses this local block if it is more lucrative than the one corresponding to the best bid offered by relays.

When proposing a block, a stateteless node won't be able to build block locally then.

**kevaundray** 11:33
MEV boost and stateless

**manunlp** 12:32
CL ENR/Metadata optional proof advertisement

**jtraglia** 13:08
Prover whitelist

**jsign** 19:22
hey, I want to share some deep-dive into the sparse MPT implementation created by OpenVM (Axiom). Doing some benchmarks, they impl makes block proving ~16% faster than using the Risc0 optimized sparse-MPT implementation (which was already 20% faster than the stock Reth sparse-MPT). To be fair, Risc0 impl uses the current debug_executionWitness while OpenVM redesigned the guest input to allow these further improvements.
There are many cool tricks that I thought were worth explaining in more detail if someone is interested in knowing more about them: https://hackmd.io/@jsign/ethereum-zkvm-openvm-guest-input-and-optimized-mpt


### 2026-01-25

**kevaundray** 00:27
Default to execution engine _and_ proof engine


### 2026-01-26

**developeruche** 07:59
Zilkworm guest program integration

**kevaundray** 12:13
8025 for H*

**ladidan** 17:14
sharing for visibility and request for feedback https://ethereum-magicians.org/t/l1-zkevm-roadmap-2026-integrating-zkevm-proofs-into-ethereums-core-protocol/27595

**codygunton** 19:29
Guest program readiness metrics

**codygunton** 19:52
Guest program readiness metrics


### 2026-01-28

**taulepton_** 09:58
Stateful Proof Engine

**kevaundray** 12:22
Block in Blobs


### 2026-01-30

**catwith1hat** 09:35
Is that the right channel to ask questions about the current state of experimental semi-deployable code? I am trying zklighthouse (https://github.com/ethproofs/lighthouse branch ethproofs/zkattester-demo) to follow the proof stream, but the verifier panics and the gossip seems to fail after awhile. The branch seems like it hit EOL (no more commits), and I am not sure where to find more recent code. I need the proof stream for some of my private experiments. Please redirect me if there is a better venue for those questions.

**taulepton_** 10:32
Maybe this can help - https://discord.com/channels/595666850260713488/1457344719876260084/1466552452340777000

**fbwoolf** 13:00
I have a fix for the proof gen node. I need to restart it today and test it.

**catwith1hat** 17:05
I have a fix for the proof gen node. I


### 2026-01-31

**kevaundray** 17:15
Lighthouse DA checker changes for gloas and optional proofs implications


### 2026-02-01

**0xrubo** 21:47
<@427491045308235776> are there any plans to have a standardized api for precompiles across various zkvms? so exec clients call the same things regardless of the zkvm. does it make sense?

**kevaundray** 21:51
Encoding execution payload efficiently into blobs


### 2026-02-02

**kevaundray** 21:33
BiB: Adding payload blob count to ExecutionPayload


### 2026-02-04

**kevaundray** 00:14
BiB: Inflating blob gas price

**manunlp** 17:27
In the previous version of ⁨⁨`process_execution_payload`⁩⁩, then node had a different behavior if it was stateless (it only needed to verify the proof), or stateful (it needed to execution the payload).
Execution proofs were indeed *optional*.
However, with the current version of [process_execution_payload](https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/beacon-chain.md#modified-process_execution_payload), both the execution (via the execution engine) and the verification (via the proof engine) are mandatory. Why this choice?

My understanding was a stateless "light" node would only have to verify proofs (which is cheap) and not execute the execution block at all.

**manunlp** 17:34
Also, is the endgame goal for the proof engine **on the verification side** to be a library (like the C-KZG library) with the ⁨`verify_new_payload_request_header`⁩ that is called by the beacon node? (So a stateless node will only need to run single binary - a beacon client - whereas today it needs to run a beacon client and an execution client)?

Or will the proof engine **on the verification side** remain a different binary to run? (So a stateless node will ne to run two binaries: a beacon client and a proof engine)?

**kevaundray** 19:13
proof engine(verifier): end goal

**kevaundray** 19:17
`process_execution_payload` behaviour


### 2026-02-05

**manunlp** 14:12
Thinking about it while listening at ACDC talking about partial cells (⁨`getBlobsV3`⁩).
A stateless node (if no EL - gossiping blobs - running) won't benefit of ⁨`engine_getBlobsVx`⁩ API, and DA will have to rely only on sidecars gossiped via the CL P2P network.

**kevaundray** 14:52
Stateless + DA sampling


### 2026-02-06

**kevaundray** 12:20
BiB: Toni's transaction cell encoding idea


### 2026-02-10

**manunlp** 11:30
What's the final status about whitelisting (optional) provers?
https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/prover.md#constructing-signedexecutionproof

Is now the prover pubkey one of the validator pubkeys the prover controls?

**kevaundray** 12:17
whitelisting provers

**kevaundray** 19:11
Making `engine_newPayload` executable


### 2026-02-11

**manunlp** 15:53
<@402080271563751435> +1 for changing the `prover_pubkey: BLSPubkey` into `validator_index: ValidatorIndex` in the `SignedExecutionProof`.
Much easier to know if the validator is currently active.

**manunlp** 15:53
(context: https://frisitano.github.io/slides/presentations/optional-proofs/index.html#5)

**manunlp** 15:59
About prover kurtosis integration: https://github.com/ethpandaops/ethereum-package/pull/1311

**taulepton_** 16:11
Yep I believe <@427491045308235776> updated the specs to ensure that the validator is in the current active set.

**manunlp** 16:32
Exactly. And knowing if a validator is currently active is easy to do with its index (because validators in the beacon state are indexed by... validator index). It's more expensive to do if we only know the pubkey.


### 2026-02-12

**jih2nn** 14:46
Yes this was part of prover whitelist but we've decided to use validators set instead for now. https://discord.com/channels/595666850260713488/1464245495294722089/1464475873615806474

**jih2nn** 14:47
By the way, I've opened a PR that changes this: https://github.com/ethereum/consensus-specs/pull/4914 cc <@427491045308235776> <@592004585506340885>

**jtraglia** 15:40
Looks good to me. The benefits of using an index here are nice.


### 2026-02-17

**nflaig** 11:35
Hey zkEVM friends, just an update from Lodestar side that we have an image `ethpandaops/lodestar:optional-proofs-77ebb45` now that can interop with Lighthouse and Prysm

We have gossip, req/resp  and beacon apis implemented, as well as new CLI flags to enable it`--activateZkvm` and few others to tweak parameters like `--chain.minProofsRequired` and `--chain.zkvmGenerationProofTypes`

only tested with a dummy prover so we are not actually validating proofs yet

**codygunton** 23:38
I started looking into testing the RISC-V extension Zicclsm today and learned that they are / will be covered in a new branch [act4](https://github.com/riscv-non-isa/riscv-arch-test/blob/act4/ctp/src/zi.adoc#zicclsm-misaligned-loadsstores) of riscv-arch-test, the  [RISCOF testing framework is deprecated](https://github.com/riscv-non-isa/riscv-arch-test/blob/f970fe843c4294837be34804977853ad3cd01f5c/README.md?plain=1#L5), and the act4 branch [will become that canonical branch of riscv-arch-test](https://lists.riscv.org/g/sig-arch-test/topic/notice_update/117795984) sometime this week (RISC-V membership needed, see screenshot).  So I guess I will be overhauling the [RISC-V test monitor](https://github.com/eth-act/zkevm-test-monitor). Seems like a positive change though--RISCOF was a big slow and quirky.
[attachment: image.png]


### 2026-02-18

**jsign** 13:26
Sharing performance profile of Ethrex and Reth on 500 mainnet blocks, using a Zisk internal tool in ziskemu that provides cost using “AIR cells” which is a much better proxy for performance cost than zkVM cycles which are a red herring when zkVM precompiles are involved.
https://hackmd.io/@jsign/eth-zisk-air-cost-reth-ethrex

**jsign** 14:07
Also sharing some update reg “performance dashboards” reg proofs.

New dashboard for proof verification latency: https://eth-act.github.io/zkevm-benchmark-runs/verification/ — this will track proof sizes and proof verification latency, which is relevant for some angles (e.g. network propagation if proofs are verified before doing so). This is run on a machine satisfying EIP-7870 specs for Attester role (I include passmark benchs in the dashboard just to be clear — the current one is 20% less powerful in ST target but devops will help use find a bit better fit soon)

The proof generation dashboard (https://eth-act.github.io/zkevm-benchmark-runs/repricing/) had some improvements reg being more compact in showing most important metrics without expanding rows, and fixed grouping of results. The runs are still in not ideally optimised prover setups for Zisk (mostly because the CPU/GPU ratio for Zisk isn’t ideal for the 8x5090 machine we have, plus not exploiting the ideal NUMA setup — pandaops is helping with moving towards a better setup)

**kevaundray** 15:16
RISCOF to act4


### 2026-02-19

**kevaundray** 13:30
forkchoice_updated in LH impl

**manunlp** 15:58
In [Constructing `SignedExecutionProof`](https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/prover.md#constructing-signedexecutionproof), any reason why the `parent_beacon_block_root` has to be extracted from `state.latest_block_header.parent_root` instead of directly from `beacon_block.parent_root`?

**jih2nn** 16:09
Not sure why. After guessing about any reason, I think it's just an oversight. Let me make a PR that changes it.

**jih2nn** 16:18
Opened! https://github.com/ethereum/consensus-specs/pull/4941


### 2026-02-20

**manunlp** 15:34
Instead of
[attachment: image.png]

**manunlp** 15:34
I implemented:
[attachment: image.png]

**manunlp** 15:35
Here the proof engine initiates all the requests.

**manunlp** 15:35
It seems simpler than the initial proposed design


### 2026-02-21

**taulepton_** 06:08
I implemented:


### 2026-02-24

**lukaszrozmej** 11:51
We are looking into integrations and standards for guest program.

Is my understand correct: 
1. For I/O and precompiles this is the spec (at least the start): https://github.com/eth-act/zkvm-standards , but no one really implements them yet?
2. For data format this is the spec: https://github.com/ethereum/execution-specs/pull/2213 ? Additional question here - what will be the format of the data given to guest program? Will it be json? That seems awfully wasteful...

cc: <@427491045308235776>

**kevaundray** 13:12
integrations and standards

**kevaundray** 13:24
zkboost + EWS changes needed for 8025 changes


### 2026-03-10


### 2026-03-11

**jsign** 15:42
As shared minutes ago in the zkEVM breakout call, we [released the specs](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.2.0) for execution witness generation with ~12k filled fixtures, and an early version of the guest program specs will continue to be polished for the next release. More info in the release description.

**wolovim** 20:13
L1-zkEVM 2

**kevaundray** 22:04
SSZ vs RLP vs custom


### 2026-03-12

**chfast** 09:57
Why do we now have 2 l1-zkevm channels?

**kevaundray** 11:58
2 channels


### 2026-03-13

**jsign** 00:16
Hey, new release of zkEVM specs & tests: [zkevm@v0.3.0](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.0)

TL;DR:
- One spec change: a (simple) bytecodes execution witness optimisation case.
- 117 newly created tests specifically designed to surface border cases for `bytecodes` and `headers` field in the execution witness. (`state` tests coming next)
- The release is based on `bal@5.4.0`. The main goal is to make EL clients' lives easier, since their primary working branch is likely based on the latest BAL devnet, so active EIPs are more predictable.

More details in the release description.


### 2026-03-17

**taulepton_** 10:56
Consensus specs PR and discussion

**jsign** 13:18
New release of zkEVM specs & tests: [zkevm@v0.3.1](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.1).

TL;DR:
- Invalid blocks filling is now supported
- New test for a 7702 border case and 12 new tests for `executionWitness.state` field
- A guest program spec bug fix related uncovered by the new `executionWitness.state` tests.

More details in the release description -- in particular I recommend looking at the last bullet point.


### 2026-03-18

**deme1744** 11:30
For EIP-8025, when I was starting to implement the first parts for this in Nimbus a month ago, I realized that there were actually only two parts that required a hardfork, `GetMetaData v4` and the addition of verifying the proof in `process_execution_payload`. In this initial implementation work, I did not yet create a specific fork for EIP-8025 but piggybacked on existing (or the next) fork (for now).

I wasn't sure however if the idea was to be able to enable optional-proofs fork independent or not. And thus was planning on adding a specific fork until it got added to an actual planned fork.
But now there is this PR (https://github.com/ethereum/consensus-specs/pull/5014) which removes the updated `GetMetaData` call, and does so from what I understand with the idea of not being hardfork dependant.

Should we also rewrite `process_execution_payload` to have `proof_engine.verify_new_payload_request_header(new_payload_request_header)` behind some `optional-proofs-enabled` conditional or something similar?


### 2026-03-19

**jsign** 14:15
New release of zkEVM specs & tests: [zkevm@v0.3.2](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.2) -- contains no other changes than a rebase on the latest `bal-devnet-3` release [bal@v5.5.1](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v5.5.1) released some hours ago.


### 2026-03-23

**developeruche** 07:38
REST-based `new-payload-with-witness` with SSZ response


### 2026-03-27

**kevaundray** 11:11
Zilkworm execution witness checks


### 2026-03-28

**taulepton_** 10:27
Consensus specs update


### 2026-04-01

**0xjuliaglxy** 13:09
Where can I find a list of all the current tracking items CL/EL for zkEVM L1. ideally, milestones, relevant EIPs, and current status? Is this the best there is to gain an overview of the L1 zkEVM project? https://github.com/ethereum/execution-specs/issues/2183 Thanks 🙏

**0xrubo** 15:38
https://github.com/ethereum/pm/issues/1900

**0xjuliaglxy** 16:03
Thank you. Is this channel <#1451216716062523507> for all the CL aspects of zkEVM, ie. consuming the attester verifier proofs at the end, and the EL-side of things (witness, proof generation, etc.) is addressed in <#1375154553812422736> ?  Thanks:)

**0xrubo** 16:21
https://discord.com/channels/595666850260713488/1481591852271669279/1481622308572631142


### 2026-04-02

**eminaty** 20:53
Hi


### 2026-04-05

**fbwoolf** 14:36
LH optional-proofs / zkAttester


### 2026-04-06

**jsign** 16:14
New release of `projects/zkevm` specs and tests: [zkevm@v0.3.3](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.3)

Quick summary:
- It is built on top of the recently created [bal@v5.6.1](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v5.6.1).
- Reg specs, it contains fixes, tighter checks and overall simplifications.
- Reg tests:
   - Construction correctness: it has new tests for SLOAD and CALL scenarios.
   - Invalid execution witness for stateless execution: it has nine new tests covering different scenarios of invalid `executionWitness.state`

More details in the [release description](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.3).


### 2026-04-07


### 2026-04-08


### 2026-04-15

**manunlp** 14:15
To do some basic interoping LH<>Prysm:
https://github.com/OffchainLabs/prysm/pull/16352
Kurtosis config in the PR description.

Tested with:
- 1 LH prover node +  1 LH verifier node and 1 Prysm verifier node
- 1 Prysm prover node + 1 LH verifier node and 1 Prysm verifier node

cc <@402080271563751435>

**kevaundray** 14:42
Zilkworm with 2 GPUs

**0xrubo** 19:54
<@427491045308235776> [here](https://github.com/NethermindEth/nethermind/issues/10749), do you mean [these fixtures](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.3)?

**kevaundray** 20:15
nethermind issue #10749


### 2026-04-17

**kevaundray** 09:19
LH + Prysm devnet interop update

**kevaundray** 09:29
8025 readiness for H*


### 2026-04-20

**jahoda1234** 09:51
Hello, I just opened an issue on Ethrex to optimize input deserialization for zkVMs, and I am currently working on the PR.
https://github.com/lambdaclass/ethrex/issues/6502

**taulepton_** 10:04
Validator Proof Resigning

**taulepton_** 14:18
Proof Gossip Networking


### 2026-04-21

**kevaundray** 10:48
Computing the program hash/ID


### 2026-04-23

**kevaundray** 15:35
engine_newPayloadWithWitness + Nethermind engine api rewrite


### 2026-04-24

**jtraglia** 14:44
Optional EE/PE via optimistic sync


### 2026-04-28

**0xrubo** 14:04
<@427491045308235776> <@774033563732541451> is there any standard (or plans to have one) for the `debug_executionWitness` method output? nethermind and reth currently have similar ones, while geth has a slightly different one.

**jsign** 18:49
New release of `projects/zkevm` specs and tests: [zkevm@v0.3.4](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.4)
Quick summary:
- `blockchain_test_engine` fixture format support
- Three fixes in the guest program specs reg used input types and input generation.
More details in the [release description](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.3.4).


### 2026-04-29

**taulepton_** 10:57
Beacon API PR


### 2026-04-30

**jsign** 18:56
[Sharing a doc](https://hackmd.io/@jsign/eth-zkevm-chainconfig-statelessinput) to ask for feedback reg if/how to express the chain configuration as part of guest programs.


### 2026-05-02

**omerfirmak** 21:36
quick question. from what I can see, proper integration with the zkevm test harness requires guest to have Amsterdam support, right?

**jsign** 21:47
quick question. from what I can see,


### 2026-05-04

**kevaundray** 13:32
Proof type encoding


### 2026-05-06

**developeruche** 22:20
`ere-guest` Spec Compliant Guest Program


### 2026-05-09

**taulepton_** 18:11
Stateless tx pool management with STARKS


### 2026-05-12

**marcinbugaj_94168** 14:03
Futher zkvm-standards to review & approve

**0xrubo** 15:54
<@774033563732541451> hola. how does [this](https://github.com/ethereum/execution-specs/blob/projects/zkevm/src/ethereum/forks/amsterdam/stateless_ssz.py#L140-L149) align with executionrequests being just byte array [here](https://github.com/ethereum/execution-apis/blob/main/src/engine/amsterdam.md#engine_newpayloadv5)?

**0xrubo** 16:03
<@427491045308235776> <@1408119112743256134> attention is needed for [this](https://github.com/eth-act/zkvm-standards/pull/26) and [this](https://github.com/eth-act/zkvm-standards/pull/27). i opened their respective issues before last breakout, but nothing so far.

**kevaundray** 18:45
Keccak permutation function and logging functionality


### 2026-05-13

**dhsorens_26042** 17:04
hi all, a brief async update on evm-asm:

**Headline**: Making strong progress on RV64/EVM opcode substrate; the stack-only EVM operations are done, but byte-addressed EVM memory is not yet fully integrated. Full zkEVM STF (including gas accounting) is still ahead.

**Done**:
- Verified RISC-V foundation: the project has a Lean model of the RV64 target, plus proof infrastructure for showing that generated RISC-V routines do what their specs say.
- RISC-V instruction confidence: the main RV64 instructions used by the EVM routines have been checked against the Sail RISC-V model.
- Core EVM opcode proofs: many stack-based opcodes are implemented and proved, including arithmetic, bitwise ops, comparisons, shifts, `BYTE`, `SIGNEXTEND`, stack manipulation, `PUSH0`, `MUL`, `DIV`, and `MOD`.
- EVM memory opcode progress: `MLOAD`, `MSTORE`, `MSTORE8`, and `MSIZE` now have proof surfaces, though memory integration is less polished than the stack-only opcodes.

**In Progress**:
- Bytecode and interpreter groundwork: the repo has foundations for reading EVM bytecode, decoding/dispatching opcodes, wiring opcode handlers, and proving fuel-bounded interpreter-step simulations.
- Execution-layer groundwork: RLP decoding, world-state/account models, transaction/block scaffolding, storage access/gas models, and precompile/host-call interfaces have started to land.

**Coming Next:**
- Finish remaining arithmetic opcode stack specs: `EXP`, `SDIV`, `SMOD`, `ADDMOD`, and `MULMOD`.
- Complete handler/interpreter integration so verified opcode subroutines become verified EVM execution steps.
- Fill out stateful EVM behavior: storage syscalls, calls/creates, logs, terminating opcodes, returndata, precompiles, and dynamic gas.
- Continue RLP/input pipeline work toward transaction and block ingestion.
- Prove transaction processing and block-level state transition, ending with a verified STF that writes the post-state root.

**jsign** 18:57
New release of `projects/zkevm` specs and tests: [zkevm@v0.4.0](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.4.0)

Quick summary:
- Based on `bal-devnet-7` (on top of [bal@v7.1.0 release](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v7.1.0)).
- Testing framework:
    - New `pytest` marker for test authors to explicitly skip stateless runs.
   - Automatic skipping for fixtures that use raw-RLP-modifiers.
- Specs:
    - Add `schema-id` prefix in stateless guest input bytes to allow the guest program to properly interpret the rest of the input bytes.
   - Modify `ChainConfig` type to provide enough configuration tuning to allow the same guest program to work for EEST fixtures custom forks, mainnet, devnets, etc.
   - Properlly fill the `public_keys` field in `StatelessInput` which allows for more efficient verification of transaction signatures.

More details about all points in the [release description](https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.4.0).


### 2026-05-14

**xrs_01** 16:29
What do you guys think about using an execution tree to run multiple zkEVMs in parallel and recursively aggregate the proofs?
[attachment: image0.jpg]

**xrs_01** 16:30
It lets you execute multiple blocks at once but with only logarithmic proving time

**xrs_01** 16:30
I’ve never heard of any other scaling solution with overhead logarithmic to the throughput

**xrs_01** 16:31
The caveat is that parallel executions can’t touch the same state —unless you handle those edge cases higher in the tree.


### 2026-05-15

**kevaundray** 14:01
multi zkEVM


### 2026-05-18

**lukaszrozmej** 08:31
What is the bar to be considered Ethereum compliant EL zk guest program?
- eels test suite passing
- integrated with benchmarks

anything else?

**kevaundray** 15:37
Bar for Ethereum compliant EL zk guest program

**jsign** 21:05
New release of `projects/zkevm`: [zkevm@v0.4.1](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1)
Summary:
- Based on `bal-devnet-7` ([bal@v7.2.0](https://github.com/ethereum/execution-specs/releases/tag/tests-bal%40v7.2.0))
- Add `engine-witness` simulator and `executionWitnessMutated` field.
- Include `blockchain_test_engine` format as part of the release artefact
TL;DR: mostly rebasing and testing-framework related changes -- no `executionWitness` nor `stateless{Input|Output}Bytes` important changes.

More info in [release description](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1).


### 2026-05-19

**maximmenshikov_** 18:27
Hi,
I am working on integrating Nethermind to zkevm-benchmark-workload. Any idea when Zisk 0.18.0 support is coming to it?
I've seen today's changes in ere regarding 0.18.0.

**jsign** 18:43
Hi,


### 2026-05-22

**manunlp** 14:39
Is there a plan to launch a "real" devnet (not a kurtosis one) for opt proofs?
If so, should we target fulu? (If I'm not wrong right now only LH and Prysm are ready and both targeting Fulu.)

Or should we wait to have a completely stabilized gloas devnet then we can run a opt proofs devnet targeting Gloas?
(cc <@402080271563751435> <@412614104222531604> )

**manunlp** 14:40
Maybe also dev / pandops resources are fully committed to Gloas right now so it's not the good time to run a opt proofs devnet at all, which is totally understandable.

**barnabasbusa** 15:16
i really don’t wanna deal with fulu anymore if anything it should be rebased on top of gloas and added to a glamsterdam devnet cycle if anyone wanna send some proofs imo

**taulepton_** 18:32
Let's do an assessment of the effort required to rebase on gloas starting with the consensus specs. One concern is that the client implementations for Gloas are not stable, so moving our implementations over to Gloas may be premature. What are your thoughts <@531934490826768418>

**kevaundray** 20:42
Gloas rebase

**0xrubo** 21:09
<@774033563732541451> hey. for the stateless execution testing *only*, all the json fields in the zkevm fixtures can be ignored but the `statelessInputBytes` and `statelessOutputBytes`, correct?


### 2026-05-26

**manunlp** 13:26
(Draft) spec changes to base optional proofs onto gloas: https://github.com/ethereum/consensus-specs/pull/5290

**manunlp** 13:26
cc <@402080271563751435>

**jsign** 13:26
`StatelessValidationResult` potential change in invalid SSZ-bytes input

**jtraglia** 15:01
<@402080271563751435> would you be fine with me merging https://github.com/ethereum/consensus-specs/pull/5291 now or would you like someone else from your team to approve it first?

**jtraglia** 15:03
Rebasing EIP-8025 specs

**0xrubo** 19:44
<@774033563732541451> when it comes to `ChainConfig`, how do we distinguish whether it's a mainnet config or a test one? maybe for real networks (mainnet, hoodi) it will have more fork activations?

**jsign** 20:11
@ignacio (jsign) when it comes to


### 2026-05-27

**0xrubo** 19:57
<@774033563732541451> what's the intention for `public_keys`? having one for each tx? if so, some blocks carry over 1k tx, that grealty increases the input size but saves computations, indeed


### 2026-05-28

**developeruche** 05:08
Proposal to implement the REST-based `/new-payload-with-witness` as an experimental feature on ELs

**omerfirmak** 08:07
quick update from zevm. I have just merged full (https://github.com/omerfirmak/zevm/pull/15) amsterdam support. Will start making progress towards guest implementation now.


### 2026-05-29

**jtraglia** 16:03
<@412614104222531604> <@402080271563751435> what's the status on this PR?
https://github.com/ethereum/consensus-specs/pull/5151

**barnabasbusa** 16:53
Make `ExecutionEngine` highly recommende...


### 2026-06-01

**jtraglia** 13:29
Hey <@402080271563751435> thoughts on this PR? Can we merge it soon?
https://github.com/ethereum/consensus-specs/pull/5290/changes


### 2026-06-03

**taulepton_** 22:01
Weak-subjectivity sync & recursive proofs


### 2026-06-09

**omerfirmak** 19:39
another update from zevm.  https://github.com/omerfirmak/zevm/pull/22
Just managed to pass the entire zkevm test suite. It is now zkevm v0.4.1 and bal v7.2.0 compatible. Trie hashing is kinda pessimized but that wont be hard to fix.


### 2026-06-10

**kevaundray** 16:02
evm-asm question: why not use evmYulLean?

**omerfirmak** 16:37
guest program by omerfirmak · Pull Reque...

**thegaram33** 16:41
Hi <@281967554572976128>, let's discuss if you have any thoughts/plans re: block-in-blobs ref implementation in ethrex.


### 2026-06-17

**jsign** 19:17
Sharing some new stuff that I think might be interested for some teams:
- We have a Ethrex+Prysm (combination isn't relevant as far as EL witness gen conforms to spec) combo joined `glamsterdam-devnet-5` and a new tooling that automatically generates `statelessInputBytes` for all blocks from that devnet. These are automatically uploaded to an [public R2 bucket](https://pub-5345007fbd06486bbb7cbbe9f3112c45.r2.dev/devnets/glamsterdam-devnet-5/index.html).
- The index page has some meta files that can help automation in discovering artifacts. e.g. for now we upload batches of 10 blocks with required `statelessInputBytes` + other metadata.
- Goal here is to provide public dataset of live networks complying to latest active spec of `projects/zkevm` on top of active devnet, which today is [tests-zkevm@v0.4.1](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1).
- This means that you can use EEST fixtures in releases as tests (which have the `statelessInputBytes`), and now with this extra pipeline also the same required data to run real blocks from latest `glamsterdam-devnet-x` (`x==5` now, but the idea is to keep on top of the latest one, which is aligned with `tests-zkevm@vX.X.X` release strategy).
- On top of that, we have a cron-CI every 2hs pulling the latest 10 batches from the R2 bucket and running literally the block statelessly into the corresponding `execution-specs` code for `tests-zkevm@v0.4.1` (or whatever is the latest)).
- You can see example of those CI runs [here](https://github.com/eth-act/zkevm-benchmark-workload/actions/runs/27707375666). Or more generally [here](https://github.com/eth-act/zkevm-benchmark-workload/actions).
- The way to interpret what the CI is doing: the CI is checking that every `glamsterdam-devnet-5` block `statelessInputBytes` conforming to the specs should pass executed in the stateless block validator in the spec; so things are coherent. So "real blocks" also are coherent apart from EEST tests.


### 2026-06-19

**jsign** 20:13
Sharing some experimental spec benchmark filling. 

This requires a precise definition of what I mean here:
1. These fixtures were filled directly from `execution-specs` with usual `uv run fill` but using an exernal t8n tool (geth in this case). So, are not generated by external tool like `zkevm-benchmark-workload` repo by replaying in Reth and “filling the gaps” — we want external tools to disappear for this.
2. This is done for `tests-zkevm@v0.4.1` so no new assumptions about spec changes, you can try it on your current guest programs.
3. `tests-zkevm@v0.4.1` is based on `bal@v7.2.0` which should fit `glamsterdam-devnet-5`. I used `glamsterdam-devnet-5` from geth to fill with t8n. Some of the benchmarks filling failed (~70 cases from ~1000 ish). But this is prob not a geth problem, more like a EEST benchmark fixture assertion problem reg 8037 implications on “expected gas assertions” we have in benchmarks. These 70 cases are “out” of the filling — we prob need some “policy” in EEST reg benchmark correct support in devnets (maybe gets better in galmsterdam-devnet-7, so we can wait).

Doing an [early sharing if somebody wants to run them](https://drive.google.com/file/d/1IV3AaljEhz5ZwOyRM29-OuuJEqsD8oVG/view?usp=sharing). They are filled only to 60M (but we can fill to a higher or lower gas limit as usual). Everything here relies on the stability of geth reg `statelessInputBytes` compliance with `tests-zkevm@v0.4.1` specs, so if some run fails, it can be because of geth or your guest program (since we can’t use specs to fill heavy benchs).

All experimental: you can give it a spin and let me know. If it isn’t that bad, I can put this filling as part of the release pipeline so we also publish them as part of releases. But want to do a temp check first.


### 2026-06-24

**jsign** 12:28
Nethermind guest program compilation pipeline discussion thread

**omerfirmak** 15:44
<@774033563732541451> are we getting a devnet6 zkevm release?

**jsign** 16:47
@ignacio (jsign) are we getting a


### 2026-06-29

**thegaram33** 08:03
Hey all, I've been building a prototype of Block-in-Blobs (EIP-8142) on ethrex and Lighthouse. We now have a local Kurtosis devnet running BiB end-to-end, plus integration into the EIP-8025 guest program.

Main learnings so far:
1. Moving KZG (or whatever pq-DA scheme replaces it) onto the Engine API adds latency, a potential liveness risk.
2. BiB includes the BAL which cannot be serialized incrementally (it's only fully known once the block is built). This complicates payload building and blob-count accounting.
3. How payload blobs should interact with the blob fee market is still an open research question.

Full writeup: https://hackmd.io/@peter-scroll/eip-8142-block-in-blobs. I'd love any questions or feedback, here or on HackMD.

**kevaundray** 08:20
BiB prototype


### 2026-06-30

**jsign** 17:23
New [tests-zkevm@v0.5.0](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.5.0):
- Based on `tests-glamsterdam-devnet@v6.1.0` ([release](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet%40v6.1.0)) (i.e. `glamsterdam-devnet-6`)
- Add support for filling stateless benchmark fixtures with an external `t8n` tool, deriving `statelessInputBytes` / `statelessOutputBytes` from the returned `executionWitness`. 
- Explicitly fail stateless validation for invalid raw stateless input bytes, and add test coverage for malformed schema IDs, invalid SSZ bytes, trailing bytes, and related cases.
- Revisit and document the SSZ list maximum lengths used by the stateless witness/input types.
- Prune non-scheduled protocol fork variants from the zkEVM `ProtocolFork` enum.
- Add `ChainConfig` stateless validation tests, regression test for public-key validation, tighten witness state-write expectations so empty account storage tries do not include the empty node `0x80`. 

A bit o extra detail points and each one with linked PR for more details in [release description](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.5.0).

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-07-02

**0xrubo** 20:22
<@774033563732541451> hey. to benchmark nethermind with [zkevm-benchmark-workload](https://github.com/eth-act/zkevm-benchmark-workload), we have a tool that converts json fixtures by `witness-generator-cli` to ssz. i noticed `witness-generator-spec-cli` puts ssz input in its fixtures; can't we use that instead?


### 2026-07-03

**jsign** 11:51
@ignacio (jsign) hey. to benchmark

**han0110** 15:14
Hello, for `execution-proofs-api` (zkboost API), I'd like to propose some changes:


### 2026-07-06


### 2026-07-08

**omerfirmak** 14:44
<@774033563732541451> which tests are the `zkevm-benchmark-workload/stateless-validator` tests mentioned here https://eth-act.github.io/eest-execution-witness-dashboard/#/group/execution-witness?hideOld=false

**jsign** 17:14
@ignacio (jsign) which tests are the

**0xrubo** 18:23
<@774033563732541451> i believe [these](https://github.com/eth-act/eest-execution-witness-dashboard/tree/main/config) are the files to add a client to the dashboard. could you please shed some light on it?

**wolovim** 19:31
L1-zkEVM #6

**jsign** 21:15
Consideration on `StatelessInput` modification reg `ChainConfig`.


### 2026-07-10

**ladidan** 09:31
How are EIP-8025 optional proofs expected to work? (thread)

**jsign** 16:27
New [tests-zkevm@v0.6.0](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.6.0):
- Based on [tests-glamsterdam-devnet@v7.2.0](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet%40v7.2.0) (i.e. glamsterdam-devnet-7)
- Simplifies the stateless chain configuration and structures `SCHEMA_ID` by protocol fork and schema revision. ([PR](https://github.com/ethereum/execution-specs/pull/3138))


### 2026-07-11

**deme1744** 10:23
<@774033563732541451> I was recently hitting some new issues (with tests-zkevm@v0.5.0, didn't try the lastest yet) and after investigating noticed they are related to EIP7997. 
The issue was that our generated witness had a node extra in the state nodes because the lookup for that factory address triggered an access (so even for the no-op, just checking if deployed or not). Not to hard to fix, basically avoid adding that access in this case.

However, looking into that EIP did make me question if the stateless execution of that fork transition block can ever work currently IF the factory contract actually needs to get deployed. Wouldn't the state root differ always?

**jsign** 13:33
@ignacio (jsign) I was recently


### 2026-07-15

**joomanhan_41909** 04:30
Hi guys, Recently, I’ve seen the Ethereum Foundation aggressively pushing to increase the gas limit to 300M or even 450M, which is about 5-8x the current block size.

Personally, I believe that gradually increasing Ethereum's block size is a necessary step, but at the same time, we cannot afford to delay the 'Mandatory zkProof' milestone. For this to work, significant performance enhancements in zkVMs seem absolutely critical.

What are your thoughts on this? Do you think increasing the gas limit might end up delaying the inclusion of zkproofs?

**lukaszrozmej** 08:09
group transactions in smaller multiple-batches per block that are proved, then do aggregate proof. Basically parallelize more.

**joomanhan_41909** 09:14
Hey, Thanks for reply. please correct me if i'm wrong. so the block gets split into multiple batches, and then each batch is sharded inside a zkVM(i.e., SP1) to utilize multi-GPUs? And then those individual batch proofs are aggregated into a final proof?

**omerfirmak** 11:42
Dont you need intermediate state roots for that? But I guess they don’t need to be in the actual protocol, they can live in the proving system only.

**joomanhan_41909** 13:34
If there is a way to parallelize using intermediate states so that we can parallelize the execution part as well, we can scale out (the only viable solution for now imo). Other than that, I guess we need another breakthrough in zk-proving schemes, perhaps shifting from hypercubes to binary fields, to catch up with a 300M to 1G gas block within the reasonable timeline of the consensus algorithm. But this requires another FV and audit process, which will take at least another year.

**jsign** 13:35
Let's continue in a thread from your original msg :)

**jsign** 13:36
Hi guys, Recently, I’ve seen the


### 2026-07-21

**jsign** 13:44
[New public and live R2 dataset for `glamsterdam-devnet-7` devnet](https://pub-df22334654034ebab51bc096137a59d8.r2.dev/devnets/glamsterdam-devnet-7/index.html)
It contains benchmark-ready EEST fixtures generated from live blocks on the active `glamsterdam-devnet-7`, aligned with the `tests-zkevm@v0.6.2` release. 
Notes:
- The per-block export format was redesigned to match the canonical EEST blockchain-test fixture format. This avoids introducing another project-specific format (as we had in the previous R2 bucket). So be sure to double-check your CI if you were using the prev glamsterdam-devnet-5 R2 bucket.
- As a result, `zkevm-benchmark-workload` can use the same ingestion path for EEST test fixtures and live devnet blocks. This gives testing, benchmarking, and offline proving a single canonical fixture format (EEST `blockchain_test`), without an intermediate conversion step. Main goal here is to minimise the introduced tools, fixture formats, etc.


### 2026-07-22

**deme1744** 17:09
I think the zkevm branch (and resulting eest fixtures) needs to get an update due to the progressive lists (EIP7688) change on consensus side (see https://github.com/ethereum/consensus-specs/pull/4630). 
The updated types change the merkleization (not the serialization!) and thus the `hash_tree_root`. When updating the gloas version of `ExecutionPayload` in Nimbus the stateless guest tests fail for me when comparing the result (which includes the `new_payload_request_root`).


### 2026-07-27

**kevaundray** 15:17
RPC standards: debug_executionWitness


### 2026-07-28

**deme1744** 08:52
I think the zkevm branch (and resulting


### 2026-08-03

**jsign** 12:55
[PR proposal](https://github.com/ethereum/execution-specs/pull/3278) reg some changes in `StatelessValidationResult`, motivated by both proof verification correctness and also some simplifications when connecting some pieces together in zkboost (thx <@466102668138512394> !). A more detailed summary avaiilable in the PR description.


### 2026-08-11

**jsign** 13:21
just a heads up on a pr i opened https://github.com/ethereum/execution-specs/pull/3356


### 2026-08-12

**jsign** 22:48
New [tests-zkevm@v0.8.0](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.8.0):
- Based on `tests-glamsterdam-devnet@v8.1.0`.
- Re-enables external `t8n` filling for stateless benchmark fixtures.
- Adds stateless-input tests for ordered blob versioned-hash validation.
- Aligns stateless payload and request types with EIP-7688 progressive SSZ.
- Exposes the full schema ID in stateless validation results and simplifies chain configuration.
- Preserves block `extraData` when constructing stateless artifacts.
- Uses progressive SSZ lists for witness state, codes, and public keys.

In the release description, each change has a link to the corresponding PR with a bit more info. Also, decided to skip v0.7.x minor version to align `tests-zkevm@` with the underlying versioning of `test-glamsterdam-devnet@` major version. (Not sure how versioning will continue in H*, but we can see at some point if makes sense to continue with this policy).


### 2026-08-18

**jsign** 17:05
First [`tests-zkevm-benchmark` release](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm-benchmark%40v0.8.2), targeting 10M, 30M and 60M gas limits created fully in `execution-specs` pipeline, using Geth `glamsterdam-devnet-8` (as normally done by EEST for benchmarks), plus one small t8n cherry pick commit as filler.


### 2026-08-26

**jsign** 21:56
New public and live [R2 bucket](https://pub-760ad8b3dd9547539f829c1ea30f18b5.r2.dev/devnets/glamsterdam-devnet-8/index.html) of statelessInputs for guest programs (`glamsterdam-devnet-8` -- `tests-zkevm@v0.8.x`)


### 2026-09-01

**taulepton_** 01:54
Hi all, we recently merged changes into consensus-specs to simplify client implementation efforts: https://github.com/ethereum/consensus-specs/pull/5566. Please take a look and share any feedback; feel free to open PRs with amendments/improvements. cc: <@531934490826768418> , <@1506349991692734646>, <@688748669268132001>

**taulepton_** 02:01
Gloas is progressing well and becoming increasingly stable; as such, I propose that we set a target date for an execution proofs devnet based on Gloas. It would be good if PandaOps could support provisioning the infra to run the devnet. Let's discuss and align on a date that works for everyone's workloads. cc: <@774033563732541451>, <@531934490826768418>, <@688748669268132001>, <@1506349991692734646>, <@335401151711412224>, <@199561711278227457>, <@427491045308235776>

**parithosh** 07:20
do we need a separate devnet for this? devnet-8 is long lived and we can just add a few nodes that run optional proofs. additionally in a month we will have sepolia going through the fork and we can just run optional proofs there and be able to test gloas + large state at the same time.

**taulepton_** 08:22
No we don’t need a separate devnet for this. I hadn’t considered using devnet-8 but that sounds like a good idea to me

**parithosh** 09:09
awesome, its already live - so whenever you're ready

**taulepton_** 09:15
I will discuss with the team to align efforts in regard to getting things in place and then circle back. I think this could be a good opportunity to collaborate with some prover teams to get various teams generating proofs on the testnet as well

**parithosh** 09:36
its also got no heavy state, so proving it should be easier than other networks

**taulepton_** 09:59
What’s the block gas limit?

**parithosh** 10:30
200M

**parithosh** 10:30
with repricings

**taulepton_** 10:39
Hmm this may be challenging with current prover performance

**jsign** 18:46
Closing a bit the loop reg the discussion above since we had a team call earlier today.

Technically, with the [R2 bucket](https://pub-760ad8b3dd9547539f829c1ea30f18b5.r2.dev/devnets/glamsterdam-devnet-8/index.html) we announced some days ago, we can already prove any historical devnet-8 block. This means we can start at least trying to see how 200M gas limit related to proving using EF proving cluster... so this means doesn't technically need explicit "devnet participation" on that front.

Might still be questionable if the workload from devnet-8 or sepolia is representative for proving time perf; since the kind of workload there might not be comparable to mainnet...
Eventually, we'll have Glamsterdam mainnet which would be the main "avg case" target; but agree with above comments proving 200M blocks on these devnet/testnet is useful. Just noting that we can do if "offline" with the R2 bucket. (we have been doing this for devnet-7 actually).

Still, joining devnet-8 or sepolia can be interesting for other useful/important reasons:
1. More e2e testing of zkboost in a live network, instead of "offline proving" with the R2 bucket.
2. At some point would be interesting to explore CL block building having proving support. This basically means pipelining executionWitness construction in the block builder, compared to the offline proving where the executionWitness requires re-execution which add some extra "lag time" that in theory doesn't make sense long-term (i.e. mandatory proofs). This isn't strictly related to 8025 since block builders aren't creating proofs; but still a useful part of the proving pipeline for mandatory proofs.
3. Might be more motivating for zkVM teams to join a live devnet/testnet to test on their proving hw or forked-guest programs where they experiment with stuff -- but we could wait for the right moment to ask them to do that.


### 2026-09-02

**lukaszrozmej** 13:52
During my recent work on guest program I spotted a potential DOS on proving and created a spec change that would eliminate it: https://github.com/ethereum/EIPs/pull/12286 I would love to hear your feedback

**jsign** 17:51
Update EIP-8025: add a prover-supplied h...

**jsign** 17:53
New [tests-zkevm@v0.8.3](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.8.3). Mainly for being on top of latest [tests-glamsterdam-devnet@v8.1.3](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet%40v8.1.3).
No changes reg guest program specs or tests compared to v0.8.2.


### 2026-09-03

**jsign** 19:40
New [tests-zkevm@v0.8.4](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.8.4), related to be on top of released [tests-glamsteram-devnet@v8.1.4](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet%40v8.1.4) (recommend reading v8.1.4 release description if you didn't join ACDC today).


### 2026-09-11

**jsign** 17:55
[execution-apis draft PR](https://github.com/ethereum/execution-apis/pull/885) for analogous `engine_newPayloadWithWitnessVX` REST+SSZ.
(Based on <@944007601400741989> original work 🙏 , plus some refinements and additions).


### 2026-09-24

**jsign** 14:04
New [tests-zkevm@v21.0.0](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v21.0.0), related to upcoming Glamsterdam update on sepolia.
Apart from spec related changes from the base `execution-spec` release, it also adds a tighter check on SSZ malformed inputs.
See the PR description for more info.

**0xrubo** 18:51
<@774033563732541451> we just [fixed a bug](https://github.com/NethermindEth/nethermind/pull/13785) in our guest. the side effect is that *the pub key hint no longer saves anything* for us. the spec allows skipping recovery only if the key is also checked against the y-parity. recover-and-compare is the only compliant option, and it costs the same as not having the keys. happy to be corrected if i'm missing another way to use the keys.

**jsign** 19:58
@ignacio (jsign) we just [fixed a bug


### 2026-09-25

**omerfirmak** 08:59
Is the guest benchmark dashboard still happening?

**jsign** 13:14
Is the guest benchmark dashboard still


### 2026-09-29

**jsign** 16:44
New zkEVM test release: [tests-zkevm@v21.0.1](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v21.0.1).

Some of the changes:
- `StatelessInput` and the Engine API witness response no longer include `pub_keys`, so guests don't get sender public keys anymore.
- A malformed storage leaf in the witness now fails validation instead of reading as zero.
- Some fixtures had `statelessInputBytes` for the wrong block. That's fixed, and RLP-modified blocks and Engine API payload fixtures now also include stateless input and output bytes. This means more coverage of invalid blocks.
- `consume engine-witness --ssz` now uses the new `/engine/v1/payloads/witness` SSZ endpoint.

Recommend seeing full [release description](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v21.0.1) which has more details and linked PRs.
Thanks a lot to Ömer for a quick double checking before announcing.


### 2026-10-04

**jsign** 01:20
New zkEVM benchmark release: [tests-zkevm-benchmark@v21.0.5](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm-benchmark%40v21.0.5)
These are Amsterdam compute benchmarks at 30M, 60M, 100M, 150M, and 200M gas, compatible with ^ `tests-zkevm@v21.0.1`.
More details in [release description](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm-benchmark%40v21.0.5).


### 2026-10-05

**ladidan** 07:47
EIP-8025 - initial sourcing of proofs via p2p

**dapplion** 09:42
I would change how https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/proof-engine.md is defined here:
- Remove the proof creation side, and replace it with a simple POST api in the beacon node. 

Allows ZK teams to manage their own timing, and when the proof is ready just submit it to the beacon node.

https://github.com/ethereum/beacon-APIs/pull/660

**taulepton_** 10:05
I would change how https://github.com/


### 2026-10-06

**taulepton_** 08:38
Hey <@466102668138512394>, <@531934490826768418> is from the Prysm team and is driving the 8025 effort and has all the context of the project from the last interop devnet we did with prysm and eth-act/lh. He is enquiring around the mock mode for zkboost following the latest middleware re-architecture. He noted that we removed the mock mode from the latest Ethereum package examples. Does this mean zkboost does not support mock mode anymore? (For context <@466102668138512394> is the maintainer of zkboost)

**jsign** 16:00
New [public and live R2 bucket](https://pub-afa6b160acfb4919bda1d0e2a00b5b77.r2.dev/testnets/sepolia/index.html) of *statelessInputs* for guest programs (Sepolia with Amsterdam activated -- i.e. tests-zkevm@v21.x.x).

**dapplion** 19:37
Keen to see the final form of eip8025 merged to master, including these two PRs
- https://github.com/ethereum/consensus-specs/pull/5639
- https://github.com/ethereum/consensus-specs/pull/5534

Any blockers on them? special recursive proving

**jsign** 20:08
Keen to see the final form of eip8025


### 2026-10-09

**manunlp** 12:45
- In consensus-specs Gloas, `NewPayloadRequest` is a [ProgressiveContainer](https://github.com/ethereum/consensus-specs/blob/master/specs/gloas/beacon-chain.md?plain=1#L988).
- However, for ere-guests (used by zk-boost), it is a plain [SSZContainer](https://github.com/eth-act/ere-guests/blob/main/crates/stateless-validator-common/src/guest/input/new_payload_request.rs#L236-L242) (aka NO `#[ssz(progressive_container)]` attribute) .

==> `hash_tree_root(new_payload_request)` mismatches.

<@466102668138512394>

**jsign** 13:26
consensus-specs/specs/gloas/beacon-chain...

**manunlp** 15:12
Proposal to have one gossip subnet per proof type (instead of one global subnet for all proofs as we have today)
https://github.com/ethereum/consensus-specs/pull/5726


## Thread: 2 channels


### 2026-03-12

**kevaundray** 11:58
This channel is for protocol related changes like guest programs, BiB, CL changes etc. The other channel is for zkVM proving systems etc


### 2026-04-02

**0xjuliaglxy** 08:06
Got it. So ExecutionWitness would be discussed in the other channel?

**kevaundray** 11:51
In this channel, since it’s an EL related topic

**kevaundray** 11:55
The ExecutionWitness is an input for the guest program, but the zkVM is for a generic ISA


## Thread: 8025 readiness for H_


### 2026-04-17

**barnabasbusa** 09:33
G* you mean?

**ladidan** 09:34
Barnabas can't wait 😄

**kevaundray** 09:38
**On the EL side**: The EL specs are fairly stable cc @ignacio (he is away at the moment). Only ethrex passes them(execution witness and stateless guest) AFAIK.

**on the CL side**: There is 5055 and <@412614104222531604>  PR. I wouldn't say this is a blocker, but seems like we can likely have this in before next ACD <@402080271563751435> ? Amazing that we have a devnet before proposing.

**on the EIP side**: I think it might make sense to just link to the EL specs and CL specs, wdyt <@741988705656635394> ? Unsure if we want to duplicate anything between the EIP and the specs.

**on the zkVM side**: what was the status of zkboost <@466102668138512394> and <@402080271563751435>  ?

**kevaundray** 09:39
Ah yeah we want it ready for G*, but proposed for H* 😄

**kevaundray** 09:41
I don't think any of these are blocking for proposing for H*, though it would be good to have a stable view with open questions before proposing 😄

**taulepton_** 09:45
zkboost is functional but performance profiling and testing needs to task place with real proofs on the network with the proving backend / infra we plan to use to assess the situation

**kevaundray** 09:45
on proposing it for H*: <@402080271563751435> or @Ignacio -- could one of you do it? (Might be good to get familiar with ACD too)

**taulepton_** 09:46
Yep I’m happy to

**kevaundray** 09:46
(or both, probably doesn't need to be one person talking given its an EL and CL change)

**taulepton_** 09:46
Sounds good to me

**ladidan** 09:58
Let me double-check best practices for referencing external specs versus including the details directly within the EIP itself


### 2026-04-19

**jsign** 23:52
sounds good to me too. i can help <@402080271563751435> with the proposal, given we both can cover well the el and cl side.


### 2026-04-20

**taulepton_** 09:42
Should we find some time this week to have an initial discussion on this? Also happy to do async if that's your preference.

**jsign** 11:36
yep sgtm. i think <@741988705656635394> wants to setup a call. can can use it to coordinate and move from there.


## Thread: @Kev @ignacio (jsign) is there any


### 2026-04-28

**jsign** 14:12
Yes, we already have full specs for this and also tests.

**jsign** 14:13
They are in the same branch you've been using for guest program. And also tests in the same eip8025 folder

**jsign** 14:13
This is how we create the executionWitness field in the fixtures. Basically by specing out how the execution witness is created in execution-specs.

**jsign** 14:14
https://github.com/ethereum/execution-specs/blob/ec23140720d6a9257a907c470ba1874623bd7b50/src/ethereum/forks/amsterdam/stateless.py#L28-L48 for the struct. but the rest of the spec code has how is generated.

**jsign** 14:15
And the `tests/amsterdam/eip-8025` folder has many test files related to border cases of witness generation to cover many angles.

**0xrubo** 14:18
to reiterate, my question is about the json output of the rpc method. so it's all rlp hex arrays like:
```
{
  "codes": [[]],
  "headers": [[]],
  "state": [[]]
}
```
right?

**jsign** 14:32
Correct. That's the ExecutionWitness, i shared in that link above

**jsign** 14:36
More like:
```
{
  "codes": ["0x..", "0x.."],
  "headers": ["0x..", "0x.."],
  "state": ["0x..", "0x.."]
}
```

**0xrubo** 14:39
right, thanks


## Thread: @ignacio (jsign) I was recently


### 2026-07-11

**jsign** 13:47
> However, looking into that EIP did make me question if the stateless execution of that fork transition block can ever work currently IF the factory contract actually needs to get deployed. Wouldn't the state root differ always?
If the specs puts a rule before executing any tx to create the contract if doesn't exist, I don't think that would result into a state root differ, no?. If it expects someone externally deploys it, then I guess there is a risk yes but in theory should be considered as an invalid fork transition since what the EIP asks doesn't hold?

For EEST specs in particular, it seems to assume it is always deployed before the transition block thus doesn't have that logic (since it is already present in mainnet today). (IIUC, in your case you added to "automatically deploy it if doesn't exist", thus why you had that extra "lookup access"?)

**deme1744** 13:54
Sorry, I'm mentioning two things in my comment which is confusing. 

The original issue I had was simply the fact that our codebase would do a check at fork transition to see if the contract exist at defined address. 
This alone was enough to add a node in the witness generated. This I can fix easily, no problem really. 
And the code part to actually deploy it "in protocol" (not as via tx) never got triggered, because as you state, the test fixtures start with a prestate / genesis that has it already afaik. And for mainnet, this would not be an issue either as the contract exists. I assume the same for the sepolia/hoodi testnets.

**deme1744** 13:56
But as I read this EIP (I didn't really know it until this issue hit the tests), I was wondering how this would work in case its a chain or devnet/testnet that doesn't have the contract already deployed.

Wouldn't the "in-protocol" deployment of the contract cause a state root change that we cannot "persist" the stateless way? Maybe I'm not fully getting this EIP

**deme1744** 13:57
It's also probably not really an issue, as it would only be at fork transition and only for these type of chains.

**jsign** 13:59
> Wouldn't the "in-protocol" deployment of the contract cause a state root change that we cannot "persist" the stateless way? Maybe I'm not fully getting this EIP
If in that theoretical chain they define in the spec to do an automatic deployment if doesn't exist, I wouldn't imagine why a stateful-EL and a stateless-EL would differ in the state new state root (e.g. imagine there is no txs in that transition block -- both would insert just this new contract and should result in the same root, no?).

**deme1744** 14:00
Yes, if both do it in protocol it is fine.

**deme1744** 14:01
I just didn't find any code in specs related to that

**deme1744** 14:01
But maybe I am not looking at the right tag

**jsign** 14:02
AFAIK there isn't, thus why you had that executionWitness mismatch. It is always added into genesis state for Amsterdam.

**deme1744** 14:04
I guess there also isn't any in the stateful part is what you mean? I guess I'm a bit off on this because our nimbus implementation does make this in protocol change if the contract is not there, so yeah

**jsign** 14:05
> our nimbus implementation does make this in protocol change if the contract is not there
Technically this isn't complying with what EEST specs define.

**deme1744** 14:05
Yeah, I agree. I'm only finding out about this as we speak 😛

**jsign** 14:05
But maybe the code was done from the EIP definition which is maybe a bit confusing leaving the door open on how that contract gets deployed.

**deme1744** 14:06
But I'm also not fully understanding the EIP, in the sense of when does a client need to do this now, if it is a MUST for clients to add this or not. 

`A chain may satisfy this requirement by any means that results in the account above: deploying the factory with an ordinary transaction (for example, its keyless creation transaction) where the chain’s gas parameters permit it, including the account in the genesis state, or inserting it via an irregular state transition. Regardless of the method used, the resulting FACTORY_ADDRESS account MUST have the runtime code specified above. `

The `may` there makes it sound like it is optional? but it isn't really because the part that is only optional is on how a chain does it. 

But so how do chains individually decide here? I guess nimbus has it in there to be sure it always gets deployed if it isn't there by other means (genesis or via earlier tx).

**jsign** 14:08
> The may there makes it sound like it is optional? but it isn't really because the part that is only optional is on how a chain does it. 
Yeah, I think I agree with you here.

**jsign** 14:09
On monday I can ping someone from the EIP authors to double check -- prefer not to ping people on a Saturday 😄

**deme1744** 14:11
Yeah, sounds good. Sorry for my ping to you on this. I forgot it was saturday for a moment there 😅

**jsign** 14:11
I'm actually wonder if Nimbus will be the only one doing that extra lookup... I suspect other clients might have include that too since seems the safest thing todo

**jsign** 14:12
Prob we'll know soon when people run the v0.6.0 tests (v0.6.0 works the same as v0.5.0 since is how EEST implemented the EIP)

**deme1744** 14:13
Well, the only reason this triggered for me was because we had witness tracking happening on that access.

**deme1744** 14:13
A client could still have this in there but without the witness triggering, and it wouldn't be noticed

**deme1744** 14:14
Because I think all tests run with the contract already in pre-state? I didn't look into details

**jsign** 14:14
I think so yes.

**deme1744** 14:14
So it doesn't actually ever trigger the code path where at fork transition it needs to deploy it

**jsign** 14:14
Correct. It is assume is already deployed ( since in mainnet we already know [is the case](https://etherscan.io/address/0x4e59b44847b379578588920ca78fbf26c0b4956c), so for Ethereum in theory doesn't make sense to do it)

**deme1744** 14:15
Alright, but I at least can fix the tests.
The rest is to follow up I guess on the exact implementation of that EIP


### 2026-07-13

**deme1744** 16:18
Regarding this, I just checked go-ethereum and the contract deployment is also implemented there: https://github.com/ethereum/go-ethereum/blob/master/consensus/misc/eip7997.go#L40
It makes sense also as what else is the point of that EIP. 

I didn't check other clients.

**jsign** 16:29
<@892053833121923094> do you have some opinion about this discussion?

TL;DR a bit to help reading all history necessarily:
- 7997 implemented in the eest specs does not deploy the contract since we already know it exists in mainnet (AFAIK, please correct me if wrong)
- Nimbus and apparently Geth do not do what the spec says reg deploying the contract if doesn't exist. They do a lookup and deploy it if necessary.

That last point is technically a state lookup access that gets visible in the executionWitness construction, and different from EEST executionWitness since that "deploy if necessary" apparently isn't there.

LMK your thoughts about this!


### 2026-07-14

**marioevz** 08:09
Thanks, we did not implement the negative case (contract not being there) in eels because afaik it requires knowing in the transition tool interface whether the block being processed is the fork activation block or not, and this functionality is not implemented. Does this affect the witness only and not the BAL?

**jsign** 14:26
Did some research about this in the Geth codebase.

This [ApplyEIP7997(..)](https://github.com/ethereum/go-ethereum/blob/6e6fcef0ba6cbf3768706b42845cec5a9e99499a/consensus/misc/eip7997.go#L30) gets executed before Geth activates "BAL tracking" -- so for them, this extra lookup is not captured in BALs. Which I imagine makes sense with all the current testing status of Geth reg Amsterdam. Not sure if this was intentional or not; but I guess makes sense.

For execution witness, this is lookup appears as an extra MPT nodes added to `executionWitness.state` yes.  Looks like Geth has two separate mechanism to add stuff into BALs and executionWitness -- not sure I would recommend this in general for EL implemetnations since in EEST we intentionally use the same state tracker for both BAL and executionWitness to be coherent.

I actually ran a fixture from EIP-8025 for a transition fork, and indeed see Geth adding this extra lookup there.

So TL;DR for Geth:
1. Yes, they do this lookup to see if they have to deploy the factory contract automatically (this is not exactly what EEST Amsterdam spec define IIUC).
2. This state lookup is not detected for BALs, since "BAL tracking activation" happens after this `ApplyEIP3997(...)` call.
3. This state lookup it is detected and results in a different `executionWitness.state` extra item(s) addition, since Geth uses their prefetcher for executionWitness construction -- so it doesn't depend on the "BAL mechanism".

The good part is that this is detected by the executionWitness EEST test runs in BPO2ToAmsterdamAt15k cases... I guess eventually we would need to figure out how this situation should be handeled.
IIUC, technically, if EEST does not define this lookup, then that's the source of truth and should be "removed" somehow from Geth detection or similar.

**jsign** 14:26
I imagine for Nimbus might happen something similar, although <@510413979080720385> might confirm on his side.

**deme1744** 14:43
Yes, so in Nimbus we have the same behaviour as Geth basically. BALs exclude it, the witness tracking does not (our tracking is currently also separated like geth)
I have a PR ready with a fix so that witness tracking is also not yet enabled on that EIP7997 related access. But I'm awaiting with merging that until its agreed that we omit it from the witness.

**jsign** 14:46
These situations where things are "too open" to EL implementations feels quite dangerous to me

**jsign** 14:46
Looks like ELs not always follows exactly what EEST spec define?

**deme1744** 14:46
Seems like it...

**deme1744** 14:47
Side note: As mentioned we also do the witness tracking and bal tracking separately, and yes I have also already realized that it would keep us from shooting us in the foot over and over again if we were to get that together. It is however historically like this, and has to do with witness tracking being there before BAL already (and the old witness format with keys), etc.

I do want to eventually get that better, but I first want to focus just getting our current implementation fully working with all test cases.


### 2026-07-17

**deme1744** 08:39
Any update on this? Do we go with not accounting those EIP7997 related accesses as per current spec? Do other clients agree with this?

**marioevz** 12:09
I think this should be discussed in ACD at some point. Just adding this lookup at the fork boundary requires some refactoring in EELS for us to be able to tell the T8N that it's the first block of the fork, and it's not worth it in my opinion.

I would prefer that this EIP becomes completely informational and the irregular state transition suggestion is removed, sort of like a warning that if your chain is starting at amsterdam fork from genesis, or transition to it, you need to make sure that the pre-allocation contains this contract at the correct address.

**marioevz** 12:51
Suggestion PR: https://github.com/ethereum/EIPs/pull/11952/changes

**deme1744** 13:03
Yes, I don't mind that much whether or not we add the irregular state transition (although in general having those accesses in the witness is rather useless, so I'd prefer not to have those) , but at least your PR makes it unambiguously clear how it should work. And brings spec and EIP in line.


### 2026-07-22

**jsign** 17:44
<@892053833121923094> <@510413979080720385> replied here https://github.com/ethereum/execution-specs/pull/3200#issuecomment-5049399590! (thx deme for cc)


### 2026-07-24

**jsign** 17:32
Looks like the conclusion was "leave things as they are"? 🤔


### 2026-07-27

**marioevz** 17:14
As of this PR: https://github.com/ethereum/EIPs/pull/11952
and close the two follow up PRs


### 2026-07-28

**deme1744** 10:54
After seeing ACDT outcome, I've created a PR in nimbus to remove the "apply EIP7997" logic. So soon this should be no longer an issue for our zkevm side of testing either.


## Thread: @ignacio (jsign) are we getting a


### 2026-06-24

**jsign** 16:47
I was just thinking of this -- first plan was getting on top of latest devnet-5 stuff, but maybe doesn't make much sense and we should jump directly to devnet-6. but the devnet isn't up yet afaik (https://ethpandaops.io/networks/)

**jsign** 16:48
Maybe that's fine and we can still do it. No R2 bucket will be available until that.
Just feel being so in bleeding edge of unlaunched network can create a lot of noise in seeing failing things for non-zkevm related reasons/changes

**jsign** 16:49
Maybe the reasonable thing is wait or the network to be up and reasonably healthy, and then do a tests-zkevm@... on top of devnet-6.

**qu0b** 16:49
we're still waiting on some clients

**jsign** 16:50
makes sense. so then prob we'll wait 👍


### 2026-06-25

**barnabasbusa** 09:09
welcome to the bleeding edge lads

**omerfirmak** 09:31
<@774033563732541451> , do you think you can extend your r2 bucket work to expose a WS stream of `statelessInput` bytes for new blocks on devnets? So we can execute devnet block in real time.

**jsign** 12:39
Maybe -- although my original intention is that the R2 bucket is more like a batch-pull style archive of "batches" not blocks.

But the rockstar at the infra level should be `zkboost` for RTP and the only way to strengthen that is using it. This tool I did was for having this R2 bucket idea sooner without putting much pressure on touching `zkboost` yet.
My idea is that this "upload blocks input (or batches of them) to an R2 bucket" is some feature we can add to zkboost, so we keep things simple at infra level. 

I worked around it now with doing it in `zkevm-benchmark-workload` simply because we are simplifying some relationships between `ere-guests`, `zkboost`, `zkevm-benchmark-workload` -- but ideally we should aim or as least and simple infra as possible. I already chatted about this with <@466102668138512394> , just that we're still in puting some things in the right place to minimize long term repo and infra complexity and duplication.

So a very long answer to say: "maybe" but prob this archiving feature might be in zkboost, which can use soon for devnets and think from there.


## Thread: @ignacio (jsign) hey. for the


### 2026-05-22

**jsign** 21:10
Yep.

**jsign** 21:11
BTW, if you have a runnable ELF for Zisk that passes at least some of the zkevm@v0.4.1 release, I'm quite interested in it. I've setup a Hive-like runner for guest programs, so I could try it out :)

**0xrubo** 21:13
i just run those zkevm tests on x64 machine just to see how our stateless execution is doing -- it passed 1383 out of 1395. i can provide you the elf to try play around on zisk if you wish.

**jsign** 21:14
Nice that would be awesome.

**jsign** 21:14
Can you compile for zisk v0.18.0?

**0xrubo** 21:15
sure, we already migrated to v0.18.0

**0xrubo** 21:15
how to send it to you?

**jsign** 21:15
Whatever way you prefer. You can send me a link to it (here or via DM, whatever is good to you)

**jsign** 21:22
BTW, would be possible that the Nethermind repo could create zkEVM releases which publish these ELF as artifacts?
Ideally we would like to make ere-guests detect new releases and pull the ELF and re-publish so we have a central repository for ELFs. (e.g. publish some `guest-program_ziskv0.18.0.elf` or similar (prob we have to think the naming a bit more)).

(Not required for this ELF, you can send me any link -- mostly for your awareness of the pipeline we would like to have)

**0xrubo** 21:28
sure, we plan to include it with regular releases when we're satisfied with the quality -- passing these tests 100% would be it (it's 99%, we fail 12). or you mean a separate, zkevm-dedicated release pipeline?

**jsign** 21:31
Any kind of release should be good for us if has the required artifact.

I was thinking of a separate release than regular re-execution Nethermind since prob that makes it more clear/easier to do a new release of the guest program without adding noise for regular Nethermind users? (IIUC what you meant by "regular releases") (and viceversa)

**jsign** 21:32
But whatever feels good to you is fine. Maybe we might only have some opinionated take on how to name stuff (mostly to standarize the naming convention, but we can decide that later cc <@466102668138512394>  for visiblity)

**0xrubo** 21:36
you got me right on regular releases. given that zkevm stuff moves/changes faster at the moment and also it depends on zkvm releases (zisk for us), your suggestion of a dedicated release flow makes a lot of sense


### 2026-05-24

**lukaszrozmej** 08:49
<@912415191067676693> let's discuss internally with <@1009418255913472000> and maybe <@758579010027782144>  on the details, but I agree that we might want to decouple them.


### 2026-06-09

**omerfirmak** 13:43
what to do with blocks that don't have those, are we supposed to just skip them?

**jsign** 13:53
Yes. There aren't that many cases IIRC -- mostly some weird EEST fixtures that violate max-lengths of CL lists (e.g. more withdrawals than allowed etc, so can't strictly be serialized in the CL defined SSZ inputs)


## Thread: @ignacio (jsign) hey. to benchmark


### 2026-07-03

**jsign** 11:51
We are soon moving away from `witness-generator-cli` and rely on EEST fixtures also for benchmarks. The idea is that `zkevm-releases@...` have both tests and benchmarks (the latter filled with geth t8n).

That will provide a single format for everything and we can avoid this extra `witenss-generator-cli` tool since everything will be in the `statelessInputBytes` and `statelessOutputBytes` in the EEST fixtures.

For "live networks" `statelessInputBytes` generation, I would recomend using `witness-generator-spec-cli` which is a separate and simpler tool I created a week ago that uses a CL and EL RPCs to create the `statelessInputBytes` for a live network.

LMK if htat makes sense to you.

**0xrubo** 15:08
makes sense. you mean the exact json files for tests are gonna be used for benchmarks?

**jsign** 15:09
yep

**0xrubo** 15:09
so are files from v0.4.1 usable for benchmarks?

**jsign** 15:11
Benchmarks in EEST are just special tests files. The v0.4.1 release (or v0.5.0) doesn't yet have the benchmark fixtures.
But see this thread https://discord.com/channels/595666850260713488/1451216716062523507/1517623278397685940 and mostly in the end you ahve a v0.4.1 version of benchmarks filled with Geth that Omer validated as green.
That's last .tar I shared that he validated is exactly what we are talking about here

**0xrubo** 15:13
oh right, i forgot about it. so these files are generated with `witness-generator-spec-cli`?

**jsign** 15:14
Nop -- those files are created with EEST by using a special flag to fill the tests that allows to use an external t8n tool instead of the EEST Python one.
SO I used Geth to generate the execution witness for the EEST tests -- no `zkevm-benchmark-workload` repo involved for all that thread.

**jsign** 15:14
This `witness-generator-spec-cli` is only for creating `statelessInputBytes` for live networks by calling CL and EL RPCs.

**jsign** 15:14
My idea is to make this filling part of execution-specs CI release creation, so those fixtures are also part of releases.

**jsign** 15:15
I use that CLI only for the R2 bucket thinkg of `glamsterdam-devnet-5` stuff you saw the other day.

**jsign** 15:15
Lmk if this clarifies and connects all dots :)

**0xrubo** 15:20
yeah, seems so, thanks


## Thread: @ignacio (jsign) hola. how does [this


### 2026-05-12

**jsign** 15:57
The `NewPayloadRequest` is something defined in consensus-specs such that the hash_tree_root matches what the CL expects, not strictly EngineAPI definitions

**jsign** 15:58
This was a recent fix here https://github.com/ethereum/execution-specs/pull/2761

**jsign** 15:58
lmk if htis makes sense to you

**0xrubo** 15:59
to me, it would make more sense to keep zkevm input aligned with the engine api ssz format, so we use the same code

**0xrubo** 15:59
so far, this is the only one diverging

**0xrubo** 16:05
if engine api and zkevm data structures are gonna diverge more, that is one thing. if not, better to keep aligned.

**jsign** 16:07
Yeah they not being exactly the same is some tension that if you want to simplify the EL, you will ask the CL to have the other view for public input verification (since symmetrically they should know hte extra engine api format). so i think there might not be a free lunch solution

**jsign** 16:13
cc <@402080271563751435> if he might have an opinion from the CL side reg specs... mostly reg `NewPayloadRequest` might survive only for hte context of proving, so maybe there is some angle of potential justification on which side could be more flexible. although all this is might be quite subjective

**jsign** 16:14
i agree that the only field that has this divergence is the current one, maybe we can leave things as they are since is not a big difference for ELs to handle. but still agree worth raising this point to be aware; and maybe at some fork boundary the diff might be bigger and we can reevaluate. (thinking out loud here)

**0xrubo** 21:27
<@774033563732541451> are there any test vectors for statelessinput for the latest changes?

**jsign** 21:52
Planning to do a new release soon on top of [bal@v7.0.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v7.0.0)

**jsign** 22:03
<@912415191067676693> is releasing on top of bal@v7.0.0 sounds good to you? We're keeping the "policy" of targeting teh latest BAL release since prob most ELs are moving their main working branch there. (cc <@761154847432769577> <@510413979080720385>  <@281967554572976128> <@373533774752907275> )

**taulepton_** 22:08
Currently the stateless input uses the ssz version right? I think this is preferable. If I'm not mistaken the other representation is an artefact of the EL not having SSZ. Given that some EL's are now moving to support SSZ (I believe) we may consider changing the engineAPI to have a unified SSZ based standard.

**jsign** 22:15
I'm not sure the EngineAPI representation is related to SSZ not present in the EL, since the bytes are mainly a more neutral encoding of requests (~`TYPE_BYTE || concat(serialize(item) for item)`).   I suspect this was done since the thing the EL does in the EngineAPI is just sha256-it as is to put it as block header field for later verification.

**jsign** 22:15
but i agree we can wait a bit to see what happens with SSZ efforts in EngineAPI and see then if anything about this is changed

**jsign** 22:17
Thinking further: maybe is because if we add new types for requests, the EngineAPI remains quite stable since receives bytes and the only thing it does is sha256 so that's enough

**0xrubo** 22:21
> the only thing it does is sha256 so that's enough
right, that's why bytes are opaque to exec client. that is why i wanted to have them the same for guest input but maybe they will come in handy in the future. you may know more here.

**0xrubo** 22:22
yes, it is. i assume you release them tomorrow for the breakout

**jsign** 22:23
I've to do some rebasings on some branchings and tests things a bit. But will be tomorrow (not sure exactly if before or after the breakout)

**jsign** 22:24
No extra insight from my side apart from just seeing it as a CL / EL  (verifier vs prover) preference (something out of ordinary is pushed to some side in either case).

**0xrubo** 22:26
yeah, unification is quite welcome

**taulepton_** 22:26
I think this EIP provides the motivation behind the encoding standard:
```
By having the bytes of request_data array from second byte on be opaque bytes, rather than an RLP (or other encoding) list, we can support different encoding formats for the request payload in the future such as SSZ, LEB128, or a fixed width format.
```

https://eips.ethereum.org/EIPS/eip-7685

**0xrubo** 22:27
correct

**taulepton_** 22:29
Looks as if maybe there was already some expectation to move to SSZ in the future

**jsign** 22:29
Wise people 😄


### 2026-05-13

**0xrubo** 12:41
after digesting this a bit more, i think having execution requests as an opaque byte array for zkvm guests is a better choice. here's why. previously, we were taking  the byte array and computing the hash. now, we have to decode ssz, construct an object, then encode that object to a byte array to compute hash. thus, it's nothing but a burden on the guest app in an already very limited environment. it would make more sense if those structures were usable in the guest. do i miss something?

**jsign** 13:38
Yes, for the EL is easier to receive the bytes and operate with them.. but the tension as I mentioned erlier is with proof verifier that is the CL.  The CL have to verify the `hash_tree_root(...)` of `NewPayloadRequest`. Today we stick with `NewPayloadRequest` definition of `consensus-specs` since we want the "API" for CLs (which are main proof users) is as smooth as possible.

If we make this change to help the guest program side, now the CL have to create a separate definition of `NewPayloadRequest` which is different from `consensus-specs` -- while that a priori can simply be to encode the requests in those opaque bytes, I think this has other implications since in theory zkCLs must not require the full `NewPayloadRequest` to check public input (i.e. that means always having to download the full block, which increases "linearly" with gas limit increases).  The idea is that they can only work with `NewPayloadRequestHeader` since `hash_tree_root(NewPayloadRequestHeader) == hash_tree_root(NewPaylaodRequest)` . If we change `NewPayloadRequest` definition from `consensus-specs` to something else, we must be sure we aren't complicating how `NewPayloadRequestHeader` is provided at the CL layer. 

If this isn't a big deal for CL, I personally don't have any prob with doing the change.

prob <@402080271563751435> can have a more detailed opinion on this CL point (i.e. `NewPaylaodRequestHeader` consequences)
(cc <@531934490826768418>  too since I think he can also help us with this!)

**taulepton_** 13:43
Added a task to review the implications from the perspective of “transaction-less” payload validation. Will provide feedback when I’ve reviewed. 

That makes me think actually is there a canonical term for payload validation in absence of the full payload body 🤔

**taulepton_** 13:43
Out of interest what is the typical size for this data?

**taulepton_** 13:54
It would be good to understand how much additional prover work this additional encoding step introduces. I think this boils down to a balance of simplicity in CL / EL + efficiency trade off. 

My first impression is that keep as is with ssz will make things simpler on aggregate. Providing it’s not a big source of inefficiency in the guest. Furthermore if we intend on standardising the engine API to use SSZ then it should disappear in the future?

**0xrubo** 15:02
just to clarify -- my goal is to reduce the amount of work the guest has to do. generally, i see a tendency to add some extra bits to guests here and there with the justification that it's not a big deal compared to the EVM execution. and that's right. but on the other, it's like in the grocery store, where you pick a handful of $5 items and end up with $100 bill 😉

**taulepton_** 16:36
Agree with the sentiment on this. I think this case is a little unique in that the implications for the CL side in terms of complexity may justify keeping this one in the basket 😅


## Thread: @ignacio (jsign) i believe [these](


### 2026-07-08

**jsign** 18:32
Yes, correct. I'm planning to update things a bit to start targeting v0.5.0 which was released some days ago. Trying to find some time to start with that so we have runs for the latest release.

**0xrubo** 18:32
we pass v0.5.0 but it's not in the main branch yet

**0xrubo** 18:33
so, those are on v0.4.1?

**jsign** 19:21
Current last run in the dashboard are still v0.4.1 yes.

**jsign** 19:22
Reg including Nethermind, I would prefer to start with executionWitness compliance rather than the guest program until we publish the rubric for guest programs (so added new ones is coherent).

**jsign** 19:23
Does nethermind has a branch for glamsterdam-devnet-6 with a engine_newPayloadWithWitness ?

**0xrubo** 19:26
yes, it does

**0xrubo** 19:27
must be [this](https://github.com/NethermindEth/nethermind/tree/glamsterdam-devnet-6)

**jsign** 19:28
thanks! will try to include when i can resume this work to update to v0.5.0

**0xrubo** 19:29
so which json should i update now? or you mean you'll take care?

**jsign** 19:48
Let me take care to try some thing locally first, since running in CI is very slow. I can ping you whenever I have some news reg this or any questions 🙏

**0xrubo** 19:50
thanks

**jsign** 21:29
I see that glamsterdam-devnet-7  is planned to be launched soon and prob will be the last devnet.
Maybe I'll make a release soon on top of that new one and we can wait for that one to run tests in dashboard (i.e. skip v0.5.0 (which is devnet-6) as target for new runs)


### 2026-07-10

**0xrubo** 11:19
you now can use our master branch for the glamsterdam devnet 6, it passes v0.5.0 tests

**jsign** 16:34
Okay, v0.6.0 is out.. so prob will wait for `glamsterdam-devnet-7` corresponding branches for trying out executionWitness construction runs in the dashboards. LMK whenever/if-you-know nethermind has a corresponding branch for that devnet stableish.


### 2026-07-11

**0xrubo** 09:20
thanks, i'll check out. we do have the [devnet7 branch](https://github.com/NethermindEth/nethermind/tree/glamsterdam-devnet-7), but i'm not sure how stable it is


### 2026-07-21

**jsign** 14:33
<@912415191067676693> lost a bit the thread where I pointed out some missing EngineAPI (`engine_newPayloadWithWitnessV{4,5}` in Nethermind for `glamsterdam-devnet-7` to be included for executionWitness compliance tests for https://eth-act.github.io/eest-execution-witness-dashboard/#/group/tests-zkevm%20v0.6.2

I think you pinged a teammate; but yea can't find the thread 😅  In any case just pinging here again whenever that is ready lmk so I can try it out.

**0xrubo** 14:53
[here you go](https://discord.com/channels/595666850260713488/1516884559797551204/1526667735902195732) 🙂

**jsign** 14:55
ah ty. let's continue there 😅


## Thread: @ignacio (jsign) we just [fixed a bug


### 2026-09-24

**jsign** 19:58
uhm, i was checking the original [Reth optimization around this hint idea](https://github.com/paradigmxyz/stateless/blob/e3edc40a2dae527710d0ea18226384faff09a165/crates/stateless/src/recover_block.rs#L57-L78) but noticed they don't do the y-parity check I explained in the spec... so I think that was buggy.  Also see now that this code [was removed recently](https://github.com/paradigmxyz/stateless/pull/36), and they're back to full recovery.

So.. yeah, i think the current `zkvm_secp256k1_verify(..)` in the standards, we can't fully exploit this hint idea without including an extra precompile like `zkvm_secp256k1_verify_with_recovery_id(signing_hash, signature_rs, hinted_pubkey, recovery_id) -> bool` or similar.

But before proposing that prob it is worth double-checking again how much cost in mainnet blocks are for `zkvm_secp256k1_verify(..)` as is...
If we note that this is still a low % of cost, maybe this new precompile isn't worth it and we can remove `pub_keys` (woudn't oppose to that... hints in the input are a headache for the spec and testing 😅 )

**jsign** 20:00
Do you have handy the full zisk cost report for the cost you calcualte in PRs, and check how much comes from the tx signature verification? We can do some bigger dataset check anyway across different guests to conclude something eventually.

**jsign** 20:12
uhm, I think everyone is using `zkvm_secp256k1_ecrecover`... feels to me `zkvm_secp256k1_verify(..)` as is today (without the recover_id check or returning) isn't quite useful. not sure why this was added to the accelerators originally, might have to dig a bit more.
(this msg doesn't change the fact that if sig verif as is with ecrecover acc is small % of total cost, we could remove the `zkevm_secp256k1_verify(..)` and `pub_keys` hint)

**jsign** 20:22
cc-ing <@466102668138512394> because he was working on some frontend that can show each zkVM proving cost and maybe we already have some data on this. (if not we can plan too look further soon-tm)

**0xrubo** 22:36
makes sense. i'd rather drop the hint than add a new primitive for it, and the numbers seem to agree.  a verify with a recovery id could only cut into the ~1.6% accelerator part, and a real verify isn't free, so the saving would be less than that. the signing hash is needed by every sound option, so that part stays either way. that's before counting the ~65 bytes of input per tx the hint adds.
on `zkvm_secp256k1_verify`: our guest only uses `zkvm_secp256k1_ecrecover`, so we don't depend on it. i'm not sure what it was originally added for either.


### 2026-09-25

**han0110** 04:49
I remember the `pk` hint was added to avoid the additional verify inside recovery. `recover_from_prehash` of `ecdsa` (used by `k256`) verifies the signature again after it recovers the key, so it pays the scalar muls twice. The idea came from `zeth` and was introduced to `reth` in https://github.com/paradigmxyz/reth/pull/17841, some zkVM teams chose to patch the `ecdsa` crate to skip the extra verify e.g. SP1 did  https://github.com/sp1-patches/signatures/commit/5e71deeacc5b62f9cb79f772a94c9f6f36072bfe.

But since now all guests use `zkvm_secp256k1_ecrecover` that already avoids the additional verify, I think we can remove the `pk` hint and the `zkvm_secp256k1_verify` API, should simplify many things.

More details on the algo diff: ecrecover pays additional y-coordinate calculation, verify pays additional pk on-curve check, did a quick cost estimation locally, the net saving of verify is less than 1% of the whole ecrecover.

**jsign** 13:10
<@466102668138512394> thanks a lot for the checking!

**jsign** 13:10
Yep, prob I'll work on removing the `pub_keys` which will simplify many things! very nice

**jsign** 13:14
Thanks <@912415191067676693> for the heads up!

**deme1744** 16:39
Oh great, these were actually two open questions I still had while implementing recently the zkvm accelerators interface and public key usage/checks. 
I didn't really understand what the benefit of the public keys being passed in was (as using the verify-with-parity solution has almost no gain). And hence I also didn't see the point of the `zkvm_secp256k1_verify` call which ended up as only call not exposed in the accelerator interface of nimbus.

**jsign** 18:43
linking https://github.com/ethereum/execution-specs/pull/3652, and adjusted https://github.com/ethereum/execution-apis/pull/885 with an [extra commit](https://github.com/ethereum/execution-apis/commit/40924d49a7edecebe4ebc430042d1d6f95a86b8a).


## Thread: @ignacio (jsign) what's the intention


### 2026-05-27

**jsign** 20:05
Yes, the main goal of `public_keys` is to assist the guest program in verifying faster the transaction signatures. 

This is an optimization idea we benchmarked last year, originally used by Risc0 in their Reth guest program fork.

A bit of context and links:
- Applying this optimization idea to Reth https://github.com/paradigmxyz/reth/pull/17841
- Benchmarks I did with that optimization on https://github.com/eth-act/zkevm-benchmark-workload/pull/185 (~20% speedup)

So TL;DR is that is for allowing a decent double digit % speedup in guest programs, based on verifying a signature knowing the public key is faster than doing a ful ecrecover.

**0xrubo** 20:07
can i count on always having them for each tx? i presume their indices are the same, right? so if no pub key, it fails the execution, right?

**jsign** 20:07
Yes, it must be always be a 1:1 match with the tx list. No matter if the tx fails or not. No dedupe, index match exactly always.

**0xrubo** 20:08
great. to reiterate -- if no key found, it fails instead of trying to recover address itself

**jsign** 20:09
By "no key found" you mean the lengths of txs list and pub_keys not matching?

**0xrubo** 20:09
yeah. or say pub key is invalid

**jsign** 20:09
Yes, on both cases is an invalid stateless execution. (i.e. bad guest program input)


## Thread: @ignacio (jsign) when it comes to


### 2026-05-26

**jsign** 20:11
The `ChainConfig` is defined as:
```
class ChainConfig:
    chain_id: U64
    active_fork: ForkConfig
```
With `chain_id` you could identify which network is being targeted, although we don't strictly need to be aware of "semantics" in the guest program but only required it for proper tx signature verification.
Then we have a single `active_fork`, so it is not possible to "have more forks activatoins" (IIUC what you're saying). There is no point of having more than one fork activation in the `ChainConfig` in the guest program because it always validates a single block, so there is no "pass fork boundary" situation.

LMK if this makes sense or maybe I'm missing something in your question.

**0xrubo** 20:14
makes sense. maybe our implementation specifics make it a bit harder. `SszOptionalForkActivationValue` is a list, so it allows multiple items -- is it to bypass some ssz limitations?

**0xrubo** 20:15
i see its max is 1 but that can be changed 🙂

**jsign** 20:15
Ah no, that list is a list with max length of 1. So yes, is mainly to have optionals in SSZ

**jsign** 20:17
Just in case, note that type is only used here:
```
class SszForkActivation(Container):
    """SSZ container mirroring ``ForkActivation``."""

    block_number: SszOptionalForkActivationValue
    timestamp: SszOptionalForkActivationValue
```
(optionals there since fork activation in theory can be blocknum or timestamp based)

It is not related to potentially accepting more htan one `ForkConfig` or similar (i.e. `active_fork` it is not a list as shown in my first msg).

**0xrubo** 20:19
sure

**kevaundray** 20:28
For active_fork, I guess the main case to analyse for sanity would be something like: block 100 is glamsterdam and block 101 is hegota

Block 100 would use a different chain config than block 101 here, it would be up to the validator and prover to switch to the new chain config at block 101

**jsign** 20:32
Correct. This is currently the expectation:
- prover: must switch to the new `active_fork` in block 101
- verifier: must swithc the public input expectation to the new `active_fork` in block 101.

The current design is basically providing to the guest program the minimal information needed, since both active forks aren't strictly needed. Supporting a list would mainly mean avoiding the "switch" logic on both prover/verifier at fork boundary, yes.

**jsign** 20:33
Maybe wheenver there is proper impl on the CL side reg public input verification, we could get some feedback if there is any friction on this, and if feels properly justified to having to deserialize a bigger chain config on the guest program side .

**kevaundray** 20:37
Makes sense, I think the simpler approach you went for is better. 

It’s possible but maybe not advised to also say that a guest program only supports one fork at a time. This would simplify the guest program since it doesn’t need information about fork-1 but it means that the validator will need two different guest programs, one for block 100(glamsterdam) and then they switch to another for block 101(hegota)

**jsign** 20:38
Uhm, yeah I wasn't thinking of advising to support only one fork. Feels that would complicate things a bit on the CL side reg verification keys

**kevaundray** 20:38
(not saying this is a good approach, since as you mentioned, we don’t know where the friction will be)

**kevaundray** 20:38
Yeah exactly re two verification keys

**0xrubo** 22:47
i got confused -- we have both active fork and activation. what's the point of activation here? if the fork is not active, then what?

**0xrubo** 22:49
btw, i guess those bpo3 to 5 should now come after amsterdam, shouldn't they?

**jsign** 23:45
```
@slotted_freezable
@dataclass
class ForkConfig:
    fork: ProtocolFork
    activation: ForkActivation
    blob_schedule: BlobSchedule | None
```

The `activation` is signaling at which blocknum or timestamp the (supposedly) active fork got activated.
If the guest program receives a block with a timestamp (or blocknum) before that value, the guest program must fail signaling there is a misconfiguration from the prover side.

We could drop `activation` and always assume the provided fork always corresponds to the provided block to prove. I decided mainly to keep it since the activation condition is part of chain configs already used in normal ELs (so not diverge much from mirroing it as I did generally), and just leave the check as a free-ish safety guard.

**jsign** 23:47
bpos are also defined as protocol forks yes. https://github.com/ethereum/execution-specs/blob/044a515553e44e9458825a87409193f9d1d101af/src/ethereum/forks/amsterdam/stateless.py#L83-L112
so mainly they rules mainly materialize in BlobSchedule` changes but not other protocol upgrades

**jsign** 23:51
For completeness, note that this safetyguard only covers "one half" of potential misconfig (i.e. blcok being earlier than activation, which is some mistake from the prover). If there is a new scheduled fork in the future, and the prover is misconfiged reg not knowing about that, then the guest program can't know that the block isn't supposed to be in a future fork.

From the proof verifier side (CL), the public input verification should expect a ChainConfig that isn't the one that the prover used thus the proof verification would fail.

**jsign** 23:57
Hopefully the above isn't confusing.

Maybe a clearer way to say it: the `ChainConfig` is a public input, thus the proof verifier has a direct check on which `ChainConfig` was used for the proof. The guest program always validates the block corresponds to that `ChainConfig`.

If the prover uses a wrong `ChainConfig` compared to CL network configuration expectations, it will be a direct "public input mismatch" (i.e. nobody cares if _only_ the proof `stateless_validation` says `True`, other public input fields also matter to accept the proof).


### 2026-05-27

**0xrubo** 07:53
i see but... exec client already have its internal configuration for the given chain id, including scheduled forks. so, exec client expects to receive just the chain id, and then it knows what to do -- no activation, blob schedule, or fork index needed. that's when it comes to public networks blocks like mainnet. when it's a test block like the one from fixtures, then exec client also needs fork id. for validation, it can pass used chain config like it does now.

**0xrubo** 08:02
what i'm saying is bpo3 to 5 now come after amsterdam in our configs while fixtures expect them before amsterdam. that's causing fork indexing mismatch. i can work around but that's what raised those questions in me, as i need a source of truth when it comes to contradicting info

**taulepton_** 10:24
When it comes to recursive proofs, how does the fork boundary logic work? Let's say I join the network at the weak checkpoint and then want to verify a recursive proof at the finalised checkpoint - how can we assert that the correct fork was active for all blocks in the range covered by the recursive proof?

**jsign** 12:14
> the problem starts when i receive a mainnet chain id and some extra data for test fixture input. how do i know whether someone passed me a test block with its config or a mainnet block with extra config?
Yep,  this is exactly the situation with EEST fixtures. 😄  The chain id that EEST fixtures use is `1` .

I would say that the guest program must do what was asked in the received inputs:
- If I received _only_ `chain_id == 1`, I look in a map with `chain_configs[1]` and use that  (or fail if not present).
- If I received `chain_id == 1` and an explicit fork config, then I do not use `chain_configs[1]` and simply accept the provided configuration.

Do you think this is problematic?

**0xrubo** 12:30
it is problematic, hence my questions 🙂 especially with fork index and activation together. maybe i have to ignore activation and use fork index only. i'll play around more and get back to you

**jsign** 12:32
sounds good!

**0xrubo** 22:03
i managed to convince nethermind to get along with the chainconfig. so if there's only chain id, it uses its default specs. otherwise, it tries to customize accordingly.

**jsign** 22:36
Nice! Does this mean taht the guest program input design as is today works for you? And in case we do the change to allow `ForkConfig` to be optional, then you could leverage both styles?

**0xrubo** 23:23
correct 😉


### 2026-05-28

**taulepton_** 00:46
Have you considered introducing an optional fork_schedule_id in the config. So you could have something like chain_id = 20, fork_schedule_id = 1. This could be useful for having multiple chains with different chain_ids (to be used for transaction singing) but the same fork schedule (schedule 1 = mainnet).

**jsign** 12:29
I think this could also be possible; I can imagine the use-case you're thinking are native-rollups that would have different chain_ids but always stick to the same forking schedule as mainnet?

**taulepton_** 13:12
yes thats the idea but not sure if it's too soon to optimise for that use case to be honest - just thinking out loud


## Thread: @ignacio (jsign) which tests are the


### 2026-07-08

**jsign** 17:14
Those are the guestProgram ones --- basically the tests-zkevm@v... releases for guest programs (`statelessInputBytes`/`statelessOutputBytes`).

**jsign** 17:44
I'll drop later the test that should catch the situation you mentioned in today breakout call, and we can try figuring out what might be happening in your  case

**jsign** 21:37
https://github.com/ethereum/execution-specs/blob/bd8c673552d957dbe9c9f3f2656b87201f5ae646/tests/amsterdam/eip8025_optional_proofs/test_witness_public_keys.py#L63-L133

Those two tests should be failing if you are not checking `pubkeys` field (the easiest one to see is L63 (the first one))


### 2026-07-09

**omerfirmak** 10:03
zevm says these blocks are invalid but only because it uses a different sender for these txns and ends up tripping on the witness validation.

**omerfirmak** 10:10
and it derives the sender by simply hashing the public key.

**omerfirmak** 10:13
tests should probably modify the signature instead of pk

**omerfirmak** 10:13
so that the block is only invalid if the guest does signature verification against pk or ecrecover

**jsign** 16:13
Ah so zevm actually uses `public_keys` but fails because of witness stuff. I though that you were ignoring `public_keys` so that didn't make sense to me (since the block is technically valid).

Uhm, yeah. So the current test is useful for a guest program that _does not_ use `pub_keys`. But for your case where you use it (and trust it), you're agreeing on the test output but not for the "right reason".

Yeah, for your case we would need a new test that leaves `pub_keys` correct, and tampers the signature... in theory that should catch earlier the no-check of `pub_keys` vs tx signatures. Although feels like making some surgery since the execution witness should be coherent with `pub_keys` public key (so you don't fail there), but at the same time not make the `block_hash` validation also be another reason for failing (since we tampered the tx signature).

This is a great example on how trying to help with stateless input "simple" hints for performance can open tricky doors reg correctness.

**jsign** 16:14
I would have to see how easy is to create this test in the testing framework, since it is changing stuff in a very precise way and making sure isn't failing because of other vacuous reasons

**omerfirmak** 16:30
> Uhm, yeah. So the current test is useful for a guest program that does not use pub_keys. But for your case where you use it (and trust it), you're agreeing on the test output but not for the "right reason".

I wonder if the block should be rejected only because the hint is wrong

**omerfirmak** 16:31
because guests could always fallback to ecrecover for invalid public key hints and continue validating the block

**jsign** 16:36
Uhm I think we should try to be strict about stateless input verification. If a guest program is fallbacking because `public_keys` is wrong, then something quite wrong happened in thep roving pipeline.

The whole point of having the `public_keys` is that is useful to verify the signatures faster and nto rely on ecrecover. Accepting that fallback mechanism feels to me prob means we should remove `public_keys` and accept the perf hit

**omerfirmak** 16:40
IMO, having hints is nice. But, again imo, it shouldn't be mandatory to use it or validate it if the guest is not using it.

**jsign** 19:08
If it isn't mandatory to validate it, feels a bit dangerous to me.

**jsign** 19:09
It means a guest program would validate a block in a malicious created pub_keys entry that does not match tx signatures (which would be wrong, it is like ignoring real tx signatures no?) (e.g. say the witness check wouldn't fail since it was also intetnionally crafted to avoid the failure)


### 2026-07-10

**omerfirmak** 14:31
of course, if the guest is making use of the pub_keys it should validate them against the signature (unlike zevm). I am just saying that I would prefer guests be able to ignore hints (in general, not just public_keys) if they don't really need them. but if you need guests to validate the hints as well (even if they don't use them), they have no other choice but to do that.

**omerfirmak** 14:32
I am just thinking out loud, I might be overlooking things.

**jsign** 15:22
I think if we are including perf hints at the spec level is because we know all guest programs must use them (e.g. in pubkeys keys should have an ~20% proving perf enhancement impact) -- so would be weird someone just ignores them 😅  I think if we reach that conclusion, I would rather prefer remove `pub_keys` or any perf hint that isn't properly justified. 

The hints add overhead, complexity, more test cases to cover coherency of some sort, etc.

**jsign** 15:22
> (e.g. in pubkeys keys should have an ~20% proving perf enhancement impact)
we can re-challenge this at some point -- but this was the conclusion about a year ago. more than happy if we conclude the perf improvement isn't required and we can simplify.

**omerfirmak** 18:57
if you expect the added hints to be universally useful, yeah it makes sense to force guests to validate them as well.


### 2026-07-21

**omerfirmak** 18:39
<@774033563732541451> , do you think it is worth adding pk hints for 7702 delegations as well?

**jsign** 18:51
Ah, sounds like a natural extension of the `public_keys` field in the `StatelessInputs`. I think we could eventually do it, but honestly the recent found gaps in how subtle things can go wrong if we don't do prper testing for any "hints" included in `StatelessInputs` make me doubt about adding more hints without proper justification of the proving impact of any hint-accelerated case to justify risks and testing work.

I think at some point might be useful to measure how much of this is a "prover killer risk" or how much impact has for an avg block and see if it is worth it.


## Thread: Also sharing some update reg


### 2026-02-18

**jsign** 14:08
cc <@592004585506340885> i think you were interested in proof verif times (iirc our last breakout call)
cc <@360491619402776577> reg the repricing dashboard i added gas/s throughput since i think you find that useful

**taulepton_** 14:11
What is the security level of the proofs? Are they standardised across provers?

**mariusvanderwijden** 14:19
Very cool!

**jsign** 14:20
<@402080271563751435>  They all have different security levels (and proof sizes which is also more apparent difference).

The cryptography team is working in standarizing the security bits with some milestones. They wrote a nice blog post some time ago on this roadmap https://blog.ethereum.org/2025/12/18/zkevm-security-foundations

**taulepton_** 14:21
Is it possible to add a security level to the verification dashboard for the different proof types?

**jsign** 14:22
Yes, I think I could ask what is the current claimed security level for each and add it as metadata. Can help dashboard intepretation feel more fair. Good suggestion!

**jtraglia** 16:01
Oh wow, both pages are great. Nice work. These times are very reasonable. Risc0 has quite the lead in verification times & proof size.


### 2026-02-19

**jsign** 15:31
<@402080271563751435>, added the security bits in the `Summary Statistics` table in the [verification dashboard](https://eth-act.github.io/zkevm-benchmark-runs/verification/).
I decided the dashboard to pull them at generation time  from [soundcalc](https://github.com/ethereum/soundcalc/blob/main/reports/summary.md) (mantained by the EF Cryptography team), as an unbiased source of truth for this. Some zkVMs are still working in their integration there, so their security bits will appear as soon as their PRs get merged. (George told me he has to update a bit this summary.md too)

**taulepton_** 15:33
<@774033563732541451> nice, wow very impressive from zisk


## Thread: As shared minutes ago in the zkEVM


### 2026-03-11

**jsign** 15:42
If any EL starts running tests or has questions, feel free to use this thread to chat.


## Thread: Bar for Ethereum compliant EL zk guest program


### 2026-05-18

**kevaundray** 15:37
Only these two for the guest program -- though its mainly the first one

**jsign** 15:42
<@628018527470616606>, I'm working now to have set up infra to easily configure EL branch to run all execution witness construction fixtures. But after that I'll do the same for guest program eest fixtures run, so we can have more clear view on how different stateful and stateless ELs pass on relevant fixtures. I'll keep everyone more up to date on how these integrations will work.

**lukaszrozmej** 17:11
Sure, currently <@1328762375255359632> is focusing on benchmark integration (bit problem of outdated zisk in benchmarks) and <@912415191067676693> is focusing on eest integration, currently in this branch: https://github.com/NethermindEth/nethermind/pull/11625

**jsign** 21:22
<@912415191067676693>, do you have plans to add a `engine_newPayloadWithWitnessV5`? 
(Basically same output as without witness, but has a `witness` field which is a blob with the RLP-encoded execution witness. (Whenever all the SSZ proposal settle, we'll also support the corresponding SSZ endpoint but for now targeting normal engine rpcs)). 

This is the only requirement so that we can include Nethermind in the upcoming execution witness generation fixtures runner, since we run all the tests via Hive. (i.e. `blockchain_test_engine` style).

**lukaszrozmej** 23:01
<@774033563732541451> we are working on adding this endpoint in https://github.com/NethermindEth/nethermind/pull/11623


### 2026-05-21

**lukaszrozmej** 08:44
<@774033563732541451> are there any test for this endpoint?

**jsign** 12:26
<@628018527470616606> , yes, we have all the releases in [zkevm@v0.4.1](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1). The .tar.gz has both `blockchain_test` and also `blockchain_test_engine`. The latter is the more appropiate one for EngineAPI runs.

I could also try running it since I've set up a Hive runner where I can configure EL branches and give it a go on a smaller set of fixtures -- is that PR above branch support normal `engine_newPayloadWithWitnessV5`  with JSON-RPC, or only SSZ mode? The former would be ideal since the latter is still in flux reg on how that will work in general.

**jsign** 12:59
<@628018527470616606> trying that branch above mainly makes the hive simulator skip all the test runs since I think `engine_newPayloadWithWitnessV5` via JSON-RPC isn't supported.
`21 May 12:56:39 | Error response handling JsonRpc Id:2 Method:engine_newPayloadWithWitnessV5 | Code: -32601 Message: The method 'engine_newPayloadWithWitnessV5' is not supported. `


## Thread: Beacon API PR


### 2026-04-29

**taulepton_** 10:58
I've opened the beacon node API PR to capture the methods introduced for EIP8025. 

Please provide review when possible: <@427491045308235776> <@774033563732541451> <@531934490826768418> <@412614104222531604>

**taulepton_** 10:58
https://github.com/ethereum/beacon-APIs/pull/569

**jsign** 13:09
lgtm! just left some nit comments.
maybe worth also <@466102668138512394> review since he has been closer to zkboost


### 2026-04-30

**han0110** 07:18
A note on the proof size limitation, currently only ZisK and Risc0 proof fit in 400 KiB (Airbender/SP1 ~1.3 MiB and OpenVM ~800 KiB), will see if there is a quick workaround to config them to produce smaller proofs.

**taulepton_** 10:21
Ahh good point, I had bumped the CL specs to 400KiB to support zisk - I wasn't mindful of the size of openVM / airbender proofs. Do you think we should take the max of these ~1.3MiB for now and then we can reduce later? cc: <@774033563732541451>

**han0110** 10:27
I think that’d make the testing easier for sure, but not sure if it makes the network bandwidth situation too far from the actual case

**jsign** 11:47
Agree with Han. I think we can bump the limit now to not block testing, and as we gain more confidence which are the zkVMs that will be used we can keep adjusting that limit to not get in the way. There is already a target (~300KiB), so in theory things should converge to that value eventually.

**taulepton_** 13:44
Cool so is 1.3 MiB sufficient for both Airbender and SP1 <@466102668138512394>?

**han0110** 13:55
Yes as far as I see, both at latest version takes ~1.21 MiB. Can't guarantee they don't change between versions tho, but I think 1.3 MiB is already very generous (if they grow more than that we could probably skip that version).

**taulepton_** 16:11
sounds good I'll open a PR to bump this in the spec. Thanks for flagging.


## Thread: BiB prototype


### 2026-06-29

**kevaundray** 08:20
Reading on mobile, but writeup looks great!

**qu0b** 08:21
do we need to include the BAL here?

**thegaram33** 08:23
Somewhat of an open question, I think we could consider dropping BAL.

This is the rationale from EIP-8142:

> Why BALs? While BALs are technically the output of executing transactions and could be recomputed, once zkEVM proofs become mandatory for consensus, validators no longer execute payloads. A malicious builder could publish a valid proof and withhold both the execution payload data and the BALs. This would prevent other builders from constructing subsequent blocks and prevent RPC providers from serving the full state. Including BALs in payload-blobs ensures they remain available.

**kevaundray** 08:39
I was thinking that in most cases, a builder would want to apply the BAL instead of re-executing the block, which is why it’s useful to have it always be available — I don’t have a strong opinion on taking it out given how hard it is to compute payload blob count with it

**kevaundray** 08:40
A different consideration is changing BALs so that it’s easier to know its size while building?

**thegaram33** 08:53
Two nice-to-haves:
1. Know the BAL size while building => We can predict `payload_blob_count` and make sure we don't go over the blob count limit.
2. Serialize BAL incrementally => We can pipeline block building and KZG proof computation.

Afaik any transaction can update the BAL, so structurally I'm not sure these are achievable.

But this could just be an implementation painpoint (not a blocker for BiB) because builders are already sophisticated entities.

**omerfirmak** 09:45
> Know the BAL size while building

Isn't it possible to incrementally calculate at least an upper bound? It shouldn't be hard to figure out how many entries a tx will add to BAL and how many additional worst-case-bytes that will correspond to.

**thegaram33** 10:13
Right, that's what I did in the prototype. It's doable, though the gap between the actual size and the upper bound might be large (mainly when transactions add overlapping BAL entries).

**omerfirmak** 11:41
> (mainly when transactions add overlapping BAL entries).

shouldn't it be possible to filter out those duplicates as well? Only uncertainty should come from rlp encoding specifics, like length encoding size changing etc, which should be fairly small.

**thegaram33** 12:03
Well the question is, can you do it fast enough so that it doesn't delay the block building process too much? In my tests the exact solution (computing/estimating full BAL size after each tx) is too slow, the current fast estimation is too inaccurate, there is probably some good middle ground in between.

**omerfirmak** 12:09
Weird, I would've expected it to be fairly cheap to do that. Maybe it is an ethrex thing that makes it harder to do cheaper.


## Thread: BiB_ Adding payload blob count to ExecutionPayload


### 2026-02-02

**kevaundray** 21:33
<@774033563732541451> github UX is killing me 😄

**kevaundray** 21:34
on this last comment: https://github.com/ethereum/EIPs/pull/11212#discussion_r2756186243

**kevaundray** 21:34
Why would ⁨`payload_kzg_commitments`⁩ be a public input?

**kevaundray** 21:38
In the current design, ⁨`payload_kzg_commitments`⁩ and ⁨`payload_kzg_proofs`⁩  are used to link the ⁨`ExecutionPayload`⁩ to ⁨`payload_kzg_commitments`⁩

Then we show that the first ⁨`payload_blob_count`⁩ version hashes link to ⁨`payload_kzg_commitments`⁩

Implying that the the first ⁨`payload_blob_count`⁩ version hashes link to the payload blobs

**jsign** 21:40
<@427491045308235776> , copying reply 😅 :
> Wouldn't be needed by the CL to connect the proof used kzg commitments of payload with whatever was DASed?
> 
> Mainly the same reason why type-3 verisoned hashes are public input since they're part of NewPayloadRequest (which is what we defined as public input) i.e. check that what was DASed is really what hte block asserted as used blobs.

**jsign** 21:40
LMK if makes sense

**kevaundray** 21:41
Does this imply that ⁨⁨`NewPayloadRequest`⁩⁩ has the kzg commitments for all blobs (including type-3)?

**jsign** 21:42
`NewPayloadRequest` already has the hashed kzg commitments for type3 txs.

**jsign** 21:42
From my perspective should also have the ones for payload

**jsign** 21:42
If not, how would hte CL know which kzg commitments were validated in the proof?

**kevaundray** 21:42
yep exactly

**kevaundray** 21:43
So the ⁨`expected_versioned_hashes`⁩ includes the payload blobs

**kevaundray** 21:43
But I don't see why the ⁨`payload_kzg_commitments`⁩ also needs to be a public input too

**kevaundray** 21:44
From the CLs perspective, they would not be any different than normal blobs

**jsign** 21:45
Sorry, i think i missed this line `    expected_blob_versioned_hashes: List[VersionedHash], # public input`

**jsign** 21:45
I think i originally read it as the already existing versioned hashes from type3 txs

**kevaundray** 21:45
Ahh right

**jsign** 21:46
So that includes type3 and payload versioned hashes, no?

**kevaundray** 21:46
yeah exactly

**jsign** 21:47
`    assert expected_blob_versioned_hashes[:n] == payload_versioned_hashes`
makes sense.

Although this code feels weirdish that i don't see where the [n:] existing checks are

**jsign** 21:47
but maybe that is somewhat implicit that that still exist before the `    return execute_payload(payload)`

**kevaundray** 21:48
Ah right, yeah I was being lazy and didn't want to add in all of the previous checks before BiB, I think a comment can be added to say "we are extending newPayload and the existing checks apply"

**jsign** 21:48
Sounds good!

**kevaundray** 21:49
Ah this would still mean that we would need a parameter to distinguish which of the ⁨`payload_blob_count`⁩ are for the payload blobs -- which can be done by adding it into ExecutionPayload or as something else

**jsign** 21:50
> which of the ⁨payload_blob_count⁩ are for the payload blobs
got a bit lost there

**kevaundray** 21:51
Ah in the case where we verify a proof and I know that these 10 version hashes correspond to the blob

**kevaundray** 21:51
But then I want to fetch the ones that correspond to only the payload blobs

**jsign** 21:52
Ah you mean for data fetching reasons for reconstruciton

**kevaundray** 21:52
For this, I would need to know the ⁨`payload_blob_count`⁩ so I can say get the first 3 blobs

**jsign** 21:52
Yeah, makes sense. From the guets program perspective you can avoid it since you have the private inputs as help. But as an external "data fetcher" needs, looks like you need it to know which one to pull

**kevaundray** 21:53
but perhaps it can just be an extra parameter and then the ExecutionPayload would be left untouched

**jsign** 21:54
So maybe something only at the CL outside execution payload?

**kevaundray** 21:54
yeah exactly

**kevaundray** 21:54
There would be a field in the EL block header, thats not in the ExecutionPayload, which I guess is fine

**jsign** 21:54
To triple check: So this would mean the only "change"  is no new fields in the NewPayloadRequest but only including pyaload versioned hashes in the already existing `versoined_hashes` field as prefixes

**kevaundray** 21:56
If we want to make ⁨`payload_blob_count`⁩ public, I think we would need to put it either in ExecutionPayload or in NewPayloadRequest

**kevaundray** 21:56
Though apart from that, the CL is left untouched

**jsign** 21:56
If it is in the EL block, it is already public (not in the sense of guets public input, but easily available)?

**jsign** 21:57
But yeah, maybe it is better to formally include it in the execution payload

**kevaundray** 21:58
Ah yeah that is true, so for blob retrieval, someone would need to fetch the corresponding EL block header to figure out the blob count

**jsign** 21:58
yeah

**jsign** 21:58
Technically since the proof proved the block_hash, it is indirectly commited

**kevaundray** 21:59
Right thats true, just thinking about the workflow for fetching the EL block header

**jsign** 21:59
But not sure if relyin on EL header for this is "nice" for CL layer

**jsign** 21:59
I would trust more a CL expert opinion on this front

**kevaundray** 22:00
Seems like it would be nicer if the CL knew, but payload retrieval would happen on the EL, since the EL knows how to convert those blobs back into the transactions

**jsign** 22:01
Yeah, this data is basically EL related

**kevaundray** 22:11
Just thinking out loud:

So I think one of the questions is: Will the nodes that want to do payload blob retrieval already have a working EL p2p?

If so, then they should already have the EL block headers. 
If they are zk-attesters though for example, then it becomes more convenient to have it in the ExecutionPayload, because they don't need an EL

**kevaundray** 22:13
okay still thinking

**jsign** 22:16
Makes sense, to not rely on an EL RPC for the use case I guess

**kevaundray** 22:16
Just thinking about the usecase where you download BALs + proofs

**jsign** 22:16
Note that BALs are not related to payload blobs no?

**kevaundray** 22:17
There was a comment in the EIP about whether they should go into payload blobs too -- I was thinking of the case where the BALs are not on lets say the ⁨`bals_topic`⁩ on the CL, so you need to get it from blobs

**jsign** 22:19
Mmm

**jsign** 22:20
Wondering how including BALs in the payload blobs would be managed reg "blob boundaries" if we only want to pull BALs and not tx or viceversa

**jsign** 22:20
maybe aren't part of the same payload blobs list

**kevaundray** 22:20
So in the case where the BALs is not on the fast path, the ⁨`bals_topic`⁩ , I think the node would then need to download payload blobs and reconstruct, though as a side note, perhaps we want to be smart here since we may want the BAL and not the transaction

**kevaundray** 22:21
Ah haha yeah same concern 😄

**kevaundray** 22:21
We could put the BALs first, if its less than a blob, then we download the BAL plus some of the payload data

**kevaundray** 22:22
then have a header on the first blob that tells us how big the BAL is and how big the payload is

**jsign** 22:23
so you would need to pull the first blob always, read the bal length, and from that derive the remaining blob count to pull for hte ocmplete BALs

**kevaundray** 22:23
yeah exactly -- though we need to pull the first blob always today because the first four bytes tells us how big the payload is

**jsign** 22:24
yeah but without BALs in payload blobs, you alreayd know how many blobs to pull withotu reading the first i.e. `payload_blob_count`

**kevaundray** 22:25
Ah yeah thats true

**jsign** 22:25
we could also have `payload_bal_blob_count` as a helper but maybe is wasted 4 bytes ha

**kevaundray** 22:25
Yeah 😄

**kevaundray** 22:26
I think thats not so bad, so payload_bal_blob_count and then in the first blob we still need to know how many bytes is for the BAL and how many for the payload

**jsign** 22:26
Would BAL reconstruction via blob be a perf concern maybe for the hw setup of entities interested in them?

**kevaundray** 22:27
I think ideally its the fallback case

**kevaundray** 22:27
And only one person needs to do it and then seed the bals gossip topic

**kevaundray** 23:13
<@774033563732541451> was thinking to maybe put it in NewPayloadRequest instead of in ExecutionPayload header, but ⁨`tree_hash_root`⁩ seems to be hashing the payload?

**jsign** 23:17
The public input we defined in EIP-8025 is the ⁨⁨`tree_hash_root`⁩⁩ of ⁨⁨`NewPayloadRequest`⁩⁩, so that means indirectly ⁨⁨`ExecutionPayload`⁩⁩ plus all the sidecar fields i.e. versioned_hashes, parent_beacon_root, requests.

**jsign** 23:19
https://github.com/eth-act/ere-guests/blob/a629f4937379a67263070e28324d7ff65ea4c401/crates/stateless-validator-common/src/new_payload_request.rs#L240-L246

**kevaundray** 23:21
Yeah was checking this out,  with ⁨`block_hash`⁩ we can have a proof reveal ⁨`parent_block_hash`⁩ and ⁨`child_block_hash`⁩ then its possible to link the previous proof with the current proof via blockhashes -- How does this work with NewPayloadRequest.tree_hash_root again?

**jsign** 23:23
ExecutionPayload has ⁨`block_hash`⁩ as a field

**jsign** 23:23
so you can still do that linking if you're interested

**kevaundray** 23:24
The attester/verifier would need to download the ExecutionPayload?

**kevaundray** 23:24
Ah hmm I guess this NewPayloadRequest will change for mandatory proofs, since an attester won't have the ExecutionPayload

**jsign** 23:25
⁨`hash_tree_root`⁩ is the SSZ commitment, so you can prove internal fields with merkle proofs

**jsign** 23:25
Ah remember that ⁨`hash_tree_root`⁩ of the ExecutionPayload is the same of the ExecutionPayloadHeader

**kevaundray** 23:26
Ah thats confusing 😄

**jsign** 23:26
The ExecutionPayloadHeader for the transactions have the hash_tree_root of the tx list

**jsign** 23:27
so ta the end of the day doing ⁨`hash_tree_root`⁩ of the ExecutionPayload you can think about it as calculating the ExecutionPayloadHeader and then do hash_tree_root again

**kevaundray** 23:27
So its skipping transactions, logs_bloom and withdrawals?

**jsign** 23:28
Nop, for withdrawals is the same thinking as with txs

**jsign** 23:29
logs bloom is an array of bytes tough so not a list

**jsign** 23:29
[attachment: image.png]

**jsign** 23:29
That ⁨⁨`Root`⁩⁩ type used in fields is ⁨⁨`hash_tree_root`⁩⁩ of the corresponding lists in the ExecutionPayload

**jsign** 23:30
So it is basically a tree. 
If you look it fro mthe ExecutionPayload perspective is a deeper tree -- but the "Top tree" is the ExecutionPayloadHeader angle of looking at it

**jsign** 23:31
(hopefully i'm not confusing you more)

**kevaundray** 23:32
Ah right, its not skipping fields

**jsign** 23:32
This is why ⁨⁨`hash_tree_root`⁩⁩ calcl from the guest program perspective using ExecutionPayload as public input works for 8025, since the CL has the ExecutionPaylaodHeader

**jsign** 23:32
Since both are teh same, all is good for public input verification from the CL side

**kevaundray** 23:32
The transaction list is tree_hash_root ed and it corresponds to the root in the header struct

**jsign** 23:34
Just to double check with you -- this won't be the case. The current strategy works fine for zkCL (mandatory proofs)

**kevaundray** 23:37
Yeah exactly, since tree hash root converts:

⁨```rust
struct NewPayloadRequest {
  payload: ExecutionPayload
}
```⁩

into

⁨```rust
struct NewPayloadRequest {
  header: ExecutionPayloadHeader
}
```⁩

Then into a single root

**jsign** 23:37
Yep

**kevaundray** 23:37
I think you would still need a proof for the block_hash no?

**jsign** 23:38
You would need a merkel proof for the ⁨`block_hash`⁩ field in the SSZ tree yes (with root = ⁨`hash_tree_root`⁩ we discussed so far)

**kevaundray** 23:39
yep, does that come with the proof?

**jsign** 23:39
Which proof?

**kevaundray** 23:39
the zkVM proof

**jsign** 23:39
Nop

**jsign** 23:40
When we had the ⁨`block_hash`⁩ and ⁨`parent_hash`⁩ as public inputs that was somewhat a lie too since we actually commited to sha256 of all public inputs or zkVM "public input" design reasons.

**jsign** 23:40
But I guess we could include it "manually" as part of the proof i.e. the preimage of the thing

**jsign** 23:40
When I replied "Nop" i mean as part of the proof constructed by zkVM SDKs

**jsign** 23:41
I remember Vitalik mentioning would be useful to be sure the ExecutionPayloadHeader is part of the proof in the L1 (which I guess could be a wrapper of hte zkVM SDK one)

**jsign** 23:41
Maybe would be useful to define a bit better this in some spec?

**jsign** 23:42
I think he was thinking for wallets or some use cases that could try to use the L1 proofs for other reasons

**jsign** 23:44
The CL gets this "preimage" (i.e. NewPayloadRequestHeader) by its own means, but this might not apply so easily for other cases (which I think is what you're thinking of?)

**kevaundray** 23:45
Ah I was thinking of the CL currently, ie the flow for it to get the preimage without downloading the whole payload

**jsign** 23:45
Isn't the ExecutionPayloadHeader planned to be pulled from the network?

**kevaundray** 23:45
In ePBS or something else?

**jsign** 23:46
ePBS yes

**kevaundray** 23:46
Yeah I think it is getting pulled, AFAICT it was being used for blind signing

**jsign** 23:46
Right for mevboost stuff

**kevaundray** 23:47
But I think it makes sense to add it back as a proper data structure instead of having a flat data structure

**kevaundray** 23:48
On our original question, so it would be okay to add payload_blob_count into ExecutionPayload technically in the ExecutionPayloadHeader. Though it seems we may need to think a bit more about how this public input flow works with PayloadBid -- does that sound correct?

**jsign** 23:50
Not sure yet if as part of ExecutionPayload or at the same level of ⁨⁨`versioned_hashes`⁩⁩ and other CL-related fields in ⁨⁨`NewPayloadRequest`⁩⁩

**jsign** 23:50
But I don't think that changes much the conclusion

**kevaundray** 23:50
Yeah was just writing that since I think we want to have the preimage for NewPayloadRequest, not just ExecutionPayload

**jsign** 23:50
> though it seems we may need to think a bit more about how this public input flow works with PayloadBid
👍

**jsign** 23:51
NewPayloadRequestHeader, no?

**kevaundray** 23:51
Ah yeah exactly

**kevaundray** 23:59
Still thinking 😄 -- It seems like it may be better to have the ssz proof arrive with the zkVM proof or we get to scenario where we receive the zkVM proof and then need to fetch the ssz proof from another source.

We then get the invariant that if a proof verifies as true, we have enough information to decide whether it should extend the current chain or not


### 2026-02-03

**jsign** 00:03
Is there any reason why you mention "ssz proof" instead of directly including the whole NewPayloadRequestHeader? (i.e. replace "ssz proof" by "NewPayloadRequestHeader" -- feels much more useful in general)

**jsign** 00:04
Maybe worrying about network waste if all proofs have this header?

**kevaundray** 00:04
Ah yeah it can be NewPayloadHeader too -- I was thinking of the case where we just had the ssz root and we created a ssz proof to show the block_hash is included

**kevaundray** 00:05
I think the Header size might be a small percentage of the proof

**kevaundray** 00:05
So probably better to do the header as you said

**jsign** 00:05
I think if we only want to show ⁨`block_hash`⁩ then a SSZ would amek sense -- but including the whole header feels like high ROI

**kevaundray** 00:08
I think this means we also don't care about the PayloadBid in ePBS; we can just introduce ExecutionPayloadHeader again and use that for linking the EL chain

**jsign** 00:10
I think Jihoon mentioned something like that back in the convo when we were brainstorming 8025 (reg header revival in teh spec)

**kevaundray** 00:31
Roughly summarizing since theres a lot of context:

**BiB**

- We discussed whether payload_blob_count is needed and concluded that we need it to distinguish between payload blobs and normal blobs for those that want to reconstruct the payload from blobs (fallback path)

- BALs will also be put into payload and we can introduce a ⁨`payload_bals_count`⁩ to specify which blobs the BALs occupies and which blobs the payload occupies. The first blob would still tell us the amount of bytes for each.

- Ideally we never use the blobs to get BALs or payloads; they would be on their respective gossip topics, but its not guaranteed.

- Then it was noted that it's possible to actually remove ⁨`payload_blob_count`⁩ from the ExecutionPayload, since it has been committed to in the EL block header, but it means that you will need to download the EL block header in the scenario where you can't get the BALs or payload from the fast path, in order to figure out which blobs correspond to the payload.

- For most nodes, like block builders this is okay, but if a node just wants to rely on the CL for BALs to update their state, then they would need the EL p2p to download the block header from blobs in the fallback path. So it seems better to have it in a CL accessible object.

- Then we moved onto where this count variable should go, should we leave it in the ExecutionPayload or in NewPayloadRequest

**kevaundray** 00:31
**NewPayloadRequest**

- In the guest program, we call ⁨`NewPayloadRequest.tree_hash_root()`⁩ NewPayloadRequest has an ExecutionPayload and that goes from ExecutionPayload -> ExecutionPayloadHeader -> Execution Payload Header root

- tree_hash_root  automatically does the above conversion, the transactions become tx_root = transactions.tree_hash_root() etc. All of the lists like transactions become roots and this is what ExecutionPayloadHeader is.

- The public input of the guest program is a single ssz tree_root, however to know if an EL block is valid, we need the block_hash that this root commits to

- The easiest way to do this is to attach the preimages to the root to the proof, this preimage is ⁨`NewPayloadRequestHeader`⁩

- A node would verify the proof and if true, they can be sure that the public input which is a ⁨`tree_root`⁩is correct. They would then call tree_hash_root on the ⁨`NewPayloadRequestHeader`⁩   object that came with the proof, to check that it equals the public input. They would then extract the block_hash from the ⁨`NewPayloadRequestHeader`⁩ object if all looks good.

**kevaundray** 00:34
In terms of action steps:

-  I guess it doesn't matter where the ⁨`payload_blob_count`⁩ variable goes unless I'm missing something 
- Can add BAL to blobs (theres a bal field in execution payload)

**jsign** 00:44
Great summary!

**taulepton_** 15:16
> Then it was noted that it's possible to actually remove ⁨payload_blob_count⁩ from the ExecutionPayload, since it has been committed to in the EL block header, but it means that you will need to download the EL block header in the scenario where you can't get the BALs or payload from the fast path, in order to figure out which blobs correspond to the payload.,

The EL block header is the EL representation of the ExecutionPayloadHeader. If the EL block header includes `payload_block_count`, then by design, the ExecutionPayloadHeader should include it as well, I believe. I don't think there's any dependency on the EL p2p.

> BALs will also be put into payload and we can introduce a ⁨payload_bals_count⁩ to specify which blobs the BALs occupies and which blobs the payload occupies. The first blob would still tell us the amount of bytes for each.

I've been giving BAL inclusion in blobs some thought. BAL's are not consensus critical in the same way that transactions are. They are an artefact for optimised re-execution. Omission of BALs can not result in a data withholding attack.  I'm questioning if there's any value in including BAL's in blobs. Possibly just wasting bandwidth. In any case, they can be produced from re-executing transactions on a re-execution node. I would be interested in understanding the size of BAL's. Just throwing this out there for discussion.

> The easiest way to do this is to attach the preimages to the root to the proof, this preimage is ⁨NewPayloadRequestHeader⁩,

In the current consensus specs we only process proofs associated with a request root for which we have received the ExecutionPayload or ExecutionPayloadHeader. I.e. we never process a proof unless we know the public input / request roots pre-image.

**taulepton_** 15:21
If we determine that it is preferable to include the `NewPayloadRequestHeader⁩` with the proof, then we may want to consider the introduction of a signed variant such that we can associate the proposer with the BeaconChain state (`SignedNewPayloadRequestHeader`)

**jih2nn** 15:28
I'm not following the recent discussion on BALs, but if it's about advancing the EL state without executing payload, you'd need an EL (or a lightweight EL, although I don't know how it is defined.) CL doesn't hold the EL state and BALs are just bytes for CL, i.e., CL doesn't know how to interpret BALs.

The idea of updating the EL state with state-diffs but without transaction execution touches partial statelessness IMO.

**taulepton_** 15:32
Yeah so my interpretation of BAL's is that for re-execution nodes they are an optimisation. I.e. you can preload state entries for all transactions and process them in parallel. 

For a lightweight EL, you can verify a proof of execution to assert that the BAL is correct and then update state from the BAL.

**kevaundray** 15:32
>  If the EL block header includes payload_block_count, then by design, the ExecutionPayloadHeader should include it as well, I believe.
This was my original assumption too, though I think the EL block header can have fields that the ExecutionPayloadHeader doesn't have -- tbf these are POW fields, though its unclear if the relationship always holds -- I guess we could define it as such

**taulepton_** 15:35
> This was my original assumption too, though I think the EL block header can have fields that the ExecutionPayloadHeader doesn't have -- tbf these are POW fields, though its unclear if the relationship always holds -- I guess we could define it as such

I think that would be cleaner than introducing an EL p2p dependency. I think the like-for-like mapping may not have been true pre-merge. But post-merge, I would assume it is, but I have not validated it myself personally.

**taulepton_** 15:40
By the way has anyone explored the idea of zk BAL's? The idea would be that instead of trying to prove block execution you just prove BAL correctness. I.e. a succinct state proof for the full BAL. Nodes would receive the BAL, re-execute transactions using the BAL and then update state. If state lookups + post root calculation >>> transaction re-execution then it may be an interesting idea. Just thinking out loud.

**kevaundray** 15:41
> I've been giving BAL inclusion in blobs some thought. BAL's are not consensus critical in the same way that transactions are. They are an artefact for optimised re-execution. Omission of BALs can not result in a data withholding attack.  I'm questioning if there's any value in including BAL's in blobs. Possibly just wasting bandwidth. In any case, they can be produced from re-executing transactions on a re-execution node. I would be interested in understanding the size of BAL's. Just throwing this out there for discussion.
Yep exactly, so they are not consensus critical and would be for a different usecase. On the size of the BALs <@792404665068158998> could opine on the percentage of space that BALs take up compared to the transactions

**kevaundray** 15:43
Ah I meant that the EL block header just zeroes out certain fields like nonce and the ExecutionPayloadHeader doesn't have them

**taulepton_** 15:43
Are those the pre-merge fields?

**jih2nn** 15:44
Some are yes. Uncle hash, difficulty

**taulepton_** 15:45
My assumption would be that the fields that are not included in the ExecutionPayloadHeader are all pre-merge but we should validate this.

**taulepton_** 15:46
The EL block (including the EL block header) is instantiated from the ExecutionPayload so I would be surprised if any fields are missing.

**jih2nn** 15:48
https://github.com/ethereum/execution-specs/blob/forks/amsterdam/src/ethereum/forks/amsterdam/blocks.py#L148

**jih2nn** 15:48
https://github.com/ethereum/go-ethereum/blob/master/beacon/engine/types.go#L303

**jih2nn** 15:51
BALs are included in ExecutionPayload and you need BALs during EL's STF (when re-executing). Does this mean that `transactions` and `bals` go into the payload blobs?

**taulepton_** 15:53
> I've been giving BAL inclusion in blobs some thought. BAL's are not consensus critical in the same way that transactions are. They are an artefact for optimised re-execution. Omission of BALs can not result in a data withholding attack.  I'm questioning if there's any value in including BAL's in blobs. Possibly just wasting bandwidth. In any case, they can be produced from re-executing transactions on a re-execution node. I would be interested in understanding the size of BAL's. Just throwing this out there for discussion.

**kevaundray** 15:53
I think you only need the BAL hash

**taulepton_** 15:53
I think the simplest thing to do would be to include them. But an optimisation would be to not include them.

**jih2nn** 15:53
Well, you do check if the given BALs are correct at the end of newPayload

**kevaundray** 15:54
Looking at the EIP it says:

- The EL receives the BAL in the ExecutionPayload

- The EL computes block_access_list_hash = keccak256(blockAccessList) and includes it in the block header

- The EL executes the block and generates the actual BAL

- If the generated BAL doesn't match the provided BAL, the block is invalid (the hash in the header would be wrong)

**kevaundray** 15:54
So the ExecutionPayload sees the full RLP encoded BAL, whereas the EL block header sees the bal hash, or hmm actually the EL block would need the BAL to speed up state reads

**jih2nn** 15:56
When newPayload is called, the EL gets RLP-encoded BALs, hashes it and puts it into the EL header.

**jih2nn** 15:57
And generate BALs during the execution and check if the given ones are correct by comparing the hashes

**kevaundray** 15:57
Right, I initially thought that the hashing was done in newPayload but not in execute_block

**taulepton_** 15:57
We could use BALs when generating an execution proof, but they aren't consensus critical in the same way transactions are. In the worst-case scenario, they could be re-created by a re-execution node. The question becomes, do we want to put BALs in blobs for convenience or not, IMO.

**jih2nn** 15:59
If BALs are part of ExecutionPayload and hence used for generating a proof, then do we need to provide data availability for BALs?

**kevaundray** 16:00
So from the EIP I originally read it as:

⁨```rust

fn newPayload(payload: ExecutionPayload) {

   let bal_hash = hash(payload.bal)
   let block = payload.to_el_block();
   block.bal_hash = bal_hash;
   
   // Do other new payload stuff 
   
   execute_block(block)

}
```⁩

**taulepton_** 16:00
On second thoughts, maybe we could just replace the BAL with a commitment in the private input for proof gen. Would be more efficient.

**nero_eth** 16:00
My feeling is that at least the state diff part of BALs makes sense to have in blobs, assuming a zkEVM world.

**kevaundray** 16:01
<@792404665068158998> is this correct? If so, how does the execute_block use BALs in order to preload the database?

**nero_eth** 16:01
Nodes must be able to maintain state and the minimum needed for that is a state diff.

**nero_eth** 16:03
If block.bal_hash is the hash of the "virtual BAL" (the one generated during execution), then yes

**nero_eth** 16:03
What <@845691100072509460> said above is how the specs do it.

**kevaundray** 16:03
It was the one in the ExecutionPayload, execute_block would generate the "virtual BAL" in this case

**nero_eth** 16:04
Right yeah, this seems correct then

**taulepton_** 16:04
I guess the question becomes what trust assumptions do we want. On the one hand, we could have the assumption that at least one honest re-execution node will generate and gossip the BALs if they are not provided by the proposer. On the other hand, we could assert that the BAL or BAL diff is available on the network via blobs.

**taulepton_** 16:05
Please correct me if I'm wrong about the 1 of n assumption here.

**jsign** 16:18
As an extra double-check, this is how it works yes. Geth reference: https://github.com/ethereum/go-ethereum/blob/2f8b0d7af094a45ddea37227e7bb2e2944291ace/beacon/engine/types.go#L334-L339
So basically when constructing the EL block to execute later, it does `keccak256(RLP(executionpayload.block_access_list))`
Then it executes the block and will check the `bal_hash` for correctness.

**jsign** 16:21
The BALs don't have pre-state values, only "locations". So you can't re-execute a block only using BALs (at least in their current shape/form).
The main idea when BALs exist in mainnet is that people can use them to update a local state only by applying the write values (which are part of the BAL) -- so you update locally your state without re-execution. And you can trust the BAL since it was proven in the block proof.

**jsign** 16:23
I think we need to receive the BAL in the NewRequestPayload.ExecutionPayload "as usual", mostly because we need the `bal_hash` which requires RLP; so we are in a similarish situation to the `block_hash` situation we discussed some weeks ago for eip-8025 (i.e. not asking CL to have RLP dependencies)

**jsign** 16:24
Yep, I think I agree with your thinking here. We can rely on 1 out of N re-executor to propagate and stop there, or we can go a bit further and put it in blobs so is more "generally available".

**taulepton_** 16:27
Ahh i see, thanks for clarifying. I guess the idea would then be using an "enhanced BAL" with entries replacing the locations. I wonder what the properties of a system of this nature would be. Maybe not worth giving it much thought.

**jsign** 16:31
Yep, the pre-state values were discarded from the BAL for bandwidth reasons. In an "enhanced version" that contains them (which would be similar-ish to Verkle witness style), it would be cool to allow people re-execute the block to understand something internal (e.g. generate EVM traces of a block or similar). But "technically speaking" not required for the attestation use-case.

**kevaundray** 16:54
doesn't the execute block part need the BAL to preload values?

**jsign** 16:54
"need" is too strict in the sense that is only useful as an optimzation.

**kevaundray** 16:55
yeah thats true

**jsign** 16:55
But yes, part of the idea is that these read locations are IOed in parallel before excution, but I think tehre are other strategies

**jsign** 16:56
You can preload in the background and start executing right after -- so optimistically check when you need it if was already done or do it immediatelly. (i think prob multiple ELs will play with these strategies)

**kevaundray** 16:56
So how it gets loaded is client specific?

**jsign** 16:56
yes -- for consensus the only rule is that the generated BAL during execution matches the `bal_hash` -- all the rest are implementation details


### 2026-02-05

**nero_eth** 10:48
I posted a proposal to have an index in the first cell of the payload blobs to then be able to request individual transaction by id knowing which cell(s) to request. Most transactions fit into a single cell. 
Curious to hear thoughts:
https://github.com/ethereum/EIPs/pull/11212#issuecomment-3852611370

**taulepton_** 11:50
<@792404665068158998> will provide comment later this evening


## Thread: BiB_ Inflating blob gas price


### 2026-02-04

**kevaundray** 00:15
cc <@402080271563751435> since you brang it up first

Ignacio, Francesco and Toni all agreed that for the builder attack I mentioned, the builder would need to pay for those transactions, so he is economically constrained. 

I think we can then just remove the constant I added for MAX_PAYLOAD_BLOBS and move the sentence from security considerations to rationale

**taulepton_** 08:37
Just one point for clarification. Should it be the builder paying or should the transactions pay. I.e. a redesign of call data costs.

**kevaundray** 09:45
I think Francesco was working on a general overhaul of calldata and blobdata costs which would be a superset of your suggestion, so I’d wait for that instead of modifying it in this EIP

What do you think?

**taulepton_** 14:27
Sounds good, do you have reference to share on that effort?

**kevaundray** 14:59
I think there is no reference at the moment, but I cn ping you when it becomes available 🫡


## Thread: BiB_ Toni's transaction cell encoding idea


### 2026-02-06

**kevaundray** 12:21
<@792404665068158998> moving your message into this new thread: https://discord.com/channels/595666850260713488/1467996327215370384/1468921118839541915

**kevaundray** 12:22
One question I have is why withdrawals are added?

**kevaundray** 12:22
CC <@402080271563751435> since you asked: https://github.com/ethereum/EIPs/pull/11212#issuecomment-3859537708

**taulepton_** 12:23
Yep also not sure about withdrawals?

**kevaundray** 12:23
I think the idea would be to forgo compression; not sure how useful it would be to compress each tx individually

**taulepton_** 12:23
hmm in that case I would be opposed to this encoding format if it means no compression imo.

**kevaundray** 12:24
What about compression of each tx?

**nero_eth** 12:24
Where else would withdrawals go?

**taulepton_** 12:24
We should benchmark compression on a per tx basis.

**nero_eth** 12:24
This won't really give us something

**nero_eth** 12:25
Per-tx makes not much sense to me. Since it will be snappy comressed over the wire anyway

**kevaundray** 12:26
I think this is compression before it gets put into the blob

**taulepton_** 12:26
yeah

**kevaundray** 12:27
So we would be compressing the RLP encoded bytes of a transaction, and this is the `txdata` in your encoding

**nero_eth** 12:27
Right any my thinking is we shouldn't compress it. We don't compress the payload today, other than the whole block being compressed over the wire.

**taulepton_** 12:27
That is effectively compression though right

**taulepton_** 12:27
because now communicating block over the wire == DA guarantee

**taulepton_** 12:27
call data is priced based on the assumption of compression

**taulepton_** 12:28
0 bytes are cheap

**kevaundray** 12:29
The benefit of compression would be less blobs being used -- though I'm also not sure if we can price based on the compressed data since we will need to uncompress it to execute the block with ZK

**kevaundray** 12:29
Just for more context, I can get numbers for compressing each tx to see where we land

**nero_eth** 12:32
Less blobs but total data over wire would stay the same. Thus, i don't see why we would do that. You end up with double.compressing the payload?

**nero_eth** 12:33
E.g. calldat compression like rollups do (brotli) and then snappy over the wire. Snappy wouldn't compress then.

**taulepton_** 12:34
zkAttestors would never receive the blobs, only sample right?

**nero_eth** 12:34
Also, the simplest is to not mess with anything else but focus on encoding the payload into blobs, without trying to solve for other things

**taulepton_** 12:35
What is max theoretical uncompressed size of blocks with current pricing and gas limits?

**nero_eth** 12:35
5-6mib

**taulepton_** 12:35
whats blob capcity?

**taulepton_** 12:35
how would this look with gas limit increase 2 x?

**nero_eth** 12:36
Just 2x the size, assuming we do nothing, e.g. reprice calldata

**taulepton_** 12:36
do you know current blob capacity?

**taulepton_** 12:36
and future scaling ambitions for blob capacity

**nero_eth** 12:36
Today, on the 4844 front?
21

**taulepton_** 12:38
I guess the concern here is we are now bound by blob capacity

**taulepton_** 12:38
Seems wasteful to reduce capacity by half? (assuming 50% compression)

**taulepton_** 12:38
However, I suppose this is worst case and not typical right?

**nero_eth** 12:44
The worst-case doesn't change with having payloads in blobs, and it should be separated from bib.
Or the better question. What compressed better:
Txs -> blob -> snappy(blob)
Vs.
Snappy(txs) -> blob -> snappy(blob)
This might be good figure out.

**taulepton_** 12:45
Agreed regarding worst case but blob capacity is now a hard limit with bib.

**kevaundray** 13:09
Are we stuck with snappy?

**nero_eth** 13:12
No, I guess, but we shouldn't enshrine it anyway

**kevaundray** 13:23
Updated: https://eth-act.github.io/blob-encoding-experiments/

with per tx compression on the rlp encoded bytes.

Difference is about 4.2% which amounted to 8 blobs if the data is correct

**kevaundray** 13:23
For reference:
[attachment: Screenshot_2026-02-06_at_13.23.23.png]

**kevaundray** 13:27
Okay I see what you and <@402080271563751435>  is saying -- I would summarise it by saying there are two variables here:

- The number of blobs that we consume
- The bandwidth cost for each blob on the network

Compressing the transactions before putting them into blobs, will reduce the number of blobs we consume and has a knock-on effect on the blob market.

The snappy compression on the blobs will affect the bandwidth consumption of each blob we take up

**kevaundray** 13:30
They are dependent I guess because if snappy compression on the blob means that the bandwidth cost for a blob is reduced, then we could feasibly raise the blob limit

**taulepton_** 13:33
Isn't bandwidth related to the amount of raw data being committed to in DAS scheme? If I'm not mistaken, consensus nodes don't custody full blobs.

**taulepton_** 13:35
But i guess the idea is that you just apply snappy compression based on the DAS message that is gossiped over the network so the same applies?

**kevaundray** 13:42
Yeah post 4844, we wouldn't snappy compress the whole blob

**taulepton_** 13:43
is there a kzg based overhead?

**taulepton_** 13:43
I guess not in terms of message size but possibly in terms of computation

**kevaundray** 13:45
For proving the equivalence between the payload and kzg commitment?

**kevaundray** 13:48
Yeah for the optimized zk variant, more blobs would imply higher cost for this, one way to maybe think about it is that an extra blob adds another group element into two MSMs -- though we haven't measured the cost of this yet, so it could be negligible

**kevaundray** 13:52
Here I think it would be useful to split up the usecases -- for an attester they would essentially be randomly sampling parts of blobs

For the usecase Toni is envisioning, the node wants very specific data, its not clear if those should conceptually intertwine

**taulepton_** 13:56
Yeah agreed, I think clearly defining the scope and objective would be useful here because we are trying to optimise for different things

**kevaundray** 14:01
I see the attester usecase as the "minimal requirement" (this is what the EIP focusses on) and technically speaking it doesn't mean that we _need_ to pack the data into blobs as efficiently as possible.

Moreso, given that this is at odds with some data retrieval schemes

The wallet/RPC usecase would be a superset of this and I think we could have it dictate the layout

**taulepton_** 14:49
That makes sense. Is the per tx compression + <@792404665068158998> encoding scheme a middle ground that works for both? If not then we can just proceed uncompressed with <@792404665068158998> encoding and leave compression as a optimisation for the future.

**taulepton_** 15:01
It's likely the encoding scheme will evolve as things become clearer. Ideally, we can get the EIP merged so we can start experimenting in client implementations in combination with EIP8025. It doesn't necessarily have to be final.

**nero_eth** 15:07
My strong feeling is that it should stay uncompressed in bib and if we want to ever compress it, there should be a different EIP.

**nero_eth** 15:08
But I still need to first validate this:
Txs -> blob -> snappy(blob)
Vs.
Snappy(txs) -> blob -> snappy(blob)

**nero_eth** 15:09
If the 2nd is smaller than the first, it can be put in the eip.

**taulepton_** 15:13
cool lets wait and see what your investigation yields. Is the objection primarily based on the enshrinement of a compression algorithm?

**taulepton_** 15:15
There certainly are complexities associated with compression. non-determinism, compression bombs, etc so it's not a free win so to speak.

**kevaundray** 15:29
<@402080271563751435> wouldn't we decompress in the newPayload method?

**taulepton_** 15:30
Yes, you would use decompression.

**taulepton_** 15:31
All compression issues have been solved by L2's

**kevaundray** 15:31
okay makes sense -- I think this should be deterministic from the perspective of the function being proven (newPayload) -- the compressor in this case would be the builder which is okay since there is only one builder

**taulepton_** 15:32
Correct. But then the question is other re-execution nodes

**taulepton_** 15:32
Do they receive compressed transactions?

**taulepton_** 15:33
We replace rlp bytes with compressed rlp bytes in the ExecutionPayload?

**taulepton_** 15:33
Or maybe they don't need to do that for mandatory proofs

**taulepton_** 15:33
becuase they are already verifying proofs anyway

**kevaundray** 15:34
Yep agreed, I think the attester usecase maps over quite cleanly to the L2 design space

**kevaundray** 15:34
Yeah, re-executing nodes would need to decompress before executing

**kevaundray** 15:35
(whoever needs to re-execute)

**kevaundray** 15:35
Most nodes will likely download the BAL instead to update their view

**kevaundray** 15:36
I don't have a strong opinion on the encoding format if it satsfies the attester usecase -- I added a 2-byte version number to the encoding header to signify that this may change over time

**taulepton_** 15:37
Yep, makes sense

**taulepton_** 15:38
Purely from a zkattester use case, I think having DA guarantees is the primary objective. In the grander scheme, minimising bandwidth requirements is also important.

**taulepton_** 15:39
I'm not super familiar with the wallet / indexer design space but I speculate that there may be more optimised ways of doing things. For example using, binary merkle trees to compute the transactions root and similarly structuring BALS using a tree structure where you have a mini BAL per transaction.

**taulepton_** 15:40
Something like this combined with bloom filters for identifying which transactions are of interest to an account.

**kevaundray** 15:46
Yeah makes sense -- I think we are all open to changing the encoding based inline with other things becoming more certain!

**nero_eth** 16:24
Imo BALs to blobs should be a separate EIP as it might require different blob encodings and has different stakeholders than the payload.

**nero_eth** 16:27
Compared three approaches for how to compress payload data going into blobs:

| Strategy | Description |
|----------|-------------|
| **(a)** | `snappy(payload)` → blobs → `snappy(blobs)` |
| **(b)** | `payload` → blobs → `snappy(blobs)` |
| **(c)** | `snappy(each_tx)` → blobs → `snappy(blobs)` |

**Results** (ignoring 32/31 blob encoding overhead):

| | Final size | Ratio |
|-|------------|-------|
| (a) | 98,038 | 43.8% |
| (b) | 98,029 | 43.8% |
| (c) | 112,406 | 50.3% |

**Takeaways:**
- **(a) ≈ (b)**: Double-compressing gains nothing — snappy(snappy(x)) ≈ snappy(x)
- **(c) is ~15% worse**: Per-tx compression destroys cross-tx patterns (repeated addresses, similar gas prices, etc.)

**taulepton_** 17:04
yeah I agree with BAL to blobs. I'm actually not certain that BALs should be in blobs. Cross posting: 

> I've been giving BAL inclusion in blobs some thought. BAL's are not consensus critical in the same way that transactions are. They are an artefact for optimised re-execution. Omission of BALs can not result in a data withholding attack.  I'm questioning if there's any value in including BAL's in blobs. Possibly just wasting bandwidth. In any case, they can be produced from re-executing transactions on a re-execution node. I would be interested in understanding the size of BAL's. Just throwing this out there for discussion.

**taulepton_** 17:07
Follow-up question regarding a vs b. What are the pros and cons of each approach?

**nero_eth** 17:38
b is simple, enables nice indexing and doesn't require enshrining compression (which would be a non-starter on it's own I think)

**nero_eth** 17:39
I don't see approaches for a.
(a) makes only sense for rollups that pay for every byte, which we don't -- which brings me to another feedback I had in the EIP: there should not be blob pricing. The pricing stays the same as-is. Tx pay for resources, the payload blob part, apart from the txs, is free, just like it is today.

**nero_eth** 17:40
The incorporation into blob pricing makes it more complex than it needs to be

**nero_eth** 17:42
This would be establishing a priced object (although the block, except from transactions, are not priced today. Also builder would need to pay for every payload blob? Or who would pay for those? 
Should be removed from the EIP, imo.

**kevaundray** 17:57
Do you mean that `blob_gas_used` should not be incremented?

**nero_eth** 18:00
right yeah, I'm not sure why this is used in this context?

**nero_eth** 18:01
we don't charge the builder for the payload today, why would we charge them for blobs?

**kevaundray** 18:02
The builder isn't paying for these right? Its just incrementing the `blob_gas_used` parameter so its inline with the blob capacity being used

**nero_eth** 18:06
but the capacity is bounded by the block gas limit on the EL. Why would you add another cap?

**taulepton_** 18:06
I agree that the builder shouldn't pay for blobs. I think the cost of consuming DA resource lies with the transaction itself. The transaction already pays for DA via call data cost. However, when we put transactions into blobs, we are now consuming the blob resource but charging for it differently to how we charge 4844 transactions. This asymmetry could lead to undesirable inclusion patterns as the builder is optimising for profit. More research and analysis needed here imo.

**nero_eth** 18:08
ExecutionPayloads also consumed the same resource, which is bandwidth. But what we do with the data makes the difference. So, having it count against the same limit makes not much sense and undoes the nice fee dimension split we got through 4844

**taulepton_** 18:12
But bandwidth overhead from payloads and blobs is different right? You sample blobs but need to gossip the full payload.

**taulepton_** 18:15
If call data costs > blob gas costs then maybe its fine as is

**nero_eth** 19:09
After thinking about it more, even the simple indexing I proposed is already overkill and should be split-out, thought of independently with a clear goal in mind. So, I'd ignore it for 8132.

**taulepton_** 20:23
What would you propose for 8132?

**taulepton_** 20:23
just raw uncompressed rlp bytes? small header to specify byte length?

**kevaundray** 20:52
I think so, plus a versioning?

**nero_eth** 21:04
I thought that's the bib nr

**kevaundray** 21:09
Ah I meant a version number in the BiB payload header in the first blob


## Thread: Block in blobs


### 2026-02-08

**nero_eth** 12:14
I think we don't need the payload blob count in the EL header.
For the EL, the nr of payload blobs in implicit, knowing the size of the payload.

We should split out the payload commitment in the block from the type-3-tx commitments, into a separate list. Then, we def don't need a payload count and we still distingish between type-3 blobs and payload blobs.

**nero_eth** 12:14
What was the original reasoning behind having the payload count? For the CL to apply different sampling strategies for payload blobs vs type-3-tx blobs?

**kevaundray** 12:20
We need the payload nr because zk attesters don’t have the payload, so they can’t derive the payload nr

**kevaundray** 12:23
I’m not sure I see the benefit in having two lists for blobs vs having one list and a variable on the ExecutionPayloadHeader — we had a previous conversation about having it be a parameter to newPayload instead though

**nero_eth** 12:34
zk attersters need to know the nr. of payload blobs and the reason I see for enabling distinguishing is to have different sampling/retention strategies for type-3-txs blobs vs. payload blobs. Is this true?
Then, we need the count to know, on the CL, which commitments are for payload blobs (vs which are type-3 txs blob commitments).
So, if we split it into two lists, which is clean bc I avoids commingling two things (user blobs vs protocol blobs), then we can also apply different sampling/retention strategies. Furthermore, the two could have different max-size limits or use different commitment schemes in the future. The split feels clean and even with 2 lists, the engine newPayload method can stay the same, keep the same signature and we just concat the lists before passing them to the EL.

**kevaundray** 12:42
For reconstruction of just the payload we need to know which blobs correspond to the payload no? (this would be the builder, but zk attesters need to have it as a public input) 

We are snarkifying engine_newPayload so concatenation before passing them to the EL would still mean we need to know what blobs correspond to the payload.

The advantage of the current setup is that BiB is essentially opaque to the CL — I think if we choose to have different sampling strategies then perhaps it makes sense to have two lists (though a payload count doesn’t preclude this)

**nero_eth** 12:45
Why is "having it opaque to the CL" a goal? I can def see why it might seem simpler, touching less on the CL, but my feeling is that two lists are cleaner, not more work and conceptually more sound

**nero_eth** 12:46
With the split in two lists, we would know which blob is what, just like with the payload blob count. Nothing better, nothing worse, I think.

**nero_eth** 12:47
Agree yeah, one wouldn't need separation for different sampling or retention strategies

**kevaundray** 12:47
I think it makes it simpler if only touch one layer (all things being equal)

Wouldn’t the CL need to know about payload_version_hashes and user_version_hashes?

**kevaundray** 12:47
Versus the CL already seeing the payload header as an opaque object

**nero_eth** 12:48
You touch it by te-adding the header. Not sure if adding a simple list that essentially copies another would be a much bigger deal but yeah, might be worth considering

**kevaundray** 12:49
Yeah maybe it can be concatenated somewhere on the CL such that it’s okay? (Would need to investigate)

Though the payload nr in all cases would need to be a public input from newPayload

**nero_eth** 12:49
As an opaque object, yes, but not commingled with anything that is user-data posted through txs.

**nero_eth** 12:50
Why? Wouldn't the payload -> blob proof be enough?

**kevaundray** 12:50
Yeah I agree, just unsure if this is a problem since payload blobs are (sync) blobs to the CL currently

**kevaundray** 12:51
Yep though this proof doesn’t let us know how many blobs the payload occupies without it being public

**nero_eth** 12:52
Yeah, maybe the cleanest solution is having the payload blob count in the EL header + split thr commitment lists into 2.

**kevaundray** 12:53
One thing which wasn’t clear to me, does a change in ExecutionPayloadHeader imply a change in EL header?

**kevaundray** 12:54
They are not one to one currently and epbs removes the payload header (we plan to bring it back as a public input versus its current blind signing usecase)

**nero_eth** 12:54
It doesn't no

**nero_eth** 12:55
We _can_ bring it back, nothing speaks against this

**kevaundray** 12:55
In that case, I would change your sentence to ExecutionPayloadHeader not EL header

**kevaundray** 12:56
Because we need the payload header anyways for optional proofs — not for this, so this just adds another field in just the payload header

**nero_eth** 12:56
Yeah with EL header I meant the payload header 👍🏼

**nero_eth** 12:58
I'm wondering if we even need to bring back the ExecutionPayloadHeader or if the proper way would be putting everything needed into the bid

**kevaundray** 13:01
Yeah that was my original thinking — when I looked it seemed like folks wanted to make the bid as small as possible (understandably)

**nero_eth** 13:02
Right but adding the header might be fine?

**kevaundray** 13:03
It should “just” be another 500-1KB

**kevaundray** 13:04
I think the bid only had the block_hash for the EL but need to check when back on laptop

**nero_eth** 13:10
Thinking about it, the envelope seems like the best place

**nero_eth** 13:10
Better than the bid

**nero_eth** 13:13
Bid could semantically be seen as everything one could know BEFORE execution (i.e. only the validator id if we move to slot auctions), ignoring the block hash asd kzg commitments for now, and the envelope everything that is output (state root, gas used, etc).

**nero_eth** 13:14
So, I'd put the ExecutionPayloadHeader in the ExecutionPayloadEnvelope, renaming it.to ExecutionPayloadHeaderEnvelope(?) 😁

**kevaundray** 13:22
I think the envelope is possible too, though the ExecutionPayloadHeaderEnvelope would need its own topic — the constraint here is that the zk attester needs the payload header before the proof or else they can only check that the proof is valid, but won’t be able to check if it extends the canonical chain

**nero_eth** 13:23
I would put proof and header in the same object, both in the envelope?

**nero_eth** 13:24
Hmm feels like putting the header in the bid would be clean too and then one could deprecate the envelope?

**kevaundray** 13:24
The envelope would need to be modified right? Since currently it has the payload and zk attesters won’t need the payload

**kevaundray** 13:25
Yeah I think the bid is nicer, because even if the proof and header come in the envelope, one would still need to “link” the bid to the envelope

**nero_eth** 13:26
And deprecate the envelope entirely in the long run, keep it for the transition period?

**kevaundray** 13:27
Yep that makes sense to me!


### 2026-02-09

**taulepton_** 09:25
An observation... if we want to deprecate the envelope, we need to migrate more than just the execution payload header. execution requests, blob kzg commitments, and the state root come to mind, as I believe these are consensus-critical. I'm not sure if this leaks any information about the block that the builder would want obscured if they decide to withhold their block.

**nero_eth** 13:40
The kzg commitments are already moved into the bid with ePBS. The execution requests can move there too, same for the state root (which we should delay (eip-7862)).

**taulepton_** 13:50
sounds reasonable to me


### 2026-02-10

**nero_eth** 07:23
Created this PR to see how deprecating the ExecutionPayloadEnvelope would look like:
https://github.com/ethereum/EIPs/pull/11295

lmk <@402080271563751435> <@427491045308235776>

**taulepton_** 07:36
looks good! added a comment on the PR. Will give a more in-depth review later.

**taulepton_** 08:07
High-level question <@792404665068158998> , in the future could we optimise the protocol so that the bid does not need to commit to a specific block? This would give them more freedom / time to generate the block?

**nero_eth** 08:13
this has been discussed under "slot autction" (instead of block auction).
The problem was that proposers could commit to themselves and then sell their "right to build" a few seconds later into the slot - essentially timing games is what makes this difficult

**taulepton_** 08:29
ahhh ok that makes sense, thanks for the explanation

**taulepton_** 08:30
Is there anything wrong with the secondary market?

**nero_eth** 08:32
it might encourage validators to delay their proposal, not using the full time they have, thus building less full blocks

**taulepton_** 08:33
got it, makes sense

**kevaundray** 12:11
Do you think its possible to ask epbs folks to include the payload header in the Bid for gloas?

I think having the struct to group all of the header fields would be easier for maintenance

**nero_eth** 12:12
It would make the bid larger for no immediate benefits?

**kevaundray** 12:13
Yeah thats the downside

**nero_eth** 12:16
We can still do it later on with BiB and also re-introduce while depr the ExecutionPayload

**kevaundray** 12:19
Makes sense -- in the PR, shouldn't the `payload_blob_count` now be in the Bid?

**nero_eth** 12:24
Oh, forgot this one. Yeah, will add it 👍🏼


### 2026-02-11

**nero_eth** 09:28
2 more things I figured:
* BiB needs no versioning as the versioning are the forks and we cannot change the encoding without a fork anyway.
* We may also not need to now the tx length in the blob. You know the blob count and you know that each blob is a chunk of a payload

**nero_eth** 09:47
We can have a commitment versioning (`01 || sha256(commitment)[1:]`) but should't encode the version into the blob.

**kevaundray** 10:13
- yes I agree, can do versioning via eip number
- the tx length is not in the blob?

**kevaundray** 10:15
I don’t think this is needed either since the commitment version would only change over hard forks

**nero_eth** 11:24
agree yeah

**nero_eth** 11:24
will add it to my PR

**nero_eth** 11:26
right now there is a 4 byte `txs_length` in the EIP and I don't think it's needed

**kevaundray** 11:31
How would we distinguish between the padding applied to the blob?

**kevaundray** 11:38
Imagine I have two payloads:

Payload 1: `[8,8]`

Payload 2: `[8,8,0]`

So payload 1 consists of two bytes `8` and `8` .

Now lets say a blob is four bytes for this example. 

I cannot distinguish between payload 1 and payload 2 without their lengths because the encoding looks like this `[8,8,0,0]`

**nero_eth** 12:01
yeah, hmmm, good point

**nero_eth** 12:01
it must be kept yeah

**nero_eth** 12:01
only in the last block, I guess

**nero_eth** 12:01
*last blob

**nero_eth** 12:03
We could do "The blob at index `payload_blob_count -1` (the last one), must encode the `txs_length`  of the payload into the first 4 bytes.

**kevaundray** 12:36
It currently encodes it in the first blob -- probably doesn't matter whether its first or last?

**nero_eth** 12:47
hmm yeah, you're right, you'd need all of them anyways.

**nero_eth** 12:48
This is something that could change with a separate chunking EIP that tries to be smarter about the encoding but for now it's fine to keep it in the first 4 bytes, even if it only matters for the last blob

**nero_eth** 12:48
Thinking about it, might be cleaner to put it in the last blob actually..

**nero_eth** 12:50
then, nowing the payload_blob_count, each blob has enough info to be read without padding. E.g. `get_blob_data(payload_blob_count, blob)` is then possible. instead of `get_blob_data(payload_blob_count, blob[0], blob)`


### 2026-02-12

**kevaundray** 14:38
Yeah putting it in the last blob would be smarter; we would put how many bytes have been padded in the last blob instead of the total number of bytes in that case though.

Noting: this assumes an access pattern where we only get a specific blob because if we are fetching all blobs, then it doesn't really matter where the encoding is, we would have `get_blobs_data` instead of `get_blob_data` in your example

**kevaundray** 14:41
<@402080271563751435> <@792404665068158998> I asked Marios and <@725415098331430932>  (and by virtue fradamt) about the future of the sync blob market -- it may be that payload blobs take up sync blob capacity -- this will likely resolve the ongoing discussion I think

**taulepton_** 14:57
do you have any references to share regarding async / sync blobs?

**kevaundray** 15:07
Ah not yet, just wanted to note it since it seemed like the root of the current discussion -- if so, we could then just postpone the discussion until theres more clarity on that

**taulepton_** 15:08
yep makes sense. From my limited understandign I think that provides a nice resolution to the discussion and fits quite nicely with what we need.

**nero_eth** 15:24
yeah, i assumed that each blob would then just be opaque bytes. In that case it doesn't matter where we put the length. My argument for the last blob makes somehow sense to me but not super important (at least for now) I'd say.

**nero_eth** 15:26
Like, assuming every blob is full anyway, except the last one

**kevaundray** 15:37
Yeah I don't have a strong opinion here after checking both approaches (If you change it to last blob, then also LGTM) -- I think it also makes more sense to encode the amount of padded data instead of the total size of the encoded data in both cases.

So for example, if the serialized payload is one byte `[8]` and blobs are four bytes.

Then the payload when encoded would look like `[2,8,0,0]`

The first number lets us know how many bytes we used for padding which is bounded by the `blob size - 2` so we know that the first digit will never be more than 2. 

If we use the total size of the payload then that is bounded by a lot of other external things that affect payload size

**nero_eth** 15:40
yeah agree


### 2026-02-13

**kevaundray** 22:02
<@792404665068158998> Reading [this discussion on ePBS](https://discord.com/channels/595666850260713488/874767108809031740/1471475425564819538)  it seems like co-mingling the payload header in the bid may not be desirable

**kevaundray** 22:03
Also sorry I missed it upon review -- why did we add the execution requests to the Bid?


### 2026-02-14

**jih2nn** 02:08
I think that's for zk attesters to construct NewPayloadRequestHeader

**jih2nn** 02:08
But it seems that's part of optional proofs, rather than BiB?

**nero_eth** 05:38
It's possible but would move us away from doing slot auctions, instead of block auctions. Although, i'm sure this property can be restored.
There's no concrete slo auction proposal though, so maybe something to be figured out in some years


## Thread: CL ENR_Metadata optional proof advertisement


### 2026-02-27

**kevaundray** 13:20
cc <@402080271563751435>


## Thread: Closing a bit the loop reg the


### 2026-09-01

**jsign** 18:46
creating thread if the convo might continue -- just to keep the usual style of the channel 😅


### 2026-09-18

**latentstate** 19:07
<@402080271563751435> Sorry, just catching up on this. <@828513536145621013> and I are currently developing the Grandine side in a [fork](https://github.com/eip8025-grandine/grandine/tree/feature/eip8025), but we’re not quite ready for end-to-end testing yet.

For Grandine’s participation in a live devnet, would you prefer that the implementation be upstreamed first, or is testing from the fork fine initially? cc <@828513536145621013> <@777935002263617576>


### 2026-09-21

**taulepton_** 07:02
Have you been following the changes and open PR's in the consensus-specs related to eip8025? There has been substantial movement. It is fine to test from a fork.

**keshav08** 15:49
Yes. We both have are in sync with the new PRs that are open and the ones recently closed. We are adapting likewise with spec changes.

**taulepton_** 16:17
Excellent thanks for the update


## Thread: Computing the program hash_ID


### 2026-04-21

**kevaundray** 10:49
<@944007601400741989> opening this thread for you to share results when ready 🫡

**kevaundray** 10:50
Cc <@324507413594112002> for visibility

**developeruche** 10:50
Alright! Thanks 🙏

**kevaundray** 10:53
Context: Looking to find out how zkVMs compute the program hash/ID and whether it is stable across zkVM upgrades (ie only dependant on the elf)

**kevaundray** 10:56
Cc <@718410824711929886> <@784580708345446400> <@381789485777682434> <@531227361782267916> <@281967554572976128> (can’t find Mauro’s handle)


### 2026-04-22

**developeruche** 04:38
Question;

How does zkVM compute the "program hash" of a guest program, is it zkVM specific or it is just the hash of the guest program.


### SP1

- The ELF is parsed into a `Program` [here](https://github.com/succinctlabs/sp1/blob/main/crates/prover/src/worker/prover/core.rs) using `Program::from`. During this stage, the `pc_start` is also obtained.
- Next, the *preprocessed traces* are computed [here](https://github.com/succinctlabs/sp1/blob/main/crates/hypercube/src/prover/shard.rs) and then committed [here](https://github.com/succinctlabs/sp1/blob/main/crates/hypercube/src/prover/shard.rs). This output is stored in the `preprocessed_commit` field present in the `VerifyingKey`. This commitment binds the prover to the ELF of the guest program.
- Using the `preprocessed_commit` field, the `MachineVerifyingKey` struct can be computed. Other fields present in this struct include: `pc_start`, `initial_global_cumulative_sum` (which relates to the memory initialization of the ELF), and `enable_untrusted_programs`.
- All these fields are concatenated and hashed to obtain the *program hash* on demand. The function responsible for this can be found [here](https://github.com/succinctlabs/sp1/blob/main/crates/hypercube/src/verifier/hashable_key.rs).


### RISC0

- The ELF is first parsed to obtain a `Program` using `Program::load_elf` [here](https://github.com/risc0/risc0/blob/main/risc0/binfmt/src/elf.rs#L49-L132).
- A memory image is created from this `Program`. After this, the `e_entry` is set so the VM knows where to start execution. It is important to note that `MemoryImage` is organized into 1024-byte pages.
- To obtain the *image ID*, the Merkle root of these pages is first computed. Then, a `SystemState` digest of `{pc, merkle_root}` is created. This digest serves as the `image_id` of the guest program’s ELF.

**developeruche** 04:39
### Zisk

Unlike RISC Zero or SP1 which hash the memory state directly, ZisK's "program hash" is actually the Merkle root of an algebraic execution trace table (the ROM Trace) containing transpiled ZisK instructions.

The Merkle setup and commitment can be found [here](https://github.com/0xPolygonHermez/zisk/blob/main/rom-setup/src/rom_merkle.rs#L11-L58) and [here](https://github.com/0xPolygonHermez/zisk/blob/main/rom-setup/src/utils.rs#L48-L67)




So the answer to the question is;
- Yes, The approach to obtain the program hash differs across zkVMs.
- No, it is not just a hash of the guest programs ELF


## Thread: Consensus specs PR and discussion


### 2026-03-17

**taulepton_** 10:58
Hey <@592004585506340885> in the consensus specs https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/fork.md I notice we have defined a fork for EIP 8025. In practice we do not want there to be a hard fork as this is an optional feature. I assume this has been introduced to support testing in the consensus specs?

**taulepton_** 10:58
cc: <@427491045308235776>

**taulepton_** 11:07
<@427491045308235776> just an FYI regarding p2p spec PR, myself and <@531934490826768418> had discussed the migration from Metadata and concluded it was preferable to have ExecutionProofStatus instead. This is to prevent any potential for future conflict with modifications to Metadata / GetMetada due to core protocol changes in the future.

**kevaundray** 11:36
Ah okay, I pinged Manu on the PR re this (glad this is resolved)

**kevaundray** 11:39
PR looks good from high level:

- Add ExecutionProofsByRange (nothing suprising here since we have same for blobs for range syncing)

- Remove metadata changes and revert back to v3. Instead we now have ExecutionProofStatus to tell us when a peer is a zk attester and also what their latest proven slot is

**kevaundray** 11:40
> ExecutionProofsByRange
Would expect that this looks very similar to the blobs version

**taulepton_** 12:02
Agreed, relatively simple additions to the p2p protocol that follow standards from other RPCs.

**taulepton_** 12:05
<@427491045308235776> how are you thinking about the announce + request pattern for proofs that we discussed previously with Raul and others from the p2p team. 

I think that we should probably leave that out of scope for now and reconsider it once the new p2p implementation lands. It may be that we want to do something different such as gossiping shares of proofs as is planned for execution payloads. Either way I think it may be a bit soon to optimise and we probably want to freeze a v1 of the spec asap.

**kevaundray** 13:28
new p2p implementation means ethp2p?

**taulepton_** 13:29
hmmm yep I think so. Something about chunking blocks and gossiping chunks 😅

**kevaundray** 13:29
Ah right yep!

**kevaundray** 13:29
yep would generally agree -- I think we should write down the announce + request pattern, perhaps in an issue or something so that we can come back to it with fresh eyes after ethp2p has landed

**taulepton_** 13:30
Sounds good. what repo should I capture that in?

**kevaundray** 13:30
consensus specs would be great ser


### 2026-03-24

**jtraglia** 15:35
Hey <@402080271563751435> sorry I was OOO last week! I just made this PR to remove forking specs from EIP-8025. Thoughts? https://github.com/ethereum/consensus-specs/pull/5037

**taulepton_** 15:42
Hey <@592004585506340885> , thanks I'll take a look shortly

**jtraglia** 15:52
Thanks. Looks like I still have some issues to sort out. So no rush.

**taulepton_** 15:56
<@592004585506340885> Just took a look. Changes to the eip 8025 specs look good, happy to proceed with this PR. I don't have any technical knowledge or experience  with the test framework (and associated changes) so don't have any comment to add on that, but conceptually it looks good.


## Thread: Consensus specs update


### 2026-03-28

**taulepton_** 10:30
Hi team, I opened a PR with some proposed changes to the consensus specs. I would appreciate review and discussion when possible https://github.com/ethereum/consensus-specs/pull/5055 cc: <@427491045308235776>, <@531934490826768418>, <@510413979080720385>, <@845691100072509460>

**jih2nn** 10:44
Let me review this after EthCC. Thanks!

**taulepton_** 10:56
Sure thing, thanks!


### 2026-04-06

**taulepton_** 12:11
small bump on this team, reviews appreciated when you have time 🙂

**kevaundray** 12:40
isn't `NewPayloadRequestHeader` used by the verifier?

**kevaundray** 12:41
I believe it was added so that we could either use it or the `NewPayloadRequestHeaderRoot` as public input for the proof


### 2026-04-07

**taulepton_** 11:18
Thanks for the feedback/comments <@427491045308235776> <@845691100072509460>  🙏 I have provided response. Based on <@845691100072509460> comments, I recognise the proof re-signing is slightly unclear / under-defined so I will put together a short note / writeup to describe the problem we are trying to solve and how proof re-signing attempts to address the issue. The intention is that we can use the note to align on the problem and the proposed solution and then proceed with discussion from a basis of mutual understanding.

**taulepton_** 11:19
Replied in gh but copying my response here:
```
The NewPayloadRequestRoot can be derived from NewPayloadRequestHeader.hash_tree_root() or NewPayloadRequest.hash_tree_root() (they are identical due to ssz). In future iterations, when we no longer gossip the full beacon block, we will migrate to NewPayloadRequestHeader.hash_tree_root(), but for now, it's unnecessary as nodes receive the full beacon block.
```

**kevaundray** 11:20
I think it was <@845691100072509460> 😄

Does this help: https://hackmd.io/@kevaundray/SJjGnqz8bl ?

**taulepton_** 11:20
whoops my bad

**taulepton_** 11:22
This is useful, I think this should add good context. If necessary I can add the additional write up just let me know 🙂

**taulepton_** 11:24
<@427491045308235776> do you have any thoughts about this?
```
Add proof_types to ExecutionProofStatus as a dynamic capability advertisement, so peers can communicate which proof types they support without requiring a hard fork or new client release. This enables new proof types to be rolled out and adopted incrementally. (I'm most uncertain about this as it may have implications for consensus)
```

**kevaundray** 11:24
More writeups == good 😄

**kevaundray** 11:25
Trying to think of a usecase for this 🤔

**taulepton_** 11:26
The use case would be shipping new guests / verifier keys without requiring new client releases / social orchestration

**kevaundray** 11:27
How would we coordinate with other nodes in order to ship the new guest / verifier key?

**kevaundray** 11:27
Thinking about the case where I add a new guest, but noone else does for example

**taulepton_** 11:31
The idea is that a node would update its config to introduce the new guest. When two nodes exchange the ExecutionProofStatus message, they exchange information about which guests they support. Using this information, they can decide which proofs to communicate. Additionally, it could be used for peer selection, i.e. only maintain connections with peers that support the same guests as you.

**taulepton_** 11:32
A node could, in theory, support both old and new guests. For peers who only support old guests, they should communicate the proofs for those guests. With peers who support the new guests, they can gossip the new.

**taulepton_** 11:33
I would consider it a means of dynamically communicating guest support amongst peers.

**kevaundray** 11:37
This makes sense, just trying to think through the usecases for when this would be used because a new guest would need to be added in both the CL (attester) and the block builder/prover. 

If I'm the only one who supports `reth-v0.1` for example and everyone/the majority is on `reth-v0.2` then as a prover, I think I would be incentivised to only create proofs for `reth-v0.2`

**kevaundray** 11:38
Maybe orthogonal, but I'm wondering how we would make this work for historical proofs - where the version has changed

**kevaundray** 11:40
Theres also this small note on updating between hardforks (due to bugs) which may be a reason we should have this: https://hackmd.io/@kevaundray/B1dE392-Ze

**taulepton_** 11:42
Yes, that's correct. I guess the use case could be that there are multiple provers on the network. One of the provers has just produced a more efficient guest, and they want to test it out on a live network with a subset of peers. They collaborate with that subset and distribute the verifier keys, the subset updates their CL configs, and they proceed with the live network tests. The other remaining provers continue generating proofs with the old guests.

**taulepton_** 11:43
Yes this may also be a potential use case

**taulepton_** 11:45
Tbh, I'm not 100% sure on the exact use case, but I get the impression that guest support may be dynamic over time, and we should have a way to communicate proof type/guest support. I think the bug fix is probably the most compelling use case.

**taulepton_** 11:48
I think the key question we need to answer here is, do we want guest support to be tightly coupled to hard forks?

**kevaundray** 11:49
I'm thinking that in production, we probably do because we are essentially changing the stf of the node, which ideally is done with heavy scrutiny -- perhaps we can see how things pan out before adding it?

**kevaundray** 11:50
Though also thinking about the bug fix problem and how to solve it

**taulepton_** 11:52
Yes, that is true. I tend to think that dynamic guests are more useful during the optional proofs phase, when we are likely to iterate on guests more frequently (and proofs are not consensus-impacting). During mandatory proofs, I'm less certain, but the bug fix use case may be a good fit.

**taulepton_** 11:53
I propose we ponder this over the next day or so. We don't need to reach a conclusion on this immediately.

**kevaundray** 11:56
yep agreed -- in the hackmd, I also noted that we could have a indicator to say "I will switch to `reth-v0.9`  in N blocks" -- this is so that provers can have enough time to add the new guest (theres a bug in the previous one) allowing for a smooth transition. 

Do you mind sparing a thought for this too and just the mechanism in general outlined?

**taulepton_** 11:57
Certainly

**kevaundray** 11:58
On this, I was hoping we could frontload 8025 with most of the changes needed but yep this is correct -- can we add an issue to update BiB to make this change? <@845691100072509460> was also planning to make some changes to BiB so we could possibly do it in one go

**taulepton_** 11:59
sure thing, should I add that in consensus specs repo or the eip repo?

**kevaundray** 12:00
I think consensus-specs since we removed NewPayloadRequestHeader from there

**taulepton_** 12:00
on it

**kevaundray** 12:00
thank you ser 🙏

**taulepton_** 12:13
https://github.com/ethereum/consensus-specs/issues/5076

**taulepton_** 13:17
Opened an issue for the libp2p specification for eip8025 execution proof gossip https://github.com/ethereum/consensus-specs/issues/5077

**taulepton_** 13:18
<@592004585506340885> can you add the eip8025 tag to these issues when possible please:
https://github.com/ethereum/consensus-specs/issues/5077
https://github.com/ethereum/consensus-specs/issues/5072

**jtraglia** 14:20
<@845691100072509460> beat me to it, thanks!


### 2026-04-10

**jih2nn** 17:53
After thinking about this for some time, I came to think that this is for mandatory proofs, rather than BiB. Fowarding my [comment](https://github.com/ethereum/consensus-specs/issues/5076#issuecomment-4225647113) here:

> I came to think that deprecating envelop and adding `NewPayloadRequestHeader` are for mandatory proofs, rather than BiB. BiB doesn't have to have these but mandatory proofs are. BiB can stay focus on putting payload data into blobs and verifying the availability of payload blobs via sampling. I'm curious to learn what people think.

How does it sound? We can discuss here or in that Github issue.


### 2026-04-12

**taulepton_** 19:41
responded on github:
```
Conceptually, this type is relevant when we switch from downloading the full payload to only sampling it. We haven't strictly defined exactly when we plan to make the switch (afaik).

From your message, I suspect you expect that switch to take place at the mandatory proofs hard fork? If we have a consensus that the switch will take place at the mandatory proofs hard fork, then I agree with you.
```


### 2026-04-15

**taulepton_** 18:46
<@592004585506340885> sorry for he delay on the write up, its next on my list.

**jtraglia** 19:21
It's all good! I've been quite busy with other stuff recently too. There's no rush.


## Thread: Consideration on `StatelessInput`


### 2026-07-08

**jsign** 21:16
I wanted to do a temp check reg a proposal for editing `ChainConfig` to remove the [blob_schedule field](https://github.com/ethereum/execution-specs/blob/f03c2e0af2df95cd2eed029ba4ea7140acd028c7/src/ethereum/forks/amsterdam/stateless.py#L173). 

The motivation was raised by Han working on Zkboost and realizing that CLs do not have the target blobs or update fraction in their config (these values are only useful for EL to update fees). This creates a challenge for the CL in checking public inputs since doesn’t have that information in its own chain config.

The proposal could be to remove this `BlobSchedule` field, and expect the guest program to have a kind of map like `map[chain_id][Fork][BlobSchedule]`, so at least we keep guest programs generic by `chain_id`. (Which was the original intention to potentially help supporting native rollups with the same guest program or other devnets).

cc <@466102668138512394> <@912415191067676693> <@126385519469789184> <@281967554572976128> <@976542403269910539>  <@402080271563751435>  to get your thoughts.

**0xrubo** 21:27
i give my support. the simpler, the better. at the moment, we override our blob schedule with the one from the chain config. i'd prefer not to.


### 2026-07-09

**omerfirmak** 06:49
Sounds good me to, I don’t make use of it anyway.

**somnergy** 09:32
Sounds good

**deme1744** 16:38
Fine for me too. I too was using it to override the blob schedule that we already have from our static config per chain id. So no need for it.

**jsign** 20:24
guys planning to merge this https://github.com/ethereum/execution-specs/pull/3138
Please lmk if something doesn't sounds good.

(I can't merge since current `forks/amsterdam` is broken for amsterdam, so i cant properly rebase on top of `tests-glamsterdam-devnet@v7.1.0` common ancestor with `forks/amsterdam` correctly yet -- currently investigating with steel guys)

**jsign** 21:59
extra note: now the two-bytes `SCHEMA_ID` has some meaningful semantics on each bytes, which means up to 256 forks, and up to 256 encodings per fork. Maybe the latter sounds a bit too much (prob this will be always 1 or up to 3).
BUt didn't want to introduce complexity reg non-8-bits boundaries stuff either.

**jsign** 22:00
Could also make it 3 bytes, and first 2 being fork num -- so we have more than 256 supported forks (although sounds that should be enough too).

tl;dr: ended up with what the PR proposes. just sharing thinking process


### 2026-07-10

**deme1744** 11:18
So the idea there is to be able to make changes to the object encoding of the input data but fork independent, right? That does seem like a good plan considering how this is still moving a lot.

**jsign** 11:33
Yes, this was actually possibl before but more like in a linear fashion (e.g. 0x0001 and 0x0002 could be both amsterdam, but maybe that was confusing). The SCHEMA_ID change is mostly to make it more clear using each bit for each of those two dimensions, plus adding a starting number for Amsterdam more coherent with provious fork history in case we want to prove older mainnet blocks further down the road.

**deme1744** 11:34
I'm trying to think of how that could/would work practically.

So would the fork id part of the schema id then always refer to any underlying type in the `StatelessInput` that is already defined in consensus and execution layer specs. For example, `ExecutionPayload`, `ExecutionRequests`. We wouldn't ever want to change those independently of fork.

But the top level `StatelessInput` object and any stateless specific part could still diverge fork independent based on the encoding byte?

**jsign** 11:34
Yes, I think that's the right interpretation.

**jsign** 11:35
I think usually the lowest-byte won't change that much unless we do some "out of fork" change that is meaningful (independent of execution_payload)

**jsign** 11:35
so prob will be always 0xXX01 I think.

**deme1744** 11:36
ok, yes, that change makes sense then

**jsign** 11:37
BTW, something we were discussing with  <@466102668138512394>  is that this thing of putting hte fork in SCHEMA_ID to easy deserialization (i.e. knowing which execution_payload is in StatelessINput) makes `chain_config.active_fork.fork` redundant and requires an extra check.

What do you think of potentially removing this field? (and only leave the `activation`? cc <@510413979080720385> <@912415191067676693>

**jsign** 11:37
as a refresher in the current PR (that we removed the blob schedule)
[attachment: image.png]

**0xrubo** 11:39
my take is there should always be a room for sudden and unexpected changes. while we have that option, i'm fine

**jsign** 11:39
I think we have three options:
1. Accept the PR as is, but need to check the first byte of SCHEMA_ID is coherent with that `fork` field. Which is redunant and a bit annoying.
2. In the PR also remove the `fork` field there
3. Do not use the first byte of `SCHEMA_ID` to indicate the fork  and rely on independent SSZ field read to read `fork` and know how to deserialize the execution paylaod (which I think many people find annoying, thus why we went using this `SCHEMA_ID` to ease that with the first byte now)

**jsign** 11:39
Any preferences?

**deme1744** 11:40
3. I dislike the most, I'd prefer the have that prefix as close as possible to the decoding

**0xrubo** 11:40
i need to double check the code, but at a glance it looks like the right thing to do

**jsign** 11:40
Which option you prefer from the three?

**deme1744** 11:40
I also think the removal of that field is fine yes

**deme1744** 11:41
It is literally the same enum value, right?

**jsign** 11:41
Yes.

**0xrubo** 11:42
#2 but still wanna check my code

**jsign** 11:43
I prefer 2. simply to have one less extra check and avoid incoherency -- from another angle feels a bit SCHEMA_ID lives in a different domain (e.g. decide how to decode) rather than internal EL logic activation.
But I think removing the redundancy might be worth it... since if someone misses the check could be dangerous. (So i think option 2. might be safer)

**jsign** 11:43
Sure, no rush. I can wait for you to check 👍

**jsign** 11:45
> could be dangerous
The dangerous case are two forks where the `execution_payload` shape is the same, and some guest program does not check that `SCHEMA_ID[0] == chain_config.active_fork.fork`.
In that case, maybe something weird could happen. (If the two forks have different `execution_payload` shape, then the SSZ deserialization would at least fail)

**deme1744** 11:48
For my understanding, is this the difference for 1 and 2?
1. Would make you use the fork ID for selecting the correct decoding + check on fork id in chain config validation. But what you are saying is that we also have to verify both to be the same, which might be missed. And is also a bit out of place as they are different things. 
2. Would make you do check on fork ID at decoding + use right decoding based on it.

**jsign** 11:49
Correct.

**jsign** 11:50
Option 2. is basically removing a redundancy, and thus a potential source for errors or missed checks that can lead to confusing the right fork or something quite bad. (Apart from just having redundan information in the input)

**deme1744** 11:51
Yes, that extra check in 1 makes it more ugly/annoying/error prone. It's even hard to wrap your head around the potential faulty situations of same decoding / different decoding, same fork / different fork, etc.😅

**jsign** 12:41
Added this commit to the PR: https://github.com/ethereum/execution-specs/pull/3138/changes/b5bd584cf45ee9ade6f520dd16badc53a941fc3e

Let's wait for Rubo to confirm he also prefers this option, and if that's the case we can consider it permanent.
If he finds some problem, we can re-evaluate and revert the commit if needed.

**0xrubo** 14:12
i confirm that it's okay. since the blob schedule override is gone, custom chains like devnets are gonna inherit the mainnet blob params in nethermind.

**0xrubo** 14:14
to reiterate -- `fork` and `blob_schedule` gone from the chain config, `fork` comes in schema id, correct?

**jsign** 14:40
yep


## Thread: Default to execution engine and proof engine


### 2026-04-15

**barnabasbusa** 15:13
I don't like the idea to force engine to be present if proofs are available. It should be up to the user's choice to use proofs even if it means they might miss out on attestation if proofs don't arrive in time.


### 2026-04-16

**barnabasbusa** 10:27
what was the conclusion of this? Are we ok to have the EL as an optional flag now?

**barnabasbusa** 10:28
I think requiring the EL post optional proofs is just silly. Large node operators will not rely on proofs, small operators can afford to miss out on a slot here and there.

**jih2nn** 11:56
I think it's up to design decision. I don't have any strong opinions on either way.

**jih2nn** 11:57
Note that optional proofs targets some time between Glamsterdam and Hegotá. Making the execution engine necessary wouldn't make small operators miss their slots.

**barnabasbusa** 12:00
currently the cl spec says that its a must have

**barnabasbusa** 12:00
so could we drop that definition and make it optional?

**barnabasbusa** 12:01
e.g I wanna be able to run a CL without defining the EL engine api point and also make the jwt secret an optional flag going forward

**jih2nn** 12:03
This is the latest PR: https://github.com/ethereum/consensus-specs/pull/5055

**jih2nn** 12:03
I would say the designs are not set in stone yet but I'd defer answering this optionality to zkEVM team.

**taulepton_** 12:12
So the main reason that we had concluded that we should ship with EL required for optional proofs is because in the failure case where execution proofs become unavailable (for whatever reason) the validator has no recovery path. If they have no EL then they have no EL state and as such can not "fall back" to using EL blocks for validation.

**taulepton_** 12:16
Imo I think supporting no EL for optional proofs is a nice to have but should not be a blocker. I think we need to build strong confidence that the system can run reliably without an EL and failure cases are unlikely / uncommon before we bake it into the protocol for optional proofs. For mandatory proofs no EL is a hard requirement.

**barnabasbusa** 12:24
I would still phrase it that having engine api “highly recommend” but not must have.

**taulepton_** 12:26
I think this is reasonable. I would also cc <@427491045308235776> for input on this topic.


### 2026-04-17

**barnabasbusa** 08:24
https://github.com/frisitano/consensus-specs/pull/3 <@402080271563751435> <@427491045308235776> <@845691100072509460> <@531934490826768418> <@592004585506340885> you all ok with this?

**barnabasbusa** 08:24
this is a PR to 5055

**kevaundray** 08:26
also okay with this 🙏

I think what’s more important is what we set the defaults to be

**jih2nn** 08:27
Can nothing go wrong even when optional proofs validators become majority at the worst case?

**barnabasbusa** 08:27
they gonna start getting penalized if they miss many attestations

**barnabasbusa** 08:28
Nature will take care of the quick recovery if this happens 😄

**barnabasbusa** 08:28
I also do not see any node operator handling serious amount of ETH to willing to opt in for optional proofs tbh

**barnabasbusa** 08:29
The cost of them missing a single attestation with 5000ETH staked already is probably less than the cost of running that EL for a month

**jih2nn** 08:30
Won't they attest to an invalid block as well?

**barnabasbusa** 08:30
if they get no proof, they won't be able to attest no?

**jih2nn** 08:32
They don't check the result of execution engine nor proof engine, no?

**barnabasbusa** 08:32
zkboost would check the validity of the proof no?

**jih2nn** 08:33
Could you elaborate?

**barnabasbusa** 08:33
I thought the proof verification is done by the zkboost process

**jih2nn** 08:34
It's done right after the execution engine call. See L166 in your PR

**barnabasbusa** 08:38
what if we gate the validator's attestation on either the local el or verified gossiped proof?

**jih2nn** 08:39
What do you mean by gating?

**barnabasbusa** 08:44
validator won't be able to attest unless they have received the gossiped proof

**jih2nn** 08:46
In your scenario, you still don't want to rely on its validness, right?

**taulepton_** 09:04
Yes that’s current how it works in lh. We import the block optimistically if no EL exists (do not mark the block as valid or invalid). We then have a hook after successful validation of k/n execution proofs that sets the block to valid and as such ready for attestation.

**barnabasbusa** 09:09
updated the pr to add description about the gating validators

**barnabasbusa** 09:31
is everyone comfortable with this change?

**taulepton_** 09:32
I need to inspect in a bit more detail of the spec change but in spirit based on conversations I am

**barnabasbusa** 09:32
whats the timeline on trying to get the open cl spec pr merged in ?

**barnabasbusa** 09:33
as its all optional, we could even aim to have it rolled out on g*

**barnabasbusa** 09:33
we don't need to be so pessimistic as <@427491045308235776>

**taulepton_** 09:35
We hadn’t set a hard deadline but it would good to have specs finalised in the next week or so. I think all spec changes that may land are in open PR’s now.

**barnabasbusa** 10:31
without a deadline its hard to get things pushed forward.

**jih2nn** 10:33
whip.jpg

**taulepton_** 10:35
Agreed, happy to collab or setting some deadlines

**kevaundray** 10:58
In terms of getting it merged, <@592004585506340885> should we wait for your approval or can we say <@845691100072509460> and <@531934490826768418> is enough?

**kevaundray** 10:59
The SSE issue that I got pinged on is not blocking (replied that we can open an issue for it)

**barnabasbusa** 11:04
I'd feel more comfortable with justin's approve

**barnabasbusa** 11:04
😄

**taulepton_** 11:07
I think the main open Q regarding specs is the proof resigning and I agree its contentious and needs more discussion

**kevaundray** 11:09
This is all encapsulated in the validator.md file? If so, perhaps we can open up another PR for just that, so we can get in Barnabas' change ontop of everything else?

**taulepton_** 11:10
I think Barnabus is merging into the current open PR as target

**taulepton_** 11:11
But I agree with the sentiment that maybe its best to remove for now and then open that as a follow up

**kevaundray** 11:12
Ah hmm Barnabas' change also modifies validator.md

**barnabasbusa** 11:44
<@402080271563751435> the main reason I've added the validator.md comment is because Jihoon's https://discord.com/channels/595666850260713488/1464778559313809538/1494616752577974352 comment

**barnabasbusa** 11:45
I do think its implied, but I don't think we should rely purely on poeople's implied assumption 😄

**taulepton_** 11:45
Yep I think that's a fair statement 😅

**barnabasbusa** 11:46
also regarding your comment regarding whether we should be keeping the assertion or not, I think we should not. Assertion would imply that we expect a validated response imo

**taulepton_** 11:47
Yeah I actually think there's already a bit of ambiguity with the assertion becuase the NOT_VALIDATED state does in practice pass the assertion

**barnabasbusa** 11:47
I also don't think that the node should be in "optimistic" mode if the proof has been received

**barnabasbusa** 11:47
Oh I didn't see this one

**taulepton_** 11:47
yep if the proof is received and validated then the block is marked as valid

**barnabasbusa** 11:48
I feel like this is generally a pretty bad practice lol

**barnabasbusa** 11:48
"not validated"  but "valid" block?

**barnabasbusa** 11:48
😂

**taulepton_** 11:48
Agreed I was a little confused by it. It seems that the optimistic import mechanism was initially intended as optional but in practice it has pretty deep cross deps with the rest of the specs.

**taulepton_** 11:49
hahahaa yep. I think this is also required though

**taulepton_** 11:50
As in we want to be able to import blocks optimistically. That at least allows the beacon node to know the latest proposed block even if they cant yet validate it via EL / PE. This prevents them from attesting to old blocks etc.

**taulepton_** 11:50
Small write up on this here https://hackmd.io/@frisitano/BJ9P2IpQ-e

**taulepton_** 11:54
Regarding fire and forget. I think the implication is that if we do have an EL and the EL returns valid then we should mark the block as valid immediately. If there is no EL then we should just proceed to `proof_engine.notify_new_payload`. I think the "assert" tried to imply this (but didn't do a great job of it).

**taulepton_** 11:55
The PR looks good to me but I would defer to <@592004585506340885> on how best to capture these nuances.

**jih2nn** 12:45
Nicely put. FYI, this is what I meant in the above.

**jih2nn** 12:51
I think optimistic import can be implementation details. The spec will dictate what we should agree on. Maybe cleaner approach could be asserting the EL in the spec but clients may give users an option to rely on the PE. That would also make it easier to merge 8025 spec into the canonical specs.

**taulepton_** 12:53
In practice how do you think we should capture this in the spec? Possibly adding a note to the `assert execution_engine.verify_and_notify_new_payload` to note that if the execution engine is not configured then the call should default to `NOT_VALIDATED` status?

**jih2nn** 12:53
Not asserting in either the EL or the PE in beacon-chain.md but stating that you should pick either of them in validator.md seems a bit contradicting to me. Perhaps there is a better way.

**taulepton_** 12:54
Or are you saying no changes AND no note and just leave it to imp details communicated out of band?

**jih2nn** 12:54
I was thinking about this without 8025. What about a client not calling the EL today? Does it put us in the same situation?

**jih2nn** 12:55
I would need to know what other people think in order to answer this, especially from client teams. Do all clients prefer to make the EL optional?

**taulepton_** 12:55
In terms of client implementations its not supported but conceptually yes if they dont call the EL then the execution payload is `NOT_VALIDATED`

**jih2nn** 12:56
At the end, the spec is basically what we agree on. It seems we're trying to reach to that consensus at the moment. (Or I'm just the only one who is left behind lol)

**taulepton_** 12:57
Yep and I think this is largely composed of two main questions:
1) Do we want to support no EL at the CL specs layer
2) How do we effectively represent the no EL flows at the CL specs layer

**jih2nn** 12:59
Ah, so the consensus is not calling the EL at all? Or you can call the EL but you don't have to?

**jih2nn** 13:00
It's the latter I think, based on what you described above

**taulepton_** 13:00
Currently the specs (without EIP8025) enforce that you MUST call the EL

**taulepton_** 13:01
But what I mean to say is that conceptually / logically if you do not call the EL then you have no idea abou the validity of the execution payload and as such that execution payload must be considered `NOT_VALIDATED`. i.e. you would skip atttestions that are based on this block.

**jih2nn** 13:02
Umm.. but what if you have k+ proofs?

**taulepton_** 13:02
That's only relevant for EIP8025

**taulepton_** 13:02
In EIP8025 if you have no EL but have validated k of n proofs for a specific execution payload then you mark it as valid

**jih2nn** 13:04
Okay so for 8025, you don't have the EL. In other words, even it you have the EL, what it says should not affect on your behavior.

**jih2nn** 13:04
And.. I thought we're discussing 8025? 😂

**taulepton_** 13:05
We are but I think I got confused by this `I was thinking about this without 8025. What about a client not calling the EL today? Does it put us in the same situation?`

**jih2nn** 13:05
Ah, please drop it. I thought the EL is optional in 8025. It was just my thought exercise on how to specify the optional EL. But it's completely gone, right?

**taulepton_** 13:06
So this is also underdefined in the specs. Currently in my LH implementation the EL response always takes priority.

**taulepton_** 13:06
If there is no EL then we use the PE to drive forkchoice.

**jih2nn** 13:07
Wait, I'm confused. So you can optionally use the EL response?

**taulepton_** 13:07
No you can optionally have an EL

**taulepton_** 13:08
So if you have no EL configured then the proof engine drives forkchoice

**taulepton_** 13:08
Previously we had concluded that we should have both EL and PE (proof engine). <@412614104222531604> opened a PR to remove the EL requirement so the EL is only optional.

**jih2nn** 13:09
Which one do you priotize when the EL and PE disagree?

**taulepton_** 13:09
EL

**taulepton_** 13:09
currently at least

**jih2nn** 13:10
If we were to go with this decision, this is my thinking: https://discord.com/channels/595666850260713488/1464778559313809538/1494681636892049408

**jih2nn** 13:11
But I feel like the design decisions are not set in stone yet. I think settling in what we want would be the first step. Perhaps we want to invite more client teams to weigh in.

**taulepton_** 13:12
I think that would be sensible

**jih2nn** 13:13
I'm about to call it a day by the way. Will catch up later. Thanks for sharing your thoughts <@402080271563751435>!

**taulepton_** 13:13
Thanks! Have a good weeked 🙂

**barnabasbusa** 18:04
<@314771702418505728> any chance you could also read through the thread and let us know what you think?


### 2026-04-18

**jih2nn** 06:26
As a second thought, for faster progress, I think we can go with asserting the EL for now. Removing the EL seemed contentious based on the discussions in Cannes. But getting in-depth client feedback and driving a consensus at this stage is quite difficult, and we can always change it later.


### 2026-04-20

**kevaundray** 14:57
Yeah would suggest we write an issue detailing the design space and then making a decision to make progress.

 <@402080271563751435> was you leaning towards having the EL always be there or making it highly recommended?

**taulepton_** 15:20
Upon reflection I think it's best to keep the EL as required as it is the more conservative approach and better fit for a proposal. This also means less diff and clean isolation in the specs. I would then defer to ACD if they want to change it to optional.

**taulepton_** 15:22
I think we need to build up evidence of stable devnets with real proofs before we change this.

**taulepton_** 15:23
But client teams can easily support no EL mode if they wish. We are supporting no EL in `eth-act/lighthouse`.

**taulepton_** 15:33
I'm in agreement with this

**kevaundray** 16:20
sounds good -- could we make an issue for this on consensus-specs?

**taulepton_** 17:36
https://github.com/ethereum/consensus-specs/issues/5140


### 2026-04-22

**jtraglia** 17:44
<@402080271563751435> <@427491045308235776> Sorry it took me so long to chime in here. The PR looks good to me. Thank you for removing the resigning design for now; we can continue to discuss this. I'm okay with merging the PR whenever you guys feel that it's ready. If necessary, we can follow up on the canonical-chain linkage stuff. These feel resolved to me though.

**jtraglia** 17:45
When it comes to feature specs, I prefer small iterative changes 😅

**jtraglia** 17:46
Like it's okay for things to not be perfect. As long as they are improvements.

**taulepton_** 18:06
Sounds good to me. Thanks for reviewing everything!

**taulepton_** 18:07
Noted, I will be mindful moving forwards.

**jtraglia** 18:25
Merged 🙂


### 2026-04-23

**taulepton_** 08:54
<@412614104222531604> I notice you’re getting some reviews on the open PR for no EL support. Would you be able to change the PR’s target branch to upstream main please?

**taulepton_** 08:54
You may need to rebase the latest changes

**barnabasbusa** 11:45
https://github.com/ethereum/consensus-specs/pull/5151

**taulepton_** 11:53
<@412614104222531604> did you make progress on the no EL validator?

**barnabasbusa** 12:00
sorry no


## Thread: Encoding execution payload efficiently into blobs


### 2026-02-02

**kevaundray** 13:55
Makes sense; I think it should be okay if we decompress within the guest program rather than compress. So the compression is done by the builder only and they can use whichever version they want given the compression format itself is stable

Compressing within the guest program would likely mean that we would need to pin a library and version though

**kevaundray** 13:56
Encode also includes the packing, so if we are packing more bytes it contributes to the overhead

**kevaundray** 13:56
In a systems language like Rust, I think the packing would negligible though

**taulepton_** 13:56
Yep that would be the idea but then how do you determine what the compressed size of each tx is?

**taulepton_** 13:57
Ideally transactions should pay for compressed number of bytes their tx consumes

**taulepton_** 13:57
maybe simpler to just pay for uncompressed number of bytes however

**kevaundray** 14:04
In the current EIP, I think transactions don't pay for the payload blobs -- if we added that then I think it would require some changes

**taulepton_** 14:05
I think it will be needed to make the transaction inclusion process fair

**taulepton_** 14:05
otherwise the economics of type 3 / non-type 3 are assymetrical

**taulepton_** 14:07
that's essentially only charging type 3 transactions for blob resource consumption and letting non type-3 transactions get it for free

**kevaundray** 14:49
sorry was in a call

**kevaundray** 14:50
Yep I agree (noted in the PR), I think it would be good to get RIG's opinion on this because the non type-3 transactions are payload blobs which are produced by the builder

**kevaundray** 14:56
> RLP gave us slightly better results than SSZ, but this shouldn't be a stopper for SSZ adoption, if any.
This is RLP of the transaction list to be clear and not of the transaction. It likely does not make a significant difference in this case

> Although it is rare, bitpack_254 led us to smaller blobs than naive_31. bitpack_254 took nearly 6 times more for decoding, which is roughly 6 milliseconds per blob.
The slowdown is mainly because of python overallocating for bits -- I think it should be roughly the same. Yep, I think bitpack can be made readable, I was originally thinking of the more denser complicated strategy where the packing is made based on the modulus

> With current gas limit (60M), there are 1-2 payload blobs per block, and current target blob is 14. Let's see how this changes by the time BiB could be shipped.
Isn't it roughly linear?

> I've noticed that the data used is execution_payload not transactions, but it shouldn't matter much.
Can you say where this was?

**jih2nn** 15:14
> > Although it is rare, bitpack_254 led us to smaller blobs than naive_31. bitpack_254 took nearly 6 times more for decoding, which is roughly 6 milliseconds per blob.
> 
> The slowdown is mainly because of python overallocating for bits -- I think it should be roughly the same. Yep, I think bitpack can be made readable, I was originally thinking of the more denser complicated strategy where the packing is made based on the modulus
Yep my point is we should not waste space just for the sake of simplicity when we don't even know how complex it is. It is not late to make a decision after learning trade-offs.

> > With current gas limit (60M), there are 1-2 payload blobs per block, and current target blob is 14. Let's see how this changes by the time BiB could be shipped.
> 
> Isn't it roughly linear?
Gas limit and blob count might increase with different ratio, not sure.

> > I've noticed that the data used is execution_payload not transactions, but it shouldn't matter much.
> 
> Can you say where this was?
nvm, I was skimming on mobile.

**kevaundray** 15:40
> Yep my point is we should not waste space just for the sake of simplicity when we don't even know how complex it is. It is not late to make a decision after learning trade-offs.
My comment in the PR was saying we should do the simple thing first, then benchmark to see if the complex thing even saves us anything significant; noting that we need to save enough bytes such that we remove a whole blob.

In this case, the bitpacking version might be okay though!

> Gas limit and blob count might increase with different ratio, not sure.
Yep, I was mostly thinking of the size of the data that needs to go into blobs being roughly linear with the gas limit

**jih2nn** 15:50
> My comment in the PR was saying we should do the simple thing first, then benchmark to see if the complex thing even saves us anything significant; noting that we need to save enough bytes such that we remove a whole blob.
> 
> In this case, the bitpacking version might be okay though!
Yeah agree with doing simple thing first. I'm saying that there will be a case that naive packing consumes one more blob and the packing algorithm, which can avoid such case no matter how rare that is, that I linked doesn't look that complex.

> Yep, I was mostly thinking of the size of the data that needs to go into blobs being roughly linear with the gas limit
Ah, I was focusing on the ratio between gas limit and max blob count. i.e., how much payload blobs take up the blob count. I also think gas limit and block size will be linear.

**taulepton_** 15:52
>  Yep, I was mostly thinking of the size of the data that needs to go into blobs being roughly linear with the gas limit
A quick comment on this. 0 bytes are cheap in call data. Currently, the protocol allows this because we use snappy compression when gossiping EL blocks. If we do not apply any compression, then we could have attacks in which a user introduces a bunch of cheap 0 bytes in the call data. reference: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7623.md#rationale

**taulepton_** 15:53
As an aside maybe we should consider benchmarking snappy compression since its already used in the CL?

**kevaundray** 15:57
Ah right, does this lean towards always charging for the uncompressed data?

**taulepton_** 15:59
I would need to give this more thought as I'm not sure what the best approach is just yet. But this is certainly something that we need to consider.

**kevaundray** 16:14
Added snappy and according to this, it's only better than nothing -- can recheck public link
[attachment: Screenshot_2026-02-02_at_16.11.51.png]

**kevaundray** 16:16
It seems to have better compression speeds if we isolate it, but the compression ratio doesn't seem that competitive

**taulepton_** 16:16
Right Snappy isn't necessarily optimised for compression factor. it's meant to be very fast.

**kevaundray** 16:18
I wonder if zstd at level 1 will give better or comparable speeds with better ratios

**taulepton_** 16:18
quite possibly

**kevaundray** 16:18
snappy would be an easier sell though because its already there as you noted


## Thread: Ethrex input deserialisation


### 2026-04-20

**kevaundray** 09:54
Cc <@281967554572976128> for visibility

**kevaundray** 09:57
Expanding: one thing we found was that for the execution spec tests, ethrex seemed to be preprocessing the SSZ’d execution witness, such that the guest program would see it as rkyv vs having the guest program see the ssz execution witness and then any preprocessing would be done inside of the guest program. 

This would effectively mean that all guest programs had the same external API


### 2026-04-21

**jsign** 22:42
<@281967554572976128>, related to this, just worked on using the `eip-8025` feature in Ethrex for `ere-guests`. While doing that I found some problems in how `NewPayloadRequest` and `ExecutionPayload` definition against `consensus-specs` (thus `ere-guests` which was compliant).

Plus, I added a new entry point for hte guest program which receives the raw bytes, so we could push as much logic as possible that we had in `ere-guest` to rely on Ethrex logic as it should (e.g. new payload request hash tree root calc,  `NewPaylaodRequest` -> EL block conversion, validations, etc -- now basically `ere-guests` is a quite thin wrapper 😄 )

Ethrex PR whenever you have to take a look: https://github.com/lambdaclass/ethrex/pull/6516

If you're interested, here's the `ere-guests` PR that uses that branch PR which shows how ti simplified a lot of stuff: https://github.com/eth-act/ere-guests/pull/39 (No need to review -- just if you're curious).

Apart from moving Ethrex much closer to EIP-8025 specs and simplify ere-guests life setting a great north start for other ELs, I think this also helps <@699571793488510986> current experimentation, since these mismatches that I fixed could be confusing. He is working on moving `ExecutionWitness` to SSZ which would be the last remaining part to make the whoel raw bytes be SSZ, instead of current SSZ(newPaylaodRequest)+rkyv(ExecutionWitness) hybrid that Ethrex supports. (Although as I chatted with <@699571793488510986> (and I see <@427491045308235776> msg above), prob the best thing to do is to make `ExecutionWitness` be spec compliant also in structure rather than only SSZ encoded; but that can be the next step for Ethrex)


### 2026-04-22

**ivanlitteri** 18:50
Thanks Kev!

**ivanlitteri** 18:50
Also thanks Ignacio for the PR, I was about to review it


## Thread: First [`tests-zkevm-benchmark` release


### 2026-08-18

**jsign** 17:06
Opening thread if someone wants to take a shot in running them and provide feedback.
Take it as an experimental release since it is the first official one for benchmark fixtures.


### 2026-08-19

**omerfirmak** 16:42
Ran these natively, all look good.

**ivanlitteri** 19:11
Clean run on ethrex too!


### 2026-08-22

**gtrintinalia** 02:17
Zesu natively all good too. On Ziskemu, we got 9 failures with the step limit reached


## Thread: Futher zkvm-standards to review & approve


### 2026-05-12

**marcinbugaj_94168** 14:03
Everyone interested in the subject, please review:
- https://github.com/eth-act/zkvm-standards/pull/17
- https://github.com/eth-act/zkvm-standards/pull/24
- https://github.com/eth-act/zkvm-standards/pull/28


## Thread: Gloas rebase


### 2026-05-22

**kevaundray** 20:42
thread 🙂


### 2026-05-25

**kevaundray** 09:25
<@199561711278227457> advised to perhaps wait another month since there are quite a few bugs on gloas right now

**kevaundray** 09:25
cc <@531934490826768418> and <@412614104222531604> for visibility

**parithosh** 09:29
Yeah i'd def wait till we have some stability on devnets, enough such that there's some confidence in the codebases and worth a rebase

**manunlp** 09:31
OK makes sense, thanks!


### 2026-05-26

**taulepton_** 13:44
https://discord.com/channels/595666850260713488/1451216716062523507/1508823604370870442

**taulepton_** 13:46
Thanks for working on the consensus-specs rebase <@531934490826768418>! I will provide a review in the coming days but looks reasonable to me from a brief look

**manunlp** 14:28
Will try to implement this spec PR in Prysm, to see if there is some hidden difficulties (seems not, but we never know)


## Thread: Hardfork dependent components


### 2026-03-18

**kevaundray** 11:38
The idea was to make it hardfork independent, so if 8025 is enabled then nodes could process the execution payload via proofs, but if not then nodes would do what they do now with an EL

**kevaundray** 11:41
Im on mobile, so I can’t find the dialogue, but implementations would have the conditional flag that you noted — the initial rollout would actually do both EL verification and proof verification to allow us to collect metrics and build good observability infrastructure for this

**kevaundray** 11:42
Found the thread on the latter point: https://discord.com/channels/595666850260713488/1451216716062523507/1464778559313809538

**deme1744** 12:13
Yeah, I understood that. Basically just logging/metrics to see if its result is in line with EL execution.
And then as next step a node can start actually basing it's validation on it.

**deme1744** 12:14
I was just pointing out that in current specs, there is no such conditional. And also, it is an `assert` at the moment, making the specs already in this "next step".

**deme1744** 12:15
No big deal for now, as long as it is clear that the intent is to have this fork independant. I wasn't fully sure however initially, purely on the specs, but did assume so.

**kevaundray** 12:28
Ah right, yeah I think this is a good point -- Tau also made a comment re this yesterday: https://discord.com/channels/595666850260713488/1483418721367363594/1483419358159175742

**deme1744** 12:55
Ah, I didn't see that. But yes, I did see that Fork based PR that got added later on, for tests to pass.


### 2026-03-19

**taulepton_** 13:37
Agreed with what's mentioned above regarding not being a hard fork. Good catch on the assert <@510413979080720385>, we should remove that from the specs. In practice we want to drive the proof engine forwards using execution proofs but this should not have a practical impact on fork choice / consensus.


### 2026-03-20

**taulepton_** 22:03
hey <@510413979080720385> I wanted to bring it to your attention that the proof node API has changed and an example of the updated API has can be found here - https://github.com/eth-act/zkboost/blob/master/crates/client/src/lib.rs#L49. Also cc: <@531934490826768418>


### 2026-03-21

**deme1744** 17:28
Thanks, I didn’t have to time to check the code yet but will do on Monday. Are the changes described somewhere or just in code atm?

**taulepton_** 18:13
As far as I'm aware, there is no specification for the new proof node api so I would suggest using the code as a reference. I've flagged the lack of specfication with <@427491045308235776>


### 2026-03-23

**han0110** 07:25
Before we have the formal spec for the proof node API, the latest zkboost API doucment can be found in [`api.json`](https://gist.githubusercontent.com/han0110/5e9790e9fa224dc3aaa77264e7cbe5f3/raw/3334cdc71ba491f40732c5a5e7e47129aa2b67e8/api-v0.3.0.json) ([rendered](https://petstore.swagger.io/?url=https://gist.githubusercontent.com/han0110/5e9790e9fa224dc3aaa77264e7cbe5f3/raw/3334cdc71ba491f40732c5a5e7e47129aa2b67e8/api-v0.3.0.json)).

**kevaundray** 11:21
do you think this should go into execution-apis?

**taulepton_** 13:48
nice this is useful!

**taulepton_** 13:53
Execution-apis may be a suitable home for it, but I'm not certain. The main resistance I'd have to putting it in execution-apis is that execution-apis is primarily associated with EL api's, whereas this is a distinct and standalone proof node/service. As such, it may be cleaner to introduce a new repository `proof-apis` which serves as the api home for the proof node. I don't think we need to do this urgently as the API spec <@466102668138512394> provided above will allow people to build from and we don't have multiple implmentations at this point. However at some point, if we do have diversity at the proof node layer, then we should consider centralising specs.

**kevaundray** 13:58
> primarily associated with EL api's,
Yeah this was my initial concern too

**kevaundray** 14:00
I do think creating a new repo like you mentioned `proof-apis` would be better than having a gist file right now, so there is a central place where we can find and update it


### 2026-03-30

**taulepton_** 13:20
<@281967554572976128> this is the API spec I mentioned in DM.

**ivanlitteri** 13:26
Thanks!

**ivanlitteri** 13:27
I made it work btw, the whole stack

**taulepton_** 13:36
Wow, that was fast 😅 Nice work!

**taulepton_** 13:37
Wen demo?

**ivanlitteri** 14:43
Haha, I'm doing dummy proofs rn, I'll try to plug a proper prover worker.

**taulepton_** 14:44
cool sounds good. Regarding the prover, are you spawning that directly, or do you plan to use the ere / zkboost integration?

**ivanlitteri** 21:28
I'm planning on doing ere/zkboost integration. Our first implementation of EIP-8025 (https://x.com/ethrex_client/status/2037929626316472493?s=20) used a local proof engine and proof coordination logic. These are not really needed in the EL thanks to zkboost; nevertheless it was faster to do it that way at first because we inherited that logic from our L2 crate

**taulepton_** 21:31
Right, I was a little bit confused as to why your ethrex client had implemented the proof engine API. Can you clarify whether your intention is to use the ethrex as a node client to provide zbkoost with the witnesses' data, or if you plan to integrate some proof system as well?

**ivanlitteri** 21:37
For now, I want to use zkboost. The only reason I'd have a proof system integrated as well would be as a fallback mechanism (but I need to think better if it's worth the code complexity, using zkboost cut ~3k lines of code)

**taulepton_** 21:38
Can’t you clarify what’s you’re integrating. Is it just ethrex or something else (a custom prover?)

**ivanlitteri** 21:40
It'd be just ethrex

**taulepton_** 21:41
ahh ok got it. I think in that case you can just replace reth with ethrex in the kurtosis config I provided.


## Thread: Hey, new release of zkEVM specs & tests


### 2026-03-13

**jsign** 00:17
Opening thread for any comment/discussion.


## Thread: Hi @Ivan _ ethrex, let's discuss if


### 2026-06-10

**thegaram33** 16:42
I have most of the EL spec implemented locally, can push and share after some more testing and cleanups.

And some spec updates are here: https://github.com/ethereum/EIPs/pull/11763


### 2026-06-12

**ivanlitteri** 18:12
Hey!

**ivanlitteri** 18:12
Thanks for sharing the spec updates

**ivanlitteri** 18:13
We didn't start implementing it yet, but we're glad to collaborate on your implementation

**ivanlitteri** 18:13
We don't want to be a blocker, let us know anything you need from our side!


### 2026-06-29

**thegaram33** 08:05
Hey <@281967554572976128>, I shared the current progress here: https://discord.com/channels/595666850260713488/1451216716062523507/1521063588377268245

Specifically, this is the ethrex diff: https://github.com/lambdaclass/ethrex/compare/v18.0.0-rc.1...Thegaram:ethrex:eip-8142-block-in-blobs

The goal here was to prototype BiB to find spec and implementation concerns. But I'd love to hear any feedback from your team and eventually merge a version of this into upstream ethrex.

**ivanlitteri** 16:03
Hey! This is great. We’ve taken a look at the diff and it looks very good overall .

Feel free to open a PR to further discuss implementation details there


## Thread: Hi guys, Recently, I’ve seen the


### 2026-07-15

**jsign** 13:36
Creating a thread here.

**jsign** 13:36
As think as <@628018527470616606> and <@126385519469789184> are refering to -- prob we will need guest programs to be architected in a way to do what SP1 originally named "subblock proving".

**jsign** 13:36
This does not necessarily mean requiring changes in the protocol.

**jsign** 13:36
You can think more like splitting the execution and proving into "BAL parts"

**jsign** 13:37
and then gluing together

**jsign** 13:37
Or also as having intermediate roots which was the original SP1 idea.

**jsign** 13:37
So at least you paralellize the RISCV emulation part which is currently mainly single threaded.

**jsign** 13:38
<@402080271563751435> is planning to explore this more in detail soon to understand at which gas limits this might be required -- but definitely it will come to a point wher simply single-threaded RISCV emulation at a particular gas limit will be a bottleneck

**joomanhan_41909** 13:39
Thanks it all make sense. is this already included on zkEVM or planned?

**jsign** 13:39
It is kind of the same parallelization that ELs do using BALs, but doing proof aggregation instread of using "threads" say.

**jsign** 13:39
I think for now is more in the experimental phase starting soon, since we need to udnerstand better at which gas limit we will definitely need it.

**jsign** 13:40
The answer might change dpeending on the zkEVM too -- some zkEVM might have a slower or faster emulation speed, so the answer can change.

**jsign** 13:40
But I think starting with one guest program and one zkEVM is a good start to start having an idea about this topic.

**omerfirmak** 13:41
I can give it a try when I have the time.

**joomanhan_41909** 13:43
<@774033563732541451> Thanks for explain! all questions are cleared on my end 🙂

**joomanhan_41909** 13:46
do we have an articles/writings i can dig a bit more about this?

**omerfirmak** 13:55
> Or also as having intermediate roots which was the original SP1 idea.
I thought this was needed but forgot to consider BALs. It should be fairly straightforward if BALs are utilized. Only BAL's read-only entries might be a little problematic.


## Thread: Hi,


### 2026-05-19

**jsign** 18:43
Do you mean to `ere-guests`? Since `zkevm-benchmark-workload` pulls ELFs from `ere-guests`.
Reg v0.18.0, <@466102668138512394>  was working on this in `ere` today so, I would expect this to land in `ere-guests` soon.

**jsign** 18:46
The way we are thinking of new guest program integration is by pulling executable-ELFs from EL guest repos (e.g. releases). Mainly because we want to avoid `ere-guests` to fully compile the ELF given there are so many different languages.

Until the zkVM standards are more broadly supported by everybody, pulling final ELFs should be okay. But the idea is that guest repos publish a relocatable-ELF, and in ere-guests we can do the final linking with each zkVM precompile to generate the final ELF per zkVM.

So guest programs can only compile a single relocatable-ELF and don't have to deal with multiple zkVMs, and ere-guests can do the final linking and generate multiple final ELFs per zkVM that supports the standard.

(As a middle ground for now should be fine for guest repos to publish final-ELFs (e.g. targeting Zisk or simialr).. mostly sharing the idea here).

**jsign** 18:58
BTW, this is a rather new take on how to integrate non-Rust guest programs (and eventually Rust ones too). So we still have to do some work in ere-guests to support this flow! Working on this soon

**maximmenshikov_** 19:06
That's great, looking forward to ere-guests update.

**maximmenshikov_** 19:09
<@774033563732541451> we indeed have Nethermind integrated now, just probably not the iconic way that is expected.

I would rather vote against relocatable ELFs for now, though I didn't fully investigate if we can work with relocatable ones.

**jsign** 19:15
Cool, yeah I think for a while we can start with final ELFs that you can publish... and after some things settle in zkVM standards support we can dig deeper into a more modular pipeline if possible. Let's go in steps to make integration simpler


### 2026-05-20

**han0110** 00:16
Will work on upgrading `zkevm-benchmark-workload` (and  `ere-guests`) to use zisk `0.18.0` today, will also try to add a raw stateless input fixture mode so we don't need to integrate the guest IO serialization yet. So with your `elf` and `vk` you will be able to run the benchmark suite with serialized input fixtures (using the `--bin-path` flag).

**jsign** 00:29
Nice. I'm starting to work on being able to fill EEST benchmarks with the new `statelessInputBytes`/`statelessOutputBytes` fields that we added for regular EEST tests.

With that, we could use EEST fixtures directly to pick the `statelessInputBytes` to send directly to the guest programs -- that's kind of the holy grail to simplify a lot of our tooling (e.g. stop using Reth to generate the execution witness in EEST benchmarks inside `zkevm-benchmark-workload`).

The main reason why I've to work on this separately for EEST benchmarks given we already have this working for EEST tests, is that filling EEST benchmarks with the Python spec is very slow (not possible). Usually, EEST benchmark fixtures are filled with Geth in `execution-specs`. For EEST tests, Python spec is fast enough so we fill with that. 

So that means that I need to make some changes such that Geth t8n returns what's needed to fill EEST benchmarks. 

Things are a bit messy now since zkevm@v0.4.1 is targeting `bal-devnet-7` -- so I've to discover how ready Geth is on that front such that the execution witness it generates matches theoretically what the Python spec would do (in theory they both should match). But given `bal-devnet-7` is quite new, not sure yet that will be the case.

So a bit of juggling balls for me in the next days, but if we can get both EEST benchmarks to also come with `statelessInputBytes` and `statelessOutputBytes` as defined in our specs; then we might be able to remove a decent part of `zkevm-benchmark-workload` complexity.

Basically it could always read EEST fixtures directly, avoid the `witenss-generator-cli` stuff, and pipe directly the bytes into the guest programs both for EEST tests and for EEST benchmarks. (assuming guest programs we use comply with zkevm-eest releases, which is also our goal). (And I think indirectly will simplify some ere-guests parts since can stop caring a bit about input preparation -- maybe only use case that need it is proving mainnet blocks)

**han0110** 01:06
That'd simplify a lot on `ere-guests` side for sure! And we can move the `(new_payload_request, execution_witness) -> stateless_input_bytes` to `zkboost`. Eventually `ere-guests` host code would be like a subset of `zkevm-benchmark-workload` that does some basic execution testing on CI.

**jsign** 01:08
yes!


## Thread: How are EIP-8025 optional proofs


### 2026-07-10

**ladidan** 09:33
<@219015859182632960> asks:

> How are EIP-8025 optional proofs expected to work? I see https://github.com/eth-act/lighthouse optional-proofs and https://github.com/eth-act/zkboost. The latter points at an EL and an ERE server.
> 
> Is the idea that there's a public --proof-engine-endpoint? Or does the current design envision running additional services locally, in addition to a CL and EL?

<@466102668138512394> <@402080271563751435> for visbility

**taulepton_** 10:23
A participant who wants to generate proofs (opt in) will run an EL and a  "proving cluster", which is orchestrated by zkboost. 

A participant that exclusively wants to verify proofs will run a zkboost sidecar in verify mode, and the CL will invoke zkboost via the proof node API to verify proofs. However, this may change in the future as we are exploring embedding the verification keys and logic within the CL itself.

zkboost is a local service - there is no public endpoint. This is critical because a client does not want to "outsource" proof verification to a third party, as this would introduce a trust assumption that the external party is verifying the proofs correctly.

There is potential for a public endpoint to request proof generation from - however, this is not planned currently.

**yorickdowne** 17:19
Got it thank you! And the zkboost sidecar in verification mode connects to what to get the proofs generated by someone else?

**taulepton_** 17:27
Proofs are gossiped over the consensus layer p2p network (I.e lighthouse). Lighthouse then sends a proof verification request to zkboost with the proof in the request body. Zkboost does the verification and returns the result. Zkboost is stateless and exposes a http api. Similar pattern to how CL <-> EL communicate.

**yorickdowne** 20:52
Thanks! I’ll play with it. I saw “mandatory EL” in zkboost but I think that’s just for proof generating mode. I appreciate the guidance


### 2026-07-11

**taulepton_** 09:05
Technically speaking, for EIP8025, we do mandate that node operators run an EL - this is because we do not want to introduce load-bearing assumptions on execution proofs just yet (this will come later in the mandatory proofs hardfork). The primary objective for eip8025 is to introduce execution proofs as first-class objects so we can gain experience on a live network. However, I have introduced no EL support in Lighthouse (for research and experimentation purposes), and you can find examples of how this works in the integration test cases here: https://github.com/eth-act/lighthouse/blob/optional-proofs/testing/proof_engine/src/lib.rs


### 2026-07-13

**yorickdowne** 08:15
Thanks for the guidance! This is the `config.toml` I have now for zkboost. I am running Lighthouse with an EL, but I don't want to force the user into `debug` namespace or a specific EL, so I'm downloading genesis.json instead

```
port = 3000
# Dummy to satisfy config requirements - if this is a Geth or Reth instead with debug_ namespace,
# zkboost will read debug_chainConfig
el_endpoint = "http://localhost:1"
# Chain config downloaded by entrypoint, means el_endpoint won't be used at startup
chain_config_path = "/var/lib/zkboost/network/config/genesis.json"

[[zkvm]]
kind = "verifier"
proof_type = "ethrex-openvm"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-ethrex-openvm.vk"

[[zkvm]]
kind = "verifier"
proof_type = "ethrex-sp1"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-ethrex-sp1.vk"

[[zkvm]]
kind = "verifier"
proof_type = "ethrex-zisk"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-ethrex-zisk.vk"

[[zkvm]]
kind = "verifier"
proof_type = "reth-openvm"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-reth-openvm.vk"

[[zkvm]]
kind = "verifier"
proof_type = "reth-sp1"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-reth-sp1.vk"

[[zkvm]]
kind = "verifier"
proof_type = "reth-zisk"
program_vk_url = "https://github.com/eth-act/ere-guests/releases/download/v0.13.0/stateless-validator-reth-zisk.vk"
```

And then for Lighthouse run as usual, but add `--proof-engine-endpoint http://zkboost:3000`

**yorickdowne** 08:47
To have this work on mainnet, I am assuming I'd need specific bootnodes, or static peers, so that Lighthouse receives proofs via P2P. Are mainnet bootnodes for that purpose running? And what are they, if so?

**han0110** 09:38
Currently `zkboost` also depends on RPC endpoint `debug_executionWitness` to fetch execution witness of a payload, so far we have been testing with `reth` and only support the format of it, to support other EL we'd need to impl additional handler for each I think (e.g. `geth` has slight different format iirc). Do you have any specific EL you'd like to try?

**yorickdowne** 10:05
It does that for verification? Or is that only required when constructing proofs?

**han0110** 10:10
Ah no, if only verification endpoint is used it won't need `debug_executionWitness`.

>  Or is that only required when constructing proofs?
Yes

**yorickdowne** 10:10
Perfect.

**yorickdowne** 10:10
So, good enough for now. If there are mainnet nodes I can point to for bootnode or static node so I get proofs via P2P great; if not then that has time

**yorickdowne** 10:11
Moving the verifier into the CL eventually would make sense tbh. No need for a sidecar, and no need to somehow get the config from a `debug_` endpoint. The CL already knows chain config.

**yorickdowne** 10:11
No rush ofc, that's not real until Hegota

**han0110** 10:15
I'm not aware of such proof generation node on mainnet now (perhaps <@402080271563751435> can confirm).

Yeah ideally CL would verify the proof locally without `zkboost`.

**taulepton_** 10:46
As far as I'm aware, no node operators are producing and gossiping proofs on mainnet. <@824439091004309535> mentioned that a fork of my lighthouse optional-proofs branch would be created for an ethproofs effort but I'm not sure what the ambition or status of that work is.

**yorickdowne** 10:47
Thanks! Early days yet. For now I have something to play with, and if/when proofs show up on P2P, I can try out the verifier. I appreciate the assistance!

**taulepton_** 10:48
most welcome - I think this is an interesting direction and I'm also curious if we can use the ethproofs to seed mainnet p2p - that would be <@824439091004309535> domain


## Thread: I think the zkevm branch (and resulting


### 2026-07-28

**deme1744** 08:52
<@774033563732541451> Not sure if you saw this message. Should I create an issue on the execution-specs repo for this to track?

**jsign** 11:46
<@510413979080720385> ah thanks for the heads up, i missed this message. Yes, indeed I think we should update hash_tree_root in the guest program to be aligned with EIP7688. I'll take this as a high priority so we include the change as part of the new release when `glamsterdam-devnet-8` gets launched.

**jsign** 11:46
asking out of curiosity: this eip was already in `glamsterdam-devnet-7` -- for you running the tests you supported both non-progressive and progressive in your codebase?

**deme1744** 12:32
Initially the test fixtures were working fine, but then as I updated to use the latest version of the Nimbus CL types the `new_payload_request_root` started failing.

**deme1744** 12:34
Some context: our stateless execution codebase is located under the same repository as the nimbus EL client. But we make use of the nimbus CL code base as a library basically. The issue was triggered when I updated to a newer version of this which had moved from non-progressive to progressive.

**jsign** 12:35
ah makes sense

**deme1744** 12:35
For now I just comment out that part of the validation result comparison

**jsign** 12:35
When I've the changes in the spec ready, maybe I'll do some `v0.6.2-experimental`  that only changes tho EIP7688 -- at least for some fixtures and you maybe want to give it a shot?

**deme1744** 12:36
sure

**deme1744** 12:36
Feel free to ping when they are up

**jsign** 12:36
will do! thanks!

**jsign** 13:24
<@510413979080720385> https://github.com/ethereum/execution-specs/pull/3248
I'll cherry-pick it into `v0.6.2`, fill some tests and share a .tar.gz here for you to give it a try

**jsign** 13:25
---
cc <@402080271563751435> <@466102668138512394>  about this change.
Technically it should simplify things with CLs, since this is a re-alignment of `NewPayloadRequest` with Gloas.

<@466102668138512394> mainly wondering now for zkboost if you didn't find this friction reg CL checking public inputs for `glamsterdam-devnet-7`?

**jsign** 13:26
(also cc <@281967554572976128> <@912415191067676693> <@524738020033691659>  <@976542403269910539>  about this upcoming change in the specs -- mainly for your SSZ libraries)

**jsign** 13:35
<@510413979080720385>  (and others if interested), took v0.6.2 and cherry picked that #3248 and filled a subset of fixtures: [fixtures_partial_v0.6.2_plus_7688.tar.gz](https://drive.google.com/file/d/1QYYrJybu-SEIAn2s6LI6oIT6EOOqyODC/view?usp=sharing) to do a temp check if things look okay with this. (I'll leave #3248 in draft until getting some feedback!)

**deme1744** 14:00
I've just quickly tried it, but pretty much each test case fails. It's because execution fails. It can be that something is still missing/wrong on our side too. I'll debug a bit where the failure happens exactly

**han0110** 14:10
So far I tested zkboost with `lighthouse@optional-proofs`, which is base on the stable branch IIUC, so root is still compatible. If any of guest of CL upgrades, the other would also need to upgrade, otherwise the public inputs (the root) will not match I think (the CL hash the root and send to zkboost as public inputs in verification API)

**jsign** 14:14
Ah, prob `optional-proofs` branch isn't really based on `glamsterdam-devnet-7` yet. <@402080271563751435> can you confirm?

**deme1744** 14:25
It actually already failed at deserialization. Looks like I was still using the old version of `ExecutionRequests` which didn't have builder deposits and exits. Updated that now and execution passes but i"m still hitting HTR difference now.

**taulepton_** 14:27
<@466102668138512394> we have the `optional-proofs-unstable` branch which is rebased on gloas https://github.com/eth-act/lighthouse/tree/optional-proofs-unstable. However gloas changes are pretty frequently and I'd rather not waste time chasing every iteration on rebases etc and would prefer to defer until things stabilise / we have a CFI milestone deadline incoming (hopefully the lighthouse impl is upstreamed before we have to make these changes).

**taulepton_** 14:28
wdyt <@774033563732541451>

**jsign** 14:34
<@402080271563751435>, Shouldn't Gloas specs be already quite stable for CLs?  We are in the final devnets in Glamsterdam.
Not sure worth waiting until 8025 is CFIed in Hegota, since that can take a month or two... also I think would leave these tensions about execution-specs following Gloas devnets, and CLs lagging behind and hving to workaround this ourselves with hacks?

**jsign** 14:36
As in, take this specific PR in execution-specs. How would this affect zkboost in checking public inputs if the CLs do not follow these `glamsterdam-devnet-7` changes?
Feels we would need some kind of double-support for things or similar?

**taulepton_** 14:37
Maybe the specs are but the LH client is still undergoing changes - see the commits here https://github.com/sigp/lighthouse/commits/unstable

**taulepton_** 14:37
Seems counterproductive chasing an unstable client head?

**jsign** 14:38
<@402080271563751435> dont' they have `glamsterdam-devnet-x` tags? This is the way we usually manage this in the EL side.

**taulepton_** 14:39
https://github.com/sigp/lighthouse/tags

**taulepton_** 14:39
They have v8.x

**jsign** 14:40
<@402080271563751435> , trying to understand your point: you say that maybe is better that in those `optional-proofs` we ask to implement this EIP-7688?

**jsign** 14:40
Or not having zkboost working until Glamsterdam is fully finalized?

**jsign** 14:41
LMK what do you find later! 👀

**taulepton_** 14:42
I think zkboost should be updated, but more so the lighthouse client. I don't think it really makes sense to incrementally update the eth-act lighthouse client to track the upstream unstable branch because it's effort that can be more efficiently consolidated via either the upstreaming process or a single rebase when things are more stable.

**taulepton_** 14:46
In most rebases, the eip8025 logic doesn't change, so we end up resolving conflicts that are not relevant to our code, and it seems wasteful to do this process regularly - I'm not sure what the end goal would be if the client isn't stable for devnets and is subject to further changes and churn?

**jsign** 14:48
Well, maybe not rebase every commit since that shouldn't be required. But maybe at least rebasing on `glamsterdam-devnet-7` corresponding fork might be enough? The tag used in Lighthouse and Prysm for that devnet should be fixed, no?

**taulepton_** 14:49
is `glamsterdam-devnet-7` considered stable?

**jsign** 14:49
Yes, has been running for a while and in a week or so `glamsterdam-devnet-8` is going to be launched.

**jsign** 14:50
That doesn't mean we need to support that one for CLs right when it launches, but this EIP-7688 change that affects public inputs was already included in `glamsterdam-devnet-7` which has frozen requirements

**jsign** 14:51
Mainly saying this because I think if we don't at least rebase to `glamsterdam-devnet-7` in `optinal-proofs` CLs, that means that `new_payload_request_root` check in public input should prob be removed. right?

**taulepton_** 14:52
what do you mean by this, could you elaborate please?

**jsign** 14:54
The PR of this thread is https://github.com/ethereum/execution-specs/pull/3248 (EIP-7688) happening in `execution-specs`.
This means that the way `hash_tree_root` works in SSZ changed. This was a change included in `glamsterdam-devnet-7`. (So a while ago already).

Changing `execution-specs` to EIP-7688 means the CL has to calculate the same hash_tree_root to check public inputs.

**jsign** 14:55
This convo about CL lagging behind at least in these kind of changes, adds friction in how zkboost would work. Since the CL would be calculating the old hash_tree_root style, and the execution_specs is using the decided new hash_tree_root style (progressive containers)

**jsign** 14:56
So I see three options:
1. Update CL to at least `glamsterdam-devnet-7` which is the natural  thing
2. Make zkboost do some gymnastics on how public input is checked reg using newer hash_tree_root style different from how CL does it
3. Skip the public input check until eventually CL is properly rebased

**taulepton_** 14:56
Right, yes, I think when we have the intention of running a devnet, everything should be updated to the latest specs, but in the absence of a planned devnet and upstreaming underway, I don't see value in making the updates now when things are likely going to change again in the future

**taulepton_** 14:57
Seems like wasted effort on the eth-act CL side?

**jsign** 14:57
<@402080271563751435> what do you think is the right option here then so we can still launch a devnet with kurtosis?

**taulepton_** 14:58
We should use fulu

**taulepton_** 14:58
and leave the pinned version of zkboost on fulu as well

**jsign** 14:58
But guest programs are following latest `glamsterdam-devnet-x` progress.

**jsign** 14:59
Same with `executions-specs`.

**taulepton_** 14:59
right but we still have old tags right?

**taulepton_** 14:59
I think for guest programs it makes more sense

**jsign** 14:59
So you mean basically freeze Kurtosis devnet support until `tests-zkevm@v0.6.2` and stop there until CLs are willing to do final Glamsterdam rebasing?

**jsign** 15:00
Upcoming `tests-zkevm@v0.X.X` won't be supported by zkboost or kurtosis.

**taulepton_** 15:00
I think zkboost should support it - the lift is far smaller

**taulepton_** 15:00
and zkboost is critical infra

**taulepton_** 15:01
but for lighthouse there is a lot of internal codebase churn across the devnets and it doesn't make sense imo for us to waste dev cycles by making ourselves exposed to gloas client churn that isn't related to our feature

**jsign** 15:02
Cool, yeah maybe supporting both hash_tree_roots styles in zkboost could be maintainable... but would lean on <@466102668138512394> to assess that.
But if we won't use zkboost in Kurtosis, I wonder if that's useful.

**taulepton_** 15:02
I don't think we need to support both do we? Just support the new one

**jsign** 15:02
But with which CL we can really use zkboost then?

**taulepton_** 15:03
I guess the question is when do we actually plan to use a CL with zkboost

**jsign** 15:05
I think more the question is: as an argument to propose CFIing 8025, do we think is important to say you can run Kurtosis with Glamsterdam and EIP-8025?
I think would be a nice round argument; but we could also say: zkboost is Glamsterdam ready, but we don't have Glamsterdam ready CL with 8025.

**jsign** 15:05
That is the tradeoff right?

**taulepton_** 15:05
Yes I think we should definitely have that for CFI

**jsign** 15:06
So that means we can't propose CFI until we think is worth rebasing CLs in Glamsterdam?

**taulepton_** 15:06
When do we plan to propose CFI?

**taulepton_** 15:06
I think that should set the deadline

**jsign** 15:06
Maybe depends on that answer 😄

**taulepton_** 15:06
we can rebase tomorrow if that would be a blocker

**jsign** 15:07
> Yes I think we should definitely have that for CFI
If we want this (which I agree), I would say depends on that.

**jsign** 15:07
We can always wait a bit more to propose CFI

**taulepton_** 15:07
but what I want to avoid is rebasing tomorrow and then we don't propose CFI for another 4 weeks and then we have to rebase again

**taulepton_** 15:07
So I think we should decide CFI proposal target and use that to work backwards

**jsign** 15:08
Makes sense -- for now there is no CFI opening date. So we can't really know I guess. Maybe at that point we can have more info to decide better what to do.

**jsign** 15:09
What this means meanwhile, is that we could update zkboost to be aligned with latest `tests-zkevm@v...` -- but potentially freeze Kurtosis support until CLs catch up when we decide this.
Does this makes sense to you?

**taulepton_** 15:09
yes I think zkboost should track the head state so we can just it in our benchmarks and the like

**jsign** 15:10
I don't think we need zkboost for benchmarks, no?

**jsign** 15:11
I think zkboost is mainly for Kurtosis support.

**jsign** 15:11
But let's wait some hours for <@466102668138512394> to chime in on what he thinks about all this

**taulepton_** 15:12
oh I had assumed you were using it for the zkvm-workload stuff or the prover killer analytics

**jsign** 15:12
Nop. zkevm-benchmark-workload is all about using guest programs directly with zkVMs. No need for zkboost for that.

**han0110** 15:18
This makes sense to me if kurtosis e2e might not be that urgent, we could probably cut a release in `tests-zkevm@v0.6.2` that makes the kurtosis e2e flow works, then keep zkboost up-to-date with spec.

A workaround could probably be make zkboost support old root, but it requires to constrain the kurtosis setup to use the same zkboost for CL that does prove and CL that does verify (so we get the pre-image of the root to generate the mapping).

Without CL at optional-proofs we could still simulate the e2e flow, using https://github.com/ethpandaops/proofessoor that <@335401151711412224> is working on.

**jsign** 15:21
Yeah, let's make the former then. Cut a `zkboost` release for `tests-zkevm@v0.6.2` and just freeze Kurtosis support using that. And then just keep `zkboost` aligned with `execution-specs` just to keep things aligned.

Then EIP-8025 decided date for CFI will be tied to Kurtosis support for Glamsterdam again... we can know more about this in the upcoming weeks probably to know hwen CL should be rebased.
Is this a fair summary <@402080271563751435> <@466102668138512394> ?

**taulepton_** 15:23
That makes sense to me

**jsign** 15:26
<@510413979080720385> sorry for all this team convo drift 😅 
I'll wait for you to lmk HTR difference if this is something on your side of execution-specs PR side -- I'll leave the PR as a draft.


### 2026-07-29

**deme1744** 10:03
No problem, I picked this up again now and figured out the fails were because of `versionedHashes` in `NewPayloadRequest`. I hadn't noticed this was also changed into progressive list.

**deme1744** 10:05
With that change in, all roots match for the fixtures.

I only have a bunch of new failures due to difference in `successful_validation` but it's all for EIP-8282 builder execution request test vectors. It seems unrelated to your changes. Probably something missing still due to the update of ExecutionRequests type.

**deme1744** 10:49
So yes, I can confirm all those tests work, with root comparison enabled (the failures mentioned above required an update on our side on RequestsHash calculation, due to addition of the builder deposits and exists).

**jsign** 14:32
Thanks for the check! I'll merge the PR then 🙏


### 2026-08-26

**taulepton_** 04:39
Why do we have a `SszNewPayloadRequest` and a `NewPayloadRequest` type in execution-specs? Wondering what the motivation is for having these types be independent? Also, I propose making `NewPayloadRequest` itself be a progressive ssz list so we can modify fields as the engine API evolves. Let me know what you guys think.

cc: <@774033563732541451>, <@510413979080720385>

**taulepton_** 04:39
proposed type update for CL side of 8025: https://github.com/frisitano/consensus-specs/blob/feat/simplify-eip8025/specs/_features/eip8025/beacon-chain.md#modified-newpayloadrequest

**jsign** 11:51
> Why do we have a SszNewPayloadRequest and a NewPayloadRequest type in execution-specs?
`NewPayloadRequest` is the type for the data used in `StatelessInput` which is the input for guest program.  `SszNewPayloadRequest` (and `Ssz*` in general) are the corresponding `Ssz*` representations.
We need `NewPayloadRequest` in `execution-specs` since it is part of the input of the guest program.
(But maybe I'm missing something in your question)

**jsign** 11:52
Reg making it a progressive container, sounds good to me. Agree I would start proposing this change in CL first; if all is good, then we can change it in execution-specs

**taulepton_** 11:52
why not just a single NewPayloadRequest type that is progressive ssz

**jsign** 11:53
Ah you mean unifying the types, like using `Ssz*` directly and not having different types "normal" and "SSZ" types? 
I don't remember if there was a strict reason reg Python types but maybe that's possible. If that's okay, would be nicier to avoid duplication

**jsign** 11:54
I'll take a look later today to double check

**taulepton_** 11:55
Correct yes

**taulepton_** 11:56
Sounds good

**deme1744** 12:45
In our implementation in Nimbus we already do this. We have one object representation which gets encoded into the right SSZ

**deme1744** 12:46
So yes, the Python specs have a bit more boilerplate code than what another implementation might actually have, depending on their ssz libraries, etc.

**deme1744** 12:53
for example, types are defined here: https://github.com/status-im/nimbus-eth1/blob/master/execution_chain/stateless/stateless_types.nim#L57-L79

Decoding input in guest: https://github.com/status-im/nimbus-eth1/blob/master/execution_chain/stateless/stateless_guest.nim#L31
Encoding output in guest: https://github.com/status-im/nimbus-eth1/blob/master/execution_chain/stateless/stateless_guest.nim#L49

No intermediate types, not sure if that's what you mean.

**jsign** 16:46
<@402080271563751435> <@510413979080720385> trying this out https://github.com/ethereum/execution-specs/pull/3455
I've to check a bit first doesn't change anything reg filling (which shouldn't); but I think gets the job done. I'm not a Python ninja, but eventually we can get the opinion from STEEL... because I think SSZ will become more introduced into EL (maybe not in this exact way, but eventually pretty sure they would also want to avoid duplications as suggested by <@402080271563751435> )

**jsign** 17:13
merged. thx for the suggestion <@402080271563751435> !


## Thread: Is the guest benchmark dashboard still


### 2026-09-25

**jsign** 13:14
We haver this one https://eth-act.github.io/eest-execution-witness-dashboard/#/group/tests-zkevm%20v0.8.4 which is the dashboard of EEST compliance both for: i) EL executionWitness generation compliance, ii) (guest_program, zkvm) combos correctness checks

Reg benchmarks we (mostly <@466102668138512394>  now 😅 ) are working on some new tools more integrated into existing tooling for benchmarking, like benchmarkoor for automatically running benchs in proving clusters (e.g. the EF proving cluster).

I think he is still polishing some stuff, but there will be one yes. (And will have many more details such as mem usage, and many other cool things Han has been working on)

**omerfirmak** 16:34
thanks, looking forward to it.


## Thread: Keccak permutation function and logging functionality


### 2026-05-12

**kevaundray** 18:45
I think the logging function makes sense for debuggability -- this was proposed in the past, but was declined as we wanted something simple for the IO interface.

<@1408119112743256134> does it make sense to put it in a debug interface file?

For Keccak-f, it may be good to hear what zkVM teams think, I believe if we add it then the exposed interface will no longer map somewhat to the evm precompiles.

**0xrubo** 18:48
well, keccak256 is not a precompile but is exposed. also, evm precompiles as a *subset * of exposed zkvm interface is pretty good.

**kevaundray** 20:49
ah yeah good point, its an opcode (though its a very important one 😄 )


## Thread: L1-zkEVM #6


### 2026-07-08

**wolovim** 19:31
https://forkcast.org/calls/zkevm/006/


## Thread: L1-zkEVM 2


### 2026-03-11

**wolovim** 20:13
https://forkcast.org/calls/zkevm/002


### 2026-03-17

**taulepton_** 10:55
Hey <@531934490826768418> <@427491045308235776> <@592004585506340885> could I get reviews on the following PR please https://github.com/ethereum/consensus-specs/pull/5014. I'm not able to request reviews myself on the github PR.

**kevaundray** 10:56
yes ser


## Thread: LH + Prysm devnet interop update


### 2026-04-17

**kevaundray** 09:19
cc <@402080271563751435> and <@531934490826768418>  🙂

**kevaundray** 09:20
Any hiccups or was it pretty straightforward?

**taulepton_** 09:20
Surprisingly worked first time!

**kevaundray** 09:21
For running it locally on kurtosis, we are using the branches that pandaops automatically creates docker images for?

**taulepton_** 09:22
Yes I am using ethpandaops images for both lh and prysm in Kurtosis

**taulepton_** 09:22
Both built from the optional proofs branch

**kevaundray** 09:22
Reference thread: https://discord.com/channels/595666850260713488/1457862042814779634/1457863224559927357

**kevaundray** 09:23
Great work!

**manunlp** 09:23
Prysm actually only works in the "nominal case".
For example, if you try to sync a prysm node after genesis, it won't fetch proofs via RPC ATM.
(In progress)

**kevaundray** 09:24
whats the nominal case?

**taulepton_** 09:24
All proofs arrive via gossip

**taulepton_** 09:24
I think this is fine for first interop devnet

**taulepton_** 09:25
We will do rpc sync in a follow up devnet

**barnabasbusa** 09:25
do we wanna launch something more stable ?

**kevaundray** 09:26
<@531934490826768418>  To clarify, This means it will work for local kurtosis devnets where everyone starts from block 0, but a prysm node won't work if it joins the network after genesis or if it falls behind and needs to sync?

**taulepton_** 09:26
Yes probably. Might be cool to land the no EL validators first? What do you think?

**manunlp** 09:26
If all proofs arrive via gossip **after** the block.
ATM I don't memoize proofs received before the block and don't try to fetch them after either.
So really it works if everything is "nominal"

**manunlp** 09:26
exactly

**kevaundray** 09:27
Do we know when we would be able to have Prysm work in the non-genesis case?

**taulepton_** 09:27
<@531934490826768418> will it eventually sync the network when old blocks are finalised by the network?

**barnabasbusa** 09:27
btw do we wanna have a sidetrack for zkproofs in interop?

**kevaundray** 09:28
what does sidetrack mean?

**barnabasbusa** 09:28
dark corner office where we in secret meet and try to get things ironed out

**kevaundray** 09:28
I think not because those are 64 slots behind?

**barnabasbusa** 09:28
without letting Tim/Alex know 😂 as they wanna focus on epbs and shipping glammy

**manunlp** 09:28
Well, I think it will join actually, but without requiring the proofs, which is even worse, because it will consider non-finalized blocks as non-optimistic  even without the corresponding proofs.

**kevaundray** 09:29
Ah you mean actual interop -- Tau won't be there and neither will Manu I think 😄

**barnabasbusa** 09:29
ah too bad

**manunlp** 09:29
I won't be there... (Family wedding...)

**barnabasbusa** 09:30
someone gotta tell this guy about priorities man

**manunlp** 09:30
Working on it, let's say Tuesday?

**taulepton_** 09:30
I’m available if this is something we would like to do. I defer to you guys on what you think is best


### 2026-04-20

**parithosh** 08:43
wonder if there's a whistleblower bonus for ratting you out to tim

**barnabasbusa** 08:44
keep outside these threads boss man

**barnabasbusa** 08:44
you weren't meant to be sniffing around here

**barnabasbusa** 08:44
😂

**parithosh** 08:45
https://giphy.com/gifs/eye-rings-sauron-f3Fq267SERQm4


### 2026-04-21

**manunlp** 19:36
With the latest (`50eb0ca851910d53466f714cfc41e681350e684a`) commit of the `optional-proofs` branch, Prysm is able to sync (from genesis tested only).

**Tested cases:**
- Only Prysm nodes, including the one starting a few epochs after genesis
- Only LH nodes + 1 Prysm node starting a few epochs after genesis


### 2026-04-22

**taulepton_** 09:48
Are you only syncing proofs for unfinalised blocks?

**taulepton_** 09:49
Perfect 🙂

**manunlp** 09:52
I do it quite differently from sidecars.
For sidecars, when syncing (or when synced also), a block won't be imported without the sidecars.
For proofs, I import block regardless the proofs (if proofs are missing then the block will be optimistically imported).
Every slot, I check all the unfinalised blocks for which proofs are missing, and start to fetch them from peers

**manunlp** 09:53
And when a block has enough proofs, the it optimistic (and is EL validated), then `optimistic` is switched from true to false

**manunlp** 09:53
At the end, the head is non-optimistic, and the node is ready to serve validatord

**barnabasbusa** 09:57
do proofs become more expensive as we have more sidecars?

**manunlp** 10:00
As far as I know, there is no link between (data column) sidecars and proofs.

**manunlp** 10:00
I cited the example of sidecars because we could treat the proofs the same way as we treat sidecars.

**manunlp** 10:00
aka: require them before syncing a block

**barnabasbusa** 10:01
could we actually bundle the proofs into a side car?

**barnabasbusa** 10:01
so that we wouldn't need a new topic to subscribe to?

**manunlp** 10:04
What do you mean exactly by bundling proofs into a sidecar?
Into a DC sidecar?

An idea could be to send proofs in blobs actually.

**manunlp** 10:04
But subsribing to a new topic is not a big deal IMO

**manunlp** 10:04
(as we do today)

**manunlp** 10:23
Now working on CREL

**manunlp** 10:24
(Completely Remove the Execution Layer)

**taulepton_** 11:20
What does this buy you? It seems like another layer of indirection. I'm not super familiar with the concept of a sidecar. Interested to understand more.


## Thread: LH optional-proofs _ zkAttester


### 2026-04-05

**fbwoolf** 14:37
Starting this thread to track progress on the LH `optional-proofs` branch so the zkAttester demo can be rebuilt on top of it once the branch is stable: https://github.com/eth-act/lighthouse/pull/1 

cc <@427491045308235776>

**kevaundray** 14:42
Thanks Fara 🙏  -- forwarding message from telegram too:

> I expect quite a bit of churn as we are working on interop, so IMHO it likely makes sense to wait until everything is stable before attempting to build on top of it, especially if the usecase is to run it on mainnet


### 2026-04-06

**taulepton_** 12:06
I'll be making updates to this branch this week and will keep this thread updated. <@824439091004309535> can you let me know how you plan to consume this for the zkAttester demo please?

**fbwoolf** 12:08
I was planning just to fork the repo and branch off the `optional-proofs` branch, does that work for you all?

**taulepton_** 12:09
yes that works. Is there a specific feature/function that you need that would require a fork?

**fbwoolf** 12:17
Since this is purely a demo and won’t be merged back, I figured forking + branching off optional-proofs is the simplest. I'll just be redoing the work from here: https://github.com/kevaundray/lighthouse/pull/17

**taulepton_** 12:19
Yes, I think forking could make sense, but I'm unsure if a fork will be needed. I'm trying to understand whether there are any code/feature changes you need to make that warrant a fork, or whether the optional-proofs branch already has all the functionality you need?

**fbwoolf** 12:21
I'll need to add code to make the demo work, so yes forking is best

**taulepton_** 12:22
Got it 🙂 I'll keep you informed as I update the branch this week and put together some high-level docs of how things piece together.


### 2026-04-13

**taulepton_** 10:27
Hey <@824439091004309535> I've merged latest changes into `optional-proofs` branch. There are some changes required to get docker build working in CI but you can run testnets locally using kurtosis just fine. Instructions for kurtosis installation and operation found here https://github.com/eth-act/lighthouse/blob/optional-proofs/scripts/local_testnet/README.md#eip-8025-testnets

**taulepton_** 10:27
If you have any questions please feel free to let me know


## Thread: Make `ExecutionEngine` highly recommende...


### 2026-05-29

**barnabasbusa** 16:53
Lots of ppl didn’t like it

**barnabasbusa** 16:54
So think i’ll need to close the pr

**jtraglia** 17:04
Okay. No strong opinion on my part.


### 2026-05-31

**taulepton_** 18:58
Yes, I agree that PR's relating to this should be closed for the time being. Whilst I think it is reasonable that we would want this feature for testing, etc, it is likely to create pushback and controversy and make the EIP process a little more difficult. I still believe this feature should be implemented for testing the stack without an EL, but I don't think the system is mature enough for us to bake this into the specification and define this as a protocol feature.

**taulepton_** 19:00
I've also closed my PR here - https://github.com/ethereum/consensus-specs/pull/5161. I will save the context from both of these PRs because I think this will be useful in the future when we push this feature into the core protocol.


## Thread: Making `engine_newPayload` executable


### 2026-02-10

**kevaundray** 19:11
Corresponding issue here: https://github.com/ethereum/execution-specs/issues/2096

**kevaundray** 19:12
CC <@425572898787426305> for thoughts here

**kevaundray** 19:14
If execution-specs was extended to also support `engine_newPayload`, then it may require coordination since we would want them to both be in sync (unless we deprecate it in  `execution-apis`)


### 2026-02-11

**m.kalinin** 14:06
hey <@427491045308235776> there is an ExecutionEngine abstraction layer in the CL spec. Look here for instance: https://github.com/ethereum/consensus-specs/blob/master/specs/deneb/beacon-chain.md#engine-apis

It makes sense to me if execution-specs will implement methods listed there. Speaking of a full Engine API, `engine_newPayload` for instance has a `SYNCING` semantics which can't be fully supported by execution-specs.

ExecutionEngine methods has a clear semantics that is related to the EL state transition and some additional checks that CL defers to EL. While Engine API is more complicated and relies on the devp2p along to the STF and I think the latter shouldn't be a part of the execution-specs

**kevaundray** 17:15
Thanks for this, I agree — I think this also satisfies the usecase for zk too (we don’t need sync semantics)


### 2026-02-12

**m.kalinin** 06:00
I think speccing out ExecutionEngine could be used in EL tests too, but not sure if EL clients have the same set of functions as the ExecutionEngine abstraction. What are the zk use cases?

**kevaundray** 10:58
For zk, we want to prove the EL STF plus any other checks on the block that the CL needs to do — for example this includes checking the version hashes (something that the core EL STF doesn’t do)


### 2026-02-13

**m.kalinin** 07:48
got it! so you basically need to spec those checks out. In this case I think ExecutionEngine spec suites pretty well!


### 2026-03-02

**alexanderlhicks** 16:56
do you have a compelte checklist of things that is kept in sync wrt to the execution spec as it changes?


### 2026-03-03

**kevaundray** 12:26
Ah could you say more?

**kevaundray** 12:27
It would be the input and its serialization format, what gets executed, and the output and its serialization format

**kevaundray** 12:28
for the execution part, see here: https://github.com/ethereum/execution-specs/blob/8db6e2b2a984431b57152dea6365aba22062a0b6/src/ethereum/forks/amsterdam/stateless.py#L129

**kevaundray** 12:30
Theres a PR open for adding in the rest here: https://github.com/ethereum/execution-specs/pull/2362 plus some larger refactors

Once this is merged, we can make a release and have all of the current ethereum test vectors working for guest program


## Thread: Nethermind guest program compilation


### 2026-06-24

**jsign** 12:28
cc <@1408119112743256134> <@912415191067676693> for discussions!

**marcinbugaj_94168** 12:34
Hello,

I’m trying to better understand your RISC-V .NET toolchain setup and was wondering if you could provide a full and complete reference for your runtime and compiler modifications.

Specifically, is the implementation primarily located in the following repositories?

* [dotnet-riscv](https://github.com/NethermindEth/dotnet-riscv)
* [bflat-riscv64](https://github.com/NethermindEth/bflat-riscv64)

If there are additional patches, forks, or internal changes beyond these repos, it would be very helpful to know where the authoritative or most up-to-date version of the runtime and compiler modifications can be found.

Thanks in advance for your help.

**marcinbugaj_94168** 12:35
Also, <@1328762375255359632>?

**maximmenshikov_** 12:41
<@1408119112743256134> 

https://nethermindeth.github.io/bflat-riscv64/

**maximmenshikov_** 12:49
<@1408119112743256134> ir tends to be a good overview of changes.
Regarding ere, we have revamped support for Nethermind guest here:

github.com/nethermindeth/ere-guests

minus that it is bound not to master at this point (re <@774033563732541451> I saw your changes in ere-guests too)

We have also worked on workload updates. They are in our fork, but since we had major changes in the the guest, it needs to be updated before I claim it is ready.

**marcinbugaj_94168** 12:51
Is this used: https://github.com/NethermindEth/dotnet-riscv ?

**maximmenshikov_** 12:56
Yes. It is the main patch to improve operation with bare metal riscv

**marcinbugaj_94168** 13:03
So two repositories:
dotnet-riscv
bflat-riscv64

Are there any other repositories that modify compiler / runtime?

**maximmenshikov_** 13:18
https://github.com/NethermindEth/riscv-alpine-build
this repo simply constructs build environment so that .NET runtime doesn’t struggle. In fact it is mostly unused besides musl (which comes unaltered)

But that’s all

**marcinbugaj_94168** 14:19
Ok, thank you! 🙂

**maximmenshikov_** 21:32
<@1408119112743256134> 
oh, one more point. https://github.com/nethermindeth/ugc
but it is a legal feature of the runtime.


### 2026-06-30

**marcinbugaj_94168** 14:15
<@1328762375255359632> , <@774033563732541451> , <@912415191067676693> , <@427491045308235776> , https://docs.google.com/document/d/1VcQPfOncxtmgMG261cBVrd5M6i-vHS8k0bJBuMCLlNo/edit?usp=sharing

**maximmenshikov_** 14:37
<@1408119112743256134> thanks for sharing, I will put comments there.

**maximmenshikov_** 14:38
<@1408119112743256134> please grant me commenter access

**marcinbugaj_94168** 14:42
Done

**maximmenshikov_** 15:21
<@1408119112743256134>  thank you, Marcin. We are pretty much aligned - you cover points that we work on. 

I need to recap, and need to stress more publicly, that we have a big test suite that has thousands of test cases for the compiler on different platforms, packages, modes, libc. We normally run smaller test suite subset for all commits, and much bigger test suite occasionally. What is important is that it catches real bugs on all levels with ease, usually, and we fixed many during development. .NET patches, compiler, jit fixes, whatever - all of that is caught.


There are a few points in which AI analysis is too paranoid. That's also good, let's harden that.

**maximmenshikov_** 15:43
<@1408119112743256134> 
https://zk-testing.nethermind.dev/v2/log/760?mode=treeAndinfoAndlog&focusId=761
for example, one of logs. We run most tests in the console mode, though, and they are not reflected here.

**lukaszrozmej** 15:51
We will have a big upgrade excercise around November with dotnet 11. It will be nice reality check how much hussle it will be.

**lukaszrozmej** 16:01
<@1212698561221894166> we are very thankful for the feedback. We will go through points one-by-one. I instantly agree with some points on failing fast hardening.

**lukaszrozmej** 19:54
<@1408119112743256134> BigInteger fix: https://github.com/NethermindEth/dotnet-riscv/pull/5


## Thread: New [tests-zkevm@v0.5.0](https___github.


### 2026-06-30

**jsign** 17:24
Opening thread for any discussions.

**jsign** 17:24
Extra note 1: R2 bucket or `glamsterdam-devnet-6` prob soon -- maybe first want to see these usual tests how it works for guests whenever they are `devnet-6` ready which might take some work for you. But you can assume will eventually happen (I can keep `devnet-5` R2 bucket alive, so won't disappear).

**jsign** 17:26
Extra note 2: benchmark fixtures filling with Geth is still in the radar. Geth merged [a fix](https://github.com/ethereum/go-ethereum/pull/35256) I did yesterday. Want to see if their `glamsterdam-devnet-6` will upstream it, or I'll have to do my own fork to cherry pick or similar. Let's wait a bit, but after some point I might do a v0.5.1 that will also contain benchmark fixtures filled as assets.


### 2026-07-01

**ivanlitteri** 12:25
Upgrade almost merged 🫡 https://github.com/lambdaclass/ethrex/pull/6941


### 2026-07-06

**omerfirmak** 15:50
took me a while, but bumped to v0.5.0 https://github.com/omerfirmak/zevm/pull/38

**jsign** 17:06
<@281967554572976128> <@126385519469789184> this means high signal you didn't find any mismatch with existing v0.5.0 tests? If that's the case, tha sounds great since there were some interseting spec changes

**omerfirmak** 17:07
yeah, I only needed to move some code around to make it work.


## Thread: New [tests-zkevm@v0.6.0](https___github.


### 2026-07-10

**jsign** 16:27
This was a complicated rebase with many conflicts to resolve, but I think it should be okay. In any case, let me know whenever you have some signal on what these tests look like.


### 2026-07-13

**jsign** 16:33
These last two days, v0.6.1 and v0.6.2 were released -- please try using the latest one!


### 2026-07-14

**omerfirmak** 09:11
https://github.com/omerfirmak/zevm/pull/39 updated zevm to both glamsterda-devnet-7 and the latest zkevm fixtures. no issues.


### 2026-07-15

**jsign** 18:50
<@126385519469789184> did a quick fill with geth on some benchmark fixtures in v0.6.2 https://drive.google.com/file/d/1IWGKD2klchKMrgC2aNwGCVZOoGaq2MtI/view?usp=sharing
maybe want to give it a shot if this still looks healthy?

**jsign** 18:51
A bit more context on how this is filled if you're intersted and why can't fully make it autoamted https://github.com/ethereum/execution-specs/issues/3180

**omerfirmak** 19:20
Got it, I will give it a try soon 👍

**omerfirmak** 21:41
looks good, no failures.


## Thread: New [tests-zkevm@v0.8.0](https___github.


### 2026-08-12

**jsign** 22:49
Take this as an early release before the devnet is launched if people want to start experimenting stuff -- mainly since we changed to progressive SSZ and simplified the ChainConfig part.

The R2 bucket and similars will appear eventually when the devnet is live and somewhat stable. In the meantime feel free to provide feedback if you happen to try this out!


### 2026-08-15

**omerfirmak** 21:15
Looks like ProgressiveList support is a bit sparse in the ecosystem. This will take some time for me to support in zevm.


### 2026-08-16

**deme1744** 19:48
Tested this release with Nimbus. Tests all pass on our glamsterdam-devnet-8 branch.

And I can now fully enable comparison of generated guest input and resulting output thanks to the progressive lists changes and the fix related to extraData.


### 2026-08-17

**jsign** 14:18
Great news! 🙏


### 2026-08-19

**omerfirmak** 14:09
Looks good https://github.com/omerfirmak/zevm/pull/53

**0xrubo** 23:16
we just got v0.8.2 pass, not yet merged though


### 2026-08-20

**omerfirmak** 11:22
All green in ziskemu v1.1.0 as well


## Thread: New [tests-zkevm@v0.8.3](https___github.


### 2026-09-02

**jsign** 17:54
Only note the release description:
> Being based on top of tests-glamsterdam-devnet-@v8.1.3 indirectly implies being on top of v8.1.2 which removed EIP-7610, but shouldn't be consensus breaking.


### 2026-09-03

**deme1744** 08:23
Updated these in our CI, no issues 🙂


## Thread: New [tests-zkevm@v0.8.4](https___github.


### 2026-09-03

**jsign** 19:40
Thread for any run feedback!


### 2026-09-04

**deme1744** 14:12
fyi, again all good here

**jsign** 14:14
Thanks for always do quick checking!


### 2026-09-07

**gtrintinalia** 01:51
same for zesu


### 2026-09-10

**omerfirmak** 15:11
same here https://github.com/omerfirmak/zevm/pull/56


## Thread: New [tests-zkevm@v21.0.0](https___github


### 2026-09-24

**jsign** 14:05
Creating thread if anyone is preparing a branch for tests@v21.0.0 and want to provide early feedback!


### 2026-09-25

**omerfirmak** 20:50
green after some fixes https://github.com/omerfirmak/zevm/pull/58


### 2026-09-28

**jsign** 23:17
<@126385519469789184> tomorrow I'll prepare a v21.0.1-alpha that will  contain at least 11 PRs I merged in the last two days 😅 
I'll explain in a bit more detail and/or reference the PRs in the release description anyway. 
Just pinging you since if you alreayd have something working vor v21.0.0, I'll be interested what you discover in this new release -- a lot of new invalid block cases were added, but also wonder if something else got broken.
I'll ping here again when I've this v21.0.1-alpha


### 2026-09-29

**jsign** 13:31
<@126385519469789184> https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v21.0.1
I think the description is quite useful to skim, in particular last pharagraph.

Now tests filling works correctly for many of tests that mutate the execution payload rlp bytes and might produce a mismatch with block_hash (e.g. mutating the BAL rlp bytes and checking guest program catches that).

Now should also has more coverage of other tests that used `rlp_modifier` for example to arbitrarly mutate `gas_used` and double check the guest program does those checks etc. This didn't work quite well until now, so should be fixed.

Mostly mentioning this if you get some failures, could be related to all this (apart from removing `pub_keys` input).

(Can't make "alpha" releases since looks like EEST has a strict naming format -- in any case if something is broken in this v20.0.1 one, I'll not officially announce until have some feedback 😅 )

**omerfirmak** 15:53
https://github.com/omerfirmak/zevm/pull/59 green

**jsign** 16:32
oh looks like it actually found some bugs reg withdrawal and request hash with the new tests?

**omerfirmak** 16:39
Yeap, they were on my mind but didnt bother until now since there was no test for them:)


## Thread: New public and live [R2 bucket](https___


### 2026-08-26

**jsign** 21:57
LMK if you give it a shot -- it is based on some in flux PRs in workload and ere-guests, so mainly looking for extra signal for merging.


### 2026-08-27

**0xrubo** 15:16
just gave it a try -- nethermind runs fine


### 2026-08-28

**omerfirmak** 19:04
Looks good https://github.com/omerfirmak/zevm/actions/runs/33198607598/job/98942068901


## Thread: New release of `projects_zkevm` specs


### 2026-04-06

**jsign** 16:14
thread for any questions/discussions

**kevaundray** 16:35
Cc <@281967554572976128> for visibility since ethrex was passing the previous tests


### 2026-04-09

**deme1744** 16:44
I've been adding these test vectors also to our testing for Nimbus EL.
So far this added testing does:
- the blocks get executed stateful (like any other eest vectors)
- witness is build as blocks are executed stateful
- stateless execution is ran with created witness (this is currently in same binary, ran after stateful execution, so it is not really a proper separate guest program, however same code is used)
- the build witness is compared with witness in test vector (the not-serialized version, need to add the part still for serialization to use the "raw" input / output and compare)
 
Now I noticed that between `v0.3.2` and `v0.3.3` quite a bit more test cases were added than these mentioned in release description.

Looking at the differences, I assume a lot of them come from simply the fact that the amount of BAL test vectors got increased probably + I also see a whole added `ported_static` folder.
Trying to understand how these test vectors work, I assume it builds on the existing ones by adding witness data and then `eip8025_optional_proofs` are specifically added to test witness and edge cases of witness? Is that right?

**deme1744** 16:47
Current state for nimbus is:
For `v0.3.2` : `[Summary] 14128 tests run (34.9s): 14104 OK, 24 FAILED, 0 SKIPPED`
For `v0.3.3`: `[Summary] 22717 tests run (68.8s): 22501 OK, 216 FAILED, 0 SKIPPED`

Note that not all failures are fails due to a difference in witness data.
In some case we still have issues with generation of the data. And in some other cases our state root differs after stateless execution.

**jsign** 22:43
> Trying to understand how these test vectors work, I assume it builds on the existing ones by adding witness data and then eip8025_optional_proofs are specifically added to test witness and edge cases of witness? Is that right?

Yep exactly. `eip8025_optional_proofs` are specially crafted cases relevant for execution witness, as to have more minimal test cases to test important angles. I usually only mention these in the release description, since hte rest comes from the rebased lastest BAL-devnet branch.
On each release, we also get "for free" probably many more tests from other tests added (e.g. new BAL tests), since generate the execution witness for all other tests too.

(So basically all "yes" to what you said)

**jsign** 22:44
Wow this is great news -- this looks quite good


### 2026-04-10

**deme1744** 14:49
Yes, and thanks to these test vectors we already found and fixed some bugs. But more work to be done still.

I did just realize that the new release does have a bunch of test vectors that caused some false failures. Most of the added tests under `witness_validation_*` are supposed to fail stateless execution apparently. However because our tests are still only working with just the `executionWitness` and not yet the serialized `statelessInputBytes` and `statelessOutputBytes` our tests could not know. But the description made that clear.

So for now I've just quickly added the deserialization of `statelessOutputBytes` to know the result there and skip witness comparison if it is `successful_validation == false`.
This is not yet sufficient for a few tests that do have `successful_validation == true` but simply have some added unneeded witness data. So I'll have to be a bit more lenient when comparing these.

But I'll rework this soon to fully deserialize the Input also, compare it with `executionWitness` and also execute the given data (as opposed the only the one our implementation generates now).

As mentioned, the way I'm using these test vectors is to both validate our stateless execution implementation and our witness generation.

**jsign** 14:52
Pefect, that makes sense! Thanks for the update 🙏 Glad the tests helped surface bugs!

**deme1744** 15:10
Regarding this test: `blockchain_tests/for_amsterdam/amsterdam/eip8025_optional_proofs/witness_bytecodes_contract_creation/witness_codes_create_same_hash_then_read.json` 
Do you have more context regarding the occurrence of such scenario? I kind of see this as an optimization, and I did implement it, but I have not merged it yet because I want to understand better if adding this complexity is worth it.

See https://github.com/status-im/nimbus-eth1/pull/4099 for more info.

**jsign** 15:38
Ah, glad you touched on this case. Actually it had its own PR  https://github.com/ethereum/execution-specs/pull/2479
From the spec perspective, it was only one line change to support this. In the PR description I mention a futher optimization taht was intentionally not done since that felt like more agressive in the spec.
But maybe this one line change in the spec might be somewhat complex for Nimbus?

**jsign** 15:38
I don't have a strong opinion, but I think the main reason why this was done it is because it was a one-line-spec-change optimization so didn't feel too agressive.

**jsign** 15:40
I don't expect this case to happen organically that often -- so the only reason I included this witness optimization (there aren't that many) is because of 1-line-cost change in the spec.


### 2026-04-11

**jsign** 12:54
BTW, do you have some docs on how to run these EEST tests in the correct branch in your repo?

**deme1744** 14:32
Yeah, I had a look at that PR just now. Our implementation is a little different and does not allow for this 1-liner. However, it's not a huge amount of code change either for us so I think I'll add it too.

**deme1744** 14:35
There is some documentation here https://github.com/status-im/nimbus-eth1/tree/master/execution_chain/stateless
But I need to update it a bit and add some more regarding the EEST tests. 

It's merged into our master branch, so you don't need any specific branch.


### 2026-04-15

**0xrubo** 20:25
<@774033563732541451> is `eip8025_optional_proofs` the only diffence from bal tests?

**jsign** 20:26
In regards to new vs existing tests, yes. But note that in all existing tests (i.e. not only `eip8025_optional_proofs`), we still generate the `executionWitness`. So it is actually meaningful to run all tests filled in the release to check `executionWitness` correctness (and also `stateless{Input/Output}` if you want to test guest programs).

**jsign** 20:28
So the way to think about it is:
- All tests have the `executionWitness` to check, so makes sense to run all tests.
- `eip8025_optional_proofs` have specialized tests that test more detailed angles about execution witness border cases (e.g. that might not appear by pure chance in all the rest of >10k tests that already exist)

**0xrubo** 20:29
for exec clients, i believe eip8025 doesn't make sense, right? it's consensus only

**jsign** 20:30
Nono, it makes sense for ELs. The `eip8025_optional_proofs` refers to tests for the execution witness generation angle of the EIP. Since execution witness is part of eip8025

**0xrubo** 20:30
ah, i see.

**jsign** 20:31
In the same way that the `statelessInput` and `statelessOutput` fixture fields are the inputs and outputs of the guest program. i.e. this is related to guest program testing, not stateful EL execution witness generation testing.

**0xrubo** 20:32
that's interesting. we run those fixtures in automated way, but for the guest program, i think we need a different approach. let me check those fields. where exactly are they?

**jsign** 20:33
For example, many `eip8025_optional_proofs` tests (i.e. `test_witness_validation_*` files) are test that try to send an invalid execution witness which the guest program must reject -- so those are more intented to guest program correctness in execution witness _validation_.

**jsign** 20:34
In the execution specs, we also have the specs for the guest program. This defines the raw input bytes and output bytes for them. https://github.com/ethereum/execution-specs/blob/713d1eed0d3b730b7d3c72c961fc4d7ed0b8d656/src/ethereum/forks/amsterdam/stateless_guest.py#L33-L41
So those fiels are exactly the input and output for the fixtures, so you can also run all tests with the guest program.

**0xrubo** 20:37
are those included in the release archive?

**jsign** 20:38
Yes. You can open any fixture and Ctrl+F `statelessInputBytes` and `statelessOutputBytes` present for each block.

**0xrubo** 20:41
i found, thanks. this implies you already have some format for input and output? what the output is now? hash?

**jsign** 20:42
Yep, this is parts of the spec. you can find it [here](https://github.com/ethereum/execution-specs/blob/713d1eed0d3b730b7d3c72c961fc4d7ed0b8d656/src/ethereum/forks/amsterdam/stateless_guest.py#L19-L30).
Basically, we define input and output structs, and the output bytes are SSZ-encoding them -- but better look at the specs for precise details.

**0xrubo** 20:46
gotcha. i'll check it out and get back to you if i have further questions. thank you much.


### 2026-04-16

**deme1744** 13:13
<@774033563732541451>  Regarding my comment here: https://github.com/ethereum/execution-apis/pull/773#discussion_r3080222156 , can I assume that providing witness keys as they exist(ed) for `debug_executionWitness` json-rpc method will not be required for optional-proofs?

**kevaundray** 13:29
Yep exactly — it’s not needed though it’s in the currently unspecified debug rpc methods

**0xrubo** 22:05
<@774033563732541451> <@427491045308235776> isn't the guest app supposed to crash instead of setting some output with a status flag inside if validation failed?


### 2026-04-17

**kevaundray** 08:30
Currently it doesn’t, so you can create a proof that the block was indeed invalid.

We’ve thought about removing this a few times but so far it’s left there and client teams would need to catch errors/exceptions at the top level and then set the flag appropriately


### 2026-04-24

**0xrubo** 22:41
<@774033563732541451> hey. i'm having problems deserializing `statelessInputBytes` accroding to [`SszStatelessInput`](https://github.com/ethereum/execution-specs/blob/projects/zkevm/src/ethereum/forks/amsterdam/stateless_ssz.py#L114-L120) -- all inputs from jsons are 8-bytes longer than expected for the [`SszExecutionPayload`](https://github.com/ethereum/execution-specs/blob/projects/zkevm/src/ethereum/forks/amsterdam/stateless_ssz.py#L64-L86). if i add an extra `uint64` field after `block_access_list`, then it decodes correctly. what am i missing?

**jsign** 22:49
I think you might have been based on looking at `projects/zkevm`? That's the "base branch". The releases are done in `projects/zkevm-bal-devnet-3` branch, which is  based in BAL Devnet 3 network.
In that case, the [ExecutionPayload has the `slot_number` field after `block_access_list`](https://github.com/ethereum/execution-specs/blob/d2845e8c4bf2179e87645446e378c580bef79dc9/src/ethereum/forks/amsterdam/execution_engine/types.py#L59) which I think explains what you're observing?

**0xrubo** 23:34
oh, right. so is that the branch to check against?

**jsign** 23:36
Yep, it is the branch that we use to make releases. Mostly to help ELs run the tests in the same branch they're working with daily (i.e. active devnet)

**0xrubo** 23:42
thanks. that fixed things on my end.


### 2026-04-28

**jsign** 18:49
Thread for any discussions.


### 2026-05-06

**deme1744** 09:15
I noticed in v0.3.4 (and also v0.3.3) an issue which has nothing to do with stateless / witness but with the BAL.

Considering you add test cases on top of BAL branch I assume it has nothing to do with anything you added but rather the fact that you added two test cases that trigger this and don't exist under the BAL test cases.

Test cases involved are:
- `blockchain_tests/for_amsterdam/amsterdam/eip8025_optional_proofs/witness_7702/witness_codes_delegated_eoa_insufficient_balance.json`
- `blockchain_tests/for_amsterdam/amsterdam/eip8025_optional_proofs/witness_validation_codes/validation_codes_missing_delegated_code_on_insufficient_balance_call.json`

Our BAL implementation hits a "blockAccessListHash" mismatch. Which basically means the actual BALs differ.

I dug into it and it has to do with a call to delegated EOA that gets aborted due to insufficient balance. So the actual target with contract code to be run is never accessed, yet in the test vectors it does get added in the BAL. 

EIP7928 is not explicit about what should be done in this scenario (https://eips.ethereum.org/EIPS/eip-7928#eip-7702-delegation), but it seems off to add it.

For more details see: https://github.com/status-im/nimbus-eth1/pull/4210#issuecomment-4386440405

Anyhow, I realize this is likely not something that got added by zkevm but rather got triggered by added test cases. 
Nevertheless it would be good to get those test cases upstreamed to the bal eest tests. Not sure who is working on this hence why I drop it here.

**jsign** 10:52
To ease looking into these, here are the links to the tests I created that triggered this for Nimbus:
- [test_validation_codes_missing_delegated_code_on_insufficient_balance_call](https://github.com/ethereum/execution-specs/blob/b1d870f8f06d9eba3d74179c39660cedb98f1f38/tests/amsterdam/eip8025_optional_proofs/test_witness_validation_codes.py#L286)
- [test_witness_codes_delegated_eoa_insufficient_balance](https://github.com/ethereum/execution-specs/blob/b1d870f8f06d9eba3d74179c39660cedb98f1f38/tests/amsterdam/eip8025_optional_proofs/test_witness_7702.py#L87)

I'll ping some people to double check if worth upstreaming these cases to `forks/amsterdam` and clarify the eip. thanks <@510413979080720385>


### 2026-05-13

**jsign** 18:57
Opening thread for any discussion/feedback. This is a rather big release, both because of the new bal devnet side, plus some big-ish changes to the guest program API boundary (hopefully close to stable now!). If you find anything odd while trying it out, please don’t hesitate to ping me here to double-check!

**0xrubo** 20:05
does it need an update for [bal@v7.1.1](https://github.com/ethereum/execution-specs/releases/tag/tests-bal%40v7.1.1)? btw, any reason these zkevm releases are in execution-spec-tests instead of being in execution-specs alongside tests-bal?

**jsign** 20:29
Ah, v7.1.0 was done 9hs ago and looks like I missed bal@v7.1.1 that was released when I was in the breakout call 😄  
Uhm, looks like a very small change -- maybe I'll wait some extra days if they do release something new, given both are spaced by 5hs. Maybe one or two days, and I can do a quick bump zkevm@v0.4.1  to sit on top of whatever is the last one.

**jsign** 20:30
> btw, any reason these zkevm releases are in execution-spec-tests instead of being in execution-specs alongside tests-bal?
Up to 9hs ago was the official way to do EEST releases 😅 (not only for zkevm but in general)  -- I think I missed this bal@v7.1.1 since is the first one that moved to `execution-specs` now. This was a pending task from the STEEL team and looks like they finally moved it! So next release of zkevm will be in `execution-specs` yep.

**jsign** 20:33
thanks for the heads up btw!


### 2026-05-17

**omerfirmak** 12:03
Hey <@774033563732541451> , when can we expect v7.1.1 based zkevm fixtures?

**jsign** 14:18
Planning to do it early next week, since I want to also include `blockchain_test_engine` format in the release for other need. So prob can do both things at the same time.

**omerfirmak** 14:49
Cool, thanks!


## Thread: New release of `projects_zkevm`_ [


### 2026-05-18

**jsign** 21:05
thread for any comments/feedback


### 2026-05-19

**spencer_tb** 12:04
Is it worth adding the `engine-witness` simulator to: https://hive.ethpandaops.io/
Happy to help out if so!

**jsign** 18:25
Ah, I'm working on my own hive-ui runner to have some flexibility on some parts of the running process since I also want to see how to integrate guest program fixtures run, but would be nice to make it part of the official dashbaord after we have full pic. I'll ping you via DM about this later.


### 2026-05-22

**omerfirmak** 17:32
hey, where can I find the encoding format and schema for statelessInputBytes and statelessOutputBytes?

**jsign** 17:58
https://github.com/ethereum/execution-specs/blob/b6b764ff21bb754b79e11ef5dc7ad1f79996e923/src/ethereum/forks/amsterdam/stateless_guest.py#L21-L55

**omerfirmak** 17:58
cool, thanks!


## Thread: New release of zkEVM specs & tests_ [


### 2026-03-17

**jsign** 13:19
Opening thread for any questions/comments.

**taulepton_** 13:27
Nice work! Out of interest, what bugs/edge cases have you found so far?

**taulepton_** 13:33
Does this framework support differentiating between code that is created during a block and code that was read from state? I think some clients include code that was created in the current block in their witness and this is pretty wasteful. I think we don't need it if we have the tx that created the contract.

**jsign** 13:41
> Nice work! Out of interest, what bugs/edge cases have you found so far?
Reg things found in the execution wintess creation spec, we found mainly ways to make the witness a bit more efficient in quite border cases like: if a contract is successfuly created for a new account A, and a later tx executes a CALL-like variant with a matching `code_hash_1`, then technically we can avoid `bytecode` inclusion in the witness. (i.e. the bytecode is the same for both accounts, so there is a nit extra optimization).

The other main find found was mentioned in this release reg the guest program not respecting the executoin witness generation way of calculating hte post state root. If both the execution witness and guest program validating it doesn't respect hte same rules, then it might be the case the guest program can fail to calculate the post state root due to missing sibiling nodes required during branch compressions.

**jsign** 13:42
> Does this framework support differentiating between code that is created during a block and code that was read from state? I think some clients include code that was created in the current block in their witness and this is pretty wasteful. I think we don't need it if we have the tx that created the contract.
Yep, exactly. There are already tests covering all these cases to make sure bytecode created during test creation must not appear in the execution witness. This is something that Reth was doing which shouldn't be happening. (And other cases like adding empty bytecodes, and similar nits)

**jsign** 13:49
`bytecode` and  `headers` fields in the execution witness resulted in 117 tests to have decent coverage -- a priori those fields feel simple, but there are many things to cover reg EXTOCODESIZE/EXTCODECOPY, 7702, and test creation situations with/without reverts etc. I think we have decent coverage now, but we should still double check some very particular revert cases reg OOG and stack overflows.

**taulepton_** 15:07
Interesting! It's great to have some coverage on these discrepancies. How are you thinking about formalising this? Do you plan to consolidate these findings and implement more explicit specs, or will these tests and the framework serve as the source of truth?

**jsign** 15:09
Yep, the spec implementation and the implemented tests should be considered the source of truth.

**jsign** 15:10
Any EL running all these tests should go through all the situations and realize if their exeuction witness has a mismatch

**taulepton_** 15:10
That makes sense, so optimising the specs may have the effect of optimising the clients

**jsign** 15:12
Yes (although I would change "may" with "must" 😅 )

**taulepton_** 15:13
For example, when I was exploring this domain, I saw an inconsistency in clients. Some clients would do a sload and read from disk, and then only check sufficient gas after the load. If we eagerly evaluate gas before doing the storage lookup, then this would optimise witness size and potentially performance.

**jsign** 15:13
Yes, these cases should all be covered. On this front BAL already forced them to be coherent here, because now the state access happening before or after some points is observable.

**jsign** 15:13
And the BAL must be canonical.

**taulepton_** 15:14
yep, makes sense!

**taulepton_** 15:14
do you have any stats on witness size imporvements following these changes?

**jsign** 15:16
Not really -- usually having historical execution witness and re-running them is quite challenging for comparisons, since re-executing old blocks have some probs reg state rewinding, so feels somewhat challenging (at lesat in the Reth case where I found many execution witness inefficiencies)

**jsign** 15:17
I chatted with Ivan from Ethrex, and after they pass all the execution witness tests, we are planning to try doing some full sync from one year ago until the tip so we have some cannonical/spec mainnet execution witness

**jsign** 15:17
Considering now those execution witness are canonical,, this dataset will be quite useful to know more about sizes or give to all guest programs to try/benchmark/test/etc.

**taulepton_** 15:19
yeah that would be great. I suppose this could also serve as a base case for benchmarking new state tree models (at least from a witness-size perspective).


## Thread: New zkEVM test release_ [tests-zkevm@v21


### 2026-09-29

**jsign** 16:44
Thread for any discussions.


### 2026-09-30

**0xrubo** 18:37
implemented and tested successfully

**deme1744** 21:29
Also here implemented and new test fixtures pass

**deme1744** 21:30
I guess you'll update the `zkevm-benchmark-workload` soon too? I'll have to make a new release.

**jsign** 22:11
Yes, I already have https://github.com/eth-act/zkevm-benchmark-workload/pull/314 which is waiting for https://github.com/eth-act/ere-guests/pull/90 which is waiting for guest programs to be v21.0.1 ready. So if you have a release for v21.0.1 let me know and we can start unblocking stuff; but all PRs "are there".

For having some R2 bucket and similar, we'll have to wait until Amsterdam is activated in the testnet -- but we can still merge the PR only relying on EEST fixtures, and leave further "live networks" afterwards.

**deme1744** 22:14
ok, I'll create one tomorrow


### 2026-10-01

**deme1744** 12:28
release is out https://github.com/status-im/nimbus-zkvm-guests/releases/tag/v0.2.0-alpha

**jsign** 13:52
integrated into https://github.com/eth-act/ere-guests/pull/90 (last commit), ci looking good

**jsign** 17:06
<@510413979080720385> do you ahve a sense if too hard to also make a release supporting zisk@v1.2.0-alpha ?
We might bump ere in ere-guests to v0.8.1 (cc <@466102668138512394> for visibility)

**deme1744** 18:00
It is pretty simple in the build setup I created, just a bump of versions, unless of course it breaks stuff. I’ll test it later

**deme1744** 18:06
One thing it does not support currently however is one nimbus guest release with multiple elfs for different zisk versions. I assume that is not needed.

**jsign** 20:41
Yep that's not needed.

**deme1744** 20:47
I've tested  nimbus guest with zisk@v1.2.0-alpha locally, it works. I can make a release for it, but noticed there is also v1.3.1-alpha already. Any reason not to go with the latest release already?

**jsign** 23:59
uhm, i'll defer to <@466102668138512394> here... not sure if he is planning to add that soon in ere, and how confident he is to already use in ere-guests. (maybe worth staying in v1.2.0-alpha, but leaving it up to him)


### 2026-10-02

**jsign** 00:01
<@510413979080720385> maybe if you can make zisk@v1.2.0-alpha release anyway would be good so we aren't blocking other guests that are already v1.2.0-alpha.
and we can be flex a bit in ere having a bit more time to try it out, and eventually bump in ere-guests.

**han0110** 01:03
I'll soon make a release for in Ere for zisk ~~`v1.3.0-alpha` and~~ `v1.3.1-alpha` start to benchmark with that (will skip `v1.3.0-alpha` to avoid confusion), so I think it'd be fine to jump to `v1.3.1-alpha` directly, IIUC the guest side change since `v1.1.0-alpha` is also small (no breaking changes, only new precompiles added).

**han0110** 01:09
Agree that it'd be nice to have `v1.2.0-alpha` release so we can upgrade ere-guests progressively and not blocked by missing some guest of the latest release.

**deme1744** 07:18
Yes, that's fine. I'll make one for v1.2.0. And indeed, it doesn't seem to have much guest related changes between all these versions.

**deme1744** 09:17
done: https://github.com/status-im/nimbus-zkvm-guests/releases/tag/v0.2.1-alpha


## Thread: Optional EE_PE via optimistic sync


### 2026-04-24

**jtraglia** 14:44
Hey <@402080271563751435> just want to quickly mention that optimistic _might_ be deprecated in Gloas. I'm so behind on this discussion though, so I could be wrong. But this is something to keep in mind. See: https://discord.com/channels/595666850260713488/1496606725422190652

**jtraglia** 14:45
Hmm maybe not deprecated. I don't really know the status. 😅

**jtraglia** 14:51
Also, please update the PR title to be a sentence in the imperative mood. The things I look for in a title:

> Titles must be written in the imperative mood. Titles must not have component prefixes like the "conventional commit" style. Titles should use sentence case, not title case. Titles must be fewer than 72 characters long. Titles should not be too vague. Words that are clearly code (functions, classes, etc) must be wrapped in backticks. There must be no terminal punctuation and ideally no punctuation at all. Titles must not contain double spaces, leading whitespace, or trailing whitespace.

**jtraglia** 14:52
~~And no need to mention EIP-8025 in the title 🙂~~ Actually nevermind. This doesn't touch eip8025 specs and therefore doesn't have the label.

**taulepton_** 15:01
Thanks for flagging this. It is certainly of interest, not only for EIP8025 but also for EIP8142. 

However, I don't interpret this a deprecation of optimistic sync but more so a modification of the engineAPI's shape / execution request commitments to support decoupled EL/CL sync.

I'll be sure to enter the conversation on this front as we will need to ensure that all unfinalized blocks are sent to the proof engine (as the proof engine has no alternative network to sync from). I'll prepare a small contribution but I think it can broadly be summarised by "if the node client is operating a proof engine then range sync (bypassing the proof engine) should not be used to sync above the finalized head" however I need to investigate the implications further before I have strong conviction in this statement.

**taulepton_** 15:03
Do you have reference to this rule (and others). I wonder if we can add them to AGENTS.md?

**jtraglia** 15:04
This text comes from this PR:
* https://github.com/ethereum/consensus-specs/pull/5156
I'm working towards making AGENTS.md smaller.

**jtraglia** 15:04
Not sure an agent would pick this up when making PRs though.

**jtraglia** 15:04
Might need to make another skill for that.

**jtraglia** 15:06
I will add a `commit` skill to our todo list.

**taulepton_** 15:12
So typically when I operate via cli I will use the gh cli to create a PR. CLAUDE.md from the repo root or ./claude/CLAUDE.md is loaded into context when working on a repo. If CLAUDE.md documents the skills / tools along with standards then I would hope an agent should be able to keep this in context.

If you want to keep the AGENTS.md then I propose you also add a `CLAUDE.md` (which is auto-loaded by claude with file contets:
```
@AGENTS.md
```

This just means import all context from AGENTS.md but triggered via claudes autoload of CLAUDE.md.

**jtraglia** 15:15
Yup. I wish there were a standard way of doing this. We're probably going to switch to a fully-claude oriented setup soonish.

**taulepton_** 15:15
However, maybe your skills direction eliminates the need for that if the skills definitions are loaded.

**taulepton_** 15:16
strong agree

**taulepton_** 15:16
AI vendor lock in is real 🙁

**jtraglia** 15:17
FYI we're going to try to follow this structure. Written by a coworker.
[attachment: image.png]

**jtraglia** 15:17
https://blog.nikosbaxevanis.com/2026/02/01/agent-skills-and-claude-lint/

**taulepton_** 15:22
Thanks I will take a look. On the surface it looks great. I think the CL specs repo is a great target for agents given the fact it has good structure. 

The skill set is a great idea to stop people like myself from opening PR's that trample on the great standards you have developed for the repo (sorry about that 😅 ).

**jtraglia** 15:23
I agree. And no worries haha. Your contributions have been great, thank you!

**taulepton_** 20:41
Had you considered using pre-tool hooks to gate commands like “gh pr …” and “git commit …” to programmatically run the skills you define prior to the commands being executed. I think it’s a good fit https://code.claude.com/docs/en/hooks

**jtraglia** 21:34
I have not considered this. I'll look into it!


## Thread: Proof Generation & Singing Flow


### 2026-02-21

**taulepton_** 06:08
<@531934490826768418> I believe the flow you've proposed here mirrors payload building. When we progress to mandatory proofs I also think this solution makes the most sense. Would you be able to look into how we can mirror the pattern used for payload building. I'm not sure if it's part of the validator duty system otherwise so would be great if you can provide an overview and open a PR in the specs.

**taulepton_** 06:08
Proof Generation & Singing Flow


### 2026-02-23

**manunlp** 10:13
I guess we would need to create a new github.com/ethereum/prover-specs repo, and write what you asked in the corresponding `validator.md` file, as done for the builder spec [here](https://github.com/ethereum/builder-specs/blob/main/specs/bellatrix/validator.md#block-proposal).

I will write the equivalent thing in a new `validator.md` file in the EIP8025 directory in the consensus spec in the meantime.

**manunlp** 10:15
> When we progress to mandatory proofs I also think this solution makes the most sense.
Why only for mandatory proofs? This flow seems simpler even for optional proofs.
Especially, this flow does not need the VC to initiate a request to the BN.
(I think we should avoid VC -> BN requests)

**taulepton_** 12:52
Yes, I agree that it's good for optional proofs as well, that's what I was trying to communicate.

**taulepton_** 12:54
It would be good to understand how both local and external payload building work, and the flows associated with these processes, and try to model analogous processes for proof generation.

**manunlp** 13:23
Created this preliminary PR: https://github.com/ethereum/consensus-specs/pull/4943

**manunlp** 13:24
Wait, I may have deleted some useful stuff haha

**taulepton_** 13:31
I've just taken a look at the way that the validator specs are implemented for payload building, and I think it is more similar to the way that the proof generation specs were defined before.

**taulepton_** 13:32
Maybe no changes to specs required.

**manunlp** 13:35
For payload building:
1. The BN calls the VC with an unsigned blinded beacon block.
2. The VC signs a blinded beacon block and returns it to the BN.
3. The BN sends the signed blinded beacon block to the builder
4. The builder gossip the (unblinded) beacon block on the network

**taulepton_** 13:36
That's the implementation details, right? Not the way the specs are defined.

**manunlp** 13:38
Sure. However, the current [prover.md](https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/prover.md#constructing-the-signedexecutionproof) file also shows some implementation details.

**manunlp** 13:38
Maybe we should remove them?

**taulepton_** 13:39
I think it's a reasonable level of detail.

**taulepton_** 13:40
For reference this is how payload building is defined in the specs https://github.com/ethereum/consensus-specs/blob/master/specs/bellatrix/validator.md#block-proposal

**taulepton_** 13:42
However I don't really like this:
```
The proof engine generates proofs asynchronously and delivers them to the prover via POST /eth/v1/prover/execution_proofs. Each proof is delivered with its associated proof_gen_id to link it to the original request.
```

**taulepton_** 13:43
I have discussed with Kev that we should make `request_proofs` a subscription or poll-based method on the proof engine backend (zkboost) and not use a callback method.

**manunlp** 13:48
I updated and undrafted my PR to the current state of the Prysm implementation.

**manunlp** 13:48
I don't know if it is too detailed or not enough. Feel free to close it if it does not correspond the spec standard!

**taulepton_** 14:37
I think this diverges from what we would want for mandatory proofs. In mandatory proofs, we want the validator to request proofs for blocks they have built, and, as such, request proof generation via request_proofs on the proof engine. The PR you have opened seems to completely remove the concept of validators requesting proof generation. The idea is that the spec should be designed to support both optional and mandatory proofs with minimal changes between them.


## Thread: Proof Gossip Networking


### 2026-04-20

**taulepton_** 14:19
I've put together a small recap of our discussions relating to proof gossip networking https://hackmd.io/@frisitano/H1XJS3XTZx. I've added discord links in the note. This should refresh memory and help us consider the best approach: <@795439202732867594> <@427491045308235776> <@845691100072509460> <@592004585506340885>

**jtraglia** 15:37
Thanks <@402080271563751435>. I'll try to review all of this soon. The week before interop is quite busy 😅

**taulepton_** 15:37
Understood no rush 🙂

**jih2nn** 16:08
Good read. I think it lays out aspects to consider very well. I'd encurage other people to give it a review and share thoughts.


### 2026-04-22

**jtraglia** 16:42
Indeed a good read. Thanks <@402080271563751435>.


## Thread: Proof type encoding


### 2026-05-04

**kevaundray** 13:33
linking this github comment for context: https://github.com/l2beat/native-rollups/pull/3#discussion_r3123746686

cc <@606464909907197983> <@774033563732541451> <@402080271563751435>

**taulepton_** 13:43
<@427491045308235776> can you create an execution-proof-APIs repo in eth-act please?

**kevaundray** 14:50
yes ser https://github.com/eth-act/execution-proofs-api

**kevaundray** 14:50
sorry pinged the wrong Han, <@466102668138512394>

**jsign** 21:36
I think this makes sense, and prob we woudl have discovered the same pushback whenever the CL will have to do "verification-keys management" reg guest program releasing new version with patches etc. So I think this sounds like going in a good direction if `ProofType` captures this reality (IIUC).

**jsign** 21:38
Wondering if maybe the git short commit being part of the EL description would be a good idea.

I had to do something similar to uniquely identify EL/zkVM combinations for benchmarking output reasons, since i wanted the results to be precise on what was benchmarked. See [here](https://github.com/eth-act/zkevm-benchmark-runs/tree/main/data/proving/8x5090/mainnet-23533500-23533999) on how the workload repo names folders for benchmarks results i.e. ~`ethrex-33695e2/zisk-v0.16.1`.

just thinking out loud here


### 2026-05-05

**han0110** 15:26
EL/zkVM identification also makes sense to me, it should also help to identify the exact versions if we find some prover crashes.

I think in `ere-guests` we can maintain a json like:

```json
{
  "release": {
    "ethrex-33695e2/zisk-v0.16.1": {
      "ere_version": "0.8.1",
      "elf_url": "https://github.com/eth-act/ere-guests/releases/download/v0.9.0/stateless-validator-ethrex-zisk.elf",
      "vk_url": "https://github.com/eth-act/ere-guests/releases/download/v0.9.0/stateless-validator-ethrex-zisk.vk"
    }
  }
}
```

So in `ethereum-package` we can resolve the Ere version to use and the ELF/VK URL, given the proof type e.g. `ethrex-33695e2/zisk-v0.16.1`


### 2026-05-06

**taulepton_** 15:07
What is the relationship between guest and proof system versioning? Do we need to capture this in some sort of semver style design?

**jsign** 15:59
I think hte relationship between the guest program and the underlying zkvm in the long term might be how they support the underlying zkevm standards, since that seems to me the "API boundary" they need to plug into to be compatible.

So say ethrex-33695e2 and zisk-v0.19 combination might be impossible, if they both don't implement the same zkevm standard version.

I think this is why we are trying to bundle both in this `ethrex-33695e2/zisk-v0.16.1` combined format that seems to fully describe both with a single string. I'm not entirely sure creating semver for these combinations might be useful, since the compatibility semantics of semver there i'm not sure would be useful for anything in particular (e.g. a verification key compatibility or generated proof compatibility -- but i could be missing something).

**taulepton_** 16:12
At a glance, I would have no way to know what API Ethrex implements using the commit digest. I was wondering if both guest / zkvm versioning follows some semver that reflect the API version boundary it supports? This would allow us to determine (at a glance) if the guest version is compatible with the ZKVM version. Thinking out loud here, don't have much experience in this domain.

**jsign** 16:15
Ah, I see what you mean. So maybe having a separate semver for guest program and zkvm releases (independent from their official semver), and maybe say major version of semver is tied to the zkevm standars, so that can help provers understand which guest and zkvms can be combined to create proofs? (i.e. not really a semver of the combinations themselves)

**taulepton_** 16:17
Yeah that’s the general direction I was thinking of

**jsign** 16:18
My first reaction is that might sound like a good idea, since makes compatibility between both things much more explicit. But prob can keep thinking if might have any drawback.

**taulepton_** 16:26
Sounds good


### 2026-05-08

**han0110** 14:18
Thinking a bit more on this, is it necessary to have a human readable `proof_type` encoding?

From the perspective of a zkAttestor, what they need to know seems to be only a allow list of `zkvm_guest` of current fork, for instance:

```json
[
  {
    "zkvm_kind": "zisk",
    "zkvm_version": "v0.16.1",
    "program_vk": "0x01....ef" // the only thing the <zkvm_kind>@<zkvm_version> verifier needs to verify a proof
  },
  {
    // ...
  }
]
```

And the proof gossiped can be attached with the `zkvm_guest_id = hash(zkvm_kind || zkvm_version || program_vk)` so zkAttestor knows which `zkvm_guest` verifier to use (it doesn't even need to know about EL kind if all guests support canonical input/output). And for each fork we only need to bump this list.

For CL requesting zkboost for proofs (I guess this usecase only needed in testnet), assuming the CL and zkboost have the same list, the zkboost proof request API can just accept the index to the list to know which `zkvm_guest` to prove (and similarly for spining up a CL that does proof request, we pass the indices we want)

Not sure if it makes sense or not, just thinking out loud here.

**jsign** 22:00
I think prob being human readable isn't strictly necessary, but might be  convenient. e.g. the `hash(... | | ... | ...)` sounds enough for identifying, but only looking at that hash might be quite opaque for humans to identify and track compared to at least the `ethrex-<commit>/zisk-vX.X.X` style. The semver independent versioning for guest and zkvm might be a futher stretch to show compatibility combinations.

So I think the minimum is being sure each combination is uniquely identifiable; then each further option seems like an extra convenience thing to make it nicier for humans only but not strictly necessary. 

I think for a while we could rely on something like  `ethrex-<commit>/zisk-vX.X.X` since requires no coordination and no other new standard that ELs and zkVMs must follow like in semver (since they must follow the semver standard, not us).  But we can still keep the semver proposal around and wait maybe having more their feedback, and also potentially other actors e.g. pandaops if they feel this can facilitate operations reg which els and zkvms things can be combined (so more like the prover operator side).

no strong opinion here


### 2026-05-09

**han0110** 01:23
> I think for a while we could rely on something like  ethrex-<commit>/zisk-vX.X.X since requires no coordination and no other new standard that ELs and zkVMs must follow like in semver
Make sense

**taulepton_** 13:03
Ideally, I should be able to statically validate if a guest + zkvm combination is valid - I shouldn't have to wait for runtime errors / undefined behaviour, config validation should be able to evaluate this. Not a blocker but seems like low-hanging fruit that adds some nice properties. Does this add a lot of complexity on the versioning side of things?

**jsign** 13:10
I don't think we are arguing it is a bad idea nor that someone should wait to see runtime errors; but more like we might be a bit early now to do this. Plus there is no zkvm nor guest program today taht can meaningfully use semver. There is no zkevm nor el that fully complies to the standards today, so even if we try to do it now wouldn't be possible. I think this is a good idea but maybe now things aren't ready enough.

**taulepton_** 13:13
That sounds reasonable to me. If it's going to make dev/iteration awkward, let's defer. I will add an issue to the https://github.com/eth-act/execution-proofs-api repo to capture this. Sound reasonable?

**jsign** 13:13
yes please 🙏 . let's capture this idea somewhere because i think we will eventually do it, and we can direct people somewhere to get their feedback

**jsign** 13:21
<@402080271563751435> if you happen to write about this before wednesday lmk and i can mention it in the breakout call for people to take a look. if not, no rush and we can do it in the following call. (reg guest program versioning)

**taulepton_** 13:23
My plan was to just have an agent extract context from this convo and push it into an issue. I will do this today. Let me know if you had something else in mind or if you would like to take ownership of this effort (you have more context than I do).  Let me know what you think 🙂

**jsign** 13:24
feel free to delegate to agents 😆  i think is just writing a bit about the idea and should be fine. is mostly somthing that EL and zkVM teams must own reg being applied

**taulepton_** 13:25
agents to the rescue 😂

**taulepton_** 13:42
https://github.com/eth-act/execution-proofs-api/issues/1


## Thread: Proposal to implement the REST-based `_new-payload-with-witness` as an experimental feature on ELs


### 2026-05-28

**developeruche** 05:08
The `/new-payload-with-witness` proposal is an extension to the Engine API, introducing a new route that performs the same functionality as `engine_newPayloadV5`, but this time it is served over `HTTP` instead of `RPC`, avoiding the use of JSON serialization, which bloats witness sizes by roughly 2× due to encoding overhead. This method instead makes use of SSZ serialization.

The optimization introduced by these approaches significantly reduces the time required to perform both `"new-payload"` and `"debug_executionWitness"`. On `ethrex`, this currently takes ~8 seconds, ~22 seconds on Geth, and ~7 seconds on Reth for a block with a witness size of 500 MB (a worst-case scenario — impractical, but theoretically possible to construct). Using this new method, both operations ("new-payload" execution and witness retrieval) are performed in a single step, taking ~1.2 seconds on Ethrex and ~1.3 seconds on Reth.

We are hoping to introduce this as an experimental feature to these clients, similar to what was previously done for `debug_executionWitness`. This would be instrumental for [Optional Proofs](https://eips.ethereum.org/EIPS/eip-8025).

A Reth and Ethrex PR have already been made in this regard and are ready for review:

- Reth: https://github.com/paradigmxyz/reth/pull/24617
- Ethrex: https://github.com/lambdaclass/ethrex/pull/6741
- Spec PR: https://github.com/ethereum/execution-apis/pull/773

**developeruche** 05:12
It is also important to note that there are ongoing discussions around introducing SSZ + HTTP to the Engine API more broadly, replacing JSON-RPC entirely, including proposals to combine `"new-payload"` execution and witness retrieval into a single operation. Once these discussions mature, we can standardize around a unified approach. However, this is a significant architectural change and will likely take time to reach consensus.

1. Engine: add Rest-SSZ spec
https://github.com/ethereum/execution-apis/pull/793

2. Add SSZ to Engine API
https://github.com/ethereum/execution-apis/pull/764

3. Proposal: opt-in witness retrieval via flag on existing engine methods
https://github.com/ethereum/execution-apis/pull/799


cc: <@806184091690598420> <@281967554572976128>

**ivanlitteri** 16:30
Btw, https://github.com/ethereum/execution-apis/pull/764  was closed in favor of https://github.com/ethereum/execution-apis/pull/793 in today’s ACDC


### 2026-05-29

**developeruche** 02:05
Yeah... I just checked it out.

please disregard the previous text

**ivanlitteri** 02:55
We are already taking a look at your PR, thanks for taking the time to make it 🙏


## Thread: Prover whitelist


### 2026-02-12

**jih2nn** 16:55
By the way, I've reorder the p2p validation rules for proof so we don't verify valid proofs with the same `proof_type` more than once. Please have a look to see if it makes sense: https://github.com/jihoonsong/consensus-specs/compare/eip8025-prover-pubkey...jihoonsong:consensus-specs:eip8025-p2p-validations  cc <@427491045308235776> <@592004585506340885>

**jtraglia** 16:59
I don't think this change makes sense. This wouldn't prevent a node from verifying proofs of the same type that were received at approx the same time.

**jtraglia** 17:00
But to your point, clients typically perform this "have we seen this before" check twice. Once the beginning and again at the end.

**jtraglia** 17:00
It's sort of impossible to prevent duplication verifications.

**jtraglia** 17:03
I would prefer for this check to be at the end (like it is now). I believe this matches how we do things elsewhere, eg: https://github.com/ethereum/consensus-specs/blob/278cbe7bea4d6b5f0e0aa380b70208c8349a52a2/specs/fulu/p2p-interface.md?plain=1#L256-L258

**jih2nn** 17:10
Right, it doesn't prevent verifying other proofs received before current validation process finishes. But with current set up, it verifies proofs with the same proof_type even after one valid proof is received.

**jtraglia** 17:12
Oh I see. You're right. Let me think about this more.

**jtraglia** 17:17
<@845691100072509460> with that in mind, this change is reasonable. I also like that all of the ignores/rejects are grouped together now.

**jih2nn** 17:20
But your point is valid that it might receive multiple valid proofs at the nearly same time. In that case, we will end up storing more than one valid proof with the same proof_type. Do we need to add similar check at the end to prevent this?

**jtraglia** 17:20
Maybe we should. That would be closer to how implementations do it.

**jtraglia** 17:21
I'd be fine with doing that here, since payload proof verifications are quite expensive compared to other stuff.

**jtraglia** 17:21
It would be explicit, which is nice.

**jih2nn** 17:24
Restored the original one. Since this is based off of #4914, let me open a PR after #4914 is merged.
[attachment: image.png]

**jtraglia** 17:25
Let me merge 4914, we all agree on it

**jtraglia** 17:28
<@845691100072509460> merged.

**jtraglia** 17:28
For your next PR, let's ensure the language is consistent though. ie "the proof is the first proof" vs "no valid proof has already been received"

**jtraglia** 17:28
Whatever you prefer.

**jtraglia** 17:29
Regardless, this will change when we make these executable functions 🙂

**jih2nn** 17:38
Yeah I also spent some time on that. The thing is, we can put "no valid proof has already been received" in the beginning and the end, but cannot put "the first valid proof" in the beginning. Because you cannot know if it's valid or not until you finish the validation process.

**jih2nn** 17:40
Anyway, I'll go with "no valid proof has already been received" (it's the only option I think)

**jih2nn** 17:44
The PR is up: https://github.com/ethereum/consensus-specs/pull/4915

**jtraglia** 17:49
Nice, LGTM. Just fix the title (needs to be shorter, I think) and feel free to enable auto-merge.

**jtraglia** 17:49
FYI these checks are defined here: https://github.com/ethereum/consensus-specs/blob/36a73141b6270a8ca7a43c2c0a6c80c5cc9a33a6/.github/workflows/checks.yml#L62-L115

**jih2nn** 23:52
Just curious, why do we need these checks? For release notes?


### 2026-02-13

**jtraglia** 00:01
Pretty much yeah. Consistency for release notes. I got tired of renaming everyone's PRs 😅

**jtraglia** 00:01
Not needed, just a nice to have.


### 2026-04-13

**jtraglia** 17:48
<@795439202732867594> <@402080271563751435> are there any updates on the announcement-based approach?

**jtraglia** 17:52
Also, I would like to chat more about the blacklist/re-signing DoS prevention mechanism.

**jtraglia** 17:52
I'm not entirely convinced that this is necessary.

**jtraglia** 17:53
Could you provide a brief example of when existing peer scoring wouldn't work?

**taulepton_** 17:54
I’ve not had a chance to explore in much detail but I would defer to Raul on this

**taulepton_** 17:55
Sure thing, I can lay out an example later

**jtraglia** 17:56
Thanks, yeah no rush. I know it's probably pretty late in the day for you. Let's chat more tomorrow.

**taulepton_** 17:57
Yeah I’m outside at the moment and think this discussion is important so would rather take time to properly define the example

**taulepton_** 17:59
I also have a few questions about it as well so welcome discussion and collaboration on this

**raulvk** 18:13
can someone get an AI to summarize the thread and the approaches we discussed, pls?

**taulepton_** 19:48
Yes I can prepare a summary that we can use as a baseline for discussion. Might be a few days before I put something together as I have a few things I need to complete first. I’ll ping here in the chat when its ready for review.


## Thread: REST-based `new-payload-with-witness` with SSZ response


### 2026-03-23

**developeruche** 07:38
This was introduced to address the latency issues hindering real-time proving at the “current chain head.” It evaluates `engine_newPayloadWithWitness` and summarizes the discussions and conclusions reached in this thread.

<#1463293742457815329> 

This newly introduced REST endpoint re-implements `engine_newPayloadV5`. In addition to returning the `PayloadStatus`, it also returns the `ExecutionWitness`, serialized in SSZ format and transported over HTTP rather than JSON-RPC.

This API configuration enables the method to be called even with the worst-case, spec-compliant block in about 4 seconds (round-trip from the CL perspective).

To gather data, this proposed API change was implemented in Ethrex and Lighthouse. More details can be found in the following PR:

https://github.com/ethereum/execution-apis/pull/773




cc: <@427491045308235776>  <@402080271563751435> <@774033563732541451>

**kevaundray** 11:17
For completeness, could you also add what store is doing in description since it is the new bottleneck for http + ssz?

**kevaundray** 11:19
Probably discussed already; curious if compression makes a difference here?

**kevaundray** 11:20
cc <@524738020033691659> since we briefly spoke about something related to this last week


### 2026-03-24

**funnygiulio** 11:35
Engine api ssz will be discussed probably next ACDE

**kevaundray** 16:45
<@944007601400741989> so the bottleneck is the MPT updates, are these being done serially or are the storage tries being updated in parallel and then the account trie?


### 2026-03-25

**developeruche** 02:14
Yeah, they’re effectively serial right now.

they are flattened into a single batch and processed together rather than in parallel. All storage trie nodes are expanded first, followed by account trie nodes, and the combined set is inserted into a single `FxHashMap` via `put_batch`.

**developeruche** 02:20
When I looked more closely a "store", the primary bottleneck was not the MPT op it literally tooks a couple micro secs. The main bottlenecks was influenced by the two factors;
- Storing witness in the database: This was on the critical path, serializing a ~300MB witness and writing it to RocksDB *before* `store_block` could proceed. Since this data is only required for `debug_executionWitness` RPC calls and not for block execution, it was moved to a fire-and-forget background thread.
- Trie worker: The trie update worker was implemented as a single thread handling two sequential phases;
1. In-memory diff-layer update (this takes microseconds)
2. Flushing to RocksDB (this takes milliseconds to seconds)

Because the channel was `sync_channel(0)` (zero-buffered), block *N* was forced to wait until both phases of block *N−1* completed. This effectively serialized block processing on the slow disk flush, despite Phase 1 being negligible.

To address this, the pipeline was split into two threads connected by a buffered channel:

* A **Phase 1 thread** handles the in-memory updates and immediately releases block processing
* A **Phase 2 thread** performs the disk flush asynchronously

This reduced the store phase from **3,791ms to 739ms** (~5× improvement).

Regarding parallelizing storage tries, i am still trying to wrap my head around it. but I think we are in a good place right now, CL pov round trip now takes about 1.54seconds for our worst case scenario block (execution witness size is about 500MB)

**kevaundray** 08:25
Could we either upstream those changes for store or perhaps save the execution witness to a static file?

**kevaundray** 08:26
For the 1.54 seconds, what would the new bottleneck be?

**developeruche** 08:26
Sure! We can do that… 

Why save the execution witness to a a static file though?

**developeruche** 08:27
Store still… it runs within the range of 600ms - 900ms

About 80-90% of EL time

**kevaundray** 08:28
Im thinking that it should be very quick to save to file since it removes the db abstraction and also it never changes so it doesnt need to be in a db

**kevaundray** 08:29
What was the new breakdown for this 900ms?

**kevaundray** 08:30
Also do we get 1.54s total latency when store is 900ms?

**developeruche** 08:31
Nah, for this the store took 739ms

**kevaundray** 08:32
Just to clarify too, by the time we call store, we already have the executionWitness?

**developeruche** 08:46
Everything that happens in store are literally negligible except writing RockDB (block data) and RockDB flush (during tx commit) both of these cost about 400ms 

This rest;
- Witness storage (background)
- MPT update (now takes about <100ms)

This rest of the time should be going to witness generation, I didn't include a log for this, would confirm this in a bit

**developeruche** 08:46
yeah we do

**kevaundray** 09:10
could we do the entire store operation async? Rationale being that we have the result of the block and the execution witness

**developeruche** 11:08
Yeah… we can do that. 

Would drop some stats in a bit

**developeruche** 14:18
So sorry, this is wrong...

After adding more log, I saw RockDB write and Read was taking little to no time, about 1.26ms and 2.21ms for write and flush respectively. The chuck of the time spent was on witnesses generation, just after the "store" timer starts, first operation that is done is witness generation. for our 500mb witness block, it cost about 600ms. 


Went on to implement the async "store"(after witness generation), this shaved off about 300ms, with this current implementation, CL pov round trip takes 1.2secs now


I have evaluated all other metrics and confirmed there is no other misinterpretations

**kevaundray** 19:01
Cool! Where does the 1.2 seconds come from?

**kevaundray** 19:02
Or do you have a new breakdown of where the next bottleneck is?

**developeruche** 19:13
Still from the EL's store optimization, the influencing factors were;
- store_block (though just 3.4ms)
- MPT (optimized)
- some extra ~100ms I can't account for

all these shaved off ~200ms from the total round trip time from the CL PoV

**developeruche** 19:15
Yeah... the next bottleneck is "witness generation", about 80% of exec time and 50% of total round trip time is spent on witness generation

**developeruche** 19:16
ran the 500mb witness block a couple time and on average the witness gen time was ~600ms

**kevaundray** 23:54
Makes sense, so worse case would be roughly 1 second roundtrip latency — what would the average case be?


### 2026-03-26

**developeruche** 06:37
One average block (15 - 20mb witness size), it takes about 60ms. Yeah, this is round trip time from CL PoV

**kevaundray** 10:01
That’s pretty much negligible 🙂

**developeruche** 10:01
Yeah...

**kevaundray** 10:01
For the worse case, I guess we should clarify and say it’s worse case size?

**developeruche** 10:02
Yeah, would also include the average case

**kevaundray** 10:03
Yep was mostly thinking that it’s not the worse case block which has the max number of trie changes for example

**kevaundray** 10:05
It was mostly a worse case execution witness size (so it’s possible that a block with a ton of writes goes above 1 second for example is what I’m saying)

**developeruche** 10:12
Yeah, I get what you are saying and I think that could be very correct... 

But just to be sure I would modify the spamming tool to simulate this, it's abit tricky though...

I think if I can spam a block whose txs have alot of write op would do justice to this.

My only concern is that, during testing, I am working with a node having a fresh trie, do you think i should be worried about that?

**kevaundray** 10:51
Ah right, I think so because it may not be representative of mainnet given the node depths will be shallow

**kevaundray** 10:53
We could leave it as an open question and measure it once we hook everything up to the EEST tests

**developeruche** 12:10
Alright! sounds good!


### 2026-03-28

**jsign** 13:49
Does this "witness generation" mostly means reading MPT nodes to construct the MPT proofs for the `ExecutionWitness.state` field? That's my theoretical guess considering: i) `ExecutionWitness.headers` have a max cap of 256 entries, so this could always live in memory and picking what's required be basically free (i.e no IO acces required for generating it). ii) The `ExecutionWitness.codes` should be basically free since as the block is executed collecting this is basically free. So this is why I suspect when you say "execution witness" being the bottleneck now, I suspect is mostly related to the MPT proofs for each state access for `ExecutionWitness.state`. Is this the case?
(great work btw!)

**jsign** 13:50
As a separate thought: I think whenever BALs are ready, this `ExecutionWitness.state` part can be started to be constructed as soon as the block starts executing; since in theory we already know the accounts and storage slots that were accessed. And also since the BALs allow post-state root calculation to be done in parallel, we can also collect faster potential extra `state` items from post-state root branch compressions. 
I actually think today (without BALs) this `ExecutionWitness.state`  MPT proof collection heavy IO can be pipelined during block execution (i.e. start picking the MPT proof nodes as soon as the state access was detected during block exec), but if that isn't the case today might not be worth doing it until BAL exists which might make everything easier to do. (Just thinking out loud here a bit)


### 2026-03-29

**developeruche** 16:51
Thanks! And yeah, your intuition is very correct. The `state` field is definitely the bottleneck, but it’s a bit more expensive than just reading MPT nodes for proofs.

What’s actually happening under the hood is a full re-traversal and re-application of both the state and storage tries, with trie logging turned on. Concretely:

- Every touched account is fetched again via `trie.get(hashed_address)`, which means a full MPT walk from root to leaf (I/O).
- Each touched storage trie gets reopened per account, more I/O.
- Every storage key is re-read via `storage_trie.get(hashed_key)`.
- Then all account updates are re-applied using `apply_account_updates_from_trie_with_witness`, which recrds not just what was read, but also what gets created during the update. That way you capture both pre-state and post-state nodes needed for stateless validation.
* Finally, all those collected nodes are hashed and packed into the witness.

So in practice, you’re basically doing merkleization a second time, plus the overhead of trie logging, which is why it lands around the time consumed.

I only confirmed this for ethrex though, but is seems likely this should be similiar for other clients.


### 2026-04-11

**jsign** 18:21
developeruche, I left some review comments in https://github.com/ethereum/execution-apis/pull/773 for your consideration!


### 2026-04-20

**jsign** 20:45
<@944007601400741989> , these last days I was talking with <@755913785620824175>  (EF testing team) on how we could have a [Hive dashboard](https://hive.ethpandaops.io/#/) for the [zkevm spec tests](https://github.com/ethereum/execution-spec-tests/releases?q=zkevm&expanded=true). It would be helpful to have a public dashboard to get a sense which ELs are passing hte tests.

While they are runnable today via t8n in ELs, this tool isn’t widely available in all ELs plus isn’t the main medium used in Hive.

Hive is a way to run EEST tests through the EngineAPI which is a nicier API for ELs since they have to implement it for mainnet functioning. 

I added support for generating the tests also in `blockchain_tests_engine` format, which is the ones already used in Hive for runs.

While thinking about this, I thought it might be a good moment to also push for requiring your execution-api proposal for newPayloadWithWitness, given we need an EngineAPI way of running the test payloads returning the witness to compare against the expected ones.

Spencer already created a vibe-PR to add support for `consume engine` of this new endpoint (and have a fallback). That means that [in Hive](https://github.com/ethpandaops/hive) we can configure using this new `consume engine` support to run the fixtures.

I think given you’ve an Ethrex-PoC of the new REST+SSZ, it could become a good first candidate to try this idea out. LMK if you’re interested in this line of work,  if not I’ll probably making progress on this in the next days. :)  (just pinging since feels like a good first use case to gain more traction on the new engineapi proposal).


### 2026-04-21

**developeruche** 08:23
I completely agree with the Hive dashboard approach. Having a public dashboard and using this to tryout the `newPayloadWithWitness` proposal on other client is a nice move.

I am interested, could help out hook up the Ethrex-PoC. thanks for looping me in 🙏 

_side note_: After the RPC call yesterday, I added this proposal to the ACDE call scheduled for Thursday

**jsign** 12:04
Nice! So then we can try to plug everything in to get a sense how far we can go.  :)

**jsign** 12:04
The Ethrex impl is still in https://github.com/developeruche/ethrex/tree/feat/rest-new-payload-with-witness ?

**developeruche** 14:50
Awesome! looking forward

**developeruche** 14:50
Yes

**developeruche** 14:50
you want to send me a link to your current working branch of hackmd note?

**jsign** 14:54
Ah I don't have anything yet about this -- was mostly talking with people to connect the dots and figure out the plan. 
GIven my talks with you and Spencer, i think next steps is mostly figuring out how to plug things.

I'm imagining:
- Take https://github.com/ethereum/hive to look how `consume engine` is used (or how it works in general)
- Look at https://github.com/ethereum/execution-specs/pull/2724 which adds support for the new engineapi
- Use it in `hive` to run against your Ethrex branch .. this prob means building a custom docker image of your branch or similar

These are mostly intuitive lines that i was thinking -- no work done yet. If you're interested in start exploring feel free! (I won't have time for some days since i'm finishing other stuff)

**jsign** 14:55
The UI part from `hive-ui` repo prob will come "for free" i think -- but we can figure out after hive runs work

**developeruche** 15:01
sounds good! Would explore this first and see what it would take for a local setup maybe...


## Thread: RISCOF to act4


### 2026-02-18

**kevaundray** 15:16
Is act4 easier to setup than riscof?

**codygunton** 16:06
Don't know yet, will take that up in the coming days and report back in this thread


## Thread: RPC standards_ debug_executionWitness


### 2026-07-27

**kevaundray** 15:18
On the RPC standards call  <@962726279336046633> + <@372731338031366165> mentioned this open PR on debug_executionWitness: https://github.com/ethereum/execution-apis/pull/847

**kevaundray** 15:19
I brought up a point on versioning and chase noted a point on removing `keys` though this is done and should align with the execution specs

**mysticryuujin** 15:26
So the current schema suggested in the PR makes the keys optional as <@745384946310578317> suggested

**mysticryuujin** 15:31
There's a handful of changes that each client would have to make to conform to the proposed spec, but they're all pretty minor, and we'd need go-ethereum to update to be able to generate the fixtures for testing across hive rpc-compat

**jsign** 22:50
Left some review with suggestions, [here](https://github.com/ethereum/execution-apis/pull/847#pullrequestreview-4792119037)!.


## Thread: Raise `MAX_PROOF_SIZE` to 1.3125 MiB by ...


### 2026-05-26

**taulepton_** 15:02
Yes, please feel free to merge. We have already discussed this internally within the team.

**taulepton_** 15:02
cc <@466102668138512394>

**jtraglia** 15:02
Great. Will merge now.

**taulepton_** 15:02
Thank you 🙂

**han0110** 15:14
Sorry didn't see this earlier, the Airbender proof size bumps to 2222 KiB recently when we update it from 80-bits to 100-bits security, but this size should cover OpenVM and SP1.

**taulepton_** 15:21
ahhh I see. do you think we need to bump again to 2222 KiB? Or shall we ponder and consider how to proceed?

**han0110** 15:46
not sure if we should bump again considering we have the others covered already and are closer to our standard.

but if we decide to bump again, perhaps we could just bump to ~4 MiB (for safety margin and the cost is ~2 extra sha256?) I think 4 MiB should be pretty enough in case any of zkVM needs to bump their proof size again 😅

**jtraglia** 17:21
Yeah I’d suggest doing 4MiB for now.

**jtraglia** 17:22
So we don’t keep bumping it 🙂

**taulepton_** 18:47
Opened a PR here 🙂 https://github.com/ethereum/consensus-specs/pull/5293


## Thread: Rebase EIP-8025 from Fulu onto Gloas by ...


### 2026-06-01

**taulepton_** 13:30
Would like to do a more comprehensive review if thats ok. sorry for the delay

**jtraglia** 14:01
Yup that's fine!

**jih2nn** 14:26
great PFP btw lol


### 2026-06-02

**taulepton_** 22:29
This PR looks good to me - approved


## Thread: Rebasing EIP-8025 specs


### 2026-05-26

**jtraglia** 15:03
Hey <@531934490826768418> I will review this soon. Please fix the CI checks though.

**manunlp** 15:04
(It's still draft for information but thanks for the review!)


## Thread: SSZ vs RLP vs custom


### 2026-03-11

**kevaundray** 22:05
Continuing the conversation from the call here.

<@912415191067676693> / <@628018527470616606> not sure if you need more eyes on the Nethermind ssz library, if so please let me know. Note also that [NewPayloadRequestRoot](https://github.com/ethereum/execution-specs/blob/31b9c3e15e1d4a31cc59891dbb505e51d13403ad/src/ethereum/forks/amsterdam/stateless.py#L151) requires ssz anyways

**kevaundray** 22:06
<@976542403269910539>   I believe you were mentioning doing some preprocessing to the input; I’d suggest to follow the spec which is currently ssz and then you can make a proposal to add this preprocessing/custom once you’ve shown it to be fast enough to warrant everyone else implement it

**kevaundray** 22:10
Another thing to note is that the specs take in the [ExecutionPayload](https://github.com/ethereum/execution-specs/blob/31b9c3e15e1d4a31cc59891dbb505e51d13403ad/src/ethereum/forks/amsterdam/execution_engine/types.py#L78) as input and not the EL block. Its essentially input from the CL and the output will be given back to the CL


### 2026-03-12

**barnabasbusa** 09:17
:ssz:

**parithosh** 09:19
:ssz: pls ❤️
CL can't move away from ssz. EL can opt not to move to ssz, but if they move to something else then we are stuck supporting two things forever. Esp if ssz is marginally worse or better than anything else, then ease of maintenance should justify just using ssz.

**somnergy** 11:17
The preprocessing that some reth provers do at the moment is JSON witness -> transform -> bincode serialize (rust built in).

We do JSON witness -> transform -> rlp serialize

Transform is necessary for flattening maps, for instance, and while we are at it, we arrange the nodes in a certain order.

There is but one escape from this if we propose an endpoint that does this all in one go. We are currently doing some research on this aspect and will put in to standardization.

Note that this is inescapable as a full node client team won't be prioritizing this task of optimizing for the guest input (they don't even want to allow some bits of pre-indexing in BALs). So, politically speaking, I don't know where this will land.

**jsign** 11:53
> We are currently doing some research on this aspect and will put in to standardization.
Nice. Does this proposal involve to anotehr way to encode the mpt nodes part for the guest program input? (e.g. a flat vec with a particular order so mpt construction is more efficient)

**kevaundray** 12:00
I think we can create an endpoint that gives data in the correct format? ie engine_newPayloadWithWitness

I do agree that there might be some transform needed, though I'd recommend that were first have it working e2e with the specs as a priority.

Initially, this would mean that the current debug_executionWitness would transform into the ssz format specified in the specs

**0xrubo** 12:00
we'll check. cc <@277500722655002624> you may be interested

**kevaundray** 12:03
Have been speaking with FLCL (since two minutes ago) and opened up a tracking issue for ssz on your repo 🙏

**kevaundray** 12:08
<@976542403269910539> is there an SSZ library available for in c++?

I saw https://github.com/OffchainLabs/sszpp but its last commit was two years ago

**somnergy** 12:44
Idk, we can spin one up if not. It's simple (serialize) after all.

**kevaundray** 13:53
makes sense -- please let me know when you find out 🫡


### 2026-03-16

**kevaundray** 23:55
<@628018527470616606> light bump on these small ssz PRs:

- https://github.com/NethermindEth/nethermind/pull/10794
- https://github.com/NethermindEth/nethermind/pull/10795
- https://github.com/NethermindEth/nethermind/pull/10796
- https://github.com/NethermindEth/nethermind/pull/10797

Seems <@277500722655002624>  has already approved and maybe needs a second reviewer

**kevaundray** 23:57
Once those small changes are in, then I think you essentially pass all of the ssz tests (I have a separate PR that hooks up the test vectors)


### 2026-03-17

**0xrubo** 00:52
approved. thanks for reminding

**kevaundray** 00:53
Thank you good ser

**lukaszrozmej** 11:43
<@427491045308235776> how zkVM's plan to tackle increased computation from rising gas and BAL's? Yeah I know repricing, but it won't cover everything. Yeah I know adding more GPU's, but what about initial block execution? How long does it take now? How long will it take with BAL's? Will we leverage BAL's in a way to split block execution horizontally to (per transaction/batch of transactions)?

**jsign** 12:27
<@628018527470616606>, sharing my view. Reg BALs, if you refer to the extra work they entail, I would say it is indirectly captured in repricing measurements, since the marginal cost of opcodes that involve BAL work is indirectly captured (I would say mostly in encoding and hashing marginal cost rather than state tracker work to know what to inlcude).

Reg initial block execution (I think you refer to the execution in the RISCV emulator (CPU only) to generate the trace to prove later (with GPUs)), yes this is a relevant question. The emulation time varies a lot with zkVMs, but for Zisk IIRC we saw around 2s in a machine we rented, but prob we want to re-measure again whenever we have the new proving cluster.

And yes, we want to experiment with using BALs as an enshrined protocol datastructure to split block proving into multiple parts (i.e. subblock proving). The idea is as you say to split the execution in parallel parts that later you can aggregate by checking receipts, gas used, partial bals, etc. So it would be the same logic of parallelization you use in re-execution style, but in proving it would be different guest programs execution where their individual proofs are aggregated in a parent guest program that "glues" all together.  This allows to parallelize the execution part by paying some extra potential overhead depending on how efficient is proof verification aggregation for zkVMs.

**jsign** 12:30
Reg gas limit increases in general, I would say all depends on how fast re-execution throughput (with bals, G/H repricings, or optimizations) compares with proving throughput with time. I think here the opinion varies out there on projections, so the best way is benchmark and track how things look like and see as zkVMs plan to continue doing their optimizations. Might also depend what "increasing gas limit" means reg the new repricings since 1 gas in the future won't look the same as 1 gas today (due to repricings), but the question is still valid.

**lukaszrozmej** 14:25
well we have 60mgas blocks, thing 600mgas blocks for example

**jsign** 14:34
Yes, at that point the main question is which is going to be the bottleneck.
For 600Mgas seems quite clear that the RISCV emulation would definitely be a bottleneck since it is single-threaded, so at that point I would assume we already must do sub-block proving, which basically splits the RISCV emulation of the whole block in as many parts we want.
Under that assumption:
- The RISCV emulation is parallelized, so we would need to see the tradeoffs between more partitions and aggregation of those individual parts proofs verification to have a single proof.
- Proving the execution trace is already fully parallelized today with GPUs.
So that means that most stages of the pipeline are parallelizable -- so the conclusion depends on zkVM optimizations or proving system efficiency gains compared to our target hardware (i.e. CapEx/Opex for proving machines).

I also suspect that at that 600Mgas point, we'll need to do more things in the execution witness generation which happens before zkVM stuff during block building. So block building for 600Mgas prob will take some time, and we might need to start considering streaming the execution witness while the block execution still is happening to maybe pipeline the process (i.e. today the mental model is "block building and execution witness generation" and then "zkVM prove the block" -- but that sounds quite complex since might need other kind of engineAPI changes or similar)


### 2026-04-24

**ladidan** 10:06
cc <@607055410104500244>


## Thread: Sharing performance profile of Ethrex


### 2026-02-18

**jsign** 13:28
cc <@402080271563751435> i think you were interested in this
cc <@281967554572976128>, this can guide internal optimization efforts 
shared also with matthias from reth (not sure about his discord handle)

**ivanlitteri** 13:32
Hey! Thanks Ignacio, I'll take a look at it

**ivanlitteri** 13:39
Interesting to see the rkyv vs bincode numbers, I'd have expected the opposite result

**jsign** 13:43
Yes, was also a suprise to me. Though be mindful that I think your current way of sending inputs don't send the `Vec<Bytes>` of mpt nodes, but you do some other construction where you serialize an "in memory trie" and send that serialized... so can be coming from that transformation. (Reth receives the Vec<Bytes>)

**jsign** 13:44
Said differently, your raw bytes input is probably bigger and more complex that can offset potential inherent rkyv benefits

**jsign** 13:45
Can be a tradeoff of bigger cost in read input, but saving time after when validating the trie (prob would benefit for further digging)

**taulepton_** 13:45
Super insightful, nice work! Can you add more context on "AIR-cost analyzer". How are costs computed in `ziskemu`? Is it some combination of rows * chip constraint degree or?

**ivanlitteri** 13:45
You're right about that, now that I remember, at that time the trade off was worth spending more cycles in the deserialization

**jsign** 13:49
I asked zkronos from Zisk about this since he is the one that worked on this feature. He told me is about "cell values" only and doesn't consider constraints since that's what they found correlates better to proving times for them. He also told me that he are continue to refine that "cost" to potenially involve other things like internal "plannings" done in their proving system.
I would see this "cost" metric they use as something potenially "unstable" in its definition for a while and just getting refined to be more and more representative of proving times.

If you want to see tha "raw" output of ziskemu for this, you can see this https://gist.githubusercontent.com/jsign/6744700e1bf423604cf03ab6e80eb3ae/raw/fc32cc0861e2e928ddc5c74fb2e4952019822c8f/block_23326233.txt (a bit old ish, but today looks mostly the same). Can give more detail at RISCV level, methods, etc.

**jsign** 13:51
While this "cost" is only meaningful for Zisk, I think can prob be a good general guide for guests optimizations.
I think ideally we would like other zkVMs to also have a similar "cost" tooling that isn't cycles.

**jsign** 13:52
The part I like hte most is that you only have to do "execution" of hte guest program, and not prove which is quite slow. So allows for quicker experimentation

**taulepton_** 13:52
Yeah thats very useful. How quick is a run on a single block?

**taulepton_** 13:53
I suppose we can also reduce the benchmark scope to be exclusively a section of code that we are trying to optimise at that point in time, as well, right?

**jsign** 13:53
<5s  in a normalish cpu(although ideally should be <1s in a production prover setup, since executing the block in riscv is part of proving time ha)

**taulepton_** 13:54
I would assume the `ziskemu` analysis adds some overhead compared to just pure execution or is the overhead mininal?

**jsign** 13:56
As far as I know the overhead is minimal, since the way this is implemented is only adding one single RISCV instruction to put markers to define guest program scopes. So when they do the riscv execution, they just use it to after count AIR tables spans.

**jsign** 13:57
They use this internally in their team to guide all their optimizations, so prob is the best tool available and they have a high motivation to make it the best possible.

**taulepton_** 13:58
Right, I see this makes a lot of sense. Following up on my question above, does this only count rows / cells in the main table?

**jsign** 13:58
AFAIK, yes.

**jsign** 13:59
But as mentioned, the zisk team told me they will keep evolving the "cost" to include other parts of the proving system to refine the metric

**taulepton_** 13:59
Is it possible that this will skew results?

**taulepton_** 13:59
For example if there is a keccak chip we may not get visibility of that?

**jsign** 14:00
Ah no, they consider the main table, but also all precompiles tables and memory costs

**jsign** 14:00
So it has a fair representation of precompiles too.

**taulepton_** 14:00
ahh nice!

**jsign** 14:01
In that raw output i shared above you can see this:
```
REPORT                              
------------------------------------
STEPS                    214,070,839

COST DISTRIBUTION               COST       %
--------------------------------------------
BASE                     293,601,280   1.14%
MAIN                  14,556,817,052  56.49%
OPCODES                3,375,402,776  13.10%
PRECOMPILES            5,780,354,908  22.43%
MEMORY                 1,762,099,785   6.84%
```

**taulepton_** 14:01
Very insightful and looks to be a useful tool in guest optimisation. I will dive deeper over the coming days.

**taulepton_** 14:04
Let the guest optimisation wars begin 😅

**ivanlitteri** 14:31
With which parameters are you running ziskemu? I didn't run it for a while, but I have a pretty complete command that the ZisK team shared with me, I'll look for it in case it's useful

**ivanlitteri** 14:33
Found it `ziskemu -e $ELF -i $INPUT -D -X -S`

**jsign** 14:33
<@281967554572976128> https://github.com/eth-act/zkevm-benchmark-workload/blob/9abcbd840df90dd5400520c8a511253e8eaf4232/crates/benchmark-runner/src/zisk_profiling.rs#L61-L69

**jsign** 14:34
Yep

**jsign** 14:35
<@281967554572976128> but the way i did my report is by integrating some extra new SDK stuff into ere, so you can define these "scopes" i've in my repo.
You can see this PR that kind of explains the lower level details at the zisk sdk level since you might want to use it "more directly"
https://github.com/0xPolygonHermez/zisk/pull/680

**jsign** 14:35
putting those markers makes the ziskemu output have a new section at the bottom wit hthe cost per custom sections you define

**jsign** 14:36
so basically you can dig costs at any level of detail you want, a bit better than raw functions or riscv opcodes default behavior

**ivanlitteri** 14:42
Amazing!


## Thread: Sharing some experimental spec benchmark


### 2026-06-19

**jsign** 20:13
cc <@126385519469789184> since I think you were interested in this


### 2026-06-20

**omerfirmak** 09:05
I don't see any of the fixtures having statelessInputBytes/witnesses. Is the idea to run these natively like a blockchain test?

**jsign** 13:29
Sorry, yeah, there was a mistake. I forgot to cherry-pick the external t8n support from `projects/zkevm` into the test-zkevm@v0.4.1 since that feature wasn't part of that release yet, plus do some extra t8n changes in geth that hopefully I can propose upstreaming soon so I don't have to remember doing. Too many branches to juggle.

I [changed the link](https://drive.google.com/file/d/1HDNyZ_kq-1_69mWBQT5oosMjLVfrnqBW/view?usp=sharing) in the original message with the new .tar.zstd -- now you should see `stateless{Input|Output}Bytes`.

**omerfirmak** 14:09
Nice, I will integrate these into CI.

**jsign** 15:30
Without rush and whenever you give it a try, LMK if all those benchmark "pass" just to have a sense on how "coherent" geth `glamsterdam-devnet-5` is as a source of truth for benchmark filling from your guest program perspective (i.e. cross checking two "EL"s at least for benchmark fixtures)

**jsign** 15:31
I already have some internal cross-check between specs and geth filling benchmarks for 1M gas limit (to be easy on python) targets that can prob catch 99.9% of potential mismatches -- but still curious about a third external cross check in this 60M gas limit.


### 2026-06-21

**omerfirmak** 12:07
There are some failures unfortunately.

**omerfirmak** 12:07
I will dig deeper when I have the time.

**jsign** 14:19
Cool. Remember as said in my original post -- this is filled with geth, so if geth isn't spec compliant there is a risk the `statelessInputBytes` aren't correct in some shape or form. 
But yeah, if you can dig a bit on why we might have a clue and find the reason and be able to fix it 🙏 (just don't jump to assume is a bug in your code)

**jsign** 14:20
I actually need to find some time into including Geth into the Hive-setup run to actually see if passes all executionWitness construction tests... that might be a good ROI for next week (for everyone here...).
I'll first wait for your digging results to calibrate the urgency of this. (Best case for me is taht is a bug in your codebase 😄 )

**omerfirmak** 16:35
Running them as blockchain test fixtures is fine, but running them using statelessInputBytes yieds the errors below (all related to witnesses). So there is a possibility the issue is on geth's side.

```       **err: error.SubTrieNotAvailable**
       compute/scenario/test_transaction_types.py::test_ether_transfers[fork_Amsterdam-blockchain_test-warm_access_False-empty_account-transfer_amount_0-case_id_a_to_diff_acc-benchmark-gas-value_60M]
       **err: error.SubTrieNotAvailable**
       compute/scenario/test_transaction_types.py::test_ether_transfers[fork_Amsterdam-blockchain_test-warm_access_True-empty_account-transfer_amount_0-case_id_a_to_diff_acc-benchmark-gas-value_60M]
       **err: error.SubTrieNotAvailable**
       compute/instruction/test_account_query.py::test_ext_account_query_cold[fork_Amsterdam-blockchain_test-absent_accounts_True-opcode_BALANCE-benchmark-gas-value_60M]
       **err: error.SubTrieNotAvailable**
       compute/instruction/test_system.py::test_contract_calling_many_addresses[fork_Amsterdam-blockchain_test-access_warm_False-opcode_CALL-transfer_amount_0-benchmark-gas-value_60M]
       **err: error.SubTrieNotAvailable**
       compute/instruction/test_system.py::test_contract_calling_many_addresses[fork_Amsterdam-blockchain_test-access_warm_False-opcode_CALLCODE-transfer_amount_0-benchmark-gas-value_60M]
       **err: error.SubTrieNotAvailable**
       compute/instruction/test_system.py::test_contract_calling_many_addresses[fork_Amsterdam-blockchain_test-access_warm_False-opcode_CALLCODE-transfer_amount_1-benchmark-gas-value_60M]
       **err: error.InvalidAncestors**
       compute/instruction/test_block_context.py::test_blockhash[fork_Amsterdam-blockchain_test-block_1-benchmark-gas-value_60M]
        **err: error.InvalidAncestors**
       compute/instruction/test_block_context.py::test_blockhash[fork_Amsterdam-blockchain_test-random-benchmark-gas-value_60M]```

**omerfirmak** 18:44
```
       **err: error.InvalidAncestors**                                                                                      tests/benchmark/compute/instruction/test_block_context.py::test_blockhash[fork_Amsterdam-blockchain_test-block_1-benchmark-gas-value_60M]
       **err: error.InvalidAncestors**                                                                                      tests/benchmark/compute/instruction/test_block_context.py::test_blockhash[fork_Amsterdam-blockchain_test-random-benchmark-gas-value_60M]
```

**omerfirmak** 18:49
looks like geth emits ancestor header chain in the wrong order


### 2026-06-22

**jsign** 00:52
Uhm, interesting. AFAIK, this shouldn't happen since we recently fixed this in `master`. But I would have to double check if this was included in `glamsterdam-5` branch...
Thanks for the feedback -- I'll look around more on the geth side next week and re-fill if fixed smth and re-share here for you to check again. Thanks!

**0xrubo** 15:53
<@774033563732541451> with the new zisk v1.0.0-alpha, we pass all these tests! are the number of these blocks is gonna grow all the time?

**omerfirmak** 16:04
<@912415191067676693> just the double check, are you able to pass all EEST benchmarks with 60M gas or the devnet-5 blocks that are published on R2?

**0xrubo** 16:06
yeah, from 56370 to 82749. that's all, i beleive

**omerfirmak** 16:07
Got it. This is the benchmarks thread, that is why I was confused.

**omerfirmak** 16:08
were you able to run the blocks from this thread? I would be interested to learn if you are seeing similar issues with witnesses or not.

**0xrubo** 16:09
damn, thanks for pointing out. so i'm the one confused 😄

**0xrubo** 16:09
i'll just put the link to this message in that thread

**jsign** 20:09
Found the problem to this -- was a mix of a patch required before/after I did this https://github.com/ethereum/go-ethereum/pull/35009.
I'll refill only with this fix and I'll share again the .tar.zst. We should only see at least the `InvalidAncestors` mismatches gone.

I'll share the link here again when ready.

Reg the `SubTrieNotAvailable` error ones -- I'll try to see them more carefully using the specs with low gas-limits to see if I can catch the reason. If I can't reproduce with low gas limits I might ask you to add more logs in your client and maybe we can focus on a single test of those. But let's go in steps.

**omerfirmak** 20:16
Any other guests that can run these and quickly tell if they are having issues with the witness as well?

**jsign** 20:27
Maybe <@912415191067676693> -- although the witnesses for benchmarks should be way more simple than all the tests that you guys ran, so higher chance is a geth situation but yeah can't be sure yet.

**jsign** 20:27
<@126385519469789184> new link of benchs https://drive.google.com/file/d/1KIRg-REzqMEi0hvdj4pDBZmLkZgRgb93/view?usp=sharing (hopefully ancestor mismatches gone)

**jsign** 21:14
Uhm, have a theory of this being indeed a Geth problem. I'll make the fix I think might fix it and re-share another filling as "experimetnal" (separate from above link) so you can double check if the SubTrieNotAvailable errors are gone too.

**jsign** 21:25
Omer, if you want to give it a shot https://drive.google.com/file/d/1lgQ-CYRXnAM2FJM0FlpISMDdVRsPSPM_/view?usp=sharing
So this filling has the ancestor fix _plus_ this other experimental hypotesis of the problem fixed to see if the other things gets better.

You can try each in steps or simply try this latest one only and see how it goes.


### 2026-06-23

**omerfirmak** 07:13
Nice, all green now. What was the fix?

**jsign** 11:23
There was a situation that if the account didn't exist, it didn't go through the prefetcher which is what geth uses to build up the witness. Can share the PR when I try to upstream this to geth, but not sure will be this week (special day today in the ef... :( )


### 2026-06-29

**jsign** 18:12
https://github.com/ethereum/go-ethereum/pull/35256 -- opening when ci is green


## Thread: Sharing some new stuff that I think


### 2026-06-17

**jsign** 19:18
The idea of sharing this is mainly that any EL team with guest program can also use the R2 bucket to run their guest programs in any shape/form they want too to test "real blocks" stuff.

**jsign** 19:18
All this is pretty new so might be a bit unstable sometimes, but for now should be good to go and use. Please ping here if something feels odd. If the underlying devnet is unstable, then obviously might impact this "service".

**jsign** 19:20
Ofc next steps is not only running the Python specs on these glamsterdam blocks but any other guest program in emulation mode or even in EF proving cluster -- but taking things in the right step order. But you don't have to wait for that and can simply use the dataset in any way you want.

**omerfirmak** 19:52
this is perfect! something I have been meaning to see if it was possible but never had the time.

**omerfirmak** 19:53
I will repurpose the CI script for zevm if you dont mind:)

**jsign** 19:54
Sure! Feel free to re-use anything that you want.


### 2026-06-18

**omerfirmak** 15:08
I haven't dug deep into this. But zevm thinks witness doesn't include history contract storage.

```omerfirmak@Omers-MacBook-Pro ~/zevm (ci-devnet-blocks) [SIGINT]> ./.github/fetch_batches.sh
Fetching batch index...
  skip (exists): 57000-57009.tar.zst
  skip (exists): 57010-57019.tar.zst
  skip (exists): 57020-57029.tar.zst
  skip (exists): 57030-57039.tar.zst
  skip (exists): 57040-57049.tar.zst
  skip (exists): 57050-57059.tar.zst
  skip (exists): 57060-57069.tar.zst
  skip (exists): 57070-57079.tar.zst
  skip (exists): 57080-57089.tar.zst
  skip (exists): 57090-57099.tar.zst

chainId = 7095321190 — building native guest...

--- 57000-57009.tar.zst
  block 57000: FAIL -- InvalidWitness: storage slot 0x1ea7 for account 0xf90827f1c53a10cb7a02335b175320002935
  block 57001: FAIL -- InvalidWitness: storage slot 0x1ea8 for account 0xf90827f1c53a10cb7a02335b175320002935
  block 57002: FAIL -- InvalidWitness: storage slot 0x1ea9 for account 0xf90827f1c53a10cb7a02335b175320002935
  block 57003: FAIL -- InvalidWitness: storage slot 0x1eaa for account 0xf90827f1c53a10cb7a02335b175320002935
  block 57004: FAIL -- InvalidWitness: storage slot 0x1eab for account 0xf90827f1c53a10cb7a02335b175320002935```

**jsign** 15:33
> But zevm thinks witness doesn't include history contract storage.
I would have to double check, but I think this would be expected considering that system contract writes previous block hash... and compared to any other storage slot write, it doesn't need to do a read since system contract doesn't have to charge for gas (thus know previous value of storage slot)?

**jsign** 15:34
Is zevm passing all the existing v0.4.1 tests?

**omerfirmak** 15:34
Is there any chance devnet is running a non-standard history storage contract?

**omerfirmak** 15:34
The slot BAL says the parent hash should be written to is different than what zevm is writing to.

**omerfirmak** 15:35
yes

**jsign** 15:35
Shoudn't from my perspective. Also if these artifacts are passing the specs stateless block run, if that was the case, it should fail the block validation too

**jsign** 15:35
So we might discover something interesting here

**omerfirmak** 15:36
I am bypassing the contract code and writing directly to the contract's storage. I will try to go thru the contract code and see if it fixes it.

**jsign** 15:37
Cool -- let me know after you dig a bit more, and if you conclude zevm is doing the right thing, I can try debugging that 57000-57009.tar.zst more carefully with the spec and see if there is anything weird.

**omerfirmak** 15:38
the error is pretty much the same for all blocks, so there is something obviously wrong 😄 Shouldn't be hard to track.

**omerfirmak** 15:38
Will let you know.

**omerfirmak** 15:44
🤦‍♂️ found it, my eip2935 window constant was wrong.

**jsign** 15:53
Nice! This is awesome -- we got value (bug found in zevm) from this new devnet runs in guest programs pretty fast.

**jsign** 15:53
I think we still have to think why this wasn't surfaced by normal EEST tests

**omerfirmak** 15:53
Ah yeah, I think this devnet work is really valuable.

**omerfirmak** 15:54
probably because EEST tests never create chains longer than 8191 blocks.

**jsign** 15:55
but 2935 isn't about 8191 but 256

**jsign** 15:55
and I think this case was covered, unless i'm not understanding which was the bug on your side and how could have affected it

**omerfirmak** 15:55
from eip 

Set the storage value at block.number-1 % HISTORY_SERVE_WINDOW to be calldata[0:32].

**omerfirmak** 15:56
HISTORY_SERVE_WINDOW is 8191

**omerfirmak** 15:56
my constant was 8192

**jsign** 15:56
Ah, I see. Yeah, okay that makes sense.

**jsign** 15:56
Def EEST can't do this long chain of 8k ish blocks without blowing up python impl.

**jsign** 15:56
Even the 257 case I remember was challenging to fill

**jsign** 15:57
Something feels odd here since this is then a blindspot even for normal stateful-ELs, no?

**jsign** 15:57
Some other existing non-8025 should be covering this

**jsign** 15:57
Maybe was simply decided it wasn't possible to cover this

**omerfirmak** 15:58
maybe. but I am surprised python spec can't even do 8k empty blocks.

**omerfirmak** 15:58
that is all it needs to do to cover this.

**omerfirmak** 15:59
btw, do you mind reminding me what EL spec release glamsterdam-devnet-5 corresponds to?

**omerfirmak** 16:00
I am getting 46 legitimate failures out of 100 blocks, I want to make sure I'm on the correct spec version before digging into them.

**jsign** 16:02
In the zkevm releases like https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1 at the top I always put the "base branch" that I use, so in this case is (bal@v7.2.0)

**omerfirmak** 16:03
Got it, thanks. I was wondering it devnet-5 was still on an older spec.

**jsign** 16:06
So this is the filling of [these two tests](https://github.com/ethereum/execution-specs/blob/02c6c2510916e470f2c1e5191589212ca75d4948/tests/amsterdam/eip8025_optional_proofs/test_witness_headers.py#L353-L360) in parallel. So takes ~20s apparently to do the 256(+1) chain of blocks. So ~8k might be 10min filling only that test which prob won't be acceptable although doable.
[attachment: message.txt]

**jsign** 16:07
I guess is also true that if you ever try any EL in a devnet/mainnet, your bug would be immediately observable (which is what actually happened)

**omerfirmak** 16:08
yeap, exactly. probably why people never bothered covering it in EEST

**jsign** 16:09
Was your bug also triggering a state root mismatch, no?

**jsign** 16:10
Since having the wrong modulo means writing to the wrong storage slot; so I'm still not sure I got why you identified this via the witness rather than state root mismatch.

**jsign** 16:11
Is this because the devnet block did some old read of a 2935 entry? And this isn't really coming from the pre-txs execution injection of prev header blockhash into 2935?

**omerfirmak** 16:12
hmm, probably because writing to a different tree leaf requires different nodes to be included in the witness.

**omerfirmak** 16:12
so state root couldn't even be calculated with this bug

**omerfirmak** 16:13
from state root calculation pov, writes are the same as reads, no?

**omerfirmak** 16:13
only during EVM execution you get to omit the read.

**omerfirmak** 16:16
oh, wait I see what happened.

**omerfirmak** 16:19
During state root calculation, I use BAL to figure out dirty storage locations. I read the latest value of a slot that BAL thinks is dirty from state and write that value to the trie. If that slot was never written to, that read fallsthru to witness, instead of being served by the in-memory dirty state.

**omerfirmak** 16:19
and witness doesn't include that value, because it doesn't need to.

**jsign** 16:20
Nice, makes sense!

**omerfirmak** 18:44
figured out the other issue. https://github.com/omerfirmak/zevm/pull/34/changes/343d289b0d5765a37d66a53c7e126529d9f3c28e
I dont know who to ping but this case could be added to EEST.

devnet verification is green now https://github.com/omerfirmak/zevm/actions/runs/27781439381/job/82206963741?pr=34 will run it on an interval

**0xrubo** 20:16
<@774033563732541451> we already caught and fixed a few bugs after integrating these tests into our ci. so great job!

**jsign** 21:45
I think i had an intuition of the bug form your signle line there. IIUC is a very obscure one.
From my intuition created a test that I think triggers what you fixed. Shared attached. 

Do you mind trying that fixture with and without that https://github.com/omerfirmak/zevm/pull/34/changes/343d289b0d5765a37d66a53c7e126529d9f3c28e fix on your client and see if this is the right?

If this worked I can explain better and upstream the test to `forks/amsterdam` or talk with someone from STEEL.
[attachment: message.txt]


### 2026-06-19

**omerfirmak** 06:14
yeap, this test fails (error.MismatchedGasUsed) without the fix and from the test description it seems you understood it exactly right.

**jsign** 13:35
Great to hear! I'll explain this more in detail to STEEL guys and eventually share here the PR with the test I created just for completeness.

**jsign** 14:00
Already msged STEEL guys about this, here's the new test https://github.com/ethereum/execution-specs/pull/3029 (the one shared as filled above)

**omerfirmak** 14:58
Perfect, thanks!


### 2026-06-22

**omerfirmak** 08:25
found another gap in EEST thanks to the scheduled devnet5 runner. https://github.com/omerfirmak/zevm/pull/37

**omerfirmak** 08:26
a really similar error to the previous one on my part 😄

**omerfirmak** 08:42
https://github.com/ethereum/execution-specs/pull/3032

**jsign** 11:42
Nice to hear! Also cool you created the test. :)

**0xrubo** 16:11
<@774033563732541451> i mixed up threads, [this](https://discord.com/channels/595666850260713488/1517623278397685940/1518645008440496290) should be here 🙂

**jsign** 17:11
It should go up yeah, but unfort the Ethrex+Prysm combo gets stuck in the devnet once in a while 😅  I guess some consequences of being in an unstable devnet.
ONce in a while i've to sync from scratch if I see things stuck.

**jsign** 17:11
Which should i prob do now :/

**jsign** 17:11
But yeah, the expectation this dataset is growing at the same pace as the devnet is progressing

**0xrubo** 17:13
at some point we won't be able to run them all on github

**jsign** 17:13
You could keep the last checked one and run them in batches until catched up right?

**jsign** 17:14
So not always run everything yeah, or partition, or similar

**jsign** 17:14
seems like something solvable 😅

**jsign** 17:14
All this is heavily parallelizable to run blocks

**0xrubo** 17:24
i run them in parallel, but at some point it won't be enough. but yeah, it's indeed solvable. anyway, it found quite a few bugs in both nethermind and zisk (now fixed)

**jsign** 17:27
At some point whenever `glamsterdam-devnet-6` is launched, this als will have some implications of a new test-zkevm@... release thus prob guest program adjustments.
So maybe we'll have two R2 buckets for a while of glamsterdam-5 and 6 for a while and at some point nuke the 5 one, no? Since that history might not be useful for that long

**jsign** 17:28
So maybe overengineering the CI doesn't make much sense -- lmk your thoughts <@912415191067676693> (i'm just thinking out loud)

**0xrubo** 17:38
i agree

**jsign** 19:45
<@912415191067676693> fixed the nodes in the devnet, there're like 200 more batches already and hopefully keeps growing. (just fyi)


### 2026-07-13

**0xrubo** 19:26
<@774033563732541451> will be something for devnet6 or are we done?

**jsign** 19:28
Ah no, on wednesday i think is planned toh ave `glamsterdam-devnet-7` which i think is expected to be the last one for glamsterdam

**jsign** 19:29
https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.6.2 is the latest release i made today -- all v0.6.x series is for  this `glamsterdam-devnet-7` that is about to be launched

**jsign** 19:29
(Yeah, tests-zkevm@v0.A.x` A is shifted a bit with the number of the devnet it targets 😅  maybe that's confusing)

**0xrubo** 19:31
gotcha, thanks

**jsign** 21:12
<@912415191067676693>, did a quick check and dry run locally of nethermind `glamsterdam-devnet-7` and see this messages `13 Jul 21:09:09 | Error response handling JsonRpc Id:2 Method:engine_newPayloadWithWitnessV5 | Code: -32601 Message: the method engine_newPayloadWithWitnessV5 does not exist/is not available `

Maybe this is still expected reg the branch readiness, just flagging if helps to check something unknown.


### 2026-07-14

**0xrubo** 18:59
it's under `engine_newPayloadWithWitness` but i believe we should support v5. cc <@277500722655002624>

**jsign** 19:01
Yep, must be named `engine_newPayloadWithWitnessV5` for working in Hive.
And ideally also support `engine_newPayloadWithWitnessV4` (Osaka) to be able to run the cross-fork boundary cases if possible.

**__flcl** 19:12
We did not add version postfixes, seems reasonable to have em, let us add it soon. Just need to be sure no one already consumes `engine_newPayloadWithWitness`


### 2026-07-30

**jsign** 18:26
<@277500722655002624> just checking if there was any progress on this? :)

**__flcl** 18:31
Gm! Yep, should ping you back, sorry. We have both now for the previous fork too: https://github.com/NethermindEth/nethermind/blob/master/src/Nethermind/Nethermind.Merge.Plugin/IEngineRpcModule.Amsterdam.cs#L33

**jsign** 18:33
ah nice. is this available in the `glamsterdam-devnet-7` branch too? or only master?

**__flcl** 18:34
Yep, in devnet 7,8,master

**jsign** 18:50
I'll check some things locally and report back!

**jsign** 19:13
<@277500722655002624>, found some problems! But I think would be easy to fix -- let me summarize in a doc to share.
TL;DR: the returned field is called `executionWitness` but should be named `witness`, and the content should be RLP-encoded.

**jsign** 19:13
If you want an LLM report: https://gist.github.com/jsign/f70ad3d2e720981947689289f0c25da1 😄

**jsign** 19:16
If useful here are in theory what should mean for code changes https://github.com/NethermindEth/nethermind/compare/master...jsign:jsign-witness-fixx?expand=1

**__flcl** 19:35
Thank you, nice findings! Let me fix it tomorrow


### 2026-08-04

**jsign** 18:23
<@277500722655002624> checking in here if there are any news!

**__flcl** 20:16
PR is almost ready, hope to get final review tomorrow


### 2026-08-05

**__flcl** 11:37
Merged, 3 rlp items inside. Geth still has 4, got complaints about that from ai. But I guess we move with 3

**jsign** 17:00
Thank you! Prob worth waiting to run this in upcoming `glamsterdam-devnet-8` branch no?

**jsign** 17:01
Or can be cherry picked into `glamsterdam-devnet-7` branch?

**__flcl** 17:14
Yep, it's now in both devnets


### 2026-08-06

**jsign** 15:09
<@277500722655002624> <@912415191067676693> <@628018527470616606> happy to say that now `glamsterdam-devnet-7` works for executionWitness construction runs!
Now Nethermind included in the dashboard https://eth-act.github.io/eest-execution-witness-dashboard/#/group/tests-zkevm%20v0.6.2

**omerfirmak** 15:25
wow, full stateless test suite running in a couple of mins? When I ran it on github actions a while back, it took more than an hour. https://github.com/omerfirmak/zevm/actions/workflows/zisk-ziskemu-tests.yml

**0xrubo** 15:29
thanks! what to do to be included in zkevm-benchmark-workload/stateless-validator too?


## Thread: Stateless + DA sampling


### 2026-02-05

**kevaundray** 14:52
Yeah exactly, though for mandatory proofs, the thinking is that these zk attesters will also be FOCIL includers -- For includers, a mempool would be required to accept transactions. This would mean that getBlobsVx would be usable.

Noting that for a stateless node to have a functioning mempool, they need to be able to check whether a transaction is valid via a mechanism like VOPs

**kevaundray** 14:52
CC <@725415098331430932> for visibility and comments

**soispoke** 15:24
so for blobs, I think there is a very possible in which propagation only happens on the CL anyways (async blob post coming soonTM)

**soispoke** 15:24
for regular txns, yes I think the easier solution is to have partially stateless nodes that keep just enough state to determine whether txns are valid or not (VOPS)

**barnabasbusa** 18:33
What’s the reason that stateless clients can’t have a full fledged mempool and blob pool?

**manunlp** 19:02
https://eips.ethereum.org/EIPS/eip-8025

> Optional execution proofs allow beacon nodes to verify the validity of the execution payload within a beacon block **without running an execution layer client**.

No execution layer client, no mempool/blobpool

**barnabasbusa** 19:02
right, that statement is still true

**barnabasbusa** 19:03
But you can have new stateless clients that do nothing but mempool traffic and store everything in ram, no perm storage

**barnabasbusa** 19:03
you could even add mempool logic into CLs

**manunlp** 19:05
I wanted to highlight the fact that, if we decide, right now, to run only a CL and no EL at all, then the CL won't benefit from ⁨`engine_getBlobsVx`⁩.
For sure, there is plenty of things that we can do

**kevaundray** 19:06
For the mempool, they need a way to validate that the transaction that to be added to the mempool is valid which would be what VOPS enables


## Thread: Stateless tx pool management with STARKS


### 2026-05-09

**taulepton_** 18:13
I wanted to raise this proposal from Vitalik about STARK-based transaction pool management. I think this could be leveraged by stateless clients to maintain a tx pool for FOCIL IL proposers. https://ethresear.ch/t/recursive-stark-based-bandwidth-efficient-mempool/23838


## Thread: Update EIP-8025_ add a prover-supplied h...


### 2026-09-02

**jsign** 17:51
Thanks for raising this point! Sharing also some other discussion thread where comments are being made [here](https://github.com/eth-act/zkevm-standards/issues/41)


## Thread: Validator Proof Resigning


### 2026-04-20

**taulepton_** 10:05
Hi, I have done a writeup of the open questions around validator proof resigning. I hope this captures the essence of the problem/solutions and gives us a basis for discussion. cc: <@592004585506340885> <@845691100072509460> <@795439202732867594> <@427491045308235776> 

https://hackmd.io/@frisitano/HkCzVt-a-x


### 2026-04-21

**taulepton_** 07:45
<@845691100072509460> do you have any feedback on this?

**taulepton_** 07:47
I’m thinking that if the validator resigning is contentious then maybe I remove it from the current open PR and open an issue for us to consider it in more detail when we can get additional eyes and feedback on it. What do you think?

**jih2nn** 11:51
Hi! I think resigning is an overkill to the problem. Here is my two cents:

A malicious node that DoS'ing the network with invalid proofs needs to change its peer ID. This may make the node loose some timely particiaption rewards. From my understanding, the goal of attack is making a victim miss its attestation. However, a victim would verify max one invalid proof per a malicious validator (or a few more, depending on client's scoring algorithm), and also have the EL. A victim may or may not miss their attestation, depending on their design; Once their EL agrees with a payload, they can submit attestation while verifying proofs in a separate thread (haven't checked if this is how clients are implemented though.)

Even if an attack succeeds, at the worst case, the network will miss some attestations. Given that optional proof validators are expected to be a small set and every attack doesn't always lead to a missing attestation, it doesn't look like a severe threat.

Additionally, an invalid proof might come from an honest validator due to some bugs. Getting blacklisted because of 3rd party's bug doesn't seem like an ideal.

Lastly, what concerns me is actually the bandwidth consumption of proofs, rather than proof verifications. Correct me if I'm wrong, but assuming 5 provers and 300KB proof size, it will consume 1.5MB, which is approximately 11.4 blobs. On top of this, resigning will strictly increase the bandwidth.

To sum up, I think we can go with p2p scoring. We can run this attack in devnets and see how severe this attack scenario is. In the meantime, having a proper analysis on the network bandwidth would also be very nice.

**jih2nn** 11:52
I agree, this will make the progress faster!

**taulepton_** 11:58
`A malicious node that DoS'ing the network with invalid proofs needs to change its peer ID. This may make the node loose some timely particiaption rewards.` 

Is this strictly true? Is a peer ID tied to a specific validator key? I was of the understanding that peer ID's and validator keys are orthogonal. You could have a single validator operating as many peer ID's as they desire. This is the foundation of my concern, if we only ban at the peer level there is no cost to operate an attack as peer ID's are free to attain.

`On top of this, resigning will strictly increase the bandwidth.` 

Could you clarify this? I was of the opinion that resigning places no additional bandwidth on the network. When you receive a signed proof you replace the signature with your own before you gossip to remaining peers who have not seen that proof.

`To sum up, I think we can go with p2p scoring. We can run this attack in devnets and see how severe this attack scenario is.` 

This sounds reasonable to me. I will remove the resigning logic from the PR but would encourage that we continue the discussion.

**jih2nn** 12:31
Regarding your attack, I'm just not convinced if this attack is that easy to perform theoretically and practically. I suspect there are some DoS protections (either in the protocol, libp2p or client implementation) that an attacker has to neutralize beyond just running multiple peer IDs. I'm still not convinced that the complexity of the resigning mechanism is justified.

> On top of this, resigning will strictly increase the bandwidth. 

Ah, it is a replacement. I agree, it doesn't increase the bandwidth.

**jih2nn** 12:38
Wait, doesn't a node receive a resigned proof that they already have processed? Like, although they won't process it, they will still download it. I think this depends on libp2p implementation.

**taulepton_** 12:38
>  I'm still not convinced that the complexity of the resigning mechanism is justified.

That's a reasonable position I'm also uncertain.

> I suspect there are some DoS protections (either in the protocol, libp2p or client implementation) that an attacker has to neutralize beyond just running multiple peer IDs. 

I think there are likely to be some IP based protections so a potential attacker would probably need many IP's as well as peer ID's.

**taulepton_** 12:40
I think it likely depends on the libp2p implementation. Specifically how the messageID is derived.

**taulepton_** 12:40
For this to work (without increasing bandwidth) you would need the messageID to NOT be sensitive to the signature and only be sensitive to the proof data.

**jih2nn** 13:01
Yes, I think we would need an analysis on the feasibility of the attack for deeper discussion. Claude told me this and that but I wouldn't formulate my opinion without verifying it.

**jih2nn** 13:03
It is hash over the message, including the signature. I really don't think we want to make an exception on the definition though.

**taulepton_** 13:04
Yeah would be better if we don't need to

**taulepton_** 13:04
What are the main open questions you have regarding feasibility?

**jih2nn** 13:52
Long story short, a firmed thumbs up from a p2p expert. I think this is the best way to put it.

**taulepton_** 14:17
Yep I agree with this. Let’s wait for feedback. I will remove from the open PR for now.


### 2026-04-22

**jtraglia** 17:31
Thanks again for the doc <@402080271563751435> 🙏 my opinion is pretty similar to Jihoon's. I'm still not convinced that such an attack (partition via selective gossip) is practical. In my opinion, it's only an issue _because_ of the validator blacklisting. So if we drop both resigning & the blacklist I suspect things will be okay. It doesn't feel worth it to develop a relatively complex mitigation to (1) something that might not actually be an issue and (2) definitely will not be an issue with mandatory proofs. But if we test this in a somewhat large devnet and it's shown to be an issue, my opinions will change.

> Is a peer ID tied to a specific validator key?

Your understanding is correct. You could theoretically host multiple beacon nodes connected to a single validator. But for an attacker to repeatedly connect to a victim and send them bad proofs which waste their time, they would need to operate a lot of nodes. They would need to be like 25% of the victims peers at any given time; 25 malicious peers; 25 bad proofs per slot; ~10MiB to download and ~5 seconds to verify. And since the victim would immediately reject/unpeer them, the victim will look for new peers which may or may not be run by the attacker. The network of proof validating nodes needs to be large enough that it's impractical for an attacker to perform such an attack. If there are 1000 proof validating nodes, each node has a peer limit of 100, an attacker would need to host 333 nodes in parallel with no peering limits to make up 25% of the average nodes peers.

> Yep I agree with this. Let’s wait for feedback. I will remove from the open PR for now.

Sounds good. I agree that we shouldn't let this stall progress in other areas.

**taulepton_** 18:14
I've taken note to consider how we can test this on a devnet. Until evidence shows otherwise we will proceed without the resigning. Your explanation adds clarity, thanks for that.


## Thread: Weak-subjectivity sync & recursive


### 2026-06-03

**taulepton_** 22:05
I have been exploring how weak-subjectivity sync will work in the absence of an EL to attain full security with max efficiency. I have put together a write-up https://frisitano.github.io/slides/writeups/weak-subjectivity-checkpoint-proof-sync.html and opened a draft PR here https://github.com/ethereum/consensus-specs/pull/5332. This proposes introducing a recursive proof layer atop execution proofs to provide CL <-> EL binding and weak-subjectivity anchoring. 

I would like to understand how other people reason about this - any feedback appreciated. Tagging a few individuals for feedback (no rush) <@427491045308235776> <@774033563732541451> <@845691100072509460> <@531934490826768418>


### 2026-06-04

**taulepton_** 12:50
cc <@792404665068158998> this is similar in nature to EIP8237 which I believe you ar equite familiar with - if you have any feedback that would be great 🙂


## Thread: Zilkworm execution witness checks


### 2026-03-27

**kevaundray** 11:12
<@976542403269910539> can continue here!

**somnergy** 11:13
Thanks <@427491045308235776> I will put my thoughts here soon

**somnergy** 11:17
Basically four things
- Does anybody even fully check it inside zkVM?
- The pre-check would be very expensive
- Pre-check is a stronger guarantee from state_root_a -> state_root_a_plus_1
- A bad witness can also come with a bad block header (incorrect root), so is it worth it? Since post check wont match good blocks. A world with malicious block builders + malicious witness generators and a well-crafted transaction that can take advantage of the "skip validating read-only" would suffer.

More analysis is needed on all 4 of these points

**kevaundray** 11:37
- Yes, checking that the state being read is correct is needed. I’m not aware of any guest programs that do not check this.

- Yes, you need to check MPT proofs for account and storage reads 

- Yep, this is what we are proving, ie that there is a correct state transition without any state

-  Not sure I understand, when any type of node (whether stateful or stateless) validates a block, they need to have a source of truth. A new block with mpt proofs is checked against this source of truth. This is usually just the block hash and state root of the previous block

**jsign** 11:49
To extend more on the logic behind the necessity of the guest program validating the execution witness.

If this does not happen, a block builder can easily create a proof that 95% attestations levels. Indirectly, zkCL attestors are just trusting the block builder.

In a reality with single slot finality it basically means a wrong block can be finalized. In 3SF, just means if the next 2 blocks are from the same block builder or colluded ones, then wrong blocks can be easily finalized.

**somnergy** 16:16
Inherent assumption being block builders are proving?

I do agree with the premise of stronger security, but forcing block builders to be provers isn't something given (this is related and unrelated)

**jsign** 16:22
There is no assumption here. If the prover is the builder or not, still holds what I mentioned that whoever is proving is still having the liberty to make 95% of attestations in an invalid block

**somnergy** 16:24
From Telegram chat with <@427491045308235776> 


> For completeness you can view it being done partially in rsp here (didn't want to grep go through their code to check where the other part is done): https://github.com/succinctlabs/rsp/blob/6275f932bafb26486a08cb67d8b1f124fabcf708/crates/mpt/src/execution_witness.rs#L85
> 
> and for reth: https://github.com/paradigmxyz/stateless/blob/ed189a51931e8589102f3139d48fdbb3bbe4c1f7/crates/tries/src/zeth.rs#L126
I cannot see validate_storage_tries being called from the guest program, from these URL alone. Again the point wasn't if there is a code that validates this somewhere, i need to know if this is being done in the ELF today. It's not hard to find or make code for this

**somnergy** 16:28
I don't understand: what's attestation rate got to do with anything here? Whether one person is wrong or 95% of people are wrong, it's still wrong.

My argument isn't against the fact that this can be done, but the fact that if prover is malicious it might as well feed an incorrect state-root, not just incorrect witness - the guest has no way to know the previous root belongs to block N of actual Ethereum chain.

Now if you convince the network of an incorrect previous root somehow, as you seem powerful enough to do quite a bit more than that, checking the witness won't help

**jsign** 16:31
> My argument isn't against the fact that this can be done, but the fact that if prover is malicious it might as well feed an incorrect state-root, not just incorrect witness - the guest has no way to know the previous root belongs to block N of actual Ethereum chain.
The previous block was proven, so the proposed block can't invent the parent state root

**somnergy** 16:36
- Expensive: Now pre and post check being expensive: We need to find a way to do this separately, outside of zkVM, the current keccak is astronomical.
For zilkworm itself, we need some design changes to appropriately handle issues related to possible state spoofing. We pre-index to plain-state, we may need to re-think the way EVM is executed and so, just using the trie or witness directly to do all of pre-check, post-check, execution is not a good solution from performance standpoint.
- My arguments in favour of not including pre-check is that most of the nodes would still be full nodes and provers relying on full nodes (with actual full MPT validation). So, a good MPT root can never be reached at with a bad ExecutionWitness no matter what. Your argument is that a bad state root for the current block can be popularized enough and in a world without full nodes will pass as well. Does not mean I am saying you are wrong, I am asking if you understand what i am saying.

**somnergy** 16:38
So the CL has record of all past state roots?

**jsign** 16:47
For this point of discussion, it doesn't require to have all past state roots. The CL receives a new beacon block which build the chain on top of a previous becon block that was already validated. 
The proposed block has an execution paylaod `parent_hash` that links the "state of the world" to that parent block -- a block builder can't in a block proposal modify the claim of the parent block about this fact.

**jsign** 16:48
The proof of the proposed block only has the assumption that the parent block is correct. So, the "state of the world" before this proposed block is executed is out of control of the block builder/prover if adversary.

**jsign** 16:50
To try to forge the pre-state `state_root`, this implies the proposed block would have a different `parent_hash`... thus that block doesn't build on top of the expected previous one (prob that theoretical parent' doesn't even exist since was invented out of thin air)

**jsign** 16:55
> My arguments in favour of not including pre-check is that most of the nodes would still be full nodes...
I don't think this is the goal of doing block proving. The goal is that you can rely on a proof for checking an EL block validity without having to run a EL full node.

**jsign** 16:56
If you still have to run a full EL node, then the proof might help only to "offload" the computational part of the block execution, but then you'll have to still check the execution witness out of the proof thus accesing a big database and prob be bottlenecked by it.

**somnergy** 17:15
Yeah one can't rely on that beyond a single transition. And that transition might be a fork so there may be several competing proofs for a single block.

**somnergy** 17:19
But correctness overall takes priority, so better to check the witness than to not. This is a stronger and more complete guarantee of the transition.

Also the possibility to arrive at 2 different state roots with the same parent block is a flaw.

I am mostly not convinced of other points mentioned in the thread in this regard.

**jsign** 17:22
> Also the possibility to arrive at 2 different state roots with the same parent block is a flaw.
This is the main argument :), all the rest are just touching on consequences of that bad situation that not checking the execution witness would lead to.

**jsign** 17:24
<@976542403269910539>, you might be interested in looking at some analysis I did some weeks ago reg the cost of the guest program for Ethrex and Reth. https://hackmd.io/@jsign/eth-zisk-air-cost-reth-ethrex
From there you can check the pre-state and post-state root cost relative to the whole proving block cost. (Working now in updating this for latest Zisk v0.16.1 and a newer libssz lib)

**somnergy** 17:32
Numbers are looking a little fishy to me but that may just be completely unrelated to zilkworm. (not that i have dived deeper into reth) Thanks for sharing

**somnergy** 17:33
Keccak and memory might be dirt cheap on Zisk, only explanantion

**jsign** 17:34
These are using Zisk keccak precompile

**jsign** 17:36
And in Zisk v0.16.0 the keccak precompile looks like it got even faster -- I'll share the new HackMD doc as soon as I can finish with the runs.

**somnergy** 17:40
Anywho, with keccak and memory as expensive as it is in SP1 Hypercube, it will take time to re-design Zilkworm (again) to do the whole thing with small footprint increase. For now, no pre-validation, only post-validation.

**jsign** 17:42
What do you mean by "redesign"? Shouldn't do pre-state validation be extra logic you should add to the codebase?

**kevaundray** 18:07
The check is being done, there are different ways to do it but it’s definitely being done.

Even if rsp was not doing it, it doesn’t mean that zilkworm should not do it (rsp is not even a client that will be shipped on mainnet)

**kevaundray** 18:08
See the reth codepath for where it is definitely being done

**kevaundray** 18:10
Yeah this is just extra logic that checks the state being read it correct by validating merkle proofs

**kevaundray** 18:12
Seems <@425274498732916736> was looking into this already here https://discord.com/channels/595666850260713488/1481587270367842396/1481633301021065317

**somnergy** 18:36
Okay you guys are mixing different things

**somnergy** 18:45
I am not so sure reth's checking, i can see it's deriving. I may challenge this if I cared, as you mentioned.

For zilkworm, if you read above, under an assumption of a bad post-state root being a real problem, it becomes necessary to include pre-check. This can only be alleviated if the proof consumer had a way to not be affected by this problem.

The fact that a proof consumer may think the post-root is an authority and not just a verification this becomes a problem for sure. It is a stricter guarantee and not a necessary one, i can see you don't see that yet, or maybe you do. It matters not as I mention here again, and previously.

If A -> B is the correct transition with correct execution witness it will be that with zilkworm too. A -> B with invalid witness is an impossibility (of course). 

But,

The post state root with a bad withness would be B' instead of B. Now if there are nodes on the network that would definitely penalize for this behaviour to both provers and verifiers, it becomes not a problem. 

But i have moved on from that aspect. For zilkworm this check would have to be included.

**somnergy** 18:48
The problem highlighted here is about incomplete or wrong ExecutionWitness leading to state read misses or incorrect reads leading to problems on a valid block with an honest state root + receipts root. It's a problem for the node that is generating the ExecutionWitness. This problem would still exist with pre-check, again, you may see that or maybe you can't. 

Both need to be fixed, pre-check is unrelated but important, fixing this is unrelated but important as well.

**somnergy** 18:51
Okay the designers and authors reserve the right to re-design their software as needs change. Re-design here is referring to the re-design of handling the input data and further processing, details of which shouldn't matter to the consumer (that includes you, here).

Now there are different ways to handle a problem and I am trying to find an optimal way that's secure but doesn't perform much worse. How to implement it is up to me.

Now when you throw more complexity, naturally a re-design may not neutralize all performance regressions, but one must try.

Of course all problems have naiive solutions as well.

**jsign** 19:18
To be clear, it was just a question. You're free to do whatever you prefer in your codebase -- just trying to dig deeper if worth sharing any of my experience by reading other guest programs. :)


### 2026-03-30

**somnergy** 09:49
<@427491045308235776> <@774033563732541451> Just to be clear here though, if it seems like I am pushing back to not pre-validate witness, i am not. This is just a discussion not an argument. 

We are focussing on the best performance with complete correctness. My focus is solving this witness spoofing issue without losing too much ground. Do let me know if it felt otherwise 🙂


### 2026-03-31

**somnergy** 11:40
Formally summarizing that here
https://hackmd.io/@somnergy/witness-trie-validation-zilkworm

**jsign** 12:38
Cool! Left some questions/comments, but makes sense to me. It will be nice to see what you come up with to include these checks and how much changes your proving performance.

**somnergy** 13:29
Only comment that would invite further discussions is plain keys being part of the witness (very much in favour, and not to drop it). Having plain keys gives much greater flexibility and dropping it gives no benefit

**somnergy** 13:30
Of course Geth might not be able to produce plain keys, but that shouldn't be a reason to drop it (i wasn't a part of that discussion)

**jsign** 13:34
The reason why we didn't include the pre-state keys was because it wasn't used today in any guest program for witness verification. So I think the reasoning was unless we have a clear signal that pre-state keys help in some meaningful way (mainly proving performance), it is better to have a more minimal witness.

**jsign** 13:35
Since note that adding more inputs means indirectly the guest program should also check those. If guest programs assume the provided pre-state keys are always valid, tehre might be other potential soundness bugs or similar -- so should be considered more carefully. e.g. which effects would have an incomplete list of prekeys, or other accessing something that does not match with what's provided as MPT nodes ,etc. So requires a lot of other tests cases to create

**jsign** 13:36
Reg Geth, I think they could create them without problem. IIRC, these pre-state keys will be observed during block execution as the witness is being created, so is not related to any potential limitation of ELs not having MPT preimages.

**somnergy** 13:40
It is used in Zilkworm

**somnergy** 13:42
There might be potential bugs everywhere for that matter. There is no test today that even validates basic MPT validation, so, clearly a long way to go and the pre-keys are the easiest to verify and that alone gives an advantage, to know the accounts beforehand.

**somnergy** 13:42
This is good

**somnergy** 13:44
We may decide to go for a certain design in which we no longer use pre-keys directly. As of today i see no reason to drop it. Witness is already pretty big and dropping pre-keys won't make an order of magnitude difference just a fraction. But as of today, we rely on pre-keys. Reth and Erigon (upcoming) both provide it, and we consume it

**somnergy** 13:46
Again, it may not be apparent what and why these discussions if we just look at what one guest program. So, it's better to not unilaterally take decisions on the spec. Further the doc above should clarify where I am coming from if it is read fully

**jsign** 13:48
Right, but the source wasn't (and isn't?) available at that point so was impossible to know  if someone was relying on it. Just got to know now that's the case in your doc. :) 
In any case, the main argument shouldn't be if someone uses it but more like if it is properly justified from first principles for something concrete like increase proving time performance or similar.

**jsign** 13:50
I think any potential bug should be properly covered in tests. Just opened a PR yesterday to start covering for invalid MPT witnesses reg the provided MPT nodes. https://github.com/ethereum/execution-specs/pull/2589  PR description mentions more cases that should be covered IMHO.

There are other tests reg execution witness proper construction, and invalid witness reg `headers` and `bytecodes` [here](https://github.com/ethereum/execution-specs/tree/projects/zkevm/tests/amsterdam/eip8025_optional_proofs).

And yeah, it was (and is) a lot of work... but I think this is necessary to have robust guest programs. If not we might have easy ways for have liveness failures (intentional or unintentional)

**somnergy** 13:50
The source that consumes the witness has been available since like October or something. SP1 Hypercube was recently open-sourced.

You just said nobody uses it, i am clarifying that is not true.

Justification: Performance.

**jsign** 13:52
For the spec writing, we didn't base on any guest program. We thought about things from first principles. And I don't think we have any unilateral approach... we have been sharing progress of all this work for months in the breakout calls and in this channel for getting feedback. We are more than happy for people to help us evolving the specs and tests. That's the main reason why we're chatting now :)

**jsign** 13:53
> Justification: Performance.
Do you know how much performance you gain from having and not having these pre-state keys, assuming they are properly checked and not assumed to be correct?
I think that would be a good first data point to start reconsidering this. Would also be nice to get the thoughts of more ELs around this, since if that's the case probably can help everybody

**somnergy** 13:56
I don't have the numbers, probably like 10-15%
But yeah, there are many schemes to handle it. ELs don't make guest programs tho.

**jsign** 13:57
Ethrex and Reth are both working on guest programs

**jsign** 13:57
Besu is working on them too but they're starting from scratch one in Zig.

**somnergy** 13:57
Ethrex is very new

**somnergy** 13:57
Far off

**somnergy** 13:59
Idk if they are even formally part of the ELs group mentioned, i am not really much into politics of that. Just saying it's very easy to dump a naiive program and claim things and it takes much pain to optimize to the next level

**somnergy** 14:05
As of today, busting some myths:
- the fastest running guest program does use pre-keys
- Performance is crucial, more so going forward for higher gas limits
- Zilkworm source code is available. And we are focusing on improving it even more and it only very recently got a formal push
- Designs do need to change and the authors are responsible not others, so re-design is inevitable
- Pre-keys are very straightforward to verify, shouldn't have attacks there outside of the ordinary

It's not an indication of how things will be next month, just saying those are facts of today, as I see it, from my experience and may not apply to Ethrex or Reth and that's irrelevant.

**kevaundray** 21:59
Reth and ethrex don’t use pre-keys — if you are implying that zilkworm is the fastest running guest program, then this is not true because you are not doing all of the checks.

If you can provide benchmarks for adding in the pre-keys(with the other missing checks) then we can use data to infer whether we should add them in

**kevaundray** 22:02
Unless you have verified the code from the other client, this is just an unnecessary  and baseless statement. Let’s be respectful to those building on Ethereum; the ethrex team has done quite a lot of optimizations to increase the performance of their guest

**kevaundray** 22:04
What is this 10-15% number based on?

**somnergy** 22:11
Firstly, no offence to any team as has been highlighted in this message, if you are reading this. I am inspired by Ethrex and Lambdaclass and their recent contributions to Ethereum.

<@427491045308235776> 's clarification is a mere interpretation and not my intended hit at Ethrex or any team. It was in response to an earlier statement.

This is a necessary clarification and not hit back at <@427491045308235776> either.

The negative statement about "naiive solution" was meant for "skipping" thoughtful analysis and blindly putting in an add-on code to zilkworm to do more checks.

**somnergy** 22:15
As the original message says, "I don't have the numbers" and 10-15% is a guesstimate. I think it's better to leave this there as the next steps, as mentioned in the article are quite clear. We'll see how that turns up

**kevaundray** 22:20
Makes sense and yep agreed, I think we can see what the numbers say and take it from there


## Thread: Zilkworm guest program integration


### 2026-08-26

**developeruche** 11:08
Hey <@976542403269910539>  want drop an update on the current state of `zilkworm-stateless`, the [zilkworm stateless](https://github.com/eth-act/zilkworm-stateless) guest program makes use of the [erigon's zilkworm] as a lib to handle it's state transition function. This guest program also adheres to this [spec](https://github.com/ethereum/execution-specs/tree/projects/zkevm) and it test pipeline guidelines. 

In light of the [guest handbook document](https://github.com/eth-act/zkevm-standards/blob/main/handbooks/guest-handbook.md) from the `zkevm-standard`, some changes had to be introduced to make `zilkworm stateless` guest program conforms to the "Guest program Rubric", here are the points this rubric hilghlight;
- [x] Must implement the EEST specs and [pass all tests](https://eth-act.github.io/eest-execution-witness-dashboard/#/group/tests-zkevm%20v0.6.2).
- [x] The ELF must comply with the defined [standards](https://github.com/eth-act/zkevm-standards/tree/main/standards).
- [x] The ELF and Verification Key must be released as a signed asset in the guest program public repository releases, generated by a public, fully open-source CI pipeline.
- [x] Regarding ELF generation:
  - Modified/Custom compiler: Formal verification (FV) requirements will apply to the compiled ELF (TBD by the EF FV project team).
  - No Compiler (e.g., raw assembly/manual bytecode): The raw ELF artefact will be subject to a higher degree of formal verification scrutiny (TBD by the EF FV project team).
- [ ] The repository license must be MIT + Apache 2.0: This is currently just Apache 2.0, a discussion with the authors of [erigon's zilkworm] needs to be held first to see how MIT could be included.
- [ ] The team maintaining the guest program must be considered _sustainable_. While this is hard to define precisely, preference is given to guest programs maintained by established execution-layer teams or credible working groups.

**developeruche** 11:08
Regarding the last highlight, the best solution in my opinion is to have it the way other client team do where the client team also maintain the guest program and published the ELF files for the various zkVMs. <@976542403269910539>  would Erigon consider a accepting a transfer of ownership of this guest program (it would be nice to note that this would be the first non-Rust based spec compliant guest program and it is important for guest program diversification).


### 2026-08-31

**somnergy** 06:21
I don't agree with the lack of tick against "The team maintaining the guest program must be considered sustainable". Erigontech (and associated people) have been maintaining Erigon and other core Ethereum software and EIPs for like 7 years now. I would consider that sufficient for this criterion. We are also confident in our sub-team within Erigontech to maintain Zilkworm for a long time.

**Regarding forks and tests support**

We wish to disburse support for standard formats and tests through our own repositories and not contribute to forks actively. However, we welcome forks and experiments. We support standard EESTs for a very long time in all supported architectures and zkVMs, more work on the way. For new formats, we will introduce support on a rolling basis as also informed earlier to <@774033563732541451> 

Zilkworm is stateless so, "zilkworm-stateless" is redundant. But it is still welcome as an experiment.

ELF files and artifacts will be published in future in more places too. Currently it's already in https://github.com/erigontech/zilkworm/releases

We are in no hurry to be tagged compliant or be published w.r.t zilkworm. We are focusing on quality, innovation and efficiency. We will make releases as soon as possible for the latest things.

**Regarding Licensing**

We may reconsider the MIT licensing in future, but for now we will stick to Apache 2.0 on Zilkworm and associated repos. We are unable to commit on this in either direction internally or externally because of market uncertainty.

Further, code like this is extremely vulnerable to bugs and exploits, so it is not recommended to park its future on untested hands and hope for the best. For that reason we are unable to endorse or evaluate third parties for this either.


### 2026-09-01

**jsign** 17:53
> I don't agree with the lack of tick against "The team maintaining the guest program must be considered sustainable". Erigontech (and associated people) have been maintaining Erigon and other core Ethereum software and EIPs for like 7 years now. I would consider that sufficient for this criterion. We are also confident in our sub-team within Erigontech to maintain Zilkworm for a long time.
Yep, I agree with <@976542403269910539>  the sustainability condition can be considered satisfied by Zilkworm given that is backed by the Erigon team. 👍 

> ELF files and artifacts will be published in future in more places too. Currently it's already in https://github.com/erigontech/zilkworm/releases
Nice. Are you currently working on potentially doing a release compliatn with tests-zkevm@v0.8.x? (mainly[ v0.8.0](https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.8.0) has bulk of spec changes, there is a newer v0.8.2 that has some extra stuff but doesn't change anything spec relevant). 
If this is possible, we could add Zilkworm in ere-guest via the [artifacts-registry.json](https://github.com/eth-act/ere-guests/blob/main/artifact-registry.json)... which I think would be awesome.
Would be easy to add, and include in all our testing and benchmarking pipelines. (But note we are only considering ELFs that expect input and output compliant with tests-zkevm@v0.8.x).

> We may reconsider the MIT licensing in future, but for now we will stick to Apache 2.0 on Zilkworm and associated repos.
Do you think might be a big lift for Zilkworm to also include MIT? 
Etherex, Reth, and Zesu are MIT+Apache2.0, and Nethermind is doing some work trying to switch to the dual license... so would be ideal if Zilkworm wasn't an exception.

**somnergy** 18:30
> Nice. Are you currently working on potentially doing a release compliatn with tests-zkevm@v0.8.x? 
Yes, currently we are working on direct compatibility as well as adapted input bytes for our flat-state scheme. Both would be released soon. We are treating it as a priority this month. (You must already know that we have worked on a flat-witness scheme yet to be released)

> Do you think might be a big lift for Zilkworm to also include MIT?
I guess I haven't dived into it yet. I think Zilkworm has potential beyond just the guest program down the line for Ethereum proofs, hence the added burden for the right call.

**jsign** 18:36
Thanks <@976542403269910539>! Please keep me updated on those two fronts whenever you have any updates 🙏

**developeruche** 18:54
Do you have numbers for the flat-state scheme already? do you mind sharing 🙂 🙏

**developeruche** 18:55
Just so we on the same page... in conclusion, Zilkworm main repo would in the future publish it ELF to `ere-guest` and it input format would be spec comp (SSZ - this could be optionally presented to allow other input format Zilkworm is experimenting), this would in turn make `zilkworm-stateless` redundant and no reason for a repo transfer anymore.

**somnergy** 18:56
I don't yet, we re-designed the state for flat witness scheme, and now I am working on optimizing a version that would run off of statelessInputBytes ssz without relying on any superpowers. But the latter must be optimized as much as possible too, for fair game.

**developeruche** 18:58
Alright... would be looking out for this

**somnergy** 18:58
Thank you for being patient so far


## Thread: Zilkworm with 2 GPUs


### 2026-04-15

**kevaundray** 14:42
<@976542403269910539> trying to get more information re zilkworm on 2 GPUs -- for the average case is it around 12 seconds?

**kevaundray** 14:43
Also does it include MPT verification?

**somnergy** 15:00
Right now around 10 seconds (another 15% improvement yet to go live). I am trying to hunt the worst blocks and i think bad ones around 15-20s

**somnergy** 15:01
Yes, it includes MPT verification

**kevaundray** 15:03
Ah nice, this is for amsterdam and the code passes spec tests?

**kevaundray** 15:03
I'm also guessing that with sp1, the numbers are a lot higher?

**somnergy** 15:04
This doesn't have Amsterdam merged yet, but we can probably cook it up. There's a ton of 32-bit optimization paths, so Amsterdam on Airbender would take some extra time.

**somnergy** 15:05
SP1's proving time is higher, probably in the neighbourhood of 40-45 seconds on single GPU, so probably 20s on 2 5090s

**kevaundray** 15:05
Ah airbender has different security parameters (I always forget this)

**somnergy** 15:06
We'll have a version with 100-bit soon and a WIP 128-bit security equivalent versions from Airbender team, I am told

**kevaundray** 15:07
Ah I see, I think for fairness(closer to endgame) the 128-bit version is what we would compare against with a smaller proof size (currently its about 1MB)

**kevaundray** 15:07
ZisK I believe is the only one that actually has the correct security level and proof size right now, others have varying levels, but most hover around 100

**somnergy** 15:12
Zilkworm-ZisK would collapse ethproofs into a singularity

**somnergy** 15:15
It will take some time, much of this has been long-term WIPs and we'll take up ZisK when we clear out our plates, including massive code reviews pending against the existing Airbender integration work.
It'll be easy to deliver Hypercube with Amsterdam, followed by Airbender with Amsterdam and then Zisk

**kevaundray** 15:24
I think the main thing is having the guest program working with amsterdam for native execution and passing tests, because the integration work can be done by multiple people

**somnergy** 15:32
Yeah, i think a vanilla version can be made available too (without optimizations or precompiles), it will work and pass tests. Amsterdam is underway, we'll have it soonish


## Thread: Zkboost in Kurtosis


### 2026-02-05

**barnabasbusa** 12:03
4GPU empty slot takes 12s?

**barnabasbusa** 12:03
that seems wrong?

**barnabasbusa** 12:03
is there a way we could adjust the security of the proofs?

**barnabasbusa** 12:03
Ideally I should be able to submit an empty proof with low security in under a sec with a gpu

**barnabasbusa** 12:03
sorry not sure why I just saw this

**barnabasbusa** 12:04
<@466102668138512394> mind jumping into a quick call with me ? I wanna understand the full stack. Ethereum package doesn't support docker compose, we would need to add all the services separate.

**barnabasbusa** 12:04
also feel free to open the pr

**barnabasbusa** 12:04
looks like I haven't seen the pr because it wasn't opened lol

**barnabasbusa** 12:05
also is there a difference between `han0110/lighthouse/lighthouse:latest-optional-proofs` and `ethpandaops/lighthouse:eth-act-optional-proofs` ? Ideally the eth-act lighthouse should be kept updating

**barnabasbusa** 12:06
I'd personally be happy with a single proof at this point, no need to complicate things with 3 optional proofs

**han0110** 12:15
yeah sure happy to jump into a call

**han0110** 12:17
I remember it takes 5-6s to prove a empty block, unfortunately it seems not easy to adjust the security to make the proving much faster (many info are baked into the recurison circuit), that's why I also bring back the mock proof in `zkboost` 🥲

**barnabasbusa** 12:19
https://eu.meet.ethereum.org/zkboost

**han0110** 13:46
Hey <@402080271563751435>, I'm wondering whether https://github.com/eth-act/lighthouse/tree/feat/eip8025 is ready for use, if not I'd like to ask for review on the PR https://github.com/eth-act/lighthouse/pull/13 base on the old `optional-proofs` branch, which fixes the chain stuck issue and publish the image to ghcr, so we could integrate it temporarily into `ethereum-packages` without using my own fork.

**taulepton_** 13:48
Hey <@466102668138512394>, no `eip8025` branch is not ready. Sure I'll provide review on your PR.

**taulepton_** 13:49
Do you need a review of the CI workflow or just the node logic?

**han0110** 13:58
Thanks 🙏  Just the node logic will be good, the CI update just changes the registry to publish image to

**barnabasbusa** 14:17
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/21714596045/job/62626919270 image build for ere

**barnabasbusa** 14:18
will see if its working fine

**taulepton_** 14:22
Approved. I think it's fine to merge to unblock integration testing, but I can see why the chain stalls if proofs are not timely. This should hopefully be resolved by `feat/eip8025` branch.

**barnabasbusa** 15:32
btw this ere image is 5GB

**barnabasbusa** 15:32
lmao

**barnabasbusa** 15:32
but I guess thats a known "issue"

**barnabasbusa** 15:32
nvidia cuda itself is pretty massive

**barnabasbusa** 15:33
https://hub.docker.com/r/ethpandaops/ere-server-zisk/tags

**barnabasbusa** 15:33
we have the images here btw

**barnabasbusa** 15:33
gonna be building for each commit to ther ere repo

**barnabasbusa** 15:33
<@466102668138512394> can you pls rerun with this image and validate that it is still working for you?

**han0110** 16:01
Sure will try it and let you know


### 2026-02-06

**han0110** 08:23
I tried this and found that the zisk server fails to start (from nvidia-smi I can see it can access the gpu but soon it panics without error message), but using a local built image it works as usual, will dig a bit to see what could be the reason.

Also another thing is actually 1 gpu can do the 4-5 seconds empty block proving, I was confused with the 4 gpus number (will do the test again and report back).

**barnabasbusa** 09:33
ah 4-5 s empty block sounds awesome

**barnabasbusa** 09:33
that first image is super full yolo, we can probably modify the build process

**barnabasbusa** 09:33
I'll try to build locally as well and see if i can repro the issue

**han0110** 09:44
I use the script in https://github.com/ethpandaops/eth-client-docker-image-builder/blob/master/ere-server-zisk/build.sh to build locally and it works for me, still trying to figure out why the one published doesn't work

**han0110** 10:00
note that the first proof of the `ere-server-zisk` would  take much longer due to lazy setup, it'd be configurable in next release to make the server is ready to be used after spinned up, so the `depends_on` makes more sense

**barnabasbusa** 11:00
I think its fine if we don't get proofs for the first few blocks too

**barnabasbusa** 12:21
<@466102668138512394> did you pr make it in to the upstream lh image?

**barnabasbusa** 12:21
or should I keep using han0110/lighthouse for now ?

**barnabasbusa** 12:44
<@466102668138512394> is the idea to have a single ere_server image that could potentially run any type of programs, let that be ethrex zisk/ reth zisk / ziren/sp1 whatever else? Or the ere server will be zisk specific ?

**han0110** 13:13
Yeah now it’s available here https://github.com/eth-act/lighthouse/pkgs/container/lighthouse%2Flighthouse/673027856?tag=latest-optional-proofs

**han0110** 13:15
The ere-server is zkVM specific, each zkVM will need its own build, but they can prove any ELF

**barnabasbusa** 13:23
do i wanna handle one proof type per servie?

**barnabasbusa** 13:23
or all in one?

**barnabasbusa** 13:24
can you let me know how many ere server types do we expect?

**barnabasbusa** 13:25
and give me a list of them

**barnabasbusa** 13:31
which cuda runtime should we be using 13.x or 12.x ?

**barnabasbusa** 14:05
Could you push your locally built image somewhere?

**barnabasbusa** 14:05
I'd like to test with taht

**barnabasbusa** 14:05
my locally built image keeps crashing with some goldilocks issues

**barnabasbusa** 14:15
`Root cause: The NTT kernel br_ntt_batch_steps_blocks_par likely has an illegal device memory access on Blackwell GPUs that corrupts the CUDA context. The binary was compiled from han0110/zisk fork (patch/v0.15.0) using pil2-proofman commit 78497c5 with -arch sm_120`

**barnabasbusa** 14:16
wonder if my compilation of the ere container was messed up

**han0110** 14:24
pushing it now, it'd take sometime since it's huge

**han0110** 14:25
hmm didn't observe this, are you running local built image with 50 series GPU?

**barnabasbusa** 14:25
yes, running a 5090

**barnabasbusa** 14:25
trying to fully integrate ere into ethereum package

**barnabasbusa** 14:25
almost there now

**han0110** 14:27
pushed here `docker.io/han0110/ere-server-zisk:master`, I'm also running on 5090 (with driver version `580.105.08`), hope it works for you (but we still need to figure out why your local built doesn't work)

**barnabasbusa** 14:29
oh im using a newer driver locally

**barnabasbusa** 14:29
not sure if that matters?

**barnabasbusa** 14:29
im on a 590.x

**barnabasbusa** 14:30
`| NVIDIA-SMI 590.48.01              Driver Version: 590.48.01      CUDA Version: 13.1     |`

**han0110** 14:30
ah could be, let me check if that matters..

**barnabasbusa** 14:31
downgrading such drivers might be a pain lmao

**barnabasbusa** 14:45
Same crash - context is destroyed (709) at ntt_goldilocks.cu:443. The han0110/ere-server-zisk:master image uses the same cargo-zisk-cuda binary with the same pil2-proofman NTT kernel, so the same Blackwell sm_120 bug hits.

**barnabasbusa** 14:45
This confirms it's not a build issue with your local image - both images use the same underlying cargo-zisk-cuda with pil2-proofman's NTT kernel that doesn't work on RTX 5090 (Blackwell). The bug is in the pil2-proofman CUDA code itself, not in how the image is built.

**barnabasbusa** 14:46
0xPolygonHermez/pil2-proofman or the han0110/zisk fork's pil2-proofman dependency. This is a Blackwell architecture compatibility issue in the NTT goldilocks CUDA kernel

**han0110** 14:47
hmm so it's purely driver version issue? the code somehow works for older version but fails (not valid) for newer?

**han0110** 14:52
I'll try to upgrade driver on my side to see if I can reproduce, if so I think we'd need to add some more warning on the readme about this...

(ZisK's repo installs cuda 12.1 by default https://github.com/0xPolygonHermez/zisk/blob/v0.15.0/tools/test-env/install_deps.sh#L90, but in Ere we are using 12.9, not sure if this matters)

**han0110** 15:24
Ere currently supports 10 zkVM, list can be seen here https://github.com/eth-act/ere?tab=readme-ov-file#supported-zkvms. The `ere-server-{zkvm}` without GPU support is already published here https://github.com/orgs/eth-act/packages?tab=packages&q=ere-server.

The missing images are the ones with GPU support, currently we have 4 zkVMs: Airbender, OpenVM, RISC0, ZisK, that requires local build for GPU support, I'll make a PR to also publish images for them (with `-cuda-{compute_cap}` suffix) and see if they work, so hopefully everything can be hosts under `eth-act/{repo}/{image}` that might make things simpler

**han0110** 15:51
ah I saw you are updating the `num_proofs` to `1` https://github.com/ethpandaops/ethereum-package/pull/1307/changes/b88fd9c33feeb7e51a000acd911d2bb0419c9751#diff-7abe749a9e381d0b246919965d4b5539ddb04f295ba469d29c7f4939e28d94f3R31, the config doesn't take effect yet.. currently the `lighthouse@optional-proofs` has a fixed `min_proofs_required: 2`.

I think we can keep one mocking proof there and use real GPU proving for the other.

**barnabasbusa** 16:08
oh i didn't know that lol

**barnabasbusa** 16:08
ok


### 2026-02-09

**barnabasbusa** 12:05
can you let me know which driver version you have?

**han0110** 12:59
```
| NVIDIA-SMI 580.105.08             Driver Version: 580.105.08     CUDA Version: 13.0     |
```

**han0110** 13:01
A note on faster proving by decreasing security bits (in order to make testing proving infra more easily):

We can configure/rebuild the prover/circuit to have faster prover by
- Reduce FRI blowup factor - This makes proving in generally faster, but most zkVMs they already have base proofs configured to have smallest blowup factor
- Reduce FRI number of queries - This only makes base proofs size smaller (which makes aggregation proofs faster)

With the modification, the aggregation proofs could probably become much faster (tried with OpenVM which is easiest to configure and it's much faster), but proving base proofs still takes a big portion of the whole proving time (tested on SP1, OpenVM, ZisK and all of their base proofs take >50%)

It seems for now using mock proof or mock guest program are the only way for testing proving infra without GPU (if with 1 GPU we'd need to use tiny/empty block).

**han0110** 16:06
I tried to upgrade to the same driver version as yours `590.48.01`, I found that I can run the image I pushed last week, but still can't run  `ethpandaops/ere-server-zisk:master`, it stuck at `... >>> REGISTERING_WITNESS` then timeout, I think this might be a non GPU issue.

**barnabasbusa** 16:19
ok i’ll experiment with the docker compose tomorrow and try to figure out what the bugs are thanks for double checking


### 2026-02-14

**han0110** 14:21
btw I found that after upgrading the driver version from to `590.48.01`, the performance drops a lot (same image empty block proving from 5secs to 10secs), I downgraded to `580.126.16` and it performs good as before.


### 2026-02-17

**barnabasbusa** 10:22
can you check cuda 13.1?

**han0110** 12:09
you mean update the docker image to use cuda toolkit 13.1?

**han0110** 14:38
13.1 works fine as well, tho upgrading it would require everyone to also upgrade their driver I think

**han0110** 14:39
Just to clarify, when you see the error `context is destroyed (709) at ntt_goldilocks.cu:443.`, did it keep happening or it can recover after some time? Because sometimes I also see this kind of error, but the retry mechanism somehow bring the prover back

**barnabasbusa** 14:40
oh

**barnabasbusa** 14:40
i dont have retry mechanism

**barnabasbusa** 14:40
If it crashes with that it kills my container and it dies

**barnabasbusa** 14:40
kurtosis doesn't like crashes like these

**han0110** 14:41
hmm but the retrying loop I meant should happen in the `ere-server`, so the container shouldn't exit immediately, if it exits it means the retrying reaches the maximum attempts (3 times)

**han0110** 14:58
pushed to `han0110/ere-server-zisk:e7ed714-cuda` built with `nvidia/cuda:13.1.1-{devel,runtime}-ubuntu24.04`

**barnabasbusa** 16:29
[attachment: Screenshot_2026-02-17_at_17.29.15.png]

**barnabasbusa** 16:29
pretty much right away i'm getting the same issue :/

**han0110** 16:30
ah wait, could you wait a bit more and see if it retries and succeeds?

**barnabasbusa** 16:30
sure can

**barnabasbusa** 16:30
but Usually it just dies here for me

**barnabasbusa** 16:31
wonder if you would have the same bug ?

**barnabasbusa** 16:31
can you try to run it also on your system?

**barnabasbusa** 16:31
checkout your pr , pull the latest and run `kurtosis run . --args-file .github/tests/ews.yaml --image-download always`

**barnabasbusa** 16:31
and just monitor your ere server docker logs

**barnabasbusa** 16:32
I'm sorry I haven't had too much time to dive in deeper in debugging this this week either

**barnabasbusa** 16:32
Been super busy with other stuff, and i'm ooo for the rest of the week.

**barnabasbusa** 16:32
I'll try to really focus on getting something working next week tho

**han0110** 16:32
I was also bothered by this issue for a long time as well, this happens but sometimes it doesn't, but it can always retry and spin up the server in the end

**barnabasbusa** 16:33
yeah the retry logic doesn't exist in kurtosis

**barnabasbusa** 16:33
so I'd prefer to have this goldilocks bug ironed out lol

**barnabasbusa** 16:33
adding a restart logic sounds hacky

**barnabasbusa** 16:33
ah wait it did restart lol

**han0110** 16:33
ahh the retry I mean here is built-in in ere-server, if you run the container longer enough you should see some timeout and retrying message

**barnabasbusa** 16:33
[attachment: Screenshot_2026-02-17_at_17.33.52.png]

**barnabasbusa** 16:34
sounds like some stuff is still a bit borked

**barnabasbusa** 16:34
it can also be of course something on the ethereum-package's side

**barnabasbusa** 16:35
```
2026-02-17T16:34:51.243702Z ERROR ere_zisk::zkvm::server: Failed to shutdown ZisK server: Error: Error executing ProveClient command

Caused by:
    Failed to connect to server: Connection refused (os error 111)

2026-02-17T16:34:51.243707Z ERROR ere_zisk::zkvm::server: Shutdown server child process and asm services manually...
```

**barnabasbusa** 16:35
any idea on this?

**han0110** 16:37
hmm looks like it's the mem lock size issue, does ethereum-package supports setting some extra docker flags like `--shm-size 32G --ulimit memlock=-1:-1`?

btw the successful retry would look like this:
[attachment: image.png]

**han0110** 16:40
I'd try to fix the zisk cuda issue soon (restarting is a bit annoying), will let you know when it's done

**barnabasbusa** 16:40
i'll add those docker flags

**barnabasbusa** 16:40
will default to have those added

**barnabasbusa** 16:45
shm size is not supported :/

**barnabasbusa** 16:45
can leave teh ulimit memlock tho

**barnabasbusa** 16:45
and added extra args

**barnabasbusa** 16:45
I'll have to figure out how to get the shm working

**barnabasbusa** 16:46
maybe we can set the shm size in the docker.json

**barnabasbusa** 16:50
no luck :/

**barnabasbusa** 16:50
even with docker.json setting the shm size to 32G

**han0110** 17:06
just tried setting the `/etc/docker/daemon.json` with `"default-shm-size": "32G"` works for me, a bit hacky tho


### 2026-02-19

**barnabasbusa** 15:35
hm that’s what i tried too lol

**barnabasbusa** 15:35
At least that’s what i think i tried maybe forgot to restart my docker engine to take in affect

**barnabasbusa** 15:35
will test further early next week


### 2026-02-24

**han0110** 07:22
As discussed last time, Ere now also publishes the `ere-server-{zkvm}` image with CUDA enabled:

- For Airbender, OpenVM, Risc0, SP1 they can be ran on arch `sm_{89,90,120}` (L40, RTX 40 series or RTX 50 series or RTX PRO 6000)
- For ZisK it only support single arch per build, and the published one is built for `sm_120` (RTX 50 series or RTX PRO 6000)
- Other zkVM don't support GPU yet

The image with CUDA enabled will have suffix `-cuda` like `ghcr.io/eth-act/ere/ere-server-zisk:0.3.0-cuda`


### 2026-02-27

**barnabasbusa** 10:26
I think the initial crash might be because of cuda version 12.9 instead of 13.1. BUt not 100%

**barnabasbusa** 10:27
anyways, looks like i also now got it to work 😄

**barnabasbusa** 10:27
Gonna be testing full mev + block building + slow tx spamming with it now too

**barnabasbusa** 10:35
```
2026-02-27T10:34:55.481504Z  INFO --- PROVE SUMMARY ------------------------
2026-02-27T10:34:55.481505Z  INFO       Proof ID: a45c3edf6a237d041c05250d214cecdbccf981d75b3f4d5e53bad655037fd7e3
2026-02-27T10:34:55.481506Z  INFO     ► Statistics
2026-02-27T10:34:55.481507Z  INFO       time: 5.103595885 seconds, steps: 1441349
```

**barnabasbusa** 10:35
is this real proof or dummy proof?

**barnabasbusa** 10:38
is there a way to skip blocks ?

**barnabasbusa** 10:38
e.g if it takes more than 10s to create the proof, just skip it and go to the next one?

**barnabasbusa** 11:24
Hey, a few logging improvement requests for the ERE server:

  1. Add slot number + block hash to logs
  Currently there's no way to correlate which slot/block the ERE server is proving. The EWS logs have slot=93 block_hash=0x7e26...59c6 but the ERE
  server just shows a proof ID with no slot context. It would be really helpful to include the slot number and block hash in the PROVE SUMMARY and
  Received 'Prove' request log lines.

  2. Remove redundant "waiting for requests" log spam
  After every proof, there are 2-3 duplicate lines like:
  INFO ZisK Server waiting for requests on port 7878 for ELF '/root/.zisk/cache/a86a...cddd.elf'
  These flood the logs and make it hard to follow actual proof progress. One line on startup is fine, but repeating it after every proof (and between
   proofs) is noisy.

  3. Align proof ID with the EWS/zkboost proof_gen_id
  Right now it's impossible to correlate proofs across services. ERE logs:
  Proof ID: e666eaca33260488d68ebc1b0d233be57c26635b183ae82ee049db691ffd0173
  But EWS/zkboost use a UUID-based proof_gen_id for the same proof:
  proof_gen_id=e88ad92c-b860-4a61-a2a6-1bb00b133fa3
  Could the ERE server either log the proof_gen_id it receives from the request, or use a matching ID format so we can trace a proof end-to-end?

**barnabasbusa** 11:26
4. Basic proof dashboard on the ERE HTTP server (port 3000)

  It would be great to have a simple web UI served on the existing ERE HTTP port (3000) that shows:
- Current status (idle / proving)
- Proof currently being worked on (slot, block hash, time elapsed)
- History table of completed proofs (slot, block hash, proof time, status)
- Basic stats (total proofs, average proof time, uptime)

  Nothing fancy — just enough to get a quick overview of what the prover is doing without having to tail logs. Similar to how spamoor has a simple
  dashboard on its HTTP port.

**barnabasbusa** 11:28
5. execution_proofs endpoint returns 404 for valid blocks

  The /eth/v1/beacon/execution_proofs/{block_root} endpoint returns 404 even for blocks that have proofs submitted and available:

  curl -s https://bbusa-beast-lin.faun-cloud.ts.net/eth/v1/beacon/execution_proofs/0xd2ada3d7bf87bd6438f8804b585532205b55f50db73cab78cf245d8892cbce51

  {"code":404,"message":"NOT_FOUND: beacon block with root 0xd2ada3d7bf87bd6438f8804b585532205b55f50db73cab78cf245d8892cbce51","stacktraces":[]}

  EWS logs confirm the proof was submitted successfully for this block. Lighthouse is running with --activate-zkvm. Is the proof storage/lookup keyed
   differently than by block root?

**barnabasbusa** 11:29
cc <@466102668138512394> <@402080271563751435> <@427491045308235776>

**barnabasbusa** 11:30
cc <@808969530608451584> to get you in the loop if you are interested

**taulepton_** 11:37
I am working on a new lighthouse branch for optional proofs. I will be sure to add the logging information to support the ere logging you requested above.

**barnabasbusa** 11:50
can we also add some gradual logging if ere is working on a bigger block? I wanna know if something is happening or it’s stuck on a dead loop somewhere. Also if a block is too big to process it should just skip it and go on to the next one after like 10-12 sec

**taulepton_** 11:52
How do you expect the network to progress in that context? The zk-attester nodes would enter optimistic mode and stop attesting.

**taulepton_** 11:53
Chain validity requires that every block in the chain's ancestry is marked as valid.

**barnabasbusa** 11:54
Will zk provers have to prove every thing block from genesis ? and catch up to head?

**barnabasbusa** 11:54
I thought we can do proofs of independent blocks

**taulepton_** 11:54
No, from the current finalised to the head

**barnabasbusa** 11:55
if more than 12s just say it’s valid lol

**taulepton_** 11:55
It's not safe from a consensus perspective to only prove isolated blocks. You have no guarantees that the parent is valid.

**barnabasbusa** 11:55
hacky? yeah… but wouldn’t hold us back

**barnabasbusa** 11:55
Right but all of this is for optional proofs

**barnabasbusa** 11:55
I agree for mandatory proofs it’s a no go

**barnabasbusa** 11:55
But for now, let’s focus on the blocks we can prove, and not on the ones we can’t

**taulepton_** 11:55
Even for optional proofs being able to fool ~10% of the network is dangerous

**taulepton_** 11:56
Better that zk attesters abstain from attesting then attest to things they're not sure of

**barnabasbusa** 11:56
Yeah, but we are currently not in a state where we can prove 100% blocks

**barnabasbusa** 11:57
I’m saying that we might need to have some hacky stuff for interim

**barnabasbusa** 11:57
at least for local devnets and public devnets

**barnabasbusa** 11:57
not proposing that we would roll this to public testnets

**taulepton_** 11:58
right, yes in terms of practical integration tests / devnets I agree. Maybe we can just create dummy proofs in those circumstances?

**barnabasbusa** 11:59
sure

**taulepton_** 12:02
Once I've finished an initial implementation on Lighthouse, I'm thinking of moving over to support the decentralised proving efforts. I'm looking into Ray as an orchestration engine. Keen to hear your thoughts regarding Kurtosis integration <@412614104222531604> https://github.com/ray-project/ray

**barnabasbusa** 12:05
instead of ere?

**taulepton_** 12:05
Yes

**taulepton_** 12:05
I think ere doesn't have any decentralised proving capabilities?

**han0110** 12:07
Yes, the ere-server doesn’t support distributed proving, but some zkVMs support that (e.g. ZisK, SP1)

Also there is a mode for ere-server to forward the request to a distributed proving cluster with the same API, to make quick adaptation (but it adds latency, so ideally the EWS should just call the cluster)

**taulepton_** 12:10
Yeah, I'm thinking of using Ray to implement decentralised proving for a single-prover backend. If it's successful, then we can support other decentralised proving backends. I think Ray is a great orchestration engine and provides a good level of abstraction to support the different proving DAG's required for different provers. If Ray is superior to what prover teams currently use then maybe prover teams can maintain the ray DAG's in the future.

**taulepton_** 12:11
With Ray we can run multiple decentralised provers on the same cluster maximising resource utilisation.

**barnabasbusa** 12:15
ok let me know if you guys cooked something up

**barnabasbusa** 12:15
😄

**han0110** 12:19
Yeah this makes sense, for OpenVM I actually did the cluster from scratch (with AI help), I think it requires pretty deep integration with the SDK, tho the complexity would probably heavily depend on the protocol (e.g. ZisK has shared challenge across chunks IIRC).

**kevaundray** 12:19
<@466102668138512394> could we perhaps create issues for some of these in zkboost?

**kevaundray** 12:20
I think these are separate components no? logging for the CL and logging for the zkboost component?

**han0110** 12:22
Yes will reply and create issue when I get back to computer

**kevaundray** 12:23
Yep I think some exploration is needed before putting it behind the Ere as an abstraction

**taulepton_** 12:42
Can you elaborate on this please. What is it you did with OpenVM? Implemented your own decentralised proving cluster?

**han0110** 13:01
> Implemented your own decentralised proving cluster?
Yes, since OpenVM doesn't have public cluster framework yet, I did a quick attempt on that, the strategy: N prover each proves 1/N chunks and aggregate into single internal node of aggregation tree, then send back to coordinator and pick one of worker to aggregate all internal nodes into the final root proof.This is straightforward and only use the public API, because the chunks themselves don't depend on each other. 

(for ZisK the flow will be more complicated, all chunks need to be committed together and used to derived the shard challenge, and continue proving, so one extra round of workers syncing would be required)

**han0110** 13:11
It's real proof, this should be small block right?

> is there a way to skip blocks ? e.g if it takes more than 10s to create the proof, just skip it and go to the next one?
Currently no, ZisK doesn't support cancel a proving, but I'll try to find a way to do that.

**han0110** 13:39
1. Ere server is guest program agnostic currently, so it doesn't know the slot number of block hash, but it makes sense for the Ere server to print more info for tracing, I think a quick fix is to let the client attach some metadata and the server print that, opened [eth-act/ere#303](https://github.com/eth-act/ere/issues/303) for tracking
2. The current logs we see are mostly from ZisK's prover (including the `PROVE SUMMARY`). ZisK's logger will need some code change to disable, opened [eth-act/ere#301](https://github.com/eth-act/ere/issues/301) for tracking. For other `ere-server-{zkvm}` we can control by setting `RUST_LOG` like `RUST_LOG=info,openvm=error` to hide them.
3. If 1. is resolved (client request with metadata), i think we can log the `proof_gen_id` as in Ere server

**han0110** 13:40
Can this be done in EWS? Which has more context about the actual guest being proved.

**barnabasbusa** 13:42
sure don’t care where the webui lives as long as i can use something quick without needing to read log files

**barnabasbusa** 13:51
btw if we are already yeeting ere server in favor of the ray project then I'd suggest we don't include the ere pr in ethereum package

**han0110** 14:03
I'm not sure how eventually the prover would be deployed, but it makes sense to delay the integration before we figure that out. For now we can use docker compose like [this](https://github.com/eth-act/zkboost/blob/master/docker/example/testnet/docker-compose.yml) to do the e2e test

**barnabasbusa** 14:44
yeah I think so too

**barnabasbusa** 14:44
maybe we can take an extra week or two in figuring out what we actually want instead of rushing to an implementation 😄

**taulepton_** 16:21
Right, I see. This is very insightful. It would be great if we could discuss this further in the future, once we have an initial E2E solution between LH and zkboost using the updated HTTP-based API.


### 2026-03-13

**taulepton_** 17:31
Hey <@466102668138512394> wanted to check on the progress of the ssz encoded http server on zkboost?

**han0110** 23:51
Hey just finished the rework, there is a sample usage of zkboost client in https://github.com/eth-act/zkboost/blob/master/crates/mock-zkattestor/src/main.rs, let me know if it makes sense


### 2026-03-14

**taulepton_** 02:43
Perfect, thank you 🙏


### 2026-03-16

**barnabasbusa** 11:12
<@402080271563751435> <@466102668138512394> can I assist with anything ?

**taulepton_** 11:39
I need to integrate this new API into lighthouse, then I'll ping you for kurtosis integration <@412614104222531604>. Thanks for offering support 🙏

**barnabasbusa** 12:01
Ok please do ping me if you feel like you are waiting on me for whatever!

**barnabasbusa** 12:02
I'm mainly focused on epbs testing cycles now, so zk stuff is on the rear view mirror for me lol. Need a big ping when you need me to look at something actively

**taulepton_** 12:15
I'll be sure to make some noise when assistance is needed. Appreciate it!


### 2026-03-20

**taulepton_** 12:17
Hey <@412614104222531604> do you have a reference to a kurtosis config that integrates zkboost?

**barnabasbusa** 12:22
check the ere.yaml in the github/test directory

**taulepton_** 12:23
what repo would that be?


### 2026-03-21

**han0110** 16:37
I think you mean the `ews.yaml` in `ethereum-package`?

Actually that no longer works with the published latest zkboost image, since EWS and zkboost is reworked a bit, now we only need zkboost (and Ere) to be integrated, open a PR here to update the test case https://github.com/ethpandaops/ethereum-package/pull/1338.


### 2026-03-23

**barnabasbusa** 06:24
Oh yeah that’s what i meant thanks for the pr will review and try to merge it in today


### 2026-03-25

**taulepton_** 00:50
<@466102668138512394> does zkboost have any auth support?

**han0110** 01:27
currently no, do you think we should add the auth support like between CL and EL?

**taulepton_** 04:33
Possibly. I'm trying to think through how this could work in a multi-CL to one proof-node paradigm. I'm thinking that we could have multiple CL nodes subscribed to a single proof node. If they are all deployed on different hosts and different locations, then we'd probably need to expose the proof node publicly, and as such, we'd want some sort of auth in place (unless we implemented some sort of mesh networking vpn based solution, which is probably overkill). What do you think?

**han0110** 09:09
Yes that makes sense, an auth seems necessary if we need the node to have public access. Do you think the auth will be a pre-defined allowlist, or something that could change dynamically? If former I guess we could use the same HS256 of the engine API.

**taulepton_** 13:00
I would assume the set of active clients is dynamic, and each client would be assigned its own auth credentials. Does this work with HS256 of the engine API?

**han0110** 13:01
HS256 requires a shared secret IIUC, so we'd need a registration API I guess

**taulepton_** 18:26
Would the registration API would be operated by the admin or how do you see this working?

**taulepton_** 19:37
I'm wondering if public-facing is a bad design; maybe it would be easier to just delegate to the networking layer (e.g. the user configures a vpn or Tailscale).


### 2026-03-26

**han0110** 04:08
yeah that makes sense, I'd imagine using our own auth flow would make the onboarding UX pretty bad

**barnabasbusa** 12:10
I think this is a problem for 2-3 mo from now

**barnabasbusa** 12:10
I would really not complicate anything for this at this point


### 2026-03-27

**taulepton_** 17:11
<@412614104222531604> do you have a gpu prover configured to work with zkboost and kurtosis?

**barnabasbusa** 17:13
well, i couldn’t get it to work properly

**barnabasbusa** 17:13
but i do have a 5000 series card to test anything

**taulepton_** 17:14
what was the issue you encountered?

**barnabasbusa** 17:14
Tested like a month ago

**barnabasbusa** 17:14
I’m sure things have changed

**taulepton_** 17:14
Was it issues with the consensus client or zkboost?

**barnabasbusa** 17:15
need to take another look

**barnabasbusa** 17:15
it was a prover bug

**barnabasbusa** 17:15
afaik

**barnabasbusa** 17:15
I’m afk now, and it’s friday evening so unlikely i can get back to you anymore tonight

**taulepton_** 17:15
no problem appologies for disturbing you

**barnabasbusa** 17:15
is it ok if i retest things on monday and report if anything is still broken

**barnabasbusa** 17:16
btw you are also more than welcome to test with kurtosis

**taulepton_** 17:16
yes I've got it all running in kurtosis

**barnabasbusa** 17:16
https://github.com/ethpandaops/ethereum-package/pull/1307

**barnabasbusa** 17:16
nice

**taulepton_** 17:16
But I don't have a GPU so I'm just using zbkoost in mock mode

**barnabasbusa** 17:16
this was the pr we were working on

**barnabasbusa** 17:16
ah

**barnabasbusa** 17:17
can’t kev give you access to one ?

**taulepton_** 17:17
Right I've implemented my own kurtosis wrapper of ethereum package. I'll integrate into the PR above shortly.

**taulepton_** 17:17
I will ask

**barnabasbusa** 17:17
oh, yeah would be very good to upstream it!!

**taulepton_** 17:17
certainly

**barnabasbusa** 17:17
you don’t need to get it working with that pr if it’s too much diff

**barnabasbusa** 17:17
feel free to open a new one too

**taulepton_** 17:17
ok sure, sounds good. Thanks!


### 2026-03-28

**han0110** 09:40
The issue integrating Ere-ZisK is because zisk requires large shared memory and locked memory, but `kurtosis` doesn't support that yet. We upgraded ZisK a bit but this requirement is still needed, the workaround is to set the default value of the `dockerd` by:

```json
{
  "default-shm-size": "32G",
  "default-ulimits": {
    "memlock": {
      "Name": "memlock",
      "Hard": -1,
      "Soft": -1
    }
  }
}
```

For other zkVMs, they don't have such requirements, but they are slower than ZisK so probably harder to test with (need to set slot time longer).

Previously I'm starting the whole `zkboost` stack by separate `docker-compose.yml`, to integrate with devnet spin up by `kurtosis`. There is one example in https://github.com/eth-act/zkboost/blob/master/docker/example/testnet/docker-compose.yml, which runs `zkboost` with 2 ZisK prover (proves Ethrex and Reth) with 4 GPUs (I'll need to update the `README` there to make the scripts work again)

Do you think the docker compose way is good enough? Or should we try again to integrate Ere into `ethereum-package` so we can test zkboost with real prover?

**taulepton_** 10:15
I think we should bypass Kurtosis for now and get a working solution. We can then integrate with Kurtosis in the future.

**taulepton_** 10:16
Do you have access to a server with gpu <@466102668138512394>?

**han0110** 10:29
We have a rent server with gpus (mostly used for benchmark). <@774033563732541451> could I add Tau to the server (and the coordination channel)?

**taulepton_** 10:37
Can you access the zkboost docker compose network from the Kurtosis network with this configuration?

**han0110** 10:40
Ah right, now it’s CL sending the request, I didn’t try that yet, will try to figure that out

**jsign** 13:13
Of course. <@402080271563751435> feel free to share with me or Han your ssh pubkey and we can give you access to the machine.
I sometimes do some long runs of benchmarks (mostly related to how many EEST benchmark tests we have), but whenever you need to try something out, you can ping in the TG group channel we have for coord, and I can pause anything I'm running for you to use, and I can resume it later.

**taulepton_** 23:19
Perfect, thank you


### 2026-03-30

**han0110** 06:54
Updated https://github.com/eth-act/zkboost/tree/master/docker/example/testnet, now it deploys `zkboost` in the same docker network `kurtosis` creates, so zkboost API should be accessible via `http://zkboost:3000`

**taulepton_** 13:40
Quick question for my understanding. For each prover backend (zkvm+guest), you run an independent ere service, right? That's what ethrex-zisk and reth-zisk are in the docker compose. You then have zkboost-server which acts as the gateway in front of them?

**han0110** 13:42
Yes that's correct


### 2026-03-31

**taulepton_** 12:29
<@412614104222531604> I opened a small PR on the ethereum package [here](https://github.com/ethpandaops/ethereum-package/pull/1345). This provides a few small improvements to zkboost integration. Specifically:
- Add support for multiple zkboost instances in a single enclave
- Add config to specify EL for zkboost
- Integrate prometheus for zkboost

I'm hosting grafana dashboards [here](https://github.com/frisitano/lighthouse/tree/feat/kurtosis-grafana/scripts/local_testnet/kurtosis_zkboost/dashboards) so I can easily add them to grafana with 
```grafana_params:
  additional_dashboards:
    ...
```

I'm not sure if I should upstream them to ethereum package? They are a combination of lighthouse and zkboost dashboards.

**barnabasbusa** 12:30
feel free to create a new dir for the dashboards and if grafana is enabled load all them in

**barnabasbusa** 12:31
I'm happy to merge it in, I don't currently have the bandwidth to test all the zk stuff :/

**barnabasbusa** 12:31
looks like it doesn't affect anything else so I'm happy if you are happy 😄

**barnabasbusa** 12:31
were you able to test it out?

**taulepton_** 12:31
yep I've tested it, but let me upstream the dashboards before merge please.

**barnabasbusa** 12:32
sure thing

**taulepton_** 15:40
<@412614104222531604> I opened a [PR](https://github.com/kurtosis-tech/kurtosis/pull/3018) to support gpu workloads in kurtosis. If you have a moment it would be great to get a review. I introduced the 3 additional config params we need to support ere gpu backend [here](https://github.com/eth-act/zkboost/blob/84ee0715e8fc320a0cc0730d81514107a09bc0ff/docker/example/testnet/docker-compose.yml#L19-L48).

**taulepton_** 15:53
I'll run a test using the kurtosis engine from this PR on the GPU server to see if it works ok.


### 2026-04-02

**taulepton_** 12:44
Can we get this merged when possible, please <@412614104222531604> https://github.com/ethpandaops/ethereum-package/pull/1345. Is there anyone else that is picking up your management of ethereum-package / kurtosis repos whilst you're OOO? I'd rather not disturb you whilst you're OOO, maybe I can just work on forks for now.

**kevaundray** 13:03
cc <@199561711278227457> if Barnabus is away, for guidance

**barnabasbusa** 13:07
cc <@808969530608451584>

**taulepton_** 13:58
<@466102668138512394> it looks like the reth-zisk guest is returning a public input that does not match the expected public input and thats resulting in some verification issues downstream when proofs are gossiped. Do you do any internal consistency checking of the public input? 
I'm using:
- ghcr.io/eth-act/zkboost/zkboost-server:0.3.0
- ghcr.io/eth-act/ere/ere-server-zisk:0.6.1-cuda
- https://github.com/eth-act/ere-guests/releases/download/v0.7.0/stateless-validator-reth-zisk
[attachment: output.log]

**taulepton_** 13:59
cc: <@774033563732541451>

**jsign** 14:09
Uhm, yeah we have ~25 mainnet blocks integration tests in ere-guest CI, so that sounds wierd. Also, the calculation is pretty much [hash_tree_root of whatever is received as input](https://github.com/eth-act/ere-guests/blob/main/crates/stateless-validator-reth/src/guest.rs#L57). 
Is this mismatch maybe related to output length? Because there is a quirk that I commented [here](https://github.com/eth-act/ere-guests/pull/27#discussion_r2975736758) reg how Zisk works today that might nto be obvious. i.e. Zisk pads the public input to 256 bytes so doesn't fully respect exactly what the guest program wrote

**jsign** 14:11
If the public input length isn't the prob, maybe also worth checking if libssz which is the crate we use in the guest program matches the same hash_tree_root of whatever the CL is using (I assume ethereum_ssz maybe).

**han0110** 14:18
Ah the public values padding of `zisk@0.16.0` is probably the issue, will fix that soon

**taulepton_** 14:41
thank you! 🙏

**taulepton_** 14:42
thanks for the context, that makes sense

**han0110** 15:10
Published `ghcr.io/eth-act/zkboost/zkboost-server:{0.3.1,latest}` with the verification fix 🙏

**parithosh** 15:51
merged!


### 2026-04-08

**taulepton_** 11:41
Hey <@412614104222531604> / <@199561711278227457> could I get a review on the following PR's when you have a moment please:
- kurtosis GPU support: https://github.com/kurtosis-tech/kurtosis/pull/3018
- ethereum package ere GPU support:  https://github.com/ethpandaops/ethereum-package/pull/1353

I've tested on 8 x V100 GPUs in docker and everything works fine. You can use the following params file for testing: https://github.com/eth-act/lighthouse/blob/feat/eip8025/scripts/local_testnet/network_params_eip8025_zkboost_gpu.yaml

**barnabasbusa** 11:49
Yes! Gonna look into it today

**taulepton_** 11:50
Most appreciated ser 🙏

**barnabasbusa** 11:51
Can you make sure the documentation is also updated in your prs please

**taulepton_** 11:51
sure I will review

**han0110** 12:03
New release of `zkboost` is available [`zkboost@v0.4.1`](https://github.com/eth-act/zkboost/releases/tag/v0.4.1), the full change logs can be found [here](https://github.com/eth-act/zkboost/releases/tag/v0.4.0), some highlights:

- Breaking Changes
  - Docker image is now publisded at `ghcr.io/eth-act/zkboost/zkboost` (previously at `ghcr.io/eth-act/zkboost/zkboost-server`)
  - Mock zkVM configuration changes from `mock_proving_time_ms = 5000` to structure like  `mock_proving_time = { kind = "constant", ms = 5000 }`
  - zkVM kind `external` is renamed to `ere` to be more specific
- Added dashboard to view the latest events and proof history if it's enabled in config: `[dashboard] enabled = true`
- Added OTel integration and updated Grafana dashboard to show proof traces

Also opened a PR https://github.com/ethpandaops/ethereum-package/pull/1354 in `ethereum-package` to support the latest release

**taulepton_** 12:37
docs updated

**taulepton_** 12:38
I'm not certain but I suspect we may have a few conflicts between our PR's

**barnabasbusa** 12:39
yeah most likely

**barnabasbusa** 12:39
<@402080271563751435> would you mind rebasing your 1353 on top of 1354?

**barnabasbusa** 12:40
I don't see 1353 getting merged in today realistically

**barnabasbusa** 12:40
as the kurtosis engine pipeline is gonna take a while

**taulepton_** 12:41
Yep sounds good to me. I'll rebase on 1354.

**barnabasbusa** 12:41
have you validated 3018 btw locally?

**taulepton_** 12:42
<@466102668138512394>: does this hardcoding prevent mutliple zkboost instances being deployed in the same manifest
```
USED_PORTS = {
    constants.HTTP_PORT_ID: shared_utils.new_port_spec(
        HTTP_PORT_NUMBER,
        shared_utils.TCP_PROTOCOL,
        shared_utils.HTTP_APPLICATION_PROTOCOL,
    ),
}
```

**taulepton_** 12:42
yes on lambda.ai with 8 x V100 gpus

**han0110** 12:42
oh right, that's true, thanks for catching that, will revert that soon

**barnabasbusa** 12:43
have you tested that you can do less than all too?

**barnabasbusa** 12:43
like passing just a partial number?

**barnabasbusa** 12:43
I have only got a single gpu, but would be very good if you could basically verify that it does work

**taulepton_** 12:46
So there was one edge case that threw errors and thinking about it a bit more we should probably document it better or maybe add some verification logic. The case was when I wanted to asign 4 gpus to ere server 1 and 4 gpus to ere server 2. If I just used a gpu count then docker would try and assign the same gpus to both servers. When I used specific gpu ids i.e. server 1 gpu: ["1", "2", "3", "4"], server 2: ["5", "6", "7", "8"] then it works fine. Do you think we should handle this case directly in kurtosis validation?

**barnabasbusa** 12:49
this can be handled at the package level

**barnabasbusa** 12:49
so ethereum package should do the validation that we don't try to pass the same gpu to 2 services

**barnabasbusa** 12:49
probably add this as a sanity check in the input parser

**taulepton_** 12:49
cool I'll add that

**barnabasbusa** 12:50
so that the config would fail before we even startup the enclave

**han0110** 13:18
hmm sorry I was confused, I think it wouldn't prevent multiple zkboost instances because they are deployed as different containers, just tested locally and it still works

In 1353, is that true that multiple zkboost instances will share the same Ere server?

**taulepton_** 13:21
Yes they use the same ere server

**taulepton_** 13:23
Does the ere server do any request caching?

**taulepton_** 13:27
To be honest I don't think we would likely have 2 zkboost instances connected to the same ere server so we might not need to consider that case. What do you think? <@466102668138512394>

**barnabasbusa** 13:29
so regarding 3018 - maybe this is time to start something like GpuConfig instead of keep overloading service config. <@402080271563751435> what do you think?

**barnabasbusa** 13:29
serviceConfig is already a massive beast

**barnabasbusa** 13:30
and this feels very gpu specific

**barnabasbusa** 13:30
we should probably also not hardcode nvidia as a gpu driver

**han0110** 13:31
No, Ere doesn't support that yet, that'd probably require hashing the whole input, or require client to provide some global unique identifier to do the dedup (which seems easier).

**taulepton_** 13:34
I tend to agree. I suspect that shm_size and ulimits may be more generally applicable but given the only current usecase is the gpu deployment maybe its fine to put it in a GpuConfig.

**taulepton_** 13:35
maybe we don't need to consider it for now?

**barnabasbusa** 13:36
I'd introduce it in service config also if there is a use case for it

**barnabasbusa** 13:36
right now I think the only place where it would be used is in gpuconfig

**barnabasbusa** 13:36
Would you mind doing this refactor?

**barnabasbusa** 13:37
This is the perfect time to do it, otherwise we gonna be introducing a breaking chagne

**taulepton_** 13:37
sure thing i'll address all points raised across kurtosis and ethereum package and ping you when its done

**taulepton_** 14:07
Just an FYI it takes ~10 seconds to prove empty blocks on 8 x V100 GPU's using reth zisk on ere.

**kevaundray** 14:08
how much of this is execution vs proving on a GPU?

**taulepton_** 14:10
Hmmm I'm not sure. I inspected the logs of zkboost to find the line item which indicated that proof generation had started and compared that against the log for proof completion. I'm not sure what that decomposes too regarding exectuion vs proving.

**taulepton_** 14:10
The instance has 88vCPU's (not sure about clock speed)

**taulepton_** 14:14
V100 are not very powerful btw. V100 provides approx 14 TFlops compared to the H100 which provides 700 TFlops. H100 also has 4x bandwidth.

**han0110** 14:16
zkboost currently doesn't do emulation, it just forwards the input to Ere to do proving (single 5090 takes 5~6 seconds to prove empty block btw)

**taulepton_** 14:21
I think I was seeing around the same time with 4 x 5090 but I may be mistaken

**taulepton_** 14:23
<@466102668138512394> when I ran zkboost using the kurtosis the prover time grafana metrics weren't updating. Has that been fixed?

**han0110** 14:25
you mean it shows no metrics at all, or the metrics doesn't look make sense? I can see the proving time percentile properly tho

**taulepton_** 14:25
It was not showing at all

**taulepton_** 14:25
do we need to collect metrics from ere as well? How does it work?

**han0110** 14:26
perhaps it was broken in v0.3.0, I think in v0.4.1 it should be fixed, I tried that earlier today

**taulepton_** 14:27
Excellent

**taulepton_** 14:27
Everything else was working well

**taulepton_** 14:27
[attachment: Screenshot_2026-04-02_at_02.33.21.png]

**taulepton_** 14:28
It was the "Prove Duration" that was empty

**han0110** 14:28
no metrics collected yet, but I'm planning to add that too, currently only OTel is integrated in Ere, if `OTEL_EXPORTER_OTLP_ENDPOINT` is set to tempo endpoint properly for both Ere and zkboost, from zkboost's dashboard it should show the trace like this:
[attachment: 574599358-ef7ca203-f83a-4b76-80f8-20189f4a7a3c.png]

**taulepton_** 14:29
awsome!

**barnabasbusa** 14:38
can we test single tx blocks instead of completely empty ones?

**taulepton_** 14:52
Shouldn't be too difficult. Could the tx-spammer be used for this?

**barnabasbusa** 14:53
yes

**barnabasbusa** 14:53
set the throughput to 1

**barnabasbusa** 14:54
I just wanna make sure we don't benchmark with a super edge case

**barnabasbusa** 14:54
and we should always to try to bundle in at least a single tx

**barnabasbusa** 14:54
1 should be the bare minimum

**taulepton_** 14:54
yep I don't think the numbers I reported should be considered benchmarks, just initial observation from the run

**taulepton_** 14:54
the primary objective was kurtosis gpu integration

**taulepton_** 14:55
I don't think the V100 numbers are really representative

**barnabasbusa** 14:55
sure

**taulepton_** 14:55
But agree with the general sentiment of standardising the benchmark flow

**barnabasbusa** 14:56
wonder if there is any way we could hook up apple silicon gpus also

**barnabasbusa** 14:56
in order to be able to do local testing without the requirement of a dedicated nvidia chip

**taulepton_** 14:56
Very few prover teams target apple metal gpu kernels

**taulepton_** 14:57
<@466102668138512394> <@774033563732541451> or <@427491045308235776> may know more

**barnabasbusa** 14:58
yeah makes sense i guess

**taulepton_** 14:58
Having said that they often do have apple SIMD optimisations

**han0110** 16:00
Just tested locally with single 5090 and empty block takes ~6s and 1 eoatx block takes ~6.6s (`ethrex-zisk` btw)

**taulepton_** 16:01
<@466102668138512394> do the grafana dashboards contain all the information that your other dashboards provide?

**taulepton_** 16:02
I'm thinking that it would be nice if we can dump the kurtosis enclave  after a run and then use the stastic data to run analysis

**taulepton_** 16:03
<@412614104222531604> does kurtosis / ethereum package / panda ops have any tools for post devnet analysis from enclave dump?

**barnabasbusa** 16:05
what kinda info would you be interested in?

**taulepton_** 16:05
probably prom / grafana metrics and logs

**barnabasbusa** 16:05
we usually don't spend too much time on old enclaves tbh

**han0110** 16:05
Almost, I'll check tomorrow and try to make sure they export the same metrics (I think the only missing one from Grafana is witness size)

**barnabasbusa** 16:06
We could work something out

**barnabasbusa** 16:06
but its a bit hard to do something generic that would work for everyone

**taulepton_** 16:06
I guess maybe this is more specific for my workflow. I tend to spin up ephemeral gpu cluster, collect metrics and then i'd like to take a dump scp to my local machine and spin up an analysis profile that allows me to inspect the run.

**barnabasbusa** 16:06
so it might make more sense to make custom runs with claude or smth to analyze it

**barnabasbusa** 16:06
yeah till now most kurtosis runs happened on the device themselves

**barnabasbusa** 16:06
so like my own laptop

**barnabasbusa** 16:07
so all analysis was done right there

**barnabasbusa** 16:07
you could do port forwarding grafana to your local host and could do real time inspection

**taulepton_** 16:07
yep I do real time

**barnabasbusa** 16:07
also loki would export your logs

**taulepton_** 16:07
but would also be good to collect artefacts

**taulepton_** 16:08
having to keep gpu cluster arround during analysis eats into my wallet 😔 😅

**taulepton_** 16:08
I also noticed that kurtosis natively supports enclave dump so I assumed it had some downstream use case

**taulepton_** 16:09
do you have frontend support for this? ELK or maybe something lighter

**taulepton_** 16:10
oh looks like loki natively integrates with grafana, nice

**barnabasbusa** 16:43
grafana

**barnabasbusa** 16:43
it’s good for analyzing why a ci job has failed

**barnabasbusa** 16:43
barely use it tho

**jsign** 19:23
<@412614104222531604> do you know if is it possible to give Tau access to a machine we have behind `tsh`? Or as a policy this requires a GH account associated with an EF employee/contractor?
We have a one-GPU machine (L40) that might be a good fit to use.

**barnabasbusa** 19:24
can you raise a devops issue please ?

**jsign** 19:24
yep

**jsign** 19:29
created https://github.com/ethereum/devops/issues/2429


### 2026-04-10

**barnabasbusa** 06:36
<@466102668138512394> is pr 1354 ready to be merged?

**han0110** 06:38
Yes for `zkboost@v0.4.x` 🙏

**barnabasbusa** 06:40
I'd like to see a few adjustments to it actually:

- remove the dashboard_enabled boolean. Just always have it enabled if we have grafana enabled. 
- Sanity checker should check for possible zkvm configurations. need to have kind/proof_type/etc in the sanity checker. 
- Add more comments on all the possible zkvms configs that are possible right now the comment is pretty barebone. 
- Wouldn't withness_timeout_secs/proof_cache_size be a config parameter of zkvms subgroup? Do we wanna keep these values configurable? If not, worth considering dropping it, we already have too many config options lol

**barnabasbusa** 06:43
<@402080271563751435> any progress on moving the gpu specific fields to GpuConfig?

**han0110** 06:51
> Sanity checker should check for possible zkvm configurations. need to have kind/proof_type/etc in the sanity checker.
Sure, will do so (was just afraid that if it is too strict, it'd need frequent update on `ethereum-package` when `zkboost` has breaking changes)

> Wouldn't withness_timeout_secs/proof_cache_size be a config parameter of zkvms subgroup?
Right, it makes sense to move `proof_*` to zkvm subgroup, and will just hardcode the config `withness_*` for now until someone need to configure that

**barnabasbusa** 06:56
I prefer to have better UX > less frequent updates

**barnabasbusa** 06:56
I just want ppl to be able to spin up zkvm stuff as fast as possible with as little config extras as possible

**barnabasbusa** 06:56
so we need to have some sane defaults enabled

**barnabasbusa** 06:57
alos might worth having a default dummy zkboost enabled by default in case zkboost is enabled

**han0110** 06:58
make sense

**taulepton_** 07:21
Yep, I’ve got all the changes implemented locally. I’m catching a flight this morning so I’ll push later this evening.

**barnabasbusa** 07:22
Push then I can review and merge it in by the time you land

**taulepton_** 07:27
I’m on the road atm, will try and find an opportunity once I get to the airport

**han0110** 14:11
updated the PR, let me know whether it needs further improvement 🙏


### 2026-04-12

**taulepton_** 19:08
Sorry for the delay on this. I've pushed updates to both kurtosis and ethereum package PR's:
- https://github.com/kurtosis-tech/kurtosis/pull/3018
- https://github.com/ethpandaops/ethereum-package/pull/1353

I've tested on lambda.ai (8xV100 GPU) using this updated network params file: https://github.com/frisitano/lighthouse/blob/feat/network-params-gpu/scripts/local_testnet/network_params_eip8025_zkboost_gpu.yaml

Change summary:
- [kurtosis] Introduced GpuConifg
- [kurtosis] Introduced configurable gpu driver in GpuConfig
- [ethereum-package] Added validation of ere servers to assert that if we have 2 gpu servers and they use gpu count we fail/error and issue message to user informing them to pin specific device id's
- [lighthouse] Update network params file to be compatible with updated kurtosis and ethereum-package.


### 2026-04-13

**barnabasbusa** 09:41
can you please rebase 1353 on latest main? just merged in <@466102668138512394> 's pr with the support for the new zkboost structure

**barnabasbusa** 09:41
3018 looks pretty good, I will try to get it merged in today and make a new release soon

**taulepton_** 09:42
Yes I see ci is failing on kurtosis 3018. do you need me to fix that as well?

**barnabasbusa** 09:42
I'll try to fix all the ci stuff

**taulepton_** 09:42
Thank you, I'll rebase 1353

**barnabasbusa** 09:42
thanks

**barnabasbusa** 09:52
btw we seem to be getting some compile errors on eth-act/lighthouse optional proofs branch

**barnabasbusa** 09:52
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24335656094/job/71051847108

**barnabasbusa** 09:53
<@402080271563751435> do you plan on merging your changes into this branch?

**barnabasbusa** 09:53
we shouldn't have too many diff working branches if possible

**taulepton_** 09:53
yes I've merged my changes but I need to fix the docker build in ci

**taulepton_** 09:54
you can build locally and it should work fine

**taulepton_** 09:55
agreed, things have been a little messy. I have merged my changes in lighthouse just need to fix the docker build in ci and then things should stabalise.

**barnabasbusa** 09:55
we reuse the dockerfile for upstream lighthouse too

**barnabasbusa** 09:55
did you have to add something custom in the dockerfile to work?

**taulepton_** 09:57
There has been a change of dependencies in my current changes and that changed a dependency on the C compiler. I plan to revert to align with upstream again.

**taulepton_** 09:59
The issue was that I needed to introduce some new rust deps and they coflicted with some upstream deps. I bumped the upsteam dep and then it broke the C compiler dependency. I had to bump C compiler but I have not updated CI to reflect it. I plan to revert to use same dependencies as upstream.

**taulepton_** 10:00
but the dockerfile build still works fine if you run locally (CI tries to inject some additional arguments that are not valid with the updated c compiler)

**barnabasbusa** 10:02
I just updated rust to 1.91 , which would still work with upstream

**barnabasbusa** 10:02
I don't know if we should deviate even this much tho

**barnabasbusa** 10:03
as new deps might cause other issues.

**taulepton_** 10:03
I think better we dont

**barnabasbusa** 10:03
okay

**barnabasbusa** 10:03
I'll revert back then

**barnabasbusa** 10:03
Can we update upstream c dep to something newer?

**taulepton_** 10:03
I'm not sure. We would have to ask lighthouse maintainers

**barnabasbusa** 10:04
what c version do you need?

**taulepton_** 10:06
I'm not sure of the specific version but in the dockerfile this was the fix to get things compiling (in addition to removing compiler flags which are not supported by these newer versions):
```
RUN apt-get update && apt-get -y upgrade && apt-get install -y cmake libclang-dev clang
ENV CC=clang
ENV CXX=clang++
```

**taulepton_** 10:09
I think the best approach is to revert to using same deps as upstream which I will do later today

**barnabasbusa** 10:11
yeah either revert the changes, or make upstream suggestions both works for me 😄

**taulepton_** 10:13
I think reverting changes is the path of least resistance 😅

**taulepton_** 13:00
<@412614104222531604> I have rebased ethereum-package on latest main. Tested locally using zkboost mock and on lambda.ai for gpu testing. Updated network params: https://github.com/eth-act/lighthouse/pull/31

I will work on lighthouse image shortly


### 2026-04-14

**barnabasbusa** 12:59
we now have optional proofs in dora's latest stable release

**barnabasbusa** 12:59
so you shouldn't need to use a custom image

**barnabasbusa** 13:06
img build still breaking

**taulepton_** 13:08
yep still working on it in this branch https://github.com/eth-act/lighthouse/pull/32/changes. Very awkward issue and reverting close to upstream didn't fix entirely. Shouldn't be much longer.

**barnabasbusa** 13:08
OKay okay


### 2026-04-15

**barnabasbusa** 11:22
1.18.1 has the gpu config support

**barnabasbusa** 11:22
just released it this morning

**barnabasbusa** 11:22
I'm double checking your pr now on ethereum package and aiming to merge it in by EOD

**barnabasbusa** 11:22
our release pipeline sucks really for kurtosis, thats why it took so long.

**barnabasbusa** 11:23
hopefully fixed a bunch of the issues tho, so we should be good to go going forward

**barnabasbusa** 11:29
can i get an update on latest lighthouse?

**barnabasbusa** 11:29
`ghcr.io/eth-act/lighthouse/lighthouse` looks like you have defaulted the examples on this image

**barnabasbusa** 11:29
but this image doesn't exist

**barnabasbusa** 11:35
should I just have an alternative dockerfile for eth-acc / lighthouse?

**barnabasbusa** 11:35
so we can get unblocked for now?

**barnabasbusa** 11:36
happy to use the dockerfile thats in the eth-acc fork

**taulepton_** 12:09
arm builds are still failing 🙁

**taulepton_** 12:09
https://github.com/eth-act/lighthouse/pkgs/container/lighthouse%2Flighthouse/797630456?tag=manual-feat-docker-buildx-amd64

**taulepton_** 12:09
This is the amd64 tag that is built and pushed on github

**taulepton_** 12:10
I'm inexperienced when it comes to cross compiling for arm64 using the github runner

**taulepton_** 12:10
I've done it in the past but the C deps adding a bit of complexity here

**taulepton_** 12:11
This is the github workflow I've been using https://github.com/eth-act/lighthouse/blob/feat/docker-buildx/.github/workflows/docker-buildx.yml

**taulepton_** 12:11
If you have an amd64 machine then the tag above should work fine

**taulepton_** 12:13
I think you are probably in a better position to advise on how we should proceed. The current status is that amd64 in github ci workflow is building fine but the arm64 build isn't happy.

**barnabasbusa** 12:13
So you can just bump rust to 1.91 and add whatever you need to make it build for now I think

**barnabasbusa** 12:14
I can then just use the upstream dockerfile to build the images

**barnabasbusa** 12:14
We have the auto image builder setup, and we can make the builds for you

**taulepton_** 12:14
can you tell me more about the auto image builder setup?

**barnabasbusa** 12:14
I can also help you setup a self image builder if you want

**barnabasbusa** 12:14
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24453381559/job/71447808775

**barnabasbusa** 12:14
its running here

**taulepton_** 12:14
how will this handle the cross compilation?

**barnabasbusa** 12:15
https://github.com/ethpandaops/eth-client-docker-image-builder This is the repo

**barnabasbusa** 12:15
We spin up an amd and an arm machine, then build it locally and use a manifest to combine the images in the end

**barnabasbusa** 12:15
and push to dockerhub

**taulepton_** 12:15
yeah that what I did in the github workflow as well hmmm

**barnabasbusa** 12:15
this is where we define which branches we wanna build: https://github.com/ethpandaops/eth-client-docker-image-builder/blob/master/branches.yaml

**taulepton_** 12:16
do you use self-hosted runners?

**barnabasbusa** 12:16
We use self hosted for the amd ones and gh runners for arm

**barnabasbusa** 12:17
you seem to be using qemu

**barnabasbusa** 12:17
qemu does emulation which is where you might be failing

**taulepton_** 12:17
oh yes that was the initial approach but I thought I change the runner type

**barnabasbusa** 12:17
https://github.com/eth-act/lighthouse/blob/optional-proofs/.github/workflows/docker-buildx.yml

**barnabasbusa** 12:17
this is what im looking at now

**barnabasbusa** 12:17
I'm not sure what you are using to publish images

**taulepton_** 12:18
https://github.com/eth-act/lighthouse/blob/71c210c4794d33f2c6a680b228d23883b0cc151b/.github/workflows/docker-buildx.yml#L84-L90

**taulepton_** 12:18
I think I forgot to remove qemu

**barnabasbusa** 12:21
image build was successfull on my arm setup

**taulepton_** 12:21
Nice!

**taulepton_** 12:21
Can I integrate that workflow into the lh repo as well?

**barnabasbusa** 12:21
sure you can try lol

**barnabasbusa** 12:22
our image builder is a behemoth now

**barnabasbusa** 12:22
also happy if you don't publish an image btw

**barnabasbusa** 12:22
reduce the confusion

**barnabasbusa** 12:22
and we just purely focus on the ethpandaops images

**taulepton_** 12:22
so will your pipeline pick up all changes to eth-act lh?

**barnabasbusa** 12:22
yeah

**barnabasbusa** 12:22
we monitor, and build every hour

**barnabasbusa** 12:22
automatically

**barnabasbusa** 12:22
(if there is a change)

**barnabasbusa** 12:23
https://hub.docker.com/r/ethpandaops/lighthouse/tags?name=optional

**taulepton_** 12:23
do you support workflow dispatch? Say I make a change and want to build an image immediately for only lh?

**barnabasbusa** 12:23
https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598

**barnabasbusa** 12:24
Right now it would not work nice, as I have added a custom stuff for working with your dockerfile

**barnabasbusa** 12:24
But I can make another change where we just hardcode the dockerfile we need for your repo

**barnabasbusa** 12:24
how often do you plan on triggereing a new build?

**barnabasbusa** 12:24
as it takes 20min ish

**taulepton_** 12:25
primarily for interop devnets. Typically I build images locally during dev cycles

**taulepton_** 12:26
but in a devnet if we need to make a quick change and ship it would be nice to be able to trigger without waitng and your reference seems like I can do that which is perfect

**taulepton_** 12:26
Does my gh acc have privs for this?

**barnabasbusa** 12:27
ah its discord  access

**barnabasbusa** 12:27
let me see what role I can give you to trigger it

**barnabasbusa** 12:30
Try to trigger it now

**taulepton_** 12:31
dry run /build client-cl lighthouse https://github.com/eth-act/lighthouse.git c23164439585cb35757db94e4b726990724f7dbd

**taulepton_** 12:31
This look corect?

**barnabasbusa** 12:32
you can do branch name instead of commit hash

**barnabasbusa** 12:32
so that the output is much nicer too

**taulepton_** 12:32
dry run /build client-cl lighthouse https://github.com/eth-act/lighthouse.git optional-proofs

**barnabasbusa** 12:32
and also it wont work now, as by default when you trigger a lh build, it will use the lighthouse dockerfile

**taulepton_** 12:33
should i try or wait until we have patched the dockerfile?

**barnabasbusa** 12:36
well the latest commit of the branch is built

**taulepton_** 12:37
Ok perfect that’s all we need for now

**taulepton_** 12:37
I will run a test against the image

**barnabasbusa** 12:38
im gonna adjust the image builder to be able to use an alternative dockerfile

**barnabasbusa** 12:42
try to trigger a build now

**barnabasbusa** 12:42
I have merged in a fix

**taulepton_** 12:42
/build client-cl lighthouse https://github.com/eth-act/lighthouse.git optional-proofs

**barnabasbusa** 12:43
you gotta trigger the bot tho 😄

**barnabasbusa** 12:43
and it should give you a url that you can click on

**barnabasbusa** 12:43
to monitor the build

**barnabasbusa** 12:44
I can't see those commands

**barnabasbusa** 12:44
[attachment: Screenshot_2026-04-15_at_14.44.14.png]

**taulepton_** 12:44
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/workflows/build-push-lighthouse.yml

**barnabasbusa** 12:44
but I can see someone using the bot has triggered the action 😄

**taulepton_** 12:44
That would be me 😁

**barnabasbusa** 12:44
[attachment: Screenshot_2026-04-15_at_14.44.34.png]

**barnabasbusa** 12:44
`/build client-cl lighthouse eth-act/lighthouse optional-proofs`

**barnabasbusa** 12:44
try this

**barnabasbusa** 12:45
```
2026-04-15T12:45:11.454059Z  INFO proofman::utils: --- PROOF INSTANCES SUMMARY ---
2026-04-15T12:45:11.454136Z  INFO proofman::utils: Zisk | Arith: 1 | Binary: 1 | BinaryAdd: 1 | BinaryExtension: 1 | Dma: 1 | Dma64AlignedMem: 1 | Dma64AlignedMemCpy: 1 | Dma64AlignedMemSet: 1 | DmaPrePost: 1 | DmaUnaligned: 1 | InputData: 1 | Keccakf: 1 | Main: 1 | Mem: 1 | MemAlign: 1 | Rom: 1 | RomData: 1 | Sha256f: 1 | SpecifiedRanges: 1 | VirtualTable0: 1 | VirtualTable1: 1 | Total global instances: 21
2026-04-15T12:45:11.454141Z  INFO proofman::utils: --------------------------------
```

**barnabasbusa** 12:45
btw

**barnabasbusa** 12:45
something might be working lol

**barnabasbusa** 12:45
my GPU is roaming I can hear it

**taulepton_** 12:46
the GPU roar is the sound of success 😄

**barnabasbusa** 12:46
yeah 😄

**taulepton_** 12:46
`This command is outdated, please try again in a few minutes`

**barnabasbusa** 12:46
ah restart discord lol

**barnabasbusa** 12:46
thats some discord cache bs issue

**taulepton_** 12:47
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24455321029

**barnabasbusa** 12:47
btw, seconds per slot 6 is gonna be very hard with a single gpu lol

**barnabasbusa** 12:47
shouldn't seconds per slot be like 30s?

**barnabasbusa** 12:48
in order to be able to prove wiht a single gpu

**taulepton_** 12:48
I think that would be sensible yes

**barnabasbusa** 12:48
ok gonna update a bit your pr

**taulepton_** 12:48
I didn't do any perf assessments 😂

**barnabasbusa** 12:48
also

**barnabasbusa** 12:48
```yaml
zkboost_params:
  image: ghcr.io/eth-act/zkboost/zkboost:0.5.0
  env:
    RUST_LOG: info,zkboost=debug
  instances:
    - name: zkboost-1
      el_participant_index: 0
  zkvms:
    - kind: ere
      proof_type: reth-zisk
      image: ghcr.io/eth-act/ere/ere-server-zisk:0.6.1-cuda
      program_url: https://github.com/eth-act/ere-guests/releases/download/v0.7.0/stateless-validator-reth-zisk
      port: 3000
      gpu:
        device_ids: ["0"]
        shm_size: 32768
        ulimits:
          memlock: -1
      env:
        RUST_LOG: info
        ERE_ZISK_SETUP_ON_INIT: "1"
        ERE_ZISK_START_SERVER_TIMEOUT_SEC: "600"

```

**barnabasbusa** 12:48
this kinda configuration should be the default imo

**barnabasbusa** 12:48
not sure what we are defaulting now

**barnabasbusa** 12:49
but I shouldn't need to do any of this

**barnabasbusa** 12:49
minimum config should be:

```yaml
participants:
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:eth-act-optional-proofs
    el_type: reth
    el_image: ghcr.io/paradigmxyz/reth
    supernode: true
    cl_extra_params:
      - --target-peers=3
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    vc_extra_params:
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    count: 2
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    el_type: reth
    el_image: ghcr.io/paradigmxyz/reth
    supernode: true
    count: 2

network_params:
  seconds_per_slot: 30

additional_services:
  - zkboost
```

**barnabasbusa** 12:49
or even less

**taulepton_** 12:49
that makes sense

**barnabasbusa** 12:49
this image build seems to be chugging along nice

**barnabasbusa** 12:50
also maybe we can do ere-server-zisk:latest-cuda?

**barnabasbusa** 12:50
instead of sticky versions?

**barnabasbusa** 12:50
and for program_url we might wanna do main instead of v0.7.0

**taulepton_** 12:50
can we embed the "cuda" into the platform tag?

**barnabasbusa** 12:50
I know it might cause more breakage down the line, but all of this is pretty dev focused

**barnabasbusa** 12:51
what do you mean under platform tag?

**taulepton_** 12:51
as in typically we have amd64, arm64 for --platform metadata on docker images

**taulepton_** 12:51
we could introduce --platform "cuda" for the ere images?

**taulepton_** 12:51
not sure on this just a suggestion

**barnabasbusa** 12:52
```
2026-04-15T12:50:24.036615Z  WARN post_execution_proof_requests:request_proof:fetch_witness: zkboost_server::witness: witness fetch failed, retrying block_hash=0xf264da9f0a9a4fb479286accb07021c045faff7549c29aa36020a2268b40193e error=RPC error -32001: block not found: hash 0xf264da9f0a9a4fb479286accb07021c045faff7549c29aa36020a2268b40193e block_number=2 timestamp=1776257424 gas_used=0
```

**barnabasbusa** 12:52
meh not sure

**barnabasbusa** 12:52
I think its fine likethis

**barnabasbusa** 12:52
I'm getting some rpc errors

**taulepton_** 12:52
cool let me ping <@466102668138512394> regarding the image versioning

**barnabasbusa** 12:52
but in general I think the pr is working on ethereum package

**taulepton_** 12:53
I think they all resolve on second attempt. It's a race condition I believe

**barnabasbusa** 12:53
so happy to merge it in

**barnabasbusa** 12:53
[attachment: Screenshot_2026-04-15_at_14.53.22.png]

**barnabasbusa** 12:53
dora having some issues fetching the actual proofs

**barnabasbusa** 12:53
did you change some paths to fetch this?

**taulepton_** 12:53
what rpc are you using there?

**taulepton_** 12:53
Possibly

**barnabasbusa** 12:53
`time="2026-04-15T12:53:15Z" level=warning msg="Error parsing proof slot" error="strconv.ParseUint: parsing \"\": invalid syntax" slot=`

**barnabasbusa** 12:54
one sec I'm gonna get it

**taulepton_** 12:54
I may not have good test coverage for this so it could be a bug

**barnabasbusa** 12:55
`GET {beacon_endpoint}/eth/v1/beacon/execution_proofs/0x<blockroot>`

**taulepton_** 12:56
one moment let me check

**barnabasbusa** 12:58
Lighthouse wraps each proof in a message envelope:

  {"data":[{"message":{"proof_data":"0x...","slot":"...",...}}]}

**barnabasbusa** 12:59
I'm gonna fix dora side one sec

**taulepton_** 12:59
is this fine?

**barnabasbusa** 12:59
Yeah but dora is setup with the old format

**barnabasbusa** 12:59
I'm gonna assume that you guys dictate the format

**barnabasbusa** 12:59
happy to follow along

**barnabasbusa** 12:59
just don't keep changing it pls and have a beacon api spec for it lol

**barnabasbusa** 13:00
our optional proof pr was pretty old, so I was sure that some of it was outdated

**taulepton_** 13:00
yes we need to add this to beacon api specs. I can't promise it wont change but if you can provide reference to dora code I'm happy to support PR creation if we do update. However, this shouldn't be frequent.

**han0110** 13:01
I'd suggest to pin it since different version of `ere-server` might be incompatible with the `ere-guests` (the source used for `progam_url`), we should selecte the `ere` version shown in the `ere-guests` release page.

**taulepton_** 13:03
should we provide the mapping for ere server version -> proof type -> ere-guest in ethereum package or some maintained linkage somewhere so that this can be deterministically resolved programmatically?

**barnabasbusa** 13:04
I don't mind changing it, just be aware that there are downstream consequences at every change

**barnabasbusa** 13:05
I think the best action is to have a beacon api spec that is the source of truth

**barnabasbusa** 13:05
and all clients can also reference that

**barnabasbusa** 13:05
and if there is a change, then we also reference that change

**taulepton_** 13:05
agreed, that's a small hole at the moment in the spec that I will look to resolve

**barnabasbusa** 13:05
Got a Dora pr raised, gonna test it in a sec

**taulepton_** 13:06
You should also have some grafana metrics flowing for zkboost and lighthouse proofs

**taulepton_** 13:06
just FYI

**barnabasbusa** 13:07
we should aim to have "latest" tag work with all other latests too

**barnabasbusa** 13:07
so now ere server zisk 0.6.1 will work with zkboost 0.5.0 but ideally ere-server-zisk:latest will work with zkboost:latest

**taulepton_** 13:09
<@412614104222531604> the build i triggered failed with similar C issues to what I faced before https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24455321029/job/71454435770

**taulepton_** 13:10
I'm not sure how you had it working for the green run

**barnabasbusa** 13:10
ok im gonna fix it

**taulepton_** 13:10
perfect thanks

**barnabasbusa** 13:12
we always have to prove every block from genesis?

**barnabasbusa** 13:12
or we can always start from finalized checkpoint?

**taulepton_** 13:12
start from finalized checkpoint

**taulepton_** 13:13
currently its configured to only verify proofs from finalized checkpoint. I may need to refine the prover side a little.

**barnabasbusa** 13:14
so we are really fucked if the chain is unfinalized for like 2days

**taulepton_** 13:15
could you elaborate on your concern

**barnabasbusa** 13:16
new prover comes online, and tries to catch to head

**barnabasbusa** 13:16
and if proofs take about 10s they will never be able to catch to head

**barnabasbusa** 13:16
or it will take another 7d to catch to head

**barnabasbusa** 13:16
but yeah we gonna have fewer blocks in general

**taulepton_** 13:16
right, yes that would be a problem. We need to refine the prover strategy

**barnabasbusa** 13:16
also we might need variable gas limit caps

**barnabasbusa** 13:17
during non finality the gas limit cap should be cut in half or whatever

**taulepton_** 13:17
hmmm could you elaborate? This is assuming that non-finality is due to missing proofs?

**taulepton_** 13:18
In ePBS + mandatory proofs I think if a proof is missing then it would be considere the same as if the payload is abscent so it will just skip the block

**han0110** 13:18
Right this makes sense, this should work currently, and will keep them up-to-date with each other. As for specific versioning resolving, I'd try to figure out some way to make it easier.

**barnabasbusa** 13:18
[attachment: Screenshot_2026-04-15_at_15.18.40.png]

**barnabasbusa** 13:18
dora seems to be working

**taulepton_** 13:18
nice!

**barnabasbusa** 13:19
is there a way I can easily verify that the proof is valid?

**barnabasbusa** 13:19
and display that in UI ?

**taulepton_** 13:20
The rpc will only return a proof if it is valid, we discard invalid proofs

**barnabasbusa** 13:20
how do you differentiate between valid and dummy proofs?

**barnabasbusa** 13:21
so dummy proofs would be ignored by the rpc?

**taulepton_** 13:21
no dummy proofs are considered valid

**taulepton_** 13:22
the zkboost verifier is configured to mark them all as valid. I think <@466102668138512394> has been working on more flexibility here around invalid mock proofs but I'm not certain.

**barnabasbusa** 13:23
Im just asking if there is any easy way for us to verify the proofs from dora

**taulepton_** 13:23
As in running verification in the browser or the dora service itself?

**barnabasbusa** 13:23
as I expect to see down the line multiple proofs hovering around the p2p gossip or wherever its gonna live

**barnabasbusa** 13:23
and some will be invalid

**taulepton_** 13:23
You can send the proof to zkboost for verification

**barnabasbusa** 13:23
yeah if verification of the proof is cheap, we can run it in dora

**barnabasbusa** 13:23
assume that dora service knows nothing about zkboost

**barnabasbusa** 13:24
but its a standalone service

**taulepton_** 13:24
you'd have to embed the verifier in dora, not sure on the complexity of that

**barnabasbusa** 13:24
isn't there a basic math lib for this?

**barnabasbusa** 13:25
like verify that the sha of abc is 0x123

**taulepton_** 13:25
Hmmm not that I'm aware of. Proof verification currently is all handled by zkboost backend. We want to make a proof verification library with some C bindings but we haven't got there yet

**taulepton_** 13:27
so you may be able to do proof signature validation easily in dora using this method (i.e. the signature for this proof is correct) but verifying the proof itself requires a (kind of complex) verifier

**barnabasbusa** 13:27
Right

**taulepton_** 13:27
Can you elaborate a bit more on the use case?

**taulepton_** 13:28
Do we also want to capture invalid proofs in dora?

**taulepton_** 13:29
<@466102668138512394> after we have stabalised the current changes to kurtosis + ethereum package would you be able to implement a solution that works as <@412614104222531604> describes here in the linked message using appropriate defaults?

**barnabasbusa** 13:30
dora is an explorer that tries to collect every info on the network fed in by the clients connected to it

**barnabasbusa** 13:31
so we wanna store all slashing/all slots/all events kinda

**barnabasbusa** 13:31
so if there is an invalid proof hovering around in the network it would be good to catch it

**barnabasbusa** 13:31
but honestly this is not urgent

**taulepton_** 13:31
Yep that makes sense. Ermm let me have a think about how that can be made practical

**barnabasbusa** 13:32
and realistically dummy proofs should also be identified as "invalid" lol

**han0110** 13:32
currently the mock proof generated are all valid, if we'd want invalid mock proof, we can just set random bytes and the zkboost verify endpoint will return invalid (a valid mock proof still has the right public output)

**taulepton_** 13:32
why?

**barnabasbusa** 13:32
Maybe I misunderstand what mock proof is

**taulepton_** 13:32
The idea of dummy proofs is we want the network to be able to progress without running a GPU prover

**barnabasbusa** 13:32
mock proof to me sounds like its a random set of strings that just auto approved basically

**taulepton_** 13:33
Yes basically

**taulepton_** 13:33
I think that description is correct

**taulepton_** 13:33
The validity of the proof is defined in the proof node context. The proof node can be spun up in mock mode or real mode. Currently mock mode just defined everything as valid.

**taulepton_** 13:33
proof node = zkboost

**han0110** 13:35
The mock mode still checks the public output and length of the mock proof (as a sanity check), so it's not actually everything as valid, but the idea is correct.

I can change the behavior if this is confusing or not easy to work with in the testing env

**taulepton_** 13:36
what proof length conditions do you use?

**barnabasbusa** 13:36
makes sense

**han0110** 13:36
Sure will try to implement this

**barnabasbusa** 13:37
I'm still trying to find the balance between having something light and easy to run, and something thats actually doing the proofs

**han0110** 13:37
There is a `mock_proof_size` in the zkboost config you can set for each mock zkvm, it checks if the length is as it specifies

**barnabasbusa** 13:37
I assume that 

```yaml
zkboost_params:
  image: ghcr.io/eth-act/zkboost/zkboost:0.5.0
  env:
    RUST_LOG: info,zkboost=debug
  instances:
    - name: zkboost-1
      el_participant_index: 0
  zkvms:
    - kind: ere
      proof_type: reth-zisk
      image: ghcr.io/eth-act/ere/ere-server-zisk:0.6.1-cuda
      program_url: https://github.com/eth-act/ere-guests/releases/download/v0.7.0/stateless-validator-reth-zisk
      port: 3000
      gpu:
        device_ids: ["0"]
        shm_size: 32768
        ulimits:
          memlock: -1
      env:
        RUST_LOG: info
        ERE_ZISK_SETUP_ON_INIT: "1"
        ERE_ZISK_START_SERVER_TIMEOUT_SEC: "600"

```

**barnabasbusa** 13:37
this setup runs actual proofs not mocks tho

**barnabasbusa** 13:37
is that fair to assume?

**taulepton_** 13:37
yes

**barnabasbusa** 13:38
Right, so I would like to have a visual representation in dora for example that the proof is legit and is valid

**barnabasbusa** 13:38
and for mock proofs I would have something like proof is mock and valid

**taulepton_** 13:39
hmmm need to give this some thought becuase currently the CL layer has no interpretation of the actual proof data

**barnabasbusa** 13:39
I should also be able to make the participant's el to be dummy now right?

**taulepton_** 13:39
That is all delegated to zbkoost verifier which is an external component

**barnabasbusa** 13:39
```yaml
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:eth-act-optional-proofs
    el_type: dummy
    supernode: true
    cl_extra_params:
      - --target-peers=3
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    vc_extra_params:
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    count: 2
```

**barnabasbusa** 13:39
like so

**taulepton_** 13:39
I think it's better if you just remove the el completely

**taulepton_** 13:40
but not on the supernode

**taulepton_** 13:40
do it on the other node

**barnabasbusa** 13:41
does the vc and cl both need to be connected to the zkboost?

**taulepton_** 13:41
only if you want to generate proofs. if you only want to verify then only CL needs to be connected.

**taulepton_** 13:42
I prosose remove zbkoost from validator client and also remove EL completely. This gives you a zk validator

**barnabasbusa** 13:43
```
participants:
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:eth-act-optional-proofs
    el_type: reth
    el_image: ghcr.io/paradigmxyz/reth
    supernode: true
    cl_extra_params:
      - --target-peers=3
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    vc_extra_params:
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    count: 2
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    el_type: dummy
    supernode: false
    cl_extra_params:
      - --target-peers=3
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
    count: 2

```

**barnabasbusa** 13:43
we don't currently have a way to remove the el completely

**barnabasbusa** 13:43
we just have a dummy

**barnabasbusa** 13:43
I can work on getting rid of the el completely

**taulepton_** 13:43
that should be fine

**taulepton_** 13:43
but i haven't tested with that configuration

**taulepton_** 13:43
i have tested with complete removal

**barnabasbusa** 13:43
proof types=6 also pretty amb

**taulepton_** 13:44
agreed

**taulepton_** 13:44
roough edges, taking notes to fix

**barnabasbusa** 13:45
also the readme doesn't even say what 6 is lol

**taulepton_** 13:45
youre using wrong image i believe:
```
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    el_type: dummy
    supernode: false
    cl_extra_params:
      - --target-peers=3
      - --proof-engine-endpoint=http://zkboost-1:3000
      - --proof-types=6
```

**barnabasbusa** 13:45
```
      --proof-types <PROOF-TYPES>
          Comma-separated list of EIP-8025 proof type identifiers (u8) to
          request from peers via ExecutionProofsByRoot and
          ExecutionProofsByRange RPC. If not specified, defaults to '0,1,2,3'
          (EthrexRisc0, EthrexSP1, EthrexZisk, RethOpenVM).
```

**barnabasbusa** 13:45
yeah just swapped the image

**taulepton_** 13:46
yep will work on improving this

**taulepton_** 13:46
but just FYI proof type of 6 is reth zisk I believe

**taulepton_** 13:46
but I shouldn't have to tell you, it should be clear so we will improve this

**barnabasbusa** 13:49
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24458377713

**barnabasbusa** 13:50
triggered a new build checking if it works now

**barnabasbusa** 13:50
we got dora's pr in too now

**taulepton_** 13:50
<@466102668138512394> do we have a standard for proof type definitions?

**barnabasbusa** 13:50
and made a new release

**barnabasbusa** 13:53
`Apr 15 13:50:23.005 ERROR Exec engine unable to produce payload         msg: "No payload ID, the engine is likely syncing. This has the potential to cause a missed block proposal.", status: PayloadStatusV1 { status: Syncing, latest_valid_hash: None, validation_error: None }`

**barnabasbusa** 13:53
block building supposed to work ?

**barnabasbusa** 13:53
oh no

**barnabasbusa** 13:53
we need mev for that right?

**barnabasbusa** 13:53
but attestations should work fine

**taulepton_** 13:54
yes you need mev if you want a validator with no el to build payloads

**barnabasbusa** 13:54
hm looks like attestations are also disabled tho

**barnabasbusa** 13:54
```
Apr 15 13:53:08.001 WARN  Head is optimistic                            info: "chain not fully verified, block and attestation production disabled until execution engine syncs", execution_block_hash: 0xd1e766ee1524551d8eec37ec946482219d25141babca5c524d007c2e2f553a4f
```

**taulepton_** 13:54
is this with dummy EL?

**barnabasbusa** 13:54
yeah

**barnabasbusa** 13:55
```
Apr 15 13:54:33.002 ERROR Attestation production failed                 err: "Some endpoints failed, num_failed: 2 http://cl-4-lighthouse-dummy:4000/ => RequestFailed(\"Failed to produce attestation data: ServerMessage(ErrorMessage { code: 500, message: \\\"UNHANDLED_ERROR: HeadBlockNotFullyVerified { beacon_block_root: 0x96ff3d96377dbc7a233453a567ed4933ef4840c10cf49ab120fd91ea46978bae, execution_status: Optimistic(0x3dca235bc75adaf3e02e652282f5d796b396e673314e12282de9327d894a5790) }\\\", stacktraces: [] })\"), http://cl-4-lighthouse-dummy:4000/ => RequestFailed(\"Failed to produce attestation data: ServerMessage(ErrorMessage { code: 500, message: \\\"UNHANDLED_ERROR: HeadBlockNotFullyVerified { beacon_block_root: 0x96ff3d96377dbc7a233453a567ed4933ef4840c10cf49ab120fd91ea46978bae, execution_status: Optimistic(0x3dca235bc75adaf3e02e652282f5d796b396e673314e12282de9327d894a5790) }\\\", stacktraces: [] })\")"
```

**taulepton_** 13:55
hmmm I haven't tried with that before

**barnabasbusa** 13:55
but you tried without any el?

**barnabasbusa** 13:55
that worked?

**taulepton_** 13:55
yes

**barnabasbusa** 13:55
hm interesteing

**taulepton_** 13:55
we have CI tests for this exactly

**taulepton_** 13:56
I think the dummy EL breaks things

**taulepton_** 13:56
because FCU etc all get syncing response

**taulepton_** 13:57
I don't think dummy EL makes much sense

**han0110** 13:58
Not really, I think currently we just list what we have supported in `ere-guests` repo.

**taulepton_** 13:59
cool, lets think about how we can introduce some standardisation

**taulepton_** 14:03
also if proof gen is really slow then its possible that the head wont be validated as well. If you just wanna check zk validator nodes then maybe increase slot time or use mock proofs.

**barnabasbusa** 14:06
ok i’ll work on yeeting dummy

**barnabasbusa** 14:06
gonna have something like el_type none

**barnabasbusa** 14:06
I’m using 30s slots

**taulepton_** 14:07
Cool sounds good 👌

**taulepton_** 14:07
I think you’ll also need mev if you want validators to build blocks

**barnabasbusa** 14:10
yeah

**barnabasbusa** 14:10
that’s next step and configurable

**barnabasbusa** 14:16
what do you need to set for el type none in lighthouse?

**barnabasbusa** 14:16
or did you just drop the execution layer connection to be an optional flag?

**barnabasbusa** 14:18
same as jwt?

**taulepton_** 14:24
Just drop the el cli args in lh

**barnabasbusa** 14:24
<@402080271563751435> this now works

**barnabasbusa** 14:24
can I also drop the jwt one?

**taulepton_** 14:24
I believe so yes

**barnabasbusa** 14:25
it usually falls back to something random like localhost...

**barnabasbusa** 14:25
you disabled that in your fork right?

**taulepton_** 14:25
Yes

**barnabasbusa** 14:25
ok I'll cook up a pr now

**taulepton_** 14:25
🙏🙏

**barnabasbusa** 14:25
the dummy el type can completely go away then right?

**taulepton_** 14:25
I will also just confirm this

**taulepton_** 14:26
Yes

**taulepton_** 14:27
<@531934490826768418> these are the lh images we can use for interop

**barnabasbusa** 14:27
oh right we could also try prysm now I guess

**taulepton_** 14:28
https://discord.com/channels/595666850260713488/1451216716062523507/1493977969285398548

**barnabasbusa** 14:28
can prysm cl consume lighthouse proofs too?

**barnabasbusa** 14:29
we shouldn't need 2 zkboost instances right?

**manunlp** 14:29
> can prysm cl consume lighthouse proofs too?
yes

**manunlp** 14:30
> we shouldn't need 2 zkboost instances right?
no. I use 2 zk boosts in my kurto config to really separate the prover and the verifier, to have a more realistic setup.
But a single one, used by all nodes, could be used as well

**barnabasbusa** 14:30
sorry cat walked over the keyboard lol

**barnabasbusa** 14:31
yeah trying to reduce my gpu's load lol

**manunlp** 14:31
However I only tested with the "mock" mode of zkboost

**manunlp** 14:31
(Don't have a GPU)

**barnabasbusa** 14:32
testing with 5090 in a sec

**barnabasbusa** 14:32
😄

**manunlp** 14:32
🔥

**manunlp** 14:33
Be sure to use the latest prysm commit of the `optional-proofs` branch. (Not sure if the pandaops CI already built it)

**manunlp** 14:33
`56cbd4981863e32e2d2fc6a08b78465a380609e8`

**barnabasbusa** 14:34
yeah got 2 more prs to merge first 😄

**barnabasbusa** 14:34
then I will test

**barnabasbusa** 14:34
hopefully in 20 mins

**barnabasbusa** 14:38
https://github.com/ethpandaops/ethereum-package/pull/1358

**manunlp** 14:43
Prysm currently follows the [main branch of the spec](https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip8025/beacon-chain.md#modified-process_execution_payload). Meaning that the CL needs both an execution engine and a proof engine when running with the `--enable-zkvm` flag.

==> It won't work with `el_type: None`

**barnabasbusa** 14:48
hm feels redundant?

**barnabasbusa** 14:49
feels like the execution engine should be optional

**manunlp** 14:49
That's a question that was multiple times debated actually in different discord threads.
To the best of my knowledge (and the current state of the spec), it has been decided to keep both, at least, at the moment.

**barnabasbusa** 14:49
otherwise its very hard to verify that our setup is working or not lol

**barnabasbusa** 14:50
why couldn't the execution engine not become an optional flag?

**barnabasbusa** 14:50
use proofs if can, else fallback if defined

**barnabasbusa** 14:50
whole point of optional proofs

**barnabasbusa** 14:51
if you make it mandatory to have an engine we never gonna see proofs take off lol

**manunlp** 14:51
Can't tell for LH, but if you use prysm with the `--enabled-zkvm` flag without at least one prover on the network, the node will consider all blocks as optimistic and thus won't propose any block by itself

**manunlp** 14:53
https://discord.com/channels/595666850260713488/1451216716062523507/1468659170546024498

**manunlp** 14:53
(more context of the execution engine + proof engine decision)

**taulepton_** 14:59
We plan to keep the EL for optional proofs. The idea is to gather stats and build confidence. We will likely run some with no EL as well to gather stats however the recommendation for the validators on the network will be to run an EL. 

The hope is that by the time mandatory proofs arrives we have the confidence to change the recommendation to no EL.

**taulepton_** 15:00
I do also agree that support no EL is good for testing but we can defer that for prysm to a later devnet if they chose to support no EL.

**barnabasbusa** 15:02
```
docker logs -f cl-3-lighthouse--2e80a5ccd988467d846a5917d4a18b1f
error: the following required arguments were not provided:
  --execution-endpoint <EXECUTION-ENDPOINT>

Usage: lighthouse beacon_node --execution-endpoint <EXECUTION-ENDPOINT> --metrics --proof-engine-endpoint <PROOF-ENGINE-ENDPOINT> --debug-level <LEVEL> --datadir <DIR> --listen-address [<ADDRESS>...] --port <PORT> --http-address <ADDRESS> --http-port <PORT> --disable-packet-filter --suggested-fee-recipient <SUGGESTED-FEE-RECIPIENT> --disable-enr-auto-update --enr-address <ADDRESS>... --enr-tcp-port <PORT> --enr-udp-port <PORT> --enr-quic-port <PORT> --quic-port <PORT> --metrics-address <ADDRESS> --metrics-allow-origin <ORIGIN> --metrics-port <PORT> --enable-private-discovery --allow-insecure-genesis-sync --testnet-dir <DIR> --boot-nodes <ENR/MULTIADDR LIST> --target-peers <target-peers> --proof-types <PROOF-TYPES> <--http|--gui|--staking>
```

**barnabasbusa** 15:02
yeah None just doesn't work

**barnabasbusa** 15:02
so I'm not sure how you tested this before

**taulepton_** 15:06
We use a test framework that spins up a devnet to be used for integration testing https://github.com/eth-act/lighthouse/blob/optional-proofs/testing/proof_engine/src/lib.rs

**taulepton_** 15:06
It’s possible that the cli needs further modification because we spin up from config in these tests.

**taulepton_** 15:07
Let me check this

**barnabasbusa** 15:14
```
Found the issue: --suggested-fee-recipient triggers a clap requirement on --execution-endpoint, even though the help claims it's optional with
  --proof-engine-endpoint. When el_context == None, we need to pass a stub execution-endpoint
```

**barnabasbusa** 15:14
this is probably why it didn't get triggered for you

**taulepton_** 15:16
where is that? On the lh cli? Yes that would make sense

**barnabasbusa** 15:19
can you test my pr?

**barnabasbusa** 15:19
I still can't seem to get attestations flowing

**barnabasbusa** 15:20
`kurtosis run github.com/ethpandaops/ethereum-package@feat/el-type-none --args-file https://github.com/ethpandaops/ethereum-package/blob/ace8843a339152f3ce2ebb492b75b19e20b0923c/.github/tests/1gpu_zkvm.yaml_norun`

**barnabasbusa** 15:20
I keep dropping into optimisitc mode

**barnabasbusa** 15:20
ah maybe the target peers

**barnabasbusa** 15:23
quick devx improvement request, can we start listening on port 3000 on ere server before we run any proofman stuff?

**barnabasbusa** 15:23
we use that port to check liveness and wanna move on the next process

**barnabasbusa** 15:23
otherweise it might take a minute to get started

**barnabasbusa** 15:24
nope thats not it

**barnabasbusa** 15:24
Anyways, I'm not sure why its still not working

**barnabasbusa** 15:25
Thanks for all the GPU support prs btw! They seem to work very nicely!

**barnabasbusa** 15:25
both of them are now merged to main

**taulepton_** 15:26
yes let me take a look at this

**barnabasbusa** 15:26
Gotta log off now

**taulepton_** 15:26
thanks for all the support to get this merged in!


### 2026-04-17

**barnabasbusa** 09:08
<@402080271563751435> were you able to repro the issue where attestations aren't coming in?

**taulepton_** 09:12
Yeah I managed to repro the issue. I recognise there is a divergence to what I tested in CI integration tests and what we test in Kurtosis in your config. In CI the no EL node is just a full node (not a validator) so it works fine and validates the head using execution proofs. I think for no EL validator we need to change some config validation to get it working as validator node currently has hard requirement for EL.

**taulepton_** 09:13
It shouldn’t be too difficult to change. By the way the interop (with EL) between LH and prysm looks good. <@531934490826768418>

**barnabasbusa** 10:23
https://github.com/ethpandaops/ethereum-package/pull/1307 <@466102668138512394> do we still need this pr?

**barnabasbusa** 10:23
Its very outdated now, and I dont wanna look at all the conflicts lol

**barnabasbusa** 10:24
https://github.com/ethpandaops/ethereum-package/pull/1311 <@531934490826768418> do we still need this? We should have zkboost as an additional service component now

**manunlp** 10:25
Nuked

**taulepton_** 10:25
<@412614104222531604> did you release a new version of Dora with proof observability support. I couldn’t find it in Dora deployed via default eth-package.

**han0110** 10:25
no, closed it 🙏

**barnabasbusa** 10:25
yes

**barnabasbusa** 10:25
do you run with  `--image-download always` ?

**taulepton_** 10:25
Ok maybe I just need to force pull

**taulepton_** 10:25
No I didn’t

**barnabasbusa** 10:26
yeah try that

**barnabasbusa** 10:26
<@466006586477772831>

**barnabasbusa** 10:27
once https://github.com/frisitano/consensus-specs/pull/3 is merged in I'll also merge in https://github.com/ethpandaops/ethereum-package/pull/1358

**taulepton_** 10:31
I think some changes might be needed to the eth-package PR to get it working as expected. Even when I tried to deploy without the validator client (validator count = 0) (I.e full node with only proof engine and no execution engine) it still fails and I suspect this is an eth-package internals error rather than lh but not 100% certain.

**barnabasbusa** 10:32
Its possible that there is some internal issue

**barnabasbusa** 10:32
I'm happy to dig in a bit more and try to see the difference

**taulepton_** 10:33
That’d be great. I think you can just set the validator count to 0 and remove the validator config params on some subset of lh nodes to repro. Awk right this sec so can’t share config but should be easy to implement yourself.

**taulepton_** 10:37
<@466102668138512394> do we need to make some changes to the ethereum package to enable zkboost tracing / open telemetry by default?

**han0110** 11:05
if tempo is enabled, the tempo endpoint will be set automatically, like [this](https://github.com/ethpandaops/ethereum-package/blob/main/src/zkboost/zkboost_launcher.star#L182-L184)

**taulepton_** 11:06
got it so we should just add it to additional services in https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/8gpu_zkvm.yaml_norun and https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/1gpu_zkvm.yaml_norun right? I already see you added it in https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/zkboost.yaml.

**han0110** 11:13
yes

**barnabasbusa** 11:36
https://github.com/ethpandaops/ethereum-package/pull/1359


### 2026-04-20

**barnabasbusa** 08:24
<@466102668138512394> <@402080271563751435> should dummy proofs now work in latest ethereum package without a gpu?

**taulepton_** 08:24
Yes

**barnabasbusa** 08:24
<@335401151711412224> is our new intern, trying to experiment without a GPU

**taulepton_** 08:25
One moment I’ll fetch params

**taulepton_** 08:26
https://github.com/eth-act/lighthouse/blob/optional-proofs/scripts/local_testnet/network_params_eip8025_zkboost.yaml

**barnabasbusa** 08:26
can we upstream this to ethereum apckage pls ?

**taulepton_** 08:26
Yep

**taulepton_** 08:27
AFK this second but can see to it in an hour or so

**barnabasbusa** 08:27
<@335401151711412224> can you pls give this one a try?

**taulepton_** 08:27
Pleasure to meet you <@335401151711412224>  🙂

**chotuchaiwala** 08:30
hello everyone, happy to be here and looking forward to working togethere

**chotuchaiwala** 08:44
yep, I see the proofs in the proofs section, thanks <@402080271563751435>

**taulepton_** 08:45
Most welcome 🙏 feel free to ping me if you have any questions etc

**barnabasbusa** 12:32
<@402080271563751435> did you change smth?

**barnabasbusa** 12:32
I'm getting the same error now even tho the suggested fee recipient is set

**taulepton_** 12:36
nope I didn't fix the no EL validator yet. Currently only support no EL full node (CL with no validator client attached and no EL attached).

**barnabasbusa** 12:36
oh right there is another circular dependency issue with builder flag

**barnabasbusa** 12:36
lol

**barnabasbusa** 12:36
so I'm trying to make sure the client without an EL will be able to still build blocks by enabling flashbots builder

**barnabasbusa** 12:37
but this auto appends --builder

**barnabasbusa** 12:37
The --builder flag requires --execution-endpoint. And in your config, the el_type: None participant is getting  --builder=http://mev-boost-3-lighthouse-none:18550 appended (because MEV is enabled globally), which then requires --execution-endpoint.

**barnabasbusa** 12:37
can you disable this in your fork please?

**taulepton_** 12:37
yep I can do

**taulepton_** 12:39
I'll keep you updated when the tag is built. Shouldn't be long

**barnabasbusa** 12:39
I have also added minimal-spec to your dockerfile in our image builder

**barnabasbusa** 12:39
so we can test shorter epochs and slot time if needed

**barnabasbusa** 12:39
this should help making our flashbots workflows faster

**taulepton_** 12:40
perfect. how is minimal-spec used in your workflows? I've used it in lh for my integration testing as well. Is it the minimal spec that allows for slot configuration?

**taulepton_** 12:43
https://github.com/ethpandaops/ethereum-package/pull/1363/changes#diff-096be7eea74c1c090f3d92d2d8a468ebf09ddc67ce0cd02bcfe9ed932c480aae

**barnabasbusa** 12:44
it does 8 slots / epoch

**barnabasbusa** 12:44
https://github.com/ethpandaops/ethereum-package/pull/1363/changes#r3110677376

**barnabasbusa** 13:03
https://github.com/eth-act/lighthouse/pull/33 <@402080271563751435>

**barnabasbusa** 13:08
btw from gloas forward, if we assume that every slot will receive a p2p bid, we could technically run this without mev boost right?

**taulepton_** 13:45
merged. you can trigger a build now

**taulepton_** 13:46
yes that sounds correct to me. The builder is enshrined in the protocol in ePBS.

**barnabasbusa** 13:46
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/24670098247

**barnabasbusa** 14:22
testing now

**barnabasbusa** 14:49
```
Apr 20 14:49:03.001 WARN  Head is optimistic                            info: "chain not fully verified, block and attestation production disabled until execution engine syncs", execution_block_hash: 0xc71e3f6821e84bc68d3cbccb0e0db259f9d7bb697ece5ddf743e6f7ea1e2bd76
Apr 20 14:49:03.001 INFO  Synced                                        peers: "3", exec_hash: "0xc71e3f6821e84bc68d3cbccb0e0db259f9d7bb697ece5ddf743e6f7ea1e2bd76 (unverified)", finalized_root: 0xdfe7f81bd6aa749a8692255d3c3eea9dc1ab5b14753e143ddf4dcdf3c53d5610, finalized_epoch: 1, epoch: 5, block: "0x8be63be9ef05382251001b96b0e4e22ba578cefae71db7f563a3d5c789f55f52", slot: 46
```

**barnabasbusa** 14:49
I'm still stuck in this

**taulepton_** 15:14
do you have the kurtosis command so i can recreate

**han0110** 15:39
<@412614104222531604> Is there a way in kurtosis to inspect the label of a docker image when planning? I'm thinking to attach the ere version as label of zkboost image so it can auto resolve (if not I'd fallback to use `read_file` to fetch and parse the `Cagro.toml` in zkboost repo as a workaround)

**taulepton_** 15:42
is the label part of the image definition?

**taulepton_** 15:42
maybe you can parse it

**taulepton_** 15:43
```
  zkvms:
    - kind: ere
      proof_type: reth-zisk
      image: ghcr.io/eth-act/ere/ere-server-zisk:0.6.1-cuda
      program_url: https://github.com/eth-act/ere-guests/releases/download/v0.7.0/stateless-validator-reth-zisk
      port: 3000
```

`zkvms.image.split(":")[1]`?

**han0110** 15:44
ah I mean given a `zkboost` image, we can use `docker buildx imagetools inspect` to insepct the label to resolve the tag for the `ere-server-zisk`, so we don't need to specify it in the yaml file

**taulepton_** 15:47
Ahhh right I see that makes sense

**han0110** 15:57
because each zkboost is built with specific version of `ere` (server) and `ere-guests` (guest program) so both version can be set as label in zkboost image.

so the minimum gpu config will look like:

```yaml
additional_services:
  - zkboost
zkboost_params:
  zkvms:
    - kind: ere
      proof_type: reth-zisk
      gpu:
        device_ids: ["0", "1", "2", "3"]
    - kind: ere
      proof_type: ethrex-zisk
      gpu:
        device_ids: ["4", "5", "6", "7"]
```

where the shared memory and ulimit will be auto set if it's zisk (others don't need), and the `image` and `progam_url` will be auto resolved if no override

**han0110** 15:58
And I assume the minimum config (no `zkvms` configured) will spin up some mock zkvms instead of gpu ones?

**barnabasbusa** 16:06
https://github.com/ethpandaops/ethereum-package/blob/feat/el-type-none/.github/tests/1gpu_zkvm.yaml_norun

**barnabasbusa** 16:06
this is what I’m testing now

**barnabasbusa** 16:06
with this branch

**barnabasbusa** 16:07
you can run like this a specific branch


### 2026-04-24

**han0110** 04:31
Opened a PR https://github.com/ethpandaops/ethereum-package/pull/1368 to update zkboost to `v0.6.0` , now it supports the auto resolution for Ere `image` and `elf_url` (renamed from `program_url`), it's resolved by reading the `Cargo.toml` of zkboost repo. Also add the default zisk `shm_size` and `ulimits`, the gpu configuration now only require the device count or ids (like shown above).


### 2026-05-02

**qu0b** 13:13
Whats the point of supporting multiple proof types in a single kurtosis network? Are validators expected to validate different proof types?

**qu0b** 13:14
Shouldn’t each kurtosis invocation have one global proof config?

**barnabasbusa** 16:15
did you guys change something lately in ere? https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/25255900272/job/74055167748#step:4:1 

imgs aren’t building anymore

**taulepton_** 16:22
yes they are. the idea is that we have proof diversity, you can consider this similar to client diversity.

**taulepton_** 16:22
There may have been some changes related to Hans PR above but I'm not certain of this

**barnabasbusa** 16:25
https://github.com/ethpandaops/eth-client-docker-image-builder/blob/master/ere-server-zisk/build.sh

this is the build script we are using

**barnabasbusa** 16:25
i can see if any updates are required

**taulepton_** 16:30
I would defer to Han on this I’m not aware. Maybe the ere repo would shed some light

**qu0b** 17:05
Are these just dummy proofs? Or how is a local multi proof setup realised?

**taulepton_** 17:06
Both dummy and gpu. There is one service / container per zkvm prover (ere server) with gpus assigned to each service. Zkboost service acts as a middleware between client <-> ere provers with standardised interface

**taulepton_** 17:08
For dummy there is no ere service and zkboost produces dummy proofs itself

**qu0b** 17:08
So with 1 GPU 5090 i can run multiple prover backends?

**taulepton_** 17:09
I don’t think you can do partial assignment of gpu to a prover backends. You would need n gpus to serve n prover backends at the minimum. In practice if you want real time proving you will likely need more than 1 gpu per prover backend

**taulepton_** 17:12
I may be wrong about partial assignment as I haven’t tested it. However in practice I doubt we’d use it unless proof gen gets efficient enough to not require multiple gpus per prover backed

**taulepton_** 17:12
It should be noted that we want to produce different proof types in parallel

**qu0b** 17:17
So for locally testing multiple proof types I would need multiple GPUs. At that point id rather have proving as a service than running it locally

**taulepton_** 17:42
It’s likely proof providers will emerge. For those that want to operate their own infra they can do. Providers can censor, having an open source solution with easy deployment addresses the censor concern

**taulepton_** 17:43
Why do you want proving as a service for testing?

**qu0b** 17:46
I just want to better understand what the expectations are for clients that want to run this as we can’t expect everyone to have multiple GPUs to run a network locally but we can very well assume one GPU and we should focus not only on optimizing for our personal case but also keep in mind to make it as accessible as possible to others for testing

**taulepton_** 19:09
Yep that was the ambition with the Kurtosis/Ethereum package integration. There are two “beacon node types” proof generating nodes and proof verifying nodes. Multiple beacon nodes can connect to a single zkboost proof generator/verifier backend. If you don’t have a gpu then run with mock mode set on zkboost in the params file. Open to suggestions on how we can improve this.

**taulepton_** 19:11
We had designed this to be generic but it’s possible there’s use cases we don’t cover. Keen to collaborate further with pandaops to surface and unlock these use cases.

**chotuchaiwala** 19:12
Thanks for this, just to be clear, the single zkboost instance still needs a dedicated ere-server and GPU(s) for respective proof type, right?

**chotuchaiwala** 19:13
In ere proofs*

**taulepton_** 19:14
Yes that’s correct, if you want to generate real proofs. If you are happy to use mock proofs then you only need zkboost - no ere required.

**chotuchaiwala** 19:14
Thanks 🙏

**taulepton_** 19:17
ere server = zkvm prover backend. Proof type = prover backend + guest type. I.e Reth-zisk = zisk zkvm + reth guest program. ethrex-zisk = zisk zkvm + ethrex guest.

**taulepton_** 19:17
So in practice you can have multiple proof types from a single ere backend

**taulepton_** 19:17
Just different guest programs

**chotuchaiwala** 19:18
Can we swap the EL guest program during runtime?

**taulepton_** 19:18
Would be good to determine some concrete test cases, metrics and auxiliary information we would like to observe / assert so we can build with this in mind

**taulepton_** 19:18
You can specify the guest via the api request argument

**taulepton_** 19:19
But you have to specify the guest at startup such that the circuit can be downloaded

**chotuchaiwala** 19:19
So for example: no zisk-reth -> zisk-ethrex swap once the ere server is up and running?

**taulepton_** 19:20
You specify support for both of them at startup so that both the circuits can be fetched. Then for each proof request you specify which guest to use.

**taulepton_** 19:22
If you are having trouble operating the stack / it’s not easy to use please let me know of the challenges you’re experiencing so we can get them resolved.

**chotuchaiwala** 19:22
No troubles yet, just making sure I am getting things right. The examples have been quite helpful.

**taulepton_** 19:23
Based on our discussions it seems like maybe we’re lacking some documentation that digs into the details we have discussed here?

**chotuchaiwala** 19:24
Agree on this

**chotuchaiwala** 19:24
If you want I can draft things up and you can review them

**chotuchaiwala** 19:24
Or if you want to cook those up yourself that'd be great too

**taulepton_** 19:25
That would be great, thank you! Where do you plan to add the docs?

**chotuchaiwala** 19:26
Honestly, I have no idea where exactly we keep our docs

**taulepton_** 19:28
I think we can add some additional documentation to the etheruem package

**chotuchaiwala** 19:29
Sounds good to me, lets see if others feel the same

**taulepton_** 19:33
I’m keen to assist with pushing this effort forward so let me know what your plans/thoughts are and we can discuss how we can assist to support progress

**chotuchaiwala** 19:35
Sure, lets do it

**qu0b** 22:24
where are guest resources allocated if any?

**taulepton_** 22:27
https://github.com/eth-act/ere-guests

**taulepton_** 22:27
Or did you mean something else?

**qu0b** 22:29
does this allocate and resources on the gpu or just use the ere prover backend?

**taulepton_** 22:31
Ahhh I see you mean computational resource

**taulepton_** 22:32
https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/8gpu_zkvm.yaml_norun

**taulepton_** 22:32
See this Ethereum package example

**taulepton_** 22:32
See zkboost params at the bottom of the file

**qu0b** 22:32
why do you split the devices

**taulepton_** 22:33
So we can generate proofs in parallel

**taulepton_** 22:33
The rule is that’s Payload is considered valid when we have at least n valid proofs for a payload

**taulepton_** 22:33
n is still tbd

**qu0b** 22:34
but you could use the same device range for both ethrex zisk and reth zisk in theory?

**taulepton_** 22:35
Hmmm I think it would be a slightly different configuration. In this case I think we are actually spinning up separate services for etherex-zisk and Reth-zisk. Instead I think we should be able to have a single ere zksk server with both guests supported

**taulepton_** 22:35
We haven’t done a huge amount of testing with different gpu configurations and prover backends

**taulepton_** 22:36
We are still waiting for EF on-prem gpus to become available to unlock this

**qu0b** 22:36
but in theory yes?

**taulepton_** 22:38
If you use a the same prover backed (e.g. zisk) then I believe so yes but I would defer to <@466102668138512394> and <@774033563732541451> who are the primary maintainers and subject matter experts of zkboost and ere

**qu0b** 22:38
thanks


### 2026-05-03

**han0110** 04:00
It's a new release on upstream that cause Ere script fails, will update Ere tomorrow to fix that

**han0110** 04:48
We can add support of single Ere server instance with multiple ELFs, but it'd require a starting cost when swapping ELF every time.

Sharing the same GPU for multiple Ere servers is doable for ZisK in theory, for other zkvVMs I'd need to check a bit.

**chotuchaiwala** 05:59
Are there any tests done around this cost? Also what's special about zisk that it allows for multiple ere servers, should be an interesting read.

**han0110** 06:05
ZisK allows configure the amount of cuda stream to use, configuring it to smaller number would probably allow multiple prover sharing the same GPU (haven’t tested yet tho)

Other zkVMs might also support this kind of config to address GPU with smaller memory

**han0110** 06:06
Will try to measure the ELF setup cost and get back here

**taulepton_** 06:24
Are you sure we even want to spend time on this?

**taulepton_** 06:25
Because for real time proving we need multiple gpus anyway

**han0110** 06:32
Getting the ELF switching cost should be a quick task, but agree that for production usage we probably don’t want to share a GPU between provers

**taulepton_** 11:20
<@577788234810130432> <@412614104222531604>  how can I learn more about the testing process? I'm new to EF and would like to get up to speed such that I can foresee what we will need to support testing efforts. Does the testing process fall in the remit of the pandaops team or who are the teams / stakeholders that I should get in touch with.


### 2026-05-04

**qu0b** 10:39
<@402080271563751435> This is a great question but i'd rather like to defer from documentation to an initial methodology about how it makes sense to go about testing. I'd also like to keep it short and simple. The more developers you have using your software, the easier you make it to recreate bugs, the more issues you will catch before things go to production.

**taulepton_** 10:44
How would you propose we address this? I'm mindful that introducing the prover brings new considerations and context that many will be unfamiliar with. I can put together a doc that provides an overview to fill the context gap for users. Following that, I'm wondering if it would be useful to have a forum or breakout call to explore testing architecture/patterns that fit well and to provide the capability to observe/test what we want to build confidence in.


### 2026-05-05

**qu0b** 09:19
> How would you propose we address this?

There is a understanding gap for sure also on my side, but I wouldn't put too much work into documentation before the specs are more mature / merged / released and then in general write comments with references to the spec in kurtosis with example configurations. 

I noticed that Kurtosis README also dones't have any information yet on running zkboost.

**qu0b** 09:19
what confused me currently is why the CL side needs ere-servers at all? I thought the verification process is lightweight and can happen on the CPU

**qu0b** 09:28
I let claude hack something together during my research, maybe i'm missing something though.

<https://github.com/eth-act/zkboost/pull/61>

**qu0b** 09:36
<https://github.com/ethpandaops/ethereum-package/pull/1385>

**han0110** 09:56
It’s mainly because previously we don’t have the program vk released, which requires prover to generate, so we use the same ere-server to serve the verifier.

But now we have program vk released so the verifier mode in zkboost makes sense (I also have an unfinished branch for the same thing locally, but stuck at some point because some verifiers can’t be built together)

Will review the PR soon (did a quick check and it looks nice, thanks!)

**barnabasbusa** 10:06
I'm still a bit confused about the usage of zkboost.
Assuming that the proofs will be gossiped on p2p, why can't we just bake in the verifier logic into the CL client?

**han0110** 10:11
Right I think that’s the ideal situation, in Ere we provide verifier built for CL languages (like rust 4844 crate).

For ZisK they provide simple verifier crate so I believe it’s doable, but haven’t checked for other zkVMs (some have their prover together in the same crate, not sure if it’s easy to do such build), will try to dig deeper these days.

**barnabasbusa** 10:19
I think it would make sense to completely split out the verifier from the zkboost

**barnabasbusa** 10:19
zkboost-verifier or smth

**barnabasbusa** 10:19
otherwise if its a single binary it might confuse ppl

**chotuchaiwala** 10:20
ere does have verifier too ig

but from what I understood, it's GPU only rn

**han0110** 10:20
You mean a separate server that only does verification? Or a lib that can be compiled for other languages?

**chotuchaiwala** 10:20
shouldn't ere be the unified proving/verification hub no matter the zkVM?

**barnabasbusa** 10:21
isn't the point that there should be no single point of trust?

**barnabasbusa** 10:21
but that the client would be able to verify the proofs?

**barnabasbusa** 10:22
if we now rely on the ere to create and verify the proof, then the whole thing will be a centralized trust me bro group

**chotuchaiwala** 10:23
in the case we use verifier package/crate(like that of zisk), each client would need to add verifier for each zkVM(assuming all zkVMs give that in the first place), then there should be some mapping that tells what proof is which type and its respective verifier would be called

**chotuchaiwala** 10:24
wont validators run their own eres?

**barnabasbusa** 10:24
eres would require GPUs no?

**chotuchaiwala** 10:24
for proving yes, for verification idts

**han0110** 10:25
For verification it doesn’t need GPU

**han0110** 10:27
I think the CL can also try to integrate specific zkVM verifier to bypass Ere for sure, as long as the zkVM version and ELF is matching

**barnabasbusa** 10:29
I think there is a huge trust element here in ere. If we rely on the validity of the proofs on the same tool that generates them

**barnabasbusa** 10:30
I think clients adding the verifier logic into their own client, even if it means 6 or however many different verifiers, would help us unlock a much higher level of confidence that the proofs that are generated are actually genuine.

**han0110** 10:34
Yeah that makes sense, in Ere we only provide the reference usage/impl of prover/verifier. In production I think people will not use Ere to do proving as well, instead a more customized proving pipeline might be more realistic.

**qu0b** 11:45
Yeah, I think <@412614104222531604> is making a really good point here that we should work towards.  It also caused a lot of confusion for me, but thanks to <@335401151711412224> I managed to dig a little deeper and it helped me understand the status quo better (ere-server for verification). Its untenable that clients need to launch the full prover stack just for verifications, these are the kinds of bottlnecks we need to get rid of <:thumbsup_FF:1035907684362371102>

**jsign** 12:11
Yes, this is an important point that needs to be properly understood -- sharing here a bit my thoughts.

Regarding generating proofs, I suspect, as Han said, that most of the proofs will be created without ere by sophisticated builders/provers. Simply because they will keep optimizing forever the proving process since it is costly. And maybe these tools won't be OSS. 
But even for the proving case,  for me is very important that there is something open source that is as easy as possible and well-documented to generate proofs for the rest of people. Although for proving we need 1 out of N assumption, we need the "1'" to be doable by a mortal.  (This wasn't part of the point above, but I like to highlight this too). 

Reg verification which was the point above, I agree that is prob the most important part for most of the network, and I see it in "stages":
- Short term, we are using zkboost mainly as a way to facilitate infrastructure given that zkVM teams don't have verification libraries for all languages... so integration can be quite hard. I think we are using this now mainly to not be blocked by this current reality.
- The next stage would be CLs using zkVM verification libraries directly inside their software... being because zkVMs have libs for each language, or all languages call C-like libraries build in whatever way. and ofc audited.
- And the ultimate (and best) level, is not relying on zkVM teams software, and having clear specs on how the verifier should work so can be independently implemented. Cody from our team has been exploring this by trying to come up with python specs for openvm and zisk, which has allowed to get closer to an independently built verifier for both ([openvm](https://codygunton.github.io/openvm/_modules/protocol/stark.html#verify_stark) and [zisk](https://codygunton.github.io/pil2-proofman/_modules/protocol/verifier.html#stark_verify) examples). This would remove trust from zkVM teams.

**barnabasbusa** 12:17
> short term: 

this assumes that zkboost itself has the verifier binary included right? Which it currently doesn't have ? Not until pr 61 is merged right?

**chotuchaiwala** 12:17
61 adds zisk verifier only

**barnabasbusa** 12:21
Any reason these specs are separate from consensus specs?

**barnabasbusa** 12:22
I feel like it would make sense to migrate them there, under the same EIP number as optional proofs

**jsign** 12:22
All the proof verification logic is already in ere. zkboost for verification would be mainly an HTTP-API wrapper, so supporting any zkVM that already exist in ere should be quite easy.
I haven't been following latest zkboost work lately, Han might correct me on next steps

**barnabasbusa** 12:23
Asking anyone to run ere to run the verifier seems wild imo

**chotuchaiwala** 12:23
Would it be a good idea to decouple zkboost for prover and verifier as suggested above?

**jsign** 12:23
I think Cody's work is still in early stages, since he is trying to come up with tehse specs by reverse engineering the code which is very complex. He has tried to get some help from zkVM teams directly to validate and improve on spec-ing things out

**han0110** 12:24
Yes we need PR 61 and other verifier libs directly integrated into zkboost without using Ere

**chotuchaiwala** 12:25
What if ere can allow for a verifier only mode that doesn't even need GPUs?

**jsign** 12:25
But to verify proofs with ere you don't need a GPU

**barnabasbusa** 12:25
[attachment: aqyet2.png]

**chotuchaiwala** 12:26
Yes, but if I remember correctly the initialisation is still using GPUs rn(plz correct me if I am wrong)

**chotuchaiwala** 12:26
Tho there is a CPU mode in some enum

**barnabasbusa** 12:26
but you still need a 5.7GB docker image?

**barnabasbusa** 12:26
[attachment: Screenshot_2026-05-05_at_14.26.43.png]

**han0110** 12:27
Sorry for all the confusion 🙏

Ere provides 3 things:
1. Prover Rust library to do prove
2. Verifier Rust library to do verify
3. `ere-server` as a docker image wrapping 1 and 2 as http endpoints.

Currently zkboost uses 3 to do verification, and PR 61 is integrating 2 into zkboost directly.

**barnabasbusa** 12:27
currently, in the kt world, we pass gpu to ere

**jsign** 12:27
No. The dashboard i generate here https://eth-act.github.io/zkevm-benchmark-runs/verification/ is measuring verification times in CI with a devops ci runner that mimicks validator node hardware

**barnabasbusa** 12:28
I'd actually prefer if ere's scope was reduced to only do 1 and expose the proofs via p2p not http

**barnabasbusa** 12:29
sorry for suggesting such large arch changes lol

**jsign** 12:29
yes, but the point before was about gpu needs. i agree the GiBs need can be annoying and not sure how much can be compessed

**han0110** 12:29
Currently in `ethereum-package` if we don't specify gpu `count` or `device_ids`, it'll spawn `ere-server` without needing gpu, which runs a more lightweight image (without cuda runtime)

(with cuda the image will have `-cuda` suffix like `ghcr.io/eth-act/ere/ere-server-zisk:0.8.1-cuda`, without it'd be like `ghcr.io/eth-act/ere/ere-server-zisk:0.8.1`)

**barnabasbusa** 12:29
oh okay thanks for clarifying this

**chotuchaiwala** 12:30
If if a zkboost params zkvm is given even tho not proofs for that zkvm are generated or verified it still takes up all the GPU memory for that zkvm, is that intended behaviour

**barnabasbusa** 12:30
still if ere creates the proof, and ere verifies the proof, is like running a geth only network. If geth produces a bad block, and only geth verifies, it will basically agree on it, as the bug most likely will be present in the builder and verifier code path too.

**han0110** 12:32
Yes, that's expected, currently all zkVMs pre-allocated the gpu memory before proving.

**jsign** 12:32
agree. my response to this is the three last bullets in my message above [here](https://discord.com/channels/595666850260713488/1458850378241151170/1501194532878811236)

**barnabasbusa** 12:34
I think writing the spec for the verifier should be high on the prio list

**barnabasbusa** 12:35
<@774033563732541451> can you add cody to this thread pls? Not sure which is his discord

**jsign** 12:36
Yes, agree on that. I think Cody is trying to come up with reverse engineering the code, but i think he needs help from teams which also might not have much time given they don't have formal funding from our side.. so i think can be hard to ask for more things 😅

**jsign** 12:36
sure is <@548167259521286175>

**jsign** 12:38
<@548167259521286175>, context for you: maybe try to read starting from May 5 forward.

**codygunton** 13:08
OK, so, the point being made is that we might want a diversity of implementations of verifiers. We've spoken a lot about having a diversity of provers, but implicitly we've always planned to that each zkvm vendor would ship a single verifier for its prover. <@412614104222531604> do you find this problematic, even in the situation where we have some k of n setup with n >= 3? How much of your (and others') concern is just that the canonical verifiers are all packaged together by ere?

**codygunton** 13:13
Regarding speccing, after conversations with several people the conclusion was that it's acceptable for the purposes of CL testing to just FFI to the prod verifiers and consider the verifier specs out of scope for the CL specs, the argument being that nobody is going to implement a verifier from the CL specs. Independently, we (testers, auditors, fv engineers, and others) need to understand the proving systems, so I made python implementations. If there is a need for python specs, those could be used. I am in favor of a paradigm where the zkvm teams maintain executable specs, in fact I'd prefer these over white papers.

**codygunton** 13:23
Another dimension to this is Lean. The library ArkLib and its friend CompPoly are being developed so that we can write specs in Lean and then actually have machine proofs that the protocols are secure. Hax is being developed to extract the Rust verifiers to Lean so that we can have a machine proof that the Rust code actually matches the Lean spec. Proof != perfect assurance, but the proofs are meaningful, they provide precise quantification of our assumptions, and maintaining the fv invariant is a stronger form of updating an uncoupled literate spec, or a loosely coupled but testable python spec. I think Lean stuff is not all that far off, and actually this weekend in Rome I'll attend a day-long conference on ArkLib where I hope to get a better sense of the development timeline. I think there's a reasonable chance this is all ready in time for optional proofs, but also I feel intermediate steps are reasonable.

**codygunton** 13:24
Final point on portability--afaik Ethproofs continues to require the zkvms to ship WASM verifiers. Idk if that's much of an improvement relative to rust verifiers, maybe?


### 2026-05-06

**taulepton_** 15:15
I agree that we should not consider zkBoost or ere as the only implementations capable of verifying or generating proofs. For verification, we planned to have a binary with various bindings that we can import directly into the CL (similar to kzg verification). There would be no requirement for an external proof node unless you wanted to generate proofs. We have created an `execution-proofs-APIs` repo that defines the specification (not yet landed) for the proof node interface. `zkboost` is a reference implementation of this spec, but we encourage others to be developed.

**barnabasbusa** 15:35
curiuos about how client teams wanna process these proofs too

**barnabasbusa** 15:35
I still think having to run the EL side by side will reduce the 'pressure' on CL teams to add verification logic native to their client

**barnabasbusa** 15:35
as everyone just gonna say, whats the benefit?

**jsign** 16:03
You mean in the stage of "optional" proofs instead of "mandatory" ones?

**barnabasbusa** 16:37
yes

**jsign** 16:53
I think the main argument for us proposing 8025, is that it helps a lot many actors gain experience in a big architectural change for Ethereum while trying to minimize risk as much as possible (i.e. 8025 is designed so that proof validation is not consensus-critical at this stage).

Still asking people to run the EL is related to minimizing risk, and is not tied to the final value trying to be delivered (i.e. mandatory proofs).

I would actually like to be very clear that we do not want the whole network to opt in here, so actually see these recommendations of still recommending running ELs as the right friction to keep the risk low. If everyone YOLOs on being a zkvalidator, we would be putting the network at risk.

I also think there are other "reality challenges" of this not being "formalized" in scheduled EIP. For example, for the execution-specs for the guest program and execution witness generation, I had to add many new features to the testing framework and tooling. Unless EIPs are proposed, is quite hard to justify teams allocating some resources to start making necessary changes of these with time and keep things maintainable with al lthe rest of things that are happening. Same with EL and CL changes.

I think this eip mentioning something optional is an exception mostly related to the ambitious proposal of this change.

So i agree with you this "optional thing" can have some effects of CLs not being motivated to go all in into what we would desired immediately, but maybe that can be seen as a feature and not a bug (although can feel somewhat contradictory).

(Sorry for my long messages -- i tend to write too much sometimes trying to be clear, which might be annoying 😅 )


### 2026-05-07

**manunlp** 14:51
<@412614104222531604> is there a way not to connect the BN at any EL at all in kurto?
I used the `dummy` EL, but there is still in the BN flag:
```
--execution-endpoint=http://el-4-dummy-prysm:8551
```

(Not a big deal however)

**barnabasbusa** 14:59
https://github.com/ethpandaops/ethereum-package/pull/1358 check out this PR

**barnabasbusa** 14:59
and use `el_type: None`

**barnabasbusa** 14:59
but if you test this, you going against the spec 😂

**manunlp** 14:59
I like to live dangerously

**manunlp** 15:00
You still have the choice haha
```
--zkvm=execute-and-verify
```

or
```
--zkvm=verify-only-yolo-the-spec
```

**manunlp** 15:13
It works, thanks!

**taulepton_** 21:12
providing guidance on how to violate the spec? How dare you! 😂 😂


### 2026-05-08

**parithosh** 07:42
`--zkvm=optimistically-follow-spec`, there, not it sounds like you're following the spec even when you aren't 😄


### 2026-05-11

**manunlp** 15:52
<@402080271563751435> did you implement the "verifier only" mode in kt?

**manunlp** 15:54
If so, is the node in verifier only mode able to propose block? (Using a builder)
If so, can you share the kt config you used?

**taulepton_** 16:02
No I didn’t implement that in Kurtosis. I use an integration test rig in lighthouse for this test.

**manunlp** 22:35
<@412614104222531604> block proposed by a node without EL (builder mandatory on fulu)

**manunlp** 22:35
[attachment: image.png]

**manunlp** 22:35
Could we merge https://github.com/ethpandaops/ethereum-package/pull/1358?

**manunlp** 22:35
(CI is red)

**manunlp** 22:36
The main issue however on Fulu (won't be the case with gloas) is builders tend not to send any bid if no tx.
No bid ==> no getPayload => No payload => no block at all

**manunlp** 22:37
With gloas a beacon block without a payload will be fine


### 2026-05-12

**barnabasbusa** 08:49
is your implementation based on top of gloas?

**manunlp** 10:15
nope, on top of fulu

**barnabasbusa** 10:22
this is merged


### 2026-05-14

**chotuchaiwala** 18:03
Hey,
If I configure `el_type: reth` but `proof_type: ethrex-zisk`, will it work? Or does the proof_type prefix need to match the EL client providing the witness?
It seems to work in our testing - proofs generate and verify successfully. Just want to confirm this is expected and not accidental.


### 2026-05-15

**han0110** 02:08
EL is only used for fetching the execution witness by zkboost, and zkboost convert it to zkVM input for different `proof_type`, so it's expected to work I think.

**taulepton_** 11:26
Let me know if you have any problems

**chotuchaiwala** 11:41
No issues till now, I had el set to reth and saw ethrex-zisk and reth-zisk both generating proofs just fine and wanted to clear that up that's expected behaviour


### 2026-05-18

**chotuchaiwala** 15:14
Wrote up this doc for zk proving setup, would be great if folks could have a look and review it. Planning to add this to panda docs
[attachment: zkboost.md]

**chotuchaiwala** 15:15
<@402080271563751435>

**taulepton_** 15:36
do you have a link i can see it?

**chotuchaiwala** 15:56
It's a private repo 😕

**han0110** 16:37
Just reviewed it (by hackmd.io btw), in the diagram `ere-verifier` not in `zkboost` is a bit confusing initially (but I can see the explanation in the following notes), otherwise this looks really pretty clear to me! The `zkboost` param part also looks correct to me. 

(btw I found [the comment in this example](https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/examples/zkboost_in_process_verifier.yaml#L12-L14) can be removed, the latest `zkboost` image should support in-process verifier for all zkVMs, no need to do custom build anymore)

**chotuchaiwala** 16:46
The idea for separation was to show request flow(esp since there's the verifier-crate now, which can allow to have a separate verifier only node down the line) but if you suggest to have that within zkboost block, that would be fair too

**chotuchaiwala** 16:46
yes, the comment was made when the zkboost zisk-verifier PR was up, will fix


### 2026-05-19

**han0110** 03:45
make sense!

**chotuchaiwala** 07:32
hey,
I was wondering if we plan to allow zkboost latch opto proving networks like SP1 network, boundless or more?

**chotuchaiwala** 11:16
https://github.com/eth-act/lighthouse/pull/36

**han0110** 14:16
So far we only have SP1 `ere-server` supports network prover, you can try `ere-server --elf-path <elf-path> network --endpoint <endpoint> --api-key <api-key>`, but I never tested that before because I don't have an api key 😅

**chotuchaiwala** 14:19
neither do I lol, will check that out


### 2026-05-20

**chotuchaiwala** 09:17
https://ethpandaops.io/docs/tooling/zkboost/

**chotuchaiwala** 09:21
also spotted this small bug in ligthouse 8025 fork

**taulepton_** 14:35
Thanks for this! I've triggered a ci run on the pr. If everything is green lgtm

**chotuchaiwala** 18:23
there are some CI fails unrelated to the changes I made(vul scans)


### 2026-05-21

**taulepton_** 09:12
Will take a look 🫡

**taulepton_** 09:15
<@335401151711412224> what are you working on at the minute? How does your capacity look? I notice you have good understanding of the proof node api and we would like to create specs for it here https://github.com/eth-act/execution-proofs-api which follow a similar standard as https://github.com/ethereum/execution-apis. Wondering if this is something you would be interested in doing?

**chotuchaiwala** 09:53
sounds interesting, mostly doing parallel tooling rn to make running, testing and profiling the zk proving stack. I think I can pick it up. Feel free to drop any additional requirements or context that might help

**taulepton_** 11:23
Perfect! I'll write up an issue and shoot it over to you.

**taulepton_** 13:04
<@335401151711412224> https://github.com/eth-act/execution-proofs-api/issues/2. Let me know if anything isn't clear


### 2026-05-28

**chotuchaiwala** 19:42
https://github.com/eth-act/zkboost/pull/65

Can you please have a look at this


### 2026-05-29

**han0110** 06:33
Reviewed and merged, thanks!

**chotuchaiwala** 07:47
thanks

**chotuchaiwala** 10:30
are the new ere-guests(`v0.11.0`) incompatible with current zkboost(`v0.7.0`)?

**han0110** 10:34
Yes there is some SSZ spec changes in `ere-guests@v0.11.0` so `new_payload_request_root` will be mismatch for Ethrex. the next release of `ere-guests` should  fix that ([this PR](https://github.com/eth-act/ere-guests/pull/50) specifically)


### 2026-06-03

**chotuchaiwala** 13:33
is there a comparative run done for various zkvms and perhaps el+zkvm combinations and their performance?

**taulepton_** 13:36
<@335401151711412224> https://eth-act.github.io/zkevm-benchmark-runs/

**taulepton_** 13:36
Soemthing like this?

**chotuchaiwala** 13:37
yep, I forgor 💀 this existed, thanks!

**chotuchaiwala** 13:41
are the proving results only with zisk tho?

**taulepton_** 13:44
<@466102668138512394> do we have benchmarks for different prover + guest implementations

**han0110** 14:19
Currently we only have https://eth-act.github.io/zkevm-benchmark-runs (as you shared above) with some set of mainnet block and EEST blocks. What kind of benchmark we are looking for here?

(main reason we only have ZisK prove benchmark is because it supported single machine multiple GPUs (and Airbender but we haven't benchmarked it yet).

**chotuchaiwala** 15:59
is there a way to keep a track of multi-gpu/distributed proving support from various zkvm vendors apart from their own, separate, docs?

**chotuchaiwala** 16:03
also, I see ethproofs showing axiom, pico, zkdtvm marked using 16x5090


### 2026-06-04

**han0110** 00:58
yeah mainly by Ethproofs, but those you mentioned haven't published their distributed prover yet.

**chotuchaiwala** 14:55
how does ethproofs use these zkvms on multi GPU systems if the vendors don't support it?

**han0110** 15:07
I think the vendors operate their own closed source cluster and submit the proof and a self-reported proving time to Ethproofs.


### 2026-06-05

**chotuchaiwala** 15:41
is a new zkboost release scheduled?


### 2026-06-08

**han0110** 02:30
will make a release today or tomorrow.


### 2026-06-24

**ivanlitteri** 20:27
Hey! I'll be doing some local testing with ethrex x (lighthouse + prysm) for 8025. I think I have the correct kurtosis config for lighthouse here https://github.com/eth-act/lighthouse/blob/feat/eip8025/scripts/local_testnet/network_params_eip8025_zkboost.yaml, but I couldn't find prysm's

**chotuchaiwala** 23:12
you can find more examples here: https://github.com/ethpandaops/ethereum-package/tree/main/.github/tests/examples

there's one with prysm as well: https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/examples/8gpu_zkvm.yaml

but some of these use older versions(across the whole zk stack) as development is going on fast and compatibility might not be the best.

prysm branch: https://github.com/OffchainLabs/prysm/tree/optional-proofs
there's a gloas optional proof branch too

images:
https://hub.docker.com/r/ethpandaops/prysm-beacon-chain/tags?name=optional-proofs


### 2026-07-04

**chotuchaiwala** 17:18
when is the new ere release planned(with zisk v1 alpha) and new zkboost too


### 2026-07-05

**han0110** 15:37
will make a new release next week.


### 2026-07-13

**han0110** 09:12
New release of `zkboost` is available [`zkboost@v0.9.0`](https://github.com/eth-act/zkboost/releases/tag/v0.9.0), the full change logs can be found [here](https://github.com/eth-act/zkboost/releases/tag/v0.9.0), some highlights:

- Breaking Changes
  - `ChainConfig` is introduced and needed for `/v1/execution_proof_requests` and `/v1/execution_proof_verifications` API call, which is defined in [`execution-specs@tests-zkevm@v0.4.1`](https://github.com/ethereum/execution-specs/tree/tests-zkevm%40v0.4.1) (just a heads-up this will be changed again in next release of spec, I'll also try to PR to `lighthouse` and `prysm`)
  - `POST /v1/execution_proof_requests` now takes SSZ encoded `ProofRequestBody` and no url params (moved into body)
  - `POST /v1/execution_proof_verifications` now takes SSZ encoded `ProofVerificationBody` and no url params (moved into body)
  - `ProofTypes` is updated to `[ethrex-openvm, ethrex-sp1, ethrex-zisk, reth-openvm, reth-sp1, reth-zisk]`
  - Updated API rendered can be found [here](https://petstore.swagger.io/?url=https://raw.githubusercontent.com/eth-act/zkboost/refs/tags/v0.9.0/openapi.json)

- PRs
  - `ethereum-package` - https://github.com/ethpandaops/ethereum-package/pull/1450 (merged)
  - `lighthouse` - https://github.com/eth-act/lighthouse/pull/40 (open)
  - `prysm` - https://github.com/OffchainLabs/prysm/compare/optional-proofs...han0110:prysm:feature/zkboost-v0.9.0 (happy to submit a PR it the changes make sense)

Tagging <@402080271563751435> <@531934490826768418>  for visibility.


### 2026-07-14

**chotuchaiwala** 17:58
https://github.com/eth-act/zkboost/pull/70

can you please have a look


### 2026-07-23

**chotuchaiwala** 16:16
https://github.com/eth-act/zkboost/pull/71

added some granular observability


### 2026-08-14

**chotuchaiwala** 21:32
https://github.com/eth-act/zkboost/pull/74

to enable proofessoor and headless proof requestor with zkboost in ethereum-package


## Thread: [New public and live R2 dataset for


### 2026-07-21

**jsign** 13:44
Creating thread if any guest program starts trying out these inputs and have any feedback.

**jsign** 13:45
We have a CI where we run EEST stateless guest on those same devnet blocks and [had a positive signal](https://github.com/eth-act/zkevm-benchmark-workload/actions/runs/29829802725).

**omerfirmak** 15:45
Thanks, looks like the tarball structure and the json schema changed a bit, but managed to get it working again. I have been following devnet-7 statelessly already with no issues so far. But this will give better coverage with the witness and all.

**jsign** 15:56
Thanks for the feedback! 🙏


### 2026-07-22

**0xrubo** 19:05
just noticed this. netermind passes too.


### 2026-07-27

**omerfirmak** 07:51
just fyi, seems like r2 bucket is lagging quite behind

**jsign** 12:30
<@126385519469789184> thanks for the heads up. indeed the vm running this thing is crashing. i think doesn't have enough ram now for 300M blocks (plus extra software from workload capturing all the statelessInputs).
I'll look further today and ping when things are back up again. thanks 🙏
edit: seems like the vm is completely down, might be some infra prob. digging a bit with devops

**jsign** 15:07
Should be healthy again.. def having 8GIB of ram for a devnet with 300M gas blocks was asking too much. 😅

**jsign** 17:33
Up again.


## Thread: [PR proposal](https___github.com_


### 2026-08-03

**jsign** 12:56
Opening thread for getting some feedback before considering merging. Let us know if makes sense to you! (cc <@912415191067676693> <@510413979080720385> <@281967554572976128> <@976542403269910539> <@126385519469789184> @fig)

**0xrubo** 14:14
the schema id like one of input?

**jsign** 14:28
`SCHEMA_ID` is part of public input now, yes. And `ChainConfig` mostly went await and only `chain_id` remains at top level `StatelessValidationResult`

**0xrubo** 14:30
when do you expect the new suite release more or less?

**jsign** 14:35
Prob when `glamsterdam-devnet-8` becomes a bit stableish

**omerfirmak** 16:46
makes sense to me, sounds simple enough

**jsign** 20:15
Merged. Thanks!


## Thread: [Sharing a doc](https___hackmd.io_@jsign


### 2026-04-30

**jsign** 18:58
pinging some people that might be interested cc <@281967554572976128> , <@976542403269910539> , <@524738020033691659> , <@427491045308235776> , <@373533774752907275> , <@755913785620824175> /<@830368514225340436> 
i know many are in interop and busy with other things now, so many might chime in next week!
feel free to leave comments in the doc or simply chat here

**0xrubo** 22:23
what about schema versioning? for instance, how do i know whether execution payload includes block access list or not?

**jsign** 22:41
Ah, good point, although I think this is a separate convo, might be a good moment to also discuss it.
Thought about this the other day and technically this can be avoided since the `timestamp` field inside `ExecutionPayloadVX` inside `NewPayloadRequest` has a fixed offset that can be read in the SSZ serialized bytes.

As in, usually we add fields in new `ExecutionPayloadVX` versions, so if you follow the variable-size offset of `ExecutionPayloadVX` inside `NewPayloadRequest`, and then you read the correct fixed-size field for `timestamp`, you could get the timestamp value.

With the `timestamp` value you can know from the `ChainConfig` which fork is active, and thus know which `NewPayloadRequest` (thus which `ExecutionPayloadVX`) you should deserialize the whole bytes.

As mentioned, this should work okay as far as we don't include new field without suffixing them as we usually do. If this isn't the case or feels too hacky, we might be forced to do some versioning yes. (e.g. prefix the SSZ bytes with some version-number that fully identifies the `StatelessInput` struct (thus indirectly `NewPayloadRequest`, `ExecutionWitnesVX` for a particular fork)

**jsign** 22:43
(Actually the SSZ-offset path is `StatelessInput`, then variable-offset to `NewPayloadRequet`, then variable-offset to `ExecutionPayload` and then fixed-offset to `timestamp`)

**0xrubo** 22:45
thanks. you're right, this is rather a separate topic, although related to chain config.

**0xrubo** 22:46
yeah, it does feel hacky. we need to think more about it. cc <@277500722655002624>

**jsign** 22:46
Yep agree, thanks for bringing up that point. Had pending to share this thing the other day. Anyone feel free to drop their thoughts about this topic too!


### 2026-05-01

**taulepton_** 07:50
Hardcoding seems like a bad design. I think it should be part of the input for reasons you described. I would also flag the future native rollup use case which would also need this


### 2026-05-04

**jsign** 21:51
Reg the `ChainConfig` discussion, I [created a PR ](https://github.com/ethereum/execution-specs/pull/2797)in teh specs with what I think would be a good change. You can see the PR description for a summary, but also added some comments in the PR on specific points. Happy to hear thoughts if this feels good -- of course we can always keep iterating, mostly trying to come up with something that feels good enough to have a stable-ish guest program API.

**andrurachi** 22:00
I have a quick question on how option 2 translates to the CL verifier. My understanding is that, to avoid passing the full config as expensive public inputs, the guest would instead compute a hash of the config and expose that in the journal (please correct me if that’s off).

Given that EIP-7910 standardizes the config schema but explicitly avoids defining a canonical serialization or hash, should verifiers rely on local hashing of the config, or is there an expectation that we eventually introduce a canonical commitment (e.g. an SSZ root) so that different verifiers can consistently identify the intended chain/config?

**jsign** 22:08
Yes, this is an excellent point. My take on this is that at the spec level for now we define the `StatelessValidationOutput` which today is (assuming my PR above):
```
class StatelessValidationResult:
    new_payload_request_root: Hash32
    successful_validation: bool
    chain_config: ChainConfig
```
I think ideally we could leave the hashing out of execution-spec for this (serialization is SSZ today in execution-specs), and maybe the need for that could be part of https://github.com/eth-act/zkvm-standards/tree/main/standards reg IO for output. 

As in, from the guest program perspective we write the SSZ output bytes and that's the boundary. And from the zkVM perspective, we could define if those bytes are hashed (or not), if there is a concrete need or limitation of zkVMs architecture reg output length. Althought I would prefer that to be an opaque internal behavior, and at CL layer we still define the same output bytes as the guest program (i.e. the hashing is done by the zkVM SDK or similar maybe)

So _I think_ this is mostly a discussion about the need for this (if any), and if tehre is a need then _where_ is the boundary of responsibility for doing this (i.e. zkevm standards, or guest program outputing a 32-byte hash)

**jsign** 22:12
Tangent note: the `new_payload_request_root: Hash32` is intentional since the full new payload request would be huge and size depending on gas limit which we don't want, since the CL shouldn't require to download the whole payload (i.e. `hash_tree_root(newpaylaodrequest) == hash_tree_root(new_payload_request_header)`. So the fields in `StatelessValidationResult` should be _small_ (and not depend on the whole payload).


### 2026-05-05

**andrurachi** 00:16
Thanks, this makes sense. Treating the SSZ-encoded output as the boundary and leaving any hashing (if needed) to the zkVM/SDK layer rather than standardizing it in the execution spec.

I really appreciate the detailed breakdown!


### 2026-05-06

**0xrubo** 13:56
back to schema versioning, i'd suggest something like this:
```
class SszStatelessEnvelope:
    schema_id: uint64 
    payload: ByteList[MAX_SIZE]
```
then based on the `schema_id`, we deserialize it to the right structure. that seems better than playing around the raw input bytes and parsing ssz offsets, and then go for another round of actual deserialization. wdyt?

**jsign** 14:45
Yep, I agree with the approach. Maybe I would rename some things there like `SszStatelessInputEnvelope` and things like that, but those are nits.
I'm thinking of creating a PR in the specs with this proposal, and I can ping you when ready to take a look. wdyt?

**jsign** 14:47
<@912415191067676693> (and other readers here), do you have any strong opinion reg doing that envelope and ssz-it, versus an alternative take of having more like `[1-byte-schema-id][stateless-input-ssz-bytes]` ? Mainly because the latter would avoid a second SSZ decoding.

**taulepton_** 15:08
<@774033563732541451> not sure about this but my intuition tells me that the fork hash may be something we can leverage as a commitment for the chain config in the public input. Wondering if you had explored this?

**jsign** 15:25
Ah, I thought about forkHash on this front... I'll extend it a bit more since I originally though about it for the private input, apart from your public input point.

For private input, the forkHash was quite attractive since with a single hash (thus small reg input size overhead) we can identify complete chain configs inside the guest program. The main downside why I discarded it in my mind, is that it indirectly means the guest program must know all the potential full ChainConfigs, including the ones in EEST tests. So for example if we create a new test that creates a custom chain config (e.g. Osaka to Amsterdam at time 18k) then suddenly we force guest programs to now also know the forkHash of that new configuration which i think defeated the purpose of the guest program being quite generic. 
This is why i leaned on the current PR where the ChainConfig can be as small as possible describing the current and next forks, and avoiding all the history too. This "semantic" description of ChainConfig has max flexibility of using hte same guest program in different setups.

Now reg public input (which was your point), I think this would mean forcing the private input to receive the full ChainConfig and not only this more minimal one I propose. Mainly to allow the calculated CRC32-thing for forkHash to match full mainnet values. (Apart from the forkHash calculation overhead that I guess we should measure, but i suspect might not be that big).
We could optimize this for mainnet, but if that's the case I don't think we even need a forkHash (e.g. `ChainConfig` is optional and `None` is mainnet; plus zero-byte overhead in input). But tried for now to avoid special cases to simplify things, and we can always see if we need it eventually.

No strong opinions -- just sharing thoughts

**taulepton_** 15:30
I haven't had a chance to review your proposal yet, so it's likely I'm missing some important context. 

> The main downside why I discarded it in my mind, is that it indirectly means the guest program must know all the potential full ChainConfigs, including the ones in EEST tests.

Why is this? Can't you provide the full chain config as private input, then derive the fork hash from it which is used as public input?

**jsign** 15:33
Yes, but in my PR I allow to send a ChainConfig only with say `Amsterdam` + `Hegota` values in the ChainConfig to allow it to be more minimal.
If the provided block timestamp can't be resolved from the ChainConfig, then the guest program will reject validating it since doens't know which is the correct fork.

For meaningful forkHash matching with mainnet or devnets, this would mean we would required the ChainConfig to have all the history of forks so that the forkHash calculation in the guest progrma for public input has the "right value".

**taulepton_** 15:34
I see, how does this play with recursive chain proofs?

**taulepton_** 15:34
Say we wanted a chain proof (recursive execution proof), would it still be compatible?

**jsign** 15:36
The `ChainConfig` still allows the private input to have al lthe history of forks, so I guess yes.
But recursive chain proofs isn't strictly part of 8025, so I guess isn't correctly defined what we would need?
For now I'm trying to always lean to something flexible for the needs we currently know are required for 8025.

**jsign** 15:37
Maybe worth exploring more that particular use case in a document to figure out first what that means and how things look like, and maybe we might discover is worth doing changes in the current guest program api. But feels to me we might need to do a bit more formal exploration of what we need exactly.

**jsign** 15:39
A recursive chain proof doesn't also mean that we need the guest program to receive a list of blocks maybe?
Becuase if the guest program api stil lreceives a single block, i'm not sure what having a heavier chainconfig might buy us.

**jsign** 15:40
So prob we might need more changes.

**jsign** 15:47
What I'm thinking now is if maybe instead of `forks: Tuple[ForkConfig, ...]` we could simplify further to `fork: ForkConfig` in the private input, given the guest program only proves a single block anyway (as i mentioned in prev message).

**jsign** 15:50
It would still need the current check to validate if the payload block-num/timestamp isn't before that provided `ForkConfig` -- but that was required anyway. Not sure makes much sense for the private input to provide more than one fork really so being a "list" might not be really used in practice.

**taulepton_** 15:52
Agree, this was not initially considered within scope and only really came to my attention during explorations of EIP8237. 

My thinking of the recursive program is that it would be a layer on top of execution proofs, so execution proofs in itself wouldn't change but there is an aggregation program that consumes execution proofs to generate chain proofs.

**taulepton_** 15:52
I have a task to write up the EIP8237 <-> execution proof intersection but I doubt I will have time to finish that until next week at some point.

**jsign** 15:53
There is no rush anyway. Nothing here will be final and we can still make spec changes in the future.

**0xrubo** 17:36
actually, that was my initial idea too, as it's more performant, but then i thought it would be pushed back 😁 i'm for that


### 2026-05-07

**jsign** 21:45
Sir, whenever you have a moment can you skim if this makes sense to you https://github.com/ethereum/execution-specs/pull/2826 ? (ofc anyone else feel free to chime in too!)


## Thread: [execution-apis draft PR](https___github


### 2026-09-11

**jsign** 17:56
Opening thread for any discussions, although also feel free to leave comments in PR.


### 2026-09-18

**jsign** 14:14
cc <@372731338031366165> I think this could be merged? or lmk if there is any blocker!


## Thread: `StatelessValidationResult` potential


### 2026-05-26

**jsign** 13:27
There is a currently pending situation that must be resolved in the specs, which is returning `stateless_validation=False` if the bytes received as input can’t be SSZ-deserialised. Currently, the guest program panics and the current strategy is to lean towards `stateless_validation=False` to have a clear path failure.

The twist in this case, is that although we could set `stateless_validation=False` , [StatelessValidationResult](https://github.com/ethereum/execution-specs/blob/projects/zkevm/src/ethereum/forks/amsterdam/stateless.py) also has `new_payload_request_root` and `chain_config` fields which we can’t meaningfully set since we couldn’t even deserialize the input.

I think there are at least two obvious options:

- Option 1: Set `stateless_validation=False`, `new_payload_request_root=0x00..`  and `chain_config = all-fields-zero-values`
- Option 2: redefine `new_payload_request_root` and `chain_config` as optionals, and serialize these as SSZ List with max length 1. (Or an extra variant is create a wrapper to only have a single Optional that inside has those two fields).

This situation of an invalid SSZ would be very weird, and I can hardly imagine those proofs even being sent to the network, but we should still define it. Maybe option 1 is fine, since not overcomplicating the SSZ API with a case that probably won't happen. I’m planning to resolve this case *somehow,* since we should — we can also lean on an option now and reconsider later, ofc; just opening this if anyone has any strong opinion or preference.

**kevaundray** 14:30
If we always check the statelessValidation Boolean before doing anything else, then would option 1 be fine?

**kevaundray** 14:31
So in general, if the Boolean is false, then the chain config etc can be anything

**jsign** 14:32
Yep. If you first check the boolean, then there is no ambiguity on how to interpret the other two values.

**0xrubo** 19:38
we currently have problems with exception handling, so our guest panics in such cases. that's the cause of those 12 eest tests failures -- execution-wise things are alright, just for some invalid scenarios it panics instead of returning a status of failure

**jsign** 20:13
Ah, sounds good. I think prob that problem catching panic on your side might be something solvable? (i.e. prob related with many of hte compilation magics you have to do for .net ? )

**0xrubo** 20:18
it is solvable, but at the cost of performance. something to contemplate about internally.


## Thread: `ere-guest` Spec Compliant zilkworm Guest Program


### 2026-05-06

**developeruche** 22:20
Made a PR to the [ere-guest](https://github.com/eth-act/ere-guests/pull/38) repo that introduces a spec compliant `zilkworm` guest program to the ere stack. it is a continuation of some sort of the work done by <@976542403269910539> and <@425274498732916736>

Similar to how `reth-stateless` handles testing, using the EF test [this way](https://github.com/paradigmxyz/stateless) the same test cases was implemented for this cpp guest program
 
The ELF builds and is ready to be proven inside SP1 hypercube, with a mock block in this repo;
https://github.com/developeruche/z6m-sp1

Currently the output elf is only for SP1 but other zkVM can be implemented using the `core` lib introducing specific linkers, sys-call handlers for the various zkVMs, this should not be a problem anymore soon with the progress of the zkVM standardization efforts


<@976542403269910539> and <@425274498732916736>, I would appreciate a review of this 🙏 


for visibility:  <@427491045308235776> <@774033563732541451>

**developeruche** 22:22
`ere-guest` Spec Compliant zilkworm Guest Program

**somnergy** 22:28
I just realised i forgot putting copyright on many files in zilkworm

**developeruche** 22:37
Good catch! I can definitely patch those in.


### 2026-05-07

**chfast** 05:46
What is the SSZ about? 🙂

**somnergy** 07:46
If this works, that's good but why do it this way, that is copy part of zilkworm into a new repo ? Zilkworm already has support for EESTs and currently going through some structural changes and direct ere-benchmarks integration

**somnergy** 07:49
Sorry for the trouble, i made the commit and it'd be good to attribute credit - https://github.com/erigontech/zilkworm/commit/fbcf70cd6556b5b7842dd9c425e3d59a2836d6cf

**developeruche** 11:00
It is majorly for spec compliance, the guest program input is passed as `ssz` encoded bytes.

This is the link to the particular spec in question.
https://github.com/ethereum/execution-specs/blob/projects/zkevm/src/ethereum/forks/amsterdam/stateless_guest.py

**developeruche** 11:01
Thanks! I would do so!!

**developeruche** 11:08
Zilkworkm was not copied but rather used as an library pulled during build time. I couldn't use the native `stf` Zilkworkm provided because it expects it input in RLP format and it input structure wasn't spec compatible, that was why i did another implementation of `stateless` using zilkworm as a lib. I think we can move the entire logic `core` introduces to `zilkworm` and use zilkworm as the library for the sp1 guest program rather that reimplementing another stf inside `ere-guest`, this is what you are drawing  my attention to right?

**developeruche** 11:12
The part of zilkworm's codebase that was copied was the sp1 guest program which is called `guest_hypercube`, where everything that make the guest program work (e.g linker, runtime, entrypoint etc.) was copied aside the `main.cpp`, I did that because I needed to use these modules in `core` i created for spec compliance if you think it's cool we can move those modules to zilkworm's repo, so to create a spec compliant zilkwork sp1 guest all one would need to do is to import `zilkworm` as a lib. What is you take on this? 


I see zilkworm the way I see [reth-stateless](https://github.com/paradigmxyz/stateless), it think it would be great to have zilkwork guest program as a part of the [ere-guest](https://github.com/eth-act/ere-guests) programs

**somnergy** 11:13
Spec - idk, for now I would treat whatever there is as one way to look at it.
It's fine like I said, if it is working for you - it's a blanket LGTM from my side on your PR 🙂

**somnergy** 11:14
You can spin up things as you wish of course. For upstream zilkworm, we are looking at faster performance for which this may not be apt. So, we are facilitating a bridge to run ere, this and Glamsterdam would be released soon (ish). So, you can see my reluctance in splitting attention

**developeruche** 11:16
Yeah... I see, that makes sense

**somnergy** 11:17
Comment on different format of input, again: we are making some fundamental changes and moving away from RLP (or ssz) towards flat objects (not serialized bytes deserialized, but objects themselves as structs). Our focus next is even more performance + easy to verify input making more validations cheaper

**chfast** 11:19
Glamsterdam is partly blocked by bal-devnet-7 or any other unreleased devnet tests

**jsign** 12:21
Nice, glad someone is experimenting with alternative input design. If at any point you end up writing something about it or have any link to code when available, I'm interested in understanding more. Mostly thinking on further iterations of the specs guest input design.

**somnergy** 12:22
Yeah, on the way


### 2026-05-20

**somnergy** 09:49
<@944007601400741989> We'll have an ERE integration PR on the repo next week and a release later this week for faster EEST runs in zkEVM for zilkworm. Current model is json artefact conversion to the current (old) input format for zilkworm's consumption.
That format is basically read the MPT nodes and plain keys and make Plain key state map and keccak(MPT Node) -> MPT Node map serialized and pass it on.
This will be deprecated in the next iteration in favour of a yet another version of pre-indexing

**developeruche** 09:51
Awesome… looking forward! 

Would the guest programs input format for this release be the flat-object format you are exploring?

**somnergy** 09:56
Not for this one yet, no. But in the next release.


### 2026-06-01

**somnergy** 21:24
We made an [interim release ](https://github.com/erigontech/zilkworm/releases/tag/v0.1.0-alpha.2-ere) with ready ere-benchmarks support: 

A follow-up PR would be created on eth-act/zkevm-benchmark-workload with [this commit ](https://github.com/erigontech/zkevm-benchmark-workload/commit/3b3b95fec894f211607c547d7d36fa3b136d40da)

Highlights: 
- zilkworm's codebase has all the support necessary for the workload side to directly run the benchmark
- the custom input version (soon to be replaced) has a custom rust script also readily integrated

Further coordination and easy instructions coming soon. Adding <@745384946310578317> who worked on this.

**somnergy** 21:26
<@944007601400741989> We can discuss further on this. Sharing what <@745384946310578317> shared internally some time ago on this (comparison to reth).

```
Metric | Value
-- | --
Comparable fixtures | 940 / 940
Zilkworm wins | 785 (83.5%)
Reth wins | 155 (16.5%)
Total cycles, Reth | 278,152,233,848
Total cycles, Zilkworm | 142,815,715,725
Aggregate speedup | 1.95× in Zilkworm's favor

```

**somnergy** 21:27
This only has sp1 hypercube support at the moment


### 2026-06-02

**canepat** 10:50
This snapshot is relative to the integration with a [slightly old version](https://github.com/eth-act/zkevm-benchmark-workload/tree/d7181aa47ac050a1a831327a3720cabde86cc49e) of `eth-act/zkevm-benchmark-workload`, I'm now working at rebasing all the work on latest commit. That's why also the numbers reflect a previous version of benchmark tests, which selected 940 test fixtures (1077 in latest one)

**developeruche** 14:09
This is really good, that's almost 2x... this is before flat-object input format impl right?

Have you guys dove to understand where these performance boosts are coming from? this would be of help to other teams!

<@745384946310578317> looking forward to the updated numbers when the rebase is done. Happy to help test when the followup PR is up 🙏

**somnergy** 14:20
There is an inherent flaw in the input validation that's skipping the pre-trie validation. A naive addendum to do that should tank the performance somewhere between 20 and 40%. That's why I am working on recovering most of the cost by a better database format that's fully flat and very low mem alloc.
So, in a release in near future that would be doing pre, post and other extra state, trie, input validations. With the new flat format the overall tank to the performance should be a small <10% drop because of improved overall efficiency.

**somnergy** 14:22
Where is the speed coming from? EVMOne is baseline quite a bit faster than revm, zilkworm is heavily optimized for SP1 hypercube.
The speed is coming from painfully curated good engineering at this point.If you so far as remove some optimizations with around 100 lines of code change one can possibly tank it 300% - simple as that.

**somnergy** 14:23
Partly, the speed is also coming from the pre-indexed input that we used and that speed is going to go even higher with the new format. But that part is maybe responsible for 10%-20%, it's a collection of 100 optimizations that get it to 100% speedup

**developeruche** 14:28
Awesome! looking forward to this release!!


### 2026-06-03

**canepat** 09:56
I've just opened the PR after rebase: https://github.com/eth-act/zkevm-benchmark-workload/pull/291


### 2026-06-09

**somnergy** 11:26
https://zilkworm.hashnode.dev/zilkworm-in-the-ere-benchmark

**jsign** 12:50
Thansk for the integration! I was OOO last week and couldn't look this in detail, but have pending to look a bit further and might come up with questions.


### 2026-06-15

**jsign** 13:19
Could finally read the article, very cool!

Some questions for <@745384946310578317> / <@976542403269910539> (numerating since might be easier to reply):
1. Is the process of building the final ELF that you used for benchmarks part of a transparent CI that we can take a look at?
2. Would be possible through that CI (if exists) you can put this ELF in releases in the `zilkworkm` repo? We would like to pull all official ELFs from team’s repos (as source of truth) and probably re-publish them in `ere-guests` for convenience. This would make `zkevm-benchmark-workload` not have to rely in custom URLs for downloading elfs.
3.  Do you have (or have plans for) supporting Zisk v0.18?
4. Do you have plans to accept also as untouched guest inputs the current EEST fixtures `statelessInputBytes`? We are trying to get everyone accepting this to have a 100% pure dataset run style to measure the performance for everyone — from that point forward we can learn lessons that you have experimented on how maybe change the specs in a way that can allow more efficient validation of witness or similar; but having exceptions on some guest programs having custom inputs is a bit complicated. Is at least having a separate variant of Zilkworm accepting current EEST `statelessInputBytes` as is possible? (You can still keep optimizing your other custom variant and hopefully at some point we can unify them)

cc <@944007601400741989> <@466102668138512394> for visibility

**canepat** 14:26
Thank you!

Some answers on my side:
1. yes, it's part of the `release.yml` CI workflow on this branch: https://github.com/erigontech/zilkworm/tree/canepat/ere_benchmark_integration
2. it's already like that, this release of Zilkworm was produced by such workflow: https://github.com/erigontech/zilkworm/releases/tag/v0.1.0-alpha.2-ere

**somnergy** 14:52
3. We do have plans for Zisk, OpenVM and Airbender (official public release), we might start some time next month subject to various factors like project continuation etc.
4. Right now it supports standard EEST JSON as-is (with a flag) and the custom input. Working on any other format would be an add-on, we might support it in future, again subject to priorities and project continuation etc.

Certainly the format(s) that should be fed to the guest vs the format for wire transport could and should be different. So, we may meet in the middle for one of these? 

We are introducing a multi-format support spec internally for zilkworm with support for Json, flat-single-block-witness, flat-multi-block witness and space for future expansion. We can readily plug in a new format in future with this standard. If you want to standardize things looking at the way we are doing it, you may.

I am trying to tune the format(s) to the program and still keeping it as generic as possible in doing so. It is experimental work, of course.

**jsign** 15:29
> Certainly the format(s) that should be fed to the guest vs the format for wire transport could and should be different. So, we may meet in the middle for one of these? 

Ideally every ELF of all the guest programs to be used in the protocol can receive exactly the same bytes as inputs. The rationale for this is simplifying hte proving infrastructure such that you don't need a million libraries to adjust inputs for each guest program, to keep "running a prover" something that is doable for a mortal

For now the goal is that every guest program supports the `statelessInputBytes` from the specs (e.g. latest https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1).

When you say:
>  EEST JSON as-is (with a flag)
means this `statelessInputBytes` field?

I don't know how much you have dived into what is that `statelessInputBytes` in the EEST fixtures, but is basically SSZ_encoded(new_payload_request + execution_witness + extra stuff) where `execution_witness` is roughly the usual `state`, `code` and `headers` .

I think we know prob the `state` current construction isn't optimal since for example sorts the RLP-bytes of MPT nodes lexicographically (just to make things canonical) -- and prob would be better to sort it in a way that allows a linear walk of the array as the MPT proofs are being checked as part of input validation, etc.

But as a first milestone it would be good that everyone can accept the same bytes and reduce hte complexity of having to create K proofs as much as possilbe without having customized inputs.
After that happens, we can keep iterating in improving these specs to optimize htei nput in any way that we think is more performant and actually benchmark that optimization idea improves performance in multiple ELFs (and not make decisions of "Yeah let's do X idea in the specs since we noticed at least helps Reth" -- since we need optimizations proved to be useful for most guest programs and not particular ones.

**jsign** 15:30
Maybe I extended a bit on my answer here, but want to explain better why we are doing the things we are doing. Ofc each guest can still support multiple formats to experiment on stuff and I think that's gaining time since we want to eventually pull into the spec good ideas on how to make something faster *for everyone* ideally using the same raw byte inputs. So if you can support temporarily multiple input bytes that's nice, since we can work on these things in parallel.

**somnergy** 19:20
EEST JSON = the .json text file of an EEST Release published for usual EL clients, nothing to do with witness. Those EEST jsons do not require special state extraction.

I assumed other "guest" programs also could run this, but maybe not.
We may have different objectives, uniformity isn't necessarily a good thing aside from testing. Standardization in this case would be counter-productive. But we can add support as an extension.

**somnergy** 19:26
We can have good ideas, the format can only benefit an implementation to a certain degree. Some quick wins like RLP -> SSZ is still within small margin of improvement (maybe less than 2%). But JSON -> RLP or SSZ is huge for everyone. These optimizations, i assume, are already part of all contending guest programs. The next set of improvements could be highly specialized and there is not much to do about that.
Like one could use key-path-based state representation, the other could use hash-based and yet another based on pre-determined flat layout to be used with a chain of pointers loaded serially. It's hard to find something that'll make everyone faster beyond basic

**jsign** 20:44
Yeah, in `statelessInputBytes` we already switched to SSZ, so that's "done".

> Like one could use key-path-based state representation, the other could use hash-based and yet another based on pre-determined flat layout to be used with a chain of pointers loaded serially. It's hard to find something that'll make everyone faster beyond basic
Right, exactly. These are the ideas in my mind as potential alternatives to the current `nodes` construction. I guess we'll have to experiment with them with multiple guest, and try to see what thing improves the average proving time for a bunch of ELs (since again, the idea here isn't to optimize only for one).

I would love Zilkworm always to accept at least as an option the exact spec input bytes (apart from your own preferences) -- it just adds another EL into the group of ELs guest programs that we can experiment with spec optimization changes and get a better "average conclusion". :)


### 2026-06-16

**somnergy** 11:27
Zilkworm's input support for a standard (finalized) would be released. But it may not be the fastest, but it'd be there. It'll still recommend a different default.


## Thread: `execution-proofs-api` update proposal


### 2026-07-03

**han0110** 15:15
1. `POST /v1/execution_proof_requests` (proof request)

  Previously the body is SSZ encoded `NewPayloadRequest`, but since the stateless validator guest requires the activated fork and the activation condition as input, which depends on the genesis file, so I think it'd be more straightforward if the value comes from the CL (and zkboost can be less network setting aware).

  So I'd like to update the request body to a structure containing `NewPayloadRequest` and the [`ChainConfig`](https://github.com/ethereum/execution-specs/blob/tests-zkevm%40v0.4.1/src/ethereum/forks/amsterdam/stateless.py#L176), using SSZ encoding.

2.`POST /v1/execution_proof_verifications` (proof verification)

  Previously the body is raw proof bytes, and `new_payload_request_root` is attached as query param, but the `ChainConfig` is also a public values now, so same reason as above, it seems more robust if the CL can specify the value.

  So I'd like to update the request body a structure containing proof bytes and `new_payload_request_root`, `proof_type`, and the `ChainConfig`, using SSZ encoding.

If these make sense, I'd apply the changes in the next zkboost release.

**jsign** 15:17
cc <@402080271563751435>

**han0110** 15:19
`execution-proofs-api` update proposal

**taulepton_** 15:38
This sounds reasonable to me, when you’ve made the changes if you can shoot over a link to the api documentation then I will make the changes to consensus specs to mirror

**han0110** 15:52
Sure will do!


## Thread: `process_execution_payload` behaviour


### 2026-02-04

**kevaundray** 19:17
I think related to this thread: https://discord.com/channels/595666850260713488/1451216716062523507/1464778559313809538

**taulepton_** 19:35
[See comment here](https://github.com/ethereum/consensus-specs/pull/4828#discussion_r2720879874) (added below for convenience):
> The high-level idea was that a node can be spun up with a ProofEngine, an ExecutionEngine, or both. If we only have a ProofEngine, then the ExecutionEngine invocation would be a no-op. Similarly, if we only have an ExecutionEngine, then the ProofEngine call would be a no-op.
> 
> I agree that this spec doesn't capture this construct well and isn't clear. In regard to options as I see them:
> 
> - Introduce the stateless validation flag as <@427491045308235776> suggested (I think this exposes implementation details to the spec, which isn't ideal)
> - Make this clear in the specs via comments
> - Revert process_execution_payload back to default, and instead add a comment to ExecutionEngine::verify_and_notify_new_payload that it should invoke the ProofEngine (if configured) as well as an external re-execution node (if configured).
> - Instead of introducing the ProofEngine, we extend the ExecutionEngine with methods for proofs and leave the method implementations as an implementation detail.
> 
> I tend to be in favour of 3 or 4 but keen to hear others' opinions.

**taulepton_** 19:37
<@531934490826768418> we will likely have a small optimisation / refactor to the consensus specs to improve clarity.


## Thread: engine_newPayloadWithWitness


### 2026-02-03

**developeruche** 16:17
Hey! Want to drop a quick update on this;

1. Lighthouse was modified to to log the time taken to perform `engine_newPaylaod` on an EL, GETH in this case.

2. Spamming/Benchmark scripts for case_one (block depth: 0, 8, 32, 64, witness_size: 100mb, 300mb, 500mb). case_one is engine_newPayload + debugExecutionWithness

3. newPayloadWitness impl on GETH + Lighthouse. also logging how much time is take account for JSON serialization and network latency.

4. Spamming/Benchmark scripts for case_two(witness_size: 100mb, 300mb, 500mb)


This is more that enough to get the needed data but I am having problem building a block having 100mb, 300mb or 500mb witness size, I was of the opinion, a block filled with tx interacting with a smart contract would blot up the witness size but from my test it was just 0.3mb and randomly sampling mainnet blocks I get an average witness size of 8mb witness. want to know if my chain of thought regarding this is completely flaw.


Bench code: https://github.com/developeruche/witness-bench

Sample code aiming to build a block of 300mb witness: https://github.com/developeruche/witness-bench/blob/main/spammer/runners/300mb.ts


Once I can tune a block to output a witness of 100, 300 and 500mb the bench report would be ready. 

Would love to know if anyone have some thoughts on how I should go about that?

**taulepton_** 17:46
What chain are you using here? Is this a fresh chain with no state?

**developeruche** 17:49
yeah... no state, a local testnet using kurtosis

**taulepton_** 17:59
I would propose you do lots of SSTORE against as many different randomised accounts and slots.

**taulepton_** 18:04
You can possibly just use a single account and lots of different slots.

**taulepton_** 18:05
But the idea is you want to bloat the account and storage tree depth as much as possible using sstore.

**developeruche** 18:43
this makes sense, would modify the scripts to do this


### 2026-02-09

**developeruche** 13:43
The benchmark report is ready;

https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ#Total-Round-Trip-Time

Raw log: https://github.com/developeruche/witness-bench/blob/main/RAW_REPORT.md

Report shows latency improvement whe `debug_executionWitness` is paired with `engine_newPayload`

**taulepton_** 13:55
<@944007601400741989> can you inform us of what transport mechanism you used here? Was this http? Can you evaluate performance with ipc?

**taulepton_** 13:55
Great work by the way

**developeruche** 13:57
Yeah… http

**developeruche** 13:57
Sure, I can evaluate over IPC

**taulepton_** 13:58
Awesome, thanks!

**taulepton_** 14:17
My takeaway is that the transport and serialization overhead is huge for large witnesses. I think we want to bypass transport entirely. I think we will need to have both the prover and the node on the same server. Using either a fast ssd drive or ram (memfd) to pass the witness from the node to the prover. cc: <@774033563732541451> <@466102668138512394> <@427491045308235776>

**jsign** 14:47
I think makes sense. We can use files at the "software layer" (i.e. CL), and leave to the node operator to optimize further using memfd if everything runs in the same machine (which prob is a good idea in general).

**jsign** 14:49
Thanks for you analysis! Did you have the chance to experiment with doing some ssz serialization to experiment how to see how changes a bit the JSON-overhead?

**kevaundray** 15:24
> I think we will need to have both the prover and the node on the same server.
This would be non-ideal I think because then the prover would have a stateful component. Perhaps this is where we eventually land at though after more investigation. 

For further investigation, I think it may make sense to play around with different serializations/compression formats. 

Another route is pricing out these worse case witnesses (by having the witness size be a requirement instead of a byproduct) and or not fully committing until we verify what it looks like with binary trees

**kevaundray** 15:29
What does the /Overhead part mean in "Transport / Overhead" ?

If possible would be great if you had more detail on whats happening here 🙏  (just trying to figure out exactly what and why its so high)

**developeruche** 15:42
<@774033563732541451> I haven't tested SSZ yet since I was sticking to the current Engine API JSON-RPC specs, but you're right sending 500MB of hex-encoded bytes is definitely a worst-case scenario for transport ovrhead.

Could explain more on what you mean me here? with what I have in my head, it would entail changing the transport layer data format of the node to SSZ which is quite a heavy lift for a PoC 🙂

**jsign** 15:45
Ah, I was thinking on maybe some potential benefit of a currently proposed EIP to use SSZ at the EL. 
I was thinking more like just compraing raw JSON vs SSZ serialization maybe isolated -- not sure it is worth redoing the whole engineAPI to use SSZ for this since hta sounds quite a lot of work.

**developeruche** 15:47
got you! this would be really nice IMO, it cuts down data size by 50%

**jsign** 15:48
> Another route is pricing out these worse case witnesses (by having the witness size be a requirement instead of a byproduct) and or not fully committing until we verify what it looks like with binary trees
Yeah, actually 500MiB will be small compared with upcoming gas limit increases. ha
These worst cases should become better with BT due to bytecode chunking -- this will be a must to solve the killers coming from the bytecode attacks that generate those cases, so makes senes to maybe not overfit trying to deal with those

**jsign** 15:50
Some extra thoguhts about the: "files API interface". Might be good to see what some CL-core-devs think about this.. feels like a new "interface type" that is quite weirdish compared with what exist today in their impls?

**jsign** 15:51
Sophisticated builders prob will build their own pipeline ofc

**developeruche** 15:54
The "transport/overhead" here is essentially how long it takes for the witness data to move from the EL to the CL via the EngineAPI.

This was the way it was calculated;
`Total_Round_Trip_Latency (CL Side) - (Block_Execution + Witness_Generation + JSON_Serialization (EL Side))`

**taulepton_** 16:47
> This would be non-ideal I think because then the prover would have a stateful component. Perhaps this is where we eventually land at though after more investigation. 

Could you elaborate on this a little more, please? I don't follow

**taulepton_** 16:49
> Some extra thoguhts about the: "files API interface". Might be good to see what some CL-core-devs think about this.. feels like a new "interface type" that is quite weirdish compared with what exist today in their impls? 

<@774033563732541451>  Does the CL layer have to be involved here? The expectation would be that the prover has access to the witnesses required to execute the block / new payload request that the CL requests via the api.

**kevaundray** 16:49
Currently we can send a prover the initial witness + program to prove, so they don't hold any state and are not aware of "Ethereum state" essentially

**taulepton_** 16:51
Yep that makes sense but it looked like transport was a pretty considerable overhead from the benchmarks.

**taulepton_** 16:51
I 'd like to see if ipc improves things

**kevaundray** 16:52
Ah okay I see -- might be good to know exactly what is taking up the majority of the time

**taulepton_** 16:52
http is likely a significant overhead

**taulepton_** 16:52
ipc will improve it somewhat

**taulepton_** 16:52
serialization format reduces data size

**kevaundray** 16:52
I also wonder how compressible it is on average

**taulepton_** 16:53
good point, regarding compression.

**taulepton_** 16:54
<@944007601400741989> was this benchmark performed on localhost?

**taulepton_** 16:54
i.e. both services on the same machine?

**kevaundray** 16:57
This would make sense -- it would be good to get the exact measurements so I can extrapolate to what it means in terms of isolated components (haven't checked out the code, so I may just be being overly cautious)

For example, for the JSON part, I'm extrapolating that these benchmarks are saying that it takes 2 seconds to json serialize a 500MB payload

**taulepton_** 16:58
yep that was my interpretation and then 4.6 seconds to transfer over the wire

**taulepton_** 16:58
but 4.6 seconds seems very high for 500mb of data

**taulepton_** 16:59
I wonder if JSON serialisation is bloating the size

**developeruche** 16:59
yeah... local host, same machine

**taulepton_** 17:02
<@944007601400741989> would you be able to report on the size of the json serialized witness please?

**developeruche** 17:03
you mean the size of the witness data before it was serialize to json?

**taulepton_** 17:03
before and after

**kevaundray** 17:03
Yeah exactly, I wonder how much data is being transferred here and the transfer rate

**taulepton_** 17:03
I assumed the size you have in the report is before seriliaztion?

**developeruche** 17:04
This size is after JSON serialization

**developeruche** 17:06
I didn't add this to the log report, but for all the cases it was approx 50% less the JSON serialized output

**taulepton_** 17:06
wow yeah thats pretty bad

**taulepton_** 17:08
super useful that we have these statistics early so we can design to optimise this

**taulepton_** 17:12
<@944007601400741989> I would propose you add a note about the json serialisation size bloat, I think thats a pretty important point

**kevaundray** 17:12
Github seems to still be down 🙁 <@944007601400741989> could you put the repo and branch in the hackmd?

**developeruche** 17:12
Why is that?

When I saw to log, it felt reasonable to me, the log I mean.


```
if witness && proofs != nil {
        serStart := time.Now()
        encoded, err := rlp.EncodeToBytes(proofs)
        serDuration := time.Since(serStart)
        if err != nil {
            log.Warn("Failed to serialize witness", "err", err)
        } else {
            log.Info("[WITNESS_BENCH] Approx Serialization Time", "block", block.Number(), "duration", serDuration)
            log.Info("[WITNESS_BENCH] Witness Size", "block", block.Number(), "bytes", len(encoded))
            wb := hexutil.Bytes(encoded)
            witnessBytes = &wb
        }
    }
```


Seeing that the data was RLP encoded

**developeruche** 17:12
sure!

**kevaundray** 17:13
If the size is halved, then does it mean that 250MB is taking ~4 seconds to transfer over the wire on localhost?

**taulepton_** 17:14
I think if it doubles the size of the data for the encoding format, then it's inefficient. Why do you think its reasonable?

**taulepton_** 17:15
I suspect that transport overhead is also capturing json deserialization?

**taulepton_** 17:15
json deserialization is also pretty annoying becuase you have to wait for the full data to arrive until you can start to deserialize

**taulepton_** 17:17
`witnessBytes = &wb` is this just rlp encoded bytes?

**developeruche** 17:17
I think it is still 500mb data size, since the 250mb would be serialized before transit, though, I was exepcting a faster speed even with 500mb data size

**taulepton_** 17:18
bytes are inefficient with json becuase its encoded to a hex string, essentially doubling the size (2 nibble chars per byte). which is consistent with what you reported.

**developeruche** 17:18
Yeah, that makes alot of sense thinking on this

**jsign** 17:19
If the way that the witness is provided is via engine_{get|new}Payload, doesn't this mean that the CL should transfer the witness to the prover (e.g. zkboost)? This is why I was assuming this "file API" involved CL.

**developeruche** 17:19
yeah

**taulepton_** 17:21
Could you elaborate on what you mean by "file API" here? I was thinking the prover should be expected to fetch a witness from a co-located  witness database or file.

**jsign** 17:22
What I mean is that if the prover (e.g. zkboost) will read from a co-located database/file/folder, then the entity creating that database-entry/file/folder is the CL, no?

**taulepton_** 17:23
I guess it depends how we architect things

**taulepton_** 17:23
So the CL should invoke new_payload on the engineAPI. Then call request_proofs on the prover, and the prover should fetch the witness from the witness database.

**taulepton_** 17:24
Are you proposing that the CL should provide a reference to the file for the prover to fetch from?

**jsign** 17:26
If the prover relies in some co-located file/database/etc, then from my perspective the CL is doing the write to that place. Thus this is some new responsibility of the CL, compared to only have as a communication layer the current RPCs.

**jsign** 17:26
If not, who is saving that witness into the database/file/etc?

**taulepton_** 17:26
The idea would be the EL

**taulepton_** 17:27
I.e. a reth exex

**jsign** 17:27
Shouldn't this be a standarized feature in all ELs? Feels to me if this is critical to have good enough performance, we need to add it as a full feature in ELs.
(My point is that if this is done by CL or ELs -- feels like a new kind of feature in them to get some feedback from those core devs)

**taulepton_** 17:28
Right got you

**taulepton_** 17:28
yes agreed

**taulepton_** 17:29
By the way we have implemented a witness indexer using reth exex that uses postcard to serialize and persist in reth db. I will try and complete testing this week and share with you guys.

**jsign** 17:29
Also, if this is done by ELs instead of CLs, sounds like in that case we wouldn't go the engine_{get|new}Payload route providing the witness, no?

**taulepton_** 17:29
Yes agreed

**taulepton_** 17:30
I think it would be a really nice interface to use engine_* methods but this overhead is prohibitive imo

**taulepton_** 17:31
I suppose we can explore binary encoding + compression to see if we can make it viable.

**kevaundray** 17:57
<@944007601400741989> could you also try with ethrex? They added in some optimzations recently related to the execution witness like: https://github.com/lambdaclass/ethrex/pull/6058

**kevaundray** 18:15
Perhaps we also need instructions on reproducing the results?

It seems that we start off from a empty chain, so witness generation might be lower than it would be on a chain like mainnet with a lot of state (it may not affect things significantly here, but might be good to note)

**taulepton_** 18:51
<@427491045308235776> https://discord.com/channels/595666850260713488/1463293742457815329/1468304939909513370

**taulepton_** 18:51
I believe the SSTORE method is used, at least thats what we discussed

**developeruche** 20:34
Yes sure, I can do this

**developeruche** 20:41
I am working on a way to make this reproducible ending to end.

But this is plan is still working with an empty chain, I have not figure how to do this otherwise

**developeruche** 20:44
Nah, spamming with SSTORE intensiive contract calls didn't work saddly, to be able to do this, we would significantly pass the current gaslimit, which would make the benchmark hypothetical

**developeruche** 20:54
I spammed this witnesses data with large contract runtime code (about 24kb), the idea was to call different(producing new codehash) very large contracts so many time, the witness would have to house these(over a thousand) contract codes so the stateless executor can validate the spammed block. To get 100mb, 300mb, 500mb, i just took note of the gas limit of the spam block of the respective sizes and added is to the `SpamStrategy` config, this way I could reproduce specific sizes of witness.

for example `8_000_000` gaslimit produces 100mb, `24_000_000` t0 300mb and `38_000_000` to 500mb


### 2026-02-10

**taulepton_** 06:48
Makes sense. Couldn't you just reduce the block time whilst keeping the gas limit the same?

**developeruche** 07:03
Yeah, I can do that!

**ivanlitteri** 14:43
Let me know if you need some guidance! The PR was made for this, so ask for any change needed

**developeruche** 14:44
Sure… thanks!


### 2026-02-16

**developeruche** 06:02
The report for Ethrex and IPC is ready;

Ethrex's implementation was so highly optimized that the decoupled approach actually outperformed the coupled approach.
Full report: https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ?view#Ethrex-Engine-API-Witness-Generation

Regarding the implementation based on IPC for the transport layer: we first conducted an experiment to ascertain the baseline and expected performance for the Engine API over IPC. We successfully transmitted 500MB of data in less than one second.
FUll report: https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ?view#IPC-Transport-layer


Lighthouse + Ethrex (Engine API over IPC vs. TCP), We tested the Lighthouse and Ethrex implementation using IPC rather than TCP. While this significantly reduced latency overhead—positioning it as potentially the fastest transport method in specific environments—within the current Kurtosis environment, the decoupled flow still outperforms the coupled flow.
Full report: https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ?view#Lighthouse--Ethrex-EngineAPI-over-IPC


I have also detailed some concerns regarding "witness bloat" in blocks, which I found particularly interesting.
https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ?view#Side-Line



The respective codebase link is provided in the report also


### 2026-02-17

**taulepton_** 08:06
Great report <@944007601400741989> . If you have time I would be interested to find out how https://github.com/scroll-tech/reth-witness-indexer performs in similar benchmarks. Its an extended version of reth with a witness indexer similar to etherex.

**taulepton_** 08:08
It may not be quite as efficient as etherex as this is done as a sort of post-execution hook but still interested to get some statistics.

**developeruche** 11:16
Alright, would look into this

**developeruche** 11:16
yeah, I suspect this also

**taulepton_** 11:17
I can make changes to this, and I will probably refactor to introduce a new server type this week so we can remove the json rpc overhead.

**taulepton_** 11:17
We just put together something that is MVP for the moment

**taulepton_** 11:18
We should also speak with etherex team about introducing a new server type once we have done some experiments to see what works well.

**taulepton_** 11:20
<@944007601400741989> do you write rust code?

**developeruche** 11:21
Yeah.. In the benchmark, I had Ethrex serve EngineAPI twice (JSON-RPC + TCP and JSON-RPC + IPC) so it is very plausible without technical overhead

**developeruche** 11:21
yeah, I do

**taulepton_** 11:22
Would you be open to working on a feature to introduce a new server type in the `reth-witness-indexer` repo?

**taulepton_** 11:22
I can write up an issue and add required context

**developeruche** 11:23
Sure, New server you mean serving over IPC rather than TCP right? I have not looked in this repo before, just to be sure

**taulepton_** 11:24
Kinda of. Essentially replacing json rpc with something like grpc, raw HTTP or QUIC.

**developeruche** 11:24
Got you! would be happy to

**developeruche** 11:25
I guess the issue would hold any other technical detail I would need

**taulepton_** 11:26
Correct. Anything that is unclear we can discuss and add to the issue.

**taulepton_** 11:28
If you have time it would also be useful if you could contribute to the research phase as well. Essentially, exploring the pros and cons of different server implementations. Short list in my mind is gRPC, QUIC, raw HTTP, but if you could do a survey, that would also be great?

**developeruche** 11:30
sounds great. I would work in that direction

**taulepton_** 11:31
Additionally, something that is related but somewhat orthogonal is compression, but we can defer this to a later stage.

**taulepton_** 11:31
We may be able to optimise by compressing the payload to reduce size but we can leave this until later.

**taulepton_** 11:35
So to summarise, I see the following action items:
- <@944007601400741989> integrate pre-existing json rpc `reth-witness-indexer` in benchmarking framework and report
- <@944007601400741989> survey server types and write up trade offs
- Collabarative: decide on new server type
- <@402080271563751435>: Write up issue on how to integrate chosen server type into `reth-witness-indexer`

**developeruche** 11:36
Yeah, I have been thinking in this direction also, but I guess it would all get do to numbers got after experimenting.

https://eth-act.github.io/blob-encoding-experiments/

Kev did some compression benchmark I think you would find interesting, in some way this could be a start off point for experimenting same plans on execution witness

**taulepton_** 11:37
Yes this sounds awesome!


### 2026-02-20

**developeruche** 05:21
Hey <@402080271563751435>, Here is the bench report for RETH EXEX intergration;

https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ?view#Lighthouse--RETH-using-EXEX-for-witness-indexing

As anticipated, it performed well but not as good as Ethrex. 

I have done a survey on focusing on speed and Efficiency, here are some candidate I would suggest we explore;

Raw TCP custom stream, HTTP 2 stream, gRPC, QUIC


_dropped in a quick start-up error fix if you don't mind_
https://github.com/scroll-tech/reth-witness-indexer/pull/14

**taulepton_** 12:14
<@944007601400741989> would you be able to write up the suggested explorations options or add some additional context here please?

**taulepton_** 12:19
<@281967554572976128> witness performance looks great in etherex. I'm curious how you are persisting and serving the witnesses? Are you storing witnesses in a database or as files on disk?

**developeruche** 12:19
Sure! I can do that.

**ivanlitteri** 13:52
Thanks! Yes, it depends on whether how you're running ethrex. If you run it with the `--generate-witnesses` flag, then the witnesses are generated during payload execution and stored in the DB, we persist the las 128 witnesses, the same as the state we serve as a node. If this flag isn't set, then the witness generations is on-demand and isn't persisted.

EDIT: in addition, witness is persisted RPC ready, so it's read from the DB and directly sent as response

**ivanlitteri** 13:53
I recently opened a PR for generating the witness in the background since it degraded the performance quite a bit https://github.com/lambdaclass/ethrex/pull/6232

**developeruche** 20:21
https://github.com/developeruche/blockchain-protocol-experiment/blob/main/server-experiment/BENCHMARK_REPORT.md


### 2026-02-21

**taulepton_** 06:13
Got it, this makes sense. I'm wondering if you have considered storing each witness on disk as a file. I'm wondering if it would be more efficient to read / stream bytes from disk rather than performing a database lookup. I'm not sure about this, but just a thought. I'm interested to hear your opinion.

**taulepton_** 06:41
Very insightful, great work on this! I think a TCP stream is the way to go. <@944007601400741989> Would you be able to design and propose an application layer wire protocol for the TCP stream that would fulfil our requirements please?

**taulepton_** 06:41
cc: <@427491045308235776> <@774033563732541451>  for input

**taulepton_** 06:46
<@944007601400741989> It would also be great if you could benchmark streaming bytes from file vs doing a database lookup to see how they differ. My intuition is that if we want a zero-copy solution then streaming from file is going to be superior compared to storing witnesses in db.

**taulepton_** 07:16
From an implementation perspective, I think we can use `sendfile` kernel call to transfer data from the file to the socket efficiently without entering user space -https://man7.org/linux/man-pages/man2/sendfile.2.html.

**kevaundray** 12:36
Does this assume a prover is running an EL?

**taulepton_** 12:38
No, there are no assumptions on the prover. This is exclusively changes related to the EL.

**taulepton_** 12:38
Prover would connect to the EL via a network connection.

**taulepton_** 12:39
However it assumes that the connection between the prover and EL is unencrypted i.e. they operate in the same subnet

**taulepton_** 12:40
If we want to add encryption on the channel then we lose the performance benefits of using `sendfile`

**kevaundray** 12:41
Wouldn’t this assume that the same entity running the prover is also running an EL?

**taulepton_** 12:41
Yes

**taulepton_** 12:42
Provers and EL's should be within the same subnet

**kevaundray** 12:42
Ah yeah that’s what I meant here

**taulepton_** 12:42
Right, yes they must be in the same subnet

**kevaundray** 12:43
What happens if the CL asks for a proof of some block, but the prover hasn’t seen it or the prover is on a fork?

**taulepton_** 12:44
If the EL that the prover is connected to has never seen the block, then it won't be able to generate a witness. But I think this is orthogonal to RPC design?

**taulepton_** 12:47
I think it's a reasonable expectation that provers should run an EL client and prover on the same subnet.

**kevaundray** 12:47
Yep this is more related to whether we assume the prover and the EL are ran by the same entity — or maybe a better way to phrase is it whether the builder and the prover would need to to be in the same subnet

**kevaundray** 12:49
I think it makes distributed proving harder in the future and also the EL state is expected to grow in the future, so a prover now needs to deal with the storage requirements of the L1

**taulepton_** 12:50
Could you elaborate on this?

**taulepton_** 12:54
When we consider that in practice builders and provers are the same entity I don't think it introduces any new assumptions that woulnd't already be there.

**kevaundray** 12:54
For the state, currently if we assume that a prover is not connected to an EL then it’s the job of the builder(who can be a different entity) to send the witness to the prover

For distributed proving, the idea was that instead of requiring 16 GPUs for one node, we could have four different entities all make the proof collaboratively with four GPUs each for example, these nodes would ideally be “stateless”

**kevaundray** 12:55
Yeah I agree with this — though I think we haven’t made any design decisions to preclude builders being different from provers (yet)

**taulepton_** 12:57
Prover nodes in a distributed cluster don't receive witness data from an EL. They receive segments to prove from the orchestrator. At least under the current design. If we migrate to a new guest pattern, then this would change.

**kevaundray** 12:57
Maybe it’s necessary that this is needed (I think tradeoffs here should ideally be intentional)

**taulepton_** 13:00
Is the alternative that the prover receives the witness from the remote participant?

**taulepton_** 13:00
I don't think these ideas are at odds. Either way, the remote participant would need to fetch the witness from their EL to be able to send it to the prover.

**kevaundray** 13:02
Yeah in the current design this makes sense and the orchestration would be done on the riscv level — I was thinking that the builder would be the orchestrator and each prover is proving a section of the block — so the builder sends out chunks of a block + the corresponding execution witness

**taulepton_** 13:04
I guess at that point, you have a sophisticated builder with a very different setup, and the idea of fetching witnesses from an EL is no longer a thing. You would just build the witness data as you build the block.

**kevaundray** 13:06
Yeah so the prover is essentially stateless and doesn’t know about the Ethereum state — it could be that the same entity is running a builder but it could also not be (ie they may not be on the same network)

**kevaundray** 13:07
Yep this makes sense — though once the witness is built from the EL, if the prover and the builder are the same, then there’s essentially zero latency to get the witness to the prover no?

**kevaundray** 13:08
Prover could maybe just read a file for example

**taulepton_** 13:08
If they are on the same host yes

**taulepton_** 13:08
But if they are on different hosts on the same subnet then they would have to communicate over the network

**kevaundray** 13:12
This makes sense and I think in practice, it will be what most/all sophisticated builders do — for the case that they are on different remote networks (prover and builder are different), is the idea that we would add the overhead of encryption and be limited by upload/download bandwidth of the builder/prover?

**kevaundray** 13:13
Ah my initial question about forking doesn’t apply for sophisticated builders who are also provers since they are the ones building the block too

**taulepton_** 13:14
I'm actually not sure what would be more efficient in the case of builder and provers on different networks:
- builder generating a witness and sending it over the wire to the prover
- builder building block and sending block over the wire with the expectation that the prover will re-execute and build the witness locally

**kevaundray** 13:15
Maybe I’m over indexing, on the two EL case; in the second scenario, the builder and the prover would have different ELs and possibly could be on different chains?

**kevaundray** 13:16
ie since the builder only sends over the block, the prover could say that this is not a part of their canonical chain

**taulepton_** 13:16
Possibly but I guess with MEV boost they make it work somehow so I think the same can be applied here?

**taulepton_** 13:17
In MEV boost, the builder doesn't choose what head to build on top of, right? Id assume it is the validator requesting the payload?

**kevaundray** 13:19
I can check specs in a few minutes, but I’d assume that if the proposer gets a block from builders that doesn’t fit their view of the chain(due to chain split or reorg), then the proposer would fall back to local building

**taulepton_** 13:20
right I see

**taulepton_** 13:20
The builder / prover can always attempt to sync to the requested head using p2p but that does incur some latency overhead.

**kevaundray** 13:22
Cc <@1386598056320831509> <@592004585506340885> — I believe the builder doesn’t know what the proposers view is with mev boost and if the proposer sees a payload from the builder that doesn’t fit their view, then they fall back to local building?

**kevaundray** 13:30
This may incur quite a bit of overhead and I guess it’s not clear who is correct (the proposer could be malicious and just wants to dos the builder) 

I think we could probably benchmark both cases, ie the extremely optimised case of the sophisticated builder collocating with the prover and then the case where the builder and prover are separate entities and the prover has no EL state.

**kevaundray** 13:30
The second case should be more general (the first case mainly removes the networking overhead I think)

**bharath.vedartham** 13:33
yes, the proposer informs the builder which is the parent block according to their view by passing it in the request like this: https://github.com/ethereum/builder-specs/blob/main/apis/builder/header.yaml#L23

**bharath.vedartham** 13:33
if the builder's payload doesn't match the expected header, then the proposer will reject that particular bid

**bharath.vedartham** 13:33
they will only include a bid which matches to their expected header

**bharath.vedartham** 13:34
and with gloas, the proposer will only accept a bid which matches their expected parent_hash AND parent_block_root

**bharath.vedartham** 13:34
hope that helps 🙂

**kevaundray** 13:37
It does, thank you!

**developeruche** 21:18
Thanks! I'd be glad to take this on and draft a proposal for the TCP wire protocol, my initial thought is to keep the application layer as lightweight as possible. Here is a highlevel outline I would be including in the design;

- Encoding (the witness would be encoded as raw bit or RLP format)
- Framing (this could be a simple length prefix binary framing - example could be `0x01-0000000032-0000...0000`, where 0x01 is the message type(execution witness), 0000000032 this length of the message, 0000...0000 this is the actual message payload.)

Would love to hear your thoughts on this, somethings you would love to see in this specs/PoC <@427491045308235776>, <@402080271563751435>...

**developeruche** 21:19
Would implement this on the `reth-witness-indexer` just because it would faster to get a PoC. with this I can also bench for "Streaming bytes from file" vs "Db lookup", "reth-witness-indexer" is currently working with "Db lookup".

Would send in a;
- Markdown file (detailing the spec for the TCP streaming protocol tied to our usecase).
- `reth-witness-indexer` PoC
- "Streaming bytes from file" vs "Db lookup" bench report


_note: unlike the IPC implemenation on Ethrex where the full engine API was served over IPC transport, this proposal have no intension in going that direction, it solely focus on answering " How do we transport execution witness (already generated/on-demand generation) from the EL to a prover or orchestrator"_


### 2026-02-23

**taulepton_** 07:28
This sounds good to me! I would avoid rlp encoding and just send raw bytes. As a follow up stage we should also explore compression but lets defer that for now.

**taulepton_** 07:29
Excellent sounds good, thanks!

**developeruche** 13:43
Alright! Sounds great... would get on with it.


### 2026-02-24

**ivanlitteri** 13:11
We didn't consider it, but I think it's a good idea to try and not that difficult to implement. I'll try it and come back with some measurements


### 2026-02-26

**developeruche** 13:49
All these are ready and the numbers are great!

Specs: https://hackmd.io/@0xdeveloperuche/SkScRpTObe


RETH + EXEX server over a custom TCP: https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ#Lighthouse--RETH-using-EXEX-for-witness-indexing-served-over-TCP


RETH + EXEX server over a custom TCP, using `sendfile` not `DB`: https://hackmd.io/nz8dncoPRY6btL_uOQmWpQ#Lighthouse--RETH-using-EXEX-for-witness-indexing-served-over-TCP-using-sendfile-rather-than-DB-reads

**taulepton_** 14:05
Great work on this, it looks very promising! The key takeaway is that we can achieve a 2 orders-of-magnitude latency improvement by moving away from JSON-RPC.

**taulepton_** 14:07
<@944007601400741989> what are your thoughts about custom TCP vs HTTP? I'm wondering if maybe the UX of having custom TCP would make it less adaptable / natural with pre-existing libraries frameworks or do you think thats not a problem?

**taulepton_** 14:08
cc: <@427491045308235776> see above for latency improvmeents regarding migrating away from json-rpc for witness fetching.

**developeruche** 14:16
The UX for custom TCP is fairly different from the traditional HTTP, but not complicated… the Rust and Typescript implementation is very straightforward.

Building on already existing libraries from ‘Tokio’ or ‘std’ for rust and ‘net’ for typescript the custom TCP implementation can be done with as little as 30 LOC

**taulepton_** 14:18
Makes sense. Can you open a PR to implement this in the reth-wintess-indexer repo please? It would aslo be great if you can create a new crate for the TCP client so we can import that client in downstream repos and make requests against the node using it.

**developeruche** 14:21
Sure! Would do that.

**developeruche** 21:51
Hey <@402080271563751435>, please help review;

https://github.com/scroll-tech/reth-witness-indexer/pull/15

**taulepton_** 21:58
Thanks I'll review tomorrow


### 2026-02-27

**kevaundray** 12:26
Checking! I think preliminary results with exex is good, but we don't want to use this to base our final results off of because its pretty reth specific

**kevaundray** 12:33
For the rewind penalty, I would expect clients to have implemented some sort of cache/storage for this -- ie whenever a block is validated, they would also generate the Execution Witness in place and save it somewhere -- this is probably not too bad to implement I think <@944007601400741989> ?

**taulepton_** 12:34
Which part is reth specific? You mean the database lookup latency?

**taulepton_** 12:34
We already have this implemented in the reth witness indexer

**kevaundray** 12:35
Does enginePayloadWithWitness serialize twice? ie once for engine API to send to the CL and then another to get it from the CL?

**developeruche** 12:35
Yeah... I think this would be important to have. Though the draw down was not much (in latency), but some client could support rewind of block depth > 64

**kevaundray** 12:37
Ah I meant exex as concept -- my thinking is that these optimizations would be in the clients (unless they are too invasive, but not sure that has been the case)

**kevaundray** 12:37
They probably only need to support rewinding upto N blocks where N is how deep of a reorg they can do?

**taulepton_** 12:37
Agreed I think it should be inside the core client. In that case, it would be more performant.

**taulepton_** 12:39
I think we should add custom pruning functionality as is done with most other archived storage items. That's how we've done it in the reth witness indexer.

**kevaundray** 12:40
You mean like allow someone to specify whether they want to keep only the first 10 witnesses?

**developeruche** 12:40
Yeah... that's what it seems (in RETH and ETHREX). Geth errors and becomes stall

**taulepton_** 12:40
exactly, or maybe it could be based on some rpc invocation to prune all witnesses below block x etc.

**taulepton_** 12:41
But clients will probably configure based on their user requirements.

**kevaundray** 12:41
Makes sense!

**kevaundray** 12:43
I'm trying to get an understanding of the results from first principles.

With the engine_newPayload + debug_executionWitness route:

- The client would need to execute the block twice
- The second execution currently also involves rewinding (but should be minor if we call debug_executionWitness immediately after)
- This also involves two serialization roundtrips for each call

Does that sound correct?

**developeruche** 12:44
yes... all correct

**kevaundray** 12:45
Do you know where I can find a description of engine_newPayloadWithWitness?

**developeruche** 12:45
Which client?

**kevaundray** 12:46
Ah mainly just a general description

**developeruche** 12:46
I still named it `engine_newPayloadV3` and `engine_newPayloadV4` just change the internal logic

**kevaundray** 12:46
Is it just an EL endpoint that remove the serialization overhead of debug_executionWitness ?

**taulepton_** 12:47
I think the key takeaway, in my opinion, is that JSON-RPC is a no-go. I think it's still possible that `engine_newPayloadWithWitness` could be fine if we had more efficient transport.

**developeruche** 12:48
Yeah, and also re-execution as the witness is sent immediately execution is done... (most client have an efficient way for doing this)

**kevaundray** 12:48
> JSON-RPC is a no-go.
Yeah agree 😄

**kevaundray** 12:49
How would the prover get the witness with engine_newPayloadWithWitness?

**taulepton_** 12:49
It would have to be sent in the request_proofs payload body

**kevaundray** 12:50
My understanding is that thats a method the CL calls on the EL, so is the idea here that the prover calls engine_newPayloadWithWitness as opposed to the CL?

**taulepton_** 12:51
I think the CL would call engine_newPayloadWithWitness when doing payload validation and then include the witness in the request_proofs call to the proof node?

**developeruche** 12:51
from the CL, I think... we kinda talk on this based on the propose design from our early discussion [here](https://cdn.discordapp.com/attachments/1463293742457815329/1463297528052191315/image.png?ex=69a2c1c5&is=69a17045&hm=3adf31b237c0ddc3bfb59a5ed4cb315fece6fddc50b95bc0d2a8c1c3b45816fa&_)

**kevaundray** 12:55
Ah with this, I think newPayload + debug_executionWitness would have never been reasonable?

newPayload + debug_executionWitness would have only been okay if the prover was the one calling debug_executionWitness I think

**developeruche** 12:56
yeah

**kevaundray** 12:57
The previous design had the prover call debug_executionWitness which is one reason why EWS is a bit annoying to setup since we need to listen for new blocks from the CL and then get the witness from the EL

**kevaundray** 12:58
<@402080271563751435> I'm wondering how we will convince folks to change the engine api from json rpc 😄

**taulepton_** 12:58
In some sense, they already have

**taulepton_** 12:59
If I'm not mistaken engine api already supports IPC and web socket

**taulepton_** 12:59
We would not be proposing deprecation of pre-existing solutions just support for a new more efficient transport mode

**kevaundray** 12:59
Maybe we also use a different namespace zk_newPayloadWithWitness? (I'm not familiar with the engine api dos and donts)

**developeruche** 12:59
I don't think this is the case right now...

**taulepton_** 13:00
Ahh it only supports json-rpc?

**developeruche** 13:01
yeah... IPC support was enabled only for the normal external RPC calls (e.g the "eth_" namesapce)


### 2026-03-03

**jtraglia** 05:01
Also agreed. We need improvements here for blob scaling too. Now might be a good time to push for SSZ support in the engine API. To be clear, just the engine API.


## Thread: engine_newPayloadWithWitness + Nethermind engine api rewrite


### 2026-04-23

**kevaundray** 15:36
<@628018527470616606> is there more information on the rewrite that Felix mentioned on the call?

**kevaundray** 15:37
cc <@944007601400741989> <@524738020033691659> for visibility

**tersec** 15:39
Yes, doing random one-offs for SSZ without benchmarks and for one method/endpoint is still please no

**tersec** 15:39
For reference from the call, https://github.com/ethereum/go-ethereum/pull/33969 is Geth's proposed JSON decoding optimization

**tersec** 15:39
or encoding apparently

**kevaundray** 15:44
This approach doesn't look that scalable?

**developeruche** 15:47
For this benchmark, you are referring to RLP right? maybe engineAPI(RLP serialization) vs engineAPI(SSZ serialization)  vs engineAPI(JSON serialization) ?


I think it is quite a stretch to push for full reflection on engineAPI...

**tersec** 15:48
it doesn't, no


### 2026-04-24

**kevaundray** 10:27
<@944007601400741989> do you know how different your scheme is from the scheme that Guilio and Barnabas are doing for engine_newPayload?

**kevaundray** 10:28
Also for ethrex, did you have a way for the ethrex client to specify that they wanted engine_newPayloadWithWitness?

**kevaundray** 10:31
I would probably aim to not block on their effort and only enable it if 8025 is enabled, but aim to align on whatever’s happening with Guilio and maybe nethermind (unsure how slow they will be)


### 2026-04-27

**developeruche** 06:39
Spent the weekend checking the spec proposed and some client implementation, the end goal would be achieving the same results the new `engine_newPayloadWithWitness` would bring; from the same transport layers and serialization scheme. 

So there is no difference, and when this pass, the REST based based `engine_newPayloadWithWitness` would be redundant.

**developeruche** 06:40
I used a cli flag for this initally, but I removed this later on, it would not take much to reintroduce this;

**developeruche** 06:41
Yeah... I am kinda in support of this effort, I only concern is on how fast the community adopts this seeing it's a massive change to the EngineAPI there might be some debates and back and forth. Also seeing this would be a blocker for 8025.

I think we can continue pushing on this `engine_newPayloadWithWitness`, should be community accept this it would be a base for expand this to the rest of the EngineAPI and frankly specking, only the newPayloadWithWitness needs this boost and other engine method works just fine for the long term _in my opinion_

**developeruche** 06:42
This is the "SSZ Engine proposal" for chat context;

https://github.com/ethereum/execution-apis/pull/764

Links to draft impls can also be found there


### 2026-04-28

**lukaszrozmej** 00:04
We are doing SSZ engine API, we hope to get this finished this week: https://github.com/NethermindEth/nethermind/pull/11301


### 2026-05-04

**kevaundray** 10:12
Nice! what was the current status of this PR? Are you also waiting for <@412614104222531604>  PR to get merged?

**m.kalinin** 11:16
it would be great to see benchmarks comparing SSZ vs JSON


### 2026-05-05

**lukaszrozmej** 14:08
polishing it now, there will be one more round of performance imrpovement later.

**barnabasbusa** 14:21
have you done any benchmarks already with any CLs? I think lodestar would have the most polished version already cc <@586161934425128960>

**nflaig** 14:34
<@604453604769923092> has been working on that, not sure if it's "polished" but we had something working

**nazarhussain** 14:37
We don't have a working ssz engine API yet in Lodestar.

**barnabasbusa** 14:38
Ah right <@604453604769923092> had a bunch of feedbacks on the spec, will have to double check those

**barnabasbusa** 14:38
none of those feedbacks looked super major tho

**nazarhussain** 14:39
Yes I didn't pinged you last week due to interop schedule. Will followup on my feedback get some clarity and then developing the SSZ support for engine API would not be that difficult.

**barnabasbusa** 14:40
we should be able to do a nice benchmark with ssz on/off afterwards


### 2026-05-08

**lukaszrozmej** 15:27
<@412614104222531604> if you want this should be near completion, some final testing is needed and more reviews internally, but you can try benchmarking it: https://github.com/NethermindEth/nethermind/pull/11301

**lukaszrozmej** 15:29
<@427491045308235776> you are also interested?

**barnabasbusa** 15:40
<@628018527470616606> have you seen marius’s proposal?

**lukaszrozmej** 15:51
Probably not? Which one?

**lukaszrozmej** 15:54
Ah I see it

**lukaszrozmej** 15:54
I would keep this as multi stage change

**lukaszrozmej** 15:54
Change transport first, change formats later

**lukaszrozmej** 15:57
But we can support both if needed

**lukaszrozmej** 15:57
Those aren't substantial changes

**lukaszrozmej** 16:06
<@412614104222531604> do you have some benchmarks already?

**barnabasbusa** 16:13
yeah

**barnabasbusa** 16:13
not yet sorry

**lukaszrozmej** 16:30
Me neither 😛


### 2026-05-09

**lukaszrozmej** 05:29
we have some issues as Giulio's vibe coded solutions in CL's don't adhere to the spec....


### 2026-05-10

**lukaszrozmej** 13:57
Over 10x speedup on GetPayload and 5x on NewPayload on demanding scenarios (big req/resp)
[attachment: message.txt]

**lukaszrozmej** 13:58
quite huge win to be honest

**lukaszrozmej** 13:58
but I did optimize it quite a lot (our JSON RPC is also optimized quite a lot)

**lukaszrozmej** 13:59
not sure if the benchmarks are 100% reliable yet 🙂

**barnabasbusa** 21:00
which client pair did you check it with?


### 2026-05-11

**lukaszrozmej** 09:57
those are synthetic benchmarks

**lukaszrozmej** 09:57
We are trying with Prysm, but we needed to patch it due to it not complying with spec

**lukaszrozmej** 09:57
Do you have other suggestions?

**lukaszrozmej** 10:17
We merged it to master, we will probably iterate a bit more on the solution later, but it is quite good already

**lukaszrozmej** 10:18
And I don't expect perf improvements, more architectual ones

**barnabasbusa** 10:59
thats pretty nuts lol

**barnabasbusa** 10:59
I was expecting more reviews on my draft pr

**barnabasbusa** 11:00
will see if any cl is happy to take this on as well and bench it against nethermind's master

**lukaszrozmej** 13:13
oh I see apparently spec evolved and Giulio didn't update implementations


### 2026-05-12

**taulepton_** 22:25
Created an alternative proposal to *WithWitness methods by introducing a `requestWitness: bool` argument in existing engineAPI method and also a `executionWintess: Option[ExecutionWitnessV1]` field in the response https://github.com/ethereum/execution-apis/pull/799/changes

**taulepton_** 22:25
cc: <@774033563732541451> <@427491045308235776>


### 2026-05-13

**lukaszrozmej** 14:32
PR with proper spec for Prysm: https://github.com/OffchainLabs/prysm/pull/16784


## Thread: forkchoice_updated in LH impl


### 2026-02-19

**kevaundray** 13:30
<@402080271563751435>  moving conversation here as github UI is bad

Reference here: https://github.com/eth-act/lighthouse/pull/16/changes#r2827892388

**taulepton_** 13:31
Agreed 😅

**taulepton_** 13:31
Shall we resume forkchoice discussion here?

**kevaundray** 13:33
Yes please ser

**kevaundray** 13:33
Maybe if we start from the top, re what problem it is solving

**taulepton_** 13:35
The problem it solves the assertion that the execution block hashes in the fork choice state form a valid chain.

**taulepton_** 13:35
To clarify this is not to be confused with the chain of CL block roots

**kevaundray** 13:36
Why can't we get this from the beacon block, ie the chain of beacon blocks implicitly form a chain of EL blocks no?

**taulepton_** 13:37
Yes if you add a check for execution block ancestry but specs don't have this

**kevaundray** 13:38
Is the tradeoff between the two solutions:

- Add check for execution block ancestry
- Add fork choice related logic into state component

?

**taulepton_** 13:39
I think the tradeoff is that if you add the check somewhere else then the spec could diverge and require hardfork.

**taulepton_** 13:40
I'm not certain of this but there may be test case failures and other unkown issues that arrise if we do this check upfront or soemwhere else.

**kevaundray** 13:40
Ah right, I am under the assumption that this would need to be specced somewhere since it decides on the validity of a block

**taulepton_** 13:42
I think it's optimal to perform the check early, i.e., during the initial block gossip verification step. My concern is that this diverges from what is currently in place and therefore has ramifications for downstream tests, interop tests and other things.

**kevaundray** 13:42
Also to be clear when we say ancestry checks, we mean: currently the EL (stateful) checks that the EL chain forms a valid and continuous chain of blocks -- and with the zk attester, this logic needs to go somewhere

**taulepton_** 13:42
yep

**taulepton_** 13:48
Ideally, the full test framework should pass irrespective of whether you have an EL or a PE activated.

**taulepton_** 13:48
If we migrate the responsibilities of forkchoice assertions now, this may not hold true.

**taulepton_** 13:51
This may not be practical in some cases because with proofs (in their current form) we can't assert that a payload is invalid in every case.

**kevaundray** 13:52
Can you elaborate?

**taulepton_** 13:53
So maybe some test cases require knowing that a specific block is invalid. Proofs only tell you if a block is valid but absence of a proof does not mean the block is invalid, it just means we don't know if its valid or not.

**taulepton_** 13:54
In the current protocol we only have proofs of validity but not proofs of invalidity

**kevaundray** 13:55
This would be the case where we get a beacon block with an execution payload that is invalid?

**taulepton_** 13:55
yep

**taulepton_** 13:58
So I think we have the following options:
- Do the execution block hash ancestry check during block import (this is a divergence from the spec)
- Do the execution block hash ancestry check in the fork choice store (this requires modification of the CL forkchoice store)
- Do the execution block hash ancestry check in the proof engine, which aligns with the current spec.

**kevaundray** 14:00
I haven't looked at the new gloas changes from LH, but I think the check would go before block import, ie where we do the da checks

**kevaundray** 14:04
> Do the execution block hash ancestry check in the proof engine, which aligns with the current spec.
The option I was thinking of above would be to have the CL expose a list of EL block hashes and have the proof engine use that? 

The difference I'm thinking of here is that the proof engine doesn't know about forking, it just gets a list of EL block hashes that the CL says forms a valid EL chain

**taulepton_** 14:05
could you elaborate

**kevaundray** 14:08
The CL currently has lets say `Vec<BeaconBlock>` so a  list of beacon blocks that form a chain. From this we could derive `Vec<ELBlockHash>` since every beacon block corresponds to an EL block.

If a proof is missing for an execution payload, then the CL wouldn't add the corresponding beacon block to its list

**taulepton_** 14:09
How is that list used in practice?

**kevaundray** 14:11
When verifying a proof, since we want to extend the head, we take the latest EL blockh hash and use that as a public input to verify a proof for example

**kevaundray** 14:12
Or maybe I misunderstand your question

**taulepton_** 14:13
so on a high level you mean replacing the `State` object in the proof engine with some interface on the CL forkchoice store?

**kevaundray** 14:14
yeah exactly, so logic related to head/safe/finalized block stays within the CL

**taulepton_** 14:14
I think it could be done but it will be more invasive I think

**kevaundray** 14:14
Ah maybe it was my internet, I wrote a Rust example and it disappeared

**kevaundray** 14:17
Wouldn’t the interface just be a method that exposes a list of el block hashes?

**taulepton_** 14:18
I'm not entirely sure. I would need to give it more thought.

**taulepton_** 14:20
I definitely think we can optimise and reduce redundancy in the implementation, but for simplicity and isolation, I think it's ok for now.  If possible, it would be great if you could write up some pseudocode in a GitHub issue, and then we can evaluate it with a pseudo-implementation. In the mean time I will proceed with the network sync stuff and then we can loop back to this.

**taulepton_** 14:22
But on a high level I agree there is likely to be a number of optimisations and simplications we can make by leveraging beacon chain fork choice store.

**kevaundray** 14:28
Agreed — the reason I pointed this part out in particular is because I think for forking related logic we ideally don’t want to duplicate

**kevaundray** 14:30
Yeah I don’t think it’s a P0 since PR is still draft, though I also don’t think it’s simpler 😅 unless I’m missing something re what needs to be exposed

**taulepton_** 14:34
I guess what I mean by "simpler" is that everything we need to reason about or modify is within a single, isolated context that we "own", with no external dependencies (i.e., the beacon chain fork choice store) and no changes to any pre-existing interfaces.

**taulepton_** 14:35
But I do also see the argument that there is redundancy here

**taulepton_** 14:36
I think having some concrete pseudo code will help evaluate the feasibility, and if we can fulfil all requirements using the beacon chain FCS.

**taulepton_** 14:57
~~Just looked at this, and it looks like the Beacon fork choice store doesn't hold any execution block hashes~~ <@427491045308235776> edit: it does in the ExecutionStatus type

**taulepton_** 15:52
I’ve looked into this a little more. I think the change is practical. I will impl following networking initial impl completion.

**kevaundray** 16:00
Did you find any additional downsides to doing it from your first cursory look?

**taulepton_** 17:15
For the initial implementation, I'm trying to keep all code paths and types isolated as much as possible. The initial implementation is not focused on optimality but more on so on building something functional, isolated and aligned with pre-existing interfaces. The idea is that when we have something functional, we can proceed with optimisation. There are still some open questions about making the forkchoice store work but I think we can probably address/resolve them when doing the impl.


## Thread: guest program by omerfirmak · Pull Reque...


### 2026-06-10

**omerfirmak** 16:38
<@774033563732541451> , for the dashboard, you are looking to run guests in zkvm emulators instead of natively, right?

**jsign** 16:50
Correct, yes. Since at lesat running in an emulator tests better things can can go wrong when running fixtures compared to run natively.

**jsign** 16:50
For now mostly targeting zisk emulator

**omerfirmak** 16:59
Got it. I will try to see how easy it would be for me to build for zisk. I would be interested in being your first guest integration.


### 2026-06-12

**omerfirmak** 12:49
managed to get the zisk build succeeding but haven't been able to test it yet. leaving it here in case you would be interested in taking a look in the meantime. https://github.com/omerfirmak/zevm/actions/runs/27416505495/job/81030554791?pr=29

**omerfirmak** 19:08
sanity checked it against a fixture from zk test suite, looks good.


### 2026-06-13

**omerfirmak** 11:38
zisk guest binary can be found in the artifacts section on every CI run https://github.com/omerfirmak/zevm/actions/runs/27465753895


### 2026-06-15

**jsign** 12:15
Perfect Omer, I'll try to give it a spin this week!

**omerfirmak** 12:31
I ran the entire zkevm test suite inside ziskemu and ~200 tests are failing, all related to 2 or 3 precompiles. Looks like zisk's accelerators are not entirely spec complaint.

**omerfirmak** 12:32
is this something that has come up before?

**jsign** 13:14
Uhm, I haven't hear about that yet from other guest programs but you're are quite at the edge of being hte first trying all EEST fixtures so I wouldn't be surprised this might be a real issue.

**jsign** 13:14
<@1408119112743256134> , are you aware of any zisk accelerator not being spec compliant by any chance?

**omerfirmak** 13:21
leaving the logs from failing tests here
[attachment: ziskemu.txt]


### 2026-06-16

**jsign** 12:51
<@466102668138512394>, just saw this https://github.com/eth-act/ere/pull/382 -- is this _maybe_ related to what Omer is saying? 😅

**han0110** 13:00
Yeah it could be, mostly non-compliant issues are fixed in https://github.com/0xPolygonHermez/zisk/pull/1104 (and https://github.com/0xPolygonHermez/zisk/pull/1124 but pending for review).

**omerfirmak** 16:33
I will wait until the next zisk release to revisit my failing tests then.

**omerfirmak** 16:40
or I can build from <@466102668138512394> 's fork if it makes sense

**omerfirmak** 16:41
looks like ziskemu was patched as well

**omerfirmak** 17:10
<@774033563732541451>, if I wanted to do some optimizations on my guest, is there a benchmark suite with SSZ input/output that would help me with that?

**jsign** 17:31
I've ready a system where I can fill tests with an external t8n like Geth --- this would allow to fill the benchmarks in EEST to also have the statelessInputBytes and statelessOutputBytes you already know from EEST tests.
I've to double check how ready is Geth reg being "spec compliant" because if isn't that much ready, it might generate wrongish values for those fields but I think for benchmark stuff there is low chance any bug could be a big deal since are mostly blocks looping executing opcodes or similar.

I've to come back to this topic soon, and ideally try to have as an output that in releases also include benchmark fillings. That would be ideal, so in releases are both tests _and_ benchmarks that everyone can use, and we keep execution-specs as single source of truth (instead of getting assisted by zkevm-benchmark-workload or external stuff).

I can ping you back whenever I've something that I try filling locally so don't get you waiting too much.

**omerfirmak** 18:28
That would be awesome, thanks!


### 2026-06-19

**omerfirmak** 09:10
<@466102668138512394> do you have an idea on when the next zisk release is planned for?

**han0110** 10:07
Just saw https://github.com/0xPolygonHermez/zisk/pull/1135 and it seems `1.0.0-alpha` is going to be released, when it's released I'd try to upgrade Ere as well, I think it includes the zkvm accelerator fixes (but https://github.com/0xPolygonHermez/zisk/pull/1024 is still open, so the `ziskos-staticlib` will still do allocation, curious how `zevm` handles this).

**omerfirmak** 10:56
I wasn't aware of this. I can try to work around it, but that definitely needs fixing.

**omerfirmak** 10:57
wrt accelerators, does the api expect guests to do any preprocessing? like validating inputs etc?

**omerfirmak** 12:03
I will give this a try as a workaround https://github.com/omerfirmak/zevm/pull/35

**omerfirmak** 12:15
confirmed working.

**omerfirmak** 12:15
memory traps from the logs I shared above dissapeared.

**han0110** 13:53
I think the only requirement for the caller is ([ref](https://github.com/eth-act/zkvm-standards/blob/main/standards/c-interface-accelerators/zkvm_accelerators.h#L15-L18)):

- Caller MUST ensure all pointers are valid. If a function is called with a NULL pointer, the function SHOULD panic.
- The caller SHOULD allocate and free the input and output memory.

The implementation should validate the input, and ZisK does that I think.

**omerfirmak** 14:01
Ok, thanks!

**omerfirmak** 16:09
https://x.com/ziskvm/status/2067968182829109502?s=20 v1.0.0-alpha is out.

**omerfirmak** 16:23
bumped to v1.0.0-alpha, number of failures are down to 22 from earlier ~280. Looks like there are still issues with bls precompiles..

**omerfirmak** 18:44
https://github.com/0xPolygonHermez/zisk/issues/1137


### 2026-06-21

**jsign** 00:06
<@126385519469789184> hector is <@302463110483148800> here

**wimet** 18:31
<@126385519469789184> Fixed all the bugs https://github.com/0xPolygonHermez/zisk/pull/1140. 
However, I had problems when generating the witness with zkevm-benchmark for the entire zkevm EEST tests from the execution-spec repo for the Osaka fork. Does anyone by any chance generated them? I was pointing to v4.1.0 <@774033563732541451> 

Would like to see if I can generate proofs for all of them, showing that zisk-eth-client is compliant

**wimet** 18:33
Since this takes a lot of time to generate, I am thinking on generating a single aggregated proof (probably after a SNARK wrapper for constant and small size) a ZisK proof of test compliance and publish it in the repo as a compliance artifact for every new release. What do you think?

**omerfirmak** 18:57
I started the CI run with PR changes. results will be on https://github.com/omerfirmak/zevm/actions/runs/27913985274/job/82595904854 when completed.

**omerfirmak** 20:11
its green <@302463110483148800>


### 2026-06-22

**wimet** 10:04
We've just merged https://github.com/0xPolygonHermez/zisk/pull/1140. 🙂

**wimet** 10:06
<@126385519469789184> Have you been able to run ziskemu over all EEST tests? Is it that the BLS ones were the only ones missing to pass?

**omerfirmak** 10:06
Yeap, CI runs all EEST tests

**omerfirmak** 10:10
and they are all green now.


## Thread: hey, I want to share some deep-dive into


### 2026-02-02

**jsign** 15:25
(Sorry was OOO for some days). I think we never could measure in isolation both things apart from the rest. I once did an experiment to separate in different guest programs, but there is always noise around input reading/parsing, and other things.

Usually zkVMs allow to benchmark using cycles but those are a red herring when precompiles are involved (such as keccak which is quite relevant for pre-state and post-state root verif/calc).

I'm planning to use some new tooling in Zisk that allows to measure "real cost" instead of cycles. This can allow us to have better granularity in measuring inside the complete guest program. 

I'll share more when having some numbers!

**taulepton_** 15:29
no problem, hope you had a nice break 🙂

Ahh, I see that makes sense. Please ping me if you are able to get more granular measurements.


## Thread: integrations and standards


### 2026-02-24

**kevaundray** 13:12
1) Yep exactly, the io standard is here: https://github.com/eth-act/zkvm-standards/tree/main/standards/io-interface

No-one has implemented it yet, <@1408119112743256134> is looking into implementing it for ZisK

2) Yep thats where we want to have the specs, the format will be a binary format, we are still playing around with what is the most efficient encoding though

**lukaszrozmej** 14:53
so each client program needs to be able to deserialize that binary format?

**lukaszrozmej** 14:55
what about standard for precompiles? Is it being implemented? We are trying to integrate ZISK precompiles now and it is a problem for us, due to ZISK doesn't expose something EVM equivalent but there is a rust library in-between

**kevaundray** 16:38
yep, but right now I'd suggest to use the default format that the zkVM comes with.

Just to start from a common understanding, the flow is roughly:

```rust
fn main() {
   // Host program

    // Get input from rpc
    let block = nethermind::get_block(100);
    let execution_witness = nethermind::debug_execution_witness(100);
    let chain_id = chain::mainnet();

    // Serialize
    let block_bytes = block.to_bytes();
    let witness_bytes = execution_witness.to_bytes();
    let chain_id_bytes = chain_id.to_bytes();
     
   // Host writes to guest program
   zkvm::write_input(block_bytes);
   zkvm::write_input(witness_bytes);
   zkvm::write_input(chain_id_bytes);
}
```

```rust
fn main() {
   // Guest program

   // Read the input from memory that was written from host    
   let block_bytes : Vec<u8> = zkvm::read_input();  
   let witness_bytes : Vec<u8>. = zkvm::read_input();
   let chain_id_bytes : Vec<u8> = zkvm::read_input();
   
   // Deserialize
   let block = from_bytes(block_bytes);
   let witness = from_bytes(witness_bytes);
   let chain_id = from_bytes(chain_id_bytes);

   // Now the program can use the block, witness and chain_id
}
```


Note: The actual `read_input` and `write_input` methods are more low level and will just retrieve bytes.

So `to_bytes` and `from_bytes` need to match as you know and currently most zkVMs use bincode, it comes with their SDK.

**kevaundray** 16:39
How I see this playing out, is that we define a `from_bytes` and `to_bytes` that is available to all languages or just use an off the shelf thing like bincode

**kevaundray** 16:40
Let me know if this doesn't make sense 🫡

**kevaundray** 16:40
precompiles also have a standard here: https://github.com/eth-act/zkvm-standards/tree/main/standards/c-interface-accelerators

**kevaundray** 16:41
So the idea is that you would use a C header

**0xrubo** 19:34
<@427491045308235776> what we're working on now is the guest app. i believe that host app is a third party that fetches the data from exec client, serializes it and feeds the guest app, right? otherwise, please elaborate. thanks.

**kevaundray** 19:40
yep this is correct -- I mainly wrote the host to illustrate the workflow, ie the serialization done by the host would need to match the deserialization done by the guest

**kevaundray** 19:46
Is there a link to your guest program by chance? I had to do something similar in Golang here: https://github.com/eth-act/skunkworks-tama/blob/eff8e3af014b5a0777f071b73530d64659781b88/tamaboards/serialization/serialize.go#L12

Essentially the `from_bytes` and `to_bytes` methods are defined in Go

**0xrubo** 20:16
our guest is unstable with lots of hardcoded stuff in very early stage here: https://github.com/NethermindEth/nethermind/tree/master/tools/StatelessExecution
and now being heavily refactored here:
https://github.com/NethermindEth/nethermind/tree/feature/stateless-zisk/tools/Stateless/ZiskGuest

**kevaundray** 20:26
This looks great

**kevaundray** 20:27
Ah okay so you already have a ReadInput method: https://github.com/NethermindEth/nethermind/blob/fcfd95c60296b7a5719c456ea5ab272e74b8082b/tools/Stateless/ZiskGuest/Zisk.Memory.cs#L15

**kevaundray** 20:28
I would add a Serialize and Deserialize method, one that works for you and is optimal, then we can look at all of the different impls and standardize on a single one

**kevaundray** 20:28
bincode is a rust native thing AFAICT, so we may need something more custom

**0xrubo** 22:34
i'm not familiar with it but noticed that in zisk docs. worth to consider?

**kevaundray** 22:39
Since its very Rust specific, I think it may take up quite a bit of your time to get it working (In Rust, we usually put a procedural macro ontop of the structure and it works, which is not possible with C#) -- I would probably reach for MemoryPack and see what the performance characteristic is

**kevaundray** 22:39
or MsgPack


### 2026-02-25

**lukaszrozmej** 15:26
1. So you are saying we should also develop the host program to call the zkvm?
2. IMO The host program and the format should be standarized, so guest programs are interoperable
3. All this sounds so much rust biased, that making it an even playing field and proper standards, while aiming for prod this year sound ambitious

**0xrubo** 16:57
> i believe that host app is a third party that fetches the data from exec client, serializes it and feeds the guest app, right?
<@628018527470616606> by *third party* above, i meant that the host app is not on us (we don't develop it) -- someone who wants to prove blocks with the guest and zkvm of their choice. right <@427491045308235776>?

**kevaundray** 16:58
yep exactly

**kevaundray** 17:04
1) no, you essentially just need to pick a serialization library for serializing and deserializing the input. The input itself will be defined in execution specs.

2) I think how witness data is fetched won't need to be standardized, someone can use eth_getProofs or debug_executionWitness or infura -- as long as the input format matches then it doesn't matter

3) We started doing this a year ago, so a lot of it has already been made less rust based, like the RV64IM standard instead of using rust forks and the IO standards. I think its very achievable and of course, I'm happy to help wherever I can to accelerate things on the nethermind side

**kevaundray** 17:05
The zkVM itself just needs an `input.bin` file and the Nethermind ELF


### 2026-02-26

**lukaszrozmej** 10:10
I'm confused:
1. The serialization format should be standarised. It's like RLP and SSZ for things to be compatible you do need to be able to deserialize the input data ?
2. Sure, source diversity is expected, but if you download proof in one serialization format and your guest program expects different than what's the point?
3. I'm confused, the `input.bin` a serialized (block, witness, chain_id) tuple? Then either I need to develop my host app to serialize it in a way that my guest app will be able to deserialize... OR standarise the serialization format - as RLP and SSZ are standarised.

**lukaszrozmej** 10:10
but that 3rd party needs to be in sync with my deserialization in guest program, either a common standard or it just became 1st party

**lukaszrozmej** 10:13
I would hope for that standard so I literally download a blob from somewhere and can reliably feed it to guest program running in zkvm without any fiddling

**lukaszrozmej** 10:13
otherwise we have explosion of actual blob formats due to difference of serialization


### 2026-02-27

**0xrubo** 01:46
that's my understanding as well. i believe that's what we have now, and what these standards work is trying to cover. so, if you wanna use some stateless exec client, you to take the block, witness, and check that guest exec client requirements for data serialization, implement them yourself, and pass it. unless exec client has a small tool doing that for you.

**0xrubo** 01:51
for now, yes. and we're adding our own simple format to the existing ones. i'll share the details by monday with you and <@427491045308235776>

**0xrubo** 02:01
i presume that for big mainnet blocks, both rlp and ssz are too heavy. we may need a lighter format, given zkvms are not fast. but we can partially go with rlp, as rpc interface is able to return blocks in rlp, making it very convenient to pass them that way


### 2026-03-02

**lukaszrozmej** 16:09
<@427491045308235776> can you comment more?

**kevaundray** 17:05
1) Yep the guest program will deserialize input data

2) The proof never gets ingested by the guest program unless I'm misunderstanding. Proof is ingested by the CL

3) Yep exactly -- I was proposing that we standardize after everyone explores what works for them, but also happy to go with ssz for now since it should be more efficient than rlp but less efficient than something like bincode in rust

**kevaundray** 17:08
For this PR, we went with rlp because there is no ssz library in the execution specs: https://github.com/ethereum/execution-specs/pull/2362#pullrequestreview-3877322130

Once this is merged, we will have a release and I can browse your code for the changes needed! If you already ssz the ExecutionPayload, then this is most of the work already done when we introduce ssz

**0xrubo** 17:10
thanks, i'll check it out. meanwhile, we got [this](https://github.com/NethermindEth/nethermind/tree/feature/stateless-zisk/tools/Stateless#input-serialization) for now for the input serialization

**kevaundray** 17:31
Looks good -- in the specs, we remove keys btw

**kevaundray** 17:31
The keys may be added back in the future with the rationale that they allow us to do prestate checks before execution

**kevaundray** 17:46
btw I wrote this four weeks ago in a hackmd, it might help the mental modelling for this
[attachment: Screenshot_2026-03-02_at_17.46.22.png]

**kevaundray** 17:48
So theres the "stateless" part that can be ran on a normal machine and tested. This has nothing to do with zkEVM.

Then theres stateless being executed under a zkvm

**kevaundray** 17:48
Not saying I saw anything to warrant this, just wanted to share 😄


### 2026-03-05

**lukaszrozmej** 16:29
ok got it so the serialization format will be standarised, just later


### 2026-03-07

**kevaundray** 17:14
Was looking at the nethermind code to see what changes are required once the text fixtures have been officially released (next week):

- It seems like you don't use the `keys` field in the executio witness, which is great because the fixtures removes them

- SSZ is required however you have a SSZ library already. From what I can tell, it doesn't work with Lists of Lists, but this can be solved with AI tbh

- In order to ingest the tests, I think you will need to hook up stateless execution to EEST. 

What this would mean is that when you run the EEST tests, it would first validate blocks using a database. Then it would generate the ExecutionWitness for the block, and use that to then validate the block statelessly. The test would then check that the result from stateless validation equals the results from stateful validation

**kevaundray** 17:15
For the test fixtures, we encoded it using ssz (which is in spirit close to what you've done with the manual encoding) -- I can answer questions on this when the fixtures are released or can point you to the execution specs

**kevaundray** 17:16
Ah I guess one thing to note, is that none of the above initially requires zkVMs, we would just be testing native execution of the stateless library with EEST, then after we can test riscv emulation of the tests against each zkVM

**kevaundray** 17:17
Let me know if anything I said above sounds off or is unclear, especially the part about your code, as I could be misunderstanding something!


### 2026-03-10

**0xrubo** 18:17
apologies for the late reply, just noticed it. regarding eest, i have to check later since now we're laying out our foundation and are close to finish. as far as i understood, this ssz stuff comes from eest, right? if so, i'll check them together

**kevaundray** 19:02
Yep I added in the ssz format into EEST


## Thread: just a heads up on a pr i opened https


### 2026-08-11

**jsign** 13:22
goes more into the direction of simplifying some justification for input max limits, in the same vein as eip7688.

**jsign** 13:22
happy to hear any pushback/feedback on this!

**jsign** 20:11
merged!


## Thread: multi zkEVM


### 2026-05-15

**kevaundray** 14:01
Hey, thanks for the interest!

Currently we require only a single block to be proven at once. There is a similar idea known as sub-blocks which we are experimenting with, that allows one to segment a particular block into small blocks and prove those in parallel, it might be of interest to you 🫡

**xrs_01** 14:16
That sounds very interesting, could you please link me to that proposal? I wasn't aware there was anything similiar. I actually use the term sub-blocks in my own research post!

**xrs_01** 14:16
https://ethresear.ch/t/why-homogenizing-the-execution-of-the-world-computer-beats-scaling-through-fragmentation/24860 Here's my own post if you're interested!

**xrs_01** 14:17
Thank you again

**xrs_01** 14:18
I think the idea of proving in a tree structure is particularly cool because it lets you have throughput with only logarithmic overhead

**kevaundray** 19:33
I think Ignacio may have a write-up somewhere -- you can also check succincts proof of concept here: https://github.com/succinctlabs/rsp-subblock?ref=blog.succinct.xyz

**xrs_01** 19:51
Thank you for sending that on. That's a similar idea but the key difference is that in my case the sub-blocks are split across multiple validators, which means really the sub-blocks can be as large as whole blocks. The idea is that you can execute multiple blocks at once and recursively prove them to effectively "shard the execution".

**xrs_01** 19:52
Basically the bottleneck is the time it takes to execute one branch of the tree, which for a hexary tree with 10s of thousands of blocks being executed at once is only about 4 sequential snark proofs; the rest of the tree's throughput you get for free

**xrs_01** 19:53
If I'm right, and the networking layer or the parallelization doesn't get in the way, you can potentially reach 100,000 TPS+ with stateless verification

**xrs_01** 19:54
The nice part about it though is that if the network is asynchronous or otherwise really unhealthy, you can just prune parts of the tree, so the chain always has liveness

**xrs_01** 19:55
I haven't interacted with Ignacio but do you think we could please include him in this convesation?

**xrs_01** 19:55
I'm new to research but I'm really excited about this idea and haven't been able to find many people to talk to about it

**kevaundray** 20:11
Ah he is <@774033563732541451> on discord

**kevaundray** 20:11
He may be a bit busy, so may not reply soon 😄

**kevaundray** 20:16
I think one assumption that this seems to make is that any validator can create a zkVM proof for a subblock?

**xrs_01** 20:16
No worries thank you

**kevaundray** 20:17
It may also be fruitful to say why the proof size is not a concern re network bandwidth

**xrs_01** 20:17
Yes the assumption is that the capability is there; the idea though is that in a mono-block model they would instantaneously have to have it during any given slot, since they can always randomly be the proposer. In this case they actually just get the opportunity to contribute every slot

**kevaundray** 20:18
In the mono-block model, I think a proposer could delegate this to the builder?

**xrs_01** 20:19
The networking bottleneck is also only as high as it is along any given branch; one nice thing though is that every validator in the tree knows there neighbouring nodes upwards and downwards, so they can direct any data directly in an efficient manner

**xrs_01** 20:20
in ePBS that will be the case and it will be enshrined, yes. It still works though if you switch the semantics to being "the builders are delegated the sub-blocks" rather than the validators; in this case it's multiple builders executing in parallel as opposed to multiple validating nodes

**xrs_01** 20:21
The system does still work with ePBS

**kevaundray** 20:22
Okay I see, would a builder need to be paid for creating subblocks for a block that is not their own in this model?

**xrs_01** 20:23
The block in a way still is "their own", it's just a fraction of a larger share; so yes they still get a reward for their sub-blocks.

**xrs_01** 20:23
You basically would be splitting the reward across the participating parties

**kevaundray** 20:23
Can you say what happens if one of the builders in charge of making a proof for one of the leaf disappears?

**kevaundray** 20:23
I'm not yet convinced that networking is not an issue 😄

**xrs_01** 20:27
It's actually execution committees that execute blocks, not individual builders, so there's a degree of redundancy. I call it a "Dexary tree", which means delegated execution N-ary tree. In a hexary tree there's 16 builders in one execution committee, so all 16 would have to fail for them to miss their block. There's also 16 in the "aggregation committee" above. To answer your question, if they do end up missing their sub-block, same as if a slot is missed by a proposer, the nodes just move on and keep building the tree upwards

**xrs_01** 20:32
It's the same reason why on the consensus layer BLS aggregation isn't a networking problem: the fact that committees are established means you have localized networking environments running in parallel. You basically establish a really efficient path through the network for distributing data since you know the structure of the committees in the tree

**kevaundray** 20:34
Ah I was assuming that the execution committee would be builders since they need GPUs in order to do it.

I believe one way to view the idea is that there is a building phase and a proving phase. 

In the building phase, we can do two things:

- Build a block and then split that block into N sub-blocks 
- Allow the capability to build N blocks in parallel such that they do not touch the same state

Once building is done, then the proof generation part would either:

- recursively prove the N sub-blocks. This is possible because the sub-blocks in this case came from a single block and that block was split appropriately. The difference here is that if one of the components is missing, then the whole block is invalid.

- recursively prove the N sequential blocks. Assuming we somehow have N sequential blocks, then if one of the blocks fails, I think you are arguing that this is somehow okay since the blocks are in some sense independent.

If this sounds correct, then I think in the second example, it seems like we do not have a state root that summarises the state of the chain after applying those N blocks?

**kevaundray** 20:36
I think for BLS the data is small so its okay, though even with that there can be a lot of duplication and wasted bandwidth. This may become a lot better with new research avenues like ethpp2p though

**xrs_01** 20:39
Point one:
My idea was that the building and proving is happening at the same point, by the same committees; the element of parallelism is true that you're making a best-effort to split them up to be parallelizable, but I also proposed having aggregation committees solve any dependencies between state changes at higher layers. 

Point two:
If one sub-block is invalid, it doesn't invalidate the entire larger block. Since the proofs are recursively aggregated, the state-changes of the sub-block just wouldn't have taken place. In other words, by the time the higher layers started building their recursive proofs, they wouldn't have the sub-block available, so wouldn't include it in their proofs.

**xrs_01** 20:40
It is a localized thing though, and if the networking does start to fail, you just lose a small part of the execution

**xrs_01** 20:41
It's similar to BLS in that way; if you lose a committe's attestations, they just aren't included, it doesn't break anything else

**xrs_01** 20:41
The closest comparison I can give is actually the Lean Multisig

**xrs_01** 20:45
I do hope the concept is coming across because I think it is very cool, and should be explored even on a minimal level

**xrs_01** 20:46
I think the idea that at any one time only one validator should be executing is a huge oversight. I feel like you cannot scale a world-computer by executing the entire universe on one thread.

**xrs_01** 20:46
If you even did something basic like there are 16 builders per block and their proofs are aggregated into one you could get a large margin of scaling even without the tree-structure

**kevaundray** 21:06
Yep I understand, sounds like a cool research direction! -- you could also potentially check out multiple concurrent proposers (it doesn't have zk, but its in a setting where multiple proposers are proposing "subblocks"/shreds in parallel)

**kevaundray** 21:08
I think your idea is that block proposer at the top is the one who sees all state changes and eventually constructs a block with the state root?

**xrs_01** 21:09
Sounds interesting I'll see if I can find anything on it. I think the succinct proving is really nice though as it lets you basically execute sub-blocks across the entire network and basically recursively prove them upwards so the changes propogate in logarithmic time, and you still end up with only one proof at the end. Thanks for engaging with the idea because I've been running around desperately trying to convince people it's a good idea!

**kevaundray** 21:09
for mcp, this might be a good resource: https://eprint.iacr.org/2025/1772.pdf

**xrs_01** 21:10
Yes. I also imagine that with the zk part of the zk-snark you could compress the overhead from the transaction set that they have to prove actually executed on the state, so they really are not even proving anything other than some set of valid transactions existed to transition the state. When you combine this with the "virtual mempool" and full DAS you get a really nicely sharded network

**kevaundray** 21:12
I think it's good to explore things, you may discover something new!

I haven't looked into it in detail, so I could just be missing something important re networking

**xrs_01** 21:13
Just based off the abstract it sounds like it goes further in the direction of increasing censorship resistance/the democracy of proposing rather than increasing throughput

**xrs_01** 21:13
could be wrong though

**xrs_01** 21:13
will look into it further

**kevaundray** 21:15
yeah this is for censorship resistance, though the context is the same, where we have multiple proposers/block builders at one slot whom are building a part of what will be the final block

**kevaundray** 21:15
If you imagine Ethereum had that architecture and then we wanted to add zk, we would potentially end up with the architecture you are proposing

**xrs_01** 21:16
In a way definitely, but then you'd reach the actual algorithmic problem of managing the large magnitude of separate proposers and proofs, and that's where I think the tree structure would be really nice

**xrs_01** 21:18
But I do think the overall homogenization of the execution, the data, and the consensus processes is the desired fate of Ethereum

**kevaundray** 21:19
In that paper, they solve one dependency issue by taking the union of all transactions (removing duplicates) at the end vs in your architecture you apply the state changes first at the leaves, so in order to remove duplicates it would need to be on the state diff

**kevaundray** 21:20
One way to make your idea more palatable would be to perhaps focus on the case where there are two sub-blocks/shreds and then walkthrough the steps from there

**xrs_01** 21:20
In my architecture an IL is actually used to decide exactly which transactions the committees will execute before hand on the consensus layer. This is why the networking is improved, because the transactions can basically be streamed to the correct committees

**xrs_01** 21:20
I call it a virtual mempool

**xrs_01** 21:21
Yeah I've been thinking that lol

**xrs_01** 21:21
It does make a lot more sense on a more basic level as opposed to the network-wide architecture I was proposing

**xrs_01** 21:22
What I meant by dependencies is the fact that it's actually really hard to seperate the block into totally parallelizable batches of transactions, so some will inevitably touch the same state. In that case the nodes higher in the tree will resolve the intersections by executing the lower-fee transactions sequentially after the higher-fee ones

**xrs_01** 21:23
Those are just small edge-cases that need to be handled

**xrs_01** 21:23
The overall bottleneck is still only Amdhel's law + proving and networking

**xrs_01** 21:25
Overall do you think there's a place for this in the research-space? I'd like to keep exploring it and I think it fits really well into a "Lean Execution" roadmap I'm starting to explore.

**xrs_01** 21:26
One of the more recent realizations I had is that the XMSS attesting that actually occurs in the Lean Multisig can actually be done in real-time within the execution tree, so you can have validator's/builders attesting to the slot during the execution of their own sub-blocks

**xrs_01** 21:27
Nonetheless I think it fits well into the Lean Ethereum roadmap

**kevaundray** 21:46
I think it would be good to first have the basic idea more fleshed out to gather feedback. 

The edge cases you mentioned above, don't seem that small to me, but perhaps I'm misunderstanding something. I imagine others may also not immediately understand either


### 2026-05-16

**xrs_01** 10:49
That makes sense, thank you. I'll definitely work on a more technical and practical research post to develop the idea further; the original post definitely reads more like a manifesto. I think the most intuitive way to understand it is by coming to the conclusion that the current architecture of 1 block-builder per slot is far from desirable in a decentralized network. Even on a basic level, if you did something like have 4 builders per block that execute disjointed (by interactions with state) parts of an inclusion list that seems beneficial.

One analogy is that single slot finality would end up being equivelant to an army of archers (validators) shooting at a single tree (block) within a vast forest of potential execution capacity (more trees) across the network. I personally think that monolithic execution is just a strange fallacy on-par with the famous "mountain man fantasy" of having every node re-verify the history; I hope that's not too controversial to say. 

Thank you very much for engaging with the idea as it's been hard to get feedback!


## Thread: nethermind issue #10749


### 2026-04-15

**kevaundray** 20:15
Yep exactly, Ignacio posted a message here: https://discord.com/channels/595666850260713488/1451216716062523507/1490746436164391014

**0xrubo** 20:19
yeah, i've seen that. just wanted to double check with you as those tests don't look much different from bal's ones. let me check with him then. thanks.

**kevaundray** 20:25
Ah its the block fixtures that will be different -- plus some execution witness and stateless program specific tests

**kevaundray** 20:26
So the tests build on top of the bal devnet, and the Block fixture now includes three new fields: execution witness, statelessInputBytes, statelessOutputBytes

**kevaundray** 20:27
Ah okay you are talking with ignacio in the other thread 😄

**0xrubo** 20:27
gotcha. that was helpful. thanks

**jsign** 20:29
Cross link to other thread; https://discord.com/channels/595666850260713488/1490746436164391014/1494071488553160775


## Thread: proof engine(verifier)_ end goal


### 2026-02-04

**kevaundray** 19:13
I think ultimately it will use some sort of FFI to reduce the latency even further; the verifier part of the proof engine should be a lot smaller in size than the prover

**manunlp** 19:18
So no plan to create a "proof engine library with only verification capabilities", that could be used directly in the beacon client binary (as done with the c-kzg lib)?

**kevaundray** 20:49
Ah there is a plan, and it would have the same API as the binary

**kevaundray** 20:49
I think we don't want to do this now because it would introduce friction and docker containers is easier

**kevaundray** 20:50
Nothing particularly wrong with the docker solution imo though


## Thread: quick question. from what I can see,


### 2026-05-02

**jsign** 21:47
Yep, that's correct. We usually rebase on the latest devnet. Latest release is on top of bal devnet 3. Soon will rebase on the latest stable one after interop.

**omerfirmak** 21:49
Thanks! I just got done with the work to get Osaka blockchain tests passing. Wanted to move on to zkevm tests, but I guess I will have to start working on amsterdam first.

**jsign** 21:51
Are you working in a full guest program apart from an evm?

**omerfirmak** 21:53
Yeah, wanted to make use of the evm implementation somehow. A stateless client seemed like the only achievable goal with limited resources 😄


### 2026-05-03

**omerfirmak** 09:22
follow up question, should I be looking at `snobal-devnet` or `bal` fixtures for the latest amsterdam spec?

**jsign** 13:37
For bleeding edge, prob [this](https://github.com/ethereum/execution-specs/releases/tag/tests-snobal-devnet-6@v1.1.1), but I will be double checking with the testing team tomorrow if there is (or will be soon) a new stable EEST release to rebase zkevm with the latest stuff. I can keep you posted.

**omerfirmak** 14:04
looks like that tag doesn't have a corresponding execution-spec-tests release

**omerfirmak** 14:05
https://github.com/ethereum/execution-spec-tests/releases/tag/snobal-devnet-6%40v1.1.0 might be the most relevant for me right now


### 2026-05-04

**jsign** 17:01
Talked with Felipe, and he told me the will be working in some stuff post-interop and prob making a new clean release in the next days or next week. So probably we will target a new zkEVM release on top of that branch whenever is created.

**omerfirmak** 17:11
sounds good, I should make some progress in Amsterdam support until then. Thanks!


### 2026-05-06

**omerfirmak** 16:54
Looks like full BALs are part of zkevm fixtures, but are they expected to be avaiable to guest programs too? They don't really need them but it might be easier for guests to verify them if the full BAL is available.

**jsign** 16:55
Since blockAccessListHash is part of the EL header, then more than "easier" I think is unavoidable that the guest program must validate it (even if not used a priori for performance).

**omerfirmak** 16:57
I think it is avoidable, no? guests can generate BALs themselves during execution and check it against the block header.

**omerfirmak** 16:58
But it kinda makes the allocation patterns of EVM worse, so I'm not sure if it is worth trying to avoid having them in the input.

**jsign** 16:59
Ahh you mean removing it from the execution payload. Yeah, I think ideally we would like to use the exact same defs as consensus-specs; but i agree a priori those bytes aren't useful per se.

**jsign** 17:00
It also helps a bit the ELs that are stateful to become stateless without changing things too much. But I think this doesn't fully apply to other guest programs like yours that are fully designed to be stateless from day zero.

**omerfirmak** 17:01
> I think ideally we would like to use the exact same defs as consensus-specs

I guess the idea with this is to make the testing easier, right?

**omerfirmak** 17:02
> But I think this doesn't fully apply to other guest programs like yours that are fully designed to be stateless from day zero.

Yeah, I am trying to make it as generic as possible but I'm leaning more towards stateless-friendliness most of the time.

**jsign** 17:02
I think is more like making CL lifes easier while veirfying the public inputs. Since if we now invent new ExecutionPaylads sturcts, that can create some complexity on the CL side on what new payload request hash tree root values are compard to "unchanged" things

**omerfirmak** 17:03
I see, makes sense 👍


## Thread: whitelisting provers


### 2026-02-10

**kevaundray** 12:17
Currently the prover pubkey needs to be a validator public key yep -- we agreed to explore this more in the future; I left a comment here: https://github.com/ethereum/consensus-specs/issues/4885#issuecomment-3828878893

**manunlp** 12:19
Thanks. Actually it's written here:
> [REJECT] `proof.prover_pubkey` is associated with an active validator.


## Thread: why not use evmYulLean_


### 2026-06-10

**kevaundray** 16:02
question asked by <@411317441688371202>  to <@1369712771683319879>  on the breakout call

**dhsorens_26042** 16:02
perfect 👌

**dhsorens_26042** 16:05
EVMYulLean is a strong first choice for use as a formal spec. some blockers include that it's not fully up to date. a more subtle reason is that it was a spec designed for smart contract verification and there are some aspects of evm-asm that need a more robust spec (relating to the STF/global state etc) that may not make it a very good guest program spec, as it stands

**dhsorens_26042** 16:05
Francesco's EL-IR is very interesting to me as a formal spec language and it might be nicer over the long run

**dhsorens_26042** 16:05
But EVMYulLean is by no means ruled out!

**dhsorens_26042** 16:06
we just want to think carefully about it, since this could end up growing into a "canonical spec" alongside the Python specs

**frangio_** 19:42
thanks for the detail! i see now that EVMYulLean was designed for smart contract verification, that explains some mismatch

> since this could end up growing into a "canonical spec" alongside the Python specs
but yes, that would be great and it's why i was asking. i'm hoping we can agree on a canonical spec for everything in lean that needs evm semantics (context: i'm writing a compiler targeting evm, though i'm far from the point where i'll need this)


### 2026-06-11

**dhsorens_26042** 08:56
oh, brilliant. yeah, I agree, having formal semantics that everyone agrees on and uses would be a huge win imo


## Thread: zkboost + EWS changes needed for 8025 changes


### 2026-02-24

**kevaundray** 13:24
Context: EWS was originally created as a layer between proof systems that would:

- Connect to multiple CLs and ELs
- Listen for new blocks from the CL
- Whenever a CL receives a block, EWS would check to see if it has already created a proof
- If not, ask the EL for an execution witness and generate the other EL inputs needed for the proof
- Request proof from "provers"
- Send proof to CL

So from the CLs perspective:

- They receive a block and wait for a proof to arrive.
- After X seconds someone sends them a proof via their RPC endpoint
- They validate the proof and forward it to the rest of the network

**kevaundray** 13:25
EWS = Execution Witness Sentry since we initially wanted a layer that could very quickly fetch the execution witness

**kevaundray** 13:25
cc <@466102668138512394> and <@402080271563751435>

**kevaundray** 13:27
There have been a few changes to 8025 (and some changes that would require zkboost as we know it) to change -- do we know what those are?

<@402080271563751435> when we spoke you suggested changing the CL such that its more of a subscription like model, perhaps you and Han can coordinate around this and the other changes needed?

**kevaundray** 13:28
I think Proof Engine is now very ambiguous 😄

**taulepton_** 13:28
Yes, happy to collaborate with <@466102668138512394> on this.

**taulepton_** 13:28
> I think Proof Engine is now very ambiguous 😄
Certainly agree 😅

**taulepton_** 13:29
I'll write up some thoughts on the problem space and some solution proposals that we can discuss.

**han0110** 13:37
That'd be nice, happy to help on anything, mainly would like to implement a reference Proof Engine with Ere, and integrate it into `ethereum-package` once it's defined, so we can test the end-to-end optional proof flow more easily.

**taulepton_** 13:39
Could you elaborate on what you mean by Proof Engine here. Do you mean zkboost?

**han0110** 13:42
I mean the entity that provide the RPC endpoint `engine_requestProofsV1`, I think zkboost can be a reference implementation of such service (it's originally built for generic proving API request, but I'm wondering if that's necessary, Ere already provides similar thing)

**taulepton_** 13:43
Oh ok so you think we will deccomission zkboost and just use Ere directly?

**han0110** 13:47
Ah zkboost still needs to exist to provide proof of multiple zkVM/guest combination (the `proof_types`), but underlying it forwards to one of Ere server to generating the proof (Ere server is built for single zkVM and initialized with single ELF).

**taulepton_** 13:58
So the two main open questions are:
- what do we name zkboost in a general sense (currently we use the term proof engine to refer to both the CL component responsible for handling proofs and zkboost as the proof engine)
- Migrate `engine_requestProofsV1` to a subscription based model. 

Currently the specs expect the proof engine backend / zkboost to send the proof back to the validator for  `engine_requestProofsV1` requests, but this is undeseriable as we have to configure the proof engine backend to know about the validator and it also means its awkward for multiple validators to use a single proof engine backend. Ideally we should migrate to the validator always pulling from the proof engine backend using the `ProofGenId` and some sort of subscription / polling model. 

The subscription model on a high level would work as follows. We call `engine_requestProofsV1` which returns a `ProofGenId`, we then repeatedly poll zkboost (proof engine backend) to give us the latest status of the proof generation process associated with the `ProogGenId`, this polling mechanism should yield the proofs as soon as they become available. I'm not sure about the exact mechanism of how this should work. For example should `engine_requestProofsV1` create a websocket subscription or is http polling a better way to implement this?

**han0110** 14:11
> what do we name zkboost in a general sense
yeah I also find this confusing 😅, I tell myself that the CL component is proof service (so it's communicating internally in between beacon node and validator), and zkboost as proof engine spec reference implementation, not sure how to name them better

> Migrate `engine_requestProofsV1` to a subscription based model.
this'd be nice, also struggled configuring the CL endpoint for zkboost when integrating it into `ethereum-package`, I think either SSE listening (on specific `ProofGenId` or all proof updates)  or websocket will be better than polling, since latency is important in this case

**taulepton_** 14:37
I think proof service and proof engine could work. I'm also curious about the idea of having the external component being called a proof node. I think this conversation can continue we don't necessarily need to settle now.

<@466102668138512394> SSE is used extensively in other CL components so maybe it makes sense to reuse it here?

**han0110** 14:44
proof node sounds more like external component indeed (thought about proving/proof layer but I guess it doesn't make much sense)

> SSE is used extensively in other CL components so maybe it makes sense to reuse it here?
yeah make sense to me, I'd imagine it'd be easy for different programming language to integrate (not sure about WS)

**taulepton_** 15:09
Yes that makes sense to me. Would you be able to do a quick review of SSE and confirm it is portable across languages and fits our requiements. It'd also be great if you could map out / write an initial spec for how it would work in practice. For example do we expect to have full proofs provided via SSE events or would it just provide events with a reference to the proof and proof gen id?

**han0110** 15:23
Sure, will do a review on SSE, and think about how the proof engine deliver the proof (will test if it works fine for large data)


### 2026-02-25

**han0110** 12:48
- On the SSE review, checked all the CLs, for those that separate beacon node and validator client, they have the validator client use SSE to get events from beacon node, so I think using SSE to integrate with the proof node would be okay (I'd start to call it proof node to avoid confusion)
- On the initial spec for proof node, did a draft here https://hackmd.io/@han/BJAmNVhu-g, the diff from eip8025 are mostly to make latency as small as possible, not sure if all make sense tho

**taulepton_** 13:39
I'm having trouble providing feedback on the hackmd in the browser, so I will write it inline here. 
- Using HTTP instead of JSON-RPC makes sense.
- Using the new payload request root as a deterministic handle for proofs in combination with the proof type is objectively better than using the ProofGenId. I support this change.

I think the endpoint naming makes it appear to be a REST service rather than an RPC. Is this by design? For example, execution_proof_requests vs request_execution_proofs.

I wonder if, instead of having global SSE events, we could have proof generation request-scoped SSE events. It would work something like this:
POST /v1/execution_proof_requests -> new_payload_request_root
GET   /v1/execution_proof_requests/{new_payload_request_root} -> SSE stream

I'm not sure if request-scoped is better, but just a thought.

At a high level, I agree with the proposal. Nice work on this!

**han0110** 14:33
> I think the endpoint naming makes it appear to be a REST service rather than an RPC. Is this by design? For example, execution_proof_requests vs request_execution_proofs.
Right, tried to make it standard or common, but no opinion on the naming. Can definitely do RPC verb naming.

> I wonder if, instead of having global SSE events, we could have proof generation request-scoped SSE events.
Thought about this, if the proof is attached in SSE, I think this'd be definitely better, to avoid unwanted proof being sent. But if the proof is not attached but a just a update on proof status, I think it'd be fine to subscribe to global SSEs

**taulepton_** 14:36
> Right, tried to make it standard or common, but no opinion on the naming. Can definitely do RPC verb naming.

I don't have a strong preference here. Was just curious about the rationale.

> Thought about this, if the proof is attached in SSE, I think this'd be definitely better, to avoid unwanted proof being sent.

Is it possible to have multiple validators/beacon nodes use the same proof node. If so, then they may only want to subscribe to events related to requests that they initiate?

**han0110** 14:45
> Is it possible to have multiple validators/beacon nodes use the same proof node.
Right, if multiple bn/vc share the same proof node, it makes sense to support subscribe events with a filter (e.g. `/v1/proof_events?new_payload_request_root=0x...`)

**taulepton_** 14:52
Do you think it should be a totally different events endpoint or reuse the same endpoint prefix:
```
POST /v1/execution_proof_requests -> new_payload_request_root
GET  /v1/execution_proof_requests?new_payload_request_root={new_payload_request_root} -> SSE stream
```

**taulepton_** 14:52
I'm not sure what is preferable

**taulepton_** 14:52
I suppose if we keep it separate then we could introduce other event types in the future

**han0110** 14:55
That's what I thought so named it generic `/events`, but reusing the endpoint looks pretty straightforward actually. Perhaps we can generalize in the future when new event types come up?

**taulepton_** 14:56
That sounds reasonable to me

**taulepton_** 15:03
I think we should proceed with your proposal

**han0110** 15:11
got it, will update the SSE API name and try to implement it in zkboost (just need some small api changes), and when the lighthouse 8025 branch is ready I can try to do the e2e test

**taulepton_** 16:00
The current lighthouse 8025 branch is ready to run this test

**taulepton_** 16:02
Well, we need to update the interface from JSON-RPC to HTTP + SSE but other than that its good to go.

