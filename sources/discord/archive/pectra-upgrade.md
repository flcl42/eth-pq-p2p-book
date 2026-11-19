# #pectra-upgrade

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2025-05-06

**ralexstokes** 15:53
g(pectra)m

**lightclient** 15:54
g(it's finally happening.gif)m

**glasscipher** 15:59
g(`SET_CODE_TX_TYPE`)m

**robocopsgonemad** 17:28
gooooooooooooood

**robocopsgonemad** 17:29
mooooooooorning ethereum!
[attachment: UpgradeOrDie.gif]

**funnygiulio** 18:03
g(<@363800010518822915> do not tweet about the upgrade)m

**terencechain** 18:04
already threw my phone into the trash

**timbeiko** 20:21
PSA: I just modified the permissions of this channel to mirror <#892088344438255616>. Everyone can read it, but writing is gated to client teams and other core contributors.

**ajsutton** 20:30
Please could we not provide that choice.... 😄


### 2025-05-07

**daniellehrner** 07:52
Time to get out of bed!

https://www.youtube.com/watch?v=enYdAxVcNZA

**.paulharris** 09:01
i do appreciate you not tweeting it, also maybe get a... whatever it is that removes curses... done... 🙂

**terencechain** 10:04
staked.us just missed a block

**timbeiko** 10:05
godspeed

**somnergy** 10:06
[attachment: image.png]

**lukaszrozmej** 10:15
anyone knows why gas price spike (yeah sure usage, but why?)?

**potuz** 10:16
we have unrealized at 33 now

**potuz** 10:16
still

**mariusvanderwijden** 10:16
Ultrasound relay is down (so maybe because of that)

**robocopsgonemad** 10:17
"upgrade or DIE" gone literal i guess

**lukaszrozmej** 10:19
we can market is as Pectra hype? 😄

**lukaszrozmej** 10:19
Ethereum is back, baby!

**kamil_chodola** 10:22
Going too ultrasound 😄

**mariusvanderwijden** 10:24
Oh just fyi, geth's blsync is broken, is being fixed right now

**kamil_chodola** 10:25
Finalized 364032

**potuz** 10:25
a while ago

**potuz** 10:26
we already have 33

**kamil_chodola** 10:26
Yup 🙂 late with msg 😄

**parithosh** 10:26
Deposit requests, withdrawal requests and consolidations all passed successfully from EL to CL.

**parithosh** 10:26
anyone see 7702 stuff yet?

**mariusvanderwijden** 10:27
https://etherscan.io/tx/0xb623d3815c31683104e6d43841fde1219ce2e202bef1d28d6ac28f05e838d779

**trent_vanepps** 10:27
dropping back down either way

**mariusvanderwijden** 10:42
Two deposits with invalid sigs? https://beaconcha.in/validators/deposits

**ralexstokes** 10:43
just looks like failed top-ups

**samcm** 10:47
FYI saw an invalid block at execution block height: 22431266

Created by beaverbuild it seems
[attachment: message.txt]

**samcm** 10:47
https://tracoor.mainnet.ethpandaops.io/execution_bad_block

payload available here

**somnergy** 10:51
Actually, got an invalid block on the next block. Combined LH <> EG logs:

```
consensus_mainnet_minimal  | May 07 10:44:36.867 INFO New block received                      root: 0xd4e50e6b7adbeca55e2e9fe471f775fba3ee0553d4761c5678f235b5374534d8, slot: 11649221
execution_mainnet_minimal  | [INFO] [05-07|10:44:37.093] [NewPayload] Handling new payload        height=22431267 hash=0xe28b296785e2975d92b899678a1588674663e713a8002c45d2b09f23abc2eaeb
execution_mainnet_minimal  | [EROR] [05-07|10:44:38.075] [5/5 Execution] Wrong trie root of block 22431267: b8500ab63e7520bbafcc9e558c4d4f07ab85f1090a541a7179ee187a33c2751c, expected (from header): 2386e26902bc95268c81fcb8291daa0f727d823287588846c6b543bb633a8719. Block hash: e28b296785e2975d92b899678a1588674663e713a8002c45d2b09f23abc2eaeb 
execution_mainnet_minimal  | [WARN] [05-07|10:44:38.076] Could not validate block                 err="[5/5 Execution] wrong trie root"
execution_mainnet_minimal  | [WARN] [05-07|10:44:38.076] ethereumExecutionModule.ValidateChain: chain is invalid hash=0xe28b296785e2975d92b899678a1588674663e713a8002c45d2b09f23abc2eaeb
consensus_mainnet_minimal  | May 07 10:44:38.080 WARN Invalid execution payload               method: new_payload, slot: 11649221, proposer_index: 1628347, graffiti: , root: 0xd4e50e6b7adbeca55e2e9fe471f775fba3ee0553d4761c5678f235b5374534d8, execution_block_hash: 0xe28b296785e2975d92
```

**somnergy** 11:01
Edit, 2 invalid blocks back to back - that's the consensus too, i think

**parithosh** 11:07
traces found here, but they seem to be localized to that event and we are fine after: https://tracoor.mainnet.ethpandaops.io/execution_bad_block

**robocopsgonemad** 11:42
any other issues than those 2 blocks? were they both beaverbuilder?

**daniellehrner** 11:48
More missed slots than usual in the first epochs. Attestation participation dropped as low as 88%, but is recovering: latest finalised epoch is already around 97%

**chfast** 13:13
No interactions with https://etherscan.io/address/0x0000F90827F1C53a10cb7A02335B175320002935 ?

**chfast** 13:14
Oh, there is one... https://etherscan.io/tx/0x9e01e3ddedd893cc1a78234c1eebe0d670a4be69ff5c15d64185c5038a77f719

**jameshe5018** 16:05
<@654267572107083777> 
some user is using nimbus vc with prysm beacon node and got
```
Hy guys, when we are produce block, we see next error:
Beacon node has incompatible configuration reason="Eth-Consensus-Version header is required;400;publishBlindedBlockV2(first) [Prysm/v6.0.1 (linux amd64)]"
and was missed block. Please assist
```
https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/publishBlindedBlockV2 
Eth-Consensus-Version  this header should be required when calling this endpoint

we currently have this header as required, i assume that you guys aren't adding it on your api call

**jameshe5018** 16:06
nimbus vc + prysm beacon node + mevboost combo lol

**tersec** 16:12
interesting, will look

**tersec** 16:12
I'm not sure why this would be new to Pectra really

**jameshe5018** 16:13
ok that's fair i posted here just because it was a release day issue reported we can move to #api or elsewhere

**tersec** 16:13
oh, I think the same user just showed up in our #helpdesk channel

**tersec** 16:14
well, did Prysm's `publishBlindedBlockV2` requirements change in Pectra?


### 2025-05-09

**tersec** 18:42
(to resolve here: Nimbus released an update fixing this, v25.5.0)

**barnabasbusa** 19:31
so we have actually checked cross client compatibility but never checked cross client compatibility with mev blocks


### 2025-05-12

**m.kalinin** 06:06
FYI, the sequence of eth1 bridge deprecation on mainnet:

epoch 364,065 / https://beaconcha.in/slot/11650102 : the first voting period after the fork ended
epoch 364,065 / https://beaconcha.in/slot/11650111 : the first portion of legacy deposits processed

epoch 364,128 / https://beaconcha.in/slot/11652121 : the second voting period after the fork ended
epoch 364,129 / https://beaconcha.in/slot/11652144 : the second portion of legacy deposits processed

epoch 364,192 / https://beaconcha.in/slot/11654163 : the third voting period after the fork ended
epoch 364,192 / https://beaconcha.in/slot/11654163 : the third portion of legacy deposits processed -- this is the *last one*

epoch 364,603 : *the last* legacy deposit (https://beaconcha.in/tx/0xb16884da3af8c936e43b9e3b3fecb0f3324dd4cce0f5e78ba9184cde888d9e2d) processed by CL

**sauliusgrigaitis** 09:57
Any objection to remove that legacy deposit code from CL clients?

**tersec** 10:14
Nimbus already did: https://github.com/status-im/nimbus-eth2/pull/7114

**sauliusgrigaitis** 10:15
Same here https://github.com/grandinetech/grandine/pull/205

**tersec** 10:16
And as that PR states, the EIP via https://eips.ethereum.org/EIPS/eip-6110#eth1data-poll-deprecation seems to explicitly invite this:
> Consensus layer clients will be able to remove `Eth1Data` poll mechanism in an uncoordinated fashion once transition period is finished. The transition period is considered as finished when a network reaches the point where `state.eth1_deposit_index == state.deposit_requests_start_index`.

**sauliusgrigaitis** 10:17
And how about that ancient genesis tracking. Is it removed among CL clients or there may still be some networks that may benefit from it?

**tersec** 10:19
Could you clarify what you mean by ancient genesis tracking?

**sauliusgrigaitis** 10:21
The code that allows to lauch the client for the network that is pre-genesis.

**sauliusgrigaitis** 10:22
So this code would be usable for networks that are now still pre-merge.

**tersec** 10:24
Oh, ok, I personally distinguish between block application, the ability to take the sequence of blocks and play them back from the genesis, and the ability to have actually operated in that pre-merge environment re-do the merge. As far as I can tell, the specs have gradually deprecated the ability to re-do the merge anyway

**tersec** 10:24
The former is significantly more straightforward to support than the latter

**sauliusgrigaitis** 10:25
ok, so whats the status with the latter?

**sauliusgrigaitis** 10:25
is it removed from the codebases of CLs? We still have it.

**sauliusgrigaitis** 10:27
BTW, the former - backtracking to the genesis should be supported by the clients in my opinion. I'm just looking is there relevant use cases to support the merge . Otherwise we can get rid of that code.

**tersec** 10:28
For Nimbus, I can say, I don't think it could do the merge again. I'd have to check, but the specs have started making post-merge assumptions too

**tersec** 10:30
That said, Nimbus runs/passes all of the EF consensus spec tests we can find [except for some fork choice ones unrelated to this for unrelated reasons] and don't have to exclude any of them. But, one point is that the specs explicitly don't allow the merge to occur past Bellatrix anymore

**tersec** 10:31
Compare https://github.com/ethereum/consensus-specs/blob/v1.5.0/specs/bellatrix/beacon-chain.md#process_execution_payload and https://github.com/ethereum/consensus-specs/blob/v1.5.0/specs/capella/beacon-chain.md#modified-process_execution_payload and the `if is_merge_transition_complete(state):` condition is gone

**tersec** 10:31
That is, EF specs assume the merge will have happened by the time Shapella does

**tersec** 10:31
That did not used to be the case, because logically, one can run the consensus spec protocol indefinitely (through Fulu even) unmerged

**tersec** 10:38
Another example is that `exchangeTransitionConfiguration`, part of the merge infrastructure, was deprecated in https://github.com/ethereum/execution-apis/pull/420

**sauliusgrigaitis** 10:40
OK, I think it's safe to remove, but I'm just wondering which clients actually did it.

**.paulharris** 10:52
Some EL had issues even supplying the correct TTD block … I won’t throw stones, I don’t recall which, but we had to allow overriding it in teku because of an error in an EL that wasn’t going to be resolved iirc

**m.kalinin** 11:32
eth1_data voting matters for block building only, all blocks since genesis can still be replayed even if the voting is removed from the codebase. Although, if the removal happens, re-doing the merge won't be possible as <@654267572107083777> mentioned above

**sauliusgrigaitis** 11:34
yes, the concern I raised is that maybe there is some networks or some other exotic use cases that are still pre-merge.

**tersec** 11:43
I don't know how durable those can be, because "the merge", per se, is a singular [yes, one option for Beam, etc, but that's different altogether] event. It's also worthwhile distinguishing between:
- a network being launched postmerge (most new networks following Ethereum consensus presumably)
- a network never intending to merge (works fine, it can't carry transactions but it can run Casper FFG, Nimbus's `block_sim` tests does this, as well as some other testing infrastructure, and Nimbus just ignores that Capella must-be-merged condition, it was never a good idea, for this exact kind of reason)
- a network which after a few years is running a PoW or non-PoW setup, and wants to transition to non-(Ethereum PoS): out of scope of the merge support to begin with;
- a network which after a few years is running a non-PoW setup, and wants to transition to an Ethereum PoS: also out of scope of the merge infrastructure, it was never designed/tested for that to begin with; and
- the only case where in theory this could still be a concern, another merge-like scenario, a network specifically running an pre-merge Ethereum PoW network today and wanting to become an Ethereum PoS network.

But the other four use cases listed are either supported regardless of supporting "the merge", or never were supported by the merge infrastructure. The last one isn't a durable use case, because it's another one-off event for that chain, unless there's an unexpected long tail of never-merged-but-wants-to-merge Ethereum PoW chains. The ones which exist partly forked _explicitly_ to avoid merging. So I'm skeptical

**tersec** 11:45
for example, for point (4), the non-PoW-to-now-PoS, those did exist, various kinds of PoA, etc

**tersec** 11:46
but unless it had a "difficulty" (TTD) exactly like Ethereum PoW attached it was never tested

**tersec** 11:51
So unless your postulated exotic use case is doing merges over and over, you're going to run out of networks to merge. The complexity isn't really in supporting either pre-merge networks, per se, it's mostly in the merge infrastructure, doing that transition. Starting pre-merge and staying pre-merge is fairly simple.

**m.kalinin** 12:01
If we want to drop eth1_data voting from clients code we should be sure that there is no known network among the existing ones that might require it in the future, in other words that all existing networks we know has been upgraded to Pectra. If this is the case, I think clients may safely drop that piece of code

**sauliusgrigaitis** 13:10
One of the reasons why we haven't removed it is that this change is quite heavy in terms of the codebase structure. So it's not about the arguments that the current pre-merge code is kinda broken anyway, but it's more about - do we know some similar merge cases that may happen again? If yes, then it may make sense to leave the current code.


### 2025-05-13

**timbeiko** 22:58
With Pectra now stable on mainnet, I'll move this channel to the graveyard. 

Congrats everyone on securely shipping the fork 🫡 !

