# #prater

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-03-23

**protolambda** 11:42
**Configuration**: https://github.com/eth2-clients/eth2-testnets/tree/master/shared/prater
**Explorer**: https://prater.beaconcha.in/

F.A.Q.:
**How many validators?**: 210000 validators. At genesis mostly a dev-net: 40k EF (10k per client type), 40K per client dev team (Lighthouse, Nimbus, Prysm, Teku), 1K for Lodestar (to scale up later), 5K Sifrai, 2K JGM, 1K Explorer, 1K Unvetica
**When deposit CLI?**: see v1.1.1 "A Prater Starter"
**When public?**: Already public, but developer-focused to begin. 210k validators is uncharted, unstable, territory
**When launchpad?**: Soon ™️
**Prater-compatible client releases**:
  - Lighthouse: v1.2.1 *Catogami* - https://github.com/sigp/lighthouse/releases/tag/v1.2.1
  - Lodestar v0.18.0 - https://github.com/ChainSafe/lodestar/releases/tag/v0.18.0
  - Nimbus: v1.0.11 - https://github.com/status-im/nimbus-eth2/releases/tag/v1.0.11
  - Prysm: v1.3.4 - https://github.com/prysmaticlabs/prysm/releases/tag/v1.3.4
  - Teku: v21.3.0 - https://github.com/ConsenSys/teku/releases/tag/21.3.0

**donschoe** 13:10
Lodestar `v0.18.0` 🙂

**donschoe** 13:10
I have all 5 in position

**potuz** 14:09
my node reports 67% participation rate

**potuz** 14:12
voting also is not that good at the beginning: I'm getting this

**potuz** 14:13
```
Voting summary for slot: 56
Voting period starts:0  ends:2048
0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 : 18
0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90 : 11
0x61885c1f789ac11548b28c24783cb357d88b58bc2a5af4e167ff0b02c22081e1 : 1
0x697dace9459b7cd30085d650a9734da4724df7986ce57ee4e6b4540c9fc5a944 : 1
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 4
0xf17670a659bc90799c99f3e2c64b7135af4dc9aeacb5fb06c972d9cfd0d6b9ef : 1
0x12c14664bd32e4053ab448ad3ac869e80d9d5c06684a264f81f2ba29e661540c : 1
0xdd6e79a7ef46657e7e8f6c5ffbce6da4221feaed052f4effa718522329f05dba : 1
0xd9ce938df8fa83c3a060436dda1e497219ef67fc5d08e9f41cd61f3f1f684b7f : 1
0x565027943ca9ab052608896060004a35cba0ee8021fbb7897d119ba796828d15 : 1
0xbe78d65d2ddaea60da18206ced36bd8219ae7704ffbd1ac1250ea4bb92b6c044 : 1
0x96412280f647ca6277d7988ff73e5a16388463ee527b15f9069c2bf7fcd3043e : 1
```

**butta** 14:13
mhm nimbus offline?

**potuz** 14:17
looks perhaps like EF? since all clients are missing blocks

**butta** 14:17
https://prater.beaconcha.in/blocks

**butta** 14:18
its nimbus/safrai/unvetica i believe

**potuz** 14:19
yeah, I am seeing some blocks here that beaconcha.in reports them missing and reports them a little later...

**potuz** 14:19
thought for a while that Lighthouse was missing blocks but they aren't

**potuz** 14:21
anyway epoch 2 is justified... voting continues to be fragmented 😦

**butta** 14:21
<:MonkaChrist:770405693042720818>

**potuz** 14:22
There are clearly three hashes that are going to be split, so if this continues like this we may not have a majority vote this period

**potuz** 14:22
still too early

**potuz** 14:22
```
Voting summary for slot: 99
Voting period starts:0  ends:2048
0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 : 28
0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90 : 18
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 10
```
And a bunch of hashes with `1`

**protolambda** 14:23
- unvetica: offline till network update, just 1k out of 210k, all good
- Sifrai: updating their nodes
- Nimbus: hit 2 epoch delay due to doppelganger detection, and missed genesis edge case. Safety first...

