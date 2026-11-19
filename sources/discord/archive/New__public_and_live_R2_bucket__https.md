# #New__public_and_live_R2_bucket__https___

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**jsign** 16:00
Opening thread for any feedback!


### 2026-10-07

**0xrubo** 22:44
cool. we nailed a few bugs with it.

**gtrintinalia** 23:12
Thanks! Zesu failed one block with an invalid witness. Fixed that and created a test: https://github.com/ethereum/execution-specs/pull/3737


### 2026-10-08

**gtrintinalia** 11:31
another failing block: https://github.com/ethereum/execution-specs/pull/3741

**jsign** 12:20
Thanks a lot <@761154847432769577> for creating the tests, I'll review them later today.

**jsign** 12:21
<@912415191067676693>, do you have some insights or PRs about your fixes? I can check if it is worth adding tests in execution-specs if makes sense.

**0xrubo** 14:40
https://github.com/NethermindEth/nethermind/pull/14418
https://github.com/NethermindEth/nethermind/pull/14419
precompile-related stuff

**gtrintinalia** 22:27
We also had to fix the EIP-6110 deposit address for Sepolia

**jsign** 22:30
<@761154847432769577> merged your two prs, thanks a lot!
Lead to me creating other two prs with some extra coverage inspired by yours:
- https://github.com/ethereum/execution-specs/pull/3750 (merged)
- https://github.com/ethereum/execution-specs/pull/3751 (waiting for ci)

