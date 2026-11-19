# #history-expiry

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2022-03-15

**timbeiko** 17:52
<@!539495253418180618> <@!804047680195395675>

**ralexstokes** 17:59
thanks <@!552133098075193354> !

**ralexstokes** 18:00
the purpose of this channel is to talk about r&d efforts related to **history expiry**

**ralexstokes** 18:00
the founding document is EIP-4444

**ralexstokes** 18:00
<@!804047680195395675> has been working on some prototypes to demonstrate some of the ideas around the EIP

**ralexstokes** 18:01
<@!543900561460822016> and <@!862973562243252234> are co-authors on the EIP


### 2022-03-21

**poojaranjan** 14:09
⚡️PEEPanEIP-4444: Bound Historical Data in Execution Clients with Alex Stokes ⚡️
https://youtu.be/SfDC_qUZaos


### 2022-05-23

**qizhou** 21:01
Very nice video of introducing EIP-4444.  One quick question - instead of removing all historical header/body/receipts, why not keep the headers so that a node can (lightly) verify the canonical chain from genesis without weak subjectivity?

**pietjepuk** 21:21
How would keeping the headers around help with that?

**qizhou** 21:23
E.g., with headers, the node can verify TD from genesis to latest

**pietjepuk** 21:24
latest what? As soon as we move to PoS, there's no way around weak subjectivity. Someone might broadcast a perfectly valid-looking chain (with valid headers) that most of the network is not actually on.

**qizhou** 21:25
Understand the Merge will be different, but in the Merge case, should we also need to sync all headers of beacon chain?

**qizhou** 21:25
If someone broadcast a perfectly valid-looking chain, does that mean the BFT assumption is broken?

**pietjepuk** 21:27
Not sure what you mean by that, but you might want to read up on weak subjectivity and how there's not really any way around it (with headers or whatever). It's also not really related to <#953349957400821860> , so maybe a different channel makes more sense.

**qizhou** 21:28
https://blog.ethereum.org/2014/11/25/proof-stake-learned-love-weak-subjectivity/

**qizhou** 21:29
[attachment: unknown.png]

**pietjepuk** 21:34
See also https://notes.ethereum.org/@adiasg/weak-subjectvity-eth2

(on the note of not being related to EIP-4444, I guess it _is_ somewhat related if we talk about the length of the weak subjectivity period vs. the oldest history we keep around)

**qizhou** 21:34
Cool.  Thanks.  Will take a look.

**pietjepuk** 21:35
Not sure how accurate those estimates still are, there were some changes to leakage (quadratic on individual level) in Altair. Order of magnitude should be about the same though (not day, not years, but months).

Or maybe the lower bound is not related to that leakage at all, it's been a while. It only seems to reference the churn rate.


### 2022-05-30

**sky.cactus** 00:46
<@&595685821026271242> https://discord.com/channels/595666850260713488/953349957400821860/980546961897836564 spammed across many channels.  Appears to just be self promotion.  User just joined to spam as well.


### 2022-06-22

**henridf** 09:33
👋 Just wanted to give an update on EIP-4444 dev work I've been doing. There's a repo at https://github.com/henridf/eip44s-proto that has the spec of an SSZ encoding for headers/blocks/receipts, and a tool implementing the spec and that is intended as wip of the tool we'd use for EIP-4444.

Any feedback and 👀  are welcome; I'd especially be interested in any feedback on the SSZ spec that's at https://github.com/henridf/eip44s-proto/issues/1


### 2022-06-27

**qizhou** 23:32
One simple question: Why do we need to encode/decode the EL data to SSZ or just reuse RLP as already used in ancient store?


### 2022-06-28

**.vbuterin** 10:25
RLP really sucks

**.vbuterin** 10:25
In a lot of important ways

**.vbuterin** 10:25
And we're trying to get rid of it over time

**lightclient** 10:41
Also, it gives us a cool property that proofs to a certain block are size log(N) rather than N if you have a trusted SSZ root of an ArchiveHeader (which could just be baked into EL/CL for all blocks prior to the merge as that set will never change)

**qizhou** 18:43
I guess we could use a merkle tree (or accumulator) of block headers to achieve that?

**lightclient** 18:44
yeah that is how it is done with the ssz, it is a merkle root


### 2022-08-12

**trent_vanepps** 16:55
some public comments from NFT artists if anyone close to 44s wants to jump in

https://twitter.com/ReginaHarsanyi/status/1558090443996397570?s=20&t=atA_TD8EIfO0E1pr5qSCsg

**sky.cactus** 18:41
Already did, but Twitter isn't great for going too deep on the subject.


### 2022-09-11

**controlcthenv** 22:39
Where is EIP-4444 right now? Is there any chance this makes it in the post merge HF?

**controlcthenv** 22:39
Would be very nice relief given the new storage requirements of running a CL node


### 2022-09-12

**henridf** 09:40
I wouldn't expect that EIP-4444 makes it into the post-merge HF. I think we'll want to have some amount of time of having the underlying infrastructure (import/export of block history, storage of history in multiple locations) available and in use before turning it on.


### 2022-09-13

**sky.cactus** 10:06
You aren't alone in wanting this, but I'm not sure if any of the current EIP-4444 champions are planning on pushing hard for it getting included.  Also, it depends on changes being made to the consensus layer (particularly deposit receipts).


### 2022-11-17

**toff9** 21:12
Pretty desperate for this I’ll be honest


### 2023-04-06

**pipermerriam** 15:01
This history component of the portal network is starting to be real:  http://glados.ethportal.net/content/

We've got the HEAD of the chain content being consistently pushed into the network, and we're moving towards backfilling the deep history.  I expect less than 1-2 months for us to have the full history available.


### 2023-05-05

**pipermerriam** 18:26
If there are any execution clients that want to start experimenting with getting historical block data from the portal network, please feel free to reach out.


### 2023-05-23

**suburbandad_** 22:46
what do you have in mind for EL's experimenting with historical block data?  Are you thinking about execution clients relying on portal network for historical queries?  and/or using portal network to sync the chain?

**pipermerriam** 23:14
Initially, I think fetching historical blocks that have been pruned.

We would be very happy to collaborate on sync as well but current structure doesn't implement any kind of bulk retrieval so not very conducive to supporting sync given the large number of queries, but also doesn't rule out using it for sync

**pipermerriam** 23:15
But really, I'd like to know how you'd like to use it, what you're ideal use case would look like

**pipermerriam** 23:16
We have the data and can expose it in different ways


### 2023-05-24

**draganrakita** 08:32
Is there some doc (or something) that explains what are context, audits, what does it mean for audit to pass/fail? There are a lot of new terms used.

**suburbandad_** 16:57
we are in the design phase of a different sync strategy for besu, with a goal of being ready for CL queries as quickly as possible.  

In our current post-merge sync strategy, the chain sync is the slowest.  One of the strategies we are looking at for being online and available quickly is to prioritize the worldstate download, and sync the chain backwards in the background.  

During this async chain back-filling, it might be beneficial to use to use portal network to service RPC queries for chain history we do not yet have.  Rather than just returning empty response, we could temporarily forward queries to and proxy responses from portal.

You mentioned portal doesn't implement a bulk query api, but did as for the ideal use case ;).   Ideally, we could use portal network to allow us to respond to CL queries for deposit logs during this backfilling sync period.  

This might be made moot by EIP-4881, but in the interim, having chain data back to the genesis of the deposit contract is the primary need for chain data for an EL/CL validating pair.


### 2023-05-25

**perama** 09:17
https://github.com/ethereum/glados/blob/master/DATABASES.md#terminology

Here are some terms used in glados, which is software that evaluates what portal data is present and what should be present. It evaluates using different strategies, such as latest (chain tip) data, random data, old data. An audit passes if the expected data is retrievable from the network


### 2023-11-20

**kolbyml** 22:39
<https://github.com/ethereum/pm/issues/883>
In this breakout room it was discussed that to have 4’4s strong alternative history access providers would need to be available to be able to do 4’4s. Contingent on that formats for storing historical data and validation of canonical-ness for pre-merge data was stated as being stable where post-merge wasn’t. So the idea was stated that if the Portal Network’s history network was in production and work done for using BitTorrent which uses ERA files was done. We could do pre-merge 4’4s (I assume on testnet) within a rough ballpark of a year. Leaving post-merge 4’4s for later. So doing 4'4s in 2 stages.

This was a middle ground reached by representatives of Geth and Nethermind respectively.

**kolbyml** 22:47
In the upcoming months and weeks we (EF Portal) plan to hold meetings with all the EL teams regarding their plans for 4’4s and whether the Portal Network is a good match for their proposed use cases, along with also talking about future data we will provide within roughly 1-3 years (my words) which includes beacon light client data, and access to full archival state. We already held a few of these meetings during Devconnect and they were found to be very mutually beneficial.


### 2023-11-28

**lightclient** 13:51
the main thing we need is confidence that data will continue to be retrievable. if portal provides it, then good

**lightclient** 13:52
i don't expect us integrate portal into our client - e.g. in case the user makes an rpc request for something that has expired, we go fetch it on portal

**kolbyml** 15:00
So Geth wouldn’t integrate a Client into their client, but users could optionally run a Portal Client which could be configured as a fallback for certain RPC requests?

**lightclient** 15:09
I'm just speaking from my own POV, maybe others on the team see it differently. I'm not sure what it would mean for a portal client to be a fallback, but it isn't logic I would want to be in geth. To me it makes far more sense for users who want a light client to just run a portal client which provides the RPCs

**kolbyml** 15:40
Nothing wrong with that


### 2023-12-07

**ak4222** 12:34
Hi <@543900561460822016> I was looking at the  Pr https://github.com/ethereum/go-ethereum/pull/26621  and it mentions checksums for each file. However to my understanding the snappy framing format is not deterministic, so this would be an issue cross client implementations.

**ak4222** 12:38
Is the intention just to provide an integrity check of the file, or is my understanding of snappy framing incorrect?

**lightclient** 13:47
interesting, i was not aware of this

**lightclient** 18:30
hm how does this work on p2p then? that is also snappy compressed yet we are able to interoperate across all clients?


### 2023-12-08

**_shemnon** 00:41
P2P don't hash over the compressed form.  It's uncompressed before it's decoded.

**lightclient** 16:39
true but does that mean that the go snappy lib will happily decompress the java libs form (if hypothetically, it doesnt match its own)?

**_shemnon** 16:40
Yes.  It has a non-deterministic encoding but a deterministic decoding.

**_shemnon** 16:42
Even if the algorithms produced the same encoding, if an alternate but legal encoding exists  (even if less-efficient) it shouldn't be hashed over.

**lightclient** 16:45
got it, thanks

**lightclient** 16:45
i guess we'll have to hash the decompressed value

**_shemnon** 17:02
These sorts of malleability attacks caused (still cause?) problems in bitcoin.


### 2023-12-10

**ak4222** 22:51
<@543900561460822016> makes sense. Are you planning to have a pregenerated list of accumulators and checksums for fast verification in Geth?


### 2023-12-11

**ak4222** 11:49
<@543900561460822016> we are currently looking into other compression methods for era1, that would allow a standard checksum to work

**ak4222** 11:53
Are you aware of any compression algos with a spec that will work for normal checksumming?

**lightclient** 15:05
<@348892132247076864> there is a pregenerated acculator (shared with portal) and pregenerated checksums for fast verification: https://github.com/ethereum/go-ethereum/pull/26621#verification


### 2024-01-08

**ak4222** 22:13
<@543900561460822016>do you know why using framed snappy for pre-merge data was selected?

**ak4222** 22:17
I mean the execution p2p network does not use framed snappy, and i don't think there is ever a reason for pre-merge data to be served on the CL side

**ak4222** 22:25
I also  dont think there is any specification for compression used in portal network yet, so could it make sense to use "normal" snappy, which should be able to be checksummed across implementations, as long as you use the same version of snappy

**lightclient** 22:43
the nimbus era spec uses framed snappy so it seemed correct to use the same compression: https://github.com/status-im/nimbus-eth2/blob/613f4a9a50c9c4bd8568844eaffb3ac15d067e56/docs/e2store.md#why-snappy-sz-framed-compression

**ak4222** 22:44
but do you think it could make sense to use "normal" snappy instead?

**lightclient** 22:52
does framed snappy and unframed snappy not both have the issue of having implementation differences?

**ak4222** 22:54
unframed snappy would not be deterministic across versions, but should be deterministic across implementations

**lightclient** 22:56
and framed is not deterministic ?

**lightclient** 22:56
is this information listed on the project somewhere? just curious

**ak4222** 22:57
framed allows implementations freedom, eg. whether to compress a block of data or not

**lightclient** 22:59
i see

**ak4222** 22:59
https://github.com/google/snappy/blob/main/framing_format.txt

**lightclient** 23:01
ultimately i don't think era1 should deviate from the era format and afaik, <@449019668296892420> would like to keep using framed snappy as it gives guarantees on the max amount of memory compression can use (pls correct me if wrong)

**lightclient** 23:01
so we're at a bit of a stand still, I think you'll need to convince him of a change

**lightclient** 23:02
the only path forward it for era1 it seems is to 1) completely drop the simple checksums and/or 2) come up with another checksum format that works on a different serialized version of the data

**ak4222** 23:02
hm yes that is true. Snappy does specifically limit the size of chunks for buffering purposes.

**ak4222** 23:11
<@543900561460822016> thanks for the input


### 2024-01-09

**arnetheduck** 04:52
snappy is not a deterministic compression algorithm overall - ie two snappy implementations can compress the same data to different compressed outputs (even different versions of the same library do this - it depends on which hashing function is used internally in the library among other things).

framed has a few general benefits - it comes with a quick-and-dirty crc32 for checking integrity (we don't _really_ need it given we could decode the data), it puts a cap on memory requirements for reading (ie the data can be streamed in blocks), it is used for serving data in the consensus layer already meaning no recompression is needed

**arnetheduck** 04:52
framed also carries a crc32 of the uncompressed data as far as checksums go - obviously, all data is also covered by ethereum hashes

**arnetheduck** 04:56
regarding compressed vs uncompressed, the latter are _generally_ used by the compressor to store data that doesn't compress well - it would be trivial to require that all frames are compressed or that some specific threshold is used to select between them, but that brings us back to the original problem, which is that the compression level is determined by the snappy library in use (and it would be unwise to require a specific library I think - each language has its own, some languages have multiple)

**ak4222** 11:44
Thanks for the clarification! Do you believe there is value in considering alternative Compression algos?

**ak4222** 11:45
Given two assumptions:

**ak4222** 11:45
pre-merge data will not be served on the consensus layer

**ak4222** 11:46
an alternative like Zstandard, could provide deterministic output that can be checksummed (I could be wrong about Zstandard, but that is my understanding of it)

**ak4222** 11:48
<@449019668296892420> I really appreciate your input!

**arnetheduck** 11:49
no

**arnetheduck** 11:51
zstd has even more variability in output - this is true of nearly all compression algorthms that trade memory for performance (both ways) - in any case, in something like portal (and really, in most storage solutions / cases), you want to identify data by its uncompressed canonical hash, not post-compression checksum

**arnetheduck** 11:55
choosing compression is always a tradeoff between many different and often competing interests - however, for archival, I believe a primary concern is to keep it simple for posterity to access and snappy is a trivial compression algorithm whose decoding can be implemented in a page of code - it's also not terrible in terms of how well it compresses - the main thing that speaks for it is its simplicity and availability

**arnetheduck** 11:58
ie 5-10 years from now, there will be another player that will have replaced zstd in the fancy-new-compression department (just like gz, bz2, lzma etc before it).. I would (probably) have gone with zlib actually if it wasn't for the fact that snappy already necessarily exists in all clients

**ak4222** 12:02
Thanks for the input!


### 2024-01-24

**nick.ghita** 16:14
has anybody generated mainnet era files / are they available anywhere online?

**kolbyml** 23:46
Era1 isn’t finalized according to what is said https://discord.com/channels/595666850260713488/739145593762611250/1193308803396026528 in this link, but if you want I could use the open PR and generate up to pre-byzantium for us. The only concern is the format isn’t finalized and can change.

**kolbyml** 23:48
Also nick we should probably share what you posted in portal general chat `Neither erigon (https://github.com/ledgerwatch/erigon/issues/8159) nor reth (https://github.com/paradigmxyz/reth/issues/853) support valid pre-byzantium receipts, and don't appear to be implementing support anytime soon (I suspect it might be a difficult/low-priority lift on their end).`. That being said (assuming the validation requirements are the same as portal) erigon/reth can't be used to generate era1 files for pre-byzantium.

**kolbyml** 23:50
<@543900561460822016> what is your take on this?

**kolbyml** 23:52
Infura also doesn't provide valid pre-byzantium receipts I seen a 7 months ago or so.


### 2024-01-25

**nick.ghita** 15:14
Tbh, I'm ok with moving ahead with the un-finalized version. If it changes, then we can implement those changes if that happens. For right now, the priority is getting the data into the portal network, and this seems like the best path

**lightclient** 15:37
if reth and erigon don't value support for it, that's fine - for era, most people won't ever actually interact with the data. we really only need a handful of ppl generating / verify the era files. otherwise serving is simple and doesn't require verification

**lightclient** 15:38
another reason i guess why checksum of data would be helpful - ppl could verify integrity w/o processing the receipts

**ryanleeschneider** 17:26
Can you point me towards an example?  Our receipts are more or less served by upstream geth so I'd be surprised if we have a bug not affecting upstream as well.

**kolbyml** 17:27
I could be wrong I will double check today

**ryanleeschneider** 17:29
Thanks!  The receipts are obviously missing the `status` field but I just spot checked some and don't see any obvious issues, but I'm also wasn't involved w/ Ethereum back then so don't know 100% what I'd be looking for 🙂

**ryanleeschneider** 17:32
Regardless, this does make a strong case for getting era1 working in a couple clients asap, the sooner we get import/export working and being periodically used in clients the better since it'll expose issues w/ support for some of the earliest block formats.

**kolbyml** 18:51
Yep you seem to be right. We forgot 1 line in our json deseralization code it looks like.

**ryanleeschneider** 19:15
Ok, cool, glad to hear it.  Thanks for mentioning it though, now I'm nerd sniped into making sure I understand pre-EIP-658 receipts. 🙂  In doing so I found this nice simple "test case" pre-Byzantium block w/ a single  tx in it: https://etherscan.io/block/2284956

I made sure that I can successfully recompute the RLP for the above tx json payload (pulled from our mainnet JSONRPC endpoint) here: https://github.com/INFURA/go-ethlibs/pull/63
and dusted off super simple receipt trie verification code for single item tries I wrote awhile back: https://replit.com/@ryanleeschneider/TrieTest

So everything looks good to me, and as a bonus I added pre-Byzantium support to go-ethlibs.


### 2024-01-29

**lightclient** 20:33
Do people have any outstanding concerns with the era1 format?

The latest two issues I've seen raised are:
1) snappy is not byte-for-byte identical for compression across impls, so you can't naively hash the compressed data to finger print -> no light-weight way to verify integrity of data. I am okay to accept this and if individual client teams want to release checksums for their era files, they may do that. We just wont have the expectation that they are all identical.
2) some clients can't process historical receipt format, so they can't produce era1 files -> also okay with this. We only need 1-2 impls of this get started.


### 2024-01-30

**kolbyml** 03:22
I am generating era1 files for portal. We plan to host them so I will provide a link after they're generated.

**lightclient** 13:25
so we are okay with the current format? no need for further changes?

**kolbyml** 15:42
I think we are good 2) Isn’t really an issue, era1 is a validate-able format. Multiple clients being able to generate it doesn’t add additional value as it is all the same. If only one client needs to generate it. Then I don’t think 1) is a concern. Cause everyone will use the same snappy library for creating the original era1 files. I can’t think of a reason to regenerate the files once it is done once

**ryanleeschneider** 17:56
I think the current format seems like a great start, of course we might find issues as more clients implement import and export.  As discussed on your PR we still need to what to do from the merge up to the current weak subjectivity period but that shouldn't really block the era1 work.

**ryanleeschneider** 19:58
Question RE: 2) I'm curious how the clients that don't include the state root in pre-byzantium receipts actually handle serving devp2p `GetReceipts` requests for those.

**kolbyml** 21:31
pre-byzantium receipts require's access to intermediate state roots I think. So only archival geth nodes can generate them tmk. Not exactly an answer to your question. Just thought it was interesting barely any nodes can even provide them.

**kolbyml** 21:34
Syncing an archival geth node to 4.37m blocks is only like 300GB. Which is not to bad to generate era1 files for those blocks which is nice

**lightclient** 22:33
not sure what you're referring to here. geth always verifies the receipt state root pre-byzantium archive mode or not. nobody really generates receipts anymore though, we just download them over the network and ensure the header chain is contiguous

**kolbyml** 23:12
lightclient are you referring to what Ryan or I said? I am not commenting on if geth verifies it or not. Just was commenting on needing to run a geth archive node to generate pre-byzantium era1 files (as it requires generating pre-byzantium roots). At least when I have tried to call my geth non-archival full node running through eth-docker ``eth_getTransactionReceipt`` it would return None for pre-byzantium receipts. I believe post-byzantium can be generated without a geth archival node tho.

**ryanleeschneider** 23:18
Make sure you configure your node with `--history.transactions 0` otherwise txs older than a year aren't indexed and thus can't be queried by hash, you shouldn't need an archive node.

**kolbyml** 23:22
Oh that is good to know. Thank you!


### 2024-01-31

**lightclient** 03:23
im commenting on what you said. i have generated all the era1 files from a full node, you should not need an archive node

**kolbyml** 03:29
I am assuming I would need to enable the setting Ryan mentioned. Thank you for the knowledge, that is really nice to know instead of trying to sync an archival node 😁.

**lightclient** 03:41
you won't need to enable that bc era generation is done by iterating over blocks individually

**kolbyml** 03:46
Oh really damn I could generate all of them now then that is so nice!.

**kolbyml** 17:38
I finished dumping all the era1 files

**kolbyml** 17:38
- To store all of era1 it takes 428Gb of storage. 
- The biggest individual era1 file is epoch 1816 and it takes 642Mb of storage
- It took 13h10m22.571641988s to dump all 15,532,032 blocks

**kolbyml** 17:39
We are going to host it on some sub-domain at ethportal.net so I will post a link when that is ready

**kolbyml** 17:43
I will see if I can host them on a google drive in the meantime

**kolbyml** 21:05
<https://drive.google.com/drive/folders/1D-GXfX0lRFURzLBwMWfDt5xizbxQJSyy?usp=sharing> here is a google drive link with them till that is setup ~~(still uploading so not all are there yet)~~

**ryanleeschneider** 22:01
BTW RE: 

> Question RE: 2) I'm curious how the clients that don't include the state root in pre-byzantium receipts actually handle serving devp2p GetReceipts requests for those.

I just synced a `reth` node locally to an early block (284957) and hacked up their `manual-p2p` example to send it a `GetReceipts` query for that block, and it looks like it's probably responding w/o the `root`, I'll confirm further before opening an issue upstream, I think at a minimum it should probably not respond for pre-byzantium receipts vs. sending back invalid responses, since IIUC this could lead to clients getting wrong receipt roots when syncing from it.  I know this is a bit off-topic now but figured it was a rabbit hole worth pursuing 🙂


### 2024-02-01

**kolbyml** 20:46
<@1161680238703562864> <https://github.com/ethereum/go-ethereum/pull/26621>

**kolbyml** 20:46
Here is the PR with the details on era1

**kolbyml** 20:47
If you want era1 files just ask and someone can provide a link


### 2024-02-05

**christine_galaxy** 16:12
thanks! 👍


### 2024-02-08

**gakonst** 21:34
Receipts pre-intermediate state root removal

**gakonst** 21:36
Is there a requirements doc for history expiry? And how we arrived to the Era file format as the format for satisyfing these requirements?

I am asking as I wonder about what should we do about clients who have implemented their own "append-only stores" for history already such as Geth's ancients, Erigon's minimal-perfect-hash-function-based static files, and Reth's new custom static files.

There's also other common archival formats which are very popular in big data world, such as Parquet or Lance, and I wonder if there was an investigation in them?

Apologies if this was asked / discussed already, happy to read up, just didn't find a great comparison on initial search.

(I've read Matt's PR above)


### 2024-02-12

**arnetheduck** 18:11
design options for storing blobs alongside regular era files: https://github.com/status-im/nimbus-eth2/pull/5882


### 2024-02-15

**peersky** 22:56
Hey everyone!  I want to jump on discussion here! 

 I think that's great idea to have is set marks (year or few) at which network prunes it's history, ideally with a new "genesis" block and initial state. While the old one is referenced by hash and must be obtained from archive-ish nodes. 

The concern I have  is proposal to use "torrents/ipfs/etc we don't sure what" to store archive data. This is not really solid. Recall you'r country tax laws regarding how long receitps and legal documents must be stored. It's often 3-5-7 years or even longer, which ideally - we want to have decentralized model to ensure availability. Otherwise you have to keep your own data yourself, and that's not a DLT anymore. 

Solution to that as I see is to begin with something a little else - we need to define the peer-to-peer data marketplace. Other words saying - it's RPC endpoint marketplace in decentralized way, which would allow archive nodes directly (or by using service like swarm) to monetize archived data.  That would be also a great initiative on it own as this could create incentives to run light nodes and use them instead of relying on centralized RPC providers. 

If this is designed in a right way, it should be then possible to either ensure data availability for expired history 

I had these thoughts outlined a while ago on the forum, but only now found this amazing server and a channel to share here.  
https://ethresear.ch/t/economics-for-p2p-rpc-data-marketplace/17214


### 2024-02-16

**sky.cactus** 02:56
Storing your own data is exactly what makes it decentralized.  If you want it, you have the ability to store it yourself however you want or outsource to whatever third party you want.  There is no entity or group that is compelled to store your data for you.

**sky.cactus** 02:57
That being said, I do think there is value in a P2P data marketplace.  I just don't agree with your reasoning presented here.

**sky.cactus** 02:59
Transaction/receipt history encoded in a ZKProvable way would be rad.  That way you could ask anyone for a bit of history and validate it is authentic.  This would allow anyone to be a data provider and accept payment for history on a P2P data marketplace without needing to build trusted relationships.

**kolbyml** 03:25
Have you heard of the Portal Network? Portal has a sub-network being built which will store all Ethereum mainnet history. All of the data will be validatable. Validating pre-merge blocks (the first 15,537,392 blocks) only requires the light client to store a 60.7 kB list of merkle roots.

The lightclients don't rely on full nodes for data instead each node stores the data closest to them. Light clients opt into how much storage they want to contribute to the network.

**kolbyml** 03:27
The Portal Network is a project with the initial goal of bringing a distributed Execution layer light clients into reality.

**kolbyml** 03:31
In short the Portal Network's is a collection of p2p networks with the goal of making an execution layer light client. Another way to phase it is  `Globally Available Highly Accessible Massively Cooperative Archive Node`. An execution layer archival node, not a consensus layer archival node at least yet

**peersky** 22:34
Im advocating for user experience as well. One of features why people need DLT is to have record available on a decentralized database, hence why storing own data is essential, it’s also essential to have someone else store it too.
Also from same ux standpoint it’s obvious that developer life should not become more complex because our need to query somehow in a different manner. From this I conclude that dApp developer ux would mostly benefit if such data availability is solved by having right rpc endpoint.

Combining these together I conclude that if such history would ever become a thing, there will be rpc providers billing old data differently and abstracting client should from any burden this might create. This will create market and which are going to define end users costs to run history heavy apps on Ethereum, in a similar way as gas defines usage costs.
In fact it’s already the case.

In my view the solution lies in ability nodes negotiate data exchange conditions and payments in an automated manner.

Once done its already  each nodes individual thing to select and negotiate with its users which blocks, transactions etc it keeps.


Simplest retention conditions would be then something like “deleting all data that didn’t generate profit margin X for past N month”

While ZKPs are valuable and indeed can create additional trust in such processes.

**peersky** 22:41
I haven’t heard of this, it sounds very interesting, id like to learn more.
It sounds somewhat similar to swarm, is it?

**kolbyml** 22:41
What is swarm?

**kolbyml** 22:43
Here are some places to learn more
Portal FAQ: <https://notes.ethereum.org/@Kolby-ML/HJ-9D5aYp>
Portal Website: <https://www.ethportal.net/>
Portal Blog: <https://blog.ethportal.net/>

**peersky** 22:43
Its decentralized storage which also uses “nearest” node definitions to cluster  stored data, they also link data retention to payment processing trough Ethereum

**kolbyml** 22:47
Portal is not a generic storage network like IPFS (and I am assuming swarm?) Portal, IPFS, swarm all appear to use DHT tech but designed for different applications.

Portal is meant to store Ethereum mainnet data and only that. So we aren't a generic storage solution. We also are unique in that we take a validation first approach in our network (meaning everything being stored should be validatable that it is from the ethereum mainnet). Because of our constraints on what can be stored this gives us some advantages compared to just trying to store all of ethereum on IPFS.

**peersky** 22:53
Do under portal network you also review the financial/incentives for data retention?  That’s another big thing beyond the validity proofs imo

**kolbyml** 22:54
<https://notes.ethereum.org/@Kolby-ML/HJ-9D5aYp#Do-you-assume-nodes-will-store-the-data-altruistically>

**kolbyml** 22:56
If you had the option to share 1GB or less of storage or pay money what would most people choose?

**peersky** 22:57
Ofc sharing, but only if there is push to “pay otherwise”

**peersky** 22:59
the correct answer is obviously depends cost A vs B

**kolbyml** 23:02
If we look at the world wide web. We can see the majority of users refuse to even want to pay for things. We already give websites storage in the terms of our browsers cache. If Portal can run in the background while using minimal(non noticeable computer resources) while only using 1GB of storage or less I doubt most people would even think about paying

**peersky** 23:08
I think in more formal manners. There is some kind of market established. Chips cost money, traffic costs, intrinsic value of Ethereum block data adds to this.

If you tell someone paying vs supplying memory, I think it can be expanded in to “earning or paying”. Then If you tell that supply of your gigabytes brings profits - there will be a line of those willing to supply

**peersky** 23:12
I might need a week to go trough portal documentation and posts though to catch up before I can properly discuss it 🙂

**kolbyml** 23:19
I think I will write a blog post on why we choose to have no financial incentives and the advantages that entails for us.

**kolbyml** 23:23
As this is a problem asked by many and we should have something refined we can refer to instead of just going over higher level points when the topic comes up.


### 2024-02-17

**sky.cactus** 05:59
I disagree on the purpose of DLT.  IMO, the purpose is to come to consensus on current state, not to store a permanent record of history.  One strategy for this is to maintain a journal of all transactions so anyone can reconstruct current state and then you only need to come to consensus on the hash of the current state (which is much simpler and can be done in under a second).  However, you don't need *all* of history to achieve this, you only need an agreed point in history that is agreeable on human timescales (L0 can come to consensus on it).

**sky.cactus** 05:59
I also have long been against people using events as data storage.  This is an inappropriate use of blockchains and should not be something we enshrine.


### 2024-02-18

**peersky** 12:41
I will argue that then it could not be called ledger book technology. The whole ledger definition is implying need to store history of records, and decentralized implies there are proofs of consensus for such records history.

I agree with your second point that we don’t necessarily need full history but rather a starting point. However this starting point is dependent on user’s requirements and should not be a property of a system. 
In a similar manner as in tax laws there are requirements for data retention, however there also will be archives acting as institutions that store most important data indefinitely, and btw, charge for data retrieval from their records.

That said, I see that successful model inevitably it will gravitate towards marketplace, just because we want to use DLT as ledger book for records and because we do need to retain some of data for longer periods.

Same applies to the Logs: if users want to use it, this just means that it has good UX and DX. That’s great !
Wouldn’t it be wiser to improve protocol it’s stored and retained , while keeping experience which users already like and willing to pay gas for in the place?

Again, im advocating for good dx / ux.
From this standpoint the data retention should he property user owns and pays for accordingly. 
I totally feel your point that from consensus engine side this might not make sense, and optimization there certainly will be useful, however in such case the solution to store data should be provided with in quality not least than current to those users that rely on this functionality.

**sky.cactus** 12:46
The current state for any blockchain is `genesis + [...blocks] => current_state`.  Genesis is generally "the initial block & state that ships with your client", but many clients allow you to swap in a different genesis block.  This would not fundamentally change with 4844.  All that changes is that `genesis` for some people will be a recent block/state rather than an ancient block/state.

**sky.cactus** 12:46
As far as the UX goes for accessing old data (outside of the weak subjectivity window), I agree that a marketplace for this sort of thing would be valuable.  I would argue that this marketplace should not be baked into clients though and rather should be built by other people separate from the clients.

**sky.cactus** 12:47
Nethermind had a project they were working on a while back that was essentially this, but they dropped it for some reason.

**sky.cactus** 12:47
With payment channels and provable state one could imagine a data marketplace that is trustless and decentralized, and I definitely encourage people to build such things!

**peersky** 13:36
My initial comments are for eip4444, which denies p2p data exchange for older then HISTORY_PRUNE_EPOCHS. Im not sure how this is relevant to 4844. In my understanding this shouldn’t be relevant blob. SHOULD NOT -> MAY wording there would make provision for such marketplacing

**sky.cactus** 13:43
Sorry, I meant 4444.  I hate the names of these.  😖

**peersky** 16:01
So if 4444 would specify instead of SHOULD NOT a MAY condition it would put less assumptions on the nodes, which could separately negotiate archive data availability.

**kolbyml** 16:25
The thing is why do you need a fullnode if all past data is frozen?

**sky.cactus** 17:16
It would be good to get an item added to the rationale for SHOULD NOT rather than MAY NOT.  Maybe something <@543900561460822016> could add (one of the authors)?