**protolambda** 14:24
So first 2 epochs the effective rate was 46/210=22% missing, the rest seems to be due to warm-up problems and/or load

**potuz** 14:24
yeah now reporting ~90% participation here

**protolambda** 14:24
It's looking much better now that they are online. Explorer is lagging a little. Nimbus is restarting some nodes though, and will go through 2-epoch delay again

**potuz** 14:24
but voting continues to be an issue

**potuz** 14:25
I think my validator will not be onboarded in 6 hours 🙂

**qu0b** 14:44
patch was too late
[attachment: unknown.png]

**potuz** 15:16
Was there a change in some of the nodes? the voting for the second largest and third have flipped, now going like this
```
Voting summary for slot: 372
Voting period starts:0  ends:2048
0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 : 118
0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90 : 26
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 78
```
And a bunch of 1's

**protolambda** 15:19
`0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2` is the eth1 block hash in the genesis state

**potuz** 15:19
yeah and that's a pretty bad vote

**potuz** 15:19
that has a lot of nodes voting

**potuz** 15:21
the height for 0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 is about 137 wrong with the actual period start I think

**protolambda** 15:21
I can't find those first 2 block hashes in the goerli explorer, hmm

**potuz** 15:21
The right vote as far as I would say is the least voted one

**potuz** 15:21
0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90

**potuz** 15:22
that's precisely 2048 before the genesis time

**protolambda** 15:22
https://goerli.etherscan.io/block/0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89
https://goerli.etherscan.io/block/0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90
https://goerli.etherscan.io/block/0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2

**potuz** 15:22
chainstart rather

**potuz** 15:23
so we need to figure out who is the lonely team that is voting for that one that seems to be the right one, and why someone else would have come up with a block ~137 after the right one

**protolambda** 15:24
it may be due to different handling of the genesis state, and copy-voting if the block is deemed valid but within range. The spec says to not copy valid votes in the first part of the voting period, so that may have caused the 2nd hash to gain votes

**potuz** 15:24
<@!203220829473996800> what client is EF #vm-eth2-raw-iron-prater-101 running?

**protolambda** 15:25
From the data I have it's lighthouse, but I'm not managing the nodes this time around

**potuz** 15:26
So as far as I can see, that node made the wrong choice, lighthouse followed correctly since that is a valid block, then Teku voted for the right hash

**protolambda** 15:26
the first block proposal was an EF node (that lighthouse node yes)

**potuz** 15:26
prysm probably is without a proper eth1 endpoint cause there are several prysm nodes voting randomly

**potuz** 15:27
yes it was this one that I ask above: EF #vm-eth2-raw-iron-prater-101

**potuz** 15:28
Ok, so Teku started voting correctly and at some point switched to the majority voting

**protolambda** 15:28
If we get to a majority, I think it may resolve itself. The genesis state is setup weird, so it may be causing problems with the voting logic there.

**potuz** 15:28
that explains the flip from the right block to the newer one

**potuz** 15:29
Seems that we may since Teku started voting for the most popular one

**protolambda** 15:29
> Ok, so Teku started voting correctly and at some point switched to the majority voting
Sound like the right thing to do, after the initial voting *window (not full period), voters should consolidate on something valid within range, whatever still matches the majority

**potuz** 15:30
sure

**potuz** 15:30
It would be nice to know which client is EF #vm-eth2-raw-iron-prater-502 as well

**potuz** 15:30
not only 101

**potuz** 15:31
who's running them?

**potuz** 15:32
that's the first vote for the genesis hash, after that another EF node EF #vm-eth2-raw-iron-prater-106 votes for that weird hash

**protolambda** 15:32
502 is a nimbus node of EF (if my sheet is still up to date). <@!199561711278227457> deployed the nodes, he can confirm

**protolambda** 15:33
Nimbus uses websockets instead of regular HTTP, it may be some setup problem

**protolambda** 15:33
106 is EF Nimbus too

**potuz** 15:33
so it seems all nodes voting for the genesis hash are from the EF, 502, 106, 604

