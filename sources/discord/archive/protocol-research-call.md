# #protocol-research-call

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2025-04-01

**timbeiko** 16:39
gm <@415548822983278593> <@486501030046203915> 👋

**barnabemonnot** 16:40
gm!!

**barnabemonnot** 16:40
https://x.com/barnabemonnot/status/1907110540373033265

**ansgar.eth** 16:50
gm!


### 2025-04-02

**0xmims** 15:30
gm!

**ansgar.eth** 15:39
Thank you all for attending, was a great call!


### 2025-04-03

**bridge-bot** 08:50
<barnabemonnot> test

**bridge-bot** 08:51
<barnabemonnot> nice :)


### 2025-04-04

**barnabemonnot** 09:18
Call was super nice on Wednesday! If you missed it, here is the recording: https://www.youtube.com/watch?v=m5HFO4DYckQ

As I mentioned there, the call is both a point to synthesise a few threads, and a place to project forward on what remains to be learned/decided. Going through the recording and the zoom chat, I tried to single out some of the questions/thoughts that emerged there. Will post them as threads below, and cc relevant parties to the discussion!

**barnabemonnot** 09:19
Timeline to SSF

**barnabemonnot** 09:21
❓Is SSF a priority for bridging and interoperability?

**barnabemonnot** 09:24
❓MinEB in a capped validator set world

**barnabemonnot** 09:27
❓Confirmation rule to fill the gap for faster finality?

**barnabemonnot** 09:29
❓Should SSF and shorter slot times be bundled?

**barnabemonnot** 10:11
❓What are the biggest priorities for interop world?


### 2025-04-07

**barnabemonnot** 16:16
An AI reformatted zoom chat transcript
[attachment: reformatted-chat.txt]


### 2025-05-01

**ansgar.eth** 15:41
Quick heads up: The research call #2 was scheduled for May 7. Because that is just a few hours after the Pectra fork, we decided to push back a week. So the new date will be May 14 instead.


### 2025-05-14

**ansgar.eth** 09:11
The next call is today!

Topic will be short-term EL scaling features.
Preliminary agenda: https://github.com/ethereum/pm/issues/1532
Time slot is eth-o-clock (14:00 UTC, 90min). Will post zoom link in <#745077610685661265> before the call.

**sky.cactus** 16:11
<@415548822983278593> In the call you mentioned that you felt that CR and Scaling was a false dichotomy.  I think you were correct in recognizing that censorship resistance of inclusion is different from CR of state access, and there is a third axis that we didn't talk about which is privacy of state access and inclusion.  However, I'm not nearly as convinced as you that the problem of state access and privacy of state access and inclusion are actually solvable while scaling in the ways people want (more storage).  Almost none of the scaling proposals address them, and the few proposals I have heard of I don't think are technically possible using today's technology (like HME).

**sky.cactus** 16:11
At the least, I feel like the Ethereum research team should spend some time figuring out how we can actually solve those problems.  At best, we should prioritize solving those problems *before* we scale Ethereum, so we aren't making the trade of CR for Scale.

**sky.cactus** 16:12
I generally agree with you that there is good research on censorship resistance of inclusion, and I'm optimistic that <@755590043632140352> will champion that hard enough that it actually happens.  (sorry for the ping Potuz, I accidentally typed @silence instead of @silent).

**potuz** 17:27
Lol don't get your hopes up, I've only championed ONE thing for the last 2 years and an entirely different approach orders of magnitude more complicated and less efficient was deviced to simply not include it.


### 2025-05-15

**daniellehrner** 08:13
<@301186049323958275> I was thinking about what you said about more light weight local RPC nodes. While I don't have yet a solution for that, but there might be an idea that could work in the future:

For Besu we have developed a so called fleet mode feature: https://consensys.io/blog/besu-fleet-the-future-of-rpc-scaling

