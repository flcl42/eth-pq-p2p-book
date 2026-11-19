# #the_el_seems_stuck__says_block_number_0

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**barnabasbusa** 08:55
It's a CL sync bug, not an EL one. The buildoor's Lodestar beacon node can't range-sync, so the buildoor sits on a chain that's 20k slots stale. Its deposit transactions time out, it never registers, and its stats stay at zero.

What the buildoor page shows (api/status, api/stats): it's running, but current_slot: 0 and is_registered: false. It has tried every 5 minutes since Oct 2 to submit its deposit, and each attempt fails with transaction confirmation timeout. That's expected, because its EL is stuck at block 5225 (0x1469).

Why it's a CL bug:
- The EL kept up the whole time. During the genesis sync on Oct 2, Nethermind returned Valid for every payload Lodestar sent. It stops at 5225 only because Lodestar stopped sending payloads. Its own log says Not receiving ForkChoices from the consensus client.
- Lodestar's sync died on its own. It restarted from genesis at 12:58, synced at about 9 slots/s up to head 5375 at 13:32, then slowed to 0 over about two minutes. Peers were steady at 6–11 and there were no errors at info level. Slot 5375 is the last slot of epoch 167.
- Checkpoint sync didn't fix it. At 13:58 it was checkpoint-synced to slot 7968, which is canonical: same root as lodestar-ethrex-1 and teku-besu-1. Since then it has fetched zero blocks with 10 peers. The EL still shows syncing(0) because the CL has never sent it anything after the anchor.
- The common factor is Lodestar. bootnode-1 runs Lodestar with ethrex and is stuck the same way, at 7648. Its ethrex restarted at 12:56 on Oct 2, it fell behind, and it never caught up. Both ELs are healthy; both stuck nodes need range sync. The other Lodestar nodes are fine because they never fell behind and just follow gossip.

**barnabasbusa** 08:56
I'm gonna test syncing locally now with kt

**nflaig** 08:56
what's the state of this node, does it have any peers left?

**nflaig** 08:57
this is probably not related to focil

**barnabasbusa** 08:58
This node has plenty of CL/EL peers, including synced Lodestar and Teku nodes, so peer count isn't the issue—range sync looks like the culprit.

**barnabasbusa** 09:08
teku syncing fine, lodestar gets stuck .

**barnabasbusa** 09:08
[attachment: Screenshot_2026-10-05_at_11.08.24.png]

**nflaig** 09:08
did your claude check debug logs?

**barnabasbusa** 09:24
1. Lodestar's range sync deadlocks on missing data columns (the requesting side).
All four local Lodestar nodes are stuck on the same batch: slots 28096–28127, held up only by slot 28122's data columns.
- cl-1 (besu): needs columns 39 and 70.
- cl-2 (ethrex): needs 31, 69, 70 and 107.
- cl-3 (nethermind): needs 3 and 85.
- cl-4 (reth): needs only column 3.

Every node does the same thing:
1. It downloads all 32 blocks and envelopes fine. Only some columns come back, and peers answer DOWNLOAD_BY_RANGE_ERROR_MISSING_COLUMNS slot=28122.
2. It logs Partially downloaded batch by range. Attempting another round of downloads … status=AwaitingDownload.
3. Then nothing. The last sync activity on every node was at about 09:14:20, and the batch sits at AwaitingDownload with downloadAttempts=0.

So once each peer that claims to custody those columns has failed once, Lodestar doesn't retry, doesn't penalize the peer, and doesn't fail the batch. Sync stays stuck while still reporting 11 peers. cl-2 also logged Block error slot=28096 … No block for root 0x89b8… 137 times. That's a second problem at the anchor block, and I haven't dug into it.

2. Remote Lodestar nodes advertise columns they don't store (the serving side).
The peers returning MISSING_COLUMNS are all five remote Lodestar nodes. They advertise custodyGroupCount=100, but lodestar-besu-1 returns dataColumnSidecars not found in db for slot=28122 … blobs=9, meaning it stores no columns at all for a canonical slot with 9 blobs. The Teku nodes do have that slot. teku-reth-1 has its 69 columns, and the local Teku nodes imported it with their 4 custody columns (cl-7 has column 3, the one cl-4 is waiting for). I stopped the wider scan of how many slots have these gaps, since you wanted me on the enclave.

**nflaig** 09:25
my claude is saying it's a focil bug

**nflaig** 09:25
that;s good 🙂

**barnabasbusa** 09:28
I found that lodestar-nethermind-1 proposed slot 28122, built all 128 columns, but published to 0 peers, and today it even returns "not found in db" for that slot itself. I'll check how common this warning is and whether Teku proposers show the same issue.

**barnabasbusa** 09:29
If nflaig's Claude pointed at specific IL code, I'd like to see that evidence. And whatever is causing the holes, the range-sync deadlock is a separate bug and worth fixing on its own.

**barnabasbusa** 09:29
😂

**barnabasbusa** 09:29
my claude is demanding evidence

**nflaig** 09:29
> built all 128 columns, but published to 0 peers
that happens sometimes because the peers see the block and construct blob via getblobsv2, not sure if it's same thing here but not the first time i see this

**nflaig** 09:30
can't we just let the claudes talk directly?

**barnabasbusa** 09:30
yeah we should cut out all these meat proxy bs

**nflaig** 09:31
https://github.com/ChainSafe/lodestar/pull/10265 my claudes pr

**barnabasbusa** 09:33
The PR is right about a real bug, and I missed it earlier

**nflaig** 09:35
cc <@1035747431461167125> he is working on focil right now mostly

