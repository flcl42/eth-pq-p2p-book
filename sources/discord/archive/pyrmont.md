# #pyrmont

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-11-18

**protolambda** 14:51
Hello everyone! Pyrmont is live, and working through insane load of 100.000 validators. Things are going well, but not entirely without problems due to the sheer amount of CPU load on the beacon nodes.

**protolambda** 14:52
Explorer: https://pyrmont.beaconcha.in/
Eth2stats: https://pyrmont.eth2.wtf/#/
Testnet config:  https://github.com/protolambda/pyrmont

**ryg9705** 17:43
Considering that some expect that the max amount of ETH staked will probably never exceed 10M which translates to around 5% APR wouldn’t it make sense to also test with 312500 validators in the future?

**protolambda** 17:47
We can tune it down later. Seeing phase0 perform at 100k is a good stress test. And then 16k-32k should be super stable

**ryg9705** 17:47
I‘m saying that we should test even higher loads.

**protolambda** 17:54
Oh I misread that. That's 20 times the genesis size, not a light number! We could try, but at that point we are taking up a lot of client dev resources and time, which they could spend on mainnet

**ryg9705** 17:55
Definitely, but we should be aware of how far it can scale.

**ryg9705** 17:56
Even if thats a long term validator target.

**protolambda** 17:58
I think a 6x buffer compared to minimum genesis with the 100k validators is sufficient for now. Scaling it up even further is interesting, but ahead of reality. Min. genesis has not been reached yet, and I expect clients to scale their performance to support above the 100k number during phase0.

**potuz** 19:40
<@!203220829473996800> what's your take on the lack of majority, we've been monitoring and it seems to be getting even worse in three main hashes being voted as ETH1 data. Raul from prysm said there were some issues on their eth1 nodes, and also Teku's, is that it?

**potuz** 19:42
The first voting period had two major contenders and then a bunch of random hashes (I suppose nodes without a running eth1 node) but the second period now has three clearly distinct hashes.

**protolambda** 19:48
<@!755590043632140352> Answered your question here: https://www.reddit.com/r/ethstaker/comments/jwkgqb/why_dont_we_have_majority_on_pyrmont/

**protolambda** 19:50
There's just a lot to running 100k validators. Let's give it some time, Teku may do fine in the long run

**benjaminion** 19:53
We just undersized the AWS instances for our Tekus - bit optimistic. No Biggie 🤷‍♂️ Everything running smoothly now.

**potuz** 20:01
<@!203220829473996800> Thanks!  my only concern was the eth1 vote. It seems that the faulty nodes were fixed cause now I don't see random votes, but the current vote goes 106/73/63. Hopefully it'll achieve majority eventually

**potuz** 20:01
But it looks like clearly three clusters

**protolambda** 20:02
Interesting, which tool are you using? I can write something new too, curious about those vote clusters

**potuz** 20:03
This was just quickly cooked by an discord user at prysm, it simply takes the blocks from the node by API calls https://github.com/dv8silencer/eth1voting

**potuz** 20:04
I can run `chaind` to check this if you want, but I do trust that script

**protolambda** 20:06
There's an easier way to get eth1 votes

**protolambda** 20:06
You can load a full beacon state, and look at the eth1_votes array in it. That contains the latest voting period worth of votes

**protolambda** 20:07
Anyway, both methods work, and we could compare to double check.