It introduces a new node type that only has a flat state, meaning no merkle tree, only the key value representation of the state. That saves a lot of space, mainnet currently only occupies around 80GB in this form. Because it still has the full state you can query it like any other full node, meaning it could be used as a local RPC node. It keeps up with the chain by getting the state diffs from a special full node, the so called captain.

Why it does not work for your use case today: It was developed as a feature for RPC provider. These light weight nodes fully trust the captain and the captain only send that state diffs to known nodes. So it is neither trustless nor permissionless. But with some protocol updates we could change that. The Block-Level Access Lists EIP was talking about the possibility of adding state diffs to the block header, that would solve the permissionless problem. Creating some sort of proof for this state diff might make it trustless.

As I said unfortunately not a solution today, but maybe something we could look in the future.

**matkt0** 08:23
I think the stateless witness will help for that in the future. <@353136597522448385>

**sky.cactus** 09:10
Hmm, interesting.  I didn't realize how expensive the MPT overhead was.  I definitely think that trustless block state diffs are possible.  ZK Proof of the diff and pre/post state root at the worst.

**sky.cactus** 09:11
How do you deal with rollback?  I assume you hang on to the diffs since last finality, which let's you walk backward through them?

**sky.cactus** 09:11
I also assume you have no history stored, so essentially autopruned every block, and at nearly no overhead (just diffs since finality).

**daniellehrner** 09:21
Per default it only stores the last 2048 blocks and prunes the older ones. It can be increased, depending on your needs. 

Regarding the rollback I have to refer to <@680337202521440470>

**sky.cactus** 10:51
If it switched to trustless via some sort of proving system, I think you would want to change that to "keep diffs until finality is achieved".  Normally, this is just a few minutes I think.  However, under a pathological scenario this could be weeks.  This would allow you to support reorging anywhere within finality (as all nodes should be capable of).  I wonder how big the diffs would be for the pathological scenario where we have to leak out 66% of validators (which I think takes something like 3 weeks)?

**matkt0** 12:29
We only persist the head and we also persist the trielogs of the last N blocks after last finalization* (and we have a second configuration to keep min X blocks for example 512). A trielog will contain the pre and post value for each slots, accounts and codes modified in the block. Then if you want to rollback you just have to apply the pre value on your flat db or post if you want to rollforward. Pruning is very simple. Just delete the old trielogs. More info here https://consensys.io/blog/bonsai-tries-guide

**matkt0** 12:40
We're not deleting before finalization. Pruning of trielogs is a fairly recent feature. Before, we didn't do any pruning and kept everything from the snapsync. It was certainly larger, but much smaller, than a node storing PMT by hash.

I don't have a number in mind, but three weeks is completely manageable.

We're currently creating an archive node with this mechanism, which will therefore have all the trielogs since Genesis, and even if we have all the trielog this should significantly reduce the size of the node compared to a node where the pmt is stored by hash and not location.

**sky.cactus** 12:41
Do you have an estimate on how big (on disk) your DB will be for an archive node doing this technique?

**sky.cactus** 12:42
Or is this one of those things where it is easier to build the whole thing and run it than it is to estimate the result (something something Turing Complete)?

**funnygiulio** 12:44
Erigon has a minimal pruning config. Mainnet is 380 GB there

**funnygiulio** 12:45
can only serve limited block ranges tho

**sky.cactus** 12:46
This is pruned though, not archive?  Sounds like Besu's "trusted pruned state" is ~80GB, notably smaller.

**funnygiulio** 12:51
Aah okay

**matkt0** 12:52
I think it's still difficult for me to estimate. We'll need to finish the feature and do the first sync on the mainnet. In fact, we're considering two modes. One mode with just the history of the flat DB, which will be able to do almost everything except `getProof` history. Could be ok because you are doing a normal fullsync and just keeping what you need. So you verified the data during the fullsync. And another, more complete mode that will allow us to serve `getProof`history. This mode will keep several checkpoints of the PMT and will rollback or rollforward from these checkpoints. It will therefore be up to the user to choose between performance and disk size. The more spaced the checkpoints are, the smaller the size will be because there will be fewer PMT nodes in the database, but more rollbacks and rollforwards will be required to find the correct state. And vice versa.