**protolambda** 15:34
604 is EF Nimbus too, so likely a configuration problem specific to our nimbus nodes, preventing it from learning about new block hashes

**potuz** 15:34
ok, then that also explains why the flip was so notoriously when Nimbus started their nodes

**potuz** 15:35
so all Nimbus clients are voting still wrong for that hash, if we fix Nimbus we'll surely have majority, anyways it looks that if Teku stabilized with the majority vote still we'll get there

**potuz** 15:35
with 0xac0daf8c8c6d52485c1932c5

**potuz** 15:35
it would be nice to know why Lighthouse chose this hash though

**jgm** 15:37
Dump of graffiti and block hashes to date
[attachment: message.txt]

**protolambda** 15:39
. (edit, nvm, file name problems)

**potuz** 15:42
Looking better, if <@476250636548308992>  checks the prysm endpoint perhaps?

**potuz** 15:42
If it's only nimbus voting wrong we should be surely fine, but I think prysm is voting randomly

**nishant0** 15:43
I am not infront of my machine now, so cant look but <@399309815517544451> might be able to help better

**potuz** 15:44
Going for a bike ride here, if things continue like now it will be tight

**protolambda** 15:48
EF Prysm nodes appear to be voting for random hashes, likely also an eth1 endpoint problem

**protolambda** 15:53
- Some of the EF Nimbus voting for genesis, some not.
- EF Teku does not appear to be proposing
- EF Prysm has an eth1 issue, seeing random votes

**prestonvanloon** 16:11
prysm is voting on random, confirmed

**prestonvanloon** 16:11
we have a PR in progress

**prestonvanloon** 16:12
this is due to new code paths that haven't properly initialized some components of the eth1 service in prysm now that we are loading genesis state from a file, rather than from reading deposits

**potuz** 18:09
coming back from my ride, doesn't look like we'll get to majority this period, the main hash is taking 39% of the votes. Nimbus hash is taking 25,8% of the votes, as expected.

**potuz** 18:09
we need Prysm to tag along... or Nimbus to vote with the majority as it should I think.

**potuz** 18:12
On the good side, prysm is  holding low on resources here, 1.7G resident with 210K validators. I'm a bit surprised that I can't dial into  more than 29 peers

**potuz** 18:13
bandwitdh is like 3 times mainnet

**potuz** 19:42
<@!399309815517544451> confimed that the PR is being rolled, currently we have this:
```
Voting summary for slot: 1700
Voting period starts:0  ends:2048
0xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 : 708
0xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90 : 26
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 426
```
So assuming that we get 75% of the remaining votes for the period right, that would give us 969 votes this period, we won't make it

**potuz** 19:44
But certainly we will next time, again assuming ~75% we should be achieving majority in about epoch 106

**potuz** 19:47
That's about 5:37 hs from now, not so bad

**potuz** 19:48
ahh, but we need the EF to roll this upgrade to prysm as well to get the 75% so that estimative is quite optimistic

**potuz** 20:01
<@!399309815517544451> These are the last blocks proposed by prysm on prater, it doesn't look like it's consistently voting though, perhaps it hasn't rolled out completely?
```
$ log -r 180 -t beacon blocks  | grep graffitiwall
Epoch      Slot  Proposer    Att  Dep Slsh  Exits           Graffiti                    root              eth1
56         1800   48703     128     0  0/0     0    graffitiwall:6:63:#e5e5e5          0x54920dc3e    0xac0daf8c8
56         1795   66401     128     0  0/0     0    graffitiwall:46:96:#007a7a         0x15a88a7a6    0xac0daf8c8
56         1792   74184     128     0  0/0     0    graffitiwall:7:73:#00ffff          0xd6d44245b    0xac0daf8c8
55         1774   43162     128     0  0/0     0    graffitiwall:42:19:#00ffff         0x45b1755cd    0x256cf08c3
55         1771   60810     128     0  0/0     0    graffitiwall:38:78:#00c1c1         0x8966c422f    0xd2b8b00e6
55         1768   66601     128     0  0/0     0    graffitiwall:65:61:#00c2c2         0xb4567b983    0xb7a1b573e
55         1765   58945     128     0  0/0     0    graffitiwall:79:76:#009695         0xe45f415c2    0xac0daf8c8
55         1761   52663     128     0  0/0     0    graffitiwall:52:17:#00ffff         0xa7fe0de75    0xd349a691a
54         1759   66442     128     0  0/0     0    graffitiwall:6:74:#00ffff          0xa969cff4c    0x502682153
```

