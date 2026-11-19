# #rayonism☀

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-03-30

**protolambda** 15:40
The merge-sharding hackathon project has a name now: Rayonism ☀️   https://rayonism.io/

The idea is to build a Merge testnet, and then extend with Sharding during the EthGlobal Scaling hackathon (mid April - mid May). This is all super experimental, but a great way for everyone to get involved with the merge work, and push those scaling limits.

In the next two weeks we'll continue to develop the "meta-specs": a place for everything around current merge/sharding specs, implementation work, and hackathon specifics. Around the hackathon start we aim to stabilize this, and move it into a GitHub repo for more open iteration on it.
You can find more planning on the site and in the meta-specs. We'll try to organize some early-bird call next week or so for those who don't like to wait. Get involved!

**tyneslol** 17:17
hello! 👋  i'm interested in attending the call

**protolambda** 17:21
There is a call *Thursday about the Merge in general, see <#692062809701482577>  channel. Not required, but if you like to contribute, maybe worth attending. On that call we will figure out a good date/time for next week, where we focus on some of the early challenges before the hackathon.

**tyneslol** 17:28
Isn't it scheduled for Thursday?

**djrtwo** 17:51
Yes, thursday

**mariusvanderwijden** 18:52
This is not going to be submitted to the hackathon right? I'm mentoring, but would like to get involved anyway

**protolambda** 19:03
See F.A.Q. on the site, it's not going to be an actual submission. We don't compete for a prize or submit to the judges, we just tag along for the hackathon vibe.

**protolambda** 19:05
Any regular hackathon participant building some smaller hack, like a dapp on a merge testnet, or some new L2 thing with shard data, fully qualifies though.


### 2021-03-31

**schone_wizard** 00:17
is it possible to join this hackathon by just running diff pieces of the architecture? ie without coding anything

**schone_wizard** 00:17
i'd love to help running things as we did with the phase 0 testnets a year ago

**protolambda** 00:57
There are some local testnet setups you can try already. Prysm just published one today. We'll make a few tweaks to it in the next 2 weeks, start with small devnets and all that, and then may have something during the hackathon to run as end-user.

**protolambda** 00:59
These are prototypes though, we'll start with the merge at genesis. Later testnets (likely after hackathon) will focus on the fork transition and more production quality.

**ryanleeschneider** 03:00
Just had an idea for a potential hackathon project: use the `NewBlock` and `NewHead` messages from https://hackmd.io/@n0ble/ethereum_consensus_upgrade_mainnet_perspective but instead of having them go from an beacon node -> eth1 node have them go from eth1 node A to eth1 node B.  Might be a good way to test that the eth1 client is handling the messages correctly, and could be a cool way to keep two eth1 nodes in sync w/ each other.

**ajsutton** 03:44
I wonder if you could achieve the same thing with a smart proxy between the beacon node and the eth1 client.  You'd have two eth1 nodes behind the proxy - one that is just following the current Eth1 MainNet and the other which is acting as if the merge had happened and delegating consensus to the beacon node.  Most requests would go to the post-merge node, but requests to create an eth1 block would just go to the "real" MainNet node and request whatever the next block actually was and pass it back to the beacon node.

As long as all beacon node proposers used that system, the beacon chain should follow the real MainNet, albeit possibly with some lag.

**m.kalinin** 09:53
Mainnet state under PoS consensus will start to slightly diverge from the real mainnet from one block to another. Which could make some transactions invalid and invalidate a block eventually. Both nodes will have to keep building application chain as if it was post-merge then transaction pool of the node that is connected to the mainnet will be able to sort out invalid transactions.

**ajsutton** 09:59
Hmm true. There’s no block reward on the merged chain. Keeping the transactions in the same order would likely keep them a lot closer and give longer before the states diverged too much for most transactions though.

**m.kalinin** 10:02
Yes, this drift should not be significant and it should take a while to get stuck with an invalid block

**bridge-bot** 15:24
<pjickling> testing bridge

**paulj** 15:24
testing bridge

**paulj** 15:25
there is now a bridge connecting the telegram and discord Eth R&D rayonism channels.

**hudsonjameson** 15:25
🥳

**schone_wizard** 16:17
sounds good, ill look into the current testnet prysm is offering

**schone_wizard** 16:17
i'm very excited about Ethereum taking some bold steps in this direction, i think everybody is ready for a big change

**ryanleeschneider** 16:27
I guess the "smart proxy" you mentioned could instead _pretend_ to be a beacon node, but it would in fact be getting it's blocks from a normal eth1 node (e.g. via new head subscriptions).  Basically the proxy subscribes to new blocks on eth1 node A and then ships them to node B via `NewBlock` and `NewHead`.  This is cleaner than what I originally proposed since it doesn't require one to hack in the beaconchain side of the API to a eth1 node.  The only sort of tricky part is rebuilding the full block RLP needed for `NewBlock` messages from existing JSONRPC endpoints (IIRC existing RPCs don't give you enough data to reconstruct the block body of a block that has any ommers so you'd have to limit this to testing on a no-ommer testnet).

**ryanleeschneider** 16:27
It'd be a kind of "mock beacon node" for testing the eth1 side of the API.

**raulj** 16:28
Happy to answer questions on the Prysm side for anyone building anything related to the merge in Go. We are working towards something like a public devnet soon

**mandrigin** 20:09
I think that would be easy to do on top of the turbogeth API, its pretty modular... our RPC daemon has full access to the DB so it can construct whatever data structure it needs based on the latest block.
and it supposed to be possible to use it as a dependency for the proxy. so as long as we have some specs I can help to organize this "proxy" and publish it somewhere available

**.vbuterin** 20:10
Looking forward to this!

**mandrigin** 20:26
So, does it mean that it should basically work as in <@425572898787426305>’s document? I will re-read it tomorrow and look for more details

**ryanleeschneider** 20:35
There's also the catalyst fork from https://hackmd.io/@prysmaticlabs/prysm-catalyst-interop which I just started looking at.  It looks to be implementing a slightly different protocol (https://hackmd.io/T9x2mMA4S7us8tJwEB3FDQ)

**ryanleeschneider** 20:36
I've been meaning to get more familiar with T-G so maybe this is the best chance yet for me to do so!

**mandrigin** 20:37
Happy to discuss that more in details with you. I spent some time a while ago to make sure that one can plug into the RPC or sync easily

**terence0083** 20:38
Note the detailed API may differ there's many variations out there. 1.) old executable spec 2.) latest quick merge spec and some others. The general flow is similar. `insert_block`, `produce_block`. We'll be ironing out the details to align everyone in thursday's call

**mandrigin** 20:39
Like here: https://github.com/mandrigin/turbo-api-examples/tree/master/cmd/supply both custom RPC methods and custom sync based off turbogeth core

**protolambda** 20:39
Yes, what <@!363800010518822915> says is right. The existing prototypes work, but we're looking to align on an updated spec before going into a shared testnet

**mandrigin** 20:41
So that means that P2P responsibilities are move to eth2 node as well, right? eth1 is essentially a state provider/validator?

**.vbuterin** 20:41
tx pool P2P would still be done by the application node as I understand

**.vbuterin** 20:41
Also state sync

**ryanleeschneider** 20:42
mempool and its associated p2p layer is still managed by the eth1 node

**mandrigin** 20:42
hmm, okay, isn’t that too messy to have 2 p2p stacks?

**.vbuterin** 20:42
It is

**.vbuterin** 20:42
The merge is ugly

**mandrigin** 20:43
We already are working on splitting p2p

**mandrigin** 20:43
We have some draft specs

**mandrigin** 20:43
Maybe we can extend the api somehow?

**.vbuterin** 20:43
We're doing it this way so that we can stop bleeding a billion dollars a month sooner, and then we'll do subsequent cleanup forks/protocol upgrades in later stages

**ryanleeschneider** 20:43
counter-point: there's really not much conceptual overlap between the block and tx p2p in eth1 other than that they share devp2p as a transport layer

**.vbuterin** 20:44
Fair; though realistically if the consensus layer is on libp2p we should just move everything to libp2p

**mandrigin** 20:44
I agree

**mandrigin** 20:45
tx pool api fron p2p perspective isn’t that complicated too

**.vbuterin** 20:45
But that's a longer-term concern; as I said above the merge optimizes for simplicity of the transition procedure and not total simplicity, it's the job of post-merge cleanup hard forks to achieve total simplicity

**mandrigin** 20:45
An call and and a subsciption

**.vbuterin** 20:45
That said, if there's people who want to implement a merger of the p2p layer and it's done by merge time then excellent!

**mandrigin** 20:46
I’ll take a look at our work, on sentry splitting and see the protocol there

**ryanleeschneider** 20:46
actually having a API for providing txs that kind of mirrors how the merge API is a means to providing blocks might allow for more experimentation on that front

**ryanleeschneider** 20:48
actually i guess thats pretty easy to emulate, just turn off devp2p on a merge-API enabled eth1 node and feed it txs via `eth_sendRawTransaction`

**protolambda** 20:48
The proposed merged specs are not complicated, let's align on that first before we take it further. And the p2p unification can very well be a later fork, instead of a waterfall of changes before it.

**mandrigin** 20:49
True, delivering consensus change first and then we will see

**protolambda** 20:50
Ideally, the p2p changes can follow without hardfork. It's just embedding of the block we have to get right in consensus, and then improve on the p2p afterwards.

**mandrigin** 20:51
I just like libp2p much more, so was excited to get rid of devp2p ASAP 🙂

**mandrigin** 20:52
But sure you don’t need a protocol change per se for that but there should be some point at “no txs are gossiped on devp2p”

**protolambda** 20:52
after we can use the TG and other eth1 clients for variety in PoS-EVM testnets, you're very welcome to continue developing on the p2p layer. And I'm happy to help with that (worked on and reviewed a lot of the eth2 lib p2p code)

**protolambda** 20:54
Maybe we could do some libp2p workshop call(s) during the scaling hackathon, after we have the Merge work done (implement those RPCs).

**mandrigin** 20:56
so all in all, so I'm exactly understood from that:
- eth2 client does POS check, block gossip (send/receive), and work with eth1 client
- eth1 client still does txpool gossip, block tx execution (received from eth2 client), state update, hash checks, JSON-RPC APIs for Dapps
- "smart proxy" emulates eth2 but using current eth1 mainnet for that

**protolambda** 20:58
The "smart proxy" is a very new idea, not familiar with it, the essentials are easier than that.

**mandrigin** 21:00
ah, and also eth2 client uses eth1 client's API to get data to actually construct a new block for the beacon chain

**protolambda** 21:01
Right, the essentials are a few RPC methods (or different API format if we have to), and maybe a new opcode in the EVM to inform of beacon chain details (block roots, randao mix, state roots, TBD).

**mandrigin** 21:04
I think expanding json-rpc should be fine, that allows a good mix of different implementations

**mandrigin** 21:05
on the other hand, eth1 JSON-RPC is supposed to be public, so not sure we wanna reuse the same port for this kinda exchanges

**protolambda** 21:06
Teku, Lighthouse and Prysm are all at a point where they can use the old RPC spec to keep Catalyst (the geth fork) in sync with the chain. The latest spec tweaks the beacon block format and the RPC spec may have improved (out of the loop with the exact details).
In the next week or two we need to coordinate on the Merge specs for the hackathon purposes. After that solidifies, eth1 clients can build against it, and Eth2 clients can swap their prototypes (e.g. add additional block type, instead of modifying the existing client).

**mandrigin** 21:07
so you can, say, bind these APIs only to `localhost` when "regular" JSON-RPC is bound to `0.0.0.0` or whatever

**protolambda** 21:08
Yes, others have proposed similar things, to separate the API for security purposes. Something to discuss in the merge chat / call tomorrow.

**mandrigin** 21:08
exciting times 😄

**ryanleeschneider** 21:27
This is _incredibly cool_ BTW.  I really need to start digging into turbo-geth.

**mandrigin** 21:27
thanks! it still powers this bot btw https://twitter.com/turbobot9

**mandrigin** 21:28
but I need to update it to Berlin soon, didn't keep it up to date


### 2021-04-01

**m.kalinin** 08:50
Applicaiton-layer network stack will be also responsible for retrieving the chain history as it is today. Moving this responsibility to the consensus-layer would require additional API between consensus and application layers which would allow to grab a headers, bodies and receipts upon requests from the wire. Then the reasonable question is, why do we even need the application chain to exists and the answer is existing JSON-RPC API and history and chain structure invariants. This all is a big chunk of research and experiments.

I would not start working on moving transaction pool from devp2p (app) to libp2p (consensus) if there are no further plans and possibilities to get rid of app-layer network stack at all. This all would be really great and that was originally discussed in the merge context. But apparently have a big scope of work to be done.

**m.kalinin** 08:52
I really like this idea. It looks like a good start for turning mainnet client into an application client

**m.kalinin** 08:53
I think we will settle down with something in between implemented prototypes and modern specs


### 2021-04-02

**ashpool37** 17:31
Evening everyone 🙂  I'd like to contribute to the project any way I can as a DevOps engineer. I have experience troubleshooting p2p nodes (incl. Ethereum) at P2P Validator, setting up monitoring, providing analytics and automating stuff. I'll be watching this channel pro-actively, and please let me know whenever there's anything you think I can help with!

**protolambda** 17:33
Great, once we get to the first devnets/testnets devops help is appreciated, and maybe there is more you and other new contributors can help with as well

**protolambda** 17:35
We should organize some call for the early-birds who want to get involved, but I am not sure about a date or time yet

**trent_vanepps** 17:58
i'd love to be involved with keeping the broader community involved / aware throughout the month and coordination in general

**protolambda** 18:02
<@!420951281910284289> That would be very helpful. Currently I think we should organize some early-bird call where we can coordinate with others to make the most out of the early resources/time we have until the hackathon. And then start something more similar to office-hours, like a call at a set time every other day that's optional, and at least me and maybe a few others others will be able to discuss the latest things?

**trent_vanepps** 18:05
sounds great!

another idea is a weekly public livestream depending on how much interfacing with the external community we want. could be something exciting that people can tune into to catch the updates from the week

edit: i'm suggesting this for during the hackathon, or biweekly

**potuz** 19:07
If there's place/use for me I'd also love to be involved. I have no qualifications other than being a curious guy and being acquainted a little bit with prysm's codebase and the eth2 specs (although at the current pace of development I'm falling behind)

**protolambda** 21:37
For everyone interested in Rayonism and available before the hackathon: we are **looking to organize a call next week** where we go over what can be done in preparation. I want to avoid conflicts with other calls/obligations for everyone as much as possible. Also, I think we may want to change to a different time of day than eth 'o clock, since we've a lot of interested folks in PT timezone, or close to that. I'll post some suggestions below, add a discord emoji and we'll see what works best.

**protolambda** 21:37
1. Wed 7 April, 20:00 UTC

**protolambda** 21:38
2. Fri 9 April, 14:00 UTC

**protolambda** 21:39
3. Mon 12 April, 14:00 UTC

**protolambda** 21:39
4. Mon 12 April, 20:00 UTC

**protolambda** 22:04
Numbered them, added a vote for each, should be a simple click of an emoji button now.


### 2021-04-03

**ashpool37** 09:23
Isn't 11 April a Sunday 🙂

**protolambda** 10:12
Updated, Monday is the 12th, thanks


### 2021-04-05

**protolambda** 16:01
**Wed 7 April, 20:00 UTC** we'll host the early-bird Rayonism ☀️ call!

The majority prefers this time of the day, but since it is inconvenient for some, do not expect this call time to repeat.
Instead, we will host **office-hours**: regular, open, optional, calls. These will be every other day, at alternating times (TBD, some schedule that avoids timezone problems).
I will try to be there at all times, to bridge the conversation.
This way everyone can ask questions, discuss the latest issues, and generally stay in the loop.

If you cannot make the initial call, please introduce yourself and your project here in the discord instead, 
and see if you can attend one of the office-hours later this week to catch up with the technical discussion.

Agenda for Wednesday:
- New meta-spec draft presentation: we are closer to stabilizing the hackathon specs.
  The main thing to improve on until first devnet is the dependency on the `difficulty` block data.
- Share-your-project: there are many different teams, let's sync what every early contributor is working on, or could help with.
- Office hour scheduling
- Questions / discussion

I'll share a zoom link on Wednesday before the call. If you want a calendar invite, please DM me your email address.

**bd_0** 18:45
Hi guys, is everyone welcome for the call on Wednesday? I find this project really interesting and was thinking if there is any way to collaborate on this? Also have ideas about a dapp/project on a merge testnet, if that's acceptable. Haven't read everything yet from this channel, so please excuse me if I ask silly questions

**protolambda** 18:53
Before we've any devnet running it will mostly be protocol oriented, no dapps yet, but if you like to contribute you're welcome.

**bd_0** 21:20
tnx 🙂


### 2021-04-06

**paulhauner** 02:18
Has there been any decision made about the devnet using pre/post Altair beacon chain?

**raulj** 02:19
will be tough on the Prysm side as we have unique engineering challenges that make it hard for us to implement Altair in time

**bridge-bot** 02:20
<protolambda> No Altair yet in merge testing for now. Even the latest merge specs don't integrate those changes yet. We will rebase the work onto the Altair fork when it's more stable.

**raulj** 02:20
for Rayonism

**paulhauner** 02:20
I would expect pre-Altair, since we've never done an Altair testnet before and it seems like a lot of overhead to require all teams to be Altair-ready. Also, doing our first Altair testnet in a hackathon whilst we're also doing merge seems like a lot to bite off.

**bridge-bot** 02:21
<protolambda> Yes, fully agree, we should not couple Altair and Merge too closely until either one is stable and tested

**paulhauner** 02:22
It is a shame to do a pre-Altair merge though, cause it's not going to accurately reflect the genesis->altair->merge scenario and the devnets we make here aren't going to be relevant once we're in Altair territory.

**bridge-bot** 02:25
<protolambda> It's not until we have the actual fork transition integrated. Just getting a post-merge prototype running at all is very important to progress on the eth1 side. Once it's running, we can move away from eth2 prototype code, and look at fork-transition approach, and Altair rebase (when the time comes)


### 2021-04-07

**bridge-bot** 01:01
<dannyryan> Yeah, initial devnet won’t do a transition so it’s just a matter of slotting execution-layer funciton calls into phase 0 specs. This looks extremely similar when done in a post-altair context.
agreed that it’s probably not worth spending *too* much time on fork mechanics until it’s rebased on altair. High value is giving something for execution-layer to work against

**bridge-bot** 01:05
<dannyryan> High value in the immediate term*

**m.kalinin** 14:07
An initial merge spec for Rayonism is available now, https://notes.ethereum.org/@n0ble/rayonism-the-merge-spec
*Note:* We will set a certain commit hash for the beacon chain spec this week, now it's just a link to the most recent version in eth2.0-specs repo

**protolambda** 15:59
Reminder: call in 4 hours from now

**.vbuterin** 16:23
yay!!

**.vbuterin** 16:23
I added a couple commments; it looks good!

**.vbuterin** 16:24
`    is_total_difficulty_reached = block.total_difficulty >= TRANSITION_TOTAL_DIFFICULTY`

**.vbuterin** 16:24
Do we want to also check `block.parent.total_difficulty < TRANSITION_TOTAL_DIFFICULTY` ?

**.vbuterin** 16:27
ok I understand the fork choice now; it *is* requiring the first embedded block to point to a PoW block that's not inserted into the beacon chain

**.vbuterin** 16:27
yay

**.vbuterin** 16:27
Oh also, do we want to adjust total difficulty to make it be dynamically calculated based on time instead of a constant

**.vbuterin** 16:30
eg. my suggestion that we set `TRANSITION_PREP_SLOT` and then dynamically set `TRANSITION_TOTAL_DIFFICULTY` to be `B.total_difficulty + B.difficulty * (86400 * 2 // 13)` where `B = get_pow_block(get_post_state(get_block_at_slot(TRANSITION_PREP_SLOT)).eth1data.block_hash)`

**.vbuterin** 16:31
Another option is to make the prep trigger be an eth1-side block height; less calculation that way

**.vbuterin** 16:32
though that's more vulnerable to attack

**m.kalinin** 16:33
yes, and the parent may satisfy transition conditions as well, beacon node picks the most recent block

**protolambda** 16:34
The initial devnet is post-merge from the start, so we can get eth2-eth1 client integration started, and not block eth1 development on the merge. The transition part can follow soon after, but not part of this first rayonism iteration.

**m.kalinin** 16:35
We definitely do! This is what I am going to work on once we settle down with the initial spec for Rayonism

**m.kalinin** 16:38
My preference is to have a merge trigger on beacon chain side and handle all the transition logic there as well (except for adding PoW block info endpoints to the RPC if it would be required). I also see this approach as more flexible one

**dkdkdkdkdkdk** 16:40
is it explained anywhere when the new consensus_* methods are called?

**ryanleeschneider** 16:40
Should `consensus_newBlock` first check that `parentHash` exists as part of the chain?

**ryanleeschneider** 16:42
(I guess that could be a "sub step" of 3)

**m.kalinin** 16:42
I see the confusion. It would be better to explicitly add the pre-condition or block tree checks step

**m.kalinin** 16:45
This is a good question. As some of the methods are not that obvious and `setHead`, `finaliseBlock` are not gonna be a part of the beacon chain spec, at least for now. I'll add a section describing these methods from consensus standpoint, i.e. when should they be called.

**mariusvanderwijden** 18:16
<@!425572898787426305> Been reading through the doc, looks really good! It should probably define a chain_id/network id in the discovery section, or should there be a second spec for the actual testnet?

**protolambda** 18:20
<@!360491619402776577> yes, we've been discussing the option of discovery, but have not fully specified it yet. We'll focus on it later, as it's less of a priority. The way it works now in eth2 is that each ENR has a field with `eth2` as key, and standard Eth2 fork digest + directional fork info (next version, next fork epoch) to make it clear what a node is interested in. I imagine we have something similar with eth1, and chainID/networkID, Felix probably has a vision about future discv5 usage in eth1.

**m.kalinin** 19:05
Thanks Marius! I would keep the spec clean and specify particular network/chain parameters in a separate doc, right as you have mentioned it.

**protolambda** 19:55
https://ethereumfoundation.zoom.us/j/94183073707

Call starts in 5 min

**mariusvanderwijden** 19:59
Meeting requires a login with zoom, is that intended?

**protolambda** 20:00
you need a zoom account, but it's open to join.

**mariusvanderwijden** 20:01
Will there be a recording?

**bridge-bot** 20:01
<Souptacular> Zoom accounts are free afaik

**mariusvanderwijden** 20:01
It's not about paying for that...

**protolambda** 20:01
I'll take notes, no recording. Zoom is indeed free. Had to pick this, or a waiting room as option when I created this meeting. Apologies for the inconvenience

**protolambda** 21:45
Call notes: https://notes.ethereum.org/W-abMNqMTtexfiLwY1Y7rQ

**terence0083** 22:21
Random thought, I forgot to bring this up earlier. On the eth2 side, would it be wise to have some sort of quick spec tests before devnet?

It will suck to experience consensus failure (i.e. client bug) and to be only discovered during the the dev net

**protolambda** 22:22
Yea good point, we'll try to do something like that, although I don't think it will live in the eth2 specs repo, we can definitely do some block-processing tests.

**protolambda** 22:23
That said, the first net will be a devnet, and very short-lived. If we fail we can learn and do the next one better, part of the process.

**terence0083** 22:30
I think at the minimal, we should make sure the ssz operations of the extended /new containers are sound across clients. I'm less worried on the state transition

**bridge-bot** 23:15
<adiasg> @hwwang and I are planning to add tests to the https://github.com/adiasg/eth2-quick-merge-poc over the next few days
These can be used as standardized tests on both eth1 & eth2 side for all implementations! (re @ef_general_chat_bridge_bot: <terence> Random thought, I forgot to bring this up earlier. On the eth2 side, would it be wise to have some sort of quick spec tests before devnet?
It will suck to experience consensus failure (i.e. client bug) and to be only discovered during the the dev net)

**bridge-bot** 23:19
<adiasg> There are also a few edge cases for the transition process which are tricky
Eg, the first eth2 block that includes an eth1 block gets reorganized so that there’s no eth1 block included in the new canonical chain (re @ef_general_chat_bridge_bot: <terence> I think at the minimal, we should make sure the ssz operations of the extended /new containers are sound across clients. I'm less worried on the state transition)


### 2021-04-08

**mandrigin** 07:09
Would it be possible to schedule next meetings a bit earlier? Afaik it was at 22:00 CEST, so its a big stretch at least to me to be able to join at that time.

**bridge-bot** 07:17
<sigpaul> The previous call was 6am for me, I think the idea is to rotate the hours so everyone shares the pain.

**bridge-bot** 07:21
<hwwang> It was 4am for me :p

**bridge-bot** 07:21
<sigpaul> Turns out the world is larger than the US and Europe!

**mandrigin** 07:52
Yeah, I understand your pain, because meetings usually are US/Europe centered. Sure, if the idea is to rotate hours, I don't mind that. I somehow missed that.

**paulhauner** 07:54
I think that's the plan, <@!203220829473996800> will confirm. Sorry if I sounded condescending before, I didn't mean that.

**mandrigin** 07:56
I'll read up the notes a bit more then

**protolambda** 11:18
See notes, we'll do rotating call times, and more regular, but optional, calls. I'll share a schedule here later today. First one tomorrow likely.

**mandrigin** 12:20
Thank you!

**protolambda** 13:37
```
| PT (-7)    | UTC                | CET (+2)  | AEST  (+10) |
| 02:00 Fri  | 09:00 Fri April 9  | 11:00 Fri | 19:00 Fri   |
<weekend>
| 10:00 Mon  | 17:00 Mon April 12 | 19:00 Mon | 03:00 Tue   |
| 18:00 Wed  | 01:00 Thu April 15 | 03:00 Thu | 11:00 Thu   |
| 02:00 Fri  | 09:00 Fri April 16 | 11:00 Fri | 19:00 Fri   |
<weekend>
| 10:00 Mon  | 17:00 Mon April 19 | 19:00 Mon | 03:00 Tue   |
| 18:00 Wed  | 01:00 Thu April 22 | 03:00 Thu | 11:00 Thu   |
| 02:00 Fri  | 09:00 Fri April 23 | 11:00 Fri | 19:00 Fri   |

Continued every week
```

Schedule for the office hour calls. 3 per week, rotating with 8 hours at a time.
These are **optional**, just there for you to sync up. I'll try to be at most of them to bridge any conversation.

We'll host them here in discord, using the new discord voice channel stage thing, in #rayonism-calls. You can hop in and out as listener. Discord mods and stage-mods can put people on-stage (allow listener to unmute). This is an experiment, we'll use normal voice channels if it doesn't work.
Around the start of the hackathon, maybe Mon 19 we could do another big Zoom call if deemed necessary.
For now we focus on quick iteration towards the first devnet.


### 2021-04-09

**protolambda** 08:04
Rayonism office hour call starts in 1 hour from now. ☀️


We'll work on genesis setup for devnets, and iterate on open problems like the difficulty usage in chain management.

**bridge-bot** 08:23
<sigpaul> I won’t be able to make this one sorry.

**protolambda** 08:51
Call in 10 min. You can find us in the rayonism-calls stage channel of the R&D discord  (sorry telegram bridge users)

**sky.cactus** 09:30
I'm only half paying attention so I may have misread, but I don't recommend having consensus clients decode blocks or transactions.

**sky.cactus** 09:30
They can change with execution chain hard forks, which would mean all consensus clients would need to keep in sync with that understanding.

**protolambda** 09:30
We're chatting about the explorer, not the consensus client

**sky.cactus** 09:30
Ignore me then.  🙂

**sky.cactus** 09:31
I have no mic at the moment, so just listening while doing other work.  🙂

**protolambda** 09:31
Oh ok. Feel free to join the stage whenever.

**sky.cactus** 09:33
<@!97774605351010304> I think we can ignore post-merge PoW blocks.  If someone wants to support Ethereum-PoW chain, they can build/run a separate explorer.

**sky.cactus** 09:34
We would only need to show siblings of the merge block to handle that.

**sky.cactus** 09:35
If you already have the code written and deployed and it is just a matter of "not upgrading the backing Ethereum client" then sure.  😄

**butta** 09:36
We have etherchain.org which can follow the PoW chain for a while
and beaconcha.in follows the PoS path

**sky.cactus** 09:36
But if you upgrade your Ethereum client that etherchain is pointing at, they won't see the PoW blocks after the merge.

**sky.cactus** 09:36
So if you want that, you'll explicitly need to *not* update your clients I believe.

**butta** 09:37
right, i think that depends on how the trransition is modelled. If miners receive rewards after merge block +1 , we'd need to have an eye on that

**sky.cactus** 09:38
Ah, I *think* that idea has been mostly dropped, at least I haven't heard anyone talking about it lately.

**sky.cactus** 09:38
And if they were rewarded for post-merge mining, I suspect the rewards would be paid out on the post-merge chain, which presumably would surface that data somehow via new APIs.

**sky.cactus** 09:39
Kind of like how uncles are recorded and published currently, they are just part of a published block in the main chain.

**butta** 09:42
ah interesting, how does the post-merge mining work though? Or no concrete ideas yet?

**sky.cactus** 09:42
None that I have heard.

**sky.cactus** 09:49
These calls are much more peaceful than ACD calls.  😛

**butta** 09:50
because zoom has different vibes 😄

**sky.cactus** 09:50
Probably because I had no mic...

**protolambda** 10:04
Quick call notes:
- Explorer may be able to update to updated Eth2 API endpoint to fetch new beacon block contents. Not for first devnet, but later on indexing of post-merge EVM transations in beaconcha.in would be amazing.
- Genesis: We embed the deposit contract in genesis state. Pre-fill validator set. Try to keep the eth2 configuration as canonical as possible. We allocate some testnet ether, and can send it to users who want to be on the bleeding edge of first devnet, and help test.
- In future testnets we could try make a faucet service
- Eth1 follow distance is left unchanged, even though the deposit contract lives on the same chain, since we use the same eth1 voting as the phase0 and merge specs
- We use the work-around approach of constant total-difficulty in the first devnet
- We will experiment today with genesis configuration and document a devnet setup
- No devnet launch date yet. Short-lived and dev-focused at first anyway. Target around first week of hackathon still.

**m.kalinin** 17:47
Added a description of where consensus messages should be sent from, https://notes.ethereum.org/@n0ble/rayonism-the-merge-spec#Consensus-messages


### 2021-04-10

**Deleted User** 10:26
BTW, I am not sure this was discussed or not. Who is going to determine gas limit after "The merge" ?

**Deleted User** 10:26
Beacon validators, or it is going to be Bitcoin-style core dev decisions?

**potuz** 10:53
<@!203220829473996800> could you pin this message to this channel? I'm afraid it may be hard to find in a couple of days

**ajsutton** 10:53
The minimal merge changes as little as possible so the block producing validator could vary Gas limit under the same rules as miners can today.


### 2021-04-11

**protolambda** 20:29
Added an "Updates" section to the meta-spec, so everyone can stay up-to-date with the important events: https://notes.ethereum.org/@protolambda/rayonism#Updates

Also, here is a new work-in-progress guide describing the setup of a multi-client post-merge devnet: https://notes.ethereum.org/@protolambda/merge-devnet-setup-guide
I'm going to update some of my eth2 genesis tooling to support the merge-devnets. We're going for an approach with the deposit contract on the network itself, starting from genesis. Exciting!


### 2021-04-12

**m.kalinin** 15:29
Are we expecting block explorer to be deployed in the first merge devnet? Any other tools that we'd like to have there, like ethstats?

**raulj** 15:30
Would be a nice hackathon project to create a small explorer that captures the execution layer blocks vs the consensus blocks being produced

**mariusvanderwijden** 15:30
Faucet would be nice

**protolambda** 15:30
Not on the first devnet, but definitely time to start integrating it

**protolambda** 15:30
<@!425572898787426305> ^ re explorer

**raulj** 15:31
Have a small, goerli faucet that can be repurposed for merge needs here https://github.com/rauljordan/goerli-faucet

**protolambda** 15:32
We can do a faucet, we'll configure a few accounts in the genesis alloc, then fund a faucet with it (is there one configurable enough to send 32 eth, and avoid users repeating too often?)

**m.kalinin** 15:32
this would be really great 👍

**m.kalinin** 15:35
How difficult would it be to re-configure it for the devnet? We aim the first devnet to last for a few days or a week, then it will likely be restarted with new client versions.

**raulj** 15:36
all it needs is an eth1 http endpoint and the private key where the funds will be sent from. I can work on improving the usage soon too

**raulj** 15:36
Can add dockerfiles, etc.

**protolambda** 15:37
Reminder: about 1h 20 min from now we'll do the 2nd rayonism office hours call here in discord.

**m.kalinin** 15:40
it would be really helpful if you could spend a time on it 👍

**raulj** 15:42
Great! will keep you guys posted and have it improved early this week

**m.kalinin** 16:26
Here is a draft of the first Merge devnet, the main goal now is to specify the scope of the spec that we're focusing in it. https://notes.ethereum.org/@n0ble/rayonism-mergenet-0
The doc references the one that <@!203220829473996800> has recently published about configuring test and dev nets and is heavily based on it.

Mergenet is a stub-name, happy to change it to anything else 🙂

**trent_vanepps** 16:51
<@!203220829473996800> are you in contact with ETHGlobal? are they funneling anyone interested in working on eth2 / rayonism here?

**terence0083** 16:58
Getting "You don't have permission to access this resource. Sign in or head back to home" I dont think me and my team have an official ethereum login for hackmd 😦

**protolambda** 16:58
<@!420951281910284289> Not actively chatting, but I do have some group chat to ask things. If you like to help out with comms, let's DM after the rayonism call.

**trent_vanepps** 16:59
maybe it's as simple as getting the sponsor Role in the EG discord.

**protolambda** 17:03
Rayonism office hour call now

**terence0083** 17:04
It says im online and I need to request to speak?

**protolambda** 17:05
I invited you to speak, you can click accept

**m.kalinin** 17:11
fixed now

**protolambda** 17:19
https://github.com/ethereum/go-ethereum/pull/22641
New catalyst

**trent_vanepps** 17:37
lol there have been semi-serious discussions about doing this for Goerli gETH <@456226577798135808>


### 2021-04-13

**.lanski** 13:48
Hey Guys - from DAppNode we'd be super keen on helping or being involved. I'm not sure how exactly I can collaborate but I will keep an eye in here. Unfortunately, the technical people's bandwidth is pretty full right now so I can only offer non-technical help (maybe not super useful at this stage).

**.lanski** 13:49
One of the things I can think of is to make DAppNode packages of the merge testnets to try in our userbase's hardware

**.lanski** 13:51
I'll keep the antenna in here to see how we can get more involved :😊

**raulj** 14:40
Update <@!203220829473996800> and <@!425572898787426305>:
https://github.com/rauljordan/eth-faucet faucet is complete now. Fully configurable and comes with a ready React and a ready Angular project as reference

**raulj** 14:40
It is also dockerized

**m.kalinin** 15:38
This is great as I am going to update a localnet with recent Teku+Catalyst, it uses docker-compose and I will be able to test faucet there

**raulj** 20:45
Created a specific guide for Rayonism participants to get started with Prysm for the hackathon https://hackmd.io/@prysmaticlabs/prysm-rayonism


### 2021-04-14

**lukaszrozmej** 09:45
one thing to clarify about RPC namespace, spec says consensus_XXX but in implementations I see eth2_XXX is used, which is correct for now?

**m.kalinin** 10:24
spec stems from eth1-eth2 terminology, I would that that implementations should follow the spec, but if we see the opposite we better change the spec in that regard. Because these endpoints are temporal and are not supposed to go into production as is

**m.kalinin** 10:28
I would also rename `consensus_newBlock` to `consensus_processBlock` to be aligned with `assembleBlock`, `setHead`, `finaliseBlock`. Last three sounds like a command while `newBlock` is more a name for a kind of event. wdyt?

**m.kalinin** 10:30
Re: `consensus_` vs `eth2_`. My preference is to follow the spec, i.e. the `consensus_` it is

**protolambda** 22:07
Reminder: rayonism-office-hour call in 3 hours from now


### 2021-04-15

**protolambda** 00:37
https://github.com/ethereum/rayonism

We opened this repo to aggregate the many rayonism resources, and host the testnet configs in. I included an example configuration for the first devnet.

With the updated eth2-genesis tooling (https://github.com/protolambda/eth2-testnet-genesis), we can now prepare a BeaconState `genesis.ssz` ready for a post-merge testnet start (including eth1 state root, empty deposit tree, validator allocaiton, etc. preparation). This SSZ file is for the very latest merge beacon spec (will merge tomorrow in eth2 specs repo). Now we have to focus on client readiness (implement prototype RPC), and we can possibly try a small shared merge devnet next week!

Office hour call in 25 min

**protolambda** 01:04
Open office hour call now (discord, rayonism-calls channel). If you can't make it to the other calls due to timezones, this is your opportunity to get in sync with the latest merge work.

**ajsutton** 01:09
Mic isn't workig with Discord. Just trying to work out why not. 🙂

**protolambda** 01:10
discord in web browser can be difficult with mic. Click allow in browser, and then again in the mic icon (expanding menu)

**bridge-bot** 01:15
<sigpaul> My neighbourhood is without power :( Saving what’s left of my phone battery.

**protolambda** 01:27
Was a short office hour for Teku updates, <@!361447803194441738> if you do have any questions later, we can maybe cover them during the merge implementers call, or chat. This time for a call is not as well attended as the others, we may reschedule the one of next week.
Regarding the next devnet; take a look at the configuration and try the genesis tool for local-devnets. We will focus on RPC and latest minor spec changes (incl some SSZ encoding tests) now, and then devnet shortly after, when the first clients are ready.

**potuz** 05:22
I've missed the calls, are the parameters of https://github.com/ethereum/rayonism/tree/master/testnets/devnet0
The actual ones being planned, including genesis time?

**.btrfs** 06:22
Hi everyone

**m.kalinin** 06:33
What was those Teku updates? I was thinking that I am working on Teku atm (which I am really doing) 😆 
We have Rayonims updates in agenda for today's Merge call

**m.kalinin** 07:29
**Note**: I've added a `timestamp` to the result of `consensus_assembledBlock` method to keep all fields of `ExecutionPayload` that is being returned. This is for conformance with `consensus_newBlock` which accepts `ExecutionPayload`.

**ajsutton** 07:37
Mostly that I'm trying to follow along but you're doing all the work. 🙂 I mostly just popped in to say hi to Proto since he was all alone.

**m.kalinin** 07:38
Nevermind, I was just kidding. Thanks for checking in!


### 2021-04-16

**protolambda** 10:25
https://notes.ethereum.org/@protolambda/BkrtiC8Iu <- quick notes from office hour call

**protolambda** 10:30
Updated the office hour schedule, repeat for next week. Wednesday is uncertain though, since it gets 1/10th of the attendance of the other calls, the time does not work for almost anyone, even those in Sydney.

**dkdkdkdkdkdk** 11:37
any way I, a coder with some knowledge about the protocols, can participate? I registered in the hackathon but it seems most projects are focused on L2 which isn't quite what I'm interested in...

**protolambda** 11:43
<@132497957135187968> Sure. It depends on the language and things you want to work on, maybe try ask in the client discords if you can help with anything more specific. And reading the specs + running any of the prototypes is a good thing to start with too.

**timbeiko** 19:28
Where is the schedule?

**protolambda** 19:29
<@!552133098075193354> see pinned channel message (top right corner there's a pin icon in discord)

**timbeiko** 19:30
TY 🙂


### 2021-04-17

**lukaszrozmej** 22:27
So I think I am finally finished with Nethermind implementation, PR+Code is here: https://github.com/NethermindEth/nethermind/pull/2981 , you can grab packages here: https://github.com/NethermindEth/nethermind/actions/runs/759191477
I need to generate some chainspec and test with some eth2 client. 
Which eth2 client versions are compatible with latest spec: https://notes.ethereum.org/@n0ble/rayonism-the-merge-spec and its easy to set up? Running on windows would be additional plus but its not required.


### 2021-04-18

**protolambda** 00:18
<@!628018527470616606> Great work! Teku is up-to-date with spec, but still in testing against the updated Catalyst, latest work is here: https://github.com/ConsenSys/teku/compare/master...txrx-research:rayonism-merge
Mikhail and me will be working on the devnet setup next week, we have the setup with keystores + custom eth1/eth2 configuration working, but need to document running of the clients more + test deposits. See https://notes.ethereum.org/@protolambda/merge-devnet-setup-guide for info how to configure one yourself. 
Prysm is working on updating to latest spec as well, and you may be able to run that later next week.

**bridge-bot** 00:19
<sigpaul> Lighthouse is also working on it, we expect to have a working version next week. We only have WSL support at the moment, though.

**protolambda** 00:21
WSL = windows subsystem for linux?

**bridge-bot** 00:21
<sigpaul> Yep :)

**protolambda** 00:38
Office-hour update; I'm dropping the sydney-focused timeslot, to just schedule calls with folks in that timezone directly (not as many, basically Lighthouse + maybe Adrian from Teku).

**protolambda** 00:40
Updated time table:
```
| PT (-7)    | UTC                | CET (+2)  | AEST  (+10) |
| 10:00 Mon  | 17:00 Mon April 19 | 19:00 Mon | 03:00 Tue   |
| 02:00 Fri  | 09:00 Fri April 23 | 11:00 Fri | 19:00 Fri   |
(repeat every week)
```

**ajsutton** 09:17
I don’t think i provide any benefit on a call but happy to be pulled in anytime you think I can be helpful.

**.vbuterin** 20:39
Amazing work!


### 2021-04-19

**terence0083** 14:08
https://github.com/ethereum/go-ethereum/pull/22641 has been merged! 🎉

**protolambda** 14:16
Yes, great work by geth team. This is still the RPC prototype though. I'm looking forward to integration of PR 22639 (geth beacon consensus engine addition, forkchoice/reorg improvements), and future sync work.

**protolambda** 14:19
<@!363800010518822915> if you are working on Prysm devnet support, have a look at the tutorial we're setting up; https://github.com/protolambda/mergenet-tutorial The difference with previous local setup is that it uses real keystores, genesis state and configuration; the same setup as a later shared testnet.
It works with Teku + Catalyst now, although experimental. We're hoping to add Nethermind soon (thanks to work of <@!628018527470616606> ) and then also Prysm/Lighthouse when ready.

**protolambda** 15:50
Reminder: office-hour call 70 min. from now

**m.kalinin** 16:41
<@!203220829473996800> what fork do we plan to have as a base for sharding? phase0?

**protolambda** 16:44
Quick agenda for office hour today:
- Devnet-setup preparation progress; updated tooling, guide and tutorial
- Rayonism merge spec v0.1.2: some changes since last week v0.1.0. Note that the transaction-list format has been clarified in v0.1.1, and double issuance is fixed in v0.1.2 (beacon chain issues block rewards, eth1 node only processes fees)
- Client updates. Teku and Catalyst in-sync with latest spec. Misc client updates that join the call (Nethermind progress, Prysm progress, who else is joining the call?)
- Running local devnets, setting tentative genesis date for devnet0 (start next week? Maybe a 1-day testnet end of this week?)
- Questions/discussion

**protolambda** 16:45
<@!425572898787426305> whatever the merge devnet is stable on. Likely phase0 as base, but with merge changes. No Altair yet.

**m.kalinin** 16:46
oh, I thought we're about to run them (merge and sharding) separately for the first nets, then combine. but merge+sharding in one net makes sense

**protolambda** 16:47
plan is to wait for first merge devnets to stabilize. Then see which clients have time for sharding work, and which like to continue with just the transition work. For eth1 clients there won't be much of a difference there, and they can focus on sync and stability

**lukaszrozmej** 16:50
newest packages: https://github.com/NethermindEth/nethermind/actions/runs/764184346

to run it : Nethermind.Runner -c catalyst.cfg --Merge.BlockAuthorAccount 0x1000000000000000000000000000000000000000

in /configs/catalyst.cfg and /chainspec/catalyst.json there is example config and chainspec, can be modified or new can be created from it

**lukaszrozmej** 16:51
<@!203220829473996800> would like to work with you on that tutorial for Nethermind

**protolambda** 16:54
<@!628018527470616606> that would be great. We can discuss in 5 min on office-hour call, but also happy to call/chat later to focus on nethermind in tutorial setup (and get you started running local nets as well)

**protolambda** 16:59
Rayonism office-hour is open, see rayonism-calls channel in discord

**bridge-bot** 17:11
<dannyryan> v0.1.2 spec: https://notes.ethereum.org/@n0ble/rayonism-the-merge-spec

**bridge-bot** 17:12
<dannyryan> catalyst rewards removal pr: https://github.com/ethereum/go-ethereum/pull/22697/files

**bridge-bot** 17:14
<dannyryan> https://github.com/ethereum/rayonism

**protolambda** 20:00
Forgot to post an office-hour summary earlier, here we go:
- New tutorial repo for local devnet setup: https://github.com/protolambda/mergenet-tutorial
- Minor spec changes: clarification of tx format, and remove eth1-side issuance
- Soon moving the spec from hackmd to https://github.com/ethereum/rayonism
- Teku/Catalyst fully updated (catalyst has open PR 22697 for latest minor spec change)
- Nethermind almost ready, integrating into devnet-tutorial repo tomorrow
- Prysm work in progress
- Lighthouse on different call, due to timezone. Updates later
- Sharding will build on merge prototype, later in hackathon, not yet. Will open separate group to focus on sharding specifically. Specs are mostly ready though
- Adding SSZ type tests for merge soon
- Goal is 1-day long shared devnet on Friday
- Shared devnet target early next week, depending on results for Friday. Still planned to be short-lived (~week)
- Proto might implement temporary sync tool to pull blocks from beacon node, and push to eth1 node. Clients can and should focus on long-term sync strategy

**protolambda** 22:06
Rayonism merge specs moved to github: https://github.com/ethereum/rayonism


### 2021-04-20

**paulhauner** 04:12
Is it accurate to say that `ByteList[MAX_BYTES_PER_OPAQUE_TRANSACTION]` == `List[Bytes1, MAX_BYTES_PER_OPAQUE_TRANSACTION]`?

**paulhauner** 04:17
I'm mainly interested in the behaviour in SSZ (particularly merkleization)

**terence0083** 04:55
That's how I interpreted it and implemented it!

**m.kalinin** 05:32
Same here!

**paulhauner** 06:32
I've added some examples of the JSON going to/from Geth to help write our parsers.

PR: https://github.com/protolambda/mergenet-tutorial/pull/1
Examples: https://github.com/protolambda/mergenet-tutorial/blob/09ecd751349bf78bdce1bdcf3efa74fd58e6120d/rpc_examples/README.md

**paulhauner** 06:36
I'm interested in this field:

```
"transactions": []
```

I would have expected this to be `0x`-prefixed hex. I haven't got around to creating transactions yet, but I'm guessing it's going to look like `[0, 1, 2]`?

**paulhauner** 06:45
<@!353136597522448385> perhaps you have thoughts?

**paulhauner** 07:28
Oh, don't worry 🙂 I made a transaction and here's the output:

```
      "transactions": [
        "0xf8698004825208944a776e9369831f50564e430aacdd58b6be78a10b880de0b6b3a76400008082059ca07c3cc5403b459b15ff24a961d58d525c860b432fa3dc98c914342f8089a766bba02d6402409be46cec176d180d04f9f0cc0c00bb20c254a633949aff1b0962f2ab"
      ]

```

**paulhauner** 07:29
So, I think that this means that `ByteList[MAX_BYTES_PER_OPAQUE_TRANSACTION]` is in fact `List[List[Bytes1, MAX_BYTES_PER_OPAQUE_TRANSACTION], UNDEFINED?]`.

**paulhauner** 07:35
Ooh, the spec already declares that. Sorry, I misread.

**.fjl** 11:23
Not all transactions will have the initial type byte, only the new 'typed' transactions have it

**m.kalinin** 11:25
This question is rather about SSZ type description and byte string encoding (which is HEX) than the actual transaction format

**.fjl** 11:36
I was just wondering about this `List[Bytes1, ...` part

**m.kalinin** 11:37
I get it. This is basically a list of bytes in SSZ notation

**.fjl** 11:37
Ahh, right

**m.kalinin** 11:38
though, looks a bit confusing

**sky.cactus** 12:19
Hmm, doesn't SSZ have a mechanism for encoding fixed length values?  A tuple there seems wrong to me.

**protolambda** 12:36
`List[bytes1, N]` is bad notation, and not the same as `List[byte, N]` in terms of merkleization (if you interpret bytes1 as a vector with 1 byte). I believe we already fixed that in the eth2 specs though. The opaque transaction should have a `List[byte, N]` type. Note that we use `ByteList[N]` as alias for the same SSZ type, but more specialized implementation (dealing with It a `bytes`-like object in python, instead of a list of int values that all have to be range checked as uint8)

**m.kalinin** 12:37
It is `ByteList` in the spec, actually

**protolambda** 12:38
Where is the `List[bytes1, N]` still referenced then? Did we miss anything in code review?

**bridge-bot** 12:39
<hwwang> @protolambda I just opened a PR minutes ago: https://github.com/ethereum/eth2.0-specs/pull/2340
Does that make sense to you?

**m.kalinin** 12:40
I guess it is referenced in Paul's message only (and in the old version of the spec which is in hackmd and is not used anywhere)

**protolambda** 12:41
Ok, let's make sure that the hackmd is clear that it's old, and where the actual latest spec version is then. We don't want the older specs to be implemented

**m.kalinin** 12:43
The hackmd I've mentioned is a draft of executable beacon chain spec which is now is in eth2.0-specs repo. I am sure nobody will seek this hackmd draft as eth2.0-specs repo is an obvious source of merge spec

**raulj** 15:02
Update from the Prysm side:
- We are done updating our geth dependency to the latest spec, and are able to use the go bindings to call the proper rpc endpoints for catalyst
- We are working on integrating these calls into our beacon node
- We finally need to ensure Prysm runs fine without interop mode and catalyst according to https://github.com/protolambda/mergenet-tutorial, hoping to finish that today

**sky.cactus** 16:33
`List[byte, N]` does this mean "a byte array with `byte` in the first position and then `N` bytes in the second position through `N.length` positions"?

**protolambda** 16:40
No, it means `List` type as specified in the SSZ spec, with `byte` elements. Lists with basic elements (like `byte, uint64, etc.`) are just concatenated data. The length is inferred from the scope of the decoder.

**protolambda** 16:41
The `N` is the list-limit, a thing enshrined in SSZ, to limit the decoding scope, and ensure the merkle tree is big enough

**sky.cactus** 16:41
That is an "incorrect" encoding of typed transactions then.

**protolambda** 16:42
It's the full envelope

**sky.cactus** 16:42
Per spec, the transaction type is prepended on the transaction bytes payload.

**protolambda** 16:42
That type byte is included as part of the bytes

**sky.cactus** 16:42
So you have opaque data with a single leading type byte.

**protolambda** 16:42
Yes, but it's just a big bytes array to the consensus, nothing special there

**sky.cactus** 16:43
Ah!  `List[byte, N]` isn't a tuple, it is a list of type `byte` of length `N`?

**protolambda** 16:43
a list of type `byte`, and limit `N`

**protolambda** 16:43
it can be `0...N` in length. Edit: clarifying the bounds: `N` is the max length, `N-1` is the max index.

**m.kalinin** 16:59
Sounds great! Looking forward to interop


### 2021-04-21

**paulhauner** 03:51
What's the feeling on using `mainnet` specs instead of a custom `minimal` config? LH doesn't really support arbitrary lengths for state arrays (e.g., the custom `HISTORICAL_ROOTS_LIMIT` value) and I feel like we're going to run into edge cases using minimal. It's also worth noting that a bunch of p2p constants were never specified for minimal/mainnet (they just assume mainnet).

**paulhauner** 03:53
Given the incomplete specifications and lack of use, we assumed that we won't see minimal testnets again and don't even include it in the runtime binary (but it can be added with a feature flag).

**paulhauner** 05:24
Separate topic, I'm trying to run Teku so I can try and sync Lighthouse to it. However, Teku doesn't seem to be producing blocks. I've provided `--validator-keys` and I can see `15:23:28.997 INFO  - Loaded 64 Validators ...`, however I just notifications for empty slots and epochs (nothing else really).

**lukaszrozmej** 07:09
<@!203220829473996800> <@!425572898787426305> while running Teku from the merge-devnet tutorial I am getting:

validatorKeys entry (./mynetwork/private/valclient0/teku-keys:./mynetwork/private/valclient0/teku-secrets) did not contain key and password separated by ';' as expected.

**lukaszrozmej** 07:11
my files there look like this:
[attachment: files.txt]

**paulhauner** 07:13
I'm not from Teku, but looks like there's a `:` separator instead of a `;`?

**paulhauner** 07:17
Notably, I get the inverse error if I swap the `:` for a `;`:

```
validatorKeys entry (./mynetwork/private/valclient0/teku-keys;./mynetwork/private/valclient0/teku-secrets) did not contain key and password separated by ':' as expected.
```

**paulhauner** 07:20
<@628018527470616606> if you're working on testing nethermind, you could potentially start with some scripts I made yesterday. They'll exercise the assembleBlock/newBlock methods via bash scripts. Perhaps you're past this stage though 🙂

https://github.com/protolambda/mergenet-tutorial/tree/master/rpc_examples

**paulhauner** 07:24
FYI, Teku is now working. I'm not sure what changed, but it works 🏅

**paulhauner** 07:31
I'm trying to do interop testing with Teku now and I'm getting this error when I attempt to enable P2P:

```
Teku failed to start: java.lang.UnsupportedOperationException: Gossip not supported for fork MERGE
```

I'm guessing that syncing my LH node to Teku is out of the question atm?

**lukaszrozmej** 07:42
Doesn't  seem to be the case, no of the files contain neither `:` nor `;`

**lukaszrozmej** 07:42
thx, but kind of did it in my own way

**m.kalinin** 07:50
let me check this. I haven't instigated much in the p2p and assumed that it just works

**paulhauner** 07:51
Thanks 🙂 FYI you can trigger it with:

```
  --p2p-enabled=true \
```

**m.kalinin** 07:55
you should use `;` on windows
look here, https://docs.teku.consensys.net/en/latest/Reference/CLI/Subcommands/Validator-Client/#validator-keys

**m.kalinin** 07:56
I'll add a note with special case for windows to the guide

**lukaszrozmej** 08:03
I am doig a Windows version of the guide

**lukaszrozmej** 08:03
we can add there

**lukaszrozmej** 08:03
as there are quite a few differences

**lukaszrozmej** 08:03
will submit PR later

**lukaszrozmej** 08:16
ok clients are running

**lukaszrozmej** 08:16
thx

**lukaszrozmej** 08:23
` 1 hour 58 minutes 26 seconds until genesis time is reached.` I think I did something wrong? 🙂

**m.kalinin** 08:29
what is the genesis delay param in your case? you may just set the timestamp for eth1 genesis a bit earlier than that

**lukaszrozmej** 08:31
600

**lukaszrozmej** 08:31
and timestamp was around launch time

**lukaszrozmej** 08:32
ok another issue:

2021-04-21 10:29:26.9008|Executing JSON RPC call consensus_setHead with params [0x0000000000000000000000000000000000000000000000000000000000000000]
2021-04-21 10:29:26.9008|Block 0x0000000000000000000000000000000000000000000000000000000000000000 cannot be found and it will not be set as head.

**lukaszrozmej** 08:32
does eth2 client assume that Genesis has hash 0x0000000000000000000000000000000000000000000000000000000000000000 ?

**m.kalinin** 08:33
it takes hash from genesis.ssz which should be equal to the hash of eth1 genesis block

**lukaszrozmej** 08:34
can someone help me check generation of genesis.ssz? I doubt it calculates proper hash based on genesis RLP and just assumes 0x0000000000000000000000000000000000000000000000000000000000000000 for genesis?

**lukaszrozmej** 08:34
Its fine I just need to add special case in Nethermind code

**m.kalinin** 08:35
please, send me a file and I will check it

**lukaszrozmej** 08:39
I see its calculated here: https://github.com/protolambda/eth2-testnet-genesis/blob/783998322248d7eed8a4151be6436750531355aa/merge.go#L43-L63 but unsure how

**paulhauner** 08:39
I don't think `genesis.ssz` should contain the latest eth1 genesis block, the latest spec seems to require the consensus node to learn it from the exeuction node via `get_pow_chain_head`.

**lukaszrozmej** 08:41
`1 hour 56 minutes 4 seconds until genesis time is reached. Peers: 0` - Maybe its something with local timezone?

**lukaszrozmej** 08:42
There isn't anything like that in current spec: https://github.com/ethereum/rayonism/blob/master/specs/merge.md

**paulhauner** 08:43
I'm suggesting it's an issue with Teku's implementation (or the spec)

**m.kalinin** 08:44
for rayonism we have a setup with genesis execution payload which is basically eth1 genesis block

**paulhauner** 08:44
I haven't got to implementing `setHead`, so perhaps I'm ignorant

**m.kalinin** 08:46
it's been described in this guide, https://notes.ethereum.org/@protolambda/merge-devnet-setup-guide
As this is more a matter of configuration rather than spec

**protolambda** 08:48
The default eth1 genesis time in the tutorial was set to some time today. I think you're just seeing that. Make sure to change it in the `mergenet.yaml`

**protolambda** 08:51
Eth2 genesis time = Eth1 genesis time + eth2 genesis delay. This should be compatible with the eth2 phase0 behavior, where we embed a block of the Eth1 chain into the genesis state, and add the delay to that for first-slot time.

**lukaszrozmej** 09:01
<@!203220829473996800> I did: eth1_genesis_timestamp: 1619000670

**lukaszrozmej** 09:02
oh I did set it too high

**lukaszrozmej** 09:02
hm...

**lukaszrozmej** 09:02
my powershell script has a bug 🙂

**paulhauner** 09:21
I have Lighthouse building a chain with Catalyst 🎉 I'll come back tomorrow and add docs.

**m.kalinin** 09:23
Congrats on that! 🎉

**m.kalinin** 09:23
great news!

**bridge-bot** 09:52
<hwwang> Awesome 🎉🎉

**lukaszrozmej** 10:49
<@!203220829473996800> question about encoding transactions in communication. Currently its Json array of Transaction RLP's, wouldn't it be better/simpler to have a RLP of transactions array? Not sure if worth thinking about it though. And yes I missunderstood that 🙂

**m.kalinin** 10:54
Beacon chain spec treats transactions a a list of byte strings, it would require beacon chain node to work with RLP which is undesirable

**lukaszrozmej** 10:59
ok no problem, just got confused

**m.kalinin** 11:13
fixed and pushed on github

**terence0083** 14:23
Some updates from our end <:prysm:595688759572299806> 

 1.) Prysm now can advance a chain with Catalyst! 
 2.) One caveat, our ssz library currently doesnt support nested `List`. I had to use a wrapper struct on top which means we are not 100% comply to the ssz spec
 3.) We are working on instructions for 1.) and figure out a least resistance path for 2.)

The diff is here https://github.com/prysmaticlabs/prysm/compare/merge?expand=1 if anyone is interested

**lukaszrozmej** 15:19
got Teku & Nethermind working together will be finalising PR to mergenet-tutiorial later today: https://github.com/protolambda/mergenet-tutorial

btw its working well on windows

**protolambda** 15:21
<@!628018527470616606> awesome.

**protolambda** 15:22
FYI, for those using the mergenet-tutorial repo: pull down the latest changes. Paul from Lighthouse fixed an issue in the eth2 configuration (mixed up variable), and Mikhail added docker instructions for teku.

**protolambda** 15:22
And Prysm has an open PR, which we'll soon merge, after we sort out the SSZ-library issue so they are compatible with the other clients.

**raulj** 15:24
getting close with the ssz support 🙂

**lukaszrozmej** 18:58
Merged Nethermind rayonism PR: https://github.com/NethermindEth/nethermind/pull/2981 , it got a little bit out of control

**protolambda** 19:02
<@!628018527470616606> Excellent, looking forward to run it!

FYI, I am more absent today, working on a presentation about Rayonism for the ETH Global Merge online-summit on Friday.
The plan is still to try a 1-day testnet soon, but because of the Merge summit on Friday, and small delays in local testnets, it's probably better to move it to Monday.

**lukaszrozmej** 23:54
<@!203220829473996800> submitted 2 PRs

**lukaszrozmej** 23:55
not sure if the windows one will be any usefull

**protolambda** 23:55
<@!628018527470616606> great! Will review them tomorrow.

**paulhauner** 23:56
The Lighthouse instructions are up too

**protolambda** 23:56
Yea, just noticed, more to review 🙂

**paulhauner** 23:56
We're logging some eth1 errors in the period before the first eth1 block is produced. This is a bit of an edge case that doesn't really seem worth spending time on atm


### 2021-04-22

**nashatyrev** 08:35
+1 to moving to Monday from our side.

**m.kalinin** 10:02
+1 from my side as well

**lukaszrozmej** 10:40
Nethermind is ok with either. We just want to be 0-day ready for testnet.

**protolambda** 14:38
Note about the rayonism office hour tomorrow: it's scheduled for 9am UTC, and merge summit starts at 15:30 UTC. However, I was given different presentation times before, so I am not 100% yet on conflicts between the call or not.

**protolambda** 14:44
Update on client integration into local testnet tutorial:
- Lighthouse PR merged (credits to <@!361447803194441738> )
- Nethermind PR merged (credits to <@!628018527470616606> )
- Nethermind Windows PR in review. Difficult to keep all client instructions windows-ified, it's probably better to use docker for non-nethermind clients.
- Prysm PR ready (credits to <@!311971895828283393> <@!363800010518822915> ), waiting for SSZ nested-list tweak for compatible consensus between Prysm and other Eth2 clients.
- Teku has docker instructions

**protolambda** 14:58
Tomorrow, after the Merge summit, I'll focus on test-running all clients, and preparing a deployment for the 1-day testnet next week.

We'll run the majority of the validators on the network on a stable deployment, split between all participating eth2 validator client types, so we can ensure there are nodes online to test against. We will share enough keys so everyone can test block-proposals, but not to break finality when going offline or when repeatedly restarting during testing. I do not expect all participants will be online all the time, but coordinating around genesis would be nice. Monday for genesis is probably too early, Tuesday can work (assuming participants can start a node or two on Monday, and connect to the main deployment/bootnodes).

**tersec** 16:12
I have a Nimbus branch aimed at this, but am not sure I'm testing it with the correct Catalyst branch -- is https://github.com/gballet/go-ethereum/tree/catalyst-for-rayonism/eth correct?

**gballet** 16:13
catalyst has been merged into geth, you can now use `master`

**tersec** 16:13
oh okay, and it has `consensus_newBlock` etc

**gballet** 16:13
yes

**protolambda** 16:14
<@!654267572107083777> the tutorial-repo has some docs to get you started with catalyst and the whole testnet setup really: https://github.com/protolambda/mergenet-tutorial/

**tersec** 16:16
<@!203220829473996800> oh that answers a lot of questions, yeah. I had just been launching and syncing geth with `--goerli` basically

**m.kalinin** 16:16
It probably make sense to test deposit contract in this first short lived devnet to be able to make a fix if needed before the longer devnet launches

**m.kalinin** 16:47
FYI, I've tested Teku+Catalyst running from docker on a single Linux machine. Results:
- `mkalinin/teku:rayonism` image has been updated
- PR with fixes in instructions submitted, https://github.com/protolambda/mergenet-tutorial/pull/10

With this fixes and new image everything works fine

**lukaszrozmej** 20:02
<@!203220829473996800> about Windows PR - sure it was just a side-effect that someone might find useful. I wanted to run native so it happened. I will try WSL on the weekend - that could use mostly linux tutorial

**protolambda** 20:06
No problem <@!628018527470616606> , it was a good PR. But yes, docker or WSL can help Windows users run the linux instructions, and avoids the problem of out-of-date Windows instructions when all clients keep updating the linux side.

**suburbandad_** 20:50
Quick question, are we expecting 1559 to be part of rayonism dev nets?

**bridge-bot** 20:50
<dannyryan> no, execution layer should be built off of berlin

**protolambda** 20:52
Right, everything up to and including Berlin. We can look at EIP 1559 after Rayonism, it will be part of the eventual Merge (London before Merge).

**bridge-bot** 20:53
<dannyryan> similarly, beacon chain is based on phase 0 (rather than wip Altair).
Easiest to build on what is supported in mainnet currently, will iterate specs once london and altair are production ready

**suburbandad_** 21:11
thanks for the clarification.  We are hoping to have besu in the next dev net.  Monday is probably too ambitious for us right now


### 2021-04-23

**.vshvsh** 07:35
hey folks
does rayonism need any financial contribution (e.g. paying for the cloud or whatnot)?

**protolambda** 07:47
<@240826102619176963> the project itself is not actively looking for funding, but I'm sure the participating client teams would appreciate donations/funding.

**protolambda** 08:33
Office hour in 30 min. Just quick updates and open discussion. We'll set some genesis details for the 1 day testnet after the Merge summit today, and then I'll try to make it as easy as possible to join the devnet Monday, and genesis Tuesday

**nashatyrev** 09:18
Missing the call today, sorry. Async update on sharding from my side: implemented ~80% of beacon sharding spec on Teku branch

**protolambda** 09:19
<@!425567222635954178> no problem, we're focusing on the merge for now anyway. If you like we can schedule some call to go through the sharding spec (and maybe discuss that shard-header inclusion code)

**tkstanczak** 09:36
sorry, was off for a moment

**protolambda** 09:51
https://scaling.ethglobal.co/ - merge summit today! Have a look at the schedule

**protolambda** 10:21
Quick call summary:
- Ethglobal talks, Nethermind, Prysm and researchers are all presenting. See above link ^
- Nimbus is working on Merge as well. Side-project: Nimbus eth1 fuzzing. Hypothetically, if Nimbus-eth1 implements EVM for all hardforks, and has a working DB model, and consensus RPC, it may be able to integrate merge before the Eth1 client finishes. Will use Catalyst (Geth) during next month though.
- Nethermind and Lighthouse part of mergenet-tutorial now
- Prysm handling encoding issue, has open PR, ready for testnet too
- Testnet plan: 1 day testnet first, test interop. Proto will distribute keystores to client devs and prepare a testnet config/genesis (mainnet-like config, 16k validators). Proto will try to host a stable main deployment (~10 nodes, ~2/3 validators), remaining keystores can be used for block-proposal testing by client devs. Connect nodes on Monday, start chain on Tuesday.

**nashatyrev** 12:42
Sure. Just would like to complete the spec and collect my questions and concerns

**lukaszrozmej** 14:11
<@!203220829473996800> Updated Nethermind part with docker, official release and some refactoring: https://github.com/protolambda/mergenet-tutorial/pull/11

**lukaszrozmej** 16:30
docker teku + docker nethermind on linux VM:
[attachment: unknown.png]

**dkdkdkdkdkdk** 19:41
https://github.com/protolambda/mergenet-tutorial
> `go install github.com/protolambda/eth2-testnet-genesis@latest`
I have go1.13.8 and I'm getting `go: cannot use path@version syntax in GOPATH mode`
the docs say
> Go 1.15 and lower did not support using version queries with go install.
is go 1.16 or later a requirement?

**protolambda** 19:43
Go 1.16 is a requirement  for the genesis tool yes. The val tools minimum is go 1.14

**protolambda** 19:43
I recommend you update Go. The language has nice non-breaking releases, it should be really smooth.

**dkdkdkdkdkdk** 19:44
sure but I guess it should be mentioned then

**protolambda** 19:45
Will add it to the readme, thanks 👍

**protolambda** 19:47
Also, that error about GOPATH mode is because older Go versions didn't go as far with the new go-modules support. Dependency management in Go was always a pain, but Go modules really improved it a lot. New Go versions do the right things by default there, I can't recommend updating enough.

**dkdkdkdkdkdk** 19:59
it's actually a fresh Ubuntu in WSL so I'm installing everything from scratch

**protolambda** 20:03
See https://github.com/golang/go/wiki/Ubuntu, the default golang package via APT may be outdated, but there are plenty of other ways to install it

**dkdkdkdkdkdk** 20:04
yeah I installed from the PPA now

**dkdkdkdkdkdk** 20:22
did you have to install wheel and dev packages before running `pip install -r requirements.txt`? mine failed with `invalid command 'bdist_wheel'` and `Python.h: No such file or directory`

**protolambda** 20:25
<@!132497957135187968> are you using a venv? In python it's common  to mask your global environment with a "virtual environment", to install packages locally, per project.

**protolambda** 20:26
Venv support is just another python package. You can install it globally, and then use it to create venvs for projects, and install dependencies per-project, in a standard way.

**dkdkdkdkdkdk** 20:27
yeah I followed the instructions but got errors until I ran `pip install wheel` and `apt install python3-dev`

**protolambda** 20:28
Probably some binary dependency in the crypto related to the Web3 package. Those `wheel` and `python3-dev` are pretty standard, must be some quirk with your fresh Ubuntu install.

**dkdkdkdkdkdk** 21:05
> Configure tranche(s) of validators, edit eth2_genesis_validators.yaml.
should it be genesis_validators.yaml?

**protolambda** 21:08
Ah yes, good catch

**dkdkdkdkdkdk** 21:20
> # Generate Genesis Beacon State
> eth2-testnet-genesis merge \
does this assume that wherever go installs executables is in PATH? it seems this isn't the case by default

**protolambda** 21:27
yes, it assumes your `$HOME/go/bin` directory is in your PATH. Or you could run from source (git clone, `go run .`)

**dkdkdkdkdkdk** 21:31
it's a bit more complicated
> Executables (main packages) are installed to the directory named by the GOBIN environment variable, which defaults to $GOPATH/bin or $HOME/go/bin if the GOPATH environment variable is not set.
shame that it's not mentioned in https://golang.org/doc/install...

**protolambda** 21:33
Right, that's a shame. Anyway, happy to help with more details, but let's continue in DM to not spam here.


### 2021-04-25

**protolambda** 15:01
PSA: We're moving the 1-day devnet plans by at least a few days. The plan was Mon setup & Tue launch, but we could move it to Thu setup & Fri launch (and stop again before the weekend). Me, the Prysm team, and others here had to react to a recent incident on mainnet eth2, so we need more time for devnet preparation.

**protolambda** 18:42
```
| PT (-7)    | UTC                | CET (+2)  | AEST  (+10) |
| 10:00 Mon  | 17:00 Mon April 26 | 19:00 Mon | 03:00 Tue   |
| 02:00 Fri  | 09:00 Fri April 30 | 11:00 Fri | 19:00 Fri   |
```
Reminder, office hours same time as last week.

**lekevicius** 21:09
> If you are into UI design

is UI help still needed for Rayonism?

**schone_wizard** 22:36
I’d like to know that too actually

**protolambda** 22:39
One example is to make a faucet website for later testnet use, but that thing has already been implemented (https://github.com/rauljordan/eth-faucet).

**protolambda** 22:43
There may also be other types of website tooling. The same part on the rayonism.io site also mentions data analysis. Any kind of visualization of data that helps us understand the testnets better is helpful. Anyway, the point is that if you feel motivated, but not a protocol dev, you can still help.


### 2021-04-26

**potuz** 13:55
<@!311971895828283393> the prysm PR does not include instructions to run a validator?

**potuz** 13:55
ahh strike that

**potuz** 13:55
I just saw the different sections

**raulj** 15:32
Yep, we havent had a chance to finish some remaining problems from client interop

**raulj** 15:32
We’ll be back on action on this by wed

**kommstar** 17:15
Is there a project board or taskboard somehwere?

**trent_vanepps** 17:43
let me just say it's really awesome to be able to follow along with this project! you are all doing amazing work, and getting a devnet up is going to be a signficant milestone 💪

**protolambda** 17:48
Office hour quick notes:
- <@!628018527470616606> is working on more nethermind instructions, maybe a video
- <@!425567222635954178> is implementing the sharding spec and making PRs with fixes. We'll list test vector ideas and start implementing them after initial Merge work
- <@!363800010518822915> shared a quick Prysm update. The SSZ nest-list type for transactions isn't working with their current library. We'll make a minimal eth2-test-vector pre-release with ssz-tests for the Merge.
- <@!415548822983278593> is working on a KZG pre-compile prototype to proof shard-data in the EVM, and is looking for inputs from rollup devs. We'll chat with Optimism, and maybe others are interested?
- The 1-day interop Devnet was delayed to Thu setup, Fri launch.
- We are putting together a script for multi-client local testnet setup.
- <@!203220829473996800> will port that over to ansible to get the devnet running with

**protolambda** 18:07
<@!404111065383829514> we've a meta-spec for sharing updates and a rough planning: https://notes.ethereum.org/@protolambda/rayonism
And spec here: https://github.com/ethereum/rayonism And site here: https://rayonism.io It's up to clients to make their own planning, and with the shared office hours we then try to coordinate the shared things like devnets and spec questions.

**potuz** 18:41
wheel is not there on arch by default, but I managed to install everything without it, it just uses setuptools though

**0xraino** 21:05
Just started onboarding to rayonism and have a noob question. Who cares about the effects of `setHead`? `assembleBlock` and `newBlock` already specify parents.

**djrtwo** 21:27
sethead would help internal representations of state and block tree

you could theoretically keep the entire non-finalized block tree and associated state easily accessible but knowing the head is likely useful for a more optimal representation in the normal case of blocks being built on and added to the head

for example, geth constantly tries to keep a "pending" block around that extends the head with the current state of the tx pool. Set head would need to be used to make sure that any beacon chain re-orgs could be translated to the execution engine

also note that *unlike PoW* the eth2 pos fork choice is not only a funciton of the block tree. Thus you could have an entirely static block tree but get new info that had you reorg. So the newblock insert method is not entirely sufficient to knowing the head

**djrtwo** 21:37
we discussed *not* having head to build on as part of `assembleBlock` and only being able to be built on head because there could be an implicit, temporary re-org due to the params of `assembleBlock`.

I really like this sethead requirement in a 1:1 architecture between consensus and beacon, but you could imagine this being limited in more diverse architectures, like a multiple beacons relying on a single execution engine.

tbh, I don't know if we need to optimize for such use cases. In such a case, you'd might not want `setHead` at all or at least restrict it to a single trusted beacon. or just have a super verbose and heavy execution engine that doesn't really have a notion of head and is ready to serve anything non-finalized

essentially, if someone wants to do an execution engine as a service, they can do the work to make it happen... and I'm not sure we should make it super easy anyway 😅

**0xraino** 21:58
Have any other execution node implementers found any issues with repurposing methods introduced to support `test_rewindToBlock` for `consensus_setHead`?


### 2021-04-27

**m.kalinin** 07:52
the notion of the head is also needed to serve existing JSON-RPC, like `eth_getBlockByNumber` and some other methods

**m.kalinin** 08:18
you should also keep in mind that there will be a hot swap of fork choice during transition process in production, thus, fork choice rule should be pluggable

**m.kalinin** 09:48
I am testing Lighthouse in a local mergenet setup and getting the following in the logs:
```
Apr 27 11:46:42.188 ERRO No valid eth1_data votes, `votes_to_consider` empty, outcome: casting `state.eth1_data` as eth1 vote, genesis_time: 1619515134, earliest_block_timestamp: 1619514534, lowest_block_number: 0, service: eth1_rpc
Apr 27 11:46:42.385 ERRO Invalid block provided to HTTP API      reason: FailedEth1Verfication
...
Apr 27 11:47:54.392 CRIT Error whilst producing block            message: All endpoints failed http://localhost:5052/ => RequestFailed("Error from beacon node when publishing block: ServerMessage(ErrorMessage { code: 202, message: \"ACCEPTED: the object was broadcast to the network without being fully imported to the local database: FailedEth1Verfication\", stacktraces: [] })"), service: block
```
Is this as expected?

cc <@!361447803194441738>

**m.kalinin** 11:08
I have Teku+Nethermind building the chain on one machine and Teku+Catalyst following this chain on another. A couple of transactions that I've tried went well

**matkt0** 13:30
In the other JSON RPC methods we always use "hash" in the json when we return a block. Why in the Rayonism specification  it is "blockHash". Why not harmonize with other JSON RPC APIs ?

> blockHash: DATA, 32 Bytes - hash of this block.

Rayonism : https://notes.ethereum.org/@n0ble/rayonism-the-merge-spec#Assemble-Block
Example of GetBlockByHash method : https://ethereum.org/en/developers/docs/apis/json-rpc/#eth_getblockbyhash

**protolambda** 13:50
<@!680337202521440470> good suggestion, but keep in mind the JSON-RPC is mostly reviewed for what it contains, not naming or polishing yet. There is still a good chance that we move away from JSON-RPC, to separate consensus interaction from application interaction (and security) more.

**m.kalinin** 16:49
This name is used by `ExecutionPayload.block_hash` field which holds a hash of corresponding `PowBlock` structure and would loose a bit of context if would be turned into just `hash`. `SetHead` and `FinaliseBlock` may indeed use `hash` without loss of generality

**lukaszrozmej** 19:21
is it worth it though? Json RPC allows us to use different transport layers

**dkdkdkdkdkdk** 20:26
has anyone successfully run the mergenet with lighthouse? I set `eth1_genesis_timestamp` 10 minutes in the future, regenerated eth1 and eth2 configs, started nethermind and lighthouse (beacon and validator) and it fell apart once eth2 genesis occurred, e.g.
eth1 node
> Block has invalid BlockHash and wont be accepted to the tree.
beacon node
> ERRO Invalid block provided to HTTP API      reason: FailedEth1Verfication
validator node
> CRIT Error whilst producing block


### 2021-04-28

**m.kalinin** 08:46
I have the exact same error which I've reported above, cc <@!361447803194441738>

**paulhauner** 08:49
Sorry I missed this earlier, thanks for the tag. I’m offline at the moment but I’ll check it tomorrow in ~12hrs.

At a glance, looks like the execution node returned false. I’ll figure out why.

**protolambda** 18:23
Working on ansible and testnet configuration things, and stuck on naming, devnet0 just isn't so unique. Any suggestions?

**sauliusgrigaitis** 18:49
mergenet0

**sauliusgrigaitis** 18:53
BTW, was there interest from turbo-geth in participating in this early merge initiative?

**protolambda** 18:55
To some extent, yes. Not familiar with the latest status, it doesn't look like they will participate in the first devnet. Some teams are just loaded with work already, that's ok

**potuz** 18:58
"Nocturne" is one of the first one-word painting in the rayonism style

**protolambda** 19:00
maybe we'll call the last hackathon devnet nocturne, when we sunset the project

**potuz** 19:02
🤣  we are always in opposite poles, I was thinking in dawn after dark and you are thinking in dusk before night 🙂

**protolambda** 19:04
ha true, sure, we'll do nocturne if you like

**bridge-bot** 19:04
<dannyryan> https://www.tate.org.uk/art/artworks/larionov-nocturne-n06192

**bridge-bot** 19:04
<dannyryan> I like it

**atoulme** 19:04
https://en.wikipedia.org/wiki/Nocturnes_(Satie) came to mind

**bridge-bot** 19:04
<dannyryan> I’ve been playing a bunch of Satie on piano recently! 🙂

**potuz** 19:05
nice one!

**protolambda** 19:05
"This painting was inspired by the dusk at Odessa" - hmm, so it's dusk

**potuz** 19:05
ohh really good point 🙂

**potuz** 19:11
<@!311971895828283393> perhaps add to the prysm PR that bazel 3.7.0 is required, still couldn't manage to make it work with 4.0.0, and even with 3.7.0 depending on the system you still need to fix WORKSPACE because of the llvm

**protolambda** 19:13
Same here, bazel trouble is real. The issue for llvm was re-opened. Downgrading to llvm 9 works for the linux users. Bazel has a fix for it apparently, but only in bazel 4. I used bazelisk (the go version) to run bazel.

**protolambda** 19:14
For Prysm, there's a patch of the beacon-block ssz code (ethereumapis repo) being tested, to be compatible with the other eth2 clients for merge interop.

**potuz** 19:15
I'm ussing llvm 11 instead of downgrading to 9, but still can' t recognize the system one

**potuz** 19:16
and since this is what I'm using for my personal node on mainnet I vouch for this 🙂

**protolambda** 19:16
it's not trying to use the system one anyway

**potuz** 19:16
yeah, it does try to look for it but it fails

**protolambda** 19:16
it's downloading the llvm toolchain straight from github releases

**potuz** 19:16
I tried tinkering with it but couldn' t make it find it

**protolambda** 19:16
and fails on various linux distributions, because of spotty releases

**protolambda** 19:17
Downgrading to 9 worked for me. (and yes, not happy about it)

**potuz** 19:17
to use whatever version you want (but still download it) you can change like this WORKSPACE:
```
 llvm_toolchain(
     name = "llvm_toolchain",
-    llvm_version = "10.0.0",
+    llvm_version = "11.0.0",
+    distribution = "clang+llvm-11.0.0-x86_64-linux-gnu-ubuntu-20.04.tar.xz",
 )
```

**protolambda** 19:18
nice, will try that later

**protolambda** 19:27
https://www.guggenheim.org/artwork/2408
https://www.guggenheim.org/artwork/1500
More rayonism paintings, guess Glass "Steklo" is applicable to a 1-day, still fragile, testnet.

**raulj** 20:00
thanks <@!755590043632140352> making note of this

**raulj** 20:00
this is mostly an issue with us pinning versions like that which affect dev experience

**raulj** 20:00
cc <@!363800010518822915> for visibility

**suburbandad_** 22:43
Good news, we just got a working `beku` local test net, that is a teku:besu rayonism combo ☀️ 

```
15:27:37.333 INFO  - Slot Event  *** Slot: 3031, Block: 7ec9bc..2a9d, Epoch: 378, Finalized checkpoint: 376, Finalized root: b1b1ae..7588, Peers: 0
15:27:39.015 INFO  - Validator   *** Published aggregate    Count: 2, Slot: 3031, Root: 7ec9bc..2a9d
15:27:41.074 INFO  - Validator   *** Published block        Count: 1, Slot: 3032, Root: 790eaf..9ee5
15:27:41.332 INFO  - Epoch Event *** Epoch: 379, Justified checkpoint: 377, Finalized checkpoint: 376, Finalized root: b1b1ae..7588
15:27:41.335 INFO  - Attestation performance: expected 64, produced 64, included 64 (100%), distance 1 / 1.00 / 1, correct target 64 (100%), correct head 64 (100%)
```

**suburbandad_** 22:44
Looking good to participate in Friday's test net

**protolambda** 22:44
Awesome

**protolambda** 22:44
I think testnet config is ready in ~2 hours from now

**timbeiko** 22:45
Love the name!

**protolambda** 22:46
We (ef devops) will run the majority of this testnet on teku-geth, which has had the most testing so far. But then also some lighthouse, nethermind, and maybe prysm. I'll distribute 512 validator keys to each dev team (assuming there are 8 teams that can run 1 or 2 proposing nodes for debugging purposes).

**protolambda** 22:48
The testnet will be called "Steklo". Glass material in Russian, named after the rayonism painting linked above. Shapes are vaguely recognizable, and it's fragile, but of great use.

**protolambda** 22:49
Genesis likely 12 UTC Friday

**protolambda** 22:50
Can move it later/forward still, feedback welcome.

**protolambda** 22:50
The intention is that we start and ensure connections between nodes on Thu though, so genesis time shouldn't matter too much. Especially not for a 1-day testnet

**protolambda** 22:53
And we can call the 2nd longer testnet next week after the rayonism-cats painting; glass is broken by the cats 😹

**suburbandad_** 22:54
how will the key distribution happen?

**protolambda** 22:54
One thing I'm not sure about yet is how much time we put between the eth1 genesis time and eth2 genesis time. Technically they can be equal in the configs, with an eth2-genesis delay of 0. But that's bound to break

**protolambda** 22:56
I'll just send a pre-loaded mnemonic to each team, and with https://github.com/protolambda/eth2-val-tools (for devs, not for mainnet) you can get the keystores of the first 512 accounts in your mnemonic, in all the formats, to put straight into any eth2 validator client.

**protolambda** 22:57
The genesis state will then contain validator entries for all those accounts of all those mnemonic tranches

**ajsutton** 23:06
<@!524738020033691659> I can help you with getting keys setup from the mnemonics if needed. We've gone through the same process a number of time for various testnets.

**protolambda** 23:10
Happy to help any dev team with running a validator client too. Doing some live test block proposals yourself should be fun.

**protolambda** 23:15
At 512/16384 keys, each dev team gets 1 block proposal every epoch (32 slots) on average. And we try to maintain finality with 12288 keys (think I'll split between 12 nodes, 1024 each, 10 teku, 2 lighthouse, and some eth1 mix). As testnets make progress in stability, we'll do less and less, until every team runs an equal amount + lots of regular users. Maybe we'll even switch some over during the Steklo if things go better than expected. But interop first, then stability, then balance.


### 2021-04-29

**tkstanczak** 00:09
Hi Proto, one of the questions from EF on how they can help with client diversity had only one response from me -> when we test new features would we not prioritize Geth -> otherwise users will always be given a choice of clients that were tested by all the core devs or something that we had to test entirely. Can we get equal treatment this time?

**protolambda** 00:11
This wasn't about prioritization, just about what's available and has the most test history. I'm happy to run nethermind, but if there is some bug (and it's really really early in the interop process, there's bound to be one), the testnet will halt and not work for others.

**tkstanczak** 00:12
Yes, so this will help us be equally resilient if our bugs are same important as other bugs

**protolambda** 00:13
ok, fair enough, we'll run more of the other clients.

**tkstanczak** 00:13
Also I believe, that someone said that having more non-prysm clients will be critical for successful merge

**tkstanczak** 00:14
So teku satisfies it, shall we add more lighthouse too?

**tkstanczak** 00:14
Thank you! 🙏

**protolambda** 00:14
Lighthouse doesn't work yet. I get it peered to teku, but it's not talking nicely to my nethermind node

**tkstanczak** 00:15
<@!628018527470616606> <@!199273991058227200> looks like we need to spend some testing getting Lighthouse work nicely with Nethermind

**protolambda** 00:16
I really want all clients in there, and trying my best with communication and extra hours, but if it's not ready or stable enough, I don't like to take the risk of failing more quickly, as then nobody gets to debug much at all.

**lukaszrozmej** 00:16
we will spin lightouse box and look into it tomorrow

**protolambda** 00:17
https://github.com/protolambda/mergenet-tutorial/pull/15
Here's a PR with a multi-client script I've been using to test combinations of clients. If you can find the issue with nethermind-lighthouse, we can run it

**tkstanczak** 00:17
thank you, this will help

**protolambda** 00:17
If that issue persists, we simply cannot run the lighthouse-nethermind combination at genesis, or there won't be any blocks

**protolambda** 00:18
I was going to try run one of those nodes anyway, and debug, but the intention was to make sure we have enough proposals for a live chain

**potuz** 00:18
I think realistically expecting that nearly 50% of prysm users switch clients is not going to happen at all by the time of the merge, so if there's a bug in prysm we won't have a successful merge anyway. 
<@692550965856829481>  I've been told prysm will be ready tomorrow. Can I have one key? (Just need one) or I can bargain with the prysm guys to get one of theirs. I want to collect data from my own node to do basic statistics

**protolambda** 00:18
We can run more teku-nethermind though, there's less risk there. (not as much testing yet, but no known bugs afaik)

**potuz** 00:18
<@203220829473996800>

**terence0083** 00:19
Fyi prysm and catalyst combo is also working. Raul and I will work on sharpen the instructions tomorrow
[attachment: Screen_Shot_2021-04-28_at_5.18.16_PM.png]

**protolambda** 00:19
<@!755590043632140352> prysm just merged the patch of their SSZ code to be compatible, see https://github.com/prysmaticlabs/prysm/compare/merge?expand=1

**lukaszrozmej** 00:19
<@!363800010518822915> care to try running prysm+nethermind?

**terence0083** 00:20
yes, we will try that tomorrow as well

**protolambda** 00:20
Couldn't test the prysm-teku interop yet before that, although I did contribute that very SSZ patch.

**protolambda** 00:22
We're pushing for multi-client as much as possible, it's just not that easy, bear with me. Apologies to Nethermind and others, I agree with the ambition, but it's a big responsibility to setup and host a somewhat stable testnet at all.

**tkstanczak** 00:24
I understand but I think that if we do not ensure this now then it will skew the network characteristics later as more and more of community members will continue testing the default setup.

**tkstanczak** 00:24
Which will lead to less stable mainnet transition as not all clients will feel equally confident.

**tkstanczak** 00:25
And the mainnet transition when it happens will require major clients to be all on board.

**protolambda** 00:25
Ok, if people are available to help debug genesis, and maybe do a testnet restart the same day, let's do it. Equal split between all clients

**protolambda** 00:31
So far, I know the following combinations to work:
Teku-Geth
Teku-Nethermind (did not run this as much myself, was trying to get lighthouse-nethermind to work, but couldn't)
Teku-Besu (very new, no instructions yet, would appreciate any help)
Prysm-Geth
Lighthouse-Geth (at first at least, but then nethermind wouldn't work, needs more time)

For the other combinations, I need more time to get those deployed and running. I'm happy to hand out more keys if other teams can make them work though. What should the genesis distribution be? Can I get a commitment from each team how many nodes and validators they can run, and we can rely on?

**protolambda** 00:37
In other news, I'm working on an ansible translation of the tutorial multi-client script for public testnet use here: https://github.com/protolambda/mergenet-ansible

**protolambda** 00:39
For Steklo, shall we just set eth1-genesis = 12 UTC Thu (noon), eth2-delay = 1 day, testnet genesis = 12 UTC (noon) Fri?

**potuz** 00:42
That's less than 12 hours from now to Eth1 genesis 💪

**protolambda** 00:42
For key distribution, we can split keys between; teku, prysm, lighthouse, nethermind, geth, besu. And turbo-geth and nimbus either said nothing at all, or said to join a later testnet, but I can set apart keys for them if they like. But assuming 6 teams + me (willing to run any client), how shall we split validator keys? Do all the new teams feel comfortable running 2048 or more validators?

**protolambda** 00:42
The eth1 genesis is just the block being configured, it's the eth2 genesis that really starts the chain

**protolambda** 00:44
It's a legacy thing from the delay mechanism and genesis-trigger in eth2. I'd like to set them to equal the same time, but I'm not sure about eth2 clients handling that correctly there.

**protolambda** 00:50
I'll try the 0-delay thing now, and if that works, we have equal eth1 and eth2 sub-system genesis times

**protolambda** 00:58
0 delay seems to work, we'll use it for Steklo then. It didn't help solve the lighthouse-nethermind issue though

**paulhauner** 00:59
I'm looking into LH/Nethermind now

**protolambda** 00:59
Awesome, let me know if I can help. I've that multi-client script you can use to reproduce it (all in docker, except the genesis tooling)

**suburbandad_** 01:59
<@!203220829473996800> I will look at the current instructions and put something similar together for teku:besu

**protolambda** 02:01
the mergenet tutorial is currently split in several parts;
- the readme, which covers a mix of both docker and binary instructions, for all clients. There is more guidance, but it may be complicated to navigate
- the PR with the new run_multiclient_docker.sh, which does everything to spawn a small local testnet with
- the PR also has a new doc for build-from-source instructions. The intention here is to simplify the rest (either omit instructions, or or only mention docker), and keep from-source apart, for the devs that still want it that way.

**protolambda** 02:03
The best thing to do is to document build-from-source instructions and run instructions separately, and then we'll fit in the client in the mult-client script after.

**protolambda** 04:15
Steklo testnet configs and data (warning: we may change it, steklo plans are still a bit uncertain): https://github.com/protolambda/steklo

**protolambda** 04:16
Will distribute mnemonics tomorrow. I split the genesis set in 16 mnemonics, each 1024 validators. It's easy to re-do if we want to change that. We'll figure out who runs what before or during the merge implementers call.

**protolambda** 04:44
Update; Will tweak fork digest later and update assets, we don't want overlap with local testnets

**paulhauner** 05:54
I think the response object for `consensus_setHead` from Nethermind is not quite right. I've raised an issue here:

https://github.com/NethermindEth/nethermind/issues/3026

Just letting the group know in case anyone else is experiencing this. Also tagging in <@!489256758989029405> 🙂

**paulhauner** 05:55
All its causing for us is an error log, but everything still works fine. Not urgent 🙂

**paulhauner** 06:01
There was a Lighthouse issue raised by <@!132497957135187968> and <@!425572898787426305>  regarding Lighthouse and Nethermind.

I've fixed it on our end, we weren't formatting the `logs_bloom` JSON correctly. My apologies. I've pushed the fix to:

- Our `rayonism` branch: https://github.com/sigp/lighthouse/pull/2317
- The `sigp/lighthouse:rayonism` docker image: https://hub.docker.com/layers/sigp/lighthouse/rayonism/images/sha256-3afecb79260b2af6401fc8b41a28c7ba9c2df0fdf968a6d4476aab2c9ccfc903?context=explore

I am building a chain between LH and Nethermind successfully now 🙂

**suburbandad_** 06:21
<@!203220829473996800> https://github.com/protolambda/mergenet-tutorial/pull/16/files

**suburbandad_** 06:21
added and tested besu instructions to the readme

**tersec** 06:29
https://github.com/status-im/nimbus-eth2/tree/quick-merge-v1 is a thus far apparently functioning Rayonism branch

**tersec** 06:35
meant to be testnet-ready. I've been running it with local testnets, including with transactions, and it's been fine.

**lukaszrozmej** 07:00
Its weird as it worked for me + there is some instrumentation to serialize it differently, we will still fix it.

**zahary.** 09:12
<@!203220829473996800>, looks like we have a chance to participate in Steklo (sorry for the last minute arrival). Our initial focus will be only on the Nimbus+Geth combination. Everything about the published metadata files seems clear, but when can we expect some bootstrap nodes to come online? Would there be specific bootstrap nodes for the Eth1 network as well?

**protolambda** 09:49
Lots of good news, thanks everyone! <@361447803194441738> <@524738020033691659> <@628018527470616606> <@553610810652622860> 
I'll redo the genesis state, and prepare for an 8-team genesis then. (4x Eth2 client, 3x Eth1 client, 1x ef).

**protolambda** 09:50
In current multi-client setup I use my eth2-bootnode utility, which runs discv5 without beacon node. I'll setup one of those and add it to the config repo in a bit

**protolambda** 09:55
Technically the network can run without eth1 bootnodes. Some eth1 clients enabled tx propagation, others disabled it. I think it's best if we setup the beacon net first. Then if things are running, we can collect the ENRs from the Eth1 nodes and use that as easy bootnodes list. Or does someone want to help with a special purpose discv4 bootnode?

**ashpool37** 09:55
Is there an opportunity for a third party like me to participate in this early testnet?

**protolambda** 09:59
<@796180621814267904> Sure. You can participate already without asking, by running beacon nodes and eth1 noded without validators. For validator keys I just need confirmation how many nodes, which client(s) (to not skew the net too much towards one), and if you've tried the tutorial.

**ashpool37** 10:13
I think I'll start by running geth and nethermind nodes, one instance each. I did go through the tutorial last week, but I'm yet to test the Ansible stuff. So I think I will decide which eth2 clients to run a bit later today.

**protolambda** 10:19
I'll allocate 8x 2048 keys. That's 2048 per team. I can share some keys with power-users like artem, or allocate some more in genesis. What do other think? And if 2048 per team is too many, I can run some of those. Eth1 clients haven't been running these kind of bigger eth2 setups, so I'm a little hesitant here.

**protolambda** 10:19
<@!796180621814267904> how many validators would you feel comfortable to run?

**dkdkdkdkdkdk** 10:23
what does the number of validators affect?

**ashpool37** 10:24
There isn't really a strict upper bound. But I think running 1024 or so is a good idea

**ashpool37** 10:27
Basically I want to make sure there's a presence of a neutral party, but avoid putting too much extra stress on the fragile network

**protolambda** 10:27
It's the amount of keys you load in your validator client. And more keys per client = more likely to hit 64 attestation subnet subscriptions to cover all = more CPU and bandwidth cost. It's all relatively manageable still, but I recommend new users to try this on a less experimental testnet before deploying a setup this large. Even just the validator key management can catch you off-guard.

**protolambda** 10:32
Everyone, also keep in mind we were looking to just run a stable net to debug new things against by experimenting with them whenever during Friday. In the past 24 hours we went from 3 stable clients to 7 clients with equal split. That's a lot of extra last-minute devops (and debugging and configuration for me). We'll get the testnet configured and setup today, try a launch tomorrow as planned, but I wouldn't rule it out that the first start doesn't work because of all these changes. It's going to be a challenge...

**protolambda** 10:34
Ok, will alloc 8x2048 + 1x1024 validators

**protolambda** 10:35
We can try the deposit mechanism, or share some keys, if anyone else likes to join last-minute

**dkdkdkdkdkdk** 10:39
I'd like to participate with nethermind and lighthouse (I'm most familiar with C# and Rust so I can debug them if necessary)

**protolambda** 10:40
How many validator keys?

**dkdkdkdkdkdk** 10:43
1024 I guess

**zahary.** 10:44
2048 validators would be fine for us

**potuz** 11:19
Catalyst is crashing on me
```
INFO [04-29|08:17:26.023] Producing block                          parentHash=c32f81..e8b0b2
ERROR[04-29|08:17:26.024] RPC method consensus_assembleBlock crashed: runtime error: invalid memory address or nil pointer dereference
```
This makes the validator fail attesting for lack of execution payload.  Full go trace attached

**potuz** 11:20
Oh crap lost the trace, will reproduce in a few minutes

**protolambda** 11:22
https://github.com/protolambda/steklo
Updated testnet details. We now have 18432 genesis validators, split between 8 dev teams + 2 power users

**tersec** 11:23
<@755590043632140352> that usually means for me that one's feeding it a bad parenthash

**protolambda** 11:23
Everyone please reach out to me via DM, and I'll share your mnemonic with you (via your preferred medium, if you've a pgp key, keybase, or just trust discord with your testnet mnemonic :P)

**tersec** 11:24
it doesn't detect this case per se, just crashes the way you see

**potuz** 11:25
can´t reproduce with a past genesis, will reconfig for 15 minutes from now

**m.kalinin** 11:35
Sorry, I was off during the day. Just got back. My suggestion is to jump on the rayonism-calls discord channel after the merge implementers call to discuss Steklo launch

**potuz** 11:51
This was the first time that I launch the validator client after eth2 genesis time. I wander if that may be the issue cause there wasn't any proposal at chainstart. Catalyst started crashing as soon as I launched the vc.

**protolambda** 11:51
Afk for lunch, then deploying a bootnode for Steklo.

**protolambda** 11:52
Pinned the message about mnemonics. Reach out if you haven't already.

**tersec** 11:53
<@!755590043632140352> did the first blocks it tried to assemble use a parenthash that https://github.com/protolambda/mergenet-tutorial/blob/master/rpc_examples/get_genesis_hash.sh produced, or that it'd otherwise know

**potuz** 11:54
unfortunately I lost the session by pure stupidity, tring to reproduce, genesis in 2 minutes

**m.kalinin** 11:55
I did the same a lot of times and the problem seems to be in difference betwee eth1 genesis blocks and genesis execution payload on eth2

**potuz** 11:56
<@!311971895828283393> for the prysm PR I'd recommend fixing the paths on the bazel invocations since they have to be withing the WORKSPACE directory. Also, proto's generated all_accounts.json  does not give me a valid wallet directory so I ended up every time creating a wallet with the validator client and then moving proto' s generated json

**potuz** 11:56
to the "direct"  directory

**potuz** 11:56
<@!203220829473996800> same crash
[attachment: message.txt]

**tersec** 11:57
My approach was to set up a `socat` proxy to pick up all the RPCs being sent to geth, because in these circumstances, it was just crashing before it was logging anything useful, to hand-check the sanity of the parenthashes

**protolambda** 11:57
<@!755590043632140352> thanks, will look into it after lunch

**potuz** 11:57
this is right after genesis start

**zahary.** 11:58
I assume Steklo won't have a deposit contract deployed?

**tersec** 11:59
oh that's weird

**protolambda** 11:59
I wrote some instructions on the prysm docker build here; https://github.com/protolambda/mergenet-tutorial/blob/multi-client-refactor/from_source.md
I switched to the 3.7 bazel version, applied the llvm workspace patch, patched the docker-rules version for another bug, installed python2, tried all the undocumented docker run targets, use the release config flag, use the ssz minimal override, and it still fails on the CGO build. Building prysm docker images is hard.

**m.kalinin** 11:59
it will be in genesis

**zahary.** 11:59
what's the address?

**potuz** 11:59
0x424242...

**protolambda** 11:59
embedded in the genesis block yes. Empty deposit tree like with prater. See steklo readme

**protolambda** 11:59
And nice vanity address 🙂

**lukaszrozmej** 12:12
is the network on and can we join?

**lukaszrozmej** 12:12
I got confused

**protolambda** 12:12
not yet, bootnode soon. Clients are being added faster than I can write deployment code for them

**potuz** 12:30
continuing to the risk of polluting too much this channel, In the Catalyst API:
```
func (api *consensusAPI) AssembleBlock(params assembleBlockParams) (*executableData, error) {
        log.Info("Producing block", "parentHash", params.ParentHash)

        bc := api.eth.BlockChain()
        parent := bc.GetBlockByHash(params.ParentHash)
```
Here `parent`  is being `nil` on every block, so `GetBlockByHash`  is not returning correctly, but perhaps a check for nil here would be useful

**protolambda** 12:31
<@!755590043632140352> , haha no worries, all debugging info is welcome here. I'll repost the important things if necessary.

**m.kalinin** 12:32
why `ParentHash` is nil every time? is it because of a bug of beacon node?

**protolambda** 12:33
it logged `INFO [04-29|08:56:36.015] Producing block                          parentHash=7d555b..bafbe4` so it's not the parenthash that's nil

**m.kalinin** 12:33
could `parent` be nil due to `ParentHash` being unknown to the catalyst node?

**m.kalinin** 12:33
right

**potuz** 12:33
`parent`  is nil, not the hash as far as I know

**potuz** 12:34
so the problem is both in `GetBlockByHash` and the lack of a check here in `AssembleBlock`

**potuz** 12:35
but I have a baby crying on arms and a bored 3 years old on my side, very hard to debug anything

**protolambda** 12:35
It's the call to `.Time()` that fails, on line 114, `if parent.Time() >= params.Timestamp {`

**protolambda** 12:35
So maybe the hash is wrong, and it can't find any block for the parent, and thus returns a nil block?

**m.kalinin** 12:35
right, this must be the case

**protolambda** 12:36
Or the hash is just too new, if the client didn't catch up with all blocks yet

**m.kalinin** 12:36
the problem is that the parent block is unknown

**protolambda** 12:37
I'll try and patch it

**m.kalinin** 12:38
do you want to introduce a meaningful error message in the response?

**potuz** 12:41
but in any case the prysm node should be returning the block in this case, so there must be a bug there as well

**protolambda** 12:41
https://gist.github.com/protolambda/9f50b00377e9876ff9a1da0aeee5f853
something like this should help

**lukaszrozmej** 12:44
In Nethermind we have: https://github.com/NethermindEth/nethermind/blob/master/src/Nethermind/Nethermind.Merge.Plugin/Handlers/AssembleBlockHandler.cs#L46-L51

**lukaszrozmej** 12:44
when we can't find parent

**m.kalinin** 12:44
In production, maybe. But for Rayonism we have no aim to have a special path for such exceptional cases

**potuz** 12:45
But I can' t get the validators to propose a single block

**m.kalinin** 12:45
Though, it's implementation dependent 🙂

**m.kalinin** 12:47
the problem is that you have inconsistency between prysm and catalyst databases. It might be the case that you use different eth1 genesis in catalyst and `genesis.ssz`. Have you re-generated `genesis.ssz` after changed your `eth1_config.json` file?

**potuz** 12:47
yep, and this started failing only today... perhaps is my own set of logging patches. Will clear everything out

**protolambda** 12:48
Also don't forget to re-init the geth chaindb with the config file

**protolambda** 12:48
If the genesis time changes with a testnet restart, it affects the timestamp field, and thus the block hash

**protolambda** 12:48
Opened a PR to geth: https://github.com/ethereum/go-ethereum/pull/22770

**m.kalinin** 12:50
right, and also prysm chaindata might need to be cleaned up

**arnetheduck** 12:52
Docs on how to run a Catalyst / Nimbus network here: https://github.com/status-im/nimbus-eth2/blob/quick-merge-v1/docs/rayonism_merge.md  - fun stuff 🙂 We'll keep evolving that doc throughout

**potuz** 12:55
nope, restarted with a fully clean prysm+catalyst, same crash

**djrtwo** 12:55
I'm doing a bunch of Altair review so only observing for now, but I wanted to pop in to say -- this is super exciting!! pumped everyone is putting so much into this

**arnetheduck** 12:55
if the testnets are supposed to be shortlived, maybe simply number them? `steklo-0` etc

**protolambda** 12:55
Everyone is crazy busy with new configs and patches, but don't forget: merge implementers call in 5 min!

**protolambda** 12:55
<@!449019668296892420> we already have 3 testnet names lined up, no worries

**terence0083** 12:56
Feel free to DM me about this. This usually happens when you forget to `export TESTNET_NAME="mynetwork"` on the window where you operate eth1 client

**potuz** 12:56
luckily those guys painted a lot back then

**arnetheduck** 12:56
guess they  didn't have to busy themselves with software bugs

**protolambda** 12:56
steklo, something with the cat painting (when we inevitably break the first testnet) and nocturne for the last testnet. All named after rayonist paintings. We can find more too

**potuz** 12:57
This may be cause I'm switching environments! thanks Terence will try this one

**protolambda** 12:57
Also, I recommend you stop and remove the docker containers of previous testruns, so they don't get mixed up

**protolambda** 12:58
```shell
docker stop catalyst0 nethermind0 teku0bn teku0vc lighthouse0bn lighthouse0vc bootnode0
docker container prune
sudo rm -rf testnets/$TESTNET_NAME
```
Something like this. (need sudo to remove testnet dir, since nethermind docker can't run as regular user, and writes files with 0 UID in its mounted node dir)

**potuz** 12:58
I'm not running docker, and are hardcoding the paths to the generator commands, but perhaps your python scripts use the environment variables

**protolambda** 12:59
python scripts only use the yaml files, no env vars

**potuz** 12:59
then there shouldn' t be any problems by not exporting

**protolambda** 12:59
I recommend you use the `run_multiclient_docker.sh` in that open PR though, saved me a lot of time with repeated testnet starts

**potuz** 13:04
found my error! indeed I wasn't regenerating correctly the eth1 chaindata :(, chainstart in 5 minutes should confirm this 😦

**protolambda** 13:06
Nice, hope that's the full extent of the bug then. P.S. With the scripted version you can reduce that to less than 1 min testnet restart iteration time 😉

**potuz** 13:17
nice! that was indeed my problem, I have it scripted here, just without docker cause since I never used it I feel like it' s another layer to debug that I wouldn't be comfortable with. The problem was in my script to relaunch that ended up mixing the previous eth1 chainsdata. looking good here on prysm+catalyst plus a bunch of mostly logging patches.

**potuz** 13:20
Spoke too soon, <@!363800010518822915> this time is prysm, submitting a transaction:

**potuz** 13:21
[attachment: message.txt]

**potuz** 13:21
chain stops right after sending a transaction and validators can't propose new blocks

**terence0083** 13:22
This is a legit bug, thanks! We'll look today

**potuz** 13:24
It' s here
```
    }
    chunks[len(chunks)-1] = lastChunk
    return chunks, nil
}
```

**potuz** 13:25
in packChunks

**potuz** 13:25
when `len(chunks) = 0`

**protolambda** 13:26
A second instance of the `len(chunks)-1` a few lines up too. Just needs a 0 chunks case

**protolambda** 13:37
https://github.com/protolambda/steklo
<@!361447803194441738>

**m.kalinin** 13:50
Tomorrow's office hours call is gonna be 3hrs before genesis. I think it will be good coordination point as well

**potuz** 14:12
it's not just this, returning the chunks when we get no bytes there fixes the crash but still the chain stops on a transaction since validators can't execute state transitions, I'll DM you <@!363800010518822915>

**protolambda** 15:27
Bootnode is up and running! Added a bootnodes.txt file to the steklo repo. I'm going to try test besu + nimbus + prysm (is patching another ssz bug) in local multiclient setup now, then continue with ansible devops to spin up nodes for the net.

Everyone has their mnemonics, let me know if there are any issues with devops or running nodes.

**zahary.** 15:41
I took the liberty to copy the Steklo files to the eth2-testnets repo (our code is still a bit picky about the format of the network metadata files):
https://github.com/eth2-clients/eth2-testnets/pull/45/files

**protolambda** 15:43
<@!553610810652622860> looks good, although the deposit contract deploy block should technically be 0. If it's including logs at that first block (after genesis) it should be fine for log fetching though. (no logs in genesis block)

**zahary.** 15:48
My reasoning was the same (the number is intended for log fetching). I'll be happy to change it though

**potuz** 17:58
<@!203220829473996800> I have a couple of questions about Stelko, 1)am I correct in assuming that we all will have access to the three premined eth1 accounts? if so I suppose there's a gentlemen accord on not draining that. 2) will the testnet last 64 epochs?  3) will there be some eth1 bootnodes? the thing is that if the answer to 2 and 3 is yes, then I don't need a key and can just submit a deposit with my own catalyst. I suppose the answer to 2 is no, but it's not clear from the discussion above about 3), having a peered catalyst may be useful to people not running validators but still running beacon nodes and wanting to test

**protolambda** 18:04
<@!755590043632140352> 
1) I've the mnemonic of those accounts + backup. If people send their address I'll act as faucet and try to send some testnet eth via a transaction (if those work!). Maybe we get the faucet itself running, but the testnet itself is a bit short for full infrastructure.
2) The intention is "a day", enough debugging time for clients to try it. Over the weekend I don't expect anyone to run nodes. I'll just keep mine running till the testnet falls over decisively, or if we have new plans. We'll organize some longer testnet once we're through initial testing (and inevitable bugs).
3) Maybe. If someone likes to host a discv4 bootnodes, then add it to the repo. I'll add the addresses of my network-enabled eth1 nodes once they are up. Transaction-propagation is not the main thing to test yet.
4) Yep, deposit transactions would be nice (any transactions and contract deployments are worth testing really)

**protolambda** 18:12
In other news, there was some confusion about the genesis block root. The HTR of the header in genesis with zeroed state root was in the testnet readme at first, I now added the one for the block with good state root.

**terence0083** 18:17
Thanks Proto. Update from us
- We fixed the state root issue pointed out by <@!755590043632140352> in the last commit
- We also embedded proto's bootnode in the last commit. This was not a must, you can pass bootnode via cli too
- We confirmed that genesis block and state root match with the spec config
- I'm going to start a local node and see if I can get peers

**potuz** 18:21
I'm running currently without peers

**potuz** 18:21
in case you're running <@!363800010518822915>

**potuz** 18:23
I'll try locally with Teku

**terence0083** 18:23
Afk for the next 30 mins, ill start my node as soon as i get back

**protolambda** 18:25
Someone with an ip ending with `.86.99` has restarted their node over 10 times, seeing many different ids from there. And got some logs of someone advertising `127.0.0.1:9000` and `127.0.1.1`, that won't work. I should fork the geth discv5 implementation some time for some more debugging info...

**protolambda** 18:26
Planning to start my nodes later tonight, the setup with the bootnode worked in local multi-beacon testnet, so I think it's just a matter of getting more machines running for people to peer.

**protolambda** 18:28
Ok, enabled trace logs in the bootnode, and see peers chatting records and playing ping-pong 😅

**m.kalinin** 18:49
I have  teku+besu, teku+nethermind, teku+catalyst up and running now.

**lukaszrozmej** 19:53
If anyone needs a simple tutorial on running the merge: https://www.youtube.com/watch?v=UFcjPmBb0fs , this might be more helpful next week when more less technical people want to join.

**lukaszrozmej** 19:54
We can we already run tomorrows testnet, with keys ect and it will start producing blocks tomorrow 12 UTC?

**potuz** 20:05
I'm on prysm+catalyst but can't find peers using proto's bootnode

**protolambda** 20:16
<@!755590043632140352> is your discovery UDP port-forwarded?

**potuz** 20:29
no, but that shouldn' t be an issue to ping the nodes, I am completely blocked in mainnet on the same subnetwork

**potuz** 20:29
is `3.67.41.12:9000` active? I see my node actively trying to reach this node

**potuz** 20:33
that's your bootnode so I suppose you are reachable

**protolambda** 20:35
will DM so I can ask about IPs etc., don't want to doxx anyone here

**protolambda** 20:41
PSA: lots of people seem to have peering issues, while the discv5 is working. I suspect it's the eth2 client waiting for the eth1 block to show up, which is 0 seconds before eth2 genesis, so it won't peer until the chain actually starts. This is due to the deposit-legacy of mainnet, where it would first fetch all eth1 data, and only then start the network stack, wait the delay out, and start the chain. If you're an eth2 client dev, please review the activation trigger of your network stack.

**protolambda** 20:41
<@!363800010518822915> <@!361447803194441738> <@!425572898787426305> <@!553610810652622860>

**protolambda** 20:44
Previous local testnets would put a delay between the two genesis timestamp values, but since that worked, and we got some confirmation of 0 working, that the Steklo config was also set to 0 like that. That might have been due to shorter time before genesis (like 1 min away from genesis) of the test setup. If we can peer nodes already, before we get close to genesis, that would be nice.

**terence0083** 20:47
<@!203220829473996800> curious how do you get pre genesis fork digest?
```
genesis_fork_digest: 0x79f80e5d
pre_genesis_fork_digest: 0xbe18b010
```

Dont we have the genesis validator root already?


Anyway, Prysm is currently using `0x79f80e5d`, i wonder if that's the reason potuz and i cant peer through your bootnode

**potuz** 20:47
and I don' t think it's the ordering, p2p is one of the first activations on prysm

**protolambda** 20:48
pre_genesis_fork_digest is the fork digest computed by combining the fork version with a zeroed validators root, instead of the real root. It's just there for completeness. Bootnodes in mainnet used to have it that way.

**protolambda** 20:49
the bootnode itself is a discovery node. It's not a beacon node. You can get ENRs from it (and we verified via bootnode trace logs those were being queried), but you have to connect to those ENRs. It may be worth debug-logging what it's fetching from the bootnode.

**protolambda** 20:52
Also, if you run a node, try:
1. get your ENR via the api ( `/eth/v1/node/identity` )
2. put your ENR in https://enr-viewer.com/ and check if the values look right. Correct port and IP etc.

**potuz** 20:52
yeah I suspected something about this... will try advertising explicitly a different IP

**suburbandad_** 21:04
we are trying to get lighthouse setup with besu for steklo, but when we try to start via docker we are getting a steklo CONFIG_NAME error:

**0xraino** 21:04
```
rayonism: Pulling from sigp/lighthouse
Digest: sha256:3afecb79260b2af6401fc8b41a28c7ba9c2df0fdf968a6d4476aab2c9ccfc903
Status: Image is up to date for sigp/lighthouse:rayonism
docker.io/sigp/lighthouse:rayonism
Unknown CONFIG_NAME: steklo
```

**protolambda** 21:04
Change it to "mainnet" and it will work

**suburbandad_** 21:04
😂  ok

**suburbandad_** 21:04
that seemed risky 🙂

**protolambda** 21:04
lighthouse is picky about this unnecessarily. <@!361447803194441738> told you 😉

**protolambda** 21:06
in eth2 we popularized "minimal" and "mainnet" configs, and some clients don't like to drift away for some of the variables, and instead compile them in (better typing or optimizations). It kind of makes sense, since a lot of the eth2 config doesn't really change much at all. "mainnet" is more like a "style" than an exact indication. We are looking to fix this config situation by splitting configurables from preset-bundles, but that may take a while.

**suburbandad_** 21:09
👍   makes sense.  Do we have prysm docs yet?  the readme still has a WIP

**suburbandad_** 21:10
our goal is to split our keys across 4 configs: teku:besu, lighthouse:besu, prysm:besu, nimbus:besu

**terence0083** 21:12
<@!311971895828283393> is working on that, it'll be ready by end of the day!

**protolambda** 21:13
I've just added prysm to my local setup, and trying to add nimbus now (config is complex there for local setup)

**dkdkdkdkdkdk** 21:27
I assume there's no need to run generate_eth1_conf.py and generate_eth2_conf.py for steklo?

**dkdkdkdkdkdk** 21:31
they don't even work because mergenet.yaml doesn't exist...

**protolambda** 21:33
right, the outputs are already provided in the steklo repo, load those, and you're set.

**suburbandad_** 21:41
would you share your nimbus config/setup when you get it sorted out?  Looks like the nimbus instructions are specific to a localnet

**paulhauner** 21:44
It not unnecessary, it’s how we determine which set of compile time constants to use.

**paulhauner** 21:44
We have to duck type it otherwise

**protolambda** 21:44
you said it could be anything the other day

**paulhauner** 21:44
It can be anything if you tell us what it is and we add it to the code

**protolambda** 21:44
And that the values would be validated to fit in either preset

**protolambda** 21:45
ah ok, makes sense

**protolambda** 21:45
we should move to a better config format, with bundled presets, so the config can just say mainnet or minimal flavor, and isolate what's really configurable.

**protolambda** 21:46
<@!524738020033691659> can I change the `--miner-coinbase=` in besu, will it affect the produced blocks?

**protolambda** 21:52
<@!524738020033691659> see https://github.com/protolambda/mergenet-tutorial/pull/15 for prysm, besu and nimbus support. I tried configure nimbus, but couldn't test it yet, and doubt nimbus will work, so I disabled it for now. The local custom testnet configuration of nimbus is a little trickier than others.

**0xraino** 21:52
Go ahead, shouldn't change anything

**suburbandad_** 21:53
it is actually optional if rayonism is enabled

**suburbandad_** 21:56
I am using eth2deposit-cli to generate validator keys, and specified mainnet.  Should this work?

**protolambda** 21:57
it should, but it's not optimal

**protolambda** 21:58
since then you need to import them into a client

**suburbandad_** 21:58
have a better option?

**protolambda** 21:58
and that may take a while, if the client doesn't consume that format for mass deposits option

**protolambda** 21:58
https://github.com/protolambda/eth2-val-tools
I use my own tooling for this; the `eth2-val-tools keystores ......` command

**protolambda** 21:59
It boils down to: `eth2-val-tools keystores --out-loc "[output dir here]" --prysm-pass="foobar" --source-min=0 --source-max=2048 --source-mnemonic="[mnemonic here]"`

**protolambda** 22:00
in the output dir, you'll find the directory / wallet formats of all eth2 clients. Use `keys` or `secrets` when there's not one that's client specific

**protolambda** 22:00
<@!340345049063882753> can you help Besu with this please?

**suburbandad_** 22:01
It should be similar to what mergenet-tutorial is doing right?

**protolambda** 22:01
pretty much the same, but with more keys, so it will take a bit longer to generate

**dkdkdkdkdkdk** 22:05
took a few minutes for me

**ajsutton** 22:18
Yep, will follow up with Gary directly.

**potuz** 22:31
<@!203220829473996800> do you have a reachable prysm bootnode by any chance? I am getting a different error when I try to reach Terence, but I think it's because he' s simply dropping packets. Want to rule out if it's on prysm's side, on Teku's side or some misconfiguration here

**protolambda** 22:32
Nope, sorry. I'm setting up ansible-deployment of 12 different client combinations at the same time, it's super tricky, didn't get to deployment yet.

**dkdkdkdkdkdk** 22:35
should lighthouse output something when it finds peers?

**protolambda** 22:36
maybe try the API endpoint. So far I had lighthouse connect upon genesis only in test setup

**protolambda** 22:37
`/eth/v1/node/peers`

**protolambda** 22:38
Lighthouse also has `/lighthouse/peers` with more data I think, if that helps

**schone_wizard** 23:09
im sorry for not keeping up, but what is currently available for trying/testing that's distributed and connects to others?


### 2021-04-30

**paulhauner** 01:26
Here's the Lighthouse block/state root for Steklo:

```
head_block: 0x86c3…b934, head_state: 0x7ddc…003b
```

Keen to hear if other Eth2 clients agree with this, we haven't properly tested these roots before (although I'm told that Teku/Lighthouse have agreed in the past).

**protolambda** 01:28
prysm confirmed with the test data in the steklo repo that their genesis block and state root were correct

**protolambda** 01:28
<@!361447803194441738> https://github.com/protolambda/steklo for full data

**raulj** 01:28
prysm beacon nodes running in kubernetes with `{"genesisStateRoot":"7ddc09fece5a320cd0d09a6bd20a1140c4c2afd7298421ddeecf91f383db003b","genesisTime":"2021-04-30 12:00:00 +0000 UTC","genesisValidators":"18432","message":"10h33m51s until chain genesis","prefix":"slotutil","severity":"INFO"}`

**protolambda** 01:28
readme contains a dump of all consensus starting data you could want

**raulj** 01:28
looks ok? 🙂

**protolambda** 01:29
lighthouse matches too, yay

**potuz** 01:29
Yeah

**protolambda** 01:29
the peering issue is the one remaining thing. I've hope it just all peers at genesis time

**potuz** 01:29
Are your nodes connected <@311971895828283393> ?

**raulj** 01:29
{"activePeers":0,"inbound":0,"message":"Peer summary","outbound":0,"prefix":"p2p","severity":"INFO"}

**raulj** 01:30
our nodes wont be able to accept inbound btw

**raulj** 01:30
but we dont have any peers

**protolambda** 01:30
if they don't peer at genesis, we can do another testnet start an hour later, with delay between eth1 and eth2 timestamps (if that helps). Or we all sort out our network stack starting logic in eth2

**potuz** 01:30
Yeah I don't see how is it that this is going to resolve by itself tomorrow

**potuz** 01:31
That will be perfect, I teach until 13:30 UTC 😂

**raulj** 01:31
ive been neck deep into setting some stuff up, need to read up on the convo regarding discovery in the prysm discord

**protolambda** 01:31
the problem is that the network stack isn't starting until the first eth1 block is in, I think. And that block is at genesis time

**protolambda** 01:32
that's my impression at least, can't think of a better reason it's down, but discovery is up

**potuz** 01:32
That's the thing my Discovery handshakes are failing with your bootnode

**paulhauner** 01:33
Lighthouse will start it's networking stack because we have a genesis.ssz, it doesn't know anything about eth1 blocks. I'm starting a node now but not yet seeing peers. Will look into it

**ajsutton** 01:34
Teku also doesn't care about eth1 blocks for network startup - just whether it has a genesis or not.

**potuz** 01:35
<@361447803194441738>, <@340345049063882753> can you pass me an enr that I can use to try to dial your nodes directly?

**protolambda** 01:35
can anyone confirm the records retrieved from the bootnode can be decoded correctly?

**paulhauner** 01:36
```
Apr 30 11:34:31.529 DEBG Adding node to routing table            tcp: None, udp: Some(9000), ip: Some(3.67.41.12), peer_id: 16Uiu2HAkvQErSqF3ufXap1q9XCQqA2i2w7VAvVzvw2q87Uqvd9Ki, node_id: 0xc313..ac10, service: libp2p
```

**protolambda** 01:36
I see logs in bootnode of ENRs being sent, and confirmed ips of various nodes around here, so I think it's not the bootnode

**paulhauner** 01:36
I don't have anything on public infrastructure yet, sorry

**protolambda** 01:37
`3.67.41.12` <@!361447803194441738> that's the bootnode itself. Any other nodes you can get from it?

**potuz** 01:37
I see a failed handshake and don't get any enr from the bootnode after that

**potuz** 01:37
Running with trace logs

**protolambda** 01:38
Might be the bootnode that's borked then, a few weeks ago I had an issue with other bootnodes, ran it by felix (discv5 geth author), but we couldn't find what was wrong, and it seemed to function. Would be nice if anyone can confirm if they have any other record from the bootnode, or if that doesn't work

**protolambda** 01:43
I'm going to try downgrade the docker image to one that is known to work

**paulhauner** 01:45
we're not getting any peers from it

**protolambda** 01:45
great, then there's a bug in discv5 in geth :/

**raulj** 01:45
recent?

**paulhauner** 01:46
i'm in the process of getting our nodes up now, i'll add them to the boot nodes list

**protolambda** 01:47
recent-ish, I updated the bootnode a few weeks ago, don't remember exactly. There was no reason to update, just wanted the latest geth version to be in there. It broke some monitoring, threw some logs, but Felix and I couldn't find the issue, and it seemed fine (it logs nice messages about nodes being exchanged and ping pong etc.)

**protolambda** 01:47
Probably some crypto / go version issue again, discv5 in geth had obscure bugs like that ~5 months ago as well

**potuz** 01:50
I checked the repo doesn't have any changes since 7 months ago except for a pr from Nishant a week ago. That PR does not seem to change anything here

**schone_wizard** 01:52
is there a place i can find what to run in order to join your guys' devnet ?

**schone_wizard** 01:52
i see the docs about running it yourself locally, but nothing about joining a devnet

**potuz** 01:53
https://github.com/protolambda/steklo

**protolambda** 01:53
it's a devnet, you'll have to fight some configuration and read the tutorial to get started running it. We'll try make it more accessible once we can run it ourselves successfully

**schone_wizard** 01:54
do you currently need help with it? I can set up a server gladly and run whatever will help

**paulhauner** 01:55
I've added a `lighthouse --network steklo` built-in config, that should make things slightly easier. I just haven't updated the docker image yet, will do after I test it properly.

**schone_wizard** 01:56
which branch of lighthouse is all of this on? I can compile - dont necesserily need the docker image

**paulhauner** 01:56
You'll still need to run a special Rayonism eth1 client though

**schone_wizard** 01:56
that's that catalyst i assume?

**paulhauner** 01:56
https://github.com/sigp/lighthouse/pull/2317

**paulhauner** 01:57
There's also Nethermind and Besu

**paulhauner** 01:57
I think we're all focusing on getting our infra up at the moment, so the UX might be a little bumpy.

**schone_wizard** 01:58
ill try to get it up on my end

**schone_wizard** 01:58
thank you!

**schone_wizard** 02:00
is there a branch you pointed to that commit <@!361447803194441738> or just use the latest commit hash on that PR?

**paulhauner** 02:01
That PR points to the `rayonism` branch. You can just build it now and use the `--network steklo` flag. I'll aim to keep the head of that branch compiling and sensible, but there's no guarantee at this point sorry.

I will be keeping the `sigp/lighthouse:rayonism` Docker image working though, it's the safest bet. It doesn't yet have the `--network steklo` flag, though. It will soon.

**schone_wizard** 02:02
no worries, i can just compile from rayonism branch and ofc no guarantees are required or expected at this point

**schone_wizard** 02:02
🙂

**protolambda** 02:02
PSA: we're substituting the bootnode for some other type of bootnode. Same ip, port and key, so the ENR will stay the same, and no re-configuration. Hope that resolves the discv5 and peering issues. We're going to investigate the discv5 problem of the current bootnode later. Thank <@!498009160982724610> for helping here.

**schone_wizard** 02:02
is there an executable for Catalyst or do I need to build that as well?

**potuz** 02:03
Are you doing this right now? I May get out of bed and try

**potuz** 02:03
To peer

**paulhauner** 02:04
I'm not yet sure how to run the Eth1 nodes 😅  I'm deploying our servers atm, I'll get to that in a couple of hours probably.

**potuz** 02:04
There are instructions in the tutorial

**protolambda** 02:04
<@755590043632140352> Age is working on it now, may take a while, no promises yet.

**schone_wizard** 02:04
which tutorial?

**potuz** 02:04
You saw for local builds

**paulhauner** 02:04
https://github.com/protolambda/mergenet-tutorial

**schone_wizard** 02:05
thank you <@!361447803194441738>

**schone_wizard** 02:13
<@!361447803194441738> can you run at the moment the lighthouse client without an eth1 merge client ?

**schone_wizard** 02:13
or does someone have a public one set up ?

**schone_wizard** 02:16
are we just testing peering for now? i assume 'genesis' hasn't happened yet?

**potuz** 02:16
12 UTC tomorrow

**schone_wizard** 02:22
got ya

**schone_wizard** 02:23
so right now we're just testing peering?

**potuz** 02:24
Testing locally different combinations

**potuz** 02:24
As well

**schone_wizard** 02:24
ah i see...

**schone_wizard** 02:24
do you guys manage to peer? cause i'm pegged at 0, do I need to specify bootnode ENRs manually?

**potuz** 02:28
I'm waiting for proto's update, which will probably be in the morning for me. I don't think anyone is peering successfully yet

**paulhauner** 02:30
<@489217181104734219> there are issues with the bootnode atm. I’ll push a release and let you know once there’s a new bootnode up.

**paulhauner** 02:30
You need an eth1 client for this devnet, not like mainnet.

**schone_wizard** 02:30
okay, and if you need me to run a bootnode, i'd be happy to as well

**schone_wizard** 02:30
okay ill work on getting that eth1 client

**schone_wizard** 02:30
thank you for explaining and responding

**schone_wizard** 02:31
<@!361447803194441738> what am I looking for locally to confirm that we are where we need to be with this latest commit?

**schone_wizard** 02:31
(after i get that eth1 client)

**paulhauner** 02:33
At this stage, if you’re got peers and you’re connected to the Eth1 node then you’re good. We *might* see some errors about the Eth1 node being “far behind” or not synced before genesis. They’re nothing to worry about, just a lack of polish on this devnet.

**schone_wizard** 02:33
<@!755590043632140352> were you successful in building catalyst?

**schone_wizard** 02:33
are you able to get peers at all? i for some reason get 0... or is it because i haven't specified a working eth1 client ?

**paulhauner** 02:34
You should expect 0 peers until the boot node is fixed.

**schone_wizard** 02:34
got ya, okay, i'll keep my eyes on this channel for that

**potuz** 02:34
yes, no problems. I'd suggest you try running locally first, try transactions, and the such, there're a few errors that are still popping up on clients even running locally

**schone_wizard** 02:35
so maybe you can help me... rust i know how to compile, go is a bit trickier for me

**schone_wizard** 02:35
i run ``go get`` first before trying to build and i still get ``cannot find package "github.com/VictoriaMetrics/fastcache"`` when trying to build

**paulhauner** 02:36
Perhaps using a docker image is the simpler path at the moment <@489217181104734219>.

**potuz** 02:37
These from the tutorial work fine on a standard Arch 
```
git clone https://github.com/ethereum/go-ethereum.git clients/catalyst
cd clients/catalyst
go build -o ./build/bin/catalyst ./cmd/geth
cd ../..
```

**protolambda** 02:37
<@!489217181104734219> prysm uses a Bazel build system, but that's even more complex. If you want to build with go, I think you need `go get ./...` to fetch everything. Maybe ask <@!476250636548308992> what works best for Prysm merge build

**schone_wizard** 02:37
<@!361447803194441738> you're probably right... but easy is for the weak 😉

**protolambda** 02:38
Oh, if you're building geth, it's easy. Instructions in tutorial should work

**schone_wizard** 02:38
without anything else? also is it really ``ethereum/go-ethereum``, not ``gballet/go-ethereum`` ??

**raulj** 02:39
the changes required are already merged into ethereum/go-ethereum

**schone_wizard** 02:39
and just so i dont make an entire fool out myself and realize im 100000 versions backwards... which go version are you guys using ?

**raulj** 02:39
1.16

**protolambda** 02:39
yea, merge work in geth is on the master branch, but it's hidden behind the `--catalyst` flag when running

**schone_wizard** 02:39
ofc... at least i'm only 2 versions backwards lol

**schone_wizard** 02:39
and not 2000

**schone_wizard** 02:39
let me get go 1.16...

**schone_wizard** 02:40
thank you very much!

**schone_wizard** 02:40
ill go get this all done now

**potuz** 02:43
I see the bootnode restarting from time to time, and now the behaviour is different, at least there are several handshakes

**potuz** 02:43
they all fail, but it´s more than 1 :), I am not sure if counting multiple failures is better than one 🙂

**potuz** 02:45
The error also changed, from err="nil" to ¨RPC timeout"

**protolambda** 02:48
the bootnode is substituted, thanks to <@!498009160982724610> !

**potuz** 02:51
still crapping here on the handshake 😦

**potuz** 02:51
```
TRACE[04-29|23:51:00.199] << WHOAREYOU/v5                          id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:00.203] >> FINDNODE/v5                           id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:00.904] FINDNODE failed                          id=c31396466fd7b2e3 failcount=1 dropped=false err="RPC timeout"
TRACE[04-29|23:51:00.905] >> FINDNODE/v5                           id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:01.115] << WHOAREYOU/v5                          id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:01.119] >> FINDNODE/v5                           id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:01.820] FINDNODE failed                          id=c31396466fd7b2e3 failcount=1 dropped=false err="RPC timeout"
TRACE[04-29|23:51:01.820] >> FINDNODE/v5                           id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:02.030] << WHOAREYOU/v5                          id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:02.034] >> FINDNODE/v5                           id=c31396466fd7b2e3 addr=3.67.41.12:9000
TRACE[04-29|23:51:02.735] FINDNODE failed                          id=c31396466fd7b2e3 failcount=2 dropped=false err="RPC timeout"
```

**nishant0** 02:51
Hmm

**potuz** 02:52
5 times and then it stops trying

**nishant0** 02:52
It isnt returning anything

**potuz** 02:52
behaviour is different, before it would not go through this more than one

**potuz** 02:52
not a single peer

**nishant0** 02:53
Prysm updated to the latest version of geth

**potuz** 02:53
<@!361447803194441738> could you try with Lighthouse to see if you get peers from the bootnode?

**nishant0** 02:53
So it might be that

**nishant0** 02:53
We can try rolling it back

**potuz** 02:53
I can try downgrading geth but the discovery in geth has not changed at all

**nishant0** 02:54
It might be something else in geth

**schone_wizard** 02:54
whats the ENR for the bootnode?

**nishant0** 02:54
Hard to say

**potuz** 02:54
enr:-Ku4QFrzIH_DETC3gh3Dhl_rMzNOdlUH427ef3lbtArKVvbaX_YVs6_zEB0Z5Q72a6ZKlgvXJjS-yt20UXhftrFS2EoCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhANDKQyJc2VjcDI1NmsxoQIOfbH-pbhkBiSvD0wJxyjm8vA4DROacA7uT4Nfdc5QDYN1ZHCCIyg

**protolambda** 02:54
the underscores get malformatted on discord

**protolambda** 02:55
https://github.com/protolambda/steklo/blob/master/bootnodes.txt

**potuz** 02:55
```
enr:-Ku4QFrzIH_DETC3gh3Dhl_rMzNOdlUH427ef3lbtArKVvbaX_YVs6_zEB0Z5Q72a6ZKlgvXJjS-yt20UXhftrFS2EoCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhANDKQyJc2VjcDI1NmsxoQIOfbH-pbhkBiSvD0wJxyjm8vA4DROacA7uT4Nfdc5QDYN1ZHCCIyg
```

**schone_wizard** 02:56
with lighthouse@v1.3.0-5d4aa4d i am not getting any peers with that boot node

**potuz** 02:58
before blaming prysm and downgrading geth I´d like to see if anyone is getting any ENR as return from that bootnode

**schone_wizard** 02:59
<@!203220829473996800> which python version is assumed for the mergenet tutorial repo?

**protolambda** 02:59
python3.8+

**schone_wizard** 02:59
okay thanks

**paulhauner** 03:02
I’m at lunch but I’ll check as soon as I get home

**nishant0** 03:11
Ok looking into this now

**paulhauner** 03:15
Has the ENR changed?

**paulhauner** 03:15
I'm getting timeouts now

**nishant0** 03:16
I think potuz was getting replies from the bootnode before disconnecting. Although not sure if it is still up

**paulhauner** 03:20
Age turned it off, he needs some peers with good ENRs. I'm making those now, will let you know when its up again.

**paulhauner** 03:20
Oh its up again I'm told

**schone_wizard** 03:22
for what its worth i got 1 peer

**paulhauner** 03:22
same here

**nishant0** 03:22
<@!755590043632140352> if you are still there can you give it a shot

**nishant0** 03:22
i am still getting setup on my end

**paulhauner** 03:23
I have `ENR: NodeId: 0x6d33..10df, Socket: Some(99.95.210.228:9001)`

**schone_wizard** 03:23
is there a shortcut to having to setup python for catalyst's mergenet config files? <@!203220829473996800>

**schone_wizard** 03:23
that would be...

**schone_wizard** 03:23
me

**schone_wizard** 03:24
so i guess we're peered <@!361447803194441738>

**paulhauner** 03:28
yay

**nishant0** 03:28
ok building now, should know in 5 mins if it works for me

**schone_wizard** 03:29
does someone have a shortcut to building the mergenet config files required for catalyst ?

**schone_wizard** 03:30
setting up python is proving to be a pain :/ for me

**raulj** 03:30
I built something in go for that <@!489217181104734219>

**raulj** 03:30
if you wanna give it a shot

**schone_wizard** 03:30
sure! how do I go about that?

**raulj** 03:30
one sec, trying it out to ensure i give you good instructions

**schone_wizard** 03:30
thanks

**nishant0** 03:31
doesnt work 😦

**nishant0** 03:31
the bootnode keeps on sending me whoareyou packets

**nishant0** 03:31
i will try rolling back our geth dependency to pre-berlin

**raulj** 03:32
sorry <@!489217181104734219> i have to a bit more work to get it to work ok

**schone_wizard** 03:32
no worries at all

**raulj** 03:32
and currently trying to work on infra for the testnet :/

**raulj** 03:32
will try to get something improved by the weekend

**raulj** 03:33
basically it's a single script in prysm that sets up everything

**raulj** 03:33
with only go

**schone_wizard** 03:34
maybe i can just use this repo https://github.com/protolambda/steklo.git

**schone_wizard** 03:34
for the files needed for catalyst

**schone_wizard** 03:34
?

**raulj** 03:34
yes

**nishant0** 03:35
ah this is tricky, we need post-berlin changes for catalyst to work ( i will separate out our catalyst changes to only test on peering)

**raulj** 03:36
in bazel-go-ethereum?

**nishant0** 03:36
yeap

**paulhauner** 03:36
I *think* they're all here: https://github.com/protolambda/steklo

**paulhauner** 03:38
There are now 4x Lighthouse nodes up, it seems my local node has peered with them (I have 5 peers total now). I'll get their ENR and add them to the steklo repo.

**schone_wizard** 03:39
you're right

**schone_wizard** 03:39
same here, 5 peers!

**schone_wizard** 03:40
when running catalyst for steklo, should i run it without the ``--nodiscover`` as the tutorial shows?

**agemanning** 03:44
Yeah bootnode seems to be working. Whoever owns the 34.121.185.194 IP, with port 1200 you have your ENRs set up wrong. The ENRs think their public ip is 10.36.6.35 and the bootnode is rejecting them

**paulhauner** 03:46
Not an expert, but I would omit that flag as per the tutorial.

**paulhauner** 03:47
Sorry, I mean do whatever the tutorial says

**nishant0** 03:47
ok I am peered with everyone

**schone_wizard** 03:47
oh... so we dont need our eth1 nodes to peer up for this devnet?

**protolambda** 03:47
the tutorial disabled a bunch of p2p and discover options, since orginally it was just a local beacon + eth1 setup guide. Obviously, remove those if you want peers

**nishant0** 03:47
it seems like its a requirement to set your host ip

**paulhauner** 03:47
I thought we weren't planning on doing p2p for eth1 nodes?

**protolambda** 03:48
I'm about to deploy 9 setups + maybe 3 nimbus setups later. Running all 12 combinations is hell though, quite complex

**schone_wizard** 03:48
<@!203220829473996800> do you need help? devops is kinda my thing tho i admit i haven't messed much with ansible

**protolambda** 03:49
<@!361447803194441738> you're right, although some among us want to mess with transaction propagation, while block and state sync is disabled. It's optional. I'm happy if the testnetwork just works + we submit some transactions via RPC

**schone_wizard** 03:49
<@!203220829473996800> what is one supposed to see when catalyst is running correctly with the steklo config?

**protolambda** 03:49
No thanks, Guess who set up all available clients on all eth2 testnets for the past year, I'll  manage 😛

**schone_wizard** 03:50
i got it running, just not sure if i'm 'good to go'

**schone_wizard** 03:50
for the devnet

**schone_wizard** 03:50
lol may the force be with you

**paulhauner** 03:50
<@203220829473996800> right now:
[attachment: iu.png]

**protolambda** 03:51
<@!489217181104734219>  maybe you can find some eth1 genesis block hash in the logs, or fetch from the RPC, then verify it against the data in the steklo readme

**protolambda** 03:51
Or maybe network id 701

**protolambda** 03:52
<@!361447803194441738> haha, very true. Was thinking this would be a small 3-client testnet with some occasional dev teams connecting in. Now we're doing an even split 7-client genesis. Ambitious but fun. It will break one way or the other though

**schone_wizard** 03:52
``INFO [04-29|23:47:47.094] Initialised chain configuration          config="{ChainID: 701 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, YOLO v3: <nil>, Engine: unknown}"``

**schone_wizard** 03:52
success? <@!203220829473996800>

**protolambda** 03:53
<@!489217181104734219> yes 👏

**schone_wizard** 03:55
<@!361447803194441738> i see this on mainnet lighthouse as well and was wondering

**schone_wizard** 03:55
``msg: sync can take longer when using remote eth1 nodes, service: slot_notifier``

**schone_wizard** 03:55
what distinguishes 'remote' from 'local'... at the moment i'm giving this rayonism client the following flags ``--eth1 --eth1-endpoints http://localhost:8545``... wouldn't that be considered local?

**ajsutton** 03:57
I have a teku node up locally and it's not finding any peers still.  Seems to only be finding one other node that's responding at the discovery layer. Not really sure what's happening there.  Does anyone have a enr or multiaddr of an accessible node I can use to check if it's just discovery or if we're rejecting peers for some reason?

**nishant0** 03:58
For us we needed to manually set our host ip

**nishant0** 03:58
not sure why that is the case, but it works for prysm now

**ajsutton** 03:59
I did try that - not sure my ports are actually forwarded to this machine though.

**agemanning** 03:59
Is this you? 117.20.70.178 ?

**ajsutton** 03:59
Yep

**agemanning** 03:59
You've set your ENR port to 9000 but are connecting to us on port 3880

**ajsutton** 04:00
Teku is listening on port 9000 though.  I'm guessing NAT is doing something interesting...

**schone_wizard** 04:00
<@!203220829473996800> does what steklo means in russian have anything to do with your expectations?

**schone_wizard** 04:00
is that how you came up with that name

**protolambda** 04:00
outgoing udp port doesn't have to match technically right? What matters is the port in the ENR

**agemanning** 04:01
Yeah, but if can't connect back to whats listed on the ENR we dont store the record or do pings etc

**protolambda** 04:01
<@!489217181104734219> yea, it's named after a painting in Rayonism style, called "Glass". This first short devnet is indeed the most fragile of them all.

**ajsutton** 04:01
Ok, fixed it and setup port forwarding.  It should start appearing on port 9001.  Not seeing any change here though.

**schone_wizard** 04:02
ah i didn't realize that painting actually is called glass, that's cool!

**agemanning** 04:02
Lol, you're now using 3881 to connect to us and your ENR is 9001 :p

**protolambda** 04:02
<@!489217181104734219> https://www.guggenheim.org/artwork/2408

**ajsutton** 04:02
hmm,oh the port forward didn't work...

**agemanning** 04:03
a temp fix would be to set the ENR to 3881...

**ajsutton** 04:03
I'm surprised its being so consistent about using that port.

**ajsutton** 04:03
Is it coming from 9001 now or still 3881?

**agemanning** 04:03
still 3881

**agemanning** 04:04
now 3882

**ajsutton** 04:04
grr, I just set it to 3881.

**agemanning** 04:04
ahah yeah i saw that.. ahaha

**agemanning** 04:04
funky router

**agemanning** 04:04
there you go

**schone_wizard** 04:04
<@!340345049063882753> which router is it? maybe i can help

**ajsutton** 04:05
Hey that works.  It's an EdgeMax - not sure why it's being silly.

**ajsutton** 04:05
And I have peers.

**schone_wizard** 04:05
hit me up on PM, i have a bunch of EdgeMax routers

**ajsutton** 04:06
So teku works fine if you can convince the bootnode that your firewall is in control of ports not you. 🙂

**ajsutton** 04:06
It's fine - our real nodes are on AWS, just that the teku/besu folk actually working on this stuff are all asleep so figured I'd check teku compatibility.

**ajsutton** 04:06
But thank you.

**agemanning** 04:06
Nice. So next person is: 34.122.65.200 - If this is you, you've set the wrong IP in your ENR

**schone_wizard** 04:07
i need some sleep here, <@!498009160982724610> is ``99.95.210.228`` showing alright?

**nishant0** 04:08
yeap we are working on it

**agemanning** 04:08
I don't recall seeing that IP. There's a few people hitting this. I assume its good if you have peers

**schone_wizard** 04:08
yeah i got like 7 peers

**agemanning** 04:08
I have to head our for a bit.. will back soon to help out tho

**schone_wizard** 04:09
you guys have a good rest of the day, hopefully we can defy the glass breaking tomorrow :p

**raulj** 04:14
I've mispelled Steklo as Stelko countless times today 😆

**raulj** 04:14
spent ages trying to figure out why a config container was not working

**schone_wizard** 04:15
does stelko mean anything in cantonese?

**raulj** 04:15
finally have the root cause

**raulj** 04:15
lol idk why my brain autocorrects steklo to stelko

**schone_wizard** 04:15
lololol brain autocorrect

**raulj** 04:31
Prysm fully operational in our cloud cluster!

**raulj** 04:32
peering, validators up and running, catalyst ready

**m.kalinin** 04:49
should i restart my nodes with a new list of bootnodes?

**protolambda** 04:49
<@!425572898787426305> yes, see updated bootnode list in repo

**m.kalinin** 04:51
your node is still there, is it working?

**m.kalinin** 04:52
because if it would work i should have some peers...

**protolambda** 04:52
it's been replaced with a rust bootnode, and still wasn't working. Not sure what's wrong, it was the same bootnode setup as other testnets

**m.kalinin** 04:52
ok, I see

**protolambda** 04:53
think I got firewall, docker net, aws security group etc. all set, since it was communicating node records (and could see IP of nodes etc.). Some kind of weird bug, still investigating that

**m.kalinin** 05:16
with new bootnode set I have the same list of peers on a couple of instance. guess it's peered with bootnodes themselves

**protolambda** 05:31
Getting there... 9/12 combis fully running, 3/12 work-in-progress with nimbus. And all automated with ansible and terraform, except the keystores-splitt definition.

**m.kalinin** 05:31
wow!

**protolambda** 05:31
Will try get nimbus on there, and then forking the eth2 fork monitor to pull in some interesting data...

**protolambda** 05:35
And since it's automated, may as well try `N * 12` nodes in some future testnet (if I can get my hands on enough infra for that 😸 )

**m.kalinin** 05:52
what about automating infra as well? 😝

**m.kalinin** 06:06
I am still having only 4 peers on each of the nodes. How many peers do others have?

**protolambda** 06:08
I've a teku node with 12 peers

**m.kalinin** 06:11
have you used static peering?

**protolambda** 06:11
Hmm, the old json-mini-config way of nimbus testnet customization doesn't seem to work for me. Guess I'll remove the nimbus-specific config again from the testnet repo.

**protolambda** 06:12
<@!553610810652622860> how do I configure/build nimbus for a custom testnet like the merge network? I've built my own docker container with beacon_node and validator_client nimbus executables in it. Can tweak nim flags or whatever is necessary, just want to run it.

**paulhauner** 06:19
I'm seeing this genesis root in my Nethermind:

`Genesis hash : 0x3de7fca6d56ace9394cebbdd9e726fe91dc75a25387b455b1e81b8c14bd1e373`

However, I think it should be `0xa0aaf8d2c42e1c5f377a65f4859e8bca7198688b029b4c3d3243f8b62492657b`, when looking at the eth2 genesis state.

**agemanning** 06:19
who is 34.69.79.31?

**protolambda** 06:20
not me

**paulhauner** 06:20
Perhaps my config isn't being read in Nethermind? I'm not exactly sure how to tell, it seems to create it by default if it doesn't exist?

**protolambda** 06:20
I'll check my nethermind nodes and compare

**protolambda** 06:22
It prints the correct hash for me

**m.kalinin** 06:25
same here, neterhmind besu and catalyst are printing the same genesis hash, which is `0xa0aaf8d2c42e1c5f377a65f4859e8bca7198688b029b4c3d3243f8b62492657b`

**paulhauner** 06:42
Oh I sorted it out, I wasn't managing to ensure it loaded our custom `catalyst.json`. Thanks 🙂

**suburbandad_** 06:48
I am getting an odd error trying to run prysm rayonism beacon and am wondering if anybody else has run into this, edited:
```
[2021-04-30 06:49:39]  WARN node: Removing database
[2021-04-30 06:49:39] ERROR main: could not load genesis from file: too big for the list
```
then exit.

**suburbandad_** 06:52
I was getting it from a containerized prysm:rayonism, and thought it was something to do with that, but I am getting the same behavior running from bazel

**nishant0** 06:53
hmm havent seen that error

**nishant0** 06:54
Which commands are you running with ?

**suburbandad_** 06:54
```
bazel run //beacon-chain --define=ssz=minimal -- \
 --datadir="/data/beacondata" \
 --min-sync-peers=0 \
 --http-web3provider=http://127.0.0.1:8545 \
 --chain-config-file="/home/ec2-user/steklo/eth2_config.yaml" \
 --genesis-state="/home/ec2-user/steklo/genesis.ssz" \
 --clear-db
```

**nishant0** 06:54
ah

**nishant0** 06:54
```
--define=ssz=minimal
```

**nishant0** 06:54
remove that

**nishant0** 06:55
it changes the ssz lengths at build time

**suburbandad_** 06:55
ok, will give that a whirl.  btw that is in the mergenet doc

**nishant0** 06:55
we want the mainnet parameters

**nishant0** 06:55
ah which one ? lets get that fixed

**suburbandad_** 06:56
https://github.com/protolambda/mergenet-tutorial/pull/4/files#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5

**nishant0** 06:56
thanks !

**nishant0** 06:58
will ping raul on this

**suburbandad_** 06:59
I am guessing it is correct for a local test net.  Maybe just add something about removing it for devnet perhas

**nishant0** 07:01
That maybe us although will have to double check, why ?

**nishant0** 07:07
Have this open, will wait for raul to chime in on it
https://github.com/protolambda/mergenet-tutorial/pull/18

**agemanning** 07:13
its got the wrong ENR set and is spamming request very heavily. Almost like attempting a DoS

**nishant0** 07:14
hmm, will take a look at it

**nishant0** 07:18
The requirement to launch with a static host ip is causing some pain with our infra, will try and see if there is a better way here

**nishant0** 07:18
taking down the node for now

**agemanning** 07:18
I think its fine if you just don't set one in your ENR

**nishant0** 07:22
hmm but we get rejected then ? Or that was the case before, it might be different now there is a semi-stable network backbone now

**nishant0** 07:23
will remove the static ip and retry again

**paulhauner** 08:09
I've got all four of the Lighthouse nodes running with their associated eth1 clients. We're running 4x Lighthouse nodes with 1x besu, 1x catalyst, 2x nethermind

**lukaszrozmej** 08:18
How to supply bootnodes to nodes?

**protolambda** 08:23
All client have a `--bootstrap-node` or similar flag, where you can pass ENRs into (single argument, comma separated)

**protolambda** 08:24
Reminder: rayonism call in 35 min

**protolambda** 08:27
https://steklo.rayonism.io
Deployed a fork-monitor :). Code by <@!539495253418180618> , with some modifcations (fork monitor wasn't happy about some client api responses, and not all clients seem to serve full API yet). Soon there should be 9 clients on there (and 12 if I get nimbus to work)

**nishant0** 08:56
ok our nodes are back on with the correct ip, so they are back to peering again.

**protolambda** 08:57
Made more hotfixes to the fork-monitor, it now tracks 3 nodes per eth2 client (1 eth1 client per eth2 type).

**protolambda** 09:02
https://steklo.rayonism.io/

**arnetheduck** 09:06
I saw <@!553610810652622860> adding support for steklo yesterday, so in theory `--network=steklo` should work

**protolambda** 09:06
<@!449019668296892420> can you help with nimbus configuration?

**protolambda** 09:07
oh nice

**arnetheduck** 09:07
hm, how can I help? (haven't been following the details)

**tersec** 09:08
one quirk is that I was only able to get its web3 URL pointed to http://foo, not ws://foo

**protolambda** 09:08
you essentially just answered it at the same time I asked <@!449019668296892420> . I'll try that flag

**tersec** 09:08
For it to work. But otherwise, it's pretty automatic mostly in the correct branch

**zahary.** 09:09
<@!203220829473996800>, our steklo support is in a branch right now (quick-merge-v1)

**arnetheduck** 09:16
(<@203220829473996800> just checking in, don't have an audio setup rn)

**zahary.** 09:40
What are some bits that one can check in the Catalyst start-up logs to be extra sure that everything in setup correctly?

**protolambda** 09:41
The chain ID ( `701` ) and eth1 genesis block hash (`0xa0aaf8d2c42e1c5f377a65f4859e8bca7198688b029b4c3d3243f8b62492657b`) are the main things to look for in eth1 clients

**lukaszrozmej** 09:42
for bootnodes can we provide file? Or do we need to just provide a enr semicolon delimited string?

**potuz** 09:43
nice work <@!498009160982724610> <@!203220829473996800>! woke up to see I'm peered!

**protolambda** 09:43
It depends on the client. Most support the file thing, but it's not as consistent. The CLI option with comma-separated thing at least has consistent formatting (although the flag names differ per client)

**protolambda** 09:44
<@!628018527470616606>

**protolambda** 09:46
yay, my first nimbus node can successfully peer right away

**tersec** 09:47
nice. with other eth2 nodes?

**potuz** 09:55
I'm connected to 17 peers, none of them from prysm

**potuz** 09:55
are you guys reachable <@!311971895828283393>?

**zahary.** 09:58
We are seeing 19 peers on our node as well

**nishant0** 09:58
we have 18 peers

**nishant0** 09:58
but only outbound

**potuz** 09:59
ah ok, so you' re behind a NAT as well

**nishant0** 09:59
yeap

**protolambda** 10:01
TIL: the websocket endpoint is different between all eth1 clients, but nimbus supports them all. `ws://ip:port/ws` (besu), `ws://ip:port` (geth), `http://ip:port` with upgrade (nethermind).

**protolambda** 10:01
I've all 12 combinations running now. Will try add nimbus to the fork-monitor next 🙂

**zahary.** 10:02
Nimbus paired will eth1 nodes without problems? This would surprise me, because I've known about some compatibility issues with Nethermind

**protolambda** 10:03
*it didn't crash with web3 error on startup. Will double check how it's doing

**lukaszrozmej** 10:06
lighthouse complaining "EndpointError(FarBehind)" about eth1 client, is that normal?

**protolambda** 10:07
against nethermind? I think I've heard it before in chat, will check my logs

**lukaszrozmej** 10:07
yes

**lukaszrozmej** 10:12
lighthouse running with 22 peers but with  "EndpointError(FarBehind)" error

**protolambda** 10:12
Can't find `EndpointError` in the last 100k logs of my lightmind node

**lukaszrozmej** 10:18
ok found the issue

**lukaszrozmej** 10:22
had a leftover db with wrong genesis on nethermind side

**lukaszrozmej** 10:22
needed to delete it

**matkt0** 10:22
Have any way to know which eth1 client is behind an eth2 client on the monitor ?

**lukaszrozmej** 10:36
<@!203220829473996800> what block author to use on eth1 side?

**lukaszrozmej** 10:37
our address?

**protolambda** 10:39
Any address. If you want to spend proposal rewards then use your own address. If not, just burn the rewards to a zeroed coinbase or something

**protolambda** 10:40
I tried setting the miner flag on the besu side, but that didn't do anything. Geth supports changing the coinbase in execution-payload block proposals

**lukaszrozmej** 10:42
ok our teku has 0 peers

**lukaszrozmej** 10:42
no indication why :/

**lukaszrozmej** 10:45
ok found potential issue p2p-discovery was false

**lukaszrozmej** 10:47
I copied from tutorial 😛

**protolambda** 10:51
forkmonitor updated
[attachment: unknown.png]

**lukaszrozmej** 10:51
still not peering on teku though

**protolambda** 10:52
p2p-enabled set to true as well?

**lukaszrozmej** 10:52
yes

**lukaszrozmej** 10:52
[attachment: message.txt]

**protolambda** 10:53
For mikhail and me, the key thing was using `--p2p-advertised-ip=` to set the public IP explicitly

**protolambda** 10:53
Discv5 needs nodes to send messages to gather enough info determine its own external IP. That takes a while, and may be broken in one way or the other

**protolambda** 10:54
It's known to not work when you're not reachable over the discv5 UDP port from the outer world (firewalls and routers often make you configure it separately, and people forget)

**lukaszrozmej** 11:02
setting --p2p-advertised-ip= didn't help

**lukaszrozmej** 11:04
giving up, will put all the validators on lighthouse node

**protolambda** 11:09
T-50m

**lukaszrozmej** 11:11
ok it wokrs now (forkmon)

**lukaszrozmej** 11:16
getting some 502 though

**m.kalinin** 11:17
<@!628018527470616606> have you managed to peer Teku?

**m.kalinin** 11:17
i'd remove `--p2p-peer-lower-bound=0` option

**lukaszrozmej** 11:17
nope put  everything into lighthouse

**lukaszrozmej** 11:18
ok might try it, thx

**m.kalinin** 11:18
```
docker run -d --name teku -v "$(pwd)/$TESTNET_NAME:/testnet" -e VALIDATOR_NODE_NAME=$VALIDATOR_NODE_NAME -u $(id -u):$(id -g) --net host \
  mkalinin/teku:rayonism \
  --network "/testnet/eth2_config.yaml" \
  --data-path "/testnet/nodes/teku0/beacondata" \
  --p2p-enabled=true \
  --initial-state "/testnet/genesis.ssz" \
  --eth1-endpoint http://127.0.0.1:8545 \
  --metrics-enabled=true --metrics-interface=0.0.0.0 --metrics-port=8008 --metrics-host-allowlist="*" \
  --p2p-advertised-ip=$(ifconfig eth0 | grep -Po 'inet \K[\d.]+') \
  --p2p-discovery-enabled=true \
  --p2p-peer-lower-bound=64 \
  --p2p-port=9000 \
  --rest-api-enabled=true \
  --rest-api-docs-enabled=true \
  --rest-api-interface=127.0.0.1 \
  --rest-api-port=5051 \
  --Xdata-storage-non-canonical-blocks-enabled=true \
  --validator-keys "/testnet/private/$VALIDATOR_NODE_NAME/teku-keys:/testnet/private/$VALIDATOR_NODE_NAME/teku-secrets" \
  --logging=DEBUG \
  --p2p-discovery-bootnodes=enr:-LK4QJO02L_YsaXjI0OUw_mIcfInBLiy9pqE2j6S8gyvVG31f2pemsBQWKSzh1o6FYKqkDYOOKCMRymcwvGqxHRXm0oBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhA3UIxiJc2VjcDI1NmsxoQK-Ul9MNUZLNn5uITHeEwg8z4h26vshUJmux6yQm0d9ooN0Y3CCIyiDdWRwgiMo, enr:-LK4QIVjWVem2LJoSZkqFLx0QM0xVJLD18jHZSNwUsMcqO0yaL_2bFznCLknH8hz9K2hPmPUUnfFsWPJfUwpgzOGNooBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhANComqJc2VjcDI1NmsxoQOEccHNC733KCWsZFgRl7PctIYwbiHFrV-OIOtwvSFx14N0Y3CCIyiDdWRwgiMo, enr:-LK4QF0gc-Zj5y4k6typswN5ZYaYp1OIuNxgb0lhl7idG78OIsrmCOR5STJQT9RMp0tysjTElmp0hwaKmxizo_KyKOABh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhAMHJfSJc2VjcDI1NmsxoQPwt51JI8k5b2cc1tcotu3BrjY2MOSOycIyBnpf5_LHX4N0Y3CCIyiDdWRwgiMo, enr:-LK4QGDdr6pFuRO95rX4HoMWbrhTqr_o26e2QgQVZBgoGQDAc207JcOqaf2lXxufVqCgSZ9Sevm0sywquBFTp94o3GkBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhCNQDTuJc2VjcDI1NmsxoQI4ptVL1_Buv7If42yf1hfPJdvtsa36k4otY0OoYGBTYYN0Y3CCIyiDdWRwgiMo
```

**m.kalinin** 11:19
this is how I run teku

**lukaszrozmej** 11:19
thx

**m.kalinin** 11:19
removing the peer lower bound param will return this value back to 64 which is default

**m.kalinin** 11:20
this is brilliant!

**mariusvanderwijden** 11:31
Are we having a launch call today?

**lukaszrozmej** 11:32
didn't help

**protolambda** 11:33
<@!360491619402776577> Yes! I'll make a zoom

**m.kalinin** 11:33
it is even not connected with bootnodes? 0 peers?

**m.kalinin** 11:35
is your machine behind nat?

**protolambda** 11:35
.

**protolambda** 11:36
Edit: making a new zoom without waiting room

**protolambda** 11:38
https://ethereumfoundation.zoom.us/j/99277551645?pwd=SVFPL3AyamJVV3FKKzgzR1lZQU1OQT09

**protolambda** 11:42
https://steklo.rayonism.io/

**raulj** 11:46
We have around 17 peers

**potuz** 11:50
good you're up <@!311971895828283393>, can you give me validator 1024 on your batch?

**potuz** 11:50
🙂

**schone_wizard** 11:54
how does one deposit/get validators on steklo?

**potuz** 11:54
need to get eth, you can ask proto to give you some and then deposit

**potuz** 11:54
the contract is at 0x4242...

**schone_wizard** 11:54
but arent our eth1 nodes working stand alone?

**potuz** 11:55
be careful with the fork version when you generate the deposit data

**raulj** 11:55
thats hard <@!755590043632140352>

**raulj** 11:55
have a weird setup it will take me some time

**raulj** 11:55
5 mins before genesis

**raulj** 11:55
sorry about that

**potuz** 11:56
That's ok, but just in case: it's only running `validator accounts backup`  followed with `validator accounts delete`

**raulj** 11:56
we're running in kubernetes with some config magic so we dont have the ability to easily remove that key from the cluster

**raulj** 11:56
do you want to try getting it slashed?

**raulj** 11:56
that could be cool

**potuz** 11:56
I see

**raulj** 11:56
that way i can easily give you 1024 without removing it from our setup 😛

**potuz** 11:56
oh, that's not a bad idea, probably no one is running a slasher

**raulj** 11:57
we could try enabling our new slasher

**potuz** 11:57
but anyway, I'll ask you in about 1:30, teaching in 2 minutes here

**raulj** 11:57
perfect

**potuz** 11:57
will probably watch genesis from the node and then dissapear for 1:30

**schone_wizard** 11:57
<@!203220829473996800> how does one get eth?

**schone_wizard** 11:57
sETH

**potuz** 11:59
please do not send transactions until epoch 3 or 4? 🙏

**schone_wizard** 12:00
seems to be working ?

**nishant0** 12:00
first failure

**nishant0** 12:00
```
{"error":"could not process block: could not execute state transition: could not validate state root, wanted: 0x00eab136def4285dd2cf62e16a1ce85fa1cab4da837a93ecb97a0159c2f16198, received: 0x63c9ea0756a58a091c2129fbb8100e5be66c4a0996d7b2b3e4c47449409cddba","message":"Could not handle p2p pubsub","prefix":"sync","severity":"DEBUG","topic":"/eth2/79f80e5d/beacon_block/ssz_snappy"}
```

**schone_wizard** 12:01
every other block

**donnoh** 12:01
i think i saw two slot 0?

**dkdkdkdkdkdk** 12:03
```
Apr 30 15:01:54.927 WARN Invalid parent chain                    last_peer: 16Uiu2HAkxBDEU6VWH5jBUtNR1z7yDDogbL1374qYeGjeDTooDF8g, outcome: StateRootMismatch { block: 0xf80faa14c25411dc1dc2cb0334704321b9ac261fc531733ff24d18c3c4d7c665, local: 0x60c6fca5c32d17733dfcdabe502d541f36cfc566e6a6c29383dd09b290d0a646 }, score_adjustment: Mid Tolerance Error, service: sync
```
lighthouse

**nishant0** 12:03
we are at slot 15

**nishant0** 12:03
the fork-mon might be slightly behind for prysm

**dkdkdkdkdkdk** 12:12
switched to teku and it seems to be working fine, even without specifying bootnodes (how does it find peers?)

**m.kalinin** 12:51
Steklo slot 2 block, https://gist.github.com/mkalinin/b547bedb1eb21161fbd5c3323f4b0ccc

**m.kalinin** 12:52
Steklo slot 2 state
[attachment: slot_2_post_state.json.gz]

**m.kalinin** 12:53
Note: slot 1 is empty

**schone_wizard** 13:14
so how does one get eth on steklo?

**schone_wizard** 13:14
and become a validator

**protolambda** 13:15
The testnet is in quite an unstable state right now, and more a tool for devs to debug clients today. We'll run more user-centric testnets in the coming weeks, once things stabilize enough.

**schone_wizard** 13:23
fair enough

**schone_wizard** 13:24
what exactly is the testnet not doing well at the moment?

**schone_wizard** 13:24
i seem to be getting blocks of eth1 received on my lighthouse client...

**protolambda** 13:24
Lighthouse is building a separate chain from teku+nimbus, and prysm got stuck at genesis.

**schone_wizard** 13:25
aye.... thats seriously unstable

**schone_wizard** 13:25
should i shut down my lighthouse bn or let it run?

**protolambda** 13:26
you can run it, but we've these more important issues to debug first, so we are not looking at other things until then.

**schone_wizard** 13:30
okay, just didn't want to screw with the efforts if everybody is trying to get on to a new version or something and i'm running the annoying client that isnt

**schone_wizard** 13:31
one last question.... in the merge setting, with having a concensus and exectuion layer.... do the execution layer nodes need not form a peer to peer connection? or do you still need it to propogate the transactions into a pool?

**schone_wizard** 13:31
in other words, how does it work in laymen terms

**dkdkdkdkdkdk** 13:49
execution nodes still need to propagate transactions, just not blocks

**potuz** 13:50
<@!203220829473996800> I'm sorry if you are already gone, I am just starting to debug, my class just finished. I see in your monitor that your prysm nodes are stuck at slot zero, but this is not the case for mine, it' s showing changing head roots and slots 549 currently

**potuz** 13:50
552

**potuz** 13:51
And actually is seeing the same canonical head root that your monitor is seeing

**potuz** 13:51
<@!363800010518822915> are you following here? ahh probably he's sleeping

**potuz** 13:52
It seems I am following the right chain

**terence0083** 13:53
Yeah im aware of the issue. I'll be digging more into this later. I already have the debug data

**potuz** 13:56
ah I am just starting here, I now see, perhaps proto is showing the proposals, I am following the right chain, but prysm nodes are proposing only zero root

**dkdkdkdkdkdk** 14:03
https://steklo.rayonism.io/ is down

**schone_wizard** 14:04
refresh it

**schone_wizard** 14:04
it seems to go down/blank after a few minutes but refreshing brings it back up

**dkdkdkdkdkdk** 14:04
huh, that did the trick

**m.kalinin** 14:11
<@!361447803194441738>  noticed that this state doesn't contain `latest_execution_payload_header`. This is because `BeaconState` DTO hasn't been updated and just doesn't know about this new field. One way for debugging is to assume this `latest_execution_payload_header` field is created correctly from `ExecutionPayload` struct which is in the block. Though, might not be perfect solution to find the reason of state root mismatch as the problem might be caused by this particular field.

**lukaszrozmej** 14:25
summary of steklo from understanding of eth1 dev
- Lighthouse had consensus issue and forked from start (state root issue), but on this fork worked well with all execution engines
- Prysm had an issue (general or consensus, didn't get it) and got stuck at genesis
- Besu or Teku sometimes didn't agree with other clients, but eventually they got to consensus. When it splits, it splits to to sets (Teku-Geth, Teku-Nethermind) and (Teku-Besu, Nimbues-Geth, Nimbus-Besu, Nimbus-Nethermind)
- Nimbus has some issues talking to Nethermind probably on transport layer on Nimbus side, but it needs more investigation from Nimbus and maybe Nethermind team, eventually it works most of the time - some restarts might be needed

Might be something more

**lukaszrozmej** 14:27
for me hard refresh (ctrl+f5) brings it back when I get 502's

**paulhauner** 15:18
I found the issue with Lighthouse, our nodes are now following the Nimbus/Teku head. I had removed some eth1 vote processing code for a previous iteration of the merge and had forgotten to add it back in.

I've pushed to the `rayonism` branch and to the `sigp/lighthouse:rayonism` docker image. When you restart the docker image you'll need to wipe your DB too, sorry.

**schone_wizard** 15:19
do you need to wipe the DB if you're running it without docker?

**potuz** 15:22
Can anyone explain me the explorer? the head block was there (and in my node) the root for block at 997, which was proposed by 2913, Teku/Besu node owned by proto. However this block does not appear in the explorer

**paulhauner** 15:22
yep always need to wipe the db

**paulhauner** 15:22
i'm heading off to bed

**paulhauner** 15:22
good luck everyone

**schone_wizard** 15:23
thanks <@!361447803194441738>

**schone_wizard** 15:23
good night!

**paulhauner** 15:23
night! 🙂

**schone_wizard** 15:23
<@!755590043632140352> i have no idea what you're asking (cuz my understanding is limited), but i think the explorer is a bit behind

**potuz** 15:24
no, it already shows a child block

**schone_wizard** 15:26
<@!361447803194441738> if you're still around, it doens't seem to pull blocks from other clients

**schone_wizard** 15:26
ie initial sync is broken maybe?

**schone_wizard** 15:26
[attachment: unknown.png]

**schone_wizard** 15:27
okay well that was weird, i CTRL+C and started it again, and now its showing synced...

**schone_wizard** 15:28
(I wiped the DB before i started it the first time)

**potuz** 15:31
can't find peers anymore, probably most exposed nodes are down already...

**schone_wizard** 15:32
mine is up with lighthouse

**potuz** 15:33
your enr most probably will not be given to my by proto's bootnode

**schone_wizard** 15:33
<@!755590043632140352> the root, is it referring to ``state_root`` or the ``parent_root``?

**schone_wizard** 15:33
i think i was using <@!498009160982724610> boot node?

**schone_wizard** 15:33
the one you posted last night

**potuz** 15:34
the root I was referring to is the block root

**schone_wizard** 15:34
i mean the one showing on the tracker

**schone_wizard** 15:34
which of those is it referring to

**potuz** 15:34
is the block root

**schone_wizard** 15:34
okay excuse my dumb question, but where do you see block root in /eth/v1/beacon/blocks/XXX

**schone_wizard** 15:34
?

**potuz** 15:35
you mean the api call, that returns the whole block, it has the root in the structure

**schone_wizard** 15:36
yes i mean the api call... which field in there is what you call the 'block root'

**potuz** 15:38
```
$ curl -s http://localhost:3500/eth/v1alpha1/beacon/blocks?slot=1081083 | jq -C | tail -n 10
        },
        "signature": "mEme1QjFfssEbk+WkRxreiF1xJMuMRmLsYJYc7MBt4Sf7g5N7u3x29E4AJP8fUpwAOCulTz+9xbY8ulSWxIRC6jLhUqcOW33cgB1/jeek0itpmYLaeUMJEZwE6AEjkcC"
      },
      "blockRoot": "QswCFSoN4Xo2VXrQtISTn1IRUN5NdlD6lTBavWxB7ZM=",
      "canonical": true
    }
  ],
  "nextPageToken": "",
  "totalSize": 1
}
```

**potuz** 15:38
blockRoot

**schone_wizard** 15:39
hmmm i guess lighthouse names it differently...

**schone_wizard** 15:40
very differently

**potuz** 15:40
<@!476250636548308992> can't peer anymore, can you help me what are these?
```
DEBUG[04-30|12:39:31.561] Bad discv5 packet                        id=0000000000000000 addr=54.93.141.16:9100   err="invalid packet header"
```

**potuz** 15:40
I see this time it's trying to contact all the peers I had already

**lukaszrozmej** 16:37
<@203220829473996800> can you update forkmon lighthouse nodes?

**schone_wizard** 16:41
is there a way to verify that the block roots correspond to Teku/Nimbus now for lighthouse?

**schone_wizard** 16:41
i dont really understand where it shows the block root on lighthouse

**protolambda** 19:20
Will update the lighthouse nodes, anything else I missed while afk? <@628018527470616606>

**potuz** 19:29
What are the block roots shown in the main page of your monitor per client? Are those the head block of that combination?

**protolambda** 19:31
<@!755590043632140352> yea, the beacon-block-roots. The site is a modified version of https://eth2-fork-mon.stokes.io

**potuz** 19:31
I ask cause if that's the case I wonder if there was a misconfiguration of the prysm nodes

**potuz** 19:31
My prysm node followed the same chain as the majority

**protolambda** 19:31
Oh that's great

**potuz** 19:31
Reporting the right head block

**protolambda** 19:31
I'll try sync them.

**potuz** 19:32
But all prysm nodes were stuck in their proposals

**potuz** 19:32
All prysm validators

**protolambda** 19:32
On the call around launch we hit some issue at genesis, and Prysm bricked itself by waiting for eth1 to get synced, while it's the only input itself. We need sync logic in there

**potuz** 19:32
I can't peer now, so that's another issue I suppose, to resync

**dkdkdkdkdkdk** 19:33
anyone else getting this?
```
Apr 30 22:29:35.851 WARN Block arrived early                     msg: if this happens consistently, check system clock, block_root: 0xa0b9…752e, block_slot: 2248
```
my system clock is correct

**potuz** 19:34
You will get that surely from all prysm nodes

**potuz** 19:34
That will mostly happen because prysm will propose and attest at the same slot

**potuz** 19:35
And all the aggregattors were lighthouse or Nimbus

**potuz** 19:35
It's a known bug

**dkdkdkdkdkdk** 19:37
oh, on mainnet too?

**potuz** 19:37
Yeah, it affects all large stakers

**lukaszrozmej** 20:08
<@!203220829473996800> apart of lighthouse fixing the issue I don't think anything else worth mentioning

**protolambda** 20:09
Yea, just wiped (I've backup though)  my lighthouse data dirs (Also eth1 side) and redeployed the nodes pointed to my teku nodes. They synced the main chain 🙂

**dkdkdkdkdkdk** 20:21
the only way to get sETH is to set coinbase and wait until I get to propose a block, right?

**potuz** 20:22
There are premined accounts that proto holds but with the current status of Steklo you're not going to see transactions anyway

**mariusvanderwijden** 20:24
46% participation rate now 🙂

**schone_wizard** 20:25
<@203220829473996800>, where are you getting the root hash from with lighthouse in steklo.rayonism.io ?

**protolambda** 20:26
<@!360491619402776577> updating nodes, almost have prysm working now, and synced up the rest 🙂

**schone_wizard** 20:26
also why the constant bad gateway on that explorer ?

**protolambda** 20:26
`/eth/v1/beacon/headers/head`  <@!489217181104734219> check the api docs for more endpoints

**protolambda** 20:27
<@!489217181104734219> because it's having connectivity issues, the proxy is trying to talk to the monitor that is restarting or stuck on an API request

**schone_wizard** 20:28
is it down down now? cause i can't seem to be getting it at all even when refreshing

**schone_wizard** 20:28
so the slot you're showing on the table on the bottom, is not necessarily the slot to which the root you're showing is pointing? am I correct?

**schone_wizard** 20:28
(because of empty slots)

**ralexstokes** 20:30
its working for me right now -- not sure why it won't stay up, was noticing some difficulty this morning

**ralexstokes** 20:31
it should be the head slot, head root

**schone_wizard** 20:32
interesting, i think i have a cookie with some data that was causing it to give me bad gateway all the time

**schone_wizard** 20:32
so that's what's weird, it isn't for me...

**ralexstokes** 20:33
its displaying this endpt: "/eth/v1/beacon/headers/head"

**potuz** 20:33
FWIW prysm node is taking it's time on the rpc call for chainhead, if you are getting it via the api on the 12 nodes and they are all like mine then I'm not surprised

**ralexstokes** 20:33
yeah prysm lags, and can even timeout

**ralexstokes** 20:34
ive been meaning to update to the new standard API that i think they shipped

**ralexstokes** 20:34
and hoping that helps

**schone_wizard** 20:34
i am using lighthouse

**schone_wizard** 20:34
and i'm either behind or ahead at times from that tracker

**schone_wizard** 20:34
right now i happen to be ahead

**ralexstokes** 20:34
but also haven't spent any time optimizing the fork mon for robustness

**schone_wizard** 20:34
and now im behind again

**ralexstokes** 20:34
can spend some time looking  in next few days if its helpful for this kind of stuff

**schone_wizard** 20:34
i can't ever seem to be the same at the same time

**ralexstokes** 20:35
there can be some lag, both w/ nodes updating w/ other nodes and the dashboard updating w/ its backedn

**ralexstokes** 20:35
which is polling the various nodes

**schone_wizard** 20:36
do you guys get the same roots as that tracker is showing?

**ralexstokes** 20:36
e.g. if you ask your node what the root is at 2580, it should match fc72..f1f2

**ralexstokes** 20:36
i'm not running any steklo nodes atm

**ralexstokes** 20:37
there does seem to be a fork (at least according to the fork viz)

**schone_wizard** 20:37
[attachment: unknown.png]

**schone_wizard** 20:37
and my beacon node shows its on slot 2585

**ralexstokes** 20:38
perhaps you are stuck on the fork somehow?

**schone_wizard** 20:38
and when i am synced and showing the same slot number, i get a different root

**schone_wizard** 20:38
[attachment: unknown.png]

**schone_wizard** 20:39
was supposed to be a3de... i was ea0a... ?

**ralexstokes** 20:39
or not getting those blocks for whatever reason -- sorry im not sure what the status of the network is so not sure i can be very helpful

**schone_wizard** 20:39
i appreciate you trying tho 🙂

**schone_wizard** 20:39
and responding

**schone_wizard** 20:40
ill try clearing the database, see what happens if i start from scratch again

**ralexstokes** 20:40
you are on yet another fork? not seen by the fork mon

**schone_wizard** 20:40
seems that way :/

**schone_wizard** 20:40
and i'm not sure how that happened

**ralexstokes** 20:40
yeah sorry haha

**schone_wizard** 20:40
just to make sure, you guys aren't peering your eth1 nodes right?

**ralexstokes** 20:40
thats what i heard

**schone_wizard** 20:40
ok

**schone_wizard** 20:41
<@!203220829473996800> are you using this boot node ENR:

**schone_wizard** 20:41
```enr:-Ku4QFrzIH_DETC3gh3Dhl_rMzNOdlUH427ef3lbtArKVvbaX_YVs6_zEB0Z5Q72a6ZKlgvXJjS-yt20UXhftrFS2EoCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhANDKQyJc2VjcDI1NmsxoQIOfbH-pbhkBiSvD0wJxyjm8vA4DROacA7uT4Nfdc5QDYN1ZHCCIyg```

**ralexstokes** 20:41
i have to run -- good luck! i'll try to be more involved w/ the next devnets

**schone_wizard** 20:42
bye <@!539495253418180618>

**protolambda** 20:42
```
enr:-LK4QBgGc0S7XEM4KAGEsQFbz-WV2mlk5w_EXkc65Rkei1ioNsRfwtOd3p8ntf-4S-2k97gzUUGKb0r-DXUEmq2PwdsLh2F0dG5ldHOI__________-EZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhA061rmJc2VjcDI1NmsxoQIhC4I9ec5t1U-eSuuexX39z7_KhLKdjd2E-ZAClx_gvYN0Y3CCIyiDdWRwgiMo
enr:-LK4QNwzqoGJeYXbfZaDAf1d-K5IiatX2J0N-DYiWfuvgPh0IshBEhrZQ4kTK7G_Yj-ZyTo710qVyeRVTiE5Mi52v6YHh2F0dG5ldHOI__________-EZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhBLezGGJc2VjcDI1NmsxoQJN3m0438yoQs8THMxRcpNIKMpHxstMbpihyifNUQcMEoN0Y3CCIyiDdWRwgiMo
```

**protolambda** 20:42
Try these two, these are 2 of my teku nodes, pretty stable, and got my lighthouse nodes synced

**schone_wizard** 20:42
let me try that, with the above i got peered no problem, but it seems like i found myself on a fork nobody else is on

**dkdkdkdkdkdk** 20:43
eth_getBalance is returning 0 for addresses that appear in the "miner" field - is that expected?

**protolambda** 20:44
there are no eth1 block rewards, the consensus side does rewards for validators. The miner field is only used for transaction fees

**schone_wizard** 20:45
<@!203220829473996800> when you restarted the lighthouse nodes and wiped the DB, did you get stuck in this seemingly endless "Syncing" mode and if you stopped the process, and restarted it was showing synced and carried on?

**protolambda** 20:46
You will also need to wipe the eth1 DB

**schone_wizard** 20:46
oh

**schone_wizard** 20:46
crap

**schone_wizard** 20:46
🤦‍♂️

**protolambda** 20:47
We're at about ~40% participation now. Not bad after this crazy testnet start

**schone_wizard** 20:49
still get the same behavior, after wiping both dbs

**schone_wizard** 20:49
[attachment: unknown.png]

**schone_wizard** 20:50
the syncing status shows an increasing distance, without any time... but if ill stop the process and start it again and it'll magically be synced

**schone_wizard** 20:50
i take it, you didn't get that behavior?

**schone_wizard** 20:53
for some reason i get completely different roots than the tracker site... so i believe something is still off and i have no idea what/why

**schone_wizard** 20:58
<@!755590043632140352> are you synced with the same roots <@!203220829473996800> is showing on the tracker site?

**dkdkdkdkdkdk** 21:03
I guess we aren't testing transactions?

**protolambda** 21:18
We were for a while after launch, but the consensus instability caused reorgs and slowed things down. And you need access to an RPC of a block-proposing node to get the transactions on-chain.

**dkdkdkdkdkdk** 21:22
alright, I'd be happy to try if it becomes relevant

**protolambda** 21:26
Looks like we have a chain split that's not on eth2 consensus, but because of eth1 reorg problems (the block-difficulty work-around is inaccurate at best)

**schone_wizard** 21:33
is that why i'm getting different roots?

**dkdkdkdkdkdk** 21:34
what's your root?

**schone_wizard** 21:35
i am always either one behind or one ahead it seems... never on the same slot

**schone_wizard** 21:35
latest is slot 2868 and root 0xbb2485e57050512d42710705a790ea664ef1c48a940c0b6189d0c8faa8886fca

**dkdkdkdkdkdk** 21:38
huh, that's not even in the tree

**schone_wizard** 21:39
which is what i cant seem to understand...

**dkdkdkdkdkdk** 21:43
4 branches now...

**protolambda** 21:46
It looks like a lot of the forks are caused by some type of latency

**protolambda** 21:47
Since it manages to resolve to the same head after a while. So it's not consensus, but some communication or state update problem

**dkdkdkdkdkdk** 21:51
getting some invalid eth1 blocks
```
2021-04-30 21:48:53.4986|Processed block 591 (0x6e67e1...a4f952) is not valid
2021-04-30 21:48:53.4986|  hash 0x6e67e119fe7ebc4ccba2c8bb10ef297b81f91a33106d11eb5b20e4c8e9a4f952 != stated hash 0x772232058eb4a35a70c7b239ea4c4996b003eaae8bbdcf7cfe9693cf9a08b6a0
2021-04-30 21:48:53.4986|  state root 0xa486cb9244d30e15b792e20c24da6baac5abb67330168df18135d2ce6d2497f3 != stated state root 0xd8a6c320188f7db714a6a8737e0e84aba597baab0f4b07a27788cd51d19823e2
2021-04-30 21:48:53.4986|Processed block is not valid 591 (0x772232058eb4a35a70c7b239ea4c4996b003eaae8bbdcf7cfe9693cf9a08b6a0)
```

**protolambda** 21:53
We're at slot 2961, so that's likely some old block, before lighthouse was fixed

**dkdkdkdkdkdk** 21:55
that's an eth1 block number, not slot number

**schone_wizard** 21:56
<@!203220829473996800> is this your root at 2961, 0xe9d0c4174c1c255033c7709a8218df99728a47ee1c425f2075d4a8378c33850e

**schone_wizard** 21:56
?

**protolambda** 22:03
Not sure, you can check the fork monitor

**protolambda** 22:08
Logging off again. There is consensus, but not everyone is online to get a strong majority, and it seems like due to reorg/propagation slowness there will be a lot of these small temporary forks. This devnet is still just a 1-day interop test, we can spin up more later, after testing and sync improvements. Good work everyone on this first devnet though, we made a lot of progress in testnet setup and client integration 👏

**potuz** 22:10
never managed to resync since I restarted my node 3 hours into the testnet

**potuz** 22:13
I think this may be a chicken and egg problem with not having peering for the eth1 node, my beacon node wants the eth1 node to be synced and I think this is preventing the node from syncing

**schone_wizard** 22:13
<@!755590043632140352> i dont even know what exactly im synced to...

**potuz** 22:15
I'm getting lots of errors like this one 
```
DEBUG[04-30|19:14:22.260] Bad discv5 packet                        id=0000000000000000 addr=165.22.14.11:9000 err="invalid packet header"
```
I'm surprised any prysm node is peered

**dkdkdkdkdkdk** 22:18
which beacon client?

**lukaszrozmej** 22:45
this can be issue with the block, but also can be issue in Nethermind, would have to know more, who created it, did Besu and Geth accept it


### 2021-05-01

**suburbandad_** 01:09
fyi we pushed a branch of besu that fixes a transaction parsing issue we had at genesis.  we updated our steklo ec2 nodes.

**potuz** 09:57
Prysm

**potuz** 12:08
I'll try locally today interop prysm/Teku+geth, I don't think I have a misconfiguration on my side and I'm seeing lots of discovery errors about malformed packets. I guess the easiest is to first add a print of the header to debug this, but I'm surprised no one else is complaining about this

**dkdkdkdkdkdk** 14:12
has steklo shattered? lighthouse doesn't sync for me anymore
```
May 01 17:12:18.001 INFO Syncing                                 est_time: --, distance: 7851 slots (1 day 2 hrs), peers: 16, service: slot_notifier
```

**schone_wizard** 14:33
if you just started from a wiped DB state, then just CTRL+C out of it, and start it again

**schone_wizard** 14:34
it seems to be a bug...

**schone_wizard** 14:34
it'll show fully synced afterward

**protolambda** 16:15
The planned test time of steklo devnet has passed, I'm shutting down the fork monitor and our nodes. Having 7 clients on the net, and reaching consensus after inevitable bugfixes, was very exciting. Thank you to everyone who contributed to this! Now it's time for spec testing + work on sync stability + improved beacon/validator setups to get ready for to the next devnet. We'll soon update the merge-tutorial with an automated local testnet setup, and make a specs alpha-release with Merge test vectors.

**clefru** 16:50
<@203220829473996800> thanks for your mergenet-tutorial. Would you be interested in a dockerized environment to run the top half of your tutorial? The "Create chain configurations"/"Prepare Eth2 data" steps? That would avoid people having to dance the setup of pip/golang inside Ubuntu (that's what I chose)

**protolambda** 16:58
<@381414973747757059> That's the part that people like to change most I think, to customize the local net. There's an open PR with a script to run through it all. We could put that in docker, but we need it to be customizable, not a black box. Hence also all the instructions to build and run from source, so people can tweak things. Maybe there's some balance with configs you can mount, and a dockerfile that documents the  process? You're welcome to make PRs with your ideas

**clefru** 17:04
<@203220829473996800> I don't think that I want to mingle with/automate the individual steps too much. You can "docker run -t clefruDockerContainer /bin/bash -v ${PWD}/$TESTNET_NAME:/network" and then operate inside the container but still on the mapped file path. I just want to get go install/pip install -r requirements.txt out of the way.

**schone_wizard** 18:55
so where to next from Steklo?

**sma4321** 21:06
thanks <@203220829473996800> et al


### 2021-05-02

**clefru** 10:04
<@!203220829473996800> PR sent. https://github.com/protolambda/mergenet-tutorial/pull/19

**clefru** 10:04
It feels like that there should be a general "testnet controller" project in which you can -- completely dockerized -- bring up as many as diverse clients as you want and have them talk to each other. Maybe add a load generator, and some monitoring tools like forkmon. Does such a project exist for ETH2?

**protolambda** 12:28
<@381414973747757059> there's this: https://github.com/eth2-clients/multinet
But it would break too often due to client changes pre-launch. Maybe now it wouldn't. Agree that something like it would be nice. For the merge, I think we can turn the tutorial repo into something like it.

**clefru** 13:43
<@!203220829473996800> Thank you, that looks promising. I'll play around with it! 🙂

**paulhauner** 23:58
I'll also shutdown our nodes too 🙂


### 2021-05-03

**potuz** 13:19
Hi, apologies for the question, I never ran Teku before, trying to peer directly a prysm node ran locally to a Teku BN+VC. Teku is running fine with catalyst locally. Now I'd like to get an ENR for the node, is it printed somewhere or should I generate it? I can see 
```
10:12:56.130 INFO  - Listening for connections on: /ip4/192.168.1.143/tcp/9000/p2p/16Uiu2HAm97WibM71THbYZLP326DaksJRR1Q9AYrWUQvNMffZj9JT
```

**m.kalinin** 13:21
This is the ENR you should use

**m.kalinin** 13:21
I might miss the question you have

**potuz** 13:22
That doesn't seem to have the form of the typical enr:  ```enr:-Ku4QFrzIH_DETC3gh3Dhl_rMzNOdlUH427ef3lbtArKVvbaX_YVs6_zEB0Z5Q72a6ZKlgvXJjS-yt20UXhftrFS2EoCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpB5-A5dAAAHAf__________gmlkgnY0gmlwhANDKQyJc2VjcDI1NmsxoQIOfbH-pbhkBiSvD0wJxyjm8vA4DROacA7uT4Nfdc5QDYN1ZHCCIyg```

**m.kalinin** 13:23
Oh, I see. This is multiaddr string, you may use static peering

**potuz** 13:23
no, cause I want to debug discovery issues

**m.kalinin** 13:23
let me see how to grab ENR with Teku

**bridge-bot** 13:23
<benjaminion> The ENR is available via the ​/eth​/v1​/node​/identity REST endpoint, or grep the log for "ENR".

**potuz** 13:24
ohh thanks!

**m.kalinin** 13:24
Thanks Ben!

**potuz** 13:28
my bad I was running without discovery, running it with it enabled the right ENR appears right there at launch... sorry for the noise

**potuz** 13:40
ohhh... I'm not sure if I should be happy or sad about this: Running on the same local network, I got prysm + Teku + catalyst running without trouble. Discovery is working fine, they both follow the same chain.

**potuz** 13:41
During rayonism I couldn't sync getting lots of discovery bad headers errors. Here both nodes are talking perfectly fine

**potuz** 13:42
They are finalizing even with transactions included

**potuz** 13:42
This is not giving me anything to debug 🙂

**protolambda** 13:42
The hard thing with discv5 is that its behavior is different with local network addresses

**potuz** 13:43
yeah this time I didn't expose the external IP address as we were forced to do on rayonism

**nishant0** 13:43
That is really wierd

**potuz** 13:43
I could try to go outside the local network

**nishant0** 13:43
You shouldnt need to expose your external ip

**potuz** 13:43
but I think <@!203220829473996800> got it right, the ENR I am feeding prysm as a bootnode is for a local IP address

**nishant0** 13:44
It doesnt even  work that way in mainnet. A lot of users dont have any idea for  their ip

**potuz** 13:44
we needed this on rayonism, well, we needed to hide the local one

**protolambda** 13:44
And are you using the eth2-bootnode thing? It worked for some time on external nets, and it worked fine for me on local nets, but on/off we've been having issues with the geth implementation.

**potuz** 13:44
so no address would work, I am not doing this

**nishant0** 13:44
Yeah thats the wierd part

**nishant0** 13:44
First time i ever encountered it

**nishant0** 13:45
In go discv5 we simply use the source ip from udp packets. So this should  not be an issue

**potuz** 13:45
I am simply running Teku, getting an ENR and then booting a prysm beacon with that enr as a bootstrap-node

**potuz** 13:45
it' s working flawlesly

**potuz** 13:46
yeah but we were being rejected by the bootnode without this as <@!361447803194441738> noted. Now locally this is working, It will take me a while to set it up faking different external interfaces

**nishant0** 13:48
Ultimately we did need it, but seems like there might be some other issue here. Havent had time to dig into it

**protolambda** 13:50
There were weird bugs in the geth discv5 implementation before. E.g. concurrent hash function usage that would silently break on later Go versions. It may be something like that.

**potuz** 13:50
it couldn't have been the bootnode itself cause I tried connecting directly to Teku's bootnode that was ran by proto and couldn't either with specific "bad headers"  errors

**protolambda** 13:51
Although weird enough, when we moved the bootnode key to a rust bootnode tool on the same machine, that wouldn't work either, some people were still reporting bad peering (or they may have had different issues locally)

**protolambda** 13:52
interesting 🤔

**protolambda** 13:53
It may have been after a teku restart though, teku for a while would change their p2p key every reboot, breaking the ENR. Not sure if that's still the case though, and if it would cause that error.

**potuz** 13:54
ahh ok, found trouble: submitted a transaction and then I was dropped as a peer

**potuz** 13:54
I got something to debug it seems

**potuz** 13:54
stopped finalizing here

**protolambda** 13:55
with which clients?

**potuz** 13:55
Teku+Prysm+Catalyst

**protolambda** 13:56
using the minimal config? Worth checking if prysm included all latest fixes in that build variant

**m.kalinin** 13:56
what the transaction it was?

**potuz** 13:57
1) Launched Teku pre-genesis, launched Prysm after and synced from Teku without trouble
2) Finalized for 47 epochs
3) After a transaction they diverged on a block proposed by prysm, Teku droped prysm node (it could have been the other way around, didn't run with debug logs) and stopped finalizing

**potuz** 13:57
simple transfer in `example-transaction.py` I think if it's reproducible it should be immediate to double check

**potuz** 13:57
but interesting is that not only they diverge, but also they drop the peer

**potuz** 13:58
perhaps some peer scoring mechanism is not really working here?

**m.kalinin** 13:58
it could drop the peer that sent bad block immediately

**potuz** 13:58
prysm does not accept a block from Teku and I guess it drops it
```
[2021-05-03 10:49:54]  WARN sync: Rejected block blockSlot=394 error=signature did not verify
github.com/prysmaticlabs/prysm/beacon-chain/core/helpers.init
    beacon-chain/core/helpers/signing_root.go:23
runtime.doInit
    GOROOT/src/runtime/proc.go:6265
runtime.doInit
    GOROOT/src/runtime/proc.go:6242
runtime.doInit
    GOROOT/src/runtime/proc.go:6242
runtime.doInit
    GOROOT/src/runtime/proc.go:6242
runtime.main
    GOROOT/src/runtime/proc.go:208
runtime.goexit
    GOROOT/src/runtime/asm_amd64.s:1371
```

**protolambda** 14:00
unless the fork digest is mis-configured or something, that looks like a difference in hash-tree-root, causing the signed message to be different

**protolambda** 14:00
Are you running from docker? Minimal or mainnet config?

**potuz** 14:00
minimal config, built both from source

**potuz** 14:01
<@!363800010518822915> could this be ssz issue on prysm?

**protolambda** 14:01
Using bazel? Up until a day before the testnet the hash-tree-root code had bugs, and they patched a dependency to make it work

**potuz** 14:02
that was on transactions, I am including that patch, the error then was different

**potuz** 14:02
But it may be a related or similar issue that' s why the tag to Terence

**protolambda** 14:04
It's about time we ship spec tests for merge anyway, I think that will help fix a lot of these state-transition and merkleization things. Thank you for debugging this though

**terence0083** 14:06
Thanks for the tag guys, I agree we likely have an issue with ssz HTR and that will be resolved soon once we begin spec testing. I also have the reproducible blocks and state so I will get a head start on this today

**potuz** 14:07
I just realized that being a validator in a 64 vals network is a risky business! Missed just the first few slots and the balance is 31.93 ETH 🤣

**terence0083** 14:07
Was Stkelo minimal? I thought it's mainnet

**protolambda** 14:07
This is a local testnet we were talking about

**terence0083** 14:07
Got it. But yes, likely the same issue we saw last friday

**potuz** 14:08
I'm running my own testnet with two clients <@!363800010518822915> I'm free after my bikeride today, but I think It'll take me days to get up-to-date on your branch 🙂

**protolambda** 14:10
Fyi, I'll update the multi-client script in the tutorial to fix prysm validator keys loading, and do the rayonism office-hour today, but otherwise AFK. Will work on spec tests tomorrow

**potuz** 14:12
also paths should be fixed in the tutorial for prysm running, as written, bazel has to be run within `clients/prysm` and the paths to wallets, etc. are relative to `../..`

**protolambda** 14:14
thanks, will include that in my PR

**raulj** 15:34
We'll be improving the prysm instructions this week to just use go build

**raulj** 15:34
and a make file and/or bash scripts

**potuz** 15:48
For a devnet bazel is good as it gives you reliable debugging environments. It also helps that it triggers automatic recompiling on quick changes

**raulj** 15:49
Agreed, perhaps we can offer both choices

**raulj** 15:49
we just want to minimize friction for people trying out prysm for rayonism

**protolambda** 16:44
Reminder: office hour today like every week, starting in 15 min. We did a lot last week, and we're working on spec-tests and client improvements, but if you've any questions or want to discuss new things, just hop on the call.

**lukaszrozmej** 18:13
Missed office hours. Any notes?

**protolambda** 18:24
No special notes, we had Mikhail, me and primarily end-users on the call. I'm going to reach out to those working on sharding outside of the call. Tomorrow we'll try do a pre-release of test vectors for eth2 clients. For eth1, you can review https://github.com/protolambda/mergenet-tutorial/pull/15 which should make the tutorial a whole lot more consistent, and hopefully helps you with automation of local testing.

**protolambda** 18:25
If we can get eth2 clients to run and pass the test-vector pre-release this week, we'll do a 1-week devnet start next week, same as with Steklo, but should be more stable.


### 2021-05-04

**potuz** 16:57
After fixing a timing issue on prysm I am seeing some very weird problems of catalyst forking the eth1 chain here, since this is completely out of my depth, probably better to ask here, is there something inherently wrong in trying to interop Teku + Prysm with the same eth1 endpoint? I don't mind adding Nethermind or Besu here, just wanted to have the simplest setup possible.

**protolambda** 17:05
There is an assumption that the block insertions and head changes are one after the other. I think concurrent usage should still work, but this is definitely unstable territory

**potuz** 17:08
ok, so I may be hitting this problem then... I'll see if I can run two different endpoints as well

**protolambda** 17:08
Also note that when you share an eth1 node, the latency in information is going down a lot, and you end up triggering some types of forks more easily, due to the way reorgs are, and the way legacy chain difficulty logic may affect these short forks on the catalyst side (cc <@!353136597522448385> <@!425572898787426305> )

**potuz** 17:12
in short: without changes in prysm, whenever I insert a transaction, Teku is always first to propose with it, prysm does not accept the block and the connection is severed. Prysm tries to insert the transaction several blocks after this. If I "fix"  prysm to insert the transaction as soon as it sees it, then prysm does insert the transaction at the right time, but Teku doesn't like any of prysm blocks, and moreover, as soon as prysm inserts the transaction both nodes start forking, with both eth2 nodes trying to propose the same block and the eth1 node producing blocks nearly at the same time... I say "fix"  in quotes because this may be no fix at all afterall if the problem was caused by a shared eth1 endpoint 😦

**protolambda** 17:14
<@!363800010518822915> may be able to help with Prysm here

**terence0083** 17:20
Im curious whether this work if they each have their own eth1 end point. Have you tried it? Im happy to try here as well after im done with my current task

**protolambda** 17:33
There is this PR in geth to implement more complete consensus work for eth2, and hopefully fix reorg related forking problems: https://github.com/ethereum/go-ethereum/pull/22639

**potuz** 18:28
Oh I was about to confirm <@!203220829473996800>'s observation: running with independent nodes the forks dissapear, and the dangling transactions in the mempool being picked with long delays by both clients also disappear. For anyone trying to interop different clients, hope this saves you some time, run with independent eth1 endpoints or you will see lots of false problems which are horrible to debug. I don't know how Infura and the such will be serving execution blocks to the consensus engine, but that's a different story

**schone_wizard** 21:49
Curious to hear more about the problem infura and such might face?

**ryanleeschneider** 22:11
my guess is that for the merge itself we'll end up running 1:1 eth1/eth2 nodes, just so we're running a similar topology as everyone else in case things go wrong.  longer term we're hoping we can make a proxy to sit between N beacon and M application nodes to ease our hardware footprint.  I've been swamped with other stuff so haven't been able to participate in the hackathon unfortunately.  Our ideal footprint is a small number of beacon nodes (>1 for HA) serving as a consensus layer for a large number of application nodes (where large is roughly in the double digit order or magnitude).


### 2021-05-05

**m.kalinin** 06:58
This sounds weird to me. As long as teku and prysm are building the same beacon chain fork there should not be any reorgs on execution side unless there are missed slots. Which I assume was not the case

**potuz** 09:22
Morning!, indeed you're right, but the problem is that I wanted to debug a non-smooth situation. While Teku and Prysm are building the same chain there's no problem at all. The issue here is that I wanted to debug a problem that prysm cannot verify the signature of a block when it includes  transactions. This is the actual underlying issue, but when running with one eth1 endpoint, lots of ghosts problems appeared that gave the impression that the actual bug was something else. For example I'd send the transaction, it would be always be seen first by Teku, that would propose a block, and then, over a minute later, prysm would try to include the same transaction in a different block. I spent hours trying to find where this delay was coming from, tricking prysm into proposing with that transaction as soon as it appears, but actually this apparent delay wasn't really there, it was due to a fork in eth1 caused by the separation of the eth2 chains: the transaction would stay in the mempool of one of the forks and then would be later included in the fork that prysm was following. As soon as I started running with separate nodes, it went back to being clear that the problem actually lies in the computation of the HTR of the block.

**potuz** 09:22
So the lesson learned here is that in order to debug anything we need to be running each eth2 node with its own eth1 node.

**protolambda** 09:49
https://github.com/protolambda/eth2.0-spec-tests/releases/tag/v1.1.0-alpha.4-pre1

I made an unofficial pre release with just the merge SSZ test vectors.

We're working on more complete beacon-processing Merge test coverage, see https://github.com/ethereum/eth2.0-specs/pull/2380
I think we'll make an alpha release this week with the latest Altair work, and if everything is going well, that includes those merge test vectors

**potuz** 09:56
ah those won't work for my case here 🙂 blocks without transactions are correctly encoded... I need test vectors for transactions

**protolambda** 09:56
These SSZ tests have those

**protolambda** 09:57
It randomizes the SSZ contents in many different ways

**protolambda** 09:57
The minimal config variant especially

**potuz** 09:58
I read wrong then, thought they all had the empty transaction list

**protolambda** 09:59
https://github.com/protolambda/eth2.0-spec-tests/tree/altair-alpha4-pre/tests/minimal/merge/ssz_static

**potuz** 10:00
ah nice these are different

**protolambda** 10:00
The tests were available in a PR to specs for a week already, but made a pre-release so devs can start integrating them earlier without generating the vectors themselves

**protolambda** 10:03
It essentially covers the min/max value/max length/random/chaotic contents. Serialization and hash-tree-root. Hope that uncovers bugs like that one in Prysm

**m.kalinin** 13:09
I see. It makes sense to me now, thanks for the explanation

**potuz** 19:49
Hi, has anyone tested Teku with Ninbus or lighthouse sending transactions? Or are those spec tests passing on Teku? I can now send transactions prysm --> prysm without trouble and I have no indication if the signature verification is an issue on prysm or Teku 😦

**protolambda** 19:53
<@!363800010518822915> could the above be caused by that ExecutionPayload thing, you said it would fail the SSZ test with non-empty transactions?

**raulj** 19:53
we're trying to get the merge spec tests to pass and indeed execution payloads with transactions in them fail the spec tests for us

**raulj** 19:53
working on it

**terence0083** 19:58
Yes. Very likely. We'll have a resolution soon

**potuz** 20:00
ahh you already have the tests

**potuz** 20:00
great

**raulj** 20:00
yes merge spec tests are integrated into our spectest suite now

**protolambda** 20:03
I am planning to do another spec-test pre-release today with phase0 tests ported to Merge spec. (See open PR https://github.com/ethereum/eth2.0-specs/pull/2380 )
And then there's another PR that works on execution-payload processing testing, but that will take some more time.

**protolambda** 21:50
https://github.com/protolambda/eth2.0-spec-tests/releases/tag/v1.1.0-alpha.4-pre2
New unofficial spec tests pre-release. Phase0 transition tests ported to Merge spec (+ same ssz tests as in the other pre-release earlier today).


### 2021-05-06

**paulhauner** 01:21
We've been running Rayonism from a branch of Lighthouse that's intended for spec version `v1.0.x` and IIUC those vectors are for `v1.1.x`. We're figuring out the best way for us to be able to run them, but there might be a bit of delay on our end.

**terence0083** 01:52
the `merge` related objects are branched off phase 0, not altair if that's the main concern

**paulhauner** 01:57
It turns out it was way easier than I expected. We're passing all the tests now, just need to make sure we haven't missed any new ones.

**protolambda** 01:57
Exactly. The Altair and Merge specs are still parallel. 1.1.0 prerelease is compatible with Rayonism

**paulhauner** 01:57
The differences are really just snappy and removal of some test types.

**paulhauner** 01:58
`CONFIG_NAME` is gone too

**protolambda** 01:58
We're looking to add execution payload tests. There's an example test case and addition to the operations table in the test format. Then there are more test cases in another WIP PR

**protolambda** 02:02
About config_name: I think that for the 1.1.0 release we'll revisit the config format. No breaking changes in terms of variable naming, but bundling some subset of constants to only ever be compile-time, and switchable with a single config var, instead of spelling them all out in runtime configuration.

**paulhauner** 02:05
cool

**paulhauner** 02:05
is it intentional that `CONFIG_NAME` isn't present in the alpha.4-pre2 tests?

**protolambda** 02:07
Yes

**protolambda** 02:07
It's part of the dev branch changes; removing the duplicate all together

**protolambda** 02:09
We could name the compile-time thing "preset" or "bundle" or something. The runtime chain config should really be fully configurable, and behave the same between all clients

**paulhauner** 02:09
yeah, i hear you on unifying the usage of it. just wanted to make sure the break is intentional

**paulhauner** 02:10
cause i need to deal with it to get these tests to pass

**protolambda** 02:14
I can draft a concept config spec tomorrow morning. And we can discuss on the implementer call. I want to avoid breaking changes as much as possible, but at the same time remove the pain of that config_name var (duplicate between phases, different undocumented side effects per client) and separate compile time configuration from runtime configuration. That should help testnet setup ease + Hive testing (others are working on this, and chain configuration was one of their main struggles)

**paulhauner** 02:18
I'll get our Rayonism branch to duck-type it based on slots per epoch.

**paulhauner** 02:23
We managed to pass all the tests without requiring any changes to consensus code, which was cool. I'm working on a PR now so that the new test format runs nicely with CI.

**paulhauner** 02:24
No need to update our docker image, really.

**lukaszrozmej** 07:33
We were debating internally in Nethermind if we can run eth2:eth1 nodes in n:m ratio instead of 1:1 and we think we can. The only thing we would need to change is to spin up BlockTree per eth2 client and later differentiate them in API (merge API as well as standard JSON RPC API). They could share block, receipt and state database (with each having their own block tree, thus head, thus state root). One more thing to extend would be transaction pool which can be shared only partially, but that's not that big of a deal.

The only problem if eth2 clients would branch a lot our Databases would be bigger than in 1:1 to accomodate all the variations.

**lukaszrozmej** 07:37
this currently isn't a priority for us, but we might implement it before or after the merge if there is demand


### 2021-05-07

**schone_wizard** 04:01
its relatively quiet in here and on the rayonism github page, wondering how the efforts towards a testnet are coming along? this is out of sheer curiosity (and excitedness) i appreciate how busy everybody is and isn't meant in any way as criticism

**protolambda** 04:08
Office hour today again, same time as every week. About 5 hours from now

**protolambda** 04:11
<@489217181104734219> the spec is stable, test vectors are there and first clients are passing them, there's just not that much news. We plan to do another devnet next week, maybe more active then.

**schone_wizard** 04:41
<@!203220829473996800> thank you for responding, but what does that mean for the overall effort of 'the merge'? does it just work out of the box? is there much more to research? to code?

**terence0083** 06:17
Won't be able to join office hour, it's getting late here. Update from us: ran ssz spec tests and discovered an unsupported case in the fssz library. Opened an tracking issue. Working on sharding, block processing is done, epoch processing is next, then networking

**m.kalinin** 07:21
It is definitely more. First, transition process (a.k.a. docking). We need to figure it out, code and try in test/dev nets. Second, sync algorithms; design work is already happening, then implementation and testing. Block proposal optimisation techniques, communication channel protocol, whether it will be JSON-RPC or REST; user's JSON-RPC modifications (add finalized block method). Writing concrete EIPs that describe execution layer modifications. Solving `BLOCKHASH` randomness problem. Multiple rounds of various kind of testing. Chain tools, get evidence that they work. Infrastructure update, the main question is how block explorers will look like.

This is just off the top of my head. If I open the mindmap I can drop more items here.

**m.kalinin** 07:22
But for now, we focus on Rayonism which is focused on the core of the merge. And then iterate from the results of it.

**m.kalinin** 07:23
great! I am very happy to hear that you have started your sharding journey

**tersec** 09:02
test vectors were helpful -- Nimbus passes them fine

**potuz** 10:59
<@425572898787426305> why is it a main question how explorers will look like? I would have expected this one to be simple: essentially add an execution payload viewer to the current block tab of beaconcha.in, keep eth1 explorers essentially how they are now. So you'd look for blocks in one and transactions in the others

**protolambda** 11:01
<@!755590043632140352> We're working on something like that already (thanks <@!514429265001971732> for getting me started). Running and coupling two explorers is not that easy though. Long-term it may look something like that. Short-term we'll just try to present execution payload contents in a minimal way, to avoid the extra eth1 explorer complexity.

**potuz** 11:05
But beaconcha.in already links to etherscan, it seems to me that on the long term linking transactions to etherscan or an eth 1 explorer is the way, but in the short term I would have expected to see a link to the execution block

**protolambda** 11:06
We can run two separate explorers, and embed the page of one into the other (or link it), but I'm afraid it will face inconsistencies, delays between indexing the block on one or the other, etc.

**protolambda** 11:07
Long-term I'd like to see the two explorer types integrate more closely

**protolambda** 11:08
Short term I think we can replicate the core functionality directly in the eth2 explorer (And we need to index the basic minimal payload data like the block hash anyway, or else we can't even link to an external explorer)

**potuz** 11:10
Ok this makes sense to me. Although also beaconcha.in currently does report data in one state and then changes it on the fly when it becomes available: eg attestations are declared missing after some time and then reported when they are seen in a block. This also changes the corresponding links. So something similar seems doable: render the execution payload and then later when it appears in an ex1 explorer link to it

**tersec** 11:12
Presumably once the branding merges along with the chains, it'll be less viable to communicate with the general Ethereum-using public why a website is a "consensus-layer" browser but not an "execution-layer" browser and vice versa.

**jgm** 11:19
These are two different use cases, though.  An end user should have no interest in what's going on with the consensus side of things.

**tersec** 11:20
I doubt most eth1 users care deeply about the mempool, but etherscan shows it anyway

**protolambda** 11:21
Quick notes from rayonism office hour call:
- Discussed this explorer work (I'm picking it async, prototyping something for next devnet)
- Discusssed some sharding block-timing and propagation things
- A rough time for next devnet. Setup nodes on Tue, start chain on Wed next week.

Regarding the next devnet:
- I have more confidence in it now that we have spec tests + previous devnet experience
- Mostly the same setup and automation and everything as before, it works
- We'll do the mnemonic distribution again, same teams and size. We may even re-use the same keys. If anyone likes to change anything, let me know. More on this next week.
- We need a network name. The Rayonism cats painting from earlier name brainstorming was kind of playful, I suggest referencing it in devnet 2. Not sure how to call it though
- We'll publish testnet config and genesis data etc. around Monday
- The Prysm SSZ bug is the last known interop problem, but there are still many code improvements to make.
- The intention of this devnet is to finalize, get a few days, up to a week, of testing done, to prepare for testnet 3.
- Just after the end of the hackathon, ~2 weeks from now, I think we should try launch another more public long-running testnet, against which we can work on Eth1 sync tests etc.
- Feedback welcome

**jgm** 11:23
I'd be wary of increasing the requirements for an explorer to be useful.  chaind already takes up significant storage just tracking stuff like validator balances and attestation results, so expecting a significant amount of additional data in it will reduce the ability for people to fire it up, obtain data to analyze, etc.

**potuz** 11:37
<@!203220829473996800> if you use the same keys I don't need to beg Raul again for one 🙂

**protolambda** 11:47
<@!755590043632140352> haha, you're welcome to get some keys of your own too, I appreciate your debugging help so far

**m.kalinin** 11:53
Sorry, explorers are rather an _obvious_ example than the _main_ thing of the infra that undergoes changes and is expected to pass through the testing cycle. UI/UX is only a part of the question, the other part is its backend with caveats that Proto has already mentioned.

**m.kalinin** 11:55
Right, being sure that the block is valid from consensus standpoint is pretty enough for the end user. While staker needs to see other info including transaction fees it got from a block it proposed.

**schone_wizard** 13:49
sincerely appreciate the thorough response! sorry i was sleeping when you responded

**m.kalinin** 13:52
you're always welcome!

**potuz** 14:31
do you think it'd be possible to have the faucet running in the next testnet. I don't expect to have consensus issues, at least we can check this locally before Monday if we interop a few clients and they follow the same chain. I expect that at least Teku, prysm and LH follow the same chain paired with Geth after the transactions issue on prysm is resolved. It would be good to test non-trivial execution payloads in the next testnet. I originally thought that I didn't care about having or not eth, since I can always wait for a block to be produced. But we will not be getting any Tx fees if the blocks are empty 🙂

**protolambda** 16:24
<@755590043632140352> give me your testnet eth address, and I'll put it into the testnet genesis allocation

**potuz** 16:25
Right now like this
[attachment: 20210507_132447.jpg]

**potuz** 16:25
In a couple of hours I'll send it

**m.kalinin** 17:13
hahaha, nice shot!

**potuz** 18:02
Thanks <@!203220829473996800>, hope I did this one right:
```
0xeaC2D833a9f69f81e6D650c753AaB48865B3512C
```
<@!425572898787426305> my portrait wasn't so nice at the end of that exercise 😉

**potuz** 18:15
Another question: is there any strong reason to keep ETH1_FOLLOW_DISTANCE so high for the short testnets?

**schone_wizard** 19:51
<@!203220829473996800> the address on the goerli network?

**potuz** 20:01
most probably we'll use chain id 702

**schone_wizard** 20:29
so just generate an address/account on that chain ID with my geth-catalyst? <@!203220829473996800> <@!755590043632140352>

**potuz** 21:46
<@!203220829473996800> in your new "build and run from source" version of the tutorial you forgot to add the "run"  part for geth: init the chain and run the client.

**potuz** 22:15
Also the keystore generation is still not quite right for prysm, it requires you move `all_accounts.keystore.json` to `prysm/direct/accounts`

**schone_wizard** 23:02
<@!203220829473996800> my address ``0x6Fa552cA51EFDfb1Dd3251f640212bdf02b31553``


### 2021-05-08

**philcares** 06:11
I suggest **bluerider** as testnet name. The paintings of this art movement remind me of rayonism in combination with nature. Check here: https://en.wikipedia.org/wiki/Der_Blaue_Reiter and check the paintings of Franz Marc

**protolambda** 17:10
About Rayonism, tentative planning, and about the next devnet:
- Next devnet name: **bluerider**
- Today: experimenting with shard-node implementation
- Sunday: I'll publish bluerider network configs and genesis data
- Monday: office hour at 17:00 UTC, we can discuss any testnet questions. *Get started now if you didn't successfully run validators last devnet.*
- Tuesday: setup day, get peers, coordinate etc.
- Wednesday: Genesis (shall we do 12pm (noon) UTC again?)
- Thu: Merge implementers call, discuss merge-transition work and more.
- Fri: office hour at 9:00 UTC, discuss syncing/eth1-polishing implementation approach
- Weekend: we'll keep it running hands-free
- Mon next week: decide on devnet shutdown, and plan final Rayonism longer running testnet, **nocturne**
- Final testnet, runs post-hackathon: same deployment, but time for eth1 to experiment with network layer / sync updates.
- Post-hackathon: shift focus to Altair, London. Some prepare for Merge transition work, and some continue with Sharding.

**terence0083** 21:00
We have resolved the ssz issue. Both mainnet and minimal ssz tests are passing. I don't think there's any blockers on our end

**potuz** 21:30
Just a headsup: I am running Teku + Prysm locally. Transactions work after the fix on the ssz, but I sent a few deposits and the nodes are not seeing them

**potuz** 21:31
I haven't had time to debug this further, will try tomorrow, but just wanted to let you know that we may have trouble onboarding new validators on bluerider

**potuz** 21:32
I may have made a mistake in my script to send the deposits, but I doubt it, I've used the exact same method that I used to send my own deposit to mainnet

**potuz** 21:32
The contract address reports the right balance, so the ether went there, haven't checked if the signature renders valid there

**potuz** 21:36
Correction: Teku did see the deposits, prysm doesn't <@!363800010518822915>

**potuz** 21:38
Ohh much later I started getting these errors:
```
2021-05-08 18:37:41] ERROR validator: Failed to request block from beacon node blockSlot=6557 error=rpc error: code = Internal desc = Could not compute state root: could not calculate state root at slot 6556: could not process block: could not process block operation: could not verify operation lengths: expected state.deposit_index 3 <= eth1data.deposit_count 0 pubKey=0x82589fc69b6e
```

**potuz** 21:38
Will move this to the prysm debugging discord

**potuz** 22:00
Cheers to democracy on a bipartisan blockchain: Eventually Teku got a majority period and the validators were onboarded! That error up there is prysm that couldn't execute that state transition, but the network continues finalizing, so this bug may not bother even validator inclusion


### 2021-05-09

**protolambda** 12:11
[attachment: unknown.png]

**protolambda** 12:13
Running a local testnet with:
- Block Explorer
- Fork monitor
- Bootnode
- Consensus nodes: Prysm+Teku+Lighthouse
- Execution nodes: Geth+Nethermind+Besu

And would add Nimbus, but local testnet configuration there is still a problem, although they did great on Steklo devnet

**potuz** 12:42
There are two issues that slightly worry me for bluerider: Discovery and deposits. I feel that neither is being tested actively. Discovery is throwing some weird errors when using external enrs but works fine locally. Deposits are not being seen by prysm

**protolambda** 12:43
Before anyone asks; that genesis attestation performance dip seems mostly due to the nodes just getting peered on all subnets. The whole thing is fully automated, everything launches during a 60 second genesis delay 😂

**protolambda** 12:44
<@!755590043632140352> Same, but we can't fix everything at the same time. I'd rather get some more tooling + eyes on specific unresolved issues, and then give it a second try. And with tooling I mean a working block explorer to browse blocks easily.

**schone_wizard** 14:11
Isnt Beaconchain.in code on GitHub? Can’t we modify whatever is needed to use for this purpose?

**butta** 14:14
yes, you can find the repo in the footer

**schone_wizard** 14:16
<@203220829473996800> what needs to be changed to have <@!97774605351010304>’s code work with our trials

**schone_wizard** 14:21
I can try to take a stab at setting it up, but if changes are needed i am not sure what they are..

**.vbuterin** 18:12
Nice work!!

**protolambda** 20:23
<@489217181104734219> it's not just Butta, thank Peter, Patrick, Stefan and others from bitfly + more contributors for the code as well :)

**protolambda** 20:27
Planning to change the indexing and DB to track the execution payload data, but didn't have the time for that today yet, maybe later.

**protolambda** 20:28
Will put together configs for the testnet soon

**schone_wizard** 20:29
<@!203220829473996800> if you need help i'm more than willing to help setting the server up

**schone_wizard** 20:29
i can't make the changes alone cuz i don't understand much in the new spec or what you want to show there, but i can def help if you want another hand

**protolambda** 20:35
Credits to the client teams

**protolambda** 20:43
<@489217181104734219> No worries, I'll manage, I already automated setting up servers and deploying clients for this merge work. The best thing you can do if you want to help is to just try and run things, break them (try transactions, deposits, etc) or build new things on top of them (e.g. try running a local testnet with the merge-tutorial automation, and attach the Faucet thing to it, or build something with the client APIs)

**schone_wizard** 21:08
How can I get a validator running on blue raider ? I pasted my catalyst address above

**schone_wizard** 21:08
(Once it launches on Wednesday)


### 2021-05-10

**schone_wizard** 00:11
<@!361447803194441738> why do i keep getting the following error when trying to run my own mergenet with the latest rayonism branch ``The loaded config is not compatible with the mainnet spec`` even tho i've compiled with the correct feature

**schone_wizard** 00:11
```$ lighthouse --version                                                       

Lighthouse v1.3.0-b389eb5
BLS Library: blst-portable
Specs: mainnet (true), minimal (true), v0.12.3 (false)```

**protolambda** 00:12
<@!489217181104734219> , try the very latest rayonism branch. I made some fixes to make it work earlier today, it was recognizing the config incorrectly

**schone_wizard** 00:13
let me try pulling again

**protolambda** 00:13
see https://github.com/sigp/lighthouse/pull/2337

**schone_wizard** 00:14
funny i pulled before i started but i see now, this just got merge half an hour ago

**schone_wizard** 00:14
let me recompile and try again

**schone_wizard** 00:21
okay that seems to do the trick

**schone_wizard** 00:21
do i need to specify any bootnodes for my own node alone in a mergenet?

**schone_wizard** 00:22
now if only i can figure out how to get my catalyst to be considered 'synced'...

**schone_wizard** 00:23
for some reason the bn thinks my eth1 node is TooFarBehind?

**protolambda** 00:25
Not enough information to debug that from chat, I recommend you just try the automated testnet setup; https://github.com/protolambda/mergenet-tutorial/blob/master/run_multiclient_docker.sh

**schone_wizard** 00:28
is it possible to run this net locally with just one node? or are multiple ones required?

**schone_wizard** 00:29
these are the errors im getting btw

**schone_wizard** 00:29
```May 09 20:23:07.673 CRIT Couldn't connect to any eth1 node. Please ensure that you have an eth1 http server running locally on http://localhost:8545 or specify one or more (remote) endpoints using `--eth1-endpoints <COMMA-SEPARATED-SERVER-ADDRESSES>`. Also ensure that `eth` and `net` apis are enabled on the eth1 http server, warning: BLOCK PROPOSALS WILL FAIL WITHOUT VALID, SYNCED ETH1 CONNECTION, service: eth1_rpc

May 09 20:23:07.673 ERRO Failed to update eth1 cache             error: Failed to update Eth1 service: "All fallback errored: http://localhost:8545/ => EndpointError(FarBehind)", retry_millis: 7000, service: eth1_rpc```

**protolambda** 00:31
Looks like some setup error, but it's hopeless to debug without log access etc. Just try to restart the testnet and ensure the nodes are configured correctly. Using the automated approach probably saves you a lot of trouble

**schone_wizard** 00:32
let me ask you this, what exactly is the beacon node looking for? isn't eth1 supposed to be execution only?

**schone_wizard** 00:33
in order to debug i'd have to understand what i'm doing here and i'm thoroughly confused as to what the beacon node is even looking for on that eth1 node

**protolambda** 00:36
Pre-merge the Eth2 node already has expectations of the eth1 node to not be out of sync. Some of those assumptions are probably lingering in the codebase, causing that error on some sync edge case, for whatever local-setup reason the nodes are not synced already.

**schone_wizard** 00:41
i guess i had two errors in my setup, 1) the timestamp i've put was without the inclusion of the genesis_delay and 2) i've passed that time by a little while...

**schone_wizard** 00:41
so now that i've tweaked that and regenerated the config files it seems to be working

**schone_wizard** 00:43
going back to my original question, is this possible to test with only one node, or do I need to set up 2 nodes at least and a bootnode for them to find eachother?

**potuz** 00:49
You can test with only one node

**potuz** 00:50
It can run several validators if you submit transactions some validator will publish it in a block and another will pick it up

**potuz** 00:52
But given that we are just a few days ahead of a larger testnet it would be useful to interop different client combinations to find possible bugs that will prevent the devnet from launching Wednesday. I'm seeing prysm voting on the genesis hash for eth1 data even after deposits are coming in for example.

**schone_wizard** 00:53
so far i cant even get one single node to work ... so i might not be a great contributor of finding bugs

**schone_wizard** 00:53
but speaking of what does this error mean about my setup

**schone_wizard** 00:57
```May 09 20:57:35.088 CRIT Error whilst producing block            message: All endpoints failed http://127.0.0.1:4001/ => RequestFailed("Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 500, message: \"UNHANDLED_ERROR: Eth1ChainError(UnableToGetExecutionPayload(\\\"FallbackError(AllErrored([GetExecutionPayloadFailed(\\\\\\\"Eth1 node returned error: {\\\\\\\\\\\\\\\"code\\\\\\\\\\\\\\\":-32000,\\\\\\\\\\\\\\\"message\\\\\\\\\\\\\\\":\\\\\\\\\\\\\\\"cannot assemble block with unknown parent 0x391b4413903b72d6750ae908664edbf024e3ae6b2eae3b1b0866b38afd99c7c6\\\\\\\\\\\\\\\"}\\\\\\\")]))\\\"))\", stacktraces: [] })"), service: block```

**protolambda** 01:02
Looks like either the eth1 node is out of sync, or has the wrong database contents (previous testnet, misconfigured, whatever).

**schone_wizard** 01:03
okay ill try wiping the directory and starting from scratch once more

**schone_wizard** 01:11
i think its looking healthier now... but ill find out shortly once i reach genesis

**schone_wizard** 01:12
if i get this working, i can probably bring up prysm as well and play around with it tomorrow trying to create transactions and such

**schone_wizard** 01:12
(I hope)

**schone_wizard** 01:15
i think something is still wrong with my eth1 data, since the bn process thinks it's not synced...

**schone_wizard** 01:16
tho it seems like i am able to publish blocks now successfully... so i'm a bit confused

**schone_wizard** 01:16
i guess it shows that error before genesis? is that normal? and then after genesis all is well?

**protolambda** 01:17
[attachment: unknown.png]

**protolambda** 01:17
Forked the explorer and added Execution payloads + Transactions to the exporter, DB model, and template engine

**potuz** 01:26
Fantastic work <@203220829473996800>

**schone_wizard** 01:27
i have to say seeing my single node network producing blocks utilizing the execution layer is making me giddy in the same way seeing the initial testnets of eth2 did almost a year ago

**schone_wizard** 01:28
all of this is crazy exciting

**schone_wizard** 01:55
anybody know why Prysm error would occur:

**schone_wizard** 01:55
``[2021-05-09 21:55:28] ERROR main: could not load genesis from file: incorrect size``

**schone_wizard** 01:55
given that i use the same genesis.ssz file successfully with my lighthouse node

**schone_wizard** 01:59
this is with the latest head on the 'merge' branch

**schone_wizard** 02:02
okay nevermind, forgot the ``--define=ssz=minimal``

**schone_wizard** 02:07
does lighthouse boot_node work properly in the context of mergenet?

**schone_wizard** 02:07
or should i use prysm's implementation?

**protolambda** 02:27
The tutorial repo uses a stand-alone bootnode; https://github.com/protolambda/eth2-bootnode
But any discv5 bootnode util should work, just make sure to configure the right IPs and port numbers

**protolambda** 02:28
Fixing a bug in Besu where it can't parse the newBlock input with transactions payload. Seeing issues when coupled with Lighthouse as well as with Teku

**protolambda** 03:41
https://github.com/hyperledger/besu/pull/2257
Besu fixed, transactions seem to work everywhere now

**bridge-bot** 04:27
<protolambda> Does the discord bridge still work? Latest messages are missing

**protolambda** 04:27
Echo

**bridge-bot** 04:27
<protolambda> Discord->telegram = broken
Telegram->discord = works

**bridge-bot** 04:27
<terencechain> Looks like we cant go Discord -> TG, but the other way works

**protolambda** 04:29
and now completely broken?

**butta** 04:48
♥️

**protolambda** 05:31
I think we may want to adjust the testnet planning: the original hackathon timeframe is coming to an end, and we only have enough time for one devnet, starting this week. After that, I think we should address the consensus API separation from json RPC, and transaction propagation. And we need to make sure we have priorities with Altair, Merge-transition and London all figured out. We could start a 3rd for users soon after, but it's probably too early.
What do the client devs think? We have Rayonism office hour at 5pm UTC to discuss, and the Merge implementers call is this Thursday

**m.kalinin** 09:14
<@!203220829473996800> fantastic work! ❤️

**m.kalinin** 09:15
I was going to add the RPC question to the agenda for the merge call this week -- it's time to open this can of warms. Happy to discuss further testnets there as well 👍

**potuz** 10:36
I am planning to fill the "TODO"  on how to create deposits in the tutorial repo. Question for clients that I haven't tested: if I just add the keystores in the right directory and relaunch the validator client, do they get picked up? or the keys need to be imported explicitly? the latter will require me reading hte documentation of each client and trying before 🤣

**protolambda** 11:17
<@755590043632140352> no explicit import, but it's not the standard way. Some clients like lighthouse require you to start with a CLI flag that tells it's safe. If you run multiple mainnet validators and move them around, it's not recommended to do it this way. But if you're just quickly testing with many validators, without moving them, it's fine

**potuz** 11:19
Oh ok, so it's going to be client dependent. I'll write then a command to create the deposit data, another to submit the deposits and then instruct the clients to import the accounts explicitly

**protolambda** 11:21
Then I think we should call the testnet of this week **nocturne** (after that Rayonist paining, like discussed before), essentially the last devnet of Rayonism. And we'll keep going afterwards, but will coordinate with other priorities + long term Merge design. We need to focus on the path to production eventually :)

**m.kalinin** 11:23
Don't you want to expand Rayonism and make it go beyond hackathon timeframes?

**protolambda** 11:24
I mean, I do want to switch to a more production focused mode of operation for the merge, in 2 weeks from now. But I'll keep working on Sharding, which is in a different stage of development

**protolambda** 11:25
We can call it Post-Rayonism ;)

**potuz** 11:27
Just my two cents: if on Wednesday there are no issues and the devnet goes smoothly, finalizing/peering processing deposits+transactions. I'd say is a good idea to just launch a larger testnet soon afterwards. But if any glitch is found I think coredevs will be wasting time doing customer support of curious users that will be having setup issues, with no value to debugging

**protolambda** 11:28
I have started on a shard-node prototype implementation, but get distracted with the Merge all the time (not a bad thing now, but going forward it's Sharding that needs a prototype push, the Merge is now already much closer than it was before)

**paulj** 11:31
bridge is fixed, sorry about the interruption.

**bridge-bot** 11:34
<protolambda> Hello from telegram

**m.kalinin** 11:43
this is actually could be a good name for the long running testnet

**tersec** 11:56
are merge test vectors beyond the SSZ merkleizations going to come out as part of v1.1.0-alpha.4 (vs alpha.4-pre1) before Wednesday?

**protolambda** 12:29
<@!654267572107083777> all the phase0 vectors (attestation processing, rewards calculations, etc. etc.) are already provided as part of `-pre2` (there's a second pre-release already!). The only thing that's missing is testing of execution payload processing itself, and more block integration-like tests. See https://github.com/ethereum/eth2.0-specs/pull/2385 for progress on that

**tersec** 12:31
<@!203220829473996800> ah great, will verify that works in advance then

**protolambda** 14:29
Reminder: rayonism-office hour call in 2.5 hours from now. We'll discuss testnet configuration, iterate on the planning from above chat a bit, and try resolve any issues for the devnet this week (it's looking good so far with latest client fixes though).

**schone_wizard** 15:06
alright, so starting from scratch again i achieved success, got prysm+lighthouse validating on my local mergenet

**schone_wizard** 15:06
each with 32 validators

**schone_wizard** 15:06
using the lighthouse boot_node implementation as the coordinator for p2p

**schone_wizard** 15:08
weirdly enough i do get this error from lighthouse boot_node, but it still works:

**schone_wizard** 15:08
```May 10 10:50:14.580 DEBG NodeId unknown, requesting ENR. Node: 0x853f..ab84, addr: 127.0.0.1:9001```

**schone_wizard** 15:08
and i get this for both prysm and lighthouse beacon nodes...

**schone_wizard** 15:08
and ultimately it results in this:

**schone_wizard** 15:08
```May 10 11:08:32.463 DEBG Dropped unsolicited packet from banned src: 127.0.0.1:9001```

**schone_wizard** 15:08
thats the ligthhouse node... not sure why it becomes banner by the boot node

**schone_wizard** 15:09
maybe a bug?

**schone_wizard** 15:20
well it was nice while it lasted... after a little bit, the two nodes for some reason disconnected from one another and because of how my boot node is behaving, they're not 'finding' each other again... not sure why

**protolambda** 15:47
Everyone who likes to run validators on the devnet: please DM and I'll allocate some in the genesis state for you, up to 512 per machine you can run.

I'm allocating 2048 per client team that participated in Steklo, same mnemonics. And then <@755590043632140352> gets some too, and <@132497957135187968> maybe again?

I'll publish testnet configs after the Rayonism call, so please let me know in the next 3h, if you didn't already. I'll allocate 1024 to split between anyone who hasn't already reserved some.

**schone_wizard** 15:54
and <@!489217181104734219> ?

**schone_wizard** 15:55
i'd like to run some validators myself

**potuz** 15:59
thanks I'd like to run some, will be splitting them among prysm, Teku and Lighthouse, If I get time I'll add Nethermind to the mix, currently I'm only building catalyst.

**dkdkdkdkdkdk** 16:00
sure

**schone_wizard** 16:01
<@!361447803194441738> or <@!602753420033785856> are you around to shed some light on the boot node problems i was seeing?

**potuz** 16:02
<@!203220829473996800> I think the easiest way to do the TODO about deposits for the tutorial, in a client independent way is to simply add a note at the beginning, before running your `eth2-val-tools keystores`  to simply generate more keys than the validator count at genesis in case you are planning to add deposits. This way they are already included in the clients, I can just grab those keys and generate the deposit data and submit the transactions on the fly. Will add that script. This saves us from writing another client dependent section. Would this be acceptable?

**protolambda** 16:04
Sure, that works.

**protolambda** 16:04
Afk now, but DM for keys and I'll get back to everyone later

**protolambda** 16:07
Same applies to eth1 addresses. DM me an address and I'll allocate 10K devnet eth to mess around with.

**potuz** 16:23
Just a quick comment: perhaps we should limit the number of keys that people like me are getting, or at least have some control over what clients we will be running. The EF and core teams have mostly a well distributed set of client combinations. We risk getting more weight on a client if the number of keys run by regular users is comparable to teams. In my own local network here I am seeing prysm stuck voting for the hash at slot 0 on all proposals, even after deposits are included and activated. So if we concentrate for example on prysm I'd expect  that we won' t onboard new validators.

**protolambda** 16:49
Hmm, Think I may allocate keys in multiples of 12, to encourage users to try split evenly (e.g. all 4 consensus clients with their execution client choice, or full 12 combis like me)

**potuz** 17:33
I spent a couple of minutes trying to figure out how to listen to the call and I can't for some reason, so I'll continue writing how to generate deposits

**dkdkdkdkdkdk** 17:34
have you tried clicking on rayonism-calls?

**potuz** 17:35
yeah, I'm supposed to be listening, but there's no sound, probably some weird configuration on my part

**potuz** 17:42
Ohh I know what it is 🙂 I'm blocking every single RTC packet on this computer

**potuz** 17:43
Ohhh I just managed to get in and proto is closing the call 🙂

**trent_vanepps** 17:43
i had the same issue, I am using an external screen and I think discord defaults to that for some reason

**trent_vanepps** 17:45
now's your chance to jump in!

**trent_vanepps** 17:46
is there a reason you use "Stages" instead of regular voice channels <@!203220829473996800>? or would the sound issue persist in both?

**potuz** 17:47
ok, so I managed to listen that genesis is set for noon UTC wed and that terence won' t be there

**potuz** 17:47
it may be late for Nishant and I know Raul won't be there

**terence0083** 17:48
Noon UTC is fine with me. 5am is not bad. I made it last time

**potuz** 17:49
🙂

**protolambda** 18:47
PSA: allocating 2400 validators per client team, instead of 2048. Divides by 12 nicely for even client distribution

**protolambda** 18:49
And will fill the first 10 eth1 accounts, of those same team validator mnemonics, with devnet ETH

**dkdkdkdkdkdk** 18:50
so no need to DM you an address?

**protolambda** 18:51
I'll add any addresses that were DM'ed to me already, no problem. Happy to add more addresses if you want, just let me know in DM

**protolambda** 18:52
You should be able to import your validator mnemonic into metamask, set chain ID 702, and your own devnet eth1 RPC, and you can make transactions

**protolambda** 19:32
https://github.com/protolambda/nocturne

**protolambda** 19:32
Testnet configs are here

**protolambda** 19:32
Bootnodes list is not filled yet

**protolambda** 19:32
Will work on that now, spinning up all 12 combis again

**schone_wizard** 19:45
nocturne in the end? not blue raider?

**schone_wizard** 19:45
(sorry if i missed this on the call today)

**protolambda** 19:51
Yep, this will be the last devnet, ending the hackathon phase, so we're using the "dusk" inspired name. After this we're moving on to Altair work, Merge API and transition improvements, and then we'll start on bigger Merge testnets when the clients are ready again. Meanwhile though, in post-rayonism we can keep experimenting: we still plan to run sharding and a withdrawals proof of concept.

**protolambda** 19:53
In other news: I have a suspicion of what caused the bootnode problems previously. I had IPv4 open, but IPv6 closed on the bootnode, and there were recent changes in the discv5 of Geth to handle IPv6 differently, so that may have caused some problems. I'm opening up IPv6 this time, as well as filling the bootnode list with many more different nodes.

**schone_wizard** 19:56
now just to make sure i'm setting up right, the catalyst nodes are still stand alone in nocturne right? not peering with one another

**protolambda** 19:57
yup, although we might try peer some of the eth1 nodes later on for fun, to get the tx propagation working

**schone_wizard** 19:58
cool! i wouldn't mind trying that too

**potuz** 20:01
Already running here, when there's an enr to connect please let us know.

**potuz** 20:03
On Prysm:
```
[2021-05-10 17:01:52]  INFO slotutil: 39h59m7s until chain genesis genesisStateRoot=e05290e628863a923487a1442c962e210f48ff7e63cafdbf4b2120d7aabbc0c4 genesisTime=2021-05-12 09:00:00 -0300 -03 genesisValidators=20200
```
On Teku:
```
16:59:10.874 INFO  - Loaded initial state at epoch 0 (state root = 0xe05290e628863a923487a1442c962e210f48ff7e63cafdbf4b2120d7aabbc0c4, block root = 0xa175e0b8b7fa38cd5c20da8e23ab2192d814b2d753da3b1c79ce9bf982661776, block slot = 0).
```
Still setting up Lighthouse

**schone_wizard** 20:29
is there anybody in this channel that works on/contributes to Metamask?

**schone_wizard** 20:29
there seems to be some UI problem when pointing my metamask to catalyst

**protolambda** 20:35
**PSA**: client devs, your mnemonic for the rayonism testnet is **the same** as last time, use **the first 2400 accounts**. DM if you have trouble or questions. You should be able to find your pubkeys in the `/tranches` directory in the testnet config repo. See https://github.com/protolambda/nocturne/tree/master/tranches
<@!524738020033691659> <@!361447803194441738> <@!363800010518822915> <@!553610810652622860> <@!425572898787426305> <@!628018527470616606>

**tersec** 21:02
Nimbus passes the pre2 SSZ tests

**protolambda** 21:33
PSA: I messed up, included one mnemonic for the extra-reserve validators twice, so I think the genesis state contains some duplicate validators

**protolambda** 21:33
This affects all configs and state 😦

**protolambda** 21:34
I'll publish new configs. Sorry for everyone who jumped on top of the configs in the first hour since publishing, hope damage is limited, and people can just wipe their DB, update configs, and restart

**protolambda** 21:34
No changed necessary on validator clients

**protolambda** 21:36
<@!755590043632140352> sorry 😅

**protolambda** 21:44
Updated the configs repo. See https://github.com/protolambda/nocturne/commit/1f9003379a8207d538d88dc39ca99b5d630e6b39 for changes. If you configured your node: 1. stop it, 2. wipe the DB, 3. replace the configs and genesis.ssz, 4. start back up, 5. check if your logs contain block hash or state roots that match the info in the readme of the nocture configs repo. Sorry for the trouble to all super early users.

**potuz** 21:50
oops

**potuz** 21:50
was going to send you my enr

**protolambda** 23:13
https://github.com/protolambda/nocturne/blob/master/bootnodes.txt
Bootnodes list is here, all peered up, connections should work fine

**protolambda** 23:13
Adding more to the list soon. Currently have 3x (teku, prysm, lighthouse) on there. Nimbus left to go

**protolambda** 23:54
https://fork.nocturne.rayonism.io/
Fork monitor is up and running


### 2021-05-11

**potuz** 00:00
Nice touch the negative epoch!

**potuz** 00:03
I'm well peered, 14 on each node, but interestingly, none of my outbound connection is to a prysm node

**potuz** 00:03
and I put your prysm bootnodes explicitly there on both

**paulhauner** 00:16
Sorry, not sure what's going on here. These testnets are pretty hacky and there's limited value in going into depth in discovery issues atm.

**schone_wizard** 01:05
fair enough, thanks for the reply!

**potuz** 01:37
discovery is a mistery to me: I am running two nodes currently, peered both with the 14 peers that are in the network. Prysm's is connected all to outbound connections. Teku has 4 outbound and the rest inbound

**potuz** 02:10
Minor comment: the fork monitor still reports "network: steklo"

**protolambda** 02:15
Ah thanks

**protolambda** 02:16
Are you using docker? If you don't use `--net host`, then you need to create separate port mappings for UDP, to cover discovery

**potuz** 02:17
Nope, I'm building both Teku and prysm from source

**potuz** 02:17
And I do have separate mappings at my router and have both ports exposed

**potuz** 02:18
Also the fact that I'm not connecting to a single prysm node is telling

**potuz** 02:18
You have some bootnodes that are prysm

**paulhauner** 02:19
I'm bringing our Lighthouse nodes online now. So far I see 18 peers.

**protolambda** 02:20
Note that prysm has a different UDP port than TCP port, maybe that's wrong in your firewall or port forwarding?

**potuz** 02:22
Ah nice I'm at 18 as well now

**potuz** 02:22
Nope, it's correctly mapped there. I use prysm as my eth2 client in mainnet as well

**protolambda** 02:25
https://nocturne.rayonism.io/
Explorer is up

**terence0083** 03:25
Our setup is looking good to go. 19 peers at this moment

**paulhauner** 08:25
Sigma Prime validators are also ready to go. We're running:

- Lighthouse/Nethermind (x2)
- Lighthouse/Besu
- LIghthouse/Catalyst

I'm using basically the same scripts to start all the execution clients as I did in Steklo (but with Nocturne configs and the latest docker images). Things *seem* to be working and happy, but I would appreciate a heads up if there's any major changes.

**m.kalinin** 09:08
FYI, I have recently added `latest_execution_payload_header` to the `BeaconState` API schema in Teku. It only affects endpoints like `/eth/v1/debug/beacon/states/{stateId}` and might be useful for debug purposes. Docker image is also updated. Sorry for late update, I have almost forgot to do that. 

**Note:** If you already have your Teku nodes up and running there is no value in restarting it with a newer version. I'll run latest version and will be able to grab this info if required.

**m.kalinin** 09:09
I don't think there are any changes on the execution clients side except for bug fixes. So, I'd assume it just works as in the previous run

**m.kalinin** 09:12
I am going to setup nodes for Nocturne later today. Will drop a message here once ready

**zahary.** 09:49
What is the expected result of executing the `net_version()` RPC against a properly configured Nocturne Catalyst node? We've bumped our Geth commit and it seems now Geth is returning "1" (mainnet), while the previous version was returning "5" (goerli). Both seem potentially wrong considering that the chain id is "702"

**potuz** 09:53
getting lots of peers trying to connect with a wrong configuration: 
```
[2021-05-11 06:52:49] DEBUG sync: Invalid status message from peer error=wrong fork digest version handler=status peer=16Uiu2HAmQpwygp3PMoKH1N4QPVSU2yxxMjYEWrkH7B6VLKkAd28X
```

**potuz** 09:54
correction: lots of connections from the same peer

**protolambda** 09:56
<@553610810652622860> it should be 702 I think. I'll check my nodes later today. Afk right now

**protolambda** 09:58
Oh I see, maybe it's not configuring the net version when networking is disabled. The chain ID is a different variable, and should work

**clefru** 10:05
<@203220829473996800> when you are back, will https://github.com/protolambda/mergenet-tutorial/pull/19 get merged?

**protolambda** 10:08
<@!381414973747757059> Oh yea, good point, forgot to review that, sorry

**clefru** 10:08
<@203220829473996800> let me update the PR so there is no conflict with the README.md changes

**protolambda** 10:16
<@!553610810652622860> Try add  `--networkid=702` to the geth cli flags. I can't find the config var for the geth chain config for network ID, but `chainId` is configured as 702 at least. And regardless, I don't think the tx pool is enabled in geth catalyst mode yet. 
Also kind of weird: the nethermind/parity style eth1 config uses `networkID` in its params section, to set the chain ID (but it works and is tested).

**protolambda** 10:18
And in besu it should just correctly default the network ID to the chain ID value. If not, you can override it with `--network-id`

**protolambda** 10:19
We could try peer the eth1 side later today

**zahary.** 10:33
The problem for Nimbus in particular is that we have a safety feature that tries to check whether the web3 provider is serving data for the right network (based on the `net_version` result). The build that I prepared yesterday will refuse to connect to a recent Catalyst node launched without overriding the `--networkid` parameter. I'm preparing a new commit for Nimbus now that removes this check for nocturne for now

**paulhauner** 10:34
We also have this check disabled in LH from a much older iteration of merge testnets.

**zahary.** 10:39
Fix pushed to `quick-merge-v1`

**ppf.** 11:25
i have no peers on prysm, 17 on lighthouse

**lukaszrozmej** 12:26
we got peers on teku and lighthouse

**lukaszrozmej** 12:26
teku docker instructions seem out of date

**lukaszrozmej** 12:27
for validator

**protolambda** 12:28
Ah, what's wrong exactly? They work for me (at least the way it's in the run multi-client script, as well as my ansible version of it)

**lukaszrozmej** 12:28
Mateusz our devops will drop PR

**protolambda** 12:29
It's basically a matter of copying the generated teku-keys and teku-secrets into the data for of the validator node, and mount that into docker

**protolambda** 12:30
Nice

**lukaszrozmej** 12:54
https://github.com/protolambda/mergenet-tutorial/pull/29

**protolambda** 12:59
Ah good catch, missed that

**schone_wizard** 14:14
<@!203220829473996800> is one supposed to use the bootnode that matches their client+eth1_client combo?

**schone_wizard** 14:14
(i'm mainly asking for prysm)

**potuz** 14:17
no, you can use any, or all of the bootnodes in proto´s list

**potuz** 14:18
<@!489217181104734219> can you check if your peer id is `16Uiu2HAmMsaDCE5UzfsmmeNSE31NALpjCpX7xSPmAJv3LcYWLE67` by any chance?

**schone_wizard** 14:30
<@!755590043632140352> no, niether of my nodes is that peer ID

**schone_wizard** 14:32
anyways success here! both my lighthouse and prysm nodes are peered with ~20 peers and are ready for genesis duties 🙂

**schone_wizard** 14:32
stupid question, but did you supply a bootnode ENR for Prysm? the nocturne config is baked into lighthouse, but not prysm

**protolambda** 14:35
bootnode CLI flags for prysm
[attachment: message.txt]

**schone_wizard** 14:35
<@!203220829473996800> are you sure the beaconcha.in explorer is setup right? i seem to remember it showing the scheduled duties at genesis for the first epoch's slots

**protolambda** 14:35
the genesis setup is different

**protolambda** 14:35
it won't show validators until the first block

**protolambda** 14:36
since the explorer doesn't detect the genesis, even though it's there

**schone_wizard** 14:36
ah okay, fair enough

**ppf.** 14:38
it works now, was misconfiguration

**ppf.** 14:38
also i think the latest `gcr.io/prysmaticlabs/prysm/beacon-chain:merge-nocturne` has bootnodes in it

**m.kalinin** 15:30
I am running three nodes with Teku + Nethermind, Besu, Catalyst. Validators are distributed evenly. Nodes are connected to 28-30 peers each.

**ppf.** 15:39
with lighthouse validators are not enabled pre genesis right? `WARN No enabled validators`

**protolambda** 15:41
<@!514429265001971732> can you get me a pubkey from the logs? I can check if it's in genesis

**ppf.** 15:42
not from logs but from the validators-dir: 0x8a95e4a37ff5be8d1b22f5e7c6ee0b18e80638e611cf4ded971dbb9f822437d4bc4cca28f9848af5e185c39fca2c5139

**protolambda** 15:42
<@!514429265001971732> these are the pubkeys you should see: https://github.com/protolambda/nocturne/blob/ae11cd6748dd8c595b7d8d165ce4178990d957aa/tranches/tranche_0012.txt

**ppf.** 15:42
```
first: 0xac2ceedfd5778df3db2a12ea2e48655534c8f85dbb69623e1db818cc98343e8f52371238f566c30f345c036bac529cd5
last:  0xaf730e91539e2aedf49fe5e6fc1000230bcd8df89446cf465eeb6a0320afd73cd6014055f335d8f280740aca47f57ff8
```

**protolambda** 15:42
found that validator, should be good

**protolambda** 15:45
I see `INFO Enabled validator ` in my lighthouse validator logs though

**protolambda** 15:45
I'll help in DM

**protolambda** 16:29
Recap, for anyone involved with the devnet:
- It's named "Nocturne", after a rayonist painting. Think of it like dusk, this will be the last devnet. After this we'll continue with sharding and withdrawals prototyping, but move to productionize the Merge spec (transition + new API format, isolated from user JSON-RPC) and work on Altair/London.
- Devnet genesis is tomorrow, noon UTC
- Testnet configs: https://github.com/protolambda/nocturne
- Tutorial to run nodes: https://github.com/protolambda/mergenet-tutorial/
- Fork monitor: https://fork.nocturne.rayonism.io/
- Block explorer: https://nocturne.rayonism.io/   (experimental)
- Ansible for 12 combi setup + explorer + forkmon + etc., for the curious: https://github.com/protolambda/mergenet-ansible/
- Devnet plan:
  - Zoom call ~ 30 min before genesis, no obligations, just fun
  - Check fork monitor and explorer, wait for finality  (if everything goes well, this is super experimental after all...)
  - After at least 30 min of finality, we will try deposits and more advanced transactions
  - <@!755590043632140352> has fun plans to break the devnet. Everyone is welcome to also try, that's what it is for. Just share your plans here before you execute them, so we can debug and improve on whatever is the effect.
  - Eth1 voting will be interesting (vote for its own chain, with 8 hour delay). We expect some issues, but with no bad majority, everything should be fine, and then deposits can be processed.
  - During the devnet, we are testing some modifications to Eth1 clients (e.g. forkchoicer PR in Geth), but no major changes compared to Steklo

**potuz** 16:55
```
[2021-05-11 13:55:13] DEBUG sync: Sending Goodbye message to peer Reason=client banned this node peer=16Uiu2HAm7UpJ4x621YbB1vEesVjGxVPa2CMzo3qcJpa6fx9GKVC8
```

**potuz** 16:56
```
2021-05-11 13:54:17] DEBUG sync: Sending Goodbye message to peer Reason=client banned this node peer=16Uiu2HAmPauK4sDFSK6x56HpKNAMvDUgyBYAfkcV2C1duKCVyLwv
```

**potuz** 16:56
A few of them

**schone_wizard** 16:57
wait, both of those nodes are mine

**potuz** 16:57
Interesting

**schone_wizard** 16:57
i don't understand entirely what's wrong?

**schone_wizard** 16:58
(besides the obv fact that your node is banning me)

**potuz** 17:01
I'm not sure, if you have circa 30 peers then you are fine, but if you had the wrong fork digest as we suspected a little ago, perhaps my client banned you temporarily and it should be fine

**potuz** 17:01
as long as you have peers now you are fine

**schone_wizard** 17:01
how do i check what fork digest i have and what is 'correct' one?

**schone_wizard** 17:02
both of my nodes (lighthouse+prysm) each has 20 peers

**potuz** 17:04
if you have 20 peers you have the right fork digest

**potuz** 18:50
<@!203220829473996800>  you can relaunch your prysm nodes with `--contract-deployment-block 0` that will solve the eth1 data issue and deposits will be accounted correctly

**potuz** 18:50
this does not require a fix from the team

**potuz** 18:54
perhaps we can include it next time in the yaml

**suburbandad_** 19:21
FYI the besu team is running 3 nodes right now:

teku:besu 23 peers
lighthouse:besu 27 peers
prysm:besu 23 peers

I still have a bit of setup for nimbus:besu, but that should be up shortly

**protolambda** 19:24
<@!755590043632140352> thanks, added it to my prysm deployments

**potuz** 19:27
I'm excited about this, I'm now trying to get my prysm validator to submit a block with a bad execution payload. I managed to get Catalyst to allow me to send a block with an older parent. I thought I managed to get the beacon to forgo the check, but still my validator doesn't want to sign it 🙂

**potuz** 20:15
Do you guys know if this peer is a crowler? I can't really have debug logs because I am being flooded by these
```
[2021-05-11 17:10:18] DEBUG sync: Could not decode goodbye stream message error=stream reset peer=16Uiu2HAmQpwygp3PMoKH1N4QPVSU2yxxMjYEWrkH7B6VLKkAd28X topic=/eth2/beacon_chain/req/goodbye/1/ssz_snappy
[2021-05-11 17:10:21] DEBUG sync: Invalid status message from peer error=wrong fork digest version handler=status peer=16Uiu2HAmQpwygp3PMoKH1N4QPVSU2yxxMjYEWrkH7B6VLKkAd28X
[2021-05-11 17:10:21] DEBUG sync: Sending Goodbye message to peer Reason=irrelevant network peer=16Uiu2HAmQpwygp3PMoKH1N4QPVSU2yxxMjYEWrkH7B6VLKkAd28X
```
And it's like this several per second until it gets banned and after a few minutes it comes back to flood aggressively.  I wonder if nodes shouldn't just ban immediately a peer with an irrelevant network.

**protolambda** 20:46
In other news, my lighthouse nodes have 33 peers, and seen 67 different peers so far, not bad for an experimental testnet

**clefru** 20:48
<@!203220829473996800> Thanks for merging the PRs in the mergenet-tutorial. In from_docker.md under Prysm, there are two pairs docker images listed, on with merge-mainnet at the end, and one with merge-minimal. The minimal docker image fails to start with the genesis.ssz for nocturne:
```
time="2021-05-11 20:36:00" level=error msg="could not load genesis from file: too big for the list" prefix=main
```
The merge-mainnet image works and my Pyrsm node waits for genesis. Do you know what's the -minimal image for? (Or maybe someone from Pyrsm could answer that). Should we have the -minimal image in the tutorial if it doesn't work with nocturne?

**protolambda** 20:48
The minimal one is built for a different, more minimal configuration. The state size would also be different (smaller)

**protolambda** 20:48
hence the decoding error you are seeing

**protolambda** 20:49
Just use the mainnet one, without the minimal suffix

**protolambda** 20:49
Or use the image provided by the prysm team

**clefru** 20:49
Okay thanks for the explanation. The docker example command is using the -minimal image, so I just pasted that to get started.

**protolambda** 20:50
right, the tutorial walks you through a minimal-config setup for local testing, since you wouldn't want to run 16000+ validators on your computer likely

**dkdkdkdkdkdk** 20:50
are the generate_eth1_conf.py and generate_eth2_conf.py files needed in the nocturne repo?

**protolambda** 20:51
it's just there to make my life easier, and show you how the configs were generated

**protolambda** 20:51
you can ignore them

**clefru** 20:51
Thanks for the explanation. 🙂

**dkdkdkdkdkdk** 20:51
for the first part you could've just added them to .gitignore 🙂

**protolambda** 20:53
True, did that for the files with secrets. I'll keep the public stuff there as example for later though, some people can start their own multi-computer testnets

**schone_wizard** 21:01
i'd say excitement is definitely there... big time. I can say that about myself for sure

**dkdkdkdkdkdk** 21:04
perhaps it would be nice to separate execution clients from consensus clients in https://github.com/protolambda/mergenet-tutorial/blob/master/from_source.md

**schone_wizard** 21:13
if you need help setting up you can pm me

**dkdkdkdkdkdk** 21:31
it seems there's some inconsistency between README.md and from_docker.md. the former puts keys and secrets in valclient0, the latter expects them in validator0.

**paulhauner** 23:58
You should have validators enabled for genesis. LMK if proto didn't sort you out 🙂


### 2021-05-12

**protolambda** 00:41
It was just some misconfiguration, we resolved it, thanks

**m.kalinin** 06:56
Parent hash and block number consistency is checked on the beacon chain side. I guess you would have to hack your beacon chain client to allow for submitting a block with this kind of bug.

**m.kalinin** 06:57
But I really like your intention to break something 👍

**lukaszrozmej** 07:26
we found out one bug in nethermind - in rayonism we didn't store receipts of processed blocks, have a simple fix, not crucial for devnet but will cripple json rpc experience

**lukaszrozmej** 07:28
maybe its more crucial than I thought if we want to add validators to the pool during the devnet

**potuz** 09:01
Yeah I already got Catalyst and the beacon, but it seems I missed some check cause the validator still refuses to submit

**potuz** 09:03
If it's only 1/3 of the network running with nethermind then we still should be fine. We may need to wait a few hours depending on which validators are chosen on the voting period

**m.kalinin** 09:30
isn't rejecting a beacon block with missed deposits an honest behaviour?

**m.kalinin** 09:31
do you mean that a beacon block with `execution_payload` that doesn't adhere parent hash rule is processed successfully by your beacon node?

**potuz** 09:46
I patched the beacon node to not check the execution payload before sending it to the validator

**potuz** 09:47
But the problem is that the validator checks the state transition before signing it, it seems, so anyway it doesn't send it. It shouldn't be hard fix this to just sign anything and broadcast. I'll see if I fix this for today

**potuz** 09:48
In any case this should just leead to an empty block because other nodes should not accept this

**potuz** 09:49
And I can simply test this locally

**potuz** 09:51
If a block that should have had deposits is submitted without them, the other beacons will reject it

**potuz** 09:52
Nodes running with nethermind will be voting for the wrong eth1 data from <@628018527470616606> comment, but we should be fine if all others agree on an eth1 hash eventually

**protolambda** 10:00
Genesis in 2 hours from now. Zoom call in 1h 30 min from now

**m.kalinin** 10:16
and it won't be possible to grab new deposits as beacon nodes use logs for this purpose, right?

**raphael1234** 10:19
the forkmon block links go to steklo.beaconcha.in instead of nocturne.rayonism.io (I assume)

**potuz** 10:25
correct, so what I expect to happen is that until the first few deposits come in, everyone should be on the same page. After the first deposits show up, then all nodes running Nethermind will continue producing most blocks OK, but they will be voting for the wrong eth1 data. So achieving a majority on a voting period may take a little longer. The very few blocks that actually need to include deposits (this is after we have achieved a majority on eth1 data) and that are produced by Nethermind-running nodes, will be rejected.

**m.kalinin** 10:27
yeah, taking a fact that there will be not that many deposits we should be good

**potuz** 10:33
talking about deposits, just for the record, unless someone says not to, here's what I am planning to do today. 
1. Wait a couple of hours to monitor finalizaton and eth1 voting consistency
2. My first proposed block after that will include about a 100 simple valid transactions
3. My second block will include a few more transactions and a stuck one with a higher nonce. 
4. The third will fill the nonce-gap. And will include a few valid deposits
5. The fourth will include some invalid deposits: wrong fork version so that's lost ETH but a valid transaction and some wrong signature and other transactions that will make the contract interaction fail
6. If I manage to do this today I'll send on the fifth block invalid ExecutionPayload data. 

I am not running many validators so this should not be too disruptive on your logs

**tersec** 10:37
<@!203220829473996800> not sure which Nimbus `quick-merge-v1` commit you last got, but an important change got committed last night

**m.kalinin** 10:44
This is great! I don't have any objections to all of that

**protolambda** 10:50
Ok, will update and redeploy

**dkdkdkdkdkdk** 11:10
Teku doesn't find peers but Lighthouse does with the same boot node - what could be the issue?

**m.kalinin** 11:11
I used `--p2p-advertised-ip` option to specify external IP address which will be used by discovery service

**m.kalinin** 11:12
Previous time it resolved this issue for me. You may try it out

**dkdkdkdkdkdk** 11:12
is it something Lighthouse does automatically?

**m.kalinin** 11:13
Actually, Teku should also do this automatically. Btw, are you running from docker?

**dkdkdkdkdkdk** 11:13
yes

**m.kalinin** 11:15
Me too, probably this issue is related to running from docker, I haven't debugged it. Let me know if this option helps

**dkdkdkdkdkdk** 11:16
Teku:
> 10:59:47.121 INFO  - Listening for connections on: /ip4/192.168.65.4/tcp/9000/p2p/16Uiu2HAmBL2hR63qoZyghW7XKAfFE2raVSugwHCKukBJC1BRcVEA
Lighthouse:
> May 12 11:06:24.061 INFO Listening established                   address: /ip4/0.0.0.0/tcp/9000/p2p/16Uiu2HAmLRtCc2JSekDSFeJhq5WFGTSbqdMqvnEqztyNGRz1pPcx, service: libp2p

**dkdkdkdkdkdk** 11:16
used the commands from mergenet-tutorial btw

**protolambda** 11:22
make sure that either:
- you run the container in `--net=host` mode, and bind teku to any external interface (`0.0.0.0`)
- you run the container in bridge mode, and expose the necessary ports to the host (`-p 9000:9000 -p 9000:9000/udp`, and api/metrics ports etc. too)

**m.kalinin** 11:23
Also, are you running behind NAT?

**dkdkdkdkdkdk** 11:23
I am, but Lighthouse works fine

**protolambda** 11:24
Try add `--p2p-interface=0.0.0.0`  to your options

**protolambda** 11:25
The CLI says it defaults to 0.0.0.0, but the nat method of teku might mess that up (it logged `/ip4/192.168.65.4/tcp/9000` unlike lighthouse)

**protolambda** 11:25
And if you run them on the same machine, change the ports to be different

**ppf.** 11:26
isnt the real public ip determined by the connection-receiving endpoint anyway?

**potuz** 11:32
isn't the call now?

**suburbandad_** 11:32
how is the zoom call link getting distributed?

**dkdkdkdkdkdk** 11:33
still listening on `/ip4/192.168.65.4`

**protolambda** 11:37
Will open a zoom, one sec

**protolambda** 11:38
https://ethereumfoundation.zoom.us/j/98475681615?pwd=VkNMUGpMT1M0OVFwOWlBRDJ3QkwwZz09

**m.kalinin** 11:42
this IP address has been changed for my local node once I set `--p2p-advertised-ip`

**m.kalinin** 11:43
this is confusing, though

**dkdkdkdkdkdk** 11:47
same result with `--p2p-advertised-ip=0.0.0.0`
I suspect some other option from the command is causing this

**m.kalinin** 11:47
Apparently, the log message doesn't reflect the real bind IP address. But once I set this p2p-advertised-ip param I got 27 peers connected. I set it to my external IP address rather than `0.0.0.0`

**dkdkdkdkdkdk** 11:50
is this a bug in Teku then? other clients don't require you to specify your external IP address.

**m.kalinin** 11:51
good question

**m.kalinin** 11:51
I'll figure this out

**protolambda** 11:55
https://fork.nocturne.rayonism.io/

**protolambda** 11:55
https://nocturne.rayonism.io/

**tersec** 12:01
is https://nocturne.rayonism.io/ supposed to be live?

**protolambda** 12:01
restarting it

**ryg9705** 12:01
Doesn't seem to work.

**protolambda** 12:02
it's not detecting genesis I think

**ryg9705** 12:02
Forkmon looks good so far.

**tersec** 12:02
yeah, major improvement over steklo

**ryg9705** 12:02
Ship it!

**protolambda** 12:03
reconfigured explorer, restarted, should be better

**ryg9705** 12:03
Jup works now.

**protolambda** 12:05
restarting fork monitor, the prysm data is lagging

**ppf.** 12:05
nice

**ppf.** 12:05
it works i think

**ppf.** 12:05
but there was some bug at the beginning

**paulhauner** 12:09
congrats <@!489217181104734219> 

https://nocturne.rayonism.io/block/41

**butta** 12:09
why i am here
[attachment: unknown.png]

**butta** 12:09
we actually fixed the viz, might be an older version

**ryg9705** 12:12
Is there a faucet service and public ETH1 rpc that I can use with metamask?

**protolambda** 12:13
<@!97774605351010304> I was running a fork of latest master, we can fix the viz later

**ppf.** 12:13
yeah its defenitely bugged

**ppf.** 12:13
also the other slotvis is bugged https://nocturne.rayonism.io/charts/slotviz

**butta** 12:13
launch looking good though right

**butta** 12:14
transactions coming in after launch?

**protolambda** 12:15
https://github.com/protolambda/eth2-beaconchain-explorer/tree/merge
Running a docker image of this fork. Is there some viz fix I can merge in? I can redeploy. Although this is probably better than downtime for a visual bug

**ppf.** 12:15
no there is no fix

**protolambda** 12:15
<@!97774605351010304> yea, making transactions after we see finality work

**ppf.** 12:15
<@!577788234810130432> will fix it at some point maybe :p

**schone_wizard** 12:21
thanks <@!361447803194441738>

**qu0b** 12:23
the viz is trolling us 😦

**qu0b** 12:24
going backwards

**protolambda** 12:24
restarting forkmon again, prysm is lagging, added a note about it

**dkdkdkdkdkdk** 12:26
running Besu in docker, can't connect to it from a browser - anyone encountered this?

**qu0b** 12:26
https://nocturne.rayonism.io/charts/slotviz this should work now

**protolambda** 12:26
add `  --rpc-http-cors-origins="*"`
<@!132497957135187968>

**dkdkdkdkdkdk** 12:27
already have that

**protolambda** 12:27
```
  --rpc-http-enabled --rpc-http-api=ETH,NET,CONSENSUS
  --rpc-http-host=0.0.0.0
  --rpc-http-port=8545
  --rpc-http-cors-origins="*"
```

**handelaar2** 12:28
finalized from 0->2 🙂
[attachment: 2021-05-12_14-26-44.png]

**dkdkdkdkdkdk** 12:29
yeah, this is how I run it

**schone_wizard** 12:30
sorry i'm a bit late to the party here, but is there a problem getting transactions through?

**protolambda** 12:30
https://nocturne.rayonism.io/block/150#transactions
Transaction

**ryg9705** 12:32
The Merge feels already way more real than Phase 0 did last year in May.

**schone_wizard** 12:33
i seem to be having a problem moving my transaction through?... is there something i'm missing?

**handelaar2** 12:33
yeah 😁
[attachment: 2021-05-12_14-31-30.png]

**protolambda** 12:33
restarted forkmon again, cosmetic fix, network name was wrong

**garyrong** 12:34
[attachment: 2021-05-128.34.17.png]

**garyrong** 12:34
same here

**schone_wizard** 12:35
eh... i guess i'm waiting for my nodes to become the proposer again?

**schone_wizard** 12:36
since we don't share the tx mempool between ourselves

**protolambda** 12:36
yea, no transaction propagation yet

**schone_wizard** 12:36
my bad, sorry my brain is still slow here

**protolambda** 12:36
We can try connect the eth1 nodes later, for a working tx pool

**schone_wizard** 12:38
i'm game 🙂

**dkdkdkdkdkdk** 12:41
this is strange, `curl http://localhost:8545` works fine in a docker container but fails otherwise

**paulhauner** 12:41
seeing this on a besu node:

```
Caused by: com.fasterxml.jackson.databind.exc.InvalidDefinitionException: Cannot construct instance of `org.hyperledger.besu.ethereum.core.Transaction` (no Creators, like default constructor, exist): no String-argument constructor/factory method to deserialize from String value ('0xf86e808512a05f2000825208940b809dfe1e72931169c2a27c2b16b17c7e5e25178898a7d9b8314c0000808205a0a08f4777b74cb0cf3ec3f87f70d935889e946940cd7e043e3828623c7283d34475a074b29e34843af8e702a87434f30340edc08721ea6a76f1ad4bc40c0d0abd4bad')
 at [Source: (String)"{"blockHash":"0xa3711c330df5b061c4d4a8287f78b16509f3e72f6538629c427c3106cbb4b5e1","gasLimit":"0x400000","gasUsed":"0x5208","logsBloom":"0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"[truncated 739 chars]; line: 1, column: 1010] (through reference chain: org.hyperledger.besu.ethereum.api.jsonrpc.internal.parameters.ConsensusNewBlockParameter["transactions"]->java.util.ArrayList[0])
```

**schone_wizard** 12:42
you mean inside the geth container? that's because the container has it's own IP

**schone_wizard** 12:42
you can run ``docker insepct XXXXXXX`` (using the container ID) and find out its IP... that's one way to find it

**dkdkdkdkdkdk** 12:42
no, an unrelated container, that's the confusing part

**paulhauner** 12:43
```
docker pull suburbandad/besu:rayonism
rayonism: Pulling from suburbandad/besu
Digest: sha256:337e9bb8213b65a438e060a8df5f5629e508c230a487776ca2c26f643afdb2a6
Status: Image is up to date for suburbandad/besu:rayonism
docker.io/suburbandad/besu:rayonism
```

**protolambda** 12:43
The tx bug was fixed here I think: https://github.com/hyperledger/besu/pull/2257

**dkdkdkdkdkdk** 12:44
it's as if docker has its own localhost that all containers share but is not accessible from outside docker

**schone_wizard** 12:44
im scratching my memory here but if they containers share the same net they are all considered part of the same virtual host... kubernetes does this with multiple containers representing the same pod

**schone_wizard** 12:44
and then localhost refers to all of the containers within the pod

**schone_wizard** 12:44
i think by default they're all bridged together to the same network bridge

**protolambda** 12:44
`protolambda/besu:rayonism` should work

**schone_wizard** 12:44
with veth devices

**schone_wizard** 12:45
try ``sudo docker network ls`` to see more info about that

**raphael1234** 12:45
with docker you have to forward your ports into the containers or use host network (which is not recommended at all)

**dkdkdkdkdkdk** 12:45
I'm using `--net host` in all containers

**raphael1234** 12:46
i had some issues on another project with iptables not forwarding between containers

**schone_wizard** 12:46
so they're all sharing the same host, which means you're exposing those ports on the host itself

**raphael1234** 12:46
its easiest to have them in a bridged network actually

**schone_wizard** 12:46
so try curl http://your_ip:8545 instead of 127.0.0.1

**potuz** 12:47
```
[2021-05-12 09:46:33]  WARN sync: Rejected block blockSlot=225 error=block 0x1d849eca92aa is not a descendent of the current finalized block slot 160, 0x682ba327bc3d != 0x8c006f37c56b
[2021-05-12 09:46:33] DEBUG powchain: Latest eth1 chain event blockHash=0xcfa3af3a5d17a18aca516a1433c17fb8147903c23e02e2ab89ecb0d5fa38f616 blockNumber=176
```

**raphael1234** 12:47
and if you have ufw active you might have to explicitly allow traffic between the containers

**potuz** 12:47
Someone is sending bad blocks already

**dkdkdkdkdkdk** 12:47
that's the thing, traffic between containers works just fine

**schone_wizard** 12:48
<@!132497957135187968> try curling the IP of your normal ethernet device and if that doesn't work just check which IP it attached itself to, since you use ``host`` its attaching the host machine itself

**schone_wizard** 12:48
to check you can do something like ``sudo ss -tunlp | grep 8545``

**potuz** 12:49
That's a Teku team node <@!425572898787426305>

**dkdkdkdkdkdk** 12:50
do you happen to know the macos equivalent?

**paulhauner** 12:52
this fixed it for me

**schone_wizard** 12:52
yes, try ``sudo netstat -rn | grep 8545``

**schone_wizard** 12:53
but instead of IP, you'll see on the far right the name of the interface

**m.kalinin** 12:53
restarted my Teku+Besu, it must be it

**schone_wizard** 12:53
so then you might need to do ``sudo ifconfig`` to figure out what IP is on that interface name

**dkdkdkdkdkdk** 12:54
no results
and I found this https://docs.docker.com/docker-for-mac/networking/#i-cannot-ping-my-containers

**schone_wizard** 12:54
are you running docker desktop for mac?

**dkdkdkdkdkdk** 12:54
yeah

**schone_wizard** 12:56
are the ports on your containers published?

**schone_wizard** 12:56
``-p``

**schone_wizard** 12:56
?

**schone_wizard** 12:56
for whichever ports you're trying to reach

**schone_wizard** 12:56
if so that should give you a ``localhost:port`` from within the host mac i think

**matkt0** 12:57
Did you looked at this page ? https://besu.hyperledger.org/en/stable/HowTo/Get-Started/Installation-Options/Run-Docker-Image/

**potuz** 12:58
I'm first in the leaderboard!

**suburbandad_** 12:58
I re-pushed the suburbandad/besu:rayonism image, if you are using that image, pull & restart

**protolambda** 12:59
explorer is down for a bit, block at slot 281 fails to parse

**schone_wizard** 12:59
i was just about to ask about the explorer now that i finally had my proposal and transaction go through 🙂

**dkdkdkdkdkdk** 13:00
I replaced `--net host` with `-p 8545:8545` and it seems to work now
added this to my internal list of things that should be fixed in that tutorial 😅

**schone_wizard** 13:02
glad to hear it worked!

**handelaar2** 13:03
🎉
[attachment: 2021-05-12_15-01-51.png]

**ppf.** 13:03
https://pkg.go.dev/github.com/ethereum/go-ethereum/core/types?utm_source=gopls#Transaction.To

**protolambda** 13:03
The explorer couldn't index a transaction that deployed a contract, recipient was nil

**protolambda** 13:03
hotfixing it

**dkdkdkdkdkdk** 13:09
if I submit a transaction using metamask, do I just have to wait until my turn to propose a block?

**protolambda** 13:10
Explorer is working again, but going to deploy another cosmetic hotfix, to format the contract payload better

**schone_wizard** 13:13
<@!203220829473996800> forget it, i'm really really really slow today

**ppf.** 13:14
i think so

**schone_wizard** 13:17
<@!203220829473996800> is there a way to search by eth1 tx ID on the explorer at the moment?

**protolambda** 13:18
no, not yet. The explorer is just a fork of the Consensus explorer (eth2). So no special transaction indexing or tracing etc.

**ppf.** 13:18
i can send an pr

**schone_wizard** 13:28
is the participation rate bad?

**raphael1234** 13:30
did not notice it was mac. host network probably only works on linux
https://docs.docker.com/network/host/

**bridge-bot** 13:30
<terencechain> besu team is offline

**schone_wizard** 13:30
would depositing a new validator work atm? I see nobody has done so, so i'm assuming there's a reason that i don't know/understand for that

**suburbandad_** 13:31
I believe potuz has made 150 validator deposits

**raphael1234** 13:31
you should not use host network anyways 😆

**dkdkdkdkdkdk** 13:31
is it supposed to fix `com.fasterxml.jackson.databind.exc.InvalidDefinitionException`? still getting those after pulling.

**schone_wizard** 13:31
lol why am i not surprised hahaha

**schone_wizard** 13:32
but why aren't they reflected in the total shown?

**potuz** 13:32
```
2021-05-12 10:31:12] DEBUG sync: Could not handle p2p pubsub error=signature in block failed to verify
github.com/prysmaticlabs/prysm/beacon-chain/blockchain.(*Service).onBlock
    beacon-chain/blockchain/process_block.go:113
github.com/prysmaticlabs/prysm/beacon-chain/blockchain.(*Service).ReceiveBlock
    beacon-chain/blockchain/receive_block.go:41
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).beaconBlockSubscriber
    beacon-chain/sync/subscriber_beacon_blocks.go:32
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).subscribeWithBase.func1
    beacon-chain/sync/subscriber.go:137
runtime.goexit
    GOROOT/src/runtime/asm_amd64.s:1371
could not process block
github.com/prysmaticlabs/prysm/beacon-chain/blockchain.(*Service).ReceiveBlock
    beacon-chain/blockchain/receive_block.go:42
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).beaconBlockSubscriber
    beacon-chain/sync/subscriber_beacon_blocks.go:32
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).subscribeWithBase.func1
    beacon-chain/sync/subscriber.go:137
runtime.goexit
    GOROOT/src/runtime/asm_amd64.s:1371 topic=/eth2/e8fa8867/beacon_block/ssz_snappy
```

**potuz** 13:32
slot 456

**potuz** 13:34
same in 459

**potuz** 13:34
467

**protolambda** 13:35
looks like prysm is using the wrong fork version there, but the topic fork digest looks correct, weird

**potuz** 13:38
I'm getting a lot of these, I think I am forked

**clefru** 13:47
<@!755590043632140352> me too, pyrsm on geth. My block hashes don't match up what I see on the fork monitor.

**potuz** 13:47
mine do

**potuz** 13:47
but most blocks are not being verified

**clefru** 13:48
Ah, it's in sync again. Interesting.

**clefru** 13:49
It would be cool if I could stream my logs to a logs collection service, that aggregates logs for everyone streaming

**potuz** 13:49
```
[2021-05-12 10:48:08] DEBUG sync: Could not handle p2p RPC error=stream reset peer=16Uiu2HAmUKCTej7UgpWJPWHBgyCSDQhdLXSmhC1CTYLsSb9xuFWc topic=/eth2/beacon_chain/req/beacon_blocks_by_range/1/ssz_snappy
```
This is bothering me a lot, this guy is sending now different errors, like it's behaviour has changed. I still suspect is a crawler, but it's pretty invasive

**potuz** 13:49
It must be going on on mainnet

**potuz** 13:50
just that I hadn't noticed there since I am completely blocked for inbound connections on mainnet

**handelaar2** 13:54
[attachment: 2021-05-12_15-53-46.png]

**protolambda** 13:54
yea, lost finality, there are a few blocks that we're investigating

**potuz** 13:54
lighhouse team: would it be possible to know which eth1 client is running validator 10846?

**protolambda** 13:55
lighthouse team runs that validator

**protolambda** 13:55
So could be either besu or maybe geth

**potuz** 13:55
yeah but I want to know the eth1

**potuz** 13:55
12482 this is prysm team, is <@!363800010518822915> around? what about that eth1 engine?

**potuz** 13:56
9159 And this is Teku team, how about that one?

**potuz** 13:58
I stopped getting chain reorgs here in my catalyst

**suburbandad_** 14:04
```nimbus-bn-0    | DBG 2021-05-12 14:02:43.950+00:00 Peer status                                topics="sync" tid=1 file=sync_protocol.nim:222 peer=16U*oPipsf statusMsg="(forkDigest: e8fa8867, finalizedRoot: \"db405055\", finalizedEpoch: 9, headRoot: \"95018869\", headSlot: 613)"
nimbus-bn-0    | DBG 2021-05-12 14:02:43.950+00:00 Peer's ENR recovery task started           topics="networking" tid=1 file=eth2_network.nim:989 node_id=22e1c83eb49558e62111e01bf37a4082ef26774617e6769cbdc13de76b724efd peer=16U*oPipsf
nimbus-bn-0    | DBG 2021-05-12 14:02:43.950+00:00 Peer's ENR recovered                       topics="networking" tid=1 file=eth2_network.nim:999 delay=71us153ns peer=16U*oPipsf
```

**suburbandad_** 14:05
```nimbus-bn-0    | DBG 2021-05-12 14:02Error: unhandled exception: Asynchronous task [runQueueProcessingLoop() at gossip_to_consensus.nim:307] finished with an exception "IOError"!
nimbus-bn-0    | Message: Transport was closed while waiting for response
nimbus-bn-0    | Stack trace: [[reraised from:
nimbus-bn-0    | ]]
nimbus-bn-0    | [[reraised from:
nimbus-bn-0    | ]]
nimbus-bn-0    | [[reraised from:
nimbus-bn-0    | ]]
nimbus-bn-0    | [[reraised from:
nimbus-bn-0    | ]]
nimbus-bn-0    |  [FutureDefect]
nimbus-bn-0    | :43.950+00:00 Peer successfully connected                topics="networking" tid=1 file=eth2_network.nim:1030 peer=16U*oPipsf connections=1
```

**suburbandad_** 14:05
```nimbus-bn-0    | DBG 2021-05-12 14:02:43.950+00:00 Dial successful                            topics="libp2p switch" tid=1 file=switch.nim:154 conn=16U*oPipsf:609be0038e9726566ea40c69 peerInfo="(peerId: \"16Uiu2HAmNswRdzR4p4cse9UbQt8svDVq9yW2Lg5tNnfWRZoPipsf\", addrs: @[\"/ip4/18.220.33.80/tcp/9000\", \"/ip4/127.0.0.1/tcp/9000\", \"/ip4/172.17.0.1/tcp/9000\", \"/ip4/172.31.44.255/tcp/9000\"], protocols: @[\"/meshsub/1.1.0\", \"/meshsub/1.0.0\", \"/eth2/beacon_chain/req/status/1/ssz_snappy\", \"/eth2/beacon_chain/req/goodbye/1/ssz_snappy\", \"/eth2/beacon_chain/req/beacon_blocks_by_range/1/ssz_snappy\", \"/eth2/beacon_chain/req/beacon_blocks_by_root/1/ssz_snappy\", \"/eth2/beacon_chain/req/ping/1/ssz_snappy\", \"/eth2/beacon_chain/req/metadata/1/ssz_snappy\", \"/ipfs/id/1.0.0\"], protoVersion: \"lighthouse/libp2p\", agentVersion: \"Lighthouse/v1.3.0-a6f4ca4+/x86_64-linux\")"
nimbus-bn-0 exited with code 1```

**terence0083** 14:05
Prysm is proposing blocks ok. Although I messed up on importing the keys, instead of 2400, it only imported 2048, it explains why we see some prysm blocks missing. I will fix this in an hour

**suburbandad_** 14:05
nimbus exit

**protolambda** 14:05
Looks similar to what we have seen with nimbus so far, it's some RPC connection bug that crashes nimbus

**handelaar2** 14:06
[attachment: 2021-05-12_16-04-36.png]

**protolambda** 14:08
https://github.com/ethereum/go-ethereum/blob/fc1c1cbea9123cfe6e403b8e21479fa90ee6f9ab/core/blockchain.go#L1993

**protolambda** 14:08
It's not an attack. Due to the way the state root doesn't change (no reward issuance in execution state, no transaction = same state), it can have the same state in multiple blocks

**holiman** 14:13
Traditionally, that could only ever happen on clique. Due to the way fast-sync works, it's a problematic case

**m.kalinin** 14:16
it's Besu

**potuz** 14:17
I can't import some of the blocks produced by prysm as well

**potuz** 14:17
Thanks

**potuz** 14:20
For example right now at slot 700, produced by this 14006 validator, can't be verified

**terence0083** 14:23
Do you know who produced the block?

**potuz** 14:23
14006

**potuz** 14:34
<@203220829473996800> is there any chance to peer eth1 still in nocturne? I feel this may be simply an application layer fork that is not being resolved because of lack of discovery on the Eth1 side

**schone_wizard** 14:35
if the facility is available i'm willing to open some ports, if you wanna try

**protolambda** 14:43
Deploying an explorer update now, to list tx count per block in the blocks list, thanks <@!514429265001971732>

**protolambda** 14:44
[attachment: unknown.png]

**protolambda** 14:44
The blocks from <@!755590043632140352> made it through. But it looks like some transactions definitely trigger some orphaning or delays

**ppf.** 14:45
you can search for txhashes in the main-search-bar

**potuz** 14:46
I sent some invalid transactions and some invalid deposits

**potuz** 14:46
But it looks like the chain built from those

**potuz** 14:47
Blocks that included them

**protolambda** 14:47
invalid signature, or just invalid tx data?

**protolambda** 14:47
*eth1 execution tx signature

**potuz** 14:48
Did this: sent valid transactions to both my nodes that are not connected. So when one proposed a block two things happened a) the first set went on chain accepted as valid and b) it rendered the second set as invalid having the same nonce

**protolambda** 14:49
Fyi, I disabled the duplicate state-root reorg check in geth, you can run `protolambda/geth:rayonism` in docker. Not for mainnet, but good enough for this devnet

**potuz** 14:49
So when the second node proposed, I was expecting that block to fall

**potuz** 14:49
Fail

**potuz** 14:49
But it included the transactions

**potuz** 14:50
As for deposits: I sent some valid, then wrong fork (should be valid transaction) and then invalid signature

**potuz** 14:50
Invalid signature hasn't been proposed yet I think

**protolambda** 14:56
Wooo, I see the Nimbus team is back online

**schone_wizard** 14:57
if you have finality on a bunch of blocks, doesn't it make all blocks in that some history final?

**schone_wizard** 14:58
why is it currently showing some final and some that aren't finalized

**suburbandad_** 14:58
is there a new commit we should build?

**protolambda** 15:02
https://github.com/status-im/nimbus-eth2/commit/d12603bc3d81b7603d972161baf35c77f72a7d50
Seems to be the thing. I'm building a docker image for it now (with https://github.com/protolambda/nimbus-docker/ and ` -d:disableMarchNative` for portability)

**protolambda** 15:09
Updated the nimbus docker image (`protolambda/nimbus:rayonism`) <@!524738020033691659> and it seems to work. Thanks <@!553610810652622860>

**potuz** 15:09
My Teku node just submitted another block including the remaining 60 transactions that for some reason were not included in the last block. These are invalid fork deposits

**protolambda** 15:11
The nimbus node logs a whole lot of `Content type must be application/json` even though it's using an Http endpoint that upgrades to a  websocket (nethermind does this), and not supposed to be http json-rpc. <@!553610810652622860>

**zahary.** 15:12
Yes, latest version of Nimbus should be a bit more stable. Our node is back in the game as well and has submitted its first block:
https://nocturne.rayonism.io/block/944

**zahary.** 15:12
Haven't seen this error, <@!203220829473996800>. Will instigate which component is producing it

**zahary.** 15:13
In general, I think we've tested significantly more the ws:// transport when talking to Geth

**protolambda** 15:14
right, geth uses `ws://127.0.0.1:8546`, besu uses `ws://127.0.0.1:8546/ws` and nethermind uses `http://127.0.0.1:8546` which then upgrades to a websocket.

**protolambda** 15:14
I don't see that same error/warning about content type on the nimbus nodes with geth and besu

**protolambda** 15:18
At least, this is my understanding of the nethermind websocket connection, correct me if I'm wrong

**protolambda** 15:19
Countdown to slot 1000..., and we're finalizing 🙂

**potuz** 15:39
Ignorant question here, how does the network handle proposal violations? Suppose I propose two blocks on the right spot with different execution payload. I get slashed but my blocks are there and are seen by different sets of nodes. Can't I trick contracts into thinking I transferred funds if they don't have confirmation for a number of blocks?

**protolambda** 15:40
it's just like any other fork, the consensus nodes follows the fork-choice, and whenever the head of the chain is updated, it will call `setHead` in the consensus API to the execution client

**protolambda** 15:41
And it's then the execution client that has to re-org its chain, and rebuild any missing state, while pruning away unused state

**protolambda** 15:41
That eth1 reorg thing is very experimental due to the way it used to work with total-difficulty. And then we had that duplicate-state-root problem as well, causing side-chain insertions (i.e. the reorg processing) to fail

**potuz** 15:43
understood, so just one quick question, what's the cost of creating these forks reliably these days? cause my understanding is that currently the cost of creating such a fork is about 0.5ETH in current conditions

**protolambda** 15:44
you mean opportunity cost on the proof of stake chain, not PoW I assume?

**potuz** 15:44
no, really PoW

**protolambda** 15:45
forkchoice has a few precautions, to bias towards messages that are first seen iirc (pos)

**potuz** 15:45
I understand that to just create a fork, if I have a lot of validators I may need to wait less than a day, and only one gets slashed

**potuz** 15:45
for about 0.5ETH

**protolambda** 15:45
Not sure about PoW, not an expert there

**potuz** 15:45
but on pow it costs me money

**potuz** 15:45
I suppose

**potuz** 15:45
sorry, I digress, it's not a question for this channel

**protolambda** 15:45
on PoS, creating a fork means you content with the votes of the previous block, instead of compatibility, so it will likely get orphaned

**protolambda** 15:46
it's not longest chain (because chain has no proof of work like cost), but latest-message-driven ghost

**protolambda** 15:47
You can ask in <#595701173944713277>

**potuz** 15:54
seems like all the ETH that is there in the contract is from my 140 deposits

**potuz** 15:54
60 of which are invalid

**protolambda** 15:54
the deposit contract doesn't do signature verification

**protolambda** 15:54
the validators do

**protolambda** 15:55
and so when the deposit log events become deposit data in block proposals, then the invalid ones won't be converted into validators

**potuz** 15:55
The signature ones didn't go yet

**potuz** 15:55
60 are wrong fork and those will not be validators

**potuz** 15:55
So their signature will render invalid at the eth 2 level

**potuz** 15:56
80 are valid

**potuz** 15:56
But I'm sending also 120 next that should fail the interaction

**potuz** 15:56
With wrong data

**potuz** 15:56
So that eth should not make it to the contract even

**protolambda** 15:57
Sounds good

**ryg9705** 16:15
Is the deposit contract for nocturne now part of the execution layer and could onboard new validators onto the same chain that secures the deposit contract?

**m.kalinin** 16:16
Yes it is. But for the beginning it uses the same eth1 data voting mechanism as we have on the beacon chain today

**schone_wizard** 16:44
Should we try creating new validators?

**schone_wizard** 16:44
Also what’s happening with peering the execution layer ?

**m.kalinin** 16:49
<@!755590043632140352> submitted a bunch of deposit transactions already. You should definitely try it out if you're willing to

**m.kalinin** 16:52
haven't tried it yet, I guess we will try it tomorrow

**schone_wizard** 16:53
I will do that shortly too

**schone_wizard** 18:06
is the follow distance the same as in mainnet, around 8 hours?

**schone_wizard** 18:15
while i wait for the follow distance, now that my deposits have made it on to the chain... how can i confirm the deposit log that indeed it went alright and didnt fail?

**m.kalinin** 18:15
yes, it is exactly the same

**schone_wizard** 18:17
thanks <@!425572898787426305> can you help me read the deposit logs, i don't quite understand what i'd be looking for in there

**schone_wizard** 18:17
when i curl the transaction hash

**schone_wizard** 18:17
to make sure my deposit function call didnt fail

**m.kalinin** 18:24
I would just grab data from each log and check if the pubkey is included via regular string inclusion

**schone_wizard** 18:29
let me try that

**schone_wizard** 18:31
so in the logs i see the same hex data i put in, along with the correct public key

**schone_wizard** 18:31
but is that an indication of a successful function call?

**schone_wizard** 18:32
[attachment: unknown.png]

**m.kalinin** 18:38
You may also try this abi decoder (just googled it): https://adibas03.github.io/online-ethereum-abi-encoder-decoder/#/decode

**m.kalinin** 18:38
Argument Types are: `bytes,bytes,bytes,bytes32`

**m.kalinin** 18:39
yes, it is. It means that your deposit has been processed successfully

**schone_wizard** 18:40
Thanks for taking a look <@425572898787426305>

**potuz** 18:40
My Teku node got killed. and it seems my system will last for much longer, just 8Gb isn't good enough

**potuz** 18:42
it syncs at an impressive pace 🙂

**m.kalinin** 18:42
why was it killed? due to out of memory?

**potuz** 18:43
yeah the OOM killer, apparently a couple of hours ago precisely when I left for a bike ride

**m.kalinin** 18:43
hmm, what is the target memory consumption for this killer?

**potuz** 18:44
I don't know let me check

**potuz** 18:49
I can see the current score at 
```
$ cat /proc/593564/oom_score
740
```
And by the time it was killed:
```
May 12 14:59:28 rye kernel: Out of memory: Killed process 572921 (java) total-vm:6573116kB, anon-rss:2532940kB, file-rss:0kB, shmem-rss:6344kB, UID:1000 pgtables:5640kB oom_score_adj:0
```
I don't know how to check when the OOM killer will start acting though.

**potuz** 18:51
But I just relaunched and Catalyst is the highest memory hog, at 1.4Gb then Teku at 1Gb and then prysm at 600Mb

**ryg9705** 18:54
Do you have some swap space?

**ryg9705** 18:54
Something like zram where it compresses pages in ram?

**potuz** 19:02
I may but too much of a hassle, I'll just restart it whenever it dies again

**potuz** 19:02
it probably died cause I left compiling catalyst to send the forked block

**potuz** 19:03
how do I decode a transaction from the raw hex? or where in the hex string is the hash so that I can request it from my node?

**m.kalinin** 19:12
There is no hash in the hex string, the hash is `keccak256` of RLP encoded transaction. Send me your string I will get back with its hash

**potuz** 19:19
thanks, I hashed it then. but isn't there a direct way that if you give me the string, I can ask my node for the transaction?

**m.kalinin** 19:20
I don't think so

**potuz** 19:20
Also <@!363800010518822915> I restarted my prysm beacon, and now I'm flooded at each slot with 
```
[2021-05-12 16:19:48]  WARN rpc/validator: Not connected to ETH1. Cannot determine validator ETH1 deposit block number
```
And
```
[2021-05-12 16:20:13] ERROR powchain: Unable to process past headers not found
```
But the chain is following the right application data and is syncing

**m.kalinin** 19:20
as when you submit transaction you got its hash in the response

**potuz** 19:21
Do I need to wipe my db and resync to get rid of these messages?

**potuz** 19:21
Yeah, I'm trying to see a transaction that wasn't mine, included in a block

**m.kalinin** 19:22
hm, then you may get its hash from the block

**potuz** 19:24
don't I get the raw transaction in the block?

**m.kalinin** 19:24
if you know the block of course

**potuz** 19:24
"0xf901f5018504a817c800830213af8080b901a0608060405234801561001057600080fd5b50610180806100206000396000f3fe608060405234801561001057600080fd5b50600436106100365760003560e01c80632e64cec11461003b5780636057361d14610059575b600080fd5b610043610075565b604051610050919061010e565b60405180910390f35b610073600480360381019061006e91906100d6565b61007e565b005b60008054905090565b806000819055507f2fd81fd19d3c5c4b396dd13f451dafc8bcac1b3094c49c5fa90e68456323f0e36000546040516100b6919061010e565b60405180910390a150565b6000813590506100d081610133565b92915050565b6000602082840312156100e857600080fd5b60006100f6848285016100c1565b91505092915050565b61010881610129565b82525050565b600060208201905061012360008301846100ff565b92915050565b6000819050919050565b61013c81610129565b811461014757600080fd5b5056fea26469706673582212208f16d1f76eda62fba27968aa92fb63afe2a734d059ef049f97501c85f918c5b364736f6c6343000801003382059fa00375232cb61087aa99ec157317d072b142726d3dd17c8010b8b6883699fe3ce5a07e866ab8dd95fe64478f9871aad35b42b10158dabb4210efd2dc996964f736a3"

**potuz** 19:24
this is the string in block 281

**potuz** 19:24
I think this was the contract deployment

**m.kalinin** 19:24
yes, it is. that was mine

**potuz** 19:24
🙂

**potuz** 19:25
I thought it was this `TransactionType || TransactionPayload`

**m.kalinin** 19:25
oh, I see what you mean. you're looking at beacon block data, right? I was talking about `eth_` JSON-RPC 🙂

**potuz** 19:25
ohh right

**potuz** 19:25
I can get the eth1 block thanks

**potuz** 19:26
not used to looking into eth1 🙂

**m.kalinin** 19:26
so, you may get execution block hash from the beacon chain and then curl data from your execution node

**potuz** 19:26
yes right

**potuz** 19:28
Oh no, wiping my dpbase did not help, I am being flooded with those ETH1 messages, my deposits should come soon

**potuz** 19:38
Ahh, ok, I think I understood this error, it's because the genesis time was before 2*ETH1_FOLLOW_DISTANCE ago, so hopefully this will solve itself in a little bit

**schone_wizard** 20:01
hmmm why does the block explorer show my deposits as invalid?

**schone_wizard** 20:02
same with <@!755590043632140352> deposits i think

**schone_wizard** 20:02
[attachment: unknown.png]

**potuz** 20:02
Oh I hadn't seen that

**potuz** 20:02
I thought I sent 80 valid and 60 invalid

**potuz** 20:03
That's probably an issue with the explorer

**potuz** 20:04
although my deposits should come in in 3 slots

**potuz** 20:04
oh perhaps I counted wrong the follow distance

**schone_wizard** 20:06
i dunno about yours but i didnt intentionally try to send invalid deposits so im not sure what would be wrong with them

**potuz** 20:14
well, I think mine are fine, and if I am not wrong the transaction got included in block 374

**schone_wizard** 20:19
i guess we'll find out tonight

**potuz** 20:20
Yeah so it's funny when Genesis is at 0. I thought the deposits should have been seen already

**potuz** 20:21
And I didn't get any logs

**schone_wizard** 20:52
didnt you used to have an eth1 vote script that tallied up the votes?

**schone_wizard** 20:52
from back then

**schone_wizard** 21:07
<@!755590043632140352> do your individual pubkeys deposited show this as well:

**schone_wizard** 21:07
[attachment: unknown.png]

**schone_wizard** 21:07
?

**potuz** 21:08
I suppose so, it's the same backend

**potuz** 21:13
I'll take a look at this when the kids fall asleep but I think I sent the right transactions. And tested the s same script on local testnet several times

**schone_wizard** 21:54
i didnt have any problems either on the local testnet so hopefully i didnt screw up the fork ID but otherwise i think it should be fine, or hoping so at least

**potuz** 23:40
Oh, I'm getting logs of invalid deposits

**potuz** 23:40
here

**potuz** 23:42
I can send the script that sent the deposits, if you want to review it, it's the same on the PR for deposits, with the fork and chain_id to match nocturne

**potuz** 23:42
I do not know why it's rendered invalid here.

**potuz** 23:42
will send some more

**potuz** 23:49
Just if anyone wants to check this, I just sent for 
```
pubkey: 9813e6ee4dcecd6b4daca2d712c356f6b1e59ceed5b36d279ae719bc00e2eee31d4f59e753eeb6543990778fd144958d
transaction hash: 0xb2937a8f9444b6edf047ff018e03d6d9736190edacaf816469302147f9ae1c6f
```
(and 119 more), exactly same method as the previous time, deposits for the very same validators. The transactions will come in the next Teku block that I publish. I am testing the same script on a local testnet and its working


### 2021-05-13

**potuz** 00:14
Here's the block:
https://nocturne.rayonism.io/block/3655

**potuz** 00:14
But the 120 deposits did not enter

**potuz** 00:15
only 77 transactions.

**potuz** 00:15
because of the gas limit

**potuz** 00:25
thought the string was wrong, but appears fine: here's the input string for one of those deposits

**potuz** 00:28
```
22895118
0000000000000000000000000000000000000000000000000000000000000080
00000000000000000000000000000000000000000000000000000000000000e0
0000000000000000000000000000000000000000000000000000000000000120
87bd6de5d920b138ca7fa986218624a6d47848b997ca8ff9c099c42e8c3e3ffe
0000000000000000000000000000000000000000000000000000000000000030
ae7a8518d7ceb5e0f79db4c1e3eb6a6f9cea39877bcce3f1df7b9d92d7c25684
e6ddd338fbfe04d61cf655e47e0bf07c
00000000000000000000000000000000
0000000000000000000000000000000000000000000000000000000000000020
00042620e67c4c46785c41536a97ab2dcec14584d9e22d404f3f9c2e7579b6b6
0000000000000000000000000000000000000000000000000000000000000060
a00d93434ecad82e2b403fd95ac47a81a0dfbaabd48f210528ad48e3e3644e69b691ceab28ee8de2531f30b17378001f0a7ca8cce63623383745f2cbe4cee9ac11c057ba9ce2b9779f398aa4572d5e2065221222dc11fba49cb1498133931cc9
```

**potuz** 00:29
Here´s the corresponding entry in the deposit data generated by eth2-val-tools:
```
{"account":"m/12381/3600/242/0/0","deposit_data_root":"87bd6de5d920b138ca7fa986218624a6d47848b997ca8ff9c099c42e8c3e3ffe","pubkey":"ae7a8518d7ceb5e0f79db4c1e3eb6a6f9cea39877bcce3f1df7b9d92d7c25684e6ddd338fbfe04d61cf655e47e0bf07c","signature":"a00d93434ecad82e2b403fd95ac47a81a0dfbaabd48f210528ad48e3e3644e69b691ceab28ee8de2531f30b17378001f0a7ca8cce63623383745f2cbe4cee9ac11c057ba9ce2b9779f398aa4572d5e2065221222dc11fba49cb1498133931cc9","value":32000000000,"version":1,"withdrawal_credentials":"00042620e67c4c46785c41536a97ab2dcec14584d9e22d404f3f9c2e7579b6b6"}
```

**potuz** 00:31
And here's the command that I used to generate the deposit data:
```
eth2-val-tools deposit-data --source-min 240 --source-max 360   --fork-version 0x00000702   --validators-mnemonic "the mnemonic proto gave me"   --withdrawals-mnemonic="some randon mnemonic cause devnet eth can be thrown"   > "$TESTNET_NAME"/private/$VALIDATOR_NODE_NAME/depositdata
```

**potuz** 00:31
That string seems ok to me...

**potuz** 00:32
So it beats me, why these deposits are being considered invalid

**potuz** 00:38
Sorry that I keep flooding the channel, but I just sent those deposits, those were the only transactions this epoch, and now we are not finalizing, even with participation > 80%

**potuz** 00:54
and back to finalizing. Seems like any transaction causes reorgs on the eth1 chain

**potuz** 00:55
I cannot find any mistake in those deposits.

**potuz** 01:11
Ok, I promise is the last one, but I just do not understand at all that block that included the deposits. it contains 77 transactions all with `"gas": "0x17318"`, and `¨gasPrice": "0x4"`, now 77 times `0x17318` is `0x6F9E38` which is way more than the gas limit of `0x400000`, if I multiply by 4 it's even more. so how can those transactions be included in the first place? It claims that the gas used was `0x3ef173` which is way less than the sum of the `gas`  entry on each transaction, with or without multiplying by the gas price. I'd love to be enligtened. But to the risk of noone checking the deposit up there: that one seems more important, that deposit is right as far as I can tell, and is still considered invalid by the network.

**protolambda** 01:50
Thanks for looking into this, seems strange indeed. Deposits have a variable gas cost though, the gas limit per tx isn't the same thing. If you look at the gas_used field in the execution payload, it's under the block gas limit

**protolambda** 01:52
I'll help debug and make some test deposits myself tomorrow. Afk currently

**potuz** 01:55
Ah that shows my lack of knowledge of eth1, I thought the block would have the actual gas used

**potuz** 01:55
Thanks that explains it

**potuz** 01:58
But the deposits I still don't understand why they aren't included. I do have a theory though, will test if this last batch enters before

**terence0083** 02:18
Fyi i brought the prysm validators down for a good hour to debug a syncing error. I just fixed it and they are operational again

**chrishobcroft** 07:52
Failures reported when trying to register at https://nocturne.rayonism.io/register and https://nocturne.rayonism.io/resend - I think it's some issue with mail server sending validation links.
[attachment: unknown.png]

**raphael1234** 09:16
pretty sure it is not supposed to work after all 😆

**m.kalinin** 09:22
We have non-zero `genesis_validators_root` for the devnet. Could it be the problem for `eth2-vals-tool` that does not take real `genesis_validators_root` in account and uses `Bytes32()` instead?

**m.kalinin** 09:42
Related question: is `genesis_validators_root` always zero for deposits?

**dkdkdkdkdkdk** 09:46
could the links in https://fork.nocturne.rayonism.io/#nav-block-tree lead to https://nocturne.rayonism.io/?

**potuz** 09:58
I don't think so, the deposit does very simple checks then packs the data given and hashes it to check against the provided root
```
        // Compute deposit data root (`DepositData` hash tree root)
        bytes32 pubkey_root = sha256(abi.encodePacked(pubkey, bytes16(0)));
        bytes32 signature_root = sha256(abi.encodePacked(
            sha256(abi.encodePacked(signature[:64])),
            sha256(abi.encodePacked(signature[64:], bytes32(0)))
        ));
        bytes32 node = sha256(abi.encodePacked(
            sha256(abi.encodePacked(pubkey_root, withdrawal_credentials)),
            sha256(abi.encodePacked(amount, bytes24(0), signature_root))
        ));

        // Verify computed and expected deposit data roots match
        require(node == deposit_data_root, "DepositContract: reconstructed DepositData does not match supplied 
```
If anything, the `genesis_validators_root` would play a role in the way clients handle deposits, but prater is working fine (by the way, I deposited to prater with a version of this script and worked fine)

**lukaszrozmej** 09:59
<@!203220829473996800> we released new version with receipt fix: https://github.com/NethermindEth/nethermind/releases/tag/1.10.70 && https://hub.docker.com/r/nethermind/nethermind/tags?page=1&ordering=last_updated&name=1.10.70

**protolambda** 10:01
It's an explorer for a devnet, meant to run for just a week. So yeah, no registrations

**m.kalinin** 10:02
Agree. I've been checking the state and deposit index is zero, likewise deposit count in eth1 data. So, it must be eth1 related issue. First thought was it's been on eth2 because we saw logs in one of deposit transaction receipts that signifies that deposit is valid, or maybe not? 🤔

**m.kalinin** 10:02
Could you, please, give me a hash of one of your valid deposit transactions?

**potuz** 10:06
This transaction went in the last batch of 120 deposits I made. Just waking up here, I see the eth2 side saw those deposits already, haven't checked if they are cosnidered valid or not

**potuz** 10:06
https://discord.com/channels/595666850260713488/826479341784662056/842186752919601154

**potuz** 10:15
The one thing I did that is non-canonical is that I sent the same deposits with the same nonces on two different Catalysts here, one connected to Teku and one connected to Prysm. To increase the chances that they will be included faster. The first node proposing them was Teku on block 374. Then Prysm sent its share when it got to propose a block. My understanding is that those transactions would have been rendered invalid by the prysm Catalyst when assembling the block later on, since by then, it had already included the eth1 block from the first batch of deposits. The block that prysm proposed first after that is 393. It included 100 regular transactions and 4 remaining deposits that hadn't fit in the block proposed by Teku. Then I sent 60 invalid deposits (wrong fork) in block 904 and finally 120 good ones that were spit in 77 in block 3655 and block 4250,

**potuz** 10:16
I extracted the data of the transaction that went through my node from the ETH1 block with hash `0xee883bc0b4885f50af201fe1e9f86e5928d022082e176b96f5f7549fed0b944a`

**potuz** 10:21
FWIW, just to make sure it's not the way that Teku packs the transactions, I am just sending again the same 120 deposits from prysm. This is the last of them. 
```
Sent deposit for pubkey: 9813e6ee4dcecd6b4daca2d712c356f6b1e59ceed5b36d279ae719bc00e2eee31d4f59e753eeb6543990778fd144958d
tx hash: 0x22a31f522c9443b72a2c9e24299eb9f65556b65373067cdcf6dc732e0c9592f1
```
Will be in the next Prysm block I propose.

**m.kalinin** 10:22
I am restarting my local geth in archive mode to grab the trace of this old transaction

**m.kalinin** 10:28
There was no `REVERT` in that transaction which would be the case if one of `require` checks that are triggered after `DepositEvent` emission failed. So, it should be deposited successfully

**m.kalinin** 10:32
This is one of the latest eth1 data votes from Teku: https://nocturne.rayonism.io/block/6754

**m.kalinin** 10:34
And I see a lot of votes with 0 deposits, eth1 data haven't been updated since genesis due to issues with eth1 data poll. It explains why no deposits are reflected in the state

**potuz** 10:41
yeah that I would understand

**potuz** 10:41
but they rendering invalid is a different beast. Perhaps I have a ghost problem, and is Prysm showing me the 60 invalid deposits on every slot, instead of all the other ones

**potuz** 10:43
what bugs me is that I should have seen the logs in slot 2048+`slotN` where `slotN` is when I included the deposits

**potuz** 10:43
and I didn't get any logs by then

**m.kalinin** 10:44
What logs have you expected to see?

**potuz** 10:45
debug logs showing that a deposit was processed, the index number and the merkle tree root

**potuz** 10:46
So regardless of inclusion in the chain, when a deposit is received after the `ETH1_FOLLOW_DISTANCE` has passed, I should have seen the log of the deposit being processed

**m.kalinin** 10:48
eth1 data hasn't been updated in the state ever, there is no deposits to the beacon chain observation, nothing to process

**potuz** 10:52
Yeah it may well be that I had a shift of one entire voting period of thinking. Eth1 Data contains the vote for the block hash of the block up to the end of the previous to the previous voting period (I was thinking the previous) so still you process deposits and see those logs of deposits even regardless of eth1 data being changed or not

**potuz** 10:53
my point is that those logs of processing deposits should be there independently of eth1 data having changed or the beaconchain having reached a majority vote on eth1. as long as the deposits are older than the follow distance I should see them

**potuz** 10:55
but it's true that I may have been expecting them too early. Then I went on a bike ride in the next period when they probably appeared and I didn't see them

**potuz** 10:55
and lost them

**m.kalinin** 10:57
you mean logs of deposits being fetched from eth1 endpoint?

**protolambda** 10:57
Fyi, currently I'm running some of the deposit tooling that I wrote for debugging the prysm incident to take a look at eth1 data voting, the deposit tree, and deposit validity

**potuz** 10:59
Thanks <@!203220829473996800> It just occurred to me that I'm being very silly, it should be trivial to check this from the client

**potuz** 11:00
~~ok, indeed this is stupid the metric of the deposit count only updates with valid deposits~~

**potuz** 11:01
so the clients are seeing the right amount of valid deposits, both my nodes are reporting 270 deposits

**potuz** 11:02
I may be wrong there, will check prysm code

**potuz** 11:03
Ok, it's not wrong, `powchain_valid_deposits_received 270`

**potuz** 11:05
however I cannot account for that number 🙂

**protolambda** 11:10
<@!755590043632140352> the first voting period is just a lot of votes for 0 deposits (not enough distance to deposits I think): https://gist.github.com/protolambda/750eb8f68cd58d6748dcd055a0e16b6a
Note that all the Prysm nodes fail to vote for valid eth1 data, and just vote random instead.
Running it on the other 3 periods next

**potuz** 11:11
yeah I don't mind validators not being included, I worried about the deposits being considered invalid

**potuz** 11:12
which I am not sure now. I am getting lots of 
```
[2021-05-13 08:11:48]  WARN rpc/validator: Invalid Eth1 deposit
```
From my node

**potuz** 11:12
but I did send 60 invalid deposits

**m.kalinin** 11:15
I grabbed data from the recent finalized state and there are `246/593` of non-zero deposit votes. Not that representative though, but the state at the end of the previous voting period seems to be unreachable. Also, there are missed slots and total votes count must be `736` instead of `593`. So, `246/736` correct votes seems to be too low

**m.kalinin** 11:18
btw, Do we have a representation of eth1 data voting in the explorer?

**potuz** 11:18
My confusion boils down to this: I sent 200 valid deposits and 60 invalid. <@!489217181104734219> sent 10 valid, my node reports 270 valid. Anyway, we'll find out if we ever achieve a majority

**m.kalinin** 11:20
We need to do something to get to this majority.  At least, it worth restarting nethermind nodes with the recent fix which should allow for correct receipts processing

**protolambda** 11:21
the first 2 periods had a majority, but voted for 0 deposits. I'm debugging the 3rd now

**potuz** 11:23
that's already wrong there 😦

**potuz** 11:28
Oh crap my own scripts do not work to analyze voting periods because of `from eth2spec.spec0 import spec`

**potuz** 11:28
is there a merge version of that <@!203220829473996800> ?

**potuz** 11:28
the beacon state otherwise appears as invalid

**protolambda** 11:29
`from eth2spec.merge import spec`

**protolambda** 11:30
and use the latest dev eth2spec as git dependency

**potuz** 11:30
didn't work from my pip installed version of the

**potuz** 11:30
ahh ok

**protolambda** 11:30
`pip install "git+https://github.com/ethereum/eth2.0-specs@dev"`

**protolambda** 11:31
FYI, added the other voting periods to my gist. Will now add the last ongoing period. The 3rd didn't reach 50%+

**potuz** 11:31
```
python ~/votes.py  
Voting summary for slot: 7056
Voting period starts:6144  ends:8192
0x52a5c3b122dedd6d77f48b8597da1b0bd15c1a19ae5b393e02365dc8b49b07d3 : 1
0x7a464c534f601c885b56fc2feac66a82c2d6fd5706cf76ec3e05cca3160949a2 : 150
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 241
0xcc33243c96e018d263eaa63e63a1fb162b5275f86eaf04dba7418edcd08994d8 : 292
0xe2c45fb77b90b85f682efff288d6662710a10d91a00968de72d6bb99f3661a81 : 1
0x14addae055ee2188666d351eaba322fb5af1028132800809b5af181da01bede9 : 1
0x64751cabe19ee4e7e6d1d177affae2bfb776238f5e4d27d31781e1ac53a9fdb6 : 1
0x1c4c0e7697db815eb95aa99f976499f9a03407670b0e4bf74c78245838a987e4 : 1
0x95fc54d900e1
```

**potuz** 11:31
I am getting three hashes and then a lot of random votes

**potuz** 11:32
One of the largest hashes is genesis

**m.kalinin** 11:33
is it deposit count to the right?

**m.kalinin** 11:33
or is it votes?

**potuz** 11:33
```
Error: invalid merkle root (remote: c83d75753f6fd3eccee45373b4cfb9f2a1c4cab7861b815445d40e61b49c0c1a local: 13fbad4f6e51fb0aed0fbc5943cdde7cd5514e1395a334ad190a2c5269b9ee62)
##############################
 
````

**potuz** 11:34
```
WARN [05-13|08:31:31.241] Served consensus_newBlock                conn=127.0.0.1:57616 reqid=2027  t=14.823168ms err="invalid merkle root (remote: c83d75753f6fd3eccee45373b4cfb9f2a1c4cab7861b815445d40e61b49c0c1a local: 13fbad4f6e51fb0aed0fbc5943cdde7cd5514e1395a334ad190a2c5269b9ee62)"
```

**potuz** 11:34
That's my Catalyst

**potuz** 11:34
It's votes

**dkdkdkdkdkdk** 11:35
what do you mean by random? they aren't valid eth1 blocks?

**protolambda** 11:36
that's what honest nodes vote for when they can't get a working eth1 connection, which is weird, since the eth1 connection is definitely working. It's some prysm bug specific to the merge prototype I think

**potuz** 11:36
```
ERROR[05-13|08:31:31.241] 
########## BAD BLOCK #########
Chain config: {ChainID: 702 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, YOLO v3: <nil>, Engine: unknown}
Number: 5437
Hash: 0x96583221bcb0a13476a5706739690d88c27126e225fd108d614e23e51f3034ba
     0: cumulative: 50646 gas: 50646 contract: 0x0000000000000000000000000000000000000000 status: 1 tx: 0x6d45dc9d968ceea591fee362778475df121b87c2eb9f60ff317b94414064359b logs: [0xc001f86160] bloom: 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000004000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000400000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000008000000000000000000000000 state:
```

**potuz** 11:36
prysm should be voting correctly though

**potuz** 11:36
at least I tested it thoroughly with Catalyst

**protolambda** 11:37
the ongoing voting period
[attachment: message.txt]

**m.kalinin** 11:37
that seemed to be yours, https://nocturne.rayonism.io/block/7053

**potuz** 11:37
yeah I was supposed to send the deposits

**potuz** 11:37
in that block

**dkdkdkdkdkdk** 11:38
shouldn't they vote for `state.eth1_data` per the spec?

**potuz** 11:38
it's an error when trying to serve the block to the beacon chain

**m.kalinin** 11:41
this is weird, was it the same catalyst that has produced this block?

**potuz** 11:42
that's the catalyst connected to my prysm node...

**protolambda** 11:42
`0x7a464c534f601c885b56fc2feac66a82c2d6fd5706cf76ec3e05cca3160949a2` = exec block hash of slot 4096
`0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4` = exec block hash of genesis
`0xcc33243c96e018d263eaa63e63a1fb162b5275f86eaf04dba7418edcd08994d8` = slot 3509

**protolambda** 11:46
To me it looks like some prysm and nimbus nodes have wrong deposit contract configuration (wrong address or wrong deployment block, or maybe even different seconds-per-eth1-block)

**protolambda** 11:47
Anyway, that's the voting part. Is there a bug with individual deposits as well?

**potuz** 11:55
hard to know now, we'll figure out when we reach majority. <@!363800010518822915> did you launch the prysm team's nodes with `--contract-deployment-block 0`? it looks like your nodes are voting incorrectly, and mine is voting correctly (I launched with that flag)

**protolambda** 11:59
<@!755590043632140352> are you sure? See gist, your prysm+catalyst node is voting for ~~random block hashes~~. Edit, not completely random, but not majority either

**protolambda** 12:02
Actually, it looks like you have two different votes for the `0x0fac32e8e3560aa258d71e2c672138332d0ae1bb7ba157aeb239e17bebbc13a4` block hash in eth1 data, but with different deposit tree roots

**protolambda** 12:02
Did the Prysm merge prototype include the fix for the mainnet deposit incident?

**potuz** 12:02
seens allright to me, by the end of the period https://gist.github.com/protolambda/750eb8f68cd58d6748dcd055a0e16b6a#file-nocturne_voters_period2-txt-L1514

**protolambda** 12:03
How about the one right above?

**protolambda** 12:03
10 deposit difference, but same block hash

**potuz** 12:04
Interesting, missed that, let me check if they happened between my deposits and <@489217181104734219>'s

**potuz** 12:06
The blocks that voted for  140 deposits are 4325,4190,4177

**potuz** 12:08
The blocks for 150 deposits are 4491,4828,4837,5017,...

**potuz** 12:09
now my last round of deposits for that period came in slot 904 where I send the ones I think are invalid

**protolambda** 12:10
Maybe it's some bug with the voting period boundaries. The `SECONDS_PER_ETH1_BLOCK` is set to 12, unlike mainnet/prater.

**potuz** 12:10
<@!489217181104734219> went to 1872

**potuz** 12:12
So notice that the difference is really at the boundary: all proposers after the 2048*2 mark voted for 150 deposits, while all before that boundary voted for 140

**potuz** 12:12
so it seems to me that my node is voting consistently

**potuz** 12:13
Given that <@!363800010518822915> has 110 votes for the genesis block I would go ahead and bet that he forgot to pass the deployment block 0 flag

**protolambda** 12:13
https://gist.github.com/protolambda/84d07e12e7e0cea94a15df723919b227
Individual slot-by-slot votes for ongoing voting period

**potuz** 12:14
Ok, so in this period I think the right deposit count should be 227

**protolambda** 12:16
I passed that deployment block 0 flag to all my prysm nodes. Combined with Geth it votes for genesis, and combined with nethermind/besu it votes random

**potuz** 12:18
Something is very very off! after relaunching my prysm node, it went from 270 valid to 
```
powchain_valid_deposits_received 69
```
But still reports a total of 270

**m.kalinin** 12:18
nethermin has this update for block receipts now

**protolambda** 12:19
oh right, would that affect the deposit voting?

**potuz** 12:19
It's hard to know what's going on, my last sucessful prysm proposal was voting for the right number of deposits and the right hash to my mind: https://nocturne.rayonism.io/block/6690

**m.kalinin** 12:20
I think yes. Here is the message from Luk, https://discord.com/channels/595666850260713488/826479341784662056/842340363598561291

**potuz** 12:20
yes, all nethermind running nodes should be voting wrong I think since they weren't keeping receipts

**protolambda** 12:22
rolling out nethermind updates now 🙂

**m.kalinin** 12:23
I guess you will need to wipe out db

**protolambda** 12:23
I'm going to try `--deposit-contract "0x4242424242424242424242424242424242424242"` in prysm. The CLI flag is duplicate with the chain config. I wouldn't be surprised if it's yet another config initialization bug.
Edit: checked with `eth/v1alpha1/node/genesis` api, and deposit contract was correct

**protolambda** 12:24
Sure, will resync nethermind nodes first

**protolambda** 12:33
Ok, resynced lighthouse and prysm, teku about to finish, and nimbus is going (slower, due to nethermind websocket interaction issue I guess).

**protolambda** 12:39
https://nocturne.rayonism.io/block/7388 The nethermind update helped, my lighthouse-nethermind node is voting correctly now

**m.kalinin** 12:40
yay!

**protolambda** 12:42
If we can solve the remaining prysm eth1 data voting issue, we can have deposits. But if not, no problem, it was a prototype and we'll separate the consensus API from the use JSON-RPC, so this bug may not exist anymore then.

**terence0083** 12:42
No i did not. I will do that in a bit

**potuz** 12:43
Yeah that was a safe bet, I guess we'll see the deposits coming in in the next periods then

**schone_wizard** 12:50
Guys sorry I’m out of the convo. Just had to pull an all nighter for work. I’ll be here later today

**m.kalinin** 14:13
I'd wait for deposits to get inducted and try to peer execution engines tomorrow, wdyt?

**potuz** 14:14
Voting hasn't gotten any better this period. Hopefully next one that starts soon:
```
Voting summary for slot: 7862
Voting period starts:6144  ends:8192
0x7a464c534f601c885b56fc2feac66a82c2d6fd5706cf76ec3e05cca3160949a2 : 257 (slot 4096)
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 456  (genesis)
0xcc33243c96e018d263eaa63e63a1fb162b5275f86eaf04dba7418edcd08994d8 : 556  (slot 3509)
```

**protolambda** 14:15
Just got my prysm-nethermind node back in sync after tweaking the `isEth1NodeSynced` function. Let's see if it's able to produce valid eth1 data votes. It's all due some weird race condition(s) between the sync and eth1-deposit services.

**m.kalinin** 14:17
btw, <@!203220829473996800> do you run your prysm nodes with `--contract-deployment-block 0`?

**protolambda** 14:18
yes, since the start

**potuz** 14:18
<@!363800010518822915> I'm in trouble, I'm stuck with my prysm node that can't propose. I submitted a bunch of deposits today, and whenever prysm wants to propose needs to send those deposits, but Catalyst complains of a bad block as in the message above and it doesn't allow the block to go through, This is on a vanilla merge as well. This shouldn't happen
[attachment: beac.jpg]

**potuz** 14:19
will not be able to look into this until very late tonight

**m.kalinin** 14:20
So, Prysm asks Catalyst to assembled a block. And then this block is not accepted by the Catalyst instance that has assembled it?

**potuz** 14:20
yes

**potuz** 14:21
alway the same error message:
```
WARN [05-13|10:49:36.281] Served consensus_newBlock                conn=127.0.0.1:57616 reqid=4356  t=12.546509ms err="invalid merkle root (remote: c83d75753f6fd3eccee45373b4cfb9f2a1c4cab7861b815445d40e61b49c0c1a local: 13fbad4f6e51fb0aed0fbc5943cdde7cd5514e1395a334ad190a2c5269b9ee62)"
```

**potuz** 14:21
Nothing in the beacon side

**m.kalinin** 14:21
and this block seems to be sent to the wire as well as I can see it in my logs

**potuz** 14:22
yeah the beacon is sending it fine and it is not being accepted by Catalyst

**potuz** 14:23
I'm running with the wrong setup with logs in the foreground so I'm loosing a lot of logs quickly from the validator/beacon. Will fix this later tonight by the end of the day

**potuz** 14:25
I think if we peer the eth1 side this should be resolved hopefully

**m.kalinin** 14:25
I would assume it would not be sent to the wire if execution engine didn't accept corresponding execution payload

**potuz** 14:26
yes the validator checks the block before sending it, I do not know what is going on. Even worse: I tried to do this purposedly and couldn't yet 😓

**terence0083** 14:29
<@!755590043632140352> To recover, I think you can start fresh beacon node and catalyst. To debug and fix this issue live, i dont know how to do it yet

**potuz** 14:30
yeah, I'm worried if I do this you mean wiping all the dbases right? This should also clear the mempool of catalyst and then those deposits will be effectively gone right?

**potuz** 14:31
But whatever it is, this should not be happening, we should not send blocks we ourselves do not accept

**m.kalinin** 14:31
I am also wondering what happens with Catalyst in this case

**potuz** 14:31
I'll wait to see if I am proposing in the next couple of minutes before I bring my kid to daycare, to check the logs

**potuz** 14:32
There's a chain reorg right after the next block is accepted

**m.kalinin** 14:38
do you have logs of this reorg? can you share them?

**m.kalinin** 14:46
To debug this weird case we would need to grab a trace of a block from Catalyst when it assembles block and compare it with the trace of block processing. Which sounds like nearly infeasible thing

**potuz** 15:01
Coming back from school, will send you the next one.

**potuz** 15:02
It would be much easier to read had I sent only one deposit :)

**m.kalinin** 15:02
It could not appear if you did one

**potuz** 15:05
Could this have to do with my restarting the beacon node? Since the beacon is the only connection of Catalyst with the outside world, although  it's true that on resyncing, the beacon will send the application blocks to my Catalyst.

**potuz** 15:38
Voting is looking just as bad:
```
Voting summary for slot: 8247
Voting period starts:8192  ends:10240
0xa9dfb3183215750d5d04481e1dbb388f4d0fe4133410e74d44991a9acc75f358 : 10 (right vote: slot 6144)
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 9 (genesis hash)
0x334bbb2ccd45f1bd29cd2aa9f0a07eef37cffc152acb2a3b86ee2228aacb8935 : 18 (Who understands this one? block 5602)?
```

**potuz** 15:42
<@!425572898787426305> you are the first one int the period voting for that weird hash that wants to become a majority

**potuz** 15:42
in block 8196

**potuz** 15:44
is the Besu team running Teku or something else? seems Teku with all combinations is voting for that hash

**potuz** 15:44
Then after a majority is formed, it's hard to say

**potuz** 16:07
<@!203220829473996800> <@!425572898787426305> This does look like a `SECONDS_PER_ETH1_BLOCK`  issue:
```
$ echo 5602*12/11  | bc
6111
```
which is awfully close to 6144, can anyone confirm if Teku is not using 11 seconds instead of 12?

**potuz** 16:07
all teku nodes regardless of eth1 client are voting for the hash at slot 5602

**potuz** 16:07
that matches an 11 seconds setup

**m.kalinin** 16:17
hmmm, let me take a look

**m.kalinin** 16:23
so deposit data looks good in the vote, while the hash isn't

**potuz** 16:24
But deposit data is not that good of a measure cause deposits were really sporadic

**potuz** 16:24
I'm putting my money in the 11 seconds

**potuz** 16:25
If that's the root, joining the two highest voted hashes will solve majority

**protolambda** 16:32
What do you get from `/eth/v1/config/spec`? That should list the active configuration, and it's `SECONDS_PER_ETH1_BLOCK: 12` for me

**potuz** 16:36
Here are the Catalyst logs and the validator log, I'm a bit surprised that you get these blocks, since the validator claimed it couldn't propose:
```
[2021-05-13 13:28:48] ERROR validator: Failed to propose block error=rpc error: code = Internal desc = Could not process beacon block: could not process block: invalid merkle root (remote: c83d75753f6fd3eccee45373b4cfb9f2a1c4cab7861b815445d40e61b49c0c1a local: 13fbad4f6e51fb0aed0fbc5943cdde7cd5514e1395a334ad190a2c5269b9ee62) pubKey=0xabf18d74ee18
```
https://gist.github.com/potuz/b8df0bacecd8bc347fd3a532d290e820

**m.kalinin** 16:37
it's 12 on my nodes

**potuz** 16:37
It's 12 here, as well, but that's what's stated in the config yaml as well. The question was if this was implemented within Teku correctly

**m.kalinin** 16:38
yep

**m.kalinin** 16:38
I am seeing this one in the trace of catalyst that is being run on my local machine

**potuz** 16:38
voting for 5602 is a very odd hash to vote, and it would be a fine hash if the slots were 11 seconds

**m.kalinin** 16:39
could you please add logs of reorg that happens after this bad block

**potuz** 16:39
oh yeah forgot to mention, no reorgs this time

**m.kalinin** 16:39
I have different block numbers:
```
block lighthouse: 4697, 0xa9dfb3183215750d5d04481e1dbb388f4d0fe4133410e74d44991a9acc75f358
block teku: 4288, 0x334bbb2ccd45f1bd29cd2aa9f0a07eef37cffc152acb2a3b86ee2228aacb8935
```

**potuz** 16:40
continues like so
```
INFO [05-13|13:29:00.597] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="421.393µs" mgasps=0.000   number=6614 hash=b2c6c1..65c6c1 dirty=23.48KiB
INFO [05-13|13:29:24.162] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="362.785µs" mgasps=0.000   number=6615 hash=d07dbc..9fe637 dirty=23.48KiB
INFO [05-13|13:29:36.213] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="384.493µs" mgasps=0.000   number=6616 hash=cf34f1..c43e1e dirty=23.48KiB
INFO [05-13|13:29:48.132] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="278.58µs"  mgasps=0.000   number=6617 hash=cff6f8..35cb45 dirty=23.48KiB
INFO [05-13|13:30:12.396] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="270.752µs" mgasps=0.000   number=6618 hash=a475cc..087b57 dirty=23.48KiB
INFO [05-13|13:30:24.244] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="313.785µs" mgasps=0.000   number=6619 hash=d5d013..c21699 dirty=23.48KiB
INFO [05-13|13:30:36.220] Imported new chain segment               blocks=1 txs=0   mgas=0.000 elapsed="304.864µs" mgasps=0.000   number=6620 hash=79177d..e6cb9b dirty=23.48KiB
```

**potuz** 16:40
Those seem valid hashes

**m.kalinin** 16:41
btw, eth1 block timestamps might not work correct for the voting process as we have missed slots and time diff between blocks isn't always a constant

**potuz** 16:42
```
Voting summary for slot: 8605
Voting period starts:8192  ends:10240
0xa9dfb3183215750d5d04481e1dbb388f4d0fe4133410e74d44991a9acc75f358 : 57 (6144)
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 92   (genesis)
0x334bbb2ccd45f1bd29cd2aa9f0a07eef37cffc152acb2a3b86ee2228aacb8935 : 140  (5602)
```

**potuz** 16:42
I am posting the eth2 block that included them, not the eth1 height

**protolambda** 16:42
found the teku bug I think: https://github.com/txrx-research/teku/blob/8b2d8fa7e6021de2fa360e391304d7b4258c9510/pow/src/main/java/tech/pegasys/teku/pow/api/Eth1DataCachePeriodCalculator.java#L35

**protolambda** 16:43
It's loading the `SECONDS_PER_ETH1_BLOCK` from a deprecated global static variable, that is set to 14, and doesn't seem to be changed anywhere in the codebase

**m.kalinin** 16:45
great work Proto!

**m.kalinin** 16:45
let me make a fix

**potuz** 16:46
nice!

**protolambda** 16:46
At least, I think that's it. It's not the `11` we were looking for though

**potuz** 16:46
it's fine because then you need to multiply the eth1 block number

**potuz** 16:47
hmm still doesn't match

**potuz** 16:47
😦

**protolambda** 16:47
ahh, and with missed blocks it then makes sense that it's higher than 12, not lower

**m.kalinin** 16:48
Actually, it reads block by time frames, right? that are computed with this 12 seconds and these frames should match slot timestamps.

**m.kalinin** 16:48
I mean, it doesn't count eth1 block numbers but their timestamps instead

**m.kalinin** 16:49
and if we have 2048 or 1024 blocks between in the time frames it doesn't matter much except for the follow distance that is off in this case but we're ok with that

**protolambda** 16:51
The `14` might just be some default. It uses reflection to quietly overwrite the constants based on the config file

**potuz** 16:52
there's another in line 45, but that's irrelevant if they are overwritten

**m.kalinin** 16:52
yep, digging into this

**potuz** 16:54
ok, so I don't think I can provide more info about the catalyst problem I am facing so perhaps the best is if I wipe out the dbases and resync prysm

**potuz** 16:54
will try to reboot so that I can block that peer that is bugging my logs

**m.kalinin** 16:55
sure, go ahead!

**m.kalinin** 17:08
checked in debug mode, it's set to `12` by reflection mechanism

**m.kalinin** 17:59
I am looking at my local teku instance which has `0xa9dfb3183215750d5d04481e1dbb388f4d0fe4133410e74d44991a9acc75f358` as the default vote meaning that this is the most relevant vote by timestamp. While it votes for `0x334bbb2ccd45f1bd29cd2aa9f0a07eef37cffc152acb2a3b86ee2228aacb8935` because it already has more votes 🤔 . But at slot `8196` that was not the case, more votes was for the first block

**potuz** 18:00
exactly, this was my comment: you started this
https://discord.com/channels/595666850260713488/826479341784662056/842426532383162409

**m.kalinin** 18:17
It's not an issue with timeframes on Teku side as `0xa9dfb3...` block is at the upper boundary of this voting period and Teku has it among votes to consider

**potuz** 18:22
Yes so the real question is why your node decided to vote for `0x334bbb2...` in the first place and since the very few votes when there wasn't a majority still, show Teku paired with the three Eth1 clients, I believe this one is on Teku

**m.kalinin** 18:24
I believe so. Because Proto's teku+besu and teku+nethermind both voted for this block while votes for this block was less than for the correct one when teku+nethermind was proposing

**protolambda** 18:48
Explorer may be down for a bit, doing some maintenance

**tersec** 18:50
some brief downtime on the nimbus nodes soon, doing maintenance. Goal is to address the failure to propose when the same node gets two or more proposals in a row.

**potuz** 19:09
Just to add confirmation that the deposits are indeed seen as valid by the node: resyncing prysm I found the log messages
```
[2021-05-13 16:08:46] DEBUG powchain: Deposit registered from deposit contract eth1Block=3213 merkleTreeIndex=266 publicKey=0xa63b46430fbb5fec68a2c1d95963a335c41fb8ed782924b7c54a38312c29423c1c42e23ff32d8b165e09fd81c9ad0c7b
```

**potuz** 20:43
<@!363800010518822915> prysm-k8s are still voting on the genesis hash, I think they should only do that if they got the `--contract-deployment-block 0` missing. Notice that if you had been running without this flag you need to wipe both ETH1 and ETH2 dbases an run again since you will have the entire deposit trie wrong

**potuz** 20:44
This applies to <@!203220829473996800>  as well, who may have been running catalyst before he added the flag cause your `prysm geth`  nodes are voting for the genesis hash as well. Not the Besu ones, but i do not know if this is because of Besu or prysm

**potuz** 20:56
One more, validator exits are processed correctly

**dkdkdkdkdkdk** 21:05
have you tried slashing?

**potuz** 21:08
I haven't yet, but I have already set the keys for it. I want to see one thing at a time 🙂 We probably want to check deposits and understand if there's a bug about eth1 data tracking that is relevant for the merge. After all, majority is still an important part. I also managed to get my validator to submit a bad block, so I can test that as soon as we get validators onboarded

**terence0083** 21:51
I did apply the flag but didnt wipe the databases. Must be it then, I will fix this in 30 mins

**protolambda** 22:07
I already applied the flag, and resynced prysm nodes multiple times since. If you still see votes for bad data from the prysm nodes, then there is a different bug

**potuz** 22:36
We'll find out now since the prysm k8s were consistently voting for the genesis hash. Mine is voting for the right hash, even after resyncing.

**potuz** 22:38
Oh crap, prysm is still voting on the genesis hash 😦 https://nocturne.rayonism.io/block/10371

**potuz** 22:39
Why isn't mine voting for it?

**potuz** 22:44
And we are divided again into three hashes:
```
$ python ~/votes.py 
Voting summary for slot: 10396
Voting period starts:10240  ends:12288
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 36   (genesis)
0xf7825c6a12b9f59184630ae79b7bd5d58c5a65e2cfbfb7349a14a3661212016b : 24    (eth2 block: 8192, eth1 block: 6332)
0xe128aa0184a6027bab05a2aef8f28b07a9431f5d73a63a3915dd334cb18defe9 : 57     (eth2 block: 7674, eth1 block: 5916)
```

**potuz** 22:47
and again is Teku voting first for the previous hash: https://nocturne.rayonism.io/block/10248

**potuz** 22:47
That's the first block that included it, when there were already a few blocks voting for the right hash

**protolambda** 22:48
<@!755590043632140352> thanks for the relentless debugging of this issue, I hope we find it, but also remember that it's a prototype, and an issue that we might never see in prysm outside of rayonism.

**potuz** 22:50
Understood, but there are a few issues here: I'm kind of convinced there's a bug in Teku's choosing of the eth1 data. Will try to read Java here tonight (although I had sworn never ever to read Java a few years back 🙂 ), and then there's the mistery why prysm is still voting for the genesis hash which is surprising: it took me a few days to find about the deployment block issue on my own local testnet and that immediately solved it.

**protolambda** 23:00
Great, I appreciate that, let me know how I can help debugging, and we can open a group with Terence/Mikhail to focus on this. At the same time, it's time to focus on the next things soon, and I am sure your debugging help is more valuable for the next client updates (Altair, Merge transition, sharding)

**potuz** 23:15
Just realized that I leaked my name and the fact that I'm an alcoholic and named my laptop "rye"  in this Discord 😄

**protolambda** 23:22
That `rye kernel` looked odd indeed, haaa

**potuz** 23:24
So if I understand correctly Teku's actually caching logs for the last 20 hours, it's a huge over calculation

**ajsutton** 23:26
We only start retrieving logs once they reach the follow distance, so from follow distance back to start of voting period would be about 20 hours I think.

**protolambda** 23:27
`2048*2*14 seconds = ~16 hours`

**potuz** 23:27
In the very worst of possible scenarios is 16 hours

**potuz** 23:27
which is 2 follow distances

**potuz** 23:27
and should be less than the computation being made there:
```
$ echo 12 + 64*32*12 + 12*2048 + 32*12 + 2048*12 | bc
74124
```

**potuz** 23:28
That' s the number of seconds that's being returned from `calculateEth1DataCacheDurationPriorToCurrentTime`

**potuz** 23:28
which is about 20.6 hours

**potuz** 23:29
I mean it shouldn't make any difference

**potuz** 23:29
but it's counting the worst on top of the worst 🙂

**ajsutton** 23:29
hmm, I haven't looked at that code for quite a while so not sure how all the logic fits together.

**potuz** 23:30
I think you are counting there 2*follow distance plus a voting period

**potuz** 23:30
essentially

**potuz** 23:32
but the size of that cache seems to be irrelevant to the issue at hand, my own node is voting incorrectly and it seems that I can run it with a lot of pretty detailed logs, so I may find it even without knowing the code.

**ajsutton** 23:37
I'm going to log a ticket for later I think.  That part of the spec is just not going to fit into my head again this morning. 🙂


### 2021-05-14

**potuz** 01:28
navigating the blocks is quite difficult, it's all messed up, perhaps we should check the eth1 data vote before accepting blocks, there are consecutive blocks voting for the same eth1 hash, but with a different deposit count and deposit root.

**potuz** 01:28
Like https://nocturne.rayonism.io/block/6140 and it's previous block

**potuz** 02:29
I've been reading the choice of eth1 data vote in Teku and I think that particular section is fine, it's just adds a little slack to the votes that you cache just to deal with some edge cases. If I understood correctly you keep a list of valid votes and then when requesting an eth1 data to vote you grab the current state, list all the current eth1 data and find the valid one with most votes. If that's empty you choose the last valid one. I wonder if the eth1 block 4697 (included in 6144)  or the Eth1 block 6332 (included in 8192) were considered valid or not. Because those are exactly at the boundary of your check in https://github.com/txrx-research/teku/blob/8b2d8fa7e6021de2fa360e391304d7b4258c9510/validator/coordinator/src/main/java/tech/pegasys/teku/validator/coordinator/Eth1DataCache.java#L95
 In these two periods the previous votes to Teku proposed blocks were either invalid (the genesis block is outside the lower bound set there) or exactly in the upper boundary

**potuz** 02:29
Ah crap, already in bed and I can't remove embeds with the cell...

**ajsutton** 02:36
The two `true` values in that call to `subMap` indicates both ends are inclusive.

**potuz** 02:38
Ah thanks, then it's a mistery from reading that file why those blocks weren't voted instead of voting on previous ones. I'll read in more detail over the weekend (Fridays I'm stuck teaching online)

**potuz** 02:40
There still may be an issue with timings cause as opposed to mainnet where the eth 1 block is available before the eth2 block, now the eth 1 block is only synced after it's been processed by the beacon chain

**ajsutton** 02:42
We'd be using the timestamp from the eth1 block for everything so when it appears in the client doesn't matter.  But we calculate the follow distance off what the eth1 node reports as its current head block which is obviously an area that's changed a lot with the merge.  Don't know if it could have affected this or not, but it does sound like somehow the deposit just wasn't in the cache yet.

**potuz** 02:45
Oh, but the deposits were already there way before. The deposit count of all these hashes are the same (except genesis of course). I think follow distance also doesn't play any role here since the deposits where very sporadic and where included way before.

**potuz** 02:46
I've been following the debug messages of update follow head

**potuz** 02:46
And it's fine

**potuz** 02:46
So I think the follow distance is working as it should be on my Teku node at least

**potuz** 02:46
But it's not voting right anyway

**ajsutton** 02:47
Sorry I meant to say the block may not be in the cache. It seems like it's that or the end of the voting period wasn't calculated correctly somehow.  But there was too much to catch up on overnight so I haven't actually read all the detail of what's going on.

**riva_07** 07:29
join Nocturne as a validator, should i make 20200 keys?

**riva_07** 07:30
i mean.. eth2-val-tools keystores \
  --out-loc "$TESTNET_NAME/private/$VALIDATOR_NODE_NAME" \
  --prysm-pass="foobar" \
  --source-min=0 \
  --source-max=20200 \
  --source-mnemonic="lumber kind orange gold firm achieve tree robust peasant april very word ordinary before treat way ivory jazz cereal debate juice evil flame sadness"

**riva_07** 07:31
should i set source-max 20200?

**m.kalinin** 08:02
`8192` was considered as valid and default vote as I wrote previously. That was the case for a `300` slots after the beginning of the period. What I will try today is to look at eth1 votes at the beginning of the voting period. But it doesn't seem trivial to reproduce for debug purposes.

**m.kalinin** 08:08
If you haven't received a mnemonic from Proto from the beginning the only way for you seems to be to get test ETH and go through deposit procedure to get onboarded. Unfortunately, there is an issue with eth1 data voting and deposited validators are stuck now and not enabled on the beacon chain. We're working on resolving this issue now.

**riva_07** 08:20
ok i see thanks

**m.kalinin** 08:46
I see that we get forked blocks produced at slots 13340, 13360, 13375, 13410. Apparently, they are produced by the same Teku node run by Besu team. Curious what is happening there, probably this node is struggling to follow the head of the chain. cc <@!524738020033691659>

**lukaszrozmej** 09:02
do we have office-hours today?

**m.kalinin** 09:03
we have if <@!203220829473996800> will appear and open the stage 🙂

**m.kalinin** 09:04
Even though Teku votes are weird they are legal and doesn't prevent us from reaching majority of votes. Is this correct?

**lukaszrozmej** 09:09
Ok I guess not, no worries

**lukaszrozmej** 09:10
update from Nethermind: we have 2 bug reports we will look into soon(ish)

**m.kalinin** 09:11
Do you want to share details?

**lukaszrozmej** 09:11
One is yours about StateRoot mismatch after importing a block, other from <@!203220829473996800>  about incorrect behaviour of eth_syncing

**m.kalinin** 09:12
I see, thanks!

**protolambda** 10:04
Oh hey, no wasn't planning to do office hour. We have this chat for debugging, and we just went through the project yesterday on the Merge call

**potuz** 10:05
Right, if prysm wasn't voting on the genesis hash we may get there

**m.kalinin** 10:18
Here we are:
```
2021-05-14 04:57:48 GMT+0000 -- block with the vote produced https://nocturne.rayonism.io/block/12289

2021-05-14 06:34:11.254+00:00 | pool-18-thread-104 | DEBUG | DepositFetcher | Requesting deposits between 7959 and 7959. Batch size: 10000 -- Correct block fetched by Teku
```

**m.kalinin** 10:21
So, If I am not mistaken the right Eth1 block has been fetched ~1.5hours later than this vote has been made. Which is roughly the difference between timestamps of the right Eth1 block and the block Teku has been voting for

**m.kalinin** 10:21
Investigating deeper into block fetcher

**potuz** 10:28
I see that by  block 10255 (only 15 into the period) Teku's vote `0xe128aa0184` it was already tied with the block included in 8192. at three votes each. The first vote for it was in 10248 only 8 into the period after that the default vote would have been this.
Oh now I see what you mean, you mean that you checked 300 slots later that Teku's `defaultVote` as computed here
https://github.com/txrx-research/teku/blob/master/validator/coordinator/src/main/java/tech/pegasys/teku/validator/coordinator/Eth1DataCache.java#L81
was still showing the block included in 8192? not only showing that it was valid but also that it was the last entry in the list right? Bizarre.

**m.kalinin** 10:29
right, but it wasn't picked due to majority voted for the other block

**potuz** 10:30
`Requesting deposits between 7959 and 7959. Batch size: 10000` how is that size correct for those limits?

**potuz** 10:30
O 10000 deposits per batch

**potuz** 10:34
I don't understand, in that block 12289 the eth1 data vote was for the block `0xdc80b18b64e0` which is number `7558`, not in that range

**potuz** 10:35
The timestamp for that block is `Thu May 13 08:30:48 PM`

**m.kalinin** 10:35
This is a number of Eth1 block

**potuz** 10:36
oh the range 7959 refers to eth2 blocks?

**m.kalinin** 10:36
10k is the cap on a block range that is gonna be requested

**m.kalinin** 10:37
oh, wait. It's Eth1 number, not Eth2. I misread

**potuz** 10:37
yeah, so The vote in the block you linked

**potuz** 10:37
was for eth1 block 7558

**potuz** 10:38
which came at 8:30 PM fo the previous day

**potuz** 10:38
And wasn't requested in the range you mention I guess

**potuz** 10:39
The timing is also correct roughly as it is about 8:30 hs between the block and the vote

**potuz** 10:39
I think the Eth1FollowHead in Teku is correct

**m.kalinin** 10:40
Correct vote is for `7959`, right?

**m.kalinin** 10:41
which is right here, https://nocturne.rayonism.io/block/12291

**potuz** 10:47
Oh I just woke up for the beginning of the period!  the vote at the beginning of the period in slot 12280 is for the eth1 block `7959` which was included in block https://nocturne.rayonism.io/block/10239  this is the right vote being the last one in the period (since the boundary one 10240 was missed)

**potuz** 10:48
what does that block 12291 have to do here? (that one I produced)

**m.kalinin** 10:48
It is voted for the right Eth1 block

**potuz** 10:48
ah yeah, my prysm+Catalyst is always voting correctly

**m.kalinin** 10:48
while the previous vote by Teku again was for the odd Eth1 block which is ~1.5hours behind the right one

**potuz** 10:48
it is Terence's and proto's that are not voting right, I don't know why

**m.kalinin** 10:49
And this is because Teku fetches blocks with a 1.5hours delay for some reason. If I am not mistaken in my investigation

**potuz** 10:51
```
$ python ~/votes.py 
Voting summary for slot: 14011
Voting period starts:12288  ends:14336
0x1ea2f2ce8b7d280ef3812e6ecd216d7f9cd8b0b1235d610304fc4a3b2182ab89 : 236
0xdc80b18b64e0bb6116b03e09fc70211c2f2db2d11ca4dff10e7a4320aa5da53f : 662
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 433
```
So if we join the last two hashes we will be fine. It is a bit dissappointing that the right vote is the least voted hash. So either we make prysm vote for the wrong but valid hash to get majority or we need to fix both bugs, but fixing only Teku's won't work it seems

**m.kalinin** 10:52
yeah, we need others voting correctly as well

**m.kalinin** 10:54
I would encourage everybody to check their eth1 data votes and request for help if they see any issues and can't deal with it. First two hashes are considered correct

**potuz** 11:02
Ok I think I just understood your comment then: the proposer of `12289` should have voted for `7959`, it had it as a valid vote cause it had appeared before in the period. But it didn't vote for it cause it hadn't included the deposits for the block still, and it didn't happen for another 1:30hs. This sounds very promissing, cause then the bug is not in the voting logic

**m.kalinin** 11:04
Yes, looking into it more deep to understand if I am right or wrong. From logs I see Teku fetches Eth1 blocks with respect to a follow distance, i.e. `2048` block behind the head

**m.kalinin** 11:05
Ha! and here we have skipped slots in game

**potuz** 11:06
yeah, the asynchronicity could come from that

**potuz** 11:06
but the followdistance refers to eth2 blocks

**potuz** 11:06
and it is updating correctly

**potuz** 11:06
it must be only in the transation to eth1 blocks that the error lies

**m.kalinin** 11:08
Teku fetches and caches Eth1 blocks by subtracting `2048` from the head. Then eth1 data voting logic starts working which is based on Eth1 timestamps rather than numbers. So, the logic works correctly while the fetcher doesn't account for skipped slots and comes with older blocks than the voting supposed to see

**potuz** 11:11
oh so the translation is directly wrong using the same number for eth2 blocks than eth1? I thought that it was subtracting 2048 from the head. Then taking the eth1 block with the timestamp from that eth2 block

**m.kalinin** 11:12
It checks Eth1 head each `SECONDS_PER_ETH1_BLOCK`, then subtracts `ETH1_FOLLOW_DISTANCE` from it and feeds subtracted number to the fetcher

**potuz** 11:13
ah yeah that's bad

**m.kalinin** 11:14
Then fetcher does its job and adds new block(s) to the cache. So, no time is in account so far. And then eth1 data votes logic uses timestamps of cached blocks

**potuz** 11:14
I see that `fetchDepositsInRange` takes block numbers as arguments

**m.kalinin** 11:15
https://github.com/ConsenSys/teku/blob/master/pow/src/main/java/tech/pegasys/teku/pow/Eth1HeadTracker.java#L81

**m.kalinin** 11:16
So, for Mainnet if time between block would be increased we would likely see the same problem

**potuz** 11:16
yeah I saw that last night and assumed it was correct cause it was giving the right eth2 block

**m.kalinin** 11:17
If real seconds per eth1 block would be greater than the config variable

**m.kalinin** 11:19
OTOH, this logic is written correct lywith respect to the safe distance from head in the PoW chain

**potuz** 11:19
I think the spec states it needs to be 2048 eth1 blocks

**potuz** 11:20
not eth2 blocks translated to timestamps

**potuz** 11:20
so perhaps this IS the right vote

**potuz** 11:20
what Teku is doing

**potuz** 11:20
ohh no, is timestamp based
```
Eth1 blocks must only be considered once they are at least SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE seconds old (i.e. eth1_timestamp + SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE <= current_unix_time). Due to this constraint, if GENESIS_DELAY < SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE, then the genesis_time can happen before the time/state is first known. Values should be configured to avoid this case.
```

**potuz** 11:21
But it says: `at least`

**m.kalinin** 11:21
Yes, it's timestamp based:
```
def is_candidate_block(block: Eth1Block, period_start: uint64) -> bool:
    return (
        block.timestamp + SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE <= period_start
        and block.timestamp + SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE * 2 >= period_start
    )```

**m.kalinin** 11:22
this is the filter for all blocks in `eth1_chain`

**potuz** 11:25
In any case a quick fix for Teku here is to just request the block at the given timestamp there in the `newHeadAtFollowDistance`

**potuz** 11:25
I'll test it in a few hours, now I'll suck in class cause I didn't prepare and I have only 30 minutes 🙂

**m.kalinin** 12:03
I would say there is no easy fix for the general case which would be production ready. I'll try to make a fix just to make it work properly and file an issue

**m.kalinin** 12:33
btw, if we get more than `ETH1_FOLLOW_DINSTANCE` skipped slots then the follow distance will be reduced to `0` if we count it in blocks

**m.kalinin** 12:47
Which makes it complicated. If there are forks at the beginning of the voting period and follow distance is zero then eth1 block cache might not be able to do re-orgs and do proper eth1 votes

**m.kalinin** 13:33
I have a fix, testing

**protolambda** 13:40
About Rayonism: I think we'll close the Nocturne devnet around Tue next week. We can do one more office hour on Monday, to discuss any final tests, but besides resolving the eth1-data voting bug, I think we're done. There will be an Eth2 specs release today for Altair that clients can focus on next week, Merge transition work continues in the <#692062809701482577> channel, and I think we'll make a post-rayonism channel (or rename this channel) for sharding and withdrawals work.

**potuz** 14:16
I'm requesting the block at follow distance seconds from head and taking the block number

**potuz** 14:16
Are you doing something different?

**m.kalinin** 15:00
I am requesting it at regular distance first, then go block by block towards head and adjust the distance by checking block timestamps.

**m.kalinin** 15:01
How do you do this?

**m.kalinin** 15:01
is there a way to query eth1 blocks by timestamp?

**potuz** 15:01
Ah then it's probably similar, I adapted a function in prysm to find the earliest block by timestamp

**potuz** 15:02
There is a neat implementation in prysm, that is giving me headaches cause I never ever wrote Java, give me a sec, feeding a baby, will send it soon

**potuz** 15:06
https://github.com/prysmaticlabs/prysm/blob/merge/beacon-chain/powchain/block_reader.go#L110

**potuz** 15:07
trying to adapt that implementation which is a bit more efficient than simply going up

**m.kalinin** 15:08
https://github.com/txrx-research/teku/commit/39587240bfe298e2e7397bad60b6467f7c9efd4a

**m.kalinin** 15:10
It adjusts the distance to reuse all the rest code that processed deposits. Not the best implementation but that should work

**m.kalinin** 15:10
I will update my teku nodes to check the beginning of the next voting period

**potuz** 15:11
yeah I think it's the same approach, the above linked function will do something similar but going by larger buffers to avoid going block by block

**potuz** 15:28
Testing my patch will be tough cause it's rather impossible that I'll be the first Teku node on the period

**potuz** 15:28
Will probably test on a local testnet

**potuz** 15:29
You should get <@!203220829473996800> to move his Teku nodes to use your patch cause otherwise the risk is that we lose another period

**potuz** 15:29
I'll run yours in nocturne to check that it can propose

**potuz** 15:30
so that we don't lose finality, but since we can't screw up eth1 data vote anymore, I'd suggest EF deploys all Teku nodes with the patch. Still won't be enough probably. We need to fix all random votes, or the genesis case of prysm that I don't know why it doesn't happen in my node

**protolambda** 15:31
Name a docker image and I'll roll out teku updates

**potuz** 15:31
oh testing on a local testnet is also not trivial cause I need to miss several blocks 🙂 will set it up now

**m.kalinin** 15:31
exactly

**potuz** 15:40
Ok, your patch is producing blocks fine in nocturne

**potuz** 15:40
https://nocturne.rayonism.io/block/15499

**m.kalinin** 15:41
I've pushed separate docker image with a fix `mkalinin/teku:rayonism-eth1-vote-fix`. Wanna try it out first.

**potuz** 15:41
I'm testing mine on a local testnet with tons of missed slots

**m.kalinin** 15:41
Great, thanks for that!

**protolambda** 15:41
<@!425572898787426305> want me to deploy that docker image?

**m.kalinin** 15:42
We have some time until the end of this voting period. Let's wait for <@!755590043632140352> testnet with missed slots

**potuz** 15:43
testing minimal, it's overwhelming the 6 seconds/slot

**m.kalinin** 15:46
Yeah, looks pretty similar. Going block by block makes sense because there is not possibility to request blocks by range from eth1 endpoint. But these are details of implementation and doesn't matter much in our case as we're not pretending to go production with this code 🙂

**potuz** 15:47
Ok, so prysm's algorithm here has produced the right vote in three periods that Teku was the first vote that I could catch

**potuz** 15:47
Wiping everything and will test your commit

**potuz** 15:48
should be fast, I already built it for nocturne

**potuz** 16:04
Ok I think I just had a period in which Teku had to propose first with a missed slot before and it voted correctly

**m.kalinin** 16:10
Thanks a lot! I think we may deploy this fix with new image `mkalinin/teku:rayonism-eth1-vote-fix` cc <@!203220829473996800> . We will check this in Nocturne and then I will update the main image

**potuz** 16:14
haven't found problems yet, but I haven't had many periods

**protolambda** 16:14
ok, time to deploy on all nocturne nodes? It's a testnet, what can go wrong?

**potuz** 16:15
<@!203220829473996800> out of curiosity could you post `https://nocturne.rayonism.io/block/15499` on the prysm nodes that are voting for genesis?

**protolambda** 16:16
Post the *eth2 block contents? Sure

**potuz** 16:16
oh

**potuz** 16:16
no sorry, badly copied  🙂

**potuz** 16:16
`curl -s 127.0.0.1:8080/metrics | grep beacondb_all_deposits`

**potuz** 16:16
This is what I meant

**potuz** 16:17
<@!203220829473996800>

**potuz** 16:17
For a validator like this one https://nocturne.rayonism.io/validator/3875

**protolambda** 16:19
All zero

**protolambda** 16:21
except for the explorer node surprisingly

**potuz** 16:21
yeah that's what I thought: I know you guys say you did it, but I bet my life that you are not wiping every dbase of every eth1 client directly connected before relaunching prysm (also with it's dbase wiped). You guys are not seeing any deposits

**potuz** 16:21
the explorer is probably not linked to the same eth1 node?

**protolambda** 16:21
explorer is linked to a geth node

**protolambda** 16:21
and all nodes have been resynced at least once

**potuz** 16:22
but from an empty eth1 dbase?

**protolambda** 16:22
I'll check if there are any CLI arg differences I forgot about

**protolambda** 16:22
yes

**potuz** 16:22
holy!, that's really weird, if you import all blocks from scratch and is looking for the contract deployment block since 0 then you should see deposit logs.

**potuz** 16:23
that's what's making you vote for genesis, that there are no deposits.

**potuz** 16:23
you are not peering your eth1 side either right?

**potuz** 16:23
or using the same eth1 to feed different eth2 clients right?

**protolambda** 16:24
Hmmm, one difference, beside archiving interval difference, is that I added the `0x424242...` contract argument to my prysm nodes later on, but only resynced the explorer (with eth1 node) since

**potuz** 16:25
the `0x4242...` is in the chain config file so it's not necessary, I am not passing it to mine and it's voting correctly

**protolambda** 16:25
Ok, looks like my prysm-nethermind node was also resynced with that arg recently, and that still reports 0 in metrics

**potuz** 16:36
Perhaps you didn't include https://github.com/prysmaticlabs/prysm/pull/8887 That's not so important, but you can add there a `fmt.Printf("Requesting blocks %d", start)`  and check if you are requesting from zero or from `118K` That cache is what was doing it wrong for me without the right deployment

**potuz** 16:37
going for a bike ride, I'm not sure if I'll make it to the beginning of the next period 🙂

**m.kalinin** 17:18
I've updated all of my nodes

**protolambda** 17:19
Updated my Teku nodes also

**protolambda** 17:20
Not sure about the Prysm changes, what would really fix it etc. I'll keep those running as-is for now

**m.kalinin** 18:03
~33 minutes to the beginning of the next voting period

**m.kalinin** 18:42
Teku votes correctly this time

**m.kalinin** 18:44
Proto's prysm+nethermind observes block hash correctly while there is no deposits, https://nocturne.rayonism.io/block/16415

**potuz** 19:06
```
$ python ~/votes.py 
Voting summary for slot: 16526
Voting period starts:16384  ends:18432
0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4 : 39
0xfe963c2068cbb60d12751d89123a62efaad15fb028036eb6622f3ab187af438c : 1
0xe300e51d52df5ab544afa97190c6f2222fb6f9ea0b1d1ea3a7b3ff5dec7b838d : 71
```
Looking like it'll get there

**m.kalinin** 19:25
There are also votes for correct block hash but with incorrect deposit data. So, it might not reach majority anyway

**potuz** 19:48
From Teku? I thought those were all from Prysm

**suburbandad_** 19:52
just now catching up on this thread, updated our besu:teku node with mkalinin/teku:rayonism-eth1-vote-fix

**m.kalinin** 20:18
Not from Teku but from other nodes. Is your table reflects block hashes taken from various eth1 nodes that nodes are voting for? Or is it grouped just by block hash?

**potuz** 20:19
I just sent this block forking eth1 on purpose https://nocturne.rayonism.io/block/16886 I think it was sucessful.

**potuz** 20:20
It was based on the block published in https://nocturne.rayonism.io/block/16881. Did you guys see any errors? I didn´t get any errors at all

**potuz** 20:21
<@!203220829473996800> you hold the most validators

**potuz** 20:21
The eth1 nodes continue working perfectly it seems

**potuz** 20:21
they just orphaned the block on the eth1 side but accepted the block fine in the eth2 side

**potuz** 20:22
I'll continue doing experiments like this with and without transactions for my next few blocks

**potuz** 20:22
hopefully this won't disturb eth1 data at all

**potuz** 20:26
No, just by hash, is a script I had for monitoring on mainnet. It just counts how many votes each block hash gets from the state, I'm only showing the top hashes. I could count by pairs (hash, depositdata) if you think it may be useful.

**m.kalinin** 20:27
I think it will represent eth1 votes more accurate as I've seen correct hash along with zero deposits

**potuz** 20:29
```
$ python ~/votes.py 
Voting summary for slot: 16943
Voting period starts:16384  ends:18432
(0xf936f4395596714b84f731c2aec62047547c77fecc786b71ce587c628f0e51a4, 0xd70a234731285c6804c2a4f56711ddb8c82c99740f207854891028af34e27e5e) : 141
(0xfe963c2068cbb60d12751d89123a62efaad15fb028036eb6622f3ab187af438c, 0xeec7d7f0cdbf7b3077a754b7deddc76385fecbc5866af00e7042336bd5bb5d22) : 1
(0xe300e51d52df5ab544afa97190c6f2222fb6f9ea0b1d1ea3a7b3ff5dec7b838d, 0xd70a234731285c6804c2a4f56711ddb8c82c99740f207854891028af34e27e5e) : 74
(0x7c0f6db0f11ed05a30b681ab695513c7ec6428c9278970a91fedb2eca8982a93, 0x3db25bfbceb9500bd976abeb43e306446069793815c87ff20d5ddf9c02e75350) : 1
(0xe300e51d52df5ab544afa97190c6f2222fb6f9ea0b1d1ea3a7b3ff5dec7b838d, 0x83bca220c58a6b90d9c73ef04adc5fae35cb0fccde56bb6820232e5bb86d917b) : 198
```

**potuz** 20:29
These are by pairs

**potuz** 20:29
still only three essentially

**potuz** 20:29
the first is the hash and the other is the deposit_root

**potuz** 20:29
Everything else has 1 vote

**m.kalinin** 20:30
So the one that is correct has the majority

**m.kalinin** 20:30
oh, it hasn't

**m.kalinin** 20:30
217 vs 198

**potuz** 20:31
I think it's the right one

**potuz** 20:31
0x83bca has 270 deposits

**m.kalinin** 20:31
this block must be invalid from beacon chain standpoint and must not be executed at all as parent hash check must not pass

**potuz** 20:31
it was accepted you can follow the link and the chain

**potuz** 20:32
at least it was accepted by my prysm node

**potuz** 20:32
and the explorer

**m.kalinin** 20:32
any of my nodes haven't seen this block

**m.kalinin** 20:32
this slot is empty from their perspective

**potuz** 20:32
let me check my teku node

**m.kalinin** 20:33
you can check next eth2 block: https://nocturne.rayonism.io/block/16887

**m.kalinin** 20:33
it orphans that invalid block you've submitted

**potuz** 20:34
it orphans the eth1 block

**potuz** 20:35
sure, it gets orphaned but its not considered invalid

**m.kalinin** 20:36
it must be, otherwise it would be disseminated across the network. Also, fork monitor doesn't see this block

**potuz** 20:37
Oh interesting, I saw it in the explorer

**potuz** 20:38
but it's not synced by my own node

**potuz** 20:38
So the explorer is reporting even invalid blocks

**potuz** 20:40
I'll keep sending blocks like this to see if I can break my own catalyst since at some point it will send the transactions and needs to reorg

**m.kalinin** 20:41
it probably depends on the node it reads those blocks from

**potuz** 20:41
So there's still a lot of nodes voting for the right eth1 hash but the wrong number of deposits. Are these all Nethermind?

**protolambda** 20:42
fyi, running a geth node for the explorer. Is there a bug?

**m.kalinin** 20:42
Interesting fact is that some prysm nodes vote for random block hashes, others vote for genesis and third part votes correctly

**m.kalinin** 20:43
it must be a bug on eth2 side rather than eth1

**protolambda** 20:43
And are you running prysm? Getting a prysm node to accept blocks can be very tricky, it doesn't detect the eth1 connection properly on resync sometimes

**potuz** 20:43
https://nocturne.rayonism.io/block/17003

**potuz** 20:43
It even shows the transactions

**potuz** 20:44
the attestations also appear as being included there, and on each individual validator

**potuz** 20:45
you can check that their attestation was included with inclusion distance 1

**potuz** 20:45
so it must be a bug either on prysm syncing that block or on the explorer? <@!363800010518822915>

**m.kalinin** 20:45
My nodes don't see this block either

**potuz** 20:46
yeah, all by blocks will have a fork on eth1 from now on (all my prysm blocks)

**protolambda** 20:46
I missed why the block is invalid or which client orphans it. What's the exact problem?

**potuz** 20:46
no problem, I am sending blocks with a fork on eth1

**m.kalinin** 20:46
interesting if these transactions will be included in the block after. they must be

**potuz** 20:47
as we were planning, some form of "evil beacon"  to test clients don't accept this

**potuz** 20:47
and it seems to be fine, but the explorer has this block

**protolambda** 20:47
Ah I see, parent hash is invalid?

**m.kalinin** 20:48
there is a rule in the spec that mandates execution block tree consistency with respect to parent hashes. <@!755590043632140352> doing great job on producing block that are invalid with respect to this rule

**potuz** 20:48
no, the parent is valid, but it's old, its a deliberate fork

**protolambda** 20:48
The problem is that the eth2 node doesn't validate it, the eth1 node is supposed to. But some eth1 clients (geth likely in particular, due to the direct DB reads/writes) might not check it

**potuz** 20:49
That's an interesting point, and perhaps if we were peered on eth1 they would be, but since the eth2 nodes are not syncing these blocks, the transactions don't reach the mempools of the eth1 nodes

**protolambda** 20:49
Or it's valid, but a fork, good idea

**m.kalinin** 20:49
There is validation on beacon chain as well

**potuz** 20:49
so they are not included

**potuz** 20:50
yeah it was much simpler than I thought, I think I can trick my beacon into doing worse things, and my wife took the kids tonight so I can play

**m.kalinin** 20:50
they should be put back once reorg happens (it will happen when a couple of blocks from canonical chain will be imported after this block)

**potuz** 20:51
But I don't get this, how will your eth1 node ever see these transactions

**potuz** 20:51
to even pack them

**m.kalinin** 20:52
not mine, but yours

**protolambda** 20:52
Didn't we see that on steklo before? A transaction that's embedded in a block, and re-embedded on a reorg in a different tree?

**m.kalinin** 20:52
the same node that you used to submit this block, it should refine and produce the next block with these transactions included

**potuz** 20:52
ah sure, but my node will submit all blocks like this now

**m.kalinin** 20:52
ah, I see

**potuz** 20:53
we'll check then anyway, they may be invalid but you're right, my node should resend them

**potuz** 20:57
Still why does the explorer show my block? <@!514429265001971732> does it show every block it sees without validation?

**potuz** 21:02
Ok, I suppose it's really a bug in the explorer that doesn't do validation (if it's on prysm it would be worse). But if you look at any attestation in that block 17003 for example validator 8004, The explorer shows it's attestation included in slot 17003
https://nocturne.rayonism.io/validator/8004#attestations
But in fact the inclusion distance was 2, having again being included in a valid block: 17004:
https://nocturne.rayonism.io/block/17004#attestations

**protolambda** 21:02
maybe it's valid in the view of Prysm/Geth (that backs the explorer), but invalid in the view of other clients, and so it indexes the block, but orphans it? (the block isn't properly marked as orphaned, but the next beacon block doesn't have it as beacon-parent root)

**potuz** 21:03
I can't really know cause I disabled completely the check for the validity of the block in order to send it. I could try to bypass this, but just logging if it would be valid.. let me check. But you can check that as well,  with `curl -s http://127.0.0.1:3500/eth/v1alpha1/beacon/blocks?slot=16886` on a prysm node

**potuz** 21:03
and check if you have it

**potuz** 21:04
I am not sending it to myself, only broadcasting it out, so it never comes back

**protolambda** 21:05
https://github.com/prysmaticlabs/prysm/blob/9ce6e340368f1ed0e088b0696c3ade1a3448c1b1/beacon-chain/core/state/transition_no_verify_sig.go#L315
Prysm doesn't implement the same execution payload processing as in the spec. It just updates the state after it's inserted into the eth1 node. And the eth1 node will index things fine, if they are valid, regardless of their reorg

**protolambda** 21:06
Time for Prysm to run the new execution payload tests 😅

**terence0083** 21:15
Yep. That's right. There's a few bugs there. I'll fix them after I finish my current Altair work

**potuz** 21:16
Ok, so I'll send the block to myself and then I should sync it and then reorg

**potuz** 21:16
currently it doesn't even reorg the catalyst cause it doesn't sync it's own block

**potuz** 21:19
oh yeah, it syncs it without problem. block slot=17192

**potuz** 21:19
that one had deposits

**potuz** 21:21
and you were right <@!425572898787426305>, catalyst still tries to send the previous transactions

**potuz** 21:22
now it'll be stuck sending them forever

**potuz** 21:53
yeah, we won't make it... need to figure out why you guys are not seeing deposits and I am, with the same client. 
```
Voting summary for slot: 17354
Voting period starts:16384  ends:18432
(f936f4395...,d70a23473...) : 238
(e300e51d5...,d70a23473...) : 125
(e300e51d5...,83bca220c...) : 360
```


### 2021-05-15

**chrishobcroft** 10:28
Great work... keep it ephemeral... no baggage to slow things down... they're going to write books about what you guys are doing! You are all massive credits to the ecosystem!

**potuz** 11:46
There are more than one or two bugs in deposit processing and eth1 data voting. This period is all over the place. Here are the main combinations that are being seen
```
Voting summary for slot: 21259
Voting period starts:20480  ends:22528
(ae13f0c11...,83bca220c...) : 286
(f936f4395...,d70a23473...) : 233
(89f222f09...,d70a23473...) : 82
(89f222f09...,0d07b654d...) : 4
```
And a bunch of 1 votes. The pair with only 4 votes is the right one! is the one voting for the eth2 block `18432` and eth1 block `14687`. Now this vote is only my own prysm node! those four votes are in blocks  21020, 20769, 20719, and 20552. The deposit count for that root is 310. So this is including my last round of 40 deposits that were included in https://nocturne.rayonism.io/block/17441. That block happened with timestamp `1621030092`, the beginning of the period is `1621066560`, so that's more than `2048*12` seconds difference and those deposits should have been counted. I believe therefore that I have the only node that is voting correctly in nocturne.

**potuz** 11:46
The second lowest number there is `82` votes. That's the right eth1 hash but the wrong deposit count, these are nodes that are following correctly eth1 head by timestamp, but are not processing deposits at all. I've traced them to be Lighthouse team in it's majority. I am not sure if the bug is in their eth1 nodes not giving them logs or in lighthouse not being able to process deposits. The one with `233` votes is every prysm node except mine! still voting for the genesis hash with no deposits. I do not know why this happens. The only changes I myself made to my node is the PR https://github.com/prysmaticlabs/prysm/pull/8887 that should only change slightly the behaviour in an init sync. The ones with `286` votes is Teku and Lighthouse, which is voting for the eth1 block `12997` included in https://nocturne.rayonism.io/block/16384, this is the beginning of the previous period! so they are off by an entire period of voting <@!425572898787426305> your nodes are also voting for this (as is my own Teku node running your patch).

**potuz** 11:46
So in short, you guys need to get your !$#$!@% together 😛  I'm the only one with the right votes seeing all deposits.


### 2021-05-16

**schone_wizard** 01:15
<@!755590043632140352> should i run your script on my lighthouse/prysm nodes to see how bad i'm doing? or is it a fact that anybody that doesn't have your PRs included is in dire straits when it comes to eth1 voting?

**potuz** 01:16
There is no PR of mine, and I don't understand why my prysm node is voting correctly and Terence's and proto are not

**potuz** 01:18
I haven't checked your votes though, can you check with your last votes how your prysm node is voting to eth 1

**schone_wizard** 01:18
sure if you can tell me where your script is, i can check it!

**schone_wizard** 01:18
or how to do it myself easily

**potuz** 01:18
There is no script

**potuz** 01:19
Give me a sec

**potuz** 01:20
your prysm node is also voting for the genesis hash and zero deposits

**potuz** 01:20
can you tell me which commit are you running?

**schone_wizard** 01:20
yes, one sec

**schone_wizard** 01:20
``1c56e60f103f03ab2ea3cca42552232cbd9cd72a``

**potuz** 01:22
ok, this is right before my PR and Terences fixing sync. Could you run the latest merge `bae4a3c2f6e...`, wipe out completely the eth1 database and the beconchain database

**potuz** 01:22
and resync that prysm to this commit?

**schone_wizard** 01:22
sure thing, give me a couple mins to run that

**potuz** 01:23
I'm already in bed, so we'll be able to check tomorrow only. You can report here, if after resync, you want to look in the explorer, on your proposed blocks, what is the " deposit count"  of the eth1 data vote

**schone_wizard** 01:23
so i'll need to wait first for a block to be proposed by me and then check the deposit count?

**schone_wizard** 01:24
i have two further committs on the ``merge`` branch, do you want my to compile with those, or force it to ``bae4a3c`` ?

**potuz** 01:27
Just a sec

**schone_wizard** 01:28
also i'm not sure i'm 100% on what you mean by wiping eth1 database? beaconchain i get... i'll delete and resync.  what do you mean by eth1 database?

**potuz** 01:29
Ah it's fine, latest merge will work

**potuz** 01:30
You need to delete the chaindata directory of the Catalyst node

**potuz** 01:30
Init it again

**potuz** 01:30
And then restart catalyst and then prysm

**schone_wizard** 01:31
okay

**schone_wizard** 01:31
im doing that right now

**potuz** 01:31
Perfect thanks! I'll wake up in a few hours to feed the baby and read here :)

**schone_wizard** 01:32
sounds good, sleep well! thanks for the guidance

**schone_wizard** 01:32
my prysm is syncing as we speak

**schone_wizard** 01:34
as is catalyst

**schone_wizard** 04:27
hmmmm.... no dice

**schone_wizard** 04:27
[attachment: unknown.png]

**schone_wizard** 04:28
this is one of my latest Prysm proposed blocks

**schone_wizard** 04:35
and i just re-checked my prysm build commit

**schone_wizard** 04:36
``validator version Prysm/v1.3.9/9ce6e340368f1ed0e088b0696c3ade1a3448c1b1. Built at: 2021-05-16 01:28:21+00:00``

**schone_wizard** 04:36
``beacon-chain version Prysm/v1.3.9/9ce6e340368f1ed0e088b0696c3ade1a3448c1b1. Built at: 2021-05-16 01:29:23+00:00``

**potuz** 07:03
Oh forgot to check this: you are passing  `--contract-deployment-block 0` right? If so, I'm really troubled why I can't reproduce this

**potuz** 07:03
Thanks for rebuilding though

**m.kalinin** 07:48
Looking into this

**m.kalinin** 08:10
<@!755590043632140352> could you please send me a block where your last 40 deposits were made?

**m.kalinin** 08:12
From logs I can see that correct block has been fetched long time before the beginning of the period

**m.kalinin** 08:33
I saw the number in post above, nevermind

**m.kalinin** 09:49
Not that long though, it's been fetched in `Slot: 20447`, 37 slots before the beginning of the period. Which is ok. I will dig deeper in it

**potuz** 11:54
This period is going back to normal with the top pair being `323fec483...,0d07b654d...`, the deposit root is the right one and my Teku node recognizes the right number of deposits. So I guess what's broken now is the logic of when to process deposits.

**schone_wizard** 15:30
no i do not

**schone_wizard** 15:30
should i wipe the beacon chain db and start it with that flag?

**potuz** 16:10
Oh yeah, without that flag you will not see any deposits. Please wipe both dbases, init the catalyst one first

**potuz** 16:10
And then the eth 2 client

**schone_wizard** 16:58
okay no problem, but then the question is

**schone_wizard** 16:58
when i load geth/catalyst, lighthouse starts complaining its out of sync and just stops and previously loading prysm and having it sync from scratch is what caused geth to sync up as well

**schone_wizard** 16:59
do you want me to do it differently this time? if so how do I cause catalyst to sync up without a beacon node that wants to sync from scratch? ie how do i do catalyst first, and then eth2

**protolambda** 17:01
It sounds like you missed the chain initialization step before running geth. Without it, geth will start on the default net (mainnet), and I've seen all sorts of error logs from the eth2 clients about syncing.

**schone_wizard** 17:02
no... i did initilize

**schone_wizard** 17:04
perhaps i'm not explaining myself well, but anyways i got both catalyst and prysm wiped, resynced from scratch

**schone_wizard** 17:04
and utilizing that flag

**schone_wizard** 17:04
and now we wait for my next prysm proposal i guess...

**potuz** 17:20
Wait, lighthouse has nothing to do with this, perhaps you are running the same eth1 node with both clients? If that's the case then debugging this issue will be much more difficult!

**schone_wizard** 17:34
i am running the same eth1 client for both nodes, yes

**schone_wizard** 18:11
well looks like we have success

**schone_wizard** 18:12
my Prysm node now shows 310 deposits

**schone_wizard** 18:12
https://nocturne.rayonism.io/block/30574

**potuz** 18:24
That's great <@203220829473996800> <@363800010518822915> it seems you aren't running the commit that includes PR 8887! Could you try rebuilding and launching with that? Let's see if the start grabbing deposits from slot zero was the issue

**potuz** 18:25
With a wiped eth1 chain, it'd be great to close nocturne with a majority vote

**efault__** 21:24
Edited: I needed to RTFM @ rayonism.io


### 2021-05-17

**garyrong** 09:33
Hey guys, I want to test the les/catalyst integration and want to sync up a new beacon node. But looks like the beacon node(`lighthouse`) always read some state from somewhere(I have already deleted the `--datadir` directory) and push the `10087` block to my eth1 node, it should be block `1`.

**garyrong** 09:33
Any tips where I can delete the historical database?

**m.kalinin** 10:07
are you running lighthouse with tips from http://github.com/protolambda/mergenet-tutorial?

**m.kalinin** 10:07
what is the exact command you use?

**garyrong** 10:13
```
lighthouse --datadir ./rayonism_light_beacon --testnet-deposit-contract-deploy-block 0 --testnet-genesis-state ./genesis.ssz --testnet-yaml-config ./eth2_config.yaml --debug-level=info beacon_node --enr-tcp-port=10000 --enr-udp-port=10000 --port=10000 --discovery-port=10000 --eth1 --eth1-endpoints "http://localhost:7777" --http --http-address 0.0.0.0 --http-port 14000 --metrics --metrics-address 0.0.0.0 --metrics-port "18000" --listen-address 0.0.0.0 --boot-nodes enr:-KG4QAot7X6xLDriqiOpDx9SsoGyDa_IOEaMyibfGxSnSwGNSRU49YJDkluFuw-bqO3EpYiLCBJkfp5JTEcoh6XA6UQDhGV0aDKQ6PqIZwAABwL__________4JpZIJ2NIJpcIQS3eH5iXNlY3AyNTZrMaEDzOz7QvfIbJC2iYzO1E0H_EkoA7Rr3cXK88CHRFl2bTODdGNwgiMog3VkcIIjKA
```

**garyrong** 10:13
I have one beacon node, it's running well.

**garyrong** 10:14
And actually I successfully setup another beacon node a few days ago. And it synced around 10k blocks. And I closed it.

**garyrong** 10:14
But looks like the lighthouse will still read some data from somewhere. And feed my eth1 node the `10087` block.

**protolambda** 10:18
The Lighthouse prototype doesn't do backfills for the eth1 node I believe. If the Lighthouse node is synced to 10087 already, then it may be doing that

**garyrong** 10:18
yes, but I already deleted the `--datadir` directory.

**garyrong** 10:19
So my question is what else I should delete for a fresh new node

**protolambda** 10:19
Hmm, it should sync then. Maybe it's using a different data dir, maybe the default? ~~I don't see the option in your command~~ Edit: I'm blind

**garyrong** 10:22
```
May 17 18:21:38.929 INFO Lighthouse started                      version: Lighthouse/v1.3.0-82344f9
May 17 18:21:38.929 INFO Configured for network                  name: custom loaded from ./eth2_config.yaml
May 17 18:21:38.929 INFO Data directory initialised              datadir: ./rayonism_light_beacon
May 17 18:21:38.933 INFO Deposit contract                        address: 0x4242424242424242424242424242424242424242, deploy_block: 0
May 17 18:21:38.963 INFO Hot-Cold DB initialized                 split_state: 0xf5964a4fc3895e9ffeca32f143798203cb0ce8c387300490828cf8ef6215036c, split_slot: 12768, version: 3, service: freezer_db
May 17 18:21:38.965 INFO Starting beacon chain                   method: resume, service: beacon
May 17 18:21:40.618 INFO Block production enabled                method: json rpc via http, endpoints: ["http://localhost:7777/"]
May 17 18:21:40.666 INFO Beacon chain initialized                head_slot: 12855, head_block: 0x0dbf…b294, head_state: 0xe8f5…fc7a, service: beacon
May 17 18:21:40.666 INFO Timer service started                   service: node_timer
May 17 18:21:40.666 INFO UPnP Attempting to initialise routes    service: UPnP
May 17 18:21:40.667 INFO Libp2p Service                          peer_id: 16Uiu2HAmQdsKN8nadDV1txuacrxmqfRNK1Jsf9AEHafEiCuTyEc1, service: libp2p
May 17 18:21:40.667 INFO ENR Initialised                         tcp: Some(10000), udp: Some(10000), ip: None, id: 0x3b55..218c, seq: 1, enr: enr:-Kq4QHSs88x0HHJyO6mzCM1K05x8i6h2rr74MlWbua5GatPiWrfSeORc2Ni2Xbwstcz281IS4iXVqn3_RJj0culI3XsBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDo-ohnAAAHAv__________gmlkgnY0iXNlY3AyNTZrMaEDsgK1uWwbyWrTmoFU3bOPdW_EgDcAq6QXzi-Fe4mJM-KDdGNwgicQg3VkcIInEA, service: libp2p
```

**garyrong** 10:22
`May 17 18:21:38.963 INFO Hot-Cold DB initialized                 split_state: 0xf5964a4fc3895e9ffeca32f143798203cb0ce8c387300490828cf8ef6215036c, split_slot: 12768, version: 3, service: freezer_db`

**protolambda** 10:26
The "split" is between cold (frozen, finalized, whatever you want to call it) and hot data.

**protolambda** 10:26
So that data dir is not fresh

**m.kalinin** 10:30
Meanwhile, <@!402853454126776320> are you going to test this PR https://github.com/ethereum/go-ethereum/pull/22827 ?

**garyrong** 10:31
<@!203220829473996800> I set the freezer dir, it works!

**garyrong** 10:32
<@!425572898787426305> actually no. Now I am testing the light client part. So that we can run the beacon node + les client as the normal node which only maintains the header chain.

**garyrong** 10:33
this PR only contains the full node part. I haven't pushed the light client part to this PR. This one is already big enough, I will prefer to open another one for light client when this one get merged

**m.kalinin** 10:34
I see, thanks. Have you tried full node on Nocturne yet?

**garyrong** 10:34
Yes, since the devnet launch

**garyrong** 10:35
And it's still running

**m.kalinin** 10:38
Sounds great! I am digging into this PR now to understand what changes it brings. Do you have state downloader check in plans?

**garyrong** 10:47
In this PR, the transition is also handled. And the block processing is divided into two steps: execute and set head. The missing part is reverse synchronization and the relative trigger.

**garyrong** 10:47
Peter is working on the sync part.

**m.kalinin** 10:53
> The missing part is reverse synchronization and the relative trigger.
Is this for the block sync?

**garyrong** 10:55
Yes, block sync and state sync. I think

**m.kalinin** 10:59
It is great to have transition code as I am going to work on transition in the post rayonism period. And the fact that we already have it implemented on eth1 side makes it easier

**m.kalinin** 12:09
<@!402853454126776320> to clarify. This PR is running and transition happens on Nocturne with the first `SetHead` received which happens on a block number `1`?

**m.kalinin** 12:09
Have you tested block gossip is being turned off?

**garyrong** 12:12
Yes, the transition happens for the first `SetHead` for block 1.

**garyrong** 12:12
The block gossip is only turned off when the `FinalisedBlock` event is received.

**m.kalinin** 12:13
Sure

**m.kalinin** 12:32
Bug with off-by-one voting period happens each time Teku votes first. And apparently it's not about fetching blocks/deposits but related to some error in the voting behaviour. Will try to reproduce

**potuz** 13:33
It'd be nice if we could corroborate what <@!489217181104734219> checked by running the latest prysm merge branch: that it does indeed fix the eth1 data behaviour. It seems that shone's node and mine are the only two prysm nodes that are voting correctly now

**schone_wizard** 14:54
sorry i was away, what do you need to know about my node? <@!755590043632140352>

**potuz** 15:14
Nothing, if it's voting fine I guess it was the resync that did it

**schone_wizard** 15:16
could it have something to do with the fact i used only one catalyst that was shared between lighthouse and prysm?

**protolambda** 16:06
Reminder: office hour call in 1 hour from now. We'll discuss the final things we want to do on Nocturne, and when exactly we'll shut it down (likely this Tue or Wed.).

Also, we'll look forward to some of the next post-rayonism work; the Merge work continues outside of rayonism, with  a separated consensus API endpoint, and merge transition spec. During that same time, more client resources can focus on Altair/London, and we plan to rebase the Merge work on those updates next. The rayonism project itself will narrow down the scope, so we can focus on the remaining tasks; testing the withdrawals prototype, and continued Sharding work.

**protolambda** 17:46
Call notes:
- Nocturne testnet will close this Wed, 12pm UTC (noon). Exactly one week after it started. Thanks everyone for participating!
- Next steps for Merge: API format and Merge transition spec. We should write down some concrete proposals for the format. REST-JSON and JSON-RPC share the same Json problems for block encoding, and there were previous arguments against gRPC. My proposal is to make more use of the Http header feature to use a binary format when suitable.

**protolambda** 17:50
About my JSON REST HTTP proposal: similar to the beacon-state API in the eth2 client, a client can specify which format the inputs and outputs are (Content-type and Accept headers). JSON can be the default everywhere, is nice for debugging, and is fine for 3/4 methods in request format (changing head, changing finality, requesting a block, json works). And fine for 3/4 methods as response format (confirming head was changed, confirming finality was changed, confirming a block was inserted). The block insertion payload, and block retrieval payload would be better to be in binary for efficiency, although not strictly required. So when you want to retrieve/submit an execution payload, we can change the `Content-Type` or `Accept` header to encode it in some binary format (SSZ would work).

**potuz** 23:16
It's impressive, since this whole thing started, never managed to listen to a single call, and I even voted for the schedule 😂


### 2021-05-18

**m.kalinin** 13:41
Btw, JSON-RPC technically can utilize `Content-Type` and `Accept` as well as REST API. But then `JSON` prefix won't be correct anymore 🙂

**m.kalinin** 13:46
I couldn't reproduce an off-by-one issue with Teku voting in the local net. Added more logging to the process and restarted my nodes, we'll see if it will happen again before the shut down. Then I could take logs and narrow down analysis surface.

**potuz** 16:18
do you want me to send some deposits? it happened only when deposits were included last time

**m.kalinin** 16:21
Oh, i haven't noticed that relation. Please, go ahead with deposits if you can send them

**potuz** 16:28
Well, the only two non-canonical things that happened is that I had sent deposits, twice, once in an invalid block (those that were invalid cause I was forking eth1) and then again in a valid block

**potuz** 16:29
so it could be either of these phenomenons, in principle, the first doesn't matter cause you didn't even see the block

**m.kalinin** 16:35
Look at this vote, please, https://nocturne.rayonism.io/block/24576

**m.kalinin** 16:36
It's also off by entire period. But I guess no deposits were sent in the previous period (e.g. after slot 22528). Or am I wrong?

**potuz** 16:39
That is correct, that looks like an off by one, the last deposits were included in block 17441

**potuz** 16:39
but when was your first vote with 310 deposits?

**potuz** 16:40
because during that period that started in block 20480 you still voted for 270 deposits

**potuz** 16:41
but in the next period, in block 22530 (third block in the period) I already see 310 from the teku team

**potuz** 17:15
ohh interesting, it was my time to produce a block but got again that error of bad block `Error: invalid merkle root (remote: 9853b385b67c3eb0f6e57b5bec5b0615b9650c40de207e01b0bfe74d1362211e local: 1f5526533acc4f9f8a0262c9ea956c844a1c04d97fc25374886221f2e9f798ba)`

**potuz** 17:15
I guess I'm stuck again without producing with prysm

**potuz** 17:15
will send those deposits with the next teku block

**potuz** 18:20
Ohh something is pretty much broken here, trying to insert my deposits on any block breaks Catalyst. I do not really know how to debug this. Teku also complains of the same invalid merkle root

**potuz** 18:21
and now I am missing all my proposals, both with Teku and with Prysm

**potuz** 18:25
[attachment: message.txt]


### 2021-05-19

**m.kalinin** 07:16
Hmm, this is probably a bug in Catalyst then. Do you have a database which this bug can be reproduced with?

**potuz** 10:04
It's still happening on every block I propose

**potuz** 10:04
I'm not sure how to help you here as I don't know anything about Catalyst

**potuz** 10:06
But both nodes are still trying to send the transactions on every block

**m.kalinin** 10:21
We could try to dump Teku and Catalyst databases and transactions to feed them to the transaction pool to reproduce this issue. <@!353136597522448385> <@!402853454126776320> do you think it worth doing? Or could we enable Catalyst to trace transactions for both, block creation and block processing phases?

**garyrong** 11:05
<@!425572898787426305> yes, I can also help with the debugging. And regarding the tracing, it's not supported for the runtime tracing. But we do offer a `traceCall` API so that you can trace the "call" without sending it.

**garyrong** 11:05
Perhaps it's useful to dump out the execution traces directly

**m.kalinin** 11:09
It would be great if we could grab two traces and compare them. The issue is that transaction execution on `assembleBlock` results in a different state root comparing to what it gets from execution a block on `newBlock`. This discrepancy occurs on a single Catalyst instance.

**potuz** 11:17
the good thing about this bug is that we can predict precisely when it will happen as proposals are scheduled in advance

**potuz** 11:18
but other than grabbing the log from catalyst (that I already posted above) or directly packing my dbase and putting it online, I do not know how to help you

**m.kalinin** 11:21
Could you please grab database and all transactions that you suspect are in transaction pool now?

**potuz** 11:21
don't really know how to do that, I can pack the chaindata directory

**potuz** 11:23
another thing which I am not sure if it' s a bug or intended behaviour, if you stop Catalyst, Teku recognizes is not connecting and it doesn't  reconnect at relaunch. Prysm correctly resyncs after you relaunch Catalyst

**m.kalinin** 11:30
Teku should try to connect on relaunch, at least execution payload will be produced and inserted correctly. Deposits should also be fetched even after a period of eth1 endpoint outage.

**potuz** 11:31
it's not happening, if I force Teku to relaunch then it does connect to the running Catalyst node

**potuz** 11:31
How can I grab and send you the dbase? now's a good time cause soon I become a daycare manager at my place

**m.kalinin** 11:31
so, if you stop Catalyst and then start it again, Teku won't be able to insert or produce execution payload?

**potuz** 11:31
Also proto will soon stop his validators

**m.kalinin** 11:32
you may stop nodes and tar/gz a folder with databases. Then you may send it here

**potuz** 11:33
ah ok

**m.kalinin** 11:33
Also, it would be great to get a set of transactions you used

**potuz** 11:33
thought you wanted something more refined

**potuz** 11:34
I don't know what you mean by that, I can send you the hashes

**potuz** 11:34
and the raw strings

**m.kalinin** 11:35
Raw strings would be enough. You've used `sendRawTransaction`, right?

**potuz** 11:35
yes

**m.kalinin** 11:36
cool

**m.kalinin** 11:37
even if the network is going to die, I can use my local node to force block creation which should be enough to reproduce this bug

**potuz** 11:41
Attaching the chaindata and the beacondata soon, Teku's logs are a pain to compress for my laptop, will DM you both in case there's personal info. Thought I saved the raw strings but can't find them for the transactions. The logs of the bad block message only show the transaction hash

**potuz** 11:44
oh they won't fit here, I'll put them online and send you the link soon

**garyrong** 11:45
Yes, I can also help the debug, but I have to afk for a while

**m.kalinin** 11:46
could you please grab them with hashes via JSON-RPC?

**potuz** 11:49
oh stupid me, sure

**potuz** 11:54
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "blockHash": null,
    "blockNumber": null,
    "from": "0x9b00b3150ec14bbbae9d45e82da1141d18e06237",
    "gas": "0x17318",
    "gasPrice": "0x4",
    "hash": "0x5fe9328c10c5a1dd360dc1486682abf07fffaa2b3d06bc57e7f949db6eb579c2",
    "input": "0x22895118000000000000000000000000000000000000000000000000000000000000008000000000000000000000000000000000000000000000000000000000000000e00000000000000000000000000000000000000000000000000000000000000120e07643e20beb17889de5500f7bc650592e87ffa11c68a1e593864ec69e3fbe6e0000000000000000000000000000000000000000000000000000000000000030af06645654d11f0a3c43992667e197b95b265b0e12d46b6f6abcc00144b9fe41565aafaa94d54a83788262e87f7854dd0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000200006d8955fe9a391c7d658704099724bfa555db254161388b315473c6e10ad5b0000000000000000000000000000000000000000000000000000000000000060b38961d60d4af68505b24db2f44819d949a4c07c3d9f35f0f032b003839e61487267ad4acb576af9d56808f6a23ee866040705100f229de55d4570a4a3f0c022ca0ed1ef4495e84a2d72856c7c7eefdc68b502702c7a938e6aa2b864b59ccf35",
    "nonce": "0x12c",
    "to": "0x4242424242424242424242424242424242424242",
    "transactionIndex": null,
    "value": "0x1bc16d674ec800000",
    "type": "0x0",
    "v": "0x59f",
    "r": "0xe0e7aca3ea35a23dbf1d7ed72e5c992ff1ac85ed40fd7f5060aaf0ca313ee400",
    "s": "0x57389effd638ef0f68f7d5b39966e3915c198385561f4c5491e97d524e1a44ac"
  }
}
```

**potuz** 11:54
That's one of the deposits

**potuz** 11:54
I'll send you the links for the tar.gz in a bit

**m.kalinin** 12:02
Thank you so much!

**potuz** 12:03
I tarred all my Teku logs which are almost 4Gb, mostly useless except the last ones, but anyway...

**protolambda** 12:55
FYI: the Nocturne devnet was scheduled to close today, but we're looking through some next eth1 sync development steps first, before closing the current best option. Will close it later today likely.

**schone_wizard** 13:32
i've been away for a bit, are there any new commits i should recompile and rebuild for to help the effort?

**m.kalinin** 13:34
I think you don't need to update anything as long as Nocturne is about to be shut down soon

**schone_wizard** 13:36
cool just let me know, i can do whatever is needed or keep it running for as long as

**protolambda** 18:24
PSA: shutting down explorer, fork-monitor, and nodes. Thanks everyone for participating in the testnet, I'm looking forward to the next round of public Merge testnets after Altair!

**bridge-bot** 18:29
<terencechain> Shutting down prysm nodes and validators. Thanks and great work everyone!


### 2021-05-20

**paulhauner** 06:25
Sigma Prime validators are down. Thanks everyone!

**m.kalinin** 08:22
Teku validators are stopped now

**m.kalinin** 08:53
<@!402853454126776320> we have a teku+catalyst databases with journaled transactions that the bug we've mentioned yesterday could be reproduced. If you want to take a closer look into it let me know and I will send you those databases and instructions how it could be reproduced. Basically you would just need to run teku+catalyst which you already tried and trigger block production by curl'ing a block production endpoint.

**potuz** 10:12
<@425572898787426305> are you getting a trace of the execution by some clever method or just added verbose logging directly in the Catalyst code?

**m.kalinin** 10:14
I haven't done anything yet 🙂 But was planning to manually add trace to the `assembleBlock` handler and run this again after re-building Catalyst

**m.kalinin** 10:15
I don't think there is a way to make Catalyst print trace during assembling a block

**m.kalinin** 11:03
At least gas spent by each transactions is the same during assembling and processing a block. And it might require more detailed investigation.

**garyrong** 11:15
<@!425572898787426305> thanks! is it possible to trigger the bug by sending the curl calls to my node?(lighthouse + geth)

**garyrong** 11:18
for example, you have the signed transaction, so that in theory I can run this tx locally

**potuz** 11:19
<@!402853454126776320> this happened with prysm as well, so I guess it's a bug in catalyst, but you may need to import the right beaconchain dbase to pair with this catalyst

**m.kalinin** 11:19
We have geth database with journaled transactions in it. I guess you may try lighthouse beacon node instead of teku

**m.kalinin** 11:23
Yeah, your beacon node node should start with the same eth1 block height as <@!755590043632140352>'s catalyst database to make beacon node work properly


### 2021-05-30

**kaibakker3613** 13:10
When in a longer running testnet expected to start? It would be great to have an update about the status of the merger And what is ahead.

**pietjepuk** 13:12
probably a few months after Altair and London

**turbinezach** 16:25
beaconchain


### 2021-05-31

**schone_wizard** 01:21
i think at the moment its all hands on deck for London and Altair (on each respective Ethereum layer)

**schone_wizard** 01:21
but i could be wrong

**m.kalinin** 06:20
This is gonna be soon after Altair and London. The following is on the table now:
- **Transition process.** We have design, we are currently working on the spec part, then transition process will be checked by multiple devnet rounds (local and probably public) then we can test it on the larger testnet.
- **State sync.** This is what go-ethereum is working on. We're expecting to see it in this bigger testnet as well.
- **Consensus API.** We have a JSON-RPC based API now that works, looking into production solution and Consensus API standard.
- **Validator Withdrawals.** Are also in progress.

That's the main tracks of Merge efforts today.


### 2021-06-30

**brockzillla5849** 00:29
why dont i have this london altair load up when i run geth from 1970 time event it just hooks right up an starts DL from the 2 peers...........................


### 2021-08-16

**djrtwo** 23:21
welcome rayonism to the graveyard 🙏

**bridge-bot** 23:21
<dannyryan> (on discord categories. sorry telegram bridge)