But I think it's still far from having an accurate size estimate, even though I know it will be smaller than an archive node in PMT per hash.

**barnabemonnot** 13:59
I have some AI notes from the call here: https://efdn.notion.site/prc2 if anyone wants to just parse them, with link to the recording and we'll add a link to a master slide deck in a bit. Could also upload the chat transcript, as there was some helpful discussion in there (as always)

**potuz** 16:31
I wonder if trustless consensus + this flat state system works for you <@301186049323958275>? A light client can be very small on the CL side, blocks would come with a diff to this flat structure plus the reminder of the diff or ZK proof that is necessary for execution validation. Full nodes with the full state can execute and validate, but these flat state nodes can also fully validate the CL side and verify that the block is head, they trust the diff therefore and thus apply it to their state.

**sky.cactus** 16:33
Yes, though this all could be ruined of course if we bump the gas limit up so high that people start using Ethereum state as their desktop backup systems.  But I would be quite happy with the current gas limits if a trustless RPC serving node could get under 100GB.

**sky.cactus** 16:34
I probably would even be open to some marginal gas limit increases with that system in place (but nothing too crazy).

**sky.cactus** 16:36
I think <256GB disk usage for trustless RPC serving node plus crank up gas limit and state generating opcodes (so state doesn't grow too fast) would be quite a good compromise in my mind.  We would get more compute, so people can do interesting things on Ethereum and more of it, but state still is costly so contract authors are encouraged to be conservative with state usage.  Add on to that ZKEVM type stuff in the future so end-users don't have to compute all transactions to follow along and I think we have a pretty good system that has room to scale.


### 2025-06-03

**siladu** 05:55
512 near-head trie logs is ~100-150MiB.
I calculate 3 weeks to be 151,200 blocks and so non-finality trie log diffs size would be ~30-50GiB by my estimate

**sky.cactus** 05:57
This is for Besu's "state diff" files?  Much bigger than I expected for 512 blocks worth of just state diffs?

**siladu** 05:59
I've not looked at it deeply, but might be a lot we could do to reduce that...it's not really been necessary to have them as small as possible yet since they are a small % of total full node db size.
Might be some rocksdb related overhead in there too.

**_shemnon** 14:15
Is each block traced distinctly?

**_shemnon** 14:16
Could we keep n*32 blocks of logs such that replay from an over-rollback is not excessive?  I expect if we "collapse" the logs into multi-block diffs the size gets much more reasonable.

**potuz** 23:29
<@277500722655002624> the discussion here may also be relevant to your question on RLNC


### 2025-06-04

**kamil_chodola** 22:36
<@301186049323958275> Can you birefly elaborate on your concerns about state growth vs gas limit increase? Like realistically when and how it will affect solo stakers?

**sky.cactus** 22:40
Stakers aren't the problem.  I care very little about them as they are paid service providers and can buy specialized hardware and dedicate time to operations.

**sky.cactus** 22:42
The problem is that in order for a user to interact with Ethereum, they need to be able to execute arbitrary transactions and read arbitrary state.  This requires their front end communicating with a node that has the full head state.  This let's them check balances, query AMM pools, participate in games, etc.

**sky.cactus** 22:44
If they want to do that trustless, they need a node of their own that has the head state, or they need to talk to a node with head state who can provide them execution proofs that they can validate.  If they want to interact with Ethereum privately, they can't even do the latter.

**sky.cactus** 22:45
Such a user can prune all of history up to the most recent finality, and many clients already support various types of pruning.  The state, however, is something they cannot avoid having.

**sky.cactus** 22:46
Right now state fits in under 100GB if you don't store any MPT data, something like 250GB with MPT.  Pruning this is hard if it is in MPT form, and currently there is no trustless way to maintain head without the MPT.

**sky.cactus** 22:47
Right now you need at least 500GB, realistically closer to 1TB to run a node that maintains head state.  With R&D (that is not being done!) we could get that down to under 100GB.

**sky.cactus** 22:49
This is all context to say that state growth of 100s of GB per year is massive when put into that perspective.  Increasing state growth will have a severe impact on what kind of hardware end users can use to privately and trustless interact with Ethereum.

**ben_a_adams** 22:55
Size of Call of Duty: Modern Warfare III 😉

**sky.cactus** 22:57
Here are Steam stats for free space that gamers have.  This is a demographic I would expect to have bigger drives than most people.
[attachment: IMG_20250605_065659.jpg]

**sky.cactus** 22:59
The average **user** does not have 4TB of free disk space.  They have under 51GB of free space, probably less than 256GB on average.  If we want real users to be able to trustlessly interact with Ethereum then we need to be extremely careful with how big we allow state to grow.

**sky.cactus** 22:59
This doesn't even get into discussion about network bandwidth on home internet connections.

**funnygiulio** 23:03
honestly there is a very good point here

**funnygiulio** 23:03
if gamers are fine storing games then stakers should also be fine storing state :)

