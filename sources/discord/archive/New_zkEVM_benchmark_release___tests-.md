# #New_zkEVM_benchmark_release___tests-

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-04

**jsign** 01:20
Opening a thread if someone tries it out!

**ivanlitteri** 16:29
https://github.com/lambdaclass/ethrex/pull/7371 🫡

**deme1744** 16:43
First time I try these benchmark fixtures in our test runner. They all pass for guest stateless execution.

But I did get some failures on the witness generation part (15 fails, but 3 different types of fail it seems). After I investigate them I'll report back because it might be useful to get coverage for those fails in the general test fixtures (as these all pass for nimbus atm).

**jsign** 17:29
Thanks. I'm pretty sure this is related that in EEST we use Geth as the benchmark filler (since Python is too slow for big gas limit -- this is is the case for normal benchmarks or zkEVM benchmarks). Today, Geth isn't quite aligned in passing executionWitness tests so there is a reasonable chance they have some bugs/differences. Feel free to pass me whatever you find though.

I'm planning to probably switch to Ethrex for EEST benchmark fixture generation in the short/medium term, which is following  closer the executionWitness generation test passing -- already did some exploration on EEST and Ethrex changes for this. I think this prob will resolve whatever you saw, since if the stateless guest program pass with Geth witness, it might be because it adds more than needed (if not, it would fail).

**deme1744** 20:40
Ah yes, that makes sense. I noticed it was each time a `code` value that was not needed as it was code deployed during the block.


### 2026-10-05

**deme1744** 07:24
fyi, the test cases where I was hitting this were:
- `blockchain_tests/for_amsterdam_at_0030M/compute/instruction/storage/storage_access_cold.json`
- `blockchain_tests/for_amsterdam_at_0030M/compute/instruction/system/selfdestruct_created.json`
- `blockchain_tests/for_amsterdam_at_0030M/compute/eip7928_block_level_access_lists/block_access_list/deploy_then_interact.json`
 
Probably because geth doesn't check if code was deployed in block when adding code accesses: https://github.com/ethereum/go-ethereum/blob/c9a2bc73c847319a8faa57de59e42c0efc420682/core/state/statedb.go#L378-L398

But I didn't look into it further than just checking getCode/getCodeSize, so it would need to be further verified.