**potuz** 20:02
I can send you a full dump, there are a few voting to `0xac0daf8c8` which is the majority, but there are still some random ones

**prestonvanloon** 20:59
i believe it is fully rolled out now

**prestonvanloon** 20:59
at the time of the message, it was working on the last node to update

**prestonvanloon** 20:59
its been about an hour since the rollout completed

**potuz** 21:02
ahh we're just starting a new voting period now. Here are the latest blocks that prysm voted. (Only posting those from this period)
```
65         2088   51160     128     0  0/0     0    graffitiwall:48:46:#00ffff         0x4c9b9dea8    0x7917f3977
65         2080   68247     128     0  0/0     0    graffitiwall:35:21:#00ffff         0x4d82da38a    0x36fcd95a1
64         2077   59892     128     0  0/0     0    graffitiwall:24:71:#00c1c1         0xe936802a8    0x6e1b561cc
64         2066   57194     128     0  0/0     0    graffitiwall:58:21:#f3f3f3         0xbaa2a7bc2    0x609d3cfec
64         2061   44537     128     0  0/0     0    graffitiwall:25:33:#287474         0x20f400bfe    0x8e5755efe
```

**potuz** 21:02
And This is the voting breakdown from this period so far:
```
Voting summary for slot: 2103
Voting period starts:2048  ends:4096
0x1ba52f98b540a1487674e12b3db616f4ef9847a28c582786eb37ec9477aee485 : 1
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 18
0xcf6c22ee1b8b40468d31373fe8427460e62ca5c51e70b90b79fae090774530cb : 28
0xe856a29a9b318e4f0c3e794ac96417e7b289d60e12fbdecbd496a74be5a66298 : 1
0x8e5755efe9bef973d13beab262430113bc0767ddef1b436886aae37d7dbbc0d2 : 1
0x609d3cfec9aafaddfea95ad1d0c54d70fbd4d0dcdc1f88c30792b43401c5f5f1 : 1
0xfd90bc4dea0acdccc6510f4f8dded3c4133d75afb6e5922c86b80fb944be217d : 1
0x6e1b561ccd359982012a16303d3f79f9c7d50c961a7a6a89d632d3c06af6c7da : 1
0x36fcd95a14fcf164de7c1557cdbb50f7d48fd8789bd85cf07198fcc14c57512f : 1
0x7917f3977ef19587bd6ec233c5d211985e9de3260a25897e79d889fe2b2dc68b : 1
0x7649b2765eedf20fa5d62c4a6b1d09de0d3e4db5cce26a226149016a26fe7c63 : 1
```

**potuz** 21:06
So unfortunately the first block of the period was voted on the genesis root, then Teku started the vote on the right block which is now a majority. But there are still a bunch of random votes. So Prysm should have voted on `0xcf6c22ee1b8b4046` but it seems that it is still voting randomly. Am I missing something <@!399309815517544451> ?

**potuz** 21:07
I'm grabbing these votes from an unfinalized state, so this may not be entirely correct, but fork choice has gone smoothly so far so I trust this

**prestonvanloon** 21:10
we may not have entirely fixed the issue, we think it is OK but we have not confirmed the fix is working properly yet

**potuz** 21:18
I am a bit puzzled now. Isn't follow distance 2048? Teku  should have voted on the genesis hash, instead it voted on https://goerli.etherscan.io/block/0xcf6c22ee1b8b40468d31373fe8427460e62ca5c51e70b90b79fae090774530cb which happened at 1:17:00 after it