**sky.cactus** 23:04
See the first line.  This isn't a out stakers.  We aren't building Ethereum for stakers.  We pay them to do work so the blockchain is available to users.

**funnygiulio** 23:04
ok sure home runners

**funnygiulio** 23:05
if you want to run a node you need to get 1 TB of hardware, in the same way a gamer should get sufficient disk to play games

**funnygiulio** 23:05
which in both cases is quite a lot anyway

**funnygiulio** 23:05
realistically 500 GB will last you for the next 4 years if all you want is follow head

**funnygiulio** 23:06
state goes up by 30GB/yr rn

**sky.cactus** 23:07
Do any clients today actually work well with 500GB of free space?  Nethermind at least requires constant maintenance to keep it working with that little, and I'm not sure it will work anymore with jest that.

**funnygiulio** 23:07
Erigon minimal node is 320 GB

**sky.cactus** 23:07
And it runs at that maintenance free and is trustless (no need for trusted sync server)?

**funnygiulio** 23:07
yep

**funnygiulio** 23:08
wanna try it :)

**funnygiulio** 23:08
just do `--prune.mode minimal` on a fresh datadir

**ben_a_adams** 23:08
$200 for a top of line 2TB Samsung 9100 Pro NVMe ($400 for the 4TB)

Median user is probably ok; with node from https://chainlist.org/chain/1; or other RPC provider

Concerned user can pay a small amount (see above; less than 1 month of ChatGPT pro at $240/m) to run everything locally

**funnygiulio** 23:09
but like honestly who cares even. you can run locally at a very low price unless you optimize for nuclear submarines

**sky.cactus** 23:09
It sounds like the position you two hold is that we shouldn't try to make it so regular users can trustlessly interact with the blockchain.  At least that is a clear statement.

**funnygiulio** 23:09
this is not what we said

**funnygiulio** 23:10
i just told you that you can run a node under 500 GB

**funnygiulio** 23:10
idk where you got that from lmao

**sky.cactus** 23:10
Regular users don't buy specialized hardware for their banking software.

**funnygiulio** 23:10
users buy gaming hardware

**sky.cactus** 23:10
Regular users don't have 500GB free.

**funnygiulio** 23:10
so i guess they do actually

**sky.cactus** 23:11
See the steam stats above, 60% of gamers (not regular users) have under 500GB free.

**funnygiulio** 23:11
sure

**funnygiulio** 23:11
that's good

**funnygiulio** 23:11
what about it?

**funnygiulio** 23:11
still lots of leeway below

**funnygiulio** 23:11
also really new PCs are rarely under <1 TB nowadays. most people just dont change computers often but those same people are not the ones who would run a node at home anyways

