# #__Symptom__00_49_00_51_UTC____

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-08

**bshastry** 05:32
Doesn't a BAL exceeding Erigon 's upper bound require breaching the 200M block gas limit by a big margin? I encountered this during audit but decided it cannot happen under the current schedule

**bshastry** 05:34
Are we spamming such that each block is 1% greater in terms of block gas limit and after N such increases we arrive at a BAL that breaks Erigon? Curious what N is in this case

**taratorio** 06:42
+1, looks like that block had `7,896 MGas` usage

**taratorio** 06:59
https://discord.com/channels/595666850260713488/892088344438255616/1557648099621478451