**potuz** 21:18
ahhh but it's 2048 eth1 blocks, not eth2 blocks

**potuz** 21:22
ok, so Teku voted for the right block right from the start and made it a majority, precisely 2048 eth1 blocks before the one at 08:49:36 UTC (which is when the period started) is the block `0xcf6c22ee1b8b40`

**potuz** 21:24
But prysm seems to be voting randomly still, out of the last 180 blocks, 31 were by prysm and only 10 have the vote 
`0xcf6c22ee1`

**potuz** 21:34
Ok, after 180 votes this period  we have 24,4% (Nimbus) voting on genesis still, we have 55,5% votes for the right block and 20% random votes, it looks like a big chunk of Prysm nodes are voting randomly

**ppf.** 21:48
we underestimated what it means to have 200k validators instead of 100k 😄

**ppf.** 21:48
prysm is doing ok for serving data to our explorer, db is the bottleneck

**ajsutton** 21:48
The point was to go big and see what breaks. 🙂

**ppf.** 21:49
we scaled the db now, will see how it goes - sorry for the inconvenience

**ppf.** 21:49
i turned off pyrmont for a little bit

**ppf.** 21:50
expecting to be okish with scaled db and with some improvements to our exporter we should be fine again

**potuz** 22:16
I think a bit of non-finality will really show what breaks

**potuz** 22:16
Have been advocating this on pyrmont. It may happen without intervention

**ajsutton** 22:19
True, I think that's potentially useful on Pyrmont but I also don't think we'd see the exceptionally long non-finality we had on Medalla with MainNet because real money is at stake so once a fix is available most people will apply it.  And we've already seen shorter periods of non-finality on Pyrmont that didn't cause any issue.
So while there's some potential for black swan type events still I think we've actually covered the most likely scenarios reasonably well.

**potuz** 22:39
Pyrmont (or at least in combination with mainnet) has already kicked some validators out (eg. me). Without finalizing we'll see how RAM hungry clients really are

**potuz** 22:41
<@!399309815517544451> prysm is still on the same percentage, out of the last 360 blocks, 75 were by prysm, 40 of which were on the right block

**potuz** 22:44
Update on voting this period:
```
Voting summary for slot: 2609
Voting period starts:2048  ends:4096
0x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 : 126
0xcf6c22ee1b8b40468d31373fe8427460e62ca5c51e70b90b79fae090774530cb : 323
```
And a bunch of 1's, that's 22,4% on the genesis block and 57,6% on the right block, steady more or less. Seems we'll get majority this period towards the end, but there's a lot of random voting still


### 2021-03-24

**nishant0** 00:06
Hey <@755590043632140352> do you which of the prysm nodes are run by prylabs vs EF ?

**nishant0** 00:06
I am guessing the EF prysm nodes havent been updated

**nishant0** 00:06
But i will take a look more at the inconsistent vote

**potuz** 00:09
I don't think they are running with the `graffitiwal` graffiti, I'm only counting those as yours. Perhaps <@!199561711278227457>  can confirm, but I suppose they have their own graffiti

**potuz** 00:09
<@!476250636548308992>

**nishant0** 00:10
Ah k thanks

**nishant0** 00:10
Will take a look into it then

**potuz** 00:15
I don't see anything wrong in your PR, but it looks as though the Powchain service is not started in some nodes. However, a little over 50% of the last 360 votes from prysm nodes where to the right hash, so perhaps this is an issue with deployment itself, perhaps you didn't really update some nodes?