**ben_a_adams** 23:11
Are regular users going to be running their own rpc node? Some users will and it should be encouraged, but not sure most regular users will

**sky.cactus** 23:12
Would you two agree with this statement? "If a user wants to trustlessly interact with Ethereum, they should purchase hundreds of dollars of hardware to do so."

**funnygiulio** 23:12
yes sure. why not. I agree

**ben_a_adams** 23:12
RPC providers wouldn't exist if most people ran their own nodes; and they clearly exist

**funnygiulio** 23:12
you pay hundreds of dollars to play runescape too

**funnygiulio** 23:13
or whatever point that makes

**sky.cactus** 23:13
People don't run their own nodes in part because they can't without buying hardware.

**funnygiulio** 23:13
idk what point is that you are making

**funnygiulio** 23:14
people are willing to pay hundreds of dollars for phones

**funnygiulio** 23:14
and for nintendo switches

**sky.cactus** 23:14
You and I don't agree on what ethereum should be, that is the root of it.  I don't agree with the statement above.

**funnygiulio** 23:14
i am not even sure what pc cost less than 100$

**ben_a_adams** 23:14
1 month of QuickNode's recommend plan is more expensive than a top of line drive
[attachment: image.png]

**sky.cactus** 23:15
I'm not sure how that is relevant?

**funnygiulio** 23:16
tbh i dont get it. i dont see value in optimizing for 100$< hardware

**ben_a_adams** 23:16
Is cheaper to buy the hardware than pay an RPC provider; but many people prefer to pay and RPC provider as its easier. So not cost

**sky.cactus** 23:16
If you agree with the statement above, then the source of our disagreement lies there.  I think users should be able to trustlessly interact with Ethereum using hardware they already have.

**sky.cactus** 23:17
I don't think any end user pays for that Quick Node plan.  Those are for website developers, wallets, etc.  End users use free RPC providers.

**funnygiulio** 23:17
sure I disagree with you there. i think it is sufficent some do

**funnygiulio** 23:17
I do :D

**funnygiulio** 23:17
well i am not a "user" tho

**sky.cactus** 23:17
You are not an end user.  Well, you might be,but you are also a developer.

**ben_a_adams** 23:17
Do you want Ethereum to be the back bone of the world financial system; or do you have a different goal?

**funnygiulio** 23:18
also I need Arbitrum's 18 TB geth node

**funnygiulio** 23:18
there is no way I am getting that lmao

**sky.cactus** 23:18
No.  That is not and never has been my goal.  My desire for ethereum is to provide censorship resistant finance to people who want or need it.

**funnygiulio** 23:18
I have a better answer: I think Ethereum should be useful first and foremost. this is not a priority. not even close

**funnygiulio** 23:19
Ethereum needs adoption first

**sky.cactus** 23:19
AFK for a while, too late here.

**ben_a_adams** 23:20
Ok, and what does running a local node have to do with that? (should 100M people be running local nodes?)

**ben_a_adams** 23:20
Could vpn to a random rpc; are many free ones on chainlist

**ben_a_adams** 23:22
Running a local node is important; but don't think is necessarily important for your goals?

**tersec** 23:49
Using these naively isn't trustless. It's ok for sending transactions, because the signatures can be locally created, but as is often pointed out, even basic things such as `eth_getBalance` can be just lied about

**ben_a_adams** 23:51
Sure; but I wouldn't expect every user of Ethereum to be running their own local node

**tersec** 23:51
Ok, but there are tradeoffs

**tersec** 23:51
It's not only some aesthetic reason to run one's own node

**ben_a_adams** 23:54
Yes, but are 6.7M active monthly addresses; since we want usage to grow, lets say these are individual users, should that mean a goal is to have 6.7M full nodes?

**ben_a_adams** 23:55
Or are people running full nodes a selectorate of more a more specilised group, so shouldn't use free space of median of gaming machines as a metric