**peersky** 17:20
Sorry I didn’t catch the question, can you formulate further ?

**kolbyml** 17:32
In terms of expired history. I am not sure how a heavy archival node would be a better solution than just accessing a history archive file solution like Era1. All the history will be stored in files which contain 8192 block chunks. So an indexer/cdn over these files would just out perform an archival node. These files containing what will be expired history already exist.

**peersky** 18:45
It would be better if all these complexities outlined are abstracted away already on dApp developer level. Same rpc, same request for historic block retrieval

**sky.cactus** 18:46
I am of the belief that most dapps should not be requesting data from history.

**peersky** 18:47
However it would indicate that nodes may drop some of the data (behave not like an archive nodes) and hence can be selective

**sky.cactus** 18:47
There are some advanced applications that benefit from archive nodes and history access, like block explorers, but those should be the exceptions, not the rule.

**peersky** 18:58
I believe dapps should decide for themselves what they want to do.. 

While the network must be as supportive as possible. To support any use case of the DLT.

Why would you even need to remove functionality from ethereum, which will lead for it to lose competitiveness, if instead could solve same problem in alternative way?

**sky.cactus** 19:05
Having every node in he network store a fully copy of history is very far from free.  The core clients should be focusing their complexity and operating costs on coming to consensus reliably, and leave more advanced features (like history storage) to other apps/services/networks built on top of them.

**sky.cactus** 19:06
There are a ton of features that would be good to add to Ethereum if hey had no cost, but they all do and those costs must be weighed against the benefit they provide and whether or not an external service built on top of Ethereum could accomplish the same goal.

**sky.cactus** 19:11
As an example, the indexes created by true blocks would be extremely useful to have in all clients, but it isn't required for consensus and it *can* be built separately.

**peersky** 23:08
I m not saying every node should store full state, my point is that they may store more than consensus needs. If you want to encapsulate stuff it does make sense, however from user perspective should be clear way to get any data for any period they want to with solely querying their node/p2p network. 
Swarm architecture seems for me something that would be well fitted to accomplish such goal (earning from own storage, sharing bandwidth ensuring redundant data availability), im a bit surprised its not being discussed, maybe im missing something?

**kolbyml** 23:28
Just to be clear history and state are different things. 4444's is a proposal for history expiry, not state. Even with 4444's fullnodes will store more block history then consensus needs.

> however from user perspective should be clear way to get any data for any period they want to with solely querying their node/p2p network. 
There will be through bittorrent (for block history) or the Portal Networks (for block history, state, and beacon light client data...)
In terms of Portal we are building 3 networks out currently.
- History: stores historical data block headers, bodies, and receipts
- Beacon: a portal network which is basically just a beacon light client this data is needed to validate post merge data
- State: We just started building and is a WIP with the plan to provide full archival state access.

**kolbyml** 23:29
Before 4444's is "activated" the user experience of getting data from these alternative providers will have to be sufficient. Of course it will be up to the individual clients themselves on what kind of experience they want to support and provide. One of the main points is whatever solution Ethereum clients go with the user experience would be a major priority and a concern. So being able to easily find a p2p provider should be very easy/friendly, without the need to explore the world.


### 2024-02-20

**peersky** 18:22
I took look on Portal Network documentation. Generally it seems for me very similar to what ethSwarm is building - Kademlia DHT, splitting data in to chunks etc. The biggest difference that they are taking financially generalized approach reliant on Eth L1 consensus to settle that, while in your case it's based on assumption of intrinsic value of storing data, and given the amount of work done in the book of swarm https://papers.ethswarm.org/p/book-of-swarm/ I assume there are many aspects/boundry cases that might be not considered, or at least I did not find them on the portal docs. 
 
For instance, If I understand correct, this implies that Portal network would be very restrictive on the access to it by someone not taking part of data retention and exchange routine. (sharing your storage is required as a commitment to the network). Thinking of this I can imagine the maximum extracted value for such clients could be limit/throttle their outbound traffic to reduce own operational costs, or even drop out storage once they get what they need from the network and leave it. Was this considered?

**peersky** 18:35
Found this https://ethresear.ch/t/trustless-access-to-ethereum-state-with-swarm/17350

**kolbyml** 19:16
> For instance, If I understand correct, this implies that Portal network would be very restrictive on the access to it by someone not taking part of data retention and exchange routine. (sharing your storage is required as a commitment to the network). 
We don't check or have any restrictions
> Thinking of this I can imagine the maximum extracted value for such clients could be limit/throttle their outbound traffic to reduce own operational costs, or even drop out storage once they get what they need from the network and leave it. Was this considered?
What is the cost to participate as a fullnode in Swarm vs Portal. From what I can see swarm is forecasting requirements 8-16x higher then our targets.

Swarm from the looks of it will also has higher overhead to request data not even considering the overhead incurred by there incentive scheme.

Swarm chunks data in `4 kilobyte` chunks assuming you want to get a receipt at block 15600000 ~148,884/4096=36.348 requests to their network. This is assuming you don't use `Erasure Coding` which they have configurable so it could add overhead as well.

In Portal's model you can just request the specific Execution layer data you need. You may need multiple pieces in terms of state, but that state won't be arbitrarily broken up into 4kb chunks which incurs overhead.

Something I don't see them talking about is the concept where data is flushed off the network as new data is added. Nodes store the `closest` data to themselves. A simple example is if you have a network which can store 1 piece of data and a new piece of data is submitted which is closer. The node will evict the old piece. Lets say you have a network with 500 nodes with a collective storage capacity of 4mb. if you have 4mb of unique content assuming an even distribution you would have 1 copy of each piece of content on the network. If you submit 1 more piece of content something is likely to be replaced or it won't be stored

**kolbyml** 19:18
This is why in IP:FS there are services to republish data for this exact problem

**kolbyml** 19:19
In a generic distributed storage network like IP:FS and swarm data getting flushed off the network is a major concern

**kolbyml** 19:20
I see Swarm allows users to use `Erasure Coding`, but would that not increase the latency of accessing the data and how much storage it takes to store the data on the network etc.

**kolbyml** 19:20
So these are trade offs they choose to make for redundancy, at the cost of usability of their service.

**kolbyml** 19:21
Portal on the other hand isn't a generic distributed storage network and because of that any network storage capacity over the current requirement to store all the history or the state ends up just being replicas of the data.

**kolbyml** 19:23
Our storage requirement to store the base data no replicas grows with the Ethereum chain

**kolbyml** 19:23
On the other hand with swarm there requirement to store 1 replica of the data grows as users submit more data.

**kolbyml** 19:26
Since swarm is a generic storage network they wouldn't only store ethereum mainnet data. So to get base redundancy from the network requires potential way more storage.

**kolbyml** 19:27
If you want to use `Erasure Coding` to get redundancy well that is a trade off with real replications on the network of the chunks and would increase the cost to access the data

**kolbyml** 19:31
Swarm requires more everything to provide the same products portal could. Why is this? Well both projects have different goals and are optimized for different usecases.

**kolbyml** 19:33
For Swarm providing Ethereum State access is an after thought and was most likely posted to ethreasearch for marketing purposes. Any DHT can store Ethereum history and state, the question is, is the solution efficient enough it makes sense to use. Portal could be optimized a lot more then it already is, but in this area a purpose built solution vs a general solution makes a world of difference in terms of the cost to provide/access this data


### 2024-02-22

**peersky** 17:57
If there are no restriction, that implies that I can join portal network with light node without contributing memory/storage/traffic yet receive data from peer exchange? That sounds sketchy for me 

Some of Swarm concerns you have are over my level of competence in that protocol, it seems for me that they've done work in same direction and it's shame to see if there any missed opportunities to help each other elaborating same technology. Ive communicated this discussion to Victor Tron and invited some of them to join the channel if they would like to discuss that. 

Meanwhile I left comment for eip4444 suggesting change wording towards "may not" 
https://ethereum-magicians.org/t/eip-4444-bound-historical-data-in-execution-clients/7450/36

I could not find a PR to make diff suggestion, but still. 

If I have a chance I'll try to hop on one of the calls you have on Portal network to listen and catch up. There are few reasons why I'm interested - 1st being that my background is in electronics engineering and I'd like to be on top of what happens with light nodes to see clearly point when Im able to run full consensus participants in IoT/small devices as there are vast opportunities there (and frankly, I have no idea how can you get there without building financial model for such m2m data exchange, but im thrilled to see someone getting it right).

**kolbyml** 18:56
> If there are no restriction, that implies that I can join X with Y node without contributing memory/storage/traffic yet receive data from peer exchange? That sounds sketchy for me 
You can do this on all major blockchains to some degree bitcoin, ethereum, etc. To some degree you have to make an assumption that there are honest nodes. I am not sure of any name brand blockchains which do properly enforce `contributing memory/storage/traffic` there could be peer scoring but I am not sure that could eliminate the issue

> Meanwhile I left comment for eip4444 suggesting change wording towards "may not" <https://ethereum-magicians.org/t/eip-4444-bound-historical-data-in-execution-clients/7450/36>
I think I/(people who work on portal) should probably be more aware/involved in discussions on `ethereum-magicians.org` and just what is happening there in general thank you for the wake up call in that regard 🫡 

> If I have a chance I'll try to hop on one of the calls you have on Portal network to listen and catch up. 
(posting this just in case) here a calendar with a link to those Portal Network Implementer's calls <https://calendar.google.com/calendar/u/1?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t>

I want to make/see Ethereum accessible on IoT/small devices too :D and yeah there are a ton of opportunities there, but it is definitely a hard collection problem.


### 2024-02-23

**peersky** 00:01
Most of nodes on Ethereum will just reject such connections, such slackers being  light nodes today:)) they don’t contribute anything and sequence of that is just sitting alone in p2p network 🤷‍♂️


### 2024-02-28

**lightclient** 22:33
https://github.com/ethereum/EIPs/pull/8266

**lightclient** 22:35
I wanna propose this for Pectra - I think expiring pre-merge history is the next step as we have finalized the details of the era format. I mainly want agreement on 1) that we should stop serving on p2p and 2) the header accumulator root is correct


### 2024-03-01

**kolbyml** 18:22
Here is a link to all the era1 files <https://era1.ethportal.net/> I said I would post a while ago here


### 2024-03-08

**ryanleeschneider** 00:00
This message: https://discord.com/channels/595666850260713488/892088344438255616/1215420428214997092

> my suspicion is on EL providing incomplete `eth_getLogs` response [leading to odd eth1 data votes from the  CL]

Made me wonder, how will CLs handle the deposits after history expiry, are the finalized deposits available somewhere other than the deposit contract events?


### 2024-03-20

**matt.nelson** 20:38
6110 is already "included" for prague and should address this issue


### 2024-04-11

**kolbyml** 18:06
I just thought I would share this so before I mentioned there were Portal implementations being built in `Rust`, `Nim`, and `TypeScript`.

But since a few months back a 4th Portal Client has hit the scene being written in `GoLang` called Shisui here is a blog post about it <https://blog.ethportal.net/posts/shisui-story> in terms of feature completeness Shisui is passing all of our History Network's 4444's interop tests so it should be usable when Portal History is available (it technically already is, but pre-merge history is not finished seeding yet), which should be very soon as all of the critical bugs in our Rust implementation have been fixed.


### 2024-04-16

**pipermerriam** 18:57
Portal network is on track to have full 4444's history data available in our network by end of April.  We're currently in the process of pushing all of the history data into the network which based on our current ingress rates (which are currently slow) will take up most of the next two weeks.  Who's gonna use us as a data source for chain history????


### 2024-05-17

**pipermerriam** 20:46
I hear there is discussion happening among ACD around using portal for 4444s in execution clients. The version of notes that I've seen from this discussion mentions a "minified" version of the protocol. I would be very interested in understanding in more detail what that means. Can anyone shed some light on this?

**pipermerriam** 22:12
For those of you starting to try and dig into understanding how Portal Network works, here are some good links:

- History network specification.  https://github.com/ethereum/portal-network-specs/blob/master/history-network.md
- Base wire protocol. https://github.com/ethereum/portal-network-specs/blob/master/portal-wire-protocol.md

Based on my current understanding of of the needs for 4444s, I believe our history network is what client teams are probably looking for.  It is a stand alone network that serves chain history (headers/bodies/receipts).  The history network spec above gives technical detail on how the network operates.

**kevaundray** 22:18
I think the details of the what the minified version of portal looks like is still tbd at the moment — personally wasn’t aware of the standalone aspect for the history network

**kevaundray** 22:31
Had a few questions:

- how long does it take to seed the network with a particular block? Relevant to how long we can wait before deleting parts of block history
- since the storage capacity of the network is limited, what would happen if there is not enough space to store history? Is this even a relevant concern?
- If the history network is currently running, what is the availability of data at the moment? 
- Are there any planned modifications to the history network specs?
- Can you make a general comment on readiness?

**pipermerriam** 22:41
> since the storage capacity of the network is limited, what would happen if there is not enough space to store history? Is this even a relevant concern?
data would be evicted, deleted from individual node's storage databases until there are no nodes left storing that data.

This isn't a realistic concern because:

- It should be trivial for "us" to run enough nodes to store all of the history data with good redundancy
- It is easy to monitor the network and derive total storage available on the network.
- There is always a total amount of valid data that can be stored in the network (all of the past block data), and while this grows, it grows slowly and so we always generally know how much capacity the network needs to be healthy.

The only way this situation should come about naturally is if we simply aren't paying attention.  It should be trivial to bring extra nodes online if needed to store this data, but realistically, if we're talking about all execution nodes running this protocol, there will be ample storage available to store all the data.

**pipermerriam** 22:43
> If the history network is currently running, what is the availability of data at the moment?

You can view the status of the network here.  The green line on the chart is specifically 4444's data.  We have spent the last weeks seeding all of the 4444s data into our network and are approaching the 100% mark.  Current graph shows us at 95% of 4444's data is in the network and available.  We're working to get that number to 100% asap.

https://glados.ethdevops.io/

**pipermerriam** 22:44
> Are there any planned modifications to the history network specs?

Specification is stable.  No pending or planned modifications or additions.

**pipermerriam** 22:45
> Can you make a general comment on readiness?
We are absolutely ready for execution teams to use the network

**pipermerriam** 22:47
> how long does it take to seed the network with a particular block? Relevant to how long we can wait before deleting parts of block history
I'm hoping someone from my team can chime in with real numbers on this but it's fast (seconds).  Once data is in the network it should be durable.  It would also be trivial for clients to probe the network to make sure a block is available before they delete it.