**potuz** 00:16
These are the indexes of the last bad votes just in case:
```
$ log -r 180 -t beacon blocks  | grep graffitiwal | grep -v 0xcf6c22ee1 
96         3075   52807     128     0  0/0     0    graffitiwall:69:77:#009695         0x9b9cf2e7a    0x135a2eb9d
95         3058   77891     128     0  0/0     0    graffitiwall:31:90:#00ffff         0x93f65ec06    0xfeb92621b
94         3022   61635     128     0  0/0     0    graffitiwall:53:65:#00c1c1         0x97644071d    0x404b2e346
93         2996   48133     128     0  0/0     0    graffitiwall:64:60:#00b9b9         0x03c9ce36b    0xa03f4ad73
92         2974   62680     128     0  0/0     0    graffitiwall:4:76:#788c8c          0x64a47d5b7    0x744ffbdcf
92         2967   76737     128     0  0/0     0    graffitiwall:45:87:#00c1c1         0x176c8e174    0x4548e24fe
92         2965   55367     128     0  0/0     0    graffitiwall:11:54:#fdfdfd         0x80137140f    0x1697648d3
92         2953   55901     128     0  0/0     0    graffitiwall:47:84:#00c1c1         0xf1b08f58e    0x790e670cc
92         2949   79234     128     0  0/0     0    graffitiwall:60:86:#009695         0xdafa17ff1    0x384814b46
91         2917   79175     128     0  0/0     0    graffitiwall:35:35:#00ffff         0x68d2e3b0d    0x47d4ab5ca
91         2914   78654     128     0  0/0     0    graffitiwall:51:38:#00ffff         0xee465d206    0x383ff4429
90         2905   50469     128     0  0/0     0    graffitiwall:27:29:#628080         0xb46c04734    0x27978fb0b
90         2904   79577     128     0  0/0     0    graffitiwall:62:49:#00ffff         0x30f301de7    0xedfe4fcad
90         2899   51621     128     0  0/0     0    graffitiwall:16:83:#477272         0x113b8394e    0x83a8a9e45
```

**potuz** 00:18
what's impressive is that all blocks are completely full

**nishant0** 00:21
Ah thats a good point

**nishant0** 00:21
Let me try clearing our dbs and resyncing

**nishant0** 00:21
Maybe it will help here

**nishant0** 00:24
I think there maybe some inefficiencies in aggregation

**nishant0** 00:24
I have seen a few repeated attestations

**potuz** 00:25
please could you tag me when this is done?

**nishant0** 00:25
Sure thing , i will tag you here 👍

**nishant0** 06:53
<@!755590043632140352> in the process of rolling it out now

**nishant0** 06:53
should be done in the next 20 minutes

**nishant0** 06:58
also this might be relevant, I have been digging through our logs and it appears that some of our nodes have issues sustaining long lived connections with our goerli nodes

**nishant0** 06:58
they frequently are getting disconnected

**nishant0** 07:09
<@!755590043632140352> all our prater nodes are now resynced, however I am pretty sure the cause of the bad votes is because our goerli nodes are having issues staying up. Looking into how to stabilize them

**jgm** 07:32
There are a few, but not lots.
[attachment: message.txt]

**jgm** 07:34
From mainnet, I think the issue is more that we have a lot of attestations that show up after the event, so existing aggregates are added to over time and each time an addition comes in the aggregate is re-added to the chain.  But I haven't carried out a proper analysis of the numbers to confirm that.

**nishant0** 08:22
<@!144468805697929216> do you have an idea of how well aggregation is being carried out currently in the network currently ?

**jgm** 08:50
Not really.  I haven't come up with a suitable process to provide suitable metrics.

Some quick SQL suggests that the attestations are on average 62% full, but that doesn't take in to account duplicates (e.g. attestation 1 has 124/128 indices included, attestation 2 in the following block has 125/128 indices included).  I also suspect that the distribution would be more interesting than the average.

**jgm** 08:54
Yeah, here you go.  A lot of lone attestations out there.
[attachment: inclusion.png]

**nishant0** 08:54
Yeah would be interested to see how effective it is in the current conditions, with all blocks being completely full

**nishant0** 08:54
ah great ! thanks

**jgm** 08:55
Next question would be if those lone attestations _could_ have been aggregated.

**nishant0** 08:55
The lone attestations are pretty interesting

**nishant0** 08:57
I suspect they could have been but might not have reached the aggregator in time( or at all)

**parithosh** 09:34
The EF prysm nodes have their graffiti set to be `EF #VM_name`, e.g `EF #vm-eth2-raw-iron-prater-605`. And I'm running the Prysm nodes on `v1.3.4`, is there a more recent image I should update it to?