**tersec** 23:55
Well, Nimbus obviously some some specific suggested approaches here, which don't rely on 6.7M people running full nodes. But more generally, regardless of mechanism, it's reasonable to want certain properties (trustlessness, anticensorship, etc)

**tersec** 23:56
The point of blockchains is partly that they do cryptographically guarantee all this

**tersec** 23:57
If one doesn't care, just use a MySQL database in us-east-1

**tersec** 23:57
it's more efficient

**ben_a_adams** 23:57
Indeed, but every user running a full node shouldn't be a requirement to achieve this

**ben_a_adams** 23:58
I think <@881905303011086387> was convincing me about provable rpc; unless I got the jist wrong

**tersec** 23:58
yeah, that's one good approach

**tersec** 23:58
basically transforming most calls into variations of `eth_getProof`

**tersec** 23:59
but then that needs better support from the EF protocols too to really work well

**ben_a_adams** 23:59
the also statelessness for following your own txs (dip in and out of validation stream, prehaps at wallet level)


### 2025-06-05

**tersec** 00:00
yes, that's another, though Verkle didn't happen, maybe the newer binary tree version will

**tersec** 00:01
but that also needs support from the EF. Just doing nothing is, yeah, kind of relegating people to running full nodes or not having trustworthy RPC

**tersec** 00:03
<@881905303011086387> has given talks on this, there are many gaps in the current level of support for provable RPC

**ben_a_adams** 00:05
Equally we shouldn't limit block size today because in 5 years might be an issue running local node in spare space with today's hardware; unless the solutions to trustworthy RPC and statelessness are already delivered

**ben_a_adams** 00:09
Cause it to become a problem, and it will become a priority to solve and get support 🙂 

Don't cause it to be a problem and it won't be a priority to solve and also L1 won't scale; which seems worst of both worlds

**tersec** 00:10
It's arguably a problem today and the relevant EIPs (https://eips.ethereum.org/EIPS/eip-7919 for example) haven't been taken up

**ben_a_adams** 00:11
Can run a full node to solve this on spare space of reasonable hardware, so isn't a problem

**tersec** 00:12
So unless you can convince the EF that it's one of https://protocol.ethereum.foundation/strategic-initiatives (and it's not L1 or L2 scaling) it might remain problematic

**tersec** 00:12
The issue is that UX-wise, your just-use-random-RPC is in fact what people do, and the UX seems fine, it's just... not.

**ben_a_adams** 00:13
Scale the L1 to cause it to become more important 🙂

**tersec** 00:13
Or fix the obviously anticipatable problem before it bites acutely?

**ben_a_adams** 00:14
Who does that?

**tersec** 00:14
Probably not Ethereum, unfortunately

**ben_a_adams** 00:15
Is a backlog item until it becomes more urgent

**ben_a_adams** 00:16
Can't pre-emptively do everything; or the prefect becomes the enemy of the good; and 80% isn't shipped because of the 20% of "what if" edge cases

**ben_a_adams** 00:19
Should be careful if shipping something closes off options; but otherwise don't need the perfect solution, if we can solve 80% (and it doesn't close off the remaining 20%)

**ben_a_adams** 00:22
Like if we outright compromised Ethereum's principles; that would be a problem. However you can still run a full node; and you will with a gaslimit increase with current hardware for a long time

**tersec** 00:23
60M gas nodes at least seem viable on commodity hardware based on experience with the testnets

**tersec** 00:23
What 100-150M gas nodes might require is less clear

**ben_a_adams** 00:24
4TB is the recommened hardware for a full node
[attachment: image.png]

**tersec** 00:25
What level of L1 (gas)/L2 (blob) scaling do those recommendations target?

**ben_a_adams** 00:26
Would have been ~10MiB blocks? Change in Pectra was to allow more to be done in a 10MiB block allowing the gaslimit to rise

**tersec** 00:27
10MiB blocks aren't actually reachable with 36M gas or even 60M gas