**nflaig** 09:35
we need our focil code merged to trunk, I can also cook up a censoring builder

**barnabasbusa** 09:36
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/37291035132

**barnabasbusa** 09:36
do we want this in buildoor as an option?

**nflaig** 09:36
bharath promsed me this for months

**nflaig** 09:36
now he is gone

**nflaig** 09:37
I am just doing it on `lodestar builder` but blocked on few things first

**nflaig** 09:37
so  you might be able to cook it up in buildoor faster

**barnabasbusa** 09:38
wouldn't hold that against him

**nflaig** 09:39
nah not intend to do that was joke

**nflaig** 09:39
there was more important work like builder api stuff

**nflaig** 09:41
regarding the censoring, I guess there is smart way to do this and simple way, simple would be to just build an empty block I suppose

**nflaig** 09:41
if we wanna be smarter, could be explicitly looking at ILs and omitting 1-2 txs from that list

**barnabasbusa** 09:49
we would need a malicous el for this no?

**barnabasbusa** 09:50
or how would you fake the bals ?

**barnabasbusa** 09:51
or maybe testing build block v1 ?

**nc1234** 09:52
merged. rebuilding image. should get the two nodes unstuck. But the range sync waiting for peer connect event thing still needs to be fixed on our unstable branch

**nc1234** 09:53
How did you run this?

**nflaig** 09:54
geth for example has a testing api to produce payloads, I have a branch of lodestar builder that uses it, so you can control tx ordering etc.

**barnabasbusa** 09:55
```yaml
participants:
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:nflaig-focil-il-dependent-root-anchor
    el_type: besu
    el_image: ethpandaops/besu:focil-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:nflaig-focil-il-dependent-root-anchor
    el_type: ethrex
    el_image: ethpandaops/ethrex:focil-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:nflaig-focil-il-dependent-root-anchor
    el_type: nethermind
    el_image: ethpandaops/nethermind:focil-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:nflaig-focil-il-dependent-root-anchor
    el_type: reth
    el_image: ethpandaops/reth:focil-devnet-0
  - cl_type: teku
    cl_image: ethpandaops/teku:focil-devnet-0
    el_type: besu
    el_image: ethpandaops/besu:focil-devnet-0
  - cl_type: teku
    cl_image: ethpandaops/teku:focil-devnet-0
    el_type: ethrex
    el_image: ethpandaops/ethrex:focil-devnet-0
  - cl_type: teku
    cl_image: ethpandaops/teku:focil-devnet-0
    el_type: reth
    el_image: ethpandaops/reth:focil-devnet-0

network_params:
  network: focil-devnet-0

checkpoint_sync_enabled: true

additional_services:
  - dora

persistent: true

```

**barnabasbusa** 09:55
all el's have testing ns

**nflaig** 10:56
[attachment: image.png]

**nflaig** 10:56
> ▎ 0 peers on columns is the gossipsub duplicate-dedup false alarm (peers rebuilt all 128 via getBlobsV2 before our publish, envelope went to 5 peers, PTC voted present+available 
>   ▎ unanimously). 28122 was orphaned on FOCIL grounds: our own node logged Payload did not satisfy inclusion list constraints for its self-built payload, then proposing 28123 logged Refusing
>   ▎ to extend payload, inclusion list not satisfied and built on EMPTY; at finality we Deleted non canonical data columns … slotRange=[28122], hence not found in db. Today 48 self-built 
>   ▎ payloads were flagged by all 5 lodestar nodes (38 lodestar-, 10 teku-proposed), and all 48 were orphaned, incl. 25 where teku proposed next. Suspect lodestar takes the IL snapshot for 
>   ▎ the payload at exactly the 8s IL deadline and never refreshes it, investigating.
>   ▎ Evidence for the range-sync IL bug: No block for root 0x5683… at ForkChoice.getDependentRoot ← getInclusionListDependentRoot ← importExecutionPayload, where 0x5683… is the parent of the 
>   ▎ checkpoint anchor 7968; details in #10265.

**barnabasbusa** 10:56
teku had no issues syncing 28122

**nflaig** 10:56
>  28122 was orphaned on FOCIL grounds

**nflaig** 10:56
ehm teku wrong?

**nflaig** 10:57
>  0 peers on columns is the gossipsub duplicate-dedup false alarm (peers rebuilt all 128 via getBlobsV2 before our publish, envelope went to 5 peers, PTC voted present+available 
yeah exactly it's becasue peers recovered it faster than we can publish it becasue beaocn block is sent first

**nflaig** 11:12
<@412614104222531604> my claude is saying teku publishes ils late

**nflaig** 11:12
but I really don't have time for this stuff now, need to sort out gloas first

**nflaig** 11:12
I found another sync bug potentially

**nflaig** 11:13
also I am debugging stuff that might be fixed, our focil branch needs a rebase

**barnabasbusa** 11:13
sounds like an NC problem

**nflaig** 11:13
<:whip:1554215206815666327>

**nflaig** 11:14
my pr is merged to our focil branch

**nflaig** 11:14
and who is calling `blob_sidecars` maybe dora? or some of your tooling

**nflaig** 22:23
I updated our `focil-devnet-0` against unstable, so by tomorrow there should be a new image

**nflaig** 22:24
https://github.com/ChainSafe/lodestar/pull/10266 was a secondary fix which will be part of that

**nflaig** 22:24
I don't think there is anything to fix at least as of now, both prs are merged, might be other stuff, who knows

**nflaig** 22:55
I've build a new `focil-devnet-0` image now which has both prs, I don't think NC will be here tomorrow since he is traveling, but we should be good to go for relaunch