**potuz** 20:09
Right, I could cook that one too, will bring my three year old for a walk (or we won't sleep tonight) and I'll do that as soon as I get back

**protolambda** 20:10
No hurry, thanks for going through Pyrmont dev things, we need more users like you

**benjaminion** 20:16
Btw, I did a basic analysis of this on Medalla, https://github.com/ethereum/eth2.0-specs/issues/2018 Seems like it is still relevant. Imo the only really robust thing to do is to incentivise correct Eth1 data votes, or award a big bonus for processing a deposit (which implies getting Eth1 data voting correct). Relying solely on an honest (or competent) majority is misguided imo.

**potuz** 20:17
Preston Van Loon has a proposal to follow the most voted valid block

**potuz** 20:17
Which would quickly gather majority

**benjaminion** 20:22
Still relies on honest behaviour (rather than economically rational). It would be easy and costless for a cabal of validators to stop Eth1 processing to prevent onboarding new validators that dilute rewards. I think we should give 1 Eth reward for every deposit correctly processed. Solves everything.

**potuz** 21:04
I believe that the situation currently is that all nodes are behaving honestly but their view of the world does not lead to majority

**djrtwo** 21:04
which points to a bug in the implementation if that's the case

**djrtwo** 21:04
because the algorithm is very simple and deterministic

**djrtwo** 21:06
(deterministic unless there are 2000 block forks on goerli which is not the case)

**potuz** 21:07
Yeah I wander if they are picking the same block or not, I saw there are pulls with different values for `SECONDS_PER_ETH1_BLOCK` for example on mainnet (different than the ones in the spec and used in goerli). I wander if something along those lines would affect here

**potuz** 21:08
> No hurry, thanks for going through Pyrmont dev things, we need more users like you
<@!203220829473996800>Thanks for the words, I'm just deciding if I'll participate... will  double check the votes now

**benjaminion** 21:39
> which points to a bug in the implementation if that's the case
Exactly. Gotta incentive us devs to get it right, else we won't bother 😂

**potuz** 22:17
There are issues filed now in prysm and Nimbus is voting on a 5 days old block...

**protolambda** 22:17
The genesis delay was 5 days. Maybe it is some simple misconfiguration. We are looking into it

**potuz** 22:19
And I  am still trying to catch up learning how to read an ssz 🤦‍♂️

**protolambda** 22:19
Haa. can I help? 😅

**fabdarice** 22:19
Prysm and Teku/Nimbus only have a 130 block gap.

**protolambda** 22:20
You're using python to read ssz <@!755590043632140352> ? Or Go/other? You can DM me

**protolambda** 22:21
Yes, I think it's misconfiguration on Prysm. Their eth1 block time param is different, Preston highlighted it already in the issue

**potuz** 22:21
Thanks for the offer, I was just trying a toy example to use your zcli after a curl from my node. But I won't take your time, I can read up first

**potuz** 22:22
That was my comment here: 
https://discord.com/channels/595666850260713488/778633028451696680/778728203221073925

**potuz** 22:22
I wasn't so off in my suspicions

**protolambda** 22:22
Oh, decoding a beacon struct from JSON? It's just like the standard Go `json.Unmarshal(&dest)`

**protolambda** 22:23
<@!755590043632140352> I missed that comment, good find!

**protolambda** 22:25
Now that I think of it, I need to update ZRNT with v1 configuration still. The eth1 parameter changed, so you might be hitting a problem there

**protolambda** 22:32
If you are using ZCLI, there's a `--spec=path/to/pyrmont_config.yml` flag you can use to get it working correctly

**protolambda** 22:33
The API doesn't return SSZ on curl commands, but JSON. So you may have to do some work to read those things. There's a `eth2spec` python package too if you are after quick scripting.


### 2020-11-19

**protolambda** 18:21
Update: Pyrmont is back to 100%! Thanks to eth2 client teams working around the clock

**protolambda** 18:22
However, we discovered various things that we will want to update in clients. So expect some more volatility in participation rates, as clients roll out their fixes

**arnetheduck** 18:42
Quick update for Nimbus:  we had a pruning issue on finality when there were many late blocks that would cause the nodes to branch off to their histories  - a fix has been pushed out - we're investigating the eth1 voting issue and should have a fix ready soon as well

**protolambda** 21:55
Update: we are redeploying some EF nodes and switching back to Teku and Nimbus nodes with newest updates.

**arnetheduck** 22:03
we're we're also redeploying some infra, expect a few missed blocks as they restart

**protolambda** 23:37
Update, expect 95% or lower for a little while, moving 5% chunks of validators to new nodes


### 2020-11-20

**potuz** 00:49
I wonder if you switch 5% vals from one client to the other if you'll see a slashing, that could be a nice test of the slashing protection compatibilities they've been working on. Probably this can only be tried on LH<->Teku currently, but perhaps prysm soon.

**protolambda** 01:01
I tried to be careful with delays, checking temporary inactivity of stopped validators, and spot checks of which chain was being followed.

**protolambda** 01:01
There is a good effort going on for a standard slashing protection format, so you can move validators with no worries. But not quite there yet when doing it for all 4 clients, and many many nodes

**protolambda** 01:06
restarting the eth2stats server. All infra is still online

**potuz** 10:10
I've been validating all night now and voted head incorrectly only four times, in all those slots, the block was proposed by Nimbus, seems like a big coincidence.

**arnetheduck** 10:49
potuz - which version are you running? we released a hotfix for this issue yesterday and will be making a full release today

**potuz** 10:56
<@!203220829473996800> Confirmed, these are my bad head votes on another prysm key 13944, 13856,13664(prysm),13341,13239,12978,12941,12903,12836,12792 all those attested slots are proposed by Nimbus except the one marked prysm

**potuz** 10:57
the odds of this happening are about 2^{-24}

**potuz** 10:57
There's something going on perhaps with the block propagation on Nimbus nodes perhaps?

**potuz** 10:58
<@!449019668296892420> I am running prysm

**potuz** 10:58
but I am keeping track on which attestations I vote for the wrong head

**potuz** 10:58
and they are all blocks that Nimbus proposed, this is very very unlikely and I  think it is something to look into

**arnetheduck** 11:04
thanks! we'll track those down and see what the servers were up to at the time: https://github.com/status-im/nimbus-eth2/issues/2049 - we are planning an upgrade to some of the nodes that are running a validator count stress test

**potuz** 11:05
Checking the third key and it looks exactly the same, all failed head votes are on Nimbus proposed blocks

**protolambda** 13:39
Restarting eth2stats server again. I believe it's leaking dead connections, need to review that code some time.

**arnetheduck** 13:50
we're restarting the nimbus fleet to give it a little performance boost

**arnetheduck** 13:53
regarding your issue <@!755590043632140352> , it does look like some of the blocks above were sent out a bit later than usual due to a cache miss - the better nodes will certainly help, but it looks like we can preseed the cache in this particular case

**potuz** 13:55
Ah great, I'm glad that I wasn't just making noise as usual 😛

**protolambda** 14:08
There's may be some kind of memory leak in the eth2stats server. Or it's getting too popular; collecting metrics and serving it of a over hundred nodes. Will try and get it back online soon.

**protolambda** 14:21
Eth2stats was under-resourced. Fixed that, updated DNS, and restarting its services. Should be back up soon, sorry for the inconvenience

**protolambda** 14:26
It's back up. As you might have to restart your eth2stats client, if it didn't pick up the change automatically


### 2020-11-21

**arnetheduck** 15:33
we have a new release out - https://github.com/status-im/nimbus-eth2/releases - <@!755590043632140352> it should fix the issue you were seeing, but if it happens again, do reach out

**potuz** 15:35
is it already deployed in your fleet?

**potuz** 15:36
I exited most of my validators from pyrmont but kept some, I can track on those, as of this moment still all of my wrong head votes are on Nimbus proposed blocks

**potuz** 15:37
if you deploy on your fleet I can check if this starts happening only on <@!203220829473996800>'s Nimbus nodes

**arnetheduck** 15:40
we are putting a 0.6.6 graffiti in the fixed release, should be easy to spot - it gets rolled out to the fleet gradually

**protolambda** 16:34
For nimbus I'm already running the fork-choice fix and an early version of the eth1 voting fix, and some libp2p updates. Shouldn't be too bad now, will update later though.

**arnetheduck** 17:23
<@!203220829473996800> I think you might have missed the cache pruning fix that speeds up block production on epoch change

**protolambda** 17:24
Thanks, will update soon


### 2020-11-22

**potuz** 10:56
<@!449019668296892420> for what it's worth, since you told me, I've only seen two bad head votes on my node (which is rather impressive), both where blocks produced by Nimbus without the fix presumably as they are EF nodes. Pyrmont looking good!

**arnetheduck** 12:07
that's good to hear! interesting that the blocks would get included in the chain but not voted on - they must have been right on the cusp (as opposed to being orphaned)

**protolambda** 21:33
Changing some machine/infra again, will take 5% of pyrmont offline. Also looks like Teku team is performing a non-rolling update, their validators are offline, another 20%. Pyrmont should be fine meanwhile

**ajsutton** 21:36
Yeah sorry, ours will be back soon.

**ajsutton** 21:51
Teku is back.

**protolambda** 21:52
Our nodes too, but will do 3 more updates (5% each) later, if everything is ok (looks good so far)


### 2020-11-23

**butta** 12:34
just a FYI for mainnet users:
Nethermind mainnet is only 85gb compared to geth's 350gb.

**butta** 12:34
give it a try 😉

**sky.cactus** 12:35
I can guarantee that statement isn't true.  🙂

**sky.cactus** 12:36
I have to delete my Nethermind DB once a month because it has no pruning and it outgrows my drive.  😢

**butta** 14:40
😮

**butta** 14:40
thanks for letting me know <@!301186049323958275>  🙂

**ajsutton** 21:20
Also nethermind doesn't download historic receipts and blocks by default which is a very selfish approach - if everyone did that we'd lose the chain history.  It also causes a lot of problems with eth2 clients which need to read those historic receipts. The configuration can be changed but then it will start using a bunch more disk.


### 2020-11-24

**sky.cactus** 03:06
> if everyone did that we'd lose the chain history.
If everyone did this then we wouldn't need chain history.  🙂

**ajsutton** 03:08
Not true - Eth2 happens to depend on that history. 🙂

**sky.cactus** 03:17
In what way does ETH2 depend on chain history?

**ajsutton** 03:19
It loads deposits based off the transaction receipts.  I'm familiar with Nethermind not downloading that history because of the number of times people have discovered it not work with Eth2 clients.

**sky.cactus** 03:19
How dose ETH2 find the deposit receipts in history?

**ajsutton** 03:21
with the eth_getReceipts JSON-RPC call.

**ajsutton** 03:21
Eth2 clients have to have a eth1 node to read from.

**ajsutton** 05:11
Doing an update on the Teku pyrmont nodes.

**varak42** 05:41
So I'm trying to do the deposit contract and following the instructions on the launch pad The virtual env commands failed and then the PIP3 install requirements through some errors about keys not matching

**varak42** 05:42
What am I doing wrong this deposit client stepped didn't give any hiccups when I did it on nimbus or tekku versions and I don't remember this install virtual env

**mpetrunic** 06:25
<@340345049063882753> you can configure nethermind  to just download receipts from deposit contract onwards. With that config ,you can find all deposits with eth1 node that takes only 100GB. Although I noticed, state has grown 25gb on disk in last couple of days which is worrying

**ajsutton** 06:31
Yes my concern is that the default config is a selfish setting. Nethermind only gets away with it because it’s not a majority client. If geth were to take the same policy it would become extremely difficult to find that historic data.


### 2020-11-25

**protolambda** 22:22
FYI: I'm analyzing network traffic transmit/received interactions between clients. Taking 5% Pyrmont nodes offline at a time to isolate the problem. Attestation performance will take a small hit, but everything is ok.

**prestonvanloon** 22:22
quick question on your analysis, do you factor in peer counts?

**protolambda** 22:23
I'm averaging 20 clients of each type, and it's about the difference between input and output of the client. It should be symmetric, but it's not so at all times, hence me debugging this.

**prestonvanloon** 22:24
ok cool, thanks for the answer

**protolambda** 22:24
In particular: Teku is receiving more data every epoch boundary, and Prysm + Nimbus are sending more data every epoch boundary

**pipermerriam** 22:24
Just to tack onto the recent Chain history vs no chain history etc, I'm trying to solve this with <#688086042959806497> if you want to help be part of the solution I'd be glad to have some more collaborators.  It'd be nice for all ethereum clients to be able to be able to drop 250+gb of chain history without negatively effecting the network.

**prestonvanloon** 22:25
yeah, i wonder why there are differences


### 2020-11-26

**dhiaslm** 15:58
hey volks, I am trying to start a validator node on pyrmont using eth1 infura endpoint but it looks like that the beacon node is failing as it keeps sending this error:

ERRO Failed to update eth1 cache             error: Failed to update eth1 cache: GetDepositLogsFailed("Eth1 node returned error: {\"code\":-32005,\"message\":\"query returned more than 10000 results\"}"), retry_millis: 7000, service: eth1_rpc

this is the command i used to start the beacon node:
lighthouse bn -d <local-dir>  --testnet pyrmont --staking --eth1-endpoint <https://infura-endpoint>

my validator account is already "inactive" and failing it's duties thus being slashed. 
anyone could tell what am i doing wrong?

**protolambda** 16:04
Lighthouse has a flag to adjust how many blocks are queried per api call. Make it lower, and you get less log results per call, and it will work.

**protolambda** 16:05
Try the lighthouse or ethstaker discord for more help.

**dhiaslm** 16:09
p.s the same "bn" command without --testnet pyrmont flag is starting the beacon node on medalla (per default) sending back sync messages without any problem !!

**protolambda** 16:14
Yea, different testnet, different deposit contract, with less events per second. Pyrmont was started with 100.000 deposits, executed within half a day. That's a lot of logs per block

**protolambda** 16:15
Also, update to latest lighthouse. Mainnet should become default I think

**dhiaslm** 16:31
so i randomly changed this flag --eth1-blocks-per-log-query 100 (default is 1000 according to the --help menu) and it works without that error now. thanks for the help!

**protolambda** 22:53
pyrmont eth2stats server is acting weird, restarting it, should be back online soon

**protolambda** 23:17
eth2stats will be offline for a bit, looks like it has a problem with one of the connecting users, will fix that. (update; it's back online)


### 2020-11-27

**handelaar2** 07:45
<@!203220829473996800> Also no epoch/slot/time counter on https://pyrmont.eth2.wtf Or am I missing something?.......Related question: Why not use https://eth2stats.io for 'eth2stats' like with the other testnets of the past?
[attachment: 2020-11-27_08-39-33.png]

**protolambda** 14:56
Timer should work, maybe reload the page? It's a different domain because it's not maintained by the same people anymore. Eth2stats.io was used by Alethio, the original creators, but they stopped and split up in different consensys projects. Now I'm just hosting it for Pyrmont

**handelaar2** 17:44
<@!203220829473996800> ok, timer works for me in Firefox but not Safari (eth2stats.io does work in Safari). Strange.  ...................... <@!386151184869752834> do you know what are the future plans of the eth2stats.io domain? Will it host a "mainnet tab"? Will it be maintained in the future or wil the domain be transferred to somebody else (EF?)


### 2020-11-28

**alex.g.t** 01:14
<@219523277163331586> a team within consensys will take over hosting and maintenance, eta at most a couple of weeks i’d say. could of done with the process happening sooner but at least it s moving

**mysticryuujin** 23:06
Proto, are you or anyone you know of planning to host a stats page for mainnet?

**protolambda** 23:46
Still in doubt of doing so. We can definitely host one, but I feel uneasy about encouraging users to leak all that data of mainnet nodes publicly. It won't hurt a good set up, but it's an easy way to Dox yourself


### 2020-11-29

**varak42** 05:01
I was interested in working on something like that, if there is an effort to do so I'd like to contribute or take part

**varak42** 05:02
I can see the doxxing problem, but I think we could learn a lot from the data, esp if we had public data source to refrence


### 2020-12-01

**butta** 15:47
serenity now


### 2020-12-05

**potuz** 10:44
<@!203220829473996800> Here's something that you may be able to check on pyrmont. I noticed on mainnet that my attestations on slots that are 0 mod 32 vote for the wrong head and target. In all cases it was also the fact that the block came in late (6.5 seconds the first one and 11.8 the second one).  Now I can't do statistics with such a small sample. But I suppose that you will see a strong correlation between missed target votes and votes on slots multiple of 32. Assuming that late-arriving blocks are equally distributed across slots, you will be much more likely to have the wrong target (since you still point to the previous epoch) during slot 0. But even without this assumption, it seems reasonable that during the first slot clients are lower on resources since processing epoch boundaries takes a toll.

**jgm** 10:56
That's a known issue.  There are two problems.  First is the time it takes for the beacon node to carry out the epohc transition.  Various efficienceis can be brought in to play here.  Second is that validator clients don't know when the epoch transition is complete and they are able to fetch attestation data.  That could be fixed by providing an event from the beacon node to the valdiator client, but my attempts to push for this haven't met with a lot of takeup.

**benjaminion** 11:05
Some of Vitalik's latest proposals seek to reduce the spike in load at epoch boundaries: https://hackmd.io/@HWeNw8hNRimMm2m2GH56Cw/HkTzLKOov

**potuz** 11:21
indeed, out of my last 1000 attestations on pyrmont I see 19 wrong target votes, All but two are on the first slot of the epoch, and the two that aren't are on the second slot!

**potuz** 11:22
Yeah I saw that proposal today.

**potuz** 11:37
out of those 1000 attestations 21 are on slots multiple of 32, so this means that essentially I am missing all target votes on the first slots of epochs

**potuz** 11:39
well actually 42 are on slots multiple of 32

**potuz** 11:39
was counting wrong the lines

**potuz** 11:39
so I miss half of them

**benjaminion** 11:48
We have some improvements in progress in Teku (https://github.com/ConsenSys/teku/pull/3352) - this is merged in master and is soak-testing now on some of our Pyrmont nodes. May not make it into the very next release, but certainly the one after that, all being well. Pyrmont's size really challenges the epoch processing: we're not seeing this have any impact at all on mainnet for now.

**potuz** 11:49
My numbers above for pyrmont are more or less compatible with mainnet

**potuz** 11:50
Just that I have a smaller sample

**potuz** 11:50
For mainnet

**potuz** 11:51
But I'm averaging 1% of blocks coming late and if 50% of the slots multiple of 32 come late (with an average of 1% across all slots) I guess is really the issue of proposals just being late at the beginning of epochs

**potuz** 11:56
Prysm already precomputes the validator statuses though

**nishant0** 12:11
While epoch transitions are expensive, it does seem off that this leads to a delay for a large amount of validators. Epoch transitions might add in an additional 50-100ms to the block processing time( last time I benchmarked) , This shouldn't lead to constant delays for the whole network, gossip validation just verifies the block validity and proposer index( which works irrespective the same for normal slots and transition slots)

**jgm** 13:03
I don't have metrics for Pyrmont, but for Medalla there was a noticeable difference between block arrival times for slot 0 and other slots, in the order of 500ms if I remember correctly.

**jgm** 13:03
I'll see if I can throw together something that can fetch these times for Pyrmont

**potuz** 13:18
I can quickly get these for pyrmont in my case today

**jgm** 13:39
I'm gathering `slot,slot%32,delay` with delay in ms for both pyrmont and mainnet.  Will dump the CSVs here once they have gathered some data.

**potuz** 14:22
I'm cooking but will do that retroactively for 10k slots in a bit

**potuz** 14:22
We only need the buckets per slot mod 32  i suppose

**jgm** 14:32
Useful for lining up data across multiple nodes, though.

**potuz** 15:11
That is the count of slots I got in each one

**potuz** 15:11
Ahh, let me normalize better

**potuz** 15:12
This is what I got for mainnet :

**potuz** 15:12
```
0  count: 777  delay: 2.01  threshold: 55
1  count: 862  delay: 1.24  threshold: 44
2  count: 860  delay: 0.96  threshold: 7
3  count: 868  delay: 0.96  threshold: 13
4  count: 871  delay: 0.89  threshold: 9
5  count: 872  delay: 0.92  threshold: 12
6  count: 873  delay: 0.84  threshold: 11
7  count: 863  delay: 0.74  threshold: 8
8  count: 872  delay: 0.76  threshold: 6
9  count: 864  delay: 0.83  threshold: 10
10  count: 863  delay: 0.75  threshold: 4
11  count: 867  delay: 0.82  threshold: 9
12  count: 873  delay: 0.82  threshold: 9
13  count: 865  delay: 0.82  threshold: 13
14  count: 869  delay: 0.75  threshold: 4
15  count: 864  delay: 0.76  threshold: 5
16  count: 870  delay: 0.73  threshold: 4
17  count: 865  delay: 0.87  threshold: 6
18  count: 865  delay: 0.81  threshold: 10
19  count: 872  delay: 0.70  threshold: 2
20  count: 867  delay: 0.78  threshold: 9
21  count: 866  delay: 0.74  threshold: 4
22  count: 865  delay: 0.82  threshold: 7
23  count: 868  delay: 0.81  threshold: 11
24  count: 854  delay: 0.78  threshold: 8
25  count: 864  delay: 0.78  threshold: 8
26  count: 870  delay: 0.80  threshold: 14
27  count: 863  delay: 0.81  threshold: 8
28  count: 868  delay: 0.95  threshold: 7
29  count: 860  delay: 0.92  threshold: 9
30  count: 867  delay: 0.92  threshold: 8
31  count: 858  delay: 0.89  threshold: 6
```

**potuz** 15:12
count is the number of slots in each congruence class modulo 32

**potuz** 15:12
delay is the average delay in seconds

**potuz** 15:12
and threshold is the number of blocks received after 4 seconds

**potuz** 15:13
I think it's clear that there's a big statistical difference between the first couple of slots on an epoch

**potuz** 15:13
and the rest

**potuz** 15:14
These are my numbers of pyrmont:
```
0  count: 1274  delay: 7.97  threshold: 675
1  count: 1274  delay: 4.15  threshold: 262
2  count: 1274  delay: 2.57  threshold: 81
3  count: 1280  delay: 1.62  threshold: 30
4  count: 1272  delay: 1.94  threshold: 17
5  count: 1280  delay: 1.58  threshold: 18
6  count: 1279  delay: 1.32  threshold: 14
7  count: 1283  delay: 1.79  threshold: 8
8  count: 1268  delay: 1.27  threshold: 12
9  count: 1278  delay: 1.00  threshold: 7
10  count: 1282  delay: 1.01  threshold: 9
11  count: 1271  delay: 1.41  threshold: 14
12  count: 1273  delay: 0.99  threshold: 5
13  count: 1282  delay: 1.16  threshold: 9
14  count: 1282  delay: 1.09  threshold: 10
15  count: 1275  delay: 0.94  threshold: 3
16  count: 1262  delay: 1.10  threshold: 10
17  count: 1278  delay: 1.04  threshold: 10
18  count: 1275  delay: 0.97  threshold: 6
19  count: 1280  delay: 1.02  threshold: 12
20  count: 1272  delay: 0.99  threshold: 10
21  count: 1262  delay: 0.97  threshold: 10
22  count: 1267  delay: 1.38  threshold: 5
23  count: 1290  delay: 1.07  threshold: 8
24  count: 1280  delay: 1.08  threshold: 11
25  count: 1277  delay: 1.00  threshold: 8
26  count: 1282  delay: 1.16  threshold: 15
27  count: 1276  delay: 1.00  threshold: 11
28  count: 1285  delay: 0.97  threshold: 7
29  count: 1282  delay: 1.05  threshold: 8
30  count: 1276  delay: 0.99  threshold: 9
31  count: 1271  delay: 0.99  threshold: 12
```

**jgm** 15:14
The fact the delay leaks in to the second slot is very concerning.

**potuz** 15:14
It's worse, I can include dispersion and remove outliers if you want, but I think it's unnecessary

**potuz** 15:15
It's clear in both networks, and perhaps <@!203220829473996800> and the teams cannot see this in pyrmont because of the localized nature of the network

**potuz** 15:15
I'm outside of their cluster, this is something to look at I think

**jgm** 15:15
If you have all the raw numbers then a distribution of the delay for 0, 1 and 2 would be interesting.

**potuz** 15:16
do you mean give you buckets for each one of them? sure I can do that say < "0,5,  1, 2, 4, 10, \infty" seconds?

**potuz** 15:16
I can quickly code that

**jgm** 15:17
Yeah, if you can bucket it in 0.1s increments that would be interesting

**potuz** 15:17
that should probably be exponential

**jgm** 15:17
I'm suspecting that by slot 2 you're going to be seeing many more attestations in the first couple of buckets than in slot 0

**jgm** 15:18
It's less the distribution for a single slot than the comparision between slots 0 and 2 (for example)

**potuz** 15:19
no no I mean that the size of the buckets should be increasing

**jgm** 15:20
Ah right.  Linear buckets should be fine for this purpose; we're just looking to get a rough idea of if even the best/fastest nodes are running late due to the epoch transition

**potuz** 15:27
This is pyrmont (I guess not enough data for mainnet)

**potuz** 15:28
wait again need to normalize

**potuz** 15:30
```
$ ./slot-delay.py 
0  count: 1276  delay: 7.97  < 0.1: 0  <0.2: 0 <0.3:0 <0.4:0  <0.5:0 <1:0 <2:92 <4:508 <10:325  <∞:351
1  count: 1275  delay: 4.15  < 0.1: 0  <0.2: 0 <0.3:0 <0.4:2  <0.5:2 <1:64 <2:600 <4:345 <10:189  <∞:73
2  count: 1276  delay: 2.57  < 0.1: 0  <0.2: 0 <0.3:6 <0.4:22  <0.5:37 <1:298 <2:743 <4:88 <10:25  <∞:57
3  count: 1282  delay: 1.62  < 0.1: 0  <0.2: 1 <0.3:6 <0.4:20  <0.5:55 <1:367 <2:763 <4:40 <10:17  <∞:13
```

**potuz** 15:30
Is it understandable?

**potuz** 15:30
perhaps better grained between 500ms and 1 second?

**potuz** 15:31
But it does get better between slot 0 and slot 3, I can give you all slots if you want too

**jgm** 15:33
<0.5 and <1 show the low end, <4 gives an idea of why we see problems with attesting to the correct head in the first slot, particularly.

**potuz** 15:34
Yeah that's why I stopped there the 0.1 scale

**potuz** 15:34
We need less than 4 and strictly less

**potuz** 15:34
To be able to attest

**jgm** 15:35
One node is only one data point, of course, so there will be variance, but it's suitably indicative.

**potuz** 15:35
Yeah, but I'm seeing the same on two different networks

**nishant0** 16:06
Wow, that is a delay of 8 seconds

**potuz** 16:06
That's The average

**potuz** 16:07
Half the blocks in that slot are lost cause they come after 4 seconds

**potuz** 16:07
This explains exactly how half my votes on that slot are on the wrong target

**potuz** 16:08
So this is taking about 1/192 of our earnings :)

**nishant0** 16:08
Yeah its not great lol

**potuz** 16:09
Oh no, multiply that by two

**potuz** 16:09
Cause you can't get head right either

**potuz** 16:09
Then it becomes 1% of our earnings

**nishant0** 16:10
Trying to understand why there is such a big disparity, does block production take that much longer for a 
block at `slot % 32 == 0`

**potuz** 16:11
I wander if this can be turned into an attack vector since you know that half the network is not attesting on this slot

**nishant0** 16:11
It shouldn't be so much longer, that half the votes end up on the older head

**potuz** 16:12
That's also something we can check, grab a few of these blocks and check if half the attestations are on the wrong target. <@144468805697929216> do you have this automatically? I can code it too if you don't have this

**potuz** 16:13
That will be across the whole network and not only my node

**potuz** 16:14
Mainnet is so smooth that we can do this only with slots congruent to 1 mod 32

**potuz** 16:23
<@476250636548308992> it's also an indication that the resources used in epoch transition are responsible for this, the fact that pyrmont, with 105K validators has horrible delays compared to mainnet

**jgm** 16:31
I don't have that to hand, sorry

**jgm** 16:32
Could also be that pyrmont servers are underpowered compared to their mainnet equivalents

**potuz** 16:33
I can do that, it will take a little more cause I don't keep the whole blocks. But I'll code this as soon as the two here fall asleep

**nishant0** 16:37
That makes sense, might be something in the gossip layer , we will dig into this

**potuz** 17:54
So these are my numbers from the last few epochs on pyrmont. I took the second slot on each epoch and counted how many right votes on target it had:
```
Epoch : 3880, correct: 0.00%, wrong: 100.00%
Epoch : 3879, correct: 69.15%, wrong: 30.85%
Epoch : 3878, correct: 41.85%, wrong: 58.15%
Epoch : 3877, correct: 1.89%, wrong: 98.11%
Epoch : 3876, correct: 32.17%, wrong: 67.83%
Epoch : 3875, correct: 30.33%, wrong: 69.67%
Epoch : 3874, correct: 29.62%, wrong: 70.38%
Epoch : 3873, correct: 1.57%, wrong: 98.43%
Epoch : 3872, correct: 0.07%, wrong: 99.93%
Epoch : 3871, correct: 4.91%, wrong: 95.09%
Epoch : 3870, correct: 30.76%, wrong: 69.24%
Epoch : 3869, correct: 0.05%, wrong: 99.95%
Epoch : 3868, correct: 59.82%, wrong: 40.18%
Epoch : 3867, correct: 0.00%, wrong: 100.00%
Total, correct: 22.27%, wrong: 77.73%
```

**potuz** 17:54
My node does not keep blocks more than those: but it's a brutal result!

**potuz** 17:54
Mainnet is bad, but it way better than this:

**potuz** 17:55
```
Epoch : 954, correct: 98.59%, wrong: 1.41%
Epoch : 953, correct: 0.00%, wrong: 100.00%
Epoch : 952, correct: 97.00%, wrong: 3.00%
Epoch : 951, correct: 47.21%, wrong: 52.79%
Epoch : 950, correct: 100.00%, wrong: 0.00%
Epoch : 949, correct: 98.01%, wrong: 1.99%
Epoch : 948, correct: 100.00%, wrong: 0.00%
Epoch : 947, correct: 83.76%, wrong: 16.24%
Epoch : 946, correct: 80.26%, wrong: 19.74%
Epoch : 945, correct: 99.72%, wrong: 0.28%
Epoch : 944, correct: 100.00%, wrong: 0.00%
Epoch : 943, correct: 92.02%, wrong: 7.98%
Epoch : 942, correct: 100.00%, wrong: 0.00%
Epoch : 941, correct: 99.56%, wrong: 0.44%
Epoch : 940, correct: 96.37%, wrong: 3.63%
Epoch : 939, correct: 98.67%, wrong: 1.33%
Epoch : 938, correct: 97.55%, wrong: 2.45%
Epoch : 937, correct: 99.02%, wrong: 0.98%
Epoch : 936, correct: 44.53%, wrong: 55.47%
Epoch : 935, correct: 98.84%, wrong: 1.16%
Epoch : 934, correct: 96.81%, wrong: 3.19%
Epoch : 933, correct: 84.10%, wrong: 15.90%
Epoch : 932, correct: 95.08%, wrong: 4.92%
Epoch : 931, correct: 97.90%, wrong: 2.10%
Epoch : 930, correct: 96.10%, wrong: 3.90%
Epoch : 929, correct: 100.00%, wrong: 0.00%
Epoch : 928, correct: 99.24%, wrong: 0.76%
Epoch : 927, correct: 96.87%, wrong: 3.13%
Epoch : 926, correct: 81.61%, wrong: 18.39%
Epoch : 925, correct: 0.00%, wrong: 100.00%
Epoch : 924, correct: 94.53%, wrong: 5.47%
Epoch : 923, correct: 100.00%, wrong: 0.00%
Epoch : 922, correct: 97.78%, wrong: 2.22%
Epoch : 921, correct: 99.31%, wrong: 0.69%
Epoch : 920, correct: 99.44%, wrong: 0.56%
Epoch : 919, correct: 98.96%, wrong: 1.04%
Epoch : 918, correct: 81.49%, wrong: 18.51%
Epoch : 917, correct: 100.00%, wrong: 0.00%
Epoch : 916, correct: 98.33%, wrong: 1.67%
```

**potuz** 17:55
```
...
Total, correct: 75.42%, wrong: 24.58%
```

**potuz** 17:56
The total is over 100 epochs but it's too long for Discord

**potuz** 17:56
if anyone wants the data I can send it

**potuz** 18:00
doing pyrmont over 500 epochs gives the same statistics: 75% of wrong votes on the first slot block

**potuz** 18:00
So that's more than 1% of everyone's earnings

**potuz** 18:01
Mainnet over 500  epochs goes up to 30% wrong

**potuz** 18:03
So this is across the whole network and not only my own node


### 2020-12-06

**protolambda** 15:41
<@!755590043632140352> about the epoch transition hiccups: it's not entirely new, we've seen it in CPU load and gossip too, as well as block-reorgs (note that teku also counts late blocks as reorgs in their metrics, I think). See graphs in https://github.com/ConsenSys/teku/issues/3326
Teku has two open PRs for epoch optimizations (not running it when not necessary, and catch up with optimizations of other clients). I've merged them with latest branch and built a docker image `protolambda/teku:fasterteku`, and about to try them out on Pyrmont.


### 2020-12-07

**arnetheduck** 09:26
one final thing that hits epoch transitions is database pruning: when finalization happens, we can get rid of a lot of stuff and this takes places on the transition usually - in the future, we'll likely queue up such work and spread it out for when there is less processing to do, but for internal consistency reasons, doing it right on finalization is the easiest strategy - it would be interesting to see the effect of this vs the effect of having many heads


### 2020-12-08

**protolambda** 02:41
Warning: I'm moving a ton of validators and updating nodes, should be a temporary 10% decrease in testnet participation, two times over the next hour or two.

**protolambda** 03:16
Probably hitting 75%, all good though, taking my time

**ajsutton** 03:57
ooo 69%.  I guess I wait to deploy my latest experiment to a few nodes... 🙂

**protolambda** 03:57
I'm putting back the old nodes online, hit a problem with new deployment

**ajsutton** 03:58
I don't think its an issue.  A bit of non-finalization is good for us every now and then (on a testnet at least).

**protolambda** 03:59
The validators were using the old mnemonic derivation, and I think I either used the new one, or maybe the wrong one. Either way, deployed the wrong validators. Old nodes are coming back up now, no problem

**protolambda** 04:05
Oh well, checking keystore generation to see what happened to the validator deployments, and will retry after the net is healthy and ready again (and 10% at a time, if I am more careful about node selection)

**protolambda** 05:09
Fixed the keystore problem, correct mnemonic is used now, redeploying 10% slowly

**protolambda** 05:58
FYI: EF validators redistributed: validator keys don't match old client type anymore, still a 1/4 split between all though. Beaconchain tags will be updated later. Block graffiti is always up to date, if you need data for analysis. Sorry for the inconvenience, we had to make some changes to the our infra.

**protolambda** 16:31
EF nodes running well now, but resolving a new issue where Prysm validators started timing out on GRPC to beacons. Should be back up from 85% to 90% network performance later today

**protolambda** 18:56
Update: we're hovering around 84% on Pyrmont now: there is some issue with our Prysm nodes we are investigating, and validators of the Prylabs team are also partially offline.


### 2020-12-10

**potuz** 12:39
Arghh I was about to post that I don't see any prysm blocks

**potuz** 12:40
Are pryslabs nodes also down <@!476250636548308992> or you guys are not posting any graffiti now?

**potuz** 12:48
This is the breakdown by client that I can identify since yesterday, no prysm nodes unfortunately
[attachment: nim.jpg]

**potuz** 12:49
On slot zero Nimbus either performs better than the rest or much worse

**potuz** 12:49
There's essentially a gap from 2 seconds to 4

**nishant0** 12:49
hey will check now

**potuz** 12:50
Lighthouse and Teku are doing well, there's the 2 second delay but both are at least submitting before 4s

**jgm** 13:26
(An aside, but blocks that come up right against the 4s limit are probably most problematic, because they're the ones most likely to split the subsequent vote in that slot.  Way before 4s and everyone hears about the new block, after 4s and no-one hears about the new block.)

**potuz** 13:31
I wander what Nimbus does to get that gap in slot 0. There are plenty of points to believe there is such a gap indeed

**potuz** 13:33
And I would really like to know if Lighthouse 1 second minimum is Network topology or their performance, if someone else does the same measurement on a lighthouse node and finds something different it will be concerning

**terence0083** 14:59
We are drawing. Anything that draws on the graffiti wall is us

**potuz** 15:00
Oh there's no way we can be sure of that

**potuz** 15:00
But let me update on that basis

**terence0083** 15:01
We have 20% of the validators, it's good enough for sampling

**potuz** 15:05
[attachment: prys2.jpg]

**potuz** 15:05
That's the client breakdown then

**potuz** 15:05
Prysm is badly performing on the first slot

**potuz** 15:06
almost all blocks are being lost

**potuz** 15:06
and it's poorly performing on all slots compared to Teku. So by this measure we have "Teku > Prysm = Nimbus > Lighthouse"  on slots >2 mod (32)

**potuz** 15:07
it's interesting that lighthouse and prysm are reverted on slot 0

**potuz** 15:07
this may shed some light in the issue, if we compare the methods of precomputing

**potuz** 15:16
I'll continue gathering data, but it's kind of clear from the clustering pattern that this is already the picture

**potuz** 15:19
1) Lighthouse has a problem submitting blocks, a minimum delay of 1 second is not good (I'd like independent confirmation of this)
2) All nodes have a problem in slot 0, but prysm has a particular one: none of it's blocks can be voted.
3) Nimbus has a strange gap on this slot and is the only node with lots of really delayed blocks.
4) Teku outperforms all clients by orders of magnitude in deploying a block