**ben_a_adams** 00:27
Pre-Pectra could have been reached at ~40M, which was why recommendation was to stop raising gas?

**tersec** 00:28
So maybe those are for truly maximum 150M or so gas, I'm just skeptical

**tersec** 00:28
yes, but the empty calldata pricing has been fixed

**ben_a_adams** 00:28
Which allows gaslimit to continue rising

**tersec** 00:29
Well, my suspicion (though I can't say for sure, which is why I'm asking) is those recommendations weren't on the basis of a bunch of pathological blocks

**tersec** 00:30
what's the source of that table?

**ben_a_adams** 00:30
https://eips.ethereum.org/EIPS/eip-7870

**tersec** 00:31
Also, in general, the RAM requirements are sloppy-high. I get why, but they still are

**ben_a_adams** 00:31
Full node CPU recommendation is less than a Raspberry PI 5 @ $150; since that came out after, but is an example of hardware improvements (that its already weaksauce)

**tersec** 00:31
There's no reason for attesting to require 64GB of RAM

**tersec** 00:33
Do Raspberry Pis support NVMe, per those recommendatin? It seems like there might be approaches but they're all custom/aftermarket

**ben_a_adams** 00:33
That's so you can run Chrome on same machine

**ben_a_adams** 00:35
Does now (PI 5); didn't on prior version https://www.raspberrypi.com/products/raspberry-pi-5/
[attachment: image.png]

**ben_a_adams** 00:35
[attachment: image.png]

**ben_a_adams** 00:40
2TB NMVe drives were exotic at the merge (and required); now are $100

**tersec** 00:41
that EIP recommends 4TB now though

**tersec** 00:41
As a general point, that the merge might have created an unusual spike in requirements isn't in itself a sound argument to keep doing so

**ben_a_adams** 00:42
Has been 3 years; and 4444s hasn't shipped. Is mostly for history

**tersec** 00:43
History is mostly what consumes typical EL storage. But sure, 4444s should have definitely shipped earlier, and now it's in some doubt at all

**tersec** 00:44
At least, the EF should address how the recent Portal events impact it

**ben_a_adams** 00:44
Costs less for a 4TB drive than it did for a 2TB drive at the merge; premerge if you were a block producer/miner you also needed to by a top of line gpu each year; which was even more expensive

**ben_a_adams** 00:47
State growth has also calmed down vs modifying existing state (more gas is being used than before)

**siladu** 01:56
Could we keep n*32 blocks of logs such

**etan_status** 11:03
raspi has a slower NVMe interface than alternatives, btw (PCIe 2.0). there is a software hack to try use PCIe 3.0, inofficially. even then its slower

**sky.cactus** 16:50
<@172932172657721344> <@360491619402776577> What is Geth's *smallest* disk footprint with any configuration that stores current head state.  This would be any supported configuration that allows for maximum pruning of state, history, receipts, blocks, etc.

**mariusvanderwijden** 16:53
I think it should be roughly around 400-500GB, just the headerchain, snapshot and trie nodes for the head. We have not tried to prune post-merge history yet though

**sky.cactus** 18:07
<@415548822983278593> links to things I mentioned in the call today:
<https://github.com/ethereum/EIPs/pull/9776/files>
<https://ethereum-magicians.org/t/hardware-and-bandwidth-recommendations-for-full-nodes-and-validators/22675/7> (plus a few posts of discussion after that)


### 2025-11-03

**joakimeq** 11:35
a bit related - What the best node to run for purely focusing on read performance?


### 2025-11-24

**mariusvanderwijden** 10:25
Depends on what you want to read? Is it state/slots? Is it eth_call/logic? Is it historical data? Is it historical proofs? Events? Traces?


### 2026-03-22


### 2026-05-04

**nixo.eth** 07:01
this channel hasn't been used in ~6 months and the protocol research call series is no longer happening. if no one has any objections, will archive in ~48 hours