**zahary.** 11:44
We've published a new release this morning (v1.0.12) that should fix the voting issue. It has been deployed to all servers on our fleet except one (so some rogue votes are still expected)

**parithosh** 13:08
Are you all also experiencing similar network traffic? Is that the expected level?

Timeframe of the graph: 12 hours
Clients in the list:
601: Nimbus
602: Lighthouse
603: Prysm
604: Nimbus
605: Lighthouse

Teku is on a different host, but also shows similar(~20Mbps) network load.
[attachment: Screenshot_2021-03-24_at_6.27.39_PM.png]

**protolambda** 13:46
<@!199561711278227457> Nimbus used to consume more bandwidth than other clients, not sure how much that has changed. Also check the peer count per client, bandwidth usage may be skewed towards clients with more peers.

**zahary.** 13:47
We've made quite a lot of improvements to our bandwidth usage

**zahary.** 13:48
But we are still running with a larger number of peers by default which may be a source of higher bandwidth usage

**parithosh** 14:13
So all the clients have between 45-50 peers, I could try reducing it to 25 peers if it seems that we might hit data limits.

**jgm** 15:06
Seeing general agreement on `0xd0cd3816def6b6e5171ef8ebe9667e0cf8f8e8adc82c635f8dffa14b32e83b82` for the current voting period, with `0xe89bd506fc0c00947a4228e12f0da21b9e16b511a2b4843be46cd881c4464a7f` as a distant second (plus a bunch of randoms).

**potuz** 17:41
I'm running only one prysm node and it's taking 4 times the bandwidth than mainnet

**potuz** 17:42
That's the biggest change resource wise for me

**potuz** 18:12
It's hard to get peers in prater, I'm putting my max at 80 and can't get more than 40 reliably

**jgm** 18:42
There probably aren't that many prater peers out there.