**potuz** 15:20
<@!340345049063882753> What's also clear is that your commit has an impact in slots > 1, it's been consistently better than <@!203220829473996800>'s

**potuz** 15:20
Although I do not have many points by proto to infer this yet

**potuz** 15:20
hopefully it'll be confirmed in a couple of days.

**protolambda** 15:47
I wonder how much network latency plays a role here. The nodes of each team are generally in different regions.
Lighthouse likely in Sydney, Teku in US-east, since EF change we host ours in Mumbai, Nimbus is likely EU, Prysm likely in US too. Where is your monitoring node <@!755590043632140352> ?

**potuz** 15:48
I'm in Rio de janeiro, this is a concern I mentioned, however, if anything, the percentage of bad votes on the first slots is a network invariant, and it's consistent with this data

**protolambda** 15:49
Right, the start of the epoch is definitely worth looking into

**potuz** 15:49
But that as a whole, i cannot say anything about clients

**protolambda** 15:49
just wonder why lighthouse is so consistently offset, while they perform otherwise very well

**djrtwo** 15:49
The consistency is the suspicious part

**potuz** 15:50
Exactly

**potuz** 15:50
I'd suspect they are just delaying the proposal

**potuz** 15:53
I think I can deploy a lighthouse node in RIMS (Kyoto) and monitor closer, I'll see if I gather time next week if noone with a lighthouse node does it before

