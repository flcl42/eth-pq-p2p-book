# #sparse-blobpool

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-06-03

**tmiychao** 17:06
Got request from Kamil, creating this channel for focus on [8070](https://eips.ethereum.org/EIPS/eip-8070) than general el-networking


### 2026-06-08

**aarshshahoffchain** 09:53
Hi


What docker image of geth can I use for kurtosis testing of the sparse blobpool work ? I want something that has the "engine_forkchoiceUpdatedV4" API in it.

**.just_kk** 15:50
I was building images myself from branch bs/cell-blobpool/sparse-v2 . <@1057495364564946944> do you know if there is publicly accessible image ?

**bosulmun** 16:47
Hi, you can build from [bs/cell-blobpool/sparse-v2](https://github.com/healthykim/go-ethereum/tree/bs/cell-blobpool/sparse-v2) and can also use docker image [bosulmun/geth-sbp:latest](https://hub.docker.com/repository/docker/bosulmun/geth-sbp/general).

**edgl_dev** 17:02
ethrex has a branch/pr here https://github.com/lambdaclass/ethrex/pull/6776


### 2026-06-09

**.just_kk** 09:25
Do you have docker image with build for this PR?

**edgl_dev** 09:25
ill make one

**edgl_dev** 09:27
do you need the CL driven target gas limit included on the image? https://github.com/ethereum/execution-apis/pull/796

**edgl_dev** 09:28
its already based off bal-devnet-7 but it lacks that change

**edgl_dev** 09:31
left it building, for now it doesnt have target gas limit from CL on fcuv4 https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/27197055692

**edgl_dev** 09:53
`ethpandaops/ethrex:feat-l1-eip8070`

**.just_kk** 12:21
I don't think geth has that in Bosul's branch. So for consistency we can test without it for now

**.just_kk** 16:40
Hi, Aarsh!

Do you have a branch with new fcu implemented?


### 2026-06-10

**aarshshahoffchain** 14:19
<@439032863904628745> No, I'm still on the partial cells workstream. Need to land it in our develop branch with the Gloas changes  fully reviewed and looks like it will take a week or two more.

**__flcl** 17:53
sparse blobs need FCUv4. Do you guys have both slotNumber and targetGasLimit in it? Is it OK for glamsterdam-devnet-5 /  glamsterdam-devnet-7?

**.just_kk** 18:48
Target is glamsterdam-devnet-6. Mostly depends on CL readiness

**bosulmun** 18:49
But the devnet 5 is re-launched (is this correct?), I think this EIP is for devnet-7 optionally

**bosulmun** 18:50
In geth I think we don't have targetGasLimit yet, but we have slotNumber


### 2026-06-15

**barnabasbusa** 10:48
how reasonable is it to ask clients to have getBlobv4 when they haven't even got getBlobv3 implemented?


### 2026-06-16

**bosulmun** 12:44
[Current getBlobs CL support]
(Cross-check from CL devs required)
```
| CL Client    | getBlobsV3                             | getBlobsV4         |
|--------------|----------------------------------------|--------------------|
| lighthouse   | unstable (#9930)                       | draft pr (#9438)   |
| prysm        | partial-columns-integration (#16505)   | ❌                 |
| lodestar     | ❌                                     | ❌                 |
| teku         | ❌                                     | ❌                 |
| nimbus       | draft PR (#8066)                       | ❌                 | 
```

**bosulmun** 12:45
Additional to this, I assume it would be okay to jump to getBlobsV4, but what is the bottleneck in implementing getBlobsV3 ?

**barnabasbusa** 12:51
bottleneck is probably ppl who can work in this, in combination with work in glamsterdam

**barnabasbusa** 12:51
we just don’t have enough ppl on many teams working in this as it’s not a fork priority:/

**tersec** 12:56
https://github.com/status-im/nimbus-eth2/pull/8066 has `getBlobsV3`. We don't have `getBlobsV4` at all. But is `getBlobsV3` ever going to be the version to use, or yeah, is the idea to jump to V4?

**tersec** 13:04
if the goal is V4, and both (or only V4?) appear in Glamsterdam, it would make more sense for Nimbus to just pivot to V4 rather than do some dead-on-arrival V3. But I admit I haven't tracked this closely

**tersec** 13:05
If V3 appears in Glamsterdam and V4 is only guaranteed in Hegotá, fine

**tersec** 13:05
But then, yes V4 isn't a very high priority for us right now

**bosulmun** 13:08
Ultimately we want getBlobsV4 (and it is okay to jump if it is possible). getBlobsV4 is for sparse blobpool, which is optional in glam devnet 7.

**tersec** 13:09
Yeah, I mean, putting devnets aside, the plan is for Glamsterdam to ship with V4?

**tersec** 13:10
and V4 completely replaces V3, i.e. there's no preferred usecase for V3 left once V4 is available?

**bosulmun** 13:10
Yes it is the plan, and yes once we have V4 it will replace V3

**tersec** 13:14
ok, is there a reason to still care about V3 for a CL? If it's sort of optional even now and will become redundant soon... To the extent some devnets might use it, and CL coverage of getBlobsV3 isn't very ubiquitous even now, then my person inclination would be, just drop it completely, today, from Nimbus CL, and switch 8066 to getBlobsV4

**tersec** 13:14
don't wait for some pointless intermediate period, more immediately obsolete jank

**bosulmun** 13:19
I understand. I think it makes sense. Maybe <@106441459183423488> has an opinion on this ?

**tersec** 13:22
The main thing potential contingency would be is if there's still some plan to pump BPOs before Glamsterdam, which would effectively require partial cell dissemination

**tersec** 13:22
But it seems like that's not likely to happen?

**bosulmun** 13:25
I don't think we have such plan

**barnabasbusa** 21:22
Can you do V4 without V3 tho?

**barnabasbusa** 21:23
Thought we need cells for V3 and thought the whole design of V4 is built on top of this core concept as well for the CL side

**bosulmun** 22:23
On engine api level, cells are introduced in V4. V3 is just to allow blob-wise partial responses (for the blobs that the el doesn't have, put null). So I think it is fine


### 2026-06-17

**edgl_dev** 11:49
pushed an update, fixed some issues


### 2026-06-18

**bosulmun** 18:34
Hi, geth will add a flag `txpool.fetchprobability` to set p (0.15-1.0). This is only for testing, especially to see the latency of blob propagation according to the p in the devnet.


### 2026-06-29

**bosulmun** 15:46
Hi, I opened a PR for fcuV4 and getblobsV4 on prysm (with help of claude). This is almost similar to what I used for my local simulation, with some rebasing job based on the current develop branch. However I am observing some new errors when I ran it with geth. I will investigate them. Feel free to check <@833706406699073536> <@1425510242749251606>

https://github.com/OffchainLabs/prysm/pull/17051


### 2026-07-01

**aarshshahoffchain** 14:42
Thanks <@1057495364564946944> ! I will do a review next week. Were you able to track down the issues ?

**danielknopik** 15:51
Hey, I think I found an issue with getBlobsV4 in nethermind  https://github.com/NethermindEth/nethermind/issues/12147 cc <@277500722655002624>

**__flcl** 16:06
Gm! You probably tested on master which has a stub implementation, let me double-check on sparse-blob-pool branch, should work I'd expect

**danielknopik** 16:28
Aaah, yeah, I assume master is still deployed on blob-devnet-0.

<@412614104222531604> can deploy that branch there?


### 2026-07-03

**bosulmun** 13:00
Which fork is blob-devnet-0 in ?


### 2026-07-07

**barnabasbusa** 09:36
it’s fulu

**barnabasbusa** 09:37
Once we have glam devnet 7 up, we could rebase blob devnet on top of it, and have blob devnet 1 run glamsterdam code too.


### 2026-07-30

**barnabasbusa** 08:33
<@1425510242749251606> <@1000001410538151996> do you guys still use blob devnet for anything?

**barnabasbusa** 08:33
could we maybe move over the testing to glamsterdam devnets?

**danielknopik** 08:34
not actively

**danielknopik** 08:34
sounds good!

**barnabasbusa** 08:37
hm looks like also its been unfinalizing for a while

**barnabasbusa** 08:37
all lh nodes are off

**barnabasbusa** 08:46
you got all your features ported over to gloas already right?

**barnabasbusa** 08:46
So i'm good to yeet the network?

**barnabasbusa** 08:46
cc <@931591385545584640> you been working on this on lodestar?

**barnabasbusa** 08:47
you also ok if we migrate it to gloas testing track?

**matthewkeil** 09:43
Yes, that's perfect. I just started back up on this last week. We will only support for gloas

**fab_10** 09:49
I am implementing EIP-8070 Engine API changes in Besu, and a quick summary on options available to test my implementation would be great 🙏

**bosulmun** 16:13
You can try the engine API test, which is merged [here](https://github.com/ethereum/execution-specs/pull/2948), or kurtosis test with [lighthouse](https://github.com/sigp/lighthouse/pull/9438) and [prysm](https://github.com/OffchainLabs/prysm/pull/17051) PRs 🙂

**fab_10** 16:15
do you have a kurtosis conf available already?


### 2026-07-31

**barnabasbusa** 09:40
shutting down blob-devnet-0 now

**barnabasbusa** 09:44
its dead


### 2026-08-04

**fab_10** 12:47
<@1057495364564946944> I am running Hive tests, as <@755913785620824175> suggested with 
```
./hive --sim ethereum/eels/execute-blobs --client besu \
  --client-file clients.yaml \
  --sim.buildarg branch=devnets/glamsterdam/8 \
  --sim.buildarg fork=Amsterdam \
  --sim.loglevel=3
```
but I see failures due to `engine_forkchoiceUpdatedV4` not passing the `targetGasLimit` field, that is part of the Amsterdam spec, are the tests missing something?

**bosulmun** 13:26
Hi, I was also experiencing the same error, so asked Louis about his setting. I guess it is something related with the tests


### 2026-08-06

**spencer_tb** 08:21
Could you try again with: `--docker.nocache ethereum/eels/execute-blobs`?

**fab_10** 09:56
the issue with `targetGasLimit` is solved, there are other failures that I am investigating but could be feature related

**spencer_tb** 11:04
Nice! Will put more eyes on this tmo across all the clients! Thanks for fast feedback btw

**fab_10** 13:50
is it possible that now blob txs haven't enough gas? I get a bunch of `JSONRPCError(code=-32003, message=Intrinsic gas exceeds gas limit)`

**spencer_tb** 13:54
very possible 😅


### 2026-08-10

**fab_10** 12:57
<@755913785620824175> some more details, the Blob txs are sent with `gasLimit=15000` now with all the changes to the change to the compute/state gas I am not sure what should be the right value here, but `15000` seems wrong for glam-devnet-8

`Received local transaction Blob{type=BLOB, nonce=0, maxPriorityFeePerGas=0 wei, maxFeePerGas=10 wei, maxFeePerBlobGas=1 wei, gasLimit=15000, to=0x420e59e83cb9f6106952256b1b805a9b78e75b56, value=0x0000000000000000000000000000000000000000000000000000000000000001, sig=Signature{r=24225857913177370924262276080330691867455167865097999715607343052510872536941, s=45817248010563549974259569739464244566782467188660505423355135810076238514490, recId=0}, chainId=1, versionedHashes=[0x0112e2ce9e10ea1953b499bc3a6f7ce7b72168345df2c0c1ee00990812c7c185], numberOfBlobs=1, payload=0x}`

**spencer_tb** 14:20
Thx! Fix will be in soon,~~ https://github.com/ethereum/execution-specs/pull/3346~~, only affects this simulator (test fixtures are fine)!

Oh its in: https://github.com/ethereum/execution-specs/pull/3344


### 2026-08-11

**barnabasbusa** 07:56
<@1057495364564946944> any easy way to test sparse blobpool is working?

**fab_10** 12:39
<@755913785620824175> I think there is another issue in the tests, for example `test_get_cells_partial_and_missing[fork_Amsterdam-single_blob_transaction-blob_transaction_test-custody_aligned_8]` is passing invalid versioned hashes in the request: `[0x0112e2ce9e10ea1953b499bc3a6f7ce7b72168345df2c0c1ee00990812c7c185, 0x5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9, 0x6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b, 0xd4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35, 0x4e07408562bedb8b60ce05c1decfe3ad16b72230967de01f640b7e4729b49fce, 0x4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a]` only the first one is valid, since it has version `0x01` the others are all invalid

**spencer_tb** 16:00
more fixes: https://github.com/ethereum/execution-specs/pull/3359 🙂

**fab_10** 16:23
Much better
```
tests/amsterdam/eip8070_sparse_blobpool/test_custody_columns.py ......                                                                                                       [  6/145]
tests/amsterdam/eip8070_sparse_blobpool/test_get_cells.py .................................................................................................................. [120/145]
.........................                                                                                                                                                    [145/145]
```


### 2026-08-12

**bosulmun** 12:02
Sorry, I was on vacation. Currently, when I run Kurtosis tests, I just check the logs and whether the blobs are being included. Do we have a tool to check whether / when a submitted transaction is propagated across the network, for devnet ?


### 2026-08-22

**tersec** 00:30
<@&595685821026271242>


### 2026-09-25

**fab_10** 08:26
<@1057495364564946944> I am debugging `eth/72` on glamsterdam-devnet-8, and I found in the log we received multiple announcement for the same blob, and the same bitmap, from the same geth instance, is it something you already know? Logs in the thread


## Thread: @Bosul I am debugging `eth_72` on


### 2026-09-25

**fab_10** 08:27
[attachment: dup-blob-announce.txt]

**fab_10** 08:32
I will continue to collect data, since at this point it could also be an issue with Besu, but wanted to share in case you are already aware


### 2026-09-28

**bosulmun** 02:12
Hi, I didn't aware of this issue, and I checked again and couldn't find the source where we send the same blob tx to the same peer. Are they from the same peer id ? Can you share which besu branch are you running ?

**fab_10** 12:48
I double checked, and this is not an issue, the peerId is always different, so it is not a duplication, sorry I should have checked better before

