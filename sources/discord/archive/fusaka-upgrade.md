# #fusaka-upgrade

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2025-12-02

**protolambda** 19:05
hello world

**potuz** 20:18
Is this where the non-security party will be? Trying to find a one centralized place to follow and not be in 1000 channels at the same time like every fork

**potuz** 20:19
<@412614104222531604> can you commit pandaops to be here? 😬

**ralexstokes** 21:34
this channel is created reflecting our upgrade incident response doc here: https://github.com/ethereum/pm/blob/master/Fusaka/fusaka-mainnet-plan.md#communication-channels

**ralexstokes** 21:34
the main purpose is just to have a single high-signal async place we can use if needed

**ralexstokes** 21:35
e.g. check out <#1369340532828012684> for an example

**ralexstokes** 21:35
this channel will be archived once the upgrade is deemed successful

**ralexstokes** 21:35
i'll also be posting status updates in <#595701770034872362> as the fork unfolds

**potuz** 23:26
cc <@363800010518822915>


### 2025-12-03

**parithosh** 10:32
Can confirm we’ll all be here (memes might be elsewhere though)

**potuz** 12:10
Cc <@1394302418661015606>

**spencer_tb** 17:03
All our `eth_config` tests on all ELs are passing ✅ (versions on the blog post):
```
reth/v1.9.3-27a8c0f/x86_64-unknown-linux-gnu
erigon/3.3.0/linux-amd64/go1.25.4
besu/v25.11.0/linux-x86_64/openjdk-java-21
Nethermind/v1.35.3+d9febbce/linux-x64/dotnet9.0.10
Geth/v1.16.7-stable-b9f3a3d9/linux-amd64/go1.24.9
```
So all EL clients are configured with:
```
current: Prague
next: Osaka
last: BPO2
```

After/at the fork we will run again to confirm the following (and similarly after each BPO):
```
current: Osaka
next: BPO1
last: BPO2
```

**potuz** 21:34
are we going to have an audio call here or moving somewhere else for sync comms?

**potuz** 21:43
ok joined the ethstaker thing, but it'd be nicer to have a core dev audio channel spun up quickly in case of trouble

**mariusvanderwijden** 21:43
We will probably use the party lounge if somethings looking weird

**mariusvanderwijden** 21:43
Or share a private link

**potuz** 21:46
```
Dec 03 18:42:47 chiral beacon-chain[93932]: time="2025-12-03 18:42:47.00" level=debug msg="Topic Parameters for /eth2/cc2c5cdb/data_column_sidecar_82/ssz_snappy" FirstMessageDeliveriesCap=23 FirstMessageDeliveriesDecay=0.9928302477768374 FirstMessageDeliveriesWeight=1 InvalidMessageDeliveriesDecay=0.9971259067705325 InvalidMessageDeliveriesWeight=-140.4475 MeshFailurePenaltyDecay=0.9716279515771061 MeshFailurePenaltyWeigh>
Dec 03 18:42:47 chiral beacon-chain[93932]: time="2025-12-03 18:42:47.00" level=info msg="Subscribed to" prefix=sync topic="/eth2/cc2c5cdb/data_column_sidecar_82/ssz_snappy"
Dec 03 18:42:47 chiral beacon-chain[93932]: time="2025-12-03 18:42:47.00" level=debug msg="Topic Parameters for /eth2/cc2c5cdb/data_column_sidecar_84/ssz_snappy" FirstMessageDeliveriesCap=23 FirstMessageDeliveriesDecay=0.9928302477768374 FirstMessageDeliveriesWeight=1 InvalidMessageDeliveriesDecay=0.9971259067705325 InvalidMessageDeliveriesWeight=-140.4475 MeshFailurePenaltyDecay=0.9716279515771061 MeshFailurePenaltyWeigh>
Dec 03 18:42:47 chiral beacon-chain[93932]: time="2025-12-03 18:42:47.00" level=info msg="Subscribed to" prefix=sync topic="/eth2/cc2c5cdb/data_column_sidecar_84/ssz_snappy"
```

**potuz** 21:46
Looking good here

**potuz** 21:49
Dec 03 18:49:00 chiral beacon-chain[93932]: time="2025-12-03 18:49:00.92" level=debug msg="Received blob sidecar gossip" blockRoot=0x24f825d13a58c2aef66786519c48477b475672506538a610441d17d405889f2b index=8 kzgCommitment=0xc00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 prefix=sync proposerIndex=1528911 sinceSlotStartTime=1.917561384s slot=13164543 validationTime=10.922372ms

**potuz** 21:50
Lots of bad ones though
```
Dec 03 18:49:44 chiral beacon-chain[93932]: time="2025-12-03 18:49:44.81" level=debug msg="Received message from outdated fork digest 0xad532ceb" prefix=sync topic="/eth2/ad532ceb/beacon_aggregate_and_proof/ssz_snappy"
```

