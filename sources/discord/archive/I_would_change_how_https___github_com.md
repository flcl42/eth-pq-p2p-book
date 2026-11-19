# #I_would_change_how_https___github_com_

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**taulepton_** 10:05
Agreed - this is what we have in this open PR:
https://github.com/ethereum/beacon-APIs/pull/569

**taulepton_** 10:07
A few related changes in the consensus specs waiting review and merge:
https://github.com/ethereum/consensus-specs/pulls?q=is%3Apr+state%3Aopen+author%3Afrisitano+%235639+%235643+%235593

**taulepton_** 10:11
In your PR it seems there is a small divergence between the definition of ExecutionProof and ExecutionProofEvelope that we are using to sign and gossip.


### 2026-10-06

**dapplion** 07:43
Any strong opinions on the API path? BTW in this initial impl in Lighthouse there is no persistance of proofs expecting proofs to be recursive, so I can't serve historical proofs on the API. From your PR I would only merge submitExecutionProofs for now or only support that one for now

**taulepton_** 10:04
Would it be practical to serve proofs from the gossip cache. Constrain the serve range to unfinalized?

**taulepton_** 10:05
I suppose this would require a read lock per beacon api req but maybe that’s fine?

**taulepton_** 10:05
The practical requirement for this is to allow Dora explorer to fetch and display proofs - Dora will do storage and indexing


### 2026-10-07

**dapplion** 14:42
if it's just for Dora we can feed proofs into it with other software

**taulepton_** 14:57
yes primarily for Dora. cc: <@412614104222531604>

**barnabasbusa** 15:20
wasn't the proofs consumed via sse?