**potuz** 16:01
Ah right that's a way of correlating: we can grab the votes of slot+1 since inclusion distance is perfect in pyrmont. And try to see if there's statistical difference among blocks proposed by client. This will be independent of my node at least. But this will take processing power I'm not sure I want to do this on the same computer I run my lonely validator :)

**ajsutton** 19:57
I've discovered a couple of places I can significantly improve Teku's block import performance which should help us attest correctly more often in the first slot - won't reduce block proposal times though.  But I also haven't gotten to precomputing the epoch transition and duties yet.

**potuz** 20:00
I am currently gathering vote distribution vs block proposed under some mild assumptions in pyrmont. I am seeing some interesting facts. Should have some relevant data in just a few hours. I could do this immediately with previous blocks, but since I'm streaming anyway I decided to add this to the other script.

**potuz** 20:15
Is there a good measure on the amount of reorgs that currently we have in pyrmont?

**potuz** 20:15
I am assuming it's almost never forked, but I am seeing many blocks with all votes wrong

**ajsutton** 20:22
One thing to note (related to <@!144468805697929216> 's comment from somewhere back up in the history) is that a block doesn't have to receive any votes to become the chain head - votes are only used to select between two forks so if there's only one block that descends from your current chain head it is automatically your new chain head.

Net result is that if there aren't competing forks, and you get a block between when you attest and when the next block is created, it will become your chain head even though you voted to say that the slot was empty. So it's blocks that arrive after 4 seconds that are the worst - everyone gets the vote wrong.

**ajsutton** 20:23
Interestingly, this means there's actually some incentive for a node to ignore a block it receives after creating attestations if it can see that the majority of other validators also voted for an empty slot.  It could deliberately orphan the late block and thus be rewarded for voting correctly.

**potuz** 21:28
What I can't explain is why am I seeing so many wrong votes for target even in late slots in the epoch.

**potuz** 21:29
my guess is that some nodes completely ignored or didn't even get the first block, and continue voting for the previous epoch

**sproul** 22:35
The Lighthouse nodes are geographically distributed, so it's unlikely to be a latency thing. We're seeing 500ms for block production in Lighthouse's metrics and will investigate today

**potuz** 22:50
To be fair there's one systemic bias in this data and it's that I'm taking the timestamp after prysm syncs the block. I could patch my node to get the arrival timestamp but given the scale of the results I figured this was very minor


### 2020-12-11

**ralexstokes** 00:49
> many wrong votes for target even in late slots in the epoch
can't immediately add anything other than an observation that on medalla, i found that attestations had the correct target only ~66% of the time over a very large range of the chain

**ralexstokes** 00:50
i chalked it up to poor network integrity given testnet conditions

**ralexstokes** 00:50
do you have any numbers on the data you are seeing on pyrmont?

**potuz** 00:51
I am still gathering, just started today will post probably the day after tomorrow, last I checked 77% of the votes on slot 0 mod 32 where wrong

**potuz** 00:51
and on mainnet it was about 30%

**ralexstokes** 00:52
30% is higher than i would expect on mainnet -- time to do some chain analysis...

**potuz** 00:52
I started collecting again cause I want to correlate also head vote with the client proposing the previous vote, and the delay in the block, this will take a couple of days

**ajsutton** 00:52
Just to confirm, you mean the target root is wrong, not the head root right?

**potuz** 00:53
well on slot 0 it means both

**potuz** 00:54
you get both the target and the head wrong

**potuz** 00:54
when you didn't get the first block

**potuz** 00:54
on time

**potuz** 00:54
But I am seeing target wrong on later slots as well, also with wrong head of course but the latter I understand more

**ajsutton** 00:55
Yeah, later in the epoch I can understand head being wrong, but agree its very surprising that target is.

**potuz** 01:02
I'll have enough to post something meaningful by client tomorrow,  there should be a clear correlation between arrival time and vote, but I also wander about the clients themselves. What I am doing is very straightforward: grab slot, delay, graffiti for the block in slot N and the votes for the block in slot N+1, declare correct those that had the same root as the block my node thought is target in slot 0 and  declare correct votes on head those votes on the root of slot N. So I am assuming that a) My node is on the canonical chain and b) all blocks I am getting are on the canonical chain. This is a strong asumption but it's fine in the long term since I only care about aggregates. So I am seeing obvious correlations that slot came late, head vote was bad. But also I seeing some other weird stuff

**potuz** 18:25
I ran with newer data for about a day collection and got 17,5% this time, matches up with my own improvement on slot 0 and some issues open on prysm. Will post all findings in a bit


### 2020-12-13

**ajsutton** 21:47
<@!755590043632140352> Heads up, I'm updating our Teku nodes.  Includes a bunch more optimisations but mostly for block import, not creation so not sure it will help reduce delays on producing the first block, though it may reduce delays in validating and rebroadcasting gossip which could help.

**ajsutton** 21:50
It's version `v20.12.0+27-gdf6e433`

**potuz** 21:59
Thanks <@340345049063882753>  for keeping me posted. My mind is elsewhere these days, but I'm grabbing everything. The graffiti is very useful, perhaps in a few days I can give you numbers (if any) that differentiate your different commits. I have enough points for two different commits already

**ajsutton** 22:04
No pressure to do anything if you've got other stuff going on. I can get a lot of stats on how our nodes are going - particularly with attestation performance and will try and find a good way to capture block timings via metrics as well.

**ajsutton** 22:04
Unfortunately most of the histogram type data that comes through prometheus has a pretty low level of accuracy so its not easy to get good data out of it without burning a lot of disk space.

**potuz** 22:11
Yeah Prometheus is not the right thing to use, perhaps Influxdb is better in that you can push info to it with the right timestamp. I'm just using a straightforward approach which is grab the stream of blocks and use the timestamp of the log. I can patch the node to log before the block is synced, but <@!476250636548308992> benchmarked it at just a few miliseconds difference so it's not worth it.

**ajsutton** 22:13
We have HdrHistogram internally already and export bits of that data to Prometheus to give a basic view but I'm very tempted to add an API endpoint to just get the raw histogram data. Then its perfectly accurate and HdrHistogram is reasonably popular so a bunch of tools can work with its data well.

**potuz** 22:58
In any case in my last benchmark Teku outperforms every client by orders of magnitude on block delay. Slot zero is still a problem and I've been told you teams are discussing about this but the very little I've seen seems to be focused on caching and precomputing while it's not clear to me that p2p issues have been ruled out. What I mean to say is that it's not clear to me is this is something that you can solve on your own client by yourself

**ajsutton** 23:08
Yeah the numbers are surprising to me and I can't entirely explain it.  The latest changes should help propagation of blocks so will be interesting to see if there's any benefit from that, but as you say I'm not sure if Teku nodes themselves are going to be enough to make a difference.


### 2020-12-15

**potuz** 15:40
Hi guys what's happening here? https://pyrmont.beaconcha.in/blocks

**potuz** 15:40
That's across all proposers, not one single team/node

**potuz** 15:43
starting on block 194784 all orphaned/missing

**potuz** 15:44
is it an issue with pyrmont or beaconcha.in? <@!97774605351010304>

**butta** 15:44
not that i am aware of

**butta** 15:44
<@!514429265001971732>

**potuz** 15:56
I can see those blocks in my node, so I don't think they are orphaned

**butta** 16:06
the pyrmont explorer was down ~12h ago, caused some issues. We'll look into it tomorrow

**potuz** 16:09
👍

**ppf.** 16:22
yep, in addition to that I switched to a new prysm-node and at that moment something might have caused some issues

**ppf.** 16:23
anyway I am not 100% sure if there is not a bug in our exporter regarding orphaned blocks, will definitely look closer into this

**sky.cactus** 18:42
Is pyrmont working correctly?  These two validators have deposited, but they have been stuck "pending" since:
<https://pyrmont.beaconcha.in/validator/ac0bf28147ec8ecafebd2d524963728acd3fca6e590626ceb3e6a4f5cf8f57b8c6b259f29745952cb5ce62f04a4ae36c>
<https://pyrmont.beaconcha.in/validator/b6fd24a8b74ddf4b92d086d4ec15f991bf3c5c4d67dbe80378d677ef0486eda4376d2057703b40f5a884910d3d6619fa>

**sky.cactus** 18:43
The beaconcha.in site has said "around 1 hours" and "a few secs ago" for many hours now.

**potuz** 18:53
<@!301186049323958275> I do not see those validators in my node either

**potuz** 18:54
the deposit seems to be only 4 hours ago

**potuz** 18:54
it should take minimum 8 hours for it to appear in ETH2

**potuz** 18:55
but yes, beaconcha.in is not displaying that info correctly now

**sky.cactus** 18:59
One is from 10 hours ago.

**potuz** 19:03
That's still fine, you need 8 hours from the lookahead to ETH1, and after that you need to be voted in

**potuz** 19:04
The period of voting lasts 64 epochs,

**sky.cactus** 19:05
So 8 hours plus some unknown amount of time beyond that?

**potuz** 19:06
it's not really unknown on pyrmont cause the network is voting very well, we can estimate it well

**potuz** 19:06
let' s see

**potuz** 19:07
the current blocks are voting for the ETH1 block 3928807

**potuz** 19:08
The older validator here made it' s deposit in block

**potuz** 19:08
3929932

**potuz** 19:08
so it won't be voted in this period

**protolambda** 19:09
Worst case, if only limited by eth1 voting, not by a validator queue, would be 8 hour follow distance + 8 hour voting period (i.e. very first block of voting period, have to wait till end, if there's eth1 consensus at all among validators). Or 8+4 if voting is optimal but bad deposit timing.

**potuz** 19:09
hence it will be aprox 33 epochs after the next epoch multiple of 64

**potuz** 19:09
That' s about epoch 6113

**potuz** 19:10
ooops, sorry

**potuz** 19:10
6177

**potuz** 19:11
So that is 230 minutes, almost 4 hours

**potuz** 19:12
for it to be voted in

**sky.cactus** 19:24
It would be cool if these estimates were available in various tools.

**potuz** 19:39
That's actually not hard to implement perhaps beaconcha.in can include it. Of course there's no way of estimating when you will be active since this depends on the deposits

**potuz** 19:40
I may be wrong by a few epochs cause there are a few missed blocks of on pyrmont, but it shouldn't be much more than 4 hours since that post above


### 2020-12-16

**sky.cactus** 02:42
It has now been 18 hours, still pending.  😖

**potuz** 03:41
Wait still the 10 hours deposit that I estimated or the other one?

**potuz** 03:42
If it's the 10n hours one there may not be majority?

**potuz** 03:42
Doubt it

**ajsutton** 03:42
I think there was an eth1 node configuration issue which has caused pyrmont to not agree on a new eth1 block.  Config has now been fixed but it will basically reset the clock on getting a vote through.

**ajsutton** 03:43
https://goerli.etherscan.io/block/0x3074634a06770db69919ccdc49f429a9997683b7b7d17e4d13016776a3092710 is the latest block pyrmont is currently recognising which is 23 hours ago.

**sky.cactus** 03:44
The one that was at 10h when we last spoke is now at 18h and still isn't registered.

**sky.cactus** 03:44
<https://pyrmont.beaconcha.in/validator/b6fd24a8b74ddf4b92d086d4ec15f991bf3c5c4d67dbe80378d677ef0486eda4376d2057703b40f5a884910d3d6619fa>

**sky.cactus** 03:45
[attachment: unknown.png]

**ajsutton** 03:45
"This validator will be activated approximately a few secs ago" 🤣

**potuz** 03:45
Oh yeah that's the same block that I saw as last one about 8 hours ago

**potuz** 03:45
That validator got really unlucky

**sky.cactus** 03:45
It has been "a few seconds ago" for about 18 hours.  😛

**potuz** 03:46
Basically the network stopped processing deposits right when it was it's turn

**sky.cactus** 03:46
Ah, so the network is in an unhealthy state at the moment?

**sky.cactus** 03:46
Where can one see that?

**potuz** 03:46
When i checked it was like 5 epochs until the end of the voting period

**ajsutton** 03:46
Looks like voting is back on track for eth1 now so things will get moving again. I don't have a view of how many more votes are required yet.

**ajsutton** 03:47
Normally I look at the data in a chaind database but I don't have one for pyrmont at the moment.  I ran `curl http://localhost:5051/eth/v1/debug/beacon/states/head | jq .data.eth1_data` against Teku to find the current eth1 block that was recognised.

**ajsutton** 03:47
You have to go through each block checking what they're voting for to calculate how much longer before a new block is ready.  chaind makes that a simple SQL query but its painful otherwise.

**ajsutton** 03:48
I have checked a few blocks to confirm the different groups were agreeing and they all now seem to be voting for https://goerli.etherscan.io/block/0xd4a3bf08eb6b22be896e430e9d8c9ccd2c1369fe57eab3ddb5702c775c7dc9af

**sproul** 03:49
Would be great to have the block explorers display the voting progress too (I know it's probably on the radar already)

**potuz** 03:51
Checking here, but on a cell is painful

**potuz** 03:58
My script is hanging here, and it's too late in bed to pull out the laptop, my wife will kill me 😆

**potuz** 04:04
Oh it's python 3.9, will need to reinstall lots of things, not from this cell :(

**potuz** 04:08
<@203220829473996800> eth2spec is not installing from pip

**potuz** 04:08
Milago-bls-binding is too new

**sproul** 04:11
PSA: SigP nodes will be a bit unstable today while we test things, I'm chasing down the slow block production issue

**sproul** 04:11
(they're stable, but I keep restarting them 😅 )

**protolambda** 10:35
<@755590043632140352> the latest pypi version, or when installing directly from git?

**potuz** 10:36
pip 20.2.1, it may be a problem with my own system, and may need to build milagro_bls_binding from source

**potuz** 10:37
had it working and all my scripts depend on the spec to deserialize ssz

**potuz** 10:37
and after update to python 3.9 they stopped working

**protolambda** 10:41
For now you can ignore milagro bls dependency. You can switch back and forth between py-ecc and milagro actually (there's a variable in the bls module to redirect to different bls library), and it's only really used to run state transitions. Or disable it directly by changing the "bls_enabled" flag in the bls module, if you only deal with trusted data anyway.

**potuz** 10:42
Already built bls, now having trouble with lru 🙂

**potuz** 10:42
will get it working eventually

**potuz** 10:42
I hate the packaging of python

**protolambda** 10:45
Will try to check the python 3.9 build later, it shouldn't break anything in the Eth2 spec package, but dependency versions may be either set to strictly, or broken otherwise in 3.9

**protolambda** 10:46
Thanks for report 👍

**potuz** 11:10
ok back to working
```
$ ./votes.py 
Voting summary for slot: 201347
Voting period starts:200704  ends:202752
0xa284a467c0a6c001a6d6aee52b776414cc341f6cd1e572b29258d33496bcb476 : 497
0xe1efd5a373edf1105c06ce2da9216791be30d6879776e053fd79ed2e2eff879a : 41
```

**potuz** 11:11
it required me to download a nightly rust and build milagro-bls, as well as install explicitly lru-dict

**potuz** 11:11
FWIW

**butta** 20:04
the validator queue times were broken on the explorer

**butta** 20:04
should be fixed and a bit more accurate now.


### 2020-12-17

**sproul** 10:57
Some Lighthouse nodes on Pyrmont were down just now -- that was me running experimental code overnight. Reverted to v1.0.4 release now


### 2020-12-19

**potuz** 15:51
<@!602753420033785856> could you let me know which commits on pyrmont are the ones that are suppose to affect the block production timing? I am observing better performance from Lighthouse and would like to update that post above with new graphs. it it `Lighthouse/v1.0.4-ac59dfa`?


### 2020-12-20

**sproul** 00:48
Yes! Lighthouse `ac59dfa` is the best variant so far, and is contained in this PR https://github.com/sigp/lighthouse/pull/2106

**sproul** 00:48
Thank you for continuing your monitoring

**potuz** 00:49
Thanks I can confirm that it's measurable the difference in block timing with this commit

**potuz** 00:49
I'll wait to see if prysm changes their graffiti when they deploy the two PRs addressing this issue

**potuz** 00:49
And post current data

**potuz** 11:04
[attachment: fo.jpg]

**potuz** 11:04
[attachment: first-3.jpg]

**potuz** 11:05
<@!340345049063882753> Those are the points I have from your commits, the last one clearly improved slot 0

**potuz** 11:05
I wouldn't worry about the later slots since Teku was already optimized

**potuz** 11:06
I have minimal voting and timing data per commit on pyrmont in case you are interested in something that you didn't measure I may be able to have it

**potuz** 11:15
<@!602753420033785856> The same goes for you, here's what I have from lighthouse, Clearly the last commit solved the problem you guys had with the 1 second delay on every slot.
[attachment: lighthouse1.jpg]

**potuz** 11:15
[attachment: lighthouse2.jpg]

**potuz** 11:16
I have also voting data but haven't correlated yet

**sproul** 11:52
Awesome, thank you <@755590043632140352>. Still some work to do for us on slot 0

**potuz** 11:54
I'm afraid slot zero might not be about production. But I don't know how to measure this with only one node


### 2020-12-24

**potuz** 10:36
Much of team effort has been in improving block production. I wander if there has been an attempt to delay attestations in slot zero. Reports of users losing Gwei on slot zero started picking up on Discord channels. A good head+target vote outweighs the inclusion distance reward. What I would want to try is to delay waiting for the first block a few more seconds before submitting an attestation. These will most likely be included later, at the risk of not being included at all. But I would want to see a simulation of the economics of this setup. It should be simple to implement and test on pyrmont. Unfortunately to measure any impact I'd have to have many validators so the only ones that can effectively do this are the dev teams+EF. Is it a terribly bad idea?

**potuz** 10:36
I suspect 1.2 seconds should be enough. 2 would certainly suffice

**jgm** 10:43
Attestations aren't produced until the earlier of the block arriving or 4 seconds, are you suggesting delaying them additional 2 seconds (_i.e._ up to 6 seconds after the start of the epoch)?

**potuz** 10:43
Yes

**potuz** 10:44
I'd like to measure if the impact on inclusion distance of good attestations is more than the gain on good head+target vote

**jgm** 10:45
Wouldn't be too hard to test, could be interesting to see the impact.

**protolambda** 12:11
I like the idea, but it's not configurable right now, so we would need to adjust it in client code. And then do a wide node update, amidst Christmas/new year holidays. Let's just wait till afterwards for non-urgent updates. The client devs deserve some rest :)

**potuz** 12:19
😂  sure, I do not know the other clients codebase, but I could easily send a patch for prysm, it's a one liner I think

**protolambda** 12:24
Yes, think the patch wouldn't be difficult. And I do like the idea. But updating a lot of nodes at the same  time is not a good recipe for a nice holiday 😅

**potuz** 12:26
Oh yes, this reminds me Happy holidays to everyone!

**jgm** 13:02
It could well have knock-on effects.  Playing with it on pyrmont with local patches is probably a good place to start.

**terence0083** 16:07
<@!755590043632140352> this was from our topaz testnet days https://hackmd.io/dVbmIMHNQ6aby77g0-ME8A?both

**terence0083** 16:07
I hacked the validators to wait for 6s instead of 4s before sending out attestations. That brought up correctly voted head % from 85% to 97%

**potuz** 16:09
Fantastic

**potuz** 16:10
But i wander how that'll do now that block proposition is optimized, in theory clients are less prone to include late attestations


### 2020-12-29

**butta** 08:42
<@!203220829473996800>  any issues on pyrmont?

**butta** 08:42
(participation rate ~70%)

**protolambda** 09:07
it's back up again, think one of the teams went offline for a while.

**protolambda** 09:08
About a 20% dip, one of the dev groups went offline likely, probably updating all nodes at once. Will check.
[attachment: unknown.png]

**protolambda** 09:11
By the looks of block proposals it was the lighthouse dev team with their pyrmont share. But everything seems to be up again, should be fine. cc <@!361447803194441738>

**potuz** 10:24
My pyrmont node is now down too, I don't think this machine could take it anymore together with my mainnet node and my everyday work on sagemath. Will update the graphs with the latest collections on slot 0 soon. It was a lot of improvements commit by commit by Teku and Lighthouse, I think prysm has improved a bit too but I don't know if they deployed those commits yet.

**yorickdowne** 19:59
There's a PR in the lighthouse git related to their Pyrmont share going down: https://github.com/sigp/lighthouse/pull/2130

**potuz** 22:04
What I don't understand from that PR is why in the first place  were the validators calling `store::beacon_state::get_full_state` on the described path 2. Surely after the first OOM kill this makes sense to catch up from the missed attestations, but i don't understand how this explains the first crash: there's no need to attest on an old head to start with


### 2020-12-30

**paulhauner** 01:17
Time drift can cause this.


### 2020-12-31

**potuz** 01:11
Participation rate is still at 75% on pyrmont? I wanted to check with my own node waiting for 6 seconds on block 0

**.paulharris** 01:14
https://pyrmont.beaconcha.in/epochs has it at 77 atm, it dropped for a while earlier in the week but seems back to a happy state

**potuz** 01:15
77 is not so happy state if 90% of the active validators are held by dev teams + EF

**.paulharris** 01:15
true, not perfect - but at least finalizing. most of the teku team are away, so i'm kind of glad our validators are happy!

**potuz** 01:15
looking at the chart now it does not seem to have been recovered from a couple of weeks ago

**potuz** 01:17
I think I'll set up a beacon in a different laptop then to run pyrmont cause the same server that I use for mainnet won't take the current status probably

**.paulharris** 01:18
i ended up downloading and starting from an SSZ state snapshot

**potuz** 01:18
I only stopped my beacon a couple of days ago so I can just resync from there, shouldn't take long

**.paulharris** 01:18
yep that'll be fine

**.paulharris** 01:19
i would have been from 0, not a fun time

**potuz** 01:20
I'll wait a couple of days to see if it gets to a more stable situation, if it does I'll just restart it on my same computer, since what I'm interested to check is against the same environment wether waiting 6 secs helps or not. I may directly test on mainnet, is such a simple patch that I doubt I'll be slashed for it 🙂

**.paulharris** 01:21
wait for 6 seconds, just to make sure block has been produced?

**potuz** 01:21
But regarding this patch: can you tell me if Teku (or any other client for that matter) waits 4 seconds but stops waiting if it receives the block before?

**potuz** 01:21
It seems prysm waits 4 seconds no matter what (but I may be reading the code wrong)

**.paulharris** 01:22
teku will wait until 1/3 through the epoch to see if a block is produced, then assume the block didnt get produced if its not seen

**djrtwo** 01:22
the spec says to act eagerly if receiving a valid block from the expected proposer before the 4s time

**potuz** 01:22
yes wait 6 seconds on slot 0 on mainnet would have saved me all the lost wait on target vote in the last couple of weeks

**.paulharris** 01:22
if teku gets a block at teh very start of epoch, it wont wait

**.paulharris** 01:22
slot i mean

**.paulharris** 01:22
*sigh*

**potuz** 01:23
Thanks, this is why I suspect I am reading the code wrongfully in prysm

**potuz** 01:23
but I coudln't find where the wait is cancelled

**.paulharris** 01:23
it improves chances of getting attestation included if you can skip out of the wait

**djrtwo** 01:23
it could certainly be overlooked

**potuz** 01:23
If the wait is indeed cancelled then I'll just apply my patch on mainnet and test there

**potuz** 01:24
cause then the impact should really be minimal

**.paulharris** 01:24
as long as you only skip once you get that block it should just have an improved chance of inclusion of the attestation, at least thats the theory i think we're running on

**djrtwo** 01:26
This operates under the assumption that your attestation will be well propagated and picked up in an aggregate (or otherwise end up in a node's pool that has a chance to produce a block in the next 31 slots)

**potuz** 01:27
Well, the question here is to measure the impact of loosing on inclusion distance (or possibly not getting included at all) vs loosing target+head vote

**djrtwo** 01:27
oh, I'm suggesting you might lose inclusion entirely depending on the mechanics

**.paulharris** 01:27
yep... Adrian could answer definitively, this is just my understanding of what teku does (i've still got a lot to learn)

**djrtwo** 01:27
because at 8s aggregates are produced

**potuz** 01:27
I checked all my wrong target+head votes on mainnet in the last two weeks were because of slots that just arrived less than a second after the 4 seconds mark

**djrtwo** 01:27
if you don't make it into an aggregate, then you are hoping that you get picked up in someones pool as a single sometime in the next 31 slots

**.paulharris** 01:28
yeh so when you wait your chance of getting included at slot+1 goes way down because it has to get to an aggregator

**djrtwo** 01:28
I understand being late isn't that bad, but you risk not getting included at all

but depending on attestation propagation rates, risk might not be taht bad

**djrtwo** 01:28
I don't have good visibility on it right now

**.paulharris** 01:29
yeh I'm definitely not an expert on the topic

**djrtwo** 01:29
I do agree that tuning the time *might* lead to better results in current network conditions!

**djrtwo** 01:30
the "timeliness" incentive is also a bit off (meaning it doesn't incentivize timeliness that well) and is expected to be tuned in first hardfork (see vitalik's accounting reform PR if interested)

**.paulharris** 01:30
making sure you have a good mix of peers from subnets is the other big thing i guess

**potuz** 01:30
yeah, I'm not sure how this will fare, but I want to test it and somehow pyrmont is not a choice for me now. Also since this is slot 0 only the impact will be minimal for me

**potuz** 01:30
but if the wait is always there in prysm instead of only when the block does not arrive, then it will be a problem

**djrtwo** 01:30
yeah, understood. excited to see the results

**djrtwo** 01:30
right

**potuz** 01:30
cause then I'll be submitting all slot zero attestations after 6 seconds

**djrtwo** 01:30
which isn't great

**potuz** 01:31
yeah that I don't want to do, I asked the guys at prysm, will see if they confirm my fear

**djrtwo** 01:31
if prysm doesn't due opportunistic attestation broadcasts, this is a great place for an optimization

**djrtwo** 01:33
I haven't been keeping my eye on pyrmont. does look sickly

**potuz** 01:35
the problem is that pyrmont by itself is resource hungry, and with the increase in active validators on mainnet resources have increased substantially there too, so I started missing head votes in mid-epoch. I killed the pyrmont node and went back to attesting fine, so I am reluctant of resyncing until it's in a more stable situation

**djrtwo** 01:44
curious, what's your bottleneck at home?
bandwidth, cpu, or memory?

**djrtwo** 01:44
looking at https://pyrmont.eth2.wtf/#/
we have a long way to go on memory optimization

**djrtwo** 01:46
the way attestations are currently structured is a linear increase in bandwidth and cpu load

I think there is a way to get the overall bandwidth down for home nodes without too much trouble, but the peak load would still be similar in the worst case

**djrtwo** 01:46
I'm pretty concerned about growing load. plan on spending some time in early january to flesh out some proposals

**potuz** 01:46
both RAM and bandwidth are pretty bad here, at 16Gb Ram, geth mainnet takes at least 6

**djrtwo** 01:47
(other than just continued client optimizations)

**potuz** 01:47
and each beacon node is taking more than 2 on mainnet and 3 for pyrmont minimal,

**potuz** 01:47
when pyrmont didn't finalize that explodes

**djrtwo** 01:47
right

**djrtwo** 01:47
that's majorly due to lack of pruning in the fork choice. which there are some straightforward ways to optimize

**djrtwo** 01:48
but not sure if any client is yet. Nimbus was talking about it

**djrtwo** 01:48
Nimbus on pyrmont is 1.3GB memoryat stable network. Definitely want to get clients in the 1 to 4 range.

**potuz** 01:48
Prysm did improve a lot after the latest medalla incident in memory consumption

**djrtwo** 01:49
3GB on on pyrmont for which node type? looks like some clients are *much* more than that

**potuz** 01:49
but not that low as 1.3Gb

**potuz** 01:49
3GB  the beaconchain on my box

**potuz** 01:49
currently 2.3 in mainnet

**djrtwo** 01:50
prysm?

**potuz** 01:50
but the 3Gb figure was prysm before finality hit

**potuz** 01:50
let me give you the figure a couple of days ago

**potuz** 01:50
will have to tunnel grafana (I'm on a cell)

**djrtwo** 01:51
no rush

**djrtwo** 01:51
about to go pick up some sushi

**potuz** 01:52
it averaged at 2.6Gb and I killed it at 3Gb after the non-finality on pyrmont

**potuz** 01:53
yes prysm

**raulj** 01:54
<@755590043632140352> the bottleneck for us is slashing protection

**raulj** 01:54
Thats the reason participation is so low on our end

**raulj** 01:54
Weve known this is the case for a while but will not able to resolve until we are back

**raulj** 01:55
Hence the poor testnet performance in our nodes over the holidays

**potuz** 01:55
<@!311971895828283393> can you confirm the issue of the wait of 4 seconds please? I am about to propose where to change that if that's the case, in #design-review on your channel

**raulj** 01:55
Apologies not available to do so, will make note of it for next week

**.paulharris** 02:58
saw a slashing, didn't realise it was pyrmont initially but kinda glad it was!

**potuz** 03:00
I think proto even managed to slash a couple of his Teku nodes 🙂

**.paulharris** 03:01
eep

**ajsutton** 03:08
The slashings I can see on pyrmont.beaconcha.in are all from post-genesis validators (ie not the ones run by dev teams or EF)

**ajsutton** 03:08
They were included in blocks by some of the genesis validators but can't see any instances of genesis validators being slashed yet.

**.paulharris** 03:09
ok well that was a lot quicker for you to check than me! I was thinking that was my afternoon gone!

**ajsutton** 03:18
What makes you say that? I can see 3 slashings in the last day on Pyrmont and none involve EF Teku nodes at all.

**ajsutton** 03:23
Oh I see the couple of EF Teku nodes slashed back in November.  Not sure what the timing of Proto rearranging all the EF validators, but I'm guessing it was then and something wound up running same keys in multiple places.

**potuz** 05:15
Yep, those two

**protolambda** 06:14
At the time validators were assigned differently, it may not be teku. Will try and check which client I was running them on. But yes, looks like two validators didn't go through restarts and switches safely. We need standardized protection

**protolambda** 06:18
Ohh I see

**protolambda** 06:18
It's in the last 100 validators of our batch

**protolambda** 06:18
We gave those away for experimental usage

**protolambda** 06:19
And they did get slashed

**protolambda** 06:20
When we reorganized the validators the labeling must have missed that edge case

**protolambda** 06:20
19900-19999 is not us

**protolambda** 06:21
<@340345049063882753> <@755590043632140352>

**protolambda** 06:21
Will get those labeled correctly again

**ajsutton** 06:46
That’s excellent news. I may need another week at the beach to get over the heart attack I got from Paul messaging saying we were being slashed mind you...

**protolambda** 06:49
They were correctly labeled as "experimental" before. Contacted beaconchain explorer to help fix it. When we reorganized all validators and updated labeling it was missed.

**protolambda** 06:50
Hence it not showing up before, even though the slashings happened a long time ago

**.paulharris** 07:48
sorry about that 😦 i mighta freaked out a little, i appreciated the help a lot!

**terence0083** 16:12
Indeed a bug from our end, thanks <@!755590043632140352> for reporting this. We had the correct behavior back in April during Topaz testnet but it got altered after

**potuz** 16:16
I posted in bug-report a picture of my vim session working on the same approach to fix it 😦  Next time I won't report until I have the PR ready, perhaps that way I'll beat you

**potuz** 16:16
I'll merge that branch and patch it to wait 6 seconds on slot 0 and try it on pyrmont

**potuz** 18:34
Looking good <@!363800010518822915> since I applied your patch all blocks that are actually received are now being attested at 0.8s instead of 4s, that has to have a real impact! I am on a very stressed node so in real life behaviour will be better. Will continue monitoring in pyrmont until I get a couple of slot 0 to attest and check the wait of 6 seconds approach (it's already patched here to wait 6 seconds on slot 0)
[attachment: fo.jpg]

**potuz** 18:35
I am however reluctant to apply this on mainnet cause it's a little scary the area of the code your patch touches 😄 so I'll wait for your soak testing

**terence0083** 18:37
Please dont apply this on the mainnet yet. Let's get enough soak time on pyrmont first. We'll roll this out to our pyrmont clusters next week. With 20% of the network, it should give us much better data point

**potuz** 18:37
Happy new year everyone!

**terence0083** 18:37
Happy new year guys!


### 2021-01-01

**potuz** 13:27
Good morning and happy new year! This is going to be very slow, cause I have only two validators running, but since yesterday I got 13 attestations scheduled on slot zero, 9 of which the block came before the 4 seconds mark, 1 I was an aggregator anyway,  but three of them, the block didn't come until  the 4 seconds mark (in all cases it was missing). The attestations were submitted at 6.4780 second and 6.6465 and 6.4843 seconds respectively. They got included with inclusion distance of 1, 4 and 1. All cases the inclusion distance was minimal  (all blocks between attestation and inclusion were missing). So this means that I didn't gain anything by waiting 6 seconds since anyway would have voted for previous head. But also didn't lose anything which was a fear.


### 2021-01-07

**alex.g.t** 23:47
does anyone know where i could get the weak subjectivity checkpoint for pyrmont from?


### 2021-01-09

**potuz** 02:29
Pyrmont hasn't been finalizing for a while now

**potuz** 02:29
About 12 epochs

**paulhauner** 02:30
I believe Prysm is doing some maintenance on their nodes.

**raulj** 02:31
Yes

**potuz** 02:31
Ah pity they probably didn't include the 6 seconds I wanted :)


### 2021-01-11

**protolambda** 23:33
For anyone wondering about pyrmont participation rate changes today:
- Just went through some EF lighthouse and EF nimbus pyrmont updates, they were offline earlier today.
- We hit a validator DB migration issue on dev/experimental version of prysm a while back. Looking at ways to restart them, and resolve validator performance issues with latest experimental (!) changes (we run a good amount, stressing the old prysm slashing protection db code). This amounts to about 4 - 5% of pyrmont validators.
- I have not updated EF Teku yet, but it's running very stable (at a little higher memory though). Will update for the latest improvements after resolving prysm update.

**ajsutton** 23:43
I switched a couple of our nodes over to using the dependent root field added to the standard API just before mainnet within the validator to detect when duties need to be recalculated instead of depending on reorg events.  They're performing exactly as well as all our other nodes which is nice.  Will be doing an update to all nodes at some point today.


### 2021-01-12

**ajsutton** 02:36
Digging into some Teku logs on Pyrmont and I notice that all of our nodes reported an invalid signature for what I believe was this missed block on 9 Jan: https://pyrmont.beaconcha.in/block/372481 Should have come from prysm_team. I think <@!399309815517544451> discovered some issues with a db migration gone wrong around that time so could be an artefact of that, but we've had issues with invalid signatures a fair while back because of validator duties not handling late blocks properly so thought I'd mention it in case its a sign of something bigger.

**ajsutton** 02:37
Unfortunately I don't have the block itself.

**ajsutton** 02:40
Actually quite a stream of them now that I go looking, so that lends a lot of credit to the idea that it was the bad db migration.

**prestonvanloon** 03:11
We had an issue with duties performed delayed, sometimes 30 seconds or longer that assigned. Then we messed up a db migration which caused a partial outage.

**prestonvanloon** 03:12
So it is very possible that you saw a very late block proposed from us

**prestonvanloon** 03:12
It was resolved on Friday though

**prestonvanloon** 03:13
Oh ok this is a Friday block

**ajsutton** 03:14
Yeah the most recent of this was about the time I got a message from you on Telegram detecting the issue.  The time I got the block lines up with that missed slot so I don't think it's just late.  It definitely had an invalid signature, but that could mean it was signed by the wrong validator.

**prestonvanloon** 03:15
Interesting... I will crawl our logs too. We made a bit of a mess on Friday night 😳

**ajsutton** 03:16
A sample of some other times I got blocks with invalid signatures (all UTC):
Dec 29, 2020 @ 04:48:43.983
Dec 29, 2020 @ 04:27:19.865
Dec 29, 2020 @ 03:48:07.876
Dec 29, 2020 @ 03:27:43.456

**ajsutton** 03:18
I don't think I have any before then.


### 2021-01-15

**protolambda** 14:22
Pyrmont is close to non-finalization, it's missing finality just by a few percent sometimes. Lighthouse team (~17% of network stake) nodes appear to be all offline ( <@!361447803194441738> <@!602753420033785856> ) . We are looking into it, but the sigp team may not be awake to get them back online right now. Meanwhile also 5/20 EF nodes (4% of network stake, 2x lighthouse, 3x nimbus) are offline, I'll try to get them back on.

**protolambda** 18:05
Back to 86%, aiming at 90%. Pyrmont has always been lower due to inactive users not properly submitting validator-exits, so pretty happy if we get 90%.


### 2021-01-16

**sky.cactus** 01:29
I don't validator exit because once I do I cannot withdraw the ETH,

**sky.cactus** 01:30
So it is better to just let it bleed so I can go back and fiddle with it later at least.

**sky.cactus** 01:30
Cannot withdraw and cannot reenter.

**sky.cactus** 03:44
To put it another way, Goerli ETH doesn't have long term value, but being able to pop in to Pyrmont to fiddle with something (e.g., test a new client) does have value.  Rather than having to go and find more Goerli ETH every time I want to test something, it is easier to just put 32 ETH in and let it sit and bleed than to try to find 32 ETH once every week or two.


### 2021-01-19

**potuz** 15:19
Having a discussion with a Discord user I realized that perhaps it's a good thing to turn off 40% of nodes on pyrmont. This was meant to be a stress test and mainnet is headed for that order of magnitude of the number of validators. RAM consumption is starting to bite users on the lower end. I think it would be a realistic test of client resource consumption if we let pyrmont not finalize and throw in a couple of random delays to have forks. Modulo de problem that network topology is concentrated, I still would expect an explosion in RAM consumption.

**jgm** 15:24
I'd rather not have a non-finalizing testnet.  That situation has been tested quite a bit, whereas upcoming tests for hard forks or whatever would be more useful on a chain with a decent history and >= number of nodes on mainnet.

**potuz** 15:26
It hasn't been tested with >100K validators and in theory it is as easy as turning 40K validators back on to recover. I don't see anything detrimental in such a test


### 2021-01-22

**donschoe** 09:27
I think we need to differ between long-standing testnets and stresstest environments. now that mainnet is launched, pyrmont serves as testbed for every user who wants to check their hardware, setting up their nodes, and trying out to validate for the first time before attempting to validator on mainnet. at this point, "breaking" pyrmont should be avoided, rather, it should be running as smoothly as mainnet ideally. if something goes wrong on pyrmont, it could be an indicator for incoming issues on mainnet. if we, however, break it on purpose, we might lose this indicator. at this point, such tests should be outsourced to other testnets if possible.


### 2021-01-27

**alex.g.t** 09:16
i would like to uphold afri s point above, we are using pyrmont as a canary to stress test all pre production infra, yes, it’s annoying that the resource consumption is through the roof, but it has enabled us to prevent quite a few things that might have otherwise only crept up in production...

**potuz** 09:21
But at no point I said to break it, it's a matter of testing it for a few hours how resources behave in case of non finality and then turning the validators back up... I frankly do not understand the reaction


### 2021-01-28

**alex.g.t** 06:43
i read it as reducing validators permanently, sorry. yeah, a scheduled stress test also sounds interesting...

**potuz** 07:13
I meant it as a one time test, coordinated, to find places where the current code breaks with non-finality at a large scale. Pyrmont is no longer orders of magnitude larger than mainnet and any resource problem in such a test is to be expected in mainnet.


### 2021-02-16

**dapplion** 14:10
To Eth2 implementors: Would you mind sharing how much CPU time it takes your client to process and average epoch transition in Pyrmont (and / or mainnet)?

**arnetheduck** 15:59
depends what you mean by epoch transition - ie there's the spec part and the non-spec part - the spec part is fairly easy, it takes no time at all almost, but then there's a lot of surrounding work that does take time (pruning databases, cleaning unviable heads from dag etc) - here are some numbers for the spec part alone, in nimbus - this is loading 360k mainnet blocks, then running them through state transition _without_ bls verification (except deposits which are always verified) - without, because we trust blocks from the db:
```
All time are ms
     Average,       StdDev,          Min,          Max,      Samples,         Test
Validation is turned off meaning that no BLS operations are performed
    3612.418,        0.000,     3612.418,     3612.418,            1, Initialize DB
       0.127,        0.494,        0.027,      182.982,       363345, Load block from database
      22.364,        0.000,       22.364,       22.364,            1, Load state from database
       0.210,        0.210,        0.029,      112.478,       357262, Advance slot, non-epoch
      16.923,        6.513,        1.160,      460.544,        11524, Advance slot, epoch
       1.404,        4.681,        0.014,      272.576,       363345, Apply block, no slot processing
       0.000,        0.000,        0.000,        0.000,            0, Database store

real    14m21,302s
user    13m36,294s
```

**arnetheduck** 16:00
as you can see, processing all of mainnet (as of a few weeks back) takes about 14-15m on my laptop, in terms of pure state transition, but syncing takes a couple of hours, so that should tell you something about how much impact verifying bls and writing and cleaning things in the database take


### 2021-02-20

**butta** 14:41
I believe this is the best channel to ask 🙂 

What are the most critical/needed things to be displayed on the explorer during/after the merge? cc <@!203220829473996800>  <@!291925846556540928>


### 2021-03-01

**donschoe** 09:22
was `0x00002009` fork version arbitrarily chosen for pyrmont or does it follow a certain pattern?

**donschoe** 09:26
Oh, it's the _"Pyrmont area code"_

**nishant0** 09:27
Oh thats what it was ? lol

**nishant0** 09:27
I always wondered why the fork version was so off for Pyrmont

**donschoe** 09:30
Yeah https://github.com/eth2-clients/eth2-testnets/blob/master/shared/pyrmont/config.yaml#L72

**protolambda** 10:07
So the next testnet may be `0x00001020`, or do we pick something else?


### 2021-03-03

**potuz** 00:52
If you're planning to pre deposit your validators first, then better not advertise the fork version until you're done. That's how I sneaked in on pyrmont

**protolambda** 05:44
<@755590043632140352> we're likely pre-populating the state, without deposits, so there's no such thing as sneaking into the genesis state, even if you knew the contract address.

**potuz** 09:20
The contract address was kind of easy cause there aren't many goerli addresses continuously receiving 3M GoETH. The fork version was leaked from a github issue. Seems this time it will be impossible

**ajsutton** 16:14
I feel like we should spot you a genesis validator just for tradition. 🙂

**protolambda** 16:36
Haha, yea agreed, <@!755590043632140352> is always welcome in a testnet genesis set. Not sure what exact tranches of mnemonics Afri prepared, but you can get some keystores from us otherwise. After genesis it'll be public though, so goerli deposits will just work


### 2021-03-04

**potuz** 19:27
This question wasn't for me, but since we were talking about this, one thing you may want to show your users is the analogous info to correct "head, target and source" attestations. After HF1 these become dependent on the inclusion distance, so you will want to show, for each attestation if they had "true" for `TIMELY_{HEAD,SOURCE,TARGET}_FLAG`


### 2021-03-05

**butta** 10:09
👍  will reach out to you privately in the next days


### 2021-04-24

**yorickdowne** 14:53
We've been discussing Pyrmont over in Rocketpool Discord. It'd actually be possible to bring all 100k validators into exit queue now. With roughly 17k7 validators that walked away from Pyrmont, this would get it into trouble once roughly 71k are through exit queue: 78 days from exit. At which point Rocketpool beta is either done, or better be done.


### 2021-05-08

**ajsutton** 00:18
Getting alerts that Pyrmont isn’t finalising. Looks like all the client team and EF run nodes are at least proposing so I don’t think it’s one of us doing maintenance.

**ajsutton** 00:19
This epoch looks more promising so hopefully it will recover pretty quickly.

**ajsutton** 00:32
And back to finalising.


### 2021-05-10

**arnetheduck** 06:09
some of our Nimbus nodes are mostly offline this week as we perform some stress tests


### 2021-05-18

**harithk** 12:41
Hey all, is there a target date for sunsetting Pyrmont? Last I heard was it’ll be in the summer


### 2021-05-19

**arnetheduck** 12:25
we've been planning to use it for altair testing - it's likely going to be sunsetted around the time that altair is out (or earlier in case we accidentally break it 🙂 )


### 2021-05-25

**parithosh** 10:51
I'm migrating the EF pyrmont nodes to new infra now, will report back when they are up again.

**parithosh** 11:46
Migration complete 🙂


### 2021-07-11

**ajsutton** 22:28
Heads up: We're doing some maintenance on our Pyrmont nodes.  Will likely have batches of validators going offline periodically over the next few hours.


### 2021-07-12

**ajsutton** 00:08
Our pyrmont validators should all be back online and stable again now.


### 2021-08-01

**ajsutton** 22:55
So on the last call we said we'd plan to do the altair upgrade on Pyrmont in three weeks which is around about 19 August. Tradition is for testnets to use a palindrome, which would suggest epoch 61616 is a good option (slot 1971712 which is 2021-08-19 08:22:31 UTC) Conveniently not midnight for me. 🙂
Palindrome epoch numbers don't happen very often though so we may not want to keep that tradition.

If we just went for reasonably round numbers, I'd suggest epoch 61700 (slot 1974400 at 2021-08-19 20:39:55 UTC) which is the timeslot we use internally for AU-EU-US meetings because it works out as kind of ok for everyone.

**ajsutton** 22:56
Scratch that, looks like Google docs can't add 12 seconds reliably. 😦 So those times are off.

**ajsutton** 23:13
Right some options with correct times:
Epoch 61500   Slot 1968000 2021-08-18 20:00:07Z - Standard ConsenSys multi-timezone meeting time, but a day earlier
Epoch 61600   Slot 1971200  2021-08-19 06:40:07Z - Good for AU & EU but awful for US
Epoch 61650   Slot 1972800  2021-08-19 12:00:07Z - Seems pretty good all round.
Epoch 61700   Slot 1974400 2021-08-19 17:20:07Z - 3am AU time, please no. 🙂

So I'd say either epopch 61500 or 61650.
https://docs.google.com/spreadsheets/d/1UnsJQffNVuxbECSAgez4UaINVDDHm-svoWvhTGIuHFk/edit?usp=sharing lists epochs, slots and times in UTC, Brisbane time and New York time.


### 2021-08-02

**djrtwo** 22:41
<@!415548822983278593> 61650 is about when we've been doing devnets, right?

**ajsutton** 22:41
Yes I believe so.

**djrtwo** 22:42
I'm okay with either of them

**djrtwo** 22:44
pinging members of <@&595683849225240704> <@&595681804422479873> <@&595683609080365088> <@&595681771690000403> to chime in over the next day. If not strong input I'd say we pick 61650 because "seems pretty good all around" and we've all managed to do the devnets at that time

**dapplion** 22:46
61650 works good for Lodestar 👍 tho happy to change to an earlier time for the Asian Australian folks

**paulhauner** 22:47
61650 is good on our end too. Thanks for doing the legwork <@340345049063882753> 🙂

**ajsutton** 22:48
I'm going to have to build a view like that spreadsheet into https://slots.symphonious.net to make this easier and less errorprone in the future.  Dates in google sheets are not fun.

**djrtwo** 22:49
this is awesome!

**ajsutton** 22:49
That's what I said about it and Paul told me off for lacking humility. 😛

**terence0083** 22:53
61650 works for Prysm, thanks for the legwork <@!340345049063882753> 🙂


### 2021-08-03

**philcares** 06:52
I remember 😄

**zahary.** 14:47
Sorry for the late answer, 61650 would be fine for our team as well

**ajsutton** 22:50
Ok since all teams agree, I've raised a PR to update Pyrmont to the new preset based format and add in 61650 as the altair fork epoch: https://github.com/eth2-clients/eth2-networks/pull/56
I'd appreciate people giving it a very careful review to ensure I didn't miss any customized Pyrmont settings (it has found peers and is syncing fine for me).

**ajsutton** 22:55
<@!291925846556540928> <@!786390166826123296> <@!363800010518822915> <@!361447803194441738> <@!688748669268132001> ☝️


### 2021-08-04

**djrtwo** 01:35
On it


### 2021-08-10

**ajsutton** 00:07
PR merged, epoch 6150 locked and loaded.


### 2021-08-16

**harithk** 11:13
hey guys, is there a link with instructions to upgrade client nodes for the altair hard fork on pyrmont? and it should be a simple software update instead of requiring a fresh resync right?

**ajsutton** 21:21
Correct it's just a simple update, no need to resync.  For Teku you need v21.8.0 or above, Lighthouse needs 1.5.0-rc I think and I'm not sure about the other clients.


### 2021-08-18

**sproul** 02:23
Yeah, Lighthouse v1.5.0-rc.1 is recommended, but rc.0 will also work