**ajsutton** 21:28
Most of our Teku nodes are advertising the wrong IP currently (there as an IP change and config hasn't been updated to match).  I'll fix that today.  Those advertising the wrong IP have about 50 peers, but those advertising the right IP are maxing out at 74 peers.

**jgm** 21:41
My lighthouse node has 45 and my teku node 65.

**jgm** 21:45
Last comment on ETH1 voting periods: they seem to have settled down a fair bit, but still seeing a significant portion of nodes voting for the previous voting period's hash:
```
 f_voting_period |                         f_eth1_block_hash                          | f_count 
-----------------+--------------------------------------------------------------------+---------
               0 | \xe292fb224c989941dee48174ce547de76aabe70db9a6ea32ec6e2e5747df7a90 |      28
               0 | \x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 |     499
               0 | \xac0daf8c8c6d52485c1932c530569446e48925938d7ea9eca868c984e985cd89 |     898
               1 | \x5ac670562dbf877a45039d65ec3c2e3402a40eda9b1dba931c2376ab7d0927c2 |     435
               1 | \xcf6c22ee1b8b40468d31373fe8427460e62ca5c51e70b90b79fae090774530cb |    1194
               2 | \xcf6c22ee1b8b40468d31373fe8427460e62ca5c51e70b90b79fae090774530cb |     286
               2 | \xe89bd506fc0c00947a4228e12f0da21b9e16b511a2b4843be46cd881c4464a7f |    1138
               3 | \xe89bd506fc0c00947a4228e12f0da21b9e16b511a2b4843be46cd881c4464a7f |      91
               3 | \xd0cd3816def6b6e5171ef8ebe9667e0cf8f8e8adc82c635f8dffa14b32e83b82 |    1677
               4 | \xd0cd3816def6b6e5171ef8ebe9667e0cf8f8e8adc82c635f8dffa14b32e83b82 |     339
               4 | \x7c9e1b9d9f527bf339f742e4745db3b70ed7802a8a26b45f9c1ef996fbdafbfd |     961
```

**protolambda** 21:46
EF updated prysm and teku nodes, but not yet our Nimbus nodes (as far as I'm aware), tomorrow it should improve


### 2021-03-25

**parithosh** 10:59
EF Nimbus nodes have also been updated

**potuz** 11:02
I exited my prater validator and killed the node. Saw my bandwidth go down 6fold
[attachment: fo.jpg]

**potuz** 11:02
This is without any local eth1 engine.


### 2021-03-28

**butta** 08:53
how many peers?

**potuz** 09:09
Only 40 in prater


### 2021-05-10

**arnetheduck** 18:41
doing maintenance on some nimbus nodes


### 2021-05-11

**ethdreamer** 19:10
I'm gonna be doin maintenance on some of the lighthouse prater nodes - this will affect 5000 nodes, hopefully only for a minute or so. I'll do it in 20 minutes (at the half hour mark) unless anyone has any issue with that

**ethdreamer** 19:25
T-5 minutes

**ethdreamer** 20:08
Okay.. things didn't go quite as well as planned 😂 apparently importing 2500 validators takes quite a while so I'm still working on bringing up the node..

**ethdreamer** 20:55
Everything should be normal again


### 2021-05-13

**ethdreamer** 16:51
Gonna be doing more maintenance on the lighthouse prater nodes in 1 hour & 9 minutes unless anyone has any objections. This will affect 5000 nodes at a time and should last for about 4 hours.


### 2021-07-11

**ajsutton** 23:52
Heads up: We'll be doing some maintenance on our Teku prater validators shortly which will cause them to be offline for a few periods.


### 2021-07-12

**ajsutton** 03:42
Our prater nodes are mostly back to normal now.  The eth1 node is still resyncing though so they won't vote correctly for a while yet.


### 2021-07-27

**jcrtp** 02:39
Hi guys, we're trying to deploy some test validators on Prater via smart contracts and it looks like the Beacon Chain hasn't picked them up yet - we can see the event emitted in the deposit contract on Goerli, and it looks like Prater's Eth 1 data has moved onto blocks beyond our deposits, but the validators aren't showing up in our Beacon clients yet

**jcrtp** 02:40
https://prater.beaconcha.in/validators/eth1deposits is showing that all of the new validators on the chain, starting with our first one, aren't being activated
[attachment: unknown.png]

**jcrtp** 02:41
I just want to make sure we didn't break the testnet with our deposits...

**jcrtp** 03:01
<@!340345049063882753> <@!553610810652622860> Do either of you have any insight? Here's the goerli TX for the first deposit: <https://goerli.etherscan.io/tx/0x52ebacc54b666a868bdb2222c6a24a2f5e893adbdbbbfac77ac1133032cab7a9>

**ajsutton** 03:12
Probably not great to ping random people, just give it a bit more time for people to get back to you.  In this case Prater has currently voted in block 0x0d7fd7ad4f2c6de242ecd4e82ee3f406b815009c6785507788598463c0179b0b which is 5206344 and the first unconfirmed validator deposited in block 5212284 so the deposit hasn't yet been included. I think it's on track to be included in the next voting period but I may have misread the details on that.

**jcrtp** 03:13
My apologies, I was advised to ask you about it

**nishant0** 03:13
Prater currently has a drop in participation and is at 70%

**nishant0** 03:13
which might be why your deposits arent being voted in

**jcrtp** 03:14
Ok, I'm not in a rush - I just wanted to make sure we didn't break anything

**ajsutton** 03:14
Each voting period seems to be reaching 50%.  The bit I'm not sure about is if they're voting for significantly old blocks or something like that in those voting periods.

**protolambda** 10:28
Maybe some prysm nodes on Prater that didn't update for Goerli London support? (their Go bindings had to change)

**nishant0** 11:41
afaik, all of our nodes are running our current release, which has the updated london bindings

**nishant0** 11:41
participation is still at 70%, which might be an issue here

**jcrtp** 17:11
I am happy to report that it is working now, we have validators up with 0x01 withdrawal credentials 👍

**jcrtp** 17:11
Just took ~28 hours for the deposit to process and the validators to get activated