**pipermerriam** 22:49
We are having an in person Portal Network event in Prague May 28th-30th.  All of the client teams for portal will be there.  I any of the core devs that are interested in joining to DM me with your telegram handle (and who you are if I don't already know you well) and I'll get you added to the event thread.

**kevaundray** 23:27
Thank you for the detailed responses — I guess the reason data availability of all blocks is not at 100% because you need to fetch the block history first and then seed?

**kevaundray** 23:29
Has any analysis been done to see how hard it would be for a malicious entity to custody a subset of some data and then after a while just delete it?

In practice this is not an issue because the block history will be stored in other places like torrents so you can always re-seed

**kevaundray** 23:30
This attack would need to exploit the network topology to ensure that only the nodes under the control of the malicious entity will get custody of the data

**kolbyml** 23:31
mods?

**kevaundray** 23:32
Gracias - corrected it

**kolbyml** 23:33
Yes

**kevaundray** 23:34
Is the bottleneck the fetching part?

**kolbyml** 23:37
I don't think I can give a definitive number because it depends on so many factors. But the process is basically a log(n) look up on the network n being the amount of nodes to find which node is the closest to the data using a xor metric, then the amount of time it takes to send (block header or block body or block receipt) over a uTP connection (it is a TCP like protocol built off UDP like QUIC). So it shouldn't be very long at all.

**kolbyml** 23:39
Are we talking about 4444 blocks (which initially will only be pre-merge blocks, and later updated to a rolling window of the last year) or post 4444 blocks?

**kevaundray** 23:41
If the data is say 1GB and every node specifies that they will only store 100MB then at most is this a 10 logn lookup? Ie you do 10 lookups to find the all of the pieces of the original data

**kevaundray** 23:42
Ah I was referring to the current history network having ~90% availability; what’s the bottleneck that makes it such that we are not at 100% right now?

**kolbyml** 23:42
In this example you would already have all 10 nodes in your routing table so the lookup would be O(1) on the network

**kolbyml** 23:43
Assuming the node wasn't in your routing table it should only take at most 1 lookup to find the node the has the data as well

**kolbyml** 23:46
It is mostly a problem of probability, assuming you are seeding the network semi-randomly the more you fill the network the harder it is to find spots not filled up. The time it takes to fill up should drastically lower as we further optimise our Portal client implementations.

**kevaundray** 23:49
Perhaps I’m misunderstanding— does 90% availability of history mean that only 90% of the blocks have been seeded into the portal network?

**kolbyml** 23:51
The 90% number is misleading as that is including different metrics which aren't all related to 4444's avaliablity

**kolbyml** 23:51
[attachment: image.png]

**kolbyml** 23:51
[attachment: image.png]

**kolbyml** 23:52
I would go to this page and only filter for 4444's data information

**kolbyml** 23:53
So the 97.6% means we approximate that 97.6% of 4444's blocks are seeded onto the network yes

**kevaundray** 23:54
For the 2.4% is it that it was seeded onto the network but there’s not a good guarantee that we can retrieve it or it has just never been seeded?

**kolbyml** 23:55
It is an approximation of the blocks that hasn't been seeded yet

**kevaundray** 23:55
Ah okay got it, and is this mainly because the data has not been fetched from some archive node? I’m wondering what’s the bottleneck to get it to 100%

**pipermerriam** 23:56
The missing blocks tend to be random single blocks that for some reason or another failed when being injected into the network.  The software responsible for injecting blocks into the network is in it's early stages of battle testing.  There were times when it would crash in the middle of seeding an epoch or something like that...   And now we have a multi-million block range of 4444s data with a few missing gaps.... filling those gaps is a priority, but hasn't been our highest priority because there's a lot of other things being worked on 🙂

**kevaundray** 23:57
Ah okay that makes sense — I think that’s okay given there is a way to query the network for success

**kevaundray** 23:57
So you can just retry with an exponential back off for example

**pipermerriam** 23:58
yes, it's very easy to query the network for whether data is present or not, and it's very easy to push data into the network and it's very easy to fetch the data from era1 files when data is found to be missing from the network.

**kevaundray** 23:59
Fetching from era1 files seems to be out of scope for the portal network?

**kevaundray** 23:59
Or do you mean the entity querying the portal?


### 2024-05-18

**pipermerriam** 00:00
We use era1 files as a data source for seeding data into the network (primarily for old data like 4444s)

**pipermerriam** 00:01
And we use JSON-RPC from a running execution client for seeding data from the HEAD of the chain.

**kevaundray** 00:06
Oh I see, so pre 4444 you can seed the network with era1 files and post 4444 you can periodically seed the network (making sure to only seed blocks which you know won’t be re-orged)

I guess since post merge you won’t be able to query blocks by block number, a re-org where you’ve somehow stored the re-orged block in portal won’t actually be detrimental

**pipermerriam** 00:10
Dealing with re-orgs is somewhat low priority for 4444s use case.  The geeneral plan is that any HEAD blocks that get re-org'd would get swept out of the network once they transition past the epoch boundary.   At this point, their accumulator proof that shows the block is canonical gets frozen and any re-org blocks would get evicted from any nodes that happen to have stored them...


### 2024-05-20

**pipermerriam** 15:20
Portal Network implementers call will be happening in 10 minutes.  Call link will be posted here: https://discord.com/channels/890617081744220180/890617082243350560

**qizhou** 16:05
<@364458974906548225> mentioned that the Geth team, including <@194432762315407360> , has shown interest in the Go Portal implementation. We are excited to share that we are working on Shisui, a Go Portal implementation, available at https://github.com/optimism-java/shisui/tree/portal. This project is heavily based on Geth, reusing many components such as Ethereum data structures, DHT, and more. The history and beacon networks have successfully passed most Hive interop tests, which you can view here. We look forward to collaborating with the Geth team and potentially contributing our code upstream.


### 2024-05-23

**kevaundray** 15:37
<@364458974906548225> RE <@360491619402776577>  question, can you speak a little on why the history network cannot be implemented on the current P2P network?

I imagine this question will come up again, so having something to reference would be good

**kevaundray** 15:41
Also <@449019668296892420> -- I think portal will also need to supply more than just the history network, or else how will you service the endpoint `eth_getTransactionByHash`?

AFAICT the history network is only able to service blocks, and headers

**pipermerriam** 15:58
The designs of Portal fundamentally depend on DHT network topology so that you can map data onto specific parts of the network.  Each piece of content has a location within the DHT keyspace.  This is the mechanism for how data is able to be spread out across the network and still have the data be able to be retrieved.  Does this answer the question adequately?

**kevaundray** 16:01
Yep thank you -- It seems that portal uses discv5, will this cause any friction/issues with folks that are already familiar with discv4?

**mariusvanderwijden** 16:01
Doesn't discv4 also have a dht? Whats the advantage of moving to discv5?

**pipermerriam** 16:02
Discv4 isn't extensible

**pipermerriam** 16:02
and Discv4 has significant overhead on individual messages since they all have to be signed (if I'm remembering correctly)

**kevaundray** 16:03
Are clients looking to move to discv5 in the future?

**mariusvanderwijden** 16:03
The overhead doesn't seem to be too big of a problem if we seed era1 files

**pipermerriam** 16:04
I feel like you're suggesting alternate solutions without actually having an understanding of the existing solution...

**kevaundray** 16:04
Thats a different solution?

**mariusvanderwijden** 16:04
Yes might be, thanks for educating me!

**kevaundray** 16:05
Also can a client dev (maybe <@360491619402776577>  🙂 ) confirm that post 4444, we want the following rpc methods to work as is (copy pasted from ethereum site):

```
eth_getBlockTransactionCountByHash
eth_getBlockTransactionCountByNumber
eth_getUncleCountByBlockHash
eth_getUncleCountByBlockNumber
eth_getBlockByHash
eth_getBlockByNumber
eth_getTransactionByHash
eth_getTransactionByBlockHashAndIndex
eth_getTransactionByBlockNumberAndIndex
eth_getTransactionReceipt
eth_getUncleByBlockHashAndIndex
eth_getUncleByBlockNumberAndIndex
```

**pipermerriam** 16:05
We have solution that I'm pretty sure does what you guys want...  and if it doesn't, I'm really interested in understanding where those shortfals are...

**kevaundray** 16:05
For full nodes

**mariusvanderwijden** 16:06
If we moved our eth protocol to discv5, would we need to change something else to distribute the data?

**kevaundray** 16:07
I think we first need consensus on what the external API will look like for full nodes post 44444 -- because right now, I think we still want to be able to query a tx by hash

**pipermerriam** 16:07
We have plans for how to do tx-by-hash.  It's easy, it just isn't high priority.

**kevaundray** 16:08
Isn't it the Execution Canonical Transaction Index Network?

**pipermerriam** 16:09
I don't understand this question...

**pipermerriam** 16:09
Correct, but it's probably very outdated, but at it's core it describes how to do tx-by-hash lookups

**kevaundray** 16:09
I'm also trying to get a view on what if anything would need to be done for Portal to be ready, which is why I'm probing so much 😄

**pipermerriam** 16:10
I'm generally 👎 on this framing, the idea of being ready.... we are ready...

**pipermerriam** 16:10
and while there may be additional functionality that we end up wanting, that's a collaborative process among all the clients using and supporting the network.

**kevaundray** 16:11
If for example we need `eth_getTransactionByHash` and the `Execution Canonical Transaction Index Network`  is the thing that provides that but it is not complete, then I think it would be seen as not ready right?

**kevaundray** 16:11
Maybe `complete` is a better phrasing here

**kevaundray** 16:12
Ready was referring to it being able to service the needs of 44444 now

**pipermerriam** 16:14
I don't think that's accurate, aren't clients already ditching old transaction hashes to reduce the local size of this index?

**pipermerriam** 16:17
Regardless of whether clients are discarding transaction hash lookups....  is your question to understand the roadmap, or to determine whether it makes sense for clients to implement our protocol now or to "wait" until something is more done?

**kevaundray** 16:18
I don't know -- this question https://discord.com/channels/595666850260713488/953349957400821860/1243233313079169025 would clear up what would need to be supported and what would not need to be supported, which in turn would say whether the transaction index network would be needed for 44444

**kevaundray** 16:18
I have no opinion on whether it makes sense to implement now or wait -- its more on what needs to be done for us to say "X has been implemented and it serves all of the needs"

**pipermerriam** 16:19
We support everything here in our history network except `eth_getTransactionByHash` and `eth_getTransactionReceipt` which require the canonical indices network

**pipermerriam** 16:20
And I'm pretty sure we can actually implement the canonical indices network faster than a new client can join history network...  it's a pretty simple network

**kevaundray** 16:20
Ah cool, thanks for the clarification

**pipermerriam** 16:20
maybe said better, if EL clients show up and are implementing our protoocl and it is clear that tx-by-hash lookups are important, we will prioritize that in our roadmap

**pipermerriam** 16:22
Links to portal history specs are now pinned in this channel to be easier to find

**kevaundray** 16:24
To answer another question in that document I listed, is the workflow you are envisioning this:

- Start up EL + Portal Client
- EL specifies X MB for the portal network
- Portal client will poll the EL for the the latest finalized blocks
- Portal client will seed the history network with whatever finalized block the EL gives them
- EL will delete blocks that are 1 year old -- these should have been in the portal network for a year by now

**kevaundray** 16:25
If we agree that the external API will not change, then the time to delete historical blocks can be client specific

**pipermerriam** 16:28
We already have infrastructure that is responsible for making sure new blocks get into the network, and that if data goes missing from history that it is re-seeded...

So EL implementations *can* choose to do active seeding of data but they don't have to so these two are optional:

> - Portal client will poll the EL for the the latest finalized blocks
> - Portal client will seed the history network with whatever finalized block the EL gives them

**kevaundray** 16:32
I think to move forward, there are two things which are needed:

- (Easy) Client devs agree that the methods listed above will not change, wrt their externally observed behaviour after 44444

- Client devs to agree on the path forward to integrating History recovery:
     - Are client devs okay with plugging in the portal client?
     - If not, is this due to the perceived complexity of it, or is it mainly the fact that you are delegating networking/historical block retrieval to another entity?
- Is seeding the network important for client devs or are you happy with just checking that it exists in the portal network and then deleting blocks?

**rjected** 16:33
Coming in as portal network noob EL dev, do we expect clients to be able to serve historical txs (in rpc) in the 4444 mvp? Seems like a nice to have but not super critical, more critical from the reth pov would be ability for the portal client to easily fetch tons of old blocks when the user wants to bootstrap an archive node

**kevaundray** 16:34
I think in the MVP it likely does not matter, but in the finalized version it would make sense to not change any external behaviour, unless we were going to change that anyways

**rjected** 16:35
makes sense

**pipermerriam** 16:35
We have plans and designs to allow bulk retrieval of history... but they are lower priority for us absent someone who actively wants to consume the data that way... so I'd advocate for step-1 being implementation of the history network as-is, and then for bulk retrieval to be an upgrade to the network a bit later once the initial implementations from EL clients are online and working.

**kevaundray** 16:35
I wonder if there are any implicit speed requirements here?

**kevaundray** 16:36
In that hackmd, it was noted that clients may want to use torrent files for this or a separate archive node network for this purpose (<@226589605816696832>) was working on the EIP I think

**rjected** 16:37
maybe, as I see it defaults are sticky so archive nodes may also be responsible for seeding on whatever medium is used

**pipermerriam** 16:37
Our longer term roadmap will include functionality that effectively allows the equivalent of torrenting for large ranges of block history directly from portal, but as I said, this is a lower priority feature absent someone who's ready to consume this data.

**arnetheduck** 16:38
the impetus driving this development is that today, every execution client must store all block history which takes up hundreds of gb of space, for what is effectively dead data. once you can store blocks somewhere else, you can generate _everything else_ really, so tx and everything else is secondary really

**pipermerriam** 16:39
Yeah, easy intermediate hack for EL clients to preserve tx-by-hash lookups would be to still retain the local index for the interum until portal can provide it.

**kevaundray** 16:40
Yeah this is not on the critical items, so I think its low priority -- It would be good to get numbers on how long it would take to do it with bulk retrieval as we may be able to not need to do the extra items on the list that were intended for fast archive node syncing

**kevaundray** 16:41
This means that although a client does not store historical blocks, they will need to maintain a tx hash to block index lookup, to then ask portal network for the block?

**arnetheduck** 16:43
yes - a client that wants to offer tx lookups can create its own index and still be wildly better off with portal backing it, in terms of disk space usage.

**kevaundray** 16:45
I think disk space wise this is true, the full node would need to sync all of the historical blocks from the portal network in this world right?

**kevaundray** 16:45
Gonna bump this for client devs, since I think these are the questions halting momentum

**pipermerriam** 16:47
Lots of options here...  They could also pull this from era files for faster bulk creation of the historical index and discard the files after processing the transactions...

**arnetheduck** 16:48
something to keep in mind is that every consensus client already stores blocks for 6 months - the likely flow here is that consensus will be responsible for 6 months and portal for anything older - an execution client in this world does not need its current eth/ protocol to sync and the requirements for portal to have current data are significantly reduced

**arnetheduck** 16:49
https://notes.ethereum.org/@rudolf/4444-breakout is a useful background document for anyone that hasn't read it yet

**kolbyml** 16:52
This document is confusing as in it will cause a lot of confusion on what portal does/is

**pipermerriam** 16:53
I think the biggest thing I'm excited about here is EL devs learning about the nuances of how Portal works.  There's a massive solution space in DHT networks that we get to take advantage of to solve problems...  I'm confident that in the 2-4 year timeline we'll be able to have competitive fully portal based alternatives for:

- Bulk historical block syncing
- Full syncing of HEAD state
- Full archive node state syncing
- Out-of-protocol state expiry that still allows fast EVM execution while being able to discard most of the state data

We already know how to do all of these things and are simply bottlenecked by how fast we can implement features.

**kevaundray** 16:54
There was a lot of discussion around era files, I was hoping to not involve them as that seemed to be pretty contentious as to how to handle them amongst the EL -- If ELs are happy with that then I think its great (I do think we should have some solution in place for this, so that we have a full story of what 44444 will look like in the end)

**kevaundray** 16:55
That post had already assumed that EL would store one years worth of blocks, so the six month number seems minor unless I'm missing something

**kolbyml** 16:55
<https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/BkgzJ3EmR>

**kolbyml** 16:56
This document made by kev, deme (kim from fluffy/nimbus) audited it and submitted corrections that are in now. I think this is more clear

**kolbyml** 16:57
I could probably try to leave comments on what I think is confusing in the first document if that would be beneficial

**kevaundray** 16:58
This was also shown to at least someone on each EL team (I think some of the folks who would be dealing with 4444 were not there or there was no-one assigned yet, so I put a star next to their name)

**arnetheduck** 16:59
the el doesn't need to store any block data - that's perhaps the significant takeaway of my comment .. from 4444, there's also a work item to create a reasonable cl/el sync mechanism so the cl can drive el block history from its own store - era is yet another orthogonal aspect - ie they provide an additional layer and mechanism for recovery should all else fail

**kevaundray** 17:04
Ah okay I get your point -- I guess thats more downstream and ELs can decide what they do there since it has no bearing on the external API

**kevaundray** 17:05
<@449019668296892420> since you work on a client, can you say whether you are okay with plugging in fluffy into nimbus and using it as is or are there other guarantees that you would need?

**arnetheduck** 17:07
yeah, I need a developer with free time - other than that, it's on the roadmap already - so .. both of the documents have some confusion and some gems in them - I'd look at both as sort of "user stories" that need to be distilled into actionable items. 

this is actually all a lot more simple than it seems, from a client POV: today, there exists a devp2p protocol (eth/6x) for syncing execution client - if an EL implements that protocol fetching the data from portal instead of its own local block store, that node will be indistinguishable from one storing the blocks locally (assuming portal serves the blocks) -> there's an upgrade path in which the users don't even notice this work has been done (specially if they're running validators / consensus clients and not much else)

**arnetheduck** 17:08
I can say this _because_ there exist multiple layers of backups for the above strategy: era files, archive nodes, current full nodes that can cover our asses while the feature stabilises and so on - these are all good things that have happened in the past year or so, which is why now is a good time for 4444 (finally)

**kevaundray** 17:09
>  I'd look at both as sort of "user stories" that need to be distilled into actionable items. 
Can you clarify? The document had some actionable items in them at the bottom

**arnetheduck** 17:10
yeah, but they're confused too 😉 there's no torrents on my roadmap for example, even though someone put my name next to it - torrent in that document is used "loosely" here to describe an idea rather than technology

**kevaundray** 17:10
I agree that technically this does not look super complicated -- the main blocker is clients saying whether they want to plug in portal or not and what are the blockers if any to this versus rolling their own

**kevaundray** 17:13
The non-critical items are more a culmination of what every client wants to do that I did not think would block 44444 (I probably put your name next to it because you had the most knowledge on the topic or I asked in person)

I think that the torrenting conversations(era files etc) seemed somewhat underdeveloped and were not super important in the grand scheme of things, but some clients are already doing it so good to note it down under non-critical

**arnetheduck** 17:16
yeah well, like any EIP, it's more about getting _a_ solution out there - 4444 in particular is more of a social EIP, but once we have fluffy in nimbus (https://github.com/status-im/nimbus-eth1/issues/2147), it'll be a lot easier to reason about "what else" is needed

**arnetheduck** 17:18
for me, era was a prereq to even start working on it (ie come to agreement between clients how to ingest block history from each other given that rn every client has its own format for these things) - it's not a solution, it's a backup and it doesn't need to be taken much further than this (except having the spec for it upstreamed)


### 2024-05-24

**kevaundray** 11:03
<@240180844130598912> Do you by chance have numbers for how long it takes to fetch a block from the portal network and if there are any variances in the latency with respects to block age or some other parameters?

**kevaundray** 11:04
Would be good to know what the new latency will be for rpc calls (I'm currently assuming it is negligible with no basis)

**kolbyml** 11:44
Currently block age shouldn’t make a difference of course size of blocks could. I haven’t recorded formal numbers of how long it takes though.

**kolbyml** 11:44
Also how many nodes are in the network will make a difference

**kolbyml** 11:45
So log n(nodes on the network)

**kevaundray** 11:45
would the capacity of each node also be a variable?

**kolbyml** 11:45
No, shouldn’t be to my knowledge

**kevaundray** 11:45
why?

**kevaundray** 11:45
ie getting the block from one node vs getting the parts of the block from 100 nodes?

**kolbyml** 11:48
There are 2 major parts of getting data from the network
- recursively finding the node which stores the content which takes log n(number of nodes on the network)
- downloading the content from the node that stores it.

Capacity of the node isn’t a factor in the recursive search to find a node storing the content ( at least currently)

**kevaundray** 11:50
Does this assume that a node will always store a whole block?

**kevaundray** 11:50
Maybe I misunderstand the capacity part: I thought that a node could store only parts of the information, so then you need to download from multiple nodes

**kevaundray** 11:51
(Blocks may be small enough now that its not a problem, was just thinking in general)

**kolbyml** 11:53
1 node is unlikely to store the whole block. We have 4 content types for pre-merge 3 for post. Headers, bodies, and receipts (then epoch accumulators for pre-merge). It is your choice what you query for, but if you want all 4 that would be 4 separate queries

**kevaundray** 11:55
If 1 node is not storing the whole block, is the workflow as follows: 

I find all nodes that have all the pieces of the block that I want, then I download from all of those nodes to get the whole block?

**kolbyml** 11:55
Yes that would be very probable

**kolbyml** 11:56
Yes

**kolbyml** 11:56
What are you defining as the whole block btw?

**kolbyml** 11:57
Header + transactions or Header + transactions + receipts

**kevaundray** 11:57
I guess if you look at the network as whole, if each nodes capacity decreases, then you will need to connect to more nodes to download the data and that may increase latency?

**kevaundray** 11:58
Could assume headers+transactions!

**kolbyml** 11:59
So it would be 2 separate lookups

**kolbyml** 12:01
The worst case scenario would be log n. If all nodes had high capacity that could lower the lookup count yes, cause you are more likely to find the content before getting near its location

**kevaundray** 12:02
Is there somewhere I can read for how redundancy is handled?

Naively speaking (This is not a realistic example):  If the block is 100MB and there are 10 nodes, each whom say "we only have 10MB of space for the portal network".

Would each node be given a single disjoint 10MB chunk of the block?

If we increased the number of nodes to 20, how would that change things?

**kolbyml** 12:03
<@427491045308235776> I would read this <https://pdos.csail.mit.edu/~petar/papers/maymounkov-kademlia-lncs.pdf>

**kolbyml** 12:04
We currently don’t support disjointing data on the network. So in that case a block wouldn’t be able to be stored

**kevaundray** 12:08
Ah got it -- how does the system determine how to make data redundant? Since many nodes will store redundant copies of a single block I assume

**kolbyml** 12:31
Currently redundant copies is our source of data redundancy

**kolbyml** 12:47
Maybe I misunderstood what you meant as well. Nodes store data closest to them. Each piece of content has a unique id, and each node on the network has a unique node id. We then do xor(content id, node id) and if the number is smaller or bigger determines how close content is to a node.

**kolbyml** 12:49
Nodes will prioritize storing the content closest to themselves using a xor as a distance function to put it in short

**pipermerriam** 17:34
<@427491045308235776> I would look into our "radius" mechanism, which is how individual nodes in the network control how much data they are responsible for storing on the network as well as how other nodes on the network are able to determine whether a node should be "interested" in a piece of content.

https://github.com/ethereum/portal-network-specs/blob/master/history-network.md#data-radius


### 2024-05-25

**sky.cactus** 04:18
If one wants to contribute storage to the portal network, is that something they can do usefully today, or are things still in testing phase so there wouldn't be much value in that?

**sky.cactus** 04:19
If it would be useful, is there some easy-to-follow instructions for doing so?

**ogenev** 05:05
We currently have a "mainnet" network that is filling 4444s data and anyone can contribute by just running a portal node. By default, all three portal clients support the history network: Trin, Fluffy, and Ultralight. Documentation may need some updates and improvements but for Trin we have a Trin book: https://ethereum.github.io/trin/, for Fluffy: https://fluffy.guide/index.html.

**sky.cactus** 05:12
Do any have a docker image I can run?  This is by far the simplest option for me (and many others).

**kolbyml** 05:27
4* we have Shisui as well

**kolbyml** 05:27
Yes

**kolbyml** 05:27
<https://github.com/ethereum/hive/tree/master/clients>

**kolbyml** 05:28
You should be able to find all 4 docker images in this repo, if you are interested in a specific client I can also just post the image tag if you want as well

**ogenev** 05:33
This is latest Trin image: https://hub.docker.com/r/portalnetwork/trin. All binaries are here: https://github.com/ethereum/trin/releases, the docker link is not working but we will fix it asap.

**sky.cactus** 06:21
Any instructions on how to run the docker images?  I'm assuming I need to probably set some environment variables, configure some volumes, and open some ports at the least, maybe provide a secret as well?

**kolbyml** 06:31
The port is 9009. What OS are you on? I could make you a docker compose file, so you could deploy it with ``docker compose up -d``, you specify your nodes private key as well (maybe that is what you mean by provide a secret?)

**sky.cactus** 06:32
Can the private keys be provided by a file in the docker image?  This would allow for the use of `docker secret`s, which can mount a file into the container in a secure way and manage the secret contents of that file securely.

**sky.cactus** 06:33
I assume a volume needs to be mounted as well, so the content is persisted across runs.  What is the mount point inside of the container for persisted files?

**sky.cactus** 06:33
I also assume that it needs to connect to an Ethereum client.  How do you specify the endpoint for the Ethereum client it connects to?

**sky.cactus** 06:33
Is there a way to configure it to constrain the amount of disk used, or is that not implemented yet?

**sky.cactus** 06:36
```
docker container run -d --restart 'always' -p '9009:9009' --mount 'type=volume,source=portal-network,target=???' --mount 'type=volume,source=private-keys.txt,target=???' --environment '???=https://my-ethereum-client.example.com'
```

**sky.cactus** 06:37
(that is my guess, without documentation, and I don't know what goes in the `???` places)

**kolbyml** 06:39
[attachment: docker-compose.yml]

**sky.cactus** 06:40
How does one provide a private key?

**kolbyml** 06:40
I will get that'

**kolbyml** 06:40
1s

**sky.cactus** 06:40
Why does it listen on 8545?  That is the JSON-RPC port for execution clients and will likely conflict if both are run on the same host.  I can get around this in docker, but do I need to tell Trin that I'm exposing on a different port?

**kolbyml** 06:41
You can add ``--unsafe-private-key=xyz`` to the list of commands

**sky.cactus** 06:42
Any way to provide privet keys as a file?  In Docker Swarm this is *far* more secure than adding as a CLI variable.

**kolbyml** 06:42
you can just change the number in the file I shared

**sky.cactus** 06:42
Will that break P2P discovery?  P2P discovery protocols often need to know what external port/IP they are listening on so they can advertise correctly to their peers (maybe not the case for Portal Network).

**kolbyml** 06:43
no as P2P uses 9009

**sky.cactus** 06:43
Do I need to expose that then as well?

**sky.cactus** 06:43
Ah, the 8545 is for making JSON-RPC queries against the Trin node?  Not for its P2P network communication?

**kolbyml** 06:44
I don't think you can specify private key file locations yet, but we do normally pull it from the $HOME/.local/share/trin/* directory, where we store it in a file

**kolbyml** 06:44
yeah

**sky.cactus** 06:45
Can I configure that path?  Docker swarm puts all secrets in `/run/secrets/file_name`, where `file_name` is configurable but `/run/secrets` is not.  Is there perhaps an environment variable that lets me override where Trin looks for keys?

**sky.cactus** 06:46
What is the traffic like between Execution client and Portal like?  Am I going to suffer greatly if my execution client is half way around the world from my Portal Client, or is the bandwidth between them relatively low?

**kolbyml** 06:49
We currently have a environment variable for specifying the data folder path (which includes the private key file), but I will make a PR quick which adds an enviroment variable which overrides the private key location

**kolbyml** 06:49
Should be able to get a PR up for that today

**kolbyml** 06:51
I am not exactly sure what you mean, could you give me an example of the scenerio you are thinking about?

**sky.cactus** 06:52
Example: I have a cloud hosted server that runs an Ethereum client.  I want to run a portal network node on my local desktop which has limited disk space and bandwidth.  Is this a reasonable configuration at this stage, or is my local disk/bandwidth going to be strained?

**kolbyml** 06:54
That is a very reason configuration, you can specify how much storage you are comfortable with your Portal client using. For bandwidth I wouldn't imagine it being a problem at least tmk.

Are you expecting there to be an interaction between your ethereum EL cliented on a cloud hosted server and your portal client running locally on your laptop?

**sky.cactus** 06:55
How do I specify such storage limits?  CLI arguments I assume (I'm guessing these are documented somewhere)?

**kolbyml** 06:55
--mb xyz

**sky.cactus** 06:56
Ah, this may be my misunderstanding!  I assumed that *some* portal clients would talk to connected full nodes to help seed data to the network.

**sky.cactus** 06:56
I realize now that the configuration you gave above is for a standalone portal client, that has no backing Ethereum client for data sourcing.

**kolbyml** 06:58
You can participate in bridging data it is permissionless to do so, but I don't think a normal user would be bridging data on their laptop unless they are a dev testing.

**kolbyml** 06:59
Bridging is optional, not something that happens by default

**sky.cactus** 06:59
I see.  So bridging is "high bandwidth" between portal and execution client, but participating as a standalone portal client is relatively low bandwidth.

**sky.cactus** 06:59
Are there instructions anywhere for setting up a bridging client, or at the moment is that fairly "complex and best left for people developing the network for now"?

**kolbyml** 06:59
if you run trin -- --help our cli docs should come up, but I guess we should probably have a website/book like geth has for that

**kolbyml** 06:59
Yes

**kolbyml** 07:00
I made a blog post <https://blog.ethportal.net/posts/portal-bridge-4444s-guide>

**kolbyml** 07:01
The instructions should work for linux/windows, (our blog website is loading slow for some reason rn not sure why)

**kolbyml** 08:07
<https://github.com/ethereum/trin/pull/1312> ok a PR is made for it, should be reviewed soon


### 2024-06-03

**pipermerriam** 21:49
visibility into Portal development/status/roadmap from our recent summit.

https://blog.ethportal.net/posts/2024-portal-prague


### 2024-06-06

**trent_vanepps** 15:22
anyone know of a written summary from the Nyota interop 4444s discussion?

**m.kalinin** 15:27
https://notes.ethereum.org/@rudolf/4444-breakout

**m.kalinin** 15:31
And another one, https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/BkgzJ3EmR

**trent_vanepps** 15:51
thanks!


### 2024-06-07

**kevaundray** 22:16
<@364458974906548225> read <@552133098075193354> summary of acde, I think the “minimal” version of portal that will be needed for 4444 will need to be able to service the same endpoints that the pre 4444 nodes are currently servicing — my understanding was that this is not the case right now with the transaction history?

**kevaundray** 22:23
(Just trying to be concrete on the actual requirements here)

I guess it’s possible that if portal only supplies historical block queries and the node stores an index of tx hash to block. Then, if I get an rpc call for a tx hash, I look in the index to see what block it belongs to, then I query portal for that block

In terms of storage, it is better than status quo but in terms of bandwidth it’s not great.

Also if a node syncs from scratch they will need to s build up this tx hash to block lookup table by either querying portal or downloading it from somewhere else

**pipermerriam** 22:25
I would like to know how important this is for EL client teams. We can implement the necessarily support for this in a reasonably short time period (2-3 months).

**kevaundray** 22:32
Yeah it’s possible clients are okay with this trade off — not sure how to get signal on this question  — The point about needing to fetch a block from the network to get a single tx seems not great tbh (so I’d be surprised if most are okay with the unneeded bandwidth)

**kevaundray** 22:34
I’ll ping <@449019668296892420> and <@543900561460822016> who will hopefully ping the relevant people in their teams


### 2024-06-12

**parithosh** 10:08
I wrote an approach of history expiry for premerge data that some teams might be interested in exploring, it relies on using torrents as a source for the data. The main advantage is that it's a robust mechanism that's existed for years. 

https://ethresear.ch/t/torrents-and-eip-4444/19788

**matt.nelson** 19:00
I think for an archive use-case this is more attractive. From the Besu side we would be looking to supplement only the full node use-case, i.e. proxy requests for history of old blocks for our peers, maybe. So with agreement to drop the same history, the proof of stake full node likely wouldnt care about this information. RPC near-head, maybe, but we would likely still store the information without pruning either way. So if you're hovering near the 1 year boundary, then it becomes more akin to the archive use-case. We didn't get far in the discussion of where the line between portal <> archive nodes sit and how the use-cases would be complimentary, so cannot make a point here.

**kevaundray** 20:51
What about the usecase where you get a rpc request to fetch a particular transaction that is older than a year?

**kevaundray** 20:52
Agreed that if it’s near head, then it’s the same pre and post 4444

**kevaundray** 20:57
The full node usecase to me consists of two things ( correct me if I’m wrong):

- requests for old blocks from other nodes 
- rpc requests for particular information about old blocks like a tx from years ago

For the first one you can proxy that request to portal, for the second you currently cannot since portal only gives you historical blocks (currently) and not granular access to historical transactions. 

We were wondering if this is an issue

**kevaundray** 20:59
There’s a mitigation above for it (requires full node to maintain an index from tx to block)

So given a tx hash, full node looks in their index to see what block it belongs to, queries portal for that block, then extracts the tx they are interested in

**kolbyml** 21:12
It would be fairly easy to look up a block body, but add support to only request an individual transaction

**kolbyml** 21:13
But another thing what would likely need to be considered is how do you know the data is real

**kolbyml** 21:14
How anchor/prove this data (it is possible but what would be the associated costs)

**kolbyml** 21:18
Would the costs of providing granular transaction access be less then just requesting the block body when all is verified for validity not sure

**kolbyml** 21:24
I wonder what the time/performance difference would be compared requesting a block body for a transaction and just being able to query for the transaction directly

**kolbyml** 21:26
You would still need to request the block header then I assume include a merkle proof with every transaction

**kolbyml** 21:33
I think the play would be to request a block and specify a transaction

**kolbyml** 21:34
If that was done a proof would need to be included which would be a merkle proof of the merkle patricia trie constructed for the block headers transaction root and I assume the transaction would be 220 bytes

**kolbyml** 21:41
So stats on the sizes of those proofs in the transaction root trie would need to be done

**kolbyml** 21:43
This proof would need to be constructed on the fly so a trie of maybe 15000 leafs, I wonder how quick it would be to get a proof from that

**pipermerriam** 22:04
Worth noting that Portal has plans for efficient bulk retrieval from the network.  If this functionality is of high value to any teams that were integrating with portal we could probably deliver them in a shorter time line.


### 2024-06-13

**matt.nelson** 18:46
i would argue a full node doesn't really need to serve the second bullet here - "full" node ideally means participating in consensus or following the chain with a rolling world state (but not every world state, like an archive node).

**matt.nelson** 18:47
old blocks, yes - as full nodes store the entire chain and needs to serve segments of it to their peers (or some section of it, as Besu and nethermind have options to drop some histroy today, using checkpointing).

**kevaundray** 22:43
Oh interesting — 

- what is the status quo right now wrt requesting rpc data about historical transactions?
- does this imply that some besu and nethermind nodes will just say “we don’t have this block” if they’ve dropped the history and it is being requested by some peer?

**kevaundray** 22:48
Last question seems off because if all we had were besu and nethermind nodes, then history would eventually get lost and or it would become hard/impossible to sync from genesis


### 2024-06-19

**arnetheduck** 08:25
I've been talking a bit to <@84562395988508672> about extending https://github.com/eth-clients/checkpoint-sync-endpoints to also include sources of era files - this would allow community members to list their servers in a directly similar to how we have checkpoint sync sources - this would have sections for era1, era etc - nimbus for example stores era for the consensus layer on a server (https://mainnet.era.nimbus.team/) that we would list there just like we expose a checkpoint sync server cc <@199561711278227457> .

we're currently discussing whether this should be a brand new page, new site or a section under the current site, with a separate page being a reasonable starting point - thoughts?

**arnetheduck** 08:29
we'd link to your torrent as well there

**parithosh** 09:17
Maybe we can start with a new page in the current site (along with a rename of the repo to be more netural sounding?). If not, it should be easy to just clone the repo and have another site up.
It does sound like a really good idea to me!


### 2024-06-21

**samcm** 02:36
Yeah  agreed, I think cloning the `eth-clients/checkpoint-sync-endpoints` repo and making one for era files makes sense and is the lowest friction


### 2024-07-15

**kolbyml** 19:00
It would also be nice to have a centralized place where you can find all of the era specifications

**kolbyml** 19:00
I am going to make a era format of flat state snapshots

**kolbyml** 19:03
The usecase will be bootstrapping execution nodes from arbitrary block heights which will be useful for Portal State. I am sure it could be useful for other things as well, but that is my initial goal with it

**pipermerriam** 22:01
Reminder to EL teams about 4444s.  If it's something that you would like to prioritize I would encourage you to get started on your integrations with the Portal network in the next few weeks.  Devcon is coming and it will be highly valuable to have at least one member of your team who has dug into the Portal protocol.  We will be hosting talks and content related to Portal and there is going to be a huge difference in how much information exchange can occur if you have at least one person on your team who has done a deep dive.  Also your users will probably love freeing up hundreds of GB of disk space on their machines.


### 2024-09-29

**arnetheduck** 15:35
of interest to this group may be https://github.com/status-im/nimbus-eth1/pull/2574 - this is a tool that can take blocks from a consensus client and applies them to an execution client by asking the execution client what its latest block is and "topping up" from the cl block history database - effectively, this allows an execution client that is synced to some point in time less than 5 months ago to be synced from the consensus client, allowing it to validate ethereum blocks without needing access to the eth1 devp2p network (it's still needed for mempool and/or older history / state). 5 months is the cutoff time for honest CL:s for how long they store blocks.

one use case for this that is available in nimbus-eth1 now is to import the entire block history from era1/era files - together with this top-up, this allows "syncing" a client without it ever touching any network. it's pretty neat.

in theory, the tool should work with any EL/CL since it only relies on public rpc functions. on the el side, it simply feeds the blocks to the el via `newPayload`/`forkChoiceUpdated` as would happen during normal el/cl operation except that it starts at `eth_getBlockNumber` instead of "current consensus head".

**arnetheduck** 15:38
of course, the tool could learn to do the same by reading blocks from portal or another el, but the tool only supports the consensus REST api right now.

**m.kalinin** 15:45
With this approach catching up node would be able to not rely on the optimistic sync if it had not pruned EL transactions from the CL database. And if all clients use this approach + keeping EL transactions around utility of the optimistic sync would be reduced to syncing from scratch which is nice

**arnetheduck** 15:47
indeed - that's the aim, sort of - ie the cl could "drive" this process as well - we didn't do it initially because el:s were too buggy at the time we tested it and everyone was really convinced optimistic sync was the way to go - it somewhat relies on the el not doing stupid things when it receives a payload and in our own execution client we can define what "stupid" means and act accordingly 😉

**arnetheduck** 15:49
for archive nodes, what you technically need is an el synced up to the merge - from there, a cl archive node can "sync" it - it would be really slow, but we have some loose plans for a high-performance api as well (cc <@486477492434239488> - we discussed this in kenya at some point)

**m.kalinin** 15:55
Ideally, we shall remove blocks from devp2p and EL's database but the main obstacle with that will be JSON-RPC API

**funnygiulio** 16:26
I do the same exact thing for Caplin - the solution is to use GRPC or something like ssz over HTTP

**funnygiulio** 16:27
in caplin's case - it uses GRPC when ran as an external component, however it does not only require that but also quite a bit of refactoring of the engine api

**arnetheduck** 16:35
grpc, no thanks 😉

there are some loose plans to ssz:ify the el/cl interaction (since the source data on the cl side is defined and transmitted using ssz) - this would probably be the most natural thing to do, to minimise pointless re-encoding - what's missing as well is batching, since with the current api, you have to wait for a response before feeding the next block and so on (this is part of the "misbehaviors" that makes the approach a bit slow, when using the standard api).

**funnygiulio** 18:07
we support batching blocks - our api: https://github.com/erigontech/interfaces/blob/master/execution/execution.proto

**funnygiulio** 18:07
grpc is just something we used everywhere but I do plan to re-archittect it with a different protocol

**funnygiulio** 18:07
but that will take time

**funnygiulio** 18:08
as i said - to do it properly, you would need to refactor the engine api like i did. batching is ofc not possible with current design, and you won't have any significant benefits until client teams switch to a better serialization format

**funnygiulio** 18:18
not sure what misbehaviours means - but i think all ELs have a decent way to determine at what point the chain go bust after execution


### 2024-09-30

**arnetheduck** 11:30
at the time of the merge, the apis and error codes in particular were not well defined and differed wildly between implementations - ditto behavior on parallel  in-flight requests, already-know blocks etc - I haven't checked lately but a classic example was what should happen if you fcu to the "previous" block - rewind the chain? stay with the current head? etc.

**arnetheduck** 11:31
afair there are still error codes in there which I believe are redundant and/or not implemented the same everywhere, though again, I haven't followed up on this lately

**arnetheduck** 11:34
this is also why the tool above is so simple - it seeks to not stress any unusual code paths - that said, even `eth_blockNumber` that it relies on isn't defined for the engine api, and in json-rpc it isn't defined with sufficient precision - "latest block number" can be just about anything - ie if the el is processing some blcok (syncing for example), we want it to return the point to which the el is synced but that is not guaranteed

**arnetheduck** 11:35
in nimbus, we can control this and give `eth_blockNumber` a sufficiently compatible implementation but that doesn't guaranteee the tool works for all el:s


### 2024-10-01

**kolbyml** 13:19
>  5 months ago to be synced from the consensus client, allowing it to validate ethereum blocks without needing access to the eth1 devp2p network (it's still needed for mempool and/or older history / state). 5 months is the cutoff time for honest CL:s for how long they store blocks.
I think this is very valuable for a EIP-4444's/Portal world as it makes the EL less reliant on devp2p.

> one use case for this that is available in nimbus-eth1 now is to import the entire block history from era1/era files - together with this top-up, this allows "syncing" a client without it ever touching any network. it's pretty neat.
<https://github.com/ethereum/trin/tree/master/trin-execution>

This is exactly what I am implementing for Trin Execution. In 5 days we will have executed to LATEST - (8 to 32)k blocks using era/era1 files.

**kolbyml** 13:19
I am implementing the engine api/blockchain tree right now, so hopefully soon we can keep up with the head of the chain

**kolbyml** 13:21
<@449019668296892420> one this to note is https://discord.com/channels/595666850260713488/1285636135770521633 this proposal might invalidate this method of syncing? so maybe that is something which should be discussed. I am not 100% sure so it would be nice to have an extra pair of eyes read it

**kolbyml** 13:22
Our goal with `Trin Execution` is to fully switch from `devp2p` to `Portal Network's`, which should enable a more flexible client's to be built instead of the following the rigidity of `devp2p`

**arnetheduck** 14:41
yeah, that's sort of what's happening in nimbus as well (it's part of the reason we started working on portal to begin with)

**arnetheduck** 14:42
one thing that stands in the way of that is actually that portal does not host the cl part of blocks which is a bit of a bummer

**arnetheduck** 14:45
that would be helped by the above proposal, but oh boy that's a lot of moving parts and complexity that we're introducing where any one missing part will sink the whole, more or less

**kolbyml** 14:53
Why would that be needed if you need to run a CL client anyways?

**arnetheduck** 14:54
5 months is still a lot of data

**kolbyml** 14:56
With Portal you would only need to get the last 8192 blocks from the CL, the rest can be retrieved from the Portal History Network. (If you are running portal without a CL for latest history you would use the Portal Beacon Network, which is just a consensus light client network*)

**kolbyml** 14:57
You could look up the last 8192 blocks from Portal*, but you would need to run some CL client still

**kolbyml** 14:57
So I think it would just be easier for a EL to get them from the CL client

**arnetheduck** 14:57
well, the point is more that if you want to recreate the CL part _also_ (for example to recreate cl archival)

**kolbyml** 14:59
Would that usecase even be useful for an EL client?

**kolbyml** 14:59
Or just helpful for people wanting lighter CL archival access?

**kolbyml** 15:01
If you don't mind me asking what are the use cases for an archival CL node? (I haven't done much research into the CL yet other then some basic understanding)

**arnetheduck** 15:02
lighter client overall, fwiw - ie the sum of el and cl

**arnetheduck** 15:04
historical balances of validators is the most obvious one, as well as being able to recreate the consensus state, just like on the el side

**arnetheduck** 15:05
it's just like on the el side - if you're satisfied with what's in the state, you don't need blocks really (so by extension, you don't need portal in its present shape) - a snapshot of the state will do

**arnetheduck** 15:09
on the cl side, we happen to have developed a crappy out-of-band method for copying the state from one client to another, made possible by its (relatively) small size, and we keep hoping that nobody will notice how easy it is to mitm this process - on the el side, this is snap sync more or less which isn't as easy because of the size of the state and it can't be mitm'd because the el outsourced security to the cl - but as an el, once you have a state, you scarcely need the blocks.. 

if you're running a validator for example, you don't need them at all _except_ to serve the common good

**pipermerriam** 15:32
Hosting CL state on portal would be a very manageable undertaking, it would just need someone to specify the use cases and access patterns.  Data sizes are really easy to manage.  I will be surprised if we don't do this in the next 2 years.

**kolbyml** 15:39
Could you explain what you mean by `you don't need portal in its present shape`. By the same logic you could say you don't need devp2p then too no?

**arnetheduck** 15:47
state is trivial (it's fairly small) - it's the block history we want to get rid of

**arnetheduck** 15:49
indeed - or rather, you need devp2p for the mempool, but not for block history - that's the point I made above: by syncing the el from the cl, you don't need the eth/68 (or portal or whatever) network for block history and your el can be fully offline

**arnetheduck** 15:50
the world as it exists today is that 90% of blocks are not built by the el so you can run an el juts for validation purposes without it ever connecting to devp2p and it works just fine - what you end up not having is a backup strategy in case your mev provider goes down

**arnetheduck** 15:52
the cl state provides mainly two things:
* validator registry - their balances, pubkeys, withdrawal addresses and so on (grows with validator count, majority of data is here)
* some random metadata like 8k historical hashes and some bookkeeping for randomness - this is constant-sized

for a cl to operate, it de facto needs the whole state all the time, but this is mostly fine, ie last I checked it hovered around 200mb of data..

technically we don't need metadata about exited validators but there's no way to get rid of it in the current version of the spec

**pipermerriam** 16:06
The historical summaries proofs are part of the data that I'm aware of that we care about the most.

**kolbyml** 16:33
Portal will adopt some kind of transaction gossip or mempool network. I heard it would be useful for stateless verkle clients


### 2024-10-26

**pipermerriam** 14:52
Here is the info on the Eip4444 & Portal session for ACD workshop that's coming up at devcon. 

https://notes.ethereum.org/@pipermerriam/B1MNS2Ry1x/edit

If you are an EL team who is doing to be integrating with Portal to accomplish 4444s  please take some time in the pre-reading so that we can have an informed discussion. 🥳


### 2024-10-27

**pipermerriam** 17:02
<@687974325072035882> this is you yeah? 

https://x.com/giuliorebuffo/status/1850564869503742440?s=46

I'm curious how one would be able to find the content they are looking for in this type of network?  Suppose I want block 1,000,000.  How would I go about finding the node that has it?

**funnygiulio** 17:02
just rotate peers and check the bitlist

**funnygiulio** 17:02
like

**funnygiulio** 17:03
this is what we do on CL for attestations

**funnygiulio** 17:03
this is a very basic network rotation

**funnygiulio** 17:05
say you have 64 max peers okay? you are at 64 and you want block 1 million, this is in bit 11 or whatever, now go to query your peers bitlist until you find one with that bit set to 1. if you find it, query, if not you disconnect some peers and use the discovery until you find some N peers with that bit set to on

**pipermerriam** 17:05
So enumerate the whole network until you find the peer that is advertising the right bitlist?

**funnygiulio** 17:05
yep

**funnygiulio** 17:05
this is not anything new btw

**funnygiulio** 17:05
it is already how CL works with attestations

**funnygiulio** 17:06
then you have supernodes like in peerdas that keep the entire history and always return 11111s

**pipermerriam** 17:14
Seems like there would be issues with nodes having a full connection pool? Does this happen much? 

Seems like in a growing network this solution would hit scaling problems. Long enough history and large enough network and discovery of the necessary peers becomes cumbersome and difficult.

**funnygiulio** 17:14
pppft idk, did not really think much but it depends how much history you plan to store per node

**funnygiulio** 17:15
like with 100k long shards and say 2 shard peer node, right now with 20mn block. you have a 1% chance that one node has the shard you want

**funnygiulio** 17:15
if you make it 1 million that grows to 10%

**funnygiulio** 17:16
and 10% is a lot - it means that if you have 64 peers, you are almost guranteed to have any shard

**funnygiulio** 17:16
i mean 1% is still not horrible btw

**funnygiulio** 17:17
if you make the math it should be more than enough even at 0.5%

**funnygiulio** 17:17
it is all a matter of probability distribution really

**funnygiulio** 17:18
if you pick your shard with a uniform probability distribution then it does not matter how big your network is. probability is probability

**funnygiulio** 17:19
the actual issue is big enough history which theorically could "dilute" the amount of shards, but for that to be significant it is a loooong way. and still an improvement over "all nodes keep history" approach

**funnygiulio** 17:21
btw this is already proven to work - IPFS and Bittorent works like this at fundamental level and there is plenty of research on the effectiveness of this too, just google it. i am not sure however, what core-devs were saying when <@226589605816696832> was shilling the approach (nor do I care and have a say in it as Erigon has 4444s figured out already)

**kolbyml** 18:09
IPFS uses DHT’s like Portal to find the content. Bittorrent use DHTs to find the node which contains a list of peers for that content

**kolbyml** 18:10
Most of a Portal implementation is copy paste from a Discv5 implementation

**funnygiulio** 18:10
what I am saying is that choosing a shard at random is a used and well-understood approach

**funnygiulio** 18:11
then yeah i mean discv5 shard discovery is the most obvious thing on this earth for doing history sharding. if i had to close myself in a room for 1 day to fix the history growth problem, this would be my first intuition (kind of surprised nobody thought of it of doing it directly in the EL subnet-style)

**kolbyml** 18:13
I think one of the selling points of Portal is not needing to download the whole header chain to validate data is valid

**funnygiulio** 18:14
pft, not even all of it if you get smart about it

**funnygiulio** 18:14
if each one million block you embed an hash in the client you can use that hash to reverse download the chain

**funnygiulio** 18:14
it requires one pr every 2 months per client

**funnygiulio** 18:15
idk - eth is a very specific use-case so 99% of the problems in general purpose protocol do not appear here

**kolbyml** 18:16
That doesn’t avoid needing to download tons of headers if you only want to access 1 block

**kolbyml** 18:17
You no longer have to download 21m

**funnygiulio** 18:17
i mean history is avaiable though

**funnygiulio** 18:17
so no wait this is wrong - history avaiability is a different thing than proving it. proving history is not difficult just use the historical summaries cl-side

**funnygiulio** 18:18
verification has been fixed already - it is history avaibility the issue imo

**kolbyml** 18:18
That is only for Capella onward

**kolbyml** 18:19
The historical summaries don’t include the proof

**funnygiulio** 18:19
pppft idk - header chain is not big and honestly lightclients will need headerchain probably

**kolbyml** 18:19
They are block hashes you can prove to

**funnygiulio** 18:19
in anycase - header chain seems like a non-isuse

**funnygiulio** 18:19
then idk - feel free to disagree

**kolbyml** 18:20
It just kind sounds like your naming history accumulaters off without reading how they are used

**kolbyml** 18:20
Portal remove this need

**funnygiulio** 18:20
i mean - this sounds like a non-issue

**funnygiulio** 18:21
it sounds like we are making a big deal out of nothing

**funnygiulio** 18:21
like 500MB of history growth is fine

**funnygiulio** 18:21
like idk ram gets cheaper than that over each year lol

**kolbyml** 18:21
Over what period?

**funnygiulio** 18:21
1 year

**funnygiulio** 18:22
just take current 8 GB and divide by 11

**funnygiulio** 18:22
each header is fixed in size too

**kolbyml** 18:22
History is not only headers

**funnygiulio** 18:23
ugh - there is a difference beetwen bodies and headers

**funnygiulio** 18:23
a body is txs which 99% of history

**funnygiulio** 18:23
if you can shard those it is enough

**funnygiulio** 18:24
also full nodes can get smart about it too a little bit

**funnygiulio** 18:24
as long as I can get history... imo, it is enough


### 2024-10-28

**pipermerriam** 15:19
How do you establish a stable distribution of data over time.  Nodes come online today and pick a random seciton of history to store.  When new sections from the head of the chain move out of everyone's storage you need them to be stored in this random distributed model, but all of the online nodes already picked some random subsection of the history when they came online....

**funnygiulio** 15:27
I mean the last shard need to always be stored until completed

**funnygiulio** 15:28
It is called principle of data locality

**funnygiulio** 15:28
Or you can make the distribution uneven and always keep last n shards

**funnygiulio** 15:28
Like 2 shards of 500k blocks is like 3 months

**funnygiulio** 15:30
Or I mean you can just not online prune history - which is probably fine

**pipermerriam** 15:30
BTW, I don't expect that you can't come up with a solution for this.  We did.  It's solveable.  Maybe the meta point that I want to make here is that when you solve for all of these problems, the shape of the solution is likely to be....  Portal...  My impression of your tweet is that it casts portal as un-necessarily complex.  It sort of says: "look at how easy it is to solve this problem", and on the surface it seems like a nice solution... but when you dig into the problem there are lots of hidden problems that aren't solved.

**funnygiulio** 15:31
I mean that is a tweet

**funnygiulio** 15:32
I do think it is easy and probably won't replace portal fyi

**funnygiulio** 15:33
Portal is a source of information, so what I said there is that you can probably do with much more ease

**funnygiulio** 15:33
And I mean - I am not wrong I think

**funnygiulio** 15:34
But I do not think it jeopardize your efforts nor it discredit it, and also do not take what I say on X seriously, I even made a tweet saying I came up with the idea while sitting on the toilette. All I write there is satire and in exaggerated tone

**pipermerriam** 15:35
Fair, for those of us luddites who refuse to twitter, the UX will only let us see single things and doesn't even give us replies or the ability to click around and see context.

**funnygiulio** 15:35
i mean if you check my X account, it is a poisonous wasteland

**funnygiulio** 15:36
like eastern european teenager level of brainrot

**funnygiulio** 15:37
also X by itself is a cesspool of stupidity, I use it only when I want to say somethig stupid reallly badly :D


### 2024-11-14

**yorickdowne** 06:15
Probably fits best here.

I chatted with the Nethermind team during Devcon, re timeline for pre merge history expiry. 6-10 months was floated.

I have looked at my Besu node, and while that's not very scientific, this is the disk size growth (state and history both) I see there: Roughly 8.8 GiB a week.

At its current size (this is a "generous" 1.9TB Samsung DC drive), I'd be down to 100 GiB free ("operator gets nervous" levels) in July 2025. Latest August 2025. A 2TB drive (not as generous) may add 30 GiB, so maybe another 3.5 weeks. Same general timeline.

Geth is very similar.

That means 6-10 months for history expiry is cutting it close. At 10 months we're in September and most home stakers will likely have upgraded. 6 months gets us into May; that would be cutting it close but still in time.

Nethermind uses less space to begin with though, so if I'm assuming the same general growth on a freshly pruned DB, a Nethermind node may have 9 months before it has no gap between pruning runs (assuming auto prune runs at 350 GiB free), and more if Path lands by then.

If we want to enable home stakers to choose any client combo and have them fit into 2TB drives, then history expiry by May 2025 would be amazing.

**sky.cactus** 06:42
> At its current size (this is a "generous" 1.9TB Samsung DC drive), I'd be down to 100 GiB free ("operator gets nervous" levels) in July 2025. Latest August 2025. A 2TB drive (not as generous) may add 30 GiB, so maybe another 3.5 weeks. Same general timeline.

Does this "operator" use the host for anything other than a single Ethereum client?  100GiB is all that is left for OS and all other software?

**yorickdowne** 09:45
That’s from a running node, so it’d be an Ethereum node with OS etc, 100 GiB free after CL, EL, host OS, &c.

Hence “unscientific” … I just looked at one of my Ethereum full nodes

**sky.cactus** 10:05
Not a multipurpose host though, just OS + Ethereum clients plus a bit of overhead for infrastructure (docker or whatever other tools you are using).  Definitely not a "personal (multi-purpose) computer" at that point.  😄

**yorickdowne** 10:32
Absolutely, dedicated to just being an Ethereum node


### 2024-11-17

**pipermerriam** 05:11
Working on a formalized announcement with everything written down in a document... but we have reached an agreement across all client teams to drop pre merge bodies and receipts on may 1st 2025.

**sky.cactus** 05:14
There are going to be some "decentralized" apps that will break with this, probably a good idea to use it as an opportunity to tell app developers that unlike storage, receipts are not forever and if you want to store something permanently on-chain you need to use storage.

**pipermerriam** 08:59
This won't necessarily mean that JSON-RPC can't or wont return this data.  Each client will be free to implement this as they please.  I expect the common routes will be:

- Return error on missing data
- Fetch data on demand from Portal for those that participate in that network.
- Ability to run client in "full history" mode, pulling a full history of block data to disk from either ERA, portal, torrents, etc.

This change is meant to be focused on the DevP2P layer.


### 2024-11-19

**siladu** 10:56
For Besu, if we drop pre-merge blocks you should expect to save ~490 GiB. Slightly less if headers are retained. For reference I believe the pre-merge era1 file is ~450 GiB

**yorickdowne** 11:26
Amazing. 490 GiB or so gives us at least a year of leeway. Potentially time enough to get full 4444 working by May 2026

**yorickdowne** 11:33
Or at least more history expiry to kick the can further down the road 🙂

**pipermerriam** 18:10
<@543900561460822016> I believe you are the author of all of the relevant EIPs.  Which EIP should we use for this?  What can I do to help get it updated to reflect the current plan?


### 2024-11-20

**siladu** 01:41
Would like to gauge client teams' sentiment about also dropping pre-merge headers by May 1st. Doing so would make implementation much simpler for Besu.
IIRC, only geth had a desire to keep pre-merge headers to help with sync?

**funnygiulio** 08:03
I think headerchain is inherently useful because if you can prove it, you can prove bodies too

**pipermerriam** 14:22
Here is our current notes on the 4444s decision and path forward.  Corrective or constructive edits welcome: https://hackmd.io/Dobc38YVQ1qmbbyI6LcFqA

**funnygiulio** 16:46
I think adding a potential rediscussion of actually implementing 4444s after may 1st is good. just to have it on paper

**funnygiulio** 16:46
also <@552133098075193354> you may need to update that calendar for may 1st :P

**suburbandad_** 22:45
Do all consensus clients currently implement deposity trie sync functionality today?  For example, if besu drops pre-merge history ahead of May 1, like behind an experimental feature flag, would all the consensus clients be able to sync deposits up to near-head?  And is it enabled by default?

We would like to begin testing ahead of pectra and eip-6110 but want to be sure deposits pre-merge will be generally available for all the consensus clients.


### 2024-11-21

**pawandhananjay** 05:09
we have the ability to snapshot the deposit contract tree and export it according to https://eips.ethereum.org/EIPS/eip-4881
few of the checkpoint sync servers serve the deposit tree snapshot along with the state

**gfukushima** 08:26
teku also implements it

**nishant0** 09:16
We have the ability to export it but importing a snapshotted deposit tree might be a bit more work. It worked the last time we experimented it but would need to double check for it. Do we know when all ELs are dropping history ?

**nishant0** 09:18
>  deposits pre-merge will be generally available for all the consensus clients.
how it works is that the actual pre-merge deposits will not be available if ELs drop history. Just the deposit tree is accessible.

**pipermerriam** 10:46
May 1st is the current time line for dropping pre merge bodies and receipts


### 2024-11-22

**abcoathup** 01:03
Phase 1 timeline is May 1, 2025?  Currently showing as 2024 in the doc.

**pipermerriam** 01:18
2025

**inspector.butters** 23:56
<@364458974906548225> this is open to edit by anyone and the link is shared on the "Week in Ethereum News" newsletter


### 2024-11-23

**funnygiulio** 13:08
Real q here is: isnt this not even a formal announcement

**funnygiulio** 13:08
It is like a draft

**pipermerriam** 13:54
Looks like we're playing fast and loose. Document has been made read only. I don't think we can get the toothpaste back into this tube.  😬.

**yorickdowne** 13:56
“Put the cap on. cut the end off with sharp scissors. Use a spatula to put the toothpaste back in to the back end of the tube. Clean and dry (inside and out) the cut end.

Use a hot iron to reseal the back of the tube.”

**yorickdowne** 13:57
Quora delivers


### 2024-11-24

**funnygiulio** 16:53
btw can we post this on the ethereum website? or at least some more decent website? I do not think the vast majority of people will read a random hackmd - I think this is important and should be pushed to people's faces (especially RPC providers) to at least review

**pipermerriam** 16:56
I'll see about getting a more external facing write up of this posted somewhere appropriate for such things

**funnygiulio** 17:04
yeah - I think this deserve a spot on the Ethereum blog. I think we need to warn people ahead of time properly


### 2024-11-25

**jason.carver** 15:54
<@543900561460822016> how do you feel about repurposing https://eips.ethereum.org/EIPS/eip-7639 to match https://hackmd.io/Dobc38YVQ1qmbbyI6LcFqA ? I can make a PR to update it if you like

**lightclient** 15:57
are there other changes beyond saying only bodies and reciepts will be dropped pre-merge?

**pipermerriam** 17:26
Yes, Setting May 1st, 2025 as the date that clients no longer need to respond to queries for bodies/receipts

**lightclient** 17:26
may 1st wouldn't go in the EIP, we would just say separately that we will activate the EIP by then

**pipermerriam** 17:26
Got it, then no, should just be to specify that it is only bodes/receipts that the EIP applies to

**lightclient** 17:27
but honestly I don't think that is a great activation mechanism, because many people only update their clients for hard forks. so i think it would be a lot better to say with pectra we will activate the EIP

**pipermerriam** 17:27
I don't have a strong opinion on the exact activation mechanics.

**timbeiko** 21:41
We'll hopefully be shipping Pectra before May --- is there a way to align the dates here?

**lightclient** 22:41
i think clients need to serve both the new wire protocol not server history as well as the current wire protocol. you get good adoption of this and then you can start making client releases where they actually don't serve history at all and they can finally prune.

if you jump straight to starting clients by default not having history, you will have a bootstrapping issue because there will be very few nodes who actually update immediately for the new release


### 2024-11-26

**milos88** 02:43
> if you jump straight to starting clients by default not having history, you will have a bootstrapping issue because there will be very few nodes who actually update immediately for the new release

I would say this depends on the actual implementation. Clients that use Portal Network don't necessarily relly on other execution clients being part of the network (since there are other portal network clients already on the network that serve the data). My understanding is that reth will go with some centralized solution as the first step, so it shouldn't have bootsrapping issue.

Of course, we should make sure that there is an agreement between teams on this and make sure that everybody is ready when changes are activated.

**lightclient** 12:20
this really has nothing to do with portal

**pipermerriam** 15:56
Can you elaborate on what bootstrapping issue you are thinking about? It's it simply about having the new wire protocol live on the network so that when a client comes online there are other clients with the compatible new protocol already live and ready to accept connections?

**lightclient** 17:22
yes

**pipermerriam** 18:32
This makes sense. Seems clients could activate the new wire protocol anytime between now and then as long as they retained the old one until the agreed upon drop date.

**lightclient** 20:31
yep exactly


### 2024-12-05

**pipermerriam** 20:53
Cross posting here.  Would like client team feedback on whether we should bump the `eth` protocol version

Argument for and against bumping will be aggregated here: https://notes.ethereum.org/M41Oj3WyRVSC36Rr0c-Tjg

I believe <@&688101493978562687> had some opposition which I don't feel confident enough in my memory to accurately write down, so it'd be helpful if someone from that can provide me with a write up of their stance.

Those that plan to pursue EIP-7801 based solution, it would be nice to know if the proposed ideas in the document are acceptable solutions.


### 2024-12-06

**yperbasis** 09:56
Basically I object to having `eth/70`/EIP-7801 for clients that keep serving a shard of historical blocks and `eth/71`/EIP-7639 for clients that refuse to serve any pre-merge historical blocks. That creates a bifurcation/fork in the protocol. My point is that `eth/70` should be made generic enough (and perhaps it is already) so that a node using `eth/70` can say explicitly which shards (if any) of historical blocks it serves. And we abandon `eth/71`/EIP-7639 and all clients use the generic `eth/70` instead. cc <@687974325072035882> <@226589605816696832> <@543900561460822016> <@524738020033691659>

**funnygiulio** 09:58
Yes - i am also on board with this. Current eth protocol is kind of an extension of it but just with 1 big shard anyway

**funnygiulio** 09:58
Its not like you need to support anything but the handshake format

**smartprogrammer** 10:50
We are removing eth/70. 7801 will not be in the eth protocol. We are making it its own subprotocol. And eth/71 will be become eth/70
This way noone serves history on the eth protocol after eth/70 and everyone who wants to serve history just use etha subprotocol

**smartprogrammer** 10:50
I understand the confusion

**smartprogrammer** 10:51
Ill be ammending 7801 to accommodate the above

**funnygiulio** 11:04
this is also good - but i do not see a reason why client not wanting to implement the system just not implement the handshake - really it is just an handshake

**funnygiulio** 11:05
like you want to keep all blocks until merge? cool, just advertise yourself to do so - i do not see why that is a bad thing for geth or others tbh, it seems actually quite beneficial

**smartprogrammer** 14:46
Would appreciate feedback on this PR to 7801:
https://github.com/ethereum/EIPs/pull/9099/files

**lightclient** 15:22
If I understand correctly, this kinda enforces us to implement the protocol that we generally do not agree with. It was the reason for archive nodes to create the new subprotocol `etha` to begin with? We don't currently plan to implement the historical bitlist

**smartprogrammer** 15:51
Can you rename 7639 to be eth/70 please 🙏

**lightclient** 15:52
yes 👍 thanks

**yperbasis** 16:19
I'm OK'ish with moving EIP-7801 into a sub-protocol like `etha`, but to my mind it's generic enough to accommodate your approach and is a superior solution to EIP-7639. If we keep EIP-7801 as `eth/70`, you can return zero `blockBitmask` for nodes that decide not to store any historical blocks.

**lightclient** 16:21
in my mind it is not about "can 7801 provide the same functionality" it's "can i find a 7801 node that provides the data i want"

if the network in inundated with nodes that only serve pre-merge history (and in the future maybe on ~3 months history) then it will be more difficult to find peers who actually serve what you want

**lightclient** 16:23
this was our critique of the approach from the beginning. if other client prefer that approach it's fine, but we would rather be on a separate protocol where we have good expectation from all peers that they have same history

**lightclient** 16:23
<@194432762315407360> if you disagree please let us know

**funnygiulio** 17:40
Just implement the handshake

**funnygiulio** 17:40
You dont need 99% of the eip

**funnygiulio** 17:40
Just an extra field and life is easier for everyone in general

**funnygiulio** 17:40
Then you can just disregard the rest of the EIP

**funnygiulio** 17:41
In general knowing what nodes has what data is good

**funnygiulio** 17:41
So that is at least something desirable

**funnygiulio** 17:43
Its just an advertisement for others then you can ignore what others have and go your merry way

**lightclient** 18:26
Like I said, from the beginning we didn't want to be on a protocol with heterogenous history requirements. So it's not a simple "just impl the handshake"

**pipermerriam** 18:43
I think this fits into the same category as Erigon not being interested in implementing Portal.  Similarly, those doing 7801 should not impose any part of it on those that don't wish to pursue that solution.

**pipermerriam** 18:46
DevP2P has subprotocols.  You can and should implement 100% of the functionality that is needed for 7801 in that subprotocol and keep all of it out of the `eth` protocol.

**funnygiulio** 20:00
Sure - it would have just been simpler

**funnygiulio** 20:01
Completely in your right to be allergic to it in the same way i am allergic to portal


### 2024-12-07

**smartprogrammer** 19:48
Given the outcome of this convo, it seems we have to go with this PR:
https://github.com/ethereum/EIPs/pull/9099/files
Please feel free to give it a review 🙏

**funnygiulio** 21:50
Yes thank you


### 2024-12-09

**robocopsgonemad** 17:53
> if the network in inundated with nodes that only serve pre-merge history (and in the future maybe on ~3 months history) then it will be more difficult to find peers who actually serve what you want 

yeah, this point resonates with me. having a bitmask of what nodes offer is kinda helpful, but I can't really navigate that with any intent for what blocks i want. i'd just be scanning through peers till i luck onto a bitmask that has the history i want/need

**funnygiulio** 21:20
LGTM


### 2024-12-10

**pipermerriam** 17:23
Here's the current summary of things that I'm currently planning to present in the next Execution layer call to update on 4444s rollout plan.

- https://eips.ethereum.org/EIPS/eip-7639 will proceed as-is
- https://eips.ethereum.org/EIPS/eip-7801 has been updated to make the protocol fully isolated from the `eth` protocol
- Nethermind and Erigon are proceeding with 7801
- Geth, Nethermind, Besu, Nimbus, EthereumJS are proceeding with Portal

<@543900561460822016> has stated that using a specific date (May 1st 2025) is an undesirable activation mechanic.  I think the main reason behind this was that many users don't update other than at fork boundaries.  The two obvious options seem to be:

- Keep the May 1st 2025 activation date for 7639
- Bundle 7639 into pecra and have it activate with Pectra
- <other suggestions here>

Who's got an opinion on this?

**arnetheduck** 21:37
+1 coativate with pectra or pectra + 1 rather than some arbitrary date - that said, probably doesn't matter _too_ much - our plan roughly is to provide emulate eth/68 support of deep history via portal anyway until it's clear things have settled - adding the cutoff is almost _more_ work than just serving it like that, but we'll see how it pans out.
+1 keep 7801 entirely separate from `eth` (version numbers are not a good mechanism for optional features)


one more point that I think we should have ready _before_ that date:
* fork https://github.com/eth-clients/checkpoint-sync-endpoints as `history-endpoints` where we can keep a directory of community servers serving era(1) files - this is on my eternal todo list and a low hanging  fruit that I'm happy to provide help with should someone want to beat me to it


### 2024-12-11

**smartprogrammer** 07:23
I think Besu and Reth are also proceeding with 7801 but Reth is not confirmed

**funnygiulio** 14:43
for the beta of erigon 3.0 I am thinking of doing the expiry early to avoid further pain in development. also since it is a beta there should be no issue. i post this here so that people can post concerns which I may or may not consider in my final decision. I am still pondering so all input is welcome. this would mean that Erigon would do the expiry 3 months earlier in a stable release as we are aiming to release v3 pre-pectra

**smartprogrammer** 15:38
I think we shouldn't jump the gun, the idea here is we have an agreed date on when nodes can start dropping history so all clients drop them at the same time and we have a homogeneous network when it comes to history.  Previously, nethermind had barriers that drop history and we changed this to not drop so we can have a healthy network

**funnygiulio** 15:40
meh its not like everyone will erigon v3 on launch

**funnygiulio** 15:40
its just to amortize my pain that is all - also i dont buy this really because it is beta software anyway. and nobody will die if we have 2 months of no pre-merge history.  i only look at practical downsides if anything, stuff like "it is a lazy approach" are moot reasons imo. we have the okay from our other partners and i do not want ethereum to be a blocker tbh

**pipermerriam** 16:19
Responsible client design would be to continue serving history over `eth/XX` (the one's that expect it) up until the agreed upon drop date.  Anything else is tragedy of the commons, running forward with a client behavior that is *ok* if only a small number do it, and is problematic if everyone does it.  If the behavior isn't universalizable, it should be locked away behind an experimental flag that requires explicit opt-in.

**pipermerriam** 16:22
Alternatively, you can drop DevP2P entirely, join the Portal network and bask in a world where client have total control over how much data they want to store 😉

**funnygiulio** 16:22
I already have that

**funnygiulio** 16:22
In forms of torrent

**funnygiulio** 16:22
But anyway i dont buy this for beta software

**pipermerriam** 16:23
I think it's fine as long as the beta requires explicit opt-in to install and won't auto-install/activate on the normal usage path

**funnygiulio** 16:24
I mean our website point to our stable

**funnygiulio** 16:24
If you opt to beta, you opt for beta behaviour

**pipermerriam** 16:25
cool, I think that is an acceptable thing to do (enable in beta).  My statement was meant to be a general rule, not condemnation of your plan, but I see how it wasn't clear.  I think all clients need to get a working version of this in some kind of beta/experimental released sooner than later

**funnygiulio** 16:25
Yes totally

**pipermerriam** 16:32
Still need feedback on the activation mechanics for 4444s from Erigon, Besu, Geth, and Nethermind.

- 🅰️ Date Based: May 1st 2025
- 🅱️ Fork Based: Pectra...
- Other (ideas?)

**smartprogrammer** 16:50
We are not sure that we will be dropping history from existing clients, but we might add a flag (in a release after May 1st) that would drop premerge blocks on startup as we tend to not like to force certain behaviors on our node operators. Also, in the case of node maintaining the full history, their bitmask for 7801 would be full of 1s. I personally will run my node with history until i cant do so (I have 4 TB)


### 2024-12-12

**robocopsgonemad** 17:25
pointed question: does EIP-4444 require coordination or not?

**funnygiulio** 17:50
My opinion is that whoever can go ahead with it should do it but I find myself in disagreement with everyone

**daniellehrner** 19:16
What’s the point of agreeing on a date if we are not sticking to it?

**funnygiulio** 19:32
i never wanted to agree on anything - we can also choose not to agree on it - that is my point

**funnygiulio** 19:32
personally i would just go for eip4444s immediately

**funnygiulio** 19:32
but that is just me

**lightclient** 19:40
i mean you can, i think all we're asking is that you don't stay on the eth protocol if you're not going to actually have the data it requires

**funnygiulio** 19:48
that's not what is being asked nor said there - as i just said it is just me thinking it should be fine. happy to comply to avoid conflict

**funnygiulio** 19:49
a question was asked and i simply answered that i personally do not care - but i am just a minority (aka. my opinion is insignificant here)

**funnygiulio** 19:54
refering to this btw

**funnygiulio** 20:11
as of now we are more inclined to make it useable under a flag like <@364458974906548225> suggested - which is  already the case in our new major release version


### 2024-12-13

**pipermerriam** 15:11
Might help if you were to distinguish which statements are being made as "you" the individual and what things are meant to represent the Erigon team's views. I have generally been assuming you are speaking for Erigon....

**funnygiulio** 16:02
me

**funnygiulio** 16:02
this is a "me" thing

**funnygiulio** 16:02
this is 80% what erigon will do

**funnygiulio** 16:02
not finalized yet cc <@364458974906548225> - I like your suggestion because it (at least) helps us doing the necessary dev work and testing it

**funnygiulio** 16:15
btw - I feel the context here is a bit different - If you remember I said this same thing in Bangkok during our discussion (specific to 4444s) aka. that the best way to push it is let people do it. I have re-read the chat and have realised that it might be linked to my previous statement. I thought it was a question on its own 😅 (and still not sure if it is not) so I just gave the same answer of back then

**pipermerriam** 17:53
I think answering a few of these questions about specifics is the path to "letting people do it" and I'm in full agreement, that letting clients move forward is the fastest path to getting 4444s activated. I think having relatively clear answers on the protocol specifics is the thing that unblocks clients from moving forward. Things like whether the "eth" protocol number is being bumped (i think it should be) and like whether 7801 is gonna be fully isolated (looks like it will be). And last one here is the activation criteria for this stuff moving from experimental to on-by-default... which i still need opinions on.

**funnygiulio** 18:25
will just leave mine (not erigon's): may 1st +/- 2 weeks you can drop it and that is the only condition. I think if it is fine if some clients do not want to have a way to keep history


### 2024-12-14

**draganrakita** 15:07
> Keep the May 1st 2025 activation date for 7639
I dont think there is a need for activation of `eth/70` (EIP-7639) version. Client can start supporting it even today.  What it needs to be decided is when by default to drop `eip/68`, before that it make sense to add flag.

**funnygiulio** 15:20
I dont support the eth/70 either. Mostly because it is kind of useless as 1) you cannot enforce the protocol 2) No real benefits even if you could

**pipermerriam** 22:37
I've highlighted the arguments for bumping the version here

https://notes.ethereum.org/M41Oj3WyRVSC36Rr0c-Tjg

There are benefits but it is ultimately up to the client teams to decide which path forward will be agreed upon. Let me know if there are other arguments that you would like to see captured in that document (either for or against)


### 2024-12-15

**draganrakita** 08:32
I do support `eip/70`, it seems logical thing to do, what i wanted to say is we dont need a activation date for it.

**pipermerriam** 18:03
This seems correct. Not needing a specific activation for it. 

Inversely, I think what this is is the date in which clients are allowed to stop supporting the previous versions... which according to the decision will default to being may 1st, 2025


### 2024-12-19

**smartprogrammer** 14:39
i personally dont have any preference on bumping the version. it makes no big difference imo. i am a bit leaning towards bumping the version to indicate not serving history because i dont like the fact that without it we will get empty responses from nodes when trying to get history from nodes that dont have it.

**pipermerriam** 14:39
Proposed ENR solution seems like it should only be considered if there's a client team that is asking for it

**pipermerriam** 14:40
The argument for version bump of the `eth` protocol version is captured here: https://notes.ethereum.org/M41Oj3WyRVSC36Rr0c-Tjg

**lightclient** 14:40
<@194432762315407360> let us know if you think we should not serve eth/69 and eth/70 in parallel with pectra. My thought was that it makes a nicer transition while people are upgrading their clients, they don't accidentally connect to clients who do not intend to serve data. I think we can also just do it within eth/69 and either make empty response or disconnect from the client if they make a request for history that is out of bounds what is being served

**pipermerriam** 14:41
Rolling out bumped version of `eth` protocol that DOES NOT serve history can be done quickly, without actually dropping the underlying data and in my opinion, should be tested and rolled out in conjunction with pectra

**draganrakita** 14:42
Bumping `eth` version makes sense

**pipermerriam** 14:44
Actual drop of the data can be done later/closer to the May 1st 2025 date.  This plan gives each client team their own agency to implement this on their own timelines as well as a forcing function to ensure that each client team removes their client's need for history by the drop date, thus allowing everyone to drop this data.

**.fjl** 14:44
it's OK for me to bump the version if you guys want

**.fjl** 14:44
I'm not strongly against it

**.fjl** 14:45
just wanted to voice my concern that I find it a bit pointless

**.fjl** 14:45
on a related note, we should figure out the eth/69 rollout

**.fjl** 14:45
I'll work on that in Jan 2025, update the spec etc.

**.fjl** 14:48
there were some left-over concerns with eth/69, which we have been discussing internally in go-ethereum, and that's why it hasn't been shipped yet

**.fjl** 14:48
in particular, it introduces a weird non-standard encoding for typed receipts that is unnecessary

**.fjl** 14:49
so I raised the proposal internally to decouple eth protocol receipts encoding from the consensus encoding

**.fjl** 14:50
the encoding of typed receipts for tree hashing is stupid and expensive for no good reason, so I'm happy for the opportunity to remove that on the wire protocol

**.fjl** 14:50
it feels like it's time to bring back EL networking call

**.fjl** 14:51
we haven't really been doing these calls because there was always so little to discuss, but history expiry seems like a very good reason to bring it back

**pipermerriam** 14:51
It's on Mondays at 1630 UTC, it's called the Portal Network Implementers call <:crazycry:932693133546889216>

**arnetheduck** 14:54
(my comment from acd): the eth/70 protocol feels pretty unnecessary - clients just stop responding and that's the end of the story - anyone trying to sync will deal with them as with any other peer that is not giving you data: move on to another peer

**arnetheduck** 14:56
there is literally no difference in action I have to take if I want to download deep history - "client doesn't have eth/70" or "client didn't give me the data"  are practically equivalent as far as decision points go

**arnetheduck** 14:58
eventually, nobody will even try - the quality of serving / getting deep history goes down _proportionally_ with upgraded clients that use a different mechanism - eth/70 (and discovery flags) in that sense is a solution looking for a problem

**arnetheduck** 15:00
we've done this rollout on the CL side this way already - it worked pretty fine - initially everyone was serving from genesis - nowadays history is limited to 5 months with some random archive nodes here and there

**arnetheduck** 15:02
"find archive peers" is not the bottleneck regardless, if you want to download full history from network - whether it takes 10s or 1 minute doesn't materially matter

**lightclient** 15:07
Right now, we don't disconnect from a peer if they respond with an empty response. So I think we can make these changes for eth/69, but it will mean there is a bit of additional traffic around the transition. The new protocol allows us to know at the point of the handshake that we don't need continue with the connection if there is a mismatch between history expectation. The impact of this pretty marginal though

**funnygiulio** 15:13
I think eth/70 makes sense but I would not make it a "must" not to serve history

**funnygiulio** 15:13
Just a difference in expectation

**pipermerriam** 15:42
I agree that `eth/70` isn't strictly necessary.  I still think that it's worth doing and that it should be done for these reasons.

- The new protocol version gives clients a clear and well defined behavior on how to respond to queries from other clients for deep history.  A client requesting data over `eth/70` that it should not is clearly mis-behaving where-as without the version bump it leaves ambiguity.
- The bump serves as a way to make history unavailable without actually dropping it, allowing for a smoother and phased rollout of 4444s and an easier client implementation.  This allows for the data to become "unavailable" on the network via `eth/70`, and still be available via `eth/69` for those that haven't upgraded yet.
- The bump allows us to monitor the rollout of which clients support this new functionality and which clients don't.

I think these benefits make it worth doing the bump.  If anyone wants to argue strongly against it, I think the thing that you need to do is make a case that the work to bump is sufficiently high that it cancels out these benefits.

**arnetheduck** 15:42
well, if a peer is not sending you data, it doesn't really matter to you for which reason it is not sending you data - the point   about treating them equally equips consumers with the mechanism to deal future "shortenings" of the served history

**arnetheduck** 15:52
>  work to bump
it's always work to bump, because of maintenance, parallel support and extra logic to check for conditions that ultimately don't seem to matter - neither for the producer of data nor for the consumer..

I feel like it's an odd approach to say "let's do extra work that we can't quite motivate because nobody argued strongly against it". even those in favour of this addition agree that the benefits are marginal at best . same thing for "monitoring" - it's provided as argument as if monitoring had some intrinsic value in and of it self - what specific problem does "monitoring" address?

clients *must* already be equipped with a mechanism to deal with peers that don't serve data or else they can't deal with malicious peers - it feels like we can just recycle this mechanism and end up with both a more simple specification, _more_ resilient consumers and future-proofing at the same time, without the extra suggested work

**arnetheduck** 15:56
>  A client requesting data over eth/70 that it should not is clearly mis-behaving where-as without the version bump it leaves ambiguity.
this is broadly fine in my view - it would be a problem if it repeatedly kept asking for the same range for example ,at which point it would get rate-limited and that would be pretty much the end of the story (this is how it's dealt with in the CL world - a rate-limited peer slowly loses score and eventually is pushed out and in the meantime doesn't cost more than a few hundred bytes which is negligible) - this again relies on a basic protection that we already all implement (hopefully) that turns "asking for history" into essentially a non-problem, even if done for deep history

**arnetheduck** 16:00
> The bump serves as a way to make history unavailable without actually dropping it
I'm not sure how a new protocol helps here? By "rolling out", presumably we mean "stop asking for deep history" - this can be done over eth/69 as well, since the agent in this case is the consumer, not the producer

**.fjl** 16:56
Since we are modifying the ETH/69 proposal anyway, how about this:

**.fjl** 16:57
We introduce a Status element with the lower bound of history serving, like Ahmad proposed some time earlier?

**.fjl** 16:58
AFAIK we have the following changes queued up for v69 so far:

- remove TD in status
- remove bloom filter in receipts

**.fjl** 16:58
Previous change of removing NewBlock, etc. will be reverted from the EIP

**.fjl** 16:58
So we could just add something else in status

**.fjl** 16:59
If me manage to roll out 69 before Prague activates, everyone will have this protocol version after the fork

**pipermerriam** 18:29
I've created another document that drills deeper into the different cases for bumping or not bumping: https://notes.ethereum.org/JdRsfhU5Qz27THubjkstcA

My hope is that I've explicitely documented the vast majority of the use cases and consequences of the different courses of action.  The TLDR of why I am still in favor of bumping the protocol version is that it serves as a forcing function for moving 4444s forward, where-as not-bumping more easily allows for inaction to continue to stall this process.  I believe that if we want 4444s to move forward that choosing to bump the protocol version is the best way to make sure we get the outcome we want.

- Reth is in favor of bumping.
- Geth's formal opinion is unclear.  Lightclient is in favor (strongly?).  Felix is "not strongly against it"
- Arntheduck seems to be opposed.  Is this the formal opinion of the Nimbus team or just your own.  Strongly opposed or just voicing a descenting opinion?
- Erigon has previously acquiesed to bumping
- Besu's opinion?
- Nethermind is unopinionated

Is this summary correct?  Can we get another round of teams weighing in on how they feel about which way we should decide.  Making a decision on this feels like it should be done asap so that we can get a clear direction on how clients are implementing support for this so that development can start.

**funnygiulio** 21:22
Erigon is fine with bumping if the "MUST not serve p2p data" becomes "SHOULD not serve p2p data"

**funnygiulio** 21:23
Overall mostly unopinionated and leaning towards no

**pipermerriam** 23:43
My thought is that the wording would be "SHOULD not serve and MUST not request", which still allows for non-standard use of the protocol if both clients have somehow negotiated something, but otherwise sets up clean paths for standard/default behavior.

**funnygiulio** 23:44
agree. could not have said better myself

**funnygiulio** 23:45
still think it is mostly unnecessary tho but this makes it a bit better

**arnetheduck** 23:46
thought a bit more about this, I am indeed opposed (more so after reading the hackmd), not only on the grounds of the benefits being weak compared to the added complexity, but also on more technical grounds: after 70 will come 71  with feature X and 70 leaves no good option for clients wanting to serve history (via 69) _and_ wanting feature X - what do we do then? even versions support history and odd versions do no? eth versions is the wrong mechanism for this kind of optionality.

I understand the forcing effect - I think it is unnecessary and indeed problematic, because it forces us into a corner instead of just enabling a step forwards. I have no doubt our users will take this step without forcing it.

I would be more in favour of the other option: way for clients to respond "don't have history before X, go away" to BlockBodies requests (via a structured error code, in whatever eth version they support), alternatively putting that info in some status - this is an overall better mechanism that exhibits many of the same advantages as a new eth version does (from the hackmd), without the problems (we can still deterministically detect misbehaving history-askers for example).

The more radical option that I _actually_ would want to see is that any kind of history / block syncing moves out into its own subprotocol entirely - we're not too far from a future in which the el doesn't need the history part at all _really_ (since it can be synced from the CL history mostly) so if we're shuffling things around, we might as well prepare for a future in which the txpool  (the remaining reason why we still need devp2p at all) is separate from history at the protocol level .

this is not (yet) a formal nimbus opinion, we will be discussing it shortly

**arnetheduck** 23:47
(nor is it a strong opinion really, ie nimbus will not block progress over a silly thing like this - it's just .. wrong 😉)


### 2024-12-20

**jason.carver** 06:22
If we seed a Portal Network with only one testnet's data, which one should we pick?
🇭  Holesky 🇸  Sepolia 🇩  Devnet-N 🇴  Other network 🇲  Need More than 1  🇾  It's not really helpful to test Portal integrations with Testnet data

**arnetheduck** 07:42
relevant maybe, holesky doesn't have a pre-merge section

**arnetheduck** 11:41
I think broadly it makes sense that portal mirrors all "standard" testnets as it begins its journey to become critical core client infrastructure

**tersec** 11:44
Other people from Nimbus team have since discussed this and come to a similar conclusion as Jacek has discussed here, against bumping

**pipermerriam** 13:24
I think <@543900561460822016> is the only person who I believe has independently advocated for the bump, so I'd like to hear what he has to say.  As well as anyone else who wants to further advocate for the bump.  Given that I'm not representing a client I'm no longer going to advocate for the bump myself.  

Also <@429719902363058177> was in support of the bump.  Can you contextualize that support?  Are you strongly in support and wish to argue for it?  Or are you happy  acquiescing to whatever the majority decides?

**pipermerriam** 13:26
And lacking the bump, how do teams propose that this change should be added to the DevP2P specification documents?

**lightclient** 13:30
I'm happy to withdraw the proposal to bump the version if people are confident we will handle the asymmetric updates gracefully, which it sounds like people are

**arnetheduck** 16:28
<@194432762315407360> 's proposal about a status in /69 seems fine to me, however it's expressed ("error response" or special message)

**arnetheduck** 16:28
or indeed, we make 70 _remove_ block downloads from the core eth protocol and move them to a separate subproto

**funnygiulio** 17:09
I think this is just overcomplicating stuff

**funnygiulio** 17:10
i would suggest just keeping it simple - honestly, i do not see a single reason to change the protocol in response to history expiry at all

**funnygiulio** 17:11
so I would rather not do anything from that perspective

**pipermerriam** 19:04
I also don't think this should be included as part of this process.  It would greatly increase the overhead and testing burden where currently we have a path forward that is largely unencumbered by much of any additional need to agree on changes or specify anything new.


### 2024-12-23

**rjected** 16:21
For removing block downloads from `eth` and moving to separate subprotocol:
I don't understand what this improves practically, or why it would be necessary.

w.r.t. version bump for 4444: the eip does not seem like a p2p protocol change. My reasoning is that it is just loosening restrictions on what nodes serve. Currently these restrictions are enforced by each node's peer scoring, so to me the EIP is essentially just a recommendation for how to implement scoring rules and bodies download logic. In a pre-4444 world, if peers do not have a block, we still have to _eventually_ churn peers to find a peer that does have it. Non-upgraded nodes would do this in a post-4444 world as well. Given the SHOULD NOT language, 4444 seems backwards compatible to me.

The bigger question is whether or not remaining on an existing version while nodes drop history, will lead to a healthy network post transition (the asymmetric upgrades question afaict). It looks like this will just increase the churn rate for nodes that are not upgraded / are still attempting to download blocks from genesis

lmk if this makes sense

**rjected** 16:27
> why I am still in favor of bumping the protocol version is that it serves as a forcing function for moving 4444s forward
I don't agree with this, I think the best approach for moving 4444s forward is keeping us (EL client teams) all accountable in:
1. being ready to drop in a reasonable timeframe, and
2. getting the pre-merge history drop in client releases

Given that I currently don't think the bump is necessary, the version bump just seems like extra work on top of the above

**rjected** 16:31
I am strongly in favor of the existing eth/69 changes (removing td, bloom from receipts), but feel that this work can be done on its own timeframe and review / feedback loop independent of 4444 work.

**pipermerriam** 16:43
I think we have broad agreement that we SHOULD NOT bump the version of the eth protocol. I think this finalizes everything that needed agreement for 4444s. Mark your calendars for May 1st 2025!


### 2024-12-24

**draganrakita** 10:29
Talked with the team, it seems it does not matter a lot and team prefers relaxing eth/68 than adding new version


### 2025-01-13

**.fjl** 13:47
I have updated the proposal for eth/69: https://github.com/ethereum/EIPs/pull/9237

**.fjl** 13:48
two changes there:

- simplifying receipts encoding
- adding `earliestBlock` into the Status message

**.fjl** 13:49
I am still working on the implementation in Geth, but that can be ready very soon.


### 2025-01-14

**.fjl** 09:48
BTW, should we reactivate the execution layer networking call to discuss this?


### 2025-01-15

**pipermerriam** 02:38
Friendly reminder that it is currently 106 days until may 1st 😁

**.fjl** 11:04
<@&652918665943056397> <@&836981603216654336> <@&1070471163219824730> please let me know if you agree with the updated eth/69 proposal

**.fjl** 11:04
if there is agreement, I will go ahead and update the eth spec as well and will make some test vectors for the receipts

**smartprogrammer** 11:21
<@194432762315407360> sorry but this PR doesnt make sense to me given 7801 is seperate protocol. Clients that want to keep serving history will not do it on the eth protocol. And my understanding was that serving history on the eth protocol is not adesired by client teams and that is why we changed 7801 to be a seperate protocol. But now this addition makes eth protocol still able to serve history. If that is the case then we can have 7801 directly on eth protocol instead of a etha protocol
Eip7801 for reference here:  https://eips.ethereum.org/EIPS/eip-7801

**.fjl** 11:23
ok

**.fjl** 11:23
so there are two parts to the EIP

**.fjl** 11:23
one is the receipts thing

**.fjl** 11:23
and the other one is the status changes

**.fjl** 11:24
I think what you mean is, you don't think the `earliestBlock` is useful

**smartprogrammer** 11:24
Yes, i dont think its useful. Removing bloom makes sense

**.fjl** 11:24
I've added some reasons to the EIP why I think the field makes sense

**.fjl** 11:25
it's not just about serving ancient history over the protocol

**.fjl** 11:25
there are some other reasons as well, including census

**smartprogrammer** 11:30
Hmmm, if 7801 is implemented by all clients then cesus can check which clients are serving that way.
Addionally, for finding peers, you just look for peers supporting etha and the same handshake can be done that will provide more info.
My understanding is, if a client uses 69 only, they dont have history, but if client is also serving with 68 and below, that means it still has full hisotryAs for future of 4444, in the language of the eip, it also says that clients must not serve history on p2p and the window is calculated based on the current timestamp, so everyone will have exactly the same history thus not needing this feild

**.fjl** 12:37
I think it still makes sense to have it, and let me explain why. In the agreement that was reached, we said that clients are allowed to delete specifically the pre-merge history. More recent is kept. The idea to use eth/69 as a 'marker' for pruned mode was floated in ACD, but it was later rejected by all clients. So eth/69    implementation doesn't mean the client has no history.

The general history storage model is one where we assume the client has all recent history up to some point, and either 

- none before
- some history before, but it's not specified which (by eth) 

The eth protocol as proposed implements exactly the baseline assumption and nothing else. For the purpose of eth protocol, you only want to sync recent history back to the merge (or another point for testnets) and then you need to get the rest somewhere else, if you want it.

**.fjl** 12:38
To be honest I find it weird that you are so against this, since it's basically the same thing you had in https://eips.ethereum.org/EIPS/eip-7542 earlier, just a bit simpler.

**.fjl** 12:39
We couldn't get that in at the time because no basic agreement on history expiry was found, but we do have that basic agreement now.

**.fjl** 12:56
Another reason to add `earliestBlock` might be that we want to try 4444 style expiry on a testnet, and it will help with that too

**.fjl** 13:01
Anyway, it might be helpful to have a call to resolve this, and we could talk about etha

**robocopsgonemad** 19:54
re: EIP-7801
lets say I have a node that is specifically going to serve as an archive.  when it starts syncing, would there be any negative network effects for an `etha` compliant node to prioritize its peer list toward ensuring it has a complete bitmask?


### 2025-01-16

**smartprogrammer** 10:49
Given the very high number of nodes on the network, i dont see this as a problem at all

**smartprogrammer** 10:51
<@194432762315407360>  reading your arguments, i believe they make sense. we just need to make sure that `earliestBlock`, doesnt always mean a real earliest block. meaning, if a node declares merge block as `earliestBlock`  in eth protocol, it could still be participating in etha protocol and have earlier shards than that `earliestBlock`. if that is okay with everyone, then we can proceed with that.

**.fjl** 11:06
yeah that was the idea! the `earliestBlock` is supposed to be the earliest block for which history is served **by eth protocol**


### 2025-01-17

**pipermerriam** 14:17
Maybe naming it something like `headWindowStartBlock` would be a more accurate name?

**.fjl** 19:01
<@&1070471163219824730> <@&836981603216654336> <@&688101493978562687> could you please comment on the eth/69 proposal also?

**joshiedo** 20:36
`earliestBlock`
> It improves peer finding for clients that still want to sync history from p2p after the
>   agreed-upon removal of pre merge history has taken place.
personally this didn't convince me much, because i wonder if it will actually be used by any client for that particular purpose.. However the other arguments do make sense  👍 

Receipts changes sg 👍


### 2025-01-18

**funnygiulio** 11:16
why not just implement 7801 handshake?

**funnygiulio** 11:16
It seems to me like they do the same thing

**.fjl** 11:22
I think it's not quite same. With 7801, the node commits to storing some ranges of history, whereas with the proposed eth/69, it just signals that history below some block is not available.

**.fjl** 11:23
I see EIP-7801/etha as a solution for retrieving these blocks, which are unavailable in eth.

**funnygiulio** 13:09
It is the same thing though. I am saying that if you want to signal block ranges you have, you can just use the 7801 handshake. And no, there is no commitment in the EIP. Ypu can change the ranges if you want

**funnygiulio** 13:09
Also you can express earliestBlock in 7801 too through the handshake

**funnygiulio** 17:44
This is also why I believe 7801 should be implemented as eth/69 because it can communicate earliestBlock and make everyonw happy. It is an elegant to introduce any pruning heuristic to the network, while what you propose is a domain specific heuristic


### 2025-01-22

**pipermerriam** 14:47
The lack of discovery mechanism in DevP2P and the need to brute force search the network for peers with the necessary data are I believe the parts that make 7801 not-elegant, and why I'd be hesitant to enshrine it in the `eth` protocol.  I think the solution is workable but not good-enough to require all clients to implement it. I recognize I'm not developing a DevP2P client so... my opinions may not really matter here.

**funnygiulio** 15:20
I am talking about something entirely different here

**funnygiulio** 15:20
I am talking about how you advertise what blocks you have

**funnygiulio** 15:21
If that is the problem, 7801 handshake can do the job

**funnygiulio** 15:22
If you then want to talk aboht the actual performance of 7801,  that is a different discussion

**pipermerriam** 15:54
Use of 7801 handshake includes information about block ranges, which users of 7801 use for more than just "earliestAvailableBlock", so enshrining 7801 handshake into the `eth` protocol would enshrine 7801 functionality into the `eth` protocol that later would be difficult to remove because 7801 users would be relying on it for additional functionality.  So "yes", 7801 handshake would suffice for advertising this information to other clients.  My comment above is meant to warn against this approach because I'm dubious that enshrining 7801 into `eth` protocol is a good idea because I don't see it as an endgame solution for history distribution for ethereum clients.

**funnygiulio** 15:59
No it would not. I am saying you can just implement the handshake and make everyone happy without a subprotocol

**funnygiulio** 16:00
7801 really is just the handshake the rest is secondary really


### 2025-01-23

**jasonframe** 21:27
In 7801, how would I represent that I only have data starting from the merge block? Would the bitmask be set to `0000000000` to indicate that I have no data for the first 1,000,000 blocks. I think it would be possible to represent that as a bitmask if there wasn't a requirement for the repeating ranges. Of course, maybe I'm missing something.


### 2025-01-24

**funnygiulio** 12:21
we could also just do a bitlist and sacrifice determininsm

**funnygiulio** 12:22
the original version was a bitlist

**smartprogrammer** 17:03
I think yes, the bitmask would just be all 0s and it is done.

**smartprogrammer** 17:06
I do not have a strong preference to use the bitmask in eth/69 instead of `earliestBlock` . I think implementing 7801 as a seperate protocol is not that big of a hassle. at this point, this is bikeshedding imo and i would rather focus on implementing the existing spec


### 2025-01-30

**robocopsgonemad** 22:52
could we please add a list of the current relevant EIPs we think fall under the category of "history-expiry" as a pinned message?


### 2025-02-03

**pipermerriam** 15:50
Relevant History Expiry EIPS

- Stop serving history before the merge: https://eips.ethereum.org/EIPS/eip-7639
- https://eips.ethereum.org/EIPS/eip-7801


### 2025-02-06

**robocopsgonemad** 18:37
thanks! and when we talk about "May 1" we're talking about when eth/70 goes live

**robocopsgonemad** 18:40
per: `Clients connected on this version must not make or respond to p2p queries about block bodies or receipts before block 15537393.`

**robocopsgonemad** 18:40
are teams planning on ignoring these queries, or forcing a disconnect?

**robocopsgonemad** 18:40
we are inclined to disconnect

**robocopsgonemad** 19:20
does anyone else find `etha` a less-than-helpful name for a subprotocol? can we call it something like `chain` or `hist` or anything more meaningful?


### 2025-02-07

**smartprogrammer** 14:13
I do not mind any name, etha was a short for eth archival but if you feel hist is a better name i dont mind the change.

**smartprogrammer** 14:15
one extra thing about 7801, i have added a change for it to support Era1 file storage, would appreciate feedback
https://github.com/ethereum/EIPs/pull/9331
CC, <@687974325072035882> <@524738020033691659>

**funnygiulio** 14:18
I am really busy today - so if gary cannot get to it. i will review monday

**smartprogrammer** 14:19
All good. nothing urgent here

**robocopsgonemad** 16:17
`etharch` would be an improvement too, we have 8 characters to play with, right?

**funnygiulio** 18:00
i use arch btw


### 2025-02-12

**robocopsgonemad** 18:19
how much do we care about the length of the bitmask that represents what blocks are retained? 10 bits is cool, but this is just exchanged at handshake time, couldn't we afford something bigger?


### 2025-02-20

**pipermerriam** 14:08
During next week's ACD (February 27th) there will be a slot for teams to give an update on their 4444s progress.  This is me requesting for teams to have someone available to give an update during that call. 

- how will your client behavior change on drop day on [May 1st](https://days.to/until/1-may) (70 days from now)
- your team's progress on this change.

**funnygiulio** 20:58
we could

**funnygiulio** 20:58
how much are you thinking of?


### 2025-02-21

**robocopsgonemad** 13:52
I've since rethought that need, not sure what I wanted the bitspace for is useful.


### 2025-03-11

**smartprogrammer** 23:06
Increasing the size of the bitmask will allow us to have smaller chunks in clients thus holding a smaller chunk in each node (instead of 10% of history it can be 5% with 20 bits and 2% with 50 bits)


### 2025-03-12

**pipermerriam** 07:48
Reth just did what I believe are their first experiments using trin and the existing history network for pre merge sync. You can see their preliminary numbers here. 

https://discord.com/channels/890617081744220180/890617129425047583/1349147691522850927

This is early data on use of portal for bulk retrieval of history and worth looking at whether such an approach might serve whatever needs you have at the EL layer.

**parithosh** 10:04
Lets move the history expiry discussion here please, cc <@360491619402776577> <@758579010027782144> <@412614104222531604> <@1009418255913472000> <@687974325072035882>

**parithosh** 10:05
TLDR:
- We should do history expiry on sepolia (timeline undecided)
- We should use that to then increase gas limit on sepolia
- Both things ideally happen before mainnet, so we aren't caught off guard

**brbrrrrr** 10:05
Hey folks! We at Nethermind were looking into history expiry (eip-4444) and how pre-merge history removal might affect CL clients. I want to collect some info on CL teams’ readiness and possible concerns.
We did run some preliminary tests (Sepolia, nodes without pre-merge history) to detect calls to `eth_getLogs` and `eth_call` during sync/non-validator node processing.
But I was wondering if there are other use cases that we hadn’t considered?

**marekm3498** 10:12
yes, that's a very good question, we need to make sure all CL clients are also ready for dropping pre-merge

**barnabasbusa** 10:13
before we do any further increases in the gas limit, I want to see history being dropped first.

This means:

In order to increase the gas limit on sepolia to 60M, we should be proven that **ALL** EL clients can safely drop pre-merge history on sepolia. I don't care which date its gonna be but doing gas limit increase again before history expiry is done is going backwards.

**barnabasbusa** 10:14
if client teams agree on it being 1st of April, so be it

**barnabasbusa** 10:14
Also going forward in fusaka, I would really like if client teams make gas limit a client parameter that cannot be overriden by users.

**barnabasbusa** 10:14
that way we can much easier schedule a gas limit bump at a fork boundry - reducing gas chaos due to lack of decent testing

**jgm** 10:15
That's a pretty fundamental change to Ethereum, and would likely see a fair amount of pushback from the community.

**barnabasbusa** 10:15
totally made sense in a PoW world, makes no sense now. Its more of a security issue now imo

**parithosh** 10:16
yeah i think clients making gas limit decisions is a bigger topic that we cant arrive to consensus

**marekm3498** 10:16
We need to confirm CL client readiness as well. 

<@712394671959048244> <@&595683609080365088> <@&595681771690000403> <@&595681804422479873> <@&595683849225240704> Could you check if your client will not query anything from the pre-merge history?

**parithosh** 10:16
but maybe we can scope the discussion here to:
- we want to increase gas limit
- where can we test it?
- what else needs to happen before we increase it?

**jgm** 10:16
It will be seen as a centralization of power.  I won't bother saying any more on this, but don't expect something like that to happen without significant pushback from the community.

**daniellehrner** 10:22
Core devs should strive to reduce their power over Ethereum, not increase it. I am totally against a hard coded gas limit, without being able to change it

**nflaig** 10:22
for Lodestar this is only the case after Pectra hard fork + deposit transition period is over (~12h) due to changes introduced by EIP-6110

**jgm** 10:25
We still have devnets we can test on, but their tx throughput is very low.  sepolia is the obvious candidate in terms of "where" for a proper test.

So the question seems to be: do we need history expiry before increasing the gas limit on sepolia?  On sepolia the four execution nodes I am running (besu, geth, nethermind, reth) are at ~500GB on-disk.  If history expiry is purely a case of worrying about diskspace then I don't see an issue with increasing it now, _with the assumption that we will see history expiry on sepolia sometime before 1st May_.

If the concern is more around potential time to process blocks with higher gas limits then we should still move ahead with it now, to find out if such concerns are valid or not.  Sepolia is a managed validator set, and we can drop the gas limit back down if we see any issues very easily.  We can also take a stepped approach (50MM first, then 60MM) if preferred.

**siladu** 10:27
I'm not sure I understand the argument to drop history before increasing gas limit on sepolia. I see them as two independent features. I think the only reason to link them is on mainnet where disk space is tight for anyone running 2TB.

**barnabasbusa** 10:28
We gotta do it so that we know it works. Otherwise yolo dropping on mainnet without any testing would be pretty nuts.

**barnabasbusa** 10:29
I don’t care if in practice we drop 500GB or 5MB, the fact is that we are doing something new that we haven’t done before. It needs to be tested

**siladu** 10:29
Agree we should test the history expiry, but I don't think we need to do it before increasing the gas limit (on sepolia)

**barnabasbusa** 10:30
I think we should do it in the same order as we would do on mainnet

**siladu** 10:31
I see the operational point about doing things in the same order as mainnet, but I don't think there's a technical argument for this.

The argument for increasing gas limit sooner on sepolia is we have more time to find and fix issues before users start doing it themselves on mainnet after pectra 🙂

**daniellehrner** 10:31
I agree with <@412614104222531604> that we should do the same steps on Sepolia before doing it in mainnet. Otherwise some unknown unknowns could bite us in the arse again

**daniellehrner** 10:32
Pectra has shown that small differences can lead to big problems

**siladu** 10:37
I think it's a different class of issues, this isn't a hard fork or likely to cause consensus issues. But hard to argue with unknown unknowns in the current climate 😆 

I'm struggling to come to terms with being more yolo about this than <@412614104222531604> ;P

**barnabasbusa** 10:38
I just want to be able to test history expiry before we dig ourself further into the debt of history.

**barnabasbusa** 10:39
Is besu ready to drop history for pre merge data for sepolia by end of week?

**barnabasbusa** 10:39
if so, I’m all for bumping gas next week onwards

**siladu** 10:40
I am definitely in the camp of history expiry before gas limit increase on mainnet. I am still holding out hope we can save users the 2TB -> 4TB upgrade. 
Just don't think it's a big deal for sepolia.

**siladu** 10:40
No besu isn't ready

**funnygiulio** 10:41
I also tend to agree with this because anyway, we are going to drop pre-merge on april 1st which is before pectra mainnet

**barnabasbusa** 10:41
I’m only arguing about it to do it this way is to keep the things in the same order.

**funnygiulio** 10:41
You can test those in whatever order you prefer on a testnet

**barnabasbusa** 10:41
not to save that 20gb for sepolia node operators

**barnabasbusa** 10:42
1st may no?

**funnygiulio** 10:42
Just a month difference. whichever we prefer

**siladu** 10:43
I take your point about the order, I just think the potential learnings from a quicker sepolia gas limit increase are greater than the gains from testing the features in the same order because I believe they are completely independent issues.

**barnabasbusa** 10:43
I’d argue, if your client is ready to drop history, then your client is ready to go to 60M.

**funnygiulio** 10:44
What does this mean in practice?

**funnygiulio** 10:44
Because then nethermind and Erigon can just increase it now?

**siladu** 10:44
Clients have no requirement to drop history btw

**barnabasbusa** 10:44
nethermind already merged their 60M pr to master

**barnabasbusa** 10:45
so they already done it pretty much

**funnygiulio** 10:45
We did not yet, i guess we should then.

**funnygiulio** 10:45
But no this is a mess, I would just test the gas limit now to see if any problem comes up

**funnygiulio** 10:46
Lets think more cynically. Ordering the steps is not important for a testnet  imo. We need to test the increase so let's test it on the chain made for testing

**barnabasbusa** 10:48
increase it on devnet 6 then

**funnygiulio** 10:48
Supportive of that but i dont think the order matters on sepolia

**siladu** 10:48
Probably not the right channel for this, but I am also not sure increasing gas limit on sepolia will be very useful compared to holesky due to network size.

**barnabasbusa** 10:49
can client teams also do history expiry at an arbitary block height?

**jgm** 10:49
devnet 6 has basically no transactions.  sepolia is full (base fee currently >200GWei).  devnet 6 probably won't tell us anything.

**barnabasbusa** 10:49
Would be also good to test to drop pre pectra blocks then on devnet 6

**funnygiulio** 10:49
Holesky EL history is much less than sepolia

**barnabasbusa** 10:49
we can increase the load

**siladu** 10:49
I am wondering if the number of nodes/peering etc might be more important for gas limit increase testing? (assuming we have full blocks on whatever network we use)

**jgm** 10:50
But only artificially.  If people want to do devnet 6 first then sepolia fine, but I think we need to see a real pectra network with real traffic at 60MM.

**jgm** 10:51
May do.  The downside of sepolia is that it has a small set of nodes.  But we don't have a network with both a large number of nodes and significant tx traffic, so we're going to be testing partially regardless.

**siladu** 10:53
I thought devnet-6 or devnet-7 had a lot of nodes? Might be wrong, might be thinking of a proposed holesky replacement that doesn't exist yet

**siladu** 10:53
I am happy to increase gas limit on whatever dev/testnet at whatever time; less happy to gate it behind history expiry (apart from on mainnet)

**jgm** 10:55
(I think that was devnet 7, which has now gone, but ethpandaops can weigh in on that one.)

Perhaps ethpandaops could stand up a number of lower-powered (non-validating) nodes for sepolia so we can see the impact of 60MM on smaller boxes, as well as the overall impact on the network with a number of low-powered nodes.  But that seems to me to be a step to take after we're at 60MM with the existing nodes.

**potuz** 10:58
I can't think of any negative implications of this.

**barnabasbusa** 11:02
yeah devnet 7 is gone, as it was too expensive to run long term.

**etan_status** 11:05
caveat that pectra has to happen and the entire old deposit queue has to be fully processed, before premerge history can be dropped.
once the old deposits are done, there is no need for pre-merge history anymore to run a validator.

**nishant0** 12:30
as long as we drop history after we fork into pectra it is fine for CL clients

**tersec** 12:32
well the 6110 switch has to actually complete too

**nishant0** 12:39
sure , plus whatever buffer you want to put for the transition to complete

**philngo** 13:11
Would prefer we get Pectra on mainnet first, then start dropping. See: https://discord.com/channels/595666850260713488/953349957400821860/1349326733211602977

**funnygiulio** 13:13
pectra comes before may 1st hopefully

**philngo** 13:14
Yeah I'll believe it once we have a hardcoded epoch

**barnabasbusa** 13:57
I'll believe it once we finalize the correct chain after the fork 😂

**brbrrrrr** 14:13
From our tests on sepolia post fork, both lighthouse and prysm attemts to get logs for range `"fromBlock":"0x136cbc","toBlock":"0x1370a4"` . This suggests that they may still rely on the pre-merge data. Would be nice to confirm this

**tersec** 14:17
Generically speaking, and I'm going to carefully not say what Prysm and Lighthouse do/don't do, but I suspect you'd see similar logs from Nimbus at least until 6110 takes 100% full effect

**tersec** 14:18
it's just that there's (again, in Nimbus) quasi-separate infrastructure for scanning EL `eth_getLogs` which might not be able to be turned off yet. Doesn't necessarily mean it's still used

**brbrrrrr** 14:23
right, I'm not saying what they do or don't. I just observed such behavior in our tests. fwiw, on Nimbus node, we did not register any `eth_` calls (except a single `eth_getBlockByHash` at node start)

**lightclient** 14:38
Are people still planning for May 1 even considering Pectra will probably not yet be on mainnet at that point? Seems like early/mid May at this point for Pectra - should we change our plan for history expiry at all due to this?

**sky.cactus** 14:39
I thought history expiry was independent of pectra?

**lightclient** 14:41
yes but the people working on it aren't exactly independent and rolling out a major change in the midst of a major fork (that has been having many issues of it's own) worries me

**lightclient** 14:41
The May 1 date was in part decided with the expectation that we would have forked pectra around now

**g11tech** 14:43
with 6110 some CLs like lodestar never saw the reason to implement deposit snapshot EIP (to not pull deposit logs for a fresh setup) as it would be a waste which is what the actual dependency for pectra is

**lightclient** 14:44
ah right that's a good point

**lightclient** 14:44
there actually is kind of a dependency on pectra..

**lightclient** 14:46
which CLs don't support deposit snapshot? just curious

**g11tech** 14:46
we lodestar, not sure about others

**etan_status** 15:29
deposit snapshots are not provided by all checkpoint sync servers

**tersec** 15:31
meh, I kind of get it, but yet another instance of history expiry being pushed into we'll-get-to-it-when-we-get-to-it

**tersec** 15:32
just make it a real actual priority and not a maybe

**lightclient** 15:32
state expiry and history expiry are basically incomparable in effort

**tersec** 15:32
oops, mistyped

**tersec** 15:32
meant history expiry

**lightclient** 15:33
yeah i don't want to make this a "we'll get to it eventually" thing, but #1 priority is a safe hard fork and we clearly are not there yet

**tersec** 15:33
so the thing is, if this exactly pattern hadn't occurred dozens of times over the last few months, where people push `$SCALING_EFFORT_X` ahead of it, because that's what's more exciting or whatever I'd not have started taking this stance

**tersec** 15:34
but no, just do it

**_shemnon** 15:41
History expiry won't get dropped.  We need it for serious gas growth.  This is an opportunity to lean into the CLs that depend on ancient history to update, with sufficient notice.  But needing EIP-6110 does sound to be a valid concern.

**tersec** 15:42
yeah, that's an actual technical reason, and I agree that at this point for CLs without it (Lodestar etc) it's pointless to implement deposit snapshot support for the purpose

**tersec** 15:42
so sure, the sequencing of Pectra  -> 6110 switchover complete -> history expiry is probably the least bad

**funnygiulio** 16:06
If we decide to postpone history expiry, we need to make it very clear btw

**funnygiulio** 16:06
Because then we also need to delay fusaka to some extent or re-consider priorities

**barnabasbusa** 16:10
60M blocks: https://discord.com/channels/595666850260713488/892088344438255616/1349413509439557745

**funnygiulio** 16:14
Ok, so we know it is safe CL-wise gossip

**barnabasbusa** 16:15
yes

**barnabasbusa** 16:15
based on these numbers we should be safe to go till 90ish mil

**funnygiulio** 16:16
Lets talk about 90mn after fusaka maybe, there are some EIPs required for that range to be "safe"

**tersec** 16:21
sort of

**tersec** 16:22
let's make sure that 60M can practically propagate on large-ish networks (in node count, not validators) first

**funnygiulio** 16:22
Yes agreed. El-wise there are some blockers there

**tersec** 16:22
ok, and until then, 90M is ... no, not yet

**tersec** 16:23
get 60M absolutely working and deployed, first.


### 2025-03-13

**matildaclerke** 02:52
I just put together a basic history pruner. I'll need to modify it to work on testnets. I'm not sure what Besu will do if it tries to access the pre-merge data and finds it missing... that may require a bit more effort to make sure it doesn't just explode

**_shemnon** 03:16
Do we need to propose a transaction maximum gas EIP before we get too excited about 90m gas blocks?  Should one TX be able to burn 90m gas?

**funnygiulio** 04:25
It was a major concern in Bangkok. It just makea scaling more predictable

**kamil_chodola** 07:16
You mean like this?
https://eips.ethereum.org/EIPS/eip-7825

**brbrrrrr** 10:19
We need to confirm CL client readiness

**_shemnon** 13:04
Yes, can it be added to the Fusaka sorting pile? - https://eips.ethereum.org/EIPS/eip-7607

**funnygiulio** 13:42
Its proposed for inclusion


### 2025-03-14

**konstantin93517** 17:40
Do archive nodes drop all history too after 4444 or just the full nodes?

**funnygiulio** 20:52
full nodes

**konstantin93517** 20:59
So archive nodes will keep all history but are not allowed to gossip it over devp2p?

**funnygiulio** 21:05
you dont gossip on devp2p anymore


### 2025-03-15

**pipermerriam** 00:40
Better to think of 4444s as a devp2p change.  Nodes in the network are all free to do what they want.  What we're doing is **allowing** nodes that are part of DevP2P to no longer maintain history pre-merge.  It doesn't require them to drop the data.  It allows them to drop it if they wish to.  Nodes that operate as archive nodes will likely still do so.  Nodes that want to operate as RPC providers with local data will still likely keep all the history.  Nodes that want to operate at a lighter disk footprint can (and probably will) drop the history to reduce hard drive requirements.  This is a devp2p change, allowing nodes to do less, if they choose to.


### 2025-03-19

**kolbyml** 23:37
The specification for Ethereum History and State Archival formats based off of e2store will be stored in this repo going forward <https://github.com/eth-clients/e2store-format-specs>

The repo will serve 3 main functions
- Specifying e2store based formats, currently we specify `era`, `era1`, and `e2ss` with `e2hs` and `erb` soon to be added
- Documenting `Entry Types` since the entry type id's should be unique amongst e2store entry's
- A place to share libraries for using `e2store` formats. Currently we have the one in Rust listed, but I am assuming status's, nethermind's and geth's implementations can be listed soon as well?


### 2025-03-21

**ralexstokes** 01:14
touched on an interaction b/t history expiry and how the CLs use deposit logs which suggests we need to block shipping mainnet history expiry until post-pectra

core summary is quoted in this comment: https://github.com/ethereum/pm/issues/1374#issuecomment-2741993183

**ralexstokes** 01:15
can cover in more depth on next week's ACD (and happy to clarify anything here in the meantime)


### 2025-03-24

**pipermerriam** 14:56
Questions that I'd like us to answer on the ACD call this Thursday.  If EL clients can weigh in here before Thursday so that we can get some of the discussion and ideas processed before the call.

- A: For testnet deployments, we are going for May 1st on Sepolia.  Is this correct and broadly agreed on?
- B: What is the cutoff block on Sepolia for which clients will be dropping data?
- C: For mainnet drop, what do EL clients want in terms of drop date with respect to Pectra?  Same date as Pectra go-live?  Some date shortly after?
- D: Agreement in eth/69 https://github.com/ethereum/EIPs/pull/9237

**brbrrrrr** 17:18
Questions that I'd like us to answer on


### 2025-03-27

**pipermerriam** 13:47
Revised set of things that I believe should be discussed and/or agreed on in the call today.

- Move towards finalizing eth/69 https://github.com/ethereum/EIPs/pull/9237  - PR discussion suggests that there is still work to do.
- Testing needs.  What do EL clients feel is necessary and beneficial in terms of testing.  Confirm May 1st deployment EL clients with dropped pre-merge history enabled.
- Confirm mainnet go-live timeline in conjunction with the Pectra fork.

**potuz** 15:32
Can anyone explain me why can' t some clients start dropping Sepolia right now? as long as geth doesn't drop those blocks will be there, there' s no need for coordination

**potuz** 15:32
and it will definitely help us know that CL clients are working towards this

**pipermerriam** 15:43
I think it's about sync. It'll degrade the sync performance of the clients that haven't dropped yet. 

Probably not a hard blocker but worth considering.

**pipermerriam** 15:44
I would also like us to get an export of the pre merge sepolia history as era files.  Would any of the EL clients be able to do this?

**acolytec3** 18:23
will look and see if we can do this with our era package now

**siladu** 18:29
Isn’t that already here? https://eth-clients.github.io/history-endpoints/#sepolia

**pipermerriam** 18:46
Awesome. I wasn't aware that was already done

**siladu** 18:53
^ <@403636673914863626>

**pipermerriam** 20:47
A meta-EIP was suggested in the call today as the manner to formally communicate and document 4444s plans.  I'll plan on getting something submitted in this format soon unless I hear strong preferences for another format or manner of presenting this information.


### 2025-03-28

**potuz** 01:39
problem I see is that the numbers are honestly ridiculous! on mainnet it is (in theory) safe to do it on Pectra + 4 weeks, and we could agree on this right now, except from the fact that Sepolia it's going to be May 1st and mainnet Pectra is going to be Apr 30. We really need to test this before on Sepolia. cc <@539495253418180618> 

If you guys don't agree kinda urgently to drop from Sepolia in the coming weeks (at the very least one client so that we test all CLs against that client) then we need to agree on a longer timeline for mainnet.

**pipermerriam** 04:04
It should be reasonable to do testing against the first client that is ready by just having them have a mode to manually drop history so that the testing can happen without causing all of those clients to drop automatically.  Should allow the CL testing to start happening ahead of the the May 1st date

**pipermerriam** 04:05
Any volunteers on the EL side that are willing to ship a release with this functionality so that we can fast track some of the initial CL testing

**potuz** 04:08
Nethermind was eager to do this, not sure if they're already testing this

**ralexstokes** 17:35
timing wise this circles back to the discussion yesterday

i understand having a stake in the ground for mainnet (i.e. the 4 weeks number), but that should come w/ the understanding that it is all conditional on sepolia working well post-expiry

**ralexstokes** 17:37
<@364458974906548225> the meta-eip would be very helpful

And also a document around what kind of testing/milestones we want to meet on sepolia before moving to mainnet would help this be a success

**ralexstokes** 17:37
e.g. i wouldn't want to expire history on mainnet until ~every validator on sepolia has dropped history, we confirm nothing breaks, and ideally that we can still retrieve history in whatever way

**ralexstokes** 17:38
so something like a "History expiry readiness checklist" (not sure if this exists already) would help everyone build confidence for mainnet


### 2025-03-29

**funnygiulio** 12:08
I am working on this for Erigon. by next EOW I should have a dropped pre merged data branch

**funnygiulio** 12:09
I think it is relatively safe on sepolia to just drop it and call it a day and wait for everyone to slowly catch up

**funnygiulio** 12:16
oh but I am not sure if I would make a release of it anytime soon tho.


### 2025-03-31

**pipermerriam** 16:39
Did we ever settle on specifically which EIP is going to be the one for history expiry:

- https://eips.ethereum.org/EIPS/eip-4444 well known and has the correct branding, however, it is specified as a rolling window of 1 year which is not accurate for what we are about to do.
- https://eips.ethereum.org/EIPS/eip-7639 is accurate in specifying what is happening with clients dropping history with Pectra.

Anyone have opinions?

**pipermerriam** 17:37
<@199561711278227457> suggestion of what block number should be the drop-block for devnet-6?  Or anyone else who cares fo weigh in.

**.fjl** 18:37
you can drop it now in geth using `geth --sepolia prune-history`

**.fjl** 18:37
it's in the last release

**.fjl** 18:38
the client should mostly work

**.fjl** 18:39
we have chosen these blocks as cutoff points: https://github.com/ethereum/go-ethereum/blob/f0cdc40cebd3fcb26d21ced0f1093efd7a2c949f/eth/ethconfig/historymode.go#L81

**parithosh** 19:34
for devnet-6, we could just use epoch 2048? (electra happened at 10)
not sure if you want to use a epoch boundary or just some random block in that range though.

**pipermerriam** 19:43
<@755590043632140352> for your testing purposes.  Am I correct to assume this should be announced more broadly to the CL teams for testing?

**potuz** 19:45
There's no need, pandaops already runs CLs pointed at these ELs, so if those nodes don't break and can still process deposits we're good

**potuz** 19:46
Perhaps just resyncing a couple


### 2025-04-01

**pipermerriam** 14:15
It seems finalizing `eth/69` (https://github.com/ethereum/EIPs/pull/9237) still needs input as well.  I believe we still need sign-off from Erigon, NimbusEL, and EthereumJS.

**pipermerriam** 16:54
Meta EIP for history expiry PR open.  Currently marked as draft, but I'm ready for suggestions if anyone has any they'd like to give: https://github.com/ethereum/EIPs/pull/9572

**smartprogrammer** 17:01
yeah, there is also still a discussion going on here around the spec:
https://discord.com/channels/595666850260713488/1353744275099222066
it is not fully ready yet

**pipermerriam** 17:02
What can I do to help move that towards a decision?  Should we schedule a call or breakout for EL teams to discuss?  Is async discussion in that thread or github issue sufficient?  What (if anything) is currently blocked by that not being finalized?

**smartprogrammer** 17:05
A breakout call would be nice as currently we only have opinions from Nethermind and Geth around the spec and we havent heard from other execution clients on it.

**smartprogrammer** 17:07
Left some comments here 🌷

**smartprogrammer** 17:10
<@687974325072035882> <@524738020033691659> I am merging https://github.com/ethereum/EIPs/pull/9331 let me know if you still have feedback about it


### 2025-04-02

**pipermerriam** 16:45
Candidate time for breakout.  [Tuesday April 8th at Eth-o-clock 1400UTC](https://savvytime.com/converter/utc-to-germany-berlin-united-kingdom-london-ny-new-york-city-ca-san-francisco-china-shanghai-japan-tokyo-australia-sydney/apr-8-2025/2pm)  👍  / 👎


### 2025-04-07

**pipermerriam** 18:15
History Expiry Breakout will be tomorrow at 1400UTC

https://github.com/ethereum/pm/issues/1427

Moving towards or finalizing the `eth/69` spec is the primary goal of this call.  I'll post the zoom link here prior to the meeting.


### 2025-04-08

**pipermerriam** 13:00
Breakout call in 60 minutes

**pipermerriam** 13:46
Call link: https://us02web.zoom.us/j/87041723429?pwd=xOSCTalNZMydCSTYwToXTLzGbURuMc.1

Agenda: https://github.com/ethereum/pm/issues/1427

**.fjl** 13:58
Sorry I dont have time to attend right now

**pipermerriam** 14:56
History Expiry Breakout Call Notes

`eth/69` should be updated as follows:  Agreement on the call from Besu, Geth, Nethermind, and Reth.

- Status message should be updated to include `earliestBlock` and `latestBlock`.  This is to allow clients to more efficiently avoid connecting to clients that do not have useful block data.
- New "announcement" style message added to protocol that includes `earliestBlock` and `latestBlock`.  This message should be sent once per epoch.  It was agreed that this announcement style message was preferable to a request/response to avoid polling patterns in client implementations.

The justification for `earliestBlock` addition is so that clients can communicate the beginning of the history range they can serve from locally available data.  

The justification for `latestBlock` is from multiple reasons.  

1) To allow full sync clients to communicate the status of their sync  
3) To provide a signaling mechanism that indicates participation in the protocol.

A modification to 7801 to change the storage ranges to align with Era file ranges was highlighted: https://github.com/ethereum/EIPs/pull/9331

Piper (me) requested feedback on the History Expiry Meta EIP: https://github.com/ethereum/EIPs/pull/9572/files

**pipermerriam** 14:56
These notes have been posted to the eth-magicians thread as well.

**smartprogrammer** 14:59
I think we decided not to go for finalied block and stay with latest block

**smartprogrammer** 14:59
we will send the anouncement every epoch though

**smartprogrammer** 15:00
could be wrong here

**smartprogrammer** 15:01
cause the usefulness of latest block is for forward syncing clients to report which block they have reached, hence it doesnt make sense to use finalized block

**pipermerriam** 15:01
updated

**smartprogrammer** 15:04
One update also is, Reth declared they will not be implementing 7801 and Besu are still discussing internally if it makes sense to implement it from a design perspective.
Nethermind is considering not implementing 7801 if either Besu and Erigon will not be implementing it as it will not make sense to do so.


### 2025-04-09

**pipermerriam** 13:52
<@226589605816696832> or <@194432762315407360> can either of you get a PR to update `eth/69` with the changes opened today?

**.fjl** 14:37
I will!

**.fjl** 20:38
https://github.com/ethereum/EIPs/pull/9237/commits/d534c24fd5b6e3ea7d2b9b3eda4a0d12761680f3


### 2025-04-11

**.fjl** 11:14
I have implemented the latest eth/69 proposal in Geth

**.fjl** 11:15
Can we figure out a timeline for testing?

**.fjl** 11:15
I think we should launch a basic devnet some time next week

**.fjl** 11:15
the clients don't need to fully utilize the new BlockRangeUpdate message to participate in this

**.fjl** 11:15
just implement the receipt and status message changes

**.fjl** 11:18
I can also just run a pruned node on Sepolia with eth/69 enabled, for interactive testing

**.fjl** 11:19
the hive eth protocol tests will also be updated for this, but note it's not super easy to test history expiry there

**.fjl** 11:19
I will just add some basic test vectors for invalid blockrangeupdate


### 2025-04-14

**joshiedo** 13:02
confirming that we are only dropping bodies and receipts, while headers remain in devp2p ?

**smartprogrammer** 13:07
that is my understanding yes.

**gtrintinalia** 13:34
Besu is also ready to start testing eth/69

**pipermerriam** 14:34
Correct


### 2025-04-15

**.fjl** 09:33
so how shall we do this?

**.fjl** 10:03
I have two mainnet nodes to connect to for you:

**.fjl** 10:03
- `enode://c360b70aad83afceafd047bdeee2327493d1b7204a9005a2680fd3b65680470de0f9ba0d6972c4383262acdfabde42e8af8dbbf0155bfb749dfce743b210d3eb@51.195.60.228:30303`
- `enode://cf59732f86c02037a89003b674b1be32317c984f9ef4938c15279e838ef5aebdb73e59bd58333c638505e529aefb7867061a605fe5bd43be0b0748b317c576b1@51.195.61.87:30303`

**.fjl** 10:04
both have eth/69 enabled, one of them is syncing and should be sending more frequent block range updates

**.fjl** 23:19
just to clarify, these are mainnet nodes


### 2025-04-16

**.fjl** 08:50
let me know if you've been able to connect successfully

**gtrintinalia** 12:10
yeah, my node is syncing from 0xc360b70aad83afce. I can see in the logs some block range updates:

`Received blockRange=[0, 22280516, 0x714734c36fa31c8bb877ffa49154a015740c65460b508b9bbeb38cc6cfb20779] from peer=0xc360b70aad83afce...`

And Status message seems okay
`Received status message from 0xc360b70aad83afce... enode://c360b70aad83afceafd047bdeee2327493d1b7204a9005a2680fd3b65680470de0f9ba0d6972c4383262acdfabde42e8af8dbbf0155bfb749dfce743b210d3eb@51.195.60.228:30303 (Geth/v1.15.9-unstable-dfc066a0-20250415/linux-amd64/go1.24.2) with message 0xf8514501a0d4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3c6849f3d22548080840153f83aa0d1ec9fc51eac457f9eb7756256294b9566bb0921f43b4e323c3896485f95c37e`

**gtrintinalia** 12:30
The other node (0xcf59732f86c02037) keeps sending  range: `"0x","0x","0xd4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3"` in the status message

**.fjl** 15:03
yeah the other node is not synced yet

**.fjl** 15:04
but it should probably send its latest available block instead of genesis/0

**.fjl** 15:04
I'll fix this

**.fjl** 15:16
should be fixed now

**.fjl** 15:16
and I see your peer

**.fjl** 15:20
looks like your node keeps rejecting me

**.fjl** 15:20
```
DEBUG[04-16|15:20:30.406] Removing p2p peer                        peercount=1 id=40e149418b276d21 duration=666.111ms req=true err="useless peer"
```

**.fjl** 15:21
what's the logic in besu for block range in status?


### 2025-04-17

**gtrintinalia** 05:31
I changed the configuration to be less strict with peers when syncing so It should not be rejected now. Also, The block range message was implemented to send blocks every 32 blocks but skip when actively syncing. I have changed it to send a block range update every minute for now for testing so your nodes should expect some block range updates.

**.fjl** 09:55
btw, we still need to figure out the precise semantics of BlockRangeUpdate

**.fjl** 09:55
in Geth, we wanted use this message to announce also the 'intent' of the node

**.fjl** 09:56
when the node is syncing in pruned mode, i.e. the earliest block is > 0, the initial updates will all look like `[earliest: 16M, latest: 0]`

**.fjl** 09:56
this was kind of the point of the previous proposal, to announce the intended earliest block in status

**.fjl** 09:59
or should we change it to always report with `earliest <= latest`?

**.fjl** 09:59
in that case, it would report `[earliest: 0, latest: 0]` initially, until the sync has started

**.fjl** 10:03
I guess it's better that way

**.fjl** 10:18
eth/69 spec update: https://github.com/ethereum/devp2p/pull/262

**.fjl** 12:01
circling back to this, it doesn't really answer my question

**.fjl** 12:01
I think we really need to agree on the semantics of BlockRangeUpdate here, like when does it lead to a disconnect

**.fjl** 12:02
otherwise we may end up splitting the network

**gtrintinalia** 13:35
Right, the pruning part is not finalized yet, so at this moment we are sending 0, but the plan is to also send the intent of the node. So we would send the pre-merge block as the earliest block regardless of the latest.

**.fjl** 14:00
thing is, I am kind of arguing against this now.

**.fjl** 14:00
I want to have the validation condition that `earliest <= latest`

**.fjl** 14:01
this only matters for a short time anyway. as soon as the client has synced some blocks, it will announce a more useful range

**.fjl** 14:01
also there is value in defining the 'available range' to be what the client can serve with GetBlockBodies, etc.

**.fjl** 14:01
that's how I have defined it in the spec now

**gtrintinalia** 14:23
It makes sense to me. No objections. How do the other clients feel about it?

**pipermerriam** 14:39
<@&652918665943056397> and <@&688101493978562687> can we get an opinion from either of your teams on this?

**ben_a_adams** 14:42
Mostly care during sync; so would prefer range to be what the peer has, not what it desires to have

Also then it makes it easier for detection as can sample anything in that range and tell if its lying.

If its what it desires to have, then is less helpful both from finding a peer that has what you need to sync and also to tell if its lying

**ben_a_adams** 14:45
Then can disconnect if peer says it has "range", and doesn't give you back something when you ask for it and it is in "range" as it is lying or very poor performing

**ben_a_adams** 15:08
Is a question on whther to do actual head block, vs safe vs finalized as top range

**ben_a_adams** 15:08
(due to reorgs); I think head is fine? Assuming reorg'd blocks can still be served by hash?

**.fjl** 15:19
It's a good question

**.fjl** 15:20
I would say, if you really want to start sampling blocks out of the range, maybe don't do it at the very top of the range

**.fjl** 15:20
Announcing head is more useful

**.fjl** 15:20
ok so it seems we agree

**.fjl** 15:26
can anyone ack the spec changes?

**.fjl** 15:26
one thing that is still unclear, is how much history we should allow clients to drop

**.fjl** 15:27
I left it a bit vague in the spec update

**pipermerriam** 15:27
pre-merge is what is defined in the EIP...  maybe I'm misunderstanding this statement...

**.fjl** 15:27
yeah

**.fjl** 15:28
but what I mean is, should we add a hard disconnect rule such that any peer on mainnet announcing a history range with `earliest > merge` is immediately disconnected?

**.fjl** 15:28
I feel like peers who do that should be at a disadvantage somehow

**.fjl** 15:29
we don't have the framework for it yet in Geth, but I think how we'll handle this is to keep some room in the peerset for ones like this

**pipermerriam** 15:29
I generally agree... though I think we should focus on the main fix for this which is allowing them to drop it by keeping moving forward with full 4444s over the next year.

**smartprogrammer** 15:29
this wouldnt be useful, unless we deprecate all pre eth/69 protocols

**.fjl** 15:30
I'll think about it some more and leave it vague for now

**ben_a_adams** 23:36
If you are announcing what you have; and syncing backwards then earliest is likely to be `earliest > merge`? 

So would disconnect people syncing

**ben_a_adams** 23:39
Disconnect peers that advertise a range and if you ask them for a random block in that range don't give it back (i.e. lying peers)

**ben_a_adams** 23:41
TaS = Trustiness availably Sampling 😅

Can you trust the range they say? Well you can test it


### 2025-04-18

**kolbyml** 07:16
[**E2HS**(Execution Layer History) SPEC](<https://github.com/eth-clients/e2store-format-specs/blob/main/formats/e2hs.md>) - **full execution layer history** for execution clients, provides data from genesis to latest, headers are accompanied by proofs of canonicalness.

Here is a link to download E2HS files <https://e2hs.ethportal.net/index.html>. I am uploading E2HS files 1898 to 2370 right now. So up to block 19415040. I should be able to upload files upto HEAD-8192 blocks, in a week, as I am waiting on a few PR's to be merged to continue generating the files. We will be setting up a script which uploads new E2HS files every 27 hours.

**kolbyml** 07:21
Download links to e2store files in general can be found here <https://eth-clients.github.io/history-endpoints/>

**.fjl** 07:38
Interesting. I did not consider this. Does any client actually sync blocks backwards?

**.fjl** 09:00
regarding the sampling, it's something to investigate for later, but as we discussed, it doesn't really add a lot of security

**.fjl** 09:01
just means the 'fake clients' have to become a bit smarter in routing their requests

**.fjl** 09:01
one thing we could do is, couple the sampling with latency requirements, but it's a bit dangerous

**.fjl** 09:03
here's one from the bad ideas zone:

- in the server, add logic so the 'first request' from every peer within a certain time window has a minimum latency of, say, 100ms
- on the client side, when sampling history, check that response latency is < 100ms

**.fjl** 09:05
this would make it a bit harder for fake clients to use legitimate peers satisfy the sampling requests

**ben_a_adams** 09:40
I think Nethermind and Besu do after a snap sync

**ben_a_adams** 09:42
Need the head 256 blocks to start processing blocks; so want them first; or have to wait for every block to be downloaded to start processing if going forwards, which would be a long time after snap sync completes vs going backwards from head

**.fjl** 09:57
I see

**.fjl** 09:57
so you download backwards all the way, or just backwards a little bit to get some blocks to process?

**ben_a_adams** 17:52
I think all the way; depends on the sync method chosen, fast-sync, full/archive sync we go forward. However snap sync is preferred as is fastest. Then backwards sync so we can start attesting fast and minimize offline time

<@628018527470616606> to confirm

**ben_a_adams** 17:58
Also a syncing node will start with a 0 range regardless; so seems a problem to disconnect on basis that it's not the full agreed range?

**0x0e19** 17:59
good day

**ben_a_adams** 19:28
Maybe if a peers range isn't improving over time would be a better heuristic?

**ben_a_adams** 19:56
Is mostly cause to disconnect that bothers me (and does it even need to be in spec?)

**lukaszrozmej** 21:04
backwards all the way


### 2025-04-19

**.fjl** 11:34
I understand the concerns about backwards syncing. I want to agree on disconnect rules, and put something in the spec about it. Even just testing with Besu, I found it odd how they are disconnecting based on range. So it's likely we'll have to dial back these rules to a minimum.


### 2025-04-23

**parithosh** 14:17
Is there some status update on history expiry for testnets?

**pipermerriam** 16:08
I'm aware of besu and geth having done testing on releases. Can we get an update from the other EL clients?

**parithosh** 16:10
So history will be dropped on Sepolia on May 1st? Is there some docs or announcement on how people can try this out after the date? Or is it just resync post this date and the node won't have history? And where can we point them to era files/approaches to re-import history if they need it?

**parithosh** 16:11
(geth's latest release has no mention of history expiry btw)

**pipermerriam** 16:21
Each client has agency to execute this differently.  Client teams will need to make their own announcements about any changes to client behavior.  There's no unified announcement that can be made because this change doesn't impose any requirements on external facing client APIs, only on the DevP2P layer.

**parithosh** 16:24
Fair enough, but it is ~1 week before the date and we have seen no announcements about it yet? 

Maybe a compilation page, similar to das.wtf could be a place to point people to if they're interested?

**pipermerriam** 16:25
https://eips.ethereum.org/EIPS/eip-7927 ?

**parithosh** 16:26
Okay, so EIP + client docs is the canonical approach

**parithosh** 16:28
Is anyone hosting the era files for sepolia already? That's the agreed upon fallback mechanism right? Or what is the recovery mode if every node on the network drops history?

**pipermerriam** 16:28
https://eth-clients.github.io/history-endpoints/#sepolia

**parithosh** 16:29
Thank you! 😄

**pipermerriam** 16:37
With May 1st coming up quickly, I'd like to aggregate information from each client about how client behavior will change.  Can I get either a response posted here (https://ethereum-magicians.org/t/history-expiry-meta-eip/23359) or a link to your client documentation on this?  Sepolia drop is May 1st and then Pectra not long after.


### 2025-04-24

**s1na** 15:56
shared a short update https://ethereum-magicians.org/t/history-expiry-meta-eip/23359/2


### 2025-04-25

**ben_a_adams** 00:49
Follow up on ACD call today; Sepolia history drop was merged to Nethermind master 2 days ago https://github.com/NethermindEth/nethermind/pull/8469

**yorickdowne** 20:14
Can I make a thread here for testing? Tried expiry by pruning an existing full DB with Geth and Nimbus on Sepolia - it's not happy, Nimbus keeps following chain but Geth says it's not getting updates from consensus and does not import blocks as a result. 
Replacing Nimbus with Teku resolved it, so I'll point a very, very cautious finger at Nimbus here

**tersec** 20:15
The current history expiry is basically an EL exercise

**tersec** 20:16
CLs have done "history expiry" for a long time

**yorickdowne** 20:17
I am saying that when I am expiring this for Geth, it throws Nimbus for a loop from what I can see, and then Geth doesn't get FCUs any more and stops following chain

I saw these logs on Geth during:
```
execution-1  | INFO [04-25|20:06:04.959] Log index head rendering in progress     "first block"=5,843,907 "last block"=8,194,733 processed=88 remaining=0 elapsed=7.381s
execution-1  | INFO [04-25|20:06:04.959] Log index head rendering finished        "first block"=5,843,907 "last block"=8,194,733 processed=88 elapsed=7.381s
execution-1  | WARN [04-25|20:07:00.730] Served eth_feeHistory                    conn=172.23.0.5:43552 reqid=3950 duration="115.303µs" err="request beyond head block: requested 8194830, head 8194733"
execution-1  | WARN [04-25|20:07:00.730] Served eth_call                          conn=172.23.0.5:43556 reqid=3951 duration="376.427µs" err="header for hash not found"
execution-1  | WARN [04-25|20:07:00.730] Served eth_feeHistory                    conn=172.23.0.5:43552 reqid=3952 duration="43.245µs" err="request beyond head block: requested 8194830, head 8194733"
execution-1  | INFO [04-25|20:07:09.491] New local node record                    seq=1,737,642,312,626 id=b6485ff2b2809f01 ip=152.53.47.180 udp=23617 tcp=30313
execution-1  | WARN [04-25|20:08:06.576] Beacon client online, but no consensus updates received in a while. Please fix your beacon client to follow the chain!
execution-1  | WARN [04-25|20:09:01.293] Served eth_feeHistory                    conn=172.23.0.5:53624 reqid=3953 duration="77.687µs" err="request beyond head block: requested 8194840, head 8194733"
execution-1  | WARN [04-25|20:09:01.294] Served eth_getLogs                       conn=172.23.0.5:53640 reqid=3954 duration="273.614µs" err="unknown block"
execution-1  | WARN [04-25|20:09:01.294] Served eth_call                          conn=172.23.0.5:53650 reqid=3955 duration="364.431µs" err="header for hash not found"
execution-1  | WARN [04-25|20:09:01.294] Served eth_feeHistory                    conn=172.23.0.5:53624 reqid=3956 duration="63.687µs" err="request beyond head block: requested 8194840, head 8194733"
```

**yorickdowne** 20:17
Yes it's an EL exercise, and it interacts with what CLs expect / how they talk to the EL

**yorickdowne** 20:18
Replace Nimbus with Teku and all is well

**yorickdowne** 20:19
Separate question: When pruning history from an existing Geth DB, am I expecting Pebble to release disk space? And in what time frame? Because so far, it hasn't <:harold:1019414542075297892>

**tersec** 20:21
can you provide (ideally debug) logs of what Nimbus is doing?

**yorickdowne** 20:21
I think __feeHistory above is another app,, but _getLogs may have been Nimbus ... still trying to get deposit data that way despite 6110

**tersec** 20:21
Nimbus doesn't ever call feeHistory

**yorickdowne** 20:21
Yes I can one sec

**yorickdowne** 20:21
Yep that's another app

**tersec** 20:22
it is, yeah, it's one of the things we'll address, but not in the mainnet release

**tersec** 20:23
the eth1 chain syncer is separate code which runs regardless

**tersec** 20:23
it's more interesting that its not getting the responses it wants is causing issues though

**yorickdowne** 20:25
Yeah give me like 5-10 minutes to make sure I have a good reproduction, and then I'll upload debug logs

**yorickdowne** 20:25
OK I have "beacon client online but no consensus updates" warning from Geth ... let me grab Nimbus logs to date

**yorickdowne** 20:26
Nimbus is still backfilling but that should not, I hope, kill things ... it didn't before pruning Geth history

**yorickdowne** 20:28
Can you get <https://www.dropbox.com/scl/fi/j9bkbmirqjfbdgn2r095x/nimbus-dbg-geth-expiry.log?rlkey=ikwd6pvj6227hcgx9bdljr5qf&st=3ooznjr0&dl=0> <@654267572107083777> ?

**tersec** 20:30
yeah, got it

**tersec** 20:37
it's hard to say, under certain circumstances backfill monopolizes bandwidth. But there's a more interesting, maybe, thing going on in that log.

In the slot where it goes from something like 5 to 1 peers:
```
consensus-1  | DBG 2025-04-25 20:24:23.231+00:00 Failed to get block data                   topics="overseer" peer=16U*XpQqtK peer_score=150 peer_speed=2588.0 index=0 reason="Failed to receive blocks on request, reason: (kind: ReceivedErrorResponse, responseCode: ResourceUnavailable, errorMsg: \"Execution layer not synced\")" direction=backward sync_ident=main
consensus-1  | DBG 2025-04-25 20:24:23.467+00:00 Failed to get block data                   topics="overseer" peer=16U*XpQqtK peer_score=0 peer_speed=2383.0 index=0 reason="Failed to receive blocks on request, reason: (kind: ReceivedErrorResponse, responseCode: ResourceUnavailable, errorMsg: \"Execution layer not synced\")" direction=backward sync_ident=main
consensus-1  | DBG 2025-04-25 20:24:23.823+00:00 Failed to get block data                   topics="overseer" peer=16U*XpQqtK peer_score=-150 peer_speed=2167.0 index=0 reason="Failed to receive blocks on request, reason: (kind: ReceivedErrorResponse, responseCode: ResourceUnavailable, errorMsg: \"Execution layer not synced\")" direction=backward sync_ident=main
consensus-1  | DBG 2025-04-25 20:24:25.928+00:00 Failed to get block data                   topics="overseer" peer=16U*TBWEvv peer_score=400 peer_speed=387130.0 index=1 reason="Failed to receive blocks on request, reason: (kind: InvalidResponseCode)" direction=backward sync_ident=main
```

The syncing happening here is CL not EL syncing, it's trying to get information from CL peers about CL blocks which are presumably in the 5 month retention window, and the responses it's getting are "Execution layer not synced"

**tersec** 20:38
once it loses the CL peers it stops syncing entirely, and that's the proximate cause of what Geth sees/doesn't see. What I don't yet know is how to interpret those logs (the next step is it descores the peers in each case leading to disconnection)

**yorickdowne** 20:39
Roger. If you have a PR to try at some point, or a config change, @ me here and I'll deploy and test

**tersec** 20:39
This `Execution layer not synced` message doesn't appear to be something Nimbus can generate:
```
nimbus-eth2$ rg "Execution layer not synced" | wc -l
0
```

**yorickdowne** 20:41
I can try and resync Nimbus to make sure this isn't a red herring ... it could be entirely unrelated to history expiry

**tersec** 20:41
well, partly it starts out in your logs having not that many peers, too, but maybe it dropped from a more usual amount

**yorickdowne** 20:41
I am doing a lot of testing and restarting, so this is low to start

**tersec** 20:42
anyway, peer count seems to be the most direct antecedent of the issues, it was low then it went to 0

**tersec** 20:42
and I'm not sure how "Execution layer not synced" is even a sensical answer to a CL block request

**tersec** 20:42
even as an error

**tersec** 20:43
the direction=backward there does indicate it's while doing backfill

**yorickdowne** 20:45
OK so I resynced Nimbus. Same thing, I see peers ... it goes to 0 but then back up to 2 and 1, that might just be what happens after restart. But Geth doesn't get to follow the chain

**yorickdowne** 20:45
"no consensus updates received" from Geth, and Nimbus has 5 peers

**tersec** 20:48
is Nimbus following its chain

**yorickdowne** 20:48
You know what, a thousand apologies. Red herring. Fresh sync of Geth without expiry, same issue. Let's take it out of this channel

**yorickdowne** 20:49
Yes it appears to be. Hopping over to your Discord


### 2025-04-26

**yorickdowne** 04:21
Feedback on Geth DB disk space with history expiry: At least on Sepolia, not as impactful as hoped-for. Is this expected?

Full:

```
eth-sepolia_geth-el-data                                           1         589GB
```

With history expiry `--history.chain postmerge`, fresh sync:

```
eth-sepolia_geth-el-data                                           1         571.4GB
```

**yorickdowne** 04:22
Full geth command line for the fresh sync: `geth --http --http.addr 0.0.0.0 --http.vhosts=* --http.corsdomain=* --port 30313 --http.port 8545 --ws --ws.addr 0.0.0.0 --ws.port 8546 --ws.origins=* --metrics --pprof --pprof.addr 0.0.0.0 --authrpc.jwtsecret /var/lib/geth/ee-secret/jwtsecret --authrpc.addr 0.0.0.0 --authrpc.port 8551 --authrpc.vhosts=* --maxpeers 50 --datadir /var/lib/geth --sepolia --history.chain postmerge --verbosity 3`

**kolbyml** 05:39
All the pre-merge era1 files for sepolia is `0.7975 GB`
All the pre-merge era1 files for mainnet is `458.49 GB`

**kolbyml** 05:43
So I don't think there is much at all to prune on sepolia compared to mainnet

**kolbyml** 05:44
Not a perfect metric, but mainnet's pre-merge history is roughly `458.49/0.7975=574.90` times bigger then sepolia's

**yorickdowne** 05:48
Perfect thank you!


### 2025-04-27

**yorickdowne** 10:00
And yep confirmed: I pruned mainnet history and it freed 385 GiB, give or take

**yorickdowne** 10:01
That’s roughly a year of runway - by which time hopefully there’s full 4444, or at least more expiry


### 2025-04-29

**.fjl** 10:53
regarding eth/69, I think the spec is ready now: https://github.com/ethereum/devp2p/pull/262

**.fjl** 10:54
I have updated the text and removed the note about checking the announced range

**.fjl** 10:54
let me know if you guys consider it good to merge


### 2025-05-01

**alexb5dh** 09:01
Hey, are any of these still functioning?
I'm working on eth/69 for Nethermind, connected with these a few weeks ago, but would like to test again after some fixes.

**.fjl** 09:01
No we recycled the nodes for something else

**.fjl** 09:01
I can get one up again

**alexb5dh** 09:01
That would be great

**.fjl** 16:09
- `enode://a026343a0b87878626aa62adf67a0d053233dc210b3be1b3559b70e6e1dfc01a86b11a04ca8c2389f3d85e94d4a2a57a609afce4375a96d3f0f982eafe6766ed@51.195.61.121:30303`
- `enode://bac4f9d9fd142d1c07197857231899ea881b0884f562a30ce96a60963ac07f2c91a40b64dea4b47ea3b2b93b3bb7d40bff48acf16b8f304ad54815dda65d7b89@135.125.189.38:30303`

**barnabasbusa** 17:06
Any EL clients have experimental/production flags to disable syncing any pre merge history?

**alexb5dh** 17:08
Thanks, will test


### 2025-05-02

**alexb5dh** 11:03
How often do they send `BlockRangeUpdate`?

**.fjl** 11:26
Should be every 32 blocks

**.fjl** 11:27
However, an update will only be sent if there is chain progress

**.fjl** 11:27
One of the nodes is syncing so it should have different updates


### 2025-05-05

**lukaszrozmej** 12:03
late to the party but Nethermind disconnects based on FCU and finalized block hash, if the peer doesn't have finalized block we disconnect it.

**.fjl** 13:52
but that's not ok

**.fjl** 13:53
if the peer is syncing, it will not have the finalized block

**.fjl** 13:53
so your rule would effectively disconnect all syncing peers

**lightclient** 14:27
do we have a new deadline for trying to drop history on sepolia?

**parithosh** 14:29
^ or what is the plan? We're happy to include history expiry as a topic on ACDT and push for it over the next weeks to get it on mainnet.

**lightclient** 14:38
June 1 deadline?

**barnabasbusa** 14:39
bump on this

**barnabasbusa** 14:41
Also would like to begin testing dropping history at arbitrary heights, not just pre merge. It would be very good to have a flag to do that (even if its a dev flag/hidden flag). I'm guessing to ensure that new peers can still sync, we would need to have the portal stack ran in kurtosis too for this?

**barnabasbusa** 14:42
<@240180844130598912> how complex is the portal stack right now?

**barnabasbusa** 14:42
could I run a single docker container and be up and running?

**pipermerriam** 15:11
<@412614104222531604> I think we'd need to do some experiments to make this work but I think it's doable.  Few things come to mind:

- Likely some modifications we'd need to do on our end because much of what is in the clients is mainnet centric and my guess is that there'd be a few things that would need to be adjusted to make the clients network agnostic.
- Tiny networks of only a small number of nodes may behave weird.  Again, likely small client modifications necessary to make this work.
- Initializing data into those nodes would also probably need a little work.  

We have our weekly implementers call happening in 20 minutes.  Link will be announced in <#1331655016993394770> .  I'll add this as an agenda item for us to discuss.


### 2025-05-06

**siladu** 04:05
Is this for sepolia or mainnet?

**siladu** 04:08
I thought sepolia happened on May 1 but this comment making me doubt 🙂
https://discord.com/channels/595666850260713488/953349957400821860/1368957391877570580

**advaitasaha** 12:17
nimbus-eth1 does have experimental support using `--history-expiry=true` and you can mention block height using `--debug-history-expiry-limit=<blockNumber>`
Though this works only for sepolia and mainnet, but we can extend the support for custom networks

**gtrintinalia** 22:48
Besu also has the flag `--Xsnapsync-synchronizer-pre-merge-headers-only-enabled=true` and block height can be set in the genesis file


### 2025-05-07

**barnabasbusa** 06:35
custom network support would be great

**barnabasbusa** 06:35
any way to specify dropping history at arbitrary height?

**gtrintinalia** 06:39
Not by flag. We can specify the height in the genesis file. Is a flag better for testing? If so, we can introduce it


### 2025-05-08

**lukaszrozmej** 20:46
let me clarify it, we disconnect based on that rule, but only when we are syncing for the first time, so if we are syncing for the first time.

**lukaszrozmej** 20:47
Although peer syncing headers will have finalized block very quickly

**lukaszrozmej** 20:54
as we ask only for header

**lukaszrozmej** 20:55
the idea is to check if we are on same'ish fork


### 2025-05-11

**alexb5dh** 23:32
Just noticed that Geth eth/69 PR changes how tx-type is serialized - `WriteByte` was used before, but now it's `WriteUint64`:
https://github.com/ethereum/go-ethereum/pull/29158/files#diff-c74fb8525827c317c4051289be8a1c5e9e14e42124fec4833eb7665793e303d9R161
Is this intended? If yes, probably should be mentioned in the EIP, as `0` (legacy type) will now be serialized as `0x80`.


### 2025-05-12

**gtrintinalia** 04:32
I think this should match with the NewPooledTransactionHashes eth/68 types. Legacy type is serialized as `0x00` if I am not wrong

**.fjl** 08:23
no it should be `0x80`

**.fjl** 08:23
`0x00` is invalid in RLP

**.fjl** 08:24
<@275441691312390144> that link you posted doesn't work for me, it doesn't seem to point to any specific place in the diff

**.fjl** 08:24
the encoding of receipts has changed in eth/69 to be the same across all tx types, so we are now including the type byte even for legacy transactions

**.fjl** 08:25
in the consensus encoding, receipts do not have a type byte at all

**alexb5dh** 09:43
Should point here
[attachment: image.png]

**.fjl** 09:49
yes

**.fjl** 09:49
it's correct like this

**.fjl** 09:49
for eth/68, we do not encode the type byte for legacy tx, so it's always > 0 (see condition in code). And the consensus encoding specifies tx-type to be exactly one byte.

**.fjl** 09:50
for eth/69, we encode it as an integer (0 = 0x80, 1 = 0x01, ...)

**alexb5dh** 10:20
This change from encoding as a byte to encoding as an integer - does it implicitly follow from some part of EIP?

**.fjl** 10:20
it just follows the eth/69 EIP: https://eips.ethereum.org/EIPS/eip-7642#receipts-message-changes

**alexb5dh** 10:22
So `receipt = [tx-type, post-state-or-status, cumulative-gas, logs]` means `tx-type` should be encoded now, instead of just written directly as a byte, is this correct?

**.fjl** 10:22
yes

**.fjl** 10:22
the previous encoding is weird, the eth/68 one I mean

**.fjl** 10:23
so for eth/68, we use the same encoding that is also used for hashing receipts in a block

**.fjl** 10:24
there, we encode legacy as just a list, and non-legacy as `rlp(type || [...])`

**.fjl** 10:25
this notation means: we create a byte slice containing `type` concatenated with the RLP list `[...]`, then we encode that byte array as RLP again

**.fjl** 10:25
in eth/69 it's much simpler, there is no 'nested' RLP byte array, and all the types are encoded the same

**.fjl** 10:26
notably, in eth/68, the `type` is not RLP-encoded at all, since it is just the prefix of the inner byte array

**alexb5dh** 10:27
yeah, it makes sense now, thanks

**.fjl** 10:31
could I get another status update about client readiness please?

**.fjl** 10:31
can I merge the spec update?

**.fjl** 10:32
should we do some more formalized testing, or should we just put eth/69 in client releases and work out any issues on the network?

**alexb5dh** 10:52
From Nethermind side - P2P communication with all messages changes works fine, but I still have a bit of work remaining on our peer strategies


### 2025-05-14

**pipermerriam** 17:04
Anyone have numbers on the rough current size of the post-merge historical data?

**kolbyml** 22:30
For headers,bodies,receipts history only?

**kolbyml** 23:53
<@364458974906548225>  all post-merge data as seen from E2HS files is 448.747GB, so index 1896 to 2741. All the history is 913.767GB. This includes proofs anchoring the header though, but this should give a good idea. All the data is compressed with snappy as well for context


### 2025-05-15

**yorickdowne** 12:46
I am looking through PRs and chatting, and I see different views of what "pre-merge" is. I am keen that there's a "right" answer that all clients use

I see it as:
Sepolia: Terminal PoW block <https://sepolia.etherscan.io/block/1450408>, PoS transition block <https://sepolia.etherscan.io/block/1450409>
Mainnet: Terminal PoW block <https://etherscan.io/block/15537393>, PoS transition block <https://etherscan.io/block/15537394>

<@341574016160497665> has been kind enough to indulge me on this and dug out the relevant bits of the EIP:

<https://eips.ethereum.org/EIPS/eip-3675>

Terminal PoW block: A PoW block that satisfies the following conditions – pow_block.total_difficulty >= TERMINAL_TOTAL_DIFFICULTY and pow_block.parent_block.total_difficulty < TERMINAL_TOTAL_DIFFICULTY. There can be more than one terminal PoW block in the network, e.g. multiple children of the same pre-terminal block.

TRANSITION_BLOCK The earliest PoS block of the canonical chain, i.e. the PoS block with the lowest block height.

The blocks above fit that spec, from what I can see

**yorickdowne** 12:52
Therefore, to expire all PoW block history:
Sepolia, expire `1450408` and earlier
Mainnet, expire `15537393` and earlier

Of course it's also fine to keep the Terminal PoW block. I'm just looking to see that all clients handle it the same way.

**yorickdowne** 13:11
Updating official docs for the merge with terminal PoW block and PoS transition block numbers for at least the networks that are still live - Sepolia and mainnet - would be gravy

**.fjl** 17:24
We are using these blocks: https://github.com/ethereum/go-ethereum/blob/master/core/history/historymode.go#L79

**siladu** 19:43
So your definition of “merge block” is the terminal pow block?

**kolbyml** 19:44
Era1 only supports 0-15537393 as it is a format for Pre-merge blocks. Era1 one is based off the HistoricalAccumulators Portal made for proving pre-merge headers

**kolbyml** 19:44
HistoricalRoots from the BeaconState are used to prove headers from 15537394 to pre-capella, etc

**siladu** 19:47
Sounds like …394 is the _second_ PoS block according to fjl 🤔

**kolbyml** 19:48
Oh yeah looks like his comment is off by 1, is that what you are pointing out?

**kolbyml** 19:49
The code looks right though

**siladu** 19:50
You and <@219015859182632960> agree. As long as we’re starting from `last era1 block + 1` then should be fine

**siladu** 19:53
Just trying to confirm the correct block 🙂

**kolbyml** 19:54
It looks like geth expires 0 to 15537392, if I understand their comment right. Which is fine, but it is also fine if clients prune 0 to 15537393.

**kolbyml** 19:55
As longer as 15537394 and after isn't pruned I think it is fine

**siladu** 19:56
Yeh one potential issue is if you full sync and bootstrap from era1 but there’s a gap. Pruning one less than you could might be fine depending on how the code handles it

**kolbyml** 19:57
Yeah pruning less should always be fine 👍. 

> Yeh one potential issue is if you full sync and bootstrap from era1 but there’s a gap
I am a little confused what you are referring to here, what do you mean by gap. As in if 15537394 wasn't avaliable on Devp2p? so like a gap between what is available from Era1 and Devp2p then a full sync wouldn't be possible. Is that the concern you are pointing out?

**siladu** 20:13
Think I'm getting into implementation details here so should be fine. Agree devp2p will have block 15537394. Just need to ensure your client doesn't try to start its requests from the wrong  block (+2 instead of +1) is what I meant. 

Knowing the last era1 block was the important info for me 👍

**yorickdowne** 20:27
Right that’s where I’m confused 

```

    params.MainnetGenesisHash: {
        BlockNumber: 15537393,
        BlockHash:   common.HexToHash("0x55b11b918355b1ef9c5db810302ebad0bf2544255b530cdce90674d5887bb286"),
    },
    // sepolia
    params.SepoliaGenesisHash: {
        BlockNumber: 1450409,
        BlockHash:   common.HexToHash("0x229f6b18ca1552f1d5146deceb5387333f40dc6275aebee3f2c5c4ece07d02db"),
    },
}
```

On Sepolia this prunes up to the transition block (first pos block) and prunes the terminal pow block.

Whereas on Mainnet that number prunes up to the terminal pow block and doesn’t prune the terminal pow block.

I’m not deep enough in the protocol to say whether that’s an issue. To prune less on mainnet seems fine; I don’t know whether era1 in Sepolia contains the terminal pow block - if it does it’s also fine.

There’s a part of me that really likes consistency across chains and clients - do or do not prune the terminal pow block. And, not a hill I’m defending particularly strongly.

**.fjl** 20:34
we can change this still

**.fjl** 20:36
as noted in the comment, the block should be the "first post-merge block", and we prune "up to but excluding" that block

**.fjl** 20:36
so this means we have the intention of pruning the terminal PoW block as well

**kolbyml** 20:49
Would you guys be able to add your Java Era1 library to our list of E2store format library/implementations list <https://github.com/eth-clients/e2store-format-specs>

**siladu** 20:51
I think the spec might have been -1 out as well. Have tried to clarify https://github.com/ethereum/EIPs/pull/9779/files

**siladu** 20:56
Your configured sepolia block is the first PoS one which makes the comment correct, but mainnet is configured as terminal PoW block, so mainnet should be  `15537394` according to the comment.


### 2025-05-16

**matildaclerke** 05:46
Sure can, <@240180844130598912> . Here's a PR: https://github.com/eth-clients/e2store-format-specs/pull/11

**kolbyml** 05:54
Awesome, thank you very much 🙏

**smartprogrammer** 06:39
Hey <@194432762315407360> ,
should we expect STEEL or EELS to implement some tests for eth/69? would not like to merge the PR before then

**smartprogrammer** 06:39
CC, <@892053833121923094>

**.fjl** 07:04
you mean, would not like to merge the implementation in Nethermind before then?

**.fjl** 07:05
I will finish the updates for the eth protocol testing tool today. It's the thing that runs the devp2p "eth" tests on hive.

**.fjl** 07:06
We'll have some tests for the receipts there, and some for BlockRangeUpdate

**.fjl** 07:07
But the BlockRangeUpdate can't be fully tested anyway, since it relies on history expiry

**.fjl** 07:07
the only thing I can test is that the client does not reject the test peer when it announces incomplete history

**smartprogrammer** 07:31
Thank you very much, let me know if you need anything from our side. Would love to help.

**.fjl** 15:23
eth/69 now merged in geth

**.fjl** 15:23
if you run hive now, it should use the new tests

**.fjl** 15:24
```
./hive --sim devp2p --sim.limit eth --docker.nocache devp2p --client-file clients.yaml
```


### 2025-05-17

**.fjl** 11:09
looks like I forgot to enable the BlockRangeUpdate test

**.fjl** 11:09
fixing now


### 2025-05-18

**.fjl** 16:51
So far, the only other client that has enabled eth/69 on the default branch is nimbus

**.fjl** 16:52
However, it appears Nimbus does not validate received BlockRangeUpdate. My test sends an invalid announcement with earliest > latest and expects a disconnect, but Nimbus just keeps the connection open

**.fjl** 16:53
<@&595681804422479873> ^^

**.fjl** 16:53
https://hivetests2.ethdevops.io/suite.html?suiteid=1747568995-c5cb8c9886dce0c681fb730ccfe8c348.json&suitename=eth#test-29

**advaitasaha** 16:54
Looking into this tomorrow 
Indeed it hasn’t been tested well

**.fjl** 21:18
I've also been wondering if we should require checking the blockhash against existing history

**.fjl** 21:18
Like, if a node sends a BlockHashUpdate where the hash is a known block with a different number than the announced one

**.fjl** 21:19
It's a weird corner case though

**tersec** 21:25
depends on finalization status, no?

**.fjl** 21:42
No I mean something else. The validation should NOT check that the announced block number corresponds with the hash, otherwise we will split the network on a chain split, which is not good.

**.fjl** 21:42
But we could check that the hash matches the number, if we know the block.


### 2025-05-19

**advaitasaha** 14:49
should be fixed now


### 2025-05-28

**.fjl** 17:12
<@&652918665943056397> <@&836981603216654336> any updates regarding eth/69 testing? did you try the hive tests?

**.fjl** 17:12
should we add it to the fusaka interop devnets as well?

**ben_a_adams** 17:27
Doesn't look like we've added the hive tests yet; though was a comment on PR that we were waiting for them 🙂

Pinged the team to pick them up

**.fjl** 17:28
It's mostly just about the concern raised previously, you guys wanted to try some tests before merging the PR

**.fjl** 17:29
I think we can also kind of test in prod with this

**siladu** 23:37
<@1258568675531690014> <@761154847432769577>

**matildaclerke** 23:39
I haven't personally done much testing, but I did have one node use exclusively eth/69 and it managed to partially sync. Not sure about the hive tests, Gabriel might know more

**gtrintinalia** 23:41
I like the idea of enabling eth/69 in the fusaka interop devnets

**.fjl** 23:42
So one problem is, we can't really test sync against mainnet until a significant number of users have upgraded to a node version that supports it. Geth has eth/69 on master branch, so it will also have it in the devnet. If it's easy for you, maybe merge it to your devnet branch, then we will see if it has issues during the interop event.

**gtrintinalia** 23:48
eth/69 is merged already but disabled by default, so we can enable it for the next devnets


### 2025-05-29

**.fjl** 10:39
they ran now with besu: https://hivetests2.ethdevops.io/suite.html?suiteid=1748505199-6ec16359c66ebfd6e898fc8eaf46e756.json&suitename=eth#

**.fjl** 10:52
it seems we may need to adapt the tests to deal with some requests sent by besu

**gtrintinalia** 22:27
`BlockRangeUpdateInvalid` fails because Besu will try to confirm the latest block from a peer when status is exchanged. This will change soon

**gtrintinalia** 22:28
But I can see the invalid message and the disconecction in the logs


### 2025-05-30

**matildaclerke** 05:30
FYI: Besu 25.6.0-RC1 pre-release for testing (with documentation) on Sepolia is available here: https://github.com/hyperledger/besu/releases/tag/25.6.0-RC1


### 2025-05-31

**alexb5dh** 09:59
Fixing failing Hive tests for Nethermind, should be ready at the start of the next week


### 2025-06-03

**matildaclerke** 03:03
How is everyone getting on with dropping history on Sepolia? For besu, we have 5 nodes with history dropped and they seem to be doing fine

**tersec** 03:04
(how) does https://discord.com/channels/595666850260713488/1331655016993394770/1379237100578148422 affect history expiry, if at all?

**matildaclerke** 03:12
Imo, it doesn't have to affect history expiry at all at this stage. The main concern we (besu) had was that Piper was a major champion for history expiry and that may not necessarily continue with the shake up.


### 2025-06-09

**yorickdowne** 14:56
In case it's not already being tracked, I've been seeing failures on a Geth with expired history (fresh sync) on Sepolia. https://discord.com/channels/595666850260713488/1377908935905906708/1381647577136496792

**yorickdowne** 14:57
If this is new I can open an issue; if it's already being tracked then all good

**.fjl** 17:40
Please open an issue!


### 2025-06-10

**yorickdowne** 07:58
31999 is open.

**yorickdowne** 07:59
`1348618212861935681` for the ban hammer, scam discord invite


### 2025-06-26

**matildaclerke** 04:19
Hey all, I've been modifying some of besu's RPC responses to match the JSON-RPC spec, but it occurred to me that I've seen something about returning a 4444 error code when a request is asking for pre-merge blocks that have been pruned. Does anyone know where I can find that spec change? Or if we've decided on doing anything in particular for missing block data?

**lightclient** 11:42
Yes geth returns error `4444` if we can tell a request cannot be fulfilled due to history prunning. It isn't represented in the json-rpc spec yet because we haven't added error codes to spec officially

**lightclient** 11:42
https://github.com/ethereum/go-ethereum/blob/a92f2b86e33e49ec23e67fa0e17eaabf99cc9645/core/history/historymode.go#L94-L98

**siladu** 19:25
If someone requests eth_getBlockBy* we can still return header data, so a partial response is possible. Is there any reason not to do that?

**.fjl** 22:09
It's a good point, but I think we shouldn't

**.fjl** 22:09
The response should be complete as expected by the API

**siladu** 22:37
Personally I think the API should change to accommodate - unless there's another existing way to obtain the header data?

If not returning partial data, then introducing a new endpoint to the spec just for headers could be viable, I think some APIs do this already.

I prefer partial as it's less of a breaking change for users that only care about the header portion, but obv still breaking for anyone relying on the body.

**.fjl** 22:39
I agree it may be a good idea to add header requests


### 2025-06-27

**deme1744** 11:06
This new method could also be useful in Portal context when not running a Portal node fully integrated but as separate binary


### 2025-07-06

**notnotstorm** 01:18
what is the reasoning behind including receipts in era files? why not just include the pure history of headers+bodies?

**sky.cactus** 04:46
You need historic state to regenerate receipts, and receipts are the most commonly needed piece of history.

**notnotstorm** 05:38
history vs receipts seem like separate concerns

if someone wants to replay history for syncing/validation purposes they should only download the pure history of headers+bodies

if someone wants to process the receipts we should accommodate this with parquet archives. parquet files are naturally compressed + queryable + compatible with many data tools. they the industry standard form factor for this type of usecase

including the receipts would also add significant bandwidth+complexity costs to era's distribution

**sky.cactus** 06:06
I would not be opposed separating the two.  However, receipts should not be a "second class" concern that the core devs ignore and "leave up to the community".  Receipt history should be a first class system that is fully supported natively by all clients, and on similar timelines with header/body history.

**sky.cactus** 06:07
In other words, I wouldn't support dropping receipts from era files until *after* a fully specced out and implemented alternative system for receipt history was available.

**notnotstorm** 16:41
it seems like your usecase would be best served by an archive node. you can configure the archive node to prune everything except old receipts, if that's what you wish

tacking the receipt functionality into the era format and into the history preservation mechanism feels like scope creep. this will make the system less efficient and provide less functionality than either a parquet archive or an archive node. it will also make the system more complex than it needs to be

**sky.cactus** 17:08
What you have described here isn't an archive node, it is a full node.  Archive node stores all historic state.

**sky.cactus** 17:11
Full node, historically, meant all block bodies, all block headers, all receipts, head state.  I'm not sure what the proper nomenclature is with history expiry, but I would assume "full node" would now refer to all bodies/headers/receipts since the history deletion date (and current state).

**notnotstorm** 17:42
no I meant archive node because the whole point of this channel is removing this type of data from the full node. archive nodes will maintain this functionality

**sky.cactus** 17:44
I thought this channel was related to EIP-4444 and the extra-protocol mechanisms for distributing and fetching the "expired" data?  And I thought the ERA files were that extra-protocol mechanism?

**notnotstorm** 17:51
lets not split hairs about the purpose of this channel

the era format is still not finalized. there are still decisions to be made about how these datasets will be distributed

I'm here to learn about why receipts are included in ERA. I'm also here to advocate for removing them, because afaict 1) they will make the history recovery system worse and 2) they are better served by other mechanisms like archive nodes and parquet archives

but I also have limited context on the design of ERA...if I'm missing some reasoning about why receipts should be in ERA, I'd love to hear it

**sky.cactus** 18:04
Ancient receipt history need to be distributed and available to users, ideally over P2P networks for censorship resistance and resilience.  As I understand it, ERA is the chosen format for distribution of ancient history.  There is likely value in splitting headers, bodies, and receipts into separate packages so someone can fetch only one or two of the three.  There also may be value in choosing alternative file formats for any one of them.

What I'm arguing against is just kicking receipts out entirely and leaving it up to users to figure out how to get them, or relegating their storage and availability to centralized entities (e.g., archive node RPC providers).  We have seen in the past that when clients don't ship something, it doesn't magically get built by third parties unless there is profit in doing so (e.g., MEV extraction).

**notnotstorm** 18:16
> What I'm arguing against is just kicking receipts out entirely and leaving it up to users to figure out how to get them, or relegating their storage and availability to centralized entities (e.g., archive node RPC providers)
archive nodes solve this. there is nothing new that users need to figure out. just run an archive node if you need this data and don't want to trust any third parties. prune non-receipt data if you want to reduce storage space req's. this usecase already has a robust high lindy solution. creating a redundant solution is an inefficient use of the extremely limited resource that is dev time

every bit of extra complexity added to ERA will also delay its implementation + increase the surface area for bugs. meanwhile history is growing bigger and bigger, which you often also raise concerns about

**sky.cactus** 18:21
One does not simply "run an archive node".  (reference: <https://knowyourmeme.com/memes/one-does-not-simply-walk-into-mordor>)

**sky.cactus** 18:22
Though, it sounds like you aren't actually referring to an archive node.  I think what you are suggesting is that users who want receipts should re-execute all of history from genesis, building receipts along the way, and configuring their client to drop everything *except* receipts and current head as they do so?

**sky.cactus** 18:23
This is certainly lighter weight than running an actual archive node, but it is still a quite heavy weight operation.  Re-executing all of history takes a non-trivial amount of time, and you have to download all blocks and bodies to do so (which in this scenario we are throwing away immediately after execution).

**sky.cactus** 18:24
I believe even with the strategy you are proposing, the user would need to first fetch all blocks and all bodies via ERA files, and then drop them as they execute, so the disk space requirements would be that of a full node with full history, so they wouldn't benefit much from history expiry with regards to hardware requirements, since they still need a disk big enough to hold all headers/bodies until *after* they have regenerated all receipts.

**notnotstorm** 18:31
yes that is what I'm advocating. running an archive node is a lot easier than it used to be. ppl also run archive nodes with many different pruning configurations

and yes, rsync'ing the history takes some time, but that's ok given this is a relatively niche operation compared to what the average user will be doing. those that need the extra data can do the extra steps (which again, are much easier than they used to be)

**sky.cactus** 18:36
I really don't like calling what you are referring to an archive node.  "Archive Node" has very specific meaning, which is all state history.  An archive node can execute a transaction from any block in history.  What you are describing cannot do this, so it is not an archive node by the historic and I believe common definition of archive node and I think calling that an archive node is going to cause a lot of confusion.  "Full Node" historically referred to something close to what you are describing, a node that has all history but only head state.  There may also be value in coming up with a name to differentiate nodes that store all history vs only recent history.

**sky.cactus** 18:37
> this is a relatively niche operation compared to what the average user will be doing
Most apps on Ethereum have a hard dependency on receipt history.  Very few have a hard dependency on header/body history.  I would argue that receipt history is the second most important thing for regular users after head state.  I don't think we should be calling it a "niche" use case.

**sky.cactus** 18:39
That being said, I have personally advocated in the past for dropping receipt history and discouraging apps using receipts for long-term storage, so I'm not against moving in that direction.  However, given the current state of affairs on Ethereum I don't think we can just drop support for people who want receipt history, or suddenly require them to re-execute all of history in order to run a node that serves these needed receipts.

**notnotstorm** 19:24
"archive node" and "full node" have taken on much more complex meanings than they had a few years ago. there are now a large variety of storage configuration options that ppl use. and the terms are only going to grow more blurry as nodes continue differentiating. regardless, arguing about terminology is not very useful here

**notnotstorm** 19:24
no, I'm not saying that use of receipts in apps is niche, I'm saying that ppl running full nodes themselves for financial purposes (such as yourself) are niche. most ppl running nodes are either validators or archive nodes

**notnotstorm** 19:26
yea, minimal disruption to existing workflows seems like the strongest point in favor of including receipts in ERA. still I would question why shouldn't archive nodes become the officially recommended way to handle this usecase instead. it's already implemented and it works very well


### 2025-07-07

**sky.cactus** 01:47
Terminology is very important so we can have productive discussions.  Archive node means something specific and you are using it to mean something different from everyone else, which is going to be confusing for anyone reading this conversation   if you think it isn't important, then stop calling it an archive node.

**sky.cactus** 01:50
Ah, it sounds like we are back to the same disagreement as previously.  You don't think end users being able to operate Ethereum on their computers is important and it is fine if everyone has to interface with the network through centralized providers, while I think allowing end users to access Ethereum sovereignly is one of the most important things.

**notnotstorm** 01:53
it seems that you're arguing in bad faith. I didn't say any of those things. I said the usecase was niche, which is true in the literal sense of being unusual

**sky.cactus** 01:58
That was my original interpretation of your statement of "niche".  You clarified, which leads me to my new interpretation of our disagreement.

**sky.cactus** 02:01
If you think that users *should* be able to interface with Ethereum locally without buying hardware for it, then we can discuss the merits of whether removing receipts helps or hurts that.  If you don't think that users *should* be able to interface with Ethereum locally without buying new hardware then the useful place to engage in debate is around what the purpose of Ethereum is and why we are building it.

**notnotstorm** 02:16
argument with micah

**notnotstorm** 02:16
apologies for harming the SNR of this channel

**notnotstorm** 02:16
I would like to return to the topic of: why are receipts included era files? why not just include the pure history of headers+bodies?

would love to hear from <@543900561460822016>  or other ppl who are designing the standard

**sky.cactus** 02:20
The above conversation is on topic, it sounds like you just don't like the answer?

**lightclient** 21:34
It's a fair point <@716119813675548694>. If we make receipts optional would that resolve your issue? The format should be able to easily handle optional values. It's then simply a matter of serving both forms of the data

**_shemnon** 21:53
My take on why receipts should be in the era file is that they are what are gossiped between nodes when getting a "full block" - except for the state root all other values are provable from the provided data, and removing receipts would leave a hole for calculating the "receipts root." 

If we make receipts optional why can we not, by the same logic, make block bodies optional?

**notnotstorm** 22:32
yea making the receipts optional would fix the bandwidth problem I was talking about

two other concerns:
- how much will receipts increase the implementation time? particularly the time to reach a robust reliable solution
- how much will receipts increase the complexity? especially if they become optional and now nodes need to manage edge cases and bookkeeping who has receipts vs who doesn't

my main fear is that it ends up taking a lot of dev time to implement something that already has good solutions (receipts in archive nodes and in parquet file archives)

but if receipts add minimal complexity and add minimal dev time to ERA it seems fine to include them (preferably optional)

**notnotstorm** 22:36
I was viewing this new ERA protocol purely as a history recovery mechanism. making the bodies optional seems like growing the scope to something more like a portal network 2.0, where it's being used to distribute a variety of datasets. I think this should be discouraged since there are already dataset distribution mechanisms with most/all of the properties we need, and we shouldnt allocate precious dev time + protocol complexity to reinvent the wheel

**_shemnon** 22:37
How can you regenerate the receipts without state?  That works great for the erigon history model, but not the triedb model the other clients have. Removing the receipts is akin to discarding them for geth/neth/besu

**_shemnon** 22:38
That depends on what "optional" means then.

**notnotstorm** 22:38
you're right that it would require an archive node. so reth, erigon, and now geth (with their more efficient archive node impl)

**notnotstorm** 22:40
what youre saying is a decent argument in favor of keeping them. I would just question whether this is what we should view as the default for a full node, vs just recommending archive nodes for ppl that need historical data. at least for a validator node the receipts might not be useful data, especially for the cost of hundreds of GB's

**_shemnon** 22:41
Scanning log topics is a very common use case for full nodes. I don't think it should be moved to an archive-node only state.

**_shemnon** 22:43
I think what we need is a new category of node that is lighter than a full node, but not a full light client. But I don't think there will be enough need for that until some form of stateless ships.

**notnotstorm** 22:49
ok that makes sense. I think maintaining receipt functionality in full nodes is fine as long as clients have the ability to prune this data if they choose

a scenario to avoid is validators bumping up against storage space limits due to receipt data they do not ever need. already today some ppl raise concerns about validator storage req's growing too big. so I think making this a common config for validators should not be something that waits until statelessness, whose timeline is probably years out

also in the recommended hardware specs for validators, complete historical receipts should not count toward the storage space limit, because they should be optional data not necessary for validation

**_shemnon** 22:51
What you describe is basically how history expiry started. Besu added an option to not syncing the pre-beacon blocks (with a hard-coded block hash to ensure correctness).


### 2025-07-08

**yorickdowne** 08:25
So from a home staker perspective: The use case is being able to run SSV, Stakewise vault with NodeSet, RocketPool, “others” that for better or worse <:harold:1019414542075297892> use receipts

Yes I want them all off receipts. Not sure how fast that happens.

About 50% of home users have 2TB disks still, if an informal xitter poll is anything to go by.

So the tension is: Yes, the LST protocols need to solve this by coming off receipts. In the meanwhile, they haven’t - and some maybe won’t - and so is there a way to have cake and eat, too? Set some space aside for receipts in a queryable file format, but still be able to expire history

**yorickdowne** 08:29
Parquet file actually sounds grand, but delaying anything for it does not.

So maybe receipts as an optional component in EraE files, so full nodes can grab receipts (and only those) if desired - that’d be an option clients can offer for a “node with history expiry but full receipts”.

Whether it’s then still worth the effort to specify parquet files is a good question. Once receipts are optional in EraE it may tbh easier to leave everything else to client teams: If they want to grab just the receipts from EraE and store them in parquet, they can.

**yorickdowne** 08:31
TL;DR: Home validator operators need receipts presently if they operate for an LST (which allows them to stake with less than 32 ETH and is a way to get involved with Ethereum without a large capital outlay). Allowing some way for such operators to stay on 2TB disk, run expired nodes, and still have receipts, will help them.

**notnotstorm** 16:53
makes sense. I see now that the path of least resistance is just including the receipts

making them optional seems like a nice touch for improving bandwidth and enabling validator configurations that have reduced storage capacity


### 2025-07-24

**lightclient** 20:45
Made a couple updates to the EraE format:
- reused same e2store types as defined in era1, where applicable
- receipts are now optional, if a client chooses 
- clarified how the merge transition should be handled for pre-merge fields, i.e. TotalDifficulty and AccumulatorRoot
PTAL: https://hackmd.io/@matt/eraE/edit


### 2025-07-25

**kolbyml** 17:39
Wouldn’t it be best to specify it here https://github.com/eth-clients/e2store-format-specs

**lightclient** 17:40
yeah i will make a PR to put it there soon now that most of the spec is ironed out


### 2025-07-26

**deme1744** 15:24
Maybe I am misinterpreting some of the discussions here, but I notice era files often being mentioned in the same context as "solution to individual block/receipts history requests for nodes with history pruning".

In my opinion, this is not what era files are meant to deliver, and while you can use it for that, it would not be very efficient.

Era is a storage format, not a means of distribution. Era files can be accessed over HTTP endpoints (and there is this initiative https://ethresear.ch/t/torrents-and-eip-4444/19788).
I see it as standardized and portable way of backup of the chain history. It can be used to quickly download and sync the chain from (full sync, Nimbus supports this). Or can be used when you want a full node (with history) pruning, but where the pruned part can be (re)covered still with stored era files (afaik geth supports this now in their ancient dir). 

For this latter use case separation of receipts is not really useful. For syncing over era files it would help on the download bandwidth used. Whether that is worth providing two versions of era files (with and without receipts) somewhere, I don't know.

Now for individual block/receipts requests, solutions such as Portal (or something on devp2p/ethxx) will be required.
You can of course build something in your client that requests the full era file over HTTP for individual block/receipts access and then deletes it again. But it wouldn't be efficient nor will it be a very decentralized solution.

For your home staker use case, you would indeed need to be able to import those receipts from EraE files in case you don't want to store the full EraE files with bodies included, or have full receipts separation in era. Or we get Portal history network deployed and even more disk space would be saved.

**yorickdowne** 16:19
Portal history network would be amazing. Yes I see Era as a way to sync a full node (when p2p no longer carries history), but not an ideal way to query history


### 2025-08-01

**matildaclerke** 04:31
I'm not sure this is accurate for Besu. At least with how we're currently intending to look at the existing era1 files. We're treating them as a source of block headers and bodies, and generating receipts as we build the state from nothing. From what I've heard, geth is accessing data directly in the files rather than performing any kind of import process?

**matildaclerke** 04:43
How long of a history of receipts do they need in order to be a functional node though? If the answer is "all of history", then isn't history expiry a useless proposition? I'm not up to date on LST protocols, but I don't see why they'd need receipts from 10 years ago in order to function

**yorickdowne** 08:33
<:harold:1019414542075297892>

**yorickdowne** 08:36
There’s definitely an adaptation needed by protocols here. Typically it’s from the time they deployed a contract that tracks rewards or handles key shards.

RocketPool is thinking about ways to just not use receipts for the rewards tree any more.

I am not sure what Lido and Stakewise and Stader are doing.

SSV has its node use receipts to know which key shards were assigned to it : They’d need a better mechanism.

One other way that protocols could sidestep this is to allow the node operator to specify two RPC endpoints: One just for eth_getLogs that must have all receipts, and one for all other operations that can be aggressively expired

**yorickdowne** 08:45
That however drives node operators towards centralized providers for that stuff. Which ain’t great

**yorickdowne** 08:48
So overall: If clients can query the Portal history network for things they don’t have and return the result - a bit of latency doesn’t matter here - then that’d be ideal.

Node operators aren’t pushed towards centralized providers like Infura and Alchemy.

And Ethereum is not relying on protocols stepping away from receipts. Sure, “receipts were never meant as long term storage” - and yet they were available as such and so got used for that.

I am not worrying about protocols like Chainlink here. They *also* do that and store things in receipts from the time a contract was deployed, but their operators are pros and can run full nodes with full indexing.

It’s the protocols that attract home operators that I am thinking about here.


### 2025-08-07

**marchhill** 11:59
Hi, I want to check in with other teams about whether they are deleting old headers as part of history expiry. EIP-4444 suggests that clients could prune old headers and break full sync - are we in agreement to do this?

**kolbyml** 15:45
At Devcon it was agreed upon that all nodes would keep all headers still as it is only 20gb* for the full set

**kolbyml** 15:46
So only bodies and receipts are prunable


### 2025-08-09

**jeresalo** 02:53
Hi! I was wondering if the possibility of pruning pre-Merge state in a hash-based Geth archive node was theoretically possible. My goal is to make the node lighter than the current ~20TB while still responding to eth_getProof for post-Merge blocks but not keeping any data at all for pre-Merge blocks, which I assume would make the database way smaller. The goal is to have the lightest client possible that can do this task. It doesn't necessarily have to be Geth though, but it's one of the only ones I know that supports this endpoint for historical blocks. (I think Nethermind does as well)
If anyone knows anything about this or there's a previous conversation regarding this I'd really appreciate the help, thanks!


### 2025-08-13

**s1na** 11:01
I just saw this. What you're describing is not possible in geth or any other clients as of yet I believe. But it is something clients are working towards. E.g. the new geth path-based archive mode will soon support a way to keep a configurable amount of trie history.
For now, the massive hash-based archive is the only option for proving old blocks.


### 2025-08-15

**jeresalo** 11:14
Thanks for the reply!


### 2025-09-02

**matildaclerke** 05:36
ERA1 export accumulator troubleshooting


### 2026-04-07

**s1na** 12:01
<@&1070471163219824730> <@&688101493978562687> <@&836981603216654336> Hey all, quick ping on the EraE history format spec: https://github.com/eth-clients/e2store-format-specs/pull/16

We’ve had this open for a bit now, and as mentioned on ACD in February, sepolia history exports are available for testing here: https://data.ethpandaops.io/erae/sepolia/

Wanted to check in:
    •    does anyone have feedback or concerns on the spec as it stands?
    •    if not, it would be great if client teams could start looking into implementations

Haven't tagged Nethermind and Nimbus as they have PRs that can import the files above.

**funnygiulio** 16:59
Erigon has torrents

**s1na** 17:00
Right I now remember you weren’t interested in era compat. Won’t tag in future 👍

**matildaclerke** 22:09
Hi <@259648573401071617> , no concerns on the spec. Afaik, we have no immediate plans to implement erae file usage. I'm probably best placed to take on such a task, but I'll be moving to working on Teku soon. I'll remind the team that it's something we should have on our roadmap though

**siladu** 22:40
I saw in latest geth release https://github.com/ethereum/go-ethereum/releases/tag/v1.17.2
> Geth now also supports syncing with chains where pre-Prague history has been pruned, and allows explicitly removing it via geth prune-history --history.chain postprague.

Is that relying on EraE data availability/import capabilities for post-merge data?


### 2026-04-08

**s1na** 10:43
It is possible in geth to import history from EraE files yes. If I were to give an overview of history expiry status within Geth.

**What we have**
*(High priority):*
- Exporting EraE files from full nodes for any range of history
- Importing EraE files to bootstrap a node with history, and then do a state sync on it
*(Lower prio):*
- Pruning up to merge and prague which is roughly 1 year history.
- Dropping in files to a pruned node so it can access history if they need
- Ability to sync a node without downloading pre-merge and pre-prague history

**What we still need to implement**
*(High priority):*
- Hardening p2p downloader to grafeully handle nodes not having history
*(Low priority):*
- Rolling expiry and export (only after we have done the previous item)

**siladu** 10:51
> Pruning up to merge and prague which is roughly 1 year history.
Was there a cross-client discussion about this somewhere I missed? 
If as a network/community, we are comfortable with this, then I wonder if people are also already comfortable with rolling history?
In Besu for example, we could implement rolling history easier than a pre-prague history drop. 
I haven't looked into the p2p implications closely though.

Does this https://data.ethpandaops.io/erae/mainnet/ cover full history? How often is it updated?

**s1na** 11:05
> Was there a cross-client discussion about this somewhere I missed? 
I think pruning has already been explored across EL clients in different forms, including rolling-style approaches in some cases. Geth, and I believe Besu as well, have stayed more on the conservative side so far

> In Besu for example, we could implement rolling history easier than a pre-prague history drop. 
Curious how that is? Is it because you don't have the pre-merge pruning yet?

> Does this https://data.ethpandaops.io/erae/mainnet/ cover full history? How often is it updated?
It covers history until a month ago or so. For now if it was ever too behind you can ping me, but plan is to have it updated on a batch-by-batch basis

**s1na** 11:12
On the coordination point, I don’t think we’ve had a strong cross-client discussion on pruning strategy yet. Would be good to align on pre-prague drop vs rolling

**siladu** 11:19
Besu has had rolling ability for a long time for non-mainnet use cases, but might need to tweak for mainnet e.g. flag UX.

We coded pre-merge pruning features quite explicitly so would need to update a few things to make pre-prague nice for production, though the core of the change (syncing from prague block) would just be updating a checkpoint block in the genesis file https://github.com/besu-eth/besu/blob/b2cbdeae018db7b6bf362b1bbf01a1d512e00d01/config/src/main/resources/mainnet.json#L78-L81

Either way is quite trivial, we were just waiting for client agreement really. If rolling is good to go, then would rather go straight to that.

**s1na** 11:22
Makes sense, that’s helpful context.

I agree both approaches seem quite doable. Would be good to get input from other clients here as well.

**s1na** 11:23
In the meantime, having EraE support across clients feels pretty important

**milos88** 13:49
As of now, there is cross-client agreement on prunning pre-merge history (except headers). Not sure if you implied/assumed this or not.

**s1na** 14:12
Right The agreement was to be prepared for pre-merge pruning by last May I believe. Looking forward, I meant there is no cross-client agreement on what is the next step for pruning, i.e. whether it should be pre-pectra or go straight to rolling expiry.

**funnygiulio** 14:19
roll expiry

**funnygiulio** 14:19
you can even just say to prune arbitrairly from block 24mn onwards to make it easier and then as time go on, we just agree on stronger pruning

**s1na** 14:29
The difference of minimum history and pre-pectra is around 60Gbs on geth, just adding for context. We get most of the gain already on mainnet. For newer networks (testnets etc) rolling expiry clear win

**s1na** 14:31
Another angle to look at is if a client supports L2s they'd have to configure each separately whereas "keep last 100k blocks" is universal

**funnygiulio** 14:34
you can even just say keep last 100k blocks and then people can keep more if they want to

**funnygiulio** 14:34
if we want to keep last 1mn by default we definetely can, with the expectation others wont

**s1na** 14:38
what's erigon's default now?

**funnygiulio** 14:39
Pre-merge drop like we agreed

**funnygiulio** 14:39
You can prune more with minimal config

**s1na** 14:50
It feels like the main question to align on is whether we want to standardize around:
-    a bounded cutoff (e.g. pre-pectra), or
-    a rolling window

Maybe it makes sense to gather input from all EL clients and then sync on this explicitly on ACD

**milos88** 15:35
I would say rolling window makes the most sense. Otherwise, we would have to keep changing the cutoff in the future as well, over and over again...
The only exception would be if there were technical difficulties or we are not ready to make it a rolling window, but I don't see any.

But I agree that we should get agreement from all EL clients on the ACDE.


### 2026-04-09

**s1na** 15:49
To summarise the conversation around the minimum history retention required for network stability, a few options came up during the call. They range from 2 weeks to 1 year and each come with a rationale. We also discussed the fact that finalization should play a role into this. If the network doesn't finalize for a while these bounds should move.
- Various limits proposed around the **2 week mark**: weak subjectivity checkpoint (~3500 epochs), blobs retention period (18 days)
- **1 month** came up with the idea to have weak subjectivity checkpoint plus extra buffer (e.g. 8192 epochs for a nice round number)
- **~4-5 months** which coincicdes with the **CL block retention policy**. They've had this for years. Every CL is required to retain 33,024 epochs, regardless of finalization status.
- **1 year** which was stated first in EIP-4444

**s1na** 15:55
Please let me know if I missed any option that was brought up in the chat

**s1na** 18:15
A few points on the CL<>EL interaction that we discussed with <@654267572107083777>:
- Some CLs persist EL payloads and some assume that the EL has them
- CLs don't "need" the payload beyond the weak subjectivity point because that's the oldest point to which they can safely reorg
- The 33,024 epochs of CL block retention doesn't then technically impose a requirement on EL to also retain blocks for that long. Picking that would be just a nice-to-have.
- The thought did come up: what if we have to reorg to the weak subjectivity point or close to it. If we choose a 2 week history retention, at that point the EL will have very little history left, in fact it might not even be enough to execute the BLOCKHASH opcode.
- Which means some buffer over the WSP is needed. One idea is 2x WSP so that even if you reorg back then there is same amount of history available in the database.


### 2026-04-10

**yorickdowne** 14:20
I'm glad to see this discussion. Here are the expiry options I'm aware of by client

Full history: All with exception Ethrex
Post-merge history: All
Post-Prague history: Geth, Nethermind, Reth
Rolling 1-year history: Reth, Erigon, Nethermind, Besu
Minimal history: Reth, Erigon, Besu

What "minimal history" is exactly differs between Reth, Erigon and Besu. And the "rolling 1-year history" is something that is somewhat arbitrary and can be configured on Reth, Erigon, Nethermind and Besu through their parameters.

Having an agreement on what the desired minimum is will help, and would allow me to collapse these options in my tooling: Rolling 1-year is gone, and minimal takes its place.


### 2026-04-13

**yperbasis** 08:05
In Erigon we keep 100k last blocks in the minimal mode. Happy to align that with other clients.


### 2026-04-14

**potuz** 20:43
You cannot reorg back

**potuz** 20:44
You will reorg to a block that is close to the wsp but with a shitload of empty blocks until the **current** slot, so that your history, even if minimal, is still compatible with the WSP

**potuz** 20:44
Which is the same

**s1na** 21:01
Ah that was lazy thinking from me.

Now wondering about this: the doomsday scenario where some operators need to wind back their local chain 2 weeks and run a new version of the client.


### 2026-04-15

**funnygiulio** 14:55
I think you can add a margin

**funnygiulio** 14:55
Like 1k blocks margin  is mlre than enough to be safe

**funnygiulio** 14:56
Bc even if you land on a missed slot, all you need is an extra block which will be guranteed to be far enough in the past

**funnygiulio** 14:56
Margin can actually be 1

**funnygiulio** 14:57
1k is enough headroom for eventual engineering mistakes

**funnygiulio** 15:00
Wait but none of that should be a problem anyways

**funnygiulio** 15:01
If you keep 100k blocks that is equivalent to at LEAST 100k worth of slots history. You will reorg to a block way in the past worse case. But this is true regardless of history expiry or not


### 2026-04-16

**yorickdowne** 08:43
For my own reference
Weak subjectivity, ~2 weeks, is 112,000 slots (3,500 epochs)
Safety margin, ~1+ month, is 262,144 slots (8,192 epochs)
CL block retention, ~4-5 months, is 1,056,768 slots (33,024 epochs)
Original 4444, 1 year, is 2,628,000 slots (82,125 epochs)

**yorickdowne** 09:30
All of those feel easy to communicate to users. Blob retention period, double blob retention period, consensus block retention period, respectively

**yorickdowne** 09:39
If you’d ask me to pick one as a node operator, I’d feel very comfortable with double blob retention period

**yorickdowne** 12:19
And comfortable with blob retention period


### 2026-04-23

**siladu** 01:22
<@259648573401071617> Besu team generally supports rolling window with minimal block retention, enough to keep protocol safe. 4-5 months minimum was also suggested.

Agree needs to be at least >= WSP.
Personally think we should also retain all unfinalized blocks if we have a long non-finalized period, which in theory could be greater than whatever hardcoded value we might pick.

Besu has an experimental flag `--Xchain-pruning-enabled` with a configurable number of blocks `--Xchain-pruning-blocks-retained` which has an (overridable) minimum of `3533 epochs * 32 slots per epoch = 113056` <-- this is BAL retention period AFAIK, which is less than current WSP.

We would be happy to store more blocks than WSP though if there's a good reason to. Seems useful to match CL retention policy.

**tersec** 13:26
I was the person who brought up 4-5 months (33,024 epochs specifically). It's not something I have a strong view on, really, but it was a sort of Schelling point proposal if people otherwise particularly wanted something in 6-12 months range, where it has particularly interesting overlap with the CL.

But from my perspective shorter is fine too (more based on WSP than anything the CL does)

**tersec** 13:27
It just seemed a bit pointless to get so, so close to the CL block retention period but not quite match it


### 2026-04-24

**s1na** 10:28
I've been trying to understand the reasoning behind the 4-5 months block retention by CLs, and found the answer here: https://github.com/ethereum/consensus-specs/blob/v1.7.0-alpha.5/specs/phase0/p2p-interface.md#why-are-blocksbyrange-requests-only-required-to-be-served-for-the-latest-compute_min_epochs_for_block_requests-epochs
It arrives at 33024 epochs of retention by picking the maximal safety decay constant (i.e 100%) for WSP calculation. For mainnet we are on safety decay of 10%, hence WSP is 3533 and *not* 33024 epochs.

So far I am convinced it is a conservative value picked because the difference in storage size doesn't make a big difference. It is not out of the requirement of being able to replay blocks which are 4 months old.


### 2026-05-06

**s1na** 14:58
The interop event seems to have been fruitful on the history expiry front as well. Two meaningful updates:

* In-person discussions surfaced useful feedback on the `ere` format. One notable change is that ere filenames will encode a profile describing what is included (or excluded). Current profiles are `noproofs` and `noreceipts`. If you’re implementing it, definitely check out the spec updates and fixes from the past month. Excited as well that the spec PR has now been merged: https://github.com/eth-clients/e2store-format-specs/pull/16
* The parallel discussion around 786 has also led to this proposal: https://github.com/ethereum/EIPs/pull/11601. It defines how long of a reorg ELs should support. While its scope is state retention rather than block history, it feels highly relevant to the minimum block retention conversation given the overlap in target bounds and weak subjectivity considerations. I’d strongly encourage people here to take a look.

**s1na** 15:02
It feels like these conversations are increasingly converging, even if from different angles.


### 2026-05-07

**yorickdowne** 04:50
“3,533 epochs is the realistic upper bound on the WS period” and that gives them 113,056 blocks.

**yorickdowne** 04:53
Because: “With `SAFETY_DECAY = 10` and a validator set above the churn-limit floor (`N > 4 · 65536`), `compute_weak_subjectivity_period` reduces to ~3,533 epochs independent of `N`, stake, or balance distribution; below the floor it scales linearly with `N`.”

Independent of size of validator set.

**yorickdowne** 04:54
However. Ok. There is a push to get the validator set below that churn limit floor, to 128,000. What is WSP then?

**arnetheduck** 08:06
for those interested in historical archive formats, we have an `ere` spec now that covers execution history _only_, from genesis to now: https://github.com/eth-clients/e2store-format-specs/pull/16 - this bridges the gap created after era1/era - there are two more specs being worked on:
* erb for blobs
* erc for consensus data _only_ (unlike era which also includes execution payloads) - these will complement `ere`

**arnetheduck** 08:13
these two things are separate: 
* wsp was chosen as _retention period_ so that anyone with a state from within the WSP would be guaranteed to be able to sync from the network -> the network *must* carry blocks to make this happen
* reorg depth should be based on finality, not WSP - ie when there's non-finality for N epochs (3:ish weeks at some point but this should be computed based on the latest inactivity leak formula etc), the chain dies due to all validators being expelled by the inactivity leak -> we can go home because all validators are gone -> this is how deep of a reorg the EL should support

**arnetheduck** 08:17
there's one more point: the execution client must store execution payloads for at least as long as the cl is required to supply them to the networks, or cl:s that don't have their own payload storage will break

**s1na** 13:13
Some CLs indeed rely on EL for the payload https://discord.com/channels/595666850260713488/598292067260825641/1501934136540139580


### 2026-05-24

**potuz** 23:37
Notice that if we go with 8237 then the CL doesn't care at all about very old payloads

**potuz** 23:38
As long as you keep the header and a few things that we need for validation on the CL we would be fine. We would need only the payloads from the finalized checkpoint


### 2026-06-17

**yorickdowne** 08:35
Nimbus-EL went for `33_024` epochs in their latest release. I'm assuming there's no decision yet on what will be preferred broadly, though.

**tersec** 08:37
yes, intentionally to match the CL retention

**yorickdowne** 08:37
That's what I gathered, yes

**yorickdowne** 08:40
In the absence of EIP-8237, that seems a good choice broadly. And, I ain't no core dev.


### 2026-08-03


### 2026-08-13

**svlachakis** 14:53
On Nethermind side we think the less the better in terms of history expiry, but we are also fine with 33_024. 

Will proceed with it for now.


### 2026-08-14

**lightclient** 12:06
33024 epochs good with us too

**kevaundray** 16:55
<@543900561460822016> do you know what the status was for ensuring history was available? (Pari asked this in  last ACD)

**lightclient** 17:41
we have eraE files up to 24.5m blocks, so well after fusaka

**lightclient** 17:41
https://ethpandaops.io/data/history/


### 2026-08-15

**svlachakis** 10:35
nethermind PR for raising to 33024 https://github.com/NethermindEth/nethermind/pull/12808

**kevaundray** 10:56
Thanks!

**kevaundray** 10:56
For resiliency, apart from pandaOps, are there any of other entities/clients storing the EraE files somewhere?

**svlachakis** 14:40
yes nethermind stores them also at https://erae.nethermind.dev/ for mainnet and at https://erae-sepolia.nethermind.dev/ for sepolia.

cc: <@851588931317268568>

**kevaundray** 15:00
Ah nice, are these accessible by the public?

**svlachakis** 15:01
they should be, they just don't have UI explorer

**kevaundray** 19:54
Was looking at the 33_024 epoch number; is it correct to say that Prysm, Lodestar and Grandine do not enable historical backfill by default?

For reference I was looking at these links:

- Prysm: https://github.com/OffchainLabs/prysm/blob/462e52404e3965fc0ed4bc1bf7717812d9dd3ef7/cmd/beacon-chain/sync/backfill/flags/flags.go#L12

- Lodestar: https://github.com/ChainSafe/lodestar/blob/ec596194e2b909e30e3c6b095fb836427af0c4fb/packages/beacon-node/src/sync/options.ts#L42

- Grandine: https://github.com/grandinetech/grandine/blob/eaf220e60699cd63d4223ad2481e42fd15f67802/runtime/src/grandine_args.rs#L2027

**kevaundray** 19:55
implication being that a newly checkpoint synced node will not backfill 4-5 months of blocks

**kevaundray** 20:00
Also resurfacing yet again to hear strong opinions: 

From what I can tell; the safety decay for checkpoint sync is 10% (roughly two weeks) but the historical block retention policy uses a safety decay of 100% (roughly 4-5 months)

I don't really see a good rationale for using 100, what were the arguments against just doubling the WSP at a safety decay of 10 for operational purposes?

**tersec** 20:01
I want to very carefully say that I'm obviously not speaking for any non-Nimbus clients, but this might be a misleading flag, because Nimbus has one which looks like it too: https://nimbus.guide/trusted-node-sync.html#delay-block-history-backfill

It's might be a question of backfill from checkpoint sync node or backfill from P2P in a background way. This looks like what's happening with Grandine for example? https://github.com/grandinetech/grandine/blob/eaf220e60699cd63d4223ad2481e42fd15f67802/p2p/src/block_sync_service.rs#L152-L212

**kevaundray** 20:09
Thats a good point, that region of code in particular  is guarded by `if back_sync_enabled` so maybe theres another location in the code that backfills without the backfill flag being set

**tersec** 20:10
Well, and it's specifically tied to checkpoint sync

**kevaundray** 20:31
Also if you have any thoughts about this <@654267572107083777> as well as other CL devs that would be great.

Another way to rephrase my understanding of the safety decay constant: at D=10, a node that syncs from a checkpoint within the weak subjectivity period will retain accountable safety of at least 23% of the total active balance. ie 10% of stake could have initiated a long range attack and it would not be slashable because they would have exited already.

If this sounds correct, we get ~0 at D=33, so its unclear to me as to why we would store blocks assuming D=100


### 2026-08-17

**kevaundray** 14:43
<@425572898787426305> I didn't get your last message 😄

(zoom cut off before I could read it)

**m.kalinin** 14:45
IMO, it makes sense to have that max reorg depth constant defining the min block retention period as well

**m.kalinin** 14:49
i.e. EL client should retain blocks for at least `REORG_RETENTION_WINDOW`

**kevaundray** 15:30
Ah I see, copying from zoom: I think the argument was that the reorg depth constant is related to the inactivity leak whereas the cl block retention policy is related to the wsp

**kevaundray** 15:31
I _do_ think we can make it the same though and just note that it implies some safety decay constant.

But also just to clarify, I handwaved my way to 8192 epochs based on operational overhead 😄 which was a coincidence

**kevaundray** 15:32
one month would imply something like safety decay = ~20 I think

**m.kalinin** 18:31
i am wondering if blocks could become necessery to recover from a long period of non-finality by any means 🤔

**kevaundray** 19:45
Was going through all the edge cases and ended up noting that for periods of long non-finality, the node should probably hold onto those unfinalised blocks 😄

**kevaundray** 19:46
This means we decouple historical block serving for checkpoint sync from non-finality related recovery mechanisms

**kevaundray** 19:56
It was a wall of text so I wont paste it here, but one edge case I was not able to think through is what happens when a node rejoins the network after 50 days of non-finality (they were offline for the whole 50 days, so they cannot use their local fork-choice data to help them recover)

(It seems that for these very edge casey scenarios, the main solution is to get a checkpoint from an externally trusted source, though admittedly I haven't thought a lot about this)

**kevaundray** 22:41
Created this: https://github.com/ethereum/EIPs/pull/12188/changes

Added a note on long periods of finality


### 2026-08-18

**m.kalinin** 04:44
Now it's getting clearer to me. So, we have `N` blocks behind the most recent finalized checkpoint, for the period of non-finality this implies also retaining blocks up until the head after that checkpoint

**m.kalinin** 04:50
There were efforts on supporting the checkpoint sync from a non-finalized checkpoint in several clients, not sure about that status of this work. This is helpful for bootstrapping a node during long non-finality period or for switching a node to a desirable fork. Starting from a finalized checkpoint in this case may also work. If EL has been bootstrapped already and the restart happens with wiping out CL's database leaving EL with the state it has, then EL will be syncing by executing blocks from the point where it went offline and it will be helpful to have those blocks in the network, otherwise, EL will need to get wiped out and snap synced from scratch i guess

**tersec** 05:00
top-up sync

**tersec** 05:00
> If EL has been bootstrapped already and the restart happens with wiping out CL's database leaving EL with the state it has, then EL will be syncing by executing blocks from the point where it went offline and it will be helpful to have those blocks in the network, otherwise, EL will need to get wiped out and snap synced from scratch i guess

**tersec** 05:00
i.e. this is one advantage of having a method to treat the EL as a kind of library which doesn't itself need to gossip

**m.kalinin** 05:02
top-up sync relies on blocks requested over p2p, right? So, beacon blocks and payloads should be available since the point in time when node went offline

**tersec** 05:05
well they need to be available somehow to the _CL_. But not the EL

**m.kalinin** 05:10
I see, and some CL clients offload payloads and request them from EL

**m.kalinin** 05:13
and when you bootstrap a nimbus node from scratch, its EL will have to rely on the snap sync, right? It doesn't use top-up sync for syncing from scratch

**m.kalinin** 05:15
I am asking because in theory it could do, could use a trusted EL state to top-up sync from

**tersec** 05:16
Yeah, I don't see how it can avoid that currently, unless the CL feeds it blocks all the way from genesis, which seems infeasible/too slow

**tersec** 05:17
but that gap between a somewhat-recent state and head can be filled

**tersec** 05:17
where somewhat-recent is any time within the CL's block retention period

**m.kalinin** 05:22
i see, thank for clarification!

**yorickdowne** 10:09
Is rolling expiry in Nethermind still experimental?

**svlachakis** 10:15
It's not experimental, we have full support for EraE we just haven't merged the change for the defaults yet - just waiting for more clients to align. <@543900561460822016> confirmed geth is good with this limit

**yorickdowne** 10:28
Thanks! I still had it marked as experimental because of v1.33.0 release notes ("It is an experimental feature, not yet recommended for use on production nodes.") and not having seen it elevated to production in release notes since.

**svlachakis** 10:38
This statement was only in release notes and will mention it explicitly together with changing the defaults, but is fully functional already. It was just a matter of first release of the feature, it's end to end tested.

**svlachakis** 10:40
Do you have any specifc use case in mind for the feature?

**yorickdowne** 10:42
I am offering it in Eth Docker. I'll be changing the default to `33_024` when users choose `rolling-expiry`, once that's in a Nethermind release.

This is useful for solo stakers, or those using Eth Docker for Lido CSM or RocketPool. SSV and NodeSet will need to stick with `pre-merge-expiry` because they need post-merge receipts.

**yorickdowne** 10:45
Ethrex is working on expiry as well afaik. With Geth (and maybe Ethrex) adding rolling expiry, it'll be in all clients. Still experimental in Besu. And that allows me to then also add it to the `config` workflow in a future step. Right now config queries for pre-merge expiry. After clients all have rolling for `33_024` epochs as an option, I'll query accordingly unless a user is running RPC (presumably full node), or SSV (needs post-merge receipts)

**yorickdowne** 10:47
People with 2TB disks are starting to get nervous again with pre-merge expiry, as seen in the EthCoordinate and RocketPool support Discords. Rolling expiry is coming at the right time.

**svlachakis** 11:28
Quick check on what you want Eth Docker to set ideally: for the rolling-expiry option, are you planning to enable `History.Pruning=Rolling` (which also prunes already-synced nodes and is what actually frees disk for your 2TB users), or only cap what a fresh sync downloads via the ancient barriers?

Asking because the pruning path already works on current releases at `History.RetentionEpochs=82125`; the only thing `33_024` specifically needs is the lower floor that is about to land. The barrier defaults we are changing only affect fresh syncs, so on their own they do nothing for a node that is already synced.

**yorickdowne** 11:36
I currently use `History.Pruning=Rolling` and will continue to do so, just with a new retentionepochs

**yorickdowne** 11:54
RocketPool just did the same in their latest release, they also use `History.Pruning=Rolling`. They could decide to adjust RetentionEpochs in future, as well.


### 2026-08-27

**yorickdowne** 14:22
Criminy

**yorickdowne** 14:24
Because it came up in ACDE 244, current status of rolling history expiry for `33_024` epochs. (Maybe this time without being warned)
- Reth, Erigon, Nimbus EL support it
- Nethermind supports it for period of 1 year; next release should allow a shorter period
- Besu broken since `26.2.0`. They know and are working on a fix. Support is experimental behind an `-X` flag
- Ethrex has an active PR, I expect it in a release Soon(tm)
- Geth has a PR that sina opened and lightclient commented on. Maybe lightclient can say whether this can make it into Geth by Glamsterdam

**yorickdowne** 14:25
I love the idea of amending EIP-4444

**tersec** 14:27
if nothing else, it's the brand by which it's known and otherwise people will keep looking up 4444 and seeing stale numbers

**kevaundray** 15:25
Reth doesn't have it 33_024 epochs by default no?

**yorickdowne** 15:26
Not by default. It's supported. `--prune.bodies.distance 1056768 --prune.receipts.distance 1056768` plus whatever other prune settings. Their default is an archive node

**yorickdowne** 15:26
DB ends up being around 400 GiB with that

**yorickdowne** 15:27
My full prune settings for an expired Reth are `--block-interval 5 --prune.senderrecovery.full --prune.accounthistory.distance 10064 --prune.storagehistory.distance 10064 --prune.transactionlookup.distance 10064 --prune.bodies.distance 1056768 --prune.receipts.distance 1056768`

**kevaundray** 15:28
Thats smaller than I was expecting; tbc the total storage for reth node is 400GB?

**yorickdowne** 15:29
400 GiB not GB, and yes that's total. Last tested recently. My records of DB size by clients, keeping in mind these data are outdated rapidly: <https://ethdocker.com/Usage/ResourceUsage#disk-and-ram-requirements>

**yorickdowne** 15:30
400 GiB is around 430 GB

**yorickdowne** 15:31
Manufacturers sell storage in GB (power of 10) and an OS counts GiB (2**10 based)

**kevaundray** 15:32
very useful link, thank you 🙂

**yorickdowne** 15:34
I wouldn't use a 1TB drive, particularly with blobs and state growth; but 2TB is completely feasible with rolling history expiry

**yorickdowne** 15:35
That's roughly 1.8 TiB, plenty of space even for a supernode


### 2026-08-28

**kevaundray** 09:51
Updated 4444 to use 33_024 [here](https://github.com/ethereum/EIPs/pull/12257) and added it to G* meta eip [here](https://github.com/ethereum/EIPs/pull/12258)


### 2026-09-01

**kevaundray** 15:04
Erigon is changing their defaults here fwiw: https://github.com/erigontech/erigon/pull/23708

**yorickdowne** 15:06
Besu has a fix that looks good so far. Nethermind is next release; Ethrex maybe v27 or v28. Geth I haven't seen anything on timeline.


### 2026-09-04

**yorickdowne** 06:15
Besu aims to support 4444 by Glamsterdam. What I've been testing with them is chain pruning, which is similar but doesn't keep headers: 4444 does.


### 2026-09-17

**deme1744** 10:14
I have two PRs open regarding `ere` files format:
- https://github.com/eth-clients/e2store-format-specs/pull/22
- https://github.com/eth-clients/e2store-format-specs/pull/23

If no comments/feedback, I'll merge those next week. Not sure who has been implementing the newer `ere` format besides geth & nimbus teams.

**deme1744** 10:16
To those teams who have been adding/using `era1` & `era` support in the past, you should be aware of this development though, as after gloas, beacon block bodies will not contain `ExecutionPayload` and thus nor will the `era` files.


### 2026-09-18

**yorickdowne** 15:06
Nethermind and Reth implement it. Besu has Era1 and an issue for EraE

I am not aware of any efforts for Erigon and Ethrex

Small tracker issue: <https://github.com/ethstaker/eth-docker/issues/2840>

**deme1744** 15:36
Another item regarding the `ere` format that I was thinking of but not too sure about: 
With the addition of BALs I was wondering if we should add another optional element (and thus profile, `nobals`) to store these in the ere archive.

They are strictly not required in the archives in order to sync the chain from, but would increase syncing speed for those clients that use them for parallelization. It would be a bit similar as `TotalDifficulty` element in there currently, in the sense that it would only cover certain eras (gloas+), which makes it a bit more tricky/ugly.