**tersec** 21:51
beaconcha.in stuck
[attachment: 2025-12-03T2151125104784480000.png]

**mariusvanderwijden** 21:52
Geth"s blsync also stopped working

**cskiraly** 21:52
My blsync node too

**inspector.butters** 21:52
https://beaconcha.in/ is dead. whats the alternative?

**qu0b** 21:52
https://light-mainnet.beaconcha.in/

**agnxsh** 21:52
Thanks

**mariusvanderwijden** 21:53
Looks like forgot to update blsync

**qu0b** 21:53
also <https://lab.ethpandaops.io/ethereum/live>

**potuz** 21:54
something looks wrong with justification

**potuz** 21:54
nvm

**potuz** 21:55
peering is good that was my worry

**pawandhananjay** 21:57
what's blsync?!

**ralexstokes** 21:57
geth cl light client

**felix314159_** 21:57
all eth_config responses are good

**raulvk** 22:00
fork digest rotated cleanly
[attachment: image.png]

**matthewkeil** 22:00
<@808969530608451584> hi dude. can you DM me when you get a second

**matthewkeil** 22:00
curious what node pair you were running on the livestream.  looked like lodestar

**pk910** 22:02
yea, it was lodestar 🙂

**pk910** 22:03
with a huge grep filter on top to filter out js exceptions and errors from RPC calls - but let's not talk about that 😂

**matthewkeil** 22:05
wanted to ask a couple questions.  can you DM me?

**nflaig** 22:06
we were curious why your node tried to propose a block for slot 13164556, what kinda of experiment are you running over there?

**samcm** 22:13
we build (and throwaway) blocks each slot for every EL/CL combo - the data ends up here: https://lab.ethpandaops.io/xatu/locally-built-blocks

**samcm** 22:13
It's to catch the Sepolia Pectra case where some client combos couldn't build blocks 🙂

**parithosh** 22:23
Anyone have any loose threads that need pulling? or are we looking good?

**greystroke** 22:24
Looks like we lost slot ~7% participation. In ethstaker discord, many reporting lighthouse dropped peers and some had to restart client.  Reports of ENR updating msgs. Also some reports of Obol clusters missing some slots.
[attachment: image0.jpg]

**raulvk** 22:24
column first seen timing from Xatu nodes, looking good with only 2-3 slots cutting in a bit tight (3s into the slot)
[attachment: image.png]

**ralexstokes** 22:40
let's leave this open for a bit longer, but it looks like things went pretty smoothly

**ralexstokes** 22:40
congrats everyone on this upgrade, it was a _huge_ lift to get here and we did something really important for ethereum today

**kalo9480** 22:54
Can you pinpoint those validators/clusters? We are monitoring all slots and have not seen such?

**greystroke** 22:59
Falcon per enkido in https://discord.com/channels/694822223575384095/694822223575384099/1445911888021028896
Looks like it just a cluster member who doesn't upgrade,  false alarm🙄

**agnxsh** 22:59
i don't see anything here tho
[attachment: image.png]

**greystroke** 23:01
Looks like beaconcha.in revised the participation rate up to ~95-96%

**agnxsh** 23:01
weird

**agnxsh** 23:01
97.69 now

**agnxsh** 23:01
and climbing

**greystroke** 23:03
It odd the old ones were revised up.  Looks like between lagging operators updating and peers lost being reaccquried, it recovering quickly

**parithosh** 23:17
probably their UI just refreshing to account for late attestations

**fredrik** 23:22
yes this happens frequently


### 2025-12-04

**jtraglia** 03:25
Did participation drop by ~20% or am I misinterpreting this?
[attachment: image.png]

**tersec** 03:27
lots of missed slots too

**hangleang.eth** 03:55
and lots of orphaned blocks

**tersec** 03:56
Yeah, to cross-link discussions, https://discord.com/channels/595666850260713488/892088344438255616/1445983434106474627 shows late block arrival times ramping up, presumably thus orphaning

**kamil_chodola** 04:05
Not liekly due orphaning in meaning of missed slots.

two consequitive canonical blocks were delivered in delays of 200-400seconds in extreme cases.

**ralexstokes** 05:00
participation climbing back up some

**ben_a_adams** 05:04
>83%

**ben_a_adams** 05:05
Slot seem to not to have the delays anymore

**pawandhananjay** 05:06
no more forks now

**ralexstokes** 05:06
thats all good news

**parithosh** 05:10
yeah still some orphaned slots, but no long range forks

**ben_a_adams** 05:25
~86%

**ralexstokes** 15:36
just to close the loop here, it looks like we are back to usual operations 

thanks again to the Prysm team for quickly identifying and resolving the issue, very nice work 🙂

**ralexstokes** 15:37
i expect to close this channel later today

**ralexstokes** 22:09
ok, will archive this channel everyone

thanks again for all of your hard work that got us this far with a smooth upgrade, this is a big deal for ethereum!

