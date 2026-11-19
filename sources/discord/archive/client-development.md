# #client-development

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-07-10

**pipermerriam** 15:46
Hell <@!211091239112671234> <@456226577798135808> <@!552133098075193354> <@!425615769280315392> .... not sure what Thomas from nethermind's handle is.... same with other OpenEthereum folk.    I know <@!213672586264051717> also had things to say.....

Maybe we can use this as a common channel for cross-client communication focused on generic client development, and for now, trying to move the discussion we've had over the last two ACD calls towards something actionable.

**sky.cactus** 15:47
<@489256758989029405> ☝️

**vorot93** 15:48
Hey everyone

**pipermerriam** 15:53
I suspect that SNAP sync is probably one of the areas where more of us being focused on that as a collaborative effort would yield real results.  Currently I think it's been largely just a few people from the Geth team working on it and maybe it is time for more of us to dedicate some of our attention towards that as a common ground for how we address problems with state sync.

**pipermerriam** 15:54
For reference: https://github.com/ethereum/devp2p/pull/145

**vorot93** 16:10
given that warp sync is not *terrible* (it works well, just doesn't sync to the very top of the chain), we at OpenEthereum are waiting to see how it works out for other clients

**holiman** 16:10
Hey all! Thay proto spec is not up to date. We can probably update it next week

**vorot93** 16:12
(also, doesn't <@456226577798135808> 's proposal obliterate the need for both warp and snap?)

**Deleted User** 16:12
what I suggested on the call today is sort of warp sync, but with the difference that the snapshots would be created very infrequently (maybe once every 6 months), and apart from the snapshots to download, they would also be files containing blocks and files containing receipts for various ranges

**vorot93** 16:14
I actually think it is a rather good idea to just bundle a small bittorrent client and use it download that huge snapshot

**Deleted User** 16:14
that is what I would like to do too

**Deleted User** 16:14
just use BitTorrent and hard-code the bundle content-addresses in the code

**Deleted User** 16:14
and see how it goes

**Deleted User** 16:15
if it works well, we can standardize the format

**holiman** 16:16
Drawback being that you might have to catch-up thousands of blocks. If that's ok, then sure, it's a legit approach

**Deleted User** 16:17
catching up with thousands of blocks is not such a big problem, I think

**pipermerriam** 16:17
It would be for us, but slow python doesn't have to influence the design decision.

**pipermerriam** 16:18
But more broadly, it would mean slower and slower sync times the further away from the re-genesis as the chain grows (O(N) sync times... 😦 )

**Deleted User** 16:21
Yes, it is a tradeoff, and I am taking a side of this trade-off to try to go with a simpler approach

**Deleted User** 16:22
and see if user experience is acceptable (if there are any users 🙂 )

**Deleted User** 16:26
but I would also like to connect Snap sync to our primary questions - would that make things simpler for everyone, or have enough performance impact that would shift the balance of installations on the network?

**holiman** 16:29
I think so yes

**vorot93** 17:00
<@364458974906548225> as an aside, do you target CPython or PyPy?

**jason.carver** 17:02
Cpython. Unfortunately pypy was stuck on py3.5 last I checked, and we use a few libraries that have wrapped C implementations that don't work on pypy

**Deleted User** 17:07
One thing we did not have time to drill into, but I think it is of importance - we do not have a good definition of what "client diversity" that we desire means. Here is a thought experiment. I spin up couple of backend nodes somewhere, and create lots of lightweight dev2p2 sentries that would talk to the backend nodes but they will appear as distinct nodes. Although it would change the stats on ethernodes.org, it will not change the fact that if go-ethereum has a bug, the network will probably suffer. Why? Because what matters is not exactly the number of installations, but number of critical installations, which includes mining pools, exchanges with high volume, wallet/dapp backends, etherscan. Which makes the definition messier, but also more useful, because it can make our proposals more actionable

**Deleted User** 17:10
perhaps the first step we can make (and here is where Eth Cat Herders can help us) is to create a reliable system that would give us info about the critical installations, but without revealing too much info about them

**Deleted User** 17:10
so we can track important metrics rather than vanity metrics

**Deleted User** 17:11
it does not need to be completely decentralised, it can be mediated, but it would be super useful to access where we are and any progress we make

**vorot93** 17:11
I don’t think any major player in their right mind will ever divulge ownership over specific nodes

**vorot93** 17:11
Too much of a security risk

**Deleted User** 17:11
that is why I think it might need to be mediated

**Deleted User** 17:12
so that the attribution to the specific critical operators is kept private

**Deleted User** 17:12
but we see the aggregate picture

**Deleted User** 17:14
or maybe we can use anonymised tokens that Eth Cat Herders will regularly issue to the critical players, they will drop them in accordingly without attribution, but we can see the stats reliably

**Deleted User** 17:18
I do not see an obvious incentive for the critical operators to anonymously disinform us

**Deleted User** 17:21
<@!642887713246150666> see what I've written above, perhaps you can discuss it with Eth Cat Herders group

**poojaranjan** 17:25
This is interesting. I'll be sure to bring it up with the Cat Herders.

**lightclient** 17:53
> we do not have a good definition of what "client diversity" that we desire means
is it accurate to say that we desire client diversity, or are we more interested in its byproduct: network resilience to bugs?

**Deleted User** 17:59
I think so, we are interested in network resilience to bugs

**jason.carver** 18:02
Maybe a slightly more broad benefit: it also helps us catch bugs on testnets before deployment, because the independent implementations highlight underspecified eips.

**Deleted User** 20:51
I made a little data analysis just this evening, to test a refinement to the idea of having state snapshots and block segements in BitTorrent generated every 1m blocks (~6 months). the content addresses of such files can be hard-coded into the client code releases. In order to optimise this scheme a bit more without introducing more complexity, we can apply it one more time "recursively". Every 100k blocks (~18 days) we do a minor "booster" snapshot, which needs to be downloaded in addition to the major snapshot. Minor snapshot contains only accounts and storage items that actually changed since the last major snapshot. Here is the data (from blocks 9m and 10m)

**Deleted User** 20:52
total number of accounts changed in the range 9m-10m: 21'629'239, total number of storage slots changed: 78'783'642

**Deleted User** 20:53
so, the first minor snapshot, at block 9.1m would contain 2'415'648 accounts and 10'060'677 storage slots

**Deleted User** 20:54
minor snapshot at block 9.2m: 5'210'513 accounts and 17'809'830

**Deleted User** 20:54
and so on...

**Deleted User** 20:55
the last minor snapshot before the major snapshot, at block 9.9m: 19'692'228 accounts, and 69'887'434 storage slots

**Deleted User** 20:56
you can make back on envelope calculations of how large these snapshots would need to be, but it won't be that large. So, in order to sync into the range of 100k blocks from the current head of the chain, you would need to download 1 major and 1 minor snapshot

**Deleted User** 20:57
note that it is likely that the latest major and the latest minor snapshots will be the most popular on BitTorrent, and the older ones will just fall off

**Deleted User** 20:58
and you can go another level of recursion, of course, to get into 10k blocks range, with minor-minor snapshots (every couple of days). Those will be even smaller

**Deleted User** 20:59
then you can do something even more clever. Instead of running fast sync or snap sync on the entire state, you just sync relative to the latest combination of snapshots of your choice

**Deleted User** 21:00
I will let this stew for a bit and maybe write this up

**Deleted User** 21:01
my intuition is though that a combination of couple of snapshots from BitTorrent + some amount of block processing can get anybody synced to head pretty quickly and without the complexity of real-time snapshot sync protocols/algorithms

**Deleted User** 21:06
one technical challenge of running such scheme is that in order to keep the replication factor of the snapshots high, ideally the snapshot can be used (in an overlay fashion) as the input database for the block processing and other stuff. So that you don't just download, import, and delete, but you keep seeding it


### 2020-07-11

**sky.cactus** 03:16
> is it accurate to say that we desire client diversity, or are we more interested in its byproduct: network resilience to bugs?
I think it is a combination of resilience to bugs and resilience to capture.  The more clients there are that are being built by isolated teams, the more resilient to bugs we are.  The more clients there are that are being maintained by geographically disparate teams, the more resilient to capture we are.

**Deleted User** 10:02
I have written up the first part of the snapshotting idea, but not the recursive part yet: https://ethresear.ch/t/simpler-ethereum-sync-major-minor-state-snapshots-blockchain-files-receipt-files/7672

**Deleted User** 13:19
I have added the second part (the same link), about the miner "booster" snapshot files

**Deleted User** 13:55
I have also just made a post about measuring critical installation on EthMag: https://ethereum-magicians.org/t/measuring-ethereum-critical-installations/4412

**edson.eth** 23:33
To <@456226577798135808>'s comment above. I thinks it's important we recommend all major node operators (exchanges, mining pools, etc.) to have a backup node with a separate client ready and synced in the case Geth has a bug. That way, things can keep operating even if Geth goes down

**edson.eth** 23:33
Just my initial thoughts


### 2020-07-12

**sky.cactus** 01:10
Keeping a client up and running is very much not free.  For some operations like miners it is a small cost relative to the rest of what they do but for someone like infura or alchemy, client running costs likely dominate OpEx.

**edson.eth** 04:59
You're right. I guess how much they value reliability would determine that approach. Not the best thing for everyone

**edson.eth** 05:11
From my experience running Besu, from what I know what prevents someone from switching clients immediately in an emergency is having the client sync all blocks. Operators could possibly sync up to the latest month once a month, and stop running that client until needed. 

Or clients can work towards being developed in a way where they can more easily be swapped.

Just throwing ideas out there

**Deleted User** 05:34
<@!290615096462409728> yes, you are right we can ask operators to do that. But I thought that they are less likely to act if they don't know whether others act accordingly too

**Deleted User** 05:35
and yes, easy switch-over is an interesting topic

**Deleted User** 06:18
there are issues with acting without having feedback loop with data. We may feel that you are "shooting into the dark", because we don't know whether what we did had any effect (you ask them, but did they do what you asked? who knows).

**vorot93** 10:22
Just running an archive node should really be a drop in the sea in terms of operational costs

**vorot93** 10:22
Most of those come from bandwidth usage and real world load which are negligible for a client without public JSONRPC

**vorot93** 10:25
Therefore keeping a backup node for the rainy day should not be a problem I imagine

**vorot93** 10:26
The single biggest obstacle to swapping the clients is database incompatibility, although importing RLP is an option in OpenEthereum (don’t know if it still works)

**hmijail** 10:27
> Most of those come from bandwidth usage and real world load which are negligible for a client without public JSONRPC
<@!329594653097721856> do you have any numbers to back that up?

**vorot93** 10:28
I used to run an instance on my gaming rig 🤷🏻‍♂️

**vorot93** 10:29
It even generated warp sync snapshots which is pretty expensive

**hmijail** 10:32
long ago? because right now, for an archive node you need about 4 TB of SSD-class storage, which stays well used and is not cheap

**vorot93** 10:36
It’s a one-time $5k investment to buy the box + the price of colocating in data warehouse. Headache for an individual, not that big a bite for a large company’s devops.

**sky.cactus** 12:57
> It’s a one-time $5k investment to buy the box + the price of colocating in data warehouse. Headache for an individual, not that big a bite for a large company’s devops.
<@329594653097721856> It sounds like you are talking about miners, where their OpEx is dominated by hashing, rather than client operations.  Infura/Alchemy I believe spend most of their OpEx on running the clients and bandwidth to/from the clients, which means if they triple the number of clients they are running, they up to triple their OpEx.

**sky.cactus** 12:57
For something like EtherScan, I suspect their OpEx is in hitting their custom databases, not their clients.  I *suspect* exchanges are somewhere in the middle.

**vorot93** 13:58
<@301186049323958275> no, this is exactly what I meant. Second node does not mean more requests. Either the requests are split between the two, or the second node is kept as backup - in any case bandwidth stays the same.

**sky.cactus** 13:59
Oh, I was suggesting that the request is served by *all* nodes, and then the proxy would compare the results and respond if they matched.

**sky.cactus** 14:00
The problem with "just have a node ready to switch to as a backup" is that if 90% of critical infrastructure has Geth as primary and Geth has a consensus bug, then those people will all continue operating on the bad chain until a human intervenes.

**sky.cactus** 14:00
By having a proxy that compares results, the clients will stop responding as soon as consensus error occurs.

**sky.cactus** 14:00
I suppose for consensus issues you actually only need one copy of each in your infrastructure and then a mechanism for signaling the rest of your infrastructure to halt.  🤔

**sky.cactus** 14:00
In that case, yeah, the overhead is pretty minimal.

**vorot93** 14:01
In any case having a second node up and running would be a welcome start

**vorot93** 14:01
Regardless of its usage in prod

**tkstanczak** 15:57
hi everyone


### 2020-07-13

**pauld.9606** 14:00
I recall that this was discussed on ACD chat years ago. It was called something like "m-of-n clients".

**pauld.9606** 14:00
It may be wise for participants who are vulnerable to forks to monitor different implementations for consensus forks.

**pauld.9606** 14:03
For example, a miner who doesn't want to lose a full block reward to a fork may execute their block with multiple implementations, and if there is a consensus bug, build a different block. Exchanges who wish to prevent double spends of deposits may monitor various implementations for consensus forks as well. Infura and Etherscan may not care as much, unless their customers are vulnerable to forks.

**vorot93** 17:08
https://twitter.com/vorot93/status/1282689131328438272?s=21

**vorot93** 17:09
somewhere in the bright future we may talk about standardizing (OpenEthereum) chain specification format across all clients


### 2020-07-14

**0xraino** 14:52
> one technical challenge of running such scheme is that in order to keep the replication factor of the snapshots high, ideally the snapshot can be used (in an overlay fashion) as the input database for the block processing and other stuff. So that you don't just download, import, and delete, but you keep seeding it
<@456226577798135808> Could you further explain this idea further? In order for the cleints not to process it into a client-specific representation (and thus might as well keep the snapshot around seeding it), does that amount to all clients supporting this snapshot format as a new database format? Or is it a weaker constraint than that?

**Deleted User** 14:57
From my understanding of how BitTorrent works (from using it occasionally) is that if you want to seed a file, you need it to be constantly present and accessible to the BitTorrent software. So the easiest thing to do would be to download the file from BitTorrent, parse it, import the snapshot into the database, and keep seeding the file. From that point on, the file is useless for your node, but it is very useful for other people trying to download the file, because the more nodes seeding the file, the faster downloads people will get on average. So the "overlay" is an optimisation suggestion that would allow to make the file not just useful for others, but for your node, which also incidentally makes it more likely you won't just delete the file (to save disk space) and stop seeding.

**Deleted User** 14:59
But overlay approach has downsides of course - it would mean that the file will basically be a database, which can be efficiently accessed (get value by key), as well as merged with another database when the snapshots roll over

**Deleted User** 14:59
it requires some trial, error and research to figure out what works

**thiago_crowdtainer** 15:05
<@456226577798135808> have you given any thought about achieving some data structure such that, the intersecting data between snapshot 1 and snapshot 2, when “chunked” for distribution (thinking of swarm approach here), outputs the same chunk hashes for the parts of the data that cover the same blocks ? This way, Data more in the “past” would be more broadly distributed , therefore only the “newest” data would require dedicated “seeders” for a certain amount of time

**Deleted User** 15:09
yes. I have been thinking about copy-on-write B-tree structure where each chunk would be reasonable size. But this seems a bit more complex than having independent files every 1m blocks (or more frequent). I am still doubtful whether IPFS or Swarm can be used for this, because I would really want to side-step the incentivisation issue (which is not resolved in ether IPFS or Swarm), by simply requiring that everyone who downloaded the files will seed them

**Deleted User** 15:10
I do not know whether you can configure IPFS or Swarm to work like BitTorrent, but according to my knowledge, the answer is No

**Deleted User** 15:10
From what I understand, in IPFS and Swarm, you cannot choose to seed certain content, it needs to be decided by the network

**vorot93** 15:12
do we actually want to preserve all snapshots forever?

**Deleted User** 15:16
no

**Deleted User** 15:16
only for the time they are useful, which is until the next snapshot is available

**thiago_crowdtainer** 15:20
Depends what you mean with “configure to work as bittorrent”; if you mean having a node holding onto some data so that it is available, then both ipfs and swarm have the feature (they call it “pinning”). If you mean work without incentives, well, that is already the case for all of them (since both swarm and ipfs incentivisation protocols are still being implemented,) so in effect it’s similar to torrent as in there’s no guarantee about the “seeder uptime” - though of course, BitTorrent is way more stable than say swarm at this point

**Deleted User** 15:21
I saw pinning in the Swarm documentation, but I could not figure out whether it is what you say it is. Because from the doc it seemed like pinning only makes it available to YOU locally in case the chunks disappear from the network. Which is not the same

**thiago_crowdtainer** 15:23
Ahh true, I think you’re right. Though they have something in the pipeline to deliver a whole file directly from a peer, I’m not sure that is implemented yet - I can try to ask

**thiago_crowdtainer** 15:23
I would be curious to know if you’re aware of any means to split the chain into separate files, but still have it in an indexable format somehow, that would be the ideal situation I guess

**Deleted User** 15:24
splitting the chain and splitting the state are very different problems

**thiago_crowdtainer** 15:24
Though honestly everything is in flux right now, so for simplicity reasons maybe better off starting with normal BitTorrent as you proposed

**Deleted User** 15:25
and even if we split the state into chunks, the overlay will become much more complicated, because the local B-tree will always be different from remote B-tree, I think it will be a nightmare, to be honest

**thiago_crowdtainer** 15:44
Fair enough

**timbeiko** 17:25
> The single biggest obstacle to swapping the clients is database incompatibility, although importing RLP is an option in OpenEthereum (don’t know if it still works)

Just catching up here, but one other thing we've seen is the integration cost is non-trivial for things like JSON-RPC and tracing APIs. If a company uses, say, Geth, and their application relies on a non-standardized call response, then the "cost" of adding Besu is finding all those edge cases, and making either their application more flexible, or us updating Besu to match Geth.

**Deleted User** 19:33
Yes, this in an important point, thank you

**Deleted User** 19:36
I have another question, which I do not have the answer to yet. To what extent things like Parity Substrate, Cosmos SDK and similar, contribute to an architecture of a client implementation making it easier for teams to work with?

**Deleted User** 19:38
And another question, more to eth 2.0 designers - was the idea of something like eth2.0 substrate ever considered?

**Deleted User** 21:23
here is the version of the question I put on Twitter and Gitter: To what extent things like Parity Substrate, Cosmos SDK and similar, contribute to an architecture of a client implementation which is easier for larger dev teams to work with? Does the existence of such substrate/SDK make it more likely for one implementation to dominate?


### 2020-07-15

**s1na** 10:44
If I'm not mistaken consensus (and hence client) simplicity was a major motivation behind EEs in eth2. But I'm not familiar enough with substrate to know their similarities/differences

**jovial_cheetah_89960** 14:46
<@456226577798135808> super interesting problem that you're investigating. I watched the ACD last friday and ended up thinking a lot about it as well.  There I understood that data availability solutions would lie more on *increasing throughput of state sync* horizontally (torrent-like solutions) or vertically (having hi-throughput "jumpstart" servers).

I do have some questions/concerns, so please bear with me: 

- What is the overall size of the snapshot we'd want to share?

Yesterday I started a geth node syncing in `fast` mode, and I'm not sure if it is usual or not, but my node hit quite a lot of "too many peers" errors in the dialing process. That led to some more questions:
- Is there a chance that some fully synced servers are in a closed circuit, preventing new nodes to fill up all connections?
- Is there any wiggle room in a devp2p level to help these entrant servers? eg: one synced node could propagate the message that there's a node with just a few active connections, so they would rebalance their connections to maximize throughput.

**jovial_cheetah_89960** 14:50
and lastly: isn't loading a state snapshot exactly what fast sync does?

**Deleted User** 15:02
the big difference between loading a state snapshot and fast sync is that state snapshot is relatively static - in my current proposal it does not change for 6 months. Whereas the snapshot that fast sync is trying to obtain is changing every 15 seconds, and parts of it may become unavailable in the process. It is much easier to ensure availability of something that changes only infrequently

**Deleted User** 15:03
and this makes all the difference - the technologies required for downloading something relatively static already exist and are pretty robust

**vorot93** 15:04
yeah, I think it's closer to Warp sync which generates static chunks every 5000 blocks

**Deleted User** 15:04
the overall size of the snapshot is mentioned in the ethResearch article. The state snapshot currently would be 50Gb, the blockchain file 150Gb, and receipt file 130Gb

**Deleted User** 15:07
with the 6 months update schedule, you can reasonably assume that you can distribute content addresses (hashes) through the client implementation software

**Deleted User** 15:08
if you reduce this snapshot update frequency, eventually you cannot rely on this distribution method anymore and need to think of another reasonable way.

**Deleted User** 15:09
for example, if it is twice a month, you might need to ask users to do "weak subjectivity" and grab the addresses from "official" web-sites or twitter handles, etc.

**Deleted User** 15:09
and provide them with the command line, or else fallback to the 6month snapshot

**Deleted User** 15:30
Ok, 13 seconds

**jovial_cheetah_89960** 15:36
got it, thanks!


### 2020-07-16

**Deleted User** 14:55
https://ethereum-magicians.org/t/eth1-architecture-working-group/4424


### 2020-07-22

**samparsky** 22:13
<@456226577798135808> Is the working group open to external contributors?

**Deleted User** 22:23
of course it would be. I have not done anything yet about it. I want to throw in an initial model (I think it would be initial functional breakdown of a typical implementation, in some kind of SADT style), for inspiration, but it might take me a while (maybe 2-3 weeks). So if anyone wants to throw that in before me, I would be more than happy


### 2020-07-25

**Deleted User** 10:26
https://ethereum-magicians.org/t/eth1-architecture-working-group-first-call-for-proposals/4446

**vorot93** 11:00
<@456226577798135808> Working on a detailed reply based on my experience building rust-devp2p, will post it today

**Deleted User** 11:09
great!

**vorot93** 12:45
https://ethereum-magicians.org/t/eth1-architecture-working-group-first-call-for-proposals/4446/2?u=vorot93

**vorot93** 12:48
This is my first take on this. I have not touched upon the internals of devp2p node itself, and focused on the preferable *interface* for the simplest use case (one protocol, one network). This is my first writeup in this community so if you feel that I should expand it, let me know


### 2020-08-21

**claberus** 14:18
https://medium.com/ethereum-cat-herders/the-state-of-client-diversity-in-ethereum-2ca915a3d768


### 2020-09-23

**0xraino** 20:57
<@456226577798135808>, could you summarize why the choice was made to write silkworm in c++?

**pipermerriam** 21:01
What is silkworm?

**0xraino** 21:01
https://github.com/torquem-ch/silkworm

**0xraino** 21:02
Also, I see the reasons are summarized there!

**0xraino** 21:02
If you click on the release commentary

**0xraino** 21:03
So ignore my previous question


### 2020-09-24

**Deleted User** 05:49
It is also mentioned in this document: https://github.com/AlexeyAkhunov/papers/blob/master/Turbo-Geth-Silkworm.pdf

**Deleted User** 05:52
This one does not explicitly mention Silkworm, but explains our approach to modularity/diversity/permissionless development: https://github.com/AlexeyAkhunov/papers/blob/master/Turbo-Geth-Silkworm-architecture-plans.pdf


### 2020-10-12

**3esmit** 08:07
<@&688101493978562687> Everyone says tg uses less space in disk, but I am not experiencing that. Currently tg is on 745 GB, while geth used 560 GB.  Not sure if it didn't finished syncing and maybe later it will cleanup something

**3esmit** 08:07
[attachment: unknown.png]

**vorot93** 08:07
<@!551157969367334912> turbo-geth works in archive mode

**vorot93** 08:07
you should compare apples to apples - geth's and parity's archive nodes take several terabytes of disk space

**3esmit** 08:08
I didn't knew that, I was expecting only a full sync

**3esmit** 08:08
How much space I need for this tg archive node?

**vorot93** 08:09
my fully synced tg node takes 714 GB on disk

**3esmit** 08:09
So I am fully synced?

**3esmit** 08:10
There is nothing indicating me about that

**vorot93** 08:10
by the looks of it you've gone through the heaviest parts, so you should reach the tip pretty soon

**3esmit** 08:11
Ah great. I am looking forwards doing some data analysis on the mainnet state

**mandrigin** 08:14
<@!551157969367334912> also you can run the RPC daemon and check what `eth_blockNumber` returns

**mandrigin** 08:14
our progress indication for genesis sync isnt awesome at the moment

**vorot93** 08:15
also, we don't have a linear 0 to hero sync - instead tg works in stages

**mandrigin** 08:16
because I see "incremental promotion" so it could be that it was synced to some block already

**vorot93** 08:16
so stage 1 goes from 0 to tip, then stage 2 from 0 to tip, then stage 3, etc...

**3esmit** 08:16
BTW, it's not clear here that tg is doing an archive-sync https://ledgerwatch.github.io/turbo_geth_release.html

**mandrigin** 08:16
yeah, we store all the history

**mandrigin** 08:17
no pruning at that point

**3esmit** 08:18
are you keeping this in off while its totally polished to throw at btc maximalists face? 😆  there is this fallacy that eth full node is not really full, and a "real eth node" would require several TBs of space. I guess tg will totally kill this fallacy

**mandrigin** 08:19
I think we want to show how storing stuff in a different way and generating what could be generated on the fly could be way more efficient way than what most of the clients do at the moment

**3esmit** 08:19
I mean, if an archive sync is only 200 GB+ than the full sync at 500 GB, this make this "not really full node" argument very weak

**mandrigin** 08:19
I agree, so our full node is full in Bitcoin terms, yes

**3esmit** 08:20
Do you plan in releasing state pruning feature?

**3esmit** 08:20
I would probably prefer that, as I only use current state

**mandrigin** 08:20
at some point, yet
that might be preferrable for mining or something

**mandrigin** 08:21
our current state is about 8GB

**3esmit** 08:21
but if I get a 2TB Sdd  I guess I wont mind this small overhead.

**3esmit** 08:21
currently I use a 1TB ssd

**mandrigin** 08:21
right now we are trying to experiment to shave off a bit more from the archive node

**mandrigin** 08:21
to make it as efficient as possible

**vorot93** 08:21
<@!551157969367334912> you can actually prune receipts and generate them on the fly, and shave tens of gigabytes off TG database

**mandrigin** 08:22
we have this `--storage-mode` flag

**mandrigin** 08:22
that also disables some indices and receipts if I remember correctly

**mandrigin** 08:22
in the future hopefully with this system you will have full control about what you want to store and what you don't

**mandrigin** 08:22
so the notion of full/light/archive will be pointless

**mandrigin** 08:23
you will have something like "don't store history, but store receipts and store additional tx lookup index"

**mandrigin** 08:23
that makes it very flexible

**3esmit** 08:24
interesting, this would be very useful for some dapps like cryptokitties that run a node in their backend.

**3esmit** 08:24
I always had trouble in debugging old transactions, i.e. using debug_, I guess tg will handle this better

**vorot93** 08:26
we should have bittorrent sync ready soon - this way you'll just quickly download the database through broadband and have node up and running without having to replay history for hours

**3esmit** 08:26
seems like go-etheruem full nodes are not capable of doing debug_traceTransaction when the transaction happened like 300+ blocks in past

**mandrigin** 08:27
yeah, they prune some history

**3esmit** 08:27
and parity dont even implements that RPC

**mandrigin** 08:27
I'm not sure at what state do we have these APIs

**3esmit** 08:30
Thanks for the help guys, I see it's indeed an awesome improvement. My only problem was misunderstanding tg as a full-node. I'll be testing it more this week and I'll ask for help in the turbo geth discord.

**mandrigin** 08:56
<@!551157969367334912> by the way I have a small monitoring script for the latest block

**mandrigin** 08:56
[attachment: monitor_last_block.py]


### 2020-10-16

**holiman** 16:53
> seems like go-etheruem full nodes are not capable of doing debug_traceTransaction when the transaction happened like 300+ blocks in past

You just need to specify a reexec-option. And then geth might have to go back another couple of thousand blocks, to find a state that was flushed to disk, and then it will chug through those thousand blocks again to wind up at the state you need

**holiman** 16:54
By default, it's pretty low, to prevent trivial non-intentional DoS when people doesn't realise that the calll may cause the node to re-execute 20K blocks


### 2020-11-03

**keccack256** 04:24
<@520564582196969472> playing around with your supply api a bit, any insight into the discrepancy of yours vs Etherscan’s?

**keccack256** 04:24
Nice work by the way.

**keccack256** 04:26
I tried digging through the code to see if there was something maybe uncle related or an over count of genesis distribution but nada. Currently almost 1m ETH ahead of Etherscan, and theirs is “supposed” to be latest block as well I believe

**mandrigin** 04:52
<@276099850918166529> etherscan shows issuance and not supply. Basically what I show is the sum of the amounts of all accounts out there. What they show is a bit more complicated: the sum of actual issued Ethereum via genesis and then all rewards combined. These are not the same things and I don’t know why they call it “supply” because it is not.
I didn’t have time to implement issuance calculation myself...

**mandrigin** 04:52
Also they don’t show for which block they calculate which is super annoying and makes it essentially useless.

**mandrigin** 04:56
You can see the explanation of difference between issuance and supply here: https://github.com/lastmjs/eth-total-supply

But also I’m not sure that Etherecan shows even the right issuance, I remember testing that locally and wasn’t able to get the number that they have any way I counted.

**keccack256** 07:04
Thanks!


### 2020-11-15

**tjayrush** 14:24
<@!350420381930356736> <@!520564582196969472> Etherscan's numbers do not correctly reflect issuance. I spent a lot of time looking into this when I was adding numbers to `eth-total-supply` using TrueBlocks.  I can't remember exactly why, but it was very clear their numbers were wrong.

**tjayrush** 14:24
Something like they were reporting the `end of first block of a new day`  as the value for the previous day. So it was off by one day and one block.


### 2020-11-21

**rand123** 10:14
hello everyone. not sure of on what channel should i ask, sorry if this is not the place. I just wonder if the Aleth client is still active or not


### 2020-11-23

**chfast** 22:28
Not active.

**rand123** 23:10
Ok, thanks for the info


### 2020-11-25

**Deleted User** 20:12
<@212458886404374529> we have a new C++ client under development: https://github.com/torquem-ch/silkworm

**rand123** 21:05
Nice, thanks for sharing <@456226577798135808> I managed to successfully compile Aleth, fixed dependencies and cmake settings with the intention of enjoying the learning process but at runtime it merely connect to a few peers

**rand123** 21:07
I will take a look on silkworm for sure

**Deleted User** 21:07
it is not to the point where it can be a standalone client implementation, we are just starting to use the first component of silkworm in turbo-geth

**Deleted User** 21:08
internally, it uses evm one: https://github.com/ethereum/evmone


### 2021-03-03

**pestilence2960** 01:27
Not entirely sure which channel would be most appropriate for this, but the Go Ethereum discord is a complete ghost town..

I was hoping to find out if there was a way to set the eth.gasPrice on the node level for geth, rather than take it from the chain?

I know there's GasPrice and PriceLimit, but these simply seem to apply to minimum acceptance. Is there a way to ensure that all estimates passed to clients (e.g. Metamask) use a configured gas rate?

**sky.cactus** 05:25
That would be a per-client question, so the client discord/Element server(s) would be the right place to ask.

**pestilence2960** 12:45
Yeah, sadly the Go Ethereum Discord hasn’t had anyone with knowledge post there in several days.


### 2021-03-08

**holiman** 17:36
There isn't. Either you provide your own in the tx, or geth will use it's  oracle to figure out a good default.

**pestilence2960** 17:40
Got it. That's a shame, but I (greatly!) appreciate the response.


### 2021-04-05

**wschwab** 13:33
Hi! Would it be possible to speak from someone from <@&688090867927482525> ? (Not urgent)

**.fjl** 13:34
Sure, what do you want to talk about?

**wschwab** 13:38
can I dm you?

**wschwab** 13:44
(I hope so, because I did! Thanks for the quick reply <@!194432762315407360> )


### 2021-04-20

**b1gd3vcbdwars** 21:43
Hey

**b1gd3vcbdwars** 21:44
How do I get paid to work for you guys

**b1gd3vcbdwars** 22:01
@everyone


### 2021-04-29

**trent_vanepps** 20:49
this is a space for researchers and client implementers. you should check out the CryptoDevs discord for Solidity opportunities


### 2021-05-04

**vorot93** 15:55
Just a library, but will be a client soon:
https://github.com/rust-ethereum/akula


### 2021-05-17

**Deleted User** 09:25
Turbo-Geth is changing its name, statement here: https://torquem.ch/


### 2021-06-08

**igamamagi** 12:12
Hi guys, do anyone know what ETHs address is on the Kovan chain
Or is there a way to get eth balance in the client using contract?

**igamamagi** 12:13
Is it just the same as mainnet which is 0x52bc44d5378309EE2abF1539BF71dE1b7d7bE3b5


### 2021-06-09

**edwinpark** 03:11
https://faucet.kovan.network/


### 2021-06-10

**yuppie.eth** 19:13
hi all, im looking for an easy way to watch the TX pool using golang. Is there a good library where this can easily be done?
Main goal is to watch certain TXs and parse them.


### 2021-06-11

**jgm** 10:16
There is a `SubscribePendingTransactions` in the golang client you can use


### 2021-06-12

**yuppie.eth** 05:41
You mean this? https://github.com/ethereum/go-ethereum/blob/master/ethclient/ethclient.go#L465

**yuppie.eth** 05:41
It's a TODO 😄

**yuppie.eth** 05:45
Also found this: https://github.com/ledgerwatch/erigon/blob/95d686f24a4e7e4420f741b5a45c2e51a5da4b52/interfaces.go#L216 -- but where is this function defined?


### 2021-07-15

**abraxas_9042** 18:36
Is there any other alternative out there to replace the trace API calls? They are so slow in GETH and Open Ethereum

**abraxas_9042** 18:37
we are using it to inspect smart contract calls that may affect some addresses we keep track of


### 2021-07-18

**Deleted User** 18:46
You can try to use Erigon https://github.com/ledgerwatch/erigon


### 2021-07-25

**mariusvanderwijden** 18:32
@jgm <@158129453925400577> We merged the ethclient/gethclient recently which implements subscribependingtransactions


### 2021-07-26

**jordan16452** 23:40
could I have some help with a client based on go-ethereum, I'm trying to change the hashing algo in the PoW consensus algo


### 2021-09-07

**acolytec3** 15:26
I'm on the EthereumJS team and working on implementing the `NEW_BLOCK` message in our client and have a question about the block propagation spec as it applies to this message.  https://github.com/ethereum/devp2p/blob/master/caps/eth.md#block-propagation Here in the spec, it says to just validate the PoW in the header of the block received from a peer, propagate that to a subset of all connected peers, and then actually process the block, insert into the local chain, and only then broadcast `NEW_BLOCK_HASHES` after the block is fully processed.  Is there a reason for splitting up the PoW validation before re-broadcasting `NEW_BLOCK` from block processing and broadcasting `NEW_BLOCK_HASHES`?

**mariusvanderwijden** 17:10
Yes block processing takes quite a long time so we like to broadcast the block as fast as possible 
Thus we only check the PoW to be "reasonably sure" that the block is somewhat valid

**acolytec3** 18:20
makes sense, thanks!


### 2021-09-08

**acolytec3** 19:40
<@!360491619402776577> follow-up question, if a node gets a `NEW_BLOCK` announcement where the block's parent hash doesn't match the current tip of the node's local instance of the chain (so presumably the node has fallen behind whichever peer made the announcement), how does geth handle this today?  Does it still re-broadcast it to other peers following the devp2p guidelines (some small percentage of peers get NEW_BLOCK once the header is validated and then the rest of the peers get NEW_BLOCK_HASHES)?

**mariusvanderwijden** 19:56
I'm not 100% sure but from what I read in the code geth does the following:
- discard the block if too many blocks were sent from a peer (dos)
- discard the block if it is too old or too new (more than 7 blocks old or more than 32 blocks newer than current head)
- if we don't have the parent anywhere in the db -> abort
- verify the header (pow check)
- broadcast the block
- try to actually execute the block 
- properly announce the block

**mariusvanderwijden** 19:57
most of the logic can be found in eth/fetcher/blockfetcher.go:786 and eth/handler.go:434

**acolytec3** 23:31
cool, thanks!


### 2021-09-16

**norswap** 17:46
dumb question, but how are "NodeData" encoded (as in the "eth" network protocol, i.e. state tree nodes)?
couldn't find the answer on the devp2p repo

**pipermerriam** 17:47
I believe they are RLP encoded the same way they are stored in the trie

**jason.carver** 17:49
yup, you know that you've got the right encoding if the keccak hash of the encoded node equals the hash requested by `GetNodeData`


### 2021-09-17

**norswap** 00:33
Thanks!


### 2021-09-29

**sky.cactus** 03:43
https://discord.com/channels/595666850260713488/812719315136675850/892447475229675530
<@683653554631868440> That seems like a feature set that doesn't need to be part of the core protocol.  Definitely a useful thing, but I don't see why we need every client to build support for inspecting/iterating over history.

**sky.cactus** 03:43
That is to say, archive nodes are useful, but they aren't something that everyone needs and I don't think we should be burdening the core protocol with archival node only features.

**gcolvin** 05:45
I agree.

**norswap** 13:00
here's something I wrote about sync modes
does it seem like an accurate description of the philosophy behind "always download all blocks"?

> A quick remark: geth always fetches all blocks (including block bodies — Nethermind allows just
> getting the headers). This is not strictly necessary.
> 
> Theoretically, you at least need to download all headers to validate the chain. But you don't need
> to keep these headers around in storage. You will need to keep the N most recent blocks to handle
> re-orgs (the bigger N, the bigger the reorg you can handle without resorting to sync).
> 
> If you can find a block hash off-chain that you trust, you don't even need to validate the chain —
> you can just start by trusting this block and downloading the state for it.
> 
> I speculate there are two reasons why geth always downloads all blocks (including block bodies),
> even though skipping old blocks makes sync faster and reduces storage requirements for clients:
> 
> 1. Skipping old blocks means that are less clients able to assist new clients with a "proper"
>    sync (i.e. one that at least validates proof-of-work + the chain of hashes).
> 2. Starting from a trusted hash is problematic because you need to get this hash from somewhere.
>    Inevitably people will trust one or two places to supply this hash, which opens a big centralized
>    attack vector. In practice, it probably won't matter becaue the network is already running.
>    Still, this is a bad norm to promote for what a trustless decentralized system.

**norswap** 13:05
Also I know clients have some reorg caps -- the maximum depth of a re-org that can be handled. Does anybody know where I can find this value for various clients?

**ghosts_in_the_code** 15:10
found this
https://medium.com/etc-core/reorg-caps-and-confirmation-delays-a-primer-on-finality-arbitration-cc9284ea9727
geth still uses 90k and 30k blocks in their code I guess (`FullImmutabilityThreshold`, `LightImmutabilityThreshold`)
https://github.com/ethereum/go-ethereum/blob/master/params/network_params.go

**ghosts_in_the_code** 15:17
90k isn't that big (~2 weeks) so I'm not sure if they wanna legitimise deeper reorgs than that.

**pipermerriam** 22:13
A real 90k block reorg would be a massive event. There are legitimate cases where an individual client might end up with poor visibly into the network and end up on the wrong fork and end up with a deep reorg which is what I suspect these values are there to support


### 2021-09-30

**sky.cactus** 04:31
I am pretty sure they exist so we can recover from a consensus failure chain split.

**sky.cactus** 04:32
e.g., Geth has a bug that causes it to fork away from the rest of the network.  We eventually fix the bug and get a patch out, but it takes a week to get out to everyone.  We want to be sure that people don't have to all resync from scratch once the patch is out.

**potuz** 16:56
I wander if they make any sense post-merge, specially for clients like geth that are massively a majority client on the execution side: any consensus bug in geth may end up finalizing the "wrong" chain quite quickly, so there won't be any deep reorgs without manual intervention anyway.

**mariusvanderwijden** 18:05
We want to retain the 90k limit in geth anyway in order to support manual interventions

**potuz** 22:25
The issue is that if there's such a thing as a consensus bug in geth that results in finalizing a wrong fork, presumably no one will want to reorg even manually, unless some drastic measure is taken like rolling back or forgiving slashings.

**mariusvanderwijden** 22:26
Yeah exactly, and we want to be able to support these drastic measures

**mariusvanderwijden** 22:27
Otherwise it would not be possible to fix it, since only a couple of archive nodes would have the correct state

**potuz** 22:29
I wander how this fix would look on the consensus side. Can't think of anything "clean" to do in that case. It feels like the move to PoS increases the pressure on geth quite a bit


### 2021-10-01

**sky.cactus** 04:38
Manual interventions/reorgs are a nuclear option that we hope we never have to use.  It will almost certainly involve releasing new versions of clients on a very short timeframe and would cause massive amounts of collateral damage along the way.  No one takes the thought of it lightly, but there is value in having the nuclear option available in the case of some kind of catastrophic failure.

**potuz** 10:32
not disagreeing with this, just wandering how does it look in the case of reverting a finalized block. Curently a bug in geth that causes a consensus split can take a couple of days to be resolved and in principle we reorg and that's it, with all the severe consequences that that carry. After the merge, if the numbers in etherscan are more or less correct, if you don't roll a fix and most validators apply it in less than 15 minutes then you are in a situation where you finalized a bad fork. Reverting this is not as trivial since a simple "reorg" cannot happen without slashing a bunch of validators. So a manual intervention would have to involve all consensus clients at the same time it looks to me.

**sky.cactus** 10:34
I don't think it looks much different.  In both cases the clients would need a hotfix to deal with it.

**potuz** 10:48
today: if geth has a bug then only geth users will update and that's it

**potuz** 10:49
after the merge all geth users may be subject to slashing so to prevent this it seems to me that all users will need to update or they'll keep trying to slash validators that switched from a finalized point

**potuz** 10:50
so the minority that split because they can vote for bad blocks coming from geth, I think they will also need to do something to prevent the slashing or penalty  of those validators if they want to come back

**potuz** 10:51
So I do not think it's the same situation

**sky.cactus** 11:07
You get slashed for validating on top of a block you finalized?

**potuz** 11:10
when you get back to the minority chain you can get a surround vote if you simply reorg

**potuz** 11:16
There's a post regarding this by Ben https://www.symphonious.net/2021/09/23/what-happens-if-beacon-chain-consensus-fails/

**sky.cactus** 11:29
Hmm, that is unfortunate.

**ghosts_in_the_code** 11:41
yup, everyone exits then 1 year churn

**potuz** 11:46
I do not think that's the outcome of this scenario though, just that implementing a fix in this situation is more than a reorg and something will have to be coded in all clients, regardless whether you were using geth, to fix consensus. This I think puts much more pressure on geth devs than what they have right now.

**ghosts_in_the_code** 12:17
how will you avoid churn?

**potuz** 12:24
I don't think validators will be exiting in this scenario: either we manually roll back or the wrong fork becomes Ethereum, but that's just a guess

**ghosts_in_the_code** 12:32
rollback after multiple days will destroy real users' value + bad precedent. churn seems better at first glance

**potuz** 12:33
If the numbers of geth nodes is what etherscan says, exiting all validators is not attainable either

**potuz** 12:33
The network will not finalize forever and the validators will be leaking while they wait

**ghosts_in_the_code** 12:35
then thats fatal flaw with ethereum. what happens if everyone has to exit for some other reason? network outage, regulations, etc may force pool operators to exit

**ghosts_in_the_code** 12:35
or does Lido or Coinbase get say in rolling back the chain?


### 2021-10-07

**pipermerriam** 03:49
<@&688090867927482525> there are a few people from the apprenticeship program gearing up to do some research on the differences in the tracing APIs across the different clients.  I'm curious if you guys have a fully synced geth node that you'd be willing to grant them access to.

**dtb_** 03:54
also, here's the link to the research description (via <@!552133098075193354>) as we're trying to also access Besu, Erigon, Nethermind, and OpenEthereum https://github.com/ethereum-cdap/cohort-one/issues/43

**timbeiko** 04:14
I think <@!758579010027782144> has mentioned a public nethermind RPC before, not sure if that'd work. Same question for Besu cc: <@!524738020033691659> <@!680337202521440470> and Erigon cc: <@!583892532644151312> <@!329594653097721856>

**holiman** 04:39
Yes that can be arranged. I can set up a temporary ssh key next week and they can do tracing over ssh tunneling

**matkt0** 07:45
<@!267258991078408192> is also trying to create an automatic traces comparison tool. We will give you more details when it will be ready

**matkt0** 07:46
The node should be synchronized on which network?

**timbeiko** 07:47
Ideally mainnet, but Goerli can be a good first starting point <@!680337202521440470>

**matkt0** 07:53
Yes I think to start we can give access to a full sync goerli node

**timbeiko** 08:36
This might be another option: https://archivenode.io cc: <@!695886498733752340>

**hmrtn** 16:03
Cool - just applied to that. Let's see where that goes 🙂

**hmrtn** 16:06
Cool - I would definitely like to get in touch on that

**marekm3498** 21:03
We have mainnet archive nodes in our infra. Not sure if they're public, but it shouldn't be a problem to set the access. Let me ask our DevOps team, and then I will send info to <@!695886498733752340>


### 2021-10-12

**ja_0001** 21:10
Hi. How long did it take to grant you access?

**hmrtn** 21:13
Not long - I can DM you the key

**ja_0001** 21:15
Cool I just applied but send it please. Thanks. I have been installing my own client but is taking ages. Whatever we could do to move on appreciated.

**ja_0001** 21:15
☝️


### 2021-10-26

**potuz** 22:55
<@329594653097721856> what's the status of Silkworm, do you know if it's aiming to be merge-ready? I see development in things I thought were delayed in Ethereum like there are commits in the wasm directory, but I don't see any merge code for example


### 2021-10-27

**vorot93** 08:18
I think <@583892532644151312> and <@523081913875955713> know the exact plan

**yperbasis** 08:28
Silkworm is still under active development, it's not even an alpha yet. We'll try to be merge-ready, but no guarantees.


### 2021-10-28

**pipermerriam** 03:42
Curious if anyone (maybe <@&836981603216654336> ) has a fully synced mainnet Besu node (ideally archive) that we could get <@!834543635587924028> access so that he can run some transaction traces.

**ja_0001** 03:51
Thanks !

**ja_0001** 12:40
Please, if anyone can advice DM. Thanks.


### 2021-10-29

**robocopsgonemad** 20:09
<@!834543635587924028> and <@!364458974906548225> we haven't forgotten about this, should have some direction on it when staff returns from holiday next week

**ja_0001** 21:29
Thanks!

**trent_vanepps** 21:36
https://github.com/ledgerwatch/erigon/wiki/Erigon-Beta-1-announcement

**trent_vanepps** 21:37
<@&688101493978562687> moving from Alpha to beta! congrats everyone involved


### 2021-11-02

**robocopsgonemad** 14:06
Sorry, I'm afraid we don't have any supported archive nodes we can make available. It is something we are working on, but it is too early to know if it will become available.

**ja_0001** 14:21
Thanks again. I will talk to <@364458974906548225> about it in order to set a plan and try to keep moving forward.

**draganrakita** 16:01
If somebody is in need of fast standalone evm written rust that passes all state eth tests, here is the repo: https://github.com/bluealloy/revm

**vorot93** 17:04
how is it better than akula+evmodin?

**draganrakita** 17:47
akula is client while evmodin needs host to work,didn't look more into it than that. For me evmodin seems more complex then it should be, and it does not support no_std

**draganrakita** 17:47
for example, you can do something like this: https://www.npmjs.com/package/revmjs

**vorot93** 17:48
But by cramming precompiles and state into EVM you made a poor man's version of client, stepping on the same landmines as SputnikVM

**draganrakita** 17:50
As i said this is not client, and SputnikVM has a lot of things that can be done differently and i did exactly that.


### 2021-11-04

**.tonybison** 14:23
Does anyone know how the `.ldb` files stored in `/chaindata` are named?  There doesn't seem to be any real pattern to it that I can see easily.  I am mostly asking because I have a regex expression for grabbing a chunk of those files in a specific range 60000000 - 90000000 (`geth/chaindata/[6-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9].ldb`) that is at a certain size currently and want to make sure that no more files get added in that range.  I'm not sure if after compaction it will create new files in a specific range if one of those numbered files is removed from compaction


### 2021-11-08

**norswap** 12:32
anybody knows how accurate these storage numbers are: https://etherscan.io/chartsync/chaindefault
this lists geth storage requirements as > 1TB, but I suspect these might be obtained by querying a running node every day, without pruning it?

has someone done a fresh non-archive sync of geth recently? was is the real space requirement?

<@!329594653097721856> I'd be curious about these numbers for Erigon too

to be clear I'm talking about disk requirements necessary to run the chain, not just the state size

**lightclient** 15:56
<@!218397452309495809> within the last couple months, a fresh sync of geth has been ~450gb for me

**pipermerriam** 20:26
Anyone know the rough size of a fully synced Erigon node?

**jgm** 21:03
Around 1.6TB, according to one of my nodes


### 2021-11-09

**vorot93** 17:28
550G pruned to 90k

**pipermerriam** 17:29
90k?

**vorot93** 17:29
last 90k blocks

**pipermerriam** 17:29
and pruned?  does this mean a non-archive node version?

**vorot93** 17:29
full validation with limited history

**pipermerriam** 17:29
and by "pruned" you mean disccarding block bodies and receipts or is there state involved in this somehow?

**vorot93** 17:30
discard receipts, but not blocks

**vorot93** 17:30
we never discard block bodies and headers

**pipermerriam** 17:30
so full "recent" state? pruned receipts?  non-archive?

**vorot93** 17:31
basically `--prune=hrtc`, meaning limited history, receipts, tx by hash lookup index and call traces

**vorot93** 17:32
also, even if you need receipts, they can be recomputed on the fly as long as state history is not pruned

**vorot93** 17:33
excerpt from our help
```
   --prune value                       Choose which ancient data delete from DB:
                                       h - prune history (ChangeSets, HistoryIndices - used by historical state access)
                                       r - prune receipts (Receipts, Logs, LogTopicIndex, LogAddressIndex - used by eth_getLogs and similar RPC methods)
                                       t - prune transaction by it's hash index
                                       c - prune call traces (used by trace_* methods)
                                       Does delete data older than 90K block (can set another value by '--prune.*.older' flags).
                                       If item is NOT in the list - means NO pruning for this data.s
                                       Example: --prune=hrtc (default: "disabled")
   --prune.h.older value               Prune data after this amount of blocks (if --prune flag has 'h', then default is 90K) (default: 0)
   --prune.r.older value               Prune data after this amount of blocks (if --prune flag has 'r', then default is 90K) (default: 0)
   --prune.t.older value               Prune data after this amount of blocks (if --prune flag has 't', then default is 90K) (default: 0)
   --prune.c.older value               Prune data after this amount of blocks (if --prune flag has 'c', then default is 90K) (default: 0)
   --prune.h.before value              Prune data before this block (default: 0)
   --prune.r.before value              Prune data before this block (default: 0)
   --prune.t.before value              Prune data before this block (default: 0)
   --prune.c.before value              Prune data before this block (default: 0)
```

**pipermerriam** 17:33
so 550GB includes full state history (ability to dig up my balance at any arbitraty historical block)

**vorot93** 17:34
no, only at the last 90k blocks

**pipermerriam** 17:34
so if I send a `GetReceipts` message over DevP2P for a receipt beyond this block boundary, what does erigon do?

**pipermerriam** 17:36
(also, thanks for the updated number)

**vorot93** 17:38
550G is full prune with default settings (90k), 1.6T with no prune (default if you run Erigon with no flags), and you can mix the options to have Erigon take up space in between

**vorot93** 17:38
replies with empty list

**sky.cactus** 20:56
That is an incredibly frustrating response (empty set rather than error).  Does erigon just copy what Geth does I assume (original sinner)?

**pipermerriam** 22:30
There's no way to return an error response in devp2p so nothing much more than they could do. This is the same thing a geth node that is still syncing and hasn't downloaded the receipt yet would respond with. The real thing at play here is that client teams are trying to lighten their disk usage and it seems dropping receipts is the thing they've chosen to drop. But they're have not been any updates to reflect this in the networking protocols which currently impose an implicit requirement that all participants in the network hold all receipts.

**pipermerriam** 22:32
Portal network solves this problem. Happy to get any client teams up to speed. I'm giving a talk tomorrow about this if anyone wants to join.


### 2021-11-24

**mariusvanderwijden** 12:37
No, we require all of our full nodes to store the 80GB of receipts

**sky.cactus** 12:57
During sync though you don't have all of the receipts.

**sky.cactus** 12:57
It is possible that a peer will ask you for receipts before you have them all.  What response do you give in that case?

**mariusvanderwijden** 13:02
empty list afaict


### 2021-12-02

**acolytec3** 15:27
On the ethereumjs client, we recently updated our client to comply with `ethereum/tests` v10.2 which introduced some stricter tests regarding leading zeroes in RLP encoded data and we wanted to make sure we're covering one of the edge cases.  Based on that understanding that RLP encoded integers should be big endian with no leading zeroes, would a hex encoded string `0x01` be considered invalid under this definition when translated to bytes?  The reason this is a question is that our implementation of the leading zeroes test is translating the hexidecimal strings of RLP data received over the wire  to bytes (i.e. Javascript `Buffer`/`Uint8Array`) and then checking the first byte to see if its `00` which would indicate a leading zero.  In this case, both a hex encoded string of `0x1` and `0x01` would get converted to a `Buffer <01>` .  Should both of these represent a valid encoding of the integer value 1 or should the second one be considered invalid?


### 2021-12-06

**jeremyakatsa** 01:42
Hi All! So I created a topic about a project I’ve been thinking about now for quite some time… Open to any more ideas/collaborations/thoughts/etc https://ethresear.ch/t/light-client-custom-token-creation-proposal/11433


### 2021-12-19

**jeremyakatsa** 00:42
A further expanded basis from the above post: https://ethresear.ch/t/erc-70-token-proposal/11540

**vorot93** 08:26
I think you are mixing consensus with execution layer

**vorot93** 08:26
The notion of ERC20 token does not exist in eth 2 aka beacon chain

**jeremyakatsa** 12:35
Ah, got it. But in theory, can tokens be created on top of Clients? Wrote a piece of it within my post above.

**vorot93** 12:38
no, you are mixing Ethereum state and formal EVM spec with individual implementations

**jeremyakatsa** 12:39
What if a new architecture is created for new tokens to be created (not ERC-20 tokens specifically), did you read my post?

**vorot93** 12:40
yes, I read, and you need to get your terminology straight first

**vorot93** 12:41
any ERC you want to create should be built on top of Ethereum and EVM spec, not as some add-on for a client

**jeremyakatsa** 12:42
Hmm…. 🤔 More research to do…

**jeremyakatsa** 12:43
Thanks so much for the input <@!329594653097721856> ! Any more feedback you might have to push this project forward is gratefully appreciated!

**vorot93** 12:43
on a more general note, this proposal is a solution looking for a problem to solve, really

**vorot93** 12:44
Solidity is the go to language for building smart contracts today

**vorot93** 12:44
much more successful than the many surrogates compiled to WASM and deployed to blockchain are

**vorot93** 12:45
(those are not on Ethereum, but competing L1s ofc)

**vorot93** 12:47
but if we do accept that your proposal brings tangible value, the likely course of action would be allowing WASM on chain, with some token ERC for what said WASM bytecode should look like

**jeremyakatsa** 12:48
Got you. Lots of work to do.

**vorot93** 12:48
and I think eWASM proposal has been a never-ending story for what, 5 years now?...

**vorot93** 12:51
<@!818957367978885142> in general, I think it makes more sense to look at all the various rollups in the space, because all execution innovation will be there, not on the mainnet

**vorot93** 12:51
for all intents and purposes mainnet is ossified except for minor tweaks

**jeremyakatsa** 12:54
Ok, got it.


### 2022-01-24

**3xmd1559sporebraytondingo** 22:26
For EIP-2930, do clients preemptively load (all or some of) the relevant state into (hardware) memory?


### 2022-01-28

**obi0837** 12:58
Hi I have a question . In a hypothetical situation is it possible to write a client node which mines only my transaction and save transaction fees ? I know clients like geth first submit transaction to mempool which is then pick by random miners which validate transaction . Is there a way I can bypass this process ?

**potuz** 13:27
Yes you could, and you'd have to be very lucky to find a block, but if you do, you could include your own transactions. No need to write your own client for this. Existing clients allow you to mine

**obi0837** 15:16
Why would I need to be lucky for this ? Cant I send transaction directly to my miner and then miner will broadcast that tx to rest of network ?

**potuz** 15:18
But your miner needs to mine the block

**obi0837** 15:37
Can I DM you to understand more about this?


### 2022-01-30

**.funnyking** 10:34
I am testing Erigon on the binance smart chain, I think that currently the BSC is the best possible testnet to test your client under stress and in high scalability conditions. For now we still have some small bugs to fix (on the tx pool) but I must say that I am satisfied.


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>


### 2022-02-24

**franklyawesome_** 00:54
Not sure if this is the best place but I have a question for anyone familiar with OE, we're building OE specced tracing APIs for Besu and in our conformance tests we noticed some discrepancies in the way the latest OE ver. treats SSTORE and we found out EIP2200 which was part of Istanbul was missing and we couldn't find a way to include it. Since Istanbul was in 2019 we're hoping there's something we're missing here?

**uink45** 02:19
Hey, I believe <@!626146507485085737> will be able to help you out in regards to OE as he has been involved with its development, including testing. 🙂


### 2022-03-28

**trent_vanepps** 18:13
https://twitter.com/ErigonEth/status/1508501891533131787

**trent_vanepps** 18:13
https://www.youtube.com/watch?v=QqL72qWhF-g&t=5s


### 2022-04-19

**childheart_** 19:08
<@420951281910284289>Goerli, can it be obtained through mining?


### 2022-04-20

**trent_vanepps** 09:13
the testnet is POA, so no

however, there is a poW faucet which is limited to 1 eth / day i believe https://goerli-faucet.pk910.de/

**childheart_** 15:38
<@420951281910284289>Thank you, sir


### 2022-04-21

**.funnyking** 18:53
https://twitter.com/ErigonEth/status/1517203639571562496?t=dycMxZlQKjWU2q0UTw-Gig&s=09

**.funnyking** 18:53
Erigon2 phase 1 is out


### 2022-06-15

**shakeib98** 05:48
I have a question regarding the old ethereum sharding design (when we used to discuss 64 shards)

In that design, is there epoch (32 slots) per shard? Like if there is 64 shards, and every shard has their own epoch division, so every shard has 32 slots.

**lightclient** 07:55
yes


### 2022-06-27

**vorot93** 02:12
<@&652918665943056397> <@&836981603216654336> do you support/plan to support eth/67?

https://eips.ethereum.org/EIPS/eip-4938


### 2022-07-06

**tkstanczak** 07:50
running a few minutes late


### 2022-07-16

**Deleted User** 17:15
Please can someone help me understand how I can use my GitHub to code and the eth space 🚀 in need your guidance please


### 2022-07-26

**xenowits** 12:44
I have a question regarding geth. Is this the correct place to ask?

**lightclient** 13:00
<@783977469077094421> depends what your question is, but go ahead and ask

**xenowits** 13:15
Thanks <@543900561460822016> !

I'm having trouble exposing geth's `authrpc` endpoint 8551, so it's basically a networking issue. Specifically, this is the command i'm running:

```
geth --goerli --http --http.addr=127.0.0.1 \
--http.port=8545 --http.vhosts="*" --http.api="eth,net,engine,rpc,web3" \
--authrpc.jwtsecret="jwt.hex" --authrpc.addr=http://127.0.0.1 --authrpc.port=8551 \
--authrpc.vhosts="*" --http.rpcprefix=/
```

The above maybe having a lot of flags but i'm trying out all of them to be sure.

The issue is that the endpoint `http://127.0.0.1:8551` is unreachable although `http://127.0.0.1:8545` is reachable.
PS: My geth node is fully synced.

Any thoughts on what i maybe doing wrong?

**samcm** 13:35
AFAIK Geth won’t open the engine port until a TTD is defined. A release with that defined for Goerli should happen in the next day or two <@783977469077094421> 🙂

**xenowits** 13:50
That's very helpful, thanks <@84562395988508672> 🙏


### 2022-08-15

**jochembrouwer** 15:43
Hiya, I am struggling with implementing the snap protocol and trying to wrap my head around how I should import partial tries (in this example Account trie) into the client. The response to a GetAccountRange query is a set of: account hashes (the trie keys), the account data (the trie values), and it seems that there is a single (?) proof which is the proof of the final account hash (key) which is in the account data. I can import this final account just fine (dump the proof keys into the DB after verifying that the proof indeed leads up to the root) but I do not yet understand how I should import the other account data into the DB. I could imagine that (since the hashed keys are increasing) we could backfill the DB with these values, but have not managed to figure this out. I also do not seem to find where this logic happens in Geth. I have found this; (https://github.com/ethereum/go-ethereum/blob/141cd425310b503c5678e674a8c3872cf46b7086/trie/proof.go#L477) but I do not yet understand fully what this does and especially not how I can retrieve the right node keys/values to dump in the DB to reconstruct the partial trie. A pointer or a hint to the right logic should work for me, thanks 🙂 <@&688090867927482525>

**holiman** 16:58
I added you to a snapsync QnA group where we've answered a lot of questions like this

**holiman** 16:59
In general, I'm not sure at what "level" I should answer that question. I'm not sure if it's a nitty-gritty detail answer you're seeking, or if it's more the general Big Idea that you have not yet grokked

**jochembrouwer** 17:00
I think I get somewhat the idea, but I also think I am missing something obvious

**holiman** 17:01
The Big Idea is that you obtain the leafs only, split up in N batches from M peers, over a longish period of time.  You use those to reconstruct the trie on _your_ side.

**jochembrouwer** 17:01
Yes, this is what I get; I do not see at this point how I reconstruct a partial trie when I get an answer on `GetAccountRange`

**holiman** 17:01
The end resuit is a mishmash of partial tries, where the lower key-space are fron 1000 blocks ago, and the upper key-space is only 100 blocks old (example numbers)

**jochembrouwer** 17:02
At this point I only want to sync on a stalled node (so it does not import new blocks)

**holiman** 17:03
>  I do not see at this point how I reconstruct a partial trie when I get an answer on GetAccountRange

We use an abstraction called 'stacktrie'. It is a datastructure which can be fed keys in ascending order, and it can incrementally build up a trie. Also, once it's "done" with a subtrie, it stores it to database.

**holiman** 17:03
So feed it a few items, then it will save a few leafs and a fullnode.

**holiman** 17:05
Since it always flushes to disk, it is capable of calculating the hash of arbitrary-size trie, and also creating all intermediary nodes.

**jochembrouwer** 17:08
Ohhhh wait a minute, I think I just have a gotcha. Thanks! 😄


### 2022-08-17

**robocopsgonemad** 23:14
Can I be added to this also? I am working on snap server support in Besu


### 2022-08-18

**holiman** 13:31
Will try to add you, will have to kick someone off - there's a 10 person limit


### 2022-08-25

**chris2_2_2** 01:03
Do any of the clients try to appeal more to commercial users like exchanges or dapps? Or does each try to appeal to all users equally.

**sky.cactus** 04:08
I believe Besu and Nethermind both target enterprise customers.

**chris2_2_2** 04:12
Any idea what they do different to appeal to enterprise customers?

Aka what is needed at scale for instance lots of txs a second?

**sky.cactus** 04:14
My guess is white glove service and support contracts.

**chris2_2_2** 04:15
Interesting. Good to see that some of the teams aren't just funded by donations.

**sky.cactus** 04:15
Nethermind has a plug-in system which makes it easy to extend for individual customer needs.

**chris2_2_2** 04:15
Definitely something I'm googling

**ajsutton** 04:36
As does besu.


### 2022-08-27

**sambacha** 06:38
There is also the cardinal evm from rpc provider rivet

**sambacha** 06:38
They have a plugin enabled go-Ethereum client

**sambacha** 06:39
FYI


### 2022-08-31

**jochembrouwer** 08:26
Hi, not sure if this is the right channel to ask. I have a very old PoC of beam sync of like 1.5 years ago, this runs on the `eth` protocol, but this is now deprecated in favour of `snap` sync (?). <@364458974906548225> / <@425615769280315392> would you say that beam sync is now deprecated / "dead" in favour of snap sync, or would it still make sense to create this to use `GetTrieNodes` by `devp2p/snap` protocol?

**jochembrouwer** 08:27
(We cannot use `GetNodeData`, `NodeData` anymore on `eth/67`)

**jason.carver** 22:09
Ah interesting. Yeah, I haven't been following it, since trinity is shelved and I'm focused on Portal clients.

**jason.carver** 22:12
Maybe "classic" Beam Sync (by starting to validate execution right away from the head of the chain) isn't helpful in a snap sync world, because I suspect it would take longer to get the content you need by using `GetTrieNodes`. It's probably long enough that you'd never catch up, and might as well wait for snap to finish.
But it would still be super useful to support the `eth_` endpoints before sync has finished (still takes at least several hours, last I heard), which you could support by using the same principle as Beam Sync (like an `eth_call` that pauses to get data as needed, whenever it's missing locally)


### 2022-09-01

**jochembrouwer** 04:36
Right, I completely agree that if you run snap sync besides beam sync then snap would finish earlier than beam sync. So I guess we could deprecate this sync mode.

The idea to enforce it on RPC endpoints is a good one though 😄 Correct me if I'm wrong, but this should have the same security than if you would run this on a fully snap-synced node, right?

**jason.carver** 04:41
Yeah, although kind of the point is that "finishing" beam sync isn't that important, because you're essentially getting the same guarantees as if you had fast/snap-synced right to the header tip at launch, and then done full block evaluation from there. The reason to finish it is to reduce latency between the network's view of the head of the chain and your local view, because you may fall a few blocks behind the tip as you download/execute. But I think a the tradeoffs of a (longer sync + immediate access to the RPC endpoints + some added latency from the chain tip) is a tradeoff that many would be willing to make.

**jason.carver** 04:41
Yup, you still are checking all the state against the state root, which is the same you are getting from snap sync. 🙂

**jochembrouwer** 04:44
Yes I agree with the latency part. What would you suggest here? I think a sole beam-sync implementation would not make much sense, but would a beam+snap sync implementation make sense? Or would you say: use snap for the syncing, but expose the beam sync part for the RPC endpoints such that people can query those on recent blocks?

**jochembrouwer** 04:45
The only part I don't really like about implementing beam sync to serve these eth requests is that we could get a problem that many clients spin up their client just to perform one call, and then shut it down again (so they are leeching the network?)

**jason.carver** 04:47
Yeah, I think a beam+snap sync is a "nice to have" because you actually get to the point of fully verifying execution faster, but most people are fine with the tradeoff of ignoring execution verification up to the sync target.
So I guess practically I would recommend just supporting it for the RPC endpoints to get to a "usable" client state much faster.

**jochembrouwer** 04:48
Well I think a cool thing of beam+snap is that, if we expose beam on the eth RPC, then the beam+snap can (for a large portion of blocks) actually serve these RQs as well, where if they would use snap sync, we have to get "lucky" to have all trie nodes? 🙂

**jason.carver** 04:49
Yeah, though I suppose if someone really just needs to find the balance of one account, then right now they have to fully sync to get that balance and then shut down. So that seems to be a much bigger cost to the network than to just grab the state at that particular account and then quit.
Plus hopefully if they really just need that lightweight of a use case, we will be able to guide them to something more like the Portal network 🙂

**jason.carver** 04:51
I think I follow: that because many RPC queries will probably be asking about state that has recently changed, beam+snap is more likely to have already requested the data that the RPC caller is looking for. Yeah 👍

**jochembrouwer** 04:53
Yep exactly. So most likely your beam sync will fall behind on execution, so you will not have the full trie nodes of all blocks, but if someone requests it at a recent block they have decent chance that we have it. And if not, query a few blocks back, maybe we have it there (if you dont care about the absolute latest state).

**jochembrouwer** 04:53
This sounds like a great idea to experiment with at some point 🙂 (But we first have to implement snap sync and then beam sync 😅 )

**jochembrouwer** 04:55
Hmm one thing I just realized: we can also just use web3 getProof. The only thing that doesnt have is PoW verification of the entire chain


### 2022-12-01

**jannik031153** 12:57
Is there documentation about how clients (in particular Geth, but curious about others as well) handle the tx pool? Like if a new transaction is received, how is it decided if it gets added to the pool or not, and if the pool is full which transaction is dropped in exchange?

**jannik031153** 12:59
also happy to dig through the code myself if anyone could point me to the right place to start at


### 2022-12-02

**jwasinger** 02:17
Geth txpool code is here: https://github.com/ethereum/go-ethereum/tree/master/core/txpool


### 2022-12-08

**ulerdogan** 09:42
I want to start reading Geth code to understand how something work, but couldn't figure how can I read such a big project with lots of folders and files.

What do you recommend to continue reading Geth?

**ralexstokes** 14:09
start w/ the `core` package


### 2022-12-09

**jgm** 20:24
Please could someone point me towards the current `go-ethereum` repo and branch for capella?  Need to take a look at the struct definition for withdrawals.  Thanks.


### 2022-12-10

**lightclient** 01:46
this should be the latest https://github.com/lightclient/go-ethereum/tree/withdrawals-timestamp

**lightclient** 01:47
withdrawals will be defined here: https://github.com/lightclient/go-ethereum/blob/withdrawals-timestamp/core/types/withdrawal.go


### 2023-01-03

**holgerd77** 08:41
It would really be a relief if we would have versioning for EIPs, for referencing the matching version for own implementations, talking about something, agreeing on a version for a testnet,... We (our team/generally) just had a lot of these cases lately.

I think this could be as simple as having an additional CHANGELOG section at the end of an EIP (e.g. https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1052.md), a new rule to always add a short changelog entry and a new version when an EIP is edited (so: for every/most EIP PRs) and then some agreements what version to target for the different EIP states (e.g. DRAFT -> REVIEW could be going from 0.1 -> 0.9 range, just an example) and some (rough) outline what version bump to do on what kind of change.

A bit more work on (EIP) PRs but I guess very much justified by the benefits and clarity which would come out of that.

THoughts? 🤔 Already discussed (likely)?


### 2023-02-06

**wschwab** 12:50
hey all

I'm trying to dig into the execution specs repo, and wanted to ask a couple of very beginner-level questions here, if someone has the time and is interested in answering

* let's say I wanted to build a client - how would I use the specs to know what/how to build?
    * I think another way of asking this is how can I read the spec, using the repo?
* how would I test the client using the specs? is that too language-dependent to answer?

just to be very clear from the beginning, I have an interest potentially recreating something like the execution specs for a different EVM chain

**sky.cactus** 13:42
You may have better luck over in <#856943705209569291>.  cc <@689161464829050960>

**samwilsn** 14:15
Hm, I guess the easiest would be to straight up port the Python into whatever language you want your client to be written in. You'd end up with a working, but poorly performing, client.

**samwilsn** 14:16
A slightly more useful way to do it would be to go through the EIPs for each fork, read 'em, and use EELS as a reference to figure out what the EIPs want you to implement.

**wschwab** 14:26
EELS?

**samwilsn** 14:26
ethereum execution layer specification 😛

**samwilsn** 14:26
the execution-specs repo


### 2023-02-10

**faraz3920** 02:53
hey i am looking to hack on rust EVM client (hello Reth).   Mostly want to experiment with a few consensus/p2p optimization.   Looking for a client that is modular where I work  below the EVM in a silo.    I don't want to take the COSMOS sdk route , just like that.  Any recommendations for rust ETH clients ?

**lightclient** 13:23
only other one is akula

**faraz3920** 16:43
yes I came across Lighthouse, Akula and Reth.                  Akula has been abandoned , Reth seems to be in active development (i.e. not production ready). So that leaves lighthouse - how is light house ?

**lightclient** 16:44
lighthouse doesn't have evm

**faraz3920** 16:46
Ah great, just need the consensus client. Hopefully some EVM implementation can be integrated.  Also what parts are missing in Reth, assuming its up to date with akula feature set.

**lightclient** 16:46
reth isn't a consensus client

**lightclient** 16:46
lighthouse is only available rust CL client

**faraz3920** 16:48
got it, So i'll need to pair (Reth/Akula) + Lighthouse ? What is the most widely Rust stack, if you know ?

**lightclient** 16:51
idk if akula ended up supporting the engine api? so there isn't really a full rust stack of clients yet - reth+lighthouse is on track to becoming that

**faraz3920** 17:04
thanks for the info. Where can i find more documentation on engine API (like ABCI) and other specs, hopefully video introductions and people to bug.

**lightclient** 17:04
ethereum/execution-apis


### 2023-03-04

**rjected** 23:24
Hi, I've been debugging some reth decoding errors and have been seeing some weird block body (`0x06`) responses. They all have trailing `c0` bytes:
```
06f88080f87dc0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0c0
```
annotated:
```
06 (message id)

f8 (list, length len = 1)
80 (payload length, 0x80 = 128 here)
80 (string, request id, 0x80 = 0 here)
f8 (list, with payload len f8 - f7 = 1)
7d (payload length of list, is 125)
c0 ([], first list item)
c0 ([], second list item)
...
c0 ([], 125th list item)
```
This doesn't look like a valid block body packet to me, but I've been seeing block body responses from multiple clients that contain these trailing `c0` fields. I also tried decoding into geth's `BlockBodiesPacket66`, which fails (I strip the `0x06` byte first). It doesn't seem valid to me. Are there any ideas on why we would be getting these responses from peers?


### 2023-03-05

**lightclient** 01:56
how many block bodies were requested? if 125 block bodies were request and they were all empty (no txs, no ommers) isn't that the response you'd expect?

**rjected** 03:25
I guess I was expecting an empty block body to be `c2c0c0` instead of `c0`

**rjected** 03:26
If an empty body is `c0` though, then the responses make sense

**rjected** 03:36
my only question then would be why the packet fails `BlockBodiesPacket66` decoding, there's probably something I'm missing though

**rjected** 03:40
did not have traces on for body request amount unfortunately


### 2023-03-24

**cortze** 12:25
Hey there, does anyone know if there is a production-ready crawler for the execution layer?

I came across `crawler.ethereum.org` and `ethereum/node-crawler` but it seems that it is no longer maintained (the result data seems wrong).

Any pointers to a newer tool? 
Thanks in advance


### 2023-03-28

**rjected** 16:32
the `devp2p` tool in geth is a crawler


### 2023-04-13

**sendmoodz** 23:55
wen pbss? do any other EL clients have online pruning? i am close to needing to prune again and i run on a 2tb ssd


### 2023-04-14

**sendmoodz** 00:07
nethermind has online pruning, but it's not continuous


### 2023-04-20

**sendmoodz** 04:50
besu has bonsai trees! gonna try it


### 2023-05-19

**emhane** 18:05
hi, execution r&d networking "open sesame!"



...could we please have an EL networking channel?


### 2023-07-23

**sogol_malek** 10:56
hi all! , i have a question plz, is there any implementation available for light client with  dynamic authenticated dictionary (DAD) ?


### 2023-07-29

**potuz** 05:49
You'd have better chances asking in <#595701319793377299>

**potuz** 05:50
Oh no nvm, that channel is only for consensus clients

**sogol_malek** 12:18
thanks <@755590043632140352> ! good idea! will try there 🙂


### 2023-08-07

**cortze** 09:01
Hey there, I've been checking the database of our crawler at MigaLabs, and I just found out a new "UserAgent" -> `PP/v0.1-e658200/x86_64-linux` 
Do you guys have any idea if there is a new project that we are not aware of?


### 2023-09-02

**mohasdev** 14:20
Hi <@211091239112671234> i sent you a DM if you can check quickly 🙂


### 2023-09-17

**potuz** 12:52
<@&688090867927482525> can't get confirmation that you guys are online in your discord, could you please take a look at this issue https://github.com/ethereum/go-ethereum/issues/28134#issuecomment-1722466572 ? This bug will prevent any block produced by prysm. Other clients disregard geth if they are using mev boost, but even builders using prysm wouldn't be able to produce blocks.

**.fjl** 13:18
We will check the issue


### 2023-10-19

**elliottdehn** 02:04
What is the take on Block-STM from Aptos? Could it be used to scale Ethereum?
TL;DR Transactions are optimistically executed in parallel and then retried according to a prespecified order if their write/read sets conflict.
https://arxiv.org/abs/2203.06871

**_shemnon** 14:43
Block-STM: Scaling Blockchain Execution ...


### 2023-10-24

**erayack** 15:09
Is Era1 kind of flat file format? https://github.com/ethereum/go-ethereum/pull/26621

**lightclient** 16:41
yeah it is type-value-length format

**erayack** 16:48
Are you familiar with Protobuf?

**lightclient** 16:49
yes
[attachment: 5ldgwv.png]


### 2023-10-31

**wasbannedthoo** 10:03
is ECDSA being replaced with eth 2.0 serenity. i don't see any details on it being quantum safe. i came here to find people who know what they are talking about. ECDSA is not quantum safe and they said awhile back it would be replaced with serenity

**wasbannedthoo** 10:03
new quantum computer came out and its making me research when and if eth will add quantum security.

**sky.cactus** 10:10
There is no ETH 2.0.  There was The Merge which happened a while ago (a year maybe?) but it did not move away from ECDSA.

**sky.cactus** 10:10
You'll likely get a better answer either on https://ethresear.ch or in <#800773302213279784>.

**sky.cactus** 10:11
Quantum resistant signature schemes is something that has been talked about a bit, but I am not aware of any concrete plans in the works today.


### 2023-11-03

**erayack** 13:14
What is the era file size, e.g., per block? <@449019668296892420> <@881905303011086387>

**arnetheduck** 16:12
https://mainnet.era.nimbus.team/ - one file per ~27 hours of blocks - keeps growing


### 2023-11-04

**joyvoister** 07:20
Good afternoon, I have a small Testnet running using ethpandaops' Genesis-generator and in the deposit contract section I filled in : 0x4242424242424242424242424242424242 but after the Blockchain runs the address becomes a regular address, not a contract for validator deposits. What needs to be fixed?


### 2023-12-07

**cowabunga31337** 07:07
Hello! I posted this one in <#595721451651465227>  but I thing here it's more suitable. Has anyone tried running a node on a SBC ? ( Which node client? Which SBC? How big the external SSD? Network Speed / Bandwidth ? ) Thanks in advance!


### 2023-12-31

**sayf0888** 17:42
hey everyone, I posted this on <#595721451651465227> , but mb it's more suitable here (??) _Does any1 know if there is any data analysis done for the smart contracts on the Eth blockchain ?? I'm mainly interested in the memory usage of the smart contracts_


### 2024-01-21

**zkelton.eth** 06:22
Thoughts on building an execution client using LEAN? Might be cool to be able to have both the implementation and the specification all written and proved in one language. Had this idea after watching a recent YouTube video on EELS


### 2024-01-24

**jordanmmck** 19:57
Do we have data on block propagation time through the network? Something like block propagation time for a block to reach 50% of nodes, 90% of nodes, 99% of nodes?

I'm making a YouTube video on scaling and would love to find this data. Apologies if this is the wrong place to ask!


### 2024-02-02

**deffrian** 14:37
Hi guys, I'm working on EIP-7002 implementation for Nethermind client. I have few questions.
1. As I understand it's planned to change spec to something similar to 4788.  With system transactions and get/set semantics. Am I right?
2. If I'm not wrong I heard that someone have the precompile bytecode. Get I get it for testing?
Thank you!

**lightclient** 14:46
i started the 7002 impl here https://github.com/lightclient/7002asm
it doesn't work yet, but most of the code is there

**lightclient** 14:46
i guess i should probably finish it now that people are starting to impl 😄

**deffrian** 14:51
Thanks😀


### 2024-02-15

**big_tech_sux** 15:55
<@360491619402776577> are you able to post your benchmark or any notes you have on tstore performance to the eip 7609 eth magicians thread? https://ethereum-magicians.org/t/eip-7609-reduce-transient-storage-pricing/18435 would be very helpful to have the benchmarks from geth!


### 2024-10-13

**pipermerriam** 00:04
`eth_call` being served entirely from the live data on portal network 

https://discord.com/channels/890617081744220180/1089234065816821860/1294744167456575599


### 2024-11-20

**sagara.x** 03:07
Hello gents,

Hope you managed to get some good rest after last week. Quick question: 

we’ve been working on a solution to prevent smart contract hacks and scams. I’d love to get feedback from execution client and EVM experts. 

Would this be the right place to ask?


### 2024-11-27

**n0price** 17:10
One question regarding signing the pre-exit and not submitting it.  It seems this is not possible to do if the validator is not active?
can you please confirm, and explain why is not possible to generate pre-exit of not yet active validators? thank you
 

```bash
teku voluntary-exit                                \
  --beacon-node-api-endpoint=http://127.0.0.1:5051 \
  --save-exits-path=.                              \
  --validator-keys=validator/keys/validator_1e9f2a.json:validator/passwords/validator_1e9f2a.txt
```

```bash
Loading configuration...
 - Loading network settings from http://11.255.111.23:5051/
Saving exits to folder ../exits, and not submitting to beacon-node.
Validator not found: 0xa7dbddfe8...eb4409d936516....
````

**jgm** 18:02
Validator exits use the validator index as part of the message.  If the validator is not yet on-chain it has no index, hence the message cannot be generated.


### 2024-11-28

**n0price** 07:39
Thanks, so if the val key is loaded on the client, the pre exit can be generated before funding the vals? 
In addition you can generate the pre exit without using the index according to the doc here by using the MNEMONIC and only the public key of the validator  https://github.com/eth-educators/ethstaker-guides/blob/main/voluntary-exit.md#required-details

**jgm** 09:52
No.  You cannot create a validator exit transaction before it has an on-chain index (mnemonic indices are totally different).

**n0price** 10:16
Ok and index is assigned when the validator key is funded or only when the concensus client loaded the key?

**jgm** 10:21
When the deposit is recognized on the beacon chain (the "pending" state at https://www.attestant.io/posts/understanding-the-validator-lifecycle/)

**n0price** 10:30
Thanks, now it's clear

**n0price** 10:48
One more thing the documentation that I shared gives the impression that you can just replace the index with the public key to generate the pre-signed exit offline.
[attachment: image.png]

**jgm** 10:49
It's from github; feel free to raise an issue or PR to address that (but it isn't anything to do with this discord so I doubt anyone here can do anything about it).


### 2025-01-02

**arnetheduck** 10:13
what's the best source for a comprehensive set of test vectors for https://docs.soliditylang.org/en/latest/abi-spec.html ? https://ethereum-tests.readthedocs.io/en/latest/test_sample/abi_tests.html is pretty thin


### 2025-01-22

**kolbyml** 16:12
👋

**mike.ferris** 16:16
👋

**advaitasaha** 16:50
Hi everyone 👋 
Nice to have this channel, I am working on portal integration in nimbus execution client

**pipermerriam** 16:59
If any teams want an icon associated with their role in this server, please DM me.

**milos88** 19:29
👋


### 2025-01-28

**pipermerriam** 17:29
I'm guessing it's from the ping extensions deployment yesterday, but there's a larger number of failures in our latest hive tests: https://discord.com/channels/890617081744220180/1154849948626595910

Client teams should take a look and see what parts (if any) are from their client.

**kolbyml** 20:36
There isn't any new failures. The only failures are due to Fluffy turning on validation which is what all the clients will do soon enough and the test cases will be updated

**kolbyml** 20:37
The bot returns anything that did fail, so the numbers look down at the surface level due to the deployment window, where some clients were updated some weren't during the period where teams merged their respective PR's


### 2025-01-29

**pipermerriam** 19:12
from the most recent conversation in https://discord.com/channels/890617081744220180/890617129425047583

I'm inclined to propose native discv5 connections and rendevous as two of the higher priority upgrades that we need to look at prioritizing.  It's pretty easy to keep putting them both off, but I'd like to consider prioritizing them soon.  2x packet upgrade is not trivial.  And we're right up against the point where onboarding actual users is viable and not having rendevous is likely to negatively impact network health.


### 2025-01-30

**advaitasaha** 20:41
Hey <@240180844130598912> 
Can you please add the contact info of someone who is maintaining the era2 and era1 endpoints 
https://github.com/eth-clients/history-endpoints


### 2025-01-31

**kolbyml** 03:59
Can do


### 2025-02-05

**dawid_sz** 13:54
Hi all. I'm working on some code in Zig (it wants to be a Portal client when it grows up 😉 ) but got stuck on signing ENRs. I'm using data from test vector from the spec and got verifying records to work. But when I try to sign a record with test vector private key, I get a different signature. I'd really appreciate help. The code is here: https://github.com/dszlachta/kaz/blob/feature/enr/lib/enr/record.zig#L219 (make test executes the tests)

**kolbyml** 14:21
Do you have a test if you calculate the correct rlp or not?

**grapebaba** 14:23
do you check the other impl https://github.com/gballet/zig-rlp

**dawid_sz** 14:57
I use the same `toRlp` function in `verify` and that works. I also have a general test if my encoder produces correct results: https://github.com/dszlachta/kaz/blob/feature/enr/lib/rlp/encode_test.zig -- do you think I should add another to strictly check record content (`[seq, k, v, ...]`) encoding?

**dawid_sz** 14:58
Thanks, I somehow missed this one. I was looking into Zabi, but it doesn't support lists


### 2025-02-06

**kolbyml** 15:10
How you checked out the rust implementation of Enr? <https://github.com/sigp/enr/blob/master/src/lib.rs>

**dawid_sz** 15:11
Checking it right now. I see that their use a random seed when signing, I’m not yet sure how to replicate it in Zig.

**dawid_sz** 15:13
`sign_v4` uses OsRng but I'm not sure what OsRng does by default: https://github.com/sigp/enr/blob/master/src/keys/k256_key.rs#L33

**kolbyml** 15:18
https://docs.rs/signature/2.2.0/signature/trait.RandomizedDigestSigner.html#tymethod.try_sign_digest_with_rng

**dawid_sz** 15:45
Okay, so OsRng is a CSPRNG. I can create one in Zig, but need seed and if I use `std.posix.getrandom` I get a different signature each time (expected I guess, but then not sure why Rust library uses OsRng...). 

Anyways, I checked RLP again and it's correct. It's `[seq, k, v, ...]` just as the spec say. I supply the same private key as found in the spec and generate KeyPair (Zig exposes Signer through KeyPair). The public key in the KeyPair is same as in record's `secp256k1` field. So, RLP and keys are correct. I cannot understand why I keep getting different signature...

**dawid_sz** 16:35
I'm using Zig standard library to sign it (and verify - this part works): `std.crypto.sign.ecdsa.Ecdsa(secp256k1, keccak256)` -- I don't see anything fancy in ENR spec so I think the standard library should be able to do the job


### 2025-02-07

**kolbyml** 01:43
Didn't you just say the signature would include randomness so you could have 2 valid signatures for the same Enr

**kolbyml** 01:45
So you getting a different signature doesn't necessarily imply your implementation is wrong no?

**dawid_sz** 04:51
I guess so. I know Nethermind also uses random number generator in the code, so maybe that’s the way to go

**b.hartnett** 07:49
ECDSA requires a unique random value for each signature so each signature generated should look different even on the same data if you call sign a second time. The random value should never be reused and should be kept secret. Usually its best for the crypto library to handle that part though. You should just be able to pass in the CSPRNG to the object or function call. Also you should usually use the same instance of the CSPRNG across the application

**sky.cactus** 08:14
The most common signing strategy is to use a deterministic nonce, usually derived from the message itself.  That way you can sign the same message twice and get the same signature out each time.  Makes it *much* easier to test at the least, and is convenient in a few obscure cases in actual usage.

**b.hartnett** 08:23
Yes true, the signature would be the same if the message is unchanged in that case. That scheme is described here FYI: https://www.rfc-editor.org/rfc/rfc6979

**dawid_sz** 16:09
Thanks so much. I think you both refer to what the RFC calls `k` (section 3.2). Zig standard library already handles that for me if I don't set my own `noise` parameter. In such a case, I constantly get the same signature, but it differs from the one listed in the ENR spec. I tried to encode the same ENR using `go-ethereum` and sign it with the same private key. Again, I get different signature (even different from the one from Zig), but it's the same one every time I run the code. So is it correct and the different signatures between implementations are something normal (i.e. caused by differences in how crypto algorithms are implemented, etc.)?

**dawid_sz** 16:16
I can verify the record using the signature generated by Zig, so I guess it's OK...

**pipermerriam** 18:50
Possibly try signing one using your code and recovering it using one of the other known working libraries to confirm?

**sky.cactus** 19:50
Shouldn't be if I remember correctly from when I implemented `secp256k1`.  There are test cases you can download that have private keys and messages and the output should match exactly.

**sky.cactus** 19:51
This isn't foolproof as one can create an implementation that leaks data (like nonce re-use) that can compromise the key, but all of the signatures it produces will be valid.


### 2025-02-08

**b.hartnett** 14:19
Using the deterministic scheme by passing in null as you have done in your code you should be able to produce exactly the same signature as in the test vectors. There is likely a mistake somewhere either in your code or in the library. Sometimes you might need to hash the data before signing if it doesn't hash internally (keccak256 in this case). Or perhaps the RLP encoding isn't correct. To determine if the ECDSA library is working correctly you could try signing something very basic using the deterministic scheme and comparing to another library that uses the same scheme. It is very possible to get different signatures from different implementations depending on how they are configured.

**b.hartnett** 14:31
Note that ENR signatures use a slightly different format than Ethereum transactions which use ECDSA recoverable signatures which are smaller. For example here is the Nim library we use for both types: https://github.com/status-im/nim-secp256k1/blob/62e16b4dff513f1eea7148a8cbba8a8c547b9546/secp256k1.nim#L498

**b.hartnett** 14:31
https://github.com/status-im/nim-secp256k1/blob/62e16b4dff513f1eea7148a8cbba8a8c547b9546/secp256k1.nim#L508


### 2025-02-11

**pipermerriam** 00:29
<@767574621229678622> link to that xor distance metric visualiser that you made???!

**nick.ghita** 22:23
https://scottypoi.github.io/xor/


### 2025-02-12

**dawid_sz** 12:51
Thanks. I see Nimbus uses `bitcoin-core/secp256k1` same as Nethermind (via C# wrapper), so I'll try it instead of Zig's standard library and see if I get the same signature

**dawid_sz** 13:58
Okay, using `bitcoin-core/secp256k1` (through Zig wrapper `zig-eth-secp256k1`) fixed the problem, I now get the same signature as the one listed in ENR test vector. Thank you so much <@902806914252021830>, <@301186049323958275>, <@364458974906548225>  and <@240180844130598912> for your help and suggestions

**scottypoi** 20:36
https://scottypoi.github.io/xor/


### 2025-02-26

**kolbyml** 22:00
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663350937157813> <@&1331663543870685234> 

Here is a PR which updates `portal_*Ping` to expose ping extensions to the user

This will be beneficial for 
- letting users utilize ping extensions
- testing that common ping extensions work through Hive

One of the primary goals of this PR was making it so we wouldn't need to specify new json-rpc endpoints for every new extension instead opting for a dynamic approach

[Update ping rpc with ping extension support  #369](<https://github.com/ethereum/portal-network-specs/pull/369>)

If people could take a look that would be cool


### 2025-02-27

**grapebaba** 07:07
<@240180844130598912> what's the json format for the response of trace_offer endpoint?

**kolbyml** 07:08
[attachment: image.png]

**grapebaba** 07:09
yes, what's the actual json for these cases?

**grapebaba** 07:11
i am a little confused offer endpoint should return a hex string, but i found trin using an `AcceptInfo` struct

**kolbyml** 07:15
`{"Success":"0x2b2e"}` and `"Declined"`

Here are 2 examples

**kolbyml** 07:17
[attachment: image.png]

**grapebaba** 07:18
got it.

**grapebaba** 07:18
what about offer endponit?

**grapebaba** 07:19
[attachment: WeChata23fe9816ee622829a5b77f97b1ca786.jpg]

**kolbyml** 07:20
The encoded content key bitlists are encoded the same yes between the 2 endpoints

**grapebaba** 07:22
if the raw hex string or a json like `{"content_keys":"0x2b2e"}`

**kolbyml** 07:23
for which one endpoint

**grapebaba** 07:24
for offer

**kolbyml** 07:27
Offer returns json like this {"contentKeys":"0x2b2e"}

**kolbyml** 07:27
would you prefer if I updated trace_offer to use camel case as well?

**grapebaba** 07:28
no, i just found we return not same with trin

**grapebaba** 07:28
for offer

**grapebaba** 07:30
the offerResult in the spec is a string

**kolbyml** 07:40
Interesting, I wonder why there isn't an issue with hive then. Maybe I dumped the json wrong or our RPC library is very permissive.


### 2025-02-28

**grapebaba** 04:05
<@240180844130598912> we have added traceoffer API

**kolbyml** 04:05
Cool!

**meldsun** 14:39
Are there any other clients integrating a portal history client with their corresponding EL in a way similar to the plugin approach used in Besu?

**kolbyml** 14:48
Nethermind I believe


### 2025-03-01

**pipermerriam** 16:46
Has anyone looked through Pectra to see if there's changes that we need to make?

**kolbyml** 19:04
For history network we need to do

[EIP-7702: Set EOA account code](<https://eips.ethereum.org/EIPS/eip-7702>) A new transaction type was added
[EIP-7685: General purpose execution layer requests](<https://eips.ethereum.org/EIPS/eip-7685>) here the block header is extended

For the beacon network we need to update some stuff, mostly types

[EIP-6110: Supply validator deposits on chain](<https://eips.ethereum.org/EIPS/eip-6110>)
[EIP-7251: Increase the MAX_EFFECTIVE_BALANCE](<https://eips.ethereum.org/EIPS/eip-7251>)
[EIP-7549: Move committee index outside Attestation](<https://eips.ethereum.org/EIPS/eip-7549>)

We don't need to implement anything for this one, but thought it would be interesting to share [EIP-2935: Serve historical block hashes from state](<https://eips.ethereum.org/EIPS/eip-2935>)

Then there are a few relevant things for Trin Execution, but that is a little off topic here


### 2025-03-07

**rafa3ls** 02:11
I am having an issue, the client does not connect with any peer after several minutes ("RPC timeout" msg on shisui), sometimes it connects hence it is an intermittent issue,  but lately, I am not been able to connect. Tested already with several flags upnp, stun, extip and I am having the same issue with trin and shisui, I strongly believe that this is a transversal NAT problem, this is my network:

**rafa3ls** 02:12
```me --> router1 --> router2 --> ISP```

**rafa3ls** 02:12
I can connect straight to router 2 but I only have access to the router1 setup, and I guess router2 does not have upnp. I tried already to route my phone's 4g connection with all flags upnp (no idea if my android has upnp), stun, extip, still does not work.

**rafa3ls** 02:12
I am not an expert, but as of my knowledge transversal nat has no solution, TURN sounds like men in the middle, not sure if it is safe...

**rafa3ls** 02:16
Does anyone know of a solution?

**grapebaba** 05:09
<@835295560172568636> glad to see you back, the nat update will print a log in trace level, do you see any glue there.

**rafa3ls** 12:00
Thanks, glad to see you too, I am using nat stun and yes I see a glue. Shisui is sending/receiving `TALKREQ/TALKRESP/FINDNODE/NODE` in diskv5 and `PING/PONG/FINDNODE/NODE` in history, buckets seems to be filled. The weird is that there is no `FINDCONTENT`, and it should since I have no data. I will investigate why it is not doing lookup.

**rafa3ls** 13:30
`RPC` endpoints are working and I can retrieve content in history, it is when I see `FINDCONTENT`, I am not sure if it should lookup for content automatically. I tested run two nodes locally (diferent ports), get some content with the first one and `OFFER` to the second and, got error `"RPC timeout"`, the secnd node did not receive any `OFFER`. Everything seems fine with portal and Shisui, still believe it is a nat transversal issue.


### 2025-03-08

**pipermerriam** 07:09
Up until now, most of our clients are being run from data centers. NAT traversal both via upnp and in-protocol hole punching are both priority items for this year as we transition into on-boarding users. I would encourage opening an issue in the relevant client repository... and for clients.. I would encourage you to document whether your client has upnp support.

**rafa3ls** 14:28
Shisui have upnp and it sould be the best and quickest solution, unlucky in my network the router2, that gives me access to the internet, do not support or is misconfigured upnp (I can not fix it). I'll try VPN as workaround, it is suitable for my case.


### 2025-03-11

**grapebaba** 16:31
<@510413979080720385> <@240180844130598912> <@439193900096290816> for the whoareyou issue, we have further discussion and Felix made a PR in geth which should be works. No changes needed in nim and rust client i thought. We will test it.


### 2025-03-13

**kolbyml** 15:04
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663543870685234> <@&1331663350937157813> 

[Add detailed offer decline codes #370](<https://github.com/ethereum/portal-network-specs/pull/370>)

Here is a PR for the change brought up during the Portal Summit, for making it so clients are able to give a reason for why they are declining a piece of content.


### 2025-03-14

**pipermerriam** 15:59
Looking for initial and only high level feedback on this before I turn it into a pull request to the specifications themselves.  Formalizing how we perform upgrades to the wire protocol.

https://github.com/ethereum/portal-network-specs/issues/371


### 2025-03-18

**kolbyml** 16:53
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663543870685234> <@&1331663350937157813> 

Here is a issue looking to discuss  how we  should ship [Deploy accept codes #375
](<https://github.com/ethereum/portal-network-specs/issues/375>). This is a somewhat weird time as [Protocol versioning and upgrading. #371](<https://github.com/ethereum/portal-network-specs/issues/371>) hasn't been formalized yet, which would make it so clients could deploy `Deploy accept codes` in an async manner.

So we have 2 options
- 1) deploy the breaking change across clients around the same timeframe
- 2) push <@364458974906548225> to finish formalizing [Protocol versioning and upgrading. #371](<https://github.com/ethereum/portal-network-specs/issues/371>) so clients can ship `Deploy accept codes` on their own time.

I am not picky, it would be nice to do 1) since 2) isn't formalized yet which would be a blocker of 2). 2) is a little complex to implement as well, but that isn't the biggest concern. I would appreciate feedback on the issue, then we can make a more defined push from there on how we should continue. It looks like 2) may take some time to finalize, 1) is pretty minimal to do so maybe 1) is the play, then for future breaking changes we can exclusively use 2) once it is formalized and mature, unless their is a reasonable timeframe for when 2) would be formalized into the specification, waiting e.x. a month for as small of a change as `accept codes` feels a little much. I would be fine waiting like a week for 2) to formalize, but I am not sure that is possible based off how long it as taken to formalize other changes in the past.

**scottypoi** 18:15
Unless we have other breaking changes lined up for the near future, I suggest implementing **Protocol versioning and upgrading**, and then testing it by using `accept codes` as the first version upgrade.


### 2025-03-19

**pipermerriam** 15:20
For your consideration: https://github.com/ethereum/portal-network-specs/pull/379  (protocol versioning)


### 2025-03-25

**deme1744** 15:25
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663543870685234> <@&1331663350937157813> 
Here is the PR for the spec change that I brought up in the implementers call on monday: https://github.com/ethereum/portal-network-specs/pull/383


### 2025-03-29

**fearlessfe** 02:23
some quesentions about protocol version.
now version 1 has two break changes

Add detailed offer decline codes.
Add a varint size prefix to the content item send over uTP.

if there are two nodes: Node A `pv:[0]` and  Node B `pv:[1]`, 
what happens when nodeA send a offer to NodeB? return a specific error?
How many versions do you plan to be compatible with?

**pipermerriam** 04:36
I'm general, two clients with no version overlap should avoid each other. 

Compatibility in clients should generally be a rolling window of the most recent version or two versions. It'll likely be a thing that we monitor until we see adequate adoption and saturation of the new version and then client teams can remove the old one.

**pipermerriam** 14:46
As for the specific question, what a node should do when a message arrives from a node that it has no mutually compatability with... anyone have a strong opinion on this? I'm inclined to say that the optimistic approach of responding with whatever the latest version of the protocol that you locally support seems like a reasonable strategy... but i can also see a case for ignoring the message.

**pipermerriam** 14:46
Nodes will need to be resilient to malformed messages either way.

**acolytec3** 17:13
Our initial approach is to blacklist any node we don't have a shared version with. This will mean we decline any messages from said nodes.


### 2025-03-30

**tot.macher** 22:44
is there a status call for portal devs?

**kolbyml** 23:33
If you add this calender, there is a portal implementation call every Monday https://calendar.google.com/calendar/u/1?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

**kolbyml** 23:33
The link is posted in <#1331655016993394770>


### 2025-03-31

**kolbyml** 02:16
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663543870685234> <@&1331663350937157813> 

Recently it was found that there were a few wrong assumptions made in our `Ephemeral Header` specification. I made a PR on the specs repo which resolve the problems found [Update Ephemeral Header specification to account for wrong assumptions #387](<https://github.com/ethereum/portal-network-specs/pull/387>).

All client Teams should review this PR to be aware how our `Ephemeral Header` specification is changing. A basic TLDR is we will now be using bridges instead of sideloading EL Headers from the `Beacon Network`. A concise description for the issues/reasons behind this change can be found in the PR. A lot more context can be found in <#1331654847648497726>, that discussion is quite long though 😁.


### 2025-04-02

**kolbyml** 21:46
Hmm saying that the other node should only send us a message if they know we have a mutually supported version. It seems like we should ignore it and give the node a bad reputation.

**pipermerriam** 21:48
I'm fine with this approach


### 2025-04-03

**jason.carver** 18:22
Do any clients have immediate plans to drop the client (`c`) key from their ENR? There are some parts of glados that still depend on it, and probably will for at least a few more weeks.
If anyone is really excited to drop it, we can try to increase the priority, but it would be nice to have some buffer time to take care of a couple other things first.


### 2025-04-04

**grapebaba** 00:31
We don't know it, any issue/Pr discussed this?

**jason.carver** 05:32
I don't know of any dedicated issue covering this. I think it's implied by the client info being sent over the Ping Extensions, that it won't be necessary to send via the ENR anymore. But I don't know of any spec that's explicitly encouraging that anyone drop the `c` field.

**kolbyml** 05:38
The `c` field isn't specified, the `c` for all clients but trin only normally contains the clients name or some one letter char

**grapebaba** 06:41
ok

**grapebaba** 16:08
https://github.com/ChainSafe/zig-discv5 a zig discv5 is under development


### 2025-04-07

**kolbyml** 16:32
<@510413979080720385> can you take another look at this [Update Ephemeral Header specification to account for wrong assumptions #387](<https://github.com/ethereum/portal-network-specs/pull/387>) this week

Milos is gonna give it a look tomorrow? Anyways I want to finish this so we can unblock teams implementing ephemeral history


### 2025-04-08

**grapebaba** 05:31
https://github.com/ethereum/portal-network-specs/issues/130 what is the status for this, and i thought we may could add multi compress algo support such as Brotli

**kolbyml** 08:23
Doesn't Brotli have high CPU overhead compared to snappy?

**grapebaba** 10:32
I didn't do benchmark, but see it is also adopted by some project


### 2025-04-09

**anacrolix** 13:30
Brotli is good when you don't want to build a dictionary, and are generating objects that will be read many times. Zstd is better overall. 

Snappy is good when compression speed is more important than everything else. LZ4 absolutely destroys it on every other benchmark.

**rafa3ls** 17:05
Did the Bootstrap Nodes already implemented protocol versioning support? The enr should change and although is still possible to reach with IP, I am afraid that this may turn these nodes unreachable, I am not sure. It may demand coordination.

**pipermerriam** 17:06
It seems like bootnodes should be capable of updating without changing node-id/ip/port .. The hard coded ENR records may end up outdated but they should still be usable to bootstrap into the network...  unless there's something I'm missing.

**rafa3ls** 17:11
Yes, I think so, they can be usable. Bootnodes updated would confirm this.


### 2025-04-15

**grapebaba** 03:43
Is Ephemeral Header the next highest priority spec that needs to be implemented?

**kolbyml** 07:25
what are you comparing it to?

**kolbyml** 07:26
Getting the History Network 100% is currently the highest priority. So supporting genesis -> HEAD. HEAD would be Ephemeral Headers so yes

**kolbyml** 07:31
<@&1331662799000043681>  <@&1331663350937157813> <@&1331663543870685234> <@&1331663186088431788> 

The update to the Ephemeral Header's spec will likely be done and merged by Wednesday or Thursday. I believe <@510413979080720385> is out of concerns? and should be approving it soon.

If other teams want to 👍 the PR, or raise final concerns consider this a heads up. If there are any concerns brought up we will go from there and work to resolve them. But assuming no further concerns are brought up I would be looking to merge the PR on Wednesday or Thursday so maybe like 30-40 hours? As I don't think there is anything else blocking the PR, or nothing has been brought up except fairly minor things at this stage.

Here is the PR <https://github.com/ethereum/portal-network-specs/pull/387>


### 2025-04-23

**rafa3ls** 20:26
I am not too familiarized with the docs so, what is the values of n? Where it is defined? Is it possible that n=k?
[attachment: image.png]

**rafa3ls** 20:28
A mid ground would be restrict `n < (k*numBuckets)/2`, It would be not worldwide gossip and keeps specs as it is, only changes a constant. Also doing gossip in edge cases.

**rafa3ls** 20:43
oh just read that `n` is `interested`, I think it should be more clear, but the suggestion of limit `n<some value` still valid

**kolbyml** 22:11
Clients are free to choose their n and k. Currently Trin uses k is all the nodes interested in the content in our routing table, n = 8. Where 4 of n are ``1. Closest `NUM_CLOSEST_NODES` ENRs are selected`` and 4 of n are ``2. Random `NUM_FARTHER_NODES` ENRs are selected from the rest``

**rafa3ls** 22:29
thank you!


### 2025-04-26

**txtiger** 11:29
Could I please get some feedback from the execution teams regarding the potential implementation challenges of this proposed EIP: https://github.com/ethereum/EIPs/pull/9633?


### 2025-04-29

**kolbyml** 00:48
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663350937157813> <@&1331663543870685234> 
Here is an issue for [History Network Fully Operational Meta Tracking Issue #398](<https://github.com/ethereum/portal-network-specs/issues/398>)

All teams should read the issue, there is a call to action for teams to share `checklists` on tasks to complete in order to signal what they have left to work on or if they are ready for a fully live History Network


### 2025-05-05

**deme1744** 16:04
This is the little repo that I mentioned in the call which fluffy currently uses to put mainnet specific data into our binary: https://github.com/status-im/portal-mainnet/tree/master/config


### 2025-05-20

**milos88** 17:05
As a follow to yesterday's discussion, I created:
- PR https://github.com/ethereum/portal-network-specs/issues/405 - specifies that random gossip be used for ephemeral content
  - I moved already existing specification of random gossip
- Issue https://github.com/ethereum/portal-network-specs/issues/404 - highlighted some issues with the current random gossip spec and proposed alternatives

It would be great if people could look at those, provide their opinion, propose alternatives, etc


### 2025-05-22

**b.hartnett** 07:57
I'd like to get some feedback on this PR from anyone interested. Basically its about adding additional (optional) metadata to the portal_*PutContent endpoint response: https://github.com/ethereum/portal-network-specs/pull/406

**milos88** 20:17
When peer sends us FindContent for beacon content or ephemeral headers and we don't have it, what should we return?
I assume we still use `Content` type that is a union, but which variant:
- `content`, but content is empty byte array
- `enrs`, but do we send empty list of peers, or do we send some peers (and are they selected randomly or how)

I'm aware that answer might be different for different content types that I listed above, so elaborate if needed

**acolytec3** 20:24
`If the node does not hold the requested content, and the node does not know of any nodes with eligible ENR values, then the node MUST return enrs as an empty list.`  I think this sentence from the wire spec applies

**acolytec3** 20:25
under https://github.com/ethereum/portal-network-specs/blob/master/portal-wire-protocol.md#content-0x05

**milos88** 20:27
I was confused by following sentence (multiple of them) in [beacon spec](https://github.com/ethereum/portal-network-specs/blob/master/beacon-chain/beacon-network.md):
_When responding to FindContent requests, nodes SHOULD respond with latest LightClientFinalityUpdate that they have. If then can't provide the requested or newer object, they MUST NOT reply with any content._ 

I wasn't sure if that means to return empty "content" or not.

**milos88** 20:30
And especially following for the [ephemeral history](https://github.com/ethereum/portal-network-specs/blob/master/history/history-network.md#ephemeral-headers-by-findcontent):

- _This content type MUST only be used for FindContent requests_
- _The list MAY be empty which signals that the responding node was unable to fulfill the reques_

**milos88** 20:31
this one strongly implies that we should return content that is empty, doesn't it?

**milos88** 20:34
And I don't think this specific sentence answers my question. Because in my question, node nodes some ENRs and it can return them. But question is should it (because every peer should techincally store this content, so it's questionable how much value there is) and if it should, which ones (selected randomly or somehow else)

**jason.carver** 20:38
Agree that the second point could be intepreted as contradicting the general wire protocol spec, and should be clarified in the ephemeral history section (probably by saying "**an empty list of ENRs** signals that ..."). Then the wire spec could be expanded to say "does not know of any nodes with eligible ENR values, **or *all* ENRs are eligible**, then the node MUST return enrs as an empty list"

**acolytec3** 21:02
i was going to say that I interpreted the spec to say this last thing, that since we don't have a concept of distance for these, **NO** ENRs are eligible


### 2025-05-23

**deme1744** 14:28
I agree that this is rather ambiguously specified and should be clarified in the specifications. But I agree with interpretation of <@403636673914863626>. 
Empty content should not be send as this will typically be seen as erroneous data being send by the peer (at least that how it works for ~~fluffy~~ nimbus).


### 2025-06-02

**chanderprakash20** 15:53
<@642887713246150666> we have today portal network meeting  it showing in my calender ?

**grapebaba** 15:54
https://discord.com/channels/595666850260713488/1331655016993394770/1379078654386245633


### 2025-07-25

**deme1744** 15:08
Nimbus now has the new version of the history network implemented (https://github.com/ethereum/portal-network-specs/blob/dd7b7cbae96a1c54546263d8484f1aa01c5035b9/history/history-network.md). 
However not yet the recently merged PR: https://github.com/ethereum/portal-network-specs/pull/408

The network is also not yet default activated on our `nimbus_portal_client` nor on our fleet as we still need to adjust the integration with our Nimbus EL (this was done for the legacy history network, but now needs adjustment).
This will be the next step, at which point I will also take down & reset current nodes of our fleet (that run the history legacy network). I won't be able to work on this for a few weeks however so it will still take some time before this step is done.

I'm curious to hear how other teams are moving. <@822475622956662814> <@466705218588114954> <@194432762315407360> Is there any progress / work done on this?

**deme1744** 15:11
Tagging also <@1209865038752383070>  for samba client.

**grapebaba** 15:15
I haven't started this work yet. A little busy on zig-libp2p QUIC implementation. will check it next month.


### 2025-07-26

**milos88** 08:18
I'm working on updating Glados to support new network spec, clean up UI, technical debt cleanup...
<@510413979080720385> We should coordinate shutting down/restarting existing network (I will do it for trin nodes)


### 2025-08-06

**milos88** 08:26
I (mostly) finished my work on Glados. I deleted old instance (and db) and deployed new one, which you can find on old link: https://glados.ethdevops.io/
Few key points:
- Still running on the old history subnetwork. Once we have some nodes running on the new network, I will shut it down and restart it
    - For this, I will need some (preferable standalone) client that implements new history subnetwork (that Glados will use)
- Glados now only uses [client info from ping message](https://github.com/ethereum/portal-network-specs/blob/master/ping-extensions/extensions/type-0.md) (meaning, the "c" field of the ENR is no longer used)
    - That's why you will see many "Unknown" nodes that are actually nimbus
- Glados doesn't exactly care what protocol version is being used, but it depends on the client that it runs with

**milos88** 08:30
<@510413979080720385> do you know when you want to reset your fleet? I will shut down history-heavy trin nodes around the same time as well (I will shut down nodes that don't contribute to history network in the next couple of days)


### 2026-07-20

**nixo.eth** 22:08
this channel hasn't been used in ~11 months. if no one has any objections, will archive in ~48 hours


### 2026-10-08

**nixo.eth** 15:45
this channel hasn't been used in ~16 months. if no one has any objections, will archive in ~48 hours

