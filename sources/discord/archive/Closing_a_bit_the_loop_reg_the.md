# #Closing_a_bit_the_loop_reg_the

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**latentstate** 15:13
<@402080271563751435> I’m working on a consensus-spec catch-up PR for Grandine’s EIP-8025 data model. We want to stay aligned with where consensus-specs is heading so Grandine can verify Ethproofs-compatible execution proofs against the same data model.

If we stick to what’s already merged, the change is pretty small. We introduced `SszNewPayloadRequest` because `NewPayloadRequest` wasn’t SSZ-compatible yet, but we needed its root for payload binding. Now that it is, we can drop the extra type and rename ours.

I wanted to get your read on a few open PRs before I finalize the design. Do you expect #5642 and #5643 to land roughly as written, and would you start aligning clients with those changes now or wait until they merge?

Also, #5593 changes `ProofData` to a bounded `ByteList`, while #5642 keeps it progressive and adds a limit which is closer to what we do. Which direction do you expect to win? Is #5593 likely to change?

Is there anything else in the current or upcoming EIP-8025 data model that I’ve missed or that you think we should include?

**taulepton_** 15:18
I would propose you target the desired end state which is all open consensus-specs PR’s merged that I have authored (with the exception of the recursive execution proofs PR). I’m away from my desk at the moment so I’m not able to refer to specific PR’s rn but will do when I’m back at my desk

**taulepton_** 15:25
In regards to proof standards im not sure if all proofs being sent to eth proofs are compliant with the standards. These are the standards we are currently in the process of refining in collaboration with zkvm vendors

**taulepton_** 15:25
https://github.com/eth-act/zkevm-standards/tree/main

**taulepton_** 15:27
But as an initial intermediate step I think it’s ok to allow eth proofs seeded proof if clients think it’s a pragmatic solution to bootstrap p2p

**latentstate** 15:55
Thanks, that helps. I found the remaining open EIP-8025 PRs you authored:

- #5593 — `ProofData`/`ProofType` and gossip validation
- #5639 — validation-only `ProofEngine`
- #5643 — progressive `VersionedHashes`

I’ll leave #5534 out as you suggested.

For the data-model work, the main thing I’m still unsure about is `ProofData`. #5593 changes it to a bounded `ByteList`, while #5642 keeps it progressive and adds a limit. Our fork already follows the latter approach: `ProofData` is progressive, we enforce the size limit during construction/decoding, and the limit doesn’t affect the root.

How do you expect #5593 and #5642 to reconcile? Should we keep the progressive `ProofData` approach and adopt #5643 as well, or should we rework `ProofData` toward the `ByteList` shape in #5593?

**taulepton_** 16:03
Regarding the `ProofData` type I had concluded that the bounded `ByteList` was preferable, however I would like to talk to spec maintainers to discuss this topic specifically. If it is not too much hassle I would adopt all PR's verbatim including the `ProofData` rework. We can then assess the outcome of discussions with spec maintainers.

**taulepton_** 16:04
Let me just confirm this

**taulepton_** 16:07
Yes I had concluded that bounded ByteList would be the preferable design but as stated I would like to consult with spec maintainers on this

**latentstate** 16:40
Sounds good. I’ll target the current open PRs (not #5534), including the bounded `ByteList` change for `ProofData`, and we can adjust later if the discussion with the spec maintainers changes the direction.

