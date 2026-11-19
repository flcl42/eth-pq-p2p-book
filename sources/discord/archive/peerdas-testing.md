# #peerdas-testing

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2024-06-18

**lucassaldanhaconsensys** 07:32
<@412614104222531604> I lied! Pectra is master but PeerDAS is on https://github.com/Nashatyrev/teku/tree/das

**lucassaldanhaconsensys** 07:33
<@425907307621122049> FYI

**barnabasbusa** 09:08
```yaml
participants:
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS

  - cl_type: lighthouse
    cl_extra_params: [
        --subscribe-all-data-column-subnets,
    ]
    cl_image: ethpandaops/lighthouse:das

  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das

  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das

  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:kzgpeerdas

  - cl_type: grandine
    cl_image: ethpandaops/grandine:das

  # - cl_type: lodestar
  #   cl_image: ethpandaops/lodestar:peerDAS
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
```

**barnabasbusa** 09:08
This kurtosis config should in theory work

**barnabasbusa** 09:08
Lodestar image is currently unavailable.

**barnabasbusa** 09:21
<@785811170387951616> <@654267572107083777> 
```
[reraised from:
/root/nimbus-eth2/vendor/nim-testutils/testutils/moduletests.nim(21) moduletests
/root/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2432) _ZN18nimbus_beacon_node4mainE
/root/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2355) _ZN18nimbus_beacon_node16handleStartUpCmdE3varIN4conf14BeaconNodeConfEE
/root/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2256) _ZN18nimbus_beacon_node15doRunBeaconNodeE3varIN4conf14BeaconNodeConfEE3refIN12bearssl_rand15HmacDrbgContextEE
/root/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2018) _ZN18nimbus_beacon_node5startE3refIN11beacon_node26BeaconNodecolonObjectType_EE
/root/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(1965) _ZN18nimbus_beacon_node3runE3refIN11beacon_node26BeaconNodecolonObjectType_EE
/root/nimbus-eth2/vendor/nim-chronos/chronos/internal/asyncengine.nim(150) _ZN11asyncengine4pollE
/root/nimbus-eth2/vendor/nim-chronos/chronos/internal/asyncfutures.nim(371) _ZN12asyncfutures14futureContinueE3refIN7futures26FutureBasecolonObjectType_EE
/root/nimbus-eth2/vendor/nim-libp2p/libp2p/protocols/pubsub/pubsubpeer.nim(193) _ZN6handle71handle
/root/nimbus-eth2/vendor/nimbus-build-system/vendor/Nim/lib/system/stacktraces.nim(62) _ZN11stacktraces30auxWriteStackTraceWithOverrideE3varI3seqIN6system15StackTraceEntryEEE
]]
Error: unhandled exception: index 4 not in 0 .. 3 [IndexDefect]
```

**barnabasbusa** 09:31
After two epochs, with blob spamming only missed slots are from nimbus. (first lh can be ignored)
[attachment: Screenshot_2024-06-18_at_11.31.08.png]

**manunlp** 09:53
FI on Prysm we have a hidden option: 
`--data-columns-withhold-count=<n>`, where `<n>` is the number of columns a block proposer will withhold.
```
["2024-06-18 09:50:58"]  WARNING "rpc/validator": "Withholding data column" dataColumnIndex=0 ...
```
This option can be used to check the effectiveness of matrix reconstruction on node able to reconstruct.

**agnxsh** 10:05
Will work on it push a fix, can go for a makeshift with the wip-peerdas branch for now, or keep it offline for now

**barnabasbusa** 10:06
looks like we have just finalized (local kurtosis still). Still the only client missing blocks were nimbus.

**barnabasbusa** 10:53
<@476250636548308992> is prysm peerdas branch alpha 3 compliant (enr struc)?

**nishant0** 10:53
I think we changed it afaik

**nishant0** 10:53
Cc <@531934490826768418> ?

**barnabasbusa** 10:54
Then I guess we should aim to use alpha 3 spec for all clients

**barnabasbusa** 10:54
otherwise we won't be able to peer nicely

**barnabasbusa** 10:54
I thought the idea was to try to lag behind one release

**manunlp** 10:56
We are compliant with the change introduced here: https://github.com/ethereum/consensus-specs/pull/3772.

> I thought the idea was to try to lag behind one release
I did not know that. If needed, I can revert this change.

**barnabasbusa** 11:00
I'm happy to keep things moving forward, as long as all other client teams are on the same page

**agnxsh** 11:01
i think we can start the devnet by atleast next week, Nimbus is in-between some rework with the new changes in the C-api, plus our enr hasn't been reworked yet

**manunlp** 11:01
Well, honestly it is up to you. I would prefer to keep this new ENR struct, as it is a very easy change to implement and as it will be the one used in production.
But I won't oppose any resistance if the consensus asks me to revert 🙂

**barnabasbusa** 11:04
lets do alpha 3 then for peerdas-devnet-1

**barnabasbusa** 11:05
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-1

**barnabasbusa** 11:20
<@777935002263617576> looks like grandine is having issues staying in sync. ```
[2024-06-18T11:19:58.002+00:00] [WARN] [validator::validator] too many empty slots after head: 3 + 32 < 107
```

**barnabasbusa** 11:30
seems like the enr changes are backwards compatible? Or teku/lh also implemented the new enr style?

**barnabasbusa** 11:31
prysm/lh/teku pairs seems to produce 100% performance. Nimbus/grandine can't seem to stay sync. Nimbus with older branch breaks prysm, where prysm will unpeer from all of its peers. (super strange).

**jimmygchen** 11:44
no we haven't implemented it

**barnabasbusa** 11:44
would you be compatible with the new enr style?

**dmitriishmatko** 11:45
We don't use it actually
But will make update, so other clients could use our ENR with updated structure

**barnabasbusa** 11:52
yes please. Please make sure `nashatyrev/das` branch is alpha 3 spec compliant

**jimmygchen** 11:53
Yeah sort of compatible for regular full nodes - if we don't see the key, we assume the node custodies the default number of subnets

**jimmygchen** 11:53
but nodes won't detect supernode peers, so we should implement it for devnet-1. Also applies the other way around (supernodes won't be detected by peers).

**sauliusgrigaitis** 12:26
So prysm/lh/teku testnet doesn't split?

**barnabasbusa** 12:26
nope

**barnabasbusa** 12:27
had one running for 50 mins and kept at 100%


### 2024-06-19

**dmitriishmatko** 17:27
updated
do we need to trigger ethpandaops docker build somehow?

**barnabasbusa** 17:30
we build the image once an hour


### 2024-06-20

**jimmygchen** 04:12
just checking the devnet-1 spec link now....looks like we're doing "Precompile for BLS12-381 curve operations"? 🤣

**barnabasbusa** 06:18
lol link and number was right just the name got left behind

**barnabasbusa** 06:18
fixed now


### 2024-06-25

**barnabasbusa** 10:43
What are the values we wanna check for devnet 1? 

```
DATA_COLUMN_SIDECAR_SUBNET_COUNT=64
SAMPLES_PER_SLOT=16
CUSTODY_REQUIREMENT=4
TARGET_NUMBER_OF_PEERS=70
```
These were the values for devnet 0, should we reuse them for devnet 1?

**barnabasbusa** 10:49
devnet 1 proposed structure option 1:
```
3 prysm - 2 supernodes - 300 validators - 100 validator each
3 lh - 2 supernodes - 300 validators - 100 validator each
3 teku - 2 supernodes - 300 validators - 100 validator each
1 grandine - 100 validators
1 nimbus - 100 validators 
1 lodestar - 100 validators 
```
expected correct voting at launch 75% . 

Alternativ proposed structure option 2:
```
3 prysm - 2 supernodes - 300 validators - 100 validator each
3 lh - 2 supernodes - 300 validators - 100 validator each
3 teku - 2 supernodes - 300 validators - 100 validator each
```
Onboard other clients later
expected correct voting at launch 100%

**dmitriishmatko** 10:50
Teku all custody subnets:
`--p2p-subscribe-all-custody-subnets-enabled`
<@412614104222531604>

**manunlp** 10:53
Prysm enable supernode: `--subscribe-all-subnets`.

I think it would be a good idea for at least some nodes not to seed all the columns when proposing a block, to ensure that the reconstruction/reseeding works well for reconstructing nodes.

Prysm option: `--data-columns-withhold-count=<nbOfColumnsToWithhold>` (This is a hidden option.)

**barnabasbusa** 11:06
Will add grandine/nimbus/lodestar later on. Will start up devnet 1 now, and client teams can let me know when they want to be added.

**barnabasbusa** 11:12
what value would you want to set to --data-columns-withhold-count?

**parithosh** 11:22
<@412614104222531604> how are you planning to do the supernodes configs? just with host var overrides or define it as a new class? Also crosscheck if we dont already have the subscribe all subnets as a default in the base role

**barnabasbusa** 11:32
base role is subscribe all

**barnabasbusa** 11:32
and host vars for those that aren't

**manunlp** 11:55
Currently, I don't have a strong opinion on this matter. If there are three validating nodes and if it's possible to set unique values for each node, what about the following values?
- **Node 1**: 16
- **Node 2**: 32
- **Node 3**: 48

If this approach works well, we can later switch to using 32, 48, and 64. Note that 64 is the maximum value allowed, beyond which reconstruction is no longer possible.

**barnabasbusa** 12:19
node 1, supernode
node 2, supernode
node 3, non supernode <@531934490826768418> ?

**parithosh** 12:54
You could probably add logic like:
```
prysm_container_supernode_args: "--subscribe-all-subnets"
prysm_container_command_extra_args: >-
  {{ prysm_container_command_extra_simple_args + prysm_container_command_extra_bootnode_args  + (prysm_container_supernode_args if prysm_is_supernode else []}}
```
then if you setup a variable called prysm_is_supernode in terraform (and similar for the rest), the whole thing should just work without having to rely on hostvars (which we often forget to touch)

**barnabasbusa** 12:55
yeah guess we can do that

**barnabasbusa** 13:08
https://peerdas-devnet-1.ethpandaops.io

**barnabasbusa** 13:14
genesis just happened.

**barnabasbusa** 13:14
https://dora.peerdas-devnet-1.ethpandaops.io

**barnabasbusa** 13:34
Anyone can now connect to peerdas-devnet-1 using kurtosis:
example: 
```yaml
participants:
   - cl_type: prysm
     cl_image: ethpandaops/prysm-beacon-chain:peerDAS
 network_params:
   network: peerdas-devnet-1
```

**barnabasbusa** 13:34
(without validators)

**tersec** 14:01
did it launch in PeerDAS or if not, when will PeerDAS begin?

**parithosh** 14:24
peerDAS at genesis: https://github.com/ethpandaops/peerdas-devnets/blob/master/network-configs/devnet-1/metadata/config.yaml#L45 with the same fork version as deneb (0x50832687)


### 2024-06-26

**jimmygchen** 01:33
Sorry I lied about `lighthouse:das` branch being devnet-1 ready 😅  the ENR change wasn't merged to `das` when the devnet was launched, but I've just merged it a few hours ago. (It should have minimal impact other than LH supernodes not being recognised as supernodes)

**barnabasbusa** 06:23
i’ll bump them in a bit

**barnabasbusa** 07:19
bumped

**jimmygchen** 07:20
No rush, I might have found a bug with our enr encoding
I guess too late 🤣

**barnabasbusa** 07:42
<@466006586477772831> got a metrics endpoint where we could verify that the number of coulmns working? Also <@476250636548308992> <@531934490826768418> <@425907307621122049>  any metrics endpoints for prysm/teku?

**nishant0** 07:51
For us you can fetch via 8080/metrics and just grep for `data_column` and you should see message counts for the subnets

**dmitriishmatko** 08:20
We don't have any PeerDAS metrics yet. What do we need? Something exposing column numbers of custody columns?
Btw what's kind of node teku-geth-3 node, I see it's often orphaned. Is it normal node with regular settings?

**barnabasbusa** 08:41
https://github.com/ethpandaops/peerdas-devnets/blob/master/ansible/inventories/devnet-1/host_vars/teku-geth-3.yaml
its the only non supernode

**jimmygchen** 13:30
Just a heads up in case anyone notices logs related to decoding lighthouse enrs, we've made a PR to fix the bug, and should be merged in the next day

**barnabasbusa** 13:35
Can roll the image out if you want

**jimmygchen** 13:38
Thanks! The PR (https://github.com/sigp/lighthouse/pull/5997) is still under review - I can merge it tmr if no one has time to look at it. It shouldn't impact the network too much given we have multi client supernodes

**barnabasbusa** 13:38
https://tenor.com/view/crazy-eyes-steve-buscemi-big-eyes-gif-14249327279284242293

**barnabasbusa** 13:39
I can roll out this PR to one of the nodes if you want

**jimmygchen** 13:40
The impact with mismatching enr format is LH will only recognise LH peers as supernodes and same for other other clients (they'll see LH supernodes as regular nodes)

**jimmygchen** 13:41
We can wait for a bit. I guess rolling this out to a LH supernode means one less supernode for LH nodes, and one more supernodes for other client nodes 😂

**jimmygchen** 13:42
thanks though!

**barnabasbusa** 13:42
just ping me when you want this to be rolled.

**jimmygchen** 13:42
Sure


### 2024-06-27

**jimmygchen** 04:02
Sorry I missed this. I'm not sure if we have the metrics you're looking for. I'll look into it. Anything in particular you're looking for, like
1. number of custody columns for the node
2. number of  custody column messages received via gossip?

**jimmygchen** 04:06
We do have some metrics available at the `/metrics` endpoint though
`curl -s 127.0.0.1:33245/metrics | grep -i column`

**kevaundray** 06:36
Sent a dm re this branch

**barnabasbusa** 07:17
I have just begun blob spamming, but taking a look at dora, it seems like we are already almost non finalizing without any blobs!

**barnabasbusa** 07:18
looks like the biggest client missing out blocks are teku

**barnabasbusa** 07:18
?

**barnabasbusa** 07:18
<@425907307621122049> https://dora.peerdas-devnet-1.ethpandaops.io/slots/filtered?f=&f.missing=1&f.orphaned=2&c=50&d=1+2+3+4+5+6+7+8+9+10+11

**dmitriishmatko** 08:04
Yeah, we have issues with teku-3, I'm still investigating, not sure what is the cause and how to fix. Funny thing it doesn't look like DAS related

**barnabasbusa** 08:05
This is not just teku-3

**barnabasbusa** 08:06
take a look at the orphaned blocks,

**dmitriishmatko** 08:07
ohh I see
will look today

**barnabasbusa** 08:39
Stopped blob spamming for now to help debug the orphaned blocks.

**g11tech** 11:12
trying to sync lodestar but nodes (even supernode) don't seem to be replying with datacolumns 

```ts
{
  beaconBlocksRequest: { start_slot: '12608', count: '32', step: '1' },
  dataColumnRequest: {
    start_slot: '12608',
    count: '32',
    columns: [
      '16',  '17',  '24',  '25',
      '48',  '49',  '56',  '57',
      '80',  '81',  '88',  '89',
      '112', '113', '120', '121'
    ]
  }
}
matchBlockWithDataColumns Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAkwxp8hdTGpKph2m3sWwH9Cjepcpmuk8o9GxnwoC1DHiUp for blockSlot=12622 with numColumns=16 dataColumnSidecars=0 custodyIndexesPresent=false received dataColumnIndexes= expected=16,17,24,25,48,49,56,57,80,81,88,89,112,113,120,121 {
  allBlocks: 26,
  allDataColumnSidecars: 0,
  peerEnr: {
    ip4: '167,99,5,231',
    custody_subnet_count: '64,0,0,0,0,0,0,0',
    nodeId: 'c086ba07649cbb4378b558eb72da1274286da1d1bfc74557712a0ea54794c0e5'
  },
  blobKzgCommitmentsLen: 6
}
```

**barnabasbusa** 11:26
<@466006586477772831>

**barnabasbusa** 11:39
this is the bootnode supernode running lh-geth

**jimmygchen** 11:55
ohh yeah, thats helpful. Been tracking down sync issues today. Thanks!


### 2024-06-28

**jimmygchen** 02:11
How are other clients currently finding peers for data column rpcs? 

ENR isn't always available - we never get them if a peer connects to us. Do clients fallback to the `CUSTODY_REQUIREMENT` if enr is not present?

Is it worth adding custody column count to `MetaData` query? (thanks to <@688748669268132001> for suggesting)
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md#metadata

**savid** 03:10
just checked out lighthouse das branch specific metrics;
- Full runtime of data column sidecars gossip verification (counter)
- Number of data column sidecars verified for gossip (counter)
- Total count of reconstructed columns (counter)
- Time taken to reconstruct columns (histogram)
- Time taken to compute data column sidecar, including cells, proofs and inclusion proof (histogram)
- Time taken to verify data_column sidecar inclusion proof (histogram)
- Runtime of batched data column kzg verification (histogram)
- Runtime of single data column kzg verification (histogram)

Counts on custody could be useful. `column_index` as labels?
- Total count of columns in custody (counter)

Gossipsub domain metrics will be very handy imo. Should contain topic `data_column_sidecar_{subnet_id}` as labels;
- Number of gossip messages sent to each topic (counter)
- Number of bytes sent to each topic (counter)
- Number of gossip messages received from each topic (including duplicates) (counter)
- Number of bytes received from each topic (including duplicates) (counter)
- Number of gossip messages received from each topic (deduplicated) (counter)
- Number of bytes received from each topic (deduplicated) (counter)

Req/Resp domain metrics would be nice to have. Should contain protocol ID `/eth2/beacon_chain/req/data_column_sidecars_by_root/1/` and `/eth2/beacon_chain/req/data_column_sidecars_by_range/1/` as labels;
- Number of requests sent (counter)
- Number of requests received (counter)
- Number of responses sent (counter)
- Number of responses bytes sent (counter)
- Number of responses received (counter)
- Number of responses bytes received (counter)

**g11tech** 07:50
any update on this <@466006586477772831> ? I am not able to range sync lodestar to head

**manunlp** 08:30
> Do clients fallback to the CUSTODY_REQUIREMENT if enr is not present?
Prysm does.

**jimmygchen** 10:15
Hey sorry about the delay, I’ve got a fix for it I think but I’m not comfortable rolling out to all lighthouse nodes yet, as we have issues range syncing ourselves and I’m still investigating. But I can get the change onto a branch and perhaps we can have that deployed onto one supernode? There are also prysm and teku supernodes as well, is lodestar not able to query it from them?

**barnabasbusa** 10:21
could locally test on kurtosis if the fix is working

**jimmygchen** 10:23
Yeah I’ve been testing locally. There are few fixes made that could potentially fix the rpc server but lighthouse still doesn’t sync. Now I’m adding other clients into the mix to identify whether the sync issue is on the rpc server or rpc client side

**dmitriishmatko** 10:50
We don't use enr at all, we check subscriptions of the peer, we assume that node custodies all active column subscriptions

**g11tech** 11:19
well seems like my my node either didn't connect to them, will check it

**g11tech** 11:20
I would also favour adding it to metadata and could just remove from enr, but in absense of the enr info minimum custody would be correct to assume i guess

**jimmygchen** 11:48
I'll see if I can get lodestar to sync with the new lighthouse version
yep that should be ok on bigger networks, but testnets with small number of nodes would rely a lot more on supernodes to serve columns

**jimmygchen** 11:52
we've considered this as well - although that means you won't catch & penalise peers that are not satifying their custody requirements right?

**dmitriishmatko** 11:52
yeah, no scoring at this moment

**jimmygchen** 12:26
Seeing this in pryms logs on my local devnet, look like it's not able to request data columns by range from Teku, is the by range method supported in Teku?

Prysm -> Teku:
```
time="2024-06-28 12:17:59" level=warning msg="Remote peer 16Uiu2HAkvAYnCEtZRWij1jdCxnDQoqSuZFLqcynsXVLv2JCwYJuH does not have wanted columns" prefix=initial-sync
time="2024-06-28 12:17:59" level=debug msg="Requesting Columns" capacity=47 count=16 peer=16Uiu2HAkvAYnCEtZRWij1jdCxnDQoqSuZFLqcynsXVLv2JCwYJuH prefix=initial-sync score="[0.0%, raw: 0.00,  blocks: 0/640]" start=5
time="2024-06-28 12:17:59" level=debug msg="Sending data column by range request" count=16 prefix=sync startSlot=5 topic="/eth2/beacon_chain/req/data_column_sidecars_by_range/1"
time="2024-06-28 12:17:59" level=debug msg="Could not request data columns by range from peer" error="failed to negotiate protocol: protocols not supported: [/eth2/beacon_chain/req/data_column_sidecars_by_range/1/ssz_snappy]" peer=16Uiu2HAkvAYnCEtZRWij1jdCxnDQoqSuZFLqcynsXVLv2JCwYJuH prefix=initial-sync
```

**g11tech** 12:48
well lodestar doesnt need to rely on supernodes, but i want to debug its sync and see if all is good since even in last devnet peers were not replying with the data columns they were supposed to

so i am just trying to go step by step:

1. sync with super nodes
2. sync with non supernodes but having columns custodied > lodestar
3. sync from nodes having less columns than lodestar custody (but more overall)

So it there is a node which is 1, lighthouse or teku or ..., i am happy to use its enr. right now i filter syncing from nodes which are not supernode and then want to check on various filter configurations

**g11tech** 12:50
my guess with lighthouse supernode not serving datacolumns might not have to do with how many columns it is custodying since i didnt get any column at all

**dmitriishmatko** 14:38
interesting, will check it
do you send `start_slot` like in spec?
https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyrange-v1
UPDATE: ahh, I'm dumb it's just ssz, we don't care names

**jimmygchen** 14:39
I've managed to test a few things on the new LH version.

Prysm **cannot** range sync with LH, it might be due to request size (see logs below). We recently made a fix on our rpc request size limit, but still getting the same error in Prysm. Will look into it next week
```
time="2024-06-28 12:18:06" level=debug msg="Could not request data columns by range from peer" error="read chunked data column sidecar: Rate limited. Request too large: failed to read stream of chunk-encoded blobs"
```

Lighthouse **is able to** range sync with another Lighthouse supernode *briefly*, although it gets disconnected pretty quickly as we're sending sampling requests too quickly and getting banned by ourselves 😅 . I can make a fix for this next week. However it looks like at least the new version is able to serve columns to others.

I'm running out of time for today, will push a fix early next week!

**g11tech** 14:45
syncing from prsym gives this error :
```ts
Jun-28 13:16:27.662[network]       verbose: Req  done method=data_column_sidecars_by_range, version=1, encoding=ssz_snappy, client=Prysm, peer=16...Z93Wdq, requestId=637
Jun-28 13:16:27.662[network]       verbose: Req  error method=data_column_sidecars_by_range, version=1, encoding=ssz_snappy, client=Prysm, peer=16...Z93Wdq, requestId=608, code=SSZ_SNAPPY_ERROR_SOURCE_ABORTED
Jun-28 13:16:27.663[sync]          verbose: Batch download error id=Finalized, startEpoch=394, status=Downloading - Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAmELFoWGccAFe4W5fyxTQyZ18Ft9UaczReC5RC3vZ93Wdq for blockSlot=12628 blobKzgCommitmentsLen=6 with numColumns=16 dataColumnSidecars=10 custodyIndexesPresent=false received dataColumnIndexes=3,6,7,27,35,38,39,59,67,70 expected=3,6,7,27,35,38,39,59,67,70,71,91,99,102,103,123
Error: Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAmELFoWGccAFe4W5fyxTQyZ18Ft9UaczReC5RC3vZ93Wdq for blockSlot=12628 blobKzgCommitmentsLen=6 with numColumns=16 dataColumnSidecars=10 custodyIndexesPresent=false received dataColumnIndexes=3,6,7,27,35,38,39,59,67,70 expected=3,6,7,27,35,38,39,59,67,70,71,91,99,102,103,123
```

**jimmygchen** 15:20
Sorry this was due to a LH bug in rpc request size limit and it’s been fixed, but not deployed yet.

**g11tech** 16:03
<@412614104222531604> can we update the image on lighthouse supernodes?

**dmitriishmatko** 18:00
Anyone had this for kurtosis web?
[attachment: image.png]


### 2024-06-29

**jimmygchen** 00:30
Yeah i had that before, I think there's a bug somewhere in the UI. Might have to remove your enclave and restart your engine

**jimmygchen** 00:35
I think the bug is here (missing an `undefined` check), I can raise an issue or attempt a fix next week
https://github.com/kurtosis-tech/kurtosis/blob/36065a853db8a1bc76a852873aaa14949220ae59/enclave-manager/web/packages/app/src/emui/enclaves/components/tables/PortsTable.tsx#L62


### 2024-07-01

**jimmygchen** 01:17
Thanks! I think we'll do that too in the absence of `csc`.

FYI <@688748669268132001> has raised a PR to add `custody_subnet_count` to `MetaData` query. Would be best if this info can be made available there as well.

https://github.com/ethereum/consensus-specs/pull/3821

**barnabasbusa** 07:23
as of 3d ago, we been hovering around 67% participation

**barnabasbusa** 07:24
seems to be still a teku issue

**barnabasbusa** 07:31
been rolled out

**jimmygchen** 07:40
Hey <@412614104222531604> I've made a few more fixes and now able to serve data columns to Prysm, would you mind rolling out this branch please? 
https://github.com/sigp/lighthouse/tree/das-devnet-1

**barnabasbusa** 07:42
das branch no longer gonna be used?

**jimmygchen** 07:45
I forgot how to reproduce this, are you running a node connected to the public devnet?

Raised issue here with your screenshot, feel free to add more details if you have any. 
https://github.com/kurtosis-tech/kurtosis/issues/2505

**jimmygchen** 07:46
Yes for now, as only reviewed PRs get merged onto `das`. We'll be able to iterate a bit quicker with a separate branch

**jimmygchen** 07:56
<@412614104222531604> btw I'm still looking into an issue with syncing in Lighthouse, would be great if you could minimize the downtime (<32 slots) when redeploying, otherwise LH may get out of sync until this issue is fixed 🙈  I think I'm getting close though

**barnabasbusa** 08:02
should be less than that

**dmitriishmatko** 08:02
Yeah, I cannot identify the reason of our issue yet, will try to get help from the team today

**barnabasbusa** 08:03
image still building. Will roll out in a bit

**g11tech** 08:13
seems like it is supernode no more
```js
 warn: onStatus  nodeId=0xc086ba07649cbb4378b558eb72da1274286da1d1bfc74557712a0ea54794c0e5, peerId=16Uiu2HAkwxp8hdTGpKph2m3sWwH9Cjepcpmuk8o9GxnwoC1DHiUp, custodySubnetCount=4, hasAllColumns=false, peerCustodySubnets=15,20,7,11, myCustodySubnets=9,30,22,25
```

**barnabasbusa** 08:19
rolled out das-devnet-1

**g11tech** 08:25
[attachment: image.png]

**g11tech** 08:31
<@466006586477772831> ^^^

**g11tech** 08:34
from updated enr is as well:


I see lighthouse has shifted from custody_subnet_count to csc, is this devnet1 spec followed by all nodes?
[attachment: image.png]

**dmitriishmatko** 08:39
it's part of alpha.3 changes we decided to follow:
https://github.com/ethereum/consensus-specs/pull/3772

**barnabasbusa** 08:43
https://discord.com/channels/595666850260713488/1252403418941624532/1252577062116393041

**barnabasbusa** 08:48
<@792822129019584562> https://discord.com/channels/595666850260713488/1252403418941624532/1252579953090756670

**barnabasbusa** 08:49
also it’s on the homepage

**g11tech** 08:49
gotcha the image before this was using the custody_subnet_count

**manunlp** 11:05
I will look into the Prysm issue regarding the data columns by range requests.

**manunlp** 11:06
I have some questions about the sampling strategy. I described the different scenarios here: https://github.com/ethereum/consensus-specs/issues/3825

What strategy other clients do implement?

**dapplion** 14:36
Wrote a doc about the optimization to retrieve blobs from the execution mempool, and its future compatibility with PeerDAS  https://hackmd.io/@dapplion/blob_fetch/

**dapplion** 14:37
Dankrad wrote a document recently too with the same goal, for reference https://notes.ethereum.org/@dankrad/self-builder-strategies#Before-PeerDAS


### 2024-07-02

**cskiraly** 14:01
I've seen the PR on adding to Metadata, and it makes sense, but going back to your original question:
> How are other clients currently finding peers for data column rpcs? 
> 
> ENR isn't always available - we never get them if a peer connects to us. Do clients fallback to the CUSTODY_REQUIREMENT if enr is not present?

It feels to me that ENR should be shared as part of the connect flow, or at least there should be a GetENR request. At the moment it seems to me that ENR has a (important?) role, yet it is only propagated through side-channel (discv5), and not through libp2p. Is that intentional?

**manunlp** 20:22
<@857052906495017000> by any chance can you take a look at this issue? Don't hesitate if something is unclear.

**cskiraly** 20:36
Yep, I already have an answer half written, just not yet finished and sent. Will be back to my laptop soon, and sending it.

**cskiraly** 21:27
I will only get to it tomorrow, sorry.


### 2024-07-03

**jimmygchen** 03:50
So we get ENRs for peers that we connect to via discovery, but we never get them for peers that connect to us. Based on info I got from chatting with Age, ENRs are mainly useful for discovering peers, and we are already using metadata RPC request to get information like attnet fields - if we include custody subnet count in metadata, there's no additional info we can't get from a peer connecting to us, that we can get from an ENR.

**jimmygchen** 04:04
I don't quite understand the constraints presented on the issue, are you evaluating the possible scenarios that gets introduced with validator custody? (dynamic `q` based on validator count)

We haven't implemented validator custody yet and haven't made any changes to sampling lately, so Lighthouse's current behaviour is to always sample `s` columns, but I think the desire behaviour would be moving towards the behaviour described in scenario B-1. Excluding any custody columns will likely make sampling stricter although with more complexity.

**manunlp** 07:25
Yes, the constraints are designed with validator custody in mind (or more generally, with the possibility for a node to custody every possible values between the minimum requirement and all the columns).

Prysm currently implements B-2 (no outstanding complexity added). We are wondering if we should implement B-1 instead.
My main opposition to B-1 is **case 2**: If `s <= q < c/2` , the node may sample no column at all.

**barnabasbusa** 16:12
teku update seems to have restore the participation. I have started back up the blob spamming and tx spamming.


### 2024-07-04

**g11tech** 13:58
can i sync now?

**g11tech** 13:59
we are acting all is well with network, when I or even lighthouse can't sync the network even from supernodes (unless it has been fixed and i didn't get the memo 😅 )

**barnabasbusa** 15:25
Looks like syncing is still not working for any clients.

LH can't sync past slot 31.
Teku can't sync past slot 13131.
Prysm can't sync past slot 12607

LH: ```Error updating deposit contract cache   error: Failed to get remote head and new block ranges: EndpointError(FarBehind), retry_millis: 60000, service: deposit_contract_rpc```

Teku: ```
INFO  - [nyota] SimpleSidecarRetriever.nextRound: completed: 461, errored: 0,  total pending: 819, active pending: 819, new pending: 0, number of custody peers: 128 cols: 3+ peers
...
 ERROR - Unexpected rejected execution due to full task queue in storage_query-async-19
ERROR - Failed to check for sync stalls
java.util.concurrent.RejectedExecutionException: Rejected execution on task queue - beaconchain
at tech.pegasys.teku.infrastructure.async.MetricTrackingExecutorFactory.onRejectedExecution(MetricTrackingExecutorFactory.java:116) ~[teku-infrastructure-async-develop.jar:UNKNOWN+ge8d5fba]
at tech.pegasys.teku.infrastructure.async.MetricTrackingExecutorFactory.lambda$newCachedThreadPool$0(MetricTrackingExecutorFactory.java:94) ~[teku-infrastructure-async-develop.jar:UNKNOWN+ge8d5fba]
at java.base/java.util.concurrent.ThreadPoolExecutor.reject(Unknown Source) ~[?:?]
at java.base/java.util.concurrent.ThreadPoolExecutor.execute(Unknown Source) ~[?:?]
at tech.pegasys.teku.infrastructure.async.ScheduledExecutorAsyncRunner.lambda$runAfterDelay$0(ScheduledExecutorAsyncRunner.java:93) ~[teku-infrastructure-async-develop.jar:UNKNOWN+ge8d5fba]
at java.base/java.util.concurrent.Executors$RunnableAdapter.call(Unknown Source) ~[?:?]
at java.base/java.util.concurrent.FutureTask.run(Unknown Source) ~[?:?]
at java.base/java.util.concurrent.ScheduledThreadPoolExecutor$ScheduledFutureTask.run(Unknown Source) ~[?:?]
at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(Unknown Source) ~[?:?]
at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(Unknown Source) ~[?:?]
at java.base/java.lang.Thread.run(Unknown Source) [?:?]
```

**barnabasbusa** 15:25
prysm:
```
time="2024-07-04 15:24:22" level=error msg="Failed to retrieve custody count from ENR for peer, defaulting to the default value" defaultValue=4 error="cannot load the custody subnet count from peer" peerID=16Uiu2HAmFPW26k4g7zqveuvyBNx8MXD1jArr9MxiPBqVRb31CQ4E prefix=p2p
```

**barnabasbusa** 15:26
To test your client syncing to peerdas devnet 1 you can use this kurtosis config:
```yaml
participants:
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
network_params:
  network: peerdas-devnet-1
snooper_enabled: true
```

**manunlp** 16:00
For Prysm, this message occurs when we are not able to read correctly the `csc` entry in a peer's ENR. In this case, we default to the default value.
This message should be a warning, or maybe even a debug message, since there is nothing we can do if the peer does not expose the `csc` entry.
So I doubt this error message is the root cause of the sync issue.

However, we have a sync issue. I'll investigate it. (probably on Monday: tomorrow is off for Offchain Labs)

**g11tech** 16:38
ok i have synced till 13.4k slot resync from genesis, datacolumns seem to be served by peers so may be lodestar be able to sync by head

**g11tech** 18:17
synced to head, but can't see any more blobs, last blob/datacolumn at ` slot=62102,`

**g11tech** 18:17
can we turn on the blobs so I can verify if the gossip topics work as well

**barnabasbusa** 18:20
we now have goomy running too, so blobbing will be more reliable

**barnabasbusa** 18:20
set it to 3 blobs per slot

**g11tech** 18:21
ahh yes can see the blobs, nice

**barnabasbusa** 18:22
teku geth 2 crashing
[attachment: message.txt]

**barnabasbusa** 18:22
<@425907307621122049> ^

**barnabasbusa** 18:26
staying in sync?

**g11tech** 18:27
thanks <@412614104222531604> for your help, by range and by root as well as gossip, now can work further on getting the >min custody and sampling rigjt
[attachment: image.png]

**g11tech** 18:28
yes staying in sync

**barnabasbusa** 18:28
want some valis?

**g11tech** 18:29
may be tomorrow, yes, closing off the shop now now lol

**g11tech** 18:29
[attachment: image.png]

**dmitriishmatko** 18:50
investigating


### 2024-07-05

**g11tech** 10:27
can teku guys remove rate limiting on this for the meantime:

```ts
verbose: Req  error method=beacon_blocks_by_range, version=2, encoding=ssz_snappy, client=Teku, peer=16...guxjRi, requestId=55, status=1, errorMessage=sNaPpY a0dPeer has been rate limited
Error: RESPONSE_ERROR_INVALID_REQUEST: sNaPpY a0dPeer has been rate limited
```

**barnabasbusa** 10:31
I think LH also rate limits by default

**barnabasbusa** 10:32
rate limit is now disabled on lh nodes

**barnabasbusa** 12:53
<@425907307621122049> ```
  2024-07-05 09:55:54.143 FATAL - Teku failed to start
  java.util.concurrent.CompletionException: tech.pegasys.teku.kzg.KZGException: Failed to load trusted setup from jar:file:/opt/teku/lib/teku-ethereum-networks-develop.jar!/tech/pegasys/teku/networks/mainnet-trusted-setup.txt
  at java.base/java.util.concurrent.CompletableFuture.encodeThrowable(Unknown Source) ~[?:?]
```

**dmitriishmatko** 14:00
ohh shi
should be fixed now

**dmitriishmatko** 14:00
updated ckzg but forgot to update trusted setups

**barnabasbusa** 14:43
your branch can't be compiled

**barnabasbusa** 14:44
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/9809968909/job/27089099444

**dmitriishmatko** 14:52
we had no changes on this line for 3 months
it builds locally
I see another build is running, let's see if it fails too

**barnabasbusa** 14:54
might have been a hiccup

**barnabasbusa** 14:54
seems to have worked the second time

**dmitriishmatko** 15:00
was it able to start?

**barnabasbusa** 15:01
yes

**barnabasbusa** 15:01
should I roll out the latest on devnet 1?

**dmitriishmatko** 15:01
yeah, please, let's try

**barnabasbusa** 15:34
prysm seems to have completely forked away

**barnabasbusa** 17:00
looks like we have completely lost participation at 12:00 UTC today.

**barnabasbusa** 17:01
the only thing i changed is I have added lh `"--disable-inbound-rate-limiter"` to all lh nodes, but I doubt that would cause such a problems.

**barnabasbusa** 17:01
Maybe smth has changed on lhs side when this flag is set with peerdas? <@466006586477772831>

**barnabasbusa** 17:01
cc: <@688748669268132001>


### 2024-07-06

**g11tech** 17:57
i am getting these errors from teku :

```ts
ul-06 17:56:28.606[network]       verbose: Req  error method=data_column_sidecars_by_range, version=1, encoding=ssz_snappy, client=Teku, peer=16...guxjRi, requestId=23, code=REQUEST_ERROR_DIAL_ERROR, error=protocol selection failed
CodeError: protocol selection failed
    at Module.select (file:///usr/app/node_modules/@libp2p/multistream-select/dist/src/select.js:95:11)
    at process.processTicksAndRejections (node:internal/process/task_queues:95:5)
    at async ConnectionImpl.newStream [as _newStream] (file:///usr/app/node_modules/libp2p/dist/src/upgrader.
```

**g11tech** 18:23
ahh probably why i am unable to sync past epoch 2048

**sibkatya** 18:31
Where do you get this error? Is it Kurtosis?


### 2024-07-07

**g11tech** 06:35
no this is me trying to sync (again) devnet 1


### 2024-07-08

**jimmygchen** 00:27
on it

**jimmygchen** 00:41
Looks like `lighthouse-geth-2` may have DOS'd `lighthouse-geth-1` to death 😭  419k by root requests in 3 hours. Raised an issue to investigate

**jimmygchen** 07:19
I'm getting this when trying to run Prysm's image (`ethpandaops/prysm-beacon-chain:peerDAS`)  with kurtosis:
>   S[FATAL tini (7)] exec --accept-terms-of-use=true failed: No such file or directory

Has anyone else seen this?

**barnabasbusa** 07:23
can you paste your whole config please?

**barnabasbusa** 07:26
can you run with `--image-download always` ?

**barnabasbusa** 07:26
seems to work fine for me

**jimmygchen** 07:49
ah yeah that was it, thanks!

**dmitriishmatko** 08:43
What is "protocol selection failed"? Is it libp2p level?

**barnabasbusa** 09:40
<@466006586477772831> do you want me to re-enable the rate limiter?

**barnabasbusa** 09:41
The network looks majorly broken probably from the self dos

**barnabasbusa** 09:41
I wonder if we should try to resurrect it

**g11tech** 09:58
yes seems to be libp2p, may be connection is getting broken on data_column_sidecars_by_range request? since by block requests don't show this error

**jimmygchen** 12:44
yeah that'll be great until we put in a fix for sampling

**barnabasbusa** 12:47
rolled out without the flag now

**manunlp** 14:14
I am able to reproduce locally the issue around this slot. (It does not sync any more after this slot.) Investigating.
[attachment: image.png]


### 2024-07-09

**kevaundray** 11:03
As noted on the call, pinging this channel to ask for us to add some Teku nodes that are running our rust implementation for the cryptography. 

<@425907307621122049> added the option to enable this on the cli with the `--Xrust-kzg-enabled` flag

PR for reference: https://github.com/Nashatyrev/teku/pull/62

**barnabasbusa** 13:03
does it make any sense to default to this going forward on all teku nodes?

**barnabasbusa** 13:03
or would you prefer 1/2-1/2?

**barnabasbusa** 13:03
Also does it make sense to do this on devnet 1 ?

**dmitriishmatko** 13:11
it looks dead currently, maybe if we recover by any chance

**dmitriishmatko** 13:11
I will try to add some fixes until it's closed

**barnabasbusa** 13:11
Doubt we can recover. We had discussed during the call today that we gonna try to relaunch with the same spec later this week. (end of the week)

**dmitriishmatko** 13:12
will try to fix something before this

**kevaundray** 13:12
1/2 - 1/2 would be great (not sure there is a way for check when a teku node is using one versus the other)

**barnabasbusa** 13:13
only way is to check overrides in the ansible values.

**dmitriishmatko** 13:13
we have one log line added, but no other difference

**barnabasbusa** 13:13
also if you would inspect the container, you would see what flags are active

**barnabasbusa** 13:14
Gonna try to find the 1/2 of 3, and deploy it on it lol

**dmitriishmatko** 13:18
are there any notes from today call? I missed it

**barnabasbusa** 13:18
whats the expected log message we supposed to see?

**dmitriishmatko** 13:18
Loaded LibPeerDASKZG library

**barnabasbusa** 13:18
rolled it out on teku-geth-3

**barnabasbusa** 13:19
```
2024-07-09 13:17:58.147 INFO  - Loaded C-KZG-4844 library
2024-07-09 13:18:05.369 INFO  - Loaded LibPeerDASKZG library
```

**barnabasbusa** 13:19
👍

**barnabasbusa** 13:24
absolutely beautiful, now we have 8 different forks, till now teku was at least on the same fork, now they decided, not good enugh lol

**barnabasbusa** 13:24
[attachment: Screenshot_2024-07-09_at_15.24.04.png]

**barnabasbusa** 13:24
Peerdas introduces fork diversity

**nashatyrev** 16:02
Hey guys! Is there a way to check peerIDs of the clients in devnet?

**nashatyrev** 16:26
Well, <@425907307621122049> has shown IPs already 👍

**barnabasbusa** 20:14
https://bootnode-1.peerdas-devnet-1.ethpandaops.io/meta/api/v1/inventory.json


### 2024-07-10

**dmitriishmatko** 15:22
<@425567222635954178> fixed the main issue, now I see this message
is it ok?
```
2024-07-10 17:20:00 GMT+2

time="2024-07-10 15:20:00" level=debug msg="Invalid DataColumnByRange response" error="unequal custodied columns provided, got 4 instead of 32" peer=16Uiu2HAmGw5v4QG6L3yJrAZi6QcbyNjaJ85HSirzgV7V8i9ZbpxT prefix=initial-sync
```

**manunlp** 15:29
Prysm initial sync is kinda broken. I'm working on it.


### 2024-07-11

**barnabasbusa** 08:34
I thought the custody requirement is set to 4.

**dmitriishmatko** 08:39
I'm not sure it's linked, 32 requested columns could be from any subnets. And 32 columns is more than 4 subnets

**barnabasbusa** 12:28
Planning on a relaunch mid day tomorrow. Would all the clients ready for this? <@476250636548308992> <@425907307621122049> <@792822129019584562> <@531934490826768418> ?  (same spec as devnet 1 just with bug fixes - based on what we discussed on tuesday call).

**agnxsh** 12:48
If you add Nimbus, we aren’t crashing at the moment, use the branch peerdas-p2p, also couldn’t test sync because I kind of fixed it at a point when the LH dos had already happened

**agnxsh** 12:51
Also the latest docker image for the same should work fine, can iteratively fix this devnet round whatever comes up.

**manunlp** 13:59
For Prysm, you can use the latest commit of the `peerDAS` branch. However, not sure I'll be able to fix the initial sync issue until mid day tomorrow.

**manunlp** 14:01
<@425907307621122049> , I get these errors:
```
[2024-07-11 15:55:05]  WARN initial-sync: Could not request data columns by range from peer error=failed to negotiate protocol: protocols not supported: [/eth2/beacon_chain/req/data_column_sidecars_by_range/1/ssz_snappy] peer=16Uiu2HAkyPDz7yTJ8ZNbWxYyCAdgf7h9dU6tQCgG7iEZ8eguxjRi
[2024-07-11 15:55:46]  WARN initial-sync: Could not request data columns by range from peer error=failed to negotiate protocol: protocols not supported: [/eth2/beacon_chain/req/data_column_sidecars_by_range/1/ssz_snappy] peer=16Uiu2HAmTbBLnGaWD4CedKH8K1Ab5wzpZdBYfJw9g47En83tTmC4
```

According to https://bootnode-1.peerdas-devnet-1.ethpandaops.io/meta/api/v1/inventory.json, 
- `16Uiu2HAkyPDz7yTJ8ZNbWxYyCAdgf7h9dU6tQCgG7iEZ8eguxjRi`
- `16Uiu2HAmTbBLnGaWD4CedKH8K1Ab5wzpZdBYfJw9g47En83tTmC4`

are Teku nodes.

Is this expected?

**dmitriishmatko** 14:05
yeah, we have not redeployed it with fix

**dmitriishmatko** 14:06
only interop with
```
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
```
will work for now

**manunlp** 14:13
Thanks.

(I was trying to plug my local node on `peerdas-devnet-1`.)

**g11tech** 15:16
still working on sync, can we shift relaunch to sunday?

**agnxsh** 15:21
Sort of +1 on this but I’m good with tomorrow as well.

**barnabasbusa** 15:41
we can do monday

**barnabasbusa** 15:42
can i yeet devnet 1 in the meantime ?


### 2024-07-12

**manunlp** 07:50
Kurtosis question:

To test the initial sync, I would like to:
1. Run a devnet with, let's say, 2 EL/BN/VC
2. Wait for a few epochs
3. Launch a third EL/BN (VC is not mandatory)

For `1.`, I tried with this configuration file:
```yaml
participants:
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    vc_image: ethpandaops/teku:nashatyrev-das
    count: 2
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
additional_services:
  - dora
  - goomy_blob
  - apache
```

Then for `3.`, I tried:
- Either to change `count: 2` to `count: 3`
- Either to add new participant, leading to this configuration file:


```yaml
participants:
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    vc_image: ethpandaops/teku:nashatyrev-das
    count: 2
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    vc_image: ethpandaops/teku:nashatyrev-das
    count: 1
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
additional_services:
  - dora
  - goomy_blob
  - apache
```

In both cases, it seems all the nodes are rebooting.

==> Is there a way to add a EL/BN pair "on the flight"?

**barnabasbusa** 08:27
I'd advise to start up with all participants you want to ever run. And after you created the enclave, you quickly shut down one, to get out of sync. I would also give this participants little number of validators, so that it wouldn't affect the general health of the network.

So something like this 
```yaml
participants:
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    count: 3
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    validator_count: 10
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
additional_services:
  - dora
  - goomy_blob
```
then run this, and proceed with `kurtosis service stop <enclave-name> cl-4-teku-geth` then you can wait a bit, and then you can start the service back up with `kurtosis service start <enclave name> cl-4-teku-geth`

**manunlp** 08:29
Thanks, will try that!

**agnxsh** 10:42
what would be a practical number (considering devnets), for parallel requests per loop, if i were to run a data colum by root request loop?

**jimmygchen** 12:05
My current proposed fix is to only attempt once per peer, if the peer fails to return the column, then we will try the another peer custodying the same column, until we run out of peers, and then the sampling is considered failed. 
And then we increase the sample size and try again (IncrementalDAS).

**barnabasbusa** 12:10
how long do you wait between starting to cycle from the start of the peers?

**barnabasbusa** 12:11
on a very small network we gonna keep DOSing each other if we don't wait a bit between failures

**jimmygchen** 12:11
oh i think i didn't answer your question - I think the number of parallel requests would depend on the rate limits of clients, you'd want to do it as fast as you can without getting rate limited / disconnected.

**jimmygchen** 12:12
i assumed you were asking about how many times we try, because that's was the issue with Lighthouse earlier - we were retrying the same request on the same peer.

**agnxsh** 12:13
Okay makes sense now

**jimmygchen** 12:13
i think once that PR is merged, we'd only send the same request to the same peer at most once, so unlikely going to DOS under the same scenario.
I'm also proposing to enable outbound rate limit by default, so we don't send too many requests in a short period.

**agnxsh** 12:15
Agree on this

**agnxsh** 12:16
What is LH’s rate limit in that case?

**agnxsh** 12:16
For request by root of data columns

**jimmygchen** 12:20
Right now it's 512 columns per 10 seconds (peer peer), ~~but that's going to limit our sync speed to 32 slots per 10 seconds, we may need to tweak it later.~~

**barnabasbusa** 12:26
Thats very harsh limiting imo

**barnabasbusa** 12:28
are these columns gonna need to be backfilled till blob expiry?

**jimmygchen** 12:32
yeah actually that was incorrect. This is per peer limit so it's not too bad.

**jimmygchen** 12:33
yep custody columns will need to be downloaded until blob expiry. but thats a separate rate limiting bucket (for by range method)


### 2024-07-15

**jimmygchen** 06:58
Hey Barnabas, we're still working on sync, but just in case you're launching today, please use the `das-devnet-2` branch

**barnabasbusa** 06:58
<@425907307621122049> <@476250636548308992> any branch changes from teku/prysm?

**barnabasbusa** 07:49
<@785811170387951616> what the nimbus branch to be used?

**agnxsh** 07:52
go with `peerdas-p2p`

**barnabasbusa** 07:53
`kzgpeerdas` and `wip-peerdas` branches no longer need to be auto built?

**agnxsh** 07:53
nope

**barnabasbusa** 07:53
ok

**agnxsh** 07:54
how often does this auto-build btw?

**barnabasbusa** 07:54
cron every hour 45

**barnabasbusa** 07:54
but this branch wasn't setup before (it is enabled now)

**barnabasbusa** 07:54
I just manually triggered one now

**agnxsh** 07:55
got it, thanks

**barnabasbusa** 07:55
feel free to make a pr next time, if you branch changes: https://github.com/ethpandaops/eth-client-docker-image-builder/commit/ded163f2408e9c0e47600c84689718fc27faca85

**agnxsh** 07:55
okay sure

**barnabasbusa** 08:00
does nimbus has a flag to run in supernode mode?

**agnxsh** 08:00
not as of yet, it's supernode by default for now

**agnxsh** 08:00
currently wip on the flag

**nishant0** 08:05
<@412614104222531604> can you use this one on our end ?
https://github.com/prysmaticlabs/prysm/pull/14208

**dmitriishmatko** 08:06
just pull latest for the same branch

**agnxsh** 08:21
<@412614104222531604> trigger subscribeAllSubnets with the `--subscribe-all-subnets=true` flag, to make it a supernode

**barnabasbusa** 08:21
so now by default it won't be a supernode?

**agnxsh** 08:21
nope made a latest push

**barnabasbusa** 08:28
<@466006586477772831> did you change how health api endpoint works in LH?

**barnabasbusa** 08:28
it took almost a minute for LH CL to report that its healthy - while previously it was done sub 1 second

**barnabasbusa** 08:29
`Jul 15 08:27:01.395 WARN Error processing HTTP API request       method: GET, path: /eth/v1/node/health, status: 503 Service Unavailable, elapsed: 248.585µs`

**barnabasbusa** 08:29
also CL reported that the API endpoint is unavailable

**barnabasbusa** 09:13
Current testing config: 
```yaml
participants:
# Supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerdas-initial-sync
    cl_extra_params: [--subscribe-all-subnets]
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das-devnet-2
    cl_extra_params: [--subscribe-all-data-column-subnets]
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_extra_params: [--p2p-subscribe-all-custody-subnets-enabled]
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:peerdas-p2p
    cl_extra_params: [--subscribe-all-subnets=true]
# Non supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerdas-initial-sync
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das-devnet-2
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:peerdas-p2p
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity]
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
```

**barnabasbusa** 09:15
<@466006586477772831> 
non supernode lh node has an overflow issue
[attachment: message.txt]

**barnabasbusa** 09:23
Unfortunately I couldn't reproduce it again

**barnabasbusa** 09:26
<@531934490826768418> <@476250636548308992> prysm is forking away from the canonical chain

**manunlp** 09:27
Is the devnet already live or are you testing locally?

**barnabasbusa** 09:27
testing locally for now

**barnabasbusa** 09:27
with the above config

**manunlp** 09:27
ok, will try with the same config

**barnabasbusa** 09:28
No point really going into a public devnet till we don't iron out issues that can be reproduced locally

**barnabasbusa** 09:29
`kurtosis clean -a && kurtosis run github.com/ethpandaops/ethereum-package --args-file peerdas.yaml --image-download always --verbosity detailed`

**barnabasbusa** 09:35
looks like we have a large number of forks even as early as first epoch
[attachment: Screenshot_2024-07-15_at_11.35.10.png]

**barnabasbusa** 09:46
looks like I was able to reproduce the stack overflow in lh supernode now.

**manunlp** 09:46
I'm trying to reduce the number of nodes/clients type to see if I can get a stable configuration.

**barnabasbusa** 09:47
looks like there is a mem leak in prysm ?

**barnabasbusa** 09:48
just assuming as I got an oom 127 exit for prysm.

**barnabasbusa** 09:49
allocated ram is 1GB btw

**manunlp** 09:50
1GB per client?

**barnabasbusa** 09:51
yes

**barnabasbusa** 09:51
each participant

**barnabasbusa** 09:51
https://github.com/ethpandaops/ethereum-package/blob/main/src/package_io/constants.star#L392-L418

**barnabasbusa** 09:52
grandine/lodestar/teku/nethermind has 2GB limit. I can also bump prysm limit to 2gb

**nishant0** 10:02
Shouldnt be an issue if we have a small validator set

**nishant0** 10:02
running it also on my end

**barnabasbusa** 10:02
each participant has 64 vals

**manunlp** 10:06
I tried with only Prysm/LH/Teku, 1 supernode each (3 nodes in total)

After 2.5 epochs I lost LH. Prysm and Teku are on the same fork.
[attachment: image.png]

**barnabasbusa** 10:08
can you check if the lh container is still up? `kurtosis enclave inspect <enclave-name>`

**manunlp** 10:08
About LH:
```
d683947a4658   ethpandaops/lighthouse:das-devnet-2                   "lighthouse beacon_n…"   16 minutes ago   Exited (134) 3 minutes ago                                                                                                                                                             cl-2-lighthouse-geth--26cbe5d81d69464ba37a0727d373af29
```

**manunlp** 10:08
No, LH exited

**barnabasbusa** 10:08
can you run `docker logs -f cl-2-lighthouse-geth--26cbe5d81d69464ba37a0727d373af29`

**barnabasbusa** 10:08
Curious if its SO```
thread '<unknown>' has overflowed its stack
fatal runtime error: stack overflow
```

**manunlp** 10:09
Yes: SO

```
Jul 15 10:03:55.007 DEBG Fork choice successfully updated before block production, fork_choice_slot: 60, slot: 60, service: beacon
Jul 15 10:03:55.007 DEBG Not attempting re-org                   reason: head not late, service: beacon
Jul 15 10:03:55.008 ERRO No valid eth1_data votes, `votes_to_consider` empty, outcome: casting `state.eth1_data` as eth1 vote, genesis_time: 1721037115, earliest_block_timestamp: 1721037095, lowest_block_number: 0, service: deposit_contract_rpc
Jul 15 10:03:55.008 DEBG Produced vote for eth1 chain            block_hash: 0xcc93bda48e1227e94e768ee757160974267c72c872f4c89213fbee552bb2ecf2, deposit_count: 0, deposit_root: 0xd70a234731285c6804c2a4f56711ddb8c82c99740f207854891028af34e27e5e, service: deposit_contract_rpc
Jul 15 10:03:55.008 DEBG Issuing engine_getPayload               parent_hash: 0xd32b8265b9e5694d48a42d14175d2692fdb918d305b91d336f2fd2c3167a8df5, timestamp: 1721037835, prev_randao: 0x4c74c85276c06a77410fb641d54224b09045bd03cf19c131ac158b534cd31ad6, suggested_fee_recipient: 0x8943545177806ed17b9f23f0a21ee5948ecaa776, service: exec
Jul 15 10:03:55.011 DEBG Processed HTTP API request              method: GET, path: /eth/v1/node/version, status: 200 OK, elapsed: 86.916µs
Jul 15 10:03:55.103 DEBG Produced block on state                 block_size: 2141, service: beacon
Jul 15 10:03:55.115 DEBG Processed HTTP API request              method: GET, path: /eth/v2/validator/blocks/60, status: 200 OK, elapsed: 108.519167ms
Jul 15 10:03:55.115 DEBG Processed HTTP API request              method: GET, path: /eth/v1/config/spec, status: 200 OK, elapsed: 104.2355ms
Jul 15 10:03:55.117 DEBG Processed HTTP API request              method: GET, path: /eth/v1/node/syncing, status: 200 OK, elapsed: 199.834µs
Jul 15 10:03:55.257 DEBG Signed block received in HTTP API       slot: 60

thread '<unknown>' has overflowed its stack
fatal runtime error: stack overflow
```

**barnabasbusa** 10:09
<@466006586477772831> <@688748669268132001>

**manunlp** 10:10
For information, the config I used:
```yaml
participants:
# Supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerdas-initial-sync
    cl_extra_params: [--subscribe-all-subnets]
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das-devnet-2
    cl_extra_params: [--subscribe-all-data-column-subnets]
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_extra_params: [--p2p-subscribe-all-custody-subnets-enabled]
  # - cl_type: nimbus
  #   cl_image: ethpandaops/nimbus-eth2:peerdas-p2p
  #   cl_extra_params: [--subscribe-all-subnets=true]
# Non supernodes
  # - cl_type: prysm
  #   cl_image: ethpandaops/prysm-beacon-chain:peerdas-initial-sync
  # - cl_type: lighthouse
  #   cl_image: ethpandaops/lighthouse:das-devnet-2
  # - cl_type: teku
  #   cl_image: ethpandaops/teku:nashatyrev-das
  # - cl_type: nimbus
  #   cl_image: ethpandaops/nimbus-eth2:peerdas-p2p
  # - cl_type: lodestar
  #   cl_image: ethpandaops/lodestar:peerDAS
  #   cl_extra_params: [--persistNetworkIdentity]
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
```

**barnabasbusa** 10:25
memory creep in prysm. starting at 384MB climbing to 800+ MB
[attachment: Screenshot_2024-07-15_at_12.25.27.png]

**barnabasbusa** 10:26
both prysm instances (supernode and non supernode)

**barnabasbusa** 10:26
btw can I yeet peerdas-devnet-1? I don't think its of much use anymore.

**pawandhananjay** 10:40
looks like a ckzg related issue most likely from past experience. This is the `das-devnet-2` branch for lighthouse right?

**barnabasbusa** 10:44
yes

**manunlp** 10:46
OK, ran for a few epochs 2x Super nodes Teku + 2x Super nodes Prysm ==> OK (But prysm memory leak)

Also as said previously ran 1xSuper node Teku + 1x Super node Prysm + 1x Super node LH ==> OK (But prysm memory leak + LH Stack Overflow)

Will try to introduce lodestar again.
[attachment: image.png]

**barnabasbusa** 10:50
lodestar has a activation epoch bug

**barnabasbusa** 10:50
<@792822129019584562> pls ping us when it’s fixed

**agnxsh** 10:55
What is this tool

**barnabasbusa** 10:58
grafana

**agnxsh** 10:59
Oh oops

**barnabasbusa** 10:59
you can enable by adding prometheus_grafana in the additional services and add ethereum_metrics_exporter_enabled: true

**agnxsh** 10:59
Thanks

**g11tech** 13:41
teku peer serving missing columns seems like

```ts
ul-15 13:19:30.776[network]       verbose: Req  done method=data_column_sidecars_by_root, version=1, encoding=ssz_snappy, client=Teku, peer=16...Ws5nTx, requestId=26

matchBlockWithDataColumns { blobKzgCommitmentsLen: 3 }
matchBlockWithDataColumns Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAkudUhjvg4BA9vPF938QccfuzPQLWGBGDXRBeKuCWs5nTx for blockSlot=5 with numColumns=4 dataColumnSidecars=3 requestedColumnsPresent=false received dataColumnIndexes=47,79,111 requested=15,47,79,111 {
  allBlocks: 1,
  allDataColumnSidecars: 3,
  peerEnr: undefined,
  blobKzgCommitmentsLen: 3
}

```

**g11tech** 13:42
out of 4, it gave only 3

**g11tech** 13:42
cc <@412614104222531604>

**dmitriishmatko** 13:44
Interesting, will look into the issue

**dmitriishmatko** 13:45
was Teku a supernode?

**g11tech** 14:01
not sure, but it must have the columns lodestar requested because lodestar first filters out the columns the peer has as per their nodeid/published subnets (defaults to custody requirement if inbound connection) if

**g11tech** 14:01
since min custody is 1 subnet=4 columns i would assume it would be having these columns since 3 of them have been returned

**g11tech** 14:02
most likely there could be something off

**manunlp** 14:17
It seems Prysm is by default subscribed to all subnets, even when the `--subscribe-to-all-subnets` flag it not set in the YAML configuration file.

`docker ps --no-trunc` shows:

```
c6c99cad3be49bbd52e4f2c8c40e580efbcacaa1a1684624c1ebeb4428f3ea94   peerdas-bn:latest                              "/beacon-chain --accept-terms-of-use=true <...> --subscribe-all-subnets=true <...>"
```

Probably because of https://github.com/ethpandaops/ethereum-package/blob/c8b9b19c045f6075fa02f9abf8f761a5a8056ba3/src/cl/prysm/prysm_launcher.star#L265 ?

**barnabasbusa** 14:18
ah damn, good catch

**barnabasbusa** 14:18
I can remove that

**barnabasbusa** 14:29
I would expect prysm to throw an error and crash if a flag is defined twice.

**manunlp** 14:33
I cannot say I do not agree.

**barnabasbusa** 14:39
fixed now.

**jtraglia** 14:45
I'm pretty sure `das-devnet-2` is using peerdas-kzg (the Rust lib) now. Right?

**kevaundray** 16:33
Prysm memory leak


### 2024-07-16

**jimmygchen** 00:49
PeerDAS progress and spec changes

**nishant0** 08:08
Image Upload

**g11tech** 13:29
have pushed another commits which should give better peering

**g11tech** 13:30
also now you can configure lodestar to be supernode by: `--params.NODE_CUSTODY_REQUIREMENT 64` (so basically with this args you can customize to whatver custody one wants > CUSTODY_REQUIREMENT)

**g11tech** 13:30
<@412614104222531604>


### 2024-07-18

**jimmygchen** 03:56
No i don't think anything is changed with that endpoint. Might be something that's slow to load on startup. But I can't reproduce the slowness with the latest `das-devnet-2` image


### 2024-07-22

**sibkatya** 06:16
Hi there, I am running geth-lighthouse PeerDAS node (1 lh super node and 1 ordinal node). One day ago the epochs stopped finilazing. Looks like `validator-key-generation-cl-validator-keystore` service stopped. I see that ELs have a handshake issue. Is it critical? Can I somehow start this service? Here is my yaml file:
```
participants:
  # Supernodes
  - cl_type: lighthouse
    cl_extra_params: [--subscribe-all-data-column-subnets]
    cl_image: ethpandaops/lighthouse:das-devnet-2
  # Non supernodes
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:das-devnet-2
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
```
[attachment: Screenshot_2024-07-22_at_09.07.13.png]
[attachment: Screenshot_2024-07-22_at_08.39.18.png]
[attachment: Screenshot_2024-07-22_at_08.58.43.png]
[attachment: Screenshot_2024-07-22_at_09.04.51.png]

**jimmygchen** 07:20
I think the `validator-key-generation-cl-validator-keystore` being in STOPPED status is normal after successful startup
looks like one of the lighthouse node is down? you've got 50% participation there.
Unfortunately there's currently a stack overflow issue in Lighthouse (https://github.com/sigp/lighthouse/issues/6105) and is still being worked on.

In the mean time *I think* you could workaround it by increasing the stack size for all lighthouse nodes, so it doesn't crash (it's not ideal, hopefully we fix this soon)
```
participants:
  # Supernodes
  - cl_type: lighthouse
    cl_extra_params: [--subscribe-all-data-column-subnets]
    cl_image: ethpandaops/lighthouse:das-devnet-2
    cl_extra_env_vars:
      RUST_MIN_STACK: '4194304'
...
```


### 2024-07-31

**barnabasbusa** 08:19
quick question: If you request a a specific blob sidecar from a node that is not a supernode, and thus wouldn't have it ready to serve, would it go out to the network and fetch that blob and serve it via api?

**manunlp** 10:04
> If you request a a specific blob sidecar from a node
I guess you are talking about the `BlobSidecarsByRoot` req/resp domain.

With PeerDAS, Prysm does not use it any more. We use `DataColumnSidecarsByRoot` instead.

However (sorry I ask more question than I give answers), do we want to maintain this beacon API endpoint `/eth/v1/beacon/blob_sidecars/{block_id}` ?
If yes, and if we are NOT a super node, then it means that we will need to fetch / reconstruct blobs to be able to reply to this beacon API request.

To do so, I see 2 possibilities:
1. We request `BlobSidecarsByRoot`  from a super-node peer. It replies with the blob, and then we reply to the beacon API endpoint
2. We request `DataColumnSidecarsByRoot` to some of our peers, until we have enough columns to be able to reconstruct. We reconstruct and then we reply to the beacon API request.

To add more context, Prysm maintain a `peer ==> data columns` mapping. So we won't query a data column from a peer that does not costody it.

Also, do we want to add a `/eth/v1/beacon/data_column_sidecars/{block_id}` beacon API endpoint?
In my opinion, no, since data columns should be kept as an internal implementation detail, invisible from the external user.

**manunlp** 10:06
The issue with solution `1.`  is that we **need** to have at least one super node peer, which is not guaranteed.

**parithosh** 10:09
If we do not do 1., then we should also talk about deprecating the endpoint or returning a standard error across nodes once peerDAS is enabled? It would be confusing if the endpoint worked for some blobs you may have locally but not for others.

**barnabasbusa** 10:10
Couldn't that break a bunch of existing services?

**manunlp** 10:11
Hum, my take is we should NOT deprecate the endpoint, since yes some services are very probably relying on this.

**manunlp** 10:11
But `1.` or `2.` are just 2 different ways to implement this endpoint once peerDAS is enabled.

**manunlp** 10:12
With `1.`, we request the blob from a (supernode) peer directly, then we reply to the beacon API request.
With `2.`, we request columns from peers, then we reconstrust, then we reply to the beacon API request.

`2.` needs a little more computation, but, IMO, seems more reliable than `1.`, since `1.` requires to have at least one super node in our peers.

**nishant0** 10:26
we can't deprecate the endpoint

**barnabasbusa** 10:26
What is the probability that direct peers will have all columns? Or would you be able to ask a peer to pull a column from it's peers? (That would feel like an attack vector)

**nishant0** 10:26
otherwise peers cant sync blocks before peerdas

**nishant0** 10:26
you need to block + blobs to validate all the data is available

**manunlp** 10:28
> we can't deprecate the endpoint
Are you talking about P2P `BlobSidecarsByRoot` endpoint or beacon API `/eth/v1/beacon/blob_sidecars/{block_id}` endpoint?

If we deprecate P2P `BlobSidecarsByRoot` endpoint, then peers cannot sync blocks before peerdas anymore.
If we deprecate beacon API `/eth/v1/beacon/blob_sidecars/{block_id}` endpoint, then we break some apps. (L2s?)

**nishant0** 10:29
I think we would need to keep both

**manunlp** 10:29
I agree.

**nishant0** 10:29
L2s would always need the whole blob

**nishant0** 10:29
they have 0 use for data columns

**.paulharris** 10:29
Can only get it for like 30 days, right?

**nishant0** 10:29
yeah till the retention period

**.paulharris** 10:30
And deprecation wouldn’t be removed for at least a hard fork, so not a real issue

**.paulharris** 10:31
So if it’s marked deprecated today it’s available all of Electra basically

**manunlp** 10:31
If we deprecate  the beacon API `/eth/v1/beacon/blob_sidecars/{block_id}` endpoint, it will impact L2s.

**manunlp** 10:31
Since they won't be able to fetch blobs.

**nishant0** 10:32
I think paul is referring to the p2p topic ?

**nishant0** 10:32
or am i mistaken

**.paulharris** 10:32
Beacon api retention is 30 days ish

**.paulharris** 10:32
Blobs won’t be returned after that

**nishant0** 10:32
ok the api endpoint would have to be there perpetually

**.paulharris** 10:32
Correct

**nishant0** 10:32
beyond electra too

**nishant0** 10:33
we will still be providing blob data to consumers, they would all be supernodes

**.paulharris** 10:33
It’ll be available to f* at least if deprecated today

**nishant0** 10:33
it cant be deprecated

**nishant0** 10:33
the main consumers of it need the whole blob data

**.paulharris** 10:34
I’d like to understand the reasoning behind you thinking we can’t remove an endpoint with 30 day data range

**nishant0** 10:34
because if I am an L2, I need the whole blob even after peerDAS

**.paulharris** 10:35
Outside the retention they would need to retrieve outside of beacon api presumably

**.paulharris** 10:35
Nodes don’t need to return it

**nishant0** 10:36
but they will still need the endpoint to retrieve it in the retention period

**manunlp** 10:36
My opinion is the behaviour of `/eth/v1/beacon/blob_sidecars/{block_id}` should NOT change at all.
Before of after peerDAS, it should behave exactly the same.

**manunlp** 10:36
peerDAS is an implementation detail.

**.paulharris** 10:37
Ok that’s fine, I’m just saying nothing would stop us deprecating if it is no longer useful, but if it’s useful that’s all good.

**manunlp** 10:38
Maybe I'm wrong, but this beacon API endpoint is the only way for applications (including L2s) to fetch blobs.
So it remains definitely useful.

**.paulharris** 10:38
If for example a non compatible change needed to happen and a v2 got created

**.paulharris** 10:39
Which I assumed was the discussion given we can’t deprecate but I didn’t read all the history… anyway all good

**parithosh** 13:00
So i guess to the original question, if we are to keep the same behaviour then if my node doesn't posses the data it would fetch it over the network and then return the blob data?
(fully expect that bbusa and I don't know enough about peerdas to know if this is even a valid question, we're still getting up to speed on pectra)

**barnabasbusa** 13:01
And how would you be able to fetch a blob data if none of your connected peers have that given blob. Would you peers make a request to all of its peers to fetch that data for you? Or would you just return that "sorry I'm not a supernode, go and ask someone else" ?

**dmitriishmatko** 13:06
in teku not
but we support long polling
if it arrives in 5 seconds, we will return it
(all about datacolumnsidecar not blobsidecar)

**dmitriishmatko** 13:07
we will try to get any 50% at some moment after some failures

**barnabasbusa** 13:07
So you could have an API call that will fail on some nodes but not on others, based on whether your node has the given datacolumnsidecar or not.

**dmitriishmatko** 13:10
the question is about incoming?
if it's in the same time, not

**dmitriishmatko** 13:10
or I'm not getting it

**parithosh** 13:14
I guess our understanding bit first:
- We have some nodes that are supernodes
- Other nodes are sampling that the data exists on the network, but don't need to download all of it themselves

Say I have a local node, bad internet so i'm happy with just sampling the data exists and I'm downloading the bare minimum to stay connected and verify everything. My user requests `/eth/v1/beacon/blob_sidecars/block...`, since I never downloaded the full blob and only sampled it, what do i return to my user? Or do i fetch the requisite data and return a response? Or do i reconstruct from my local columns and i always have enough for reconstruction? Or do i error out?

**dmitriishmatko** 13:15
I've minimum requirement for custody which I must store

**dmitriishmatko** 13:17
> My user requests /eth/v1/beacon/blob_sidecars/block..., since I never downloaded the full blob and only sampled it, what do i return to my user?

In Teku we will return 404 even on supernode (in PeerDAS) on current build
It's a good thing to implement such feature in future to return blob if you are a supernode, but we probably will not do anytihing on standard node, which doesn't custody all columns

**parithosh** 13:18
and is this minimum custody requirement enough to reconstruct without going back out into the network or would it be below that?

**parithosh** 13:18
why would a supernode return 404? i would assume it has the data to respond with?

**dmitriishmatko** 13:19
we could keep 50% theoretically but reconstruction is expensive

**dmitriishmatko** 13:19
because we don't store blbobs in peerdas, we store columns

**parithosh** 13:20
Okay i guess that's my next lapse in understanding 😄
I assumed columns just made up a blob and supernodes had both available to serve

**parithosh** 13:21
So how would I as an app or L2 fetch a blob post peerDAS(as blob is what people are now used to interacting with)? using a new endpoint? or fetching columns and reconstructing it myself?

**dmitriishmatko** 13:21
Not by default, but it's possible to implement if you have 50% or more columns

**dmitriishmatko** 13:21
It's a good question, so we need to keep this API working in PeerDAS and keep blobs at least when some flag is turned on

**parithosh** 13:22
Yup, probably most users don't care - but we are changing the assumption of what that API does (i.e, return a blob if valid) and users might need to be notified of it (i.e, a blob could be valid and included but i can't give it to you)

**manunlp** 13:56
Let me repost my proposal `2.` here, since I guess it answers the question.

If you are NOT a super node, and a user calls the beacon API endpoint `/eth/v1/beacon/blob_sidecars/{block_id}`, then you:
- Call P2P `DataColumnSidecarsByRoot` to your peers in order to have 50% of the columns.
- Once you get at least 50% of the columns, you trigger a reconstruction.
- Now you have 100% of the columns, meaning you have 100% of the blobs
- You are now able to respond to your user's beacon API endpoint `/eth/v1/beacon/blob_sidecars/{block_id}` call

**manunlp** 13:58
If you are already a super node and if you only store data columns (not blobs), you can skip the first step.
If you are already a super and and if your store blobs, you can skip the first two steps.

**dmitriishmatko** 14:08
blobsidecars API you meant, "/eth/v1/beacon/blob_sidecars/{block_id}"

**parithosh** 14:08
Makes a lot of sense to me!

My main question, would a node calling `DataColumnSidecarsByRoot` on p2p too often get rate limited then? Because it feels like user API requests can then trigger p2p requests, and that feels weird (yet to quantify why before i can verbalize it).

**manunlp** 14:09
Yes, sorry. Fixed.

**manunlp** 14:09
(How to add confusion to confusion haha)

**savid** 14:11
can this be a footgun in that if someone is not running a "supernode" but they think they can just call `/eth/v1/beacon/blob_sidecars/{block_id}` every slot without impact?

**dmitriishmatko** 14:13
Yes but when for example requesting states on archive node, user could easily DDoS it too without network calls.

**dmitriishmatko** 14:13
it will just take a lot of time, it's enough penalty for user and we don't perform anything illegal
if he needs it often he should know that he'd better use 50% custody

**manunlp** 14:15
> if he needs it often he should know that he'd better use 50% custody
At least, once peerDAS it activated, we should add a note in the help here https://ethereum.github.io/beacon-APIs/#/Beacon/getBlobSidecars to warn the user that if they call this endpoint on a non-supernode, then extra P2P calls may be needed.

**savid** 14:18
would it just be simpler to draw a line and say only nodes with >= 50% custody can serve this endpoint?

**parithosh** 14:20
^ agreed, feels like it introduces fewer paths for a user to cause things on the p2p layer. i.e: respond with I dont have the blob but i sampled it and its valid, go ask someone else for the full blob

**manunlp** 14:24
Furthermore, this simpler solution indirectly encourages people to run supernodes, which is beneficial.

**jgm** 14:28
In passing: it isn't immediately obvious that "I don't have the blob but I sampled it and its valid" can be encapsulated in a single HTTP response code.  It's possible that we could use something like a 204, but it's more likely that the endpoint should just return a 404 and the user can work out of the blob is valid some other way (e.g. confirming that the related block has been accepted as part of the chain).

**savid** 14:34
wouldn't requesting the block over the API imply that the blobs are valid? (or at least what the node has sampled is valid)

**parithosh** 14:34
Fair enough, I couldn't find a more fitting response than 204 either :/

**jgm** 14:35
Yes.

**jgm** 14:36
It would likely be that we would add an API call, or extend an existing API call (or perhaps add to metadata) information as to if a node is a supernode or not, to provide some sort of ability for clients to be able to know how such calls are likely to respond.

**parithosh** 14:41
I guess some of this discussion depends on this change to sampling: https://discord.com/channels/595666850260713488/988798065894907934/1268103418464174191

so maybe something to re-think through once the other decision is made


### 2024-08-01

**jimmygchen** 05:53
oh really, I remember downloading some blobs via the API from the `devnet-1` teku supernode and was surprised that it already works lol

**jimmygchen** 05:56
if we store all columns, we should be able to convert them into blobs without reconstructing, because both blobs and columns  are made up of `Cell`s and we just need to transform them to the right shape?

**jimmygchen** 06:03
Getting 50% of columns for a block every slot is not that bad *I think* - we send way more requests when doing a head sync. It may just be reaching out to a subset of peers and ask for a few columns each (potentially 1 request per peer we make request to if we batch multiple columns in one request)

**jimmygchen** 06:06
yep either 50% custody or if they care about bandwidth (gossip uses more) and not too sensitive to delays in getting blobs, they can still run a full node and request from peers

**dmitriishmatko** 08:35
maybe because we proposed it, I need to check, I could left old code on production

**dmitriishmatko** 08:36
right, when we have exactly first 50% (at least)

**dmitriishmatko** 08:36
but there is no such option for extended custody to get exactly first 50%, so you are either 100% or doesn't have full data probably

**jimmygchen** 11:53
oh yeah i thought you were talking about supernodes not being able to serve blob data over API

**dmitriishmatko** 12:22
currently we don't support this in Teku
but should be easy to implement, yeah


### 2024-08-05

**francis.li** 17:43
Hi team, given the current state of the devnet, can we
1. change the meeting to a weekly cadence instead of bi-weekly? don't need to take the entire duration if there aren't that many topics to discuss, but a more frequent touch point could be very beneficial
2. can we change the meeting to a little more U.S. friendly time? 

🙏


### 2024-08-06

**jimmygchen** 01:22
Hi, do you have any agenda item that you'd like to bring up for discussion? There isn't an active devnet at the moment and our last call was pretty short as client teams were mostly refactoring and bug fixing. We could bring it up in the call later today (tomorrow for some timezones)

**francis.li** 02:08
Nothing specifically yet, we'd love to contribute more to PeerDAS aside from contributing to prysm implmentation, and network analysis tools like Xatu and Hermes. So would be great if we could join Breakout rooms to learn more and discuss issues "face to face". Currentlyl the meeting is 3am US west coast time, which is pretty impossible for us to join

**nishant0** 03:46
The main issue is that most peerDAS implementers are in APAC/Europe which is why the time was chosen. If there are implementers who want a more US friendly time then its possible to see if we can accommodate that

**manunlp** 11:11
Reposting useful link here:https://github.com/pk910/kurtosis-sync-test/

Question for <@412614104222531604> <@199561711278227457> , would it be possible to have an extra configuration field in `participants` like `start_delay`?:

Example:
```yaml
participants:
  - cl_type: prysm
    cl_image: prysm-bn-custom-image:latest
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    start_delay: 30min
    cl_extra_params: 
      - --minimum-peers-per-subnet=1
      - --subscribe-all-subnets
      - --data-columns-withhold-count=4
      - --log-format=json
    count: 2
...
```

Such a flag would ensure that nodes flagged with it would start only after the delay, starting the initial synchronisation for those nodes.
(I don't know how much work this feature would require, even if it is possible to do at all.)

Pro: With this flag, we would keep a purely descriptive file, without having to run a dedicated script.

**parithosh** 11:23
Unfortunately in kurtosis you've got to start with all the participants at the beginning of the run, since the tool is basically defining what the services are and then you can shut down the tool and the definitions will run forever. We'll still think of if there's an easier way to do this, one approach is to block the end of a run until the started services are stopped. But that brings some weirder edge cases imo. 

Our "fix" for this is to start all the nodes we want, but just shut down some immediately. So its as if they were never started, line to do that here: https://github.com/pk910/kurtosis-sync-test/blob/main/synctest.sh#L97

We can make this into a variable if different timeouts are needed, that way you can get the same behaviour. But yeah no way to avoid the script easily :/

**manunlp** 11:25
Yes having a variable instead of the 30 min hard coded would definitely help!

> But yeah no way to avoid the script easily :/ 
That's already a nice solution, thanks!


### 2024-08-07

**barnabasbusa** 06:37
so for blobs we had `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` - config parameter (easily changable)
~~but for peerdas `MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS` seems to have become a preset?~~ edit: The value is missing from https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml ? <@415109946682769408> 

Also I already found some client teams hardcoding this value in their code. What are the intentions of keeping values as a preset/config? I have a feeling that this value shouldn't be a preset.

**jimmygchen** 07:12
We're using `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` for data columns as well and this config is [in the file](https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml#L150) you linked. This should be configurable though for testing

**barnabasbusa** 07:19
Any reason to introduce a new config name then?

**jimmygchen** 07:21
OH i didn't realized there is a new one 🙀  i guess it's for clarity purpose? since we are no longer dealing with BLOB_SIDECAR_REQUESTS but rather DATA_COLUMN_SIDECAR_REQUEST

**barnabasbusa** 07:21
https://github.com/ethereum/consensus-specs/blob/8f8ab03acf1656c54f3a81ef18878f853a1cc4c6/specs/_features/eip7594/p2p-interface.md#configuration

**jimmygchen** 07:22
yep, thanks - yeah i think it should be in config too

**barnabasbusa** 07:22
Yeah and its not showing up as a preset or a config

**barnabasbusa** 07:22
yes exactly

**barnabasbusa** 07:22
But Nimbus already hardcoded it as a const

**jimmygchen** 07:22
could be fixed i guess. I also need to fix it in lighthouse


### 2024-08-12

**barnabasbusa** 07:26
Hey everyone, now that we have alpha 4 released (as of friday last week), I'm curious whether client teams would have a new peerdas ready branch that I can begin testing with?

**nishant0** 08:12
our current peerDAS branch should be compatible

**barnabasbusa** 10:41
<@466006586477772831> <@792822129019584562> <@425907307621122049> ?

**g11tech** 10:43
can you share the spec?

**barnabasbusa** 10:44
https://github.com/ethereum/consensus-specs/releases/tag/v1.5.0-alpha.4

**barnabasbusa** 10:45
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-2

**g11tech** 10:48
i pushed metadata changes, but haven't tested them yet but could work outright

**g11tech** 10:49
are we not including decoupling column groups from subnets ?

**jimmygchen** 11:44
We haven't got metadata v3 implemented yet (WIP) and still haven't made much progress on sync. Hopefully we can be ready in the next few days

**jimmygchen** 12:28
So this issue would be devnet-3 target instead?
https://github.com/ethereum/consensus-specs/issues/3876

**barnabasbusa** 12:30
Based on the last call I thought we agreed that the peer sampling topic would be moved to another devnet not devnet 2

**barnabasbusa** 12:30
let me see it in the notes, maybe I misremember

**barnabasbusa** 12:32
Most likely I made a mistake with that

**barnabasbusa** 12:32
Lets aim at no sampling then for devnet 2, as probably most clients can have that ready to go a lot quicker

**agnxsh** 12:33
<@412614104222531604> for Nimbus `peerdas-p2p` is the devnet branch, currently WIP on metadata v3 as well, need some more fixing on sync too, should be ready by Thursday or so, however not sure if we are going with this. If that is the case then it should take me more time.

**agnxsh** 12:34
https://github.com/ethereum/consensus-specs/pull/3870 this is what we should follow?

**barnabasbusa** 12:37
yeah lets aim for it

**sibkatya** 12:55
<@876848471129333820> I am catching column processing failures. Is it critical? Should I wait for the upcoming PeerDAS updates?
[attachment: Screenshot_2024-08-12_at_15.47.32.png]

**jimmygchen** 13:44
in the last breakout, i think we agreed to leave it as it is (clients can still perform sampling but sampling has no impact on fork choice). The PR was created last week. I think that issue should be devnet-3 targets, as we're nowhere near completing the other PR (decouple network subnets)

**jimmygchen** 13:46
are you on the latest `das` branch? i'm having a bit of issue with it as well, will look into it tomorrow

**barnabasbusa** 13:58
but that would force every client to still have a working sampling setup for devnet 2 ?

**jimmygchen** 14:13
you mean responding to sampling requests?
All clients should support `DataColumnsByRoot` rpc as it's used for sync as well

**jimmygchen** 14:15
so there should be no impact whether clients perform peer sampling or not, as long as we don't use it for fork choice (i *think* no clients currently have this implemented)

**barnabasbusa** 14:16
ok, so the no sampling  (3870)can be included already in the next devnet without any issue, but the 3832 - decoupling network subnets from das core should be in devnet 3?

**jimmygchen** 14:19
I *think* so, I haven't actually got a chance to read the 3870 spec PR yet, will do that tomorrow as it's EOD for me, maybe others can confirm 🙏 
but yeah, i think 3832 would be next devnet

**barnabasbusa** 14:20
Could you comment to this issue then please, so everyone would be on the same page

**jimmygchen** 14:31
added a comment

**g11tech** 14:56
lets just do devnet 3, no sampling else whats the point of removing sampling

**g11tech** 14:57
and also include this: https://github.com/ethereum/consensus-specs/pull/3832

**g11tech** 14:57
so entire issue: 3876

**g11tech** 14:59
i am starting work on the decoupling this, so may be we target friday for devnet-3?

**agnxsh** 15:06
i go with this as well

**dmitriishmatko** 16:40
I'm confused on the names devnet-1/devnet-2
is this spec actual for what we are going to launch this week? https://notes.ethereum.org/@ethpandaops/peerdas-devnet-2

**barnabasbusa** 16:47
we already had devnet 1

**barnabasbusa** 16:48
so the next in line is devnet 2

**barnabasbusa** 16:48
what exactly will be included is under discussion right now

**dmitriishmatko** 16:49
we don't have Metadata V3 yet, but I'm happy to include it, already working on it

**g11tech** 18:18
also can we remove csc from "enr" ? i don't see the use of it with metadata v3

**g11tech** 18:19
<@466006586477772831>

**dmitriishmatko** 23:01
I think the idea was to help find peers with certain columns. When peer has 1/32 of columns and you have like 70 peers connected as standard with no supernodes it could be difficult to find certain columns and you may need to search for new peer connections


### 2024-08-13

**jimmygchen** 00:01
yep i think that would still be useful for discovery. We use the `csc` field for finding peers that are assigned to a specific subnet

**hsiaowei** 08:40
Updated the title 🫡  I was confused with which is the "next next devnet".

**hsiaowei** 08:42
also confused with the docs. If PR-3832 is excluded, probably delete it from `peerdas-devnet-2` and move it to a new `peerdas-devnet-3` doc?

**barnabasbusa** 08:43
yes, the initial confusion might come from the fact that I have pasted the wrong docs in the chat during the call

**barnabasbusa** 08:43
I linked to the devnet-1 spec sheet when we were discussion devnet-2 spec

**hsiaowei** 08:45
Re: https://github.com/ethereum/consensus-specs/pull/3870

Q1: Do clients feel ready to implement it along with FC logic of PR3870 in `peerdas-devnet-2`?

**hsiaowei** 08:46
Q2: Do clients want to rebase PeerDAS/EIP-7594 to Electra at devnet-2 with PR3870 changes?

**nishant0** 10:45
Rebasing to Electra


### 2024-08-15

**hsiaowei** 07:47
No one voted for it 😅 I assume that people are fine with implementing the new FC rules update.

**nishant0** 08:02
There is no new FC logic in the PR, francesco indicated that it would be in its own separate PR:
https://github.com/ethereum/consensus-specs/pull/3870#issuecomment-2275127107

**hsiaowei** 11:35
That's what I'm trying to figure out here. Think we should make a spec release of the correct scope to reduce the confusion . /cc <@520034910149410861>

**barnabasbusa** 11:43
https://github.com/ethereum/consensus-specs/issues/3876 this issue specifically mentions 3870 -- incl fork choice.

**barnabasbusa** 11:43
but if 3870 doesn't have fc in it, then what do you mean?

**hsiaowei** 12:06
The merged PR3870 still added "some fork choice change" but was not the big change version. It updated `is_data_available` logic by using `verify_data_column_sidecar_kzg_proofs` to verify columns.

**fradamt** 12:10
What I meant was, we can separately at another time discuss the bigger fork-choice change as a standalone PR. There's no urgency around it.

**fradamt** 12:11
I would just use is_data_available to gate imports for now (and possibly also later, if we decide that the trouble of changing to the FC I had in mind isn't worth it)

**fradamt** 12:12
(and yes, echoing what hsiao wei said, the PR does already make a small fork choice adjustment)

**hsiaowei** 12:13
For me, I wanted to confirm if we are okay with the `is_data_available` change being included in `peerdas-devnet-2` or not, and we may update/add corresponding test cases.

**fradamt** 12:16
I think clients were already effectively implementing this logic, no? There wasn't a fork-choice.md at all, but the fork-choice was custody based already

**nishant0** 14:02
Yeap, we simply shifted out blobs with a subset of columns in the DA check. The current PR, put this into the spec

**parithosh** 14:58
Note there's a thread in here about rebasing peerDAS on top of pectra, please do throw opinions in there 😄
https://discord.com/channels/595666850260713488/1272838678443462667

**dmitriishmatko** 18:16
So in current spec we sample without trailing slot, right? I'd test Teku's sampling more before enabling this


### 2024-08-16

**nishant0** 05:38
Yes, there is no trailing slot fc now

**nishant0** 05:38
You would always sample in the same slot in the normal case

**fradamt** 12:16
Either way you'd always start sampling as soon as possible, the trailing part would only be a question of when you first need to use the result of sampling

**fradamt** 12:16
by "enabling this" do you mean deactivating sampling as in the latest spec?

**dmitriishmatko** 13:20
we still assert it, I don't understand you
https://github.com/ethereum/consensus-specs/blame/dev/specs/_features/eip7594/fork-choice.md#L69-L70

**fradamt** 13:21
By sampling I mean peer sampling. `is_data_available` is also sampling, just not from peers, but I usually refer to that as custody to avoid confusion

**dmitriishmatko** 13:23
Sorry, not clear, I see sample here https://github.com/ethereum/consensus-specs/blame/dev/specs/_features/eip7594/fork-choice.md#L29
So suggestion is to check it on custody? So we require to download custody, run verification on it in the same slot to import, but don't sample, right?

**fradamt** 15:46
See the das-core document, in particular custody and "subnet sampling". That's what `is_data_available` checks. There's not meant to be any peer sampling happening, correct

**dmitriishmatko** 17:17
now I got it, thank you


### 2024-08-20

**sibkatya** 11:39
Hi everyone, regarding this list of PeerDAS metrics https://discord.com/channels/595666850260713488/1252403418941624532/1256084227926003793, there is now a Lighthouse PeerDAS metrics dashboard in the `ethereum-package`. Not fully implemented yet. Probably, could be helpful for other teams to take a look or compare.  Any feedback or comments are appreciated. You can find the dashboard json [here](https://github.com/ethpandaops/ethereum-package/blob/main/static_files/grafana-config/dashboards/lighthouse-peerdas-dashboard.json)
[attachment: Screenshot_2024-08-20_at_12.12.07.png]
[attachment: Screenshot_2024-08-20_at_12.25.30.png]
[attachment: Screenshot_2024-08-20_at_12.26.10.png]

**jimmygchen** 12:12
This is great, I'm already finding it useful. Thanks for this 🙏


### 2024-08-21

**barnabasbusa** 09:17
Any client team ready with this?

**parithosh** 09:28
[attachment: 90xsef.jpg]

**nishant0** 09:40
soon ™️


### 2024-08-22

**jimmygchen** 00:59
Not yet, this will be the branch we use for the devnet:

https://github.com/sigp/lighthouse/tree/das

**nishant0** 10:07
<@412614104222531604> we just merged in the latest spec updates to our main `peerDAS` branch. You can start using it for any testing that you need https://github.com/prysmaticlabs/prysm/tree/peerDAS

**barnabasbusa** 12:49
prysm and lh are happy

**barnabasbusa** 12:50
any other clients?

**jimmygchen** 12:58
😂 i said not yet, but letts gooo

**barnabasbusa** 12:59
Hey, I got a branch, I'll test 😂

**jimmygchen** 13:02
it's not feature complete - soon ™️ , but should be compatible and in a much better state now

**agnxsh** 13:03
for nimbus go for the branch `pdsync`, i have triggered workflow a couple times, not tested a latest change, but yeah let's go 🙂

**barnabasbusa** 13:03
can setup auto builds for this branch, if its gonna be around for a while

**agnxsh** 13:05
a while, how long?

**barnabasbusa** 13:05
2/3 w

**barnabasbusa** 13:05
if its just a one off build, then not worth it

**barnabasbusa** 13:06
but if you gonna push to this branch till the life time of devnet 2 then I'll add it

**agnxsh** 13:06
umm, i most likely merge it next week or so, because i need to checkout of `peerdas-p2p` real soon to go for rebase to do peerdas on electra, which will be for the next devnet

**agnxsh** 13:06
ok then go for auto

**barnabasbusa** 14:31
<@785811170387951616> for now all blocks seem to be orphaned that are proposed with nimbus
[attachment: Screenshot_2024-08-22_at_16.31.20.png]

**barnabasbusa** 14:32
[attachment: message.txt]

**agnxsh** 14:32
taking a look

**agnxsh** 14:34
probably because some peer doesn't have enr field exposed, very likely

**agnxsh** 14:39
pushed a fix to this

**barnabasbusa** 14:44
ok

**barnabasbusa** 14:48
quick minimal preset test shows that we have a forking party 😄
[attachment: Screenshot_2024-08-22_at_16.48.40.png]

**barnabasbusa** 14:49
[attachment: message.txt]


### 2024-08-23

**dmitriishmatko** 08:13
ohh, will look into it

**barnabasbusa** 08:40
<@491624610215886849> <@688748669268132001> heard that Jimmy is off today, so I get to bother you guys. How is v3 metadata coming along? 😄

**agnxsh** 09:11
While custody subnet count key as csc is uint64 on the consensus spec I think it’s nice to standardize whether it’s BE or LE when we encode it in ENR.

**agnxsh** 09:11
This is Teku enr
[attachment: Screenshot_2024-08-23_at_10.28.51.png]

**agnxsh** 09:11
This is for Nimbus
[attachment: Screenshot_2024-08-23_at_10.29.29.png]

**agnxsh** 09:11
I think Prysm’s csc is LE as well

**agnxsh** 09:12
Cc <@412614104222531604> thanks for the find

**nishant0** 09:15
It is standardized as BE:
https://github.com/ethereum/consensus-specs/pull/3772

**agnxsh** 09:16
Okay, the prysm image is 3mo old sorry about that

**dapplion** 09:26
Not implemented yet, tracker issue https://github.com/sigp/lighthouse/issues/6233

**barnabasbusa** 09:43
Could client teams pleases include a few extra log messages in debug mode for downscoring reasons, and more info about peer connections?

**barnabasbusa** 09:43
This is going to help debug initial peering problems

**barnabasbusa** 10:48
https://github.com/ethereum/consensus-specs/pull/3897 does this PR make sense to people?

**nishant0** 10:52
~~that is a breaking change~~ nvm its not

**nishant0** 10:52
I don't know if we should be shortening this for metadata

**nishant0** 10:53
the reason it was done for the ENR is because there is a max size limit of 300 bytes

**nishant0** 10:55
We should aim for legibility with metadata, when serializing it the field name doesn't matter.

**barnabasbusa** 11:02
the bigger change is going from uint64 to uint8

**barnabasbusa** 11:03
I don't mind keeping the original name for metadata

**barnabasbusa** 11:03
but it should be explicitly set to be uint8

**nishant0** 11:22
I think that is fair

**barnabasbusa** 11:22
curious what others think of the metadata change, I just wanted to have the same field be called the same

**barnabasbusa** 11:22
but if there is no reason for this, then I'll revert that change

**dmitriishmatko** 11:33
Prysm ENR, if I'm not wrong:
```
custody_subnet_count ->  "0x8000000000000000"
```
not csc, plus LE UInt64, should be BE not uint64

**barnabasbusa** 11:34
pull latest image ser

**dmitriishmatko** 11:35
oh sorry

**dmitriishmatko** 11:49
I like the change, makes it more clear also I've found we have uint16 somehow in Teku's enr

**dmitriishmatko** 11:50
the issue with uint8, it could be not enough for 2d when we introduce it

**barnabasbusa** 11:51
but then we also gonna need to make an enr change

**barnabasbusa** 11:56
https://tenor.com/view/problem-for-future-me-futureme-gif-18783924

**g11tech** 12:07
what have we decided?

**g11tech** 12:08
ok so everywhere 1 byte?

**g11tech** 12:12
can we also merge in and include decoupling subnets from columns, there again it would make us change values advertised in ENR and metadata

**barnabasbusa** 12:15
we would also probably wanna make a small release then for that and launch with that for devnet 2

**g11tech** 12:18
can do devnet2 with the decopuling subnets including

**g11tech** 12:26
ahh i see <@466006586477772831> has a comment here: https://github.com/ethereum/consensus-specs/pull/3832#issuecomment-2300166258

**nishant0** 12:47
Why are we changing the scope of devnet 2 again ?

**barnabasbusa** 12:51
I don't think the decoupling of subnets should be changed to devnet 2

**barnabasbusa** 12:51
but the csc should be 1 byte for every client

**barnabasbusa** 12:52
I don't think we need a new release  with this one change, as long as all the clients for sure use 1 byte

**dmitriishmatko** 14:54
but metadata is with uint64 for all I guess

**pawandhananjay** 16:16
I'll get to it today

**g11tech** 16:32
that is what <@412614104222531604> 's PR recommends changing


### 2024-08-26

**quinilacute** 00:03
Gm tech sis

**abcoathup** 01:20
This discord is for Eth R&D Discussion.  Please post this elsewhere.

**barnabasbusa** 06:59
<@415109946682769408>

**agnxsh** 07:11
implemented in Nimbus atm

**dmitriishmatko** 15:14
done, but not yet merged in Teku

**hsiaowei** 18:34
Hi guys, does it need a spec hotfix, or is it fine to run devnet-2 with some workaround now?

**barnabasbusa** 18:35
I still see a lot of downscoring issues. So I thought it’s due to inconsistency in enr types


### 2024-08-27

**nishant0** 07:47
Our latest commit has support for `uint8` custody count in the enr

**dmitriishmatko** 08:08
I've just merged Metadata with uint8 `csc` in Teku, ENR was already with uint8, so fully supported now

**barnabasbusa** 08:16
there is a lot of discussion about people don't like csc abbriviation in metadata, so that can probably stay the full name, just make sure its a uint8

**dmitriishmatko** 08:17
Ohhh
I will update if we go full name
I'm ok with both

**barnabasbusa** 08:17
https://github.com/ethereum/consensus-specs/pull/3897#discussion_r1732359724

**dmitriishmatko** 08:18
oook

**dmitriishmatko** 08:22
aaah stop, it's ssz, it's not exposed anywhere
but I already put it in GetIdentity, so will change there to full name

**barnabasbusa** 09:51
`ethpandaops/teku:nashatyrev-das` this is till your working branch?

**barnabasbusa** 10:03
<@466006586477772831> how we doing with this?

**dmitriishmatko** 10:49
yeah

**jimmygchen** 10:55
Pawan’s got an open PR, should be ready in the next few days 
https://github.com/sigp/lighthouse/pull/6303

**agnxsh** 12:06
looks like this rebases peerdas to electra?

**agnxsh** 12:06
just in case if it wasn't

**jimmygchen** 12:49
Nope, we’ve merged das into our main branch (`unstable`) today. The PR is showing a huge diff because we did square merge and haven’t updated the PR yet

**agnxsh** 12:50
oh i see

**barnabasbusa** 12:50
should I stop autobuild das branch then and just start using unstable?

**jimmygchen** 13:24
Yes please 🙏

**barnabasbusa** 13:59
<@425907307621122049> <@425567222635954178> ```
time="2024-08-27 13:58:20" level=debug msg="Could not handle p2p RPC" error="context closed while waiting for data column with root 0x973a506dd60f2a6c7d8318a1d22f51ad5d6287df588ce6ce4f5ba759b75ebbad and index 93" peer=16Uiu2HAmENyYPETzQq5CbDxA9brjs28qo8Z4dKBzqKPgm9NwPd32 prefix=sync topic="/eth2/beacon_chain/req/data_column_sidecars_by_root/1/ssz_snappy"
```

**barnabasbusa** 13:59
prysm reports this about teku ^

**nashatyrev** 14:20
Could anyone from Prysm clarify what does 'context closed' might mean? The Libp2p stream has been closed remotely? Connection closed? Timeout maybe?


### 2024-08-28

**nishant0** 00:09
<@425567222635954178> it means that the context has timed out waiting for teku to reply

**nishant0** 00:10
Would indicate for some reason teku isnt responding back with a column, sending an appropriate response code or termintating the stream

**jimmygchen** 07:13
This has been merged. However we haven't updated csc to `uint8` yet, sooon ™️

**dmitriishmatko** 08:08
which timeout do you use? how many seconds?

**nishant0** 08:13
The ttfb timeout(15 seconds)

**nishant0** 08:13
Sorry 5 seconds

**nashatyrev** 09:12
Do you know how often this happens? Always, regularly or rarely?

**nishant0** 09:22
cc <@412614104222531604>

**barnabasbusa** 09:58
always it seems

**barnabasbusa** 09:58
~once per epoch it seems

**barnabasbusa** 09:59
<@466006586477772831> any eta for this?

**barnabasbusa** 09:59
Should LH downscore anyone based on metadata field bitlength inconsistency?

**barnabasbusa** 09:59
LH logs:
```
Aug 28 09:50:39.086 DEBG RPC Error                               direction: Outgoing, score: 0, peer_id: 16Uiu2HAm8c5BKxWVhau4tBFegDyBhidMxzEVVBhu1UWhY5K8bzoD, client: Unknown, err: Error while decoding ssz: InvalidByteLength { len: 18, expected: 25 }, protocol: metadata, service: libp2p
Aug 28 09:50:39.087 DEBG Peer has been banned                    score: -100.00, peer_id: 16Uiu2HAm8c5BKxWVhau4tBFegDyBhidMxzEVVBhu1UWhY5K8bzoD, service: libp2p
``` - banning Prysm node

**barnabasbusa** 10:00
Its most likely due to the csc not being 8 bit long?

**nishant0** 10:00
LH will downscore prysm because its the wrong size

**nishant0** 10:00
1 byte vs 8 bytes

**nishant0** 10:00
if you look at the differential its 7 in the LH logs

**nishant0** 10:00
so it matches up

**barnabasbusa** 10:01
Makes sense

**jimmygchen** 10:05
i'll work on it tmr if no on beats me to it, hopefully tmr!

**jimmygchen** 10:06
(it's EOD for me here)

**jimmygchen** 10:08
cc <@491624610215886849> if you have time on updating `csc` to `uint8`

**barnabasbusa** 10:11
Looks like interop client testing will have to wait a bit more. 
I just found out that some clients can't stay on the same fork as their own client pair. (one supernode/non super node).

**barnabasbusa** 10:12
It would be great if client teams would be able to validate that they can peer with themselves as a step one.

**agnxsh** 10:12
nimbus teku lh all supernode combo
[attachment: image.png]

**agnxsh** 10:12
minimal test

**agnxsh** 10:20
assertoor
[attachment: image.png]

**agnxsh** 15:37
2 super nimbus 2 normal nimbus
[attachment: image.png]

**barnabasbusa** 15:37
and one one?

**agnxsh** 15:38
haven't checked that

**agnxsh** 15:38
checking, should be fine

**agnxsh** 15:41
i think it won't be very relevant

**agnxsh** 15:42
we will almost never be in such a situation

**barnabasbusa** 15:45
I’m here to test edge cases

**barnabasbusa** 15:45
not here to test realistic scenarios

**agnxsh** 15:45
this in itself is an edge case

**agnxsh** 16:08
assertoor fine with the above config
[attachment: image.png]


### 2024-08-29

**jimmygchen** 05:43
I was away and trying to catch up on the `csc` discussions. Following the above thread and the spec PR (#3897), I can't seem to find the reason why `uint8`  was chosen (instead of `uint16` etc), is uint8 enough and we won't ever go above 255 subnets?

**barnabasbusa** 06:06
initial discussions started from: https://github.com/ethereum/consensus-specs/pull/3772

here it didn’t specify that it should be a uint8 but hinted on it (by stating that it would save 7bytes.). I think If we want to increase the possible highest number of subnets we should also look into possibly changing the enr byte limit from 300 bytes to something higher

**barnabasbusa** 06:07
the problem was that everyone was interpreting this differently, and that’s why i made the pr to explicitly ask for unint8

**jimmygchen** 06:23
ah yeah, I remember this PR. RLP only consumes bytes if required, and the `uint8` vs `uint64` encoding for a value like 128 is the same, i.e. there's no 0 fills. I think that's why the original PR just only says big endian integer.

**barnabasbusa** 06:24
we did find some peers that thought otherwise?

**jimmygchen** 06:25
so the change just put an upper limit on the number, but should have no change on the ENRs, i.e. Lighthouse's ENR should look the same as before

**jimmygchen** 06:25
yeah i think those clients might have SSZ encoded the number? Is this an old version of the client?

**jimmygchen** 06:26
Manu's PR was supposed to address that problem

**barnabasbusa** 06:26
e.g

**jimmygchen** 06:26
yeah looking at the chat above, Nimbus and Teku were both using old Prysm

**jimmygchen** 06:28
both teku and nimbus screenshot there are invalid RLP for 128

**jimmygchen** 06:29
oh i could be wrong sorry, checking

**jimmygchen** 06:31
> RLP encoding stores positive integer efficiently. If a positive integer is less than 128 (which is likely to be the case for the subnets count), then the value needs exactly one byte of storage when encoded
Yeah there shouldn't be any leading 0s

**jimmygchen** 06:37
yeah Nimbus's csc value is uint64 in SSZ (little-endian), not sure about the leading 0s in Teku's csc

**agnxsh** 06:53
Hey that was an older image

**agnxsh** 06:54
We don’t have that right now

**agnxsh** 06:55
Rn it’s uint8 for both csc and custody subnet count (metadata)

**barnabasbusa** 07:07
I think what Jimmy is saying that if Nimbus would have used proper rlp encoding with big endian then it could have stayed uint64, and if the integer value is less than 128, then the value would need to be able to fit in a uint8. So its possible that teku/nimbus wasn't using proper RLP encoding of the csc values before we forced the value to be max uint8.

**jimmygchen** 07:13
Yep, not sure if we should put an upper limit to `csc` without any benefits. For`MetaDataV3` the saving for SSZ `u64` vs `u8` over RPC is quite minimal too. It just mean we can't even increase subnets to 256. (not sure if we need 256 but the limit doesn't seem necessary)

**agnxsh** 07:14
I don’t think for 1d peerdas we need more than 128 max dc subnets

**agnxsh** 07:14
In 128 max dc subnets, we have atleast 1 data column sidecar per subnet

**barnabasbusa** 07:14
Yeah I wasn't aware of the RLP encoding enforcement, and thats why it made sense for me to limit it to uint8 to ensure everyone is on the same level.

**jimmygchen** 07:15
All good, i was a bit confused at first too

**agnxsh** 07:15
Else if max dc subnets are greater than 128? Aren’t we giving scope to publish duplicate/malicious data columns. Not sure cc <@520034910149410861>

**agnxsh** 07:16
Given the fact that our Number Of Columns is 128 as well

**jimmygchen** 07:16
It's getting close to end of day for me, I'll catch up on the discussions tomorrow and maybe wait for Pawan to weigh in as well

**barnabasbusa** 07:16
Jimmy, do you think it worth reverting the pr and just say it should be big endian representation of uint64? Or should we change the spec when we need to go above 128?

**agnxsh** 07:17
I think <@520034910149410861> would be the best person to answer this

**jimmygchen** 07:19
for ENR, i think it would be nice to not put the u8 restriction to `csc` , as the encoding is indifferent for the current value (128).
for metada, I don't mind having something smaller than `uint64`, but `uint8` is quite a limitation and the cost saving is minimal to justify for having to do a MetaDataV4 to increase it to `uint16`, or even just 256.

**barnabasbusa** 09:51
qq:

can all cl teams set custom private key for their peerid calculations?

**nishant0** 10:27
It can be done for prysm

**tersec** 12:32
where was it specified to be RLP? https://github.com/ethereum/consensus-specs/blob/54093964c95fbd2e48be5de672e3baae8531a964/specs/_features/eip7594/p2p-interface.md#custody-subnet-count does not say RLP, it says
> Custody subnet count, big endian integer

**tersec** 12:34
If I read `custody_subnet_count: uint64` with `big endian integer` in a CL context, I'd go with a fixed-size 8 bytes in big-endian order

**tersec** 12:39
https://github.com/ethereum/consensus-specs/pull/3772 does make this claim of
> ENR are already RLP encoded, so there is no need to both SSZ and RLP encode.

but I don't see how this is reflected in the CL specs

**barnabasbusa** 12:44
any reason you would go with 8bytes ?

**tersec** 12:45
`uint64`

**tersec** 12:45
I like `uint8` fine too as a type

**tersec** 12:46
but the question was regarding the previous version of the specs, and without further elaboration, default assumption is fixed-size. fixed-size + `uint64` == 8 bytes, always

**nashatyrev** 13:03
`--p2p-private-key-file` option for Teku

**manunlp** 15:03
For prysm:

```
--p2p-priv-key value                           The file containing the private key to use in communications with other peers.
```

**barnabasbusa** 15:11
<@777935002263617576> <@466006586477772831>

**pawandhananjay** 19:00
we don't have a flag as of now but you can replace the `$datadir/beacon/network/key` file with a valid `secp256k1` key and it will take that

**pawandhananjay** 19:14
I agree. For enrs, we can just say big endian encoding of the of the csc and it gets rlp encoded based on its size. That way if we ever need to go beyond 255 (256 subnets doesn't seem that crazy in the near future), we can do that without any changes to the spec. 
For metadata, i don't really mind if we set it to u16 or u64, but if we keep it as u8 and need to change it in the future, that would require further coordination among clients

**barnabasbusa** 19:31
https://github.com/ethereum/devp2p/blob/master/enr.md#rlp-encoding this specifies that the whole enr is supposed to be RLP encoded

**tersec** 21:18
ok, that does answer this question

**barnabasbusa** 21:20
would you mind making a pr with the revert pls?


### 2024-08-30

**jimmygchen** 00:53
can client teams chime in / give a 👍 on this please?

**manunlp** 09:55
<@412614104222531604> I try to understand how bootnodes work with kurtosis.
Could you confirm that, if there is let's say 3 Geth/Prysm couples:
- `cl-1-prysm-geth` won't use the `--bootstrap-node` flag
- `cl-2-prysm-geth` will use the `--bootstrap-node` flag with the ENR corresponding to `cl-1-prysm-geth`
- `cl-3-prysm-geth` will use the `--bootstrap-node` flag with the ENR corresponding to `cl-1-prysm-geth` and `cl-2-prysm-geth` 

?

**barnabasbusa** 10:06
yes that’s how it works

**barnabasbusa** 10:06
every participant n will get the enrs of all the previous participants (up to 20 bootnodes)

**barnabasbusa** 10:07
except the first participant that will have no bootnode

**manunlp** 10:10
Oki thanks.

What I'm trying to do:
1. I start 2 super nodes (node 1 and node 2) and 1 full node (node 3).
2. I immediately stop the full node (`docker stop`)
3. I wait for a few epochs
4. I restart the full node (`docker start`)

Let's imagine during step 3, ENRs of node 1 and node 2 changed.
Then, when I restart node 3, it will try to connect to node 1 and 2, but with the old ENR right?

**manunlp** 10:11
(So node 3 won't find any peer.)

**parithosh** 12:28
Yes exactly, docker stop/start won't change the runtime parameters of what kurtosis started the network with. So it'll try to peer with the old ENR.

**barnabasbusa** 14:49
the ip/port won’t change so you should still be able to peer with using the old enr. Otherwise you should set a static enr entry

**pawandhananjay** 17:57
will do now

**pawandhananjay** 19:45
made a PR https://github.com/ethereum/consensus-specs/pull/3908


### 2024-09-02

**parithosh** 14:18
<@792822129019584562> last i heard there weren't 2 ready clients that worked together yet. Is there any client with the above cahnges that wants to try interop with lodestar?

**g11tech** 14:21
ok i will  revert the csc change in the metadata to uint64 , and can do kurtosis debugging with a client which has  a working supernode <> normal node same client kurtosis devnet

**g11tech** 14:21
did some debuggings with other clients last week but turned out they were not fully ready to test/debug with

**dmitriishmatko** 14:22
we have a PR but want to clarify https://github.com/ethereum/consensus-specs/pull/3908/files#r1740957943


### 2024-09-03

**nishant0** 02:59
I think interop should still work even without the csc changes. We are waiting for the PR to be merged in before updating prysm

**jimmygchen** 03:09
The metadata csc SSZ type needs to be the same though.

**jimmygchen** 03:09
We didn't merge our `uint8` PR, so LH is still using `uint64` for metadata csc type

**nishant0** 03:11
oh LH hasn't changed it to the current one ? Yeah that will be problematic then. If we want to start testing sooner rather than later we can just revert our PR and start interoping with the old spec.

**jimmygchen** 03:13
"old spec" - you mean the new spec after reverting or the spec before reverting (current) 😂

**nishant0** 03:14
Its technically the same thing 🙂 It would be back to uint64 for metadata and in the enr it doesn't really matter since any excess bytes are just truncated when rlp encoding

**nishant0** 03:14
The only difference is that the new spec has a bit more clarity/comments on the types

**sauliusgrigaitis** 07:08
<@199561711278227457> can we have Kurtosis config for the next devnet in the pinned message with the clients that are believed to be ready for it?

**parithosh** 08:10
Yup, whoever thinks they're ready please post a branch here and i can verify and pin a config

**jimmygchen** 10:56
lighthouse: https://github.com/sigp/lighthouse/tree/unstable

**manunlp** 14:44
Prysm: https://github.com/prysmaticlabs/prysm/tree/peerDAS

**parithosh** 15:48
is this flag needed for lighthouse?
`    cl_extra_params: [--subscribe-all-data-column-subnets]`

**manunlp** 16:18
Trying to respond for <@466006586477772831> while he might sleep.
As indicated, this flag will register all data column subnets, and very probably, as a consequence, make this node a "super node" (aka, a node custodying all data columns.)

**manunlp** 16:19
(On Prysm, you can do the same with `--subscribe-all-subnets`, which will subscribe to all subnets, including all data column subnets.)

**parithosh** 16:29
Perfect, yeah i wanna try a prysm/lh super node combo locally to see if it works

**parithosh** 16:30
I get a bunch of these messages btw:
```
[cl-1-prysm-geth] sync message time 2024-09-03 16:22:41 +0000 UTC (message slot 19) not within allowable range of 2024-09-03 16:22:53 +0000 UTC to 2024-09-03 16:22:58.069035273 +0000 UTC m=+287.364414278 (current slot 20)" prefix=p2p
```
from prysm

**parithosh** 16:30
any idea why?

**manunlp** 16:32
Can you share your kurtosis config ?

**manunlp** 16:33
I'll try to reproduce

**parithosh** 16:33
Note this config still doesnt work, but is a starting point for peerDAS devnets
```
participants:
# Supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-751a7a0
    cl_max_mem: 4096
    cl_extra_params: [--subscribe-all-subnets, --minimum-peers-per-subnet=1]
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable-4e675cf
    cl_extra_params: [--subscribe-all-data-column-subnets]
# Non-supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-751a7a0
    cl_max_mem: 4096
    cl_extra_params: [--minimum-peers-per-subnet=1]
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable-4e675cf
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
  #preset: minimal
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
```

**parithosh** 16:33
^ alpha kt config, so pls dont use that as a source of truth

**manunlp** 16:34
I have to break for a few hours, will try after dinner!

**parithosh** 16:40
sounds good 😄 i'm also off for a bit 😄

**manunlp** 20:13
There is something strange.
When running Prysm BN with
```
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-751a7a0
```

I get this logs:
```
[2024-09-03 20:02:32]  DEBUG sync: No peers found subscribed to attestation gossip subnet with committee index 0. Searching network for peers subscribed to the subnet.
```

However, this log has been removed precisely in the commit `751a7a0`: https://github.com/prysmaticlabs/prysm/commit/751a7a00eee00f70bfe1a92147f2aa8162c48f54#diff-75e33ac18ab76e5853743737bca3d49b0d566959eb9b37381557a6a65f227c30L511

It's like if the `ethpandaops/prysm-beacon-chain:peerDAS-751a7a0` image does not point to the `751a7a0` commit.

**parithosh** 20:15
That's weird.... Let me trigger a rebuild and see what's up

**manunlp** 20:16
Yeah I may be wrong as well (I'll re-triple check)

**parithosh** 20:59
i think the builder is wrong!

**parithosh** 20:59
```
docker run ethpandaops/prysm-beacon-chain:peerDAS-751a7a0 --version                   
beacon-chain version Prysm/Unknown/e25161c5d77a5fa2e70da0350aa850f1d5f2169f. Built at: 2024-08-30 09:52:03+00:00
```

**parithosh** 20:59
ill look into whats happening

**parithosh** 20:59
but maybe use a locally built image for now?

**manunlp** 21:01
```
Built at: 2024-08-30 09:52:03+00:00
```

Yeah definitely `751a7a0` was pushed today (September 3rd), so the date does not match.

**parithosh** 21:02
Yeah im trying to see what happened to our builder... no changes to the respective file in months, so it doesnt make sense immediately

**manunlp** 21:05
Yes, I run Kurtosis a Prysm image locally built + the LH image you gave in your kurtosis config.

**Issue 1:** I think I introduced a regression when the number of peers is lower than 6.
In my kurtosis configs with 2 or 3 nodes in total, I always used this flag in beacon node:
```
--minimum-peers-per-subnet=1
```

(The default of this value is `6`.)

Without setting this flag to a low value, there is some issues (even with Prysm nodes only). ==> I need to fix this.
With setting `--minimum-peers-per-subnet=1` with Prysm nodes only, everything runs fine.

However, with `{LH, Prysm} * {1 Full Node, 1 Super Node}` I get a fork party.

**manunlp** 21:06
**Issue 2:** Prysm nodes agree between them, LH nodes agree between them, but Prysm does not agree with LH.
[attachment: image.png]

**manunlp** 21:07
==> I'll look at those 2 issues tomorrow!

**barnabasbusa** 21:07
can you pls add this to the default flags?

**barnabasbusa** 21:07
probably a sane default to have

**barnabasbusa** 21:07
we can approve that pr very quickly

**manunlp** 21:09
It may not be normal needing to set this flag with a low value, even with a low number of nodes in the network.
==> I have to look at the behaviour implemented before my changes and the behaviour we really want regarding this flag with the team.

**manunlp** 21:12
My intuition is, if this flag is set to a value higher than the number of nodes in the network, then everything should run normally.
The difference is we should continuously search for other nodes in the network as long as all subnets do not have the required amount of peers.

**parithosh** 21:12
I've aded the flag here, note this still doesnt work but is probably a useful starting point

**manunlp** 21:13
Thanks! I will let you know if we decide that needing this flag is a bug, when a fix is merged.

**manunlp** 21:15
About **Issue 2**, Prysm nodes are only connected to Prysm nodes. Same for LH.
I know on what I'll work tomorrow morning 🙂

**manunlp** 21:15
```
[2024-09-03 21:13:55.55]  INFO p2p: Connected peers inboundTCP=0 outboundTCP=1 total=1
```

**manunlp** 21:15
(Should be `total=3`)

**manunlp** 21:16
Is this possible that the build issue is the same for the LH image (by any chance)?
<@199561711278227457>

**parithosh** 21:25
I actually just did a docker system prune and then re-pulled the image and it was fine :/

**parithosh** 21:25
so really unsure what happened

**parithosh** 21:25
also about to head to bed, but i can look back in tomorrow


### 2024-09-04

**jimmygchen** 00:26
Looking into this

**jimmygchen** 05:18
I'm running this version
```
beacon-chain version Prysm/Unknown/751a7a00eee00f70bfe1a92147f2aa8162c48f54. Built at: 2024-09-03 20:42:55+00:00
```
and seeing this
```
[cl-1-prysm-geth] time="2024-09-04 00:24:01.88" level=error msg="There were some issues parsing the config from a yaml file" error="yaml: unmarshal errors:
[cl-1-prysm-geth]   line 107: field EIP7594_FORK_VERSION not found in type params.BeaconChainConfig
[cl-1-prysm-geth]   line 148: field REORG_HEAD_WEIGHT_THRESHOLD not found in type params.BeaconChainConfig
[cl-1-prysm-geth]   line 209: field MAX_BLOBS_PER_BLOCK not found in type params.BeaconChainConfig
[cl-1-prysm-geth]   line 213: field WHISK_EPOCHS_PER_SHUFFLING_PHASE not found in type params.BeaconChainConfig
[cl-1-prysm-geth]   line 215: field WHISK_PROPOSER_SELECTION_GAP not found in type params.BeaconChainConfig"
```
am I testing with the right version?

**nishant0** 05:23
That is cosmetic, so you can ignore it

**jimmygchen** 05:24
ah ok thanks!

**nishant0** 05:24
just means we don't recognize the field in the yaml config

**jimmygchen** 05:47
looks like there's still a metadata mismatch between LH and Prysm - lighthouse is expecting 8 bytes (uint64) but missing 7 bytes

```
[cl-2-lighthouse-geth] Sep 04 00:24:11.416 DEBG RPC Error                               direction: Outgoing, score: 0, peer_id: 16Uiu2HAmQYLCMts8LXgTWfFmv8tp7vCe3juTAJroY2Jiosz9nT3G, client: Unknown, err: Error while decoding ssz: InvalidByteLength { len: 18, expected: 25 }, protocol: metadata, service: libp2p
```

should the `custody_subnet_count` field here be `uint64`? 
https://github.com/prysmaticlabs/prysm/blob/751a7a00eee00f70bfe1a92147f2aa8162c48f54/proto/prysm/v1alpha1/p2p_messages.pb.go#L359

**jimmygchen** 05:57
ah yeah never mind,  i see an open PR to update this
https://github.com/prysmaticlabs/prysm/pull/14415

**nishant0** 06:12
It should be merged in the next few hours once manu is online

**manunlp** 08:42
Thanks!

Seems better when everybody agrees on the `csc` format.
[attachment: image.png]

**parithosh** 08:45
wohoo! can you toss your config here and i can pin it? 😄

**manunlp** 09:35
```yaml
participants:
# Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-ec35840
    cl_max_mem: 4096
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable-4e675cf
    cl_extra_params:
      - --subscribe-all-data-column-subnets
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das-7725aa9
    cl_extra_params: 
      - --p2p-subscribe-all-custody-subnets-enabled
# Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-ec35840
    cl_max_mem: 4096
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable-4e675cf
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das-7725aa9
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
```

**parithosh** 09:44
that should be pushed by the scheduled builder, ill see whats up 😄

**parithosh** 09:47
bazel cache issue for amd64 image, that led to the manifest not being built and then the tag we like not being spat out 😅

**dmitriishmatko** 09:49
I've this issue again on any `kurtosis web`
Any suggestions how to fix it?
[attachment: image.png]

**parithosh** 09:55
are you using kurtosis web? like the hosted version?

**dmitriishmatko** 09:57
I don't understand you
I just type `kurtosis web` in terminal on the same machine

**parithosh** 09:58
ah interesting, i didn't even know this existed 😅
it does say its in beta though, maybe <@733801960360378388> knows whats up?

**parithosh** 09:58
for now, id say just restart the engine and update once?

**parithosh** 09:58
and you can interact with everything via the CLI anyway

**dmitriishmatko** 09:59
ahh this thing helps
```
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
```
have not noticed this change

**dmitriishmatko** 09:59
tried everything before

**parithosh** 10:00
ah awesome! yeah i guess dora wasnt able to spin up and the kurtosis webui panicked

**parithosh** 10:00
^ added Manu's message to the pins. Please refer to that for a kurtosis config

**dmitriishmatko** 10:09
Testing Teku with Prysm. We are on the same chain, but Dora gone crazy
[attachment: image.png]

**dmitriishmatko** 10:12
ahh votes are 0, hmm

**dmitriishmatko** 10:13
but
[attachment: image.png]

**manunlp** 10:16
Do you have an image + teku kurtosis config so I can test on my side Prysm<>Teku?

**dmitriishmatko** 10:17
I'm not sure whether it's already last at ethpandaops

**manunlp** 10:22
<@199561711278227457> for information I modified my pinned message with kurtosis config by adding this flag on the Prysm full node:
```
- --data-columns-withhold-count=64
```
--> When the Prysm full node proposes a block, it actually withhold 64 columns out of 128. It forces super nodes to reconstruct the missing 64 data columns from the 64 one sent by the block proposer, and to broadcast them to the network.

I think this flag was already used in the previous devnet.

It adds these logs in the Prysm full node:
```
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=0 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=0
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=1 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=1
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=2 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=2
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=3 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=3
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=4 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=4
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=5 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=5
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=6 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=6
[2024-09-04 10:16:57.07]  WARNING rpc/validator: Withholding data column dataColumnIndex=7 root=0x400c1162a5cd820af3c2452d8e7a9f52c9c4d5db1b1c1ab00cbe11009e75ab56 slot=20 subnet=7
...
```

**manunlp** 10:23
Let me know. Or I can build the docker image locally as well.

**parithosh** 10:24
sounds good, added to my local config too and im running a test run now

**parithosh** 10:24
is it just the teku main branch?

**dmitriishmatko** 10:24
it's old yet

**dmitriishmatko** 10:25
https://github.com/Nashatyrev/teku/tree/das

**parithosh** 10:25
I'm triggering a build now 😄

**dmitriishmatko** 10:25
it's `ethpandaops/teku:nashatyrev-das` usually

**parithosh** 10:26
I've triggered it manually, https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/10699824540

**dmitriishmatko** 10:27
and config lines should be 
```
# super node
  - el_type: geth
    cl_type: teku
    cl_extra_params: [
        --p2p-subscribe-all-custody-subnets-enabled
    ]
    cl_image: ethpandaops/teku:nashatyrev-das
# normal node    
  - el_type: geth
    cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
```
after build finished

**dmitriishmatko** 10:27
why do you call it full node? or is it something other?

**manunlp** 10:30
> why do you call it full node? 
https://ethereum.org/en/developers/docs/nodes-and-clients/#node-types
(Full node, archival node, light node)

And now, super node

**parithosh** 10:32
new das image published for teku 🙂
make sure to pull latest! or use `das-7725aa9` as the tag to pin to a commit

**parithosh** 10:33
i can confirm lighthouse-prysm works on my machine. im gonna add teku to the mix too, but gonna head for lunch real quick

**parithosh** 10:33
but if someone else is around, please try it out

**parithosh** 10:36
note the full teku image is `ethpandaops/teku:das` or `ethpandaops/teku:das-7725aa9`

**dmitriishmatko** 10:58
ahhhh archive node, got you ❤️

**dmitriishmatko** 11:02
`--data-storage-mode=prune` for teku will do it (if you don't need states, only blocks)
we have extension for blobSidecars store epochs with separate flag, but have not added anything for DataColumnSidecars yet, so no option to extend storing period for DataColumnSidecars for Teku

**manunlp** 11:17
Seems good!
[attachment: image.png]

**manunlp** 11:17
(However the `/slots` view of Kurtosis seems to have troubles, it does not update any more. But the main view seems fine.)

`/slots` view:
[attachment: image.png]

**parithosh** 12:00
hmm, are you sure? i see some forking after epoch 1 :/
epoch 0 is indeed all perfect

**manunlp** 12:02
Yeah I have some issues as well for Prysm+LH+Teku, it starts forking after some time.
I'm retesting only Prysm+LH, and then will re-introduce Teku to check

**parithosh** 12:03
sounds good 🙂

**parithosh** 12:22
Yeah Prysm+LH seems fine even in epoch 2. I'm trying a run with teku again now 😄

**manunlp** 12:27
I'm testing Prysm+LH for 10 epochs

**parithosh** 12:47
hmm, LH+Prysm+Teku seems fine for ~3 epochs now

**manunlp** 12:52
Prysm+LH seems fine for 10 epochs.

I'll run Prysm+Teku

**parithosh** 12:53
Yeah weirdly its perfectly fine now :/
[attachment: image.png]

**parithosh** 12:53
its good news, but i still kinda wanna know why it failed last time

**manunlp** 12:54
I also had forks with Prysm+LH+Teku, so for sure there is an issue we need to fix.

**manunlp** 13:18
Teku + Prysm. Working on the issue.
[attachment: image.png]

**manunlp** 13:48
Not sure it is related, but I see these logs in Teku:
```
2024-09-04 13:14:03.719 DEBUG - Failed to fetch blob sidecar by identifier BlobIdentifier{block_root=0x8b89812dfff272487ba651ac80bb70e2803df1353caf85262502ea179bdaf0b7, index=0} from peer 16Uiu2HAm71pVhxLE5ZX5jVqC8Md8kTRiNa8u5rTiiYiTZggmHaCv
java.util.concurrent.CompletionException: io.libp2p.core.NoSuchRemoteProtocolException: ProtocolNegotiationFailed: ProtocolNegotiationFailed(attempted=[/eth2/beacon_chain/req/blob_sidecars_by_root/1/ssz_snappy])
```

==> Why would Teku use `blob_sidecars_by_root` instead of `data_columns_sidecars_by_root`? cc <@425907307621122049>

**manunlp** 14:19
Also (related, or maybe not), it seems that each time Teku has to propose a block at slot 1, this block is missed, or orphaned even by the same beacon node.

**Missed example:**
[attachment: image.png]

**manunlp** 14:19
**Orphaned example:**
[attachment: image.png]

**parithosh** 14:25
How'd you reproduce it? I have a run going on now that seems fine :/

**manunlp** 14:31
For slot 1 issue, I just restarted the devnet until teku had to propose at slot 1 and slot 2.

For the "main issue", I did nothing special, it eventually happened.
However, when I wanted to retrieve Teku logs, my docker died. (The `docker`  command does not respond any more and I have to restart the docker engine.)

It's not actually the first time it happens when running Teku in Kurtosis, but I did not paid attention in the past.
Wondering how (and if) it can be related to our issue.

**parithosh** 15:24
interesting...You even have a memory limit set, so that really shouldn't happen

**parithosh** 15:25
next time it happens, can you do a kurtosis enclave dump for me? maybe there's some hints in there

**parithosh** 15:25
but I'm not sure if it would work if your docker socket is locked up :/

**parithosh** 15:39
Im gonna run a full network on my system now, will upload my enclave if i find the bug too

**parithosh** 18:16
The network was fine till ~epoch 8 and then broke. I did an enclave dump, maybe its useful to you guys 😄
cc <@425907307621122049> 
logs: https://drive.google.com/file/d/10Pc5PxS20BagiVNDyUu2JZIF6DD0S-_m/view?usp=sharing

**dmitriishmatko** 18:45
interesting, will check it

**dmitriishmatko** 18:46
yeah we often miss 1st block, from my guess it's a core issue in our services startup routine, difficult to fix

**dmitriishmatko** 18:53
btw thinking on mentioned log issues: we have huge size of DEBUG logging, and even more for TRACE, I guess more than any other client.I think it could lead to log handlers stuck. I usually run INFO only, and there are no issues with it

**dmitriishmatko** 19:15
it will be difficult to decrease volume in DEBUG mode because it's mostly not connected with PeerDAS, it's everywhere

**dmitriishmatko** 19:15
I recommend to run in INFO when possible

**parithosh** 19:58
okay sure, i can drop down for info in the future 😄


### 2024-09-05

**parithosh** 09:52
Weirdly enough, i dont see these today :/

I'm 11 epochs in and the only change I made was to use info logging instead of debug.

**parithosh** 10:38
^ has me kind of stumped... 18 epochs now with info logging and 0 missed slots

**parithosh** 10:39
I guess this is a win? but potentially with some bug hidden somewhere

**manunlp** 11:33
Currently my main suspect for this issue is the logging level of Teku, which kind of "overwhelm" the docker engine.
When analysing the dump you sent yesterday, from Prysm point of view, I see "peer disconnected" of teku nodes.

Prysm is currently not so verbose about peer disconnection reason. (For example, if the peer disconnection is from Prysm initiative, there is no specific log.)
==> I'm adding more logs about peers disconnections in Prysm, and try to reproduce the issue with Teku debug logs.

(I do not reproduce the issue with teku info logs only, but right now I'm not 100% confident of the log level to be the root cause.)

**manunlp** 11:35
If you modified the log level from debug to info, you won't see 
```
DEBUG - Failed to fetch blob sidecar by identifier ...
```
logs, since they are debug logs

**parithosh** 12:05
Yeah, I guess thats it then. Best case outcome for that particular bug atleast 😅

**parithosh** 13:53
What's the next step then? I guess `@agnish` is offline till monday and nimbus will join after. What about lodestar ( <@792822129019584562> )?

**dmitriishmatko** 13:54
I'm looking into the issues, maybe will be able to fix any

**dmitriishmatko** 13:54
I don't understand this. Is it dora bug or I should fix something?
[attachment: image.png]

**manunlp** 13:55
I happens to me as well when the first slot is orphaned

**parithosh** 13:55
are you using the pinned config?

**manunlp** 13:55
(Typically the case with teku only)

**parithosh** 13:55
ah interesting, potentially a dora bug then

**parithosh** 13:55
so restarting the network might be enough

**dmitriishmatko** 13:56
no, only teku vs prysm, 1 supernode , 1 normal node each

**dmitriishmatko** 13:56
I guess I don't have memory for 6 nodes

**parithosh** 13:56
yeah maybe just restart for now, until teku isnt the first proposer on the network?

**g11tech** 14:02
ok i will test it out with kurtosis with other clients and report back

**agnxsh** 14:22
Hi, down with a viral atm. I have some couple of changes/fixes to make to Nimbus, especially reverting the csc change I think its uint8 rn, hopefully will have Nimbus to the interop next week 🙂

**agnxsh** 14:23
And hopefully shall recover by Monday

**parithosh** 14:24
Yeah get well soon and no worries at all 😄

**agnxsh** 14:41
I think eventually after a few more slots dora gradually points to the missed orphaned line as the canonical (proposed/green) line, which probably means at some slot before either prysm or teku tried to fork out, and dora perceived the forked out branch as canonical

**agnxsh** 14:42
And the canonical as orphaned

**agnxsh** 14:43
Does it go on as missed orphaned for like say 15-20 slots after slot 12? <@425907307621122049>

**dmitriishmatko** 14:45
it's right from the beginning, maybe from 2nd slot, have not noticed first, <@531934490826768418> told it's when Teku orphans 1st slot, so it starts from 2nd.probably and lasts forever

**dmitriishmatko** 14:47
yeah, and votes is 0 while attestations with votes looks ok
so dora takes orphaned fork with 1 block as canonical and canonical as orphaned forever

**agnxsh** 14:47
Damnn

**agnxsh** 14:47
Never seen this happen

**dmitriishmatko** 14:48
just try out Teku! 😂

**dmitriishmatko** 14:48
but I've not seen it before with Teku, maybe recent changes of Dora or Teku leads to this

**dmitriishmatko** 14:48
funny yeah

**parithosh** 14:49
pk is on vacation, but might already have a fix for next week
[attachment: image.png]

**agnxsh** 14:50
Just to report I actually have a bug regarding dora

**agnxsh** 14:50
When I spin an all nimbus network with kurtosis with ofc the usual kurtosis commands and everything and image download always, dora just crashes

**agnxsh** 14:51
And it keeps crashing for a while as i try to relaunch it

**parithosh** 14:51
are you using this?
```
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
```

**agnxsh** 14:51
It’s only after 8-10 slots later that it works fine

**agnxsh** 14:51
Ah yes

**agnxsh** 14:53
Great that we have a fix 🔥

**dmitriishmatko** 14:53
super, I'm ok for it in testing, but would be bad when we start devnet and Teku misses 1st block. Looks like we get a fix to this time!


### 2024-09-06

**manunlp** 07:38
Ran `{LH,Prysm,Teku}x{SuperNode,FullNode}` during 49 epochs.
Then split. Will look at it.

(Teku with debug logs. My docker engine does not respond any more so no dump possible, but I have Prysm logs)
[attachment: image.png]

**parithosh** 08:42
is there something that indicates its anything other than a resource constraint issue? as the issue disappears when we use info logging

**dmitriishmatko** 08:49
btw how many times are Teku debug logs bigger than say Prysm?

**parithosh** 08:56
anecdotal, but ` 74M    ./cl-3-teku-geth--8c2ec2d0783d4115a16a0921038984ed` for teku and ` 18M    ./cl-1-prysm-geth--abae710bcebe4c8daed38a2baf30d2f6` for prysm

**parithosh** 08:56
~29MB for lighthouse

**manunlp** 08:57
Yes. Prysm bans Teku peers because they send too many `beacon_blocks_by_range` requests.

`16Uiu2HAm9n4VnS7Pb9ufzMh3U4spuaFwJAYdTsp7i47ewvBvGMfF` is Teku.

I have to check now who is the egg and who is the chicken.

Warning: "too many bad responses" is misleading here. It should be "too many requests".
[attachment: image.png]

**parithosh** 09:03
if you have a tool wish that would have made the job easier at the end of that debugging please do let me know 🙂


### 2024-09-08

**g11tech** 10:32
why does teku makes blobsidercar requests (kurtosis testing with lodestar with peerdas on genesis)
```ts
Sep-08 10:27:21.416[network]         debug: Req  received method=blob_sidecars_by_root, client=Teku, peer=16...a425X8, requestId=9
Sep-08 10:27:21.434[network]         debug: Req  received method=blob_sidecars_by_root, client=Teku, peer=16...a425X8, requestId=10
Error: RESPONSE_ERROR_SERVER_ERROR: No item for root 0x066ea63062001c899b9bb8cda729745a2e2bb17bfcb0fbefd342bb69027c99ea slot 7
    at onBlobSidecarsByRoot (file:///usr/app/packages/beacon-node/src/network/reqresp/handlers/blobSidecarsByRoot.ts:38:15)
    at AsyncIterableBridgeHandler.onRequest (file:///usr/app/packages/beacon-node/src/util/asyncIterableToEvents.ts:146:24)
```
am i using the correct image: `ethpandaops/teku:nashatyrev-das`?

**g11tech** 10:35
is this the prysm image to try with? `ethpandaops/prysm-beacon-chain:peerDAS`?

**g11tech** 11:09
although supernode<>supernode interop with teku seems to be looking good (Slot 214) but it keeps sending these requests

**marketbeatads.** 21:37
Why

**manunlp** 22:31
Question for Lighthouse (cc <@466006586477772831> ):

Do the following logs mean that Lighthouse did receive the block but **not** all needed data columns?
```
Sep 08 13:59:20.884 INFO New block received                      root: 0xb39c4749a8ac25486835bd1cc102177184c589aafdd2f96c6af63b6f9e553428, slot: 321
Sep 08 13:59:26.001 INFO Synced                                  slot: 321, block:    …  empty, epoch: 10, finalized_epoch: 8, finalized_root: 0x6bcd1018f1f03db015c435ffb30fdf9d7fda9c29781be21a11303b4ccca7ce68, exec_hash: 0xc0f8076660786834888b49d9ad30460f6ecef45c4082cf4884c07766feffa8a3 (verified), peers: 5, service: slot_notifier
```

**manunlp** 22:34
Question for Teku (cc <@425907307621122049> ):
I don't understand these logs:
```
2024-09-08 13:59:32.103 INFO  - Created availabilityChecker for slot 322
2024-09-08 13:59:32.103 INFO  - Starting data availability check for slot 322
2024-09-08 13:59:32.103 INFO  - Requested checkDataAvailability for 0x0a62f11b1ef095c2f2c25e8789d4735579a4d1962ccb804add8be35885ba1b7c(322)
2024-09-08 13:59:33.911 INFO  - Collected block 0a62f1..1b7c (322), index 23, 1st cell 009313f041f9b7, commitments 5, proofs 5,block 0a62f1..1b7c (322), index 55, 1st cell 00000000000000, commitments 5, proofs 5,block 0a62f1..1b7c (322), index 80, 1st cell 6490bc7e99f9c5, commitments 5, proofs 5,block 0a62f1..1b7c (322), index 98, 1st cell 19587f9814ded6, commitments 5, proofs 5 DataColumnSidecars in checkDataAvailability for 0x0a62f11b1ef095c2f2c25e8789d4735579a4d1962ccb804add8be35885ba1b7c(322)
2024-09-08 13:59:33.911 INFO  - [nyota] DataColumnSidecarDB.addSidecar: new slot: 322, prevSlot count: 4, total added: 1272, finalizedSlot: 287
2024-09-08 13:59:33.930 INFO  - Availability check slot 322 result: DataAndValidationResult{validationResult=VALID, dataSize=4, cause=Optional.empty}
2024-09-08 13:59:36.002 INFO  - Slot Event  *** Slot: 322, Block:  ... empty, Justified: 9, Finalized: 8, Peers: 5
```
For slot 122, there is the log `collected block`, and the log `Availability check` has `validationResult=VALID`, **but**  the last log says `Block:  ... empty`.

==> If the block has been correctly received AND the availabilty check is OK, why then the block is empty?

**manunlp** 23:16
You can look at my pinned message for kurtosis config (I have to add teku)


### 2024-09-09

**jimmygchen** 01:09
hmm yeah likely but can't tell for sure without `debug` logs around it, did it recover itself afterwards? (it should with block lookups)

**tersec** 02:42
```nim
    netKeyFile* {.
      desc: "Source of network (secp256k1) private key file " &
            "(random|<path>)"
      defaultValue: "random",
      name: "netkey-file" .}: string

    netKeyInsecurePassword* {.
      desc: "Use pre-generated INSECURE password for network private key file"
      defaultValue: false,
      name: "insecure-netkey-password" .}: bool
```

**manunlp** 06:57
Actually I don't know how to run at the same time Teku in INFO and LH in DEBUG.
When I remove `global_log_level` from `network_params`, it seems Kurtosis sets explicitly the INFO level debug for all nodes.
So when I set `--debug-level=debug` for LH, it complains:
```
the argument '--debug-level <LEVEL>' cannot be used multiple times
```
(It turns out on prysm you can set at the same time `--verbosity=info` AND `--verbosity=debug`, and in this case DEBUG wins.)

==> <@199561711278227457> , did you achieve to run Teku in INFO and LH in DEBUG?
(Reminder, we want Teku to be in INFO since it emits a lot of logs in DEBUG.)

**manunlp** 06:59
`docker inspect` with no `global_log_level` and `--debug-level=debug` for LH:

```
docker inspect cl-2-lighthouse-geth--e9fb550e0fba48f5b30779a1c9dcc4e9

...

        "Args": [
            "beacon_node",
            "--debug-level=info",
            "--datadir=/data/lighthouse/beacon-data",
            "--disable-enr-auto-update",
            "--enr-address=172.16.0.19",
            "--enr-udp-port=9000",
            "--enr-tcp-port=9000",
            "--listen-address=0.0.0.0",
            "--port=9000",
            "--http",
            "--http-address=0.0.0.0",
            "--http-port=4000",
            "--http-allow-sync-stalled",
            "--slots-per-restore-point=32",
            "--disable-packet-filter",
            "--execution-endpoints=http://172.16.0.18:8561",
            "--jwt-secrets=/jwt/jwtsecret",
            "--suggested-fee-recipient=0x8943545177806ED17B9F23F0a21ee5948eCaa776",
            "--metrics",
            "--metrics-address=0.0.0.0",
            "--metrics-allow-origin=*",
            "--metrics-port=5054",
            "--enable-private-discovery",
            "--testnet-dir=/network-configs",
            "--boot-nodes=enr:-Mi4QKKbfy8uQYsqkuEdLVJZTMU1FVQaV0APRSXZeMeuEEUZFW6T2sJ4ka8nu2OO19iHOlW4lXEbSxroFDLI6nHQ-daGAZHVkARzh2F0dG5ldHOIAAAAAAAGAACDY3NjgYCEZXRoMpAVMknqYAAAOADh9QUAAAAAgmlkgnY0gmlwhKwQABGJc2VjcDI1NmsxoQPSdVbIS8_vjtJFPSoP50iezW0EeDjGp1iqo9xEbrMj7IhzeW5jbmV0cwCDdGNwgjLIg3VkcIIyyA",
            "--subscribe-all-data-column-subnets",
            "--debug-level=debug"
        ]
```

**parithosh** 06:59
remove global_log_level and set cl_log_level per participant 🙂 If you do that, then the log level is specified once per participant and you can specify what level you want each to be at

**jimmygchen** 07:54
Has the LH node forked?

**dmitriishmatko** 08:15
we have PR to fix this on review
should be merged today
the image is correct

**dmitriishmatko** 08:18
Interesting, will look into this

**hangleang.eth** 09:13
hi sir, is the bug still there in Dora?

**parithosh** 09:28
could you share the config you're using? it should be mostly fine if you're using: 
```
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
```
except some edge cases

**hangleang.eth** 09:30
yes, I'm using that image. I'm running the interop test with grandine local image

**hangleang.eth** 09:31
seems like the false-positive orphaned status no longer happen after epoch 3

**parithosh** 12:41
There should be a new dora release soon-ish that would fix a bunch of things 😄

**dmitriishmatko** 14:21
looks good now, sir!
[attachment: image.png]

**agnxsh** 16:14
nimbus looks happy with prysm and lh, with 1 super node and 1 full node each.
cc <@531934490826768418> <@466006586477772831> <@199561711278227457>
[attachment: image.png]

**agnxsh** 16:40
haven't tested the rest yet, most likely doing that on Wednesday 🙂

**dmitriishmatko** 17:18
<@199561711278227457> what's up with this job?
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/10775641610

**parithosh** 20:10
Not sure, seems like it was preempted by another scheduled ci job

**dmitriishmatko** 20:11
ahh it works again

**dmitriishmatko** 20:21
we have merged PR which fixes this. just pull latest `ethpandaops/teku:nashatyrev-das`

**manunlp** 20:55
Kind of.
I made a complete analysis of the mess I had here: https://hackmd.io/@6-HLeMXARN2tdFLKKcqrxw/B1pHSDj3C

**manunlp** 21:07
My hypothesis is this happen if both the block AND the columns have been received, **but** if the received block is not a descendent of the block we consider as a head. (Newsly received block and "our" head block are not on the same fork.)

Does this make sense?

**dmitriishmatko** 21:09
so it was orphaned?

**dmitriishmatko** 21:10
but it's too early for this

**dmitriishmatko** 21:10
ahhh I got you

**dmitriishmatko** 21:10
yeah, Slot Event is about canonical chain

**dmitriishmatko** 21:14
at least looks good that 2 different supernodes stays on 1 fork. In devnet 1 we had 8 forks per 9 nodes

**dmitriishmatko** 21:17
but if/when teku or lighthouse is not going to publish all columns later on proposed block, they will split similarly without a way to recover

**dmitriishmatko** 21:18
I don't see a way fork1 and fork2 could be joined again in your case because fork2 thinks fork1 is build on unavailable data

**dmitriishmatko** 21:18
it's gone forever

**manunlp** 21:20
OK, so if in the following case, if we consider block 3 as canonical, then:
- We will have the ` Collected block` log for block 4, and
- We will have the ` Availability check slot 4 result` log (with VALID if we received all needed columns), but
- We will have the  `Slot Event  *** Slot: 4, Block:  ... empty`

That's right?
[attachment: image.png]

**dmitriishmatko** 21:20
if they have less votes, it could work
but they have 4 out of 6

**dmitriishmatko** 21:22
```
recentChainData
        .getChainHead()
        .ifPresent(
            (head) ->
                eventLog.slotEvent(
```

**dmitriishmatko** 21:22
it's on process atestations

**dmitriishmatko** 21:22
so it's still not head after applying votes

**manunlp** 21:23
So you agree with https://discord.com/channels/595666850260713488/1252403418941624532/1282812820333006954?

**dmitriishmatko** 21:24
yeah, it looks like this

**dmitriishmatko** 21:24
I'm not 100% sure

**dmitriishmatko** 21:24
but it explains behavior in this case

**parithosh** 21:25
This is such an amazing analysis!

We def need better tooling to generate some of this data automatically imo

**manunlp** 21:30
Additional question for Teku:
When does the log `Received block for slot <n>` is printed?
I'm asking because in my analysis, I assumed that if this log were not printed, then the beacon node did not received the block.

However, I have this case:

```
2024-09-08 14:00:34.202 INFO  - Created availabilityChecker for slot 327
2024-09-08 14:00:34.202 INFO  - Starting data availability check for slot 327
2024-09-08 14:00:34.202 INFO  - Requested checkDataAvailability for 0xce60fff4ac3c0c4c626db51afd4eeef796bc2884556050b692b2c93d180e902c(327)
2024-09-08 14:00:34.212 INFO  - [nyota] DataColumnSidecarDB.addSidecar: new slot: 327, prevSlot count: 4, total added: 1291, finalizedSlot: 287
2024-09-08 14:00:34.214 INFO  - Collected block ce60ff..902c (327), index 23, 1st cell 00000000000000, commitments 6, proofs 6,block ce60ff..902c (327), index 55, 1st cell 00000000000000, commitments 6, proofs 6,block ce60ff..902c (327), index 80, 1st cell 0c3323a01173ea, commitments 6, proofs 6,block ce60ff..902c (327), index 98, 1st cell 56f17efac9a099, commitments 6, proofs 6 DataColumnSidecars in checkDataAvailability for 0xce60fff4ac3c0c4c626db51afd4eeef796bc2884556050b692b2c93d180e902c(327)
2024-09-08 14:00:34.234 INFO  - Availability check slot 327 result: DataAndValidationResult{validationResult=VALID, dataSize=4, cause=Optional.empty}
2024-09-08 14:00:36.001 INFO  - Slot Event  *** Slot: 327, Block: ... empty, Justified: 9, Finalized: 8, Peers: 5
```

There is no log `Received block for slot 327`.
However there is the log `Collected block ce60ff..902c (327)` (and `ce60ff...` does correspond to the block at slot 327.
How is this possible?

**jimmygchen** 21:32
yeah this is great, thanks <@531934490826768418> !
so it seems like the we had a split view from slot 321 due to columns not being fully published, and from then its irrecoverable because nodes can't agree since that slot?

**dmitriishmatko** 21:33
Collected .. is only about DataColumns, `block` word there is a bit confusing (it refers to the block DataColumn is linked with), but it kicks in after receiving block, so block should be received

**jimmygchen** 21:34
it'd be interesting to understand why the rest of columns weren't published 🤔

**dmitriishmatko** 21:34
I've checked the code, "Received block for slot" is a line only when Teku is proposer

**dmitriishmatko** 21:35
`2024-09-08 14:00:34.202 INFO  - Requested checkDataAvailability for 0xce60fff4ac3c0c4c626db51afd4eeef796bc2884556050b692b2c93d180e902c(327)`
is initiated in ForkChoice when importing the block, so it's received

**manunlp** 21:38
Oh OK, thanks. (That's quite a bit misleading.)
So my analysis based on the assumption "No `received block for slot <n>` printed = no block received" is quite wrong.
So it may change a lot of stuffs in my document ==> I re-put in in draft.

**dmitriishmatko** 21:45
Posted PR to change this confusing logging in a future

**manunlp** 21:49
Can we say the following:
```
2024-09-08 12:55:32.036 INFO  - Availability check for slot 2 NOT_REQUIRED, kzg commitments empty
```
==> We received a block at slot 2, but there is no blob associated with this block.

```
2024-09-08 12:55:57.882 INFO  - Collected block 81a74c..2a1f (4), index 0, 1st cell 001611aa000000, comm, ...
2024-09-08 12:55:58.603 INFO  - Availability check slot 4 result: DataAndValidationResult{validationResult=VALID, dataSize=128, cause=Optional.empty}
```
==> We received a block at slot 4, and we received all expected columns.

```
2024-09-08 13:59:25.885 INFO  - Collected [empty],[empty],[empty],[empty],block b39c47..3428 (321), index 4, 1st cel...
2024-09-08 13:59:25.889 INFO  - Availability check slot 321 result: DataAndValidationResult{validationResult=NOT_AVAILABLE, dat
```
==> We received a block at slot 321, but we did **NOT** received all expected columns.

**dmitriishmatko** 21:50
yes!

**dmitriishmatko** 21:50
oh, it makes sense, I put this line in logging

**dmitriishmatko** 21:51
it's clearly visible what columns are not received

**manunlp** 21:52
And:

(No block message between slot event 322 and slot event 323)
```
2024-09-08 13:59:36.001 INFO  - Slot Event  *** Slot: 322, Block: 0a62f11b1ef095c2f2c25e8789d4735579a4d1962ccb804add8be35885ba1b7c, Justified: 9, Finalized: 8, Peers: 5
2024-09-08 13:59:36.401 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: RESPOND(#331) 16 data column sidecars to 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:36.402 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#333) 109 data column sidecars from 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
...
2024-09-08 13:59:41.596 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: RESPOND(#333) 16 data column sidecars to 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:41.597 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#335) 93 data column sidecars from 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:44.064 INFO  - [nyota] DataCustodySync.fillUp: synced=0 pending=0, missingColumns=0([])
2024-09-08 13:59:45.944 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: RESPOND(#334) 1 data column sidecars to 16Uiu2HAmAjP6h3WE58m8bicRUmSpkzPYF2KtCjrxyB24SXeGL5uH
2024-09-08 13:59:45.956 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#336) 6 data column sidecars from 16Uiu2HAmAjP6h3WE58m8bicRUmSpkzPYF2KtCjrxyB24SXeGL5uH
2024-09-08 13:59:46.599 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: RESPOND(#335) 0 data column sidecars to 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:46.600 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#337) 93 data column sidecars from 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:48.002 INFO  - Slot Event  *** Slot: 323, Block:                                                        ... empty, Justified: 9, Finalized: 8, Peers: 5
```

==> No block received for slot 323, that's right?

**manunlp** 21:52
I like the "Nyota" log haha

**dmitriishmatko** 21:54
yeah, 323 is not received
but I'm confused why we didn't initiate availability check for 322
or is it above?

**manunlp** 21:55
Yeah availability check for 322 is above. I don't have discord nitro so char count per message is limited.
(For information all the logs are available in a ZIP, the link is in my report.)

**manunlp** 21:56
OK, I'll re-check my analysis tomorrow, see you!


### 2024-09-10

**manunlp** 10:17
<@466006586477772831>, on LH, can you confirm that if no log `New block received` is printed for slot `n`, then it means that no block has beed received for slot `n`?

(It may sound obvious but I ask the question because, on Teku, the lack of `Received block of slot <n>` does not mean that no block has been received for slot `n`, so I'd like to double check for LH as well 🙂 )

**manunlp** 10:29
Since we have 3* nodes on fork 1 and 2 nodes on fork 2, eventually nodes on fork 2 should re-org and align on fork 1. (No finalization happened.)

*I said 3 nodes (only) because `4-geth-prysm` is always lagging by several slots ...

But in this precise case, it seems, for some reason, nodes of fork 2 **never** see any more blocks published by nodes on fork 1.
==> It is irrecoverable in this case. For nodes of fork 2, it is like if nodes of fork 1 were always offline.

**manunlp** 10:31
So I do.
So either:
1. The rest of the columns were not published, or
2. All columns were published, but not received by nodes on fork 2.

I would think we are on hypothesis `2.`, because, after slot `321`, no blocks at all coming from nodes on fork 1 are received by nodes on fork 2.
It's like if the pipe is broken... (But more strangely, peers are not disconnected ...)

**jimmygchen** 12:45
`New block received` means we received a gossip verified block, if it arrives late and we request the block for slot `n` over rpc first, then this log won't be logged because we already know about the block via rpc.

**jimmygchen** 12:48
hmm why would they re-org to fork 1?
if they can't import the block (custody column unavailable) they won't be considered for fork choice at all. I don't think this split view is recoverable

**jimmygchen** 13:06
Do you see any of the following debug level log
> Unknown parent for gossip block

If the node gets block 322 and the parent block is unknown to us, then we log this instead of "New block received", and it triggers a block lookup (RPC) for the parent block, e.g. 321
You might then see the following log followed by slot: `321`
> Processing RPC block

but then it doesn't import the block into fork choice because data is unavailable, i.e. no peer is able to serve the data columns that it asks for. So it just ignores the block from fork 1.

It doesn't disconnect because peer scoring for PeerDAS is not fully implemented - once we implement scoring, it *should* disconnect peer if this scenario happens.

**dmitriishmatko** 16:14
they couldn't re-org if availability on fork1 is still not available

**dmitriishmatko** 16:15
in Teku we are trying to log instead of disconnect as we are prototyping mostly on this stage

**dmitriishmatko** 22:26
I'm testing following scenario Teku vs Teku, 2 supernodes:
- on slot 10 40% of DataColumnSidecars are not published
- nodes are forked as supernodes need all columns for custody and therefore cannot import it without sampling all DataColumns
- I expect that at some point reconstruction should kick-in and forked peer will be able to return to the canonical fork

It doesn't happen, investigating

**manunlp** 22:31
For information, Prysm super nodes does the following:
- As soon as it receives 64 (out of 128) columns, it trigs reconstruction.
- If, at 3 seconds into the slot, some of the 128 columns have not been received via gossip, then Prysm super node broadcasts these missing columns to the network.

**manunlp** 22:33
Example of log of a super node which saw only columns 64 to 127 (because the block was proposed by an other Prysm node with the `--data-columns-withhold-count=64` flag set:

```
[2024-09-10 21:59:07.64]  DEBUG sync: Broadcasting not seen via gossip but reconstructed data columns columns=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63] root=c89a7fcb6256f8ddd41988645433c292028696d309a74434745bd9e1f1230fdb slot=97 timeIntoSlot=3.000000s
```

**dmitriishmatko** 22:34
Ohh so you already tested this, cool!

**dmitriishmatko** 22:36
we had no issues when it was custody only, but now with sampling and forkchoice something is broken in reconstruction

**manunlp** 22:36
Do you integrate the result of sampling in the fork choice?

**dmitriishmatko** 22:36
yeah

**dmitriishmatko** 22:37
siimple sampling which == custody

**manunlp** 22:37
Sorry, I was talking about data availability sampling (with `data_columns_by_root` requests)

**dmitriishmatko** 22:38
it's data availability sampling https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/fork-choice.md#modified-is_data_available

**dmitriishmatko** 22:48
bring it back! <:crazycry:932693133546889216>

**dmitriishmatko** 22:49
we do this 
https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/das-core.md#subnet-sampling

**dmitriishmatko** 22:50
is it really out of devnet-2 scope?
I'm confused

**manunlp** 22:51
What does return your implementation of retrieve_column_sidecars?
1. only columns you should custody (4 for a full node, 128 for a super node), or
2. also some additional columns?

If 1. we have the same implementation.

By `data availability sampling` in my previous message, I should have written `Req/resp peer sampling` as in this document: https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046#peer-sampling-5 and this document: https://ethresear.ch/t/peerdas-a-simpler-das-approach-using-battle-tested-p2p-components/16541#peer-sampling-11

(But it is out of the scope of `peerdas-devnet-2` as far as I know.)

**dmitriishmatko** 22:52
We do 1

**dmitriishmatko** 22:53
but it's integrated with forkchoice
if we cannot get it into custody, we cannot import block

**dmitriishmatko** 22:54
as per spec from my understanding

**manunlp** 22:55
I'm really not sure of the wording, but there is two type of sampling.
1. `subnet sampling` (what we currently do by being subscribed to some subnets corresponding to columns we should custody). ==> If one of the column we should custody is not available, then the block is considered unavailable. ==> In the scope of `peerdas-devnet-2`.
2. `peer sampling` (Additionnaly to `1.`, the node requests `SAMPLES_PER_SLOT (8)` columns randomly chosed). If these columns are not available, the block is considered unavailable (with tight or trailing forkchoice, TBD) ==> NOT in the scopre of `peerdas-devnet-2`, and maybe not in the scope of peerDAS at all.

(Again, I'm not sure if the wording `subnet sampling` and `peer sampling` is legitimate.)

**manunlp** 22:56
> We do 1
> but it's integrated with forkchoice
> if we cannot get it into custody, we cannot import block 
> as per spec from my understanding

OK, so Prysm and Teku do the same 🙂

**dmitriishmatko** 22:57
2 is out of current spec from my understanding, we decided to skip it for now
for 1, it's not only gossip, we try req/resp if don't receive it  by subscription

**manunlp** 22:57
And for information, Prysm also does `2.`, BUT the result of this sampling is NOT taken into account in the fork choice.
The output of this "peer sampling" is only printed to the console, like:

```
DEBUG sync: Data columns sampling - start columns=[125, 88, 43, 36, 70, 60, 13, 56] root=0x8adfa3f... round=1
DEBUG sync: | Sampled data columns from peer columns=[13, 125] peerID=16Uiu2HAm1oFQKbTJpyzXGzcDuUxP1rFRTm... root=0x8adf...
DEBUG sync: | Sampled data columns from peer columns=[36, 56, 88] peerID=16Uiu2HAmSppSFoRnVYFJYiymWZcypbJiWy... root=0x8adf...
DEBUG sync: | Sampled data columns from peer columns=[43, 60, 70] peerID=16Uiu2HAmNTkraePbeK9tp8PMgcnr5HnHoN... root=0x8adf...
DEBUG sync: Data columns sampling - success columns=[125, 88, 43, 36, 70, 60, 13, 56] duration=0.613545s neededRounds=1 root=0x8adf...
```

**manunlp** 23:00
> for 1, it's not only gossip, we try req/resp if don't receive it  by subscription
Oh, interesting, we do not do that. We do really only gossip.

**jimmygchen** 23:05
We do the same as well. same logic as today - if we don’t have a block via gossip, we trigger a by root request for block and blobs - in peerdas we do the same for custody data columns

**manunlp** 23:08
How do you decide "you don't have the column via gossip"? You wait for `n` seconds into the slot and then if not seen via gossip you send the column by root request?

**jimmygchen** 23:35
if the node receives an attestation with unknown block root, we'll request for the block/blobs/columns over rpc
also if re we receive a gossip block/blob/column with unknown parent (parent block root unknown), we do the same as well

**jimmygchen** 23:36
if we dont have the custody columns via gossip, the block is not imported, and triggers by root requests in any of the two above scenarios

**jimmygchen** 23:39
so this is a late recovery (after attestation for the slot already happened)

**jimmygchen** 23:40
we still rely on gossip to make a new block attestable. But if we miss it, and the above lookup gets triggered, we can still recover and sync with the network

**manunlp** 23:46
OK, we do the same in this case. When reading the second sentence of this message https://discord.com/channels/595666850260713488/1252403418941624532/1283199651071262772 , I understood that the node tried to retrieve the custody data columns via req/resp **within a slot** if not received soon enough via gossip, to increase the likelihood of importing the block (not skipping it). But I probably misunderstood.


### 2024-09-11

**jimmygchen** 01:35
It feels like we're pretty much ready to interop, and this is the main issue that we want to figure out right?

I've looked at logs you posted, but can't really find much with `INFO` level logs 😦

**jimmygchen** 01:38
Given that both Teku and Lighthouse perform a byRoot query on columns missed via gossip, this should be a recoverable scenario if `1-geth-prysm` is able to serve the by root requests

**jimmygchen** 01:56
I don't see any data_column_by_roots requests from either Teku/LH supernodes in the Prysm supernode `1-geth-prysm`  logs though 🤔 (for slot 321)

**jimmygchen** 02:02
Maybe Teku does it, I'm not sure
It does seem like Teku was able to get some columns from peers but didn't get all. There is enough to reconstruct though, has this been implemented?
```
2024-09-08 13:59:20.882 INFO  - Starting data availability check for slot 321
2024-09-08 13:59:20.882 INFO  - Requested checkDataAvailability for 0xb39c4749a8ac25486835bd1cc102177184c589aafdd2f96c6af63b6f9e553428(321)
2024-09-08 13:59:20.894 INFO  - [nyota] DataColumnSidecarDB.addSidecar: new slot: 321, prevSlot count: 128, total added: 40451, finalizedSlot: 287
2024-09-08 13:59:20.917 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#326) 3 data column sidecars from 16Uiu2HAmAjP6h3WE58m8bicRUmSpkzPYF2KtCjrxyB24SXeGL5uH
2024-09-08 13:59:21.151 INFO  - [nyota] DataColumnSidecarsByRootMessageHandler: REQUEST(#327) 109 data column sidecars from 16Uiu2HAmBsUeED7FebAnsywHUAnigcKZ8v8R9L79uDn9wrhaWXBN
2024-09-08 13:59:24.002 INFO  - Slot Event  *** Slot: 321, Block:                                                        ... empty, Justified: 9, Finalized: 8, Peers: 5
```

**jimmygchen** 02:07
oh never mind, I was reading it wrong - the 109 here is the by root request from Lighthouse supernode to Teku, and Teku responded with 16 columns.
So i wonder why the by root requests didn't go from Teku / LH to the Prysm supernode. I'll try reproducing this locally.

**hangleang.eth** 04:55
Hi all, I'm looking into the [subnet sampling spec](https://github.com/ethereum/consensus-specs/blob/v1.5.0-alpha.5/specs/_features/eip7594/das-core.md#subnet-sampling), I would like to clarify on `subnet_sampling_size` on below scenario:
- if a node is super-node, it would be the `DATA_COLUMN_SIDECAR_SUBNET_COUNT`
- but if a node is normal node, would it be the `SAMPLES_PER_SLOT` or `CUSTODY_REQUIREMENT`?

**g11tech** 07:08
lodestar interop went good till 71 epochs but post that peering issue happened i guess

**g11tech** 07:09
made a few fixes on lodestar side to make things stable

**g11tech** 07:10
started interop with prsym, things seem to be going fine, will report back how long the interop goes

**dmitriishmatko** 08:31
nice catch
it's SAMPLES_PER_SLOT per spec, which is bigger than CUSTODY_REQUIREMENT in current config.  I thought we want it to be CUSTODY_REQUIREMENT

**dmitriishmatko** 08:34
In Teku we sample CUSTODY_REQUIREMENT in full node

**agnxsh** 08:52
same in Nimbus

**manunlp** 08:52
same in Prysm

**jimmygchen** 08:54
Same in LH

**manunlp** 10:08
New local devnet failure analysis: https://hackmd.io/@6-HLeMXARN2tdFLKKcqrxw/S1A0GRAhC

Some issues detected on Teku super node and Prysm full node (no issues detected on LH both super and full node.)
<@425907307621122049> , about issue `3.`, I'm curious to know if you have an idea why `3-geth-teku` disconnected `1-geth-prysm`.

**g11tech** 10:09
lodestar seems to be interoping good with prsym, could you check against lodestar as well

**g11tech** 10:11
what do the other clients respond if i add  datacolumns which it doesn't custody, do they just filter out those data columns in response or do they error?

**g11tech** 10:12
^^^^ data columns by range /root req/resp

**manunlp** 10:14
I'm not sure to understand the question.
If your question is: "what does a node do if a peer requests a data column the node does not custody", in this case, Prysm will downscore the requesting peer.
(And so, if such a request is repeated too often, Prysm will disconnect the peer.)

**g11tech** 10:19
yes, but we should not do so in data columns by root request especially for the latest slot because a non supernode who proposed it has all the columns and could probably respond

**g11tech** 10:20
also what does prsym respond if i add a column in request not custodied by you? will you filter it out in response or will you error the api

**g11tech** 10:21
then this can be used as a strategy to even poll peers for the latest slot who don't have the columns custodied

**manunlp** 10:22
This can be discussed, but, for Prysm, if a full node do propose a block, it stores only in its DB data columns it should custody (even if it had, in order to propose the block, to build all columns). ==> So if you request a prysm full node for some columns it does not custody, even for a block it proposed, then it won't be able to respond. (And it will downscore therequesting peer.)

**g11tech** 10:22
another Q: if you are not a supernode, do you not subscribe to subnets which you don't custody

**g11tech** 10:23
hmmm, lodestar stores and can respond to all columns on its proposed block

**manunlp** 10:27
If a prysm full node custodies columns `a`, `b` and `c`, and if a peer requests column by root `d`, then Prysm will respond with `invalid column index requested` for all the request (and will downscore the requesting peer).

**manunlp** 10:27
Yes I see, it could make sense. (But it is not implemented right now in Prysm.)

**manunlp** 10:28
Yes. (Actually we might have a bug in Prysm where a full node does subscribe to subnets it does not custody. But in this case it is a bug and it has to be fixed.)

**manunlp** 10:39
OK, after internal discussion, we will do that as well.

**g11tech** 11:59
lodestar looks quite stable with prsym, trying with lighthouse now

**g11tech** 12:33
seems good with lighthouse as well

**jimmygchen** 12:43
I'm running all 4 clients and see the Prysm full node configured with columns withheld seeing orhpaned blocks - i suspect this is caused by supernodes not allocated enough CPUs to do reconstruction quickly (seeing 1-2.5s on LH) - will increase the `cl_max_cpu` and see if this improves

**jimmygchen** 12:52
I suspect some issues in our data column by root lookups, so we weren't able to recover in this case -  i ran out of time to try this today, but I'll try triggering block lookup from Teku and Lighthouse to Prysm tomorrow

**dmitriishmatko** 13:30
Btw we have merged PR in Teku (already in ethpandaops image) decreasing DEBUG noise 3-4 times. So Teku should be less struggle in DEBUG now

**parithosh** 13:44
soz i havent followed the last ~day of discussions here. Does someone have a summary for me? And are 4 clients interoping well now? Should i trigger a longer test on kurtosis and then subsequently launch peerDAS-devnet-2? Or are there still active debug topics?

**agnxsh** 13:47
i need some more monitoring and fixing time for the nimbus full node, nimbus supernode interops well in a Prysm, LH, Lodestar supernode + full node environment last time i checked, the full node needs a closer view on what it custodies and just req/resp domain overall

**dmitriishmatko** 13:51
thanks for analysis
i'm working on fixing reconstruction at the moment
looks like it would be helpful there

**dmitriishmatko** 13:52
just skip those not available, not cancelling whole request, no downscoring or whatever

**dmitriishmatko** 13:54
Teku doesn't store proposed columns on full node too. Publish and forget

**dmitriishmatko** 13:55
Teku subscribes only to custodied subnets

**agnxsh** 13:55
+1 for Nimbus, propose, check which ones are custody, store those, forget the rest

**g11tech** 14:22
yes that seems to be the best option as such

**fradamt** 18:17
It’s SAMPLES_PER_SLOT for a full node (which doesn’t set a higher than minimum custody count). The reason is that SAMPLES_PER_SLOT defines our security requirements (for full nodes, the most relevant thing is that we want only a small minority to be able to be tricked into accepting an unavailable chain), while the CUSTODY_REQUIREMENT is just about having a backbone for subnets. The reason for not just setting a higher CUSTODY_REQUIREMENT is that we agreed with <@476250636548308992> that it would make it easier to eventually substitute the subnet sampling with peer sampling, were we to want to do that, because you could just stop doing the extra subnet subscriptions (samples per slot - custody) without your peers caring about it

**dmitriishmatko** 20:03
could we set same numbers at least for devnet2?

**fradamt** 20:04
Can you maybe set custody requirement to 8 then? It would be more realistic that way

**dmitriishmatko** 20:06
so extra columns (compared to custody requirement) should be not random, calculated with get_custody_columns, right?

**fradamt** 20:06
Yes. It all works just the same as custody, only not advertised and not enforced by peers (but it wouldn't make much of a difference here)

**dmitriishmatko** 20:11
Ok, I will check first, how difficult it will be to extend it to custody_requirements in our code

**manunlp** 20:30
My understanding was neither peer sampling nor this extended custody requirement were in the scope of `peerdas-devnet-2`.

**jimmygchen** 20:36
It might be easier to just bump the custody requirement, since samples per slot is known and computable by the network anyways - so like you said it doesn’t make much difference. Currently subscribed custody subnets are tied to custody count in meta data and ENR in the code, and will require extra changes to make this happen and revert later when we have peer sampling.

**jimmygchen** 20:38
I guess we all assumed the PR just drops peer sampling 😂 I did read through it but missed that section.

**manunlp** 20:45
Yes, mass hallucination 😂 
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-2. It is definitely included.

**dmitriishmatko** 20:49
what is called `spec without peer sampling` is curent spec sampling, which we discovered is wider than custody

**dmitriishmatko** 20:49
it's just not random

**fradamt** 20:57
It's without peer sampling, just not without sampling

**fradamt** 20:57
The reason the spec is the way it is now is through discussion with <@476250636548308992>. He suggested it would be harder to later lower the custody requirement

**nishant0** 23:59
Yeah, we want the ability to drop subnet participation without being penalized by peers


### 2024-09-12

**jimmygchen** 00:11
I've done another round of interop testing with 4 clients. The network started forking after 706 slots and lost finalization after 1186.  I think the trigger might be insufficient resources on a single machine (slow proof computation), but it's good to see some clients able to recover. I haven't looked at the logs yet, but I've attached them on this page if anyone has time
https://hackmd.io/@jimmygchen/r1m3moJ60

**jimmygchen** 00:12
Yeah I think that makes sense.

**jimmygchen** 01:18
ignore this one, I'm going to try it again, kurtosis dump didn't capture full lighthouse logs 🤦‍♂️

**parithosh** 07:44
^ i can give it a shot against kubernetes, we wont see resource issues that easily then 🙂

**g11tech** 08:09
there is a bug i have just found in lodestar to in storing and fetching when storing <128 columns that i am hunting down (and hence will give incorrect results)

**g11tech** 08:10
could be the reason for lodestar forking off

**nashatyrev** 09:42
Could you please shortly explain what are the benefits of having `CUSTODY_REQUIREMENT < SAMPLES_PER_SLOT` now? 
From my perspective it doesn't affect the network traffic: a peer would still subscribe to `SAMPLES_PER_SLOT` subnets. It would just decrease storage requirements

**nishant0** 09:50
It will allow clients who can, the ability to sample for data columns rather than subscribe to them. ex: custody = 4 and samples = 16 , you wouldn't need to subscribe to 12 other subnets. Without peer sampling as in the spec right now, there is no difference with custody=16.  But peer sampling will be added back in the near future as an option from what I understand. 

Also primary reason to have custody requirement is for a stable backbone rather then to assert data availability of a block

**parithosh** 09:56
Not a resource limit issue 😄

network spontaneously combusts after like 11 epochs indeed
[attachment: image.png]

**parithosh** 09:57
this is on kubernetes, with a relatively low chance of any resource limits being hit (Atleast as defined in the kurtosis config here https://hackmd.io/@jimmygchen/r1m3moJ60)
[attachment: my-testnet--637d2693a36b4fe982cfb162de8d9c98.zip]

**nashatyrev** 10:06
But there are obvious downsides of this solution: weaker backbones, harder to find peers for sync. Do we really need to adopt this prior to future changes?

**nishant0** 10:08
Any future change will always involve us in reducing the number of subnets participated in. Ex: 16 -> 4 . This just allows us to do so without a hardfork

**nishant0** 10:09
The alternative is that if we want to finally run with peer sampling, we will need a hardfork to do it because you can't just drop down the number of custodied subnets without being penalized

**manunlp** 10:27
For missed blocks about Prysm full node, we have an issue I'm currently working on:
As soon as we have a fork, then the prysm full node will take a very long time to process incoming blocks.
It will always lag and so will be unable to propose blocks. (It does not happen with Prysm super nodes.)

**nashatyrev** 10:37
So does it makes sense until the future soft-fork make the  `custody_subnet_count >= SAMPLES_PER_SLOT`  the recommended (or obligatory) option for all clients?

**nishant0** 10:40
if you do this, you would need a hardfork to make `custody_subnet_count < SAMPLES_PER_SLOT`

**nishant0** 10:41
its not optional if older nodes start penalizing you and banning you for having a lower custody count

**g11tech** 10:43
fixed the bug, but i also see another issue prsym seems to be requesting columns not custodied
[attachment: image.png]

**manunlp** 10:59
Do you have an image/kurtosis config so I can reproduce locally?

**g11tech** 11:08
just to double verify: columns for nodeId `cdbee32dc3c50e9711d22be5565c7e44ff6108af663b2dc5abd2df573d2fa83f` should be `0,2,4,107`

**g11tech** 11:10
```yaml
participants:
# Supernodes
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity, --supernode]
# # Non supernodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity]
```

**g11tech** 11:10
running in non minimal settings

**g11tech** 11:12
i don't remember where we had the columns test in testsuite from where i picked initial testvector when subnets used to be 32 and not 128

**manunlp** 11:13
Thanks, will take a look.

**g11tech** 11:20
it seems to be from sampling requests: 
```
time="2024-09-12 10:53:09.90" level=debug msg="Sampled columns from peer with some errors" peerID=16Uiu2HAkwuNxYrkZJhUHzhuEd6kHrbcQAREQkd8z7EdkRU7bCh26 prefix=sync requestedColumns=[89] retrievedColumns=[] root=0x965b8f570b57dd10efb957fb7ea7d4e02f98b18e247d4a1899147f8517569054
```

**g11tech** 11:20
may be there is a mismatch on columns compute?

**g11tech** 11:21
<@199561711278227457> do we have a testcase for this (column compute)? i remember the old testcase when we have 32 subnets but that doesn't seem to be working as we now have 128 subnets so that value has changed

**parithosh** 11:22
you mean a spectest? i havent looked at that for peerdas, so unsure :/

**g11tech** 11:23
yes

**g11tech** 11:24
https://media.githubusercontent.com/media/ethereum/consensus-spec-tests/master/tests/mainnet/eip7594/networking/get_custody_columns/pyspec_tests/

**manunlp** 11:26
Yeah probably either Prysm or Lodestar is wrong. I'll check on my side.

**g11tech** 11:30
ok i seem to be passing this spec test: https://media.githubusercontent.com/media/ethereum/consensus-spec-tests/master/tests/mainnet/eip7594/networking/get_custody_columns/pyspec_tests/get_custody_columns__1/meta.yaml

**agnxsh** 11:41
i feel all clients should see to it that they pass all networking fixture tests by EF, because it is the only gateway for us to know which topics to subscribe to as a full node and what columns to custody.

**agnxsh** 11:42
ie all of this https://github.com/ethereum/consensus-spec-tests/tree/v1.5.0-alpha.5/tests/mainnet/eip7594/networking/get_custody_columns/pyspec_tests

**agnxsh** 11:45
> do we have a testcase for this (column compute)? i remember the old testcase when we have 32 subnets but that doesn't seem to be working as we now have 128 subnets so that value has changed
i think this should be fine? <@792822129019584562>

**g11tech** 11:46
yes

**agnxsh** 11:47
https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/das-core.md#get_custody_columns additionally can everyone please confirm that this `hash` should be sha256 and nothing else

**agnxsh** 11:47
because i tried using keccak once, and i still passed 5/9 test cases

**g11tech** 11:47
this is the uint256

**agnxsh** 11:47
yeah but the inner hash

**agnxsh** 11:47
ok yeah

**g11tech** 11:49
hash in above is sha256 only

**agnxsh** 11:49
okay

**nashatyrev** 12:33
Nope I didn't mean adding this requirement to spec and neither penalize for violation. Just agree between clients on defaulting `custody_subnet_count` to be at least `SAMPLES_PER_SLOT`

**jimmygchen** 13:08
That happened pretty quickly! will take a look at the logs, thanks!
My current test took 50 epochs before nodes started forking, again with the 6 blobs block - need some investigation, because even if computation takes too long and the block is orphaned, the node should be able to recover / re-org to the other chain

**parithosh** 13:34
Interestingly, it seems to be a function of resources 😄
I did another test with larger nodes and higherl limits (8cpu + 8gb ram per CL). It lasted till epoch 15 before crashing and burning. I can get you the logs for this run too if you like

**jtraglia** 13:42
Do full nodes only use a single core?

**agnxsh** 13:42
hey hey, can you add a super nimbus to the party? use `pdsync` branch 🙂

**agnxsh** 13:43
```
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=true
      - --sync-light-client=no
```

**agnxsh** 13:43
whenever it's good

**parithosh** 13:44
I added 
```
    cl_max_mem: 8192
    cl_max_cpu: 8000
```
to all of them, including full nodes 😄
so they should be using ~8cpu cores

**parithosh** 13:44
sure, can do 😄

**jtraglia** 13:49
Probably unrelated, but when investigating perf issues the other week, I had to completely reset kurtisis (kill/delete all containers) for it to properly set the core count. It was strange, I’ll forward you some messages from then.

**agnxsh** 13:50
this happens with me occassionally

**agnxsh** 13:50
i have to delete all volumes and containers

**agnxsh** 13:50
everything

**parithosh** 13:51
ah interesting, i can make an issue to look into this - also i'll try to validate that its indeed doing so on kubernetes (since we dont use it so often)

**nishant0** 13:51
do you mean just for devnet-2 ? Or in general

**fradamt** 14:09
One issue with doing this imo is that we would eventually not want to have every validator be subscribed to 1/8 of all subnets, but by making this the default behavior we won't actually be confident that the network works well with a weaker backbone

**fradamt** 14:10
Do you think there would be issues with 4 custody subnets only? After all, 1 out of 32 is the same ratio we use for attestation subnets. And additionally validator custody would mean that many nodes are subscribed to at least 8 and up to all subnets

**parithosh** 14:11
works! 😄


I'll leave it running, but would assume it breaks down after ~15-20 epochs like the previous ones
[attachment: image.png]

**agnxsh** 14:20
Let’s see

**parithosh** 14:43
yeah it broke 😄
but at epoch 6 this time.

**agnxsh** 15:16
Oops

**parithosh** 15:31
Logs in case you need it. But assuming the other logs from earlier would showcase the same root issue.
[attachment: my-testnet--01fdb140154e41639197b81acc381f2f.zip]

**agnxsh** 15:35
Okay

**agnxsh** 15:35
I’ll try to repro this once

**agnxsh** 15:35
Can you send the entire config?

**parithosh** 15:37
```
participants:
# Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --subscribe-all-data-column-subnets
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --p2p-subscribe-all-custody-subnets-enabled
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --subscribe-all-subnets=true
      - --sync-light-client=no
# Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_max_cpu: 8000
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
  genesis_delay: 300
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
```

**g11tech** 16:15
i don't see lodestar here 🤔

**parithosh** 16:35
didnt you say there was a bug in lodestar?

**g11tech** 16:56
yea it got resolved

**agnxsh** 17:49
I have simulated exactly this yesterday with 1 super and 1 full lodestar into the party and without teku, and I’ve seen no forks for atleast 25 epochs, need a closer look really at this point

**agnxsh** 17:49
That’s how long I ran it on my machine

**dmitriishmatko** 21:35
Teku passes

**dmitriishmatko** 21:49
Is there any way to get vcs tag of the image? it looks like an old Teku for me

**dmitriishmatko** 21:49
or full log, we log version at the very beginning

**dmitriishmatko** 21:54
or looks like I left some more traces of blobSidecars

**dmitriishmatko** 22:59
```
2024-09-12T09:15:03.151492918Z time="2024-09-12 09:15:03.15" level=debug msg="Received block" blockSlot=300 graffiti="6-geth-teku TKd08e832dGEe9467eec" prefix=sync proposerIndex=341 sinceSlotStartTime=148.529924ms validationTime=2.762084ms
```
ohh, I found a way, it's latest Teku, all good, we still have some blobSidecar traces, working to get rid of them

**jimmygchen** 23:55
do you see them getting allocated enough resources? without changing the defualt `cl_min_cpu`, they might still all get tightly scheduled


### 2024-09-13

**jimmygchen** 00:21
Is this right? I think I get a different result for this
> Custody Columns: 2, 80, 89, 118

**jimmygchen** 00:22
I think this is still up to date (`get_custody_columns` impl based on LH code)
https://jimmygchen.github.io/peerdas-custody/

**jimmygchen** 00:25
oh, neat. vcs tag in graffiti 🔥

**jimmygchen** 01:04
Yeah, just tested locally, it looks like Prysm, Lighthouse and Teku compute the same custody columns but getting different result for Lodestar

e.g.
- `16Uiu2HAm1BccBijM7c3e3evaMBMykSyQTvs6q7ReR9fEDVyNaUdZ`
- Lodestar computed columns: 97,85,24,126
- LH computed columns: 4, 36, 86, 110

**dmitriishmatko** 08:21
Btw we finally added parallelization in block production (proofs construction), should be less laggy with enough resources when image is built. 5x difference on my laptop

**parithosh** 08:37
got an image for me? 😄

**agnxsh** 08:37
so now you iterate through the blob sidecars from the blob bundle parallely? and construct every `CellsAndProofs` parallely right?

**g11tech** 08:54
but lodestar passes the spec tests htere: 

https://github.com/ethereum/consensus-spec-tests/tree/master/tests/mainnet/eip7594/networking/get_custody_columns/pyspec_tests

**g11tech** 08:58
can you guys confirm if you pass spec tests over there <@785811170387951616> <@466006586477772831> <@531934490826768418>

**g11tech** 09:03
yes seems like this doesn't match with spec tests

**agnxsh** 09:06
i am passing all 9 of them

**g11tech** 09:07
for e.g this test case: https://media.githubusercontent.com/media/ethereum/consensus-spec-tests/master/tests/mainnet/eip7594/networking/get_custody_columns/pyspec_tests/get_custody_columns__2/meta.yaml

node_id i think here is a uint 256, so when i serialize it into bytes it is: `4165a83667ad0af5ab115247424822e03c0f74114cd2a021e8066efbaa31dbb9` and the columns output using the hosted github utility differs with it

**g11tech** 09:07
does this match for you <@785811170387951616> ?

**agnxsh** 09:08
checking

**agnxsh** 09:10
will take some time i have to build all tests

**manunlp** 09:12
I pass all the tests. (Also, it seems we have only issues with lodestar. No issue with LH and Teku.)

**agnxsh** 09:13
this is alpha5 test vectors for Nimbus
[attachment: image.png]

**jimmygchen** 09:16
yeah we do, we run against `v1.5.0-alpha.5` as part of our CI

**g11tech** 09:16
but my manual checking of the testvector in your utility doesn't give same result

**jimmygchen** 09:19
sorry im afk - will check when im back

**g11tech** 09:19
[attachment: image.png]
[attachment: image.png]

**jimmygchen** 09:20
i used it to compare it against my devnet and it matches the results of the 3 other clients, but i'll check again when im back

**g11tech** 09:21
hmmm may be my node id => bytes conversion isn't correct

**agnxsh** 09:21
possibly

**g11tech** 09:23
ahh yes seems like when i convert it via hexing (b9db31aafb6e06e821a0d24c11740f3ce0224842475211abf50aad6736a86541) and not via ssz utility it matches <@466006586477772831>

**g11tech** 09:23
lemme figure out and fix this

**agnxsh** 09:25
can you give me the uint256 node id number once?

**agnxsh** 09:28
uint256(b9db31aafb6e06e821a0d24c11740f3ce0224842475211abf50aad6736a86541) = 84065159290331321853352677657753050104170032838956724170714636178275273565505 ok

**g11tech** 09:38
i was doing the conversion wrong all through, lemme fix and get back

**agnxsh** 09:38
ok

**agnxsh** 09:45
<@792822129019584562>
[attachment: image.png]

**agnxsh** 09:46
with nodeId 84065159290331321853352677657753050104170032838956724170714636178275273565505, and custody_subnet_count as 6

**agnxsh** 09:53
so yeah matches with LH as well
[attachment: image.png]

**g11tech** 10:01
yea, it was be/le issue in interpreting nodeId

**agnxsh** 10:02
ahhh

**g11tech** 10:02
i was interpretting it as le and it is be

**agnxsh** 10:02
happens, i struggled with this part while implementing i remember

**g11tech** 10:02
yea whats  a fork without some le/be mixup 😆

**dmitriishmatko** 10:05
Yeah

**agnxsh** 10:05
nice

**agnxsh** 10:06
i really feel none of our laptops are suitable for testing beyond epoch 25-30, with 1 super node and 1 full node each into the picture

**dmitriishmatko** 10:07
latest `ethpandaops/teku:nashatyrev-das` is good
we know some other bugs at the moment, looking for a way to fix

**parithosh** 10:09
https://tenor.com/view/that-is-so-weak-eric-cartman-south-park-s8e6-goobacks-gif-22282280

**parithosh** 10:09
(hides behind external kubernetes cluster)

**agnxsh** 10:10
i think a better approach to test would be to have any 2 supernodes and rest full node 1 client each (maybe)

**agnxsh** 10:10
at every turn

**parithosh** 10:14
Honestly if you guys think local machines are the bottleneck, I can figure out how to get around it. Either get you guys access to a k8s cluster or a really beefy server somewhere. It seems like a group of 5-10 devs need access, which isnt too hard and a lot of you work in different timezones anyway. Kurtosis already does segmentation by enclave, so you won't be overwriting each others work. 

Its clear that we'd have to optimize away that bottleneck in the future, but if its gets the ball rolling short term then its fixable with money. Happy to discuss it on the peerdas breakout call if this is a strong ask.

**agnxsh** 10:17
I think we can discuss this after 1 week more of bug fixing atleast, such that we are 100% sure whatever is happening is a CPU utilisation issue and not unforced incorrectness

**agnxsh** 10:18
But yeah the discussion can happen in the breakout definitely

**parithosh** 11:38
I've set min resource limits too now:
│     Limits:                                                                                                         
│       cpu:     8                                                                                                     
│       memory:  8192M                                                                                     
│     Requests:                                                                                                   
│       cpu:        3500m                                                                                      
│       memory:     7G

So min 3.5 cores and max 8 cores. Seems like the metric collection and labelling we use on the etherum-package needs some work, because i imported the node exporter graph and it didnt work at all. 

So i had to resort to kubectl commands to figure out whats going on. 

`kubectl top node` returns this:
```
NAME                       CPU(cores)   CPU%   MEMORY(bytes)   MEMORY%
chaos-ams3-default-rvlt6   117m         1%     6012Mi          43%
chaos-ams3-default-rvlta   204m         2%     5612Mi          40%
chaos-ams3-default-rvltt   469m         5%     6516Mi          47%
chaos-ams3-default-wunf7   239m         3%     2499Mi          18%
chaos-ams3-default-wunfc   136m         1%     3672Mi          26%
chaos-ams3-default-wunfm   302m         3%     3333Mi          24%
```

^ indicates there's enough spare resources to use

I've also attached an image that showcases the live usage, seems to me like it has enough resources to spike up to
[attachment: Screenshot_2024-09-13_at_13.36.18.png]


### 2024-09-17

**g11tech** 13:15
just curious, why is prysm sampling on the current ongoing slot

**g11tech** 13:17
columns have aparently not even been persisted by that time in the peer node
[attachment: image.png]

**g11tech** 13:18
slot started 1.3 second before : Sep-17 13:03:27.000[chain]         verbose: Clock slot slot=110

**g11tech** 13:20
[attachment: image.png]

**g11tech** 13:21
i also see 3 logs for sampling on the same slot, at the same time

**manunlp** 13:26
It's peer sampling. But it's deprecated on the next devnet, and it's replaced by subnet sampling in the latest spec.

**manunlp** 13:27
This PR (in review) does the change: https://github.com/prysmaticlabs/prysm/pull/14452

**manunlp** 13:28
And more precisely, this commit: https://github.com/prysmaticlabs/prysm/pull/14452/commits/560b1951edbcb7d3d328c3b9045eef22ba9dc2e3

**manunlp** 13:30
> i also see 3 logs for sampling on the same slot, at the same time
Yes, it's peer sampling from 3 different peers. Sampled columns are not the same.

**g11tech** 13:48
right, but it shouldn't happen on the current clock slot, atleast not in the first interval

**manunlp** 13:50
Why not? If you received a `columnByRoot` request for a block you already have, but for a column you did not yet receive, just hang and respond when (and if) you receive the corresponding column.

**manunlp** 13:52
>  but it shouldn't happen on the current clock slot
It depends if we are going to use tight fork choice or trailing for choice. For sure for tight fork choice, the sooner the better.

But anyway, this feature is going to be deactivated in Prysm as soon as this PR is merged.

**g11tech** 17:11
sampling is different from forchoice/block import, thats what we have discussed in past

**g11tech** 17:12
for block import, its same slot availability, which is you don't import block unless you have all you want to custody

**g11tech** 17:13
sampling is to sample your peers if they are maintaining custody and hence disconnect/downscore them, which should be trailing 1 slot behind in the least

**g11tech** 17:19
> but for a column you did not yet receive, just hang and respond when (and if) you receive the corresponding column. 
even if you made a request on the current slot, it could be for availing the missing datacolumn, so yes for the other peer it doesn't matter though.

but:

1. its a bad idea to hang and wait and could lead to DDOS, so its better to just respond what the peer has at that moment. not to mention a bit more complicated. It also allows the requesting node to go request someone else

2. the main issue is if prsym or the other peer are scoring the other peer on the basis of this request as the other peer might not have this data yet or even the block for that matter.

**g11tech** 17:25
although it would be nice if 3 seconds into the slot, if my peers can tell me or i can poll if they have a imported a fully available block (only of the current slot) by thn, may be have a new gossip blockimport message which a node spreads to its peer that it has imported the block, (doesn't need to be propagated further) so that anyone who wants to pull the block/custodied data can do so

**g11tech** 18:11
if there is such a message, it can also notify that i can serve all the columns (for e.g. if i am proposer) for this current slot, so my peers can just pull if they need and need not hop

**manunlp** 18:50
> sampling is different from forchoice/block import, thats what we have discussed in past
> ...
> sampling is to sample your peers if they are maintaining custody and hence disconnect/downscore them, which should be trailing 1 slot behind in the least

The comment in [is_data_available](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/fork-choice.md#modified-is_data_available) states:
> ...
> For the given block root, it returns all column sidecars **to sample**, or raises an exception if they are not available.
> ...

Here it is **to sample**, not **to custody**.

Also, the output of [is_data_available](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/fork-choice.md#modified-is_data_available) has to be `True` for [on_block](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/fork-choice.md#modified-on_block) to succeed.

==> A successful sampling is needed to import the block. The output of sampling is not only used to disconnect/downscore "bad" peers.

Or maybe using the word "sampling" you were *specifically* talking about "peer sampling"?

**manunlp** 19:05
But, even if "sampling" here specifically means "peer sampling", for the [tight fork choice](https://ethresear.ch/t/das-fork-choice/19578#tight-fork-choice-2), there is the following:

> In PeerDAS, this would mean that validators are required to perform peer sampling **immediately upon receiving a block, and cannot vote for it without completing it**

For trailing fork choice, I'm not sure if a fork choice rule were clearly defined.

**g11tech** 20:43
> For the given block root, it returns all column sidecars to sample, or raises an exception if they are not available.

i think it should mean custody and not sample

**g11tech** 20:44
i remember having this exact discussion on one of peerdas breakout calls to clarify between data availability and sampling

**g11tech** 20:51
> peer sampling immediately upon receiving a block, and cannot vote for it without completing it
all this is a mess we should talk and figure out in next call and get everything aligned

**g11tech** 20:57
all other clients also inferring this as sampling for is_data_available rather than custody?
<@466006586477772831> <@785811170387951616> <@425907307621122049> <@425567222635954178>

**manunlp** 21:12
Reposting here Francesco's message since it's clearly related: https://discord.com/channels/595666850260713488/1252403418941624532/1283491543642275894

**manunlp** 21:35
Current Prysm behavior for a **full node**:
1. Custodies **4** columns, obtained with `get_custody_columns(node_id, custody_subnet_count)`, with `custody_subnet_count = 4`.
2. In advertised ENR, `csc = 4`
3. In advertised Metadata, `custody_subnet_count=4`
4. Subscribed to **8** subnets. The columns corresponding to these subnets are obtained with `get_custody_columns(node_id, subnet_sampling_size)`, with `subnet_sampling_size = 8` (since `subnet_sampling_size = max(SAMPLES_PER_SLOT, custody_subnet_count)` and `SAMPLES_PER_SLOT = 8`)
5. For a block to be available, all the 8 columns computed in `4.` must be available.

**dmitriishmatko** 22:28
Teku:
1,2,3: same
4: subscribed to 4 subnets
5. for a block to be available 4 columns (same as custody) availability is only verified
have an issue to align it with the spec, not yet done


### 2024-09-18

**jimmygchen** 01:17
Yeah this is peer sampling. Both peer sampling and trailing fork choice are out of scope for now. 

Francesco clarified this term in a breakout call couple of weeks ago - sampling is the broad term for validating data and proof, and it covers both custody or peer sampling.

Originally we were doing custody + peer sampling, but we've moved to custody + subnet sampling since #3870 (https://github.com/ethereum/consensus-specs/pull/3870) and this is what we're targeting for peerdas-devnet-2.

**jimmygchen** 01:18
LH is the same as Teku, we're missing the changes from #3870 and working towards it.

**agnxsh** 03:56
Nimbus exactly the same

**g11tech** 08:39
From 3870:

> At each slot, a node advertising `custody_subnet_count` downloads a minimum of `subnet_sampling_size = max(SAMPLES_PER_SLOT, custody_subnet_count)` total subnets. The corresponding set of columns is selected by `get_custody_columns(node_id, subnet_sampling_size)`, so that in particular the subset of columns to custody is consistent with the output of `get_custody_columns(node_id, custody_subnet_count)`. Sampling is considered successful if the node manages to retrieve all selected columns.

but this doesn't imply peer sampling on the current slot, so if you get all the columns by gossip you will not do by root requests on peers right? (but if you don't by certain time threshold then ofcourse you will)

**manunlp** 08:48
Prysm does not do any peer sampling at all any more. Neither for the current slot, nor for any slot.

> (but if you don't by certain time threshold then ofcourse you will)

I guess it's [this part of the spec](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/das-core.md#column-gossip):
> Verifiable samples from their respective column are distributed on the assigned subnet. To custody a particular column, a node joins the respective gossipsub subnet. **If a node fails to get a column on the column subnet, a node can also utilize the Req/Resp protocol to query the missing column from other peers**.

**g11tech** 08:51
then i dont understand this log, so these columns prysm didn't had which it needed for availability?

**g11tech** 08:52
its almost requesting at the same time (1.3 sec into slot) at which time these were being persisted/imported by lodestar

**g11tech** 08:52
so what is the time threshold you wait for before doing byroot requests?

**manunlp** 08:53
I answered just after, here: https://discord.com/channels/595666850260713488/1252403418941624532/1285592832396103754

The version of prysm you use DO peer sampling.
The new version of Prysm (with PR linked just after this message) does not do peer sampling any more. (Peer sampling is fully replaced by subnet sampling.)

**g11tech** 08:53
ahhh ok, i didn't understand that response fully

**g11tech** 08:54
what is the threshold you are using?

**g11tech** 08:54
lodestar I have set to pull columns by root from peers after 2.5 sec into slot

**manunlp** 08:58
I do not actually (at the moment.) The latest version of prysm (the one which uses subnet sampling only) expects to receive data columns only via gossip.
If not receive via gossip, then the data columns is considered unavailable.

For the case "within a slot, if a column is not received fast enough via gossip, then take a chance with Req/Resp", we talked a little bit about it [here](https://discord.com/channels/595666850260713488/1252403418941624532/1283211975220002830).

I'm not sure if any client does implement this currently.

I plan to implement it but I don't know exactly how long into the slot I should wait to sent the `by root` request if a column is not received via gossip.
2000ms? 2500 ms? 3000 ms?

**g11tech** 09:01
well in lodestar blobs we already start doing the pull and similarly for columns , 2.5 sec into slot

**manunlp** 09:03
Out of curiosity, do you have some metrics about that?
I would be interested by the likelihood of success when retrieving a column (or blob in your case) with a byRoot request when not received (after 2500 ms into slot in your case) via gossip.

How often do you need to activate the req/resp rescue plan?
When you do, how often this rescue plan works?

**jimmygchen** 09:04
We have a branch for subnet sampling under review. I'll run some test tmr and should be ready to interop test with Prysm

**g11tech** 09:05
to be honest, subnet sampling of 8 or greater could simply translate to custody of max(subnet sample, custody)

there is no point having them as independent variables because the main issue of having the datacolumns is to push the blob count without pushing the bandwidth, transient data storage is not so much of the worry actually imo with TBs of cheap nvme storage available these days

**g11tech** 09:05
i think we should have metrics on this, will check and revert

**parithosh** 09:07
pls use standard metrics: https://github.com/KatyaRyazantseva/beacon-metrics/blob/master/metrics.md#peerdas-metrics

**g11tech** 09:07
what i know for sure is our head accuracy count increased by atleast 1% because of this (thats why we added it in deneb)

**g11tech** 09:08
<@931591385545584640> please add these

**manunlp** 09:08
ok so that's worth to implement!

**agnxsh** 09:11
Subnet sampling for Nimbus is ready as well, can interop test as soon as your images are updated

**manunlp** 09:14
Do you have an image I can test?

**g11tech** 09:15
i will also update lodestar for the subnet sampling, although one should just update min custody to 8 imo since in multi client we are seeing clients forking away (and not always by client forks)

**g11tech** 09:17
my reasoning and analysis for the forks is that clients end up having different views of availability leading to forks and they don't resolve because they are not able to pull unavailable data despite supernodes being there

**agnxsh** 09:17
i do 4 seconds into slot

**agnxsh** 09:18
But in general i think the wait time should vary based on super and full node

**g11tech** 09:18
that is late because your attestation would be on incorrect head

**agnxsh** 09:18
Ok let me check

**g11tech** 09:19
although we have timing games in mainnet with the likes of 'kiln' and others releasing blocks so late 3.5 sec into slot

**agnxsh** 09:19
Few more checks then I’ll be triggering the image build

**agnxsh** 09:20
Do you have an image ready?

**manunlp** 09:21
I just merged the PR doing this into our `peerDAS` branch a few seconds ago 😉
I'm waiting for it to appear in `ethpandaops/prysm-beacon-chain`.

**manunlp** 09:22
I

**manunlp** 09:22
I'll let you know when ready

**agnxsh** 09:22
<@199561711278227457> can you manually trigger?

**parithosh** 09:23
^ just did: https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/10919324376

**agnxsh** 09:23
thanks

**manunlp** 09:36
<@785811170387951616> , this is the config for Prysm only testing with the Prysm image doing subnet sampling only.
(I tested if for ~10 hours in a raw without issue.)

```yaml
participants:
  # Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    count: 2
    cl_max_mem: 4096
    cl_extra_params: 
      - --subscribe-all-subnets
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1

  # Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    count: 3
    cl_max_mem: 4096
    cl_extra_params: 
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1

network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"

snooper_enabled: true
global_log_level: debug

additional_services:
  - dora
  - prometheus_grafana
  - goomy_blob

dora_params:
  image: ethpandaops/dora:peerdas-as-deneb

ethereum_metrics_exporter_enabled: true
```

**agnxsh** 09:37
Thanks

**agnxsh** 10:46
need some more time, found an issue rn 🙂

**agnxsh** 11:06
I think I would go for a 10 hour-ish all nimbus test as well, to iron out

**manunlp** 12:38
Maybe it can help, but I modified (I added a hidden flag actually) one of my BN for it to ignore all incoming data columns every `<n>` slots (I configured `n=15`). This way, depending when is the next proposing slot for this BN, it creates some re-orgs. ==> I was able to very quickly detect some bugs with this tool.

**agnxsh** 12:43
question <@531934490826768418> , when you construct valid custody peer set, do you pass max(SAMPLES_PER_SLOT, fetchCustodyColumn) in get custody columns or just fetchCustodyColumn (custody column of the peer)?

**agnxsh** 12:44
also does subnet sampling version of prysm even call data column by root?

**agnxsh** 12:44
> For the case "within a slot, if a column is not received fast enough via gossip, then take a chance with Req/Resp", we talked a little bit about it here.

**agnxsh** 12:44
something you mentioned

**agnxsh** 12:45
for the current slot

**manunlp** 12:50
> question @Manu , when you construct valid custody peer set, do you pass max(SAMPLES_PER_SLOT, fetchCustodyColumn) in get custody columns or just fetchCustodyColumn (custody column of the peer)?
Not really sure to understand the question, but a Prysm full node is subscribed to `get_custody_columns(node_id, subnet_sampling_size) = 8` subnets. When looking for peers, the node will try to find peers subscribed (among other) to these 8 subnets.

Maybe this can help too: https://discord.com/channels/595666850260713488/1252403418941624532/1285715762681741353

> also does subnet sampling version of prysm even call data column by root?
Not for the current slot. (Not at the moment, but I plan to implement it). However, we do some data column by root requests if we are out of the main fork and we want to rejoin it. In this case, missing data columns are retrieved with data column by root requests.

**agnxsh** 12:51
> Not really sure to understand the question, but a Prysm full node is subscribed to get_custody_columns(node_id, subnet_sampling_size) = 8 subnets. When looking for peers, the node will try to find peers subscribed (among other) to these 8 subnets.
got it, clear

**agnxsh** 12:55
> However, we do some data column by root requests if we are out of the main fork and we want to rejoin it. In this case, missing data columns are retrieved with data column by root requests.
understood

**barnabasbusa** 14:05
Based on the issue of resource capping we have decided to change the default behaviour of the ethereum package such that resources wouldn't be limited by default, unless the values are set. This will enable all containers to use as much resources as they want. PR is still WIP should be merged by EOW

**barnabasbusa** 14:05
cc: <@476250636548308992>

**barnabasbusa** 14:31
have you been able to test prysm with any other clients? I can't seem to find any working pairs unfortunately

**agnxsh** 14:42
I’m running the all nimbus devnet, and looks like I found the bug, so maybe it’ll be ready by tomorrow

**agnxsh** 14:43
Planning to run it like 50-60 epochs atleast

**manunlp** 14:44
Could you please share your kurtusis configuration?

With the following kurtosis configuration:
```yaml
participants:
  # Super nodes
  # -----------
  # Prysm
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    cl_max_mem: 4096
    cl_extra_params: 
      - --subscribe-all-subnets
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1
      - --log-format=json
    vc_extra_params: 
      - --log-format=json
  
  # Teku
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das-60679f2
    cl_extra_params: 
      - --p2p-subscribe-all-subnets-enabled
      - --p2p-subscribe-all-custody-subnets-enabled

  # Full nodes
  # ----------
  # Prysm - Normal
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    cl_max_mem: 4096
    cl_extra_params: 
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1
      - --log-format=json
    vc_extra_params: 
      - --log-format=json

  # Prysm - Withholding 64 columns when proposing
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    cl_max_mem: 4096
    cl_extra_params: 
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
      - --log-format=json
    vc_extra_params: 
      - --log-format=json

  # Teku
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das-60679f2
    count: 2

network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"

snooper_enabled: true
global_log_level: debug

additional_services:
  - dora
  # - prometheus_grafana
  - goomy_blob

dora_params:
  image: ethpandaops/dora:peerdas-as-deneb

ethereum_metrics_exporter_enabled: true
```

the chain is progressing:
[attachment: image.png]

**manunlp** 14:45
[attachment: image.png]

**barnabasbusa** 14:46
does it get past the 12 epoch barrier too?

**manunlp** 14:47
>  I can't seem to find any working pairs unfortunately
You mean it losts peers after epoch 12, or it does not find peers from start?

(I did not test this config for 12 epochs. I can do it right now.)

**manunlp** 14:56
(I edited my message with the kurtosis config containing the latest version of teku.)

**manunlp** 16:30
I have some issues with Teku x Prysm after a few epochs.
Teku did not receive all the data columns (or prysm did not send all data columns). Don't know why exactly.

<@425907307621122049> , in this log:
```
2024-09-18 15:54:12.557 INFO  - Collected DataColumnSidecar[block be7b4...
```

Can you explain the meaning of the different fields?

I get that: https://gist.github.com/nalepae/aca365ae62efdb61f2f8427b45c9a34b
Particularly, columns from 0 to 59 differ from columns from 64 to 127.
(And also, some columns are missing between 0 to 69)

**dmitriishmatko** 17:38
It should differ, 64-127 are extension, calculated, 0-63 is generated blob, filled mostly with 0s
yeah looks like we have not received it via gossip and retrieving via req/resp is currently broken. I'd suggest don't spend your time, we will have better version in a few days. By the end of the week.

**dmitriishmatko** 17:40
we print 1st cell, slice (0,7)
and it's labeled btw `, 1st cell 00000000000000`

**dmitriishmatko** 18:02
not hash, yeah

**manunlp** 18:09
I will still check that Prysm (and more particularly the `gossipsub` library) we internaly use is not responsible not to transmit some of the data columns.
Out of curiosity, what are the meaning of the `empty` fields there is sometimes?

```
, index 51, 1st cell 00000000000000, commitments 3, proofs 3],[empty],DataColumnSidecar[block be7b48..96e4 (104)
, index 53, 1st cell 00000000000000, commitments 3, proofs 3],[empty],[empty],DataColumnSidecar[block be7b48..96e4 (104)
, index 56, 1st cell 00000000000000, commitments 3, proofs 3],DataColumnSidecar[block be7b48..96e4 (104)
```

**dmitriishmatko** 18:10
it means 52, 54,55 were missed

**dmitriishmatko** 18:10
we will change this logging to be more clear

**dmitriishmatko** 18:12
looking at randomness of gaps, I have a feeling that it could be due to lack of resources on one of the sides

**manunlp** 18:18
> it means 52, 54,55 were missed
Got it thanks. So if I understand well:
-  1 `[empty]` on column `51` means column `52` is missed
- 2 `[empty]`s on column `53` means columns `54` and `55` are missed.

> I have a feeling that it could be due to lack of resources on one of the sides
My intuition is our gossipsub library is silently stopping sending columns to teku because, for some reason, the gossip score of the teku peer is too low.
 (I have to confirm by activating the trace logs of the gossipsub library that floods 1 million messages/sec...)

Also, to add more context, for this precise block:
- A prysm full node published the block, but withheld on purpose columns 0 to 63
- A prysm super node then reconstructed (at 3 seconds into the slot) all the missing 0 to 63 columns and reseeded them to the network. The majority of them was received by the teku node, but some... not.

**dmitriishmatko** 18:19
so it's just ordered list of all collected columns where required but not collected are replaced with [empty]

**dmitriishmatko** 18:22
so we have 0 gaps for those columns that were distributed in time and a lot of gaps in delayed distribution, so probably timeout before we received part of it

**manunlp** 18:23
When is your cutoff into the slot regarding declaring data columns not available?

**dmitriishmatko** 18:24
5 seconds

**dmitriishmatko** 18:25
gossip only, no req/resp in current build (in process of fixing)

**manunlp** 18:27
That's 2 seconds after the start of the re-seeding. That's not normal.
(I reconstruct the matrix as soon as I have 64 columns, but I reseed columns not received via gossip at 3 seconds into the slot.)


### 2024-09-19

**jimmygchen** 00:32
I 've tested Lighthouse for 12 hours and it looks pretty good too (ran into a non peerdas related issue that brought one of the nodes down, but the rest are fine). Just waiting for the PR to get merged.

**barnabasbusa** 07:38
12h lh only?

**jimmygchen** 07:42
yep that's right, haven't got a chance to try interop yet

**manunlp** 07:49
What kurtosis config did you use? Would like to reproduce.

**barnabasbusa** 07:49
```yaml
participants:
# Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
    cl_extra_params:
      - --subscribe-all-data-column-subnets
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
    cl_extra_params:
      - --p2p-subscribe-all-custody-subnets-enabled
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --subscribe-all-subnets=true
      - --sync-light-client=no
# Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
  genesis_delay: 300
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
goomy_blob_params:
  goomy_blob_args: [
    combined,
    --sidecars 1,
    --throughput 1,
    --max-pending 3,
  ]
```

**manunlp** 08:28
"Works on my machine"

I had to replace:
```yaml
    cl_max_mem: 8192
    cl_min_mem: 7000
    cl_max_cpu: 8000
    cl_min_cpu: 3500
```

by
```
    cl_max_mem: 4096
```

==> Do you have some logs to share?

**barnabasbusa** 08:28
Please run it post 12 epochs

**barnabasbusa** 08:28
first few epochs also work for me just fine

**barnabasbusa** 08:28
I'm running it too now (currently at the end of epoch 3)

**manunlp** 08:32
Will do. Why 12 especially? Is there something special at epoch 12?

**agnxsh** 08:33
+1 same question

**agnxsh** 08:35
<@531934490826768418> earlier i ran a prysm nimbus devnet with the config you provided yesterday, the network forked out at epoch 3, the nimbus bug was there were instances, where it was getting custody columns not for SAMPLES PER SLOT number of subnets, but just custody requirement. will interop once today and report back

**agnxsh** 08:36
do you see any forks?

**barnabasbusa** 08:39
<@199561711278227457>'s magic number lol

**barnabasbusa** 08:39
he said that he started having issues from epoch 10 to 12

**manunlp** 08:44
Sometimes it used to be working for 30 epochs and then it started to fork.

I think we need a way to really stress test the network. Prysm has the ` --data-columns-withhold-count` flag for that.
I also added a (not yet merged) flag that force ignoring incoming data columns from time to time, creating a fork on purpose.
The idea is to, very early, create forks and see how the network recovers (or not).

Currently, we are kind of waiting that a event creates a trouble on the network, creates a fork and then can't recover. This event can happen after 3 epochs, 12, 30 or 300.

If we could create fork on purpose, I think we would have a much higher degree of confidence, and debugging would be much faster as well.

**parithosh** 08:49
Yeah 10-12 was just the earliest I saw it breaking on our hardware 🙂

**agnxsh** 08:51
do you see forks?

**manunlp** 08:52
I see forks

**agnxsh** 08:52
oops

**manunlp** 08:52
But that expected

**barnabasbusa** 08:52
[attachment: Screenshot_2024-09-19_at_10.52.21.png]

**barnabasbusa** 08:52
Same just started to fork

**agnxsh** 08:52
why

**barnabasbusa** 08:53
[attachment: Screenshot_2024-09-19_at_10.52.58.png]

**barnabasbusa** 08:53
looks like forked by lh sup and nim sup

**manunlp** 08:53
On my side, I have that:

<@425907307621122049> tell me if I'm wrong, but currently, if Teku forks, it cannot recover right?
[attachment: image.png]

**barnabasbusa** 08:54
some debug logs from nimbus: `DBG 2024-09-19 08:53:37.863+00:00 Could not get ENR from peer, trying to fetch csc from metadata topics="networking" peer_id=16U*NRLShU`

**barnabasbusa** 08:54
someone still have metadata csc issue ?

**agnxsh** 08:54
checking

**manunlp** 08:54
Who is `16U*NRLShU` ?

**agnxsh** 08:54
but it should not be a problem, it would get from metadata

**agnxsh** 08:54
but yeah something to fix

**manunlp** 08:55
Because you don't have ENR for an inbound peer, Prysm does the contrary: First try to retrieve the csc from metadata. If not available, try from ENR. If not available, fallback to the default value.

**agnxsh** 08:56
do you see logs like `LookupCscFromPeer: csc value`

**agnxsh** 08:56
if you see it's just okay to not get the csc value from enr

**agnxsh** 08:57
yeah can change the if else sequence then

**agnxsh** 08:58
<@531934490826768418> when you reconstruct and broadcast, you send it over all subnets?

**agnxsh** 08:59
like 1 column per subnet? like how proposed data columns are flooded?

**barnabasbusa** 08:59
prysm standard node

**agnxsh** 08:59
okay

**barnabasbusa** 09:00
sorry no

**agnxsh** 09:00
ok that is strange, looking into it

**manunlp** 09:00
Did prysm connect to nimbus or nimbus connected to prysm?
If prysm connected to nimbus (so prysm is an inbound peer for nimbus), then it's normal.

**barnabasbusa** 09:00
prysm is an inbound peer of nimbus indeed.

**agnxsh** 09:01
but if you don't see this, it probably could not get csc from metadata as well

**manunlp** 09:01
OK, so nimbus cannot know prysm ENR. That the whole reason we added csc in metadata.

**agnxsh** 09:02
ok i can try and search metadata first then

**manunlp** 09:02
yeah I don't see a good reason not to do this way.

**agnxsh** 09:02
agree, will push a fix

**manunlp** 09:05
In general, if you run a devnet and you want to share the result, please use:
```
kurtosis enclave dump <enclave-name>
```

and send the output file. It will contain everything needed to debug.

**barnabasbusa** 09:05
<@425907307621122049> small FR: can we get enrs on api for peers ? https://ethereum.github.io/beacon-APIs/#/Node/getPeers this is the schema

**jimmygchen** 09:51
Do you still have the debug logs for lighthouse?

**barnabasbusa** 09:54
[attachment: lh-sup.log]

**agnxsh** 10:27
do you have the nimbus one?

**barnabasbusa** 10:30
[attachment: nim-std.log]

**barnabasbusa** 10:30
since then prysm seem to have forked away too around slot 700

**agnxsh** 10:32
ok

**agnxsh** 10:33
fixed <@412614104222531604> <@531934490826768418>
[attachment: image.png]

**agnxsh** 10:34
testing interop

**agnxsh** 10:34
just started
[attachment: image.png]

**agnxsh** 10:41
oh no
[attachment: image.png]

**agnxsh** 10:42
ahh let's see

**barnabasbusa** 10:42
https://tenor.com/view/forky-toy-story-walk-toy-trip-gif-16053844

**agnxsh** 10:43
let's see what went wrong, i'll probably try a bigger interop, once the other clients are ready

**manunlp** 10:53
You can send me the dump, so I can investiguate on my side as well (With a dora screenshot of the start of the fork)

**agnxsh** 10:56
Oh I have to repro, sending you in some time

**parithosh** 11:03
The eventual momento we provide to peerDAS devs should be a framed fork ❤️

**barnabasbusa** 12:00
<@425907307621122049> <@425567222635954178> latest das branch seems to have an issue compiling

**agnxsh** 12:29
<@531934490826768418> all the details
[attachment: image.png]
[attachment: prysm-super.txt]
[attachment: prysm-full.txt]
[attachment: image.png]

**manunlp** 12:30
Kurtosis config?

**agnxsh** 12:30
1 min

**agnxsh** 12:31
```
participants:
# Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    count: 2
    cl_max_mem: 4096
    cl_extra_params: 
      - --subscribe-all-subnets
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=true
      - --sync-light-client=no
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=true
      - --sync-light-client=no
# Full nodes
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=false
      - --sync-light-client=no
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=false
      - --sync-light-client=no
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params: 
      - --subscribe-all-subnets=false
      - --sync-light-client=no
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-4a731d8
    vc_image: gcr.io/prysmaticlabs/prysm/validator:stable
    count: 3
    cl_max_mem: 4096
    cl_extra_params: 
      - --p2p-max-peers=4
      - --minimum-peers-per-subnet=1
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
```

forgot using `count` for nimbus, but it works

**agnxsh** 12:35
shutting it...

**agnxsh** 12:36
```
goomy_blob_params:
  goomy_blob_args: [
    combined,
    --sidecars 1,
    --throughput 1,
    --max-pending 3,
  ]
```
what is this doing <@412614104222531604>

**barnabasbusa** 12:36
limiting the number of blobs to just one per slot

**agnxsh** 12:36
oh

**agnxsh** 12:36
ok

**manunlp** 12:38
In your kurtosis configuration, there is 2 prysm super nodes and 3 prysm full nodes.
To which one of them `prysm-super.txt` and `prysm-full.txt` correspond? Could you send me a kurtosis dump plz?

**manunlp** 12:38
I'm specially interested in the logs from `02-geth-prysm` and `10-geth-prysm`.

**agnxsh** 12:39
okay hold on

**manunlp** 12:39
I want to know why at slot 28, `02-geth-prysm` did not build on top of slot 27 (`10-geth-prysm`)

**agnxsh** 12:39
okay

**hangleang.eth** 12:42
I got these following error when try interop with prysm <> grandine even though there is no blobs in this slot:
```
[cl-1-prysm-geth] time="2024-09-19 12:27:13.54" level=debug msg="Sidecar inclusion proof verification failed" blockRoot=0xd5d9d9 colIdx=2 error="no items provided to generate Merkle trie" kzgCommitmentCount=0 parentRoot=0x529fa2 prefix=verification propIdx=90 slot=2
[cl-1-prysm-geth] time="2024-09-19 12:27:13.54" level=debug msg="Gossip message was rejected" agent="Grandine/0.4.1-94f608d/x86_64-linux" error="data column failed verification
[cl-1-prysm-geth] sidecar inclusion proof verification failed" gossipScore=2.6986301511419217 multiaddress="/ip4/172.16.0.15/tcp/59406" peerID=16Uiu2HAm32AHNbB8A4itdD6FXgZ4NWA8U4m3GuSESkSe1DBmwG6L prefix=sync topic="/eth2/edf8b306/data_column_sidecar_2/ssz_snappy"
[cl-1-prysm-geth] time="2024-09-19 12:27:13.54" level=debug msg="Sidecar inclusion proof verification failed" blockRoot=0xd5d9d9 colIdx=0 error="no items provided to generate Merkle trie" kzgCommitmentCount=0 parentRoot=0x529fa2 prefix=verification propIdx=90 slot=2
[cl-1-prysm-geth] time="2024-09-19 12:27:13.54" level=debug msg="Gossip message was rejected" agent="Grandine/0.4.1-94f608d/x86_64-linux" error="data column failed verification
[cl-1-prysm-geth] sidecar inclusion proof verification failed" gossipScore=2.6986301511419217 multiaddress="/ip4/172.16.0.15/tcp/59406" peerID=16Uiu2HAm32AHNbB8A4itdD6FXgZ4NWA8U4m3GuSESkSe1DBmwG6L prefix=sync topic="/eth2/edf8b306/data_column_sidecar_0/ssz_snappy"
...many_more
```

does this get down score for this one?

**agnxsh** 12:43
`02-geth-prysm`
[attachment: 02-prysm-geth.log]

**agnxsh** 12:44
`10-geth-prysm` <@531934490826768418> here
[attachment: 10-geth-prysm.log]

**agnxsh** 12:44
this is prysm log or grandine log?

**agnxsh** 12:45
oops

**agnxsh** 12:45
prysm

**agnxsh** 12:45
inclusion proof depth might be incorrect?

**hangleang.eth** 12:45
this debug log is from prysm

**agnxsh** 12:45
yeah forgot to notice 😦

**manunlp** 12:46
Yeah prysm will downscore the grandine peer in this case.
But the real issue is why prysm is printing this message while there is no blob?
==> Can you share me a kurtosis config + grandine image so I can reproduce?
That's really strange

**agnxsh** 12:46
exactly

**hangleang.eth** 12:47
for grandine, I used my local image:
```
participants:
  # Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    vc_image: ethpandaops/prysm-validator:peerDAS
    cl_max_mem: 4096
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
  #- cl_type: lighthouse
  #  cl_image: ethpandaops/lighthouse:unstable
  #  cl_extra_params:
  #    - --subscribe-all-data-column-subnets
  #- cl_type: teku
  #  cl_image: ethpandaops/teku:nashatyrev-das
  #  cl_max_mem: 8192
  #  cl_extra_params:
  #    - --p2p-subscribe-all-custody-subnets-enabled
  - cl_type: grandine
    cl_image: grandine:local
    cl_extra_params:
      - --subscribe-all-data-column-subnets
  # Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    vc_image: ethpandaops/prysm-validator:peerDAS
    cl_max_mem: 4096
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
  #- cl_type: lighthouse
  #  cl_image: ethpandaops/lighthouse:unstable
  #- cl_type: teku
  #  cl_image: ethpandaops/teku:nashatyrev-das
  - cl_type: grandine
    cl_image: grandine:local
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: false
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
# - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
# ethereum_metrics_exporter_enabled: true
```

**manunlp** 12:48
Can I download it somewhere?

**agnxsh** 12:48
<@199561711278227457> ?

**hangleang.eth** 12:48
I will try to publish it for test

**parithosh** 12:49
if you have a grandine branch i can trigger the builder

**manunlp** 12:49
Can you please use a non prehistoric prysm image ;)?

**manunlp** 12:50
Like the one in the pinned message

**agnxsh** 12:50
this is the one you gave yesterday

**manunlp** 12:50
wait, I'll double check:P

**agnxsh** 12:50
this?

**agnxsh** 12:51
i used this :)))

**manunlp** 12:51
Sorry, the image in the pinned image is the prehistoric one

**agnxsh** 12:51
oooops

**agnxsh** 12:51
which one is non-prehistoric?

**agnxsh** 12:52
just `peerDAS`

**agnxsh** 12:52
?

**agnxsh** 12:52
latest?

**hangleang.eth** 12:52
my pr just merged to this branch, but there is a known issue on `negotiation timeout`:
https://github.com/grandinetech/grandine/tree/das

this is my current debugging branch: https://github.com/hangleang/grandine/tree/fix/negotiation-timeout

**manunlp** 12:53
You did perfectly sorry, both `:peerDAS` and `:peerDAS-4a731...` (the one you used) are fine.

**agnxsh** 12:53
i hope that does not crash the docker container(s) or spike cpu util ;))))

**agnxsh** 12:53
oh ok

**parithosh** 12:55
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/workflows/build-push-grandine.yml

**agnxsh** 12:56
`error="no items provided to generate Merkle trie"`, it might be so that grandine _may_ not be correctly extracting data columns from blob bundles while block proposal

**agnxsh** 12:56
you can add some logging there to cross-check 🙂

**hangleang.eth** 12:57
AFAIK, it spike on network overload, it is a known issue due to duplicate pubsub messages. the cpu and memory usage is okay, no worries

**agnxsh** 12:58
awesome!

**manunlp** 12:59
Yes, but if there is no blob at all?

**agnxsh** 13:00
his config says he has goomy blob ON

**agnxsh** 13:00
possible tho

**hangleang.eth** 13:02
this log is from slot 2

**manunlp** 13:02
No blob in this slot according to <@498331483732312075> : https://discord.com/channels/595666850260713488/1252403418941624532/1286306545683927140

**hangleang.eth** 13:02
blobs is activated at later slot

**agnxsh** 13:02
right right sorry

**manunlp** 13:08
At slot 27 (producer `10-geth-prysm`), `02-geth-prysm` did not receive all the columns (and not enough columns to reconstruct the missing ones.)
==> It `02-geth-prysm` considers this block as unavailable.

Also, after it should rejoin the main fork, it does not.

So 2 Prysm issues in total.

**manunlp** 13:09
I really think I have an issue with our gossipsub library

**hangleang.eth** 13:09
<@531934490826768418> here is the amd image published: https://hub.docker.com/repository/docker/hangleang/grandine/tags

**manunlp** 13:09
Thanks, will first focus on the issue with nimbus, with work on yours after.

**agnxsh** 13:09
thanks alot for the investigation, i'll see as well if there's any issue from our side

**hangleang.eth** 13:10
sure, I will also debug on my side

**manunlp** 13:10
well, for sure here there is at least a prysm X prysm issue. (A prysm node produced a block, and other Prysm node did not receive all the columns.)

**agnxsh** 13:10
in that sense, yeah, agree

**hangleang.eth** 13:21
it's happen to me as well

**dmitriishmatko** 13:30
We have suddenly found it's totally broken, sir
Will take some time to fix

**dmitriishmatko** 13:31
but it's the funniest picture I've ever seen
[attachment: 2024-09-19_15.31.35.jpg]

**barnabasbusa** 13:33
<@808969530608451584> we might need to extend the fork view just for peerdas 😂

**pk910** 13:34
ufff,  wtf are you doing here? 😄
it's not the goal to have as many forks as possible 🤣

**manunlp** 13:35
[attachment: image.png]

**hangleang.eth** 13:37
I was able to do that wonderful block tree view before, lol

**hangleang.eth** 13:37
[attachment: 2024-08-29-115643_screenshot.png]

**agnxsh** 13:38
is this Paris' metro line view? XD

**agnxsh** 13:39
interesting i can see `Champ de Mars - Tour Eiffel` xD

**barnabasbusa** 13:47
Paris or Pari's ?

**agnxsh** 13:50
Lol

**dmitriishmatko** 17:33
Should be fixed, sir

**dmitriishmatko** 21:42
yeah that version was not able to recover
current updated version should be able to recover, pull updated, same image

**dmitriishmatko** 21:54
We have TODO there as old as Teku. I will check how difficult is it

**barnabasbusa** 21:56
how would teku know what csc value your peer has if you don’t store the enr?

**dmitriishmatko** 22:00
From metadata message

**dmitriishmatko** 22:00
we don't know enr for incoming connections but we know it for outgoing, let me check if I could extract it

**0xtylerholmes_** 23:01
Hey I can work on a unit test in our testing infrastructure for this. Can you DM me?


### 2024-09-20

**hangleang.eth** 09:32
Could you please trigger on the fix branch please? I just fix node_identity rpc to correspond to the spec

**parithosh** 10:10
cc <@412614104222531604>

**barnabasbusa** 10:13
what branch?

**barnabasbusa** 10:14
I have an automatic build for `hangleang-feature-das` and upstream `das` branch (triggered every hour 45.

**barnabasbusa** 10:14
triggering one extra build for these branches.

**hangleang.eth** 10:15
this branch please: https://github.com/hangleang/grandine/tree/fix/negotiation-timeout

**barnabasbusa** 10:26
building

**manunlp** 12:30
<@425907307621122049> I ran a devnet with LH,Teku,Prysm and Nimbus.
At slot slot 80, `3-geth-teku` decided to build on top on slot 71. It seems something bad happen for `3-geth-teku` at slot 72. (It does not import the block produced by `1-geth-prysm`).

==> Reading the log, could you tell me what's wrong? Did `3-geth-teku` received/imported correctly all the columns?
It seems other nodes have no issue, including `2-geth-lighthouse`, which, if I'm not wrong, received all the columns as well.

(After, `3-geth-teku` never rejoins the main fork, but that's the already known Teku issue.)

https://drive.google.com/drive/folders/1j-BnO5fapMB1M8vaKrEpRCyrrr809lzp
[attachment: image.png]

**dmitriishmatko** 12:35
it's an old version, update please

**dmitriishmatko** 12:35
you run old teku without all fixes

**dmitriishmatko** 12:36
it was a broken version

**manunlp** 12:38
Isn't `ethpandaops/teku:nashatyrev-das` the latest one?

**manunlp** 12:39
(Not sure my docker always pulls however)

**dmitriishmatko** 12:39
[attachment: image.png]

**dmitriishmatko** 12:39
on your picture 60679...

**barnabasbusa** 12:58
you can force always pull with kurtosis

**barnabasbusa** 12:58
with `--image-download always` flag

**agnxsh** 13:40
does anybody have any block production and publish benches/timings? or atleast time to `get_data_column_sidecars`? <@531934490826768418> <@466006586477772831> <@425907307621122049> ?

**agnxsh** 13:40
while block production

**agnxsh** 13:41
need to investigate on how beneficial would that parallel loop on blobs be for Nimbus

**agnxsh** 13:43
did you record the numbers anywhere?

**agnxsh** 13:44
or a rough estimate

**sibkatya** 13:55
Hey guys, we already have the first comments about metrics naming, feel free to comment the metrics specs or attach your metrics issues to be done. Any feedback is appreciated. <@199561711278227457> <@412614104222531604>  please take a look on prefix suggestions
https://github.com/ethereum/beacon-metrics/pull/13
Readable version is here:
https://github.com/KatyaRyazantseva/beacon-metrics/blob/master/metrics.md#peerdas-metrics

**sibkatya** 14:27
A good approach is to separate the name of a Prometheus metric from the variable name it represents. This way, metrics renaming won't be so painful, at least before production. It will affect only the Prometheus and Grafana sides. So, metrics standardization will proceed more smoothly.

**dmitriishmatko** 14:46
it was 1900ms/400ms on m1 apple

**agnxsh** 14:49
thanks ser, awesome speedup

**dmitriishmatko** 14:54
```
computeExtendedMatrix
10 rounds, parallel:
Mean, ms: 457.70
Std, ms: 20.74
Min, ms: 419
Max, ms: 481

10 rounds, standard:
Mean, ms: 1948.80
Std, ms: 8.33
Min, ms: 1938
Max, ms: 1960
```

**agnxsh** 14:59
thanks

**manunlp** 15:45
Prysm x Teku Pari's magic number successfully achieved
[attachment: image.png]

**parithosh** 15:47
https://tenor.com/view/jurassic-park-sam-neill-laura-dern-shocked-surprised-gif-3535898

**manunlp** 15:53
[attachment: tumblr_o1c5j6aL9G1tc05ego1_500.gif]

**agnxsh** 16:08
lion moment

**manunlp** 16:14
(deleted - still wrong teku image...)

**agnxsh** 16:14
also
[attachment: image.png]

**manunlp** 16:16
Logs (or kurtosis dump)? Kurtosis config? Did `10-geth-prysm` rejoined?

**agnxsh** 16:17
not yet

**agnxsh** 16:17
all other prysms happy

**agnxsh** 16:17
waiting for something more exciting to happen

**agnxsh** 16:17
checking if other prysms are forking

**agnxsh** 16:17
but not yet

**agnxsh** 16:17
all others are happy

**manunlp** 16:18
Plz share kurto dump / logs so I can see why Prysm forked / did not rejoin when you can

**agnxsh** 16:18
[attachment: image.png]

**agnxsh** 16:18
yes yes waiting for some action, then sending kurto dump nw

**agnxsh** 16:18
more action

**agnxsh** 16:19
i just want to see if 10-geth-prysm rejoins

**agnxsh** 16:19
waiting another epoch

**agnxsh** 16:19
or half epoch

**manunlp** 16:19
It should. If it does not that not normal

**agnxsh** 16:20
also, pulling latest image

**agnxsh** 16:20
preparing dump...........

**agnxsh** 16:21
[attachment: 10-prysm-geth.log]

**agnxsh** 16:22
done :)))

**manunlp** 16:23
Can you send me the whole kurtosis dump? (`kurtosis enclave dump <...>`)

**manunlp** 16:23
It will really help to debug

**agnxsh** 16:23
ok

**agnxsh** 16:23
2 mins

**agnxsh** 16:25
uploading

**agnxsh** 16:26
:"""""""")
[attachment: image.png]

**agnxsh** 16:38
(link deleted), resending

**agnxsh** 16:38
taking a while

**agnxsh** 17:27
https://drive.google.com/drive/folders/1-54E5D6TlYpnu7haulDYOaC3pDw65ct1?usp=sharing should have everything, few files failed to upload idk because they were unreadable

**agnxsh** 17:28
ok no somehow prysm 8,9,10 logs are missing very weird

**agnxsh** 17:30
few files are still uploading

**manunlp** 17:33
Sorry I had to go, will look this weekdn

**agnxsh** 17:34
sure no worries

**agnxsh** 17:34
they are there now


### 2024-09-21

**manunlp** 08:41
Prysm X Teku: 152 Epochs - 16H 🙂
(1 Prysm super node, 2 Prysm full nodes, 1 Teku super node, 1 Teku full node)

cc <@425907307621122049>  🔥
[attachment: image.png]

**agnxsh** 10:03
there seems to be still some issues with the nimbus full node, investigating

**agnxsh** 11:09
were there any forks, and then recoveries?

**g11tech** 11:20
one question: while syncing by range, does one require sampled columns or custody columns

**agnxsh** 11:21
i believe max(SAMPLES_PER_SLOT, custody), so basically sampled columns

**agnxsh** 11:21
because we are persisting so?

**agnxsh** 11:36
why can't we just bump CUSTODY_REQUIREMENT to 8, if we are subscribing 8 subnets as full node? correct me if i am wrong

**agnxsh** 12:04
.

**g11tech** 14:04
i guess to bump SAMPLES_PER_SLOT to even higher count if we don't get stable devnets to a point when its stable enough

**g11tech** 17:24
lodestar is now also uptodate on subnet sampling in its latest image, if anyone wanna test/use it

**g11tech** 17:25
for supernode:

```yaml
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity, --supernode]
```

**g11tech** 17:25
for full node: 
```yaml
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity]
```

**g11tech** 17:26
in the mean time we are running our own kurtosis muli client tests

**agnxsh** 21:17
i am at epoch 4, i had 1 super lodestar, 1 super prysm and 1 super nimbus, 1 full nodes for each, the network is really stable, however, due to some cpu util issue i guess, my super nimbus container shut down suddenly, there are no forks at all, and full nimbus seems to be coherent with the lodestar x prysm view.

**agnxsh** 21:18
i had 9 logical cores allocated for docker in general.

**agnxsh** 21:18
need to parallelize reconstruction maybe


### 2024-09-22

**agnxsh** 03:59
after dreaming about forks that look like metro lines, woke up to this.

here is 55 epochs of testing for Nimbus x Lodestar x Prysm, 1 super node each, 1 full node each.

all 3 of them are subnet sampling ready

cc <@792822129019584562> <@531934490826768418> <@199561711278227457>
[attachment: image.png]

**g11tech** 08:44
awesome, lemme add nimbus to mix as well
[attachment: image.png]

**agnxsh** 08:48
will you restart the network or add on the fly? not very sure on how well nimbus would sync 🙂

**g11tech** 08:50
restart no other choice

**agnxsh** 08:51
send config once

**agnxsh** 08:52
i will try on my machine as well for then

**agnxsh** 08:52
for a few epochs

**agnxsh** 08:53
i have noticed something a bit weird, if you fiddle with the containers, while the network is on, like search for logs, there is _slight_ chance of missing block proposal

**agnxsh** 08:53
lol

**g11tech** 08:54
that could be cpu limitation may be

**agnxsh** 08:56
Yeah

**agnxsh** 08:56
I saw a network fine for 120ish epochs then I touched something and it forked 💀

**g11tech** 09:01
hmmm ... which client forked away first?

**agnxsh** 09:04
Lodestar supernode

**agnxsh** 09:04
Then nimbus

**agnxsh** 09:04
It was prysm lodestar nimbus

**agnxsh** 09:05
A couple of runs before this

**agnxsh** 09:06
I didn’t retrieve logs for it, because it was after quite a lot of epochs, so I ended up shutting

**agnxsh** 09:06
Actually just the previous run before this

**agnxsh** 09:07
How is the net going now?

**g11tech** 09:08
so we need more runs and a super node vs total nodes vs subnet sampe count graph to see how the stability varies across all these params (or supernode can be counted as 32 normal nodes)

**g11tech** 09:09
on just 12th slot rn

**agnxsh** 09:09
Okok

**g11tech** 09:10
although i see this error from nimbus query :
```
ep-22 09:09:40.469[network]       verbose: Resp error method=data_column_sidecars_by_root, client=Nimbus, peer=16...WxdCmT, requestId=468, status=2, errorMessage=dataColumnSidecar index=0 not custodied
Error: RESPONSE_ERROR_SERVER_ERROR: dataColumnSidecar index=0 not custodied
    at onDataColumnSidecarsByRoot (file:///usr/app/packages/beacon-node/src/network/reqr
```

**agnxsh** 09:12
It may happen that the full node isn’t custodying index 0

**agnxsh** 09:12
Or maybe some looping issue

**g11tech** 09:12
no this is normal node

**g11tech** 09:13
nimbus shouldn't be quering 0 index on it as its not in computed column

**agnxsh** 09:13
Got it

**g11tech** 09:13
is this the branch: ethpandaops/nimbus-eth2:pdsync

**agnxsh** 09:13
Looking into it

**agnxsh** 09:13
Yes

**g11tech** 10:50
```yaml
participants:
# Super nodes
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity, --supernode]
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --subscribe-all-data-column-subnets
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --p2p-subscribe-all-custody-subnets-enabled
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --subscribe-all-subnets=true
      - --sync-light-client=no
# Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 8192
    cl_max_cpu: 8000
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_max_mem: 8192
    cl_max_cpu: 8000
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity]
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --sync-light-client=no
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_max_mem: 8192
    cl_max_cpu: 8000
```

**g11tech** 10:51
seems to be fine so far but its hardly 15 epochs so lets se

**agnxsh** 10:51
Sure sure

**agnxsh** 21:07
i mean 🙂
[attachment: image.png]


### 2024-09-23

**hangleang.eth** 03:17
<@785811170387951616> does nimbus still use wrong encoding for csc field?
[attachment: 2024-09-23-101338_screenshot.png]

**hangleang.eth** 03:18
[attachment: 2024-09-23-101640_screenshot.png]

**agnxsh** 06:53
I don’t think so, it’s probably older image

**agnxsh** 06:53
I have to check

**barnabasbusa** 06:57
we merged in the pr that removed all cpu/ram limits from all client containers.

**agnxsh** 07:02
Thanks

**hangleang.eth** 07:10
I ran with pull image flag, and the image is created 12 hrs ago

**agnxsh** 07:13
ok thanks for reporting, possibly the encoding is fine while discovery but not for advertising

**agnxsh** 07:13
let me check

**agnxsh** 07:18
at epoch 92 we pretty much have every client forking a couple of times, but most are able to recover back to canonical, this is the latest view
[attachment: image.png]

**agnxsh** 07:19
[attachment: image.png]

**barnabasbusa** 08:00
<@498331483732312075> I'm working on a larger local test, should I include grandine in it?

**g11tech** 08:07
lodestar only nodes have been chugging along for 370 epochs
[attachment: image.png]

**g11tech** 08:08
may be each of us should run kurtosis long running tests with the single client and see if it runs without issues

**g11tech** 08:08
should lower the debugging surface

**hangleang.eth** 08:11
I might ask <@777935002263617576> first, lol

**hangleang.eth** 08:12
but we just ran into an issue today regarding to signature verification on attesting checkpoint

**barnabasbusa** 08:12
I don't think we have had any issues running single client configs now for a couple weeks already

**barnabasbusa** 08:12
I think the majority of the issues start to raise when we introduce mixes

**agnxsh** 08:12
i think we need more full nodes

**agnxsh** 08:12
into the mix

**agnxsh** 08:12
oh yeah but i talked about this before, with you

**agnxsh** 08:13
so skip

**g11tech** 08:19
can you confirm for each of the clients?

**sauliusgrigaitis** 08:20
well, I thinking that Grandine would be a great addition to the already forking multiclient testnet

**sauliusgrigaitis** 08:20
we should make even more forks, but that's seems trending recently

**barnabasbusa** 08:20
Planning to run this test now:

**barnabasbusa** 08:20
```yaml
participants:
# Super nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_extra_params:
      - --subscribe-all-subnets
      - --minimum-peers-per-subnet=1
    count: 3
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    cl_extra_params:
      - --subscribe-all-data-column-subnets
    count: 3
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    cl_extra_params:
      - --p2p-subscribe-all-custody-subnets-enabled
    count: 3
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --subscribe-all-subnets=true
      - --sync-light-client=no
    count: 3
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params:
      --persistNetworkIdentity
      --supernode
    count: 3
  - cl_type: grandine
    cl_image: ethpandaops/grandine:hangleang-fix-negotiation-timeout
    cl_extra_params:
      - --subscribe-all-data-column-subnets
# Full nodes
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --data-columns-withhold-count=64
    count: 3
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    count: 3
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS
    cl_extra_params: [--persistNetworkIdentity]
    count: 3
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync
    cl_extra_params:
      - --sync-light-client=no
    count: 3
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das
    count: 3
  - cl_type: grandine
    cl_image: ethpandaops/grandine:hangleang-fix-negotiation-timeout
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
  genesis_delay: 500
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
ethereum_metrics_exporter_enabled: true
```

**g11tech** 08:20
we can also try running combinations with different SAMPLES_PER_SLOT values going all the way to 64 to see where we have the most stability

**barnabasbusa** 08:20
15 physical nodes, 32 participants

**sauliusgrigaitis** 08:21
talking seriously, I would really love to get two-CL network that would 99.9% ensure that they actually work.

**hangleang.eth** 08:26
<@785811170387951616> does nimbus release a fix on csc encoding yet?

**agnxsh** 08:27
not yet

**agnxsh** 08:28
will be in the next 30 mins, takes 22 to build

**agnxsh** 08:43
triggered

**agnxsh** 08:43
:))

**manunlp** 09:00
No fork (and so, no recoveries).
==> However, I activated later in the weekend the "ignore incoming data columns on purpose" in order to cause forks.
Prysm does not always correctly rejoin the main fork. I have to work on it.

**agnxsh** 09:01
Thanks for the info 👍🏾🙏

**agnxsh** 09:30
Might as well try this for nimbus, maybe not on this branch

**agnxsh** 09:30
I have seen nimbus recover from forks couple of times in the devnets, but hasn’t been very deterministic in nature

**agnxsh** 09:32
Also should the number of parallel root request differ in super node than full node, while this fork recovery process?

**agnxsh** 09:32
It’s definitely tougher for a supernode to recover back to the canonical fork?

**barnabasbusa** 10:40
I'm using now all clients in my test. Some small peering related issue that I have noticed:
on a 32 peer network
* lighthouse supernode peers with everyone ✅  31 peers
* nimbus supernode peers with everyone ✅  31 peers
* teku supernode  peers with everyone ✅ 31 peers
* prysm supernode does not peer with lodestar standard node but does connect with some lodestar supernodes - 25/26 peers 
* lodestar supernode does not peer with any prysm supernode but peers with some prysm standard nodes - 27 peers
* grandine supernode doesn't peer with lighthouse standard node

**barnabasbusa** 10:40
As of epoch 2 there have been no missed slots.

**barnabasbusa** 10:55
Looks like we have finalized. and still at 100% participation after 4 epochs

**barnabasbusa** 10:55
[attachment: Screenshot_2024-09-23_at_12.55.38.png]

**barnabasbusa** 10:56
Gonna leave it running overnight, and if we are still stable tomorrow morn, then we can actually launch devnet 2 😄

**agnxsh** 11:01
Yea don’t look at it anymore, before tomorrow 😂

**barnabasbusa** 13:22
after 2h, 26 epochs we are still on 100% 🚀

**barnabasbusa** 13:27
Test running:
[attachment: message.txt]

**sauliusgrigaitis** 13:27
If it doesn't split until tomorrow - we need to freeze the version and deploy to the mainnet somehow.

**barnabasbusa** 13:28
quick before pectra ships right?

**sauliusgrigaitis** 13:28
yea, will need to rebase back on Deneb, but it should be easier than making it not fork again.

**barnabasbusa** 13:29
peerdas is still based on deneb 😄

**barnabasbusa** 13:29
did you guys rebase on electra already?

**sauliusgrigaitis** 13:29
oh right, we are merging electra to develop branch right now so I just mixed

**sauliusgrigaitis** 13:30
then we really need to deploy to prod before Pectra

**agnxsh** 13:32
exactly

**agnxsh** 13:33
don't 🙂 it took alot to fake Deneb 🙂

**hangleang.eth** 13:33
Let front-run Pectra, 😂

**agnxsh** 13:34
hey did you get a chance to check the csc after that?

**hangleang.eth** 13:34
Yeah, it’s correct format

**agnxsh** 13:34
thanks ser for checking

**g11tech** 14:04
sometimes forking happen on 100+ epochs and even on 200+, so we can't say unless its long running

**g11tech** 14:33
i have seen lodestar peering with prsym nodes on local devnets but will check

**jtraglia** 15:33
Would the devnet have the resources to operate with a 4 second slot time?

**parithosh** 15:56
yeah we can do a minimal preset run, or we can set it as mainnet preset + config time to be 4s slots (its just that some clients don't like it, e.g nimbus)

**dmitriishmatko** 19:23
I bet it will die fast, but interesting to see

**jtraglia** 19:43
I think you're probably right 🥲

**agnxsh** 19:59
we would have to spike the number of parallel requests like crazy, and we probably have to reduce wait time for gossip, and we would need more supernodes to flood the legit data columns within those few seconds i guess

**agnxsh** 20:04
and still pray that clients don't fork out

**dmitriishmatko** 20:22
EL getBlobs matrix reconstruction could be helpful there

**jtraglia** 21:08
[attachment: image.png]

**jtraglia** 21:08
Testing 4 second slot times locally, works pretty well.  With 4 supernodes and 4 full nodes.

**agnxsh** 21:12
can you try adding 1 nimbus each ? 🙂

**jtraglia** 21:13
Nimbus doesn't support 4 second slot times 😅

**jtraglia** 21:13
[attachment: image.png]

**agnxsh** 21:14
oops

**agnxsh** 21:14
let it be 🙂

**agnxsh** 21:15
oh with mainnet preset, makes sense

**jtraglia** 21:15
Would it work with minimal?

**agnxsh** 21:16
i think it's supposed to

**agnxsh** 21:16
i have tested minimal before i think

**agnxsh** 21:16
or <@412614104222531604> has

**agnxsh** 21:16
couple weeks back

**agnxsh** 21:16
nvm let it be

**agnxsh** 21:16
we can get some reports from the 32 peer net tomorrow

**agnxsh** 21:17
i think that should be good

**parithosh** 21:34
This is a kurtosis thrown error we set because it never worked in the past 😛

If you can make it work <@785811170387951616> then we can remove the kt error 😄 (Afaik nimbus doesnt allow you to modify slot time and it must be 12s for mainnet)
but yeah, minimal should work on nimbus

**agnxsh** 21:51
> If you can make it work
well this in itself would be a challenge 🙂 , it would be too much risk with not as much reward (given that we have the resources to do 32 peer tests atm). plus nimbus' peerdas branch as in itself diffed too much, due to the fake deneb fork (manually removing blob code just to make nimbus compatible with the devnet), after this, if i start refactoring with reduced slot times, i might find myself in a pit, debugging my soul away. <:crazycry:932693133546889216> 

so yeah, let it be. 🙂

**agnxsh** 21:53
but regardless, thanks for suggesting, minimal is something that can be tried.


### 2024-09-24

**hangleang.eth** 04:02
hi all, is there any spec on rpc request rate limiting, or it is vary based on client implementation?

**barnabasbusa** 06:14
minimal will have 6s slot time by default. Do we really need 4s?

**pawandhananjay** 06:29
this PR has guidelines for rate limiting, will get merged soon imo https://github.com/ethereum/consensus-specs/pull/3767

We are implementing something based on this in lighthouse

**hangleang.eth** 06:47
thank you <@491624610215886849>, I'll take a look

**barnabasbusa** 07:20
its been 20h still 100% 😄 😄
[attachment: Screenshot_2024-09-24_at_09.19.57.png]

**barnabasbusa** 07:20
Looks like devnet 2 launch today? 😄

**barnabasbusa** 07:21
<@792822129019584562> only noticable "issue" is a few missed blocks from lodestar
[attachment: Screenshot_2024-09-24_at_09.21.05.png]

**barnabasbusa** 07:21
but no orphaned blocks

**barnabasbusa** 07:22
we had a few epochs that went down in participation to ~90%
[attachment: Screenshot_2024-09-24_at_09.21.54.png]

**barnabasbusa** 07:22
but everything seem to have recovered

**g11tech** 07:27
they all seem to be around same time, can you provide me ssh to machine

**hangleang.eth** 07:27
Should wait for 24hrs?

**barnabasbusa** 07:28
its running in kubes

**barnabasbusa** 07:28
I can give you kubes access tho

**g11tech** 07:28
sure

**hangleang.eth** 07:31
FYI: Grandine is not yet implement reconstruction

**agnxsh** 07:31
Can wait till 200 epochs

**agnxsh** 07:31
Wont affect a lot we have the other supernodes

**agnxsh** 07:32
As long as Grandine can reliably serve the root requests, the supernodes are doing 90% of their jobs I guess

**hangleang.eth** 07:33
yeah, grandine do serve those requests

**agnxsh** 07:33
Exactly so no issues per se that would be a blocker for the devnet

**agnxsh** 09:33
we can pin this instead

**parithosh** 09:34
Yeah that's the pinned msg afaik (like the config that led to this)

**agnxsh** 09:34
ok ok

**barnabasbusa** 13:39
Working on setting up devnet 2 with the following images:

```
default_ethereum_client_images:
### Consensus layer clients
  lighthouse: ethpandaops/lighthouse:unstable-2792705
  lodestar: ethpandaops/lodestar:peerDAS-cec27d6
  nimbus: ethpandaops/nimbus-eth2:pdsync-30f8ef9
  prysm: ethpandaops/prysm-beacon-chain:peerDAS-5f896aa
  prysm_validator: gcr.io/prysmaticlabs/prysm/validator:latest
  teku: ethpandaops/teku:nashatyrev-das-458f7e7
  grandine: ethpandaops/grandine:hangleang-fix-negotiation-timeout-f9abd77
```

Please yell if you want something else.

**agnxsh** 13:51
`pdsync-30f8ef9` that is the latest commit right?

**agnxsh** 13:51
just to confirm

**manunlp** 13:52
There is a known issue where, sometimes, if a data column is not received by a full node, then this full node may not be able to re-join the main fork.
This issue is fixed in [this (not yet merged) PR](https://github.com/prysmaticlabs/prysm/pull/14475).
However, I don't want Prysm to delay the devnet.

My question:
==> Once the devnet is launched, will it be possible to update the images?

**barnabasbusa** 13:52
something going wrong if you gotta ask me that question 😂

**agnxsh** 13:53
got it, cool

**jtraglia** 13:53
My little devnet with 4 second slots is still running pretty smoothly too 😄
[attachment: image.png]

**barnabasbusa** 13:55
yes we can easily roll images

**barnabasbusa** 13:56
also happy to roll out an image build on that branch

**manunlp** 13:57
Well, before this PR is peer-reviewed, I'll consider as not ready for devnet.
==> Please go on with the latest `peerDAS` Prysm image. (The one you listed in your message.)

**agnxsh** 13:59
any update on the 32 peer devnet after morning?

**barnabasbusa** 14:02
260 epochs still 100%

**agnxsh** 14:06
just amazing

**hangleang.eth** 14:10
how is Grandine performed? is there any lost peers beside lighthouse full-node?

**barnabasbusa** 15:29
https://dora.peerdas-devnet-2.ethpandaops.io

**barnabasbusa** 15:29
devnet 2 is now live

**barnabasbusa** 15:29
https://peerdas-devnet-2.ethpandaops.io

**manunlp** 15:40
Looking why there is issues with Prysm

**g11tech** 15:43
seems like there was disparity of 0.8 seconds between the VC and CL, is this possible <@412614104222531604> on your kube deployment

VC making request 0.8 second before CL, only possible if VC ticked slot earlier
[attachment: image.png]

**g11tech** 15:43
regarding this

**barnabasbusa** 15:44
its running in the cloud, managed kube cluster, so kinda out of my hand lol

**g11tech** 15:45
alright that explains it then

**barnabasbusa** 15:46
I have made some mistake, and all peers act as supernodes now

**barnabasbusa** 15:46
I'm looking at it actively and see whats messed up

**manunlp** 15:48
If you have to re-launch the devnet, can you use the latest Prysm `peerDAS` image?
(`b2a78137b630a64474da8c4f060698aa9fcc2a60`).

(But it won't probably solve the issue Prysm nodes have on the devnet.)

**barnabasbusa** 15:50
can prysm sync?

**manunlp** 15:50
yes.

**barnabasbusa** 15:51
Then why would it not work? I can nuke the db of prysm and restart with the new imagfe

**manunlp** 15:53
Because here the issue is Prysm (at least `prysm-geth-3`, the only I analysed ATM) triggers peers disconnection because it considers its peers have a veryh low gossip score.

Eg:

```
["2024-09-24 15:46:11.43"]  DEBUG p2p: "Initiate peer disconnection" direction=Inbound error="is bad peer no lock: gossip scorer: gossip score below threshold: got -2569.400688 - threshold -100.000000"
multiaddr="/ip4/159.223.6.231/tcp/9000/p2p/16Uiu2HAm5opVzT6qyAVoas6bVJzbuRyvWG7XKSFt9xdYzXoMZmrH" remainingActivePeers=5
["2024-09-24 15:46:11.53"]  DEBUG sync: "Sending goodbye and disconnect" error="is bad peer no lock: gossip scorer: gossip score below threshold: got -4532.661535 - threshold -100.000000" peer=16Uiu2HAmM9HyG13DuZBHpZjQRZjzta4Xu6qex896eT2FqJWyykrj
topic="/eth2/beacon_chain/req/metadata/3/ssz_snappy"
["2024-09-24 15:46:11.53"]  DEBUG sync: "Sending goodbye and disconnect" error="is bad peer no lock: gossip scorer: gossip score below threshold: got -4532.661535 - threshold -100.000000" peer=16Uiu2HAmM9HyG13DuZBHpZjQRZjzta4Xu6qex896eT2FqJWyykrj
topic="/eth2/beacon_chain/req/status/1/ssz_snappy"
["2024-09-24 15:46:11.72"]  DEBUG p2p: "Initiate peer disconnection" direction=Inbound error="is bad peer no lock: gossip scorer: gossip score below threshold: got -4532.661535 - threshold -100.000000"
multiaddr="/ip4/138.197.85.250/tcp/9000/p2p/16Uiu2HAmM9HyG13DuZBHpZjQRZjzta4Xu6qex896eT2FqJWyykrj" remainingActivePeers=5
["2024-09-24 15:46:12.00"]  DEBUG "pool/attestations": "Aggregated unaggregated attestations" duration=1.15141ms
["2024-09-24 15:46:12.56"]  DEBUG sync: "Sending goodbye and disconnect" error="is bad peer no lock: gossip scorer: gossip score below threshold: got -5503.946150 - threshold -100.000000" peer=16Uiu2HAm2SgLBm3tecuXjxU5yDJ9VYN8UHo8p4Tw82YbbbrYiUxZ
topic="/eth2/beacon_chain/req/metadata/3/ssz_snappy"
...
```

It never happen when testing locally with Kurtosis, I have to figure out what's happening.

**barnabasbusa** 15:56
Will roll out the latest and see

**manunlp** 16:01
Is it possible to connect an external node without VC (for example, running on my local computer) to the devnet for testing purposes?

**manunlp** 16:02
I would like to see if I can reproduce the issue on my computerl

**barnabasbusa** 16:03
yes, with kurtosis you can set it with network_params.network = peerdas-devnet-2

**barnabasbusa** 16:04
Rolled out the update

**manunlp** 16:04
haha I glad you edited "kubernetes" into "kurtosis"

**barnabasbusa** 16:04
didn't yeet the old dirs

**barnabasbusa** 16:04
😂

**manunlp** 16:05
thanks. It should work without nuking the old dirs. If it not, it's an issue

**agnxsh** 16:32
oops

**agnxsh** 16:33
forked

**agnxsh** 16:34
but not irrecoverable

**barnabasbusa** 16:37
I'm now converting all even nodes to full nodes, and leaving all odd nodes supernodes.

**agnxsh** 16:37
not a good idea

**barnabasbusa** 16:37
18+1 nodes are supernodes (bootnode as well)

**agnxsh** 16:38
30-70

**agnxsh** 16:38
is better

**barnabasbusa** 16:38
that was the initial setup that I had in my kt setup

**agnxsh** 16:38
oh

**agnxsh** 16:38
let's do that then

**barnabasbusa** 16:38
I had 1/2 - 1/2

**agnxsh** 16:38
but practically we should not have 50% super 50% full given that we have these many peers.
cc <@792822129019584562> ?

**agnxsh** 16:39
how many peers do we have in total?

**agnxsh** 16:42
can you update the super node: full node distribution here, plus maybe total no of peers?

**agnxsh** 16:42
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-2

**barnabasbusa** 16:44
done

**agnxsh** 16:46
thanks

**barnabasbusa** 16:47
looks like participation actually went up 😄

**g11tech** 16:47
its the vanilla distribution we test with

**barnabasbusa** 16:48
yeah at this point I just want something to work lol

**barnabasbusa** 16:48
we can do a lot more edge case testing later on

**agnxsh** 16:48
looks healthier now, we updated the teku and prysm images?

**barnabasbusa** 16:48
prysm img has been rolled yes

**agnxsh** 16:48
along with odd even

**agnxsh** 16:48
awesome

**agnxsh** 16:48
finally

**agnxsh** 16:49
prysm geth 3 is syncing

**barnabasbusa** 17:00
and lodestar-geth-2 also

**barnabasbusa** 17:01
we also have a new peerdas column visualation tool

**barnabasbusa** 17:01
https://dora.peerdas-devnet-2.ethpandaops.io/clients/consensus

**barnabasbusa** 17:03
Doesn't look too bad.

**barnabasbusa** 17:03
I'm gonna shut off our local test

**barnabasbusa** 17:04
and gonna keep devnet-2 running

**agnxsh** 17:04
i just can't get over the UX, kudos to <@131476523050860545>

**agnxsh** 17:04
the design is insanely good

**agnxsh** 17:04
would make anyone feel like writing UI all over again

**barnabasbusa** 17:04
<@792822129019584562> am I ok to shut down the kube cluster?

**agnxsh** 17:05
what test? 32 peer?

**barnabasbusa** 17:05
yes

**g11tech** 17:05
yes

**g11tech** 17:05
it doesn't seem to be moving

**barnabasbusa** 17:17
I'll let devnet 2 run for a rest of today, then tomorrow we can all try to break it

**barnabasbusa** 17:17
We have stable 2 blobs per slot load already spamming

**g11tech** 17:20
from nimbus:
````
onStatus  nodeId=0x45929569e761abcc36ed4c2aa3c70da141de127f16efc223945e915a05c4394d, myNodeId=0x2bd35c8cc4d16707f27285e7b087aa5672b0884a3d441b2a904e8d9a36f96813, peerId=16Uiu2HAm9VPo2JUEwm1GCXcPVQ4wXh4a81mLWpdCfwF5z3CZTQh9, custodySubnetCount=128
Req  request sent method=data_column_sidecars_by_range, version=1, encoding=ssz_snappy, client=Nimbus, peer=16...CZTQh9, requestId=6005
Batch download error id=Finalized, startEpoch=10, status=Downloading - Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAm9VPo2JUEwm1GCXcPVQ4wXh4a81mLWpdCfwF5z3CZTQh9 for blockSlot=320 blobKzgCommitmentsLen=2 with numColumns=8 dataColumnSidecars=0 requestedColumnsPresent=false received dataColumnIndexes= requested=19,30,40,46,53,56,91,98
Error: Missing or mismatching dataColumnSidecars from peerId=16Uiu2HAm9VPo2JUEwm1GCXcPVQ4wXh4a81mLWpdCfwF5z3CZTQh9 for blockSlot=320 blobKzgCommitmentsLen=2 with numColumns=8 dataColumnSidecars=0 requestedColumnsPresent=false received dataColu
```

**g11tech** 17:24
what is the inventory url <@412614104222531604> ?

**agnxsh** 17:27
Looking into it tomorrow

**agnxsh** 17:38
https://config.peerdas-devnet-2.ethpandaops.io/api/v1/nodes/inventory

**g11tech** 18:36
ah yes thanks, yea wil look into it tomorrow as well


### 2024-09-25

**hangleang.eth** 01:50
<@412614104222531604> I wonder why some grandine full-node act as super-node even the `csc` field in enr only the custody requirement. is that because of decoding inconsistency?

**barnabasbusa** 05:41
which node?

**hangleang.eth** 06:00
`grandine-geth-4` and `grandine-geth-6`

**barnabasbusa** 06:35
do you recalculate your enr between restarts?

**barnabasbusa** 06:35
I have removed the flag but didn’t remove the db.

**barnabasbusa** 06:35
I assume you keep the old enr records without recalculating your csc based on whether or not the supernode flag is set

**barnabasbusa** 06:36
this seems to be the recurring issue for teku as well

**barnabasbusa** 06:37
<@425907307621122049> ^

**hangleang.eth** 06:42
not sure about that, I need to double check

**agnxsh** 08:19
If this was a decoding inconsistency then someone would have kept on disconnecting from you/thrown error/downscored during discovery, I believe, and you would have missed/forked by now atleast once given that we are now in 160th ish epoch

**agnxsh** 08:20
Or if someone would’ve assumed custody requirement for grandine

**barnabasbusa** 10:23
Any update from prysm <@476250636548308992> <@531934490826768418> ?

**barnabasbusa** 10:29
<@425907307621122049> <@498331483732312075> I think my report was false report.

**barnabasbusa** 10:29
<@498331483732312075> btw are you OOO? I don't wanna ping you if you are not working sorry about that

**barnabasbusa** 10:30
it seems like Dora page view is not refreshing, the enr is refreshing but the csc value didn't.

**nishant0** 10:35
we have a suspicion on the root cause, manu is working on validating it

**g11tech** 11:40
<@412614104222531604> the inventory enr need to be updated: https://config.peerdas-devnet-2.ethpandaops.io/api/v1/nodes/inventory

**g11tech** 11:41
they carry wrong info about csc for e.g. lodestar-geth-6 csc in their is 0x80, while in reality is 0x4 (may be because you put all nodes to supernodes earlier?)

**g11tech** 11:45
possibly why grandine is asking for an index it doesn't custody

**g11tech** 11:45
also you didn't put this flag `--persistNetworkIdentity` in lodestar nodes and your restart made then change their custody

**barnabasbusa** 11:53
is that a problem that they chagne their custody?

**g11tech** 12:28
yes, because for old blocks if it gets requests for it advertises to custody now, the requests would fail

**g11tech** 12:29
but once that moves out of the pruning window it would be irrelevant since nodes aren't supposed to sync pre pruning window

**g11tech** 12:31
this been updated?

**g11tech** 12:32
but you should add the flag in your ansible and restart lodestar nodes so their custody is not messedup next time you restart

**g11tech** 12:33
or i can default the flag to true, so you might just update to new image once i am done

**barnabasbusa** 12:43
is everyone else have this set to true?

**barnabasbusa** 13:01
I think if its a "breaking change" if the user is not setting it true, then it should be defaulted to true

**barnabasbusa** 13:05
yes

**hangleang.eth** 13:41
Ahh, I put just for fun, lol. but, today, I really out of home actually, eth Belgrade community organizer visit us during their road to Devcon trip in the region, so sorry for missed the chat

**hangleang.eth** 13:42
I gonna change the display, this would confuse everyone

**agnxsh** 13:57
EOL meant End of LIfe :)))

**agnxsh** 13:57
oh just informing, i am off today and tomorrow, for some urgent matter

**manunlp** 14:27
Is it possible to retrieve logs from the start of the container?

What I tried:
```
ssh devops@prysm-geth-5.peerdas-devnet-2.ethpandaops.io
docker logs beacon
```

What I got:

```
time="2024-09-25 01:54:49.55" level=debug msg="Initiate peer disconnection" direction=Inbound error="is bad peer no lock: bad responses scorer: peer exceeded bad responses threshold: got 5, threshold 5" multiaddr="/ip4/159.223.6.231/tcp/9000/p2p/16Uiu2HAm5opVzT6qyAVoas6bVJzbuRyvWG7XKSFt9xdYzXoMZmrH" prefix=p2p remainingActivePeers=6
time="2024-09-25 01:54:49.70" level=debug msg="Initiate peer disconnection" direction=Inbound error="is bad peer no lock: gossip scorer: gossip score below threshold: got -532.345990 - threshold -100.000000" multiaddr="/ip4/167.71.217.176/tcp/34532/p2p/16Uiu2HAkxE8AzQ35SJV4LeMe9SaVhJyR1sE8CA6JsTV3vicXhoJh" prefix=p2p remainingActivePeers=6
...
```

==> First log is at `2024-09-25 01:54:49.55` several hours after the container start.
(cc <@412614104222531604> )

**barnabasbusa** 14:36
hm might have been log rotated

**manunlp** 14:37
Sad. Is it possible to increase to rotation period to at least 1 full day? (Or more if possible.)

**barnabasbusa** 14:40
<@131476523050860545> ^

**skylenet** 14:47
<@412614104222531604> https://github.com/ethpandaops/peerdas-devnets/blob/master/ansible/group_vars/all/defaults.yaml#L54 you need to change this if more logs are wanted.

**skylenet** 14:49
currently it's just at 2x250MB. You can also bump it just for specific containers. But we would need to adjust our ansible roles to allow setting those specific log options at the container level.

**barnabasbusa** 14:51
do we wanna increase per container or globally?

**skylenet** 14:54
I think it's fine to increase globally. Just verify available disk space across all nodes and see how much of that you think makes sense to allocate for those logs. I think 2-3GB should be fine.

**skylenet** 14:54
Otherwise let me know if you want me to add the specific log opts to our ansible roles.

**hangleang.eth** 15:13
Exactly, 😂

**barnabasbusa** 18:19
looks like some lodestar nodes have stopped syncing

**barnabasbusa** 18:19
and we are now not finalizing

**agnxsh** 18:36
i can see a grandine

**agnxsh** 18:37
missing

**agnxsh** 18:37
and sometimes lh as well

**agnxsh** 18:58
i have identified a probable columns by range issue in nimbus, going to resolve by Friday, ooo atm

**manunlp** 20:24
This is the (or at least one) cause why Prysm is totally down on `peerdas-devnet-2` actually.
For some reason, if Grandine proposes a block with no blob, Prysm will have this error.
(cc <@412614104222531604> <@476250636548308992> )

Unfortunatly I did not had time to test Grandine<->Prysm on a local devnet. So I did not see this issue myself...

**manunlp** 20:40
I reproduced locally. ==> Prysm rejects messages from grandine. On prysm super nodes, prysm rejects 128 messages likes this. As a consequence, Prysm bans the grandine peer.

<@498331483732312075> are you sure you don't send `/data_column_sidecar_<nn>` gossip messages when you propose a block with no blob?

**manunlp** 20:57
<@412614104222531604> out of curiosity, in your `pre-devnet-2` which last at least 20H did you had Grandine in the mix?
(What I see is, for some reason, Prysm gets completely crazy when Grandine is in the mix on my local devnet. So if in your `pre-devnet-2` you did not had Grandine, it could explain why Prysm did not had any issue here. If you had Grandine, the mystery is more mysterious...)

**manunlp** 21:07
Looks like both Grandine and Prysm are totally erratic when they are in contact each other:
[attachment: image.png]

**barnabasbusa** 21:46
had there in minority. 1-1 node out of 32

**hangleang.eth** 23:22
I have to double check on that, I will run a local devnet without grandine, thank you for the report


### 2024-09-26

**nishant0** 02:00
Building on this , a question for the other clients. Do you guys validate data columns in gossip before propagating them on ? From what we saw non-existent data columns(no commitments in block)  was marked as valid and gossiped on. Its the main reason prysm started kicking out all its peers

**hangleang.eth** 02:10
you are right, grandine publish data column sidecar even there is no blobs, particularly on a few first slot before blobs spamming. working on it now

**hangleang.eth** 05:29
this should be fixed with recent commit: https://github.com/hangleang/grandine/tree/feature/das

**barnabasbusa** 07:38
rolling out new grandine img

**barnabasbusa** 07:43
<@792822129019584562> can lodestar sync?

**agnxsh** 07:45
woah
[attachment: image.png]

**manunlp** 07:49
We particularly saw the invalid data columns gossip message when no blob in block originated by grandine re-transmitted by Teku in Lodestar:

Teku <@425907307621122049> 
```
time="2024-09-24 17:45:06.01" level=debug msg="Gossip message was rejected" agent="teku/teku/vUNKNOWN+g458f7e7/linux-x86_64/-eclipseadoptium-openjdk64bitservervm-java-21" error="data column failed verification: sidecar inclusion proof verification failed" gossipScore=32.72 multiaddress="/ip4/159.223.224.54/tcp/9000" peerID=16Uiu2HAkvg3E4eRhkWH24XnYvsd5LmqBtKUBZdiu5mS18Ewo1ZBX prefix=sync topic="/eth2/0c3df301/data_column_sidecar_22/ssz_snappy"
```

Lodestart <@792822129019584562> 

```
time="2024-09-24 17:45:05.63" level=debug msg="Gossip message was rejected" agent="lodestar/v1.21.0" error="data column failed verification: sidecar inclusion proof verification failed" gossipScore=32.72 multiaddress="/ip4/161.35.81.105/tcp/50450" peerID=16Uiu2HAmBy8FRaKNai2b6ZSqnR6Yi84VaAZgL4ieGHTtRwFa3TWq prefix=sync topic="/eth2/0c3df301/data_column_sidecar_78/ssz_snappy"
```

**nishant0** 07:50
also on nimbus:
```
time="2024-09-24 17:45:05.80" level=debug msg="Gossip message was rejected" agent=nimbus error="data column failed verification: sidecar inclusion proof verification failed" gossipScore=32.72 multiaddress="/ip4/206.189.89.154/tcp/38072" peerID=16Uiu2HAkvYU6AeLUWqT8WZYxD2ay4AJvxrMxfEdZrnAFoJnK3jb2 prefix=sync topic="/eth2/0c3df301/data_column_sidecar_50/ssz_snappy"
```

**hangleang.eth** 07:51
grandine is not yet implement reconstruction

**agnxsh** 07:52
ok i thought the new grandine has been rolled out

**manunlp** 07:52
It explain why we disconnect Teku, Nimbus and Lodestar. If a prysm super node receives 128 messages like that, the gossip score of the peer will be negative, and the peer disconnected.

**hangleang.eth** 07:53
just fix the no blobs issue

**agnxsh** 07:53
sure sure take your time

**nishant0** 07:54
<@466006586477772831> Just to confirm, does lighthouse downscore/ban peers propagating bad data columns currently ?

**manunlp** 07:55
More precisely, we reject the message based on this rule:

> [REJECT] The sidecar's kzg_commitments field inclusion proof is valid as verified by verify_data_column_sidecar_inclusion_proof(sidecar).

**manunlp** 08:17
<@498331483732312075> any image I can test?

**manunlp** 08:17
(No pressure, just please let me know when you have one.)

**hangleang.eth** 08:21
try this one please `ethpandaops/grandine:hangleang-feature-das`

**barnabasbusa** 08:25
thats the img that has been rolled out to devnet 2

**barnabasbusa** 08:25
`ethpandaops/grandine:hangleang-feature-das-2c2f74b` <- with explicit hash

**manunlp** 08:52
<@412614104222531604> is it possible to roll out Prysm nodes with the latest `peerDAS` commit? (`e45a13096e70e1581e41260b506fc2ffcaf7053c`)

**manunlp** 08:52
(Prysm can sync.)

**barnabasbusa** 08:52
img build in progress

**g11tech** 09:05
will check

**barnabasbusa** 09:07
Rolled <@531934490826768418>

**manunlp** 09:09
With tty, amazing thanks! Logs are so much easier to read now:
[attachment: image.png]

**jimmygchen** 09:21
Gossip data columns yes

**nishant0** 09:27
and you would ban those peers rather than just downscore them ?

**g11tech** 11:35
I am trying to resync lodestar (range sync) but however lighthouse keeps reponding with datacolumns for slot=3 which for e.g. shouldnt have any as no blob side cars <@466006586477772831>
[attachment: image.png]

**barnabasbusa** 11:54
<@466006586477772831> can you add some extra logging for lh so we would know which subnet it requests at a specific time? Currently the only logs I see: 
```
Sep 26 11:49:47.543 WARN Blocks and blobs request for range received invalid data, error: No column for block 0x0bdebc4ccda9243ef506b181ffcf3da88e72c2b37095fbfe7d0c25ad6bf74633 index 7, sender_id: RangeSync { chain_id: 7495089797446027463, batch_id: Epoch(415) }, peer_id: 16Uiu2HAmMUiz28Wkg718yeDeDZV6upzqe9TgcpCym6zyX4GrMTjU, service: sync
```
This warn message says that no colums for block [0x0bdebc4ccda9243ef506b181ffcf3da88e72c2b37095fbfe7d0c25ad6bf74633](https://dora.peerdas-devnet-2.ethpandaops.io/slot/13281) from teku-geth-2, which is responsible for ```
 "peer_das": {
    "custody_columns": [
      26,
      30,
      86,
      87
    ],
    "custody_column_subnets": [
      26,
      30,
      86,
      87
    ],
```

**manunlp** 12:55
<@466006586477772831> trying to find why Prysm is banning LH.
It seems LH, when requesting 4 data columns by root for the same root, does 4 requests with 1 data column in the requests, instead of 1 request with 4 columns in the request.

Example of what LH does:
[attachment: image.png]

**manunlp** 12:58
But also sometimes, LH does request multiple coluns at once like:
[attachment: image.png]

**manunlp** 15:00
<@466006586477772831>, what is the maximum tolerated amount of data columns in data columns by range request for LH?

[Specification](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyrange-v1) states the response content is the following:

```
(
  List[DataColumnSidecar, MAX_REQUEST_DATA_COLUMN_SIDECARS]
)
```

With `MAX_REQUEST_DATA_COLUMN_SIDECARS = MAX_REQUEST_BLOCKS_DENEB*NUMBER_OF_COLUMNS = 128*128 = 18_384`

Prysm requests `64 * 128 = 8_192` and receives this response from LH:
```
[2024-09-26 14:58:09.91]  DEBUG sync: Error reading chunked data column sidecar error=Rate limited. Request too large: failed to read stream of chunk-encoded blobs peer=16Uiu2HAmM1dyjaACfAJ5c1rQQV2jBtMuu1z2jLsWdmh97fgEJARq
```

**jimmygchen** 23:40
we downscore them, but if it's invalid column, they get penalised quite harshly, and ~5 occurrences will get the peer banned

**jimmygchen** 23:42
Interesting, I'll take a look at this. Thanks!

**jimmygchen** 23:54
hmm that looks wrong, it's requesting index 7, which this teku peer doesn't have. I'll look into this as well

**jimmygchen** 23:58
good observation - we do batching but looks like something isn't working here


### 2024-09-27

**jimmygchen** 00:07
oh we do tolerate up to `16384` columns per request in our validation, but our rate limiter doesn't 😂 currently we allow for `5120` columns per 10 seconds, which is around ~40 blocks per 10s for supernodes

**jimmygchen** 00:10
we'll need to fix this, but I feel like the limit is a bit high in the spec. 128 blocks worth of all data columns is a lot of  data from a single peer. It's 196mb for 6 blobs or 524mb for 16 blobs

**jimmygchen** 00:11
thats basically the almost the entire bandwidth for a node

**jimmygchen** 01:08
Which node is this? There should be a corresponding range request log before this:
```
Sending DataColumnsByRange requests
```
just want to make sure we're not requesting the wrong columns as well

**jimmygchen** 01:11
Is this devnet-2 or your local testnet?

**nishant0** 02:07
Do you know if lighthouse banned the other clients when invalid columns were propagated ? Trying to see why LH appears to remain peered with the other clients . At least thats what it appears from dora

**jimmygchen** 04:05
Yeah i think that happened - just checked the dashboard and there was a drop in peers across all lighthouse nodes around that time - but i'll check the logs to be sure

**nishant0** 04:13
ok great, so it confirms what we did see too.

**jimmygchen** 04:53
hmm i don't see it in the logs though, digging further and checking our inclusion proof validation

**jimmygchen** 04:58
looks like we missed that one! good catch

**nishant0** 04:59
ah, that explains why prysm was basically on its own network then

**jimmygchen** 05:04
So lighthouse missed this validation and propgated the sidecars, but did Teku, Lodestar and Nimbus all identified the bad column sidecars, and still propagated on? and then Prysm disconnected all of us?

**nishant0** 05:05
I think teku,lodestar and nimbus did not validate this too and propagated them on. They assumed it was valid. From prysm's point of view, 80% of the network was gossiping invalid data which is why there was a mass disconnection of peers for prysm

**jimmygchen** 05:08
^ This was the bad columns you were talking about right? the logs show that that caught them no?

**barnabasbusa** 05:41
lh-geth-3

**jimmygchen** 05:42
Oh thanks! this is the broken node. I've been looking into this one. Looks like there's a stuck lookup, and the node is never able to catch up.

**jimmygchen** 05:43
We'll work on a fix for this, thanks!

**hangleang.eth** 06:06
excuse me <@531934490826768418>, does prysm full node subscribe to data column sidecar subnets? I just don't see the subscribed logs as the prysm supernode

**hangleang.eth** 06:08
it receive data columns through req/resp rather than gossip like supernode

**manunlp** 07:47
I see these logs for Prysm full node.
```
[2024-09-27 07:45:46.01]  INFO sync: Subscribed to topic=/eth2/aabc67ec/data_column_sidecar_5/ssz_snappy
[2024-09-27 07:45:46.01]  INFO sync: Subscribed to topic=/eth2/aabc67ec/data_column_sidecar_71/ssz_snappy
[2024-09-27 07:45:46.01]  INFO sync: Subscribed to topic=/eth2/aabc67ec/data_column_sidecar_41/ssz_snappy
[2024-09-27 07:45:46.01]  INFO sync: Subscribed to topic=/eth2/aabc67ec/data_column_sidecar_101/ssz_snappy
...
+ 4 other lines
```

Are you saying you don't?

**hangleang.eth** 07:48
Yeah, even one. What are the additional flags for fullnode?

**manunlp** 07:51
Woow, that's strange. No additional flag required.
Do you have a TG (so not to spam this channel)

**manunlp** 07:51
?

**barnabasbusa** 07:54
Just create some threads 😄

**barnabasbusa** 07:54
its useful to keep the discussions on this channel, even if its not relevant for other clients (yet)

**barnabasbusa** 08:06
Many of you might not know, but kurtosis allows you to sync up to a devnet (hosted by the pandaops team) easily using a simple config like:
```yaml
participants:
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-df42f37
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable-2792705
  - cl_type: teku
    cl_image: ethpandaops/teku:nashatyrev-das-458f7e7
  - cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:pdsync-30f8ef9
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:peerDAS-a3de70f
  - cl_type: grandine
    cl_image: ethpandaops/grandine:hangleang-feature-das-2c2f74b
network_params:
  network: peerdas-devnet-2
snooper_enabled: true
additional_services:
  - dora
```

This can help you check if syncing works for your client - you won't be able to check validator performance or attestations tho. You can also specify optionally a checkpoint sync url which can help you checkpoint sync to an endpoint.

**jimmygchen** 08:10
Sorry about the spam’s! I only thought about creating thread after it’s too late 😅 will do next time

**manunlp** 08:20
OK, after talking with <@498331483732312075> (thanks a lot!), there is the totally more that strange conclusion:

As soon as Grandine is in the mix, Prysm full nodes, sometimes, but not always, do not subscribe to data columns subnets.
(No issue with Prysm super nodes, no issue if Grandine is not in the mix.)
🤯

**barnabasbusa** 08:40
after about an hour, teku and nimbus managed to sync up to head.
[attachment: Screenshot_2024-09-27_at_10.40.19.png]

**barnabasbusa** 08:40
lh and lodestar couldn't even get past slot 31

**barnabasbusa** 08:41
grandine seems to have stalled, prysm is still actively syncing.

**g11tech** 08:50
devnet 2 node i am trying to resync

**agnxsh** 08:51
i thought my sync was buggy

**agnxsh** 08:51
nvm

**manunlp** 08:57
> prysm is still actively syncing.
I know there is a bug in Prysm, where, sometimes, it cannot sync to the head because it cannot find good peers to serve data columns.
I'm working on it.

**agnxsh** 08:58
yes similar bug

**agnxsh** 08:58
in Nimbus

**agnxsh** 08:58
i'm trying to optimistically select supernodes, to reduce the hassle, but this is a 50-50 network, in reality, the algorithm might not work out that well.

**manunlp** 08:59
Kind of same issue in Prysm actually.

**agnxsh** 08:59
i think we should have a tiny supernode classifying pool

**agnxsh** 09:00
and then we run a count on the connected supernodes that we have

**agnxsh** 09:00
and ask accordingly

**g11tech** 11:21
similar issue from teku as well:
[attachment: image.png]

**g11tech** 11:22
getting datacolumns for  block 37 which has no blobs

**g11tech** 11:27
inventory url not working <@412614104222531604>  , need to check node's custody for peer id
[attachment: image.png]

**g11tech** 11:32
seems on the other block teku didn't gave columns requested, which looks like this is a supernode

**g11tech** 11:33
[attachment: image.png]

**g11tech** 11:36
nimbus issue: this also advertised as a supernode, didn't send requested columns
[attachment: image.png]

**barnabasbusa** 11:37
chekcing

**barnabasbusa** 12:57
<@792822129019584562> should be working

**manunlp** 14:22
After analysing issues between Prysm and Grandine, we found 3 issues, which, taken independently, have nothing in common, but, taken together, lead to Prysm avoiding registering to data columns subnets when Grandine is in the mix.

The **first** issue is in Prysm (we have a PR for that).

The **second** issue is possibly in the discv5 library we use: When a Prysm node updates its ENR, other (at least Prysm) nodes never see this updated ENR via discv5. (Via libp2p, its OK.)

The **third** issue is somewhere between the discv5 library used by Prysm and Grandine:
- **Without** Grandine in the mix, the iterator of the discv5 library used by Prysm is usually able to it iterate over **~2.000 nodes / second.**
 - **With** Grandine in the mix (no issue with Teku and LH), then the iterator of the discv5 library used by Prysm is able to it iterate over **only 3-4 nodes / second.** , which is a huge difference.

<@498331483732312075> 

Currently, I have no idea why. I'm curious to know if other clients have the same issue with Grandine, or if Prysm is the only one?

**manunlp** 14:37
`iterator` is our discV5 iterator. `iterator.Next` is called to find the next node.

**Without** Grandine - always about ~0.2, 0.3 ms / iteration):
```
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000242s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000366s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000326s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000297s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000236s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000270s
[2024-09-27 14:35:08.31]  DEBUG p2p: Iterating through nodes duration=0.000287s
```

**With** Grandine - either 0 ms/iteration (which is already suspisious), or ... 700 ms/iteration (which is huge):
```
[2024-09-27 14:31:31.22]  DEBUG p2p: Iterating through nodes duration=0.701454s
[2024-09-27 14:31:31.22]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:31.22]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:31.92]  DEBUG p2p: Iterating through nodes duration=0.701819s
[2024-09-27 14:31:31.92]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:31.92]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:32.62]  DEBUG p2p: Iterating through nodes duration=0.702008s
[2024-09-27 14:31:32.62]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:32.62]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:33.32]  DEBUG p2p: Iterating through nodes duration=0.700664s
[2024-09-27 14:31:33.32]  DEBUG p2p: Iterating through nodes duration=0.000000s
[2024-09-27 14:31:33.32]  DEBUG p2p: Iterating through nodes duration=0.000000s
```
[attachment: image.png]

**jtraglia** 14:44
This is the `Iterator::Next` function, correct?
https://github.com/prysmaticlabs/prysm/blob/003b70c34b04025e19afe7dffdd2b71350ad484c/beacon-chain/p2p/iterator.go#L26-L36

**manunlp** 15:06
Prysm <-> Teku issue

**barnabasbusa** 15:21
Some nimbus nodes started to produce orphaned blocks

**barnabasbusa** 15:21
and we dropped another 20% participation

**agnxsh** 16:07
Yep 1 and 4

**agnxsh** 16:08
Trying to push a fix by tonight

**agnxsh** 16:08
With the range issue fixed

**agnxsh** 16:10
Nimbus geth 1 and 3 are back on canonical

**agnxsh** 16:11
4 is most likely syncing

**agnxsh** 16:15
All seem recovered
[attachment: IMG_1596.png]

**agnxsh** 16:15
But I think that orphan must be due to a disconnection because of the range issue

**agnxsh** 16:21
I’m just waiting for a nimbus geth 4 proposal to go right 😀

**agnxsh** 16:29
Lh geth 1 forked

**dmitriishmatko** 20:58
Do I understand it correctly that `dataColumnSidecar.getSszKZGCommitments()` is empty? We have all logic and I'm a bit confused where the leak could happen, going to write a test

**dmitriishmatko** 21:26
Teku DataColumnSidecar validation issue

**jimmygchen** 21:58
FYI We’re looking into a stuck sync lookup issue in LH - as we’ve noticed some stuck lookups across LH nodes


### 2024-09-30

**barnabasbusa** 07:48
Any clients have any new branches/updates to their existing branches that I should be rolling out? We are still at around 50% participation.

**manunlp** 08:08
Will have a new version today that will, hopefully:
- Fix (or more precisely, workaround) the discv5 issue with Prysm when there is Grandine in the peers
- Fix the issue Prysm has regarding initial synchronization

==> Hopefully, Prysm should be green again at the end of the day

**dmitriishmatko** 20:57
we are adding API similar to blobsidecars to Teku, I think it's straightforward
[attachment: image.png]

**dmitriishmatko** 22:06
is checkpoint sync working? I'm gettting this
```
java.io.FileNotFoundException: File 'https://checkpoint-sync.peerdas-devnet-2.ethpandaops.io/eth/v1/beacon/deposit_snapshot' not found
```

**manunlp** 22:26
Is there a way to directly access the beacon API of a beacon node in the devnet?

There is https://beacon.peerdas-devnet-2.ethpandaops.io/, but it is a load-balancing proxy.
I see in Ethereum node inventory `beacon_uri` such as https://rpc.lighthouse-geth-1.peerdas-devnet-2.ethpandaops.io, but it requires credentials.
(cc <@412614104222531604> )


### 2024-10-01

**samcm** 00:37
Is there a way to directly access the

**samcm** 00:41
is checkpoint sync working? I'm gettting

**jimmygchen** 04:54
what's the use case of this endpoint? for checkpoint syncing?

**dmitriishmatko** 08:03
yeah, to avoid downloading deposit receipts

**dmitriishmatko** 08:03
I forgot that it's not common yeah, and we should work without it

**manunlp** 11:26
When trying to sync Prysm super node from scratch, I have some issues:
Example:
```
[2024-10-01 13:04:11.07] DEBUG initial-sync: Peer did not returned all requested data columns missingColumns=[2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100 101 102 103 104 105 106 107 108 109 110 111 112 113 114 115 116 117 118 119 120 121 122 123 124 125 126 127] peer=16Uiu2HAm8D4RoWPbyTMU396VcqqDfGvmwthL2fBtJcL8NHiCpWLq requestedColumns=all requestedCount=64 requestedRoot=0xf2a0be5cdc7e2ec4372965efcd3bc47547153a64f30684948ac1d5211c581e14 requestedStartSlot=896 slot=947
```

`16Uiu2HAm8D4RoWPbyTMU396VcqqDfGvmwthL2fBtJcL8NHiCpWLq` is `nimbus-geth-5` (super node, currently synced.)

So, Prysm requests all the 128 columns  to  `nimbus-geth-5` with `columnsByRange`.
When responding, `missingColumns` are missing (everything is missing but columns 0 and 1).

The parameters of the by range request are `startSlot=896`  (finalized slot) and `count=64`.

Also, when I try to use the corresponding beacon API:
```
https://bn.nimbus-geth-5.peerdas-devnet-2.ethpandaops.io/eth/v1/beacon/blob_sidecars/947
```

I get:

```
{
  "data": []
}
```

cc <@785811170387951616>

**agnxsh** 11:29
Looking into it, currently blob sidecars beacon api won’t return anything, because it’s disabled

**agnxsh** 11:30
So you get 0 1 and thats it right? Okay a similar issue from Lodestar as well. Need to investigate further. Thanks for reporting 🙏

**manunlp** 11:31
Yes I got 0 and 1 only.

**agnxsh** 11:31
Okay

**agnxsh** 11:33
I made some changes yesterday I think they haven’t reflected yet on devnet 2, I’ll try and sync super prysm on an all nimbus supernode network and report back

**agnxsh** 11:35
There is most likely an issue in the data column grouping conditions I think. Will enable some logging around there

**g11tech** 12:16
<@412614104222531604> i have just build a new lodestar build to add more cleaner and clear debugging logs which can be useful in someone who wants to debug the issues pointed by me, could you update the image on the devnet anyway

**barnabasbusa** 12:22
cce193b is rolling out

**agnxsh** 17:44
did any of the client teams who retransmitted Grandine's invalid data column sidecars, had kzg inclusion proof verification implemented in gossip validation, and still retransmitted? i notice Nimbus had it implemented for quite some time, and yet it retransmitted. trying to iron out the cause

cc <@792822129019584562> <@425907307621122049> <@466006586477772831>

**g11tech** 17:53
we have the validation, also need to check why it happened

**g11tech** 19:14
fyi: have also found an issue in lodestar serving of finalized datacolumns, will fix and update image

**dmitriishmatko** 19:57
We have all spec validations, no clue why this happened. If anybody have this datacolumnsidecar saved, it would be very helpful. We've added an API to download it next time, but it's already pruned I guess

**agnxsh** 19:58
Then the question is what extra did Prysm check that we didn’t 🤔 because then the network would look totally different

**agnxsh** 19:59
Maybe just checked for zero len before sending for inclusion check

**manunlp** 20:00
We implemented the spec.
The test which failed when Grandine gossiped a data column sidecar message for an block without a blob was this one:

> [REJECT] The sidecar's `kzg_commitments` field inclusion proof is valid as verified by `verify_data_column_sidecar_inclusion_proof(sidecar)`.

**agnxsh** 20:01
Yes

**agnxsh** 20:01
The fun fact is all of us wrote that as well

**agnxsh** 20:01
😂😂😂😂

**manunlp** 20:01
Not sure the network would look different. The block itself was totally valid actually.

**agnxsh** 20:02
Because I believe we would all disconnect grandine?

**agnxsh** 20:02
As in the participation would look different

**manunlp** 20:02
Normally in such a case however, Grandine should have been disconnected from all other clients.
Here, Prysm disconnected all other clients...

**agnxsh** 20:02
Exactly

**dmitriishmatko** 20:03
we have it for a month
and there are some reference tests for inclusion proof verification, we pass them all
[attachment: image.png]

**agnxsh** 20:03
Same

**manunlp** 20:03
Weird

**manunlp** 20:15
So, what happened in Prysm during the Grandine issue:

When receiving a data column message, spec verifications are executed.
1. There is one called [SidecarInclusionProven](https://github.com/prysmaticlabs/prysm/blob/96f4b7d8cb178a1457311fe24b7d38f5782cbb72/beacon-chain/verification/data_column.go#L243-L252).
2. This function calls [VerifyKZGInclusionProofColumn](https://github.com/prysmaticlabs/prysm/blob/96f4b7d8cb178a1457311fe24b7d38f5782cbb72/consensus-types/blocks/kzg.go#L50-L77) with the data column sidecar.
3. This function calls [leavesFromCommitments](https://github.com/prysmaticlabs/prysm/blob/96f4b7d8cb178a1457311fe24b7d38f5782cbb72/consensus-types/blocks/kzg.go#L141-L150) with the commitments of the data column sidecar.
The output of `3.`  (the leaves) what an empty array (or more precisely an empty slice in go jargon).

The fact that the leaves were empty caused `GeneratTrieFromItems` to return on error, bubbling up to a gossip message rejection.

**dmitriishmatko** 20:17
Here it is, not pruned yet
[attachment: slot_37.json]

**manunlp** 20:19
```json
{
            "index": "0",
            "column": [],
            "kzg_commitments": [],
            "kzg_proofs": [],
            "signed_block_header": {
                "message": {
                    "slot": "37",
                    "proposer_index": "3426",
                    "parent_root": "0x6d3091dae0e2a0251cc2c0d9fef846e1c6e685f18fc8a2c7734f25750c22da36",
                    "state_root": "0x715f24108254c3fcbef60c739fe702aed3ee692cb223c884b3db6e041c56c2a6",
                    "body_root": "0xbea87258cde49915c8c929b6b91fbbcde004aeaaa08a3ccdc3248dc62b0e682f"
                },
                "signature": "0xb4c313365edbc7cfa9319c54ecba0a8dc54c8537752c72a86c762eb0a81b3ad1eda43f0f3b19a9c9523a6a42450c1d070556e0a443d4733922765764ef5850b41d20b4f6af6cc93a70eb1023cc63473f111de772315a2726406be9dc6cb24e67"
            },
            "kzg_commitments_inclusion_proof": [
                "0x792930bbd5baac43bcc798ee49aa8185ef76bb3b44ba62b91d86ae569e4bb535",
                "0xcd581849371d5f91b7d02a366b23402397007b50180069584f2bd4e14397540b",
                "0xdb56114e00fdd4c1f85c892bf35ac9a89289aaecb1ebd0a96cde606a748b5d71",
                "0x9535c3eb42aaf182b13b18aacbcbc1df6593ecafd0bf7d5e94fb727b2dc1f265"
            ]
        },
```

Empty `column`, empty `kzg_commitments`, empty `kzg_proofs`

**agnxsh** 20:20
ahh

**agnxsh** 20:20
awesome

**manunlp** 20:20
(same for indices 1 to 127)

**agnxsh** 20:20
basically need a zero len check before sending for inclusion proof ver

**agnxsh** 20:21
this can be modified in the spec

**agnxsh** 20:21
should be

**dmitriishmatko** 20:22
and test added

**agnxsh** 20:24
fixed 🙂

**agnxsh** 20:26
do we check kzg proof first or inclusion proof first?

**agnxsh** 20:26
because if we checked kzg proof first

**agnxsh** 20:27
then it wouldn't go till inclusion

**jtraglia** 20:28
The spec doesn't define the order of checks

**jtraglia** 20:29
To be clear. It's a list but they are not required to be in that order.

**jtraglia** 20:31
But yeah good idea, if you do the `verify_data_column_sidecar_kzg_proofs` check first I think it will catch this.

**agnxsh** 20:31
exactly

**dmitriishmatko** 20:39
if it's rejected on any rule, it's not passed further

**dmitriishmatko** 20:39
and it fails to pass inclusion prroof in our code

**jtraglia** 20:39
Yeah. `verify_data_column_sidecar_kzg_proofs` needs a another check.

**dmitriishmatko** 20:40
so it was not verified before distributed

**jtraglia** 20:40
To ensure there's at least one column/commitment/proof.

**agnxsh** 20:40
Exactly

**dmitriishmatko** 20:40
anyway, this doesn't pass, so we have a bug
[attachment: image.png]

**jtraglia** 20:46
Hmm. Could you share the whole thing, just so I can double-check it?

**jtraglia** 20:46
But it's unlikely that you made a copy/paste mistake.

**jtraglia** 20:47
<@531934490826768418> would that ~~be true~~ pass for prysm?

**dmitriishmatko** 20:48
I see that we have only kzg proof check on req/resp, so it arrived on req/resp probably, not by gossip

**dmitriishmatko** 20:49
https://github.com/zilm13/teku/commit/d7f0db7d1956f657fbceadc0e60a43d4b570c079

**jtraglia** 20:50
Are you saying that your resp handler doesn't check the inclusion proof?

**dmitriishmatko** 20:51
yeah, only kzg proof
https://github.com/zilm13/teku/blob/506db116a818c6fcb356630708a5b2bfae6feee1/networking/eth2/src/main/java/tech/pegasys/teku/networking/eth2/rpc/beaconchain/methods/DataColumnSidecarsByRootValidator.java#L27

**dmitriishmatko** 20:51
the question is why did we request it

**dmitriishmatko** 20:51
when we know that block has 0 commitments

**jtraglia** 20:51
Hmm it _should_ check the inclusion proof though.

**jtraglia** 20:51
[attachment: image.png]

**dmitriishmatko** 20:52
nice storming, thank you!

**dmitriishmatko** 22:01
Still no guess why did we request it, but made pr to fix req/resp validation according to the spec.
We had logic that if someone requests DataColumnSidecar from us, and we don't have it, we try to get if from network, but I think we removed it. If not, it's the reason why we decided to request it.

**nishant0** 23:09
We got this in gossip though from teku. Is there a possibility teku will skip validating the inclusion proof if there are no commitments ?


### 2024-10-02

**jimmygchen** 01:19
are you requesting it with DataColumnsByRoot?

**jimmygchen** 05:47
I think the problem is it's possible to generate a valid proof for an empty `kzg_commiments` list

**jimmygchen** 05:48
not entirely sure, that seems to be why we' missed this check

**jimmygchen** 06:09
I'm not sure how we can revive devnet-2, given that nodes on the network serve the invalid columns over RPC, so it's not possible to sync. Any ideas?

**jimmygchen** 06:16
I've added a fix in Lighthouse, but feels like something that should be in the gossip rules too -  doesn't look like it's covered by verifying the inclusion proof?

**jimmygchen** 06:24
This one posted by <@531934490826768418> seems to have passed the check
https://discord.com/channels/595666850260713488/1252403418941624532/1290770184876982433

**nishant0** 06:24
Sorry even with the inclusion proof being verified, shouldn't the kzg proof be invalid ?

**agnxsh** 06:24
yes same for Nimbus, it passed

**jimmygchen** 06:24
There is no Kzg Proof

**jimmygchen** 06:24
we passed empty inputs to KZG lib, kzg library returns true or Ok

**nishant0** 06:25
ok that seems like a/the bug

**jimmygchen** 06:25
yeah it was a good bug found early lol

**jimmygchen** 06:26
i think we could relaunch once this bug is fixed by all clients other than Prysm?

**jimmygchen** 06:26
we've got a fix in LH

**agnxsh** 06:49
<@531934490826768418> is this log specific to root or range as well?
[attachment: image.png]

**jimmygchen** 07:13
<@412614104222531604> please use this LH branch when/if we relaunch devnet-2
https://github.com/ethpandaops/eth-client-docker-image-builder/pull/200

Not sure if we can recover - unless we manually fix the datebase 🙈  or add a some logic to ignore invalid sidecars during sync.

Will wait for <@531934490826768418> though, I think he said he wants to look into something on the current devnet-2

**barnabasbusa** 07:14
I'm happy to do a relaunch if everyone is onboard.

**manunlp** 07:41
This log happens when prysm requested a data column by root RPC request, and when it received the response.

**agnxsh** 07:41
thanks

**manunlp** 07:44
Why do you think we can't recover?
Yesterday Prysm was able to resync from scratch 2 full nodes.
In the current version deployed on the devnet, there is still a random bug that should be quickly fixed (that's why the third full node is still not synced).

About super nodes, it *seems* some data columns are not retrievable at all from other super nodes peers.
(I would like to have a solid proof the issue does not come from Prysm.)

I'm not against restarting a new devnet from scratch, but I think that, if it is possible to recover, we really should try to recover it.

**manunlp** 07:46
> unless we manually fix the datebase 🙈  or add a some logic to ignore invalid sidecars during sync.
About Grandine's block, why do you need to check for sidecars if a block has no commitment at all?

**jimmygchen** 07:46
I think the issue is we don't accept invalid sidecars during sync and most nodes other than Prysm serves invalid sidecars.

**jimmygchen** 07:47
does Prysm just ignore invalid sidecars from RPC responses?

**jimmygchen** 07:48
Because we get them back on RPC responses - if a peer returns any invalid sidecar, we discard the entire response and penalise the peer

**manunlp** 07:50
I see. So we do downscore the peer. (But we de-activated the peers ban due to RPC bad response ATM.)
Yes, in this case, we filter out invalid sidecars from RPC responses.

And in this case, because Grandine's blocks do not have commitments at all, we do not need to use these invalid sidecars.

**manunlp** 07:50
(Grandine's blocks are actually totally valid.)

**dmitriishmatko** 08:00
Damn, we shouldn't gossip what we got by req/resp, still more questions than answers

**nishant0** 08:01
Is it possible your case is the same as lighthouse ? Where an inclusion proof of 0 commitments was verified and the same for kzg

**nishant0** 08:01
You could technically generate a valid inclusion proof for non-existent commitments

**dmitriishmatko** 08:02
I wrote the test with this DataColumnSidecar, it doesn't pass inclusion verification

**dmitriishmatko** 08:03
that was guess, but it doesn't answer all questions now

**dmitriishmatko** 08:10
verify == true??

**dmitriishmatko** 08:11
What's wrong with my DataColumnSidecar?

**dmitriishmatko** 08:11
damn, I hoped support desk could help me

**dmitriishmatko** 08:12
yeah, please
do I need to provide all validator private keys to solve it?

**dmitriishmatko** 08:47
We have found a bug in our inclusion proof test with this real fixture 
We were using minimal configuration which has probably different generalized index (or maybe other difference)
With mainnet spec it passes verification in Teku too. So we just need a rule of >0 commitments in gossip validator.

**nishant0** 08:50
Given how many clients ran into this, we should have some sort of spec test for it. Not sure how to do it since this is purely used in gossip validation. cc <@415109946682769408>

**dmitriishmatko** 08:52
does it make sense to add assert before this line?
what could go wrong?
it could be tested in reference tests if we add it in inclusion proof verification function 
https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md?plain=1#L96

**nishant0** 08:56
Not against it, since we are specifically verifying data columns in the method rather than a generic inclusion proof of a field in the block

**dmitriishmatko** 08:59
but it's correct empty list inclusion proof to be honest

**dmitriishmatko** 09:00
I'd be happy with separate validator rule, we always cover it with tests. But there will be no reference tests in this case

**nishant0** 09:01
Its not a generic method but ` verify_data_column_sidecar_inclusion_proof` . I think its valid to assert that a column has a non-zero number of commitmenets

**agnxsh** 09:02
does there exist any external libp2p tool that helps in testing req/resp 🙂

**agnxsh** 09:02
maybe something in the wishlist

**nishant0** 09:03
we have internal tools to test this but no formal network testing infrastructure for all clients

**barnabasbusa** 09:52
EIP-7742
[attachment: 95cwly.png]

**manunlp** 11:28
I try to sync from genesis the 3 Prysm super nodes.
All 3 nodes are stuck are the same spot:

Reason: These 3 nodes cannot get from any peer data column `96` of slot `22347`.
[attachment: image.png]

**manunlp** 11:28
`nimbus-geth-1`:
```
[2024-10-02 10:57:46.42] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAmD9YcFpZtCMi26W22odX5oDjEeagRuELSFz49njzfZ1xF requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

`nimbus-geth-3`:
```
[2024-10-02 10:57:46.90] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAkvUg7k6CzKZbidxD9vn5UqffkYZEs7ZU4R2KnJwT84uGB requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

`nimbus-geth-5`:
```
[2024-10-02 10:57:50.52] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAm8D4RoWPbyTMU396VcqqDfGvmwthL2fBtJcL8NHiCpWLq requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

**manunlp** 11:29
`lighthouse-geth-1`:
```
[2024-10-02 10:56:15.03] DEBUG initial-sync: Data columns by range - peer did not returned any data columns columns=all count=4 items=512 peer=16Uiu2HAmM1dyjaACfAJ5c1rQQV2jBtMuu1z2jLsWdmh97fgEJARq start=22347
```

`lighthouse-geth-5`:
```
[2024-10-02 10:57:51.55] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAm5opVzT6qyAVoas6bVJzbuRyvWG7XKSFt9xdYzXoMZmrH requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

**manunlp** 11:29
`teku-geth-1`:
```
[2024-10-02 10:56:13.39] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAmD9YcFpZtCMi26W22odX5oDjEeagRuELSFz49njzfZ1xF requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

`teku-geth-3`:
```
[2024-10-02 10:57:46.89] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAkwvLhVBWiB1JQ811tQWVrhrHmwMNFsd2T4H7bwSZUtTvG requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

`teku-geth-5`:
```
[2024-10-02 10:57:44.62] DEBUG initial-sync: Peer did not return all requested data columns missingColumns=[96] peer=16Uiu2HAkvg3E4eRhkWH24XnYvsd5LmqBtKUBZdiu5mS18Ewo1ZBX requestedColumns=all requestedCount=4 requestedStart=22347 root=0x1026245406550ebe69d7f0ee62cdb2f5b91cc987faea2bde115d0d480a790a78 slot=22347
```

(All other super nodes are down according to dora).

I'll double check if the issue does not come from Prysm, but if LH, teku and nimbus team have an easy way to check if they effectively have these columns in DB, it would be great 🙂

**agnxsh** 11:30
> I'll double check if the issue does not come from Prysm, but if LH, teku and nimbus team have an easy way to check if they effectively have these columns in DB, it would be great 
hopefully the fix is building now

**agnxsh** 11:31
i noticed a check that Nimbus skipped checking before persisting head block + sidecars in the db

**agnxsh** 11:31
that is implemented now, not sure if the net 2 is recoverable

**manunlp** 11:32
Are you talking about Grandine's invalid gossip messages?

**agnxsh** 11:32
yes

**agnxsh** 11:32
i think it is linked to that

**agnxsh** 11:33
else all 3 clients won't mess up range serving the the same column

**agnxsh** 11:33
at the same slot

**barnabasbusa** 11:33
is there a way we can verify that the invalid gossip messages gonna be dropped?

**agnxsh** 11:33
literally the validation rules

**agnxsh** 11:34
that was being discussed above

**manunlp** 11:34
All grandine's block are valid actually.
Only gossiped messages are not.

==> If a client serves an invalid data column RPC message, just ignore it.
And grandine's block do not have commitemnts, so invalid data columns are not needed at all

**barnabasbusa** 11:34
I mean is there a way we can repro the issue and validate that client impl is correct?

**barnabasbusa** 11:34
or just an additional consensus spec test would cover all these?

**manunlp** 11:35
It is on my todolist to add a hidden prysm flag that produces invalid data columns. (A little bit like `--withdraw-data-columns`)

**manunlp** 11:35
==> Clients should reject the columns.

**agnxsh** 11:37
it might be possible that the block grandine produced was valid, but column 96 at that slot, wasn't any column at all, but as we all validated it and persisted it we 3 claim it's a column, which is why prysm thinks it is an actual column as well while syncing, and asks for it, and we return an empty container?

**agnxsh** 11:37
correct me if i'm wrong

**agnxsh** 11:38
i don't see a way other than this where 8 images can't serve the column

**barnabasbusa** 11:38
I think it might be very difficult to recover from this error

**manunlp** 11:39
For column 96, Slot 22237 is a LH block, not the same issue

**agnxsh** 11:39
ohhhh

**manunlp** 11:40
https://dora.peerdas-devnet-2.ethpandaops.io/slot/22347

This one has blobs 🙂

**manunlp** 11:41
Is this `hopefully the fix is building now` still relevant?

**agnxsh** 11:41
nope, i don't think so 🙂

**agnxsh** 11:41
if it's not grandine

**agnxsh** 11:41
:))))

**agnxsh** 11:42
lh might have some issue extracting dc sidecars

**agnxsh** 11:42
but if it perfectly does so for other slots

**agnxsh** 11:42
the issue in itself is a mystery

**jimmygchen** 12:24
let me see what's in the db

**g11tech** 12:38
have fixed the issue and updated the logs to be more meaning ful in debuggings in latest peerdas image, if anyone is interesed to spin it up for testing/debugging

**jimmygchen** 12:53
So I looked at the logs of `lighthouse-geth-2`, it sent out column 96 successfully during proposal. However the node itself is a fullnode so it doesnt store that column locally. I suspect the peers that received them may no longer be on the same chain?

**barnabasbusa** 12:53
I can roll it out to devnet 2

**jimmygchen** 12:54
I try to sync from genesis the 3 Prysm

**barnabasbusa** 12:55
couldn't you do reconstruction of that column?

**manunlp** 12:57
Yeah definitly. Prysm currently does not reconstruct during initial sync.
BTW, during initial sync for supernodes, requesting only 64 columns and reconstruct the 64 others may be more efficient than requesting 128 columns.

**barnabasbusa** 13:04
what’s the cost of reconstruction in terms of cpu cycles ?

**jimmygchen** 13:04
around 200ms for 1 blob i think? similar to computation IIRC

**barnabasbusa** 13:04
that feels expensive

**barnabasbusa** 13:06
unless you can parallelize it nicely

**jtraglia** 13:15
That's with a single core. You can reconstruct data/proofs for multiple blobs in parallel. So for a system with 16 cores, you could reconstruct 16 blobs in 200ms too. The rust KZG lib has better parallelization support though & can reconstruct 1 blob's data/proofs in ~70ms (on my system with 16 cores) with parallelization.

**jimmygchen** 13:15
yes you can

**jimmygchen** 13:15
....70ms now!?? is this with default precomputation config?

**jimmygchen** 13:16
we only need one supernode in the network, your machine

**barnabasbusa** 13:16
could you do bulk reconstruction of a whole epoch in parallel for example? 192 blobs worst case.

**jtraglia** 13:16
Ha keep in mind this is for a single row. And yes, default precomp (wbits=8).

**jtraglia** 13:17
[attachment: image.png]

**jtraglia** 13:18
Yes, I believe so. Each reconstruction is independent of each other.

**jimmygchen** 13:19
is compute proof from blob still 150ms? or has it been brought further down too?

**jtraglia** 13:20
For me, it's 145ms. But that's probably because my CPU core is at a slightly higher clock.

**jtraglia** 13:20
[attachment: image.png]

**jtraglia** 13:20
(ignore the regression, I tested wbits=15 previously)

**jtraglia** 13:47
To be clear, I think a `DataColumnSidecar` with zero length column/commitments/proofs should be considered invalid. But we should also add an `assert len(sidecar.kzg_commitments) > 0` check to `verify_data_column_sidecar_inclusion_proof`. I'm going to work on a spec PR with these fixes today.

**manunlp** 14:42
`lighthouse-geth-5` and `teku-geth-3`, you'r the only super nodes live on the devnet.
Be strong!
[attachment: image.png]

**manunlp** 14:44
The whole future of Ethereum is on your shoulders.

**jimmygchen** 23:17
Is it still worth reviving it now we've identified the main issue (missing invalid sidecar check)? 
The database of those nodes storing the invalid sidecars are kinda corrupted, i'm not sure if it's worth adding logic to ignore invalid sidecars to revive the devnet, thoughts?


### 2024-10-03

**jimmygchen** 00:33
kinda interested in how the fork choice looks like, is it a lot of work to deploy forky for this devnet?

**jimmygchen** 00:36
oh nvm it's deployed 
https://forky.peerdas-devnet-2.ethpandaops.io/

**jimmygchen** 00:37
i dont see any data, maybe the BN that its connected to is dead? 😅

**jtraglia** 02:34
Made this PR: https://github.com/ethereum/consensus-specs/pull/3953

**nashatyrev** 06:52
Was doing sync with Teku from my local machine yesterday, and it appeared that prysm and lodestar nodes mostly don't return any columns (we are requesting by root). Any ideas why? 
Here is the stats parsed from our logs for the sync from 0 to 20000 block: 
```
Total requests: 15543, unresponded: 49
<b990507a>: requests: 821, columns: 204/7858
<c2c6eead>: requests: 1074, columns: 281/9832
<c411c06e>: requests: 1032, columns: 283/9542
bootnode-1: requests: 624, columns: 2585/5127
grandine-geth-3: requests: 1175, columns: 6033/10240
grandine-geth-5: requests: 952, columns: 3310/8932
lighthouse-geth-1: requests: 964, columns: 6766/6766
lighthouse-geth-3: requests: 1050, columns: 3270/9822
lighthouse-geth-5: requests: 1154, columns: 10049/10049
lodestar-geth-1: requests: 251, columns: 0/2332
lodestar-geth-3: requests: 1089, columns: 27/10023
lodestar-geth-5: requests: 983, columns: 24/8977
prysm-geth-1: requests: 975, columns: 221/9085
prysm-geth-3: requests: 1145, columns: 0/10234
teku-geth-3: requests: 1168, columns: 9865/9865
teku-geth-5: requests: 1037, columns: 9160/9160
```
`requests` : `data_column_sidecars_by_root` request count
`columns` : [total columns requested] / [columns responded]

**barnabasbusa** 07:46
Was doing sync with Teku from my local

**barnabasbusa** 10:28
Please vote if you want a relaunch of devnet 2.

**agnxsh** 10:32
yes but not yet

**agnxsh** 11:41
nimbus columns by range issue fixed 

thanks <@531934490826768418> <@792822129019584562> for reporting

**agnxsh** 11:44
will test prysm's `initial-sync` once and reconfirm

**agnxsh** 12:37
lodestar range req <> super nimbus working well
[attachment: image.png]

**nashatyrev** 15:33
A bit off topic Lodestar issue: ENR field `syncnets` is encoded as `Bitvector[64]` instead of `Bitvector[4]` . Have noticed that from numerous parse exceptions in out log

**barnabasbusa** 15:36
<@792822129019584562> ^

**g11tech** 16:25
ahh ok will check it out


### 2024-10-04

**barnabasbusa** 06:54
Looks like all nimbus and grandine nodes got stuck on slot [60691](https://dora.peerdas-devnet-2.ethpandaops.io/slot/60691).

**agnxsh** 07:07
i think that is not uncommon at all

**agnxsh** 07:07
the historical data has been corrupted

**barnabasbusa** 07:08
I could try to resurrect some of the nodes with checkpoint syncing from some that are at head.

**agnxsh** 07:09
on a side note, should we reconstruct as we supernode sync, would probably not rely on other supernodes that heavily? any thoughts?

cc <@792822129019584562> <@466006586477772831> <@531934490826768418> <@425907307621122049>

**agnxsh** 07:10
1 suggestion for relaunch, can we have a 1:2 supernode:fullnode ratio this time?

**barnabasbusa** 07:11
should we keep the same number of nodes, or should we just increase the number of fullnodes?

**agnxsh** 07:12
x supernodes 2x fullnodes

**barnabasbusa** 07:17
Our current node breakdown is 1:1

We have 3 sup : 3 fullnode

Do we want to have:
1. 3sup:3full - current 
2. 3sup:6full
3. 4sup:8full
4. 3sup:10full 
5. something:else?

**jimmygchen** 07:50
If we have more fullnodes - we can better test networking and sync. Enough supernodes gives us more stability though so we don't keep relaunching. It may be useful to keep the same amount of supernodes but bump up fullnodes?

**agnxsh** 07:51
yes

**agnxsh** 07:51
+1 on that

**barnabasbusa** 07:55
we would need 32 well engineered full nodes to have full subnet coverage

**jimmygchen** 08:13
Yeah, we’re probably not ready for network without supernodes

**jimmygchen** 08:15
We haven’t got a chance to work on our peer selection logic, so it’s hard to get full coverage with the current peer count.

**barnabasbusa** 08:24
Tried to revivew a couple of nodes with checkpoint sync, but it all failed due to the fact that the last finalized epoch was so long ago. I think we gonna need to do a relaunch, and won't be able to recover. <@531934490826768418> have you now finished all your debugging? Can we do a relaunch today?

**barnabasbusa** 08:24
cc: <@466006586477772831> <@785811170387951616> <@792822129019584562> <@425907307621122049> <@498331483732312075>

**manunlp** 08:26
I have a PR in progress, should be merged in a few hours max.
Is it ok to wait for this PR before relaunch?

**barnabasbusa** 08:27
please cast your vote: https://discord.com/channels/595666850260713488/1252403418941624532/1291660528556445779

**barnabasbusa** 09:04
Current images used:
Anyone needs these updated (other than prysm) ? 
```
default_ethereum_client_images:
### Consensus layer clients
  lighthouse: ethpandaops/lighthouse:unstable-2792705
  lodestar: ethpandaops/lodestar:peerDAS-513bccc
  nimbus: ethpandaops/nimbus-eth2:pdsync-87ed912
  prysm: ethpandaops/prysm-beacon-chain:peerDAS-f29c6a9
  prysm_validator: ethpandaops/prysm-validator:peerDAS-df42f37
  teku: ethpandaops/teku:nashatyrev-das-b3320d2
  grandine: ethpandaops/grandine:hangleang-feature-das-2c2f74b
```

**nashatyrev** 09:55
Current images used:

**manunlp** 10:28
<@412614104222531604> , go for relaunching the devnet with Prysm `ae626d5bb2a714c30499b29b09cd2a85eaaa435d`.

**barnabasbusa** 10:30
I'll at the same time yeet devnet 2. If anyone has any problems with that, please let me know in the next hour.

**barnabasbusa** 10:34
building

**barnabasbusa** 11:50
Devnet 3 launched `# 2024-Oct-04 11:33:43 AM UTC`

**barnabasbusa** 11:50
Setting up tooling right now

**barnabasbusa** 11:56
https://peerdas-devnet-3.ethpandaops.io

**barnabasbusa** 11:58
Devnet 2 has been killed ☠️

**barnabasbusa** 12:08
<@531934490826768418> looks like prysm nodes have processed a deposit, while nobody else has

**barnabasbusa** 12:08
https://grafana.observability.ethpandaops.io/d/MRfYwus7k/nodes?orgId=1&var-consensus_client=All&var-execution_client=All&var-network=peerdas-devnet-3&var-filter=ingress_user%7C%21~%7Csynctest.%2A&viewPanel=33

**barnabasbusa** 12:08
I wonder if you have some bug in your metric:`beacon_processed_deposits_total`

**barnabasbusa** 12:08
highly doubt anyone has already done a quick deposit 😄

**manunlp** 12:18
I did not know we have a deposit contract for devnets.

**barnabasbusa** 12:19
we have it of course

**barnabasbusa** 12:19
anyone can roll out deposits whenever

**manunlp** 12:21
OK fun!
[attachment: image.png]

**manunlp** 12:23
But BTW, it also means that a malicious actor could deposit enough ETH to spin a a lot of validators, then keep these validators offline and so force the network to be in un-finalized mode. (But probably the humanity is better than that.)

**parithosh** 12:25
on the devnet? 😄

**parithosh** 12:26
yeah they theoretically could, but weak incentives to try 🙂
and we can always bump up the hash rate required in the pow faucet

**manunlp** 12:29
I don't find in logs any line like that with `deposits=1`
```
[2024-10-04 12:27:19.06] DEBUG blockchain: Synced new block block=0xbd91b019... chainServiceProcessedTime=25.131839ms dataAvailabilityWaitedTime=4.429µs deposits=0
```

==> We probably have an issue with the metric.

**barnabasbusa** 12:29
or just disable the faucet altogether if we see that this is happening

**parithosh** 12:31
isn't the network still really new? if so, and peerDAS doesnt have EIP-6110, i guess we're still voting on the deposit?

**parithosh** 12:31
or yeah the metric was init-ed at 1 instead of 0

**manunlp** 12:33
The metric was init-ed at 0, then switched to 1.
(Don't know why ATM.)

**manunlp** 12:33
[attachment: image.png]

**parithosh** 12:36
probably the deposit that was being made is now voted upon? and prysm updates the metric before voting is done?

**parithosh** 12:37
qq does prysm not impliment `/eth/v1/beacon/deposit_snapshot`?

**manunlp** 12:38
(peer: `16Uiu2HAmMH3TEs1WxdkNEM6FgvzmafawZMFNGxeZXFtKZPQB2bhn`)
[attachment: image.png]

**manunlp** 12:38
<@785811170387951616> : Prysm received columns by root requests for blocks without commitments

**manunlp** 12:39
(`columns<i> = all`  means the 128 columns)

**manunlp** 12:47
I cannot find where, will check with the team internally.

**manunlp** 12:48
(thanks for raising this)

**agnxsh** 12:55
fixed pushed triggered

**manunlp** 12:56
what do you mean?

**agnxsh** 12:56
as in i have fixed it, the image is building

**agnxsh** 12:56
forgot adding that check

**agnxsh** 12:56
idk why

**agnxsh** 12:56
i recently refactored the quarantine logic, might have missed

**agnxsh** 12:59
seems like a supernode, managing the quarantine cache based on supernode or full node is a bit complicated, but turns out i missed adding the commitments len check

**agnxsh** 12:59
:))

**agnxsh** 13:00
does anybody pre compute `get_custody_columns` once and accesses it globally xD ?

**agnxsh** 13:00
like on boot

**g11tech** 15:50
yes lodestar should be good for relaunch

**g11tech** 15:50
ahh lol nice

**g11tech** 15:52
yes we do that, have sort of a custody config object we work with

**g11tech** 15:54
no blobs on the network yet i guess

**barnabasbusa** 17:20
tx fuzz, blob fuzz, blob spamming started

**barnabasbusa** 17:20
any new version I should roll out? - currently on 513bccc

**barnabasbusa** 17:59
looks like since I started spamming nimbus has been forking away <@785811170387951616>

**agnxsh** 18:00
i saw

**agnxsh** 18:00
fixing


### 2024-10-05

**hangleang.eth** 00:56
does the devnet also include this spec PR? https://discord.com/channels/595666850260713488/1252403418941624532/1291226898038259806

**agnxsh** 06:51
Yes

**barnabasbusa** 13:34
looks like some grandine peers decided to peer with themselves only
[attachment: Screenshot_2024-10-05_at_15.34.33.png]

**manunlp** 14:10
Or maybe all other clients decided to disconnect those 3 grandine peers?
(Will look in Prysm logs later to see who disconnected who)


### 2024-10-06

**manunlp** 20:57
Fork party 🎉


### 2024-10-07

**hangleang.eth** 07:29
looks like some grandine peers decided

**barnabasbusa** 09:28
Fork party 🎉

**manunlp** 22:03
I continue the https://discord.com/channels/595666850260713488/1292591633782800385/1292964305079369809 discussion here, since it's the main issue of the devnet.

**manunlp** 22:06
I have a very interesting case:
At slot [15341](https://dora.peerdas-devnet-3.ethpandaops.io/slot/15341), `prysm-geth-2-arm`  (Full node) proposed a block.
It broadcasted all the data columns, but received 8 invalid data columns, for the same slot, from Nimbus and Lodestar.
Logs: https://gist.github.com/nalepae/4a0b9a2c71402235d11ef90150eb7691

**agnxsh** 22:26
i suspect the messages from nimbus has been generated during broadcasting reconstructed columns. but can this cause so many multiple forks?

**agnxsh** 22:27
i have been a bit weary about it for a while

**agnxsh** 22:27
because if it were from proposed ones, the clients would have complained way earlier

**manunlp** 22:28
Well, even if nimbus broadcasts invalid messages, the rest of the network should be resilient to these messages.
(At least rejecting them, and possibly disconnect nimbus peers)

**agnxsh** 22:28
exactly

**manunlp** 22:29
Actually I'm wondering if Prysm (which seems to be the only one fully live and fully in one fork client) is not the only client which did not do something correctly.

**manunlp** 22:29
(like accepting invalid stuffs)

**agnxsh** 22:29
i think the length mismatch is not checked by some of the clients while checking rpc responses

**agnxsh** 22:30
i think the length checks should be independently included as a part of `inclusion proof check` as well, if it is not yet cc <@592004585506340885>

**agnxsh** 22:31
or, all clients should verify inclusion proof as well as verify dc sidecar kzg proof in checking responses from rpc

**agnxsh** 22:34
that's because if incorrect dcs are reconstructed then they might just be persisted to db as well, and if they are persisted to db as well, they might as well be collected as an rpc response via some other client, and ignored/ not-so-satisfactorily verified

**agnxsh** 22:37
this plan might hurt the latency tho

**manunlp** 22:48
Hum interesting. The specification of  [by root](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyroot-v1) only requests to check `verify_data_column_sidecar_kzg_proofs` and not `verify_data_column_sidecar_inclusion_proof`.

(But Prysm verifies both on `byRoot` RPC response. That *could* explain why Prysm is still alive.)

**agnxsh** 22:49
exactly

**agnxsh** 22:49
🙂

**agnxsh** 22:52
well atleast the bug helps refine the spec 🙂

**manunlp** 23:01
Well I spoke a little bit too fast, the spec exactly tells:
> Before consuming the next response chunk, the response reader SHOULD verify the data column sidecar is well-formatted, **has valid inclusion proof**, and is correct w.r.t. the expected KZG commitments through verify_data_column_sidecar_kzg_proofs.

==> `has valid inclusion proof` is what we translated in prysm by "run the `verify_data_column_sidecar_inclusion_proof` function"

**agnxsh** 23:03
In that case the spec is indeed accurate

**manunlp** 23:03
Should the `SHOULD` be replaced by a `MUST`?

**manunlp** 23:10
https://github.com/ethereum/consensus-specs/pull/3963


### 2024-10-08

**barnabasbusa** 08:14
But I’m still a bit curious why this broke the network. 
All other clients should have just rejected the block and only nimbus would have forked away.

**barnabasbusa** 08:14
and if this is an issue, wouldn’t any malicious clients be able to break the network if other clients are also susceptible to this “attack”?

**barnabasbusa** 08:15
changing the spec makes sense tho non the less

**dapplion** 09:03
<@199561711278227457> <@412614104222531604>  raising again the petition to have a log aggregator running on peerdas devnet. greping through individual nodes is a very time consuming process compared to how agile the LH team debugs things in live devnets that we have our own infra with a log aggregator

**manunlp** 09:19
Yeah I agree. However,  on devnet 2, all columns were invalid. Here, depending on your peers, you may see column `n` valid, while an other peer (connected to nimbus) may see column `n` invalid.

I see 5 cases:

**1. Super node**
1.a. All 128 columns are valid ==> OK
1.b. > 64 columns are valid ==> Reconstruct ==> OK
1.c. < 64 columns are valid ==> Ignore the block, then, eventually rejoin the main fork if the main fork succeeded to get/reconstruct all 128 (valid) columns ==> OK

**2. Full node**
2.a All 8 columns are valid ==> OK
2.b Some columns are invalid ==> Ignore the block, then, eventually rejoin the main fork if the main fork succeeded to get/reconstruct all 8 (valid) columns ==> OK

In all cases, the network should recover IMO.

**barnabasbusa** 10:20
Looks like all prysm nodes are up to head, and proposing blocks, and mostly everyone else has fallen behind.

**manunlp** 10:26
Yeah Prysm got through the storm for this devnet, with some Teku and Lodestar nodes

**dmitriishmatko** 15:51
Teku checks this on req/resp and lengths too

**dmitriishmatko** 15:53
shouldn't we call new https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#verify_data_column_sidecar on reqresp too? We will not request index greater than number of columns but other checks looks good

**jtraglia** 17:05
Yes, we should update the spec so that's more clear.


### 2024-10-10

**manunlp** 10:13
For information (maybe it could be useful for other clients as well), I'm currently trying to understand why Prysm  sync is so slow when data columns are involved (data columns by range requests).
I did some measurements.

Requesting a big data columns by range (`128 columns * 64 blocks`) takes around `8 seconds` to a lodestar node. That's a really big request: `8192 items.`
Then, running `verify_data_column_sidecar_kzg_proofs` (cKZG) for the retrieved columns takes  an additionnal 25 seconds.

KZG verification really hurts the speed of initial syncing.

**barnabasbusa** 10:15
maybe your node being rate limited by lodestar?

**barnabasbusa** 10:15
got any metrics for these syncing from other nodes?

**manunlp** 10:16
No I mean the issue here is not really the request time, but the additional time needed to verify the KZG proofs of the columns.

**manunlp** 10:16
(25 seconds)

**barnabasbusa** 10:16
can you only progress to the next batch if you finish verification?

**barnabasbusa** 10:16
can you not shove the verification in the background?

**barnabasbusa** 10:17
is this on kurtosis or on devnet?

**hangleang.eth** 10:19
I think grandine and lighthouse has rate limiting on 32 blocks per request on that type of request: https://github.com/hangleang/eth2_libp2p/blob/feature/das/src/rpc/config.rs#L117

**manunlp** 10:19
> can you only progress to the next batch if you finish verification?
[The spec](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyrange-v1) say so:

> Before consuming the next response chunk, the response reader SHOULD verify the data column sidecar is well-formatted, has valid inclusion proof, and is correct w.r.t. the expected KZG commitments through verify_data_column_sidecar_kzg_proofs.

For sure, we could parallelize a bit (like requesting batch 2 while processing batch 1), but, at the end of the day, we still need to verify all the ZKG proofs before declaring the block as available. So it won't change much.

**manunlp** 10:20
Yeah thanks, but again the issue here is not really the request, but the time needed to verify the proof.

**manunlp** 10:20
> is this on kurtosis or on devnet?
devnet

**barnabasbusa** 10:20
should is not a must 😄

**barnabasbusa** 10:20
assume its correct, and verify in the background ?

**manunlp** 10:21
> should is not a must
I think it `should` should be actually a `must` IMO

**barnabasbusa** 10:22
checkpoint syncing would require you to verify all the previous blob's kzg commitment then before you could attest on the next slots?

**barnabasbusa** 10:23
or is this only true for forward sync?

**manunlp** 10:24
Only true for forward sync.
I mean, if you start for a checkpoint, it remains true for all blocks between the checkpoint and the head. (So not so many blocks.)

**barnabasbusa** 10:27
is it really a problem then?

**barnabasbusa** 10:27
most ppl gonna checkpoint sync - as its also considered to be the safer option

**manunlp** 10:28
Yeah, probably not so a big problem so

**barnabasbusa** 10:29
lh for example expects an explicit flag if you want to enable "unsafe - forward syncing"

**barnabasbusa** 10:30
thats why I think generally speaking if you are forward syncing you should be able to yolo sync then verify after.

**barnabasbusa** 10:30
But we might have a different opinion on this

**manunlp** 10:32
> But we might have a different opinion on this
Actually I'm not sure of the consequences. Maybe <@592004585506340885> can help?

I'm wondering what is the worst impact if no node at all runs the `verify_data_column_sidecar_kzg_proofs` during sync.
(aka my `should` should be a `must` comment in [this PR](https://github.com/ethereum/consensus-specs/pull/3963)

Could this lead, in the worst case (for example when trying to recover for a long period of un-finalization) to finalize a block with an invalid KZG proof?

**manunlp** 12:11
Proposal from Potuz: When syncing from genesis, do not run those checks for finalized blocks, but only for un-finalized ones.

**barnabasbusa** 12:20
it sounds better from him ? 😄

**manunlp** 12:21
Sorry it is what you did propose?

**barnabasbusa** 12:21
not exactly, was thinking of just doing it in the background

**barnabasbusa** 12:21
his idea is a lot better indeed 😄

**manunlp** 12:23
(Also, about the speed of verification, it seems we do **not** verify by batch, so a significant speedup may be possible here.)

**jtraglia** 12:25
Gm. I'm not totally sure of the worst case. My initial worry is if there were a large number of syncing validators and 1/3+ were tricked into thinking some data is available when it wasn't. But since most data should come from gossip which must verify the proofs, I'm not sure how practical that would be. I will think about it more.

**jtraglia** 12:29
Slow data column kzg proof verification

**nashatyrev** 13:38
Lodestar team: when requesting columns by range (in particular around slot 16700) from Lodestar nodes  I'm getting the following error: 
`[Code 2] RESPONSE_ERROR_SERVER_ERROR: dataColumnSidecar index=0 dataIndex=-1 not custodied`

**hangleang.eth** 14:05
Same from grandine

**sauliusgrigaitis** 14:06
<@498331483732312075> likely means that the same error is seen when Grandine requests colums by range from Lodestar

**hangleang.eth** 14:07
I wonder what does that mean

**nashatyrev** 14:34
Also wondering about some prysm nodes, they are returning empty list of columns (by `by_range` request) for the slots I've tested `16544 - 16699`. 
The nodes not returning any columns: `1-arm`, `2`, `2-arm`, `4`, `6`
The nodes returning expected columns: `1`, `3`, `3-arm` , `5`
All the prysm nodes on the same chain at the moment, so it looks weird they are doing differently

**manunlp** 15:07
Which columns exactly?
Do you have some time of requests so I can check in logs?

**nashatyrev** 15:07
Here is what I've found from Teku nodes: they forked on the slot `16566` (epoch `517`). 
I believe some other client nodes did the same (at least all Grandine nodes)

Super nodes `1`,`3`,`5` considered the block `16566: 0xe983cf..6a6a` as not available and proceed on the fork which is 'main' at the moment. 
The justified epoch on this chain is still `515`

Full nodes `2`, `4`, `6` successfully sampled the block `16566: 0xe983cf..6a6a` and proceed on another fork which made the epoch `517` justified. 
While these nodes are still importing blocks from the 'main' chain they are not reorging to it due to lower justified epoch

**nashatyrev** 15:10
It was about 30-60 mins ago. If you need exact time I can repeat the test and check the time

**manunlp** 15:11
With exact time I can look into logs what Prysm node did exactly. (I log incoming requests.)

**barnabasbusa** 15:12
all `-arm` nodes are fullnodes btw.

**nashatyrev** 15:14
Probably I was requesting all columns from full nodes and they are returning nothing instead while I was expecting them to return all the columns they are custodying...

**manunlp** 15:14
They should return all columns they have, so at least all columns they custody. (unless the node is not synced, which is not the case.)

**nashatyrev** 15:15
But then why `prysm-3-arm` returned `7` (?) columns

**manunlp** 15:15
If not, it's a bug.

**manunlp** 15:16
You asked for all columns, and `prysm-3-arm` only returned `7` ?

**nashatyrev** 15:16
Yep

**manunlp** 15:16
That's not normal. Yes if you have some timestamp it could help me a lot.

**nashatyrev** 15:17
Oh sorry, not `7` but 1 column with index `7`
```
### DasScan: prysm-geth-3-arm
      Slot 16544: 726703..0a42 <~ a2cfad..6f5c, columns: (len: 1) [7]
      Slot 16545: <empty>
      Slot 16546: <empty>
      Slot 16547: 6d3706..b0b3 <~ 726703..0a42, columns: (len: 1) [7]
      Slot 16548: d65f0b..59eb <~ 6d3706..b0b3, columns: (len: 1) [7]
      Slot 16549: e0edef..bafc <~ d65f0b..59eb, columns: (len: 1) [7]
      Slot 16550: <empty>
      Slot 16551: <empty>
      Slot 16552: a4cfe8..0842 <~ c939b7..6420, columns: (len: 1) [7]
      Slot 16553: f73533..6198 <~ a4cfe8..0842, columns: (len: 1) [7]
      Slot 16554: <empty>
      Slot 16555: 036a4f..a282 <~ f73533..6198, columns: (len: 1) [7]
      Slot 16556: d38028..d02d <~ 036a4f..a282, columns: (len: 1) [7]
      Slot 16557: 8df7a9..d0de <~ d38028..d02d, columns: (len: 1) [7]
```

**nashatyrev** 15:17
Ok, let me repeat the experiment...

**nashatyrev** 15:19
May be you are just taking first N column indexes from the request, where N is the custody column count?

**manunlp** 15:21
It should node. The implementation should respond all columns we store among all the requested columns. (So, just skip non stored but requested columns.)

**manunlp** 15:24
So, for example, when we receive a by root request, we print this log:
```
[2024-10-08 06:33:08.84] DEBUG sync: Serving data column sidecar by root request columns0=[123 125] custody=[13 122 123 125] peer=16Uiu2HAmCqgFe5ybSSX7R65umdpzCioTrKM1ZMytognWG2yNEWZM root0=0xf506f309d839d93cd7d1b7b47d00bc5ef5e5d5425d6f243088aeef5aaf1608d6
```

When we receive a by range request, we print this log:
```
[2024-10-08 06:23:11.60] DEBUG sync: Serving data columns by range request count=32 custodyColumns=[13 122 123 125] remotePeer=16Uiu2HAmLHh6oHUdfxcgFeNQJavbYZFNQXBKpEs2iRxB9ra7JUv6 requestedColumns=[122] startSlot=17024
```

**nashatyrev** 15:29
```
2024-10-10 19:27:17.998+04:00 | DEBUG | das-scanner | Requesting columns from slot 16563 from prysm-geth-3-arm
2024-10-10 19:27:18.420+04:00 | DEBUG | das-scanner | Requesting columns from slot 16565 from prysm-geth-3-arm
```

**nashatyrev** 15:31
It is probably a similar issue with Lodestar

**manunlp** 15:32
Is it 15:27 UTC?

**nashatyrev** 15:32
Yes

**manunlp** 15:33
What's your PeerID? `16Uiu2HAmRpdbFUR9CqBXXeA5XtkD5GYgLFUFExhYgmdsXi9W2BzX`?

**manunlp** 15:34
What columns did you request? What did you effectively receive?

**manunlp** 15:34
Is it by root? by range?

**nashatyrev** 15:41
Yes, it's me. 
I've requested all columns `0,1,2,...,127` by range. I've received just a single column with index `7`


### 2024-10-11

**nashatyrev** 09:52
Note: For Lodestar full nodes requesting exact custody columns by range works fine. Requesting all columns `[0..127]` results in the error mentioned

**agnxsh** 14:53
Reconstruction issue by Nimbus is fixed now.
[attachment: image.png]


### 2024-10-12

**fradamt** 16:39
Wondering if anyone agrees that it would make sense to have a functional devnet with supernodes only, before moving on to having regular full nodes


### 2024-10-14

**nashatyrev** 09:02
Makes sense to me. May be have validator supernodes + non-validator full nodes (probably with a larger custody like 16-32 subnets)?

**manunlp** 09:54
I think it depends on *why* the devnet is non functional today.
==> Will it help to have supernodes only?

**fradamt** 10:01
It may not have anything to do with there being non supernodes, but it seems hard to be sure, and it's certainly strictly easier to get something working with only supernodes, as a whole category of possible problems is avoided.

**fradamt** 10:03
Like, to me it feels beneficial to just resolve any bugs that have nothing to do with partial availability, and once that's settled then move on to figuring out partial availability, with the knowledge that any new problem that shows up is most likely due to it

**sibkatya** 13:06
Hey <@466006586477772831> I've noticed this metric failing `data column sidecars verified for gossip`
https://github.com/sigp/lighthouse/blob/f3a5e256da6f18fd019478c66419f6f07d98d64d/beacon_node/beacon_chain/src/beacon_chain.rs#L2148
[attachment: Screenshot_2024-10-14_at_15.02.20.png]

**jimmygchen** 13:23
I guess because everything is failing, as shown on the "Column processing failures" chart on the right.
I've found a few issues with out node on devnet-3 (mostly single block lookup related), but haven't got a chance to look deeper or fix them yet

**sibkatya** 13:25
<@498331483732312075> Grandine is 0 for both metrics, at least for supernodes

**jimmygchen** 13:31
For us most issues are related to our sync logic and recoverability from forks. I think it *may* relate to the numbers of supernodes but we just need to look into why LH is non functional today like Manu said - will try to find some time this week, sorry I've been a bit behind with devnets with other stuff going on rn

**hangleang.eth** 13:34
which metrics did you refer to?

**sibkatya** 13:40
`beacon_data_column_sidecar_processing_requests_total`, `beacon_data_column_sidecar_processing_successes_total`

**sibkatya** 13:42
And I see only supernodes
[attachment: Screenshot_2024-10-14_at_15.41.16.png]

**nashatyrev** 15:27
With out Teku current split (full v.s. super nodes) it would definitely help. 
I would also may assume that we may end up with a solution when a validating node _must_ be a supernode

**fradamt** 16:18
At least in theory there's no reason why this should be the case, unless reconstruction is not fast enough. And even if it were not fast enough, this should only have a small effect in a network where *most* of the stake is held by nodes that download everything. Most proposals and most attesting weight would behave as if there was no sampling, and there should only be temporary deviations of full nodes which are quickly resolved as soon as reconstruction happens.

**manunlp** 19:09
The network has 33.333...% of super nodes, 66.666...% of full nodes.

In the [devnet](https://dora.peerdas-devnet-3.ethpandaops.io/forks), 33.333...% (6/18) of synced nodes are super nodes. 
I'm not sure if it can prove anything, but at least the proportion of synced super nodes wrt. synced full nodes is exactly the same than the proportion of super nodes wrt. full nodes in the network.


### 2024-10-15

**hangleang.eth** 07:21
`beacon_data_column_sidecar_processing_

**barnabasbusa** 07:37
Teku-geth-5 sending inconsistent datacolumsidecars with an invalid index, according to nimbus:
```
WRN 2024-10-15 07:36:31.165+00:00 Received data columns is inconsistent      topics="syncman" data_columns_map=||||||||| request=78003:4@4140 peer=16U*Pha3Q2 direction=forward msg="DataColumnSidecar: invalid index" peer_speed=265492.0 index=12 peer_score=1000 sync_ident=main
```

**barnabasbusa** 07:37
`16U*Pha3Q2` - teku-geth-5

**agnxsh** 07:45
Elaborating on this couple of hours later, thanks for the headsup

**barnabasbusa** 08:13
same for teku-geth-1
```
WRN 2024-10-15 08:13:27.084+00:00 Received data columns is inconsistent      topics="syncman" data_columns_map=||||||| request=78178:2@12566 peer=16U*uZAcZU direction=forward msg="DataColumnSidecar: invalid index" peer_speed=185958.0 index=6 peer_score=1000 sync_ident=main
```

**barnabasbusa** 08:14
and same for teku-geth-3:
```
WRN 2024-10-15 08:13:27.160+00:00 Received data columns is inconsistent      topics="syncman" data_columns_map=||||||| request=78176:2@12571 peer=16U*XBkeqi direction=forward msg="DataColumnSidecar: invalid index" peer_speed=192202.0 index=2 peer_score=1000 sync_ident=main
```

**dmitriishmatko** 08:15
are we proposers for these datacolumns?

**barnabasbusa** 08:15
and it looks like these teku supernodes are indeed up to the head

**barnabasbusa** 08:16
everyone is a proposer

**dmitriishmatko** 08:16
i mean these broken only

**barnabasbusa** 08:16
[attachment: Screenshot_2024-10-15_at_10.16.32.png]

**barnabasbusa** 08:16
all of them seem broken

**barnabasbusa** 08:16
nimbus just trying to sync off of teku supernodes

**barnabasbusa** 08:16
and it can't

**barnabasbusa** 08:17
I don't even see which slot this is meant to be at

**agnxsh** 08:19
Getting more verbose logging by tonight

**barnabasbusa** 08:20
<@425907307621122049> have you been able to sync teku from genesis to head lately?

**dmitriishmatko** 08:21
I think <@425567222635954178> tried it recently
I'm on transitioning of PeerDAS to Pectra

**nashatyrev** 09:49
I had synced a supernode 4-6 days ago and all went smoothly
I'll start a supernode sync shortly (with Teku peers only) and check whether it works now.

**jimmygchen** 09:59
peerdas

**jimmygchen** 11:50
this is definitely not my password

**jimmygchen** 12:05
Daylight saving changes has affected and will some timezones in Oct/Nov
- For Australia, meeting time changed from 8pm to 9pm 😪 
- For East US (EDT) it would become 5am instead of 6am 😴 
- For most of europe it's probably fine as it's around mid day
- Asia mostly not affected by DST

Does this time still work for most people that have been joining the call? I think it EDT are most impacted, 5am seems way too early. I don't know if we have anyone at EDT, but shifting an hour later would be quite difficult for my timezone.

**jtraglia** 12:21
Who from the US normally joins the call? It’s too early for anyone outside of the east coast even now. Personally I’m fine with reading the notes afterwards. If anything I suggest shifting the call time so it’s more comfortable for Australia/Europe, as it seems like most peerdas devs are currently there.

**nashatyrev** 12:24
Just synced Teku supernode successfully. Need mode debug info from Nimbus, to track the issue

**agnxsh** 12:26
Working on it….

**agnxsh** 13:22
> ### The following data column sidecars, where they exist, MUST be sent in consecutive (slot, index) order.
does teku obey this? same question for prysm? cc <@531934490826768418> 
[ref](https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyrange-v1)

**agnxsh** 13:28
or are we just checking if we received all column sidecars, and verifying them against the block header, followed by kzg proof and inclusion proof?

**agnxsh** 13:35
this should be specific to responding to a columns by range request

**sibkatya** 14:08
PeerDAS Breakout Room follow up - metrics specs discussions

PeerDAS (prioritized): https://github.com/ethereum/beacon-metrics/pull/14

Gossipsub and libp2p: https://github.com/ethereum/beacon-metrics/pull/13

**sibkatya** 14:10
PeerDAS dashboard is available in Kurtosis as well, if you need to test the metrics locally

https://github.com/ethpandaops/ethereum-package/blob/main/static_files/grafana-config/dashboards/peerdas-dashboard.json
[attachment: PeerDAS_metrics.png]

**nashatyrev** 17:15
Not sure to be honest... I'll check this

**agnxsh** 17:15
thanks, sure

**agnxsh** 17:48
nimbus syncing devnet 3 as well
[attachment: image.png]


### 2024-10-16

**manunlp** 07:42
Probably ok for slot, not ok for indices.

**agnxsh** 07:45
ah ok

**manunlp** 07:45
thanks for the report!

**agnxsh** 08:19
<@498331483732312075> grandine is asking a nimbus full node for all these columns in a range request
[attachment: image.png]

**agnxsh** 08:19
pretty sure it's not this nimbus' full nodes custody

**agnxsh** 08:20
[attachment: image.png]

**agnxsh** 08:20
can you check this

**agnxsh** 08:21
as you mentioned Metadata indeed doesn't populate at times in Nimbus, hoping to fix soon

**hangleang.eth** 08:54
thanks for reporting <@785811170387951616>, I found a few bugs on grandine by_range request, working on it now

**agnxsh** 08:56
no worries 🙂

**hangleang.eth** 08:57
created those [issues](https://github.com/hangleang/grandine/issues) in my fork as well

**agnxsh** 08:58
thanks

**dmitriishmatko** 12:19
<@415109946682769408> do you have notes from yesterday call? I missed it

**barnabasbusa** 12:20
<@466006586477772831> was jumping in for her, he might have some?

**hsiaowei** 12:21
we usually share in the DAS chat since that has bridge

**barnabasbusa** 12:22
oh lol there is a das channel 😂

**manunlp** 14:02
Is dora down?
[attachment: image.png]

**barnabasbusa** 14:15
checking

**pk910** 14:20
https://dora.pectra-devnet-3.ethpandaops.io/
This one?   Can you share the full error message incl. the stack trace?
It works fine on my side o.O

**barnabasbusa** 14:20
welcome ser to the <#1252403418941624532> channel 😄

**barnabasbusa** 14:20
its https://dora.peerdas-devnet-3.ethpandaops.io

**pk910** 14:21
ooh man,  autocomplete got me again -.-   yea I see 😄

**manunlp** 14:23
https://dora.pectra-devnet-3.ethpandaops.io/ works well for me, but it's not the one I want 🙂

**manunlp** 14:23
Now I have that:
[attachment: image.png]

**barnabasbusa** 14:33
should be up now again

**manunlp** 14:46
There is a "Yes, it's me" channel, so why not a das channel?
[attachment: image.png]

**dmitriishmatko** 16:44
We are rebasing Teku PeerDAS on the Pectra btw, sir, it's huge in our enterprise, doing it for more than a week and still don't see a finish line

**jtraglia** 17:33
We have a spec PR which does this. But we're waiting to merge it until pectra-devnet-4 is stable.
https://github.com/ethereum/consensus-specs/pull/3893

**barnabasbusa** 17:47
I think generally the longer we wait the harder it’s gonna get. So ideally in the next devnet we already use pectra base

**jtraglia** 17:49
How do clients feel about this? Should we target this for the next specs release?

**jtraglia** 17:50
We can chat about it tomorrow at ACDC. If so, we can merge that PR & make a release next week.

**barnabasbusa** 18:03
my main worry is that peerdas is so fragile, I just don’t wanna increase the complexity for no good reason. But the further the branches will go, the harder the rebase gonna get. - see verkle geth rebase for example.

**dmitriishmatko** 18:53
From my understanding CL clients are pretty stable in pectra already, there are more issues on EL side we are not going to interact with. Spec is still changing, yes, but it's ok, upstreaming week changes will be easy after merging 6 month of changes.

**agnxsh** 19:50
so for us, we're not planning to go for a direct rebase, because it would be insanely difficult for us to track features/fixes, given that we also have a fake deneb fork schedule, we are putting peerdas components into pectra one by one, every functional piece at a time, hence, that would take us no less than a month.

**agnxsh** 19:50
realistically

**agnxsh** 19:53
same as teku, i am parallely working on having the peerdas components into pectra as we speak, and to be honest, it is quite alot to ship.


### 2024-10-17

**agnxsh** 18:11
received a few data columns of most likely an orphaned block from `teku-geth-3` while syncing slot at `95392`, it says the data columns block header didn't match the actual block header, are you guys storing data columns for blocks that are non-canonical as well? <@425907307621122049>
[attachment: image.png]

**agnxsh** 18:12
> are you guys storing data columns for blocks are the non-canonical as well?
if so then it's normal

**agnxsh** 18:13
> The following data column sidecars, where they exist, MUST be sent in consecutive (slot, index) order.

this is NOT enforced in Nimbus atm

**agnxsh** 18:16
https://dora.peerdas-devnet-3.ethpandaops.io/slot/0x2fbaab021d22d69d351a467659923285df0a7981260cfa4e5d9e95f367595571

it's actually ok, `95392` was an orphaned block proposed by `lighthouse-geth-3`

**dmitriishmatko** 18:51
we store both canonical and non-canonical
we probably shouldn't return non-canonical in byRange response, but it's ok to respond with it in byRoot

**dmitriishmatko** 18:51
in byRange it's a bug I think


### 2024-10-18

**ralexstokes** 18:09
anyone opposed to merging this now?

https://github.com/ethereum/consensus-specs/pull/3893

**jtraglia** 19:32
We will wait until Monday afternoon to merge. Unless someone opposes.


### 2024-10-21

**hangleang.eth** 11:57
> Peers that are unable to reply to data column sidecar requests within the range data_column_serve_range **SHOULD respond with error code 3: ResourceUnavailable**. Such peers that are unable to successfully reply to this range of requests MAY get descored or disconnected at any time.

I wonder how other clients team handle this case? grandine respond empty in this case

**barnabasbusa** 12:15
wouldn't `empty`  response be incorrect?

**barnabasbusa** 12:16
as empty could mean that there was no data columns

**hangleang.eth** 12:34
that's make sense, so I have to handle this kind of case with this rpc error, and handle the response with the status code, instead of downscore and disconnect

**dmitriishmatko** 14:19
we have it in byRange, but I don't see it in byRoot
[attachment: image.png]

**nashatyrev** 15:10
Double checked Teku byRange: it returns sorted response (by slot + columns index) even if `column_indexes` are not sorted in request. May be you could log the exact request/response from Teku?

**agnxsh** 15:11
okay

**agnxsh** 15:12
thanks for checking


### 2024-10-22

**agnxsh** 09:15
the issue appeared on the nimbus full node side, the response checker was iterating 1 by 1, instead of the hopping through the custody columns, which is why the inconsistent messgae, but it has been fixed from our side as well

**agnxsh** 13:47
only for range
[attachment: image.png]

**sibkatya** 13:59
Hi guys, any thoughts and comments on this [PeerDAS metrics list](https://github.com/ethereum/beacon-metrics/pull/14) - verification, reconstruction, computation? 

I guess, `beacon_kzg_verification_data_column_single_seconds` and `beacon_kzg_verification_data_column_batch_seconds` could be confusing. 

Here is <@654267572107083777> comment on it (copied from PR):
`typically, single/batched verifications are an adaptive set of tactics used by the clients which depends on anticipated prevalence of failures which require rerunning verifications individually, for example, not per se something that's baked into how a protocol is set up. While the notional stated purpose of these is precisely to achieve a unified UX of sorts across CLs, even the happy paths here involve different batching sizes, which again depends on specific tradeoffs of latency/throughput/tolerance to single verification fallback/many other considerations. These might be difficult to interpret within one client over time, as well as across clients.`

Should we add them for monitoring to be sure kzg verification runs normally? Do all the clients use both single and batch?

**agnxsh** 14:05
> beacon_kzg_verification_data_column_single_seconds and beacon_kzg_verification_data_column_batch_seconds
we use this https://github.com/ethereum/c-kzg-4844/blob/main/bindings/nim/kzg.nim#L289-L313 and this is `verifyCellKzgProofBatch`, I don't think non batched cell kzg proof verification is exposed publicly, please correct me if i am wrong <@592004585506340885>

**agnxsh** 14:06
so i'm not sure how and where `beacon_kzg_verification_data_column_single_seconds` would fit in `nimbus-eth2`

**agnxsh** 14:10
https://github.com/ethereum/beacon-metrics/pull/14 here additionally, is `beacon_data_column_sidecar_processing_requests_total` anyhow congruent to persisted into the database successfully? cc <@564345498471759890>

**agnxsh** 14:11
or like saved post verification?

**agnxsh** 14:13
also, by `beacon_data_column_sidecar_computation_seconds` you mean when i compute data columns at the time of block proposal from blobs?

**sibkatya** 14:21
The idea is to exclude any losses during the data column gossip verification process,  so `processing_requests` before the verification should be equal to `processing_successes` after the verification

**tersec** 14:22
(can comment/clarify here on my GitHub comments if useful)

**jtraglia** 14:23
Correct. There is only batched cell verification. But you could give it a single column I suppose.

**sibkatya** 14:29
yep

**jtraglia** 16:53
What do you all think about renaming EIP-7594 to Fulu?
https://github.com/ethereum/consensus-specs/pull/3994

**jtraglia** 16:54
To get the Fulu ball rolling.

**barnabasbusa** 18:30
I’d personally hold off tbh

**barnabasbusa** 18:31
as I don’t think we have 100% committed for peerdas in fulu.

**jtraglia** 18:36
Hmm it feels like a sure thing to me. But maybe I'm too optimistic.

**dmitriishmatko** 21:06
I spent 6 months to stop confusing 7594 with 7954. Not sir.


### 2024-10-23

**agnxsh** 09:54
Nimbus is planning to use it's unstable branch for both Pectra and Peerdas from now on, which is why, if a new peerdas devnet is launched in the next couple of weeks, we would really like peerdas to be activated at Fulu, coming after Electra, in order to keep pectra and peerdas functionality separate, atleast till there are enough pectra testnet runs confirming that pectra is totally ok, and pectra and peerdas can co-exist in the same fork.

cc <@412614104222531604> <@199561711278227457> <@415109946682769408>


### 2024-10-24

**barnabasbusa** 07:27
maybe we can bring this up on acd call, but ideally probably a better topic for peerdas call next tuesday.

**jtraglia** 13:13
Let’s wait until Tuesday. Based on the reactions here, it seems too soon to move PeerDAS to Fulu. We can sit on that PR until we’re ready.

**agnxsh** 13:17
if not yet a _real fork schedule_, can we just replace the `EIP7594` phrasing, from upcoming releases, or from Kurtosis configs? Because real or not, too soon or not, we are treating it as an actual fork, post electra.

cc <@412614104222531604>

**barnabasbusa** 13:17
was that actually agreed on?

**agnxsh** 13:17
> from Kurtosis configs
preferably kt configs

**agnxsh** 13:17
atleast

**barnabasbusa** 13:17
no reason not to leave it as `eip7594_fork_epoch`

**barnabasbusa** 13:18
and then treat it as that fork

**barnabasbusa** 13:18
and we already can configure when we want to have eip7594_fork_epoch to be set

**barnabasbusa** 13:18
and it also has a `eip7594_fork_version` field in kt

**barnabasbusa** 13:19
so you can basically already test post pectra forks too

**agnxsh** 13:19
cool

**barnabasbusa** 13:20
You would just do something like:
```yaml
network_params:
  electra_fork_epoch: 1
  eip7594_fork_epoch: 2
  eip7594_fork_version: <whateveryouwant>
```

**agnxsh** 13:20
i'm asking to drop the eip7594 name

**agnxsh** 13:20
with fulu, in the config

**barnabasbusa** 13:20
fulu gonna trigger eof

**barnabasbusa** 13:20
question is, if we wanna complicate peerdas with eof + electra as well

**barnabasbusa** 13:21
I know eof shouldn't affect anything for peerdas

**agnxsh** 13:21
can we not do just `peerdas-as-fulu` for _just_ the devnets

**barnabasbusa** 13:21
but currently I just don't see that massive progression on peerdas's side where we could 99% say that peerdas will be ready to ship by fulu

**agnxsh** 13:21
check dm

**agnxsh** 13:39
adding a fork is quite the change for us, and if we add a temporary fork, it stalls us from merging, or even testing it on our own runners.

**agnxsh** 13:40
which is why we really want to stick with this setup
cc <@531934490826768418> <@792822129019584562> <@425907307621122049> <@466006586477772831> <@498331483732312075>

**dmitriishmatko** 15:51
I'm currently making it soft fork in electra.
If it will have fork version different to electra, it's another big work for me

**dmitriishmatko** 15:56
I'm ok to trigger it with fulu epoch if fork version == electra
otherwise we need extra time in Teku for this update

**dmitriishmatko** 16:03
Overall I think it makes sense as it will be definitely not a part of Electra. But I want to keep eip7594 fork epoch line to test soft forking. It could be == fulu epoch in all devnets, but it would be good to test new logic in Teku (and maybe other clients want  it too)

**agnxsh** 16:38
nimbus doesn't really have a structure to handle soft forks, so either everything in peerdas is named as EIP7594..., then we can parse that and assume it as FULU (because fundamentally our FULU fork schedule doesn't do anything else), or if it is actually named FULU, both epoch and version

**dmitriishmatko** 16:41
We didn't have it too, so we've added new functionality when moving PeerDAS to Electra (still in progress) and I'm curious to test it, it's interesting. PeerDAS supports soft-forking and it would be good to try it out and find how it could work.


### 2024-10-25

**agnxsh** 09:47
but would that be relevant to Teku's stable release?

**agnxsh** 09:47
i mean only if we somehow agree to activate pd as a soft fork on mainnet, no?

**dmitriishmatko** 12:27
we had this proposal and I want to test it

**nishant0** 12:58
From dora it appears all blocks are being missed. Seems like the explorer node might be on its own fork

**barnabasbusa** 13:30
dora is just trying to flip flop to the actual correct head

**barnabasbusa** 13:30
but I guess its did bad this time

**barnabasbusa** 13:38
is it possible that all prysm nodes have failed at some height?

**barnabasbusa** 13:38
it looks like they no longer sending updates to ELs

**nishant0** 14:35
The root cause is this crazy reorg

```
[2024-10-25 01:53:17.16] ERROR blockchain: Could not process slots to get payload attribute error=could not process slots: could not process deneb epoch: could not process registry updates: could not get active validator count: could not update committee cache: context deadline exceeded
[2024-10-25 01:53:17.16]  INFO blockchain: Called fork choice updated with optimistic block finalizedPayloadBlockHash=0x6250cb5cd6eb headPayloadBlockHash=0xc8ad3f87a7b9 headSlot=16575
[2024-10-25 01:53:17.17]  INFO blockchain: Chain reorg occurred commonAncestorRoot=0xd79e57606d6aebe6136d06d9ffe9ab146873cd307f19ee8e7035ef0d39896059 depth=131725 distance=131735 newRoot=0x2bb1b092deab8e546551ea8c85dc68cd007fd55ff42435b5a7e3c03c5fb0f639 newSlot=16575 newWeight=0 oldRoot=0xc0ecd36fd4e490877402b490e8b061fb687aefdf6643905a5f3b52e4f83700f7 oldSlot=148290 oldWeight=2160000000000
[2024-10-25 01:53:17.19] ERROR sync: Could not handle p2p pubsub error=could not update justified checkpoint: context deadline exceeded topic=/eth2/0d99d9c5/beacon_block/ssz_snappy
```
Look at the depth

**barnabasbusa** 17:08
~~depth~~ death

**barnabasbusa** 17:08
I think devnet 3 just died lol


### 2024-10-26

**nishant0** 01:45
Yeah no devnet is going to survive a reorg like that

**nishant0** 01:46
We should have tried to finalize sooner, it looks like it wasnt finalized for nearly a month


### 2024-10-29

**barnabasbusa** 10:02
peerdas larpers, the call is happening now! https://discord.com/channels/595666850260713488/745077610685661265/1300756877893959692

**barnabasbusa** 10:05
<@476250636548308992>  can you pls come ^

**barnabasbusa** 10:05
<@792822129019584562>  ^

**nishant0** 10:06
Sorry, I am on a flight now <@412614104222531604>  and about to take off. Manu is off for the next 2 weeks

**barnabasbusa** 10:07
anyone else from prysm could jump in for the call?

**barnabasbusa** 10:08
<@586161934425128960> <@1035747431461167125> anyone from lodestar team for peerdas?

**nishant0** 10:08
Most of the team wont be online till a few hours later. I can answer for anything once i land in 90 minutes

**barnabasbusa** 10:11
main question would be if prysm is ok to activate peerdas on fulu.

**barnabasbusa** 10:11
https://github.com/ethereum/consensus-specs/pull/3994

**jtraglia** 12:38
What do devs think about this PR by <@964433541813375036>? Is it ready to merge?
https://github.com/ethereum/consensus-specs/pull/3832


### 2024-10-30

**barnabasbusa** 01:21
shutting down devnet 3 first thing in the morning unless there are any objections.

**nishant0** 03:13
I think the initial objection was that it would add more work which would delay us from running a devnet with all clients. But given devnet-4 will be a big update( fulu + eip7742 ) and will possibly only be run at the end of november/first week of december it should be fine to have this and other bigger changes in.

**barnabasbusa** 10:03
devnet 3 is dead

**dapplion** 21:32
The root cause is this crazy reorg


### 2024-10-31

**tomi0x** 00:39
Hello <@412614104222531604> is there a way of testing a custom PR or feature branch against kurtosis....I am basically trying to run epbs tests against the electra fork

**barnabasbusa** 08:06
you can specify which docker image you want to run. cl_image parameter


### 2024-11-07


### 2024-11-10

**lightclient** 05:30
[attachment: image0.jpg]


### 2024-11-13

**jimmygchen** 03:18
Some notes on an adhoc breakout over lunch on monday, we discussed about adding some more logs and edge case testing in the next devnet
https://hackmd.io/@jimmygchen/B1TD7NkG1l


### 2024-11-18

**dapplion** 18:19
I had some informal chats throughout the week about full sending 2D now that we have an extra year.. Since we rely on supernodes to do reconstruction, the same assumption can be extended to 2D while we develop distributed reconstruction. We can use reqresp to sample over a (x,y) coordinate. Someone has a key obstacle I'm missing, or has a head-start on formalizing this direction?

**jtraglia** 23:39
A key obstacle would be the lack of a post-quantum KZG replacement that works with a 2D matrix. So if we decide to go full-das now, it would be much more difficult to swap out crypto schemes later on if necessary. For this reason, I believe we should stick with PeerDAS and try to develop a PQC replacement that works with full-das.


### 2024-11-19

**pawandhananjay** 00:34
I don't understand this argument. We already have a bunch of kzg infra today and that's what is we are using for peerdas.
Why would it be easier to swap out kzg after peerdas v/s after 4844? 
Not saying that we should do fulldas, just that crypto stuff doesn't seem to be a good reason to not do fulldas

**jtraglia** 01:00
No difference now vs PeerDAS. Big difference with FullDAS.

**jtraglia** 01:19
Cc <@862973562243252234> & <@427491045308235776>

**kevaundray** 07:29
One feature of KZG/elliptic curve commitments is that when you add two commitments together, you get something meaningful. So if i commit to value “a” to get the commitment “Ca” then i commit to value “b” to get the commitment “Cb” and then i add Ca to Cb, the result will be a commitment to “a+b”

You can contrast this to taking the sha256 hash of some value “a” and then take the sha256 hash of some value “b” . If you add the two hashes together, it is not equal to sha256(a+b)

The current post quantum solutions that we have in mind, also don’t have this homomorphic feature that kzg commitments have, and that fullDAS exploits. There are other inefficiencies with the current post quantum solutions like larger proofs sizes but this one would make it harder to switch from fullDAS to PQ fullDAS because it won’t be a simple drop in and replace in some opaque way

**kevaundray** 07:33
In Bangkok, there was also the idea to stop putting in non-PQ cryptography algorithms or those without a PQ alternative into the protocol after peerDAS — I think <@750602516613431366> has more information on what conclusions we came to if any

**kevaundray** 07:35
I have not looked at the most recent fullDAS proposal, but it might be more okay if we can hide the algebraic/homomorphic property of kzg behind the cryptography — I’m not sure

**kevaundray** 07:39
Re moving to fullDAS, imho something like this may make sense if the resources put towards peerDAS/DAS is increased since afaik, the current peerDAS is not yet stable


### 2024-11-20

**fradamt** 03:56
I don't think PeerDAS not being in Pectra should be a reason to make big architectural changes. It was needed yesterday and so far we don't have something working. Moreover, what would we actually get out of 2D that moves the needle in a first version? Things to consider:
- Are we going to not have subnet sampling at all and just shoot for peer sampling *in the critical path of attesting*? Imo there's 0 evidence that we are successfully going to ship a robust version of this next year, and I would't say that there is even a super clear idea of how this would be made robust enough in theory.
- If we are not going for peer sampling in the critical path, then 2D does not improve things at all *for validators*, at least not from a scalability perspective, because you would still need to get a few columns and/or rows to attest. It can allow for lighter full nodes that even today, but I don't think that meaningfully helps us to scale blob counts in a world where solo stakers exist and they are expected to attest.
- If we are going for peer sampling in the critical path, then even the current construction gets a very large scalability boost, because sampling loses the amplification factor. At that point, the bottlenecks to scaling blob count are elsewhere, e.g., data dissemination, EL mempool, distributed block building
- For distributed reconstruction, we would need row subnets and gossiping/requesting individual cells. By adding these, we could also get distributed reconstruction *in 1D* (in the current version), because you'd just be able to do reconstruction in the row subnets. The only difference is that there wouldn't be any vertical redundancy, so a failure of any single row subnet prevents reconstruction (see here https://ethresear.ch/t/subnetdas-an-intermediate-das-approach/17169/7?u=fradamt and here https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046#stages-at-a-glance-1). I think we can live with that, certainly for now.

**fradamt** 03:56
To summarize, imho 2D gives us two things: more robust distributed reconstruction (while it is *not* necessary for it) and cheaper sampling *for full nodes*. It could give us more (cheaper sampling for nodes with few validators), but to me betting on that seems like the wrong kind of ambitious. High risk of just delaying the whole thing for a while more, very low potential reward: let's even say we ship it, are we going to do so with 128 blobs? I really doubt we would, and the current 1D construction should be able to comfortably scale to 32 or even 64 blobs imho. Plus, getting cheaper sampling for validators means we have satisfactorily solved the problem of doing peer sampling in the critical path, at which point even 1D sampling would be much cheaper and the extra savings of 2D sampling don't really move the needle

**.asanso** 09:43
Having a timeline of PQ  Ethereum seems to be a really controversial topic right now and we are really far away to reach any consensus in the Research team (let alone if we open the discussion in the ACD calls :)).


### 2024-11-22

**manunlp** 08:02
Hey, I wrote a little primer for peerDAS: https://hackmd.io/@manunalepa/peerDAS
The original intent was to help Prysm's code reviewers, unfamiliar with peerDAS to understand peerDAS related PRs.

It may be useful for your teammates as well!


### 2024-11-26

**barnabasbusa** 08:31
peerdas-devnet-4 was supposed to be coming with the rebased spec on top of pectra-devnet-5. However, if there is some momentum in wanting to launch devnet 4 with previous spec version (same as devnet 3 was), please let me know. That way we could launch something this week, with the potential client fixes.

**barnabasbusa** 08:32
If some clients already rebased on top of pectra, then devnet-4 would probably launch in the middle of december.

**barnabasbusa** 08:35
cc: <@531934490826768418> <@688748669268132001> <@476250636548308992> <@931591385545584640> <@785811170387951616> <@425907307621122049> <@466006586477772831> <@498331483732312075>

**manunlp** 08:39
Do you have a kurtosis config example to run peerDAS on top on pectra?
(Prysm is rebased on top of pectra, but I would like to test pectra+peerDAS locally.)

**barnabasbusa** 08:39
do you wanna trigger together with pectra?

**barnabasbusa** 08:39
or after pectra?

**barnabasbusa** 08:40
is it now activated with fulu?

**barnabasbusa** 08:41
same fork version as pectra or a new one?

**manunlp** 08:49
I would like to locally test the same config that we are going to have in the next devnet.
So, I guess **not** with fulu (ATM).
For together with pectra or after pectra, and for the fork version, what have been decided?

**barnabasbusa** 08:51
```yaml
network_params:
  electra_fork_epoch: 1
  eip7594_fork_epoch: 1
  eip7594_fork_version: "0x60000038"
```

**barnabasbusa** 08:51
you could try this then

**hangleang.eth** 08:54
grandine has rebased on electra, which on a seperate branch

**barnabasbusa** 08:54
whats your branch name?

**hangleang.eth** 08:56
it is on my fork: https://github.com/hangleang/grandine/tree/rebase-peerdas, haven't push any updates, it is in locally

**dmitriishmatko** 09:03
I've a build in Teku which supports running anywhere on electra or fulu as a softfork
It's working in electra, not working in fulu yet, fixing
it has some issues in Electra too, but I hope will fix it on this week

**dmitriishmatko** 09:05
it should start with this one but have issues with 0 epoch yet

**dmitriishmatko** 09:08
fork is https://github.com/zilm13/teku/tree/das-electra

**dmitriishmatko** 09:19
(too early to test to my mind to be honest)

**barnabasbusa** 09:22
we don’t have a way to test electra genesis yet

**barnabasbusa** 09:22
so gotta activate it at epoch 1

**agnxsh** 09:23
Nimbus can be either the previous config as of now, otherwise we are putting it on fulu, as we talked before, we have no provisions to activate it at pectra, plus having a branch for peerdas as electra for us would also be unreasonably tiring.

I suggest we can test with peerdas as deneb, and wait until we all are ready for peerdas as fulu

**dmitriishmatko** 09:23
funny enough kurtosis working with these params:
```
network_params:
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  eip7594_fork_epoch: 1
  eip7594_fork_version: "0x70000038"
```

**barnabasbusa** 09:24
I think that’s incorrect state tho

**dmitriishmatko** 09:24
so make it 1 electra, 2 fulu?

**barnabasbusa** 09:24
Yeah

**dmitriishmatko** 09:26
I'd vote to start in electra or fulu
I'm spending a lot of time to upstream electra and peerdas in pectra peerdas branch

**agnxsh** 09:28
Can we do fulu?

**dmitriishmatko** 09:28
For Teku we are ok for both options, just not Deneb please

**barnabasbusa** 09:33
pls everyone get it working with:```yaml
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7594_fork_epoch: 2
  eip7594_fork_version: "0x70000038"
```

or 
```yaml
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
```

**agnxsh** 09:44
We can do the second one, but atleast by mid Dec

**agnxsh** 10:01
This can most likely work for us if we mimic eip7549 fork specifcs as fulu for us, but that’s also atleast mid dec

**dmitriishmatko** 10:04
could you just ignore
```
  eip7594_fork_epoch: 2
  eip7594_fork_version: "0x70000038"
```
?

**agnxsh** 10:05
Ahh i think we can

**dmitriishmatko** 10:06
we don't need version as we consider eip7594 as a soft fork but we definitely need  an epoch in config

**barnabasbusa** 10:06
<@931591385545584640> <@792822129019584562> anyone from lodestar able to give an update on the call?

**barnabasbusa** 10:07
<@785811170387951616> can you join the call?

**matthewkeil** 10:07
I'm not near the keys right now

**matthewkeil** 10:08
The disconnect logging was added and we are working on following forks correctly. Would need to speak with <@792822129019584562> for more info on that though

**agnxsh** 10:09
I’m afk till 28th morning

**dmitriishmatko** 10:09
<@412614104222531604> 
do we need any changes for this for the dora in fulu btw?
```
dora_params:
  image: ethpandaops/dora:peerdas-as-deneb
```

**barnabasbusa** 10:10
yeah dora doesn't support fulu spec yet

**barnabasbusa** 10:10
<@808969530608451584> could you please add support for peerdas with fulu as well?

**pk910** 10:11
is there anything more coming to the fulu specs  or is it just an alias for electra for now?

**barnabasbusa** 10:12
for not fulu should be just peerdas

**barnabasbusa** 10:12
and then later on it will add EOF but don't think that changes much on dora

**pk910** 10:12
eof is EL only so doesn't affect dora 🙂

**pk910** 10:14
but fulu is on top of electra, right?
that's similar to how we thread "peerdas" right now, which is just an alias for "deneb".
(talking about the block version,  so "just peerdas" doesn't help much :D)

**barnabasbusa** 10:14
yes

**barnabasbusa** 10:14
<@808969530608451584>

**barnabasbusa** 10:14
this is the idea


### 2024-12-05

**hangleang.eth** 05:43
<@412614104222531604> to follow up on this, do you have an image for fulu?

**agnxsh** 06:05
Nimbus doesn’t have yet, some pieces are left

**barnabasbusa** 07:16
don’t think we have any

**hangleang.eth** 07:41
ok, thanks

**dmitriishmatko** 09:22
dora is not crashing for me, just new fork label is not displayed, but you could still use without issues


### 2024-12-10

**jimmygchen** 07:14
Hi all, I might not be able to make the call tonight, sorry. I have been on leave so I don't have much to update. But looking forward to get back to this on Thursday.

<@498331483732312075>  identified an issue in Lighthouse where we penalise peers sending us columns after we perform reconstruction - this likely contributed to LH supernode peering issues. We'll submit a fix for this and retest. Thanks 🙏


### 2024-12-12

**dmitriishmatko** 20:27
<@412614104222531604> do we have FULU Kurtosis specced by #3994 already?

**barnabasbusa** 20:30
yes

**barnabasbusa** 20:30
mostly

**barnabasbusa** 20:30
are you seeing some issues ?

**dmitriishmatko** 20:31
no, just want to test
so just grab master?

**barnabasbusa** 20:34
Yes

**barnabasbusa** 20:34
https://github.com/ethpandaops/ethereum-package/pull/856/files

**dmitriishmatko** 22:13
Ok, testing.
FULU label is not present in Dora, after FULU start blocks are not present in Dora
Using Dora w/o any `dora_params`


### 2024-12-13

**parithosh** 06:20
could be that you need a branch, cc <@808969530608451584>

**abcoathup** 09:56
<@415109946682769408> did PeerDAS breakout #13 get cancelled as can't find a recording and the notes only have Jimmy's update?
https://ethereum-magicians.org/t/peerdas-breakout-13-december-10-2024/22157

**barnabasbusa** 10:00
we had this session, not sure if the notes were just lost

**barnabasbusa** 11:39
I'm trying to do some debugging of why some peers get disconnected from other peers, and it looks like the disconnect reason messages are still not available for most clients.

**barnabasbusa** 11:40
Could we please have this upstreamed in the latest stable releases too?

**barnabasbusa** 11:40
Gonna make everyone's life a lot easier to debug network related issues in the foreseeable future

**pk910** 11:51
yea, I'll gonna add a `fulu-support` image 🙂
If I got it right,  fulu blocks on consensus layer are currently following the same format as electra blocks, right?

**agnxsh** 12:24
>  fulu blocks on consensus layer are currently following the same format as electra blocks, right?
yes

**pk910** 12:34
can you try this? 🙂
```
dora_params:
  image: ethpandaops/dora:fulu-support
```

**dmitriishmatko** 14:16
is it correct version? `release=snapshot version=a14209d`

**pk910** 14:17
no, that's the master version

**dmitriishmatko** 14:18
looks like need to cleanup to make it in effect

**barnabasbusa** 14:18
kurtosis run would list the images that are being used

**barnabasbusa** 14:18
are you sure you are using the right config file?

**dmitriishmatko** 14:20
[attachment: image.png]

**dmitriishmatko** 14:20
trying full cleanup

**barnabasbusa** 14:21
you should see smth like:

**barnabasbusa** 14:21
[attachment: Screenshot_2024-12-13_at_15.21.37.png]

**barnabasbusa** 14:21
and here it should list `ethpandaops/dora:fulu-support`

**dmitriishmatko** 14:22
yeah it was master there, retrying with full cleeanup

**barnabasbusa** 14:22
also if you run your kurtosis run command with `--verbosity detailed` it shoudl show something like:
```
> add_service
>     name="dora"
>     config=ServiceConfig(image="ethpandaops/dora:latest",
```

**dmitriishmatko** 14:23
still wiring up master

**barnabasbusa** 14:24
checking we might have missed smth

**barnabasbusa** 14:25
Could you pls paste this here?

**dmitriishmatko** 14:26
```
% cat peerdas-super-plus-fulu.yaml 
participants:
  - el_type: geth
    cl_type: teku
    cl_extra_params: [
        --p2p-subscribe-all-custody-subnets-enabled
    ]
    cl_image: consensys/teku:develop
    cl_min_cpu: 2000
    cl_min_mem: 2000
  - el_type: geth
    cl_type: teku
    cl_image: consensys/teku:develop
    cl_min_cpu: 2000
    cl_min_mem: 2000
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
#snooper_enabled: true
global_log_level: info
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
#  - blob_spammer
dora_params:
  image: ethpandaops/dora:fulu-support

```

**dmitriishmatko** 14:27
where should I put verbosity, I'm getting error in each position?
`kurtosis run --enclave testnet github.com/ethpandaops/ethereum-package --verbosity --args-file peerdas-super-plus-fulu.yaml`

**barnabasbusa** 14:29
found the bug

**barnabasbusa** 14:29
rolling out a patch shortly

**barnabasbusa** 14:34
try again now pls

**dmitriishmatko** 14:44
Validating ethpandaops/dora:fulu-support
Validating badouralix/curl-jq

**dmitriishmatko** 14:47
Fulu label exists, let's wait 2 epochs

**dmitriishmatko** 14:59
[attachment: image.png]

**dmitriishmatko** 14:59
Thank you, everything looks good


### 2024-12-16

**manunlp** 16:56
How did you do that? Is it easily configurable in kurtosis?

**jtraglia** 17:28
Yes, very easy. Add `seconds_per_slot: 4` under the `network_params` section.

**manunlp** 19:22
Will be very useful for kurtosis tests with fulu only activated at the third epoch.

**manunlp** 19:27
<@412614104222531604> , sometimes I have some issues with goomy blobs, no blobs are spammed at all after a given slot. (cf attached logs.)

Context: I start 3 nodes, and I quickly stop the third one. (To eventually test sync with the stopped node.)
[attachment: message.txt]

**manunlp** 19:28
My kurtosis config:
```yaml
participants_matrix:
  el:
    - el_type: geth
      el_image: geth-custom:latest
  cl:
      - cl_type: prysm
        cl_image: prysm-bn-custom-image:latest
        vc_image: prysm-vc-custom-image:latest
        cl_max_mem: 4096
        count: 2
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --subscribe-all-subnets
          - --log-format=json
        vc_extra_params:
          - --log-format=json
      - cl_type: prysm
        cl_image: prysm-bn-custom-image:latest
        vc_image: prysm-vc-custom-image:latest
        cl_max_mem: 4096
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --log-format=json
        vc_extra_params:
          - --log-format=json
network_params:
  electra_fork_epoch: 1
  # eip7594_fork_epoch: 1
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:fulu-support
ethereum_metrics_exporter_enabled: true
```

**manunlp** 19:28
(Currently in Prysm, peerDAS is activated at electra)

**manunlp** 19:32
Additionnal info:
The blobs txs seem to stop when I stop the node, and to resume when I restart the node.
cf logs.

==> Maybe it could be possible the blob spammer is kinda dependant of my third node?
[attachment: message.txt]

**barnabasbusa** 20:56
cc <@808969530608451584>

**manunlp** 21:04
Also, running `docker restart goomy-blob-spammer--6603a4cfc6104ca8940140ec815e5ac3` seems to solve the issue.

**pk910** 21:49
yea, goomy can be getting stuck sometimes 😅 
restarting it will help in that situation 🙂  
but I'm also working on a fix (replacing it with an enhanced version of the tool)


### 2024-12-17

**dmitriishmatko** 17:30
is it me bugging or latest dora update?
[attachment: image.png]

**pk910** 17:34
that looks like the duty calculation is off,  so dora expects another proposer for each slot and marks it as missed..

**pk910** 17:35
are you already on devnet 5 specs with the new duty calculation from https://github.com/ethereum/consensus-specs/pull/4039 ?

**dmitriishmatko** 17:35
yeah

**pk910** 17:36
yea,   this isn't merged yet 😄  https://github.com/ethpandaops/dora/pull/195   coming soon

**dmitriishmatko** 17:36
ahhh oki doki

**pk910** 22:22
can you retry with this in your kurtosis config?
```
dora_params:
  image: ethpandaops/dora:master
```

It should have the new duty calculation now,  but haven't been able to test it yet without a client 😄

**dmitriishmatko** 22:40
stopped updating on electra start

**dmitriishmatko** 22:40
[attachment: image.png]

**pk910** 22:41
what client images do you use for testing? 🙂
need to take a look myself 😅

**dmitriishmatko** 22:42
teku you mean or dora?

**pk910** 22:43
teku and probably a compatible el client 🙂

**dmitriishmatko** 22:43
here is our peerdas branch https://github.com/zilm13/teku/tree/das-electra

**dmitriishmatko** 22:43
no published docker, but it's built from this branch

**dmitriishmatko** 22:44
runnning with following config (changed dora to master for this run)
```
participants:
  - el_type: geth
    cl_type: teku
    cl_extra_params: [
        --p2p-subscribe-all-custody-subnets-enabled
    ]
    cl_image: consensys/teku:develop
    cl_min_cpu: 2000
    cl_min_mem: 2000
  - el_type: geth
    cl_type: teku
    cl_image: consensys/teku:develop
    cl_min_cpu: 2000
    cl_min_mem: 2000
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
#snooper_enabled: true
global_log_level: info
additional_services:
  - dora
  - goomy_blob
  - prometheus_grafana
#  - blob_spammer
dora_params:
  image: ethpandaops/dora:fulu-support
```

**pk910** 23:12
yea, issue identified and fix on the way!
works fine on my side now,  thx for the config 🙂

**pk910** 23:50
fixed and updated the `fulu-support` branch too 🙂
[attachment: image.png]


### 2024-12-18

**manunlp** 11:21
Hey, update from Prysm:
**DONE:**
- Prysm is now able to start at Deneb and activate PeerDAS with the Electra fork. Prysm is able to sync from genesis up to the head after the peerDAS activation. (Had some issues with the pre/post peerDAS interface when syncing.)

**TO DO before the next devnet:** 
- Implement https://github.com/ethereum/consensus-specs/pull/3832
- Activate PeerDAS at Fulu instead of Electra

**manunlp** 12:36
How implementers are confortable with the current state of [3382](https://github.com/ethereum/consensus-specs/pull/3832)?

There is at least 3 fixing, not yet merged PRs following up [3382](https://github.com/ethereum/consensus-specs/pull/3832):
- https://github.com/ethereum/consensus-specs/pull/4060, 
- https://github.com/ethereum/consensus-specs/pull/4062, and
- https://github.com/ethereum/consensus-specs/pull/4059 <== Test vectors.

I'm wondering if [3382](https://github.com/ethereum/consensus-specs/pull/3832) was not merged too early, and if, as it does not bring any real functional change, we should skip it (at least until everything is cleaned up) for the next devnet.

**popef** 15:28
Sorry for making things blocked. This https://github.com/ethereum/consensus-specs/pull/4063 will fix the test vectors.

**pk910** 15:29
we've removed `goomy_blob` from the latest ethereum-package version.
Instead, there is `spamoor_blob` now, which supports the same features and works more reliable 🙂

optional parameters for fine-tuning:
```
spamoor_blob_params:
  throughput: 3   # Transaction throughput per slot
  max_blobs: 2    # Maximum number of blobs per transaction
  max_pending: 6  # Max pending blob transactions
```

**pk910** 15:32
oh, replied to the wrong message..  this was for <@531934490826768418> related to goomy problems 🙂

**manunlp** 16:10
On a statistical sample of 2 out of 2, it seems there is no issues any more with spamoor.


### 2024-12-19

**jimmygchen** 00:46
Thanks for bringing this up <@531934490826768418>. I was also hoping to fix issues first before we move on, but things outside the client implementations are moving fast:
 - latest spec tests release already cover this change, and also has PeerDAS in Fulu i think. We're working on getting electra tests updated to `alpha10` as well, so we'll need these passing.
- `ethereum-package` no longer support `eip7594_fork` so we cannot use the latest version of it to test

We don't even have Fulu hard fork set up in Lighthouse yet, so it's getting a bit hard to test and interop with everyone else, so I think we might have to focus on the new features and fix issues later.

Three of the linked issues have been resolved now, so I'll keep working on it - I'm probably 80% through implementation - still need to go through some details like mapping custody groups to subnets, but haven't discovered anything major.

**manunlp** 08:52
> ethereum-package no longer support eip7594_fork so we cannot use the latest version of it to test
As a quick fix I activated PeerDAS at electra for testing purposes. (It was easy to do in Prysm, not sure it's the same for other clients.)

**parithosh** 10:03
<@531934490826768418> do you already have a kurtosis config i can try out? or something to pin on the channel so people can independently try out local interop tests?

**manunlp** 13:46
Not yet. Actually I have some issues syncing when the chain is finalizing (no pb to sync with an un-finalized chain.)
Not sure the issue is peerDAS specific or not.

**manunlp** 13:46
(And in any case, I still activate peerDAS at electra, not fulu)


### 2024-12-23

**agnxsh** 14:10
update from Nimbus:
we are done updating most things related to `decoupling network subnets from das core`
with the upcoming consensus-specs release we shall be able to test the vectors of `get_custody_groups`, right now it's stubbed as `get_custody_columns` and will be so until the next cl spec release.

https://github.com/status-im/nimbus-eth2/pull/6789

coming to peerdas compatibility >= fulu, apart from column syncing, we're mostly ready with the other parts.

**jtraglia** 18:10
Regarding test vectors, we publish nightly test vectors here: https://github.com/ethereum/consensus-specs/actions/workflows/generate_vectors.yml

**agnxsh** 18:28
Thanks 🙏


### 2024-12-28

**tersec** 07:36
is it intentional that https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/das-core.md#get_custody_groups in the name of "Overflow prevention" skips the zero `NodeID`? That's not just overflow protection, that's conceptually, the `NodeID` sequence it iterates through is 115792089237316195423570985008687907853269984665640564039457584007913129639934, 115792089237316195423570985008687907853269984665640564039457584007913129639935, _not_ 0, 1, 2, ...

**jtraglia** 14:39
Hmm yeah that is a little strange. I don't think it should skip 0.

**jtraglia** 15:57
https://github.com/ethereum/consensus-specs/pull/4070

**agnxsh** 16:23
i suspect it was working well inspite of this because usually when we resolve node id from a peer id, we derive the uint256 number by extracting a secp256k1 key assigned against the peerid, and the likelihood of getting either 0'u256 or u256.high is extremely low

**agnxsh** 16:24
can we have a test vector for this corner case in consensus specs (setting the nodeid to UINT256_MAX) <@592004585506340885> ?

**agnxsh** 16:27
best if it releases with alpha 11 ofc

**jtraglia** 16:28
We already have test cases for this. See: https://github.com/ethereum/consensus-specs/blob/e6bddd966214a19d2b97199bbe3c02577a22a8b4/tests/core/pyspec/eth2spec/test/fulu/networking/test_get_custody_groups.py#L55-L63 To be clear, skipping 0 isn't really a bug, it's just not what one would expect.


### 2025-01-03

**jimmygchen** 06:01
Hi, could someone remind me what's the expected response status code for the GET blob sidecars API, when there aren’t enough columns to reconstruct blobs?
I believe we had agree on this, but I couldn't find this in the beacon API spec - happy to do a PR.

**parithosh** 09:54
last i recall was this discussion in Aug: https://discord.com/channels/595666850260713488/1252403418941624532/1268195044280631306

**parithosh** 09:55
Seems like we ended on `so maybe something to re-think through once the other decision is made`, We might need to re-discuss things with the current peerDAS status now


### 2025-01-06

**jimmygchen** 01:01
Is PeerDAS breakout call on tomorrow? <@415109946682769408> 
I think we might be a 1-2 weeks before interop ready again. Are teams mostly working on Fulu activation?

**jimmygchen** 01:01
might still be worth reconvening to discuss next devnet?

**hsiaowei** 01:07
Sorry I thought I have opened it. **PeerDAS Breakout Room tomorrow**: https://github.com/ethereum/pm/issues/1236

**jimmygchen** 01:07
Thanks! 🙂

**parithosh** 09:25
do you already have something working on kt for a single client? 😄 If so, I can pin it here and allows others to start using the same config

**agnxsh** 09:43
i wanted to add an agenda for discussion:
- a discussion on if we want to activate peerdas at the fulu fork epoch (at the fork boundary, along with the higher max blob count), or have it activated some time later in fulu
- why i ask this - rn in the current spec we have `blob sidecar subnets` deprecated (ref: https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md#deprecated-blob_sidecar_subnet_id), however at the same time we have a v3 of the req/resp domain for blob sidecars, which has `MAX_REQUEST_BLOB_SIDECARS_FULU` (ref: https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md#blobsidecarsbyroot-v3), which is a further increased number than that of electra.

my confusion is, if, according to the spec, we don't have blob subnets i think we intend to mean there will be no blobs in the network at the `fulu` fork (?), then why do we have a v3 of the req/resp domain containing the blobs by root and range methods? can someone clarify this to me?

furthermore, if raising the max blob count and peerdas performance is more or less independent to each other, can we not trigger both the changes at `FULU_FORK_EPOCH`?

**manunlp** 10:26
> a discussion on if we want to activate peerdas at the fulu fork epoch
During a previous breakout, we decided to activate peerDAS at the fulu fork epoch.

About gossip/RPC I have the same question.
I agree we should deprecate blob sidecars subnets.
IMO we should still keep blobs Req/Resp, at least at minimum during the retention window after the fulu fork, because a syncing peer may want to retrieve blobs **before** the Fulu fork epoch.

However, I don't see the point to introduce the V3 of of blobs Req/Resp. Prysm does not intend to use blobs Req/Resp at all after the Fulu fork epoch + retention window. And because blobs Req/Resp will be use for slots **before** Fulu, I don't think we need to introduce a V3.

Or maybe I miss something?

**agnxsh** 10:32
one possible implication can be to deprecate blob subnets _after_ peerdas is activated 🙂

**agnxsh** 10:33
> IMO we should still keep blobs Req/Resp, at least at minimum during the retention window after the fulu fork, because a syncing peer may want to retrieve blobs before the Fulu fork epoch.
yes for that req resp for blobs v2 should be more than enough

**agnxsh** 10:37
> one possible implication can be to deprecate blob subnets after peerdas is activated
but for this, in nimbus' gossipsub1.1 (we use that), one can't just simply subscribe and do nothing, effectively once fulu is activated we have to stay subscribed to both blob and column subnets, which may be sufficiently problematic.

the other point with the activate peerdas later into fulu plan is, there might be a chunk of time where we are storing both blobs and columns into our databases, because both their retention windows are effectively intersecting

**manunlp** 10:42
> yes for that req resp for blobs v2 should be more than enough
Yes, we are aligned of this. No need to introduce V3.

> effectively once fulu is activated we have to stay subscribed to both blob and column subnets, which may be sufficiently problematic.
Why do we have to stay subscribed to both blobs and data columns subnets?

> the other point with the activate peerdas later into fulu plan is, there might be a chunk of time where we are storing both blobs and columns into our databases
The plan was to activate peerDAS at fulu fork epoch (so no more `EIP7594_FORK_EPOCH`, only `FULU_FORK_EPOH`)

**manunlp** 10:59
Proposal <@785811170387951616> : https://github.com/ethereum/consensus-specs/pull/4073

**agnxsh** 11:39
Thanks ser

**agnxsh** 12:44
> Why do we have to stay subscribed to both blobs and data columns subnets?
this is an architectural characteristic that nimbus will particularly face, as there is no soft fork mechanism, so may not be relevant to other clients

**manunlp** 12:48
But is we activate peerDAS at the fulu fork epoch, it's a standard hard fork right?

**agnxsh** 13:36
yes

**agnxsh** 13:36
it should be perfectly compliant

**jtraglia** 14:49
Have you seen what Lighthouse is doing? https://github.com/sigp/lighthouse/pull/6755

**manunlp** 14:59
What's the avantage of using `getBlobSidecars` if possible and `getDataColumnSidecars` in other cases?
Why not always using `getDataColumnSidecars`?

**manunlp** 14:59
It seems it adds some complication, with no (IMO) clear advantage.

**nishant0** 15:02
This appears to be the http api <@592004585506340885> , not p2p req/resp

**manunlp** 15:03
Oh yeah, indeed.

**jtraglia** 15:03
Oh. You're right.


### 2025-01-07

**jimmygchen** 10:39
<@564345498471759890> re metrics unit seconds vs milliseconds - prometheus libraries  use `seconds` as standard unit for timer metrics - it does supports decimals (`float64`) - so I think we should stick with seconds?

https://github.com/prometheus/docs/blob/main/content/docs/instrumenting/writing_clientlibs.md#histogram

> Some way to time code for users in seconds. In Python this is the time() decorator/context manager. In Java this is startTimer/observeDuration. **Units other than seconds MUST NOT be offered** (if a user wants something else, they can do it by hand). This should follow the same pattern as Gauge/Summary.

**sibkatya** 11:01
PeerDAS metrics seconds vs milliseconds


### 2025-01-08

**manunlp** 09:35
Any objection to rename `peerdas-devnet-4` into `fulu-devnet-0` ?

**agnxsh** 10:04
nice one

**agnxsh** 10:04
nope

**parithosh** 10:41
I would really prefer not to. Its gonna be a bikeshed rabbithole as to why eof-devnet-0 isn't fulu-devnet-0. I would like to avoid it and leave that problem for ACD to decide post Pectra, esp if it doesn't gain us anything.

**_shemnon** 11:02
My take is that eof-devnet-0 isn't in fulu-devnet-0 because fulu is CL only.  osaka-devent-0 wold have the EOF changes (and no peerdas changes).  The fusaka-devnet-0 would be a combined EL/CL devnet.

**_shemnon** 11:03
I also want to call the first EOF devnet osaka-devnet-0

**parithosh** 11:23
Is there any reason to not just call them by their feature names though(`eof-devnet-0` and `peerdas-devnet-4..`)? And once they are merged into the "official" fork, then we have `fusaka-devnet-0` incorporating all EIPs?

We did this premature renaming once in the past with verkle, we had it labelled as `electra` and that seeped its way into types and dependent libs. Now that it isn't electra and we had to rename/rebase a bunch of things, it just led to a lot of renaming/rebasing we could have avoided and wasted dev cycles. This is not a comment on `eof/peerdas` not being in `fusaka`, but merely about premature naming ending up hurting us for no real benefit.

The main counter argument I see is that we're already activating EOF on `osakaTimestamp` and peerDAS on `FULU_FORK_EPOCH`, so we're kind of already pre-commited.

**_shemnon** 14:34
EIP-7607 has PeerDAS and EOF in the "Scheduled for Inclusion" category, which says that it is for "When client teams agree to implement an EIP in the next Upgrade Devnet".  I'm sure this will be a discussion in ACD, as bikeshedding the schedule will certianly be a topic this week or next

**_shemnon** 14:56
The monkey wrench is EIP-7723 is that SFI may only be directed at combo EL+CL devnets, and we are not ready for a Fusaka-0 devnet by any measure.


### 2025-01-10

**jimmygchen** 06:10
Has any team started implementing validator custody? got a few Qs:
- When the validator balance changes / new validator attached, the node may have to increase its custody count, the node would have to "backfill" the additional columns right (request from peers and store in db)? 
- During this time, the node may not be able to serve these additional columns yet - do we update the ENR once the "backfill" is complete and node is ready to serve the columns?

**manunlp** 08:58
> When the validator balance changes / new validator attached, the node may have to increase its custody count, the node would have to "backfill" the additional columns right (request from peers and store in db)?
IMO, yes.

> During this time, the node may not be able to serve these additional columns yet - do we update the ENR once the "backfill" is complete and node is ready to serve the columns?
I did not start to implement the validator custody yet, but it sounds to be a good idea.

Actually, the same issue is here even without validator custody, when a node starts on a checkpoint sync and did not yet backfill the content of the retention window. At this time, the node claims (via its ENR/metadata) it custodies some groups, while it is not true (yet). Should nodes downscore a peer in this case? I feel we lack some indicator in ENR/metadata "backfill not yet finished", indicating a freshly started node did not had time to finish the backfill.

I have an additional question: If a `t = 0` a node manages `n` validators, and at `t = 1` it manages only `m` validators (with `m < n`), should the node delete in the DB the columns not any more needed? (My intuition is it should not delete anything until the retention window is over)


### 2025-01-14

**jimmygchen** 03:43
Basic validator custody


### 2025-01-15

**manunlp** 21:22
<@199561711278227457> I have an image for the next devnet: https://github.com/prysmaticlabs/prysm/tree/peerDAS-revert-failing-commit-develop

The name of the branch is strange because this branch contains the `peerDAS` branch + the revert of a commit on our `develop` branch, unrelated to peerDAS but which makes some issues at the Fulu fork. (And because peerDAS runs at the Fulu fork, there is some issues if I don't revert this commit for peerDAS...)

Tests done, with **Prysm only**:
- Standard run starting at Deneb: ✅
- Start only three quarters of the nodes for 10 epochs (finalizing devnet), then start the missing quarter and wait all nodes are synced to the head:  ✅
- Start only half of the nodes for 10 epochs (**un**finalizing devnet), then start the other half and wait all nodes are synced to the head, and the network is finalizing:  ✅
- Run with a node withholding 64 out of 128 columns when proposing a block, forcing other super nodes to reconstruct missing columns: ✅
- Run a node which forks itself every 20 slots, then try to rejoin the main fork: (Some orphaned blocks if proposing just after a forced fork, but ✅)

Validator custody is **not** implemented.

If other clients have an image I can interop with, please share 🙂

**manunlp** 21:23
My kurtosis config for information:
```yaml
participants_matrix:
  el:
    - el_type: geth
  cl:
      - cl_type: prysm
        cl_image: prysm-bn-custom-image:latest
        vc_image: prysm-vc-custom-image:latest
        cl_max_mem: 4096
        count: 2
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --subscribe-all-subnets
          - --log-format=json
        vc_extra_params:
          - --log-format=json
      - cl_type: prysm
        count: 1
        cl_image: prysm-bn-custom-image:latest
        vc_image: prysm-vc-custom-image:latest
        cl_max_mem: 4096
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --log-format=json
          - --data-columns-withhold-count=64
        vc_extra_params:
          - --log-format=json
      - cl_type: prysm
        count: 1
        cl_image: prysm-bn-custom-image:latest
        vc_image: prysm-vc-custom-image:latest
        cl_max_mem: 4096
        cl_extra_params:
          - --data-columns-ignore-slot-multiple=20
          - --minimum-peers-per-subnet=1
          - --log-format=json
        vc_extra_params:
          - --log-format=json
network_params:
  seconds_per_slot: 4
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - spamoor_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:fulu-support
ethereum_metrics_exporter_enabled: true
```

**parithosh** 21:27
This is amaazingg 😄
Shall i also trigger one of our longer range tests? just leave the network up for a few days and see what happens?

**manunlp** 21:31
Before launching a new devnet, I think each team should locally test if its own client works with other clients.
(At least I would like to test locally Prysm+LH, Prysm+Teku, Prysm+Nimbus... before confidently launching a new devnet.)

**parithosh** 21:31
ah i meant just a prysm devnet on kurtosis, if i do it on our kubernetes cluster then its not tied to someone turning off their laptop or whatever

**parithosh** 21:32
so cost of trying it is negligible

**manunlp** 21:33
OK I see. Well, if you wish to do it with Prysm only now I'm happy with that!

**parithosh** 21:34
But yeah it would indeed be nice to start doing some interop tests too 😄

**manunlp** 21:37
Note I use `seconds_per_slot: 4` .Not sure we should use that for a long running devnet, but at least, if an issue should happen, it happens faster 🙂

**manunlp** 21:47
So in the kurtosis config for information:
```
--data-columns-withhold-count=64
```

is the "shoot in my own foot flag #1": The node will only broadcasts columns 64 to 123, forcing other super nodes to reconstruct.

```
--data-columns-ignore-slot-multiple=20
```

is the "shoot in my own foot flag #2": At slot 0, 20, 40, 60, .... the node will voluntary ignore all incoming data columns and so consider the block as unavailable.
If it has to propose at a slot let say 21, it will probably build its block on the block at slot 19 (because block at slot 20 is unavailable to it.)
Eventually, it will send data columns by root RPC requests, then rejoin the main fork.

Here is an extreme case:

**manunlp** 21:47
[attachment: image.png]

**manunlp** 21:49
Data columns at slot 100 are voluntary ignored by node `4-geth-prysm`.
This node has to propose 4 blocks in a raw starting at slot 104. It does, but because the first one is based on block at slot 99 (since block at slot 100 is considered unavailable), all these blocks are orphaned.

**manunlp** 21:49
Eventually, it rejoins the main fork, and proposes canonical blocks at slots 111 and 113

**jimmygchen** 23:38
Nice, this is a good test for recovery - our devnets forked a few times from this


### 2025-01-17

**jimmygchen** 12:01
Lighthouse update:
- We're able to start at Deneb and transition to Fulu
- Passing 1.5.0-beta.0 spec tests (including custody groups)
- Happy path works fine, and we've found a few sync bugs when we tried to restart nodes, fixes have been implemented
- Will retest next week and hopefully ready for interop some time next week

**sibkatya** 12:02
does it mean that kurtosis should work fine with peerdas?

**jimmygchen** 12:04
yes it should - this branch https://github.com/sigp/lighthouse/pull/6795 - but the bug fixes are on separate branches, so you may run into sync bugs

**parithosh** 13:29
amazing! once you try interop with prsym, please let me know 😄

**manunlp** 13:46
Let me know <@466006586477772831> when you think I can try interop with Prysm!

**trent_vanepps** 17:14
some discussion on OP engineers engaging on Peerdas - is anyone talking to them?

https://x.com/tyneslol/status/1880294702198722663

**trent_vanepps** 17:16
is this the best place to direct people interested in catching up or is there a non testing channel?


### 2025-01-18

**nishant0** 03:25
This would be the right place to catch up on the current progress of peerDAS testnets/devnets. Otherwise they can also post their questions on <#988798065894907934> for non-testing stuff


### 2025-01-20

**parithosh** 09:35
Reporting back, the prsym-geth local devnet has now been fine for ~4d. I think last time we saw issues around the 5d mark, but 100% perf the entire time is a good sign tbh 😄
[attachment: image.png]

**parithosh** 09:52
So once Jimmy is ready with a lighthouse image, I'd love to try that out in a mixed devnet 😄
Perhaps if we find something, then the peerDAS call tomorrow is the perfect avenue to discuss it

**manunlp** 10:38
Amazing. By any chance did you use these flags?
- `--data-columns-withhold-count`
- `--data-columns-ignore-slot-multiple`

**parithosh** 10:39
used this config from you 🙂
```
participants_matrix:
  el:
    - el_type: geth
  cl:
      - cl_type: prysm
        cl_image: ethpandaops/prysm-beacon-chain:peerDAS-revert-failing-commit-develop-d545409
        vc_image: ethpandaops/prysm-validator:peerDAS-revert-failing-commit-develop-d545409
        cl_max_mem: 4096
        count: 2
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --subscribe-all-subnets
          - --log-format=json
        vc_extra_params:
          - --log-format=json
      - cl_type: prysm
        count: 1
        cl_image: ethpandaops/prysm-beacon-chain:peerDAS-revert-failing-commit-develop-d545409
        vc_image: ethpandaops/prysm-validator:peerDAS-revert-failing-commit-develop-d545409
        cl_max_mem: 4096
        cl_extra_params:
          - --minimum-peers-per-subnet=1
          - --log-format=json
          - --data-columns-withhold-count=64
        vc_extra_params:
          - --log-format=json
      - cl_type: prysm
        count: 1
        cl_image: ethpandaops/prysm-beacon-chain:peerDAS-revert-failing-commit-develop-d545409
        vc_image: ethpandaops/prysm-validator:peerDAS-revert-failing-commit-develop-d545409
        cl_max_mem: 4096
        cl_extra_params:
          - --data-columns-ignore-slot-multiple=20
          - --minimum-peers-per-subnet=1
          - --log-format=json
        vc_extra_params:
          - --log-format=json
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - spamoor_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:fulu-support
ethereum_metrics_exporter_enabled: true
```

**manunlp** 10:40
Oh ok so there is these 2 options. I'm really glad to see the network is surviving to the quite aggressive `--data-columns-ignore-slot-multiple=20` option for multiple days 🙂

Thanks!

**parithosh** 10:44
Yess! Great progress 😄


### 2025-01-21

**jimmygchen** 06:52
We've got an image for `peerdas-devnet-4`: `sigmaprime/lighthouse:sigp-pr-6828-7e397c0`

Branch here: https://github.com/sigp/lighthouse/pull/6828

I've tried running a local devnet with Prysm but the network split on the first Fulu slot - we got a state root mismatch when processing the first Fulu block from Prysm. I've looked at the SSZ of the states but haven't found the root cause of why they don't match. Will investigate further tomorrow.

**manunlp** 08:26
OK, will look at it!

**manunlp** 08:26
That's quite strange because the state and beacon block do not change between electra and fulu.

**agnxsh** 08:42
Update from Nimbus — we’re having issues with column sync, unfortunately due to which the BN is crashing, recently our sync strategy was changed and it didn’t include columns as we were making it solely for pectra.

Hopefully things should be fixed in the next 2-3 days.

**agnxsh** 08:43
If there was an option to have the new sync as optional I would’ve tried to interop with Prysm atleast, but it isn’t. So a couple more days, to get things totally working from our side

**parithosh** 10:33
cc <@531934490826768418> https://drive.google.com/file/d/1LmE791emdXFr7e1ijmmlUtoA04YbGKk3/view?usp=sharing

the enclave dump, however logs only go back ~6h in the past :/

**jimmygchen** 10:36
Notes from the PeerDAS breakout call today
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

- Client teams mostly working on Fulu activation and subnet decoupling. Some teams started local interop testing.
- Teams to focus on local interop testing with Kurtosis for the time being.
- Pre devnet test scenarios from <@531934490826768418> : https://hackmd.io/@manunalepa/BJzNsCnvyx
- Kurtosis sync test tool for testing:  https://github.com/ethpandaops/kurtosis-sync-test 
- Video to be posted later <@415109946682769408>

**manunlp** 10:40
By any chance do you have a screenshot of dora?

**manunlp** 10:40
It helps to see what is wrong

**parithosh** 10:42
[attachment: image.png]
[attachment: image.png]

**parithosh** 10:43
chaos started here:
[attachment: image.png]

**parithosh** 10:44
larger fork here:
[attachment: image.png]

**parithosh** 10:44
and eventually I guess no one is able to agree on a fork and chain dies

**jimmygchen** 10:46
Kurtosis interop config

**manunlp** 10:47
Here, the slot 25920 is voluntary ignored by `4-geth-prysm` because of the `--data-columns-ignore-slot-multiple=20` option. (`25920%20 == 0`)
This node orphans some blocks, but eventually gets back on track at slot 25937. So I would say nothing wrong with this node on this screenshot.

**manunlp** 10:48
But however `1-geth-prysm` has two missed slots 25934 and 25936, which is not good.

**manunlp** 11:06
Here, the slot 25920 is voluntary


### 2025-01-22

**hsiaowei** 09:56
video: https://youtu.be/wwqqmvQJx2E

**jimmygchen** 11:41
Fulu config update PR for review:
https://github.com/ethereum/consensus-specs/pull/4095

**jimmygchen** 11:42
and update metadata in `node/identiy` HTTP api:
https://github.com/ethereum/beacon-APIs/pull/489

**jtraglia** 13:57
Merged, thank you!

**dmitriishmatko** 14:46
am I missing something, could not start Kurtosis after implementing subnet decoupling
```
  2025-01-22 14:42:27.080 FATAL - The specified network configuration had missing or invalid values for constants NUMBER_OF_CUSTODY_GROUPS
  tech.pegasys.teku.infrastructure.exceptions.InvalidConfigurationException: The specified network configuration had missing or invalid values for constants NUMBER_OF_CUSTODY_GROUPS
```

**agnxsh** 15:09
ooh i think kurtosis config values aren’t yet updated

**dmitriishmatko** 15:10
ok, I will hardcode it for a while

**parithosh** 15:16
Point me to the values please? 😄
I can update it and make the releases

**dmitriishmatko** 15:18
just 128 like everything else
https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml#L168

**manunlp** 21:04
<@199561711278227457> can you build Prysm images based on https://github.com/prysmaticlabs/prysm/tree/peerDAS?
(The previous one: ethpandaops/prysm-beacon-chain:peerDAS-revert-failing-commit-develop-d545409 was temporary only)

I'm able to finalise the first Fulu epoch with a Prysm - LH combo **without** blobs with the latest commit of the Prysm `peerDAS` branch.
(I'll test will blobs tomorrow). (cc <@466006586477772831> )
[attachment: image.png]

**jimmygchen** 22:41
Nice one, I'll try to do a bit of testing today too!


### 2025-01-23

**parithosh** 06:51
image is being built now: https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/12923839231
once the CI is done the images would get pushed to `ethpandaops/prysm-beacon-chain:peerDAS`

**manunlp** 10:21
LH <> Prysm

**manunlp** 10:46
^ Created a thread for LH <> Prysm debugging


### 2025-01-24

**jimmygchen** 05:41
I added the interop kurtosis config and interop test status to the devnet-4 page, feel free to edit if you have images ready:
https://notes.ethereum.org/icZIlRJPTvKQ5rhn71z9Sw?view

**hangleang.eth** 07:21
by the way, do we agree to based on `v1.5.0-alpha.10` spec?

**agnxsh** 07:50
yes

**hangleang.eth** 07:54
lol, I already rebase on beta-0, which is pectra-devnet5 spec

**agnxsh** 07:56
that should work just fine as well

**agnxsh** 07:57
alpha 10 basically had the v2/v3 req resp confusion

**agnxsh** 07:57
actually it's better to keep the devnet spec version at beta-0

**dmitriishmatko** 09:09
<@199561711278227457> could you please add these lines to the config
```
NUMBER_OF_CUSTODY_GROUPS: 128
MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS: 4096
```
https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml#L168

**dmitriishmatko** 09:14
and could we have fresh build for Teku PeerDAS branch, how to trigger it? It's on the old branch https://github.com/Nashatyrev/teku/tree/das

**hangleang.eth** 11:53
<@199561711278227457> could you help build an image for grandine please? we are ready to interop, the branch is https://github.com/hangleang/grandine/tree/peerdas-fulu

**sibkatya** 17:33
The metrics are back. With seconds and milliseconds. This is today's `lighthouse:peerdas-devnet-4` and `prysm:peerDAS`

The updated dashboard will be available in Kurtosis as soon as this PR is being merged:
https://github.com/ethpandaops/ethereum-package/pull/879
[attachment: Screenshot_2025-01-24_at_18.15.11.png]

**sibkatya** 17:34
not satisfied with the results though 🙈

**sibkatya** 17:36
<@466006586477772831>  this metric `beacon_data_availability_reconstructed_columns_total` is not in Prometheus, I checked, the code looks good. Other metrics are on the dashboard. Peerdas-devnet-4 branch

**dmitriishmatko** 19:11
So I've tested all possible pairs with Lighthouse and Prysm, it works, at least first few Fulu epochs

**jimmygchen** 20:11
just triggered a teku build here: https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/12956837666

**jimmygchen** 20:12
Triggered Grandine image build: https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/12956824190

**jimmygchen** 20:16
Reconstruction doesnt happen as much on local devnet - you might have to observe for a bit longer - I've noticed that nodes get their blobs from the EL pretty often (`getBlobsV1` working well!) likley because the blocks are usually pretty small and reach the peers pretty quickly

**jimmygchen** 20:18
You can check `beacon_kzg_data_column_reconstruction_attempts` to see if its actually happening. If the successfully reconstructed columns is already available via gossip, we drop them and dont increment `beacon_data_availability_reconstructed_columns_total`

**jimmygchen** 20:20
🤔 15s to compute column sidecars, you're running 2 LH supernodes on your machine?

**jimmygchen** 20:21
fix: add milliseconds to histograms by K...

**jimmygchen** 21:27
LH <> Grandine


### 2025-01-27

**hangleang.eth** 05:05
just start a local devnet with 1 supernode, 1 fullnode each clients, leave it ran for a while (~1hr) seems stable with 100% rate.
[attachment: 2025-01-27-115949_screenshot.png]

**hangleang.eth** 05:07
Prysm still got downscored and disconnected from Lighthouse and Grandine due to the reason <@466006586477772831> mentioned
[attachment: 2025-01-27-115921_screenshot.png]

**hangleang.eth** 05:08
the config file:

```
participants:
  # Super nodes
  # -----------
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:peerdas-devnet-4
    cl_max_mem: 4096
    cl_extra_params:
      - --subscribe-all-data-column-subnets
      - --subscribe-all-subnets
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 4096
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --subscribe-all-subnets
      - --log-format=json
  - cl_type: teku
    cl_image: ethpandaops/teku:das
    cl_max_mem: 4096
    cl_extra_params:
      - --p2p-subscribe-all-custody-subnets-enabled
  - cl_type: grandine
    cl_image: ethpandaops/grandine:peerdas-fulu
    cl_max_mem: 4096
    cl_extra_params:
      - --subscribe-all-subnets

  # Full nodes
  # -----------
  - cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:peerdas-devnet-4
    cl_max_mem: 4096
  - cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS
    cl_max_mem: 4096
    cl_extra_params:
      - --minimum-peers-per-subnet=1
      - --log-format=json
  - cl_type: teku
    cl_image: ethpandaops/teku:das
    cl_max_mem: 4096
  - cl_type: grandine
    cl_image: ethpandaops/grandine:peerdas-fulu
    cl_max_mem: 4096

network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
global_log_level: debug
snooper_enabled: true
additional_services:
  - dora
  - spamoor_blob
```

**parithosh** 09:14
This change was merged into the ethereum-package main branch btw: https://github.com/ethpandaops/ethereum-package/pull/880

so now when you use kurtosis run github.com/ethpandaops/ethereum-package, the resultant file will contain these updated values

**manunlp** 21:43
Teku <> Prysm

**manunlp** 21:55
I ran all scenarios for Prysm x LH and Prysm x Teku.
Seems promising!
[attachment: image.png]

**manunlp** 21:56
Tomorrow I'll run Prysm x Grandine


### 2025-01-28

**parithosh** 01:33
<@531934490826768418> can you let me know which config i should run on kubernetes so we get a few days worth of data?

**jimmygchen** 07:05
<@199561711278227457> would you mind pinning the peerdas-devnet-4 link please? 🙏  i think it may be useful to others to find and update kurtosis config and images

**manunlp** 09:13
[peerdas-devnet-4 specs](https://notes.ethereum.org/@ethpandaops/peerdas-devnet-4)

**manunlp** 09:15
I used images of this config.
(But at the moment only Prysm<>LH and Prysm<>Teku.)
I did not yet tested Prysm<>Grandine neither more than 2 clients at the same time.

**agnxsh** 09:53
<@592004585506340885> i think it might be a good idea to have `upgradeToFulu` spec tests

**manunlp** 09:55
We might think `upgradeToFulu` is so trivial that we don't need spectest. But at least Prysm (and maybe Nimbus) got it wrong at the first implementation. So I agree with the need of spectests.

**manunlp** 12:15
Grandine<>Prysm

**jtraglia** 12:26
No problem. Will work on that!

**parithosh** 13:48
is it more prudent to wait for all your tests to pass or to paralelly have a smaller set (e.g: lh/prysm/teku) running on kubernetes for a few days?

**jimmygchen** 13:50
I think it's a good idea to start running the 4 clients (incl. grandine) that are interop ready  - I'm running this set locally as well overnight, but would be good to see this on longer-running infra

**parithosh** 13:51
I'll deploy the config posted in the specs page then 😄 (unless there's an image or flag i need to update)

**jimmygchen** 13:53
I'm keen to test out Manu's scenarios locally as well - will prob do it tmr.

**jimmygchen** 13:54
Thanks Pari!

**jtraglia** 14:35
https://github.com/ethereum/consensus-specs/pull/4103

**parithosh** 15:52
this is my current run 😄
is it already known that grandine-geth fails? (seems to be so from genesis)
[attachment: image.png]

**manunlp** 15:59
`geth-grandine` has some troubles in case of missing columns. See: https://discord.com/channels/595666850260713488/1333772358707576843/1333781361785307166

For the lsot 546, is this a real missed block or just a display glitch?

**parithosh** 16:04
display glitch, dora can take a sec sometimes

**parithosh** 16:05
i will leave this run alone for a few days and report back then 🙂

**manunlp** 16:06
Nice! By any chance, do you fetch pprof heap with a cron as we discussed last week? (To track Prysm slow memory leak)

**parithosh** 16:08
cc <@131476523050860545> , i forgot which s3 bucket you were sending it to 😅

**skylenet** 16:13
It's not in a bucket. It's on a volume on the k8s cluster. As long as you didn't kill the cluster, it should be there. Instruction on top in here: https://gist.github.com/skylenet/19817d552de1ae90b463410079c9c78d

**skylenet** 16:14
ugh, seems like it got deleted?

**parithosh** 16:16
ah damn :/
sorry about that - force of habit to clean experiment before a new one and i forgot about the pprof thing running there! could you deploy the same against the new enclave?

**skylenet** 16:37
yeah. all good. I just deployed the cronjob again.

**skylenet** 16:39
It's doing a dump every hour. You should be able to see something after some time by doing `kubectl -n kt-watchful-cliff exec -it $(kubectl -n ${KT_NAMESPACE} get pods -l app=pprof-debug -o jsonpath='{.items[0].metadata.name}') -- /bin/bash -c "ls -l /dumps"`

**jimmygchen** 22:26
Is this with 12s slots? on my laptop - been running the 4 clients overnight, and still at 100% (12s slots). Is Grandine mainly struggling with shorter slot times?


### 2025-01-29

**jimmygchen** 00:55
4-client local devnet, 100+ epochs (12s slots) and still going. Going to start breaking this network now
[attachment: image.png]

**jtraglia** 02:10
Awesome. Yes let’s break it. Let us know how it goes.

**parithosh** 02:15
hmm i have 12s slots 😄

**hangleang.eth** 03:36
are you using the config in devnet spec? so I can try to reproduce locally

**parithosh** 04:01
Yup, I didn't make changes

**hangleang.eth** 04:01
running it now

**hangleang.eth** 04:07
I missed your message, are you sure that grandine run into the issue from the genesis?

**parithosh** 04:52
Seems like the chain started a bit earlier than all the nodes were up, maybe the bad start state meant grandine couldn't fix itself?
[attachment: image.png]

**hangleang.eth** 05:19
that's strange! I couldn't reproduce it locally, so I will look into the logs that Manu provided

**parithosh** 05:20
i can clear it and retry if you like ? maybe the bad start is the cause then

**hangleang.eth** 05:20
I recently switch kzg to Grandine `rust-kzg`, so might be relevant

**parithosh** 05:20
or i can provide logs from this run

**hangleang.eth** 05:21
yeah, that would be helpful

**parithosh** 05:47
could you check if this is enough?
[attachment: watchful-cliff--c3d4bd9ae24c464eac1eb6cb747a6699.zip]

**hangleang.eth** 05:50
can I get logs before `cl-4-grandine` syncing? it is already trim out

**parithosh** 05:51
Yeah that's the kurtosis on kubernetes shortcoming we're yet to work on(but there's a plan!). Logs get rotated on the k8s side after some time :/ So i can't get them to you now

**tersec** 12:36
Would it be feasible to enable more of the remaining `fulu` `consensus-spec` tests, if they build cleanly, just as a baseline regression protection measure in an upcoming `consensus-specs` beta release?

**agnxsh** 13:06
small update from nimbus

**agnxsh** 13:07
i was running a couple of nimbus x prysm combinations

**agnxsh** 13:07
[attachment: image.png]

**agnxsh** 13:07
we're running stable

**agnxsh** 13:10
testing the other scenarios now, also other clients

**agnxsh** 13:57
<@199561711278227457> can you try `ethpandaops/nimbus-eth2:columns` to the group?

**agnxsh** 13:57
for peerdas

**agnxsh** 13:58
<@592004585506340885> when is beta.2 release scheduled for?

**jtraglia** 13:58
Yes, I’ll take a look at this today.

**jtraglia** 14:07
Nothing scheduled. Maybe February 7th, to keep the 2 week cadence. But we can make a release sooner if clients want.

**parithosh** 14:24
You should be able to edit the doc 😄

**agnxsh** 14:28
Thanks will do

**jtraglia** 20:43
https://github.com/ethereum/consensus-specs/pull/4108

**tersec** 20:44
nice

**jimmygchen** 23:01
We've found a few things from this round of testing:
- unable to sync from grandine (see LH <> Grandine thread)
- the syncing LH node got insta banned by peers after building a block while syncing that would revert finalization - we've created a github issue for this

I think neither of these are peerdas related. Will continue with testing other scenarios.

Looks like we're progressing well with most clients though, and closer to peerdas-devnet-4!

**dapplion** 23:17
<@&595683609080365088> LH sent Prysm a block that would revert finality, and it was inserted into the bad blocks cache. Then we sent a child block with it's 128 columns all of which triggered downscoring events so we got banned by good. How long it takes Prysm to un-ban us?

**nishant0** 23:27
It would take a long time

**nishant0** 23:28
Probably better if you just restart prysm so that is wipes its memory on all the peer scores


### 2025-01-30

**jimmygchen** 03:53
<@931591385545584640> just checking in to see how  Lodestar is going with `peerdas-devnet-4` scope, and if you're close to having a version for interop?

**matthewkeil** 03:55
We are rebased to run on fulu and hoping to start testing the decoupling today or tomorrow

**jimmygchen** 03:56
nice, thanks! if things go well, maybe we can disccuss devnet-4 launch on our next call

**matthewkeil** 03:56
Is what I'm pushing for


### 2025-02-01

**matthewkeil** 11:13
What container tag can I pull to do some interop testing?

**agnxsh** 11:14
Check pinned message

**agnxsh** 11:15
You should be able to find the rest of our image tags in the kurto configs


### 2025-02-02

**parithosh** 16:16
cc <@466006586477772831> <@531934490826768418> the multi-day peerDAS run strikes again 😄
prysm-geth suffered from the mem-leak and then went offline. Here are the logs as well as the pprof dump in one URL 🙂
https://drive.google.com/file/d/1P2zX9-JV3wWP_w6kkUXZehMXds-Akkz8/view?usp=sharing

(it was fine for 3d and then failed on the ~4th day). Network is still at 75% and finalizing.

**agnxsh** 17:35
what's the mix for this devnet?

**parithosh** 17:41
its prysm, teku, lh, grandine

**manunlp** 18:22
OK for the mem leak, thanks I'll check. Could you restart the prysm-geth? It should sync back.

**parithosh** 18:27
Sure! I'll start a new run with updated configs tho

**manunlp** 18:27
It is possible to just `docker restart` the stopped containers?

**manunlp** 18:28
To check is sync works normally.

**manunlp** 18:30
IMO Prysm memory leak is not a blocker for the next devnet. We can go with it, but the Prysm node will "just" crash twice a week, then they will restart and resync to the head.

**agnxsh** 18:31
If the net is still finalising, that should be a good test for prysm really

**manunlp** 18:31
Even if the network is not finalizing

**agnxsh** 18:31
Before spinning a new network


### 2025-02-03

**parithosh** 10:21
ugh i had an issue with that devnet, ill probably setup a separate peerdas k8s cluster so i dont inadvertantly do anything on it.

**parithosh** 10:21
however i got the sync-test framework working, so i can do local sync-tests. running a longer one now and i can report back how it goes.

**manunlp** 13:24
Made this chart about custody sampling and validator custody:
https://hackmd-prod-images.s3-ap-northeast-1.amazonaws.com/uploads/upload_373aff4fc97dddec37fb01e9fbcd4fe9.png?AWSAccessKeyId=AKIA3XSAAW6AWSKNINWO&Expires=1739991802&Signature=7SrSXMElgy%2B04r0cyoBY1BNuZdE%3D

**manunlp** 16:23
And... All green for Prysm<>Nimbus
[attachment: image.png]

**manunlp** 16:23
cc <@785811170387951616>

**parithosh** 16:39
can i haz image to deploy? or is the spec sheet the updated one?

**manunlp** 16:39
Let me build the latest image (if not already automatically done)

**manunlp** 16:41
[attachment: image.png]

**manunlp** 16:41
Note: The memory leak is still here, but as said previously, it should not prevent us to run a new devnet since sync has to work


### 2025-02-04

**agnxsh** 04:08
Spec sheet

**agnxsh** 04:08
It’s updated

**dmitriishmatko** 11:06
regarding metrics for the number of saved datacolumns
I think it makes sense especially with validator custody
but it should be modified to avoid confusion on the blocks without blobs, this should be solved somehow

**sibkatya** 11:09
The metric being discussed `beacon_custody_columns_count_total`
https://github.com/ethereum/beacon-metrics/pull/14
[attachment: prysm_custody.png]

**sibkatya** 11:12
another point is do we need to observe anything else custody related from the updated specs? Ex. `custody_group_count`

**jimmygchen** 11:33
Thanks for everyone who joined the breakout call today!

Summary: 
- All clients have made good progress and are mostly devnet-4 ready 🎉
- `peerdas-devnet-4` will be launched shortly 🚀
- Teams started discussing `peerdas-devnet-5` scope and ways to test distributed blob building.
- There were some discussions to add more details to validator custodty and distributed blob building in the consensus spec.
- Pari will start a poll on moving this call to a 3pm UTC from the next call, and change this breakout call to weekly! 

More details in meeting notes here: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

**fradamt** 13:02
Forgot to mention that one thing we need to eventually do is (imo) follow through with what we discussed at Devcon about proofs being computed by transaction senders and going in the network wrapper for blob txs in the mempool. Not sure if anyone from the EL reads this chat, but if so, what do we need to make this happen?

**fradamt** 13:04
As a reminder, the idea was: sender gives you a blob with all proofs, you extend the blob and verify all proofs

**manunlp** 14:06
<@199561711278227457> about the prysm memory leak, what is the limit you used?

**jtraglia** 15:56
How would we feel about merging the basic validator custody PR (https://github.com/ethereum/consensus-specs/pull/3871) this week? Before the next cl-specs release. First we'd make changes regarding backfilling...

> specifying that the advertised custody should not be updated until after backfilling, in case your balance increases and makes your custody increase too (so you don't get requests you can't answer), and being explicit about the requirement to backfill

**jtraglia** 15:56
cc <@520034910149410861>

**dmitriishmatko** 18:50
not for devnet4 scope, right?

**jtraglia** 18:55
Correct. Not for devnet4.


### 2025-02-05

**kevaundray** 00:26
There’s currently no method exposed from the cryptography module that solely extends a blob — the closest method to this would be recover_cells_and_kzg_proofs which also computes the proofs

**jtraglia** 04:05
It would be very easy to add. At least in ckzg.

**fradamt** 08:42
we'd need that, yeah

**kevaundray** 11:34
Yeah it should be okay to add back into specs and libraries — just noting that if it’s needed, it’s currently missing

**yorickdowne** 14:30
If I can butt in here: We’re going to record a podcast episode about hardware requirements for home stakers. I have a vague notion that PeerDAS may increase CPU requirements, but I don’t know the magnitude of that. I also have a vague notion that Potuz had things to say about that.

What can we reasonably state this Friday?

And re ongoing devnets, are those open to home stakers to try and gather some performance data on diverse hardware?

**jtraglia** 17:10
Hey <@219015859182632960>, now that we've decided to include cell KZG proofs in the blob transaction, I don't believe there will be much of a difference compared to now. Cell KZG proof verification is very fast, just like blob KZG proof verification. The extra CPU usage will fall on L2s who submit blobs. There might be extra CPU usage for validators with a lot of staked ETH, who will be required to custody lots of data columns. They may be asked to recompute/gossip all of the proofs if there's missing data/proofs. But with proofs in the transaction, I'm not totally sure how this works. <@520034910149410861> would know more about that part.

**yorickdowne** 17:14
Oh amazing thank you. So we're saying, as of now, subject to change, 4 cores/8 threads and 32 GiB RAM will handle PeerDAS just fine. That kind of machine is between 10-20% CPU utilization right now.

**yorickdowne** 17:15
Which, and this is my very personal interpretation, means that the new foundation recommendation of 8 cores/16 threads and 64 GiB RAM is there to not lock Ethereum into any one particular path: That kind of machine will handle whatever the protocol does in the next few years

**yorickdowne** 17:16
But stakers can reasonably build as they have been, and react by replacing their node, if they need to in future.

**jtraglia** 17:37
Yes, all of that sounds accurate to me 👍

**parithosh** 18:13
sorry about the delay, but peerdas-devnet-4 should go live tomorrow. i can also ping you if you would want to run a node and validate this info yourself 😄

**jimmygchen** 22:56
^ Reminder to vote on the breakout call poll here everyone - also wanted to make sure we have at least one person representing each team if we end up moving it


### 2025-02-06

**jimmygchen** 00:05
Forgot to mention that one thing we need

**parithosh** 13:02
Sorry our ansible stack for peerdas has bit-rotted for peerdas more than I expected, fixing a few more things and we should be up shortly. I'm dumping what kurtosis configs exist and backporting changes into ansible now, its just taking a bit😅
[attachment: 9j9tma.jpg]


### 2025-02-07

**parithosh** 09:02
okay i traced down the weirdest bug ever...
when i set  `export DEPOSIT_CONTRACT_ADDRESS="0x6f22fFbC56eFF051aECF839396DD1eD9aD6BBA9D"` on the genesis tool, all the blocks built are missing (even for deneb, let alone peerdas). But when i remove it, it defaults to `DEPOSIT_CONTRACT_ADDRESS="0x424242..."` and then it works and produces blocks! is there some specific reason why one deposit contract works and the other fails? 😅  As far as i can tell, the genesis tool doesn't have any specific logic so any address should work, but it could ofc be our tool as well...

**parithosh** 10:47
Peerdas-devnet-4 is live! 😄
https://peerdas-devnet-4.ethpandaops.io/

We have dora running here: https://dora.peerdas-devnet-4.ethpandaops.io/

There are blobs and transactions being submitted to the network. Fulu went live just now and the network is stable so far.

**agnxsh** 10:51
fingers crossed

**agnxsh** 10:51
🙂

**agnxsh** 10:51
for a couple of days atleast

**agnxsh** 11:21
some findings
1. <@498331483732312075> i see a quick fork and recover
[attachment: image.png]

**hangleang.eth** 11:21
are all node just fullnode?

**agnxsh** 11:22
2. same for nimbus geth 2
[attachment: image.png]

**hangleang.eth** 11:22
yeah thanks, looking into it

**agnxsh** 11:23
i still haven't found any supernode on dora yet

**agnxsh** 11:23
looking....

**hangleang.eth** 11:23
participation rate dropped is not a good sign

**hangleang.eth** 11:42
<@199561711278227457> can I have grandine image update please?

**hangleang.eth** 11:44
it contains some fixes from the scenario tests

**agnxsh** 11:44
i think we don't have supernode peers, toggling the supernode peers in dora does nothing

**agnxsh** 11:44
might slow down syncing

**agnxsh** 11:44
significantly

**agnxsh** 11:45
according to this diagram, alot of the peers are lonely custodians
[attachment: image.png]

**agnxsh** 11:49
but if there are forks now, we are now sure no one reconstructed _incorrectly_

**agnxsh** 11:54
if clients can sync from this devnet, solely based on the sample size, their column sync mechanism is indeed very practical, rather not optimistic

**parithosh** 12:21
which branch or commit?

**parithosh** 12:22
everything should be a supernode :/

**parithosh** 12:22
can you check the flags if the supernode flags have been properly set?

**parithosh** 12:22
it could ofc be thatthe dora view is wrong

**hangleang.eth** 12:25
this commit `c4e3807`: https://github.com/hangleang/grandine/commit/c4e3807012b8922f20ec3d6eebdf418af1b54c0f

**skylenet** 12:28
The dora view is wrong. It's still using `csc` field from the ENR instead of `cgc`. But if you check the peer details, all peers report a `cgc=0x80 (128)`, which means that they should be supernodes.

**agnxsh** 12:29
Thanks for the clarification 😀

**parithosh** 12:31
phew, was afraid there was a misconfig 😄

**parithosh** 13:04
gradine was just updated

**parithosh** 13:04
and teku-geth-3 might also need some love
[attachment: image.png]

**dmitriishmatko** 14:43
there are issues on Teku side, but I also see this a lot:
```
tech.pegasys.teku.ethereum.executionclient.response.InvalidRemoteResponseException: Invalid remote response from the execution client: TimeoutException
```

**dmitriishmatko** 14:50
is there a way to open metrics, I forgot?

**parithosh** 14:51
grafana.observability.ethpandaops.io/

Does this work for you? Can you login?

**dmitriishmatko** 14:52
all good, thank you!


### 2025-02-08

**fradamt** 07:23
Does this seem ok as the mempool change to the EIP? https://hackmd.io/@fradamt/mempool-change

**agnxsh** 07:34
> The KZG commitments match the corresponding blobs and cell_proofs. This requires computing the extension cells for all blobs , and verifying the respective cell proofs (Note: the verification can be optimized using verify_cell_kzg_proof_batch to verify all cell proofs for all blobs at once)
Maybe not a change, but `verify_cell_kzg_proof_batch` is the only public API exposed in regard to cell proof verification for `c-kzg-4844` and most likely same for the rust implementation

**jtraglia** 14:09
Yes it is the only verification function. But the key information there is that everything should be verified together, rather than each blob at a time. Maybe it should be rephrased a bit.

**agnxsh** 14:10
Exactly

**jtraglia** 15:40
Should we enforce a blob limit for these transactions? I recall someone at devcon suggesting we limit blob txs to one blob. I think that would be a good idea. Looking ahead to when we have more blobs (say 64 blobs), it will take a decent amount of time to verify large txs. On my three year old system, it takes ~600ms to verify 64 blobs worth of cell proofs on a single thread. If split across 8 threads, it takes 95ms. If split across 16 threads, it takes 56ms. With 1 blob, it takes 16ms. For reference, in Electra it takes ~10ms to verify 9 blob KZG proofs in batch.

**_shemnon** 16:12
The problem is OP and Arbitrum already post batches of 5-6 blobs, so we would be going after an established use case.  And they will push back. There is compression and block overhead in the blob, and they need the blob groupings to be atomic.  This may force them to put all compression and checksum overhead in each blob, reducing efficiency.

**jtraglia** 16:26
Hmm good point. Verification of 64 blobs together is more efficient together too (~600ms together vs ~1000ms individually). Would the mempool be okay with these verifications taking so long? It's not exactly time sensitive, right?

**_shemnon** 16:27
64?  yikes.  Sounds like we need a limit, just make sure it's 6 or higher. Perhaps the L2s should be made aware of the upper limit sooner rather than later so they can code it into their batchers.

**jtraglia** 16:41
I'm not sure what the ideal limit is. Maybe 16?

**fradamt** 17:12
We definitely need a limit, I think we should clearly tell L2s that even if they use batches > 6 after Pectra, we might set the limit to 6 eventually

**jtraglia** 17:29
Could we make it a power of two, 8?

**_shemnon** 19:34
perhaps float the notion of a limit  <#829412277782315008> ?

**_shemnon** 19:34
they may already be coding 9 in


### 2025-02-10

**jimmygchen** 00:44
Issue for next breakout call:
https://github.com/ethereum/pm/issues/1284

Reminder that the new time and frequency will start this week, feel free to add agenda to the issue.

**jimmygchen** 07:47
The mempool changes looks good to me. I made an attempt to list out a summary of other changes that's needed for this: https://hackmd.io/@jimmygchen/rk9C3MwY1x

**parithosh** 13:01
Could grandine have a look at the peerdas-devnet-4 nodes? they seem offline


### 2025-02-11

**dapplion** 00:48
Do you foresee us in the future changing the Cell size? <@520034910149410861> <@857052906495017000> <@478543974156730369>

**jtraglia** 00:56
Not tagged, but I could see this potentially happening in FullDAS. Smaller cells & more samples.

**jimmygchen** 02:22
With full peerdas, samples changes from full columns to cells, and num of samples increase with blob count.

So yeah, samples are smaller than 1D (column -> cell), but any reason to change cell size? Cell data is currently 2 kb - they're already pretty small, what are the possibilities and reasons to change this?

**jtraglia** 03:05
I believe the ratio between sample (cell) size and sample count isn't linear. These are made up numbers, but for example, instead of 2048-byte cells and 50 samples per slot we could have 512-byte cells and 150 samples per slot. So lower bandwidth requirements with the same security guarantees.

**jtraglia** 03:07
<@520034910149410861> and <@555483069038198827> please correct me if I'm wrong.

**jimmygchen** 04:01
A few more questions re 2D sampling: 
- with increasing blob count and assuming a fix cell size (`FIELD_ELEMENTS_PER_CELL`), the number of total cell sample increases, does the required `SAMPLES_PER_SLOT` increase?
- if the columns get too large, we may want to increases `NUM_COLUMNS` to reduce the size of the column being distributed and this would mean a change in cell size right? 

What we're trying to figure out is, whether the change to "moving cell proof computation to tx sender" would make it hard  to change these parameters in the future (breaking change for both CL/EL?), if the EL or tx sender has knowledge of the das parameters and how the proofs are being computed.

**hangleang.eth** 05:06
It seems the syncing issue, I already reported the bug to the team. I will look into it more in deep tomorrow, right now I’m on the road

**matthewkeil** 08:53
Just noticed that its every week now and not every two weeks.  FOCIL breakout room is biweekly in the same time slot with a meeting tonight

**fradamt** 09:00
I would say let's have the meeting today anyway, and discuss what to do with the time.

**parithosh** 12:15
There were some breaking changes + features merged in on the EL side that would mean using the `latest` geth (for e.g) would activate EOF on fulu too). So we're gonna have to pin an older version that works without fulu for PeerDAS testing purposes. 

I've created this image: `ethpandaops/geth:PeerDAS`, so please use that for all peerDAS testing now onwards - until we start collabing with ELs and need their involvement. It will read FULU and throw it away, so its acting how we want it to for peerDAS.

**dankrad.eth** 12:56
hmm I'm confused, I think they are in direct relation to each other as long as you keep the coding rate constant

**jtraglia** 13:41
Ah okay. Yeah I was wrong. Is it accurate that with 2x erasure coding, the required unique sample count would be ~7 (to have 99% confidence that all of the data is available) regardless of the total data size or sample size? So seven 2048-byte samples vs seven 512-byte samples would provide the same DA confidence.

**fradamt** 14:00
- No (ish). Whether in 1D or in 2D, the sample count for a certain security level is more or less independent of the total number (and thus also size) of samples. E.g. in 1D we'd be fine with 8 samples (columns) even if we moved to 256 columns, so halving the cell size (doubling `NUM_COLUMNS`) would halve the sampling load.
- Imo the main reason we would want to lower the cell size is for making 1D sampling cheaper. If we stop caring about 1D sampling completely, and downloading columns is only for distribution purposes (not for security, e.g. same-slot 2D sampling), we wouldn't need to reduce the cell size to reduce the distribution load, we could just download less columns (e.g. we could download 4 columns instead of 8, still halving the distribution load. If we really don't care about security at this step, we could even pack them into a single subnet, e.g. have 32 subnets, 4 columns per subnet and each validator only custodies 1 subnet). We might still want to reduce the cell size to make 2D sampling cheaper, but that seems much less impactful? Given that we're talking about 35 KBs versus 140 KBs per slot, all fairly negligible

**parithosh** 14:01
PeerDAS breakout room is happening now: https://ethereumfoundation.zoom.us/j/87225793361?pwd=Pe0H4sFMX9wr1HFRLfQo3yrDB6a4hk.1

**fradamt** 14:06
proposal: keep the peerdas call at this time on the week when it doesn't overlap with FOCIL, and put it back at the previous time (11 UTC, or CET, don't remember) every other week, so Asia/Australia people can join  (more easily) once every two weeks. Also just to avoid having to change day or go back to the drawing board about finding a time

**fradamt** 14:23
alternative proposal: clash with epbs breakout 😁

**parithosh** 15:00
Test cases to run:
Devnet-4:
- Increase blob count
- Once lighthouse image is ready, use their delayed publishing of blobs and columns
- resync 1 node of each CL, first genesis sync, then checkpoint sync
- if passing, resync 20% of nodes to then become full nodes
- if passing, resync ~60% of nodes to become full nodes

cc <@892053833121923094> there's a potential future change in which the cell proof computation would be moved from CL to the tx sender. What would be the appropriate place to spec and test such a change? Some basic details here: https://hackmd.io/@jimmygchen/rk9C3MwY1x . Is there EELS for mempool related changes? Are there hive tests or a txpool hive test suite? If yes, how do we add such a change as a test there?

**cskiraly** 23:42
I’m a bit late to this party and I see <@520034910149410861>  has already answered most questions, so let me just add a bit more detail.
- Sample count almost only depends on the code rate. There is a slight dependence on the actual N (number of segments), because we have a  hypergeometric distribution instead of the binomial distribution used for approximation, but the difference is negligible with typical parameters. Details are e.g. here https://colab.research.google.com/drive/1Di1-hBae8tZr1tZqcu1JqYycOFy8FdAy
- The main difference between the 1D and 2D calculation for sample count are in the coding rate. There are some details though:
    - What we do in the calculations is to put an upper limit on false positives (you think it is available, but it is not). We’ve always aimed for a much more stringent false positive rate in the 2D case than in the 1D case, because in the 2D case we can afford this. That’s why you see 16 (out of 128, but that’s not that important) in one case, while 72 (out of 512*512) in the other case. If we would aim for the same limit for 1D, we would need I think 25 out of the 128.
    - What I’ve wrote above is also not 100% precise. The 1D RS code gives you an exact bound, but in the 2D case probabilities depend on the erasure pattern. We play it safe and count with the worst case pattern (adversarial erasure). In case of random erasures we would need lass samples.

**cskiraly** 23:42
- There is some advantage in having 512 byte cells in the 2D case, as it fits in a single IP packet. Whether we use TCP or UDP, that could matter in situation where we have packet drops.
- 35 KB vs 140 KB would be a nice difference for someone who does sampling only, but we don’t have such nodes in the plans for now. If we add the block size, and also some custody requirement, it indeed starts to be a negligible difference.


### 2025-02-12

**jimmygchen** 00:02
Sample cell size questions

**jimmygchen** 00:03
Was there a decision on the call?

**parithosh** 04:11
We wanted to discuss it async on this chat. 

I'd be in favour of a time that changes weekly, that way you + other apac people can also join <@466006586477772831>


### 2025-02-13

**jimmygchen** 04:53
Thanks, sounds like a good plan - we've got a few thumbs up here,  and on Francesco's comment above too. 

If so, breakout call next week back to tues 10am UTC 🙂 I'll create a new pm issue.


### 2025-02-14

**jimmygchen** 07:34
A more detailed write-up on this, nothing new from what we discussed earlier, but just hoping to give others a bit of context and get some feedback from the EL teams: 
https://hackmd.io/@jimmygchen/HkUpFliYJx

**jtraglia** 09:24
Nice! This looks great. I'd also like to share that it'll soon be possible for CLs to "extend blobs" ("compute cells" is more clear IMO btw 🙂). We've added the function to the specs (https://github.com/ethereum/consensus-specs/pull/4128) and implemented it in ckzg (https://github.com/ethereum/c-kzg-4844/pull/534). Hope to have a new ckzg release with this sometime next week.

**parithosh** 11:49
hmm i tried resyncing lighthouse-geth-5,prysm-geth-5 and teku-geth-5 and they all fail with the EL crashing on the electra slot. Does someone have ideas? I know lodestar was also struggling with this when genesis syncing <@931591385545584640> . It could also be a config issue, but if a node produced the block then the same one should be able to sync it too

**parithosh** 11:50
ah this was with checkpoint sync, im going to try genesis sync first

**matthewkeil** 11:50
what was the error that they got from the EL

**matthewkeil** 11:50
we found a couple different errors

**parithosh** 11:58
the el had the invalid block (Error: invalid merkle root) on block 32

**manunlp** 14:13
Right after electra, Prysm says that:
[attachment: image.png]

**agnxsh** 15:27
did you find it while syncing or otherwise?

**manunlp** 15:34
while syncing

**hangleang.eth** 15:36
can we use default el image?

**hangleang.eth** 15:41
got `newPayloadV4 must only be called for prague payloads` but the sync is progressing

**matthewkeil** 15:57
So we were able to get around those two on the PeerDAS image. We are getting rejected with "building on previous invalid block". I didn't see the invalid root 
 Error but it's possible that error got buried and all we saw was our error when we submitted the next block. Will dig in the logs again when I'm at the keys

**manunlp** 17:04
I never tried to sync prysm from a checkpoint sync.
I did try to sync it (with success) from genesis (with both an empty and a pre-existing database).

**manunlp** 17:05
On both a finalizing AND an unfinalizing network.

**parithosh** 18:41
feels like this could be a EL bug then? if there's nothing off in the CL


### 2025-02-15

**manunlp** 10:18
Either an EL bug, or either the exact same bug on LH, Teku and Prysm.

Do you know the commit corresponding to 
```
docker.ethquokkaops.io/dh/ethpandaops/geth:PeerDAS
```
?

(Would like to reproduce locally and it's easier for me to run get directly geth on my computer and not inside docker.)

**parithosh** 18:12
it should be this PR: https://github.com/ethereum/go-ethereum/pull/31097
so: https://github.com/ethereum/go-ethereum/commit/665c8512f388bd79053dce81b3920f65eb617289

i.e, just before geth merged in the `start osaka fork` PR

**parithosh** 18:14
My current theory is that since we had one version of geth at the start of the chain and switched to this later - a fix PR might have been missing (we also moved from s1na's fork to geth master). 

We could:
1. debug this and backport the fix onto a peerDAS branch
2. just reset the devnet and start fresh, this time using the peerDAS branch all the way and never updating it till EL involvement is needed
happy to hear opinions, either approach works for me


### 2025-02-17

**hangleang.eth** 04:22
the el had the invalid block (Error:

**manunlp** 10:10
What about solution 3:
For `{lighthouse,prysm,teku}-geth-5` wipe EL and CL DBs and resync from genesis?

I'm currently on my computer syncing Prysm-Geth  from genesis (with [this geth commit](https://github.com/ethereum/go-ethereum/commit/665c8512f388bd79053dce81b3920f65eb617289)).
So far it syncs.

**manunlp** 10:10
If it works well, we can do the same for the remaining nodes.

**manunlp** 10:11
And in this case no need to reset the devnet.

**parithosh** 10:14
sure! let me know if it works for you

**manunlp** 10:19
Hum actually I get a lot of errors on geth:

Prysm is still syncing well, but my 50 cents guess it, when it reaches the tip, the BN will stay in optimistic mode because of geth errors.
[attachment: image.png]

**parithosh** 10:30
Yeah i think you're running into the same issue, so that leads us to the same 2 fix options as earlier 😅

**jimmygchen** 10:37
sorry a bit late to the party, has anyone tried other EL clients?

**manunlp** 13:26
As expected, Prysm can sync from genesis up to the head, but stays in optimistic mode because of EL issues.
As this devnet focuses on peerDAS, I'm not sure if we should bother trying other EL clients. (I would not say the same if we were in the fusaka devnet.)

==> So I vote **option 2**

**manunlp** 16:07
As discussed during the latest PeerDAS breakout, here is my PeerDAS validator custody implementation design proposal.
https://hackmd.io/@manunalepa/B1xJs2e5ke

**manunlp** 16:10
( <@688748669268132001> )

**dapplion** 19:45
Looks good! I am trying to find a design that does not rely on a custom backfilling algorithm. I think the tradeoffs here are not too bad https://hackmd.io/@dapplion/validator_custody_no_backfill


### 2025-02-18

**jimmygchen** 03:38
Also voted for 2. 

I know we also want to test some edge case scenarios (see <@531934490826768418>'s proposal below) - i was wondering if we want to test the unfinalized scenarios in a short living devnet instead? 
https://github.com/ethereum/pm/issues/1295#issuecomment-2663706890

I think having a stable running devnet is quite useful for testing sync,  so i can just start a local node trying to sync with peers on the devnet. We are also interested to see the network can hold up long enough without forking.

**jimmygchen** 06:46
Reminder, breakout call is back to the Tues 10am UTC (today for many)
https://github.com/ethereum/pm/issues/1295

**fradamt** 07:16
wait but now this means that next week it is again going to be at the same time as the FOCIL breakout <:crazycry:932693133546889216>

**dmitriishmatko** 09:16
wrong week was moved, yeah

**fradamt** 11:28
here's the EIP PR: https://github.com/ethereum/EIPs/pull/9378

**fradamt** 11:29
separately, the EIP probably needs a bit more work 😅


### 2025-02-19

**jimmygchen** 05:33
so for now we can stick with geth 1.14.13 for testing, but when we ELs start implementing the above change, what do we do 🤔 
ELs to maintain two forks? or might potentially need a way to disable EOF

**jimmygchen** 05:38
have asked in <#688075293562503241>

**matthewkeil** 07:23
btw I made a mistake and we were only optimistically syncing.  EL was not sync'd but CL was with 1.14.13...

**jimmygchen** 12:03
yeah <@688748669268132001> also had issue with running this version, it doesnt' produce block at all

**matthewkeil** 12:03
yep.  we didnt have a validator hooked up but will do that on the next round on our infra.  were just following CL head but EL was not fully sync'd

**jimmygchen** 12:05
looks like we can use latest geth branch and disable EOF ourselves, see Marius's response here: https://discord.com/channels/595666850260713488/688075293562503241/1341696483963179041

**agnxsh** 14:25
what percentage of ethereum node runners have 1728 - 1824 ETH as `total_node_balance`, ideally we should be able to sync in that network, with that % with >=64 `cgc`

**agnxsh** 14:25
can anyone give the %?

**agnxsh** 14:34
if we were to compute val custody with this
```
def get_validators_custody_requirement(state: BeaconState, validator_indices: Sequence[ValidatorIndex]) -> uint64:
    total_node_balance = sum(state.balances[index] for index in validator_indices)
    count = total_node_balance // BALANCE_PER_ADDITIONAL_CUSTODY_GROUP
    return min(max(count, VALIDATOR_CUSTODY_REQUIREMENT), NUMBER_OF_CUSTODY_GROUPS
```

**sibkatya** 14:41
Hey <@131476523050860545> could you please change the scrape and evaluation intervals to 12s and restart the metrics service for peerdas-devnet-4? Approved by Pari

**jtraglia** 14:57
Hey <@785811170387951616> I don't think we can accurately answer this. For one, we don't really know how much staked ETH certain nodes have. Though it might be possible to guesstimate this with validator registrations from relays.

**agnxsh** 15:03
until we have this data i don't think we can accurately/borderline estimate column sync speed on mainnet

**skylenet** 15:05
Sure. Just for beacon node metrics. Right?

**sibkatya** 15:06
yep

**jtraglia** 15:08
Can you elaborate on what the issue with that range is?

**agnxsh** 15:10
https://discordapp.com/channels/595666850260713488/1252403418941624532/1335964077159088138 i was referring to this chart by <@531934490826768418> , and that is the range when the beacon node should be able to reconstruct if i am not wrong. according to validator custody

**agnxsh** 15:10
hence, act like supernodes, or have all 128 columns available to serve?

**skylenet** 15:10
Done ✅  12s now on beacon /metrics endpoint.

**agnxsh** 15:14
we need to know that % of beacon node runners, with that range of ETH balance as per `total_node_balance`, to somewhat correctly estimate how much % of a peerdas network can behave like supernodes

**agnxsh** 15:14
correct me if i am wrong

**jtraglia** 17:38
A few months after pectra, to give operators time to do consolidations, we can calculate a lower bound supernode count by looking at the number of validators with a balance of 2048 ETH. I suspect there will be quite a few of them.

**jtraglia** 17:47
In that chart, it's a little difficult to tell which bar corresponds to which balance. But that balance range (1728-1824) would not be required to behave as a supernode (perform reconstruction & gossip everything). To be a supernode, you must custody 50% of columns (64 columns). Only nodes with 2048+ ETH would be required to do that.

**agnxsh** 18:25
<@592004585506340885> reasonable to have some test vectors on this function?

**agnxsh** 18:27
although it's pretty trivial

**manunlp** 19:02
For information the test vectors I created for Prysm:
https://github.com/prysmaticlabs/prysm/blob/validator-custody/beacon-chain/core/peerdas/das_core_test.go#L158-L167

**manunlp** 19:03
To match this blue curve:
https://hackmd-prod-images.s3-ap-northeast-1.amazonaws.com/uploads/upload_373aff4fc97dddec37fb01e9fbcd4fe9.png?AWSAccessKeyId=AKIA3XSAAW6AWSKNINWO&Expires=1739991802&Signature=7SrSXMElgy%2B04r0cyoBY1BNuZdE%3D

**agnxsh** 19:06
thanks alot

**jtraglia** 19:17
I get access denied when trying to view this.

**jtraglia** 19:17
[attachment: image.png]

**jtraglia** 19:20
Yes, in the networking test section. I can look into this later, when I have time.

**manunlp** 19:23
[attachment: image.png]


### 2025-02-20

**jimmygchen** 00:34
looks like we''ve lost some nodes on devnet-4, seeing a few missed blocks from lodestar and prysm on recent slots

**jimmygchen** 00:35
but we're still at 76%

**0xtylerholmes_** 02:15
Are the images [here](https://notes.ethereum.org/@ethpandaops/peerdas-devnet-4) for kurtosis still the be best versions to use for local devnet testing?

**jimmygchen** 02:34
I think these are still the images currently running on devnet, and are mostly quite stable.
Most clients have made  some fixes since then, so may be worth rebuilding some images.

**0xtylerholmes_** 04:10
I’ll try pulling updated images. I haven’t been able to get a successful fork with that configuration.

**jimmygchen** 04:11
what issue are you seeing?

**jimmygchen** 04:11
I think the exact same images used in peerdas-devnet-4 would be fine (except for the geth image)

**jimmygchen** 04:55
<@520034910149410861> <@564345498471759890> some metrics to measure of effectiveness of `getBlobs` and Distributed Blob Publishing:
- the EL hit rate is pretty high, we always get *some* blobs from the EL
- miss blobs per minute range from 0-8 blobs, we currently don't do retries on `getBlobs`, but a retry on `getBlobs` after some milliseconds could improve this.
- the node is constantly publishing a small number of blobs (it only publishes what it hasn't seen on gossip)
- this is using geth, we know that the performance varies across EL, but geth is pretty fast.

This is metrics from mainnet today, which isn't too bad, but if we can bring down the missing blob count further, local block builders may not have to publish blobs / columns at all.
[attachment: image.png]

**agnxsh** 05:07
Does it actually ever happen that you send versioned hashes 1,2,3,4,5 and you get  ,2,3, ,5? Read _ as null.

**jimmygchen** 05:07
yes, it means EL doesn't have it in its mempool

**agnxsh** 05:09
So practically can getBlobs totally replace gossip validation of blobs? Say after a couple retries?

**jimmygchen** 05:10
I don't actually know if retry helps. Im not familiar with the EL side of things, would be an EL question

**agnxsh** 05:11
It could save cpu quite significantly every slot, that is 9 kzg verify proofs and 9 inclusion proof verifications for pectra, looking at the graph i guess getBlobs almost always serves 4-6ish per slot atleast

**agnxsh** 05:13
From the second point it seems getBlobs even serves more per slot, that’s even better savings on cpu and bandwidth. Nice.

**jimmygchen** 05:16
i dont know if it actually save bandwidth, because IDONTWANT doesn't really work :/

**jimmygchen** 06:15
cross posting here for visibility - drafted a PR on PeerDAS readiness here:
https://github.com/ethereum/pm/pull/1314

**manunlp** 08:41
Do you have an example of missed blocks from Prysm?

**manunlp** 08:41
I cannot find one. (Apart from `prysm-geth-5`  of course)

**fradamt** 09:01
what do you mean by "the node is constantly publishing a small number of blobs (it only publishes what it hasn't seen on gossip)"?

**fradamt** 09:06
It would be helpful to have something like a distribution of miss rate based on the first seen time of a blob in the mempool, or first seen by the proposing node. E.g. you'd expect that there are no misses for blobs that appeared in the mempool 6s before proposing, some misses for blobs that appeared 3s before proposing, a lot of misses for blobs that appeared 1s before proposing? (just saying numbers to explain what I mean, I don't know what are propagation times in the mempool)

**fradamt** 09:07
Speaking of which, that would be another useful data point in itself. How are propagation times in the mempool, when there's N blobs going through it?

**dmitriishmatko** 09:14
Sorry if already asked
I have 4 custody req plus 8 for validator custody
I need 12 or it combines to 8?

**fradamt** 09:17
8. Validator custody overrides the regular custody min of 4, let's say

**dmitriishmatko** 09:21
and do we drop sampling with this? it becomes completely useless

**dmitriishmatko** 09:21
I mean extra sampling

**dmitriishmatko** 09:21
just check that custody for this block is filled

**fradamt** 09:26
Yeah, `SAMPLES_PER_SLOT` is just the min number of columns (custody groups to be precise) you need to download. If your advertised custody is >= `SAMPLES_PER_SLOT`, you're done.

**fradamt** 09:27
E.g. a full node with custody = 4 needs to download an extra 4. A validator never needs to do any extra sampling

**dmitriishmatko** 09:28
> E.g. a full node with custody = 4 needs to download an extra 4
Assuming it's not voting for forkchoice it's just a complication of software

**dmitriishmatko** 09:29
it's passive node

**fradamt** 09:30
By that logic we could have full nodes not download anything

**dmitriishmatko** 09:31
no, it serves for data sharing

**dmitriishmatko** 09:31
sampling is not stored and doesn't serve

**fradamt** 09:33
Sampling is primarily for security. The whole point of DAS is that you can have decent guarantees that the chain you're following is available, and that only a small minority of the network can be tricked into thinking otherwise

**fradamt** 09:34
That said, serving is not super important for this purpose but I think full nodes should at least store the sampled columns

**fradamt** 09:39
Here's the conversation about this decision in case you're interested: https://discord.com/channels/595666850260713488/988798065894907934/1270680679562215507

**manunlp** 09:46
>  I think full nodes should at least store the sampled columns
~~In this case, why not simply say that a full node should custody 8 columns instead of custodying 4 columns + sample 4 extra columns?

If a full node should store the sampled columns, the only difference between sampled columns and custody columns is that the sampled columns won't be requestable by peers. (Since the announced `cgc` is 4 and not 8.)

The main advantage I see for full node in the 4+4 version contrary to the 8 version, was in the 4+4 version, you need half the disk storage compared to the 8 version.

If, in the 4+4 version, we need to store the 4 sampled columns, this advantage disappears, and I don't really see what other advantage remains.~~

**agnxsh** 09:52
one question regarding column syncing: lets say i have downloaded and verified a block of say slot 24 while syncing, do i need to wait until i can download all my local custodied columns of slot 24 before persisting this downloaded and verified block (at slot 24) to the database, or can i optimistically persist the block and advance slots for downloading blocks, and slowly backfill and download the next columns independently? 

if i advance slots for blocks independently without waiting to download all columns for a given slot, isn't my BN ready faster (except for being able to serve columns for a while as it would be still downloading and persisting columns)?

**manunlp** 09:56
In prysm we do sync blocks and columns (and blobs, pre fulu) in parallel. However, a block will be considered as available if it is verified and if all needed columns are downloaded and verified.

**agnxsh** 09:57
alright, thanks!

**agnxsh** 09:59
it means if the columns haven't yet been downloaded but the block is, and someone root requests prysm that block, prysm won't respond or say it's unavailable, correct?

**dmitriishmatko** 10:06
comparing to all el data and other cl data storage gains are so negligible, it's less than 5%
and it's even not a validator
we'd better have clear and simple spec instead

**manunlp** 10:07
>  it's less than 5%
With 3/6 blobs, I agree. Will be less negligible when we increase the blob count.

**manunlp** 10:10
~~My opinion is: If we say a full node (without validators) should store the **sampled** columns, in this case, just let's say a full node should custody 8 columns.~~

**dmitriishmatko** 10:10
4 columns = 1/32, 1/16 of blob size
so for 16 blobs it's like 1 blob in Deneb for storage
+16Gb 
while we need 1tb only for el

**fradamt** 10:25
You can see some of the rationale in the discussion I linked above, though I am struggling to find where exactly Nishant first wrote down the problem he had with the original design (which was what you're saying here, just set min custody to 8)

**manunlp** 10:28
I guess the issue with the original design was a decrease in the published `cgc` when we want to switch from subnet sampling to peer sampling.

With the `4+4` idea, the `cgc` remains the same.

**manunlp** 10:29
But the question remains the same with peer sampling: Should columns sampled via peer sampling be stored?

**fradamt** 10:29
Yes, that was the issue. In principle this allows more flexibility in such a switch (or to some other sampling scheme even). Whether it is worth the extra complexity right now, idk, I think it's up to you guys to decide

**fradamt** 10:30
I would say that it should be stored. Otherwise, most full nodes could in principle decide that something is available, but not actually have the data to reconstruct (even if they wanted to get together offline and do so).

**fradamt** 10:32
Tbh I also only recently realized that only nodes that are explicitly advertising custody of something are asked for historical data. I thought anyone in a subnet would keep the data and also serve it.

**manunlp** 10:32
> Tbh I also only recently realized that only nodes that are explicitly advertising custody of something are asked for historical data. 
It is, at least, the prysm behaviour. Prysm will only ask for columns announced in the peers `cgc`. (Prysm won't look at peers subscribed subnets)

**manunlp** 10:37
I remember now. It had to deal with the minimum value of announced `cgc`. Setting it to `4` (and not `8`) definitly works for both subnet sampling **and** peer sampling. If we decide to set the minimum value to `8`, then, even with peer sampling, this value will have to be `8` (while `4` will be enough since 4 extra columns will be peer sampled.)

So, I withdraw what I said a few minutes ago, let's keep the `4+4` mechanism.

**dmitriishmatko** 11:48
we could add sampling whenever it's really needed
for now, I'd just bump full node requirement to 8 and remove extra sampling from the spec and software
if we need sampling in G fork, we could add it in G-spec

**fradamt** 11:52
well, the behavior makes sense (and is required?) if nodes are not storing the extra samples

**fradamt** 11:53
I'd say it's up to client teams to figure out what they want to do here. Maybe put it on the agenda for next week's breakout? I don't really care either way

**dmitriishmatko** 12:22
and it's not slightly more space occupied for full-node
There are pros: it serves more good for whole network
it's strange that we need 2x full-nodes to sync any 1 validator node for da sync while all other data is in place

**dmitriishmatko** 12:24
I will add comment

**manunlp** 12:55
> if we need sampling in G fork, we could add it in G-spec
**peer** sampling you mean?

If so, the advantage of the 4+4 solution is any client can switch from subnet sampling to peer sampling without requiring any hard fork.

**skylenet** 14:10
We have devnet-5 (aka devnet-4 relaunch) up and running https://dora.peerdas-devnet-5.ethpandaops.io/ . The main difference is that it's using a fixed geth version now. https://notes.ethereum.org/@ethpandaops/peerdas-devnet-5

**skylenet** 14:52
I'm thinking about deleting devnet-4 soonish (~tomorrow) . Please let me know if you want me to hold off.

**manunlp** 15:05
<@498331483732312075> it seems `grandine-geth-1` has some troubles.


### 2025-02-21

**jimmygchen** 01:00
Just thinking out loud - does it make sense to have some minimum requirement on distributed blob publishing under PeerDAS? Under the current spec (https://github.com/ethereum/consensus-specs/pull/3864/files), clients are required to publish all blobs upon successful retrieval from the EL.

We discussed this earlier and agreed to leave it up to the client teams, but  I wonder if some more predictable behaviour (e.g. prioritise publishing the node's custody columns) would help making sure columns are evenly published? 

Right now Lighthouse uses a gradual publication mechanism to avoid excessive bandwidth on the publishing node, and we divide the columns into 4 batches randomly, and publish them out in intervals. (so first batch we send out 32 columns to 6-8 peers)
But i guess it may be very useful to have clients publish columns with a different strategy, say 50% of all columns, each to 2 mesh peers, or all columns, each to 1 mesh peer.

Now after typing this, i feel like it may make sense sense to have different impls - would love to hear thoughts on this though!

**skylenet** 08:31
I'm doing some changes on devnet-5 regarding lodestars validators. Splitting them across more nodes. Should be done in a couple of minutes. Some participation drop is expected.

**hangleang.eth** 09:38
thanks <@531934490826768418> for reporting this, there are some failed spec test on fulu, the team is working on it now

**arnetheduck** 11:10
I haven't followed for a bit - has there been any progress on the supernode issue in peerdas? ie evaluating peerdas without supernodes?

**manunlp** 13:04
What's the "supernode issue" you are referring to?

Clients are currently implementing validator custody, which will make nodes managing enough ETH via connected validators clients by default supernodes.

**manunlp** 13:04
[attachment: image.png]

**sauliusgrigaitis** 14:32
But this is not enforced by protocol? I mean a large validator can patch the client and avoid validator custody without on-chain penalty?

**matthewkeil** 14:37
Looks like we are fully up and running <@131476523050860545>.  Thanks again for the help with that!!  I got the keys on our hosted nodes setup correctly and those indices (2080-2099) are attesting/proposing fine now

**skylenet** 14:38
and... devnet-4 is gone <:rip:847932976212738048>

**manunlp** 14:39
Yes. There is no accountability.

**fradamt** 14:46
All they would gain by doing that is save a bit of bandwidth. I imagine operators with billions of stake would not want to maintain a patched client just to not use more of the Gbit connection they anyway most likely already have

**fradamt** 14:48
If that turns out to be a problem we can always add accountability, and in the future we anyway might want to do that. But for the time being I wouldn't worry about it not being effective, I think there's almost no chance that any meaningful amount of the stake disables it

**sauliusgrigaitis** 15:20
The interesting outcome of such non-accountable duties is that often the correctness of implementation is accidentally (or maybe even intentionally) overlooked. For example, when we compared Grandine's aggregation duties with other clients we found that some other clients actually underperform for aggregation. The funny thing is that such underperforming client actually uses fewer resources so users prefer it because it utilizes fewer resources to get the same validator rewards. I mean there is simply no motivation to even correctly implement this non-accountable functionality  in the client because the client becomes less attractive compared to a more broken client that gives the same rewards and uses less resources compared to a correctly working client.

So I would strongly suggest designing a solution that has on-chain penalties.

**dapplion** 17:17
Your specific example about the aggregation bug got the dedicated attention of our engineers until we fixed it. I also believe that the chance of forked clients for minor bandwidth savings is very low. Therefore we only need  (1) monitoring / testing of clients (2) get client teams to fix issues. Seems easier than implementing on-chain penalties

**sauliusgrigaitis** 17:21
Bandwidth and computing resources required for correct aggregation on a node with a large number of validators is very large, it's not minor.

**sauliusgrigaitis** 17:22
While I prefer on-chain penalties I also agree that often it's hard or even impossible to design a great on-chain penalties system.

**sauliusgrigaitis** 17:29
So I'm just trying to say that obviously if there is no hard motivation (on-chain penalties) - we can't rely that nodes will perform as these duties as good as other duties with on-chain penalties. I personally think that duties without on-chain penalties are protocol's flaws. So if we see an elegant on-chain penalty design for new duties, then I think we must include it.

**dapplion** 17:54
<@131476523050860545> I'm running a LH node using this dir as `--testnet-dir` but all discv5 queries come empty https://github.com/ethpandaops/peerdas-devnets/tree/master/network-configs/devnet-5/metadata are these the correct bootnodes?

**skylenet** 18:21
Should be correct if it matches the ENRs in here https://config.peerdas-devnet-5.ethpandaops.io/api/v1/nodes/inventory . I’m AFK rn, so it’s hard for me to compare and check.

**skylenet** 18:24
You could also SSH into one of the lighthouse VMs and compare your config with one there.

**arnetheduck** 19:02
yeah, this is what I was referring to - ie it's no longer a p2p network at that point, but rather a supernode network with two categories of nodes - basically, it means that these nodes become high-value targets for disruption and our "decentralisation" is only as good as the amount of these nodes

**arnetheduck** 19:03
altruistic or no is a bit of a different matter - as long as each node on the network more or less performs the same function, we can deal with a few stragglers not doing it (ie bugs, etc), because the overwhelming majority of nodes can cover for them - when there are special nodes, they become the weak link

**arnetheduck** 19:05
I kind of agree that operators will not switch it off just like that, to save a bit of bandwidth - but also, if the supply of such nodes is small, that's a problem in and of itself

**arnetheduck** 19:07
just like we've handed over block building responsibilities to mev relays, which have been the source of most "outages" or at least instabilities on eth2, so will these nodes become a focal point for disruption

**jtraglia** 19:08
What would you consider to be a small supply?

**arnetheduck** 19:11
lol, you tell me 😉 we tend to think of ethereum as having about 3-5k nodes participating on a "mostly equal" basis - this is one layer in its resilience against censorship etc - let's say we bring it down to .. 30 .. that's probably a number we can agree would be .. dissatisfactory.

**arnetheduck** 19:12
30 is something you can fairly easily put out of service if you put your mind (and money to it) .. 3k, less so. so what's the real number? no idea - which is why I'm asking the question

**jtraglia** 19:23
I believe there will be more than 30 supernodes, probably 100+. I imagine lots of staking providers will be supernodes & some individuals (like myself) will do it altruistically. But yeah, I have no idea either.

**jtraglia** 19:23
According to this dune dashboard (https://dune.com/hildobby/eth2-staking), there are ~80 known entities with 2048+ ETH. But we don't know the validator/node breakdown of their setups. Like I mentioned before, we could use relay registrations (which are publicly available) to get a rough number of validators per node. It's possible to group validators by registration timestamp.

**jtraglia** 19:24
<@792404665068158998> is this something you'd be interested in doing? Or do you have any other ideas?


### 2025-02-23

**jimmygchen** 23:53
The main thing that we rely on supernode doing are these, ordered by importance IMO
- distributed blob publishing to help propagation and support high blob count
- reconstruction to ensure data availability (with #1 functional, this is less frequently used)
- serving rpc data

The number of super nodes mainly benefits #3 above, but i don't believe there's high reliance on them serving data on a large network - we should also avoid that as much as we can. For #1 and #2 we just need *some* supernodes to be available. So Im not sure if there's much benefit to add accountability.

For high stake node, I also don't believe there's much incentive to do that - reducing bandwidth usage while sacrificing security (the more columns they custody, the harder for them to get tricked into voting for an unavailable block)

**jimmygchen** 23:55
it's hard for me to imagine a large entity running < 5 nodes. "number of validators per node" may not be accurate because i believe most professional setup would have validators connected to more than one node.


### 2025-02-24

**agnxsh** 14:43
as per this (pseudo sql-ish) query

**agnxsh** 14:43
https://dune.com/queries/3383110/5677040

**agnxsh** 14:44
30/80 have more than 100k ETH staked

**agnxsh** 14:44
considering both entry and exit queues

**agnxsh** 14:44
we should be at 20%-ish with supernodes

**agnxsh** 14:45
would be very valuable

**jtraglia** 14:47
Where does the 20% figure come from? That seems quite high.

**agnxsh** 14:47
based on standard vcs attached to the bn number

**agnxsh** 14:48
by institutions

**jtraglia** 14:49
But yes, I think these big staking entities will split their huge stake into many 2048 ETH validators, ideally spread across many nodes. It would cool to reach out & ask them what their expected setups will look like post-Pectra.

**agnxsh** 14:49
we can ask lido/ethstaker for these mean numbers than counting registrations

**agnxsh** 14:49
> It would cool to reach out & ask them what their expected setups will look like post-Pectra. 
exactly

**jtraglia** 14:49
That would a lot easier lol

**agnxsh** 14:50
then take a considerable error margin/ tolerance value and test with that %

**jtraglia** 14:52
Not ethstaker though. They aren't a staking entity.

**agnxsh** 14:52
let's say if they say 6 vcs to 1 bn, we can try a supernode % that would back calculate to 9 vcs, which would result to even lesser supernodes than a real-ish mainnet situation

**agnxsh** 14:53
oops, coinbase it is then

**agnxsh** 14:53
they are top 2, lido, coinbase

**sauliusgrigaitis** 15:26
I heard that at least some liquid staking protocols are not going to consolidate fast because their entire infra (rewards calculation etc.) is optimised for 32 ETH stakes. It may take years for them to update the infra and eventually consolidate. More centralized entities should not have this problem.

**francis.li** 23:46
Hey y'all, curious what kurtosis file are you guys using currently? I tried to use the one defined in https://notes.ethereum.org/@ethpandaops/peerdas-devnet-4#Kurtosis-Interop-Conifg-Pre-devnet-testing, but prysm seems to panic with `ethpandaops/prysm-beacon-chain:peerDAS-01705d1` image 🙏

cc: <@531934490826768418>


### 2025-02-25

**jimmygchen** 00:22
The config may need a bit of update (there's a new devnet-5 page)

**jimmygchen** 00:24
Image currently used on devnet-5
https://github.com/ethpandaops/peerdas-devnets/blob/eba5c0f8c839b72216a3f1e78322b2af611d8edd/ansible/inventories/devnet-5/group_vars/all/images.yaml#L1-L17

**jimmygchen** 00:28
If you pull `ethpandaops/prysm-beacon-chain:peerDAS` that would get the latest image built (3 days old) 
https://hub.docker.com/r/ethpandaops/prysm-beacon-chain/tags?name=peerDAS

**parithosh** 02:50
Do you have edit permissions on it already?

**jimmygchen** 03:11
yep, looks like edit is open to everyone

**hangleang.eth** 05:46
Hi <@131476523050860545>, can you help build Grandine image for peerDAS please?  here is the last fix commit on sync issue: https://github.com/hangleang/grandine/commit/986ca629803b97f023df102c125a3eeffa281139

**hangleang.eth** 05:47
After that, please also redeploy it on the devnet as well

**arnetheduck** 08:56
I think the point I'm trying to make is different - with this feature, we're _drifing away_ from the home staker being an essential part of the network and instead encoding an explicit expression that _institutional stakes_ carry the network, and if the others want, well, sure, they can join in.

**arnetheduck** 08:58
"let's ask the institutional stakers if they'll play ball" is an expression of that ... shift

**arnetheduck** 09:03
that's how supernode designs work, in practical reality - only the supernodes are "peers" - so the way to follow up on this would ideally be to investigate what happens if we _remove_ them entirely, ie to what degree does the system work without them (a little bit like when we gave up block building to mev, a "circuit breaker" was added that when the external builders fail for N blocks, we'll try to heal the network with local block building hoping it has not atrophied

**skylenet** 09:13
After that, please also redeploy it on

**arnetheduck** 09:14
from the list here, as the eth_getBlobs RPC call optimisation shows, one way to get rid of the "help distribute" argument is indeed to have blobs "pre-distrubuted" so they can take longer to reach peers .. in the evm the equivalent is that gas is cheaper for hot storage - if we can find a mechanism to encode this in the blob price, that could be one way out ("low-latency premium")

**fradamt** 09:38
Are we having the call, or are people busy with holesky?

**manunlp** 09:57
Can you past the panic logs?

**jimmygchen** 10:01
PeerdAS breakout call is on now
https://github.com/ethereum/pm/issues/1303

**jimmygchen** 10:03
yeah we might just do a quick one now - since people are already on the call

**dmitriishmatko** 11:07
I've found it https://www.migalabs.io/blog/post/observing-deterministic-subnets-in-the-wild
so here are attestations subnet subscription stats including non-validator nodes of course
https://migalabs.io/uploads/1_0619c85746.png

**dmitriishmatko** 11:07
I expect that those with 64 will be supernodes

**dmitriishmatko** 11:09
so it's 1000 out of 13000

**jgm** 11:10
nodes with 64 attestation subnets are likely running with a specific flag to make them do so, it doesn't provide any information about the number of validators they are running.

**arnetheduck** 11:12
this is slightly different - previously, there was a validator-count-vs-subnet-count expectation (more validators = more subnets) - it was deemed unsustainable (and unenforceable) so the rule changed to be 2 subnets per beacon node - the migalabs crawler is also known to have some counting issues, so I would take the numbers with a bit of salt..

like jgm points out, these nodes might not running validators at all (in fact, they're kind of likely not to be because it puts strain on the node which is counterproductive for actual validation) and nothing says they'll extend the service to blobs (sometimes, it's useful to run such nodes to gather profit statistics for example)

**arnetheduck** 11:13
there's still no enforceability to the 2-subnets-per-beacon-node things, but its "slightly harder" to shirk on your duties, ie you have to modify two pieces of code instead of one

**dmitriishmatko** 11:13
it's true but
- you need 64 if you have a lot validators, you cannot opt out from this
- you don't want to turn this flag on without many validators, it needs significantly more resources from client. 

Overal I'd call it top estimate

**arnetheduck** 11:13
> you need 64 if you have a lot validators, you have no choice to opt out from this
why do you need 64?

**dmitriishmatko** 11:15
got you
but it's 2023 year, poiinting out on this change in spec as I understand and changes in subscriptions happened after

**dmitriishmatko** 11:16
so actually it could be both 2000 -> 5500  (=3500) (2) growth + all remaining 64th (1000)

**dmitriishmatko** 11:17
but minus what you say that crawler is not very good

**arnetheduck** 11:22
mm fair, it's an interesting data point, specially against the need to introduce explicit "enforcement" of certain basic services that nodes provide - that said, if these nodes were to disappear, nothing would (ehh... "should") happen in the current network design

**dmitriishmatko** 11:23
You mean that after 64 requirement were dropped for 2, network was still healthy?

**jimmygchen** 11:25
Thanks all for the discussion today! (we couldn't do a short call..)

Summary:
- Client teams are mostly working on validator custody and refactoring and making some progress.
- `peerdas-devnet-5` was launched 5 days ago and mostly running smoothly (there's a known grandine issue that needs investigation).
- Teku suggested removing peer sampling concept from the spec to reduce complexity - teams agree that it adds complexity, but there was no strong opinions on changing the spec as most teams have already implemented this. Teams to discuss offline (we should finalise this ASAP though)
- Nimbus raised a point about researching / estimating network structure with validator custody in place, in order to know more about potential sync speed on mainnet. Will add an R&D task to the readiness checklist.
- **Breakout call will be back to 1400 UTC next tuesday!**

Notes here: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

**manunlp** 13:00
Teku suggested removing **peer** sampling concept. We still have custody sampling.

**manunlp** 15:04
I'm trying to sync a geth/prysm combo on `peerdas-devnet-5`.
I see this geth image is used on the devnet: : `docker.ethquokkaops.io/dh/ethpandaops/geth:PeerDAS-7f6090b`

To what branch/commmit this images corresponds to?
(I tried to checkout to `PeerDAS-7f6090b` and to `7f6090b`) but no luck

**manunlp** 15:04
<@131476523050860545>

**manunlp** 15:06
I'm asking because I tried with the image corresponding to [this message](https://discord.com/channels/595666850260713488/1252403418941624532/1340385319710757016) but I have a lot of errors on geth.

**skylenet** 15:10
From `docker inspect docker.ethquokkaops.io/dh/ethpandaops/geth:PeerDAS-7f6090b`: 

```
            "Labels": {
                "buildnum": "",
                "commit": "",
                "ethpandaops.io.commitRef": "fix-downloader-race",
                "ethpandaops.io.repo": "MariusVanDerWijden/go-ethereum",
                "version": ""
            }
```

**skylenet** 15:10
So that would be here: https://github.com/MariusVanDerWijden/go-ethereum/commits/fix-downloader-race/

**skylenet** 15:10
`7f6090b` matches the most recent commit there.

**agnxsh** 16:16
grandine is back to this smol party <@498331483732312075>
[attachment: image.png]

**manunlp** 16:50
[attachment: image.png]

**manunlp** 16:50
100% 
🔥

**francis.li** 17:00
panic debugging

**manunlp** 20:37
Is the checkpoint sync provider working?
https://checkpoint-sync.peerdas-devnet-5.ethpandaops.io/

It displays:
[attachment: image.png]

**manunlp** 20:37
- Latest finalized epoch: 2
- Latest justified epoch: 3

**manunlp** 20:38
And indeed, it seems to be consistent with the Prysm behaviour when using this checkpoint sync.

**manunlp** 20:39
```
[2025-02-25 21:35:16]  INFO checkpoint-sync: Downloaded checkpoint sync state and block. 
blockRoot=0xf21d6e94e50e294d17131abd04496112f61b1ea5578cf65f9c941db84e567f99 blockSlot=64 stateRoot=0xae5a6db65c3275b50d920811834f31460f95978e97f25b1d0a9ee2f97b433138 stateSlot=64
```

**manunlp** 20:40
Which corresponds to https://dora.peerdas-devnet-5.ethpandaops.io/slot/64

**manunlp** 20:40
(cc <@131476523050860545> I don't know if you are the good candidate to ping 🙂 )

**skylenet** 20:42
<@84562395988508672>

**skylenet** 20:45
Probably need to use the right checkpointz image that is compatible with fulu


### 2025-02-26

**samcm** 05:00
We don’t have fulu support in checkpointz yet sorry, will work on it

**manunlp** 14:37
For mac users: I stopped using Docker Desktop and switched to [orbstack](https://orbstack.dev/) a few weeks ago.
(Drop-in replacement). Kurtosis devnets start really faster. I never have the case any more where the last CL starts after genesis.

**jtraglia** 16:15
I'm a big fan of orbstack too 🙂


### 2025-02-27

**jimmygchen** 14:00
<@785811170387951616> I’ve been thinking about the sync strategy you mentioned in the last call - I’m still not sure if it helps much under normal condition - but it could be very useful under non finality (holesky would’ve been more difficult to recover under peerdas) - if finding peers that serve the exact columns isn’t possible, it might help to get as many columns from the limited peer set on the same chain.

**agnxsh** 14:28
So for Nimbus I’m working on a flag that the user can optionally put while starting up the BN, there will be 2 modes Greedy and Impartial, Greedy is actively searching for better custody peers and always querying peers with the bigger intersection set.  Impartial doesn’t care who is a better peer it doesn’t calculate intersection it doesn’t even care about finality it simply asks whatever the peers can serve, reconstructs the rest of the columns, groups the columns under the common beacon block header and slot number, persists whatever it should locally custody and moves the slot needle.

**agnxsh** 14:32
I’m not very sure either about it’s performance in normal conditions, there is a tradeoff that needs to be considered: the cpu overhead of computing intersections and thereby filtering out peers sending only range requests that are at all necessary vs sending many range requests, no filtering, based on what the remote peer can serve

IMO if i am a full node the second point looks worse than the first, if i have a good 2048eth+ node distribution 

However if I am a supernode i think the second strategy just wins big

In short a greedy sync would be faster but more dependent on the presence of specific peers, and an impartial sync would be slower but should be workable with just enough peers to custody half of all the columns

**agnxsh** 14:34
My rationale behind Impartial is since we advocate solo and home staking alot, it should pivotal for us atleast have a way of column syncing that aligns with values we believe in and can assist them with, that is rely more on full nodes, lesser resource players

**jimmygchen** 23:06
on the other hand - under normal conditions, i feel like this approach is going to put more unnecessary load on regular full nodes


### 2025-03-04

**jimmygchen** 05:03
I won't be able to join the eth o'clock call today - but we don't have much PeerDAS updates this week as we've been focusing on Holesky issues. It's been really useful though, got me thinking about handling this kind of scenario in PeerDAS (which seems a bit more difficult)

I've just trigger a lighthouse `ethpandaops/lighthouse:peerdas-devnet-4` image rebuild (the old one is quite old), will try syncing on `peerdas-devnet-5` before rolling it out.

**agnxsh** 06:07
I won't be able to join the peerdas breakout as well today, as it clashes with our Nimbus monthly planning call, overall I've been still writing the column syncer with the caveats i discussed before, making some progress there. I still have validator custody left to be totally implemented, let's say it's still only 30% implemented from my side.

That is pretty much from my side, see you all next week!

**dmitriishmatko** 09:20
I could join but I've empty update, Holesky focused

**barnabasbusa** 09:21
Let’s skip this weeks call.

**hangleang.eth** 09:24
I won't be able to join today breakout call as well due to timezone different. I've been investigating the OOM issue grandine faced during genesis sync, found some and fixed, I still need to balance between peers and request batches, otherwise I could get rate limited or slow syncing.

**agnxsh** 09:27
look who's back 😎

**barnabasbusa** 09:28
https://tenor.com/view/baby-im-back-it%27s-always-sunny-in-philadelphia-iasip-its-always-sunny-im-back-gif-10514318511300907799

**matthewkeil** 09:30
yes please!

**jimmygchen** 09:43
Good call, I’ll update the issue. Welcome back 🤗

**agnxsh** 09:46
Would love to know more details on getting rate limited or syncing slow, feel free to shoot a DM!

**jimmygchen** 10:20
There was an agenda item large blob count testing from <@330401857392476163>, may be useful to start some async discussion here since we're rescheduling the call to next week
https://github.com/ethereum/pm/issues/1326#issuecomment-2696324993

**ralexstokes** 10:22
removed from protocol calls calendar for today

**jimmygchen** 10:26
thanks <@539495253418180618>


### 2025-03-07

**jimmygchen** 05:34
Update to readiness checklist (https://github.com/ethereum/pm/pull/1353):
- <@656728086410297356> created a nice gdoc to track individual items, assigneess and ETA here: https://docs.google.com/document/d/1MXf5zTU58mRj0Yq88EPBP1gCJzWTY9FRfUdpZjcfgqw/edit?tab=t.0 
- Add gossipsub batch publishing proposal by <@857052906495017000> - this seems like a useful change without requiring protocol coordination - will add it  to the agenda for next week.

**barnabasbusa** 14:27
how realistic is it to have validator custody implemented by next week from clients ?

**manunlp** 14:42
For Prysm, the PR is currently under review (first pass of fixes following comments done). Should be merged on Monday hopefully 🤞

**manunlp** 14:48
(However, this is validator custody **without** backfill.)

**barnabasbusa** 14:58
do you have to backfill according to spec?

**manunlp** 15:10
~~Hum, I don't think the spec states anything about backfill ATM.~~
Yes

**barnabasbusa** 15:10
im just curious if a client randomizes its node id on each startup, then they gonna need to backfill like 10-15gb worth of blobs always? 😄

**manunlp** 15:11
For this precise purpose, Prysm stops randomizing node id at restart from fulu.

**manunlp** 15:12
(Before, a new node ID was generated at every restart by default.)

**manunlp** 15:16
> As with the regular custody requirement, a node MUST backfill columns when syncing. In addition, when the validator custody requirement increases, due to an increase in the total balance of the attached validators, a node MUST backfill columns from the new custody groups. However, a node may wait to advertise a higher custody in its Metadata and ENR until backfilling is complete

https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/das-core.md#validator-custody

**agnxsh** 16:46
should take me 2 weeks from today, as i have some other commitments in peerdas

**agnxsh** 16:47
worst case

**barnabasbusa** 16:47
do you also stop randomizing node id?

**agnxsh** 16:49
we have a flag you need to spin it up with that, 1 moment

**agnxsh** 16:50
```    netKeyFile* {.
      desc: "Source of network (secp256k1) private key file " &
            "(random|<path>)"
      defaultValue: "random",
      name: "netkey-file" .}: string

    netKeyInsecurePassword* {.
      desc: "Use pre-generated INSECURE password for network private key file"
      defaultValue: false,
      name: "insecure-netkey-password" .}: bool
```

**barnabasbusa** 16:51
would make it default tbh

**agnxsh** 16:51
alright

**barnabasbusa** 16:51
otherwise your users (and so are we) gonna be very cranky if we have to download tens of gig of blob subnets at each restart

**agnxsh** 16:52
i'll still consult <@654267572107083777> if we would freeze it post fulu, as in stop randomizing.

**agnxsh** 16:53
and follow up on this coming week

**barnabasbusa** 16:53
you can randomize it as long as the next random number will also reuse the exact same subnets lmao

**agnxsh** 16:53
well

**barnabasbusa** 16:53
but then you will be mining for node ids at each restart?

**agnxsh** 16:53
:)))

**agnxsh** 16:53
exactly

**agnxsh** 16:53
not a good idea

**francis.li** 17:46
Hey pandaops team, I'm curious where's the repo for `el_image: ethpandaops/geth:PeerDAS-7f6090b` for peerdas-devnet-5? Did we do any customization for it?
cc: <@199561711278227457> <@412614104222531604>

**barnabasbusa** 17:51
cc <@131476523050860545>

**tersec** 18:59
currently I'm regarding the node ID randomization as a still good idea that peerdas unfortunately probably makes infeasible

**manunlp** 19:52
https://discord.com/channels/595666850260713488/1252403418941624532/1343963238693339229

**skylenet** 20:33
Which CL clients allow setting the node key via config? Either cli flag or some file

**skylenet** 20:34
This would be useful for future devnets. So that we can control the column distribution a bit without having to create too many nodes just to cover all columns.

**manunlp** 20:47
Prysm:

```
--p2p-priv-key value The file containing the private key to use in communications with other peers.
```

If you don't use this flag, Prysm (on the `peerDAS` branch) will choose one private key randomly, and then will keep the same reboot after reboot.
With this flag, you can set the private key you want to use. (And then, the nodeID is derived from this private key.)


### 2025-03-08

**hangleang.eth** 02:54
Grandine:  `--libp2p-private-key-file <KEY_FILE>` flag is used to load libp2p private key from `KEY_FILE`
cc: <@777935002263617576> please correct if i'm wrong

**pawandhananjay** 03:41
`key` file in `$datadir/beacon/network` directory for lighthouse


### 2025-03-09

**hangleang.eth** 04:21
anyone know what's happened to devnet-5? the network is not in a good shape rn, we lost finality since ~8hrs ago

**agnxsh** 08:23
not really, somehow debug logs we're not enabled for the nimbus hosts, so i'm totally lost here

**agnxsh** 08:23
plus already >12 hrs

**tersec** 08:43
this is a great way to get a cascading failure in, just speaking hypothetically, nonfinalization periods where correlated inactivity penalties pull everyon's EBs down at once

**fradamt** 10:40
If your EB goes down you have no additional work to do, at most you might need to custody less subnets

**manunlp** 18:52
Failure seems to start here: https://dora.peerdas-devnet-5.ethpandaops.io/slots?s=117300&c=100

**manunlp** 18:53
Nimbus and Prysm seem to start having issues at the same time.

**manunlp** 18:55
If I SSH on a out of sync node, I get:
```
ssh devops@prysm-geth-1.peerdas-devnet-5.ethpandaops.io
...
zsh: locking failed for /home/devops/.zsh_history: no space left on device: reading anyway
```

**manunlp** 18:55
I'll investigate more tomorrow.

**agnxsh** 18:56
ohhhh

**manunlp** 18:57
Not really sure it is related right now.

**agnxsh** 18:58
it's okay we can discuss it tomorrow 🙂

**manunlp** 19:01
Well, seems related.
- All Prysm nodes from 1 to 4 have the "no space left on device" issue. All these peers are out of sync.
- Prysm 5 does **not** have the "no space left on device" issue. It is synced.

Who is the egg, who is the chicken, I'll check tomorrow.

**manunlp** 19:05
Right now all (4) Nimbus nodes are out of sync. 4 (out of 5) Prysm nodes are out sync as well.

**agnxsh** 19:06
yeah

**manunlp** 19:07
Yeah. From Prysm logs:

```
[2025-03-08 20:01:49] ERROR sync: Could not handle p2p pubsub error=receive data column: save data column: mkdir /data/blobs/0xd972128f564d6f2c423609cbaf695b4273260a7317aa2c95d8e9a551fb682d65: no space left on device topic=/eth2/f914a0e3/data_column_sidecar_29/ssz_snappy
```

**agnxsh** 19:08
unfortunately, i don't have debug logs available, and the last INF logs from nimbus are way back in time

**agnxsh** 19:19
okay, i think i have found some issues from my side, the nimbus nodes all _most likely_ forked off till a point where it lagged quite behind, nimbus went into syncing, but because of a beacon clock issue, ONE of the 2 sync handlers, the one that uses light client data, kept asking blobs by range in FULU, it kept getting downscored, until they all got disconnected.

i believe purging both the databases, gating the blobs by range, and restarting should fix Nimbus, thus letting it re-sync

**agnxsh** 19:20
i still don't know why nimbus forked off at `117273`, mostly because i don't have debug logs

**agnxsh** 19:22
will push a fixed image in the next 2 days max.

**agnxsh** 19:22
best case tomorrow

**agnxsh** 19:28
<@412614104222531604> just a nice to have, can we have panda pulse alerts for peerdas devnet?

**agnxsh** 19:28
it appeared for a few days it seemed in discord

**agnxsh** 19:28
or a similar alert system?

**jochembrouwer** 20:33
https://discord.com/channels/595666850260713488/1340943777715716136 this one?

**funnygiulio** 21:07
Q: do we keep the blob sidecars on the libp2p req/resp? what about the beacon api?

**agnxsh** 21:25
oh yes right this one

**agnxsh** 21:28
suddenly it appears in `suggested` once again, okay i have to manually add it to the `channel-list`

**agnxsh** 21:29
till < FULU_FORK_EPOCH we do keep, not after that

**funnygiulio** 21:37
Q no2: how are L2s querying blobs? They query each and every column?

**agnxsh** 21:42
i don't think we have beacon API defined for columns yet, https://github.com/ethereum/beacon-APIs/tree/master/types

so that's still to do, the entire fulu spec

**agnxsh** 21:44
> how are L2s querying blobs
i don't think there's much work done in this entire aspect, i mean in terms of columns

**manunlp** 22:03
We have to keep the blob sidecars req/resp even after the fulu fork epoch, since it's still possible to query blobs via P2P for blocks **before** Fulu. However, a beacon node should respond only to columns req/resp after fulu and to blobs req/resp before fulu.

Regarding the beacon API, I think we should not change it. Aka, we keep blobs and we do **not** introduce data columns.
Why? Data columns (and later cells with fullDAS) are implementation details, which should not leak out of the beacon node.
L2s need blobs (and so, the corresponding beacon API endpoint), not data columns.

**manunlp** 22:10
The [fulu spec](https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md#the-reqresp-domain) does introduce by range/root data columns sidecars req/resp but does **not** remove by range/root blobs sidecars req/resp. (Contrary to blob sidecars **subnets** which are deprecated at fulu.)

**tersec** 22:11
hm, that's putting a lot of computational load on the arguably wrong party

**tersec** 22:11
and/or storage load

**tersec** 22:13
the options end up being reconstruct the blobs on demand, or store the blobs (and columns, both), or is there something else?

**agnxsh** 22:15
req/resp of blobs simply exists in order to be able to serve blobs on demand to any syncing peer who is at a pre-fulu time

**agnxsh** 22:15
i don't think there's any other reason why it's in fulu

**tersec** 22:16
is it required to return blobs into column-time?

**tersec** 22:16
like, for a fulu block

**agnxsh** 22:16
no

**tersec** 22:16
ok

**tersec** 22:16
that's fine then

**funnygiulio** 22:23
I agree with the beacon api point

**funnygiulio** 22:24
Thanks for clarifying

**jimmygchen** 23:34
Is it just out of disk space? <@412614104222531604> <@199561711278227457>

**manunlp** 23:35
https://discord.com/channels/595666850260713488/1348371652450320395


### 2025-03-10

**g11tech** 07:45
guys I have a simplifying proposal for validator custody, kindly review/feedback:

https://github.com/ethereum/consensus-specs/pull/4154

**agnxsh** 07:58
left some comments

**barnabasbusa** 08:51
peerdas-devnet-5 is now finalizing again.

**barnabasbusa** 09:45
<@498331483732312075> cpu usage has been 100% on grandine node since the restart

**hangleang.eth** 09:45
did you rebuild the image?

**hangleang.eth** 09:47
it spike at start, and should be relax after that

**barnabasbusa** 09:50
ah yeah rolling it out now.

**barnabasbusa** 10:11
spike is still present

**barnabasbusa** 10:11
https://grafana.observability.ethpandaops.io/d/MRfYwus7k/nodes?orgId=1&var-consensus_client=All&var-execution_client=All&var-network=peerdas-devnet-5&var-filter=ingress_user%7C%21~%7Csynctest.%2A

**hangleang.eth** 10:12
can I have access to grafana dashboard?

**hangleang.eth** 10:13
need to optimize requests load

**agnxsh** 11:37
we are back 🙂
[attachment: image.png]

**agnxsh** 12:10
4/4 proposing now

**agnxsh** 12:11
and 4/4 went through one round of genesis sync

**francis.li** 16:55
<@592004585506340885> <@427491045308235776> <@520034910149410861> <@531934490826768418> 
1. regarding `compute_cells` function, I see that it's been added to `c-kzg-4844` repo, but I'm curious is there any efforts needed to implement it in https://github.com/crate-crypto/go-kzg-4844 or other languages library?
2. for variables like `CellsPerExtBlob`, it looks like it is only defined in ckzg lib for now, seems like we need to define them in go-kzg as well?
3. can we publish a release for c-kzg library? currently I'm using the latest commit for including new `compte_cells` code

Let me know if my understanding is incorrect, I'm trying to implement cell proof related migration feature in geth, and geth seems to be solely relying on go-kzg, while prysm currently relies on c-kzg, and go-kzg does not seem to be ready

**jtraglia** 17:04
Hey there, thanks for bringing this up. The other libraries have been updated too; but go-kzg-4844 has been deprecated and moved to go-eth-kzg (https://github.com/crate-crypto/go-eth-kzg). go-eth-kzg was updated here (https://github.com/crate-crypto/go-eth-kzg/commit/37673f594ad507e6b6faaad7934feef8472002f4) and rust-eth-kzg was updated here (https://github.com/crate-crypto/rust-eth-kzg/pull/300). And yes, I can make a new ckzg release soon. I've been waiting for a PR to add elixir bindings to be merged.

**niranb** 19:36
Were the experiments in the network limit devnets doc (https://notes.ethereum.org/@ethpandaops/network-limit-devnets) done manually or were they scripted? If they were scripted, I'd love to build on top of them!


### 2025-03-11

**hangleang.eth** 02:38
Hey there, after grandine facing OOM killed and CPU overload during syncing, I want to check with other clients how you implement block acceptance in the fork choice. Do we require to have all sampling columns to be available to consider whether to accept the block or we can just accept the block then backfill those columns instead?

**jimmygchen** 03:29
With the current spec, all custody & sampling columns are required before we import the block.

**hangleang.eth** 03:36
how is LH perform during syncing with columns?

**jimmygchen** 03:48
We still have a few sync bugs, but we're not noticing any resource issues during sync

**hangleang.eth** 04:14
Yeah, for Grandine we still need to optimize the request loads (redundant) due to delay block acceptance, leading to resource overload

**parithosh** 06:46
They were done manually, this was the first time and we didn't really know what we were looking for. So manual was the way to go. No real reason to not script them at this point, besides the ability to ensure the network is truly healthy before starting the next experiment

**jimmygchen** 07:01
Reminder: PeerDAS breakout call is on today <t:1741687200:R>
https://github.com/ethereum/pm/issues/1326

**matthewkeil** 07:39
I will not be able to attend today.  Lodestar update is we got nearly complete with a refactor and started looking validator custody.  <@792822129019584562> put up a PR to simplify the validator custody implementation and would love everyone’s feedback on that.  Will look at implementing validator custody fully after a round of feedback on that PR to get a sense of the direction we should take.

**parithosh** 09:50
Note, 13/21 of the nodes on the peerdas-devnet-5 network are now full nodes. This is ~61% of the network, a distribution we expect to see on mainnet as well.

**parithosh** 09:51
look for the variable: `ethereum_node_cl_supernode_enabled=False`
in this file: 
https://github.com/ethpandaops/peerdas-devnets/blob/master/ansible/inventories/devnet-5/inventory.ini

Or if you're a visual person:
https://dora.peerdas-devnet-5.ethpandaops.io/clients/consensus
(toggle "Supernode peers" to show just full node peers)

**parithosh** 09:52
we do have an ask though: Dora just fetches the full node peers based on the enr. Is there some way we can verify that nodes are indeed configured to be full nodes? And if so, can each client dev please check their nodes and report back so we don't have bugs?

**jimmygchen** 10:02
call is on now!

**dmitriishmatko** 10:59
Duplicating here if we start withholding of data columns:
Teku current running version missed reconstruction
Latest (from `Nashatyrev/das` branch) can do reconstruction but it has different db structure and requires resync.

**parithosh** 11:03
<@531934490826768418> can you mention the flag i need to add again please? and i add it to a supernode or a fullnode?

**jimmygchen** 11:04
`--data-columns-withhold-count=64` (Prysm)

**jimmygchen** 11:07
There are also a few test flags in Lighthouse:
- `--malicious-withhold-count` (same as prysm)
- `--delay-block-publishing`
- `--delay-data-column-publishing`

We're also planning to add an `--advertise-false-custody-group-count`, which could serve as a way to withhold columns over RPC.

**parithosh** 11:11
How about i add the prysm flag now, wait 1h, then make my way down the list every hour adding a new flag?

**parithosh** 11:11
so by EOD we have them all enabled

**parithosh** 11:11
and ill do so in different nodes

**parithosh** 11:11
if something breaks, i stop

**jimmygchen** 11:11
how chaotic do we want the devnet to be <:crazycry:932693133546889216>

**parithosh** 11:11
Yes.

**barnabasbusa** 11:12
Why not just add all prysm and get faster results?

**barnabasbusa** 11:12
remove the flag if it seems to fail

**parithosh** 11:12
would get different behaviours from 2 clients doing malicious things over 1

**parithosh** 11:17
`prysm-geth-1` now has `--data-columns-withhold-count=64"` set on it. Next malicious update will be in 2h from now.

**agnxsh** 11:18
Hold on lets do one flag and wait 2 days

**agnxsh** 11:18
Or like one day

**agnxsh** 11:18
By a week we have tested all flags

**parithosh** 11:18
okay cool!

**parithosh** 11:18
good negotiation skills, next update in 1d then 😄

**agnxsh** 11:18
1 day of fresh air

**parithosh** 11:19
real pressure starts once pectra is shipped 😄

**agnxsh** 11:19
Should be fairly ready by then

**agnxsh** 11:19
Except

**agnxsh** 11:20
The el things and a bit of perfection on val custody maybe

**agnxsh** 11:20
Let’s not talk about it <:crazycry:932693133546889216>

**agnxsh** 11:21
fun fact nimbus supernodes only validate 64 data columns by default, it always reconstructed the rest, from day 1 🙂

**agnxsh** 11:22
as it reconstructs from gossip itself

**agnxsh** 11:24
`--malicious-withhold-count` shouldn't be super problematic either unless it's less than 50%

**agnxsh** 11:25
oh it's effectively the same

**manunlp** 11:26
we do have an ask though: Dora just

**parithosh** 11:27
peerdas-devnet-5 malicious actions

**jimmygchen** 11:33
Thanks for joining the call today!  Summary:
- CL teams are continuing to make progress on various fixes and validator custody, with some help from external teams (Base) 🔨  
- Gajinder proposed a spec change to simplify validator custody, and teams should review and provide feedback ASAP. 👀  
- We had some EL representatives on the call to discuss spec changes. 🔥  
- Geth, Nethermind, and EthereumJS will participate in devnet-6. 🚀  
- **Teams should review the network wrapper change and aim to finalize it in the next 2 days** so that all CL/EL teams can start implementation.🏃
- Devnet-5 is running well with full nodes; CL teams should verify that the nodes are indeed set up as full nodes.  
- ethPandaOps will start introducing some chaos into devnet-5.
- Francis from Base created a roadmap document (to replace the readiness checklist). Please review and help update it: https://docs.google.com/document/d/1MXf5zTU58mRj0Yq88EPBP1gCJzWTY9FRfUdpZjcfgqw/edit?tab=t.0  
- **The next breakout call will be on Tuesday at 1400 UTC!**

Notes:
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0

**g11tech** 11:50
also have added a query  to the execution api change for getBlobsV2 https://github.com/ethereum/execution-apis/pull/630/files#r1989071304

**parithosh** 12:01
if i theoretically have a branch from geth with cell proof computation + getBlobsV2, which CL can i use to test this? 😄

**jimmygchen** 12:03
I believe <@656728086410297356> have this implemented this in Prysm

**jimmygchen** 12:05
Awesome doc from <@656728086410297356> (Francis) btw, big kudos - super useful to see owners and ETA on all items (im sure this makes <@412614104222531604> happy :D)

**parithosh** 12:41
which branch and how do i activate it?

**manunlp** 14:23
It's still in progress, not fully done. I would like to test it locally before 😉

What geth branch can I use?

**manunlp** 14:27
Will let you know <@199561711278227457> when ready!

**parithosh** 14:28
https://github.com/MariusVanDerWijden/go-ethereum/tree/engine-getblobs-v2

**manunlp** 14:28
<@656728086410297356>

**parithosh** 14:28
`ethpandaops/geth:engine-getblobs-v2-3676b56`

**mininny** 16:52
Hello everyone! 
I'm Minhyuk from Sunnyside Labs, and we're currently working on running devnets and tests to help with the shipping of peerdas 🙂 

In the past week, we started running our first devnet test, which was aimed at testing high blob throughput in a controlled network to identify any issues in clients when handling high blob counts(>40).

I'd love to get your comments and thoughts on them. Please let us know what sort of metrics or test scenarios that you'd like to see in the future devnets regarding peerdas and blob usages!
https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-11-1b38fc57f54680d8a35dfa4cfb8b852c

In the result of this devnet, we noticed few findings for `reth`, `besu` and `lodestar`. What would be the best way to get in touch with the corresponding client team regarding these inquiries?

**parithosh** 17:09
Great job on the doc! 

minor nit, could you guys use `spamoor` to send blob txs on the network?

<@84562395988508672> do you think they can repurpose your blob analysis playbooks on the xatu data they're collecting? so we can see how the "native" devnet runs vs the one with a lot of blobs?

cc <@360491619402776577> <@758579010027782144>  for blobpool metrics
cc CL client devs for the other asks i guess? maybe <@755590043632140352> can also have a look to see if there's some specific info we need to collect and plan for?

**mariusvanderwijden** 17:14
Here you go: https://github.com/ethereum/go-ethereum/blob/master/core/txpool/blobpool/metrics.go
We have a whole bunch of blobpool metrics

**marekm3498** 17:51
Nethermind metrics for txpool (including blobs) can be found here: https://docs.nethermind.io/monitoring/metrics/#txpool

**francis.li** 23:36
Great, most of the parts are there, just need to implement the integration between EL & CL, should be ready by next week


### 2025-03-12

**mininny** 01:51
Thank you! Yep, I'll use spamoor to send blob txs. Is there a specific spamoor scenario that you'd like to see the test with?

**mininny** 03:10
Hi team, I'm also working on running a peerdas devnet and loading the network with high blob throughput. 
However, even after setting target/max blob count to 48/72, the network only seems to include 6 blobs per block. here's the [genesis.json](https://github.com/testinprod-io/ethereum-devnets/blob/main/network-configs/peerdas-devnet-ssl-1/metadata/genesis.json) used to create the network. 
Is there any specific configuration related to peerdas that's required to adjust the blob counts that I should look at?

**jimmygchen** 03:19
have you also set `MAX_BLOBS_PER_BLOCK_FULU` on the CL side?

**jimmygchen** 03:21
btw we haven't implement this config value in Lighthouse, might have to set the blob count in Electra with `MAX_BLOBS_PER_BLOCK_ELECTRA` if you're running Lighthouse

**mininny** 03:22
We set `MAX_BLOBS_PER_BLOCK_FULU` and `MAX_BLOBS_PER_BLOCK_ELECTRA` when generating the genesis; You mean that we should set it as environment variables when running the CL?

**samcm** 03:44
> do you think they can repurpose your blob analysis playbooks on the xatu data they're collecting? s

Yup should be able to! <@288990561279541248> could you PM me some creds for the clickhouse running within `xatu-stack`?  Should exist here: https://github.com/testinprod-io/ethereum-devnets/blob/main/ansible/inventories/peerdas-devnet-ssl-1/group_vars/all/all.sops.yaml#L29-L34

**mininny** 03:48
Sent! 🙏

**jimmygchen** 04:38
When you generate genesis, you also had the CL config generated right? (`config.yaml`) - this needs to be specified when running a CL. With lighthouse you provide the custom network directory containing this file via the `--testnet-dir` flag, and the CL will read the config from this file.

**mininny** 05:07
target/max blob setting in peerdas

**sibkatya** 11:52
Hi there, drawing Grandine's attention to some metrics which are out of range. Probably, other teams would also be interested to take a look. For now we have Grandine, Lighthouse, Teku and Prysm. Feel free to apply filters.
https://grafana.observability.ethpandaops.io/d/fdzvv4w0xe1hcd/peerdas-metrics-specs?orgId=1&refresh=5s&var-network=peerdas-devnet-5&var-nodes=All&var-consensus_client=All&var-instance=All&from=1741776744842&to=1741780344842
[attachment: Screenshot_2025-03-12_at_12.39.06.png]

**hangleang.eth** 12:09
It is in syncing now, facing the resource overload, we are working on it: https://discord.com/channels/595666850260713488/1252403418941624532/1348871717577031721

**jimmygchen** 12:42
<@808969530608451584> could we have a version of spamoor that supports the new blob tx format please 🙏 ?

**jtraglia** 13:37
Just sharing because I think it's neat. The new M4 macs compute cells & proofs in 105ms with the recommended `precompute=8` setting. And 80ms with the max-perf `precompute=15` setting. [Benchmarks](https://gist.github.com/jtraglia/698a4f7bd43764db19753f9fa046998e). This is quite a big jump in performance.

**pk910** 13:48
@pk910 could we have a version of

**manunlp** 14:30
Grandine <> Prysm

**agnxsh** 15:09
<@531934490826768418> is your blob gossip scoring similar to column gossip scoring

**agnxsh** 15:10
We have no sidecar gossip scoring yet 😇 planning to add some

**manunlp** 15:11
Currently block scoring = blob scoring = data columns scoring. It is one of tha "remaining must have tasks" on my list...

**agnxsh** 15:11
Ooo ok

**hangleang.eth** 18:01
@hangleang cpu usage has been 100% on

**dapplion** 20:47
<@199561711278227457> could you add a new label on metrics that I can add labels with just `lighthouse-geth-3` instead of `peerdas-devnet-5-lighthouse-geth-3`?

**parithosh** 20:53
you should be able to filter by network and instance, then it should work like you want 😄

**parithosh** 20:54
[attachment: image.png]

**barnabasbusa** 21:32
would be very confusing, as we have 5-6 networks each running possibly a host of lighthouse-geth-3

**jimmygchen** 21:59
we have an image for EL cell proof computation interop: `ethpandaops/lighthouse:peerdas-devnet-6-898e3fa`
it's not fully complete (missing checkpoint sync, blob sidecar endpoint etc) but the features needed for interop is there.
I haven't been managed to produce the first block with geth yet though. If any EL has a branch ready let me know!

**parithosh** 22:05
this branch should work?
https://github.com/MariusVanDerWijden/go-ethereum/tree/engine-getblobs-v2

**manunlp** 22:06
Does spamoor support the new blob tx format?
Or, is there any way to easily create and send to the mempool a tx with the new blob tx format?

**jimmygchen** 22:10
This branch doesn't have the osaka config (Marius mentioned earlier). I've rebased it on the eof branch and built an image off it -`ethpandaops/geth:engine-getblobs-v2-050c4c7`
https://github.com/jimmygchen/go-ethereum/tree/engine-getblobs-v2

looks like cell proofs are not included in the getPayloadV5 endpoint

**parithosh** 22:12
so its not working as expected post rebase?

**parithosh** 22:12
not yet afaik, there's a thread discussing this

**jimmygchen** 22:25
cc <@360491619402776577> <@334704997122179072> <@792822129019584562>

**dapplion** 23:04
What about adding a new label named `instance_short` or something and use short names like `lh-gh-3`

**samcm** 23:51
What issue are you running in to? You can do this at query time if needed


### 2025-03-13

**dapplion** 00:08
Charts get cropped if the legend is too big due to big labels. How can I do that at query time?

**manunlp** 10:29
The latest commit on the Prysm `peerDAS` branch uses `engine_getBlobsV2` (thanks <@656728086410297356> !) but **not yet** `engine_getPayloadV5`. It still uses `engine_getPayloadV4` for both Electra and **Fulu**.

Using the `ethpandaops/geth:engine-getblobs-v2-050c4c7z`, I have some troubles in Deneb.

Prysm log error:
```
[2025-03-13 10:05:50.08]  ERROR rpc/validator: Finished building block error=rpc error: code = Internal desc = Could not get local payload: could not get cached payload from execution client: timeout from http.Client sinceSlotStartTime=1.082151s slot=3
validator=55
```

Geth equivalent log:
```
DEBUG[03-13|10:05:50.112] Served engine_getPayloadV3               conn=172.16.0.13:52402 reqid=12 duration=1.030044751s
```
We see here `engine_getPayloadV3` (and not V4) because this is a Deneb slot.

We see in Geth log `duration=1.030044751s` while Prysm timeouts at 1 second.

Using this Geth image: `docker.ethquokkaops.io/dh/ethpandaops/geth:PeerDAS`  (but which does **not** support `engine_getBlobsV2`),  building time seems a lot more reasonable:

```
DEBUG[03-13|10:28:06.098] Served engine_getPayloadV3               conn=172.16.0.15:60106 reqid=127 duration=8.678736ms
```

**manunlp** 10:30
cc <@360491619402776577>
(cc <@199561711278227457> )

**mariusvanderwijden** 10:57
Yes thats expected, I recalculate the proof right now on every getPayload

**mariusvanderwijden** 10:58
Its not final code, this is just a mock version so CLs can get started testing

**manunlp** 11:31
OK thanks, I missed the whole thread dealing with this topic actually.

**mariusvanderwijden** 11:32
Block building timeout of 1 sec is kinda unsafe btw

**tersec** 11:33
https://github.com/ethereum/execution-apis/blob/main/src/engine/prague.md#engine_getpayloadv4 says it is 1s?

**tersec** 11:34
also v3 says the same thing

**mariusvanderwijden** 11:35
Hmm its very close to the max time we see some blocks take

**jimmygchen** 11:53
<@199561711278227457> would you mind opening up edit permission for devnet-6 spec page, so i can add kurtosis config there?
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6#

**parithosh** 11:53
done!

**jimmygchen** 11:53
ty!

**jimmygchen** 12:32
Good news, I'm able to produce some blocks with <@360491619402776577> 's geth `engine-getblobs-v2` image! Beacon nodes no longer do any computation 🎉 . I've added the image and config to the `peerdas-devnet-6` spec page above.
[attachment: image.png]

**manunlp** 12:35
Yaaay:
```
[2025-03-13 12:34:32.09]  DEBUG execution: Data columns successfully reconstructed from EL root=0x8c5b62add601024f62bc2bd40563cdfc5aad825da22392bf6df94f1d4517b686 slot=78
```

(GetBlobsV2 only at the moment.)

**manunlp** 12:36
However ATM I have a lot of orphaned blobs (even on Deneb). Have to check why.
[attachment: image.png]

**agnxsh** 12:37
nice, i'll start implementing this tomorrow

**agnxsh** 12:37
and we can interop

**jimmygchen** 12:42
i also had to increase the slot time back to 12 - im not sure how parallelised & optimised the compute cells operation is in geth right now, given it's a quick impl to get interop started (cc <@360491619402776577> )
When we did it in the BN, we compute cells in parallel, maybe that's why?

**jimmygchen** 12:43
Thanks <@360491619402776577> for the quick turnaround implementing this on the EL🙏

**manunlp** 12:54
No issue any more with slot time set at 6 sec (was previously set at 4 sec).

**parithosh** 13:18
qq, how are you checking if the EL is doing the cell proof computation or the CL? some metric or some other way?

**jimmygchen** 13:20
The CL no longer has code to compute proofs

**jimmygchen** 13:20
it gets cells & proofs via either getPayloadV5 (block production) or getBlobsV2

**manunlp** 13:21
Should  the CL verify proofs, or we trust the EL we are connected to?

**jimmygchen** 13:21
We do verify the proof during block production. The blob and proofs could be from external builder.

**manunlp** 13:22
And they are not verified by the EL before responding to the CL?

**parithosh** 13:22
So what happens if we have a malicious EL that returns a block without proofs? or if a blob isnt available in the mempool?

**jimmygchen** 13:23
The EL is a trusted component right? if we have EL returning a bad payload then we're kinda screwed anyway?

**manunlp** 13:23
> So what happens if we have a malicious EL that returns a block without proofs
That joins my question: "Should a CL trust the EL it is connected to?"

**jimmygchen** 13:26
oh actually i think i might wrong - in the blinded block proposal flow the CL doesn't actually see the blob until signed block is submitted and payload is revealed

**parithosh** 13:29
Hmm, you aren't wrong in itself. I think its so far a semi-trusted relationship, we do need to think about attacks if its fully trusted. 

Also i guess if a blob comes from a private mempool, then its pulled by cl and needs verification?

**tersec** 13:29
exactly, the CL can't verify the block, blobs, or anything else with the builder API

**tersec** 13:30
that's not new nor is it PeerDAS-specific

**tersec** 13:33
CLs have no concept of "private mempool"?

**jimmygchen** 13:33
yeah possibly - proofs verification is supposed to be really fast though (I dont have the numbers) so might be worth it. 
Although now the CL will need to compute the extended cells  in order to verify all proofs - this is a fast operation too - but be great to know how much it cost to compute cell + verify proofs for a large blob count

**parithosh** 13:34
I mean EL mempool, not CL (there's no mempool anyway) - so the question is about the builder workflow

**tersec** 13:37
builders and relays already use "optimistic" (...) validation, I'm skeptical they'd suddenly care about spending the additional milliseconds to verify this

**parithosh** 13:39
Yup! That's my argument, that the CL needs to have the verification logic since we can't rely on builders and (*maybe* shouldnt) rely on the ELs to do all the verifications

**tersec** 13:41
that gets back to the point of, how can they know:
- for the proposer it's too late, by design, it's committed and the relay sends it out regardless of proposer action when it gets the signature (and later returns it to the proposer); and
- other CLs can't/shouldn't have logic to determine builder API block or not

**tersec** 13:41
I'm not seeing how this would operationally work

**manunlp** 15:10
Hum maybe I spoke a little bit to fast.
Actually it works only for blocks without commitments. So... It does not work. (This log was displayed even for blocks without commitments.)

**manunlp** 15:13
I don't understand this line in geth:
https://github.com/jimmygchen/go-ethereum/blob/engine-getblobs-v2/eth/catalyst/api.go#L586

**manunlp** 15:14
```go
cellProofs, err := kzg4844.ComputeCells(blobs[i])
```

**manunlp** 15:14
`kzg4844.ComputeCell` computes cells, not proofs

**manunlp** 15:15
And then `cellProofs` are added as proofs:
https://github.com/jimmygchen/go-ethereum/blob/engine-getblobs-v2/eth/catalyst/api.go#L591-L597

**francis.li** 15:17
I believe it's a bug, should get proofs out directly from the blobsidecar

**manunlp** 15:18
Yeah I think so. `GetBlobsV2` in geth does not behave as expected.

**manunlp** 15:18
I'll make a fix.

**manunlp** 15:18
(cc <@360491619402776577> )

**mariusvanderwijden** 15:19
Oh

**manunlp** 15:19
No, actually no. Blob proof (in blob sidecar) != cells proofs if I'm not wrong.

**manunlp** 15:20
Proofs have to be computed with 
```
ckzgCells, ckzgProofs, err := ckzg4844.ComputeCellsAndKZGProofs(ckzgBlob)
```

**francis.li** 15:20
After the change, blob proof will be changed to cell proofs

**francis.li** 15:21
But yeah, since we don't have txs with cell proofs yet, I believe Marius mentioned that he's auto converting it for CL to do testing

**mariusvanderwijden** 15:22
Are you sure? ComputeCell computes the proofs afaik

**manunlp** 15:22
> I believe it's a bug, should get proofs out directly from the blobsidecar
Once tx senders compute (cells) proofs, yes.

But right now, geth kindly does the heavy lifting for CL.
So, IMO geth should use, ATM, `ckzg4844.ComputeCellsAndKZGProofs`

**mariusvanderwijden** 15:23
I use computeCellsANDKZGProofs

**manunlp** 15:23
Quite sure `computeCells` computes... cells and `ComputeCellsAndKZGProofs` computes... cells and KZG proofs

**mariusvanderwijden** 15:23
Nope, computeCells uses ComputeCellsAndKZGProofs internally

**mariusvanderwijden** 15:24
Maybe my naming is off, but kzg4844.COmputeCells computes the proofs not the cells

**francis.li** 15:25
https://github.com/jimmygchen/go-ethereum/blob/engine-getblobs-v2/crypto/kzg4844/kzg4844_gokzg.go#L100-L112

**francis.li** 15:25
Yeah, I guess it's a naming issue

**francis.li** 15:25
There will be a new ComputeCell method that just computes Cells, and would be needed later

**francis.li** 15:25
But as of now, this function works 😃

**mariusvanderwijden** 15:29
Ah okay

**mariusvanderwijden** 15:29
Will rename then

**mariusvanderwijden** 15:29
ComputeCellProofs

**manunlp** 15:44
The initial reason why I looked into geth is because, when calling getBlobsV2, I get correctly the blobs, but empty cells proofs.
Not sure where does the issue come from ATM.

```
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=0
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=1
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=2
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=3
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=4
[2025-03-13 14:56:56.59]  INFO execution: GetBlobsV2 result blobLen=131072 cellProofsLen=0 index=5
```

**manunlp** 15:44
```
blobLen=131072 cellProofsLen=0
```

**mariusvanderwijden** 15:48
Oh we might or might not have the blobs in our blobpool

**mariusvanderwijden** 15:48
There's no guarantee on us having the blobs in getBlobs

**manunlp** 15:49
Hum, in my case I have blobs (`blobLen=131072`) but no proofs (`cellProofsLen=0`)

**mariusvanderwijden** 15:49
Yeah thats weird

**manunlp** 15:49
Maybe the issue comes from Prysm, looking after meeting

**mariusvanderwijden** 15:49
Are you looking for `cell_proofs` or `cellProofs`?

**francis.li** 15:50
uh, ok, I'm actually working on that part, currently prysm decodes it from kzg_proofs, not cell_proofs

**manunlp** 15:50
OK <@656728086410297356> will let you work on it.

**francis.li** 15:51
can you change to cellProofs, camel case which matches the latest execution-api PR?

**mariusvanderwijden** 15:51
already did

**mariusvanderwijden** 15:51
https://github.com/MariusVanDerWijden/go-ethereum/tree/engine-getblobs-v2

**manunlp** 17:32
With `engine_getBlobsV2`, should the EL serve the **non**-extended blob and corresponding cell proofs (64 cells and 64 proofs) or the extended blob and corresponding cells proofs (128 cells and 128 proofs)?
And, before the EL, should the tx sender compute normal blob and cells proofs or extended ones?

If we go with the non-extended version, then the CL will still have to extend (cheap) but to compute extra 64 cells proofs (expensive) to be able to store / reseed 64 extra data column sidecars.

**francis.li** 17:36
I think it's the `extended` one, it defeats the purpose of saving proof generation time if it's just half the cell & proofs?

**manunlp** 17:40
I agree. Unless I'm wrong, currently geth sends only the **non**-extended blob.
https://github.com/jimmygchen/go-ethereum/blob/engine-getblobs-v2/eth/catalyst/api.go#L583

It matches what I see in Prysm.
```
GetBlobsV2 result blobLen=131072
```

```131_072/(2*2**10) = 64```

**manunlp** 17:41
(A blob cell is 2KB size)

**mariusvanderwijden** 17:41
So I should add the cells to the blob?

**francis.li** 17:41
I see, I think the change currently only applies to proof, so the return is
1. blob bytes
2. proofs (128 of them)

And you'll need to do `ComputeCells` from blob on CL yourself

**francis.li** 17:42
I believe that's the idea from my talk with <@427491045308235776> , because `ComputeCells` is cheap

**jtraglia** 17:42
Compute cells is very cheap. It’s like 3ms.

**manunlp** 17:44
So, the tx sender should send:
- ~~non-extended blob (64 cells of 2kB)~~ aka. the blob
- **extended** cells proofs (128 cells proofs of 48 B)

?

**jtraglia** 17:45
I would just call it the blob.

**jtraglia** 18:37
We just made a new [ckzg v2.1.0 release](https://github.com/ethereum/c-kzg-4844/releases/tag/v2.1.0).

**fradamt** 19:00
Fwiw, this is what the PR to the EIP says too 😄


### 2025-03-14

**jimmygchen** 06:12
<@199561711278227457> all our VCs on devnet-5 are down after the deployment 😦 looks like there's a bug in a recent change unrelated to peerdas, will look into it

**parithosh** 08:39
thank you! lemme know if i should revert a change 🙂

**__flcl** 10:55
We want to update the EL and send blob tool, so just to double check:
1. tx sender should form a tx in mempool form, where we have in addition to payload: 
  - 1 byte of proofs version = 0x02 (version field is absent for previous proofs, and only 0x02 is correct when present)
  - blobs - regular blobs of 128KiB in size, 
  - commitments - plain old commitments for every blob
  - cell proofs for every cell of erasure coding of blob, 128 cells/extblob

**__flcl** 10:56
2. EL should propagate TXs in the same form

**__flcl** 10:57
3. engine_getblobsv2 responds with:
   - blobs - regular blobs of 128KiB in size, 
   - cell proofs for every cell of erasure coding of blob, 128 cells/extblob

**__flcl** 11:00
4. when EL receives TX it should restore cells using ComputeCells and then verify proofs using ckzg's VerifyCellKzgProofBatch
(~~it receives cells, commitments, proofs, but I see no method that converts blobs to cells without proof computation in the API~~, cc: <@592004585506340885>  oh I see it exists in version 2.1! Not an issue now cc <@334704997122179072> )

**fradamt** 13:26
Just a small comment, the last field should be *all* cell proofs, not only proofs for the extension cells. "for every cell of redundant encoding" sounds like only cells [65,127] rather than [0,127]

**agnxsh** 18:13
<@531934490826768418> <@466006586477772831> a strategic mass switching from full nodes to supernodes without resyncing can be an easy attack vector, if we don't handle backfill efficiently, what are your thoughts?

**francis.li** 18:18
Also regarding the version, should we treat 0x00 as original and 0x01 as cell proof version? Better backward compatibility?


### 2025-03-17

**jimmygchen** 02:26
we won't allow switching without resyncing - unless it's a switch via validator custody - in which case backfilling will be required. If these nodes can't serve range requests for a long period of time, they'll likely have difficulties peering right?

**francis.li** 04:28
Curious what's people's apetite on just returning cell proofs in the original kzg_proofs or proofs field on data types like `BlobBundleV1`,  `BlobAndProofV1`, `BlockContents`, `SignedBlockContents`, etc.

From my current observation implementing the change, it could save lots of boilerplate code to deal with different return types essentially with the same data fields (just different length on the proof, and different underlying meaning)

The benefit is mainly saved implementation effort, the downside could be potential ambiguity by not distinguishing things clearly by name and version.

cc: <@520034910149410861> <@466006586477772831> <@531934490826768418> <@360491619402776577> <@122421399213047814>

**agnxsh** 05:31
How do we not allow? We prevent the BN from starting up?

**mariusvanderwijden** 05:41
For the el types, I would slightly prefer to just reuse the old types, but both approaches are pretty easy to do. I think the deciding factor would be on the cl

**jimmygchen** 06:39
Do you mean bumping the `getBlobs` and `getPayload` versions, but keeping the same types? 
I don't see any issue with this, and I'm supportive provided it's documented clearly in the API. In Lighthouse, we're using the same SSZ types (`List<Proof,  MAX_CELLS_PER_BLOCK`) for the `proofs` and `cellProofs` fields in both V1 and V2 for simplicity . The max length of the lists doesn't affect serialization and we don't do tree hashing on these data types, so it should be fine IMO.

**jimmygchen** 06:42
Yep that's an option, and probably what we are planning to do, at least initially

**__flcl** 08:34
So you mean to start counting from 0? Imho not a big difference, but starting from 0 looks a bit more regular. On other side we started blob hash versioning from 1

**__flcl** 09:04
I guess you guys have some concerns about tx pool that will have to handle way more blobs. Is there any read/separate talk about this?

**agnxsh** 10:26
in that case we would still have to check if the additional columns are backfilled right? i mean that is the decider logic on BN startup or not.

what would be the best way to check additional columns are successfully backfilled? lookup the db on the last finalized head and match them with recent custody? but that might not be 100% accurate? as in there might be gaps in backfill?

**jimmygchen** 11:55
<@199561711278227457> is checkpoint sync to devnet-5 possible with Kurtosis?

**barnabasbusa** 11:56
no

**barnabasbusa** 11:56
checkpoint sync is not yet possible with peerdas

**barnabasbusa** 11:56
<@84562395988508672> has been slacking hard

**parithosh** 11:56
he's waiting for cursor 3.8

**jimmygchen** 11:56
you meant checkpointz server right?

**parithosh** 11:56
yeah you can probably use a beacon node to checkpoint sync

**barnabasbusa** 11:57
yeah you should be able to set a custom checkpoint sync url in kurtosis

**jimmygchen** 12:00
yep, thanks 🙏

**jimmygchen** 12:06
we haven't implemented this, but i think we'll be storing CGC to disk, so on startup we can check the persisted CGC against the startup parameters.

**agnxsh** 12:07
yeah that would be reasonable

**jimmygchen** 23:49
Do other clients have scoring implemented on RPC response handling, e.g. penalise peers that are unable to serve data they are expected to have?
I feel like it would be beneficial to have this, especially on a small devnet - if a node is not serving data as expected, making it unable to peer would be a quick way to identify issues.


### 2025-03-18

**mininny** 01:23
Hi team, I have a quick question about nimbus. 
I'm running custom devnet where I increased the MAX_BLOBS_PER_BLOCK to a much higher number (like 72), and nimbus is printing error in startup: `FAT 2025-03-18 01:21:58.574+00:00 Cannot load network: PresetFileError       msg="Cannot override config (required: MAX_BLOBS_PER_BLOCK_ELECTRA==9 - config: MAX_BLOBS_PER_BLOCK_ELECTRA=72)" networkName=/network-config`
Is overriding the max blob count in genesis not allowed in nimbus?

**tersec** 05:33
First, that appears to be from a slightly older version of Nimbus. v25.3.0 shows an `<=` error. But, still, `MAX_BLOBS_PER_BLOCK_ELECTRA` must be `<= MAX_SUPPORTED_BLOBS_PER_BLOCK`, which is 9.

**mininny** 05:35
I see, thank you 🙏 In the upcoming [peerdas-devnet-6 specs](https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6), I think we will be using 32 as `MAX_BLOBS_PER_BLOCK_ELECTRA`.(or maybe that's only for the pre-devnet testing?) Would there be a new release in nimbus to support this?

**tersec** 05:38
Generally speaking, we're not likely to make a release of Nimbus for PeerDAS devnets, since the assumption is that PeerDAS devnets would be using e.g., a branch from <@785811170387951616> typically. I do wonder a bit about why using a more-than-mainnet value (is it going back to the old idea of pretending that PeerDAS is one of the "soft forks" etc? no idea). But either way, this kind of thing can be adjusted in a branch for this purpose

**tersec** 05:41
The trunk/released branch of Nimbus doesn't really support PeerDAS at all. It has some ofo the helper functions, it passes (all of before beta.3, now only doesn't yet have the new `compute_cell` tests implemented) the Fulu consensus spec tests, <@785811170387951616> and I have begun merging some of it, et cetera. But it can't be said as a whole to yet support PeerDAS. So any "release" of Nimbus is unsuitable for `peerdas-devnet-6`

**mininny** 06:04
Ah, okay. I was just running few private devnets to test blobs in pectra/peerdas. Then I'll use a separate branch to handle the max blob count, and hold off the test with peerDAS for now! Thanks for the details 🙂

**tersec** 06:12
Ah, in general, "pectra/peerdas" is not a thing Nimbus thinks exists

**tersec** 06:12
see my comment about "soft forks"

**jimmygchen** 06:37
PeerDAS breakout call in <t:1742306400:R>
https://github.com/ethereum/pm/issues/1364

Reminder to provide feedback to the two spec PRs discussed last week ideally before the call 🙏 :
- https://github.com/ethereum/EIPs/pull/9378/
- https://github.com/ethereum/consensus-specs/pull/4154

**barnabasbusa** 08:24
<@654267572107083777> generally speaking we would always want to be able to adjust config parameters, but not presets. Nimbus setting config parameters as presets feels backwards. I would really appriciate if you guys changed this, and would handle all config parameters for what they are, and not treat every single config parameter as a constant preset.

**agnxsh** 08:38
https://github.com/status-im/nimbus-eth2/pull/6964 ~~most likely~~ i'm pretty sure in our unstable we do have runtime cofigurables, you can expect the same for the peerdas branches before devnet-6 launch

**barnabasbusa** 08:42
using latest unstable I'm still getting:
```
FAT 2025-03-18 08:40:58.471+00:00 Cannot load network: PresetFileError       msg="Cannot override config (required: BLOB_SIDECAR_SUBNET_COUNT_ELECTRA`<=`9 - config: BLOB_SIDECAR_SUBNET_COUNT_ELECTRA=10)" networkName=/network-configs
```

**agnxsh** 08:43
which network is this?

**barnabasbusa** 08:43
kurtosis

**agnxsh** 08:43
you have used unstable?

**agnxsh** 08:44
ok i'll see to it

**agnxsh** 08:45
we can get it resolved by EOD

**barnabasbusa** 08:48
yes, I tested latest unstable branch

**parithosh** 08:49
where does the primitive `MAX_BLOBS_PER_BLOCK_ELECTRA must be <= MAX_SUPPORTED_BLOBS_PER_BLOCK` come from? afaik `MAX_SUPPORTED_BLOBS_PER_BLOCK` isn't a config or a preset value

**agnxsh** 08:51
> MAX_SUPPORTED_BLOBS_PER_BLOCK isn't a config or a preset value
agree

**barnabasbusa** 09:35
<@785811170387951616> it also seems to be an issue with nimbusel btw

**barnabasbusa** 09:58
<@498331483732312075> looks like the custom blob numbers also doesn't work well for grandine btw.

**barnabasbusa** 10:00
<@498331483732312075> this is what I've tested:
```yaml
participants:
  - el_type: geth
    el_image: ethereum/client-go:v1.15.5
    cl_type: teku
    cl_image: consensys/teku:develop
  - el_type: geth
    el_image: ethereum/client-go:v1.15.5
    cl_type: grandine
    cl_image: ethpandaops/grandine:hangleang-peerdas-fulu-696bfff
network_params:
  max_blobs_per_block_electra: 20
  target_blobs_per_block_electra: 10
  electra_fork_epoch: 1
additional_services:
  - dora
  - spamoor_blob
spamoor_blob_params:
  throughput: 20
  max_blobs: 2
  max_pending: 40
```

**agnxsh** 10:03
in which network 🙂

**agnxsh** 10:03
i don't work on nimbus el, you can talk to <@706747269424218124>

**barnabasbusa** 10:04
kurtosis ser.

**hangleang.eth** 10:27
grandine set those params in preset, so not able to customize via config

cc <@777935002263617576>

**barnabasbusa** 10:27
it shouldn’t be a preset

**hangleang.eth** 10:28
yeah, I agree

**hangleang.eth** 10:29
ohh sorry not all those params, grandine define `max_blobs_per_block*` in preset

**barnabasbusa** 10:36
target is config max is preset?!

**hangleang.eth** 10:38
the target, it is not config for cl, right?

**parithosh** 10:43
yeah just the max is, afaik CL has no reason to know the target - that's done by the blockbuilder

**tersec** 11:49
The status quo is in between -- most config parameters are truly configurable, some (`checkCompatibility` in `beacon_chain/spec/presets.nim`) are not. This particular `MAX_BLOCKS_PER_BLOB_FOO` one did go to being, as <@199561711278227457> noted, a bit more artificially constrained in the last month or so (to accomodate Gnosis's changing it)

**barnabasbusa** 11:51
any reason that presets are not just https://github.com/ethereum/consensus-specs/tree/dev/presets/mainnet these values?

**tersec** 11:53
https://github.com/status-im/nimbus-eth2/blob/fad7b9a7133faf63efb552b6caaa3fb1554aba19/beacon_chain/spec/presets.nim#L805-L910

**tersec** 11:54
It varies somewhat

**barnabasbusa** 12:01
configs = user overridable should be all these: https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml

**barnabasbusa** 12:01
and the presets should be these

**tersec** 12:02
Some it's more or less arbitrary, some more of a design issue, some have literally never been changed, once, across any of the networks people have reported Nimbus running on, et cetera. Some theoretically might have, but only apply to past forks. Many of them have built-in relationships with each other that break. if only subsets are changed and effectively those would have have to be `doAssert`ed for sanity somewhere, or because the implementation assumes they'll be >= some value (or less than some value, typically the "actual" bounds are quite a bit broader than enforced.

**tersec** 12:02
Anyway, very case-by-case

**barnabasbusa** 12:03
the idea is that all these should in theory be configurable, if its not, then it shouldn't be in the config on the spec side

**barnabasbusa** 12:03
but nimbus team re-ordering based on "how frequently" one is changed is just the wrong approach imo

**barnabasbusa** 12:03
e.g we been trying to test faster slots times, but we can't because nimbus doesn't allow it. Every other client does.

**barnabasbusa** 12:04
So what do we do? We just test everything without including nimbus

**tersec** 12:05
Slot times is one of the main ones where it probably should be, and it's exactly a case involving a larger change. Which should happen, that one has demonstable value being configurable. I'm a bit hesitant to extrapolate that to many of the others, where it's never come up to my knowledge.

**barnabasbusa** 12:07
I think going forward it would be a good general rule of thumb that all new config parameters are actually configurable

**barnabasbusa** 12:07
And of course the number of blobs should be configurable for future fulu testings

**barnabasbusa** 12:08
as we going to need to heavily test different number of target/maxes going forward

**tersec** 12:14
Fulu doesn't have this constraint

**tersec** 12:15
For blob numbers

**barnabasbusa** 12:15
in order to be able to compare perf values between electra and fulu I think it would also be nice to make it customizable for electra already

**agnxsh** 12:15
we can make it configurable before devnet 6 for fulu

**tersec** 12:16
Yeah, that one is one of the more arbitrary constraints currently

**barnabasbusa** 12:17
Would be good to be able to compare apples to apples tho, and thats why it would be great to already be able to customize it for electra, not just fulu

**barnabasbusa** 12:17
e.g lets say we want 50 blobs for fulu, lets see if without peerdas what the load would be with 50 blobs.

**barnabasbusa** 12:17
and then compare that with peerdas

**tersec** 12:17
I mean, it's arbitrary for Electra too in that the codebase doesn't deeply care about it. Parts do, but it's kind of cosmetic

**tersec** 12:18
I agree, being able to do head-to-head comparisons is useful here

**tersec** 12:26
so of the two specific examples:
- `SECONDS_PER_SLOT`: agree, should be actually-configurable; and
-  `MAX_BLOBS_PER_BLOCK_ELECTRA`: well, for the trunk branch, maybe, we'll see, these things are all tradeoffs, and yeah, there are tradeoffs on the other side (for one thing, `unstable` can't do PeerDAS in any meaningful way, so the head-to-head comparison can't happen), but the PeerDAS branch(es) sure, why not

**tersec** 12:56
And for the record, I do think this is the true in a bunch of cases (and no, this is not the time/place to get into which)

**mininny** 13:54
Hello all! 
Sunnyside Labs has been running another round of tests on pectra / peerdas devnet to find out any issues with increasing the blob counts. 
I'd appreciate any feedback or thoughts about the results of the tests: https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-18-1ba8fc57f54680a29153e02aaf684620?pvs=4

Our next priority is `break peerdas network and identify where it breaks`, `how to best monitor peerdas metrics`
For this, 
- any thoughts on which type of analysis would be most helpful for the core devs
- what everyone's opinion is on the best(suitable) network configuration for running peerdas. 

Thanks!

**barnabasbusa** 13:56
best would be to raise this in the [peerdas call ](https://github.com/ethereum/pm/issues/1364)in 5 mins

**mininny** 13:56
Will do if there's some time remaining at the end! 👍

**barnabasbusa** 13:59
call happening now: https://ethereumfoundation.zoom.us/j/87225793361?pwd=Pe0H4sFMX9wr1HFRLfQo3yrDB6a4hk.1

**parithosh** 15:13
Devnets to figure out blob count

**parithosh** 15:14
Please engage here: https://discord.com/channels/595666850260713488/1252403418941624532/1351554405891051561

in order to find out what blob counts are possible and what data we want to collect to agree on a blob count

**dmitriishmatko** 22:53
Overall, any opposition to cgc optimistic/backfill flag in ENR?
My 5 cents:
- if we expect some greedy nodes, who will code them and what's their purpose? From the first view, not a big  DoS vector possible.
- we could add some protection for it, say 6 hours same cgc + optimistic flag =  ban
- we could start shielding from it only when the issue occurs

**dapplion** 23:30
The backfill pointer is a fast-changing data point. How often would you update the ENR? Or should it just include a bool meaning 
- optimistic = true: backfill syncing / I don't have blocks
- optimistic = false: done / I have all blocks


### 2025-03-19

**mininny** 03:24
reth, besu getBlob hit rate

**mininny** 05:26
Hi team, during our testing with pectra/peerdas devnet, we noticed that lodestar showed considerably higher block propagation time compared to other consensus clients, and also was the only client that had reorgs happening. Also, it didn't seem to be particularly correlated with the number of blobs in the block (as we've increased the blobs from 0 to 72). You can view the grafana graphs in these reports: [1](https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-11-1b38fc57f54680d8a35dfa4cfb8b852c?pvs=4), [2](https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-18-1ba8fc57f54680a29153e02aaf684620?pvs=4) 
We'd appreciate any help from <@&595681771690000403> with debugging why this is happening. I'd be happy to provide any logs / metrics or further testing that would be required as well 🙏

**hangleang.eth** 08:40
@hangleang looks like the custom blob

**dmitriishmatko** 09:00
yeah, just boolean, keeping it simple

**dmitriishmatko** 09:13
so if it's optimistic=true we could expect that not all columns could be available, we could get some but it's not guaranteed

**tersec** 09:33
as a nomenclature point, this would be the third or fourth semi-distinct meaning of "optimistic"

**parithosh** 16:44
Could we have a list of client devs working on peerdas for each client team? We're making a new role per person, this role gets tagged on the devnet-alert chat here https://discord.com/channels/595666850260713488/1340943777715716136 so that everyone involved knows there's a bug in the client and gets daily hive updates.

**parithosh** 17:27
Does someone have a list of client branches that work with cell proof computation? have we managed to get local interop working already?

**mininny** 19:01
Hi team, now I'm running a new peerdas devnet with 25 lighthouse-geth pair and 25 prysm-geth pair (with 50/50 full/super node). As I'm having the nodes sync from genesis, I noticed 3-4 prysm nodes (supernodes) forking off the chain and slowly progressing on their own. I think just wiping out the db and restarting these nodes would make it work, but I figured we might want to do some root debugging on why this happens. Would anyone from the prysm team be interested about this issue?

**dmitriishmatko** 19:19
Did PeerDAS test involved data column reconstruction from EL on supernodes? I think it's crucial to help limited bandwidth home stakers to get blocks included and DA happen.

**manunlp** 20:21
Yes, please send me a kurtosis enclave dump, and if possible a screenshot of dora where issues start to happen. As well as the kurtosis configuration file.


### 2025-03-20

**mininny** 03:41
It was done on a devnet set up with ansible (like the peerdas-devnets) and I haven't used kurtosis to run it. I can DM you the link to grafana/dora/and ssh access to the problematic nodes. Would that work as well?

**mininny** 04:16
Do you mean with the getBlobV2 image from geth? Then no we haven't yet, but we definitely can

**jimmygchen** 05:36
I had local interop working with geth. The geth impl is interopable but haven't offload the computation, so it might actually be more CPU intensive than the existing CL-only PeerDAS implementation

The images used are here:
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6#

**parithosh** 08:32
ooo this is amazing finding! wdym by hasn't offloaded computation? are we just computing things on the EL and CL right now?

**jimmygchen** 08:33
Computation happens in geth right now whenever we call getPayload and get blobs as a quick way to have something interop-able, so we still need the complete implementation to have the gains

**jimmygchen** 08:33
Note that because it happens on demand, it takes longer for geth to respond, so shorter slot time may not work

**parithosh** 08:34
ahh got it! so it depends on geth to finish the implementation?

**parithosh** 08:34
and what about nethermind or reth? (cc <@277500722655002624> <@519796549279023105> )

**__flcl** 08:37
We need a couple of days

**jimmygchen** 08:37
Yep but it’s ready for CL to use for testing

**parithosh** 08:38
Yep, makes sense! <@360491619402776577> would the rest of the impl be done by you or lightclient? 

and has any other CL looked into interop-ing?

**jimmygchen** 08:39
Also there are a few comments on the spec PR that hasn’t been finalized, so it might require some changes on our side

**mariusvanderwijden** 09:55
Depends on when you need it. Within the next week, then probably matt, otherwise I can do it

**parithosh** 10:00
I think we have some leeway considering CLs are also working on implementations. But if there's indeed un-expected surprises it would be better to know earlier rather than later. Perhaps we wait to see what nethermind and reth say with their implementation status?

**barnabasbusa** 10:21
<@792822129019584562> <@931591385545584640> anything like this for lodestar? 
~~<@654267572107083777> <@785811170387951616> anyting like this for nimbus?~~  found it `--netkey-file`
~~<@425907307621122049> <@680234424037670912> anything like this for teku?~~ found it `--p2p-private-key-file`

**manunlp** 10:23
So the issue was, for some reason, some Prysm nodes were stopped and restarted during the first epoch after genesis.
There is a known issue where Prysm cannot sync when it was stopped during the first epoch after genesis.
==> The workaround is to wipe the DB and resync, which worked.

**manunlp** 10:25
(First epoch was deneb for information)

**barnabasbusa** 10:25
<@654267572107083777> or <@785811170387951616> is it ? `--netkey-file             Source of network (secp256k1) private key file (random|<path>) [=random].`

**agnxsh** 10:25
yes

**barnabasbusa** 10:55
any client has validator custody impl done?

**barnabasbusa** 11:08
16 nodes 8 custody requirement, full coverage. 

Took us 12h fuzzing to get the private keys but its done. Thanks <@131476523050860545> for the new tool!
[attachment: Screenshot_2025-03-20_at_12.08.07.png]

**parithosh** 11:10
added a supernode that would fetch from everyone? 😄

**barnabasbusa** 11:14
Doesn't seem to be working?
```
node-key-file-12
# cat node-key-file-12
beb438d71fd9360d6f5dda3c42dd34cdc230fbe714292e7cb29ddf8fbccef299# pwd
/data/lighthouse/beacon-data/network
```

**barnabasbusa** 11:14
or it has to be called `key` ?

**barnabasbusa** 11:31
<@425907307621122049> <@425567222635954178> could you please upstream these [changes](https://github.com/ethereum/consensus-specs/commit/454bd57cd0fd0ead7012b1ab81460f2fd7a5f49f) `The specified network configuration had missing or invalid values for constants GOSSIP_MAX_SIZE, MAX_CHUNK_SIZE` to the latest peerdas teku branch?

**barnabasbusa** 11:40
Can all clients please just take any file name, and take a single string of hex without leading 0x as their private key? 
Currently every client wants something else.

**barnabasbusa** 11:43
<@498331483732312075> <@777935002263617576> looks like grandine's `"--libp2p-private-key-file=/peerdas-node-keys/node-key-file-9",` doesn't seem to take any effect.

**hangleang.eth** 12:22
thanks, I’ll take a look tomorrow sir

**barnabasbusa** 12:43
<@466006586477772831> <@491624610215886849> in what format do you expect the key to be set?

**jimmygchen** 12:46
good question
```
root@c0405c6ed3d7:/data/lighthouse/beacon-data/beacon/network# cat key
X���?(e��a��W�e�����/$'�
```

**barnabasbusa** 12:46
yeah that looks interesting 😄

**barnabasbusa** 12:46
thats why I asked 😄

**barnabasbusa** 12:47
any way you could specify an alternative keyfile with a new flag? Or too troublesome?

**g11tech** 12:50
looking into this

**dmitriishmatko** 13:20
it's already a part of `das` branch
but you will need something like pectra-6 on el side, I'm using `ethpandaops/geth:prague-devnet-6-c070db6` locally without issues

**francis.li** 14:35
cell proof impl status

**corcoranwill** 17:12
Hi All - 

I started at the EF as a Research Coordinator a month ago and have been asked to help provide some PM support on PeerDAS.  ATM, I am just lurking in the PeerDAS channels trying to get context - but hope to start being a bit more extroverted soon :).

I've been sending most of you friend requests - if I missed you, my apoligies - please feel free to connect.

I hope to pull together and maintain high-signal PM resources that add value and reduce friction for you all.  That said, I will need some feedback.  If you have thoughts on information you would like to see tracked, etc - please feel free to DM me or, better yet - snag some time on my calendar [here](https://calendar.app.google/yKn9qiRDv6BMZbNS7).  

RN, I am just trying to get up to speed a quick convo can go a long ways.  

Thanks!

**jimmygchen** 23:47
<@836720546842148864> Welcome 🎉  excited to work with you and ship this thing together


### 2025-03-21

**jimmygchen** 04:43
While spec'ing out Distributed Blob Publishing with <@491624610215886849> , we realised that Lighthouse's full node behaviour may impact data column propagation. Currently, Lighthouse full nodes retrieve EL blobs and compute columns, then import them. They also add these columns to the "gossip seen cache", but full nodes don't attempt to publish them at all.  

This hurts propagation because if the node later receives the same columns via gossip, it will `IGNORE` them as they're already in the seen cache. That means the node doesn’t forward them, effectively halting propagation of those data columns to the rest of the network.  

We'll need to change this behaviour so that nodes **always attempt to publish** columns they haven't seen on their **subscribed** gossip data column topics - in line with the requirements in this PR: https://github.com/ethereum/consensus-specs/pull/3864

**jimmygchen** 04:45
This may be one of the sources of instability, we'll add a fix for this.

**jimmygchen** 07:00
Spec PR for distributed blob publishing, any feedback is appreciated 🙏 
https://github.com/ethereum/consensus-specs/pull/4183

**fradamt** 08:53
q: do you guys use getBlobs only when receiving a block, or also when receiving a DataColumnSidecar? It makes sense to also do it upon receiving the latter, since it includes all kzg commitments. Perhaps it should be noted in the spec (this wasn't possible with blob sidecars because they do not contain all kzg commitments)

**agnxsh** 09:15
You mean blob?

**agnxsh** 09:17
Yes for just blobs hit rate does matter, but columns as long as hit rate gives me more than half, it should be fine as time to parallely reconstruct is way faster than validating 128 column gossips, for the same reasons you mentioned

**hangleang.eth** 09:57
We getBlobs only after received block, as you mentioned, we also can request after receiving data column, but only if all blobs is in the mempool, and block available in order to construct the data column sidecars

**fradamt** 10:02
> and block available in order to construct the data column sidecars

Why do you need the block at all? If you have a DataColumnSidecar and ALL the blobs + proofs from the mempool, you have everything you need, no? Since the sidecar already contains the header + kzg_commitments + inclusion proof

**fradamt** 10:04
It's likely not going to make a huge difference, but it's at least a bit faster whenever you receive even a single column sidecar before the block

**hangleang.eth** 10:36
Yes yes, make sense. I’ll review to see we can make it

**fradamt** 10:42
To clarify, didn't mean to say that this is a priority or anything 😄  Was just wondering what clients are doing right now, and whether it would be worth explicitly mentioning in the spec that it can (or SHOULD) be used upon both block and DataColumnSidecar retrieval. My sense is, I don't see why we'd want to exclusively do it on block arrival, and if that's the case the spec should indeed mention it

**jtraglia** 14:31
Yes, it would make sense to mention this in the spec. Will make an issue for it.

**fradamt** 15:24
I made a suggestion in Jimmy's PR

**jtraglia** 15:31
Cool I see. Is it possible to construct data column sidecars without the `signed_beacon_block` (not just the `signed_beacon_block_header` found in `DataColumnSidecar`)? ~~Also, why only do it with ALL blobs? We could do it with partial blobs too, no?~~

**jtraglia** 15:31
This was the tracking issue I made earlier btw: https://github.com/ethereum/consensus-specs/issues/4186

**fradamt** 15:34
I see, I didn't think about `get_data_column_sidecar` needing updating/another function

**fradamt** 15:35
But yes, you can do it just with (header, kzg_commitments, inclusion_proof)

**jtraglia** 15:40
Could we split this into two functions? One that takes the signed block & one that takes the header?

**fradamt** 15:40
this would be the function:
```python
def get_data_column_sidecars(signed_block_header: SignedBeaconBlockHeader,
                             kzg_commitments: MAX_BLOB_COMMITMENTS_PER_BLOCK],
                             kzg_commitments_inclusion_proof: Vector[Bytes32, KZG_COMMITMENTS_INCLUSION_PROOF_DEPTH]
                             cells_and_kzg_proofs: Sequence[Tuple[
        Vector[Cell, CELLS_PER_EXT_BLOB],
        Vector[KZGProof, CELLS_PER_EXT_BLOB]]]) -> Sequence[DataColumnSidecar]:

    assert len(cells_and_kzg_proofs) == len(kzg_commitments)

    sidecars = []
    for column_index in range(NUMBER_OF_COLUMNS):
        column_cells, column_proofs = [], []
        for cells, proofs in cells_and_kzg_proofs:
            column_cells.append(cells[column_index])
            column_proofs.append(proofs[column_index])
        sidecars.append(DataColumnSidecar(
            index=column_index,
            column=column_cells,
            kzg_commitments=kzg_commitments,
            kzg_proofs=column_proofs,
            signed_block_header=signed_block_header,
            kzg_commitments_inclusion_proof=kzg_commitments_inclusion_proof,
        ))
    return sidecars
```

A bit ugly

**fradamt** 15:44
Could do this I guess? 

```python
def get_data_column_sidecars_from_block(signed_block: SignedBeaconBlock,
                             cells_and_kzg_proofs: Sequence[Tuple[
        Vector[Cell, CELLS_PER_EXT_BLOB],
        Vector[KZGProof, CELLS_PER_EXT_BLOB]]]) -> Sequence[DataColumnSidecar]:
    """
    Given a signed block and the cells/proofs associated with each blob in the
    block, assemble the sidecars which can be distributed to peers.
    """
    blob_kzg_commitments = signed_block.message.body.blob_kzg_commitments
    signed_block_header = compute_signed_block_header(signed_block)
    kzg_commitments_inclusion_proof = compute_merkle_proof(
        signed_block.message.body,
        get_generalized_index(BeaconBlockBody, 'blob_kzg_commitments'),
    )
    return get_data_column_sidecars(signed_block_header, blob_kzg_commitments, kzg_commitments_inclusion_proof, cells_and_kzg_proofs)
```

**jtraglia** 15:45
We'll need to pass the `cells_and_kzg_proofs` to `get_data_column_sidecars` too, right?

**jtraglia** 15:45
But yes, this is almost exactly what I had in mind.

**barnabasbusa** 19:37
thanks, I’ll take a look tomorrow sir

**ralexstokes** 21:10
PR from <@303930231066984449> to address the issue of how validator custody should dynamically update (issue with more context linked)

https://github.com/ethereum/consensus-specs/pull/4188

**ralexstokes** 21:10
curious to hear what people think about phrasing/language here

**jtraglia** 21:35
Maybe one question would be how often should a node dynamically adjust its custody?

**ralexstokes** 21:36
ideally in real-time

**ralexstokes** 21:37
we discussed even updating every epoch

**ralexstokes** 21:37
e.g. piggybacking on validator registrations

**ralexstokes** 21:37
lean towrads leaving exact impl details out of spec

**ralexstokes** 21:37
but open to suggestions

**jtraglia** 21:40
Yeah it would probably be over-specification. But considering `BALANCE_PER_ADDITIONAL_CUSTODY_GROUP` is 32 ETH, it should be a pretty rare occurrence, right? I was thinking check like once every 100 epochs or something. Or if/when a validator is added/removed.

**francis.li** 22:00
cell proof specs


### 2025-03-23

**ralexstokes** 20:22
is anyone going to implement peer sampling (vs subnet sampling) for fulu?


### 2025-03-24

**jimmygchen** 04:27
oh yeah we thought about this  but we initially decided not to do it because we wanted to validated the block first before we call `getBlobs`, but we've moved away from that since this PR (reasoning described there) - so yeah, calling `getBlobs` after receiving a `DataColumnSidecar ` would be a good optimisation.
https://github.com/sigp/lighthouse/pull/6600

**jimmygchen** 04:27
I'll mention it in the spec PR

**jimmygchen** 04:33
For Lighthouse, we were thinking to do it if we have time before the fork, but it's not part of the must-have features for us.

**nishant0** 04:45
We have peer sampling implemented but these paths aren't used by default.

**barnabasbusa** 10:57
<@785811170387951616> <@654267572107083777> does nimbus take `custody_requirement` into consideration?

**barnabasbusa** 10:57
https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml#L174

**barnabasbusa** 10:57
I'm playing with this value, but it looks like nimbus only uses 4, kinda like if it would treat it as a preset as well.

**agnxsh** 11:05
not yet, but can fix, gimme a couple hours

**closer__** 11:10
is there a thread actively discussing https://github.com/ethereum/execution-apis/pull/630 ? the Engine API changes are very confusing and the motivation for preserving old types is unclear. the entire point of versioning is that we could modify the request/response structure with new hardforks. not bumping the struct versions, but also introducing a new field on the old version of the types is very counterintuitive and only complicates things for no reason

**fradamt** 11:13
https://discord.com/channels/595666850260713488/1352763839325798490

**closer__** 11:14
thx

**barnabasbusa** 11:55
<@931591385545584640> can you pls clarify whats up with this error message? 

```
Mar-24 11:54:24.431[network]         error: invalid requestMetadata response - Request to send to protocol /eth2/beacon_chain/req/metadata/3/ssz_snappy but it has not been declared
Error: Request to send to protocol /eth2/beacon_chain/req/metadata/3/ssz_snappy but it has not been declared
    at ReqRespBeaconNode.sendRequest (file:///usr/app/packages/reqresp/lib/ReqResp.js:104:23)
    at sendRequest.next (<anonymous>)
    at collectExactOneTyped (file:///usr/app/packages/beacon-node/lib/network/reqresp/utils/collect.js:10:22)
    at ReqRespBeaconNode.sendMetadata (file:///usr/app/packages/beacon-node/lib/network/reqresp/ReqRespBeaconNode.js:101:16)
    at PeerManager.requestMetadata (file:///usr/app/packages/beacon-node/lib/network/peers/peerManager.js:398:54)
    at PeerManager.onPing (file:///usr/app/packages/beacon-node/lib/network/peers/peerManager.js:268:23)
    at PeerManager.requestPing (file:///usr/app/packages/beacon-node/lib/network/peers/peerManager.js:408:18)
    at process.processTicksAndRejections (node:internal/process/task_queues:105:5)
```

**matthewkeil** 12:22
That's a bug but will not affect anything. Have an issue created to get it sorted. It's unrelated to peerdas and will go away at the fulu fork

**mininny** 14:16
Hey team, I'm running lighthouse-nethermind node pair, and noticing something weird with getBlobs. 

In nethermind's logs, I can see getBlob req/res like `JSON RPC request Id:1, engine_getBlobsV1` and `Responded to Id:1, engine_getBlobsV1` . 
In lighthouse's logs, it seems it's not getting back the response properly: `Fetching blobs from the EL num_expected_blobs: 6` and `No blobs fetched from the EL num_expected_blobs: 6`. 
I also see the metric from both lighthouse/nethermind for getBlobsV1 response/hit-rate not incrementing.

Other execution clients with lighthouse are working well for getBlobsV1. 
Could anyone help identify this please?

**marcinds** 14:47
On which nethermind version is it?

**manunlp** 15:47
<@412614104222531604> could you, at least for Prysm super nodes, use [this branch](https://github.com/prysmaticlabs/prysm/tree/data-columns-storage)?
It contains:
- Validator custody (**without** backfill)
- New data columns storage to prevent the too many inode usage issue.

⚠️ I did not bother to ensure retro-compatibility of the DB ==> Prysm BN DB needs to be nuked before update.

**ethdreamer** 18:42
Would like to propose Blob Parameter Only Forks for inclusion into Fusaka:
https://eips.ethereum.org/EIPS/eip-7892

For **several reasons** (additional reasons mentioned in EIP):
1. MORE FLEXIBILITY - can increase blob count outside hard forks
2. EASIER TESTING - single testnet that continuously increases blob limits at regular intervals to find bottlenecks
3. TRIVIAL TO IMPLEMENT - i prototyped it in lighthouse and reth and got it working in ~100 lines each

More flexibility is especially important given that:
1. It's difficult to say how well testnet performance will translate to mainnet given the number of unknown parameters (bandwidth distribution, supernode distribution, timing games)
2. There are a number of proposals to improve gossip to scale blobs further:

* https://ethresear.ch/t/doubling-the-blob-count-with-gossipsub-v2-0/21893/2
* https://github.com/libp2p/specs/pull/664

Work on gossipsub will continue in parallel to peerDAS work but will likely lag behind. Blob capacity when peerDAS is ready will likely not match blob capacity after these networking improvements. We shouldn't need to delay shipping a moderate capacity increase in peerDAS because a larger capacity increase will be available later. Much better to do a BPO fork once the networking improvements are done.


### 2025-03-25

**jimmygchen** 01:17
IMO this feels like a clear choice - bumping the max straight to a high blob count on mainnet is pretty risky and unlikely (even with thorough testnet testing), and there seems to be strong demand for higher blob counts. If we want that before the Glamsterdam fork, we should include this now and have spec finalised soon so implementations can start.

**jimmygchen** 01:27
Oh <@554799849288105986>  has got a PR to PFI this EIP into Fusaka
https://github.com/ethereum/EIPs/pull/9525

**samcm** 01:41
1000% agreed. Jumping straight to the max blob count for PeerDAS feels careless when we can do BPO forks.

Obviously we'll try to gain as much confidence as possible through the testing and devnet cycle but we can only go so far given how different mainnet is.

**samcm** 01:50
We now have 65 community nodes from 26 countries contributing their mainnet block/blob timing to the Xatu project. These are home users running on a diverse set of clients and hardware, and this number will hopefully continue to climb.

I feel very confident that we now have enough data to create a tight feedback loop to do BPO forks safely and aggressively.

1. Release PeerDAS with sensible params

2. Plan BPO fork
  - Observe data via Xatu public contributors
  - Derive next target/max params
  - Rollout
  - Repeat

**mininny** 06:34
Lighthouse column computation logic

**__flcl** 09:26
Blob txs with new proof type and more blobs as they are sent via eth_sendRawTransaction, if someone wants to crosscheck
[attachment: tx_rlp.zip]

**parithosh** 10:01
Call link for peerDAS call: https://ethereumfoundation.zoom.us/j/81645423396?pwd=hL37Lys5NdrKNUxgE13OAUqihgXaTP.1

**barnabasbusa** 10:13
<@&595681804422479873> ^ anyone from nimbus could join the call ?

**agnxsh** 10:16
joining

**jimmygchen** 11:35
Hi <@425907307621122049> I've responded to your comment on this PR - would love to hear any more thoughts on this, and hopefully finalise / merge this soon 🙏 
https://github.com/ethereum/consensus-specs/pull/4183

**barnabasbusa** 13:37
lighthouse-geth-2 and grandine-geth-1 seem to be both stuck.

**barnabasbusa** 13:38
Tried to restart them but they can't seem to make any progression

**mininny** 17:26
Hi all, here's another update from Sunnyside Labs for peerDAS devnet testing!
https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-25-Internal-1c08fc57f54680339b2fe2dbc8232b6d

We ran a series of tests to identify the root cause of peerDAS’s blob limitation and we identified blob limits for the following client pairs:
- lighthouse/prysm with geth: 20 blobs/block
- lighthouse/prysm with All EL: 17 blobs/block
- lighthouse/prysm/lodestar + geth: 12 blobs/block
- lighthouse/prysm/teku + geth: 25 blobs/block
- lighthouse/prysm/grandine + geth: 9 blobs/block
- lighthouse/prysm/nimbus + geth: N/A, see below

Of the above results, our finding is:
- currently, some execution clients have txpool limits that cannot handle high blob counts & have good getBlobsV1 performance
- more analysis is needed into why certain clients has yields in lower blobs/block throughput compared to other clients

I will follow up with more details and action items for the individual client from the above report tomorrow! 
As always, we'd really appreciate any feedbacks or thoughts on the tests we are doing 🙂

**ralexstokes** 18:37
what’s the experiment here? we just scaled up the blob count, and ran devnets until something broke?

**ralexstokes** 18:38
it would be nice to know what issues are due to mempool perf and what are intrinsic limits in other parts of the software

**mininny** 18:44
Yes that's right. The exact testing methodology can be found in the previous tests: [1](https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-11-Internal-1b38fc57f54680a9a409d639a8a45bdd?pvs=74), [2](https://testinprod.notion.site/Sunnyside-Devnet-Updates-03-18-Internal-1b98fc57f54680d991c3f7a4fefa590b)
> it would be nice to know what issues are due to mempool perf and what are intrinsic limits in other parts of the software
Definitely agreed! It's quite difficult to exactly attribute specific issue to the performance given the number of clients & combinations, but we're planning to run more tests with less number of clients (so that performance factors are isolated) in the future 🙂

**ralexstokes** 21:26
has anyone thought about how the `getBlobs` DA check technique will work under PeerDAS?

**cskiraly** 21:27
what you mean by "getBlobs DA check technique"?

**ralexstokes** 21:27
the complication will be going from a local blob to some column (and possibly providing that column for custody), although i guess otherwise it will still work just fine

**ralexstokes** 21:28
we have `getBlobsV{1,2}` methods to avoid having to download blobs from a remote peer in the event they are already in the mempool

**cskiraly** 21:28
I know what is getBlobs, just wonder what you mean by "DA check technique" here

**ralexstokes** 21:28
it doesn't directly map to the DA unit under peerdas and wondering if we expect any issues there

**ralexstokes** 21:29
oh just that you can verify DA for yourself w/o having to do the remote download

**cskiraly** 21:29
Yeah, so
- we always said DA check is (almost) independent of the source of the data.
- getBlobs is indended to be used if you have all blobs from the block

**cskiraly** 21:30
Except if we have cell-level messaging on the column.

**cskiraly** 21:30
If we have cell-level messaging, you can use getBlobs to get partial column, and get the rest from other nodes.

**cskiraly** 21:31
The end result is that you don't need nodes that has all the blobs, which becomes more and more important when we start increasing the blob count

**cskiraly** 21:32
But I remember writing this already a few times. The fact that we have like 5 different channels discussing this does not help 🙂

**ralexstokes** 21:32
when you say cell do you mean the 2d coordinate of the "matrix" of blobs, or here with fusaka peerdas we just mean the column

**cskiraly** 21:33
when I say cell, I mean 2D coordinates, or in other words the intersections of an RS extended blob and a column

**ralexstokes** 21:34
i dont think there is any intention to have cell-level messaging in fusaka though, and this discrepancy prompted my question

**cskiraly** 21:35
For columns, I think we want to use getBlobs only if we have all blobs. Another possible techniques mentioned was to bump the priority of the blob in the blob mempool, making more peers be in the situation where they have all blobs needed.

**cskiraly** 21:37
The probabilistic reasoning does not work very well if you only have parts of the column, since there is no erasure code protecting in the vertical dimension.

**ralexstokes** 21:37
yeah, i guess that's a key question -- at what blob count do we expect to not have ~100% saturation of the public mempool

**cskiraly** 21:37
For that we've started a research thread, and ProbeLab is working on implementing that.

**ralexstokes** 21:37
right, if you needed a column in peerdas and didn't have one blob out of N in the block, you'd need to grab the entire column under consideration

**cskiraly** 21:42
Here is my slide about the blob mempool exploration, but atm. it is more ProbeLab working on it than me because of my recent role changes.
[attachment: image.png]

**cskiraly** 21:47
Anyway, once we get to the level where the mempool is saturated and thus not everyone has all the blobs, the probability of a node having all the blobs will start to decrease fast. Especially with many blobs (see the exponent in point 4 above). Fortunately:
- we only need a handsome of nodes with all the blobs to help the publisher
- the above simplistic model is for a homogeneous scenario, but our network is largely heterogeneous. We do have strong nodes that will have all the blobs.

So overall, I think there is space for a large blob count bump, even if we require all the blobs to be present for getBlobs to be useful.

And then, we can add cell-level messaging and do another bump, simply by sharing on the column.

And then comes 2D encoding 🙂

**corcoranwill** 22:26
I’ve seen ProbeLab mentioned a couple of times now (I’m new here) - can someone intro me to a team member so I can learn more?  Thanks

**dmitriishmatko** 22:27
We have removed all this code including lossy sampling. Less code - less bugs. As no extra security is added, it's just a source of bugs 😀

**dmitriishmatko** 22:31
As I understand if we try to publish all, we will publish all 128 columns to the smaller mesh, but we could voluntary limit number of published columns to the size of our custody as <@592004585506340885> mentioned https://github.com/ethereum/consensus-specs/pull/4183#discussion_r2012325743
If we clarify this in spec, I think it could be ok

**ralexstokes** 22:42
right, this will work for the initial phase of peerdas, and i think a prudent decision for clients to take so we can get to more scale sooner

future R&D designs do have more flexible sampling schemes, but we can cross that bridge when we get there 🙂

**dmitriishmatko** 22:44
As we discuss on interop more complex sampling doesn't give extra secuirty. May be other way is needed to check DA and it's not just about sampling, I don't know. My hopes are on research.

**ralexstokes** 22:57
it wouldn't necessarily enhance security but it could support fewer samples or more bandwidth-efficiency for the same security level which lets us scale the data layer even more


### 2025-03-26

**jimmygchen** 04:23
Sunnyside Labs <> Lighthouse

**cskiraly** 08:03
I don't think we have arrived to this conclusion.

1, Exposing what you sample, permanently in your topic subscriptions, does increase the attack surface. We can make several steps to decrease this attack surface:
- One is to sample the columns by sending requests (also called peer sampling).
- Second is to diversify where you send these requests (part of our sampling design).
- Finally, one could go for real unlinkability of queries, but that would need anonymized communication, and we didn't go that far.

2. As we reduce the data amount you need in your sample (more columns, or cell-based sampling), the attack surface of individual nodes increases. Without "more complex sampling", it becomes easier to attack individual nodes, or to partition the network.

**cskiraly** 08:04
3, Once we will have much more segments (not just 128 or 256 columns, but e.g. 512*512 cells), the subscription model falls apart. You can't easily subscribe to a single cell. Without going into the details, subnet sampling, as is, is much harder to interpret there.

**cskiraly** 08:05
So currently you can just use subnet sampling, but in the future I foresee we add more complex sampling techniques. Anyway, we can add these gradually.

**manunlp** 09:51
https://github.com/ethereum/consensus-specs/pull/4211

**parithosh** 10:51
call recording from yesterday: https://youtu.be/HZVGsR2ZcvQ?feature=shared

**ralexstokes** 16:21
<@592004585506340885> brought up an interesting point around validator custody, thoughts?

https://github.com/ethereum/consensus-specs/issues/4212

**mininny** 17:23
Sunnyside <> Erigon getBlobsV1 hit rate


### 2025-03-27

**__flcl** 09:18
`e**(TARGET_BLOB_GAS_PER_BLOCK / BLOB_BASE_FEE_UPDATE_FRACTION)` is different for the Prague update. How is BLOB_BASE_FEE_UPDATE_FRACTION selected?

**ralexstokes** 13:55
`e**(TARGET_BLOB_GAS_PER_BLOCK / BLOB_

**jtraglia** 17:13
I would like to merge these three Fulu PRs? Any opposition?

* https://github.com/ethereum/consensus-specs/pull/4183
* https://github.com/ethereum/consensus-specs/pull/4211
* https://github.com/ethereum/consensus-specs/pull/4218

I feel like all have pretty good support & are not controversial.

**manunlp** 17:18
For https://github.com/ethereum/consensus-specs/pull/4183, should we merge it while the plan is not to use `engine_getBlobsV1` but V2?

> Honest nodes SHOULD query `engine_getBlobsV1` as soon as they receive a valid gossip block that contains data, and import the returned blobs.

**jtraglia** 17:18
I think you might be looking at the deneb changes.

**jtraglia** 17:19
Fulu does use V2.

**jtraglia** 17:19
[attachment: image.png]

**corcoranwill** 19:05
https://github.com/ethereum/pm/issues/1415

**corcoranwill** 19:06
👆  As you close out the week, please drop links to any open PRs / Issues / posts / etc you would like to discuss on the next Breakout Room in the comments to this issue.

**corcoranwill** 19:08
<@539495253418180618> <@656728086410297356> <@466006586477772831> <@592004585506340885> <@531934490826768418> <@931591385545584640> <@199561711278227457> <@277500722655002624> <@412614104222531604> <@288990561279541248> <@425907307621122049> <@520034910149410861>  etc, etc, etc

**corcoranwill** 19:10
👉 ICYMI - notes from our last call spicy / actionable items are highlighted [here](https://www.notion.so/efdn/DAS-atm-1c2d9895554180ac800fd0b571573483)

**ralexstokes** 19:46
will relink a specific proposal for blob scaling in fusaka, would love input from anyone here: https://discord.com/channels/595666850260713488/598292067260825641/1354904149426307274

**jtraglia** 19:56
Wow this is great, thanks!


### 2025-03-28

**jimmygchen** 05:13
Another potential performance gain on high blob count - add SSZ support to `getBlobsV2` and `getPayloadV5`. Serialising & parsing ~16mb (64 blobs) of JSON during block production / proposal may take a bit of time, i dont have numbers tho and is different in different languages. Would like to hear thoughts if it's worth doing in Fusaka?
https://github.com/ethereum/execution-apis/pull/630/files#r2017920764
<@519796549279023105> <@277500722655002624> <@543900561460822016> <@656728086410297356>

**__flcl** 06:32
Another potential performance gain on

**francis.li** 16:37
beacon-api getBlobsSidecar change in fulu

**nflaig** 17:17
are we good with both of these? https://github.com/ethereum/beacon-APIs/pull/489 and https://github.com/ethereum/beacon-APIs/pull/516, seems complete to me but looking for approvals before merging

(also wanna check if we missed some electra stuff but it seems we are good)

**corcoranwill** 18:56
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6

**corcoranwill** 18:56
Just a heads up, this has been updated

**parithosh** 18:56
^ this should now track open PRs. There's a ton of discussions going on, so if you notice something stale - please help update it!

**corcoranwill** 18:58
see something, say something

**mariusvanderwijden** 19:04
See it, Say it, Sorted!

**jtraglia** 19:05
If the `getBlobSidecars` changes go into a separate PR, I believe both are ready.

**jtraglia** 19:08
Another heads up, we'll be making a `v1.5.0-beta.4` release mid next week with the PRs listed here. After that's made, I'll update the peerdas-devnet-6 specs to use that.

**nflaig** 19:10
I think those should be separate PRs, for now just the required changes should be made imo


### 2025-03-31

**mariusvanderwijden** 15:43
I added two experimental commits to my engine-getblobs-v2 branch which computes the cell proofs when we receive the transaction (both via the nw and rpc), so the proof is no longer computed when calling getBlobs. Pls test

**corcoranwill** 18:02
https://github.com/ethereum/pm/issues/1415

**corcoranwill** 18:03
Agenda for tomorrows call has been updated.  Please flag any requested revisions / additions.

**corcoranwill** 18:03
<@288990561279541248> if you could provide a link to your weekly update today, I can add it to the agenda.

**corcoranwill** 18:04
(provided you have one)

**mininny** 18:21
I will comment the link to github probably in about 12 hours 🙏

**agnxsh** 18:30
unfortunately most likely no one from Nimbus could be present tomorrow, I personally have a clashing call with the Nimbus team

for nimbus
here's my weekly update:

- worked on improving getBlobsV1 performing better handling in times of non 100% hit rate situations, empty responses and partial responses from the EL

- worked with sunnyside to test our current peerdas implementation to accomodate upto 24 blobs

- finished up on our independent column syncer, which can handle cases on cgc changing due to validator custody, will test asap, maybe today itself

- improved our peer pool and peer management for better conditional peer acquistion, as peers often keep getting disconnected in real time, thereby increasing the likelihood of finding useful peers while column syncing/ column req/resp

- still need some more work on validator custody, handling backfilling situations took most of our time

- started working on getBlobsV2, nothing very substantial yet

**jtraglia** 18:44
An addition: it would be useful to talk about the beacon-API changes for Fulu. Pretty much the stuff in this thread: https://discord.com/channels/595666850260713488/1355219344011038912

What changes should be made to `getBlobSidecars`? Should we add a new `getDataColumnSidecars` endpoint? For `getBlobSidecars`, do there need to be additional KZG library functions? eg `recoverCells` (no proofs), `cellsToBlob`, or maybe just `recoverBlob`?

**agnxsh** 18:50
but i can early exit and join _peerdas breakout_ 🔥 <:crazycry:932693133546889216>

**corcoranwill** 18:50
excellent.  thanks for flagging.  i will update the agenda with these items and the update from <@785811170387951616>

**mininny** 20:17
Geth blobpool question

**nflaig** 20:29
since there is plan to discuss api related topics, I am curious if it makes sense to finally consolidate `prepareBeaconProposer` and `registerValidator` as per https://github.com/ethereum/beacon-APIs/issues/435, as with validator custody we need another registration mechanism, or it the plan to just do it was part of`prepareBeaconCommitteeSubnet`? doesn't seem like the best separation of concerns to me


### 2025-04-01

**fradamt** 08:16
Do we have a way to test how things work *without* getBlobs? Looking at the blobpool thread (https://discord.com/channels/595666850260713488/1356361879630643403), it would be good to have a clear idea of how far things can be pushed by relying purely on GossipSub, versus with getBlobs as well

**cskiraly** 08:20
depends on what you mean by "test". My simulations were always without getblobs. In that case you really need the publisher to have the bandwith and/or to do the right scheduling. If you have that, think should be quite smooth.
Getblobs adds a few extra diffusion paths (data is popping up in various parts of the network as if you would have several soures or a pre-distribution), but that's not fundamentally different from a good first diffusion step.

 In a testnet I think we should be able to turn it off, and it would be good idea to run that test. If not all clients have such an option, maybe just do the net with the ones that have it.

**cskiraly** 08:23
In other words, from the getblobs is equivalent to having a strong first seeding step. There is no fundamental differece. The differences in the details are:
- with getblobs the first diffusion step is much longer in time
- with getblobs it is done over another protocol

**mininny** 08:49
I think this is something we can look at in another test as well! We could somehow disable blob gossiping in EL, and see how the network uses gossipsub to get blobs.

**cskiraly** 08:51
Btw, that's the actual case that will happen with private blob feeds. 

Our prevouls asumption was that who has a private feed also has the capacity to push the data, but they can also pre-distribute the data similar to the public mempool, if they want to do it.

**manunlp** 09:18
Proposal to reduce networking load between BN and VC:
[ethereum/beacon-APIs#519](https://github.com/ethereum/beacon-APIs/issues/519)

**tersec** 09:21
as a brief glance
> 
>     Mitigation: Node operators could enforce "sticky" sessions or avoid connecting multiple beacon nodes to the same validator client.

would look like a near-dealbreaker to me on its own

**tersec** 09:21
(disclaimer, haven't read anything except the description, maybe it's not that bad)

**barnabasbusa** 09:23
what’s the reasoning to have a need to reduce the bandwidth? I thought the general agreement is that vc and bn should be pretty closely coupled, 99% of the time ran on the same node

**manunlp** 09:24
> 99% of the time ran on the same node
I don't know where does this figure come from, but for sure I some some big node operators (4-5% of the newtork) where it is not the case.

**tersec** 09:27
also just as a random comment, <#710831784991916072> is where these are usually discussed, so people there might have views on this too

**barnabasbusa** 09:27
That was my expectation lol

**tersec** 09:27
it doesn't have to be completely local, it can just be on a sufficiently fast network

**manunlp** 09:27
We can discuss it in the GH issue directly as well

**tersec** 09:28
also "Proposal 1: Modify Existing Endpoints" is .. no, just no

**tersec** 09:28
it's in the part copy/pasted

**manunlp** 09:29
Changed into: Proposal 1: Modify the BN behaviour of existing endpoints

**manunlp** 09:30
The endpoint itself does not change. Just the beacon node stops filling the proofs and blobs fields. (As it already does if blinded currently)

**tersec** 09:30
blinded already has this statefulness problem, it's kind of nasty actually

**tersec** 09:31
for the VC -> (multi-BN) each of the BNs having potentially multiple ELs

**tersec** 09:31
please don't spread it further

**barnabasbusa** 09:31
with maxeb this is really not gonna be an issue tho right?

**barnabasbusa** 09:31
if your bandwidth usage is high bc you run many validators, you can just consolidate

**mininny** 09:58
Hi team, here's this week's Sunnyside testing report: https://testinprod.notion.site/Sunnyside-Devnet-Updates-04-01-1c78fc57f5468066ad6cccecc5b79ba5?pvs=4
We focused on testing each clients individually to identify where the blob throughput bottleneck lies and see if there are any differences in client implementation. I'll briefly share this in the breakout call later, and follow up with each client teams regarding specific details as well. 
As always, we'd greatly appreciate it if you could take a look and provide any feedback or questions you have about the tests! 🫡

**mariusvanderwijden** 10:02
These already look pretty scary imo, with getBlobs we can only go to 20 blobs before the network becomes unstable? The whole system should work stableish without getBlobs at all

**manunlp** 10:11
For information Prysm does not implement getBlob at all for peerdas: it does not use `getBlobV1`, and, at the moment, I never saw `getBlobV2` working (even with the specially modified geth version which does the blob proof -> cells proofs computation).

**manunlp** 10:11
So, I think we can say the `25 blobs/block` limit is without `getBlobVx`at all.

**fradamt** 10:13
Nice! Imo it's a lot more important to be able to handle that level throughput without getBlobs, than how much more we can push things depending on how willing we are to rely on getBlobs

**agnxsh** 10:13
same for nimbus, we recently tested peerdas with 24 blobs as a supernode fullnode mix, is that correct <@288990561279541248>?

**mininny** 10:15
Yes our recent test with nimbus' peerdas implementation was handling around 24 blobs as well

**mininny** 10:16
I will try check this with other CLs as well to test peerdas impl without getBlobs attached

**barnabasbusa** 10:17
https://github.com/NethermindEth/nethermind/pull/8417 <@288990561279541248> we should have a working nethermind image (`ethpandaops/nethermind:feature-peerdas`) also with genBlobsv2

**barnabasbusa** 10:17
wonder if there would be any significant diff with another EL

**mininny** 10:18
Is there any CL implementation which properly uses getBlobsV2 yet? maybe lighthouse?

**mininny** 10:18
I was also planning to test with other EL's getBlobsV1 just to see how different EL implementation work in regards to blobpool management

**barnabasbusa** 10:19
`ethpandaops/lighthouse:peerdas-devnet-6-089338d` maybe? <@466006586477772831>

**barnabasbusa** 10:19
Im gonna test quickly some kt run to validate

**parithosh** 10:21
Yeah can we move some of the getBlobV2 tests to kurtosis first, make sure things are working (metrics/p2p/etc) - and then scale up with sunnyside labs devnet tests?

**barnabasbusa** 10:22
yes, I agree

**parithosh** 10:22
otherwise it feels like we're jumping the gun a bit

**barnabasbusa** 10:22
not sure if we have decent metrics for getblobs v2 already tho

**barnabasbusa** 10:22
<@564345498471759890> have you got some time to take a look at those metrics by any chance?

**sibkatya** 10:25
not yet. A little bit lost, was trying to dive into backfill process

**barnabasbusa** 10:36
```
01 Apr 10:35:59 | Error when handling Id:1, engine_getPayloadV5(["0x409c89ce83a977eb"]) | {
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Source array was not long enough. Check the source index, length, and the array's lower bounds. (Parameter 'sourceArray')",
    "data": "System.ArgumentException: Source array was not long enough. Check the source index, length, and the array's lower bounds. (Parameter 'sourceArray')\n   at System.Array.CopyImpl(Array sourceArray, Int32 sourceIndex, Array destinationArray, Int32 destinationIndex, Int32 length, Boolean reliable)\n   at Nethermind.Merge.Plugin.Data.BlobsBundleV2..ctor(Block block) in /src/Nethermind/Nethermind.Merge.Plugin/Data/BlobsBundleV2.cs:line 48\n   at Nethermind.Merge.Plugin.Handlers.GetPayloadV5Handler.GetPayloadResultFromBlock(IBlockProductionContext context) in /src/Nethermind/Nethermind.Merge.Plugin/Handlers/GetPayloadV5Handler.cs:line 27\n   at Nethermind.Merge.Plugin.Handlers.GetPayloadHandlerBase`1.HandleAsync(Byte[] payloadId) in /src/Nethermind/Nethermind.Merge.Plugin/Handlers/GetPayloadHandlerBase.cs:line 38\n   at Nethermind.Merge.Plugin.EngineRpcModule.engine_getPayloadV5(Byte[] payloadId) in /src/Nethermind/Nethermind.Merge.Plugin/EngineRpcModule.Osaka.cs:line 18\n   at Nethermind.JsonRpc.JsonRpcService.ExecuteAsync(JsonRpcRequest request, String methodName, ResolvedMethodInfo method, JsonRpcContext context) in /src/Nethermind/Nethermind.JsonRpc/JsonRpcService.cs:line 185"
  },
  "id": 1
}
```

**barnabasbusa** 10:36
doesn't seem to be working just yet

**barnabasbusa** 10:36
tested config: 
```yaml
participants:
  - el_type: nethermind
    el_image: ethpandaops/nethermind:feature-peerdas
    cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:peerdas-devnet-6
    supernode: true
    count: 2
  - el_type: nethermind
    el_image: ethpandaops/nethermind:feature-peerdas
    cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:peerdas-devnet-6
    supernode: false
    count: 1
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  max_blobs_per_block_electra: 32
  target_blobs_per_block_electra: 24
  max_blobs_per_block_fulu: 64
  target_blobs_per_block_fulu: 48
additional_services:
  - dora
  - spamoor_blob
  - prometheus_grafana
dora_params:
  image: ethpandaops/dora:fulu-support
spamoor_blob_params:
  throughput: 16
snooper_enabled: true
```

**barnabasbusa** 10:39
cl side error:
```
Apr 01 10:38:47.061 ERROR Error whilst producing block                  error: "Some endpoints failed, num_failed: 2 http://172.16.0.15:4000/ => RequestFailed(Recoverable(\"Error from beacon node when producing block: Recoverable(\\\"Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 400, message: \\\\\\\"BAD_REQUEST: failed to fetch a block: GetPayloadFailed(EngineError(Api { error: ServerMessage { code: -32602, message: \\\\\\\\\\\\\\\"Source array was not long enough. Check the source index, length, and the array's lower bounds. (Parameter 'sourceArray')\\\\\\\\\\\\\\\" } }))\\\\\\\", stacktraces: [] })\\\")\")), http://172.16.0.15:4000/ => RequestFailed(Recoverable(\"Error from beacon node when producing block: Recoverable(\\\"Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 400, message: \\\\\\\"BAD_REQUEST: failed to fetch a block: GetPayloadFailed(EngineError(Api { error: ServerMessage { code: -32602, message: \\\\\\\\\\\\\\\"Source array was not long enough. Check the source index, length, and the array's lower bounds. (Parameter 'sourceArray')\\\\\\\\\\\\\\\" } }))\\\\\\\", stacktraces: [] })\\\")\"))", block_slot: Slot(80), info: "block v3 proposal failed, this error may or may not result in a missed block" 
```

**parithosh** 10:39
cc <@277500722655002624> 😄

**barnabasbusa** 10:39
cc: <@491624610215886849> <@466006586477772831>

**parithosh** 10:39
geth has a new branch too? <@360491619402776577>

**barnabasbusa** 10:39
not quite sure if its CL or EL side issue

**mariusvanderwijden** 10:40
Probably a geth issue

**barnabasbusa** 10:40
its nethermind 😂

**barnabasbusa** 10:40
so highly doubt its a geth issue

**barnabasbusa** 10:40
unless you know something I don't

**__flcl** 10:42
cl side error:

**jimmygchen** 11:09
yeah this image is the latest, i think incoporates the latest spec changes - although we haven't tested with any EL yet

**corcoranwill** 13:17
**PeerDAS Breakout Room in 45 min:**
- [Agenda](https://github.com/ethereum/pm/issues/1415)
- [Zoom link](https://ethereumfoundation.zoom.us/j/89262256299?pwd=hAYw0AjbgMYbqPUK1VPC6fqyWiS6jx.1)

**hangleang.eth** 13:31
I'm not able to join today call, but here is some briefly updates on Grandine side:
- completed `cell_proofs` integration based on spec with the `compute_cells` methods just implemented by the team
- refactored on reconstruction and block acceptance flow to reconstruct after block accepted
- add `withhold-data-columns-publishing` flag

**fradamt** 14:06
where is everyone? <:crazycry:932693133546889216>

**skylenet** 14:06
https://discord.com/channels/595666850260713488/1252403418941624532/1356618589196779540

**corcoranwill** 14:06
https://discord.com/channels/595666850260713488/1252403418941624532/1356618589196779540

**corcoranwill** 14:07
https://ethereumfoundation.zoom.us/j/89262256299?pwd=hAYw0AjbgMYbqPUK1VPC6fqyWiS6jx.1

**barnabasbusa** 14:07
anyone from lh? <@&595683849225240704>

**skylenet** 14:10
It's probably late into the night for them

**dapplion** 15:03
I joined

**nflaig** 17:27
validator custody api registration

**corcoranwill** 18:31
https://youtu.be/RdzhIoZprl0?feature=shared

**corcoranwill** 18:31
Call 23 Video and [Notes]( https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0)

**corcoranwill** 18:32
(TIL: if you share screen, the zoom does not change to the view of the active speaker - just stays on the shared screen 🙃 )

**dmitriishmatko** 20:51
The quesiton regarding validator custody spec. Is it intentional that if I have say 2 compound validators with 48 ETH each, I will get requirement 3?
https://github.com/ethereum/consensus-specs/blame/dev/specs/fulu/validator.md#L121-L122

**dmitriishmatko** 20:52
from my point of view, it should be something like
```
count = sum(state.validators[index].effective_balance // BALANCE_PER_ADDITIONAL_CUSTODY_GROUP for index in validator_indices)
```

**dmitriishmatko** 20:58
sorry I'm not very familar with electra spec. With 48 eth will I propose 1.5x more often than with 32 eth?

**dmitriishmatko** 20:58
if yes, spec is good, sorry for question, just not understand it

**barnabasbusa** 21:13
yes the higher your effective balance the higher chance you will have to propose a block

**barnabasbusa** 21:14
probability is your validators effective balance / total effective balance

**dmitriishmatko** 21:14
yeah, the question was if it scales gradually or only by 32ETH increments

**barnabasbusa** 21:15
effective balance goes up by 1ETH at a time

**ralexstokes** 21:15
p sure it adds one more custody group for each additional 32 ETH you have staking

**ralexstokes** 21:15
which is the intent

**barnabasbusa** 21:15
yeah the custody group should be one at each 32eth

**dmitriishmatko** 21:16
clear, thank you. I'm happy with the spec now 😀

**dmitriishmatko** 21:16
just missed some electra specs here

**barnabasbusa** 21:16
so 8*32 to reach the minimum of 8 custody groups


### 2025-04-02

**skylenet** 08:08
What was the reasoning again of having tx type 3v1 , instead of type 4?

**jimmygchen** 13:01
Just catching up on this. A big part of this is likely due to the computation bottleneck in the existing version where CL has to compute proofs for all blobs after getBlobs. <@288990561279541248> ‘s report shows from 20 blobs, the computation time frequently hit 4s+ and then 10+s on higher blob counts. I suspect that we might see better results _without_ getBlobs with this version, if bandwidth isn’t tightly constrained - with this version every node on the network spend excessive CPU cycles on proof computation on every block

**jimmygchen** 13:02
Keen to see results once we offload computation from beacon nodes

**jimmygchen** 13:03
Oh I was trying to reply to this message^

**cskiraly** 13:06
I agree, the offloading is a big deal here. The networking stack itself is (can be) IMHO very efficient if proof computation is not on the critical path.

**closer__** 14:28
Reth Qs 🧵


### 2025-04-03

**pawandhananjay** 02:58
i'm curious of the specific concern here. Are you saying that 20 blobs is way too small of a number for the network to degrade without getBlobs or that we shouldn't be taking getBlobs into consideration when setting the blob counts

**jimmygchen** 03:45
Thanks Mininny! This is great. I think this provides enough info about how our current impl works without offloading proof computation from the nodes - we can't scale more than 20 blobs due to proof computation bottlenecks in the nodes. 

I'm interested in validating a few things (once we have the devnet-6 implementations)  if possible in the next test
- A network without distributed blob publishing should work just fine, if *all* proposers are not constrained by bandwidth. This should confirm <@360491619402776577>'s statement about `the whole system should work stableish without getBlobs at all`. (I don't think it's possible to not rely on `getBlobs` on high blob counts, if *any* of the block builders are bandwidth constrained)
- As long as *some* nodes in the network is able to fetch 100% of blobs from the EL, then the network should be resilient regardless of the proposer bandwidth, due to distributed publishing. To validate this we need a small number of nodes (maybe 5-10%?) in the network with unconstrained bandwidth. 

I think we should also make sure all nodes that use EL fetch blobs to comput columns should publish the data columns (on topic they're subscribed to) - otherwise it stops the message propagation in the network. This hasn't been implemented for full nodes in LH, we're going to work on it now.

**jimmygchen** 03:53
> we shouldn't be taking getBlobs into consideration when setting the blob counts
I agree with this, before we go for a high blob count, we need both:
- Network to be stable without `getBlobs` at all.  (the block builder should be able to include private blob txs as long as they have enough bandwidth to publish them out by themself, either via multiple BNs or a higher mesh peerconfig)
- Distributed blob publishing to be effective - **both** for making local block building feasible AND the overall health of the network (improving propagation and eliminating single point of failure, e.g. the proposer has enough bandwidth but did not have good peer distribution across all column subnets at the time of publishing, or its mesh peers happen to be slow with downloading for whatever reason)

**mininny** 03:57
Regarding bandwidth restriction, all the nodes should have upper limit 8Gbps and are located in single cloud provider. There's no inherent bandwidth restriction so this would be okay, right? I could also have all the nodes located in a single region as well to maximize bandwidth if that would improve things

**jimmygchen** 04:00
Yep I think this is fine for the 1st test. Latency from different regions is fine and we should be resilient to that.

**fradamt** 05:28
Right, once the cell proof computation stops being the bottleneck, we should then distinguish failures due to the proposer’s bandwidth vs overall network failures. I would very much expect that, with an unconstrained builder, the network can handle a lot more than  20 blobs

**fradamt** 05:30
To confirm, what you guys have right now for distributed blob publishing is that supernodes will publish the columns in random batches of 32, or am I misremembering?

What do other clients do here btw?

**jimmygchen** 05:33
yes thats right, random batches of 32, with 200ms in between publishng each batch by deafult - both batch size and interval are configurable via CLI.
From what observed earlier on devnets, supernodes usually end up only publishing some columns in the 1st batch and sometimes very few columns in the 2nd batch, and usually don't end up publishing any thing in the last two because it had already received those columns from gossip.

**jimmygchen** 05:37
Btw the default batch size and intervals were not carefully calculated  - it was a quick guess and  something we wanted to tweak over time,.

**fradamt** 05:40
I think it makes sense to have at least some delay, for the batching to be meaningful. Would be curious to see how this performs versus publishing each column to one peer at a time (the batches being nth copies: first copies, delay, second copies etc…)

**jimmygchen** 05:57
Is this with the gossip batch publishing proposal? Current gossip doesn't support this yet and I'm not sure if anyone is implementing it right now.

From what I remember, we don't send copies out sequentially to peers, because sending is bidirectional and if the 1st peers don't consume it, then it blocks the subsequent copies from being sent to other peers.

Changing gossip at the libp2p spec level seems to be a slow and difficult process from what I can see, it would be a lot easier to allow for customisation on broadcast strategies off libp2p spec - that way we could easily try out different strategies (https://github.com/libp2p/specs/pull/664), e.g.
- *if* the node is publishing block with private blob txs (distributed publishing not viable), quickest way may be going with a strategy similar to flood publishing, assuming the node has high bandwidth
- *if * distributed blob publishing is effective and we can rely on it, then using the current gossip V2 proposal may be suitable to save us bandwidth (we trade latency for less bandwidth). 

What we're currently doing is an alternative approach at the client level - each node sends smaller batches, but to the same number of peers (~5-8 copies) - i'm hoping this could be ~~as effective~~ somewhat effective in terms of propagation if there enough peers doing publishing.

**dmitriishmatko** 09:07
Teku. we don't have batch publishing, just publish the old way all reconstructed DataColumnSidecars

**dmitriishmatko** 09:08
Guys how do you test distributed cell proof computation? 
Do we have special Geth branch? Is there special blob tx generator branch? Could you share your args-file please!

**hangleang.eth** 09:11
Nethermind now has a branch for cell proofs https://discord.com/channels/595666850260713488/1356578605957775361

**dmitriishmatko** 09:14
just default nethermind or I need a branch? Cannot find docker image name in link

**hangleang.eth** 09:18
here is the kurtosis config: https://discord.com/channels/595666850260713488/1252403418941624532/1356578046663983134

**__flcl** 09:19
+ you can also enable spammor to send new proofs:
https://discord.com/channels/595666850260713488/1356578605957775361/1356746721711095878

**barnabasbusa** 09:20
or just naviagte to the page for devnet 6: https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6#Kurtosis-Interop-Conifg-Pre-devnet-testing

**__flcl** 11:09
Some raw txs + broken ones
[attachment: txs.zip]

**ralexstokes** 20:53
FYI <@106441459183423488> <@857052906495017000>

**cskiraly** 20:59
<@466006586477772831> , why did you say "all" and "any" here? If a block builder does not have the bandwidth, his block will not reach enough custody to get attestations, hence it will be reorged. What am I missing?

**marcopolo__** 21:01
> From what I remember, we don't send copies out sequentially to peers, because sending is bidirectional and if the 1st peers don't consume it, then it blocks the subsequent copies from being sent to other peers.

I don't think this is true, but I'm not sure I understand this sentence. In go-libp2p-pubsub you send a message to each peer in your mesh, but a slow peer doesn't prevent you from sending a message to another peer.

**cskiraly** 21:10
Also in Nim, there is no such blocking. When a message is to be sent, the peers are selected, and a copy is immediately queud to each. These are separate (per-peer) queues, not blocking between different peers.

What batch publishing is changing is the "peers are selected, and a copy is immediately queued to each" part. In batch publising we are not handling messages one-by-one, queuing many copies of each.
We are handling a batch of messages. And since we know there are multiple messages, we can alter the schedule. First we select one peer for each message, and queue those on per-peer queues. Of course the peer is selected from the respective message's topic neghborhood.
Then we select another peer for each message (from its respective topic neighborhood), and queue those, etc.

**marcopolo__** 21:20
All else being equal, it's likely better to publish D/4=2 copies of the 128 columns across the network than it is to publish D=8 copies of 32 columns per round. This is what the batching api proposal would let you do.

**jimmygchen** 22:59
yeah that's right I'm not describing the current behaviour. I was talking about the proposed behaviour to send out copies sequentially.

**jimmygchen** 23:00
(if i understood it correctly, could be wrong though)

**jimmygchen** 23:20
Yes that's right - sorry maybe i didn't describe it clearly.
let me reword this: 
- the network should work as expected at high blob count without `getBlobs`, if **all** proposer nodes have enough bandwidth (to publish the columns out)
- if any of the block builder is bandwidth constrained, then they won't be able to publish their columns out in time, hence we need to rely on distributed publishing

I think it's basically the same thing as what you said?
But i'd like the 1st point to be validated in a testnet - because it's likely similar to the mainnet network topology - 95% of blocks are published by high bandwidth relays / builders

**jimmygchen** 23:28
Also in Nim, there is no such blocking.


### 2025-04-04

**parithosh** 08:29
afaik we have a working nethermind branch with getBlobsV2, is there one for geth too that we can test? (cc <@360491619402776577> )

**barnabasbusa** 08:30
or any other EL/CL?

**mariusvanderwijden** 08:32
Engine-getblobs-v2 on my repo (no guarantees)

**parithosh** 08:34
<@519796549279023105> perhaps? 😄

**barnabasbusa** 08:42
branch name ser?

**mariusvanderwijden** 08:43
https://github.com/MariusVanDerWijden/go-ethereum/tree/engine-getblobs-v2

**closer__** 08:43
a branch should be ready later today

**parithosh** 08:43
the `-test` branch has a newer commit, just flagging

**mariusvanderwijden** 08:44
yes but that was a test branch for <@288990561279541248>

**popef** 09:02
Is anyone interested in seeing the simulation/testing of peerdas in Ethshadow? (https://github.com/ethereum/ethshadow) Its benefit over devnets is it's more scalable (I hypothesize that it can go as high as 500-1,000 nodes), but it's less realistic of course. I'm asking to see if there is enough interest.

**parithosh** 09:07
The main limitation i see in ethshadow is the client selection, so imo it helps to use it to decide if we're doing research decisions. However peerDAS right now should really be moving into the shipping stage, where simulations shouldn't be needed anymore (or if they are, then we need to adjust our timelines for when this hits mainnet)

**popef** 09:09
that makes sense

**closer__** 10:51
Test Vectors

**sibkatya** 11:00
Is there any flag for Lighthouse to withhold columns? For reconstruction simulation in Kurtosis. And the latest lighthouse image on ethpandaops

**parithosh** 11:04
https://discord.com/channels/595666850260713488/1348980574693625886/1348980641483456523

**closer__** 12:03
what did we decide with `eth_sendTransaction`? would the node automatically decide which type it is based on the number of proofs?

**barnabasbusa** 12:34
I'm testing with lh and nethermind + geth, and interesting that LH reports:
`Apr 04 12:33:30.001 WARN Not ready for Fulu                            hint: "try updating the execution endpoint", info: Execution endpoint does not support Fulu methods: Required Methods Unsupported: engine_getPayloadV5 engine_newPayloadV4` for nethermind, but doesn't report the same for geth. (pre fulu activation).

**barnabasbusa** 13:05
looks like ```
  - el_type: nethermind
    el_image: ethpandaops/nethermind:feature-peerdas
    cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:peerdas-devnet-6
``` is no longer working

**barnabasbusa** 13:05
I'll have to go back a few commits and see where it broke

**marcinds** 13:06
I just pushed a fix for osaka capabilities activation, we were enabling it together with prague ones and sending warnings

**__flcl** 13:09
Still weird lh reports them as not supported

**barnabasbusa** 13:20
<@466006586477772831> what should be the latest branch for LH ?

**barnabasbusa** 13:20
I can't seem to find peerdas-devnet-6 branch anymore

**barnabasbusa** 13:27
still the same branch? feature/peerdas? I just built an image and its still borked.

**marcinds** 13:28
<@412614104222531604> we were enabling this methods together with prague (so at least one of eips 7251, 7002 or 6110). Fixed it and now we are enabling everything based on 7594

**barnabasbusa** 13:29
`Apr 04 13:26:44.008 WARN Not ready for Fulu                            hint: "try updating the execution endpoint", info: Execution endpoint does not support Fulu methods: Required Methods Unsupported: engine_newPayloadV4`

**marcinds** 13:29
ah wait only osaka ones, engine_newPayloadV4 still depends on prague eips

**marcinds** 13:29
yes exactly

**marcinds** 13:29
let me push a fix

**barnabasbusa** 13:29
we now do prague at genesis

**barnabasbusa** 13:29
doubt that this matters

**marcinds** 13:29
hmm so that's strange

**barnabasbusa** 13:29
i can test deneb genesis and go from there

**barnabasbusa** 13:30
as that worked yesterday

**marcinds** 13:35
Lh was reporting `engine_getPayloadV5` and `engine_newPayloadV4`, I fixed `engine_getPayloadV5`  to be enabled with eip7594 and now it reports only `engine_newPayloadV4` so seems like Prague is somehow not activated. In our code it is enabled with `IsEip7251Enabled || IsEip7002Enabled || IsEip6110Enabled`

**barnabasbusa** 13:37
what if those values are 0?

**barnabasbusa** 13:37
should it become activated at genesis?

**barnabasbusa** 13:38
So starting with deneb, going through electra, then going into fulu, lh doesn't report this issue anymore

**barnabasbusa** 13:38
so def. something to do with how you handle electra genesis 😄

**barnabasbusa** 13:38
Let me also take a look how we doing actually electra genesis

**barnabasbusa** 13:39
ahhh

**barnabasbusa** 13:39
nvm

**barnabasbusa** 13:39
I messed up

**barnabasbusa** 13:41
I accidently deleted electra_fork_epoch, where this would be defaulting to high number still, so basically it tried to go through fulu before going through electra. Fixed the config locally, should work now, apologies for making noise.

**__flcl** 13:47
No problem, it forced us to improve the code a bit

**barnabasbusa** 13:48
```
ERROR[04-04|13:47:59.161]
########## BAD BLOCK #########
Block: 31 (0xd7d6d448c401abf2cf0272b55351ac5781dfa07f3d1c7a8d248e8520fceacc1e)
Error: invalid excessBlobGas: have 6160384, want 655360
Platform: geth v1.8.22-0.20250331154318-9bfbc5c0228f+dirty go1.24.2 arm64 linux
VCS: 9bfbc5c0-20250331
Chain config: &params.ChainConfig{ChainID:3151908, HomesteadBlock:0, DAOForkBlock:<nil>, DAOForkSupport:false, EIP150Block:0, EIP155Block:0, EIP158Block:0, ByzantiumBlock:0, ConstantinopleBlock:0, PetersburgBlock:0, IstanbulBlock:0, MuirGlacierBlock:<nil>, BerlinBlock:0, LondonBlock:0, ArrowGlacierBlock:<nil>, GrayGlacierBlock:<nil>, MergeNetsplitBlock:0, ShanghaiTime:(*uint64)(0x4000a22120), CancunTime:(*uint64)(0x4000a22128), PragueTime:(*uint64)(0x4000a22130), OsakaTime:(*uint64)(0x4000a22138), VerkleTime:(*uint64)(nil), TerminalTotalDifficulty:0, DepositContractAddress:0x4242424242424242424242424242424242424242, EnableVerkleAtGenesis:false, Ethash:(*params.EthashConfig)(nil), Clique:(*params.CliqueConfig)(nil), BlobScheduleConfig:(*params.BlobScheduleConfig)(0x400080a3a0)}
Receipts:
##############################
WARN [04-04|13:47:59.161] NewPayload: inserting block failed       error="invalid excessBlobGas: have 6160384, want 655360"
```

**barnabasbusa** 13:48
looks like geth isn't happy

**barnabasbusa** 13:49
<@360491619402776577>

**mariusvanderwijden** 14:02
Geth is never happy

**closer__** 15:02
okay, got a branch for y'all `rkrasiuk/peerdas`

**barnabasbusa** 15:05
Geth is never happy


### 2025-04-05

**jimmygchen** 02:43
oh it's just `unstable`

**jimmygchen** 02:44
is there a `newPayloadV5`? not seeing it in here: https://github.com/ethereum/execution-apis/pull/630/files

**jimmygchen** 02:45
ah nvm i misunderstood your question, no `newPayloadV5`

**mininny** 08:35
A quick update on the tests we've ran:

To see the impact on getBlobs on the status quo, we ran pectra devnet with 50 lighthouse-geth nodes but with `getBlobsV1` function modified to always return nil. [Dashboard](http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-02T15:07:45.303Z&to=2025-04-03T00:02:36.477Z&timezone=utc&var-network=pectra-devnet-ssl-lighthouse-1&var-consensus=$__all&var-execution=$__all&refresh=1m) 
We observed the network handling 50 blobs/block without any trouble, so even without getBlobsV1, blob gossiping/inclusion works in optimal, high bandwidth conditions

For peerdas, it seems to handle about same amount of blobs with or without getBlobs, at about 35 blobs/block:
- [with getBlobs](http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-02T04:02:05.411Z&to=2025-04-02T10:12:08.199Z&timezone=utc&var-network=peerdas-devnet-ssl-lighthouse-3&var-consensus=$__all&var-execution=$__all&refresh=1m)
- [without getBlobs](http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-03T04:44:53.099Z&to=2025-04-03T11:03:39.165Z&timezone=utc&var-network=peerdas-devnet-ssl-lighthouse-4&var-consensus=$__all&var-execution=$__all&refresh=1m)
So, I'd assume that this `35 blobs/block` would be the computation bottleneck for blobs in peerdas, and getBlobs wasn't a bottleneck in this case as well and CL gossip works as expected. 
But with getBlobs, we noticed that there are more `column processing failures` and higher `gossip verification runtime` in lighthouse. Could the higher blob hit rate from EL cause more column processings and gossip across CLs, even when each of the clients have those blobs from EL? 

In contrast, we did see lower `beacon_block_delay_attestable_slot_start` with getBlobs than without getBlobs, so it seems getBlobs is effective in quickly fetching the blobs for attestation


### 2025-04-07

**barnabasbusa** 08:48
are there any other CLs that are ready with devnet 6 specs?

**sibkatya** 09:19
<@412614104222531604> could you please add scrape interval 12s into the devnet-6 config? 🙏

**barnabasbusa** 09:21
done.

**barnabasbusa** 09:21
you mean devnet 5?

**sibkatya** 09:22
no, devnet-6, for future

**barnabasbusa** 09:22
no reason not to have it for devnet 5 too, so I just changed it on devnet 5. Will be using the same values for devnet 6 too.

**sibkatya** 09:23
It supposed to be 12s already for devnet-5 😄  Ok

**barnabasbusa** 09:23
it was set to 30s

**barnabasbusa** 10:01
LH - Nethermind:
```
Apr 07 10:01:12.469 ERROR Data column for publication is gossip-invalid  column_index: 1, slot: 39, error: InvalidKzgProof(KzgVerificationFailed)
```

**barnabasbusa** 11:29
looks like the only non active client is now grandine on peerdas-devnet-5. <@498331483732312075>

**barnabasbusa** 11:29
would you have any new images that I could roll out?

**hangleang.eth** 11:41
nope, I only have a branch for devnet-6 (not backward compatible, lol): https://github.com/hangleang/grandine/tree/peerdas-devnet-6

**hangleang.eth** 11:43
it got stuck for a while, could you give it a checkpoint sync? (not confidence that the back sync work)

**sibkatya** 12:03
Any ideas on `getBlobsV2` metrics? For example, it can be a counter monitoring the number of requests. What are devs/devops needs?

**hangleang.eth** 13:03
Geth - engine_getBlobsV2

**barnabasbusa** 14:43
If anyone (cc <@531934490826768418> )  would have missed it, spamoor now supports v1 wrapper blobs post fulu, and will default to using it 100% of the time.  (on kurtosis)

if you need to send v0 post fulu, you can still use:
```yaml
spamoor_blob_params:
  spamoor_extra_args:
    - --blob-v1-percent=50
```

**corcoranwill** 14:56
Hi All:  [Here](https://github.com/ethereum/pm/issues/1425) is the updated agenda issue for tomorrows call.  Please comment on the issue if you have any items you would like to have included.

**corcoranwill** 14:58
(programming note: the call is at 6am for me, so if you flag something for the agenda post-9pm UTC today, I prob won't see it, so please make sure to mention it on the call)

**corcoranwill** 15:00
Also, I went back in time and updated the [PeerDAS-PM.md](https://github.com/ethereum/pm/blob/master/Breakout-Room-Meetings/PeerDAS/PeerDAS-pm.md) to reflect all of the meeting and all devenet specs.  Moving forward, I plan to keep this up to date.

**fradamt** 15:09
Speaking of the call's time, would it maybe make sense to bring it back to 2 pm CET on both weeks, given that there's much wider participation right now?

**parithosh** 15:11
Wasn't the issue that it interferes with FOCIL breakout? and it's hard for the aussie devs to join in

**fradamt** 15:23
At this stage of PeerDAS development, I don't think we should decide based on the FOCIL breakout. If it makes sense for the PeerDAS breakout to be at that time, the FOCIL breakout can be moved, or happen in parallel and some people will have to choose what to attend. As for aussie devs, that's fair but also the case for any other important protocol call, and we have all at them at eth o'clock anyway. I think it was an argument that made more sense up until a few weeks ago when there was much more limited participation to the breakout

**ralexstokes** 16:10
strong +1 to what fradamt is saying

**ralexstokes** 16:11
could move FOCIL breakout to friday eth o'clock

**ralexstokes** 16:12
we do have a lot of cultural inertia around 2pm UTC, which i know is not great for APAC timezones, but i expect it will be better for PeerDAS R&D in the long run

**corcoranwill** 16:44
Sounds great to me.  I will add this as a discussion topic on tomorrow's 10am UTC call and give people an opportunity to advocate for a different outcome.

**derekg.base** 16:50
Might be an obvious metric, but I'd be interested to see how frequently `getBlobsV2`  retrieves all blobs requested.


### 2025-04-08

**hangleang.eth** 03:44
Reth - engine_newPayload (max blobs/tx)

**jimmygchen** 08:06
<@412614104222531604> I noticed `lighthouse-geth-1` is down on devnet-5 again - we have fixed the issue. However we've merged the offload proof computation changes into our main branch, so we'll probably be focusing on devnet-6 from now on. 

Do we want to keep devnet-5 running for longer?

**barnabasbusa** 08:08
Im happy to yeet devnet 5, but would wanna spin up devnet 6 in the meantime

**barnabasbusa** 08:08
do we have 3/3 EL/CLs ready with devnet 6 spec?

**barnabasbusa** 08:08
So far nethermind/reth/geth (wip) and lh/grandine seems to be ready(ish)

**barnabasbusa** 08:09
would be good to add prysm and teku on the CL side before we launch, and ideally also nimbus

**jimmygchen** 08:09
i think it should recover itself though, might just need some time, But we'll probably stop maintaining the devnet-5 branch

**barnabasbusa** 08:09
any eta on devnet 6 readiness ? <@531934490826768418> <@785811170387951616> <@425907307621122049>

**barnabasbusa** 08:10
Think thats fair

**barnabasbusa** 08:10
focus on devnet 6 imo

**dmitriishmatko** 08:12
by the next week call
distributed blobs up to the spec
validator custody up to the spec
distibuted cell proofs in the work

**manunlp** 08:13
I have the[ peerdas-devnet-6](https://github.com/prysmaticlabs/prysm/tree/peerdas-devnet-6) branch working fine with Prysm only (tested with Nethermind). However, I have some state diffs when interoping with LH at Fulu fork. (Not related to peerDAS, the issue happens even without blobs.)
Trying to understand why. (The issue is very probably on Prysm side, not LH)

**jimmygchen** 08:14
I can also look into this tmr -  i think we want this fixed before devnet-6 launch

**barnabasbusa** 08:14
enabled autobuild for this

**manunlp** 08:14
haha yeah indeed, because now Prysm and LH totally live on separate forks.

**manunlp** 08:16
There is "some" diffs in post-state 😉

```
 data -> deposit_requests_start_index -> [ "18446744073709551615" :: "0" ]
 data -> next_withdrawal_validator_index -> [ "128" :: "256" ]
 data -> latest_execution_payload_header -> block_hash -> [ "0x29d9ae1d19c75e497ccaf8b29e4afa78581247c34d7e0060089e98b7821c5ad6" :: "0x1ec9fca8e48718d99e180ca8408a8ea7eeeda1b61d63d15bebac5c256ba7fc59" ]
 data -> latest_execution_payload_header -> prev_randao -> [ "0xf7a5b2501d1ead2b27442ff2f91002cf3ea00bded574b9e98c500f025d1ffa5c" :: "0x5787c7dd8c5090fafddd78710792f5860546b8fa02fd8318ee13d4133c389da7" ]
 data -> latest_execution_payload_header -> timestamp -> [ "1744098255" :: "1744098243" ]
 data -> latest_execution_payload_header -> parent_hash -> [ "0x1ec9fca8e48718d99e180ca8408a8ea7eeeda1b61d63d15bebac5c256ba7fc59" :: "0x9b86ae955b1dff64b0df4a0335811ee3c0a9f51e0cbb1123e6627c7462fbc94c" ]
 data -> latest_execution_payload_header -> block_number -> [ "29" :: "28" ]
 data -> latest_execution_payload_header -> base_fee_per_gas -> [ "20808157" :: "23780750" ]
 data -> latest_execution_payload_header -> state_root -> [ "0x45a46addcfebea693959729cc2d87a4d9c582206469a390133cc51d6d2e4ec94" :: "0xd34e531fec3f0f92e4a1563841287ebcf2ad5e99334ab1238e8f5588db11bfff" ]
 data -> latest_block_header -> body_root -> [ "0xa36e7f7e87e9edf5241d5a8a2da609c298135b58ed4a0e5dba203f10b0cd5945" :: "0x2a864a0e29c2568a1dcb1c326fc665a3de4214dd45e8e7b6dd03d181bb376b51" ]
 data -> latest_block_header -> slot -> [ "32" :: "31" ]
 data -> latest_block_header -> state_root -> [ "0x0000000000000000000000000000000000000000000000000000000000000000" :: "0xeaae0584e0e64b6ee447c0cb5209389ce531ebecd47daffb4acd8b6bfdc42ed1" ]
 data -> latest_block_header -> proposer_index -> [ "361" :: "50" ]
```

**jimmygchen** 08:17
<@412614104222531604> how do i make spamoor go crazy, this doesnt seem to do anything 🤔 
```
spamoor_blob_params:
  image: ethpandaops/spamoor:blob-v1
  throughput: 72
```

**jimmygchen** 08:17
wrong image?

**manunlp** 08:19
This one is already suspiscious:
```
 data -> deposit_requests_start_index -> [ "18446744073709551615" :: "0" ]
```

`0` is on Prysm side.
(I did not yet added spectests for `upgrade_to_fulu`. Should do it rather sooner than later).

**barnabasbusa** 08:21
that should be it 😄

**jimmygchen** 08:21
our spec tests are also not up to date, we'll work on it too

**barnabasbusa** 08:21
but we noticed that sometimes the spammor just stops

**mininny** 08:22
If you want to have it incrementally increase the blob count like our tests, you can try https://github.com/mininny/spamoor/tree/feat/mininny/incremental-blob-count and specify the param like this `--throughput-increment-interval=600`

**hangleang.eth** 08:27
yeah, also seeing that. restarting the spamoor when it happen

**hangleang.eth** 08:29
I think we can use `max_blobs` to be higher, this will bump blobs count per tx

**mininny** 08:43
Hi all, I’m curious, do we have any data on average getBlobs hit rate on mainnet? In this [conversation](https://discord.com/channels/595666850260713488/1357997173983412386/1358692852388859956) we said that partial getBlobs response is not used in mainnet. I’m wondering how much will be that case in mainnet with many private mempools, etc

**agnxsh** 08:44
<@654267572107083777> and I have some spec clarifications for getBlobsV2, unless they are clarified in today’s breakout, we won’t be merging atm

**barnabasbusa** 08:44
got a pr?

**agnxsh** 08:45
Not yet in a working condition

**marcinds** 08:46
we have `nethermind_number_of_requested_blobs` and `nethermind_number_of_sent_blobs`

**agnxsh** 08:46
For val custody we are upto spec apart from Manu’s pr related to finalized beacon state

**__flcl** 08:46
Getting 99% of blobs is useless for CL when engine_getblobsv2 is called, is it correct?

**tersec** 08:47
yes

**tersec** 08:47
I mean, it can backfill the rest, but 99% alone is useless

**__flcl** 08:47
What if we return empty response if not every blob is found?

**tersec** 08:48
(not talking about peerdas columns etc I guess?)

**tersec** 08:48
(because then one has the erasure encoding)

**tersec** 08:48
in any case, for a CL it's ultimately all or nothing

**__flcl** 08:49
So I guess we can save some time on serialization and checks if we return nothing, wdyt?

**tersec** 08:50
well, the CL can still try to backfill, or wait for it to show up in gossip again, and it arguably helps. It's not obvious to me that returning nothing is better

**tersec** 08:51
but an empirical question, really, because getBlobs can function as one way of many to get blobs, which CLs could combine

**tersec** 08:51
when it works, it's the most efficient mechanism it has

**tersec** 08:53
it relates to my comments on https://github.com/ethereum/execution-apis/pull/630

**__flcl** 08:54
So it can be not just "all or nothing" depending on cl implementation?

**agnxsh** 08:54
I guess with v2 we can reconstruct?

**agnxsh** 08:54
And recover if we have more than half?

**agnxsh** 08:55
Because we have cell proofs?

**agnxsh** 08:55
Can somebody confirm?

**__flcl** 08:56
v2 returns blobs, not cells. And if we have no blob we have no proof

**tersec** 08:56
the erasure encoding is on columns, not blobs. I don't think the mechanism are defined (?) to incorporate part-blobs into the blobs-from-column reconstruction

**__flcl** 08:58
And we can also try to respond in binary format in SSZ encoding if some CL has time for such experiment (and sees it relevant)

**agnxsh** 09:08
i don't recall fully, but you could convert blobs -> cellproofs -> columns

**agnxsh** 09:08
something like that right <@531934490826768418>

**barnabasbusa** 09:08
prysm likes to gang up on others 😂
[attachment: Screenshot_2025-04-08_at_11.08.07.png]

**agnxsh** 09:08
this is devnet 6?

**barnabasbusa** 09:09
devnet 6 spec yes

**barnabasbusa** 09:09
its kurtosis

**agnxsh** 09:09
ok we can join later, after the dust settles

**agnxsh** 09:09
XD

**agnxsh** 09:11
it's often more complicated if the mess up is a cross client group effort

**agnxsh** 09:12
Also <@412614104222531604> pls don’t yeet devnet 5 yet

**agnxsh** 09:12
I have some more experiments to run there

**closer__** 09:16
can't make it in person, async update [here](https://github.com/ethereum/pm/issues/1425#issuecomment-2785776284). echoing <@520034910149410861>'s earlier point, very much in favor of consolidating breakout time to eth o'clock

**manunlp** 09:17
That's exactly what I say in my message 😉

**agnxsh** 09:17
sure <:crazycry:932693133546889216>

**manunlp** 09:47
<@412614104222531604> you can try with the latest commit of the branch.
[attachment: image.png]

**corcoranwill** 09:51
nethermind blob-sharing

**barnabasbusa** 09:57
building

**fradamt** 09:58
like <@654267572107083777> said, you can't do this because the erasure coding is horizontal, not vertical. Having 50% of the blobs doesn't let you reconstruct the columns.

**fradamt** 09:58
I am not sure what use you could have for a subset of the blobs in the current design. How would you get the others if you can't get them from getBlobs?

**fradamt** 10:00
Most of the utility of getBlobs in the current design is (imo) allowing local block building with limited upload bandwidth. For regular block building (when private mempools are in play) it just doesn't matter that much, the builder can push out the data fast enough

**agnxsh** 10:00
> How would you get the others if you can't get them from getBlobs?
we need to get the rest from the network in that case

**corcoranwill** 10:01
https://ethereumfoundation.zoom.us/j/89262256299?pwd=hAYw0AjbgMYbqPUK1VPC6fqyWiS6jx.1

**agnxsh** 10:01
there was a statistic by jimmy a month ago

**fradamt** 10:03
the CL gossips columns, not blobs

**agnxsh** 10:04
unfortunately i didn't follow closely but i thought v2 was there a solution to the hit rate problem in v1

**agnxsh** 10:04
in that case retry i assume

**barnabasbusa** 10:05
<@688748669268132001>

**agnxsh** 10:05
we extract the columns from the blobs you receive via getblobsv2

**fradamt** 10:06
what I meant is, if you only get partial blobs you don't have a way of getting the remaining ones from the CL

**fradamt** 10:07
so imo it would be ok for the EL to give an empty response whenever it doesn't have all blobs

**agnxsh** 10:09
IMO that's really important

**cskiraly** 10:10
I'm preparing a writeup for cell-level messaging and all it's advantages ( <@520034910149410861> we've discussed it a few times but I've never made a writeup besides in chats). In my Nim implementation for FullDAS I'm using cell-level messaging, but I'm wondering who else is experimenting with it.

**fradamt** 10:10
why?

**agnxsh** 10:10
because the getBlobs timeout is 1 whole second

**cskiraly** 10:11
yeah, never leave it for timeouts. Explicit response with reason code is always better.

**agnxsh** 10:11
so strategically it's safer to reject the partial response and resort to gossip than see what is missing and try to get that from gossip

**fradamt** 10:12
I think lighthouse just drops partial responses

**fradamt** 10:12
which is what I would expect all clients to do with the current spec

**agnxsh** 10:13
we check gossip and retry getBlobs across threads, whichever task completes first applies the block

**agnxsh** 10:13
but the cpu utilization shoots up in that case

**__flcl** 10:13
Maybe we skip peerdas and go fulldas 😹

**fradamt** 10:13
what do you mean by check gossip?

**agnxsh** 10:13
validate blob gossip

**agnxsh** 10:14
and download blobs from gossip

**fradamt** 10:14
are you talking about the EL or CL?

**agnxsh** 10:14
CL

**fradamt** 10:14
so you mean download columns?

**agnxsh** 10:14
for fusaka yes download columns

**agnxsh** 10:15
for pectra download blobs, similar idea

**cskiraly** 10:15
So one could also reactively request blobs on EL

**fradamt** 10:15
That's an EL-side thing, but on the CL the partial response is just useless

**cskiraly** 10:15
But it is important to have the right semantics on the API call. The "do you have it right now" should not be confused with the "can you get it for me".

**fradamt** 10:15
you can then decide to retry, and maybe the EL on its side has done some requesting

**agnxsh** 10:15
i agree

**fradamt** 10:16
anyway, I guess we'll just talk about it on the call shortly 😄

**agnxsh** 10:17
ok

**cskiraly** 10:17
So on the getBlobs API, there are a few possible semantics:
- give me all these or an error: useful now
- give me what you can of all these: useful only if we have cell-level messaging
- get me all these please: useful to trigger EL fetch

**agnxsh** 10:18
> give me all these or an error: useful now
big agree on this

**mininny** 10:18
Were there any discussion in keeping the blob gossiping in CL side only for getting the missing blob? For supernodes that need all blobs, leveraging as much on getBlobs then filling the gap from CL gossiping (or EL by request) could also work..?

**cskiraly** 10:18
CL-side "blob gossiping" is row topics

**cskiraly** 10:19
and we've discussed that quite a lot 🙂

**agnxsh** 10:19
could we not do getColumns 🙂

**mininny** 10:20
Ah okay, definitely don't mean to bring back old discussions!

**cskiraly** 10:20
no worries, it wasn't conclusive. We have to fit it in the upgrade rodemap wisely.

**agnxsh** 10:22
because CLs usually don't have so much time, just about 2 seconds

**cskiraly** 10:25
So for blob tranmissions, there is before the block decision was made, and there is after.
- Before happens on EL, no question
- For the after, we could
   -  do nothing
   - do "expedited EL", 
   - do CL as we did in our DAS studies.
The time available is not different. What is different is how sources are made available in the system,  and what network stack we use.

**agnxsh** 10:26
<@520034910149410861> in general i wanted to understand was there an improvement in mind when we came up with getBlobsV2 from V1?

**agnxsh** 10:26
if so what was it

**fradamt** 10:26
Given that blob gossip will anyway continue in parallel on the EL, imo it makes sense to keep it there and at most just be more aggressive about requesting the specific things that are now known to be in the block

**fradamt** 10:26
v2 is entirely about cell proofs

**fradamt** 10:27
(talking about Fusaka)

**cskiraly** 10:28
It does sound like it makes sense 🙂
Then the trigger is block arrival + getBlobs call to EL? Or just the block arrival to EL? (jsut trying to unwrap event sequence)

**cskiraly** 10:28
also, if we keep it in EL, cell level reconstruction is harder to support on rows.

**fradamt** 10:29
getBlobs seems to make sense because you might call getBlobs before even getting the block (on column sidecar)

**fradamt** 10:30
Sure, I mean in Fusaka where we just don't have this stuff

**agnxsh** 11:11
any final conclusion on whether to keep V2 and payload V5? cc <@792822129019584562>

**agnxsh** 11:11
we'll be moving accordingly

**mininny** 11:17
The meeting was running out of time but i wanted to get a quick confirmation on this [spec](https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md#distributed-blob-publishing-using-blobs-retrieved-from-local-execution-layer-client): 
- when the CL receives blob from EL, is it okay to skip verification for these blobs? The spec states that it should behave as if the imported blob is from gossip, but unlike gossip, we can skip the verification as long as we trust the EL

**agnxsh** 11:24
> is it okay to skip verification for these blobs
yes

**agnxsh** 11:24
we skip verification

**agnxsh** 11:25
because the idea is to save this cpu cost by not doing the same verification (blob) number of times

**mininny** 11:28
Awesome, wanted to confirm that this was the case in all the CLs, and also add it in the specs as well

**g11tech** 11:36
yea we treat them as verfied in lodestar as well

**mininny** 12:55
Hi all, [here's the test report](https://testinprod.notion.site/Sunnyside-Devnet-Updates-04-08-1ce8fc57f546803eb68af80d5d9842c8?pvs=4) we've been running for the past week. We have been running lighthouse only this week, and few key findings is: 
- pectra without getBlobs: `50 blobs/block`
- peerdas lighthouse/geth with getBlobs: `43 blobs/block`
- peerdas lighthouse/geth without getBlobs: `35 blobs/block`
- peerdas lighthouse/nethermind with getBlobs: `45 blobs/block`
We plan on starting from this baseline metric for CL working without getBlobs, and perform similar testing with other ELs with varying blobpool performance, as well as CLs for identifying more timing metrics of PeerDAS

**parithosh** 12:59
Is the variance wtih other ELs also quite high? e.g Besu/Reth/Erigon? Is there some reason for the ~10 blob diff between geth and nethermind?

**__flcl** 13:26
35 is without getBlobs vs 43-45 with getBlobs, so seems more like "with vs without optimisation"

**mininny** 14:12
We are planning to run besu/reth/erigon as next step, but with different blobpool performance, it could show different performance.

**mininny** 14:14
Yes, (while we can't completely eliminate other factors that might affect this) the main difference is with or without getBlobs, so getBlobs definitely helps as optimization. And since we could still achieve 35 blobs/block solely with CL gossip without getBlobs, we might consider this when we plan for mainnet blob limits

**barnabasbusa** 15:35
so looks like we have 3 EL and potentially 3 CL that is working. So I'm thinking about launching devnet 6 tomorrow mid-day CEST. Any oppositions?

**barnabasbusa** 15:37
Ideally we should also be able to shut down devnet 5 end of this week. Any oppositions ?

**marcinds** 15:38
Quick question: push GetBlobsV2 changes (returning empty array if not all blobs available) or hold on for now?

**barnabasbusa** 15:39
yes, <@277500722655002624> said he would make a pr, that should be part of devnet 6

**barnabasbusa** 15:39
thats what we discussed during the call today

**barnabasbusa** 15:39
not sure if the PR is already ready

**marcinds** 15:40
I think it is as changes proposed to https://github.com/ethereum/execution-apis/pull/630/files

**francis.li** 15:40
I'll update the PR soon

**francis.li** 15:41
Any other blockers to merge the PR today?

**francis.li** 15:42
Also wasn't able to attend the meeting today, curious if there's any notes that I could checkout?

**marcinds** 15:43
I just pushed changes to Nethermind, so from now we are returning empty array if any blob is missing (engine_getBlobsV2)

**corcoranwill** 16:23
this feels like a win 🙂

**__flcl** 16:30
Btw with no blob limit per tx (just constrained by block limit), does everybody feel safe?

**closer__** 16:43
are there notes from the call available yet? or few bullet points on what i need to change would help as well

**corcoranwill** 16:46
I will share them shortly.

**dapplion** 17:07
QUESTION: Consensus client teams, what's your implementation status of "Deprecate TTFB, RESP_TIMEOUT" https://github.com/ethereum/consensus-specs/pull/3767

In Lighthouse we are close to merging it, and I suspect it can have implications on PeerDAS as now you can have up to two concurrent requests per peer per protocol. So consider a case where you are connected to a single supernode and need to sample multiple blocks, only 2 request can happen at once so this puts additional throttling on the network as a whole.

**francis.li** 17:10
Are we ready to merge https://github.com/ethereum/execution-apis/pull/630 now? Updated with the latest change re returning empty blobs

**corcoranwill** 18:21
PeerDAS Breakout Call #24

**corcoranwill** 19:27
EL Teams: Support v0 wrapper post-osaka?

**mariusvanderwijden** 19:29
wdym with support?

**closer__** 19:36
updated reth branch with all or nothing for getBlobsV2 ✅

**ralexstokes** 20:08
AFAIK this hasn't been discussed yet on a call: https://github.com/ethereum/builder-specs/pull/117#pullrequestreview-2724183804

very curious what we think about this change


### 2025-04-09

**jimmygchen** 04:44
Nice one, thanks <@288990561279541248>. Would be useful to create PR to upstream, seeing it could be useful in testing BPO forks later as well.

**jimmygchen** 04:47
AFAIK this hasn't been discussed yet on

**mininny** 05:56
Great, I've created a PR to upstream [here](https://github.com/ethpandaops/spamoor/pull/30)

**fradamt** 07:00
Iirc there was a lot of support for having a limit

**barnabasbusa** 11:27
<@498331483732312075> ```
thread 'rayon-1' has overflowed its stack
fatal runtime error: stack overflow
```

**barnabasbusa** 11:28
```yaml
network_params:
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  max_blobs_per_block_fulu: 100
  target_blobs_per_block_fulu: 50
additional_services:
  - dora
  - spamoor_blob

spamoor_blob_params:
  throughput: 100
```

**barnabasbusa** 11:28
looks like managed to overflow with all 3 ELs and grandine

**hangleang.eth** 11:29
Yes, it’s known issue with higher blobs count. I already reported in the call yesterday, on it now, hopefully fixed by end of today

**barnabasbusa** 11:30
how many blobs can we expect to work stable with grandine?

**hangleang.eth** 11:30
It often happens with more than 30 blobs

**hangleang.eth** 11:31
it due to parallelized processing bug

**agnxsh** 11:49
we face a similar problem

**agnxsh** 11:49
with more than 30 blobs

**agnxsh** 11:49
as per reported to me by <@288990561279541248>

**hangleang.eth** 11:52
Nimbus’s stack also overflow?

**agnxsh** 11:53
most likely, it happens with the getBlobs retries

**hangleang.eth** 11:55
ohh, so different. I tried switch to sequential, no issue with overflow

**agnxsh** 11:57
but in sequential i'm not sure how many times do we _actually_ rely on the EL

**hangleang.eth** 11:57
yeah, much much slower

**agnxsh** 12:03
<@412614104222531604> https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/14356605931 `getBlobsV2` branch for nimbus-eth2, this is our temporary branch for peerdas-devnet-6, as it _still_ doesn't have validator custody feature complete.

but has payloadv5 and blobsv2 changes

**agnxsh** 12:05
should be good enough for devnet 6

**sauliusgrigaitis** 12:41
I think you can either disable parallelization now or turn it on only for less than 30 blobs or so. Such a quick fix would help enable folks to proceed with testing.

**hangleang.eth** 12:51
I think you can either disable

**barnabasbusa** 13:34
Build nimbus-eth2 docker image · ethpand...

**barnabasbusa** 15:35
🔥  peerdas-devnet-6 is live 🔥  

https://peerdas-devnet-6.ethpandaops.io

**barnabasbusa** 15:36
Fulu got activated

**barnabasbusa** 15:38
Spamming will begin shortly

**jimmygchen** 15:47
🔥  peerdas-devnet-6 is live 🔥

**francis.li** 15:56
Hey y'all, curious if there's anyway that we could test the builder integration for cell proofs in kurtosis?

**pk910** 17:41
looks like all nimbus client pairs forked off once we started spamming blobs in slot 666+  😅


### 2025-04-10

**g11tech** 09:11
what did we decide for getblobsv2 resp? all or null? cc <@360491619402776577>

**mariusvanderwijden** 09:13
either all or null

**mariusvanderwijden** 09:13
No partial responses

**g11tech** 09:16
array or null , not an array of nulls right?

**mariusvanderwijden** 09:20
yes

**mariusvanderwijden** 09:20
(at least thats what I have)

**closer__** 09:22
we have array with all or empty array

**parithosh** 09:25
don't we have an engineAPI spec that this could be defined in? so all ELs do it the same way?

**mariusvanderwijden** 09:30
It was decided in the last call, so there is no spec yet afaik

**__flcl** 09:31
Draft spec says empty array. What do you guys prefer?
1️⃣ empty array
2️⃣ null
3️⃣ error code -30404 🙈

**g11tech** 09:39
we need the PR to the PR

**g11tech** 09:39
array or null is my preference which Marius has currently coded

**parithosh** 09:40
pls vote then

**g11tech** 09:43
https://github.com/ethereum/execution-apis/pull/630/files#r2036956649

**__flcl** 12:44
What if we introduce a new field in blobSchedule settings, like this:
```
      "prague": {
         ...
      },
      "osaka": {
        "target": 9,
        "max": 12,
        "baseFeeUpdateFraction": 5007716,
        "maxPerTx": 6, // or
        "maxGasPerTx": 786432
      }
```
and start additionally declining txs above such new limit. Wdyt guys?

**fradamt** 12:56
By declining do you mean in the mempool or as a validity condition of blocks?

**__flcl** 12:56
Both

**tersec** 12:56
is this a backdoor way to get one of those EIPs which wasn't CFI'd?

**mariusvanderwijden** 12:58
I like it

**tersec** 12:59
is there much reason to include this in a part which is meant to facilitate scaling?

**tersec** 13:00
the putative urgency of BPOs is that they enable scaling, and people just can't wait `n` months. But it doesn't seem like a much an issue here either way

**jtraglia** 13:11
I like the idea too 👍

**__flcl** 13:51
It may help to postpone pressure on tx pool until it is scaled enough

**__flcl** 13:53
Or we can try to scale it and don't involve additional limits 😄 as we have time ig

**fradamt** 14:52
There's no such EIP at this point right? So no change to get it included unless there's an argument later that it's a security problem for the mempool?

**__flcl** 14:56
No such or similar one I know about, I can try it to craft quickly

**derekg.base** 15:05
Is `engine_getBlobsV2` expected to be mandatory in Osaka? As compared to `engine_getBlobsV1` which is currently optional, but has a [PR for non-optional](https://github.com/ethereum/execution-apis/pull/628)

**fradamt** 15:11
Imo it should be mandatory, because it would be the way to do local block building at high blob counts

**fradamt** 15:14
In principle it would of course be ok if only a high percentage of the network supported it, because they would then also re-propagate it, but I don't see why wouldn't make it mandatory, it's just better if everyone supports it

**__flcl** 15:22
Adding an EIP

**__flcl** 15:38
And here is a draft https://github.com/ethereum/EIPs/pull/9621

**__flcl** 15:44
But if you guys think it's better to include it as a part of peerdas I'm all for that, less eips - less activation bugs. Or even a part of BPO forks [EIP](https://eips.ethereum.org/EIPS/eip-7892) ?

**francis.li** 16:04
Updated the PR based on discussion, now return `null` if there's blob missing: https://github.com/ethereum/execution-apis/pull/630

**fradamt** 16:10
Personally I'd include it as part of PeerDAS, but no strong opinion

**__flcl** 16:19
Because it sounds like peerdas requirement, OK, updating the existing eip

**derekg.base** 16:51
Created a PR for this to see if there's interest in codifying it https://github.com/ethereum/consensus-specs/pull/4262

**__flcl** 18:25
Blob count per tx limits as an update of peerdas EIP: https://github.com/ethereum/EIPs/pull/9623


### 2025-04-11

**mininny** 04:19
Hello <@498331483732312075>, i'm working on spinning up devnet-6 and I reset a few grandine nodes to sync from genesis. I've been getting this error: `[2025-04-11T01:34:06.107+00:00] [ERROR] [eth2_libp2p::rpc::self_limiter] [peers: 35/100] Self rate limiting error for a batch that will never fit. Sending request anyway. Check configuration parameters., service: libp2p_rpc, service: libp2p, protocol: blob_sidecars_by_range`. It seems to be the same configuration issue from [lighthouse](https://discord.com/channels/595666850260713488/1351554405891051561/1353706089526329354) since it probably uses the same module, but I couldn't find `--disable-self-limiter` and `--disable-inbound-rate-limiter` flags from grandine. How could I resolved this to sync nodes from genesis?

**hangleang.eth** 04:33
Yes, Grandine share the module (eth2_libp2p) with LH.

May I know what is the max blobs per block in this network?

**mininny** 04:34
It's set up 72, but I haven't sent any blob txs into the network yet, which seems kind of weird too. I can give you the grafana / node access if you'd like

**hangleang.eth** 04:37
same as LH, we restrict to 896 per 10s

**hangleang.eth** 04:37
Yes, that would be helpful

**mininny** 04:53
Grandine rate limit

**jimmygchen** 05:02
<@564345498471759890> do we have column gossip verification metric for lodestar, nimbus and teku? I think it would be useful to capture these, as the gossip verification time would impact data column propagation, because clients verify the messages before forwarding to its peers. 

I think this *may* become a bottleneck at higher blob count, and would be worth optimising for. Lighthouse takes around 10-50ms with the current blob count on devnet-6, but I'm seeing 250-500ms+ on high blob count locally (max 64) - 
this means each hop could be delayed quite a bit, and it adds up as the hop count increases. We may need to rely on distributed publishing more or find some other ways to reduce the number of hops. (cc <@520034910149410861> @csaba <@478543974156730369> )

**jimmygchen** 06:23
@Katya do we have column gossip

**barnabasbusa** 07:10
does anyone still actively workong on devnet 5? Otherwise we could yeet it by EOD. <@785811170387951616>

**agnxsh** 07:24
Can we keep it till Monday?

**agnxsh** 07:25
I have some more debugging to do with the syncer, and devnet 5 has gone long enough to do these tests, plus full node supernode distribution is also very ideal

**barnabasbusa** 07:38
Okay then devnet 5 is expected to go down on monday end of the day

**sibkatya** 08:47
Teku also has gossip verification metric. But I've noticed that Teku's metrics are missing on the dashboard. Will tag Teku team. Nimbus - WIP, Lodestar - not yet, waiting for their refactoring.

**agnxsh** 12:25
couple of issues found on nimbus because of the race done by gossip blob validation and getBlobsV2 in applying the block first, this should be a necessary fix `getBlobsV2-339866e`

**agnxsh** 12:25
cc <@412614104222531604>

**manunlp** 14:08
<@412614104222531604> I don't see any blobs for the few lasts epochs on `peerdas-devnet-6`. Is is expected?

**manunlp** 14:08
(Same issue than with spamoor in Kurtosis?)

**barnabasbusa** 14:12
cc <@808969530608451584>

**manunlp** 14:16
seems back

**pk910** 14:17
yea, I've restarted the spammer.
It got stuck for some reason..  looking into it 🙂

**manunlp** 14:32
I don't remember what was decided about `peerdas-denvet-5`, but from my point of view it's OK to nuke it now.

**barnabasbusa** 14:36
https://discord.com/channels/595666850260713488/1252403418941624532/1360157112315023360

**manunlp** 14:48
Lol this one was not far away 😂

**jtraglia** 14:57
Hi all, I'd like to discuss how to configure blob schedules in clients for BPO forks.

**jtraglia** 16:38
I'll make another thread for the CL.

**ben_a_adams** 17:48
Yes, because uncapped tx blob counts prevent scaling

**tersec** 17:50
I thought you were proposing adding a max per-tx gas limit, nothing relating to blob counts?

**ben_a_adams** 17:50
Different EIP

**ben_a_adams** 17:51
This is just max blob count per tx

**tersec** 17:51
`"maxGasPerTx": 786432` as part of BPOs is this specific proposal here

**tersec** 17:51
from https://discord.com/channels/595666850260713488/1252403418941624532/1359871726133182514

**ben_a_adams** 17:53
maxPerTx https://github.com/ethereum/EIPs/pull/9623/files

**tersec** 17:54
ok, that's a different thing, yeah

**ben_a_adams** 17:54
EIP-7825 the tx cap was CFI'd for Fuska; but is irrelvent for peerDAS

**ben_a_adams** 17:56
But you can't optimally fill blocks if both the block has a blob cap and the tx is uncapped, as two large blob txs won't fit together causing it to be underfilled and unoptimal blob packing

**ben_a_adams** 17:59
Will have the issue in Pectra and already have it now; but Pectra at 9 blobs, two 5 blob txs will mean only 5 blobs get filled (as both would make 10 blobs, which can't fit); so are underfilled by 4 with no cap; even though the demand is there

**ben_a_adams** 18:00
Similar issue with unbounded tx gas; but bounded block gas

**ben_a_adams** 18:05
So then might reject both 5 blobs txs (1 fee); and take a 4 blob, and two 3 blob txs instead for 3 priority fees; unless the 5 blob is paying priorty fees for 9 blobs to get inclusion against the oppertunity cost

**ben_a_adams** 18:06
Wheras it would be better if the EL wasn't making these weird NP packing choices; by capping max per tx and achieving maximal fill rather than underfill; which goes against the point of scaling

**tersec** 18:07
Yeah, the general question I'd have is more, do all these other parameters benefit much from riding along on this BPO rather than being specified in a more usual way

**ben_a_adams** 18:09
Optimal MaxBlobPerTx can change based on max per block; as the block max gets bigger so can the max per tx. If you don't want to have that option and just have it capped for an entire main hard fork 🤷

**ben_a_adams** 18:10
Doesn't need to be changed; but leaves the door open for it to be changd

**ben_a_adams** 18:16
Example now; a higher paying 3 blob tx should kick out a lower paying 6 blob tx; leaving the blobs underfilled and blob demand pricing wrong (on target 3) even though demand is over target (9)
[attachment: 425368678-a9f2191e-5139-42ba-9184-f5e14dd78a7e.png]

**ben_a_adams** 18:18
Or you have 5 blobs in 1 tx that become 4 blobs in 2 txs because that pays more, even though it was possible to fit 6 in the middle; but the optimal priority fee packing is only 4; so 1 above target even though there were 15 that wanted to get in
[attachment: 425227318-34dc1eed-04f5-406a-ae40-f14092b4da0c.png]

**ben_a_adams** 18:19
Which messes with the blob fee market as it isn't properly measuring demand; due to the txs not being able to be packed together as the tx blob counts are too high


### 2025-04-14

**mininny** 03:19
Hi grandine team, I'm running devnets with the new devnet-6 branch, and I noticed that  data column sidecar verification requests sometimes surge a lot: http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-13T17:20:54.214Z&to=2025-04-13T22:44:46.740Z&timezone=utc&var-network=peerdas-devnet-ssl-15&var-consensus=$__all&var-execution=$__all&refresh=1m&editPanel=63 (from <1-2000 to 3 million)
At this time, grandine restarts due to stack overflow(https://discord.com/channels/595666850260713488/1252403418941624532/1359508533099495556), and starts to sync back up to head. It seems, while trying to sync to head and get the blobs, it sends a lot of requests data column verification/processing. Higher request while syncing seems okay, but 3 million seems too high. I attached the log for that period as well.
[attachment: message.txt]

**hangleang.eth** 04:32
Hi grandine team, I'm running devnets

**mininny** 05:45
I've also sent small changes to [prysm](https://github.com/OffchainLabs/prysm/pull/15168) and [geth](https://github.com/MariusVanDerWijden/go-ethereum/pull/64) for fixing getBlobsV2 payload naming. I think it wasn't working on the devnet-6 right now but will with this change

**barnabasbusa** 07:41
lighthouse-reth-3 bug

**barnabasbusa** 07:42
lots of nimbus missed/orphaned blocks

**barnabasbusa** 07:43
prysm-nethermind-9 bug

**barnabasbusa** 07:45
grandine-reth nodes are all offline

**corcoranwill** 13:02
https://github.com/ethereum/pm/issues/1441

**corcoranwill** 13:03
ICYMI: Feel free to DM me or comment on the issue, if there are any items you would like added.

**barnabasbusa** 13:04
<@785811170387951616> and everyone else reminder that devnet 5 is going down today EOD. Please yell if you want it up still .

**agnxsh** 13:12
Okay

**parithosh** 14:41
pls come with opinions on how you want the BPO config to look tomorrow on the call: https://github.com/ethereum/pm/issues/1441#issuecomment-2801949912

thread with options: https://discord.com/channels/595666850260713488/1360267444911865876

**jtraglia** 14:46
And: https://discord.com/channels/595666850260713488/1360292816235925605


### 2025-04-15

**mininny** 08:14
Hi Prysm team, we're running the new devent-6 specs and spamming the network with blobs. while testing, we noticed that prysm nodes had considerably larger number of `data column sidecar processing failures`(total - successes). Would there be any reason why this is happening? [Grafana](http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-14T23:25:32.013Z&to=2025-04-15T04:59:22.462Z&timezone=browser&var-network=peerdas-devnet-ssl-15&var-consensus=$__all&var-execution=$__all&var-group_by=consensus_client&refresh=1m&viewPanel=panel-65)

**corcoranwill** 13:12
**Reminder: PeerDAS Breakout Room 25 starts in 50 min**
- [Zoom Link](https://ethereumfoundation.zoom.us/j/82343923303?pwd=aGLyX8xtcVeaDni8mhQi7NNIkzwuUT.1&jst=2)
- [Agenda](https://github.com/ethereum/pm/issues/1441)

**mininny** 15:26
Following up on the PeerDAS EL metrics, i'd appreciate any feedback on the [full proposal here](https://testinprod.notion.site/Proposal-for-Unified-EL-metrics-for-PeerDAS-1d28fc57f54680f2a3cbfe408d7db4b8)
- It would be great to have execution-metrics repo like [beacon-metrics](https://github.com/ethereum/beacon-metrics/pull/14) to track metric updates
- Regarding `metric name mappings` vs `actually same metric names`, one tradeoff I see is flexibility of implementation vs being able to utilize single metric for all clients in a single query, which helps with monitoring & analysis 
- As mentioned in the call, since we are creating new metrics for PeerDAS, there is more flexibility in adding new naming that might be unaligned with existing metrics - but also it doesn't require breaking changes like existing metrics does 
- For metrics to collect, I've added new metrics that nethermind is collecting for actual getBlobs hit/miss - since many clients already have these metrics, it could be matter of renaming the metrics to standardize them.

**corcoranwill** 16:13
**PeerDAS Breakout Room #25**
- Recording: https://youtu.be/D0WRpEbqLVU?feature=shared
- [Meeting Notes](https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0#heading=h.wh43ed18k111)

**mininny** 16:42
The change for geth was merged in, so i think it'd be good to roll out latest geth commit to devnet-6 to have things run with getBlobs as well.

**barnabasbusa** 18:01
heads up peerdas testoors: https://discord.com/channels/595666850260713488/892088344438255616/1361762938427277415


### 2025-04-16

**manunlp** 08:29
Dora feature request:
Is it possible to display the peerID of each node directly in this view?
[attachment: image.png]

**mr1anders0n** 08:30
<@531934490826768418> kindly check on your dashboard

**agnxsh** 08:39
<@360491619402776577> when does this happen?
```
2025-04-16 13:40:57 WARN [04-16|08:10:57.395] Served engine_getBlobsV2                 conn=172.16.4.17:36902 reqid=105 duration="371.583µs" err="NORMAL PROOFS IN GETBLOBSV2, THIS SHOULD NEVER HAPPEN, PLEASE REPORT"
2025-04-16 13:40:57 WARN [04-16|08:10:57.399] Served engine_getBlobsV2                 conn=172.16.4.17:36904 reqid=106 duration=2.45375ms err="NORMAL PROOFS IN GETBLOBSV2, THIS SHOULD NEVER HAPPEN, PLEASE REPORT"
2025-04-16 13:40:57 WARN [04-16|08:10:57.400] Served engine_getBlobsV2                 conn=172.16.4.17:36914 reqid=107 duration=2.531833ms err="NORMAL PROOFS IN GETBLOBSV2, THIS SHOULD NEVER HAPPEN, PLEASE REPORT"
```

is it a CL thing?

**mariusvanderwijden** 08:40
No its an el thing, you can just ignore for now

**mariusvanderwijden** 08:41
I know whats wrong, but I don't have the time to fix it for now

**agnxsh** 08:41
i don't receive any BlobAndProofV2 really

**agnxsh** 08:41
it's ok it can wait

**barnabasbusa** 08:51
if you click on it it shows

**barnabasbusa** 08:51
peerid would be too wide for the view

**skylenet** 08:52
yeah, click on the "name"

**manunlp** 09:01
Yeah I know, but the "feature request" is to be able to very quickly link a peerID to its client type (Prysm, Teku, LH...).
Use case: In your logs you see an issue with a given peerID. You want to, in one view, being able to know the client type.

**skylenet** 09:03
You could search on the PeerDas column table. It has a search on top and will then highlight the boxes relevant to that node.

**skylenet** 09:04
[attachment: image.png]

**skylenet** 09:04
and then click the box to get more infos for the node.

**manunlp** 09:05
thanks

**skylenet** 09:06
Or press "Show all" there, which will expand all nodes and show infos for all of them. And then just use the CTRL/CMD + F to search.
[attachment: image.png]

**manunlp** 09:08
Yeah it is what I do currently.

**manunlp** 09:09
I thought it would be convenient to be able to achieve the same result without having to "show all".
Anyway, the peerDAS column table technique is fine, thanks!

**dmitriishmatko** 13:32
I'm a bit confused with builder-api specs:
https://github.com/ethereum/builder-specs/pull/117/files#diff-d6df126e7b992abae5046fe1eed7402ecae259a79411d7ffb2ad0cb278ef9539R31
shouldn't `proofs` size be CELLS_PER_EXT_BLOB * MAX_BLOB_COMMITMENTS_PER_BLOCK instead?
and similar here adjusted:
https://github.com/ethereum/builder-specs/pull/117/files#diff-3afa87e366c0885fbcca6ec34b4bcd2a2f4d7971e022b6ef15d8e300ed0cf989R24

**agnxsh** 13:36
yes

**agnxsh** 13:37
it's not updated yet

**agnxsh** 13:37
looks like so

**dmitriishmatko** 14:43
what's wrong with my config? getting spamoor error
```
additional_services:
  - dora
  - spamoor
  - prometheus_grafana
spamoor_params:
  spammers:
    - scenario: blobs
      config:
        throughput: 6
```

**parithosh** 15:00
..that looks fine - whats the error?

**jtraglia** 16:26
Hey <@425907307621122049>, no that's right. It should be `FIELD_ELEMENTS_PER_EXT_BLOB`. It's like this for future proofing, in case we make cells smaller.

**jtraglia** 16:37
My PR [here](https://github.com/ethereum/consensus-specs/pull/4187) provides a little rationale: "The max length would accommodate 4096 blobs where each field element were a cell."

**francis.li** 16:38
Hey <@808969530608451584> <@412614104222531604> <@199561711278227457> sorry if I missed this, how can I configure spamoor to send tx with cell proofs after fulu hard fork? Is it implemented yet?

**mininny** 16:56
You can use the blob-v1 branch, and use these parameters to control the amount of v1 wrapper tx, and fulu activation timestamp: https://github.com/ethpandaops/spamoor/blob/4a91d5c5124a69b54d31c6ad012cdfc0316d76b8/scenarios/blobs/blobs.go#L88-L89

**dmitriishmatko** 19:04
nice explanation, got it
Thank you!

**parithosh** 20:05
peerdas-devnet-5 has been deleted 😄

**pk910** 22:29
yes, it is supported, but not in the master image or latest release yet.
there is a separate image: `ethpandaops/spamoor:blob-v1`

you can launch a blob spammer that does v1 blobs only like this:
```yaml
# ...
additional_services:
  - dora
  - spamoor
spamoor_params:
  image: ethpandaops/spamoor:blob-v1
  spammers:
    - scenario: blob-combined
      config:
        throughput: 6 # 6 blob tx per block
        sidecars: 2   # up to 2 sidecars per tx
        blob_v1_percent: 100 # submit 100% of the txs as blob v1
```


### 2025-04-17

**parithosh** 09:07
Are we planning on discussing the BPO config format at ACD today? 

https://discord.com/channels/595666850260713488/1360267444911865876
https://discord.com/channels/595666850260713488/1360292816235925605

**__flcl** 10:04
Not sure whether it was discussed before, which version of blobs/commitments/proofs arrays you guys see as more convenient on CL side?
    public byte[][] Commitments { get; }
    public byte[][] Blobs { get; }
    public byte[][] Proofs { get; }
vs flat
    public byte[] Commitments { get; }
    public byte[] Blobs { get; }
    public byte[] Proofs { get; }

(speaking about BlobsBundleVx)

**agnxsh** 10:54
we have designed as flat

**agnxsh** 10:54
for now

**agnxsh** 10:54
i don't mind flat

**__flcl** 10:58
Might be even cool to have it flat in network encoding of tx and everywhere else. I guess too many changes?

**barnabasbusa** 11:15
hopefully make a decision today.

**parithosh** 11:15
client devs pls come with opinions then ❤️

**agnxsh** 11:34
you mean proofs will be cells per ext blob * blobs length size right? or even flatter?

**agnxsh** 11:34
so technically simplest type would be `KzgProof`

**ralexstokes** 13:33
there seemed to be rough agreement on a list of yaml objects, and it is on the agenda in case we need to adjust

**jtraglia** 14:38
Where does the value for [`MAX_REQUEST_DATA_COLUMN_SIDECARS`](https://github.com/ethereum/consensus-specs/blob/e13c58d59da21d12f3e5bda8af8427afab1c0c1e/configs/mainnet.yaml#L170) come from? It's `MAX_REQUEST_BLOCKS_DENEB * NUMBER_OF_COLUMNS`, right? I feel like maybe this isn't enough. Shouldn't it be `MAX_REQUEST_BLOCKS_DENEB * NUMBER_OF_COLUMNS * MAX_BLOBS_PER_BLOCK`? cc <@520034910149410861>

**agnxsh** 15:42
Wait, but why do i need Max blobs per block here?

**agnxsh** 15:43
1 block can have (Number of columns) max columns, hence (Max request blocks) will have at max (Max request blocks * number of columns)  max columns?

**agnxsh** 15:44
Nope that was a different issue my bad

**agnxsh** 15:46
Independent of blob count

**agnxsh** 15:46
Correct me if I’m wrong

**jtraglia** 15:58
So for deneb/electra, the limit is based on the number of blobs. For example:
```
MAX_REQUEST_BLOB_SIDECARS_ELECTRA = MAX_REQUEST_BLOCKS_DENEB * MAX_BLOBS_PER_BLOCK_ELECTRA
```
This allows a node to request all of the blobs for those blocks it received. With the current `MAX_REQUEST_DATA_COLUMN_SIDECARS` this is no longer the case. If you receive 128 blocks, you'll need to make several data column sidecar requests.

**jtraglia** 16:03
Oh my. Nevermind. Please disregard. Just a brain fart. The number of columns will stay the same regardless of blob count.

**agnxsh** 16:04
let's say my blob count is 6, 9, 14, 24, ...(i don't know the highest limit, i think 64 for erasure coding)
my max number of columns will be 128

**agnxsh** 16:04
no worries

**gastieres** 17:08
Hey everyone, 
Following up on the discussion of the previous days and as mention during the ACDC today, I've created a PR for BPO (Blob Parameters Only). Please let me know what you think and feel free to leave comments.
https://github.com/ethereum/consensus-specs/pull/4277

**barnabasbusa** 20:43
Heads up everyone, peerdas-devnet-6 is now not finalizing. Would be good to get it back to finalizing state in the next few hours. 

Looks like we have some block processing bugs possibly on different ELs .

**barnabasbusa** 20:43
Could client teams please take a look: https://dora.peerdas-devnet-6.ethpandaops.io/slots/filtered?f=&f.missing=2&f.orphaned=1&c=50&d=1+2+3+4+5+6+7+8+9+10+11

**mariusvanderwijden** 20:45
That doesn't really look like EL bugs to me, more like PeerDAS related stuff on the CL

**barnabasbusa** 20:46
prysm-geth-5```
time="2025-04-17 20:46:15" level=debug msg="Serving block by range request" count=64 peer=16Uiu2HAmMMG2BZ7aT2DBNQkXL4RSSq9P3k4g8L1uLqYK9R2bK21J prefix=sync startSlot=57377
time="2025-04-17 20:46:15" level=error msg="Could not reconstruct full bellatrix block batch from blinded bodies" error="received 0 payload bodies from engine_getPayloadBodiesByRangeV1 with count=43 (start=46140): engine api payload body response is invalid" prefix=sync
time="2025-04-17 20:46:15" level=debug msg="Could not handle p2p RPC" error="received 0 payload bodies from engine_getPayloadBodiesByRangeV1 with count=43 (start=46140): engine api payload body response is invalid" peer=16Uiu2HAmMMG2BZ7aT2DBNQkXL4RSSq9P3k4g8L1uLqYK9R2bK21J prefix=sync topic="/eth2/beacon_chain/req/beacon_blocks_by_range/2/ssz_snappy"
```

**barnabasbusa** 20:47
lookign at engine api payload body being invalid, I assumed that there might be something from the EL too

**mariusvanderwijden** 20:51
There's nothing we are changing there related to peerdas...

**parithosh** 20:55
looks like the CL topic of `beacon_blocks_by_range` is yielding invalid or 0 bodies?

**0xunclebill** 21:08
I'm trying to test higher blob count scenarios via spamoor

I've added this to my config, but spamoor died on me around slot 45
```
spamoor_params:
  image: ethpandaops/spamoor:blob-v1
  spammers:
    - scenario: blob-combined
      config:
        throughput: 10
        sidecars: 2
        blob_v1_percent: 100
```

right before it dies i start seeing these error warnings

```
 level=warning msg="could not load tx receipt: not found" client="172.16.0.11:8545" txhash=0xc2528e7858373711e1fc4b1812e3d8ae2ba8be91737e8e3ddef104b4892e396c
```

anyone else facing similar issues? am i doing something wrong?

**barnabasbusa** 21:17
```
16]  - Osaka:                      @1744212912
INFO [04-17|21:13:45.616]
INFO [04-17|21:13:45.616] ---------------------------------------------------------------------------------------------------------------------------------------------------------
INFO [04-17|21:13:45.616]
INFO [04-17|21:13:45.659] Loaded most recent local block           number=46570 hash=56f470..a26b09 age=4h24m21s
INFO [04-17|21:13:45.659] Loaded most recent local finalized block number=46139 hash=0170fb..c4f7f7 age=6h42m33s
INFO [04-17|21:13:45.659] Loaded last snap-sync pivot marker       number=12612
WARN [04-17|21:13:45.660] Head state missing, repairing            number=46570 hash=56f470..a26b09 snaproot=1893e6..0d5cc7
INFO [04-17|21:13:54.361] Block state missing, rewinding further   number=14052 hash=305e27..70e30d elapsed=8.700s
INFO [04-17|21:13:54.605] Disable the search for unattainable state root=1893e6..0d5cc7
INFO [04-17|21:13:54.605] Rewound to block with state              number=12612 hash=15bc45..713008
ERROR[04-17|21:13:54.733] Error in block freeze operation          err="canonical hash missing, can't freeze block 46133"
ERROR[04-17|21:14:54.730] Error in block freeze operation          err="canonical hash missing, can't freeze block 38153"
ERROR[04-17|21:15:54.730] Error in block freeze operation          err="canonical hash missing, can't freeze block 31083"
^C%
```

**barnabasbusa** 21:17
looks like geth restart looping?

**barnabasbusa** 21:17
<@808969530608451584>

**pk910** 21:22
can you share your full kt config with client images? 🙂

**0xunclebill** 21:41
was able to recreate the issue with this config

fwiw I was running with ` --image-download always`

```
participants_matrix:
  el:
    - el_type: geth
      el_image: ethpandaops/geth:marius-engine-getblobs-v2
  cl:
    - cl_type: lighthouse
      cl_image: ethpandaops/lighthouse:peerdas-devnet-6
      supernode: true
    - cl_type: lighthouse
      cl_image: ethpandaops/lighthouse:peerdas-devnet-6
      supernode: false
network_params:
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  max_blobs_per_block_fulu: 64
  target_blobs_per_block_fulu: 48
  num_validator_keys_per_node: 256
additional_services:
  - dora
  - spamoor
spamoor_params:
  image: ethpandaops/spamoor:blob-v1
  spammers:
    - scenario: blob-combined
      config:
        throughput: 10
        sidecars: 2
        blob_v1_percent: 100
```

**pk910** 23:12
thx, was able to reproduce it 🙂
the problem is that geth doesn't accept V1 blob transactions yet, but spamoor sends all transactions as v1 after fulu activation.
so all transactions are rejected as there are only geth pairs. I'm not sure why there's no error response shown.. still checking.,

You can set `blob_v1_percent: 0` to avoid this problem with geth only networks. Spamoor will send all txs as v0 then.


### 2025-04-18

**0xunclebill** 01:17
thank you! seems to be working great for `throughput: 10`, though if i increase it to something like `throughput: 32` spamoor dies again. I'm looking to target 64 blobs per block, but am struggling finding a config that will allow me to do so

**terencechain** 01:39
devnet6 stopped finalizing 11 hours ago, anyone looking into it?

**manunlp** 05:03
https://discord.com/channels/595666850260713488/1252403418941624532/1362528824025153709

**mariusvanderwijden** 07:33
Whole network down?

**agnxsh** 08:45
lol

**parithosh** 09:31
Just non finalizing

**terencechain** 14:35
Could we update prysm image to latest peer das commit if we haven't already done it 🙏🏻

**parithosh** 19:23
The last peerdas commit from peerdas-devnet-6 right? that's from ~10d ago and seems like its deployed, or is there some node you see the contra on?

**terencechain** 23:49
I think we want this commit that is 2 days ago: https://github.com/OffchainLabs/prysm/commit/30c7ee9c7bd2016c13f8db6d947bf5ce9d2e5c6b


### 2025-04-19

**barnabasbusa** 06:54
so you want to switch over to 'builder-support' branch going forward?

**barnabasbusa** 07:04
this branch doesn't seem to compile for us

**manunlp** 07:13
<@412614104222531604> can you use the `peerDAS` branch? (It contains this commit and lot of other fixes)

**barnabasbusa** 07:14
we have peerdas-devnet-6 branch too

**barnabasbusa** 07:14
should we no longer use that?

**manunlp** 07:16
`peerdas-devnet-6` branch was temporary because at this time not everything went through peer review. The "official" branch is the `peerDAS` branch.

**manunlp** 07:18
On top of that, we are slowly merging chunk by chunk everything in the "main" Prysm branch (the `develop` branch). So hopefully in a few weeks the `peerDAS` branch should be deleted. (I'll tell you when to use the `develop` branch)

**barnabasbusa** 07:36
rolling out `peerDAS-eeb3cdc`

**terencechain** 14:18
https://tenor.com/view/dune-stilgar-lisanalgaib-fremen-lisan-al-gaib-gif-13633185611076219756

**terencechain** 14:18
monitoring prysm nodes now


### 2025-04-20

**terencechain** 21:51
Syncing devnet6 has been tricky — I keep getting stuck at slot 57472. Based on the logs, the error says “no peers with required blocks are found.” Are there any reliable bootnodes we recommend? The ones Lighthouse uses would be good

**pawandhananjay** 23:36
We were struggling with sync too last i checked. a lot of clients seem to be missing some of the requested blocks/data columns in the by range responses that are present on the canonical chain. Basically the client advertises they are synced to the wall slot head + specific columns and then doesn't return all the requested columns in the byrange requests


### 2025-04-21

**parithosh** 08:39
So clients are advertising they’re synced when they aren’t?

**hangleang.eth** 09:19
I'm just catch up here, is the syncing issue related to clients implement validator custody, advertise on cgc but not yet backfill columns? is all columns + blocks not response, or partial response?

**agnxsh** 09:22
I’m still investigating

**agnxsh** 09:23
But i think only prysm had val custody and i think <@531934490826768418> mentioned backfill wasn’t ready for them

**agnxsh** 09:23
Prysm had a fair share of the mix, but vals didn’t add/minus during the entire run, so shouldn’t be an issue

**hangleang.eth** 09:24
yeah, if Prysm didn't update the cgc

**matthewkeil** 09:30
As a note, we also have val custody but we are not changing the advertised cgc yet.  We maintain two counts, target and advertised,  with advertised tied to the backfill (which we have not finished working on).  Target is just used internally for pulling what we need in a slot (or on sync).  So we are advertising the same thing as we were before we added val custody (static value like before).  That way we always can serve the columns that we say we have (even though we actually custody more than advertised because that might only be paritally in custody due to missing backfill)

**corcoranwill** 12:40
https://github.com/ethereum/pm/issues/1491

**corcoranwill** 12:42
PeerDAS Breakout Room #26 Agenda.  Please feel free to comment on the issue if you have any discussion topics you would like added to the agenda (testing, PR, or open).

**manunlp** 13:03
Currently prysm does not support backfill. Only sync from Genesis is possible (and effectively done on the devnet).

Prysm does advertise columns it effectively custodies and serves, unless new validators are added in flight (which was not the case on the Denvet)

So, speaking about validator custod, prysm is expected to behave well.

However, it is still possible Prysm has some bugs and does not serve columns correctly for some reason. Would be interesting to have some timestamp and request params to check against Prysm logs.

**terencechain** 13:22
working on this today

**sibkatya** 17:05
<@498331483732312075> Grandine's metric `beacon_data_column_sidecar_processing_requests_total` is enormously huge. It's supposed to be somewhere around 128 for supernodes
[attachment: Screenshot_2025-04-21_at_18.55.42.png]

**mininny** 17:19
Similar observings here as well: https://discord.com/channels/595666850260713488/1252403418941624532/1361178927522906194

**pawandhananjay** 18:38
So i was able to check clients which were exhibiting some faulty behaviour while serving columns for sync
Lodestar + Nimbus:
1. We conenct with the peer and Status response indicates that peer's finalized epoch is close to the wall slot head (these nodes advertise as supernodes with cgc 128)
2. We request data columns by range for some specific column that they should have given they are a supernode and they claim to be synced
3. Received empty response for range request even though multiple slots in this epoch had blobs

Maybe they have started advertising cgc before they backfilled? 

Grandine is even weirder
1. synced node and advertises 128 cgc
2. we request columns
3. Returns correct responses for a portion of slots in the epoch
4. At some specific slot, it misses a column

An example from my logs is we queried for columns 11, 44, 78 for epoch 213. The grandine node returns the 3 columns for every non skip slot from 2816 to 2830. For 2831, it returns 11 and 114, but does not return 44. I don't understand why this would happen. Is the columns not in the node's db? was it present but not sent?


### 2025-04-22

**matthewkeil** 05:54
We found a bug with how we handle the supernode flag yesterday and are working on a fix. When we implemented validator custody it overrode the supernode behavior.  He was working on it when I went to sleep, will check on progress when it's morning hours for him. Should have a fix asap

**agnxsh** 05:59
we had some backfill issues i can acknowledge that, mostly because i hadn't got enough time to test our column-syncer and there was a known bug where nimbus itself crashed while range downloading columns in case of supernodes, and later did proceed with sync, as in it advanced slots. eventually, it will be fixed but not right away, as the testing is taking time.

**parithosh** 09:03
Did someone get time to do a root cause analysis though? Which block did things start failing? What actually went wrong in that block? What follow up bugs caused us to never re-heal?

**parithosh** 09:05
Clearly there are sync and/or custody bugs. However neither of those are really root causes imo, something must have knocked the network out at a certain height.

**parithosh** 09:21
Who on Prysm should i be tagging? <@363800010518822915> (since manu is ooo right now)

**parithosh** 09:23
minor spec diff i guess, lighthouse responds to `/eth/v1/beacon/blocks/head`. Other clients deprecated `v1`, they only respond to `v2`. However each one throws a different error for `v1`, some respond with 404, some null. Would be good to deprecate together on the spec + to align on the err code post deprecation tbh.

**tersec** 09:24
Nimbus has usually been using 410 for this

**parithosh** 09:28
root cause peerdas-devnet-6

**dmitriishmatko** 09:33
I'm confused, no call in 30 minutes, right? we get back to utc midday call?

**parithosh** 09:39
Yes that's right: https://github.com/ethereum/pm/issues/1491

**parithosh** 10:25
prysm-nethermind-9 for e.g responds to `localhost:5052/eth/v2/beacon/blocks/head` with:
```
{"message":"could not reconstruct full execution payload to create signed beacon block: received 0 payload bodies from engine_getPayloadBodiesByRangeV1 with count=1 (start=46139): engine api payload body response is invalid","code":400}
```
not sure if this is to spec either

**parithosh** 10:44
Is there any API manner to get all the peerscores a node has for its peers? if so, we could actually add a visual and display when peers get disconnected (Even if we have no reason, we can derive patterns from this). IMO this would be valuable to debug peerDAS issues, even if its in the debug namespace and just we use it.

**tersec** 10:54
one issue, at least for Nimbus, is that there are at least two "peer scores", one in Nimbus-the-Ethereum-application and one in libp2p (controlled by the responses to the gossip ignore/reject/etc, but not architecturally intentionally visible)

**tersec** 10:55
the latter are semi-standardized but not architecturally part of the "CLs" as such, and the former aren't really standardized at all

**tersec** 10:59
also in general regarding
> IMO this would be valuable to debug peerDAS issues, even if its in the debug namespace and just we use it

the problem with treating the `debug` namespace this way is that https://ethereum.github.io/beacon-APIs/#/Debug/getStateV2 landed there for semi-accidental historical reasons, but it can't really be removed/hidden in a lot of cases, because it's used well outside of "debug" purposes, which means `debug` doesn't function well as a namespace one might, say, turn off or have lower compatibility threshold/guidelines on, so practically, `debug` interfaces tend to end up just as permanent and need just as much design as any others, not just slipped in because, whatever, `debug`, it's just for us PeerDAS testers

**tersec** 10:59
it might be interesting to have a truly-"debug" namespace, but right now it doesn't exist

**terencechain** 13:43
My understanding is that there’s no “known bug” at the moment. The issue arose because some nodes were running outdated commits. Prysm has since upgraded to a more feature-complete commit. Could each client share an update on their status?

The main issue appears to be nodes advertising column subnets as available but being unable to serve them, which prevents other nodes from syncing to the head of the chain

One good topic for discussion (I won’t make this one since FOCIL is happening at the same time) is whether we plan to recover devnet6 or just start devnet7 at this point

**corcoranwill** 13:46
**PeerDAS Breakout Room in 15 min:**
- Agenda: https://github.com/ethereum/pm/issues/1491

**parithosh** 13:53
https://discord.com/channels/595666850260713488/1364170931651481670/1364237336790962247

agreed, i can try bumping up the RAM limit and seeing if that helps - but i think we might be looking at a devnet-7

**barnabasbusa** 14:02
https://ethereumfoundation.zoom.us/j/82343923303?pwd=aGLyX8xtcVeaDni8mhQi7NNIkzwuUT.1

**agnxsh** 14:54
Yes, it’s a good idea. Idk how we skipped it, probably a blobsidecar spec inspiration thing? But in that case we can make this change for blobsidecars as well? If I’m not missing out on anything

**jtraglia** 15:05
We could do something similar for the response too. I think it might save a lot of bandwidth too. But not sure if it's worth the complexity.

**hangleang.eth** 15:32
that's a great idea, but I prefer new request content type, so it won't touch other parts of the spec

**jtraglia** 15:34
Could you clarify a bit? Instead of changing `DataColumnIdentifier`, make a new `DataColumnsIdentifier`?

**hangleang.eth** 15:36
could we make new request type as 
```
class DataColumnsByRootRequest(Container):
    block_root: Root
    indices: List[ColumnIndex, NUMBER_OF_COLUMNS]
```
instead of changing the `DataColumnsIdentifier` structure?

**jtraglia** 15:40
Ah I see. We don't really have request types though. We do [this](https://github.com/ethereum/consensus-specs/blob/1937aff86b41b5171a9bc3972515986f1bbbf303/specs/fulu/p2p-interface.md?plain=1#L315-L319).

**jtraglia** 15:40
```
(
  List[DataColumnIdentifier, MAX_REQUEST_DATA_COLUMN_SIDECARS]
)
```

**jtraglia** 15:42
But yes. I guess it's essentially the same thing. In your example, the request would be:
```
(
  List[DataColumnsByRootRequest, MAX_REQUEST_BLOCKS_DENEB]
)
```

**agnxsh** 15:46
> But yes. I guess it's essentially the same thing. In your example, the request would be:
> (
>   List[DataColumnsByRootRequest, MAX_REQUEST_DATA_COLUMN_SIDECARS]
> )
we save a lot by not repeating the `roots` field

**hangleang.eth** 15:46
what if the request content be like this instead?
```
(
  block_root: Root
  indices: List[ColumnIndex, NUMBER_OF_COLUMNS]
)
```

**agnxsh** 15:47
looks fair to me

**jtraglia** 15:49
Well sort of. We want to request several blocks worth of columns at the same time. This would just be one.

**agnxsh** 15:51
that is columns by range

**agnxsh** 15:51
no?

**jtraglia** 15:52
No, it's not by range.

**agnxsh** 15:53
yeah i mean for several blocks we have by range

**agnxsh** 15:54
it's supposed to be 1 block (1 block root), just that there will be 1 request fired for downloading multiple column sidecars

**corcoranwill** 16:28
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0#heading=h.h0hcp5xs4ja8

**corcoranwill** 16:29
Here are the meeting minutes from the call today.  Unfortunately, the Zoom did not record, so we won't have a video to share.

**derekg.base** 17:10
For any clients with column backfill still in progress, is anyone interested in disabling updates to metadata/ENR CGC until nodes are able to serve columns for all blocks? I think some clients are optimistically updating metadata/ENR before all columns are fully custodied -- in Lodestar we added a temp `no-validator-custody` flag to disable this. It might help to determine whether the syncing issues are validator custody-related or otherwise

**dmitriishmatko** 17:54
in Teku we update even with lag of few epochs after everything is filled. We will improve it in the future probably to decrease the lag, but we don't start advertising before everything is filled (at least we have a code that should do like this 😀 )

**corcoranwill** 20:27
An Easter miracle: https://youtu.be/mbbCjiCIXuQ?feature=shared

**corcoranwill** 20:28
We found the long lost call 26 recording (collectors item).

**jtraglia** 22:03
Made a PR for this: https://github.com/ethereum/consensus-specs/pull/4284
Would appreciate any feedback.


### 2025-04-23

**sunnysidedj_42398** 06:16
Hi, I'm from Sunnyside Labs testing PeerDAS with <@288990561279541248>. I'm not sure whether this has been already discussed, but found an issue on a prysm-nethermind supernode instance.

**sunnysidedj_42398** 06:16
The instance couldn't follow the chain after giving following errors.
Prysm returns errors for all sidecars (128 times for each index), e.g.
`[2025-04-22 10:59:27.94] ERROR sync: Sidecar index out of range - should never happen index=20`
I think this happens because it fails to reconstruct data column sidecars from the received block, but am not sure whether this error can be ignored.
After a while, a reorg happened and block height no longer increased.

Could Prysm team have a look?

**sunnysidedj_42398** 06:16
Images used:
prysm: docker.ethquokkaops.io/dh/ethpandaops/prysm-beacon-chain:peerDAS-linux-amd64-eeb3cdc
nethermind: docker.ethquokkaops.io/dh/ethpandaops/nethermind:feature-peerdas
SSH: ssh devops@prysm-nethermind-3.peerdas-devnet-ssl-15.yolkie.xyz
Grafana: http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=2025-04-22T10:53:49.868Z&to=2025-04-22T11:17:16.114Z&timezone=utc&var-network=peerdas-devnet-ssl-15&var-consensus=$__all&var-execution=$__all&refresh=1m&var-group_by=supernode,consensus_client

**agnxsh** 06:57
who are the peers in this network? as in the other Cls, just prysm?

**mininny** 07:08
We are running lighthouse/prysm/nimbus/grandine/lodestar

**agnxsh** 07:15
do you have a hosted dora link?

**agnxsh** 07:15
can you arrange for one?

**sunnysidedj_42398** 09:03
Please find the link here: http://138.199.172.61:8082/

**parithosh** 12:51
Checkpoint sync is sorta broken on devnet-6

**agnxsh** 12:53
do you know the max and target blobs for this devnet?

**agnxsh** 12:58
<@498331483732312075> http://138.199.172.61:8082/validator/6933

**parithosh** 13:14
I bumped up all lighthouse-geth nodes to 16GB ram hosts. They all checkpoint synced from a lh-nethermind-3 node, so seem to have the same head. Both EL + CL have peers. 

The node still isn't moving at all, these are fully wiped and restarted nodes (so should be new enr in theory). 

Any ideas? failing which, our only option is to scrap devnet-6.

**mariusvanderwijden** 13:19
On a prysm node I see `WARN [04-23|04:06:35.214] Ignoring already known beacon payload    number=46594 hash=919c07..4a2737 age=5d11h9m  ` which means the CL gives us a 5 day old payloads

**gastieres** 13:19
Hi everyone,
Regarding the BPO feature ([Link to the PR](https://github.com/ethereum/consensus-specs/pull/4277)), do people here have a preference as to whether this should be backfilled to Deneb or if the modifications should go straight to Fulu?

**mariusvanderwijden** 13:22
The node is also super slow... `                                     
[2025-04-23 13:20:34.71]  INFO initial-sync: Processing block 0x75c0b151... 57472/100222 - estimated time remaining 5h16m40s blocksPerSecond=2.2 peers=63` cc <@&595683609080365088>

**terencechain** 13:28
Na it is stuck, you will realize it's processing the same blocks over and over again. It can't find a good peer to sync for some reason. Are good peers hard to come by in devnet6 now?

**sunnysidedj_42398** 13:28
72 and 48 respectively

**agnxsh** 13:29
thank you

**parithosh** 13:29
kind of? there are a lot of gapped slots, it seems like we cant get nodes on the same fork/head to propose reliably
(see my checkpoint sync thread)

**sibkatya** 14:54
New custody group metrics

**agnxsh** 15:09
can we get some strong opinions on this? <@712394671959048244> <@&898338229407870986> and others

**agnxsh** 15:09
for or against

**jtraglia** 15:10
Yeah I might have merged it a bit too quickly. Can change/revert if necessary.

**dmitriishmatko** 15:34
maybe just one nit, definitely good as is
> Requests data column sidecars by block root and column index.
Requests data column sidecars by block root and column indices.

**agnxsh** 15:35
Sweet

**jtraglia** 15:36
Can fix 🙂

**terencechain** 17:17
I missed the breakout call due to FOCIL. Are we planning to launch devnet7, and if so, do we have a date set?

**parithosh** 17:28
https://discord.com/channels/595666850260713488/1252403418941624532/1364590208200478740

either we can fix devnet 6 or we do need to launch 7, once we fix atleast the known bugs. Imo its concerning that we can’t fix it

**dmitriishmatko** 17:30
yeah and we want to join somehow
but I have not tried to sync, devnet6 looks not very good

**terencechain** 17:39
I think both can happen in parallel, my concern is that isn't making good use of the time right now since other testing is blocked with devnet6 being unusable.

**parithosh** 17:44
Ah got it! We can do a faster devnet7 then, any idea what testing the devnet is needed for that we can’t currently do locally?

Is it fine if devnet7 is smaller? And is someone going to actively work on devnet 6? If not I’d just delete devnet6 and save some money😅

**terencechain** 17:48
I cant speak for everyone but Im not actively looking at devnet6. Maybe tag everyone sometime today and give everyone 24 hours notice to see if there's objection before we tear it down
Devnet7 can be smaller, will like to see consistent blob spamming

**parithosh** 17:51
okie! 

cc <@785811170387951616> <@425907307621122049> <@491624610215886849> can i yeet devnet-6? (logs are preserved in loki for a while longer)

i can then setup devnet-7, bit smaller and with 16GB RAM on every host

**pawandhananjay** 17:54
i'm good with this. keeping it around isn't really valuable for me right now

**agnxsh** 18:01
i'm ok with it as well, but i would recommend not launching devnet 7 until some time, unless we iron out all the issues

**agnxsh** 18:01
so maybe a couple days more

**agnxsh** 18:01
till then this can run

**agnxsh** 18:02
looks pretty valuable to me

**parithosh** 18:03
is everyone okay to launch devnet-7 next week then? after some time to iron out bugs?

**agnxsh** 18:03
i'm ok with that

**mininny** 18:07
yea, we're running ~70 nodes with devnet-6 spec and the network is pretty fine~ish(there's few stalled nodes) for now, so if you guys would prefer it, you can use our devnet for testing & bug fix purposes

**agnxsh** 18:07
i'd really like this to run

**agnxsh** 18:08
also it would be valuable to iron out prysm issues

**agnxsh** 18:08
the reconstruction issue

**agnxsh** 18:08
as well as the index/limit issue

**parithosh** 18:09
so until devnet-7 is up (with fixes in), people can use the sunnyside network?

**pawandhananjay** 18:09
do you have the config for this network somewhere?

**mininny** 18:10
You can find them here: https://github.com/testinprod-io/ethereum-devnets/tree/main/ansible/inventories/peerdas-devnet-ssl-15

**parithosh** 18:33
Is someone maintaining a list of bugs they’d like to see fixed till we launch devnet7?

**matthewkeil** 20:01
Yep, 7 next week sounds good.  Also not looking at 6 anymore so can ditch when ready

**dmitriishmatko** 20:16
happy to see it

**francis.li** 21:30
New beacon-APIs spec for getBlobSidecars after Fulu: https://github.com/ethereum/beacon-APIs/pull/524/files https://discord.com/channels/595666850260713488/1355219344011038912/1364714918691209361, would love your reviews 🙏


### 2025-04-24

**hangleang.eth** 04:35
yea, we're running ~70 nodes with devnet

**sunnysidedj_42398** 07:54
Do you guys have any fixes that you'd like to validate on our devnet? We're more than happy to unblock any issues in the meantime.

**parithosh** 08:56
I think <@785811170387951616> had one right?

**parithosh** 08:56
devnet-6 going down in the next half an hour

**mininny** 08:59
Nimbus proposers

**agnxsh** 09:07
I’m debugging those on a smaller local network, for better visibility with reth

**mininny** 15:23
Prysm node sync question


### 2025-04-25

**pawandhananjay** 05:50
can you share some CL bootnodes for this network? The bootstrap yaml seems to be empty https://github.com/testinprod-io/ethereum-devnets/blob/main/network-configs/peerdas-devnet-ssl-15/metadata/bootstrap_nodes.txt

**pawandhananjay** 06:11
nvm found it. For anyone else looking for bootnodes, try 
```
enr:-Oq4QFJOeLLI_hnjrP0W4NO4PjuZn4mgnZqZX9Dm-Bh-Td7gMUtDVyjXdtj7UB1w_kp9uetLOMrNVO8iaWKD_u1x8NwXh2F0dG5ldHOIAAAAwAAAAACDY2djgYCGY2xpZW502IpMaWdodGhvdXNljDcuMS4wLWJldGEuMIRldGgykMgioZxwIwRB__________-CaWSCdjSCaXCEn0HbIYRxdWljgiMpiXNlY3AyNTZrMaEDcbK3OC1z_B5PCMroS2_h04IZKuMhZrPIvV1lbHSy_OmIc3luY25ldHMPg3RjcIIjKIN1ZHCCIyg
```

**mininny** 06:23
You can also try using the enrs from here as well: https://discord.com/channels/595666850260713488/1364663943020286129/1364853477104287795


### 2025-04-27

**manunlp** 21:44
<@363800010518822915> noticed that the Prysm implementation of `get_custody_groups` is broken when dealing with the (not likely but still possible) `if current_id == UINT256_MAX` case.

Surprisingly, all spectests are OK with this bug.
After looking at spectests, it turns out all tests dealing with max node ID, namely:
- `get_custody_groups__max_node_id_max_custody_group_count` , 
- `get_custody_groups__max_node_id_max_custody_group_count_minus_1` , and
- `get_custody_groups__max_node_id_min_custody_group_count`

use either the maximum cgc (128), or the minimum one (0).

For the test with 0 cgc, we trivially get the expected result.
For tests with 128 cgc, we also get the expected result, because the only possible solution is all possible groups.

The Prysm bug would have been caught by the spec tests if at least one test using the maximum node ID had used a custody group between 1 and 127.

Would it be possible to change tests `get_custody_groups__max_node_id_max_custody_group_count` and `get_custody_groups__max_node_id_max_custody_group_count_minus_1` to use cgc 4 instead of 128 (or to keep existing tests and add at least one test implying the max node ID with a cgc 4)?

Also nit: `get_custody_groups__max_node_id_max_custody_group_count_minus_1` title makes the reader think it uses the max custody group count minus one, whereas it actually uses the max node id minus one.

**manunlp** 21:44
cc <@303930231066984449>


### 2025-04-28

**gastieres** 07:10
Hey Manu,
Thanks for flagging this, will take care of this asap.

**barnabasbusa** 07:11
Any progress on validator custody implementations?

**barnabasbusa** 07:11
We would like to launch devnet 7, but would like to ensure that all clients have a correct implementation of custodies.

**gastieres** 08:51
As promised, here's the PR: https://github.com/ethereum/consensus-specs/pull/4290/files


Let me run the generators locally and I'll send you the test vectors in a second.

**gastieres** 08:57
<@531934490826768418> This should be the new test vectors. Let me know if those seems correct.
[attachment: consensus-spec-tests.zip]

**manunlp** 09:01
Seems perfect, thanks!

**agnxsh** 12:23
<@288990561279541248> or <@1351272205555863614> can anyone of you update the nimbus BNs to `getBlobsV2-3a473f0`, this image should be bug-free in terms of getBlobsV2 and payloadV5, however it doesn't backfill, we're writing/testing a single simplified backfill/column-sync that is supposed to work with validator custody as well and that should take more time to test and debug, so on column serving guarantees, i'm _still not_ 100% certain.

also, i'm not in control of EL related OOM/cpu issues if there are any. 🙂

**agnxsh** 12:24
in the devnet you guys have spun

**agnxsh** 12:26
also just to note this image doesn't support `DataColumnIdentifiers` yet, which is `indices` instead of `index`, request to CLs to still support the former for some time, in this devnet.

**agnxsh** 12:28
`getBlobsV2-3a473f0` not ~~`getBlobs-3a473f0`~~ my mistake

**hangleang.eth** 13:09
speaking of `getBlobsV2`, do ELs already adopt the all or null response as [the spec said](https://github.com/ethereum/execution-apis/blob/main/src/engine/osaka.md#engine_getblobsv2) ? we need to update the response type on CLs as well

**mariusvanderwijden** 13:13
Geth does

**marcinds** 13:14
Nethermind too

**sunnysidedj_42398** 13:22
Hi <@785811170387951616> thank you for the update, and thank you <@498331483732312075>, <@360491619402776577> and <@334704997122179072>  for asking and answering whether ELs are ready for the change. We have Geth, Nethermind and Reth ELs running with Nimbus at the moment. Could anyone from Reth tell us whether you guys are ready?

**sunnysidedj_42398** 13:22
Maybe we can try for some of the instances if it feels slightly risky?

**agnxsh** 13:38
reth is working well

**agnxsh** 13:38
[attachment: image.png]

**agnxsh** 13:39
<@412614104222531604> spamoor occassionally crashes in the new cell/ new txn config, as in runs well for 20-25 mins, then the container simply stops and shuts down

**agnxsh** 13:41
```
participants:
  - el_type: reth
    el_image: ethpandaops/reth:rkrasiuk-peerdas
    cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:getBlobsV2
    count: 3
  - el_type: reth
    el_image: ethpandaops/reth:rkrasiuk-peerdas
    cl_type: nimbus
    cl_image: ethpandaops/nimbus-eth2:getBlobsV2
    cl_extra_params: [--debug-peerdas-supernode=true]
    count: 3
network_params:
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  max_blobs_per_block_fulu: 9
  target_blobs_per_block_fulu: 12
#snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - spamoor
  - prometheus_grafana
spamoor_params:
  image: ethpandaops/spamoor:blob-v1
  spammers:
    - scenario: blob-combined
      config:
        throughput: 6 # 6 blob tx per block
        sidecars: 2   # up to 2 sidecars per tx
        blob_v1_percent: 100 # submit 100% of the txs as blob v1
```

**agnxsh** 13:41
kurto config i am using

**agnxsh** 13:41
stole from <@425907307621122049> <:crazycry:932693133546889216>

**sunnysidedj_42398** 15:57
All 9 Nimbus-Geth/Nethermind/Reth-1/2/3 instances should be up with `getBlobsV2-3a473f0` BN image

**agnxsh** 16:00
yeah participation is at 90.75%

**agnxsh** 16:00
from 80.something

**agnxsh** 16:00
nice

**corcoranwill** 18:47
https://github.com/ethereum/pm/issues/1505

**corcoranwill** 18:48
Agenda issue for call 27 tomorrow.  Please feel free to comment on the issue (or DM me) if you have additions / revisions.

**marcopolo__** 21:43
Do we have data or maybe a report for how Gossipsub's `IDONTWANT` has behaved on Hoodi?

**parithosh** 21:51
We dont really have a "before" state for hoodi, since IDONTWANT was available since the start of the network. Holesky had issues that meant we couldnt really analyze it properly. Sepolia might be a candidate? However the current plan is to wait for pectra on mainnet and analyze it there (not enough nodes have updated to support IDONTWANT msgs as of last week, but we assume they will for the fork)

**marcopolo__** 21:54
That makes sense. I think we could still get some useful information without the before state as well. For example, knowing how many times you _would have_ sent a message to a peer if not for `IDONTWANT` could be helpful.

**parithosh** 22:00
cc <@293154341127454721> in case you guys have some spare cycles

**derekg.base** 22:26
ran on lodestar as well, thanks for sharing!


### 2025-04-29

**jimmygchen** 03:42
<@592004585506340885> just wanted to confirm - there's no plan to implement 4844 methods on the `rust-eth-kzg` library right? and any clients using `rust-eth-kzg` would have to keep using another kzg library that supports 4844 (`c-kzg-4844` / `go-kzg`)

**cortze** 08:07
missed this yesterday with the power outage. We do have currently data on `mainnet` but we aren't tracking anything for tesnets

**mariusvanderwijden** 09:15
Just a heads up, I might've broken my branch and it will take a bit to restore it.
If you want to use geth, please use commit 3257e4824670f0f96d4631b3966e0330bf95fe90
or https://hub.docker.com/layers/ethpandaops/geth/marius-engine-getblobs-v2-3257e4824/images/sha256-5689dbd8fce7c37a4f95330f29b90504aa05091259fb04203d04cc47daf3cd8d
We will move it from my personal repo to a branch upstream on ethereum/go-ethereum soon

**manunlp** 09:49
<@412614104222531604>  If I'm not wrong I you mined the list of 16 private keys to use to exactly cover the 128 data column subnets with nodes custodying 8 data columns. Can you share this list?
Also, is there a way in kurtosis to map a file into a container (like a configmap in k8s)?
Context: In Prysm, you can specify a p2p private key using this option:

```
--p2p-priv-key value    The file containing the private key to use in communications with other peers.
```

So I need a way to tell kurtosis where to look at the file containing the p2p private key.

**manunlp** 09:50
cc <@638864671608406077>

**barnabasbusa** 09:55
enable perfect peerdas

**manunlp** 09:57
```
  # Enable Perfect PeerDAS
  # This flag is meant to be used with 16 nodes where each node gets 8 unique columns
  # Ensure that you set the number of validator keys per node to less than or equal to 8 so that validator custody is not affected
  # Defaults to false
  perfect_peerdas_enabled: false
```

**manunlp** 09:57
Thanks, will try that

**barnabasbusa** 09:57
https://github.com/ethpandaops/ethereum-package/tree/main/static_files/peerdas-node-keys

**barnabasbusa** 09:57
the files are here btw

**barnabasbusa** 09:57
try 16 node setup

**barnabasbusa** 09:57
that’s gonna be the best

**barnabasbusa** 10:00
and use less validators

**barnabasbusa** 10:00
if you have validator custody

**jtraglia** 11:24
Hey Jimmy. I think the plan is to add 4844 functions to the rust library. We would have to ask <@427491045308235776> to be sure though.

**jtraglia** 13:06
Hey again <@466006586477772831>, just to confirm, adding these functions to `rust-eth-kzg` would allow you to drop `ckzg`, right?

**jimmygchen** 13:09
yeah, or at least have only 1 active library during runtime (we might consider feature gate or runtime flag)

**jimmygchen** 13:11
right now we have a PR to upgrade c-kzg to v2, but its showing a longer startup time, as it tries to initialise both libraries - even when precompute is set to 0 for c-kzg

**mariusvanderwijden** 13:13
We had the same issue, we init it on a separate thread on startup now in order to not slow down the node startup. We use a singleton that is initialized when its called anyway, so you can never call into the uninitialized library

**jimmygchen** 13:45
yeah i think that would work for us too, we haven't done it because i was under the impression that we could completely switch over to `rust-eth-kzg`, or support initialising only one of the two libraries.

**kevaundray** 13:48
We’re currently doing an internal audit, will add these after!

**corcoranwill** 13:56
**PeerDAS Breakout Room Call 27 in 5min:**
- Agenda: https://github.com/ethereum/pm/issues/1505
- Zoom: https://ethereumfoundation.zoom.us/j/82343923303?pwd=aGLyX8xtcVeaDni8mhQi7NNIkzwuUT.1

**dapplion** 14:14
At Lighthouse, we are struggling to tune our syncing algorithm for PeerDAS as we aim to have strong attributability of malicious sync behaviour. To understand what other clients do, could you please comment on these two questions?

**dapplion** 14:14
Q) When you need to retrieve a data columns by root of an unknown block, do you query
1. Peers that claim to have imported the block (through a received attestation, block, etc)
2. Any peer

**dapplion** 14:15
Q) During range sync to a finalized checkpoint `C`, do you issue data columns by range requests to:
1. Peers that have `C` in their status message
2. Peers with a finalized_epoch ahead of us
3. Any peer

**dmitriishmatko** 14:24
Teku: 
uknown block -> 2) Any peer with matched custody
by range -> using only byRoot (thank you for reminding to address this)

**fradamt** 14:26
Might be a naive question, but why is it much different than with blob sidecars now? Besides using advertised custody to figure out which peers have the columns you need

**dapplion** 14:31
Let's walk through the by_root case:

**Before peerdas**

1. Peer A sends us attestation referencing unknown block B
2. We query peer A for block B
3. Peer A serves block B
_done_

**After peerdas**

(same steps 1-3)

_Peer A have CGC = 8, thus does not have all the columns for block B_

(now we could either)

5. wait for other peers to send us network objects referencing block B
6. query those peers

(or)

5. Optimistically query any peer for block B columns. If they don't have imported block B they won't return data.
6. Wait for enough peers to discover block B

**dapplion** 14:41
On the by range case:

Lighthouse groups peers by status message. We want to sync from peers that agree on the same finalized checkpoint, so we are sure we are syncing the same chain. If our peers are struggling to follow the head, the number of distinct status messages is large, so we have a small group of peers with the same message. If this set is small enough, sync stalls the peers in the group do not cover all columns.

**corcoranwill** 15:03
GetBlobs API vs modifying existing API

**dmitriishmatko** 20:06
I have 2 questions regarding todays call:
1. Is there devnet7 spec available?

**barnabasbusa** 20:06
it’s basically devnet 6 spec with client fixes

**dmitriishmatko** 20:06
2. It was mentioned that as an option we deprecate `getBlobSidecars` json rpc and introduce `getBlobs`, any discussion on this? I'd support separate endpoint

**barnabasbusa** 20:06
We wanna make sure column custody and validator custody works tho this time

**dmitriishmatko** 20:07
so byRoot changes are not included?

**dmitriishmatko** 20:07
https://github.com/ethereum/consensus-specs/pull/4284

**terencechain** 23:26
I assume when you mention the attestation referencing an unknown block B, you're referring to the slot of, not a node syncing to the head of the chain and using "by root" to complete the sync. If it's the slot of, I would implement this with a greedy and aggressive approach. Once I get the block and KZG commitments:
- Request rows from the EL client via KZG commitments.
- Request columns from the network without knowing if the peers have the block.

Is it possible to read the ENR and determine which of my peers would be the best to request columns from?


### 2025-04-30

**terencechain** 00:06
Two things that come to mind are that the column sidecar already includes the signed block header, and I don't think we get downscored for requesting column sidecars by root if the peer doesn't have them

**jimmygchen** 04:50
We're focusing on sync right now as we feel having robust sync implementation is critical to a stable network and right now it's quite brittle.  We won't be able to make much progress on validator custody in the next ~2 weeks at least.

**agnxsh** 06:32
Overall testing backfill and column syncing was an issue that I kept pressing for the last couple months, Nimbus is still prioritising on testing robustness of that over finishing up validator custody. You can expect a working & backfilling validator custody in the next 7-10 days

**agnxsh** 06:33
We are already supporting it if people agree we can have it active on devnet 7

**barnabasbusa** 06:35
Is there a point in launching devnet 7 if all clients are still deep into fixing syncing issues and validator custody?

**barnabasbusa** 06:36
I have a feeling we would have a similarly failed devnet if we just launched devnet 7 just for sake of launching it

**agnxsh** 06:36
Yes imo, we need more stability and certainty of getBlobsV2 and payloadV5

**agnxsh** 06:36
I don’t think so look at the sunnyside network

**agnxsh** 06:36
Last i checked it’s going really well

**agnxsh** 06:36
Except some minor bugs

**jimmygchen** 06:38
would be useful to have a devnet for sync and interop testing, but i guess people are using the sunnyside devnet rn?

**agnxsh** 06:39
Yeah overall true, I genuinely need a larger longer running devnet to test syncing, devnet 5 was a good one to test, there was really decent column availability, i think we should let sunnyside network keep running atleast for the next 3 weeks

**__flcl** 07:44
Maybe rebalance validator counts towards more stable implementations and relaunch devnet-6 (or everyone's heavy WIP?)

**agnxsh** 07:50
Difficult to say from last net as ELs went OOM last devnet/ devnet 6

**mininny** 07:52
If you guys need to test bugfixes and more stable implementations (before the actual devnet-7 or fusaka-1 with mostly all bugs removed), we can continue using sunnyside devnet and use it like regular devnet since it has decent history for sync tests as well

**agnxsh** 08:23
I recommend to keep the network for atleast 3 more weeks

**mariusvanderwijden** 08:55
<@412614104222531604> Could you put this branch on one of the geth nodes? https://github.com/ethereum/go-ethereum/tree/peerdas-devnet-6

**barnabasbusa** 08:55
we dont have an active devnet 😄

**barnabasbusa** 08:56
devnet 6 is 💀

**mariusvanderwijden** 08:56
Oh

**barnabasbusa** 08:56
<@288990561279541248> maybe can be rolled out on your devnet?

**mininny** 08:56
Yep I'll roll them out!

**mininny** 08:59
<@412614104222531604> Could you enable the docker image builder for that branch?

**barnabasbusa** 08:59
on it

**barnabasbusa** 09:00
enabled autobuilds and triggered one build now.

**dmitriishmatko** 10:17
I've pr finished and don't understand whether to merge it or not, if it's in devnet7 scope. Btw do you have an image to interop with?

**mininny** 10:54
All rolled out!

**agnxsh** 11:18
Haven’t merged yet, nimbus is in offsite this week, nobody to review yet

**corcoranwill** 13:26
**PeerDAS Breakout Call #27:**
- Recording: https://youtu.be/KoTEe7i3LSo?si=mIMMoITAQclUQ1LS
- Minutes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0#heading=h.t4ps7ebtyevu

**dmitriishmatko** 16:11
we have merged builder flow btw

**dmitriishmatko** 16:11
is there a list of actual images from Sunnyside devnet anywhere btw?

**francis.li** 16:13
re builder flow, do you mean the one currently defined in the builder-specs PR?

**dmitriishmatko** 16:14
yeah

**dmitriishmatko** 16:14
https://github.com/ethereum/builder-specs/pull/117

**francis.li** 16:21
Great, planning to test recently myself, but here's the revised builder / MEV related branches
1. https://discord.com/channels/595666850260713488/1359557703986577668/1359617240445751589
2. https://discord.com/channels/595666850260713488/1359557703986577668/1359995152596471931

**mininny** 16:23
You can find the devnet images and metadata here: 
- https://github.com/testinprod-io/ethereum-devnets/tree/main/ansible/inventories/peerdas-devnet-ssl-15/group_vars
- https://github.com/testinprod-io/ethereum-devnets/tree/main/network-configs/peerdas-devnet-ssl-15
- dora: http://138.199.172.61:8082/

**corcoranwill** 19:23
<@795439202732867594> welcome to <#1252403418941624532> and the EF 🔥


### 2025-05-01

**jtraglia** 01:11
Hi all consensus devs, we’ve made some changes to the blob schedule PR. What do we think of this now? https://github.com/ethereum/consensus-specs/pull/4277

**agnxsh** 05:20
i see some misses with lighthouse nethermind pairs in http://138.199.172.61:8082/, <@466006586477772831> can you check?

**agnxsh** 05:20
participation dropped from 91 -> 85

**agnxsh** 05:22
something happened between slot 67320 to 67485

**jimmygchen** 07:04
thanks, can I have access to the logs please<@288990561279541248>

**hangleang.eth** 10:25
<@466006586477772831> I believe the root cause is the storage space (file system), 157 GB per host while previously processing more than 30 blobs per block, that's why it reach the limits before retention period http://94.130.19.237:3000/d/rYdddlPWk/node-exporter-full?orgId=1&from=now-24h&to=now&timezone=browser&var-datasource=default&var-job=node&var-node=peerdas-devnet-ssl-15-lighthouse-geth-1&var-diskdevices=%5Ba-z%5D%2B%7Cnvme%5B0-9%5D%2Bn%5B0-9%5D%2B%7Cmmcblk%5B0-9%5D%2B&refresh=1m

**agnxsh** 10:36
thanks

**agnxsh** 10:37
i was investigating all this while, trying to find something in nethermind, but thankfully haven't

**sunnysidedj_42398** 10:40
I think you should have access: https://github.com/testinprod-io/ethereum-devnets/blob/main/ansible/inventories/peerdas-devnet-ssl-15/group_vars/lighthouse.yaml. However, I've also sent you the logs via DM if you want to have a look

**agnxsh** 10:41
some prysm nethermind pairs went into syncing, can you check <@531934490826768418> / <@363800010518822915> ?

**agnxsh** 10:42
`prysm-nethermind-5,7,9`

**sunnysidedj_42398** 10:44
I can see that these nodes have consumed most of storage too. It seems like some nodes have used most while others haven't.

**agnxsh** 10:44
oh alright

**agnxsh** 10:45
atleast it's not a protocol issue

**sunnysidedj_42398** 10:56
Hmm but most of prysm and lighthouse supernodes seem to be out of storage. Grandine supernodes have 80+% as well.

**sunnysidedj_42398** 10:57
I'm bit concerned that we might see more nodes going into syncing

**hangleang.eth** 11:11
which means we have bug in our persisting columns, a few columns might have missed

**agnxsh** 11:23
i don't think so, you might as well group columns by block root and store them in your database, instead of a block_root  -> sidecar mapping

**agnxsh** 11:23
in that case you may need lesser storage

**agnxsh** 11:24
nimbus might be at around 70 gigs? can you check once?

**agnxsh** 11:25
what's each hosts storage at the moment? might wanna consult <@412614104222531604> for this and wanna bump the storage up

**agnxsh** 11:27
also we are nowhere close to 18-ish days, so there _might_ be other problems too

**sunnysidedj_42398** 11:29
Nimbus supernodes used around 90GiB atm

**agnxsh** 11:29
nice

**sunnysidedj_42398** 11:30
We are running from DigitalOcean with 160GB for each node, but it seems like we need to increase this size

**agnxsh** 11:30
that's 70 gigs of columns easily, but how many days are we into the network

**sunnysidedj_42398** 11:31
Might be worth observing if we can catch other issues as well

**agnxsh** 11:31
just 9 days

**sunnysidedj_42398** 11:32
just after midnight on 22nd April UTC

**agnxsh** 11:37
i don't think there would be an issue with prysm syncing as most of the network has run fairly stable so far, can you try bumping the storage of those specific hosts, i'm not sure by how much tho

**barnabasbusa** 11:48
pretty sure we ran into the same issue and we had to bump all nodes to 250gb

**barnabasbusa** 11:48
supernodes just hold on to an insane amount of data with many columns

**barnabasbusa** 11:48
after 18 days it shouldn't grow anymore tho

**barnabasbusa** 11:48
how old is the network?

**agnxsh** 11:48
9 days

**agnxsh** 11:49
something weird is happening maybe

**barnabasbusa** 11:49
yeah not gonna make it with 160gb

**agnxsh** 11:49
right

**hangleang.eth** 11:52
how long do we keep the network?

**hangleang.eth** 11:53
the issue is previously the network ran with 64/48 blobs per block

**agnxsh** 11:54
easily 2-3 more weeks

**agnxsh** 11:55
we need to run sync tests, some of us do

**hangleang.eth** 12:00
okay, and we have 9 days more in retention period, think we can hold on with 100gb more on super node

**hangleang.eth** 12:06
or maybe 150g
`256kb * 9 blobs * 32 slots * 225 epochs * 9 days`

**sunnysidedj_42398** 12:12
Okay, we are internally discussing to increase to something like 320GB only for the nodes that need an upsize

**sunnysidedj_42398** 12:13
Please let me know if you guys are fine with this

**sunnysidedj_42398** 12:15
This will need a reboot of the nodes affected

**sunnysidedj_42398** 14:07
We’ve just doubled the storage for the nodes that were out of storage and could not sync further.

**sunnysidedj_42398** 14:07
Will take a closer look to them and please feel free to ask any questions

**barnabasbusa** 14:24
Are there any client teams that are peerdas-devnet-7 ready? https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7

**barnabasbusa** 14:24
if so, we could target a launch tomorrow.

**hangleang.eth** 14:32
For Grandine, we still need to fix sync issue, and given the situation in sunnyside devnet rn, it is a good place to hardening syncing strategy

**corcoranwill** 14:56
https://hackmd.io/@willcorcoran/S111Y-bgel

**corcoranwill** 14:57
Summary of PeerDAS-related discussions from ACDC 156 / PeerDAS Breakout Room Call 28 Preparation

**corcoranwill** 14:58
cc: <@539495253418180618>

**corcoranwill** 14:58
<@412614104222531604> let me know if you need a hand with the peerdas-devnet-7 spec HackMD.

**mininny** 23:57
I noticed that there was a recent commit in lodestar related to this. I've updated the nodes to the latest PeerDAS branch, but the full & super nodes seem to use similar amount of bandwidth regardless of custody. Are there any other pending fixes for this, or is there anything that needs to be updated on the nodes by any chance?


### 2025-05-02

**jimmygchen** 00:31
Are there any client teams that are

**jimmygchen** 03:30
Syncing on sunnyside devnet

**parithosh** 07:04
how many validators do you guys run per host?

**matthewkeil** 07:04
Perhaps <@1349892533454635109> or <@1349842134546649172> have some insight.  One of us can debug further and see what comes up.

**matthewkeil** 07:04
Really good question <@288990561279541248>

**mininny** 07:07
Every other node in the devnet has 100 validators per host. But for some reason, i just realized that lodestar nodes have no validator attached. Should I put some validators on the node and see if the behavior changes?

**matthewkeil** 07:07
yes

**matthewkeil** 07:08
although that will not explain the behavior you are seeing above... there should def be a bandwidth difference with less columns being gossiped

**parithosh** 07:09
oh interesting, with no validators the supernode should indeed use more bw than a full node :/

if you had a lot of validators connected then both would use the same (validator custody requirements)

**mininny** 07:15
yea they're both using the lower end of the bandwidth (with the odd numbered node being supernode)
[attachment: Screenshot_2025-05-02_at_4.14.14_PM.png]

**mininny** 07:15
I'll add the validators to the node

**matthewkeil** 07:20
<@1351272205555863614> would you mind adding my keys to the Lodestar sunnyside boxes so i can SSH in to look through the logs?

https://github.com/testinprod-io/ethereum-devnets/blob/27c86616c5a1931e3537e33dd9086e658dfb8c5e/ansible/inventories/peerdas-devnet-ssl-15/group_vars/lodestar.yaml#L8

https://github.com/matthewkeil.keys

**mininny** 07:26
Added! can you check acces now?

**manunlp** 14:05
Lodestar <> Prysm

**derekg.base** 16:53
re: specifically why the bandwidth is similar between full nodes and supernodes, I suspect it might be because lodestar subscribes to all column subnets regardless of column custody ([PR here](https://github.com/ChainSafe/lodestar/pull/7607), <@931591385545584640> if this makes sense). By "using the lower end of the bandwidth" do you mean they're averaging less bandwidth than other nodes?

**matthewkeil** 17:13
That's a really good point. I forgot that we didn't merge that yet

**matthewkeil** 17:18
Where you can definitely see a difference would be in db size

**mininny** 17:41
Yea, the [bandwidth usage is closer to the other full nodes](http://94.130.19.237:3000/d/dsfasdfasf/network-monitor?orgId=1&from=now-15m&to=now&timezone=utc&var-network=peerdas-devnet-ssl-15&var-consensus=$__all&var-execution=$__all&refresh=1m&var-group_by=supernode,consensus_client&viewPanel=panel-29) in the network (nimbus-geth-1/lodestar-reth-1 is supernode, but lodestar uses less bandwidth)

The db size is also similar with lodestar-geth-1 and 2 using `16G` and `13G` respectively. 

I've added new validators to the deposit queue, so I'll monitor it over the weekend and see if the behavior changes in any way
[attachment: Screenshot_2025-05-03_at_2.38.49_AM.png]


### 2025-05-05

**parithosh** 10:10
What's the most up to date kurtosis config for peerdas?

**barnabasbusa** 10:10
I don't think we have any client releases that are ready for devnet 7 spec

**parithosh** 10:11
or latest devnet-6?

**parithosh** 10:12
devnet-7 adds data column sidecars by root on top of devnet-6 right? or are there some other additions?

**agnxsh** 10:21
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/14833931736 `gbv2-8adb69c` this should work for nimbus-eth2

**agnxsh** 10:21
🙂

**agnxsh** 10:22
> or are there some other additions?
it does what you mentioned earlier but doesn't do backfill for v custody, i'm writing that should be ready in another day or two. About peers who can serve columns, idk.

**agnxsh** 10:23
but backfill would mostly depend on reconstruction and lesser on the peers, and peer switching

**barnabasbusa** 10:24
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7

**parithosh** 10:52
stack overflow on grandine
```
                                                                                                                               │
│ thread 'rayon-1' has overflowed its stack                                                                                       │
│ fatal runtime error: stack overflow
```
this is for the supernode

**hangleang.eth** 11:11
is this with the stack size increased?

**parithosh** 11:39
im using image `hangleang-peerdas-devnet-6`, do i need to add some flag?

**barnabasbusa** 11:40
that should have the higher stack size, how many blobs did you run with?

**parithosh** 11:41
hmm, surprisingly 0....i gotta see where i messed up spamoor

**parithosh** 11:41
but also:  sync aggregate participation is horrible with a lighthouse <> nimbus. its 2 lh and 1 nimbus, sync agg. is 66%, so if id have to guess nimbus isnt doing its sync aggr. duties

**barnabasbusa** 11:42
are you now testing devnet 6 or devnet 7 spec?

**parithosh** 11:42
the config here: https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7

**barnabasbusa** 11:42
thats not yet updated 😂

**barnabasbusa** 11:43
thats a placeholder ser

**parithosh** 11:43
could the placeholder be empty then? 😄

**parithosh** 11:43
a placeholder with a valid value is not a placeholder anymore

**barnabasbusa** 11:44
modified the example to include only valid images

**barnabasbusa** 11:45
I have no idea if sidecars by root needs any changes on the EL side. Could someone from EL teams confirm? <@360491619402776577> <@519796549279023105> <@277500722655002624>

**parithosh** 11:46
oh we now have `@peerdas-cl `and `@peerdas-el ` as roles 🙂

**__flcl** 11:47
Looks like a purely CL change

**barnabasbusa** 11:47
can you pls confirm if most recent nethermind image is still `ethpandaops/nethermind:feature-peerdas` ?

**hangleang.eth** 12:00
I’m not sure if increase stack size during compile work, but I no longer see this issue when setting the env like https://discord.com/channels/595666850260713488/1359508533099495556/1359564189647110195

**hangleang.eth** 12:01
Interesting! If no blobs, there should be no task to spawn

**barnabasbusa** 12:06
im increasing the stack size for all grandine builds yes.

**parithosh** 12:06
ill try this out

**agnxsh** 12:07
what lh image are you using, is it devnet 7 compatible

**agnxsh** 12:08
i think there will be major peering issues if we run pre DataColumnsByRootIdentifier images with post

**agnxsh** 12:09
oh okay, i can chill

**barnabasbusa** 12:10
I'm now using nimbus and grandine with their theoritically working devnet 7 images in the notes.

**barnabasbusa** 12:10
So feel free to test those.

**agnxsh** 12:10
ok

**agnxsh** 12:11
there's not much difference for us really, we don't store columns in our database using that container, we just shoot requests using the new container, it should interop fine imo

**agnxsh** 12:12
but <@498331483732312075> does grandine have a devnet 7 image ready?

**hangleang.eth** 12:13
Yes, there is a branch https://discord.com/channels/595666850260713488/1367506948504813688/1368909014775369778 (without validator custody)

**barnabasbusa** 12:14
image is in the notes

**agnxsh** 12:14
ok

**hangleang.eth** 12:33
<@785811170387951616> seems like Nimbus supernode doesn't subscribe ~~all~~ most of data column subnets, or there is missing flag underneath
[attachment: 2025-05-05-193216_screenshot.png]

**hangleang.eth** 12:34
I ran 1 each type per client

**agnxsh** 12:35
the flag is `--debug-peerdas-supernode=true`

**hangleang.eth** 12:36
ran with `supernode: true` for Nimbus supernode, so don't know what it parse into

**agnxsh** 12:37
can you pass the flag externally and check

**agnxsh** 12:37
in cl extra params?

**hangleang.eth** 12:37
yeah, sure

**agnxsh** 12:37
`    cl_extra_params: [--debug-peerdas-supernode=true]`

**barnabasbusa** 12:40
did you guys add a new flag?

**hangleang.eth** 12:40
I don't

**agnxsh** 12:40
this was there since devnet 5 mate

**barnabasbusa** 12:40
till now I've been using: ```
    supernode_cmd = [
        "--subscribe-all-subnets",
    ]
```

**agnxsh** 12:40
rip

**agnxsh** 12:42
i think i've mentioned this before, probably with <@199561711278227457> tho

**agnxsh** 12:42
subscribe all subnets is misleading as it subscribes to all attnets and syncnets too

**agnxsh** 12:42
we don't want that

**barnabasbusa** 12:44
calling it a debug flag also pretty bad practice imo, as this is a flag that will need to be around for a long time. Ideally you probably want to have something like `subscribe-all-data-column-subnets`

**tersec** 12:46
I'll comment on this one, it's a way of letting us make releases with this without committing to what the exact shape will be long-term

**tersec** 12:46
given the volatility in peerdas, no way would we do that yet

**barnabasbusa** 12:46
Changing flags are pretty breaking change

**tersec** 12:46
this is for devnet debug stuff

**tersec** 12:46
breaking changes are what happens

**barnabasbusa** 12:46
sure

**tersec** 12:47
so, no, we're not going to commit to end-user compatibility for random peerdas devnet stuff

**agnxsh** 12:48
tldr; we don't wanna remove it from debug, until say mainnet

**barnabasbusa** 12:48
https://github.com/ethpandaops/ethereum-package/pull/997 fix

**agnxsh** 12:48
because the user should be clarified that this isn't a pectra flag

**agnxsh** 13:03
any update

**agnxsh** 13:03
it works?

**hangleang.eth** 13:04
it works, but no blobs included for block propose by nimbus

**hangleang.eth** 13:05
dunno Y
[attachment: 2025-05-05-200435_screenshot.png]

**barnabasbusa** 13:05
not just no blobs but not txs either?

**hangleang.eth** 13:06
yes, only attestations

**hangleang.eth** 13:07
opp! it forked out now

**closer__** 13:27
sidecars by root

**parithosh** 13:40
do we have a grafana dashboard for hit rate of engine get blobs?

**parithosh** 13:40
(even if its for v1)

**corcoranwill** 13:45
https://github.com/ethereum/pm/issues/1514

**corcoranwill** 13:47
Updated Agenda for tomorrow - please review and add comments or DM me with revisions, additions, removals.  

<@293154341127454721> - I saw your noted and added your item.

I will update it accordingly should anything come up on testing call..

**manunlp** 14:16
On Prysm side we are still working on the new data columns by root requests design.
Should be done by today or tomorrow.

**agnxsh** 18:50
https://github.com/status-im/nimbus-eth2/pull/7127 we have a working poc of validator custody plus excess column backfilling

**jtraglia** 20:20
Have you had a chance to review the blob schedule spec PR?

**jtraglia** 20:20
https://github.com/ethereum/consensus-specs/pull/4277

**jtraglia** 20:20
I'm hoping to merge this soonish. Maybe Friday.

**jtraglia** 20:21
You can ignore the table parsing code btw.


### 2025-05-06

**corcoranwill** 12:58
**PeerDAS Breakout Room #28 in ~60 min**
- Agenda: https://github.com/ethereum/pm/issues/1514
- Zoom: https://ethereumfoundation.zoom.us/j/82523885094?pwd=mIBXul5QcwwmXU31ssZpogkOblGM4g.1
- Meeting ID: 82523885094

**agnxsh** 14:50
validator custody edge cases discussion

**corcoranwill** 18:21
PeerDAS Breakout Room #28
- [notes](https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0)
- [recording](https://youtu.be/OLv7WV1LKCw?si=-qHBuiQ3x9w3R4YQ&t=475) *

*skip to ~8min


### 2025-05-07

**derekg.base** 00:03
I put up a PR to allow setting the max CPU/mem limits for spamoor, since on my machine the current values were limiting blobv1 transactions. let me know if there's a better way to do this 🙂 https://github.com/ethpandaops/ethereum-package/pull/1001

**francis.li** 00:06
devnet-7 scope

**barnabasbusa** 13:47
now that we shipped pectra, lets focus on peerdas!

**corcoranwill** 15:33
we need a `blobs` emoji

**fradamt** 15:46
Idk about blobs, but I think fusaka should definitely use a zebra emoji (though unfortunately it's not matching with the kenya interop anymore) because of the column sampling

**agnxsh** 15:56
why not a tiger

**agnxsh** 15:56
just kidding

**trent_vanepps** 15:59
🐡  i think this one is closest to blobfish

**agnxsh** 16:08
tiger's stripes are randomly sized (more or less), fits well with validator custody <:crazycry:932693133546889216>

**barnabasbusa** 16:08
we had the blowfish with 4844

**felix314159_** 20:13
https://cdn.discordapp.com/attachments/1349696533922320478/1369768901478715412/IMG_2486.png?ex=681d1033&is=681bbeb3&hm=aca88f71ad0afcca69a2cad9afab1b52e325edcfc4d4dacda3a1a992bd07fc37&

**felix314159_** 20:13
what a time to be alive

**funnygiulio** 23:03
This literally just appeared in my dreams


### 2025-05-08

**barnabasbusa** 08:51
Could client teams please confirm whether or not their latest branches support validator custody?

**barnabasbusa** 08:51
if so I'm happy to give it a test

**barnabasbusa** 09:09
nimbus-geth bug

**barnabasbusa** 09:35
validator custody impl update

**manunlp** 10:03
<@412614104222531604> for the next devnet could it be possible to run Electra with blobs for a few hours before switching to fulu? (Not 100% sure right now, but if I remember well blobs were activated only after fulu on the latest devnet).

It will help to test IRL the switch blob/columns during sync, which may be a point of friction.

**barnabasbusa** 10:03
sure we can activate fulu on monday

**barnabasbusa** 10:03
if we launch it tomorrow

**manunlp** 10:04
Seems wise 😉 no inactivity leak during the whole weekend 🧌

**jtraglia** 17:22
FYI for the [peerdas-devnet-7 specs](https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7), I changed the consensus specs release to [v1.5.0](https://github.com/ethereum/consensus-specs/releases/tag/v1.5.0).

**jtraglia** 17:22
It includes tests for the `DataColumnSidecarsByRoot` change we've decided on.

**agnxsh** 17:43
Is it just the ssz container test?

**jtraglia** 17:45
Yup just the ssz test.


### 2025-05-09

**derekg.base** 01:47
Might be obvious to other folks, but today I learned ([geth PR](https://github.com/ethereum/go-ethereum/pull/31788)) that blob data (and commitments and hashes) aren’t unique per-transaction or per-block. seems like spamoor makes these cases more likely at high blob counts

**barnabasbusa** 10:20
<@360491619402776577> do we use peerdas-devnet-6 branch for devnet-7? If so could you rename the branch? Or do we still use `marius-engine-getblobs-v2` ?

**mariusvanderwijden** 10:22
I will rename that branch

**barnabasbusa** 10:23
Ok, so for peerdas-devnet-7 my current plan is
37 nodes total - 1 bootnode
36 validating nodes (matrix of all working EL/CL)
18 of them supernodes (50%)
18 of them non supernodes (50%)

Each node has 8 validators only - that way even if validator custody is fucked, it won't cause any chaos.

Last time 8gb machines caused some issue, so we gotta go with 16gb machines, and we need 250GB at least due to insane amount of blobs.

FULU fork on Monday around noon (CEST)

Any oppositions? Otherwise I'll be spinning these machines up in a couple mins.

**barnabasbusa** 12:18
<@931591385545584640> incomplete chain spec

**barnabasbusa** 12:22
We just had peerdas-devnet-7 genesis. Find all the useful links here: https://peerdas-devnet-7.ethpandaops.io

**barnabasbusa** 12:27
Fulu scheduled to be active on monday

**barnabasbusa** 12:27
Starting spamming soon

**barnabasbusa** 12:39
lodestar-reth pairs don't seem to include any blob txs <@931591385545584640> <@519796549279023105>

**__flcl** 14:26
Added some motivation for the blob/tx limit (to the pr description): https://github.com/ethereum/EIPs/pull/9623

**matthewkeil** 15:19
I'm going to bed to debug tomorrow. Not sure what is causing that

**barnabasbusa** 15:20
https://dora.peerdas-devnet-7.ethpandaops.io/slot/916 looks like it was false alarm

**barnabasbusa** 15:20
there are now blobs

**barnabasbusa** 15:20
sorry for the noise

**matthewkeil** 15:21
No prob! As always thanks for the heads up


### 2025-05-12

**barnabasbusa** 08:04
Heads up fulu forks devnet 7 today, in 15 epochs time.

**barnabasbusa** 08:04
Approx 1.5h from now

**hangleang.eth** 08:15
seems can't view slot, or is only me?

**hangleang.eth** 08:17
got this error `function "formatFullEthFromGwei" not defined`

**barnabasbusa** 08:20
yup see it

**manunlp** 09:40
fulu activated

**hangleang.eth** 09:50
after that, no blobs spamming

**manunlp** 09:52
What about slot 20802 (for example)?

**manunlp** 09:53
But yes, spamoor seems stucked

**hangleang.eth** 09:53
Yeah, i mean after that

**manunlp** 09:53
<@412614104222531604>

**barnabasbusa** 09:53
checkign

**barnabasbusa** 12:47
We have blobs again

**agnxsh** 13:25
network looks good <:eth2:595693639913570305>

**barnabasbusa** 13:32
Time to create some chaos? 😄

**barnabasbusa** 13:32
or people just wanna chill for a day?

**manunlp** 13:34
I would wait for a few hours (until tomorrow morning?) and run some sync tests before creating chaos.
Rationale: If the chaos is unsuccessful, then we will probably need to update clients and resync.
And, if we are not able to sync correctly without chaos, the likelihood to sync with chaos will be very low.

**barnabasbusa** 13:43
Tomorrow I'll try to resync all full nodes.

Then if thats a success, I'll try to resync all supernodes

**barnabasbusa** 13:43
One at a time

**barnabasbusa** 13:43
Then we can start some chaos

**agnxsh** 13:46
> run some sync tests before creating chaos.
but there's very little history where columns are present?

**agnxsh** 13:46
spamoor literally got fixed sometime ago

**manunlp** 13:47
Yeah that's why it's better to run until tomorrow morning (UTC)

**agnxsh** 13:47
alright


### 2025-05-13

**manunlp** 09:38
Random question: Is there any sense for a bootnode to have a `cgc` defined?
I'm asking because Prysm tries to retrieve data columns from bootnodes (with a cgc=128 by the way) and it obviously fails.

```
[2025-05-13 11:32:05.51] DEBUG sync: Peer did not provide all requested data columns blockRoot=0x88ed2955ab56e92a823ab92a7c582ed0a1ee3d01f749aafcbf1e04b259d2097a missingColumns=[18 42 52 59 90 92 125] peer=16Uiu2HAmEu8ConHHVdfQbYtg8iCFKkgwjFrgrsdXZoMkJGHYJsTG
```

**barnabasbusa** 11:16
bootnode is a supernode, LH

**barnabasbusa** 11:16
so it should have all columns

**manunlp** 11:32
ho? I thought bootnodes were some "empty" nodes.
So, yes in this case LH did not respond correctly I guess.

**manunlp** 11:37
This block is at slot `27982`.
- Slot time: 2025-05-13 09:31:24 UTC
- Request time 2025-05-13 09:32:05.51 UTC

<@466006586477772831> please tell me if you think Prysm did something wrong!
[attachment: image.png]

**barnabasbusa** 11:44
They are not

**barnabasbusa** 11:44
all devnets using bootnodes of some client combo

**cortze** 13:34
<@412614104222531604> do you have at hand the ENR of the bootnode?

**barnabasbusa** 13:36
https://bootnode-1.peerdas-devnet-7.ethpandaops.io/meta/api/v1/inventory.json

**jimmygchen** 14:11
Interesting, this looks like the bug that was recently fixed. Checking the version on the node now

**jimmygchen** 14:16
<@412614104222531604> looks like the bootnode node is running an older version (`ethpandaops/lighthouse:peerdas-devnet-7-4de1a73`), probably missed when rolling the latest version out. I've just checked `ligthouse-geth-1` and it is running the correct version `ethpandaops/lighthouse:unstable-5933901`.

Would you mind rolling this version to the bootnode(s) too please 🙏

**barnabasbusa** 14:17
on it

**barnabasbusa** 14:18
yeah we don't automatically bump bootnode when we roll lighthouse

**barnabasbusa** 14:18
sorry for that

**jimmygchen** 14:18
all good, thank you!

**barnabasbusa** 14:20
should be rolled now

**manunlp** 14:38
Thanks for the quick investigation and fix!

**agnxsh** 16:12
https://dora.peerdas-devnet-7.ethpandaops.io/ can someone fix the slot view for this? <@412614104222531604> <@199561711278227457>, really doubtful whether spamoor spamming blb txns or not

**agnxsh** 16:12
every slot

**parithosh** 16:19
wdym fix? it says tx/blob and the second value is blob

**agnxsh** 16:20
oh moment

**agnxsh** 16:21
https://dora.peerdas-devnet-7.ethpandaops.io/slot/30021 what do you see in this?

**agnxsh** 16:21
i see a crash

**agnxsh** 16:21
```
PANIC: template: deposits.html:22: function "formatFullEthFromGwei" not defined
goroutine 1491792 [running]:
github.com/urfave/negroni.(*Recovery).ServeHTTP.func1()
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/recovery.go:159 +0xad
panic({0x1999060?, 0xc0104a6d50?})
    /opt/hostedtoolcache/go/1.24.3/x64/src/runtime/panic.go:792 +0x132
html/template.Must(...)
    /opt/hostedtoolcache/go/1.24.3/x64/src/html/template/template.go:368
github.com/ethpandaops/dora/templates.GetTemplate({0xc007c341e0, 0xf, 0xf})
    /home/runner/work/dora/dora/templates/templates.go:60 +0x2f1
github.com/ethpandaops/dora/handlers.Slot({0x7ff991bac108, 0xc00eb6da78}, 0xc010196dc0)
    /home/runner/work/dora/dora/handlers/slot.go:126 +0xce5
net/http.HandlerFunc.ServeHTTP(0xc010196c80?, {0x7ff991bac108?, 0xc00eb6da78?}, 0x7ff991bc04e0?)
    /opt/hostedtoolcache/go/1.24.3/x64/src/net/http/server.go:2294 +0x29
github.com/gorilla/mux.(*Router).ServeHTTP(0xc007c8e000, {0x7ff991bac108, 0xc00eb6da78}, 0xc010196b40)
    /home/runner/go/pkg/mod/github.com/gorilla/mux@v1.8.1/mux.go:212 +0x1e2
github.com/urfave/negroni.(*Negroni).UseHandler.Wrap.func1({0x7ff991bac108, 0xc00eb6da78}, 0xc010196b40, 0xc00f52fe20)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/negroni.go:46 +0x3c
github.com/urfave/negroni.HandlerFunc.ServeHTTP(0x69bb95faada2?, {0x7ff991bac108?, 0xc00eb6da78?}, 0x4000000081bda80?, 0x7ff990152ca8?)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/negroni.go:29 +0x2d
github.com/urfave/negroni.middleware.ServeHTTP(...)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/negroni.go:38
github.com/urfave/negroni.(*Recovery).ServeHTTP(0xc0081bdb38?, {0x7ff991bac108?, 0xc00eb6da78?}, 0x450a20?, 0xc00faf7340?)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/recovery.go:193 +0x65
github.com/urfave/negroni.middleware.ServeHTTP(...)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/negroni.go:38
github.com/urfave/negroni.(*Negroni).ServeHTTP(0xc00c0de510, {0x35fb430, 0xc00d8d9880}, 0xc010196b40)
    /home/runner/go/pkg/mod/github.com/urfave/negroni@v1.0.0/negroni.go:96 +0x16e
net/http.serverHandler.ServeHTTP({0xc0101b25d0?}, {0x35fb430?, 0xc00d8d9880?}, 0x6?)
    /opt/hostedtoolcache/go/1.24.3/x64/src/net/http/server.go:3301 +0x8e
net/http.(*conn).serve(0xc00ff4eab0, {0x3602198, 0xc00003edb0})
    /opt/hostedtoolcache/go/1.24.3/x64/src/net/http/server.go:2102 +0x625
created by net/http.(*Server).Serve in goroutine 30
    /opt/hostedtoolcache/go/1.24.3/x64/src/net/http/server.go:3454 +0x485
```

**mariusvanderwijden** 16:21
<@808969530608451584>

**pk910** 16:22
oh yea, that's known and already fixed 🙂  let me roll the container

**agnxsh** 16:23
thank you

**pk910** 16:27
fixed 🙂

**agnxsh** 16:28
thanks


### 2025-05-14

**agnxsh** 22:21
<@412614104222531604> please update nimbus image on all hosts to `gbv2-ab7a0e9` on peerdas-devnet-7, no need of re-syncing right now, once https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/15032233356 is completed, fix for an column advertising bug.

**agnxsh** 22:21
thanks <@531934490826768418> for the find


### 2025-05-15

**jimmygchen** 03:23
<@412614104222531604> looks like https://checkpoint-sync.peerdas-devnet-7.ethpandaops.io/ is returning 502. Is this a known issue?

**jimmygchen** 03:39
oh sorry, the website itself isn't, but happens when i try to checkpoint sync against it (`ethereum-package` default `checkpoint_sync_enabled: true`)

**jimmygchen** 05:30
I understand BPO fork is currently scheduled for `fulu-devnet-0`, but just wondering if it's worth doing BPO fork directly on devnet-7 once client teams are ready? 
I feel like it might help with sync testing if we have a devnet with fulu fork activated for a longer period of time.

**agnxsh** 05:38
i don't think we can get nimbus bpo ready by berlin, so devnet 7 is too far fetched for us

**agnxsh** 05:38
also i don't think bpo was a berlin target? i'm not sure i need to check

**hangleang.eth** 05:51
<@412614104222531604> please also update all grandine nodes to the last commit `c074019` , the image being built (https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/15037591050/job/42262104733), which will fix max requested on by root request, thanks <@466006586477772831>  for pointing out the issue and give suggestion

**jimmygchen** 05:51
ah ok, I watched the testing call recording and thought we're planning for devnet-0 (with BPO included) in roughly 2 weeks. I might have misunderstood it

**agnxsh** 05:51
no worries

**agnxsh** 05:52
bpo is far fetched for every cl at the moment, imo, until we figure out v custody backfill and overall syncing properly

**hangleang.eth** 05:52
the plan is to launch at the end of May: https://notes.ethereum.org/@ethpandaops/fusaka-devnet-0

**hangleang.eth** 05:52
roughly 2 weeks

**jimmygchen** 05:53
yeah that what i understood from the conversation on the call as well

**agnxsh** 05:53
its on paper, i think

**jimmygchen** 05:58
BPO fork on `peerdas-devnet-7`

**samcm** 06:02
Checkpointz

**jimmygchen** 06:05
BPO Readiness

**barnabasbusa** 06:11
bpo is may 27 target

**barnabasbusa** 09:47
Merged in BPO support to latest main branch to ethereum package. 

Please note that currently teku and web3signer will be broken if you try to test BPO + fulu. 

Every other client should sitll work as expected.

**barnabasbusa** 09:47
Please let me know if you notice anything wrong

**hangleang.eth** 10:10
<@412614104222531604>  do we have dora supported?

**robocopsgonemad** 15:06
trying to run the pre-bpo version of the ethereum-package, but this image seems to have gone missing `ethpandaops/ethereum-genesis-generator:4.0.6`

**barnabasbusa** 15:06
if you don't specify fulu, bpo will be gone

**robocopsgonemad** 15:06
we have a peerdas-devnet-7 build that i'm trying to validate

**barnabasbusa** 15:06
ahh soz

**barnabasbusa** 15:06
Gonna see if I can get that image back

**robocopsgonemad** 15:06
ty!

**barnabasbusa** 15:08
4.0.5 should also work btw unless you use some huge contracts

**barnabasbusa** 15:08
4.0.6 was just a bug fix

**barnabasbusa** 15:09
Im rebuilding 4.0.6 for arm

**barnabasbusa** 15:10
`ethpandaops/ethereum-genesis-generator:4.0.6` should be available now

**robocopsgonemad** 15:11
confirmed, ty ser

**barnabasbusa** 15:29
Good point that <@827653956955406406> just raised. 

Anyone that needs to test devnet 7 spec without bpo:
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7
Please use:
```yaml
ethereum_genesis_generator_params:
  image: ethpandaops/ethereum-genesis-generator:4.0.6
```

In your kurtosis config. 

If you are testing latest main branch of ethereum package, it will assume that with fulu you also want to test BPO now. 

https://notes.ethereum.org/@ethpandaops/fusaka-devnet-0

Kurtosis examples for devnet 7 spec and fusaka-devnet-0 spec can be found in the notes.

**barnabasbusa** 15:29
Apologies for kind of breaking backwards compatibility now for devnet 7 testing with latest main.

**robocopsgonemad** 16:44
Good point that @RoboCopsGoneMad just

**jtraglia** 17:13
CL devs, how do these clarifications to validator custody requirement changes sound?
https://github.com/ethereum/consensus-specs/pull/4320

**dapplion** 17:43
This was probably discussed somewhere else, but can we just remove `MAX_REQUEST_BLOB_SIDECARS` and `MAX_REQUEST_DATA_COLUMN_SIDECARS` config values? I don't understand why they exist if you can just compute them from `MAX_REQUEST_BLOCKS`

**jtraglia** 17:50
Yeah we could remove these

**jtraglia** 19:58
https://github.com/ethereum/consensus-specs/pull/4322

**dmitriishmatko** 20:33
Maybe leave everything up to the implementation and not put too many implementation-specific recommendations in spec? Something like this:
```
A node SHOULD dynamically adjust its custody groups (without any input from the user) following any changes to the total effective balances of attached validators. The node SHOULD NOT advertise updated `custody_group_count` before `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` epochs are available in custody for this group count. 
```

**jtraglia** 23:51
This was sort of a requested change though. And I do believe this clarification is useful. See this thread: https://discord.com/channels/595666850260713488/1369325353243512905


### 2025-05-16

**__flcl** 08:31
Do you guys evict blob txs with high blob count (and all next ones with > nonce) if new fork has lower limits? What else would you take care of?

**franke0951** 09:03
Any progress yet dude? <@277500722655002624>

**g11tech** 09:57
i have further simplification proposal for `DataColumnSidecarsByRoot` request
https://github.com/ethereum/consensus-specs/pull/4323

feedback appreciated

**agnxsh** 10:27
so now what goes inside the dataColumnsByRoot method params?

**agnxsh** 10:27
i think you have not mentioned that

**agnxsh** 10:27
you mean, there's no single container anymore?

**agnxsh** 10:30
> hence don't need to keep repeating the same columns again and again for reach block root.
i think one can keep the `DataColumnsByRootIdentifier` container and still not repeat the same columns again and again

**agnxsh** 10:30
nowhere in `DataColumnsByRootIdentifier`, it means indices as all required indices?

**agnxsh** 10:33
which is, one can maintain a cache of column indices against a block root that was previously received against a request and can NOT include that later in `DataColumnsByRootIdentifier` indices

**agnxsh** 10:34
thereby not repeat the same columns against a block root? i maybe incorrect here as well, as it's greatly CL implementation dependent

**g11tech** 11:52
ok so request now looks like `{blocks: [roota,rootb,rootc], columns:[4,23]}`

and what is means is give column 4,23 for all the roots roota,rootb,rootc

so response be like:
`[DCS-roota-column4,DCS-roota-column23, DCS-rootb-Column4, DCS-rootb-column23, DCS-rootc-column4, DCS-rootc-column23]`

**agnxsh** 12:02
But this is also true

**jimmygchen** 12:44
Curious if any clients currently send data columns by roots containing multiple roots?

There's a *potential* disadvantage that it *might* be less flexible and if we end up wanting to implement random sampling strategies in the future, i.e. sample different columns for each block.

**g11tech** 12:49
if `DataColumnsByRootIdentifier` doesn't has columns they are just root. (I think i don't understand what you are saying)

**g11tech** 12:51
true however sampling will only happen on gossiped block for which it would still work. multiple roots are generally useful for syncing non finalized blocks

**agnxsh** 19:15
We do use multiple roots

**agnxsh** 19:19
Ok so when i referred to columns I meant column indices

**agnxsh** 19:21
> {blocks: [roota,rootb,rootc], columns:[4,23]}

we effectively store both roots and columns in a similar way internally in the BN, by columns i mean column indices 

Which helps us to create a DataColumnsByRootIdentifer of exactly the indices that we don’t necessary have received in a valid format before making a request.

**agnxsh** 19:21
I hope i could explain?

**agnxsh** 19:46
> sample different columns for each block.
we often do that


### 2025-05-17

**anderselowsson** 19:15
What's the prospect of accessing max blobs (or "blob_limit") specified in EIP-7892 on the EL, similar to a regular constant? It would be useful.


### 2025-05-19

**manunlp** 09:49
i have further simplification proposal

**corcoranwill** 14:47
https://github.com/ethereum/beacon-APIs/pull/524

Hi <@656728086410297356> just checking to see if this `beacon-api` spec covering `getBlobSidecars` is blocked by anything or if it can be merged

**francis.li** 15:46
It can be merged 🫡

**jtraglia** 15:53
Could I get some more eyes on this change? I would like to merge it soon.

**sibkatya** 17:13
`engine_getBlobsV2` metrics proposal:

`beacon_engine_getBlobsV2_requests_total` - Total number of engine_getBlobsV2 requests to an execution layer (Counter)
`beacon_engine_getBlobsV2_responses_total` - Total number of engine_getBlobsV2 successful responses from an execution layer (Couter)

Do we need to count null responses as well? They are considered to be a successful result.
https://github.com/ethereum/execution-apis/blob/main/src/engine/osaka.md#response-1

**nflaig** 17:25
what about just returning blobs, based on https://discord.com/channels/595666850260713488/1355219344011038912 there was a slight preference for that

**francis.li** 17:49
I don't have a preference, and iirc in last week's call, we kinda settled on merging it first and update if we get more push for this

**nflaig** 17:53
it would be good if people could signal on the PR in that case, or post a summary there of what was discussed

**francis.li** 17:55
I have been asking for that for quite some time 😅, I'll address the comments and post a summary there

**sibkatya** 17:56
which one?

**nflaig** 17:57
https://github.com/ethereum/beacon-APIs/pull/524

**sibkatya** 18:12
I feel it like they are two different places to observe and potentially different metrics. Engine API is more for inner testing and troubleshooting, for devnets. Beacon API is more for users, L2s, etc. We may ask <@412614104222531604> , what would you like to see/test?

**manunlp** 21:32
<@656728086410297356> added a comment on your PR, and also asked internally in the Arbitrum team to have their opinion about returning blobs instead of blob sidecars.


### 2025-05-20

**mariusvanderwijden** 13:00
I would like to discuss the metric namings, I don't think the proposed names are great

**mariusvanderwijden** 13:10
The following names are specced
```
get_blobs_requests_blobs_total
get_blobs_requests_blobs_in_blobpool_total
get_blobs_requests_success_total
get_blobs_requests_failure_total
```
I would prefer something like this:
```
engine_getblobs_requested
engine_getblobs_available
engine_getblobs_hit
engine_getblobs_miss
```
which would fit much better into the naming scheme that we have for our metrics, also it describes the actual metric and is less verbose

**mariusvanderwijden** 13:11
cc <@564345498471759890> <@836720546842148864>

**agnxsh** 13:13
Voting for the latter

**sibkatya** 13:29
I agree with that but would like to add an `execution` prefix as we categorize metrics into beacon for CL and execution for EL. And add `_total` (for counters) or `_seconds` (for histograms) in the end as recommended by the [prometheus naming standards](https://prometheus.io/docs/practices/naming/)

```
execution_engine_getblobs_requested_total
```
CL metic example:
```
beacon_engine_getBlobsV2_requests_total
```
cc <@1351272205555863614> 

<@412614104222531604> we need a repo for execution metrics specs to standardize them, open issues, discuss, etc.

I also wonder should we make it `beacon_engine_getBlobs_requests_total` and split on V1/V2 using labels? <@1351272205555863614> how do you do this on EL?

**sunnysidedj_42398** 13:46
<@360491619402776577> I think your proposed names are more concise and clean. I'd prefer to add `execution_` prefix for clarity between EL/CL as <@564345498471759890> suggested.

<@288990561279541248> and I are happy to implement/integrate the changes accordingly on ELs. We've been working on Geth, Reth, Nethermind, Besu and EthereumJS.

<@564345498471759890> We've been only considering V2 calls. Would it be useful to handle V1 as well?

**mariusvanderwijden** 13:47
The prefix should be added by the ingesting engine, not by the client itself imho

**sibkatya** 14:07
I tend to agree on V2 only if it doesn't make sense to monitor V1. Would like to hear from <@412614104222531604> and core developers

**sunnysidedj_42398** 16:57
Hi all,
We've just resumed our devnet testing from Sunnyside. The report: https://testinprod.notion.site/Sunnyside-Devnet-Updates-05-20-1f88fc57f5468034a397d29017942763?pvs=4.
Key findings:
* Reached `~50 blobs/block` repeatedly with Devnet-7 spec with a diverse mix of EL/CL combinations
* Supernodes were unstable at high blob loads - gaining more information regarding this
We will try to identify root causes of the issues we've found in this report and share to the teams. It'd be appreciated if you could have a look, ask questions and give feedback.


### 2025-05-21

**pawandhananjay** 01:48
do ELs support getBlobsV2 on devnet 7? i'm not seeing successful calls on any EL

**gtrintinalia** 02:21
besu yes

**hangleang.eth** 02:24
with geth, we often receive all blob sidecars response

**hangleang.eth** 02:53
also, we saw some ELs response with empty array instead of `null` as specified

**gtrintinalia** 06:16
I need some help to investigate an issue with grandine-besu-1 on devnet-7. CL sync does not progress with following error. Could anyone from Grandine to have a look?
`0x850f8e9a969d9a491e0dfb2f8731aa4d1e4466b40d0d7f80d2c3896a70d2f81a)
[2025-05-21T06:08:56.973+00:00] [INFO] [fork_choice_store::store] [peers: 0/100] imported beacon block (slot: 20798, 0x9f4f28cc302b90438673231dd5ab9a1e2822296af97b6b240d76f2d47907e903)
[2025-05-21T06:08:57.047+00:00] [INFO] [fork_choice_store::store] [peers: 0/100] imported beacon block (slot: 20799, 0xb9967b552509f4fc9d5e1f1d69d4724d21950ca295678b268be8e48439ac6f4d)
^[[B^[[B[2025-05-21T06:09:06.469+00:00] [WARN] [p2p::network] [peers: 0/100] error while initializing UPnP: IO error: Resource temporarily unavailable (os error 11)
[2025-05-21T06:09:06.469+00:00] [INFO] [eth2_libp2p::service] [peers: 0/100] UPnP not available, service: libp2p
[2025-05-21T06:09:06.480+00:00] [INFO] [metrics::server] [peers: 1/100] metrics server is listening on 0.0.0.0:5054
[2025-05-21T06:09:06.481+00:00] [INFO] [http_api::task] [peers: 1/100] HTTP server listening on 0.0.0.0:5052
[2025-05-21T06:09:06.483+00:00] [WARN] [p2p::sync_manager] [peers: 1/100] [Sync Peers: 1/1] could not find available peers to request data column sidecars
[2025-05-21T06:09:08.129+00:00] [WARN] [fork_choice_control::mutator] [peers: 7/100] block rejected (error: blob schedule is not defined, block root: 0x497203d115338ee45bd60c07c02bdd5f12b9d37261c07a7f3235370bed122586, origin: Requested(Some(PeerId("16Uiu2HAmTrdcGDTXnoHsgz78oNsU3AeKwDFfCAwCTP4aA6q3sHUi"))))
[2025-05-21T06:10:12.007+00:00] [INFO] [eth1_api::tasks] [peers: 46/100] updated capabilities for eth1 endpoint: http://snooper-engine:8561/` <@&898338229407870986>

**sauliusgrigaitis** 06:19
looks like an issue with blobs schedule. <@498331483732312075>

**hangleang.eth** 06:21
yeah, maybe <@412614104222531604> spin with the wrong image

**barnabasbusa** 06:21
there is no blob schedule on devnet 7

**hangleang.eth** 06:22
it should be peerdas-devnet-7 branch

**barnabasbusa** 06:22
I’m using ethpandaops/grandine:hangleang-peerdas-fulu-feb531c

**barnabasbusa** 06:23
how come no other clients complained

**hangleang.eth** 06:23
ahh! that image with BPO

**barnabasbusa** 06:23
interesting

**barnabasbusa** 06:23
I’ll switch it

**barnabasbusa** 06:23
don’t really get it why it worked for everyone else lol

**hangleang.eth** 06:23
i guess others are using the devnet-7 branch

**barnabasbusa** 06:24
ah yes

**barnabasbusa** 06:24
I might have accidentally bumped it

**gtrintinalia** 06:24
Thank you!

**gtrintinalia** 06:25
I also need help with lighthouse-besu-1. Node does not progress with: 
`May 21 06:24:46.004 DEBUG Syncing new finalized chain                   id: 2283, component: "range_sync"
May 21 06:24:46.007 INFO  Sync state updated                            old_state: Evaluating known peers, new_state: Syncing Finalized Chain, service: "sync"
May 21 06:24:54.001 INFO  Syncing                                       peers: "48", distance: "62506 slots (1 week 1 days)", est_time: "--" 
May 21 06:24:54.001 WARN  Syncing deposit contract block cache          est_blocks_remaining: "initializing deposits" 
May 21 06:24:54.780 DEBUG Chain removed                                 id: 2283, sync_type: Finalized, reason: ChainFailed { blacklist: false, failing_batch: Epoch(691) }, op: "RPC error", component: "range_sync"
May 21 06:24:54.782 INFO  Sync state updated                            old_state: Syncing Finalized Chain, new_state: Evaluating known peers, service: "sync"
May 21 06:24:54.786 DEBUG Syncing new finalized chain                   id: 2513, component: "range_sync"
May 21 06:24:54.788 INFO  Sync state updated                            old_state: Evaluating known peers, new_state: Syncing Finalized Chain, service: "sync"
May 21 06:24:58.725 WARN  Execution endpoint is not synced              endpoint: http://snooper-engine:8561/, auth=true, last_seen_block_unix_timestamp: 1747058616 
May 21 06:24:58.725 ERROR Error updating deposit contract cache         retry_millis: 60000, error: "Failed to get remote head and new block ranges: EndpointError(FarBehind)" `

**barnabasbusa** 06:48
Rolling back grandine to a158027

**barnabasbusa** 06:48
Might have to start fresh tho

**barnabasbusa** 10:11
<@491624610215886849> <@688748669268132001> <@466006586477772831>

**jimmygchen** 11:23
Thanks, we'll take a look!

**jimmygchen** 13:54
I also need help with lighthouse-besu-1

**sunnysidedj_42398** 14:35
Any further comments from others? Otherwise, I will take the new names into implementation!

**sibkatya** 14:38
My proposal is `execution_engine_getblobsV2_requested_total`

**mariusvanderwijden** 14:39
I don't think we should prefix ourselves with the client type that we belong to. This should be done by the ingestion engine

**sunnysidedj_42398** 14:40
Yeah, I've been looking at the prefixes with existing metrics and they seem to be added outside of client code.

**sunnysidedj_42398** 14:41
But for the definition the name should be prefixed with `execution`

**mariusvanderwijden** 14:43
Okay 👍

**sunnysidedj_42398** 15:22
CL GetBlobsV2 Request Frequency

**barnabasbusa** 15:23
I've no preference for naming. Client devs should have input. I'll use whatever is available.

**sibkatya** 15:27
we need a repo for execution metrics 🙏

**barnabasbusa** 15:28
<@199561711278227457> can you make it

**parithosh** 15:32
Dont have the rights to 😦
you'll have to create a devops issue for it

**sibkatya** 17:37
<@412614104222531604> are diff. ingress users ok? Or should be devnet-7 only?
[attachment: Screenshot_2025-05-21_at_19.35.23.png]


### 2025-05-22

**hangleang.eth** 04:12
the network is back at 100% participation rate 🔥

**agnxsh** 09:20
How tho

**agnxsh** 09:20
The besus all synced back?

**agnxsh** 09:21
Or did they check point synced

**barnabasbusa** 09:22
besu forward synced

**sibkatya** 13:03
New Metrics from the beacon metrics specs. Focus on backfill and getBlobsV2.
Please integrate the following metrics into your code:
```
beacon_custody_groups (Gauge)
beacon_custody_groups_backfilled (Gauge)
beacon_engine_getBlobsV2_requests_total (Counter)
beacon_engine_getBlobsV2_responses_total (Counter)
beacon_engine_getBlobsV2_runtime_seconds (Histogram)
```
https://github.com/ethereum/beacon-metrics/pull/14


### 2025-05-23

**sunnysidedj_42398** 04:36
[Grandine] High column processing failures on an instance

**sunnysidedj_42398** 05:06
[Lighthouse] High column reconstruction time

**parithosh** 07:25
Any objections to archiving this channel and moving over all discussions to `interop`?

**hangleang.eth** 07:35
I don’t have permission on interop channel

**parithosh** 07:40
that should be fixed 🙂
i can setup perms such that everyone who has been active here can also post on interop


### 2025-05-26

**corcoranwill** 01:17
fyi: i have a conflict in the morning and won't be able to attend ACDT

**sauliusgrigaitis** 08:02
<@412614104222531604> <@199561711278227457> could you give the dockerfile that you use to build ethpandaops/grandine:hangleang-peerdas-fulu ?

**barnabasbusa** 08:06
https://github.com/ethpandaops/eth-client-docker-image-builder/tree/master/grandine

**sauliusgrigaitis** 08:07
And you don't set any extra environment variables when you run Grandine on devnets?

**barnabasbusa** 08:11
we do set it during runtime

**barnabasbusa** 08:11
do you need it during build and runtime both?

**barnabasbusa** 08:11
`'hangleang/grandine/peerdas-devnet-7': 'RUST_MIN_STACK=5242880',`

**barnabasbusa** 08:11
we set this up a while ago

**barnabasbusa** 08:11
didn't know its still needed

**sauliusgrigaitis** 13:49
We  have a strange issue, we can reproduce that stackoverflow issue only with your built docker images. If we build the binary locally, we can't reproduce the issue. Any chance you guys try to build docker image with `cross`?  That's how I build images with cross:
```
cross build \
    --bin grandine \
    --target x86_64-unknown-linux-gnu \
    --features default-networks \
    --profile compact

docker buildx build \
    --file Dockerfile.cross \
    --platform linux/amd64 \
    --push \
    --tag sifrai/grandine:stable-amd64-$TAG \
    ./target/x86_64-unknown-linux-gnu/compact/
```

You may need to adjust `Dockerfile.cross` file for your needs.

**barnabasbusa** 13:50
we dont use cross

**barnabasbusa** 13:50
we use native cpus and not doing any cross compilation

**sauliusgrigaitis** 13:52
that's ok, but can you try to build with `cross`, we just don't have more idea how to debug it, because we simply can't reproduce with local builds. It's going to take ages if we debug with your built images, so we would like to try `cross` and maybe it will make the issue dissapear.

**barnabasbusa** 13:58
not super easily

**barnabasbusa** 13:58
We would need to re-write our image builder tool to use cross instead of docker build

**barnabasbusa** 13:59
can you provide a docker image?

**sauliusgrigaitis** 13:59
what is the process now? Do you build images for all the teams?

**barnabasbusa** 13:59
yes

**barnabasbusa** 14:00
using this repo: https://github.com/ethpandaops/eth-client-docker-image-builder

**sauliusgrigaitis** 14:02
yea, if will not find another way to reproduce, then we will provide our built images so you can try on the servers in order to reproduce it.


### 2025-05-27

**pawandhananjay** 01:38
We have a working bpo compliant PR here https://github.com/sigp/lighthouse/pull/7521
should be merged to unstable soon'ish but can use this before the fulu fork if it hasn't been merged 
cc <@412614104222531604>

**hangleang.eth** 04:15
with bpo, we're no longer have max blobs fulu, curious how other clients calculate max blobs post-fulu and pre-bpo? are you using max blobs electra or min of all bpo max blobs?

**hangleang.eth** 04:16
reference to fusaka-devnet-0 blob schedule https://discord.com/channels/595666850260713488/892088344438255616/1376525150069067848

**pawandhananjay** 04:16
we are using max blobs electra. But i think we should have a `max_blobs_per_block_fulu` and then start the blob schedule.

**hangleang.eth** 04:20
ohh! then we might on a different fork once fulu activated

**hangleang.eth** 04:22
maybe not, since min of all bpo max blobs is 9 same as electra

**hangleang.eth** 04:22
i agree, we should have `max_blobs_per_block_fulu` to handle the case

**barnabasbusa** 05:12
yes it’s been rolled out

**barnabasbusa** 05:12
cc <@592004585506340885>

**barnabasbusa** 11:16
https://dora.peerdas-devnet-7.ethpandaops.io/slots/filtered?f=&f.missing=2&f.orphaned=1&c=50&d=1+2+3+4+5+6+7+8+9+10+17+11 <@498331483732312075> <@777935002263617576> <@277500722655002624>

**hangleang.eth** 11:46
it failed to sync after integer overflow crash

**jtraglia** 12:10
If we don’t backport the blob schedule to Deneb, we can replace the default case (min of all limits) with the Electra limit. I don’t think it makes sense to define a Fulu limit and a blob schedule.

**sauliusgrigaitis** 12:38
can you try to pass `--disable-quic`?

**parithosh** 12:41
Could we please move all discussions from here to the interop channel (https://discord.com/channels/595666850260713488/892088344438255616). I'll be archiving this chat in an hour or so.

**barnabasbusa** 12:42
this is devnet 7 related

**sauliusgrigaitis** 12:42
no, it mainly become Grandine's chat now, I like it as it is.

**barnabasbusa** 12:42
As long as devnet 7 is still alive, I would leave this channel alive

**barnabasbusa** 12:42
once devnet 7 is killed, we can kill this channel

**barnabasbusa** 12:43
on all nodes or that one only?

**sauliusgrigaitis** 12:43
the ones that crashes with integere overflow

**barnabasbusa** 12:46
done

**sauliusgrigaitis** 12:47
thanks, let me know does it turn into healty node

**barnabasbusa** 12:55
you tell me.

**sauliusgrigaitis** 13:51
Looks like all Grandine nodes are proposig.

**parithosh** 16:51
Peerdas-devnet-7 sync test results (all supernodes, checkpoint sync was used):
- Teku-nethermind: Synced
- Nimbus-nethermind: Synced
- Teku-reth: Synced
- Prysm-reth: Synced
- Lighthouse-reth: Synced (downloading historic blocks)
- Nimbus-geth: Synced
- Prysm-geth: Synced

- Grandine-nethermind: Syncing
- Prysm-nethermind: Syncing (and for some reason the "current difference" number keeps oscillating)
- Lodestar-nethermind: Syncing
- Nimbus-reth: Syncing (backfill underway)
- Grandine-reth: Syncing
- Lodestar-reth: Syncing
- Grandine-geth: Syncing
- Lodestar-geth: Syncing

- Lighthouse-nethermind: Not syncing, had peers and synced till a certain height then it couldn't find peers
- Teku-geth: ERROR (error pre-samping block ... not on canonical chain)
- Lighthouse-geth: Synced (BUT ERROR Backfill sync failed to start)

**parithosh** 16:51
So there's clearly sync related work to be done 😄

**parithosh** 16:52
I'll update the stats again tomorrow and maybe build something to make this more visible easily.

**jtraglia** 17:30
I've closed the PR which backports the blob schedule to deneb. And I've made a new PR which simplifies the blob schedule & getter function: https://github.com/ethereum/consensus-specs/pull/4341

**pawandhananjay** 17:56
which lh-geth has the backfill issue?

**parithosh** 18:05
I just spun one up locally to test, so you cant access it unfortunately

**parithosh** 18:05
try syncing it yourself maybe?


### 2025-05-28

**barnabasbusa** 07:39
We plan to shut down peerdas-devnet-7 in a few hours. Please let us know if you are opposing this.

**tuyen4818** 08:44
in lodestar we have an issue of incorrect `message-id` computed leading to very low gossip score due to p7, I'm curious if any clients team have the same issue? it's noted here https://github.com/ChainSafe/lodestar/issues/7879#issuecomment-2914795390
the `message-id` function has been stable for years and I checked that it works fine till deneb, not sure how can it happen only with `data_column` topics

**parithosh** 09:05
oh pls check with me before you do, I haven't analyzed the sync test since last night

**parithosh** 10:20
over 12h later:
Peerdas-devnet-7 sync test results (all supernodes, checkpoint sync was used):
Teku-nethermind: Synced (i cant make sense of this msg though: `completed: 166512, errored: 1550906,  total pending: 0, active pending: 0, new active`)
Nimbus-nethermind: Synced,
Prysm-nethermind: Synced,
Lighthouse-nethermind: Synced,
Teku-reth: Synced,
Prysm-reth: Synced,
Nimbus-reth: Synced,
Teku-geth: Synced,
Prysm-geth: Synced,
Lighthouse-geth: Synced,

Grandine-nethermind: Syncing,
Lodestar-nethermind: Syncing,
Grandine-reth: Syncing,
Lighthouse-reth: Syncing (it was synced before, now its unsynced and catching up)
Lodestar-reth: Syncing,
Grandine-geth: Syncing,
Lodestar-geth: Syncing,


Nimbus-geth: Crashed (logs attached)
[attachment: nimbus-sync-peerdas-devnet-7.log]

**parithosh** 10:21
My TLDR for the sync tests:
- Grandine/Lodestar are unable to sync to head, this should be easily reproducible
- Lighthouse-reth is likely a one-off, but maybe some hidden peering bug? I am running like 20 nodes on one IP, so it could just be random

**parithosh** 10:21
I will remove the nodes now, i dont think more time will change anything at this point. ANNNDD i think we need to think about how to speed up sync, most nodes sync up fast but clearly waiting more time helped the others.

**manunlp** 10:51
Also, I think a full node should be able to sync even if it has some columns not costodied by any of its peers. (Very bad situation, but it may happen in very degraded network.)
Aka, a node should be able to sync in the "perfect peerdas" kurtosis configuration.

**parithosh** 10:53
Are we fine with deleting peerdas-devnet-7 then? we can continue the sync tests with a nicer tool on fusaka-devnet-0

**agnxsh** 10:55
Basically reconstruct while syncing right?

**manunlp** 10:55
yeah

**sibkatya** 14:13
Grandine's enormous splashes on gossipsub <@498331483732312075> , in case it might be useful
[attachment: Screenshot_2025-05-28_at_16.02.17.png]

**hangleang.eth** 14:17
Do we have any Erigon pairs synced yet?

**hangleang.eth** 14:17
Will look into that, thanks

**hangleang.eth** 14:20
one thing to noted, it is not only gossipsup. I will refine the metrics placements

**sibkatya** 14:26
would be great to update the latest ones as well. To look into getBlobsV2
https://github.com/ethereum/beacon-metrics/pull/14


### 2025-05-29

**tuyen4818** 06:47
I found an issue in lodestar's  sha256`digest()` function
I notice the only client that sometimes has the same `message-id` to lodestar is grandine so maybe an issue there, if you want to double there cc <@498331483732312075> 
(but sometimes the same grandine node returned the same `message-id` to other clients so it's confusing ..)

**stealth.gecko** 10:11
Hi. I'm trying to setup a beacon rpc with lodestar. Here's my command ```bash
sudo docker run -d --network=host --restart=no \
    -v "/home/muhitrhn/jwt.hex:/jwt.hex" \
    -v "/home/muhitrhn/.lodestar:/data" \
    "chainsafe/lodestar:latest" \
    beacon \
    --network=sepolia \
    --dataDir=/data \
    --jwtSecret=/jwt.hex \
    --listenAddress=0.0.0.0 \
    --port=9000 \
    --discoveryPort=9000 \
    --checkpointSyncUrl=https://lodestar-sepolia.chainsafe.io \
    --enr.ip="34.71.222.126" \
    --enr.tcp=9000 \
    --rest \
    --rest.address=0.0.0.0 \
    --rest.port=4000 \
    --rest.namespace="*" \
    --execution.urls=https://ethereum-sepolia-rpc.publicnode.com \
    --targetPeers=160 \
    --discv5=true \
    --logLevel=debug \
    --logFile=/data/lodestar.log \
    --logFileLevel=debug```
I'm getting errors in the attachment. Any help please?
[attachment: message.txt]

**hangleang.eth** 11:06
incorrect message-id from digest()

**sibkatya** 11:39
Hey there, the better place to address this is the Chainsafe discord. Seems like EL connection issue.

**__flcl** 13:05
Locally 48/72 blobs network finalizes without lots of orphaned, teku as cl. One accepted 72 blobs block was proposed by reth. On average it's like 25 blobs.

**__flcl** 13:07
It was finalizing even with 6sec slot, but had lots of orhpans, like 50%

**__flcl** 13:10
Hm in case of a small network, there is 1 hop. But what if we make a circle from nodes so they see just two neighbors? Can help to test more real case in a small network ig

**barnabasbusa** 21:53
Peerdas-devnet-7 is going down tonight. All future testing should be moved to fusaka devnet 0


### 2025-05-30

**barnabasbusa** 08:23
[attachment: Screenshot_2025-05-30_at_10.23.00.png]

**parithosh** 08:29
Since peerdas-devnet-7 is not archived, please move all conversations to the interop chat (https://discord.com/channels/595666850260713488/892088344438255616). I'll be archiving this channel.

