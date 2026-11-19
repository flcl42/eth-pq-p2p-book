# #rollcall

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2021-04-07

**protolambda** 17:51
R&D is ever expanding, beyond the base layer. This new channel is for everything about layer 2. Please keep it technical, do not shill products/chains here.

**mohseng** 19:29
So I'll just repeat my statement about necessity of having L2 standards.  There are many L2 implementations and deployed systems but they generally can't talk to each other.
I imagine solutions such as starkware are effectively standards.  Are there more examples?
Then we'll need adaptors for inter-standard interoperability.  Adaptors exist such as connext.  But the work of adaptors will get harder and harder absent standard L2 implementations.  There should be standards for each type of L2 (e.g. stark, optimistic, etc), and then adaptors for each pairs of them.

**mightypenguin** 20:53
Vitalik had a proposal for cross L2 swaps.... But yeah not a standard yet. Erc20 took a bit before people had an idea of what was needed.

**.vbuterin** 20:53
This?

**.vbuterin** 20:53
https://ethresear.ch/t/cross-rollup-dex-with-smart-contracts-only-on-the-destination-side/8778

**.vbuterin** 20:53
I think it just needs someone to implement it...

**.vbuterin** 20:54
(and yes I'm aware of the psychology research that shows that asking "someone" is the least effective possible way to get it actually done 🤣 )

**mohseng** 20:56
actually I think I had read it.  sign of old age.

**mohseng** 20:57
However, I didn't mean "exchange".  just transferring tokens around.

**.vbuterin** 20:57
Ah sorry the word exchange was a misnomer

**.vbuterin** 20:57
This is more like a bridge

**mohseng** 20:57
oh ok then

**mohseng** 21:04
So is this method agnostic to what type of L2 we are working with?

**mohseng** 21:06
as long as they are rollups

**mightypenguin** 21:06
Part of the challenge is that L2s have to trust each other more since the originating erc20 token contracts don't control token ownership on L2... Yet.

**mohseng** 21:06
what if one is plasma, the other is rollup? or one is just state channel


### 2021-04-12

**xbalbinus** 18:39
Hey everyone, the Scaling Ethereum hackathon from ETHGlobal is happening in 6 days! https://scaling.ethglobal.co/#:~:text=Scaling%20Ethereum%20is%20a%204,%2C%20zero%20knowledge%2C%20and%20more! Check it out if you're interested with building on Layer 2 / ETH2 projects  & getting connected to developer teammates with mentorship along the way!


### 2021-04-16

**lightclient** 20:27
I'm not sure if this is explicitly against the guidelines for the server, but personally I'd prefer to not see ads here. There are already enough messages to keep track of 🙂

**protolambda** 20:32
Kicked with a warning, and deleted the ad. Fully agree, this is not a place for advertisements, even if they are ethereum-related. And if you're going to play with the rules, don't make an ad with embeds and a page-long text.

**protolambda** 20:34
Something generic, no embeds, and short like the above ethglobal hackathon link is acceptable

**lightclient** 20:34
agreed - thanks <@!203220829473996800>!


### 2021-04-30

**roboteddy** 20:03
is anyone aware of research on atomic cross-L2 contract calls? (not just value/token transfer, but actual function calls where the caller can receive a return value and then continue executing?)


### 2021-05-02

**alexo314** 23:36
thinking (erm typing) out loud about this, aren't there technological differences in finality & leader election that could complicate standard creation?


### 2021-05-03

**mohseng** 11:35
I am assuming security levels are different since there are significant differences in designs (and use/liquidity/degree of decentralization).  But I think that's a step we should worry about when we are capable of connecting the two mechanically. And it's not much related to the standards as the latter concerns with just categorizing and abstracting different L2 layers for the purpose of building adaptors.  For example right now, BTC can go over a bridge and land on Ethereum but security levels of the two networks are not supposed to be equal.  But Ia m sure Ren has made models of BTC and Eth networks first (standard), then has tried to connect them together (adaptor).

**mohseng** 11:38
Ultimately, it's the user who decides whether to use the bridge/adaptor or not but we can also provide metric related to the security levels of origin/destination L2 network to help them with the decision.

**.vbuterin** 22:37
optimistic or ZK?

**.vbuterin** 22:37
I think with optimistic rollups anything like that becomes extremely hard

**.vbuterin** 22:37
well, ok, not impossible

**.vbuterin** 22:37
In earlier ethereum scaling research I had this idea of "conditional states"

**.vbuterin** 22:38
For example, let's say there is a contract A, and then there's a message B coming from another rollup, and the proof of B is rooted in R, a claimed state root from that rollup

**.vbuterin** 22:39
And message B is sent to contract A, and would have the consequence of sending 10 eth to some address (assume contract A has 50 eth before)

**.vbuterin** 22:39
Before, the state of A would be {balance: 50 ETH}

**.vbuterin** 22:39
After, the state of A would be {R is correct: {balance: 40 ETH}, R is incorrect: {balance: 50 ETH}}

**.vbuterin** 22:40
And then let's say within A's rollup, I make a transaction that causes A to send 42 ETH to K, which would fail completely if its balance is too low

**.vbuterin** 22:40
the state of A would be {R is correct: {balance: 40 ETH}, R is incorrect: {balance: 8 ETH}}

**.vbuterin** 22:41
And the state of K would be {R is correct: {balance: 0 ETH}, R is incorrect: {balance: 42 ETH}}

**.vbuterin** 22:41
And so on

**.vbuterin** 22:41
Then you would have a delayed process

**.vbuterin** 22:41
that "collapses the superpositions"

**.vbuterin** 22:42
This process would be delayed by >1 week and would turn these conditional states back into regular states based on which condition passed

**.vbuterin** 22:42
The main challenge in this whole kind of architecture is what language to create for conditional states to prevent the number of conditional states and especially the effort to keep them all updated from growing exponentially

**roboteddy** 23:45
interesting! thanks for describing. what about for zk rollups?

**.vbuterin** 23:57
In that case it's easier!

**.vbuterin** 23:57
You could even design zk rollups around the possibility of making atomic blocks

**.vbuterin** 23:57
Or you could use the same design as above but it would be much more tractable because the cleanup process would only have a delay of 1 block instead of 1 week


### 2021-05-04

**roboteddy** 00:07
like so?:

contract A could receive a message B from another rollup which includes a zk proof of correctness; A could check this proof and then continue executing.

if the message B isn't received within a certain time period or lacks a valid proof, then A could revert. it seems like perhaps this would require A to be able to save/restore a continuation.

also, a malfeasant operator of B's rollup could decide to artificially delay inclusion to cause A to revert (if it were profitable for someone if the revert were to occur, they could bribe the operator). potentially rollup operators could have a bond that gets slashed if someone offers proof that a message return took longer than some bound.

**roboteddy** 00:26
(for anyone following the discussion: it looks like vbuterin describes the conditional states idea here https://www.youtube.com/watch?v=mOm47gBMfg8&t=1578s — in that talk it's being applied to cross-shard communication but same principle I suppose between L2s)


### 2021-05-15

**tes1207** 19:38
For zkroolups, there's someone who submits the batches to the mainnet. What prevents it from submitting conflicting information?

For example, A has 10 eth in the zkrollup smart contract. A signs two transactions A -> B 10 eth, A -> C 10 eth, what if two zkrollup batches with these conflicting transactions separately are sent out simultaneously?


### 2021-05-17

**pepesza.eth** 09:06
If both proofs are correct, than in most generic case (lack of nonces etc) one of them will get mined, other one will be considered to be building on wrong state hash.

**treyzania** 17:24
^ the other one should just revert


### 2021-05-26

**odyslam** 20:20
Hey everyone, given that ZKrollups (e.g zksync) are progressing towards a generic EVM implementation, what's the use-case of optimistic rollups? I thought it was about time-to-market, but this seems not to be the case


### 2021-05-27

**sky.cactus** 03:23
Building zkRollups is *way* harder than building optimistic rollups.  Just because we see a very simple eth/token transfer zkRollup doesn't mean someone can build something like Augur or Maker on a zkRollup sidechain in a reasonable amount of time.

**odyslam** 04:23
That makes sense, so i's still the same premise, even though progress is being made. Still I can't warp my head around starting a company (optimistic that is) with a timeframe of a couple of years at best, until you get obsoleted tech. I know that I am oversimpliyfing it. 

thanks for the answer Micah, awesome bowtie 😅

**sky.cactus** 04:44
You are running into the Singularity problem.  As the singularity approaches, the time between new tech showing up and tech becoming obsolete shrinks.  I actually have this same problem in a number of different industries right now.

**sky.cactus** 04:45
For example, I want to get into Controlled Environment Agriculture, but I also know that yeast/vat grown food is right around the corner and will potentially drive traditional agriculture out of business.

**sky.cactus** 04:45
Same with construction (advances in large scale 3D printing and materials science obsoletes stuff extremely fast).

**sky.cactus** 04:47
Also starting to show up in medicine.  There are gene therapies available today that you can get to increase your fitness (evolutionary use of the term), but they are quite expensive.  Chance are good that in a few years the cost of them will be a fraction of what they are today, so it is hard to judge when the "right" time to get them is.  Also with eye care, I could get LASIK today to fix my decaying vision, but I know that we are a short number of years away from far more advanced rejuvenation techniques (already tested in animal models).

**sky.cactus** 04:47
(I'll stop the list here as I am getting off-topic for L2)

**cf0009** 09:46
Since statelessness is coming to Ethereum at some point (and as <@!273808422753796097> suggests let's put all the old data on the Graph), wouldn't it make more sense for L2's to batch their data to the Graph instead of 'data shards'?

**tombrandstarkware** 11:26
I think this statement is incorrect -
There's already dYdX's ZK-rollup running today on Mainnet. I would argue the complexity of their application is at least on par with Augur/Maker. Furthermore, StarkNet Alpha is coming out to the public early next month (June) - it will allow anyone to write StarkNet contracts, which are very similar to Solidity contracts, deploy and run them (send transactions). The execution of those transactions will be proven and verified on L1.

**.vbuterin** 14:11
The Graph does not guarantee consensus on data availability

**.vbuterin** 14:12
You need a very specific property for the layer that you publish L2 data to, and it's stronger than just "you can usually fetch it"

**.vbuterin** 14:12
It's "you can _definitely_ fetch it, and even attackers publishing data have no way to generate an edge case where the data appears fetchable but is then unfetchable"

**.vbuterin** 14:13
And also "you can definitely determine that you know ALL the data that was successfully published that meets some criteria"

**.vbuterin** 14:13
Blockchains meet these properties, simple decentralized storage platforms do not

**cf0009** 14:37
I see! Thanks!


### 2021-05-28

**federicov** 13:09
What are the security issues related to the layer 2 application (over the less decentralization)? And if there're issues (for example a conflicting transaction) how can the Ethereum mainnet be safe and check all those blocks without losing part of its scalability?

**odyslam** 14:53
Thanks for that info! I didn't know, will def check them out

**odyslam** 14:54
Just to build on the previous message, their layer2 is actually an integration with Starkware,


### 2021-05-29

**_hk786** 14:52
Any thoughts if there are potential use-cases of Kleros in an OR centered world where economic game-theoretic proofs have to be sent on-chain. The dispute resolution could be decentralized and incentivized by PNK?
I was reading their roadmap and got intrigued as ORs could benefit from it maybe.

**odyslam** 15:38
Interesting layer 2 solution from the Urbit team. Legit solution or another case of NIHS?
https://urbit.org/blog/rollups/#rollers

**odyslam** 15:39
Here is the somewhat more technical RFC: https://18108973658826589741.googlegroups.com/attach/31d6ad2570085/naive-for-martians.txt?part=0.1&view=1&vt=ANaJVrH6aY5yAzo7Cn5nmkQeYpApODBgc9t97sTuROQraxsV-23NDGqp1xV0BLidm9uRfuW1eHMfMTkyuc17dM_qiAH0z6tbuq69pKl0_dMDVPwbZ8h5gXw

**odyslam** 15:39
It's called "naive rollups"


### 2021-06-04

**roboteddy** 18:08
Probably not: disagreements in an OR are rare in that they’re fully specified and completely technical, so they can be adjudicated automatically by code. Introducing coin voting like on Kleros would add centralization risk for no apparent benefit.

**lightclient** 18:13
rollup upgrades are already fully centralized, so any decentralization of that could be beneficial

**sky.cactus** 18:17
Why are rollup upgrades centralized?

**sky.cactus** 18:18
Any rollup that can be centrally upgraded I argue is not censorship resistant or trustless at all and should be treated about the same as a centralized side-chain.

**sky.cactus** 18:18
Or maybe a "beta test" of an *actual* rollup.

**lightclient** 18:22
agreed - they are generally beta-tests of actually rollups

**lightclient** 18:22
i think Fuel is the only rollup that doesn't have centralized upgradability

**lightclient** 18:23
but it's not immediately clear how to decentralize a rollup upgrade process (i think optimistic rollups are the main concern, and possibly optimism is the most concerning because of how tight it's reliance on the exact implementation of the EVM is)

**sky.cactus** 18:24
You don't.  You do migrations.

**sky.cactus** 18:24
I really wish people would just design for migrations instead of trying to avoid them.

**lightclient** 18:24
how do you migrate optimism?

**sky.cactus** 18:25
You spin up a new chain that is better and tell people "hey, come play in this new better sandbox".

**lightclient** 18:25
all the L1 assets have to be owned by certain implementation or a proxy

**sky.cactus** 18:25
Just like Uniswap v1 => Uniswap v2 => Uniswap v3.

**lightclient** 18:25
but you have to have someone turn off optimism v1 because it may no longer be secure after a hard fork

**sky.cactus** 18:25
There might be mechanisms for building L2=>L2 transfers, which would help reduce the cost of such a migration.

**sky.cactus** 18:26
Not with a migration strategy.

**sky.cactus** 18:26
Optimism v1 keeps running forever, just like Uniswap v1.

**sky.cactus** 18:26
Optimism v2 is a new separate thing that people can *choose* to use if they like.

**sky.cactus** 18:26
To do so, you migrate to it just like you would migrate from Optimism => Arbitrum.

**lightclient** 18:26
if you don't do that, an evm change may make it possible to submit transitions that can no longer have valid fraud proofs constructed

**sky.cactus** 18:27
It worries me greatly that people are building these L2 solutions under the assumption that upgradability is a thing they can do.

**sky.cactus** 18:27
This is a good point, but I don't think in favor of L2 upgradability.  Instead, I think this is a point in favor of EVM versioning.

**lightclient** 18:28
some things can't be versioned though, like gas price changes for security

**sky.cactus** 18:28
We need strong guarantees of EVM opcode stability over time while simultaneously allowing us to iterate on the EVM more freely.

**sky.cactus** 18:28
L2 proofs should be designed to not be highly dependent on gas costs remaining stable.

**sky.cactus** 18:28
While I understand that at the extreme there are no guarantees, it is unlikely we'll make the `ADD` opcode cost 5,000,000 gas (as an example).

**sky.cactus** 18:29
That is, I think as long as the L2 is far enough below the gas limit and isn't doing anything crazy we should be OK.

**lightclient** 18:29
sure, fully agree that the migration strategy is preferable to the upgrade strategy

**sky.cactus** 18:29
Also, allowing validation to occur across multiple blocks helps.

**lightclient** 18:30
but validation across multiple blocks can blow up the finalization time 😦

**sky.cactus** 18:30
Yeah, certainly.

**sky.cactus** 18:30
We should definitely switch to zkRollups ASAP.  😉

**lightclient** 18:32
[attachment: ARQnUcBrHVZsAAAAAElFTkSuQmCC.png]

**lightclient** 18:33
i'm a midwit

**sky.cactus** 18:35
IIUC, proof generation costs are going down pretty rapidly.  Also, my response was mostly tongue in cheek.

**lightclient** 19:18
mine too 😄

**_hk786** 19:45
Do you think data availability layers help in the process?

**sky.cactus** 19:50
In which process?


### 2021-06-05

**Deleted User** 08:39
low time preference. you may have to wait months for settlement in **worst case** scenarios. It will suck but compare it with traditional courts which take months and years to settle in **best case** scenarios.


### 2021-06-21

**Deleted User** 17:34
this doesn't apply to zk rollups, right?


### 2021-06-23

**Deleted User** 22:16
As far as i understand you cant really lose any funds locked in layer1 to a zkrollup.. But the rollup can still corrupt afaik(from malicious validator, fatal bug, or whatever) and then everyone will want to move their money elsewhere and that will take time depending on how many users was on the rollup because the base layer will be flooded with transactions. Thats as far as i understand.


### 2021-06-24

**0x6c** 17:20
can a smart contract support asymmetric key exchanges?

**0x6c** 17:20
i.e. implement a handshake at the start of any sequence, to enable privacy?

**0x6c** 17:21
or is that an unfeasonably expensive amount of computation or something?

**0x6c** 17:22
https://blog.nucypher.com/bringing-privacy-to-smart-contracts-is-nontrivial/

**0x6c** 17:22
looks like a good writeup

**pipermerriam** 17:23
In general it isn't simple for a smart contract to "keep secrets".

**0x6c** 17:23
because any private keys it would generate would be visible to all?

**pipermerriam** 17:24
Yes, anything that a smart contract does is "visible" and thus, the only way that I'm aware for them to have a secret is using "math magic" (snarky stuff, homomorphic encryption, etc), which are all complex topics.

**0x6c** 17:26
but perhaps not an intractable problem, if such complex solutions work

**0x6c** 17:26
i guess i've got some reading to do on math magic. thanks


### 2021-06-25

**sky.cactus** 05:05
You are in for a *lot* of reading.  The things Piper listed are bleeding edge mathematics, stuff that is actively researched and only recently "discovered" or "solved" (both of those words are fuzzy).


### 2021-06-26

**liberosist** 06:10
I'm reminded of this post: https://ethresear.ch/t/bitcoin-cash-a-short-term-data-availability-layer-for-ethereum/5735

It seems to me like Solana is offering dirt cheap data availability (no concrete figures but seems quite negligible given their obscene state growth: feel free to add numbers), subsidized by VCs pouring in hundreds of millions. Should certainly have backup committees (or even a backup consensus mechanism) in case Solana fails, but why should a validium not leverage this? You could probably do Solana-like throughput while being more secure than Solana native smart contracts given state root transitions proved to Ethereum. Building in forward compatibility to Ethereum data shards as a bonus. Of course, we have to get to ZK rollups first and saturate that.

Celestia is also pretty interesting, definitely paying attention to a new breed of L1s that are focused on data availability


### 2021-06-28

**mightypenguin** 14:07
I think the original paper was a proof of concept for interest sake.
We probably don't want to have a dependency on another chain like this.
Solana is also more centralized than BCH as well.
If we would have to engineer a fallback before doing this, that means you have 2x the work and you have to somehow be sure that your fallback will work when not using it.


### 2021-07-01

**ghosts_in_the_code** 08:02
zksync has a bunch of posts on how theyre planning to do validium, theyre likely gonna launch a token and PoS chain for data availability

**ghosts_in_the_code** 08:03
better than solana for specified reasons^


### 2021-07-09

**ghosts_in_the_code** 08:44
wrong server


### 2021-07-15

**chappie1362** 17:21
My start-up wrote this article I would love to hear what you guys think https://neonapp.com/blog/ethereum-s-too-expensive-to-use-here-s-how-i-dealt-with-it


### 2021-08-02

**0xmiddy** 23:01
Is there a chance Layer 2s are effective enough at reducing gas fees that Eth does not become deflationary after the Merge?


### 2021-08-03

**sky.cactus** 08:39
It depends entirely on usage demands.  It is possible that no matter how much "scaling" we add, there will always be more latent demand waiting to use more blockspace.

**sky.cactus** 08:40
We have seen this with hard drive capacity, computing power, energy generation, etc. where humanity gets better at producing more of a thing, but at the same time it also demands more of the thing.

**liberosist** 11:58
Possible, I estimate a target of ~20 gwei post-Merge for 0% inflation (better estimates after 1559, observing where the priority:base ratio settles). We've seen these gas prices in the last couple of months when speculative activity subsides. Curiously, the 7D MA gas price bottomed out at around 20 gwei and is on the rise again. 

There could be short periods where we fall below this target, but in the long term there'll very likely be higher demand induced by low fees, as Micah says above. We'll see new usecases and applications emerge on rollups that weren't possible on L1.


### 2021-08-04

**3xmd1559sporebraytondingo** 10:38
Hard to imagine this won't occur in the mid-term: https://en.m.wikipedia.org/wiki/Jevons_paradox

**jordanmmck** 16:51
Can anyone point me to a deep/technical explanation of rollups? I've gone through Vitalik's great post (https://vitalik.ca/general/2021/01/05/rollup.html), but I still have questions. 

Mostly I'm wondering how both ZK and Optimistic rollups work without keeping track of the merkle tree. In both cases the L1 contract does not store the merkle tree which is the state for the rollups, right? So then for ZK do you really just need the root hash, batch, and zk-snark proof to verify that the merkle root provided is correct? Surely you would need the merkle tree? 

And similarly for Optimistic, I don't understand how the fraud proofs work. You provide the batch, which corresponds to a partial merkle tree (right?), and then you need to provide the hashes for the parts of the merkle tree which you did not provide leaves for right? But if that's all you provide, the contract can't know whether one of those hashes you provided (without the child leaves) is correct. You could just put any random hash there?
[attachment: Screen_Shot_2021-08-04_at_9.49.23_AM.png]


### 2021-08-05

**mightypenguin** 16:08
Fee is ~80gwei and we aren't deflationary now. According to ultrasound.Money. We need to be burning >2eth per block. Largely because of mostly empty blocks.

**sky.cactus** 16:50
Not-full blocks are working as intended.

**sky.cactus** 16:50
As of London, we should no longer expect long streams of full blocks, and in fact that would be very surprising and rare.

**mightypenguin** 17:39
There's at least one miner creating fairly empty blocks though... Hopefully not a "protest" of 1559 or intentional.

**liberosist** 20:24
Like I said, post-Merge. Target for 0 inflation pre-Merge is 150+ gwei. 

On a different note, the average block is approximately 50% full, so 1559 is working as intended. The variance between blocks can be smoother, though this may be resolved with more wallets supporting 1559-style transactions and as things settle down. It would be foolish for a miner to deliberately mine an empty block, as they'll lose their revenues to the next miner mining a double sized block. Anyway, off topic for L2...


### 2021-08-06

**sky.cactus** 03:21
The core devs don't target inflation/deflation.  They target appropriate incentive structures.  Given behavior we have seen historically, it is reasonable to expect that these incentives will total to deflationary after proof of stake, but that is just a side effect rather than a target.

**liberosist** 03:44
Just to clarify, I didn't mean any person was targeting anything. Rather, all I meant to communicate was: "inflation will turn 0 at X gas price"

**sky.cactus** 04:15
Yeah, I think inflation is around 0 at 15 nanoeth / gas or less for Proof of Stake.

**sky.cactus** 04:15
While it is well over 100 I think for Proof of Work?

**gwintery** 04:44
depends also on the amount of ETH staked IIRC.

**liberosist** 05:03
At 10M ETH staked, it's indeed ~15 basefee; at 33M it's ~25. With proof-of-work, including beacon chain and uncle rewards, it's ~140 gwei. I'm curious to see where the priority:base ratio settles so we can get better estimates for the actual price users have to pay.

**sky.cactus** 05:10
You should expect it to settle the same place as gasPrice "settled" previously.

**sky.cactus** 05:10
Which means, expect high volatility.  🙂

**liberosist** 05:27
Indeed!


### 2021-08-07

**t0biiiiii** 22:47
Is there a discord server or any other form of forum/chat/whatever dedicated to zero knowledge proofs and zk rollups?

Or if I have questions concerning zks, where would be the best place to ask them?


### 2021-08-09

**themoose5** 00:02
<@!226354724931239936> I know zkSync has a discord channel and the zcash foundation has a discord that has a zero knowledge channel. You might try asking your questions over there!

**themoose5** 00:03
https://discord.gg/hJVYhVTp

**themoose5** 00:03
https://discord.gg/HFy2Kzxf


### 2021-08-10

**norswap** 22:02
Been reading a bit more about layer 2, and something's puzzling to me:

1. The most common reason invoked for not increasing the block size on L1 is "limit state growth".
2. Optimistic rollups have bigger and/or more blocks than L1
3. For each L2 transaction, the sequencer posts compressed transaction data on L1
4. Doesn't this already consume more space on average than L1 transactions? Even for 12-14 bytes/L2-tx, most L1 tx don't allocate new state (or that state is short lived, e.g. acquiring a token before getting rid of it).
5. In order to complete a fraud proof against the rollup, validators (those expected to submit fraud proofs) need to keep the L2 state
6. Because there are more TX/s on L2, this state can in theory grow larger than L1 state fairly quickly, and keep growing, making it hard to validate optimistic rollups with commodity hardware.

What am I missing here? From the above it feels like rollups only solve the scalability issue but only insofar that we have the following properties:

A. We can have more tx/s on L2.
B. Optimistic rollups inherit the finality properties of L1 (once the fraud proof delay is passed)
C. L1 stays easy to validate with commodity hardware.
D. L2 is hard to validate with commodity hardware.

That does feel like a hybrid model where L1 transaction are very secure and L2 are secure as long as the sequencer is trustworthy and/or there are trustworthy validators, but it's hard for plain Joe to check that (essentially the it's the Solana/Polygon/BSC model + "more decentralized" ETH-L1 finality guarantees).

I guess it's better to have the choice, but that's not how these rollups are sold/presented. Unless (hopefully) I'm missing something?


### 2021-08-11

**potuz** 00:55
I got to the very same conclusion as you except the point on hardware: it seems I can validate on Cartesi on a raspberry pi 2b, and I can't on ETH mainnet with the same hardware

**sky.cactus** 03:05
Not everyone needs to be on the same L2.

**sky.cactus** 03:05
You can have an L2 just for Uniswap, for example, and only people who care about Uniswap would need to sync the Uniswap L2.  People who don't care about Uniswap could ignore it.

**ghosts_in_the_code** 04:10
Rollups can periodically dump their state on L1. Then zkrollups won't require you to trust the sequencer at all. 

But yes there's definitely tradeoffs. I'd still trust "honest 1 of N" for fraud proof with atleast 5x the gas limit I'd trust "honest n of N" to hard fork ethereum. And even 5x scaling is huge.

**Deleted User** 08:07
Does L2 require archival nodes?

**sky.cactus** 08:08
No.

**norswap** 09:53
If L2 overtakes L1 that's 40GB of state to dump 😅

**norswap** 09:55
In a sense yes, you need to see all to  tx to rebuild the state if you don't use another form of state sync (which you can verify with the state root posted on L1). Getting the whole history is the gurantee you can get the state even if nobody will send it to you. But you can use L1 archive nodes for this purpose

**norswap** 09:57
Of course! But that's not where the big names in the field are at.

**sky.cactus** 10:06
Archive node != history.

**sky.cactus** 10:06
A full node (often/usually) has full history, which is all you need.

**norswap** 10:21
What does the archive node have that the full node doesn't? Or is the archive node just a full node that distributes its history?

**ghosts_in_the_code** 10:28
It'll be less with proper state management that can be implemented on L2. 1 million users' each with 20 integer balances is like 80 MB

**ghosts_in_the_code** 10:29
Idk if feasible

**ghosts_in_the_code** 10:29
Just idea

**potuz** 10:29
Archive node holds the state values of all contracts at all history. I don't think full nodes have this

**norswap** 10:52
There's a lot more to stats than just balances though. Also most L2 want to run the EVM meaning state compression techniques that work for them work for L1 too (like storing the balance on 8 bytes instead of 32 as you suggest)

**norswap** 10:53
I would expect that to be a very negligible quantity

**ghosts_in_the_code** 11:33
Yup EVM can implement BLS and state expiry and stuff, L2 might get to it first though

**liberosist** 14:53
Also, given rollups always have a failsafe state on L1, they can be a lot more aggressive with state size management tech like state expiry, potentially with shorter expiry periods. It'd be a great place to battle-test state expiry before being implemented on L1. With a sequence of state diffs, you can pretty much reconstruct what you need directly from L1, and with zkRollups these techniques can be further refined. Also, with validity proofs, the burden of users verifying on commodity hardware is eliminated - instead of multiple potential disputers, you just need to have a coordination mechanism for sequencers/provers. Hermez, for example, is using sequencer auctions. It's acceptable for the sequencer/prover to run a high-spec machine in the limited time that it has bid for. (There could be better coordination mechanisms with proof-of-stake, of course.) L1 will reject invalid state transitions, and users can verify valid commitments directly from L1. You'll see techniques that'll enable them to directly operate over L1. (See: https://ethresear.ch/t/future-proof-shard-and-history-access-precompiles/9781). Finally, there'll always be a withdrawal mechanism from L1 - hopefully we see light withdrawals with zkRs. Each rollup can go much further than any L1 can securely, and there can be multiple rollups over L1. 

What's the other option? You get Solana, which in less than a year it's already impossible to sync a full node from genesis, so you have to rely on snapshots from Solana Labs - a centralized entity. Rollups may run in the same problem as Solana, sure, but you can construct a snapshot from Ethereum - a decentralized network. Not to mention I expect rollups, as mentioned above, to implement better state size management techniques, rather relying on sheer brute force like Solana does.


### 2021-08-12

**mightypenguin** 15:27
Is there a comparison of L2 vs Eth2 Shard? Seems like there's a good number of similarities.

**jadler2664** 23:52
> Optimistic rollups have bigger and/or more blocks than L1
Where did you hear that? This is absolutely not a requirement for an optimistic rollup. See this talk from the creator of optimistic rollups: https://www.youtube.com/watch?v=l4jccXoqLGM

**jadler2664** 23:54
> Each rollup can go much further than any L1 can securely
This is incorrect. See https://twitter.com/_prestwich/status/1288200682340679680


### 2021-08-13

**liberosist** 05:26
Rollups - particularly zkRs - have much weaker security (edit, to clarify: honesty/trust) assumptions than L1s, and *can* thus scale farther. Optimism, Matter Labs and Offchain Labs have clearly announced that they intend to scale past L1 over time. Whether this is a good idea or not - and I'm well aware of your opinion on the matter - is a different matter, but we *will* see rollups scale past L1's ~1.1M gas/second limit. 

I'm intrigued to see Fuel's approach with UTXOs, though!

**sky.cactus** 05:33
Do you mean optimistic rollups?

**sky.cactus** 05:33
zkRollups are generally considered to be significantly better (security wise) than optimistic rollups.

**liberosist** 05:37
Sure, which is what I meant by "(particularly zkRs)"

**sky.cactus** 05:41
> Rollups - particularly zkRs - have much **weaker** security assumptions

**sky.cactus** 05:42
A more accurate statement would be:
> Rollups - particularly **optimistic rollups** - have much weaker security assumptions

**sky.cactus** 05:42
L1 > zkR > OR

**sky.cactus** 05:47
zkR security assumptions are fairly close to L1 security assumptions I believe.

**liberosist** 05:47
There's no doubt that L1 has the highest security, followed by zkR, followed by OR 

What I meant was probably "safety assumption", or "trust assumption" - feel free to correct the semantics here. Which is to say, L1s require a N/2 of N, ORs 1 of N as you still need one honest validator, zkRs can eventually get to negligible of N

**sky.cactus** 05:48
I don't think zkRollups need an honest validator?

**sky.cactus** 05:48
IIUC, the proof is validated on Ethereum, and it is either valid or invalid.  There is no possibility for someone submitting a fraudulent proof to L1 in a zkR.

**sky.cactus** 05:49
With an OR, you *do* need at least one person validating the submitting assertions to L1 and then that person must submit a fraud proof within the withdraw window.

**liberosist** 05:49
Exactly what I meant! ORs require one honest validator, zkRs require none, so the burden of having multiple users verifying full nodes on commodity hardware is mitigated, hence the argument that we can't scale farther than L1 doesn't really apply.

**sky.cactus** 05:50
Oooh, I see.  You are trying to say that Rollups require lower assumptions about the honesty of ecosystem participants than L1 .

**liberosist** 05:51
Exactly, apologies if the semantics are confusing

**sky.cactus** 05:51
This has the one major caveat that they still require all of the honesty of the L1 participants as required by the L1 they are bound to.

**liberosist** 05:52
That is quite true, but L1 does not need to run rollups' full nodes - L1 continues to work with within L1's gas limits.

**liberosist** 06:07
On a practical note, I see there's at least 3 liquidity bridges available on Arbitrum One at launch - Hop, Connext, and Celer cBridge (possibly also Biconomy if their solution is ready), presumably with many liquidity providers. At the very least, they are required to watch and verify there's no fraud before accepting withdrawals. I'm not trying to say that optimistic rollups should go all out, they'll obviously have their throughput/gas (added a clarification here) limits - just that these limits can be higher than L1. With zkRs, these limits can be higher still. Once all of these are saturated, we always have multiple rollups.

**sky.cactus** 06:12
It is not possible to have higher security on L2 than L1, as L2 depends fully on L1 security.  If L1 security is compromised, so is L2 security.

**sky.cactus** 06:13
Or do you mean "limits" as in throughput has potential to be higher than L1?

**liberosist** 06:16
Exactly this, as per the theme of the conversation started by norswap

**norswap** 15:08
I guess it's not a requirement indeed. But I don't think people are making / are very excited about rollups whose throughput does not exceed that of the main chain.

**norswap** 15:12
I was thinking about this some more.
Has there been any thinking around the idea of jettisonable rollups?
Like you'd have a high throughput L2 chain, but after the state has grown consequently, you'd (a) start a new rollup and (b) considerably increase the transaction costs on the older rollup, incentivizing migration.
Some standardized migration procedure might help.
If the rollup is optimistic, you'd also want to forcefully shut it down at some point before there stops being enough actors validating it.

**sky.cactus** 17:33
I would be generally fine with rollups that had a similar throughput of Ethereum.

**sky.cactus** 17:34
Mainly because I don't want to throw away too much security (like data availability guarantees) while I would like to achieve some scaling.

**liberosist** 19:00
I had mentioned this earlier - the solution is implementing state expiry on rollups. It can work very much like the state expiry proposals for Ethereum, with some tweaks given the infrastructure for expired state already exists in compressed form on L1!

**jadler2664** 19:05
A proposal in the same vein: https://ethresear.ch/t/trustless-two-way-bridges-with-side-chains-by-halting/5728

**norswap** 23:42
Not sure what you mean by "exists in compressed form on L1" here?
But yes, I guess the proposed state expiry on rollups would actually work just as well!


### 2021-08-14

**liberosist** 04:01
When an L1 implements state expiry, they have to build new infrastructure to host expired state (or use existing solutions), develop UX so users can revive etc. They have to be much more conservative as a result. With rollups, you can be more creative and aggressive (especially with zkRs) with state expiry as this infrastructure already exists on L1.

**liberosist** 04:03
Quoting Vitalik from here: https://ethresear.ch/t/efficient-unassisted-exit-witness-generation-from-rollups/7776 

> A rollup with some state clearing procedure (rent or otherwise) to allow a fixed state size could also require batches to provide on-chain specific accounts (eg. if the state size is D, the k mod D'th account in the state would be published as part of the k'th batch). This ensures that clients looking to withdraw would only need to go back a finite amount of time in history. Alternatively, the state clearing procedure may well explicitly require state objects to be “poked” once every eg. 6 months to remain part of the state; in that case, we get this benefit “for free” already and there’s no need for an extra procedure to deliberately walk through and re-publish accounts from the state.

**ghosts_in_the_code** 07:04
Will rollup means ethereum block size in bytes increases from 75 KB to ~1 MB? cause 16 gas per byte calldata

**ghosts_in_the_code** 07:05
(if rollups get full blocks)

**norswap** 17:36
So if I'm understanding it right: you don't need to care about state recovery as much because since all L2 transactions are posted on L1, you can always rebuild the state there?

**norswap** 17:40
I guess it could increase, but why would it go x13 (or was it supposed to be x16?)

**ghosts_in_the_code** 17:43
storing in calldata costs 16 gas per byte, current gaslimit is 15 mil

**ghosts_in_the_code** 17:43
well ok 30 mil with 50% full on average

**norswap** 17:54
there are still gas costs with rollups! base transaction cost is 21k, and writing a new storage slot (32 bytes) is 20k
most of the calldate will be transaction data that needs to be written in the state, so the SSTORE cost will dominate

**ghosts_in_the_code** 17:55
L1 state?

**ghosts_in_the_code** 17:55
why sstore

**norswap** 17:56
yep! SSTORE is the opcode to write a slot to the state, which cost 20k when touching 0-ed state

**ghosts_in_the_code** 17:56
where does L2 use that

**norswap** 17:57
When the rollup submits a batch on L1, to write to the L1 state

**ghosts_in_the_code** 17:57
I thought they only write in calldata not state

**norswap** 17:59
My understanding is that they write the transactions to the state. I'm not 100% positive why that's required though (because you could merkleize the transaction in a batch and only post the merkle root, then require Merkle proofs when doing a fraud proof)

**liberosist** 19:05
I wouldn't say it's not caring; rather you have more options and flexibility for designing state expiry solutions for rollups. It'll be interesting to see how rollup developers innovate with state size management over the coming years.

**liberosist** 19:09
I believe this is correct, if a target 15M block was calldata and nothing else it'd be ~915 kB

**ghosts_in_the_code** 19:26
So higher bandwidth consumption?


### 2021-08-16

**_tonysun** 22:01
As a developing company: Is there any reason/advantage to use optimistic rollups instead of zkrollups other then reduced technical complexity?


### 2021-08-17

**sky.cactus** 03:33
zkRollups are strictly better with the exception of:
1. Technical complexity.
2. Computational costs.

**sky.cactus** 03:33
Generating zkProofs can be expensive.  This isn't necessarily a blocker, but something to keep in mind.


### 2021-08-26

**hikariws** 01:08
is it possible to run L2 nodes as it is for main blockchain networks? or are L2 blocks generated by a centralized server?

**potuz** 07:48
This varies from l2 network to l2 network. You can currently run nodes from a few of them, mostly in testnets. One way of centralization is to have a single sequencer dictating who can propose blocks.

**hikariws** 13:07
cool! tnx

**hikariws** 13:08
so, L2 is in general a network more centralized than L1, but that also uses blockchain to store the data?

**hikariws** 13:09
sidechains are independent and just have atomic swap with mainchain, while rollups eventually submit their transactions  to mainchain, when those transactions become definitive?

**hikariws** 13:10
rollups are more centralized than L1, but are more transparent than off-chain centralized services because their transactions are public to be validated?


### 2021-08-27

**ghosts_in_the_code** 03:31
rollups cant steal your funds even if the L2 block producers want to

**ghosts_in_the_code** 03:31
even if theyre centralised

**ghosts_in_the_code** 03:32
sidechains can, if the assets are coming through a bridge (for instance majority of avalanche or polygon validators can steal ethereum assets on their chain)

**hikariws** 03:33
yeah I had read a bit about it

**hikariws** 03:34
but can't the rollup smartcontract transfer its funds to a hacker?

**sky.cactus** 03:38
A lot of things advertising as L2 are really just centralized side chains.  Some of them have potential to be trustless rollups one day, but I think there is only one launched L2 solution that is *actually* censorship resistant and trustless at the moment.

**hikariws** 03:38
which is it?

**sky.cactus** 03:38
Loopring allegedly.  https://l2beat.com/projects/loopring/

**hikariws** 03:42
interesting, I hadn't heard of them

**sky.cactus** 04:02
Fuel may also be not terrible.

**ghosts_in_the_code** 04:24
wait how is loopring censorship resistant?

**ghosts_in_the_code** 04:24
its single centralised operator afaik

**ghosts_in_the_code** 04:26
nope

**sky.cactus** 04:27
If they censor *anyone's* transactions, the whole system will shutdown.

**sky.cactus** 04:28
At least, that is how I understand it.

**sky.cactus** 04:28
I consider this to be reasonably strong censorship resistance, as it means the whole system is running without censorship, or the system is turned off.  There is no middle ground where some people are censored.

**ghosts_in_the_code** 04:28
can I read more on this?

**sky.cactus** 04:29
The reason I think this is a reasonably good design is because censorship, historically, almost always starts with something small and then escalates over time.  People are far more opposed to censorship when it is "censor all the things" at once.

**sky.cactus** 04:29
https://github.com/Loopring/protocols/blob/adc95a13ab4d84ff50a99f601ba1c6b5add7e411/packages/loopring_v3/DESIGN.md#forced-request-handling

**sky.cactus** 04:29
Though, I suppose only withdraws are censorship resistant.

**sky.cactus** 04:29
So it isn't great.  Still better than everything else on the market, sadly.  😢

**sky.cactus** 04:29
Design wise, it is certainly possible to do much better.  Just no one has yet.

**ghosts_in_the_code** 04:30
nice, is this implemented though?

**ghosts_in_the_code** 04:30
any rollup has censor-resistant withdraws, question is for deposit and activity in the rollup imo

**sky.cactus** 04:31
I believe so.  Note: I am trusting L2Beat here, they do a pretty good job in my experience of honestly listing the *current* state of systems, rather than the hypothetical future state.

**sky.cactus** 04:31
I wish this were true.

**sky.cactus** 04:31
Most L2 rollups right now are fully centralized and trusted.

**ghosts_in_the_code** 04:31
does L2beat say loopring has forced tx implemented?

**sky.cactus** 04:31
Upgradable contracts on L1 is the most common.

**sky.cactus** 04:31
[attachment: unknown.png]

**ghosts_in_the_code** 04:32
Okay so this only for withdraws, right?

**ghosts_in_the_code** 04:32
Idk I'd count that as a property of just being a "rollup". And censor-resistant rollup would be a higher bar to clear

**sky.cactus** 04:32
I'm willing to withdraw my "censorship resistant claim".  You are right that withdraw censorship resistance isn't the same as transaction censorship resistance.

**sky.cactus** 04:33
In that case, Loopring is the *only* rollup.  😄

**sky.cactus** 04:33
Maybe Fuel too.

**ghosts_in_the_code** 04:33
Got it

**ghosts_in_the_code** 04:34
arbitrum plans to be censor-resistant, anyone can force tx through

**sky.cactus** 04:34
Maybe Nahmii as well?

**sky.cactus** 04:34
Lots of platforms *plan* to be censorship resistant.

**sky.cactus** 04:34
At this point, I don't trust any platform's future plans to solve really hard problems.

**ghosts_in_the_code** 04:34
they have code implemented

**sky.cactus** 04:34
Either you can solve them at launch, or I'll ignore you until you actually solve them.

**ghosts_in_the_code** 04:35
then you'd have been bearish on ethereum's launch as well :p

**sky.cactus** 04:35
I have always been bearish on Ethereum's Proof of Stake (until recently).

**sky.cactus** 04:35
I used it because of its other properties, not because they "planned to one day solve PoS".

**sky.cactus** 04:36
At this point, Proof of Stake is designed, built, and in the process of going live.  Only reason it is not out yet is because it takes time to change the wheels of a moving bus.

**ghosts_in_the_code** 04:36
plenty of other upgrades (and implicit centralisation by ACD) have happened besides PoS

**ghosts_in_the_code** 04:36
most people find it acceptable tradeoff

**ghosts_in_the_code** 04:36
they may for rollups too

**hikariws** 04:36
why not? what assures the ownership if all money is on a sc?

**sky.cactus** 04:36
I think voluntary upgradability is fine.  What I don't like is forced upgradabality.

**sky.cactus** 04:37
What do you mean?

**ghosts_in_the_code** 04:37
I think optimisim upgrade is voluntary, not sure

**ghosts_in_the_code** 04:37
Idk if I'd call hard forks voluntary, minority forks get rekt but thats separate convo

**sky.cactus** 04:37
I'm pretty sure Optimisim is just a multisig.

**ghosts_in_the_code** 04:37
fine, they *plan* to have voluntary upgrades

**sky.cactus** 04:38
See above about "plans".  😄

**sky.cactus** 04:38
I have seen *way* too many projects fail to follow through with actual decentralization.

**sky.cactus** 04:38
*Very* few actually start centralized and then switch to decentralized.

**ghosts_in_the_code** 04:38
but you are confident ethereum (and core devs) follow through?

**ghosts_in_the_code** 04:38
so then they should design rollups?

**sky.cactus** 04:46
No.  I am only confident in PoS at this point because it is essentially done and we just need to go through the long/slow process of launching on a live network.

**sky.cactus** 04:47
I wasn't confident in PoS prior to this.

**sky.cactus** 04:47
For L2 rollups, they have no excuse of "deploying to a live platform".  They are deploying brand new systems that are starting out broken/worthless (IMO).

**sky.cactus** 04:47
If they had a fully functional system, they could launch that *instead* with equal effort.

**sky.cactus** 04:48
The fact that they are choosing to launch centralized systems implies to me that they don't actually have a fully functional design.

**sky.cactus** 04:48
I think a lot of people think "we have most of a design, we just need to hammer out a couple details", but the devil is in those details and those little details can completely destroy the solution you came up with and may not be fixable with your design.

**sky.cactus** 04:50
I *think* that Arbitrum has a good design, but the fact that they have so far launched only a centralized platform implies to me that they encountered some problems that they cannot trivially solve, and those problems may be incredibly hard or impossible to solve.

**hikariws** 04:51
if a rollup's whole money is on 1 L1 sc, what makes it secure against somebody making that sc into transfering all or most of its funds to his account?

**sky.cactus** 04:52
If the contract is permissionless, then the contract itself can be designed to not allow that.

**sky.cactus** 04:53
Many "L2" systems have permissioned L1 contracts though, which is one of my biggest complaints about stuff that calls itself "L2".

**hikariws** 04:55
I thought the rollup system would call the sc commanding it to execute a withdraw, or the sc would call the rollup system asking if the withdraw is correct

**ghosts_in_the_code** 04:57
*anyone* can call the sc forcing a withdrawal of their own funds

**ghosts_in_the_code** 04:57
and ideally *anyone* can call the sc forcing a tx to be accepted by the rollup and progress the rollup's state

**ghosts_in_the_code** 04:58
although ofc no system yet reaches this ideal, there's no theoretical reason why this cant eventually happen

**hikariws** 04:58
yes, and what protects it from hacking the rollup into allowing a withdraw to a wrong account, or to withdraw to his account more money than he owns on the rollup?

**ghosts_in_the_code** 04:59
the rollup sc checks the contents of the withdraw tx

**hikariws** 04:59
and that content is on the rollup, which is easier to hack than L1

**ghosts_in_the_code** 04:59
content is generatable from content on L1

**ghosts_in_the_code** 05:00
every batch of rollup transactions is published to L1

**hikariws** 05:01
so it's not possible in example for somebody to deposit funds on the sc, do some speculative daytrades and triple that money, then withdraw it?

**ghosts_in_the_code** 05:05
if the trades are genuine it is

**sky.cactus** 05:06
For optimistic rollups, there is a withdraw delay while you wait for someone to submit a fraud proof.

**sky.cactus** 05:06
For zk rollups, withdraws are instant because to withdraw you show up with a proof of your assets.

**hikariws** 05:07
and what stops a hacker from making the rollup see it as genuine?
for optimistic, nobody may verify it in time, or the hacker may DDOS the single verifier who is doing it

**sky.cactus** 05:13
That is why long fraud proof times are necessary and it is recommended that everyone run a fraud checker themselves.

**hikariws** 05:14
hmm got it

**hikariws** 05:15
so if many users themselves run checks and find fraud, they can publish it and profit?

**hikariws** 05:16
how hard and how much is it for an avg blockchain user to run fraud checks?

**ghosts_in_the_code** 05:20
depends on gaslimit of optimistic rollup

**ghosts_in_the_code** 05:20
ideally rollups should keep this low

**hikariws** 05:21
is the fraud check software specific for each rollup?

**ghosts_in_the_code** 05:21
yep

**hikariws** 05:24
maybe they should better promote it so more ppl run it, even if for altruistic reasons

**ghosts_in_the_code** 05:35
first let them launch :p

**hikariws** 05:35
aren't there a few alrdy live?

**ghosts_in_the_code** 05:35
optimistic rollups?

**ghosts_in_the_code** 05:35
I guess only fuel is live and they have zero usage

**ghosts_in_the_code** 05:35
optimism live with just uniswap whitelisted

**ghosts_in_the_code** 05:35
arbitrum not live

**hikariws** 05:36
hmm got it lol

**hikariws** 05:36
is zk rollup fraud check ran by the system itself?

**ghosts_in_the_code** 05:37
yup. batches are only accepted when an L1 smart contract verifies them

**hikariws** 05:37
who pays the gas for it?

**ghosts_in_the_code** 05:38
L2 block producer, right now centralised for most zkrollups

**ghosts_in_the_code** 05:38
users pay this person then this person pays L1

**hikariws** 05:38
cool 🙂

**hikariws** 05:39
so most of them plan to become decentralized by they are running centralized?

**ghosts_in_the_code** 05:40
not really, diversifi and loopring dont have serious plans yet, zk proof generation is expensive

**ghosts_in_the_code** 05:40
zksync plans to decentralise, they havent released too many details though

**hikariws** 05:41
sad

**hikariws** 05:41
gtg sleep see ya

**hikariws** 13:10
so, optimistic rollup with enough amount of independent validators has the same security as zk roolup?

**hikariws** 13:11
if it is, I'd consider optimistic better in security context for having higher decentralization, but there would need some social action to assure enough interest for validating all transactions, potentially without financial reward

**sky.cactus** 13:33
No, zkRollup is better because you don't even need anyone watching.

**sky.cactus** 13:33
zkRollup prevents fraudulent withdraws from ever entering the system in the first place.

**hikariws** 13:34
can we say that optimistic is obsolete then?

**sky.cactus** 13:35
The tech for zkRollups is still in its infancy.  It is very hard to author zkRollups and they are still quite computationally expensive.

**hikariws** 13:37
so in optimistic we rely on some party to validate transactions, and zk has more expensive transactions but assures validation?

**megaman__** 14:05
Whenever we consider a side chain solution, be it polygon or zkRollup, do the data, smart contract state storage, transactions, etc that we perform on the side chain get committed back to the main net on ethereum? If they don’t get merged back, aren’t we actually really just stuck using the side chain because we all the data are only on the side chain for our dapp?

**hikariws** 14:08
it deppends

**hikariws** 14:09
there are some rollup solutions that commit only the hash of the transaction or block so that it becomes assured on L1 that that's the right one

**hikariws** 14:09
some skip transactions and commit only actual data/state

**hikariws** 14:10
I understand that sidechains never commit back to main chain, we have to do some trade between them

**megaman__** 14:19
There is something I don't quite understand. Since the sidechains have their own consensus to ensure the integrity of the transactions within their own chain, why wouldn't it be just a standalone chain and still has to send its hash of transaction back to L1? Also, since it supports everything the L1 does, wouldn't our dapp really is using the sidechain and not so much ethereum anymore? I would imagine that there is no way I can move from, say, polygon back to the mainnet. The users of my dapp will forever need to connect to the polygon network through their metamask to interact with my dapp. In this case, it sounds like I'm really using that sidechain as my main chain and I can almost totally forget about the L1 completely, isn't it?

**hikariws** 14:22
I think sidechains don't commit hash to ETH blockchain

**hikariws** 14:23
if a blockchain is standalone, it'd be a ETH altcoin, or a independent blockchain using the same software with different parameters

**hikariws** 14:24
I understand a sidechain as being able to interact with mainchain more boundly than a altcoin, I think they plan to support transfering NFT back to ETH in the future

**hikariws** 14:25
ETH 2.0 sidechain will have a transaction on beaconchain declaring their creation, and somehow beaconchain will have transactions pointing to their synched blocks too

**megaman__** 14:33
umm... then what exactly do sidechains commit back to the ETH blockchain? i can't quite wrap my mind around this part because many articles mention about committing back "data" to L1 but don't exactly say what data will be committed back. And it doesn't seem like the full smart contract storage data will be committed back too because once we are on the sidechain, our dapp is pretty much tied to using it because those contract storage data will only exist on the sidechain. If so, then what is really being committed back to ethereum's blockchain from the sidechain then?

**hikariws** 14:35
for fungible tokens I think it's a normal atomic swap, for NFT I think smartcontracts on both blockchains interact so that the sidechain NFT is burned and a NFT with exact same data and ID is minted on mainchain

**hikariws** 14:41
is there any advantage of sidechains over rollups specially zk? I can't see any

**megaman__** 14:48
I presume these would be the actions to take place when the user of a dapp clicks on a “withdraw to ethereum” button of sort, right?

**megaman__** 14:50
what about the interval commits done by the side chains though? what are they really committing back to the main net that makes them a side chain and not just an eth alt chain?

**hikariws** 15:13
they only interacting to ETH blockchain and support EVM dapps

**treyzania** 17:39
this is largely correct, the thing that differentiates a sidechain from a standalone blockchain is that there *is* a peg between the sidechain and the "host" chain

**treyzania** 17:41
rollups aren't sidechains because they commit all the data needed to verify state transitions on L1 but with proofs this data can be much more compact and not require actually executing instructions than if the activity actually took place on L1 (unless a fraud game is initiated in an optimistic rollup)

**megaman__** 22:08
thanks! since we are going to primarily be using the side chain as though it’s a standalone chain, I just wonder then why does it still need the peg between it and the host chain? I guess what I’m wondering is since the side chain can really operate as a stand-alone chain with its own consensus, why even bother to commit back to the host chain through the peg?

**treyzania** 22:13
so you can use eth from it

**megaman__** 22:13
when we say _they commit all data needed to verify state transitions_, do we mean every single data transacted on the rollup will be committed back to the main net? 

that would mean all changes to the storage of a smart contract, transactions operated on a smart contract, etc that were done on the rollup will also be reflected on the main net when it commits back? 

in other words, I could find a transaction I did on the rollup on the main net in etherscan, and I can call a function on a smart contract that I deployed on the rollup on the main net and get the latest storage data when it commits back?

**treyzania** 22:14
> do we mean every single data transacted on the rollup will be committed back to the main net? 
data needed to compute those changes is put on L1 as data, yes

**treyzania** 22:15
> could find a transaction I did on the rollup on the main net in etherscan
technically yes, but not easily

**treyzania** 22:17
it *depends* on various factors around the design of the rollup in particular

**megaman__** 22:21
sounds like a transaction may not be able to be found on the main net through etherscan unless we do something more than how we would usually search for transactions on the main net?

what about the smart contracts though? do the smart contracts deployed and interacted on the roll ups get committed back to the main net and we could interact with the smart contracts on the the main net with their latest storage data on the roll ups?

**treyzania** 22:22
> sounds like a transaction may not be able to be found on the main net through etherscan unless we do something more than how we would usually search for transactions on the main net?
so like, you can look at the transactions that interact with the rollup contract and then look at the raw hex in the call to it

**treyzania** 22:22
there's all the data you *technically* need to understand what activity in the rollup is

**treyzania** 22:23
so for a transfer tx in a rollup that can be like 12 bytes, which is where the "constant factor scalability improvement" comes from

**treyzania** 22:25
> [question 2]
for this is depends a little bit more on the rollup in question, but generally the idea is that you can always reconstruct enough state to withdraw your own funds from the rollup with only the data that exists on L1

**treyzania** 22:26
see look at this tx: https://etherscan.io/tx/0xf4847299cb108275917d0dc7a116ec504c8aed0ebc898a04aa54f9d0311bf4e0

**treyzania** 22:26
that's a batch being submitted by the zksync sequencer to the zksync contract (edit: actually I might have been wrong, zksync does a 2-step commit and verify scheme and I linked the verify step, but generally what's here is correct)

**treyzania** 22:29
if you expand the input data section you'll see a load of data, that includes ~~the "compacted" transactions and~~ the proofs

**treyzania** 22:29
here's one of the zksync blocks that was ~~committed to~~***verfied*** in that tx https://zkscan.io/explorer/blocks/24013

**megaman__** 22:51
ohh wow! thanks for those links! gave me a much better idea of how the transactions tie back between the  ethereum blockchain and the one on zkrollups!😀 looks interesting that most of the transactions currently on zksync are mostly just in ETH, GLM and DAI. i would have thought people would use it to transact other tokens too.

**treyzania** 22:54
yeah the whole "if you tried really hard you can figure out what's happening in the rollup" just by looking at L1 is what is meant by "L1 data availability"

**treyzania** 22:54
which is what shards are supposed to help with massively even without having as many execution engines running in those shards

**megaman__** 23:07
it's interesting though. i was trying to flip through several pages of the transactions on zkscan, but i don't really see any transactions to do with contracts, like transactions where perhaps someone calls a particular function on a contract, etc. almost every transactions on zksync are transfers.

**treyzania** 23:08
zksync doesn't have full evm support yet, that's coming later

**treyzania** 23:08
there isn't any fully supported evm compatible rollup deployed on mainnet yet

**treyzania** 23:09
optimism has uniswap enabled iirc, but that's it

**megaman__** 23:14
ohh... based on what seems available just for transactions currently, it does look like it's gonna be very cool when support for evm arrives!

**treyzania** 23:18
transfers are a few other things yeah

**megaman__** 23:19
Thanks <@!129305432891195393> for helping out with my questions!☺️

**mrfwashere** 23:33
hello sir I have a quick question

> the thing that differentiates a sidechain from a standalone blockchain is that there is a peg between the sidechain and the "host" chain

I know people tend to incorrectly refer to polygon/bsc/fantom etc as layer2 or sidechains, and figure they are just their own L1, but what is an example of an actual sidechain?

**treyzania** 23:42
on the Bitcoin side there's Liquid, which uses a trusted 11/15 federation to do consensus and keep the peg in sync

**treyzania** 23:42
is polygon not actually a sidechain?  I thought it was

**treyzania** 23:42
I don't think there's anyone that calls bsc a layer2 though

**mrfwashere** 23:45
> is polygon not actually a sidechain?  I thought it was

not sure, trying to go by your definition 😅 i know theres bridges but i didnt think it was any different from bsc as far as being a separate self contained network

**hikariws** 23:52
I think the definition isn't rock solid yet. I hadn't seen Binance call Binance Chain or BSC as ETH sidechains. I had always seen they call them Binance's own network, with 2 blockchains.

**hikariws** 23:53
Polygon calls it as ETH sidechain, we can transfer ETH to it, we have MATIC com ETH network.

**hikariws** 23:54
I understand that if a blockchain is bound to ETH blockchain and have some begged token, then it may be called a sidechain. But by that definition we could call Binance Chain a sidechain too, they have many tokens pegged to ETH tokens and to other networks too.

**hikariws** 23:55
Maybe a sidechain shouldn't be bound to multiple blockchains, but only to 1.


### 2021-08-28

**hikariws** 00:00
It also seems that Polygon plans to have MATIC blockchain as a mainchain on their network, then add rollups over it. It looks more like marketing, to claim they're gonna support any kind of tech that arises. But maybe they claim to be a sidechain because they support EVM and to call attention from services that are struggling on ETH and don't wanna port to other technology, but in fact they are developing a separated network as Binance is.

**mrfwashere** 00:03
that is just a centralized bridge though isnt it? so would be the same as any other evm clone chain

**hikariws** 00:12
yes

**mrfwashere** 00:13
so i would argue they are all considered sidechains, or none are

**mrfwashere** 00:13
could even say the same for tron but nobody cares about them anymore <:kek:807419463565180969>

**hikariws** 00:13
I hope so 😄

**hikariws** 00:29
is there any ZK live? or are they all on test yet?

**hikariws** 00:40
I see Optimism is finally live, they have Uniswap and Synthetix with almost 10 tokens available

**treyzania** 01:17
zksync has been live for over a year, although it's relatively limited and doesn't have proper evm support

**hikariws** 01:18
what's their URL? what services are running on them?

**treyzania** 01:18
I heard they were going to turn matic *into* some kind of rollup

**treyzania** 01:18
https://zksync.io/ there's a few exchanges that apparently support withdrawals onto their rollup, and they support minting NFTs and some other things on it

**treyzania** 01:19
"zkevm" support is coming "soon™️" with zksync 2.0

**hikariws** 01:22
it seems very interesting, they should list services running on their system

**treyzania** 02:08
I mean there's a big list of logos on the website

**treyzania** 02:09
but also, it's free software they have no way of knowing unless someone tells them

**hikariws** 02:27
I think those logo are of groups that pointed will use them, not those live

**hikariws** 02:28
with so many networks around, their main site should make some effort to list services that are actually running

**hikariws** 03:23
so, ZkSync and Optimistic are live, and I don't see any info on them for running nodes or validation for their systems

**treyzania** 06:09
zksync is "centralized" at the moment but they only have the power to censor txs, not sure about optimism though

**treyzania** 06:10
go tell them to do that lol

**hikariws** 13:01
yeah 😄

**hikariws** 21:28
what kind of L2 is Immutable X?

**mohseng** 23:02
I don't know but does the new loopring L2 NFT capability do the job of immutable x?


### 2021-08-29

**liberosist** 07:32
Immutable X is currently a validium, with a future upgrade planned to volition 

Validium = Proofs on-chain, data availability off-chain
Volition = Giving users the choice between validium and rollup

**cf0009** 17:50
The optimism sequencer is also centralised. And they’ve promised any profit made during this period of decentralising will go to public goods

**cf0009** 17:53
It actually works pretty well and it’s super fast. The main issue I see with optimism currently is the tx fees. $3 to send usdc is not cheap and there is nothing they can do about it, as they depend on L1

**treyzania** 17:54
Wait really?

**treyzania** 17:54
Why is it so high?

**gwintery** 17:55
Because layer 1 has high fees still

**treyzania** 17:55
Do they need higher overall throughput in order to be able to amortize the costs better?

**hikariws** 17:56
Optimism is the one running Synthetix and Uniswap right?

**cf0009** 17:58
“That's not something we can control. To provide guaranteed availability we have to publish all transaction data on L1. The cheapest way to do this is CALLDATA, but that's still 16 gas per non-zero byte (and 4 per byte that stores zero). That's where most of our transaction cost comes from.”

**cf0009** 17:59
They need lower gas prices on l1

**cf0009** 17:59
Yes

**hikariws** 18:00
but most stuff on them is NFT and they're still even unable to transfer NFT from them to L1, so what data is stored there?

**treyzania** 18:03
how is zksync able to have fees for transfers as low as 0.0000822 eth then?

**treyzania** 18:03
which is ~26 cents

**treyzania** 18:05
I understand how the L1 gas costs are the limiting factor here but then does optimism use a less efficient L1 representation for transfers?

**ghosts_in_the_code** 18:08
Optimism throughput is being artificially restricted today. Optimism also runs on geth which has limited scalability

**ghosts_in_the_code** 18:09
As for data representation, ZK rollups are capable of fundamnetally better ways of compressing data than naive ORU

**hikariws** 18:11
:-x


### 2021-08-30

**sky.cactus** 05:12
I believe zkSync contracts are upgradable, so they can steal everything.

**sky.cactus** 05:13
As are optimism contracts IIRC.

**liberosist** 14:18
I do like that zkSync's contracts are time-locked, so even if the multi-sig (reputable people from the Ethereum ecosystem) are compromised, you still have an exit window. I believe this is an acceptable solution at this early stage, and wish Optimism, Arbitrum and others would do the same.

**sky.cactus** 15:10
Do you or anyone you know audit zkSync contracts on a regular basis to make sure no one is upgrading, and that no upgrades are malicious?

**axic3354** 15:22
It is strange that zksync does not even emit an event in case of the implementation upgrade, so one must periodically query `getTarget`.

**axic3354** 15:22
At least tokens like USDC have an event: https://dune.xyz/queries/97930/196681

**axic3354** 15:26
(The implementation may emit an event, but the main proxy isn't.)

**liberosist** 16:24
No, I don't, I just use zkSync for quick payments. IIRC, there are 15 reputable people (all of whom are doxxed) on zkSync's multi-sig, and you need at least 8 of them to sign for the longest timelock. 

Obviously, this is a very imperfect solution, but I personally prefer it to having a completely centralized upgradability. Of course, I'd like to see immutable contracts, and they'll get there, but this is an understandable intermediate step.

**sky.cactus** 16:27
I agree it is better than no timelock.  I just argue that it doesn't offer that much over a multisig without a timelock if there aren't easy-to-use and censorship resistant tools for monitoring the timelock by end users.

**codeknight** 18:33
Most likely attack vectors involves compromising the multi-sig accounts. A time lock does give the people with the keys some time to notice the attack.

**sky.cactus** 18:50
Assuming they are watching.  🙂


### 2021-09-01

**norswap** 00:38
zk-rollups just need to post zk proofs on L1, not the full list on transaction - this takes (much) less space, hence it's cheaper
on the flip side, zksync todays does not handle Solidity smart contracts (only those written in Zinc, which does not compile to EVM)
zksync 2.0 will enable EVM/Solidity support.

Though it's never going to be a seamless transition for zk-rollups as far as I understand -- a fundamental limitation of the technology is that all loops have to be bounded, i.e. take a compile-time constant number of iterations. This looks like a pretty big limitation in practice, but there might be ways around it?

**treyzania** 00:41
I was more referring to in comparison to optimism's $3 for a transfer, but thanks

**treyzania** 00:41
I know how rollups generally work lol

**norswap** 00:42
Well, it explains the cost -- much less data to be posted on L1 = much less cost.

**albusdompeldorius** 08:25
You still need to publish transaction data for a zk rollup, otherwise users may not be able to reconstruct the rollup state in case the operator disappeared.


### 2021-09-03

**norswap** 14:38
I don't think they do though.
It's not a huge problem, as long as you assume that you're going to have a few validators that are not going to disappear at the same time. Since the state root is posted on L1 they can prove the state they have.

**albusdompeldorius** 15:00
How do you guarantee that the rollup operator makes the state available to the validators though?

**albusdompeldorius** 15:02
I believe what you are describing are called *validiums*.

**treyzania** 15:07
I mean data availability sampling is a thing

**treyzania** 15:08
presumably accepting a batch can require a threshold of the ~~rollup~~validium validators

**treyzania** 15:08
and if the security assumption is that at least one is honest that's *pretty good*

**norswap** 15:15
Ah I see what you mean! That's certainly one issue. One solution would be to layer a PoS + data availability sampling that slashes when not satisfied.

Does anybody knows how this work **in practice** for zksync or starkware? (i.e. how they guarantee (or don't) data availability)

**albusdompeldorius** 15:21
Yeah, I think that's how validiums do it. According to https://l2beat.com/, zksync is a zk-rollup, so on-chain data availability. StarkEx (used by e.g. DeversiFi) is a validium, so has off-chain data availability. There is also StarkNet under development by StarkWare, which is a zk-rollup.

**norswap** 15:52
I'm 99% sure they don't do it. But I'd like someone who actually knows for sure to confirm.

I've read many times that one of the advantages of zk-rollup is that they are less costly because they need to post less data to the chain. If they need to post transaction data to the chain, then they actually need to post more data than optimistic rollups.

I also remember Optimism people saying that the costs of txs in Optimism directly reflects the cost of posting the transaction to calldata. I doubt the zk people are so nice as to bankroll the L1 costs of their chains on behalf of users.

**liberosist** 17:11
zkRs do indeed need to post transaction calldata - however this can be more compressed than ORs as zkRs can skip data only relevant for verification. On the flipside, zkRs have a higher fixed batch cost, but amortized over a number of transactions zkRs do end up cheaper.

StarkEx has both validium and rollup options, dYdX operates as a rollup with full data availability on-chain while the other 3 instances are validiums.

**treyzania** 17:28
zksync posts a lot less data to chain than optimism, which is reflected in the fees

**treyzania** 17:29
they both do post all necessary data to chain though


### 2021-09-04

**hikariws** 13:48
is dxdy running on StarkEx? I thought they were traditional off-chain


### 2021-09-06

**norswap** 00:25
Including data for reconstructing the state? Seems to contradict <@238630472522006528> 's comment above (assuming zksync is within "the 3 other instances")

**treyzania** 02:10
As I understand it it does, yes

**liberosist** 05:09
zkSync is not StarkEx. The "3 other instances" of StarkEx are DeversiFi, Immutable X and Sorare

**ghosts_in_the_code** 08:00
> I'm 99% sure they don't do it.
What is this referring to?

**norswap** 08:15
Ok! So they have techniques to reduce that... I guess they can do a zk-proof of state change. Probably has to be per-batch otherwise you wouldn't gain much compared to just posting the transaction (size-wise)?

If anybody knows of a writeup that does a deep dive into zksync/starkex details, I'd be super interested. I've read such for Optimism & Arbitrum but have yet to come accross one for the zk-rollups.

**treyzania** 08:52
> I guess they can do a zk-proof

that's literally how zk-rollups work, yes

vitalik did a writeup a few months ago on his website

**treyzania** 08:53
https://vitalik.ca/general/2021/01/05/rollup.html

**treyzania** 08:53
fairly thorough despite the title lol

**norswap** 18:17
Yes, put like that 😂 To clarify, I thought they only proved a Merkle root & some extra metadata & not every single state change. But it makes sense!

**norswap** 18:27
I've read that a while back (should have reread!), I was thinking more of something like https://research.paradigm.xyz/optimism but for starkware/zksync

**treyzania** 18:49
my understanding is that by proving that the post-batch merkle root is correct you're *in the process* proving that all the state changes are correct

**treyzania** 18:49
but you can omit all that because the toplevel proof is enough


### 2021-09-08

**norswap** 13:19
You're certainly proving them, but the uncertainty is whether you can reconstruct the state from the proof.

**treyzania** 13:21
That's what rollup *does*

**norswap** 13:22
I don't follow, can you elaborate?

**treyzania** 14:13
L1 data availability

**treyzania** 14:14
oh from the *proof*

**treyzania** 14:14
no the proof is zero-knowlege

**treyzania** 14:14
but for a rollup the public input is indeed committed to on L1 as data and used when verifying the zk proof

**treyzania** 14:25
in a validium the proof proves the state transition but doesn't commit the data on L1 so it's reliant on other mechanisms for users to reconstruct their data


### 2021-09-09

**norswap** 01:52
ok, seems like we're on the same page 🙂


### 2021-09-10

**hughmungus5766** 08:09
Will l2 solutions really be obselete with eth2.0? Lets say sharding,transitioning to PoS, and rollups are achieved, wouldnt l2 solutions provide even higher tps and lower gas fees?

**ghosts_in_the_code** 08:11
L2 = rollups
They're already live
Sharding will take atleast 2 years, it's not guaranteed it's even happening yet.

**hughmungus5766** 08:11
What about eth native rollups?

**ghosts_in_the_code** 08:11
Doesn't look like that's happening anytime soon

**hughmungus5766** 08:12
Yea thats what i thought.

**hughmungus5766** 08:12
Thanks.

**liberosist** 20:02
It's the other way round - rollups obsoleted "Eth 2.0" execution sharding before it even existed for precisely the reason you mention. "Eth 2.0" no longer exists, and Ethereum is going with a rollup-centric roadmap. Sharding on the current roadmap is purely for data availability (what was previously Phase 1) - these data shards will be used to accelerate rollups, you won't be able to do any transactions on them. My speculation is that we'll never see the old fraud-proven execution sharding model (what was previously Phase 2), and instead head straight to zkEVM on L1 in a few years' time.

**treyzania** 20:12
Wait so the preliminary sharding docs in the eth2.0-specs repo is completely outdated now?

**trent_vanepps** 20:25
wut?

if you're replying to "what about eth native rollups" i'm confused

**liberosist** 20:33
The repo called consensus-specs now, and the specs there was always  data sharding (previously Phase 1)

**trent_vanepps** 20:36
i broadly agree that execution is not being pursued, with the caveat of "for now."

roadmaps are flexible, can and do change, as we saw with the merge prioritization

the eth2 deprecated nomenclature wasn't so much linked to rollups, as it was to the desire to unify everthing under the same common scheme, which the merge gives us

**liberosist** 20:41
Fair enough, things can change, and that's why I called it "my speculation"

**treyzania** 21:33
so is sharded execution still probably happening?


### 2021-09-11

**ghosts_in_the_code** 02:51
I thought he meant rollups built by core devs

**trent_vanepps** 19:13
we'll see! stick around for the next 6 months and you'll get a better idea

**trent_vanepps** 19:13
gotcha

**trent_vanepps** 19:13
if that's the case, then no, that won't be happening

**protolambda** 21:44
https://github.com/protolambda/optimistic-brainfuck
Saturday project; wrote optimistic rollup tech for brainfuck (an esolang)


### 2021-09-12

**sky.cactus** 02:55
Is Cairo the only zkSTARK compiler?

**sky.cactus** 04:56
Has anyone come up with any clever solutions to the L2 data availability problem that don't involve putting the data on L1 and don't require a centralized party and don't require building an entire data availability consensus layer?

**albusdompeldorius** 08:29
There are always schemes where each user is responsible for the data availability of their own funds, i.e. plasma, but it is harder to make it more general than for simple payments. I feel that at some point people would have to do the hard work to make dapps that work in this paradigm where there is an explicit owner of each asset.

**sky.cactus** 08:37
I'm okay with explicit personal data ownership.  That doesn't work with a traditional merkle trie design though.

**sky.cactus** 08:37
You can, perhaps, make individual pieces of data per-user, but you can't make the trie itself per user.

**sky.cactus** 08:38
So you still need to make updates to the trie itself publicly available somehow.

**sky.cactus** 08:39
More specifically though, with something like zkRollups, you have the problem of transactions all need to be globally available and agreed upon.  You don't have to actually exocute those transactions, but you still have to replicate them across everyone.

**albusdompeldorius** 08:58
If you have ownership of your own data, you can always rely on exit challenge games, as in Plasma. It also seems you can remove the need for challenge games if you combine plasma with a zk-snark proof of valid state transitions: https://ethresear.ch/t/plasma-snapp-fully-verified-plasma-chain/3391

**sky.cactus** 09:01
It isn't the exit that I worry about, it is the transaction submission itself.

**sky.cactus** 09:01
When 5 users submit a transaction, you need to ensure the body of those 5 transactions are available to everyone or else you can't recreate the L2 state.

**albusdompeldorius** 09:07
Are you talking in the context of plasma, or fully general L2? In plasma, users don't need to recreate the complete state, they only need the merkle proofs of their own funds.

**sky.cactus** 09:08
I'm specifically interested in zkRollup L2 solutions.

**sky.cactus** 09:10
The censorship resistant and permissionless way to build one is to have transactions submitted to L1 for data availability, and then anyone can generate an updated state root and commit it to L1 which would include any L1 exits along the way.

**sky.cactus** 09:11
I would like to try to figure out a way to get the transactions off of L1, but without introducing permissions censorability.

**sky.cactus** 09:11
This may be an impossible problem without building some kind of L2 gossip network and consensus engine though.

**albusdompeldorius** 09:21
Right. I'm thinking that if you want to guarantee that the whole state is available to every user, you need to publish the data to L1, preferable with sharding. But if you make a system where each individual user do not *need* to have the whole state, you don't need to publish the whole state to everyone. This is what Plasma does, where each user only need the proof of their own funds. The problem with such schemes, however, is that it is much harder to make them work for something more general than simple payments, which I believe is the reason that people started to prefer rollups as the short-term scaling solution.

**sky.cactus** 09:31
With plasma, don't you still need data availability for the transactions themselves, just not the state?

**albusdompeldorius** 09:34
No, each user only has the merkle proofs of having recieved their funds. Each user only accepts that they have recieved some funds if they also have the merkle proof of it.

**sky.cactus** 09:35
Ah, I see.

**sky.cactus** 09:35
Yeah, unless that can be generalized I'm not interested in that class of solution.

**albusdompeldorius** 09:46
AFAIK, it is still an open problem exactly how general that class of solutions can be made, and I feel it could be worthwhile to do more research on this. IMO, rollups are the *easy* way out that are useful in the short-term, because you just publish all transactions on-chain instead of doing the hard work of figuring out how to have more granularity on how much data you need to make available to everyone.

**sky.cactus** 09:50
I think zkRollups can be pretty powerful, especially with something like signature aggregation on L1.  It certainly doesn't get us *all the way* to infinite scaling though.

**sky.cactus** 09:50
Data sharding definitely helps, as that gets us 64x (ish) more space on L1 for transactions.

**sky.cactus** 09:52
I wonder if there is anything we can do to further reduce L1 zkRollup transaction submission on layer 1?  Maybe something with inter-transaction warm wallets requiring minimum gas per transaction (<21,000)?

**sky.cactus** 09:52
Hmm, actually, if you handle the payments on L2 you can actually do transaction batching on L1 via a relayer.  One relayer could submit many transactions to L1 with a single L1 transaction and signature, so you amortize the transaction submission costs.

**albusdompeldorius** 09:55
Hmm, isn't that exactly how rollups work? The rollup operator batches many transactions into one L1 transaction?

**sky.cactus** 09:56
I want a permissionless L2, not a permissioned one.

**sky.cactus** 09:57
But yeah, you can do basically the same thing with batching relayers instead of operators.

**sky.cactus** 09:57
Where anyone can be a relayer, no permission required.

**.vbuterin** 09:58
For some use cases, you can do a generic thing where any relayer can just make a state delta along with a ZKP, and the ZKPs are allowed to be recursive, so if you see a set of valid txs whose combined state delta cancels out then they take up 0 bytes in the final delta going on-chain

**sky.cactus** 09:58
I suspect that is a pretty uncommon case (where transactions cancel out).

**.vbuterin** 09:59
right, maybe some DEX stuff

**.vbuterin** 09:59
Realistically I think we're very far from needing such crazy optimizations though

**.vbuterin** 09:59
Right now Optimism and Arbitrum are still soooo far away from even the basic optimizations that get you down to 16 on-chain bytes per tx

**sky.cactus** 10:00
16 bytes + calldata I assume?

**.vbuterin** 10:00
right

**sky.cactus** 10:00
Compressing calldata for anything interesting is hard.

**.vbuterin** 10:00
Though even calldata is super-compressible

**.vbuterin** 10:00
Oh to the contrary, it's really easy, most interesting things waste huge amounts of bytes on zeroes

**.vbuterin** 10:00
😃

**.vbuterin** 10:00
And then you can use a stateful dictionary to capture much of the rest

**.vbuterin** 10:01
("bytes 12...31 are the same as the 15th address referenced in block 87414")

**sky.cactus** 10:01
You still have I believe at least one L1 state update per transaction as well.

**sky.cactus** 10:01
So optimistically, 21,000 + 5000 + misc.

**.vbuterin** 10:01
wait why L1 anything per tx?

**sky.cactus** 10:01
You can aggregate transactions to amortize that 21,000.

**.vbuterin** 10:01
Or do you mean per batch?

**sky.cactus** 10:01
Ah, I guess you can amortize that 5000 across transactions as well.

**sky.cactus** 10:01
🤔

**sky.cactus** 10:02
So the idea here is that with amortization you can get down to compressed-calldata per transaction on L1 (plus some per-block overhead)?

**.vbuterin** 10:02
I think we've all been assuming amortization without even thinking about it all along...

**.vbuterin** 10:02
Right

**.vbuterin** 10:02
Compressed calldata, sender, receiver, value


### 2021-09-13

**liberosist** 08:20
Just thinking out loud: how about something akin to sequencer auctions? Data availability providers bid for slots, put up a bond, are slashed for inactivity / signing invalid data. Fees earned from validiums/volitions and exiting users.

**sky.cactus** 08:58
Proving data availability is hard.  IPFS actually did solve it for certain classes of data availability.

**sky.cactus** 08:58
And the Ethereum R&D teams are in theory trying to solve a similar problem with proof of execution.

**ghosts_in_the_code** 15:02
Does increasing block size + economic incentives for nodes to serve each other data count?

**ghosts_in_the_code** 15:03
Like in arweave

**ghosts_in_the_code** 15:03
https://www.arweave.org/yellow-paper.pdf

**sky.cactus** 15:04
No, that doesn't give any guarantees that data is actually available on the network.

**sky.cactus** 15:04
It just increases the probability that once the data is available it will stay available.

**ghosts_in_the_code** 15:04
okay yes, this is after validators agree to keep it available

**ghosts_in_the_code** 15:05
but bigger blocks
and instead of altruism there's incentives

**treyzania** 15:13
bigger blocks increase the hardware and network requirements to run nodes, meaning fewer people will run them overall

**treyzania** 15:14
There exists a happy space where there's enough capacity for lots of interesting L2s without significantly impacting the average users ability to run a node

**ghosts_in_the_code** 15:14
yes but you only need to trust 1 of N to serve data

**ghosts_in_the_code** 15:14
and with incentives even that one person doesnt have to be altrusitic

**treyzania** 15:15
increasing block size drives N down much more than the inventives to profit off serving data would drive it up

**sky.cactus** 15:15
No, anyone can submit a transaction/block that is missing data.

**sky.cactus** 15:15
The data availability problem is that you can't tell when someone didn't share data with the network.

**sky.cactus** 15:15
Well, there are two data availability problems and that is one of them.

**sky.cactus** 15:15
The other is that data that used to be available on the network no longer is.  That one tends to be a tad easier to mitigate though.

**ghosts_in_the_code** 15:16
Yup I guess I'm discussing this

**ghosts_in_the_code** 15:16
So there would be an equilibrium, I'm guessing its higher blocksize than ethereum today

**treyzania** 15:17
I'm guessing it's not since it's *already* a decent amount of work to run a node, although hopefully that decreases with better pruning functionality

**ghosts_in_the_code** 15:17
nodes are paid zero to serve data today though

**ghosts_in_the_code** 15:18
incentives for nodes havent been seriously tried on ethereum because blocksize so small they were never needed

**ghosts_in_the_code** 15:18
other chains have tried

**treyzania** 15:18
is there any other projects trying what you're describing?

**ghosts_in_the_code** 15:19
arweave

**sky.cactus** 15:19
Ethereum solved the data availability problem with forking.  The same solution doesn't work on L2s because they can't fork.

**sky.cactus** 15:20
If you don't have access to a block body, you'll fork away (as will everyone else) so not supplying the data to the network will result in everyone essentially ignoring your block.

**treyzania** 15:20
I'll read this over later, a little busy rn

**ghosts_in_the_code** 15:22
Sorry, maybe I should clarify. solution im suggesting is:
L2 (sequencer) pushes data to L1, majority of L1 validators agree then its on-chain, then they send to nodes
difference is instead of nodes being altruistic, now they pay each other to get data from each other

**treyzania** 15:22
but the point I'm getting at is that the rule of thumb that's served decentralized systems for a while now is that many small nodes is better than a few large nodes, even if the large nodes have incentives to keep them well behaved, as the latter (which large blocks encourage) can lead to corruption

**sky.cactus** 15:23
> majority of L1 validators agree then its on-chain
It isn't L2 anymore if L1 has to do work to verify it.  It is just L1.

**ghosts_in_the_code** 15:23
Well yes

**ghosts_in_the_code** 15:23
Just suggesting how to increase amount of data L1 can keep available

**ghosts_in_the_code** 15:23
Oh okay, why?

**ghosts_in_the_code** 15:26
And P.S. If thats true maybe its a theoretical limit, each node has x dollars they want to altruistically burn, once youve consumed all that in storage costs then only way out is everyone doesnt store everything

**treyzania** 15:28
one way out of that is with something like a regenesis where you have periodic checkpoints where you throw away all the old blocks and just keep the historical headers, meaning that new nodes only need to sync from the last regenesis checkpoint

**ghosts_in_the_code** 15:28
maybe its worth trying to plot a graph of idk, x (dollars willing to burn altruistically) versus N (number of nodes willing to burn that)

**treyzania** 15:28
you don't have a lot of ever growing storage that needs to be stored forever

**treyzania** 15:28
it *does* make some sense to have an incentivization structure for that very old deep state

**treyzania** 15:30
> x (dollars willing to burn altruistically)
not sure if this is the right model to analyze it, as it's not purely altruistically

**treyzania** 15:31
every user has an interest in promoting decentralization of the network and fending off dos attacks on it

**treyzania** 15:32
and if running a node is easy and lightweight on peoples devices, then taking into consideration "sticky defaults" many users will be able to run nodes without taking conscious action to if their wallets do it for them

**ghosts_in_the_code** 15:32
if this is private loss public good then worth counting under altruism?

**ghosts_in_the_code** 15:33
"*someone* should be doing this for the good of the network but I dont personally want to be the one doing it"

**ghosts_in_the_code** 15:34
so I guess that's saying if x is small N is very large, idk if it makes my model wrong

**treyzania** 15:34
I don't think it's *pure* altruism, since if the user has value in the network they *do* have a rational self interest to promote decentralization

**ghosts_in_the_code** 15:35
as long as there's one other node doing it, no need for you to

**ghosts_in_the_code** 15:35
its public good problem haha

**treyzania** 15:35
well no, as with only one other node (or a small number of nodes) then that makes the network very weak and prone to corruption

**ghosts_in_the_code** 15:36
well yes, rational strategy for a game with public good is often such that the public good doesnt end up happening

**ghosts_in_the_code** 15:36
if not for a few altruistic actors

**treyzania** 15:37
that's true


### 2021-09-14

**ghosts_in_the_code** 12:47
Yeah there are differences, ethereum proof of custody for validators does seem better than arweave asking "recall blocks" from miners. But in either system I dont think validators or miners is the constraint, both are being paid a ton of money (via block reward) and can afford as many SSDs as needed if you pay enough.

Constraint imo is nodes outside of the validators or miners being able to verify and transmit data, and in Arweave they have nodes paying each other (outside of consensus) instead of pure altrusim.

**ghosts_in_the_code** 15:23
Good q. Might be possible


### 2021-09-16

**norswap** 16:11
I'm a bit late to the party, but is there any reason to keep the old blocks currently, and not just the headers?
You need them to reproduce the state "from scratch" but you can get the state from other nodes and check it against the state root.

**treyzania** 18:36
*someone* has to store it

**treyzania** 18:36
if you're a light client then it's safe to throw away

**treyzania** 18:37
if you want to verify proofs about historical transactions and state you need to keep the roots (and maybe blooms can help) at the very least


### 2021-09-21

**nintendox1856** 22:05
Any bets what will be the av gas price after Layer 2 is fully deployd?


### 2021-09-22

**sky.cactus** 00:20
This isn't the right server for speculation.

**trent_vanepps** 15:20
it's very hard to project this, given the large number of variables. a large number of L2s settling onto mainnet may actually increase the average gas price as they compete between each other for blockspace to settle large numbers of tx for their users.

**nintendox1856** 16:50
Thanks, response. Btw mr.V talked about the importance of L2 in the game economies, so hopefully, it will be good enough and reasonoable

**tas6697** 23:13
Hey all, I'm working with some folks in the enterprise space to form a working group to define standards (including but not limited to interoperability) for L2, with an emphasis on (but not limited to) enterprise use cases.  We've reached out to many of the L2 projects, but also wanted to get the word out to researchers or others who may be interested!


### 2021-09-23

**joshuaisbuilding** 11:46
Anyone able to give a tldr on state pools vs state channels? Most of the info I'm finding is marketing for Nahmil and it doesn't have any technical depth...

**trent_vanepps** 15:15
never heard of state pools

**joshuaisbuilding** 19:45
state-pools


### 2021-09-27

**platocrat** 18:18
do L2 batches have a Merkle tree of txns or just the Merkle roots of the previous and new state roots?

**treyzania** 21:29
it depends on the implementation, but it seems like a useful thing to have


### 2021-09-30

**hikariws** 03:24
I don't think it's gonna decrease much. L2s split liquidity or are limited to a few tokens, so L1 is still demanded for spreaded use. And long term investors / token holders may not be interested on L2 because they don't make many tx anyway.

I'm currently seeing L2s as instances for running niche services like Synthetix and for cryptogames which demand a lot of tx. Services like LP, staking, loan/borrow might remain on L1.

**hikariws** 03:27
Yesterday I was looking on Curve.fi in example, they're on Polygon - which is an independent chain, with wider usage than L2 - and their daily volume/total capital on ETH is much higher than on Polygon, so it's better to invest on them on ETH.

**nintendox1856** 16:03
yeah, i absolutely agree with u - it's more interesting for game dev. But have to admit that regular transfer fees is still high so i believe Ethereum needs its own universal solution such as Polygon

**hikariws** 16:16
ETH 2.0 should have shards. But they require many more nodes than a single chain and huge amounts of ETH staken. And IDK if we're gonna need or even be able to freely move ERC721, ERC20 and Enjin around shards and if sc will need to be deployed individually on each chain.

**hikariws** 16:16
blockchains like Matic and Solana seem to be badly decentralized, so it's not wise to have them as L1


### 2021-10-01

**sky.cactus** 04:38
There is no ETH 2.0.  There is an upcoming Ethereum hard fork that will change the consensus mechanism from Proof of Work to Proof of Stake.

**hikariws** 11:46
sometimes ppl say ETH 2.0 won't happen anymore, sometimes ppl say it's being developed

**sky.cactus** 12:07
ETH 2.0 was a temporary name for a thing that doesn't exist anymore.

**hikariws** 12:20
so what's the thing now?

**hikariws** 12:21
ETH2? https://ethereum.org/en/eth2/

**platocrat** 16:55
anyone??

**platocrat** 16:55
it's been like 3 days lol

**treyzania** 17:27
does this not answer your question? https://discord.com/channels/595666850260713488/829412277782315008/892160933848301619

**platocrat** 18:14
no lol

**platocrat** 18:15
"it depends" is not an answer

**treyzania** 18:15
then it's impossible to answer that

**treyzania** 18:16
Because it depends on what layer 2 system you're talking about

**platocrat** 19:05
optimistic rollups

**treyzania** 19:27
Okay now we're getting somewhere, but there's multiple different implementaions of optimistic rollups and while it makes sense they'd all have roots of the transactions themselves, it'd be best if you looked into the ones you're interested in specifically

**platocrat** 20:22
Optimism’s roll up 😄

**platocrat** 20:22
Plsss <a:shy:734455643297022042>

**treyzania** 20:30
There's a `batchRoot` in their `ChainBatchHeader` struct in their OVMCodec solidity file, but it's unclear if that's the root of the transactions or the root of the current state

**treyzania** 20:31
you'd be better off asking optimism people how it works in whatever platform they use

**unleashtheheesh** 21:34
What about arbitrum


### 2021-10-02

**treyzania** 00:23
Probably also would be better to ask them directly

**unleashtheheesh** 00:36
Okay

**trent_vanepps** 08:28
we're trying to move away from this naming system because it can be confusing.

however, the features that people typically consider part of "ETH2" (sharding, Proof of Stake Beacon Chain) will still be developed, but under the general Ethereum umbrella.

eth1 = execution, e. layer, e. client
eth2 = consensus, c. layer, c. client

you'll hear these two terms together a lot!

**hikariws** 13:32
hmm I think that using eth1 and eth2 is very confusing... it's better to call execution and consensus

**unleashtheheesh** 13:39
I think originally sharding and pos were going to be part of the same update, but now that they're separate we can't really call just POS eth 2.0

**trent_vanepps** 13:47
yes, that's what I'm saying we're transitioning to 🙂

**hikariws** 13:57
ah got it 😄

**hikariws** 13:57
But will we have a software that will execute transactions and another software that will run consensus?

**unleashtheheesh** 17:23
https://www.reddit.com/r/ethereum/comments/pzab5v/new_vms_in_rollups_will_solidify_ethereums_lead/

**unleashtheheesh** 17:23
Nice post on the vms in different l2s


### 2021-10-03

**trent_vanepps** 12:23
correct, the old "eth1" clients will handle execution, the old "eth2" clients will handle consensus. so people will have to run a combination of both client types in the future.

**hikariws** 12:24
Could u point some article explaining how it will work?

**hikariws** 12:25
so will ETH2 beacon chain and shards support running modern smartcontracts?

**hikariws** 12:25
will current blockchain become ETH beacon chain or a shard?

**sky.cactus** 12:29
Ethereum will continue being Ethereum.

**sky.cactus** 12:30
With The Merge the consensus mechanism will change from PoW to PoS, and people will now need to run two pieces of software side by side instead of a single piece of software.

**Deleted User** 12:31
the merge will ship along with sharded chains or the sharding is planned after the merge?

**hikariws** 12:55
nice 🙂

**hikariws** 12:56
https://ethereum.org/en/eth2/ says first it will be moved to in 2021 then in 2022 shards will be created

**sky.cactus** 13:00
Sharding is still under active research, it will not be available as of The Merge.


### 2021-10-07

**fradamt** 07:37
Is there any write-up on how a rollup might go about using shard data blobs? I’d be interested in things like how to deal with the fact that the publication and execution of (say) a validity proof is decoupled from the publication of the data blob, or how would a rollup go about using multiple shards. Haven’t been able to find anything very specific on this topic

**Deleted User** 21:19
Does anyone have reading on optimal topologies for state channel networks?

**Deleted User** 21:19
I'm thinking about it on my own, very hard to reason about dues to the different aspects

**Deleted User** 21:20
direction of flow, should large nodes have many channels or few, fat channels, what's the optimal way to avoid central points of failure, routing considerations etc

**Deleted User** 21:22
Shards commit merkle roots to the coordination chain right? Wouldn't they use simple merkle proofs compressed with a snark?

**Deleted User** 21:29
i am by no means an expert or even very knowledgeable on this, it's just what I always assumed any multi shard thing would do. pull data from shards using merkle roots

**fradamt** 21:59
They use polynomial commitments instead of merkle roots, but otherwise I agree that the validity proof can verify that the commitment matches the state diff it produces (or whatever the data is in relation to the computation). I was more wondering if there's annoying edge cases caused by the fact that the data and proof are not published together. It seems to me that at worst you'd get a proof which doesn't find the data, because it has ended up on a different branch or because the shard is slow, which is a bit annoying and wastes a bit of gas but not a huge deal.  This should also be pretty rare because a prover wouldn't start doing the proof until it has the whole batch (right?), and by the time it has the proof the shard data blob should be crosslinked and with a few confirmations. I am curious if that's really all there is to it?

**Deleted User** 22:06
That's above my level lol 😅 I assumed baseically that the rollup operators would lag behind a lot ut that it wouldn't matter since once the data is in the shard you can pretty much know what will happen, eventually


### 2021-10-08

**treyzania** 07:21
there's quite a bit of research based around lightning

**treyzania** 07:21
involving different kinds of roles of routing nodes and how the channel management for those parties would work, the end goal generally involves everybody keeping all their day-to-day funds in channels (except for cold storage, ofc)

**treyzania** 07:23
It's not very mature, but you *might* be interested in the recent work by Rene Pickhardt that essentially showed that payment routing really can be a feasible problem even when the network grows much larger than it already is

**l2intern2519** 18:15
In the rollup-centric ethereum roadmap post, in the comments Vitalik said "One major thing that I think we are already doing is to avoid (at least at first) trying to use layer 2s as an opportunity to try to “make a better VM”; instead, we should try to just keep things as close to the current EVM as possible."

Given Arbitrum's AVM, zkSync's zkEVM, and StarkNet's Cairo VM far outpacing it's EVM equivalents (Optimism, Hermez), I wonder why he said that at the time and if it still applies now. 

My guess is security reasons, but would love to hear his thoughts on that comment one year later.

**treyzania** 18:16
I mean I think that was trying to warn against "yeah let's just make snarks for wasm and call it a day"

**treyzania** 18:16
correct me if I'm wrong

**treyzania** 18:16
but most of those are pretty similar to the EVM

**l2intern2519** 18:17
its a spectrum, but i think they are significantly different.

**l2intern2519** 18:18
cairo keeps nothing from the evm

**treyzania** 18:18
that's to take advantage of some of the cool stuff you can do with starks, right?

**treyzania** 18:18
like nondeterministic comutation

**l2intern2519** 18:18
im not saying deviating from the evm is not justified

**l2intern2519** 18:19
compiler based approaches are definitely more practical

**l2intern2519** 18:19
im wondering vitaliks motivations by that statement. and whether he still stands by it one year later

**hikariws** 18:19
I'm not sure what he meant by that. I guess ETH is under pressure due to its low tps and high cost, while he wanna avoid services from fleeing to other networks.

It's better for the network that L2 solutions run dApps that are developed to EVM, instead of requiring them to be developed exclusively to those solutions. This assures these dApps are also deployed on ETH L1 or at least are easily deployable.

**l2intern2519** 18:21
it is a bit unclear, but i do think he meant keep close to the evm, not just support solidity

**hikariws** 18:21
If we end up with ETH L1 becoming just a bridge to multiple L2 instances or the final storage for hugely rolled up transactions, and most dApps get into L2 and don't work on L1, ETH will lose a lot of its utility.

**l2intern2519** 18:23
i disagree. in the future, most of eth's utility will come from its security and decentralization; its attractiveness to be the base layer for rollups

**hikariws** 18:26
I mean, if many dApps run only on L2 and are incompatible with EVM, ETH loses relevance. Compared with if successiful/popular L2 solutions are EVM compatible and dApps are deployed on ETH L1 too.

**sky.cactus** 18:42
I disagree with this.  I think the future utility of Ethereum is almost exclusively rollup synchronization and storage.

**hikariws** 18:44
I disagree with that. Rollup is benefical for use cases that create lots of transactions. For use cases that generate very few transactions and over long periods, depositing and later withdrawing on a L2 instance is more expensive and will be avoided.

**sky.cactus** 18:52
Those should just live permanently on a rollup.

**sky.cactus** 18:53
Imagine a world where there are no apps on L1.  Every app is on L2 and all users are on one or more L2s.

**sky.cactus** 18:53
You pick the L2 you spend most of your time interacting with (maybe a payment network, maybe a gambling site, maybe a game, maybe a trading site, whatever) and you park your funds there most of the time.

**sky.cactus** 18:54
You only move through layer 1 when you want to get to another L2.

**treyzania** 19:07
^ most economic activity in general should be confined within rollups

**hikariws** 19:17
Then that's no roolups, they're different networks.

The idea of L2 is to rely on L1, not be independent, because then it's not L2. The idea of rollup isn't to be permanent storage, because then it's not rollup.

If "most economy activity" is on rollup and never go to L1, then it's better they become independent networks and not rollups.

**hikariws** 19:24
If I'm sending money to ETH and wanna buy DAI and lend it, it's worse if I send it to a L2 and lend, to later have to withdraw it from the L2. And during the years it's on L2 I'm exposed to extra risk. It's better to just lend it on L1 in a unique transactions instead of spending 2 and never have to worry with risks of a centralized L2.

**treyzania** 23:02
that's not how that works

**treyzania** 23:02
L2s inherit the security of the L1

**hikariws** 23:03
when it commits the data, or proof of the data, to L1

**treyzania** 23:03
it doesn't have to

**treyzania** 23:03
it depends on the security model

**hikariws** 23:03
yeah there are multiple types and implementations

**treyzania** 23:04
why would it be "better" to be independent networks?

**hikariws** 23:04
if data is stored only on L2 and never commited to L1, then why should the instance be L2 of another blockchain?

**treyzania** 23:05
can you rephrase that?

**hikariws** 23:07
IDK how to explain better. There are multiple kinds and implementations of L2. L2 principle is to be faster and/or cheaper than L1 and to achieve that it's less decentralized, less secure, etc. L2 relies on L1. If a runtime engine doesn't need an L1 and has no benefit from it then there's no need to use it.

**hikariws** 23:09
If we're in a situation that multiple L2 instances are storing their data on their own and data is never commited to L1, then L1 is useless, they'd be implemented as independent networks and not as L2. They can exchange data with atomic swap, bridge, centralized exchange, etc instead of some L1 that's barely used.

**treyzania** 23:17
> If we're in a situation that multiple L2 instances are storing their data on their own and data is never commited to L1, then L1 is useless, 
this is not true, the L1 is the fallback in the event of failure

**treyzania** 23:18
off-chain data availability networks are not entirely independent networks, they're complementary mechanisms

**hikariws** 23:18
could u explain how that fallback works?

**treyzania** 23:20
let's take a rollup as an example

**treyzania** 23:21
the contract just verifies the snark for the state transition

**treyzania** 23:21
normal exits are initiated from within the rollup itself

**treyzania** 23:21
but it's possible (in a well-designed rollup, at least) for users to be able to provide proofs for their funds within the rollup's state and withdraw their funds to addresses on L1 directly

**treyzania** 23:22
with state channels, if a counterparty disappears then the most recent state can just be posted to chain and played out that way

**treyzania** 23:23
when L2s are designed the idea is that in the happy case all or most of the interactivity can happen off-chain, because in the happy case we can trust each other not to misbehave

**treyzania** 23:24
in the event someone does misbehave, the contracts on L1 are there in order to enforce the rules of the contract, so we're able to trust each other not to misbehave (again, within the security assumptions) because we know the contracts anchoring to the L1 exist in order to rectify the situation

**treyzania** 23:26
in an ideal world, relatively little *computational* activity should have to happen on the base ledger that everything in anchored to, at least in comparison to all of the economic activity happening off-chain

**hikariws** 23:28
Ah I think I got it, so from L1 we can withdraw without relying on L2 approval.

But this creates some limitations, like we can't have NFTs on the L2, we can't have FTs on L2 that don't exist on L1. Some use cases work on this L2 model but not all use cases could be used on it.

**treyzania** 23:28
> If a runtime engine doesn't need an L1 and has no benefit from it then there's no need to use it.
So I don't know what you mean by this, all L2s base their security in the ledger they're based on

**treyzania** 23:29
well part of this is because the ERC721 standard isn't quite flexible enough to support everything that would be necessary for that

**treyzania** 23:29
and there's nothing really stopping you from issuing tokens that exist only in a specific rollup, but it inherits the security properties of that rollup

**hikariws** 23:30
so we can't run all use cases on L2

**treyzania** 23:31
like what?

**treyzania** 23:32
there's nothing stopping someone from using some hacks to create an ERC20 on the L1 that's a wrapper around the issuer ERC20 contract existing only in a rollup, to be able to interact with it on other rollups or other L2s

**hikariws** 23:33
L2 can't be used to run everything and L1 be used only when we have some possible misbehave or when transfering funds from one instance to another. There are use cases that benefit more than others from L2.


### 2021-10-09

**treyzania** 00:25
yes but the vast majority of economic activity *we already know* can fit fairly nicely into L2s

**hikariws** 00:27
so u think the future is most services residing on "semi-centralized" environments and decentralized blockchain being used very unfrequently?

**treyzania** 01:18
Why would they need to be at all centralized?

**treyzania** 01:19
current L2s have some form of centralization around developers but that's largely for simplicity of given their relative immaturity

**hikariws** 02:39
BTC and ETH weren't centralized on their infancy

**treyzania** 02:47
so?  what does that have to do with anything?

**hikariws** 12:33
It has to do that they don't need to be centralized, but currently they are. If they claim to remain centralized, then we know what to expect from them. If they claim to gonna become decentralized in the future, then it's a big warning, because they should have started so from the begining. We must question what issue makes them not be able to be decentralized and what's their commitment to it.

**hikariws** 12:39
I see rollups and other L2 solutions better than traditional centralized off-chain services. But I still don't like the idea of being on a decentralized network and having to move my funds or having my "NFTs" on a "semi-off-chain" centralized environment. It looks like decentralization is reaching its limit and failing and we're needing to move back to centralized services. If all services would go to (a variety of kinds of semi-) centralized environments, then decentralization would become more as a sort of marketing pretty word. As if we'd have an open source kernel but everything else on the OS is proprietary software and we're unable to use the OS without them.

**sky.cactus** 13:08
Unfortunately, building actually censorship resistant software is hard, and building censorable/permissioned software is easy.  When people are racing to be the first to launch, the easiest way to do that is just drop the hard parts.

**sky.cactus** 13:09
That being said, actually censorship resistant/permissionless is possible.

**hikariws** 13:09
yes

**hikariws** 13:10
That's why it's an advantage for the L2 system to be EVM compatible, this way the same dapps can be deployed on the L2 instance and on L1.

**treyzania** 14:03
I don't think this is really a solid argument, there isn't any reason L2s *must* have centralization pressure and there's active work on improving this matter, it's really just a technical restriction for the short term to be able to service the big pressure to seek lower fees

**treyzania** 14:04
and actually state channels perform *better* at scale and so have natural decentralization properties, though don't generalize well which is a downside

**hikariws** 14:33
It's not exactly an argument, it's the impression I see, I might be wrong. It's not that L2 must be centralized, it's that I see most of them being centralized.

But I don't like at all the argument that centralization is temporary and there's work to improve it. That's what I said about BTC and ETH, they didn't start centralized and were improved later. So, if a system is centralized and claims to be being improved to be more decentralized, then there's some serious issue around.

Of course we're having pressure for both better tps and lower network fee. That's what I said, we may be facing the limits of decentralized blockchain networks and going on the path back to centralized environments. L2 systems being in practice centralized and some of them claiming it's gonna be improved later is another sign of that, that we're unable to properly scale decentralized networks and will rely back on centralized environments.

**treyzania** 14:36
Ok now I think I follow what you're saying

**treyzania** 14:36
yeah that's an understandable impression

**treyzania** 14:37
The latter point I think says more about people being cheap

**hikariws** 14:41
Then I said that if we end up on the situation that L1 is a decentralized blockchain network and is rarely used with many L2 instances most of them centralized and their data never being commited to L1, then we're in the worst possible scenario of decentralized networks having failed, became useless and becoming just a marketing.

As Matic is an independent network but claims to be a ETH sidechain.

**treyzania** 15:13
Is the consensus set on Matic controlled in contracts on eth?

**treyzania** 15:13
Or is it really just its own ledger with a peg?

**hikariws** 15:14
AFAIK it's independent, uses normal bridge to transfer FT and can't transfer NFT

**treyzania** 15:17
Wow that really is kind of misleading marketing from them

**hikariws** 15:21
That's what I mean. Some companies are owning systems that are independent networks or centralized environments with bridges to ETH as they could bridge to any other blockchain network. And claim they're ETH sidechains or rollups. L1 becomes just a marketing, because being linked to ETH adds credibility.

**hikariws** 15:28
IMX has been claiming for months that eventually they're gonna suport transfering NFT to ETH. No ETA or roadmap. They claim to be L2 but commit no data to ETH, NFTs can't be transfered, other ERC20 aren't supported, they just store ETH on a sc and replicate it on their system. AWS and M$ Azure are more distributed than these systems.

**__climber__** 16:53
Matic says they checkpoint to ETH. Also, isn't this the distinction between sidechains and L2s? Where L2s are secured more by L1?

**hikariws** 18:25
sorry I didn't understand

**__climber__** 20:14
I mean Matic isn't totally independent since it checkpoints to ETH (posts merkle roots). Although ETH isn't verifying the checkpoints so I don't know whether there is actual security benefit. Maybe someone else knows


### 2021-10-10

**treyzania** 01:00
afaik this is just to make the bridge work trustlessly, *assuming* you trust matic


### 2021-10-17

**albusdompeldorius** 19:46
I just posted the description of a new kind of zk-rollup that I have been working on for a while: https://ethresear.ch/t/springrollup-a-zk-rollup-that-allows-a-sender-to-batch-an-unlimited-number-of-transfers-with-only-6-bytes-of-calldata-per-batch/11033

Check it out! 👍  Would love some feedback!


### 2021-10-18

**.vbuterin** 22:29
Interesting!

**.vbuterin** 22:29
So this does sacrifice some generality, because you have to have a model where every state object has a defined owner, right?

**drunkshihtzu** 23:13
Matic 🚀🚀🚀


### 2021-10-19

**albusdompeldorius** 05:06
Exactly! It sacrifices some generality, but doesn't sacrifice any of the security of zk-rollups, so it is still secure even if no-one is watching the chain, unlike plasma or optimistic rollups!

**albusdompeldorius** 05:10
Now, if we can generalize it to work in a hybrid kind of way with contracts, it would be even more interesting. That's what I'm mostly thinking about right now.

**albusdompeldorius** 05:17
My current line of thinking is that changes to some common state (eg. Uniswap token pool balances) would need to be in calldata, but that would be quite small and amortised over all users who change it in a block.

**sky.cactus** 09:09
I think there is significant value in a zkRollup that can "only" do ERC20 and ETH transfers (throwing in ERC-721 transfers as well would be nice).

**sky.cactus** 09:10
There is a dire need for an Ethereum payment network for people selling real-world goods and services for crypto that doesn't require huge transaction fees.

**sky.cactus** 09:10
For example, if you could get a handful of exchanges onto such a zkRollup along with maybe a payment processor or two then all of those people can move off of L1 for their transfers.

**albusdompeldorius** 09:15
Yeah. Adding support for ERC-20 and ERC-721 should be possible, you would mainly have to replace the map Address -> Value with a map Address -> (Token -> Value), and make the necessary adjustments that follows from this change.

**.vbuterin** 12:12
Why do you think loopring has not been more successful so far?

**.vbuterin** 12:12
They've been a very effective transfers-only rollup with really low fees (because they actually bother to do compression) for a long time now

**randomishwalk** 12:16
I would lob in a problem that is parallel to the one that <@301186049323958275> called out (or orthogonal?) — who is effectively solving the fiat/crypto on and off ramps today in a way that is regulatory compliant, cheap, fast and with a great UI/UX? It’s certainly not Coinbase or the other cex’s out there. People are trying like Square, Wyre, and Moonpay but no one has cracked the most critical problem with crypto to-date

This to me is the only product decision that is stopping crypto from reaching 1B users and beyond—it’s just far too difficult for the average regular person to use. 

<@273808422753796097> have you given any thought to this issue? I’m certain you have haha so would love to hear what you (and other folks here) think!

**.vbuterin** 12:17
That's more a regulatory problem than a technical one, no?

**randomishwalk** 12:23
I’m not sure, I guess that’s the question. At what point does the technical community need to meet the real world half-way and engage with regulators & normal users who are not crypto nerds like all of us here 😂

If indeed the goal is to decentralize the internet and empower more people, regardless of border, race, political affiliation, economic access etc, to be a meaningful participant in the value creating opportunities that Web 3 will certainly bring — then we must all see that technology and engineering here need to be reinforced by PR, marketing, lobbying the right political decision makers and meeting users where they are, rather than dragging them into the rabbit hole with us

The easier question to me is more of a product design question. The question I am asking myself is “who is building the global bridge between the old physical world and the new, shinier, decentralized digital world?” 

Unless we all think our entire lives will be spent on the internet, this is one of the highest order problems to solve and transcends any individual L1 community

Again just my two cents but I welcome discussion around these points! Appreciate when others challenge my viewpoints 😇

**randomishwalk** 12:24
What worries me is the emergence of a new kind of tribalism. ETH vs BTC or ETH vs SOL seems much more minor than “crypto vs the world”

**randomishwalk** 12:27
When the promise of blockchain is actually to more finely tune incentive structures and governance in a (near) zero-trust manner. After COVID and all the failings of private and public entities that we all here witnessed over the past 2 years (also how the f has COVID been around for two years…), the crypto community (ie all of us here) has a great opportunity to show everyone that we can be a force for good + change lives with technology. But the engineering needs to be married with the right product design and powerful messaging

<end rant>

**randomishwalk** 12:30
I don’t want crypto to become like Facebook. The zuck claims “we have no moral authority or power to police the platform effectively. We’re just here to connect the world”

Well okay great, you’ve got several billion monthly active users, and have created a staggering amount of wealth for both yourself and shareholders. 

But with great power, comes great responsibility (😋) — size and success is married with a social contract to aid society because what you accomplished has been built on the shoulders of others who came before you. And crypto would not be possible without the system that produced the early telecom and internet pioneers in the 20th century

**randomishwalk** 12:32
ETH for example, would have been an AMAZING way for governments globally to distribute stimulus spending instantaneously into the wallets of billions of citizens who were dying and struggling. It would be a trivial problem. And btw generate a nice bump of gas fees for the miners (soon to be validators)

**albusdompeldorius** 12:37
This is a strictly technical server. If you want to write essays or discuss non-technical stuff I'd recommend other places, like e.g. reddit or twitter. 👉

**sky.cactus** 12:38
It is permissioned.  There is currently only one permissionless L2 solution (Fuel) which appears to just be a prototype, not a full product.

**randomishwalk** 12:39
Oh sorry 🙏 noted. I’ll take to Substack

**sky.cactus** 12:41
I think also, beyond being a permissioned solution, the target audience should be getting exchanges and payment providers onboarded.  This may mean doing free integration work for them, excellent developer docs, and great integration SDKs that can be used securely by large businesses (which means not bringing in 700 transitive project dependencies maintained by 3000 different people).

**sky.cactus** 12:42
Ideally, a user who buys some ETH on Coinbase, uses it to buy some stuff via Bitpay, and then withdraws via Binance would never hit L1 (or at least, would hit L1 with the minimum data possible, which is 6-bytese with the solution proposed by <@848181786763984926> above).

**albusdompeldorius** 12:52
Actually, my solution would be very efficient for the use case where many users withdraws from a CEX. Since there is one sender (the CEX) and many recipients, all transfers would be batched together, so there would only be 6 bytes of calldata for each batch of transfers.

**sky.cactus** 13:05
Even better.  😄

**sky.cactus** 13:16
<@848181786763984926> Do you plan on building out an L2 solution using the scheme you described?  Or is it just a research project/idea at the moment?

**albusdompeldorius** 13:20
I want to implement a minimal working prototype at least. I'm currently learning how to write zk-circuits with circom.

**trent_vanepps** 19:31
are you in contact with Barry whitehat outside of ethresearch? i'm sure he'd love to connect

**albusdompeldorius** 19:41
I talked to him a bit on telegram, but that was based of an older draft. Hopefully the current proposal is clearer though.


### 2021-10-20

**killari.** 07:08
hey <@!848181786763984926> interesting writeup, thank you for your reply on ethresearch. How does the system work when you send conflicting or dependent transactions. Eg, I sent to alice 1 eth and then they send it forward, but I am not confirming the send, are those both then in pending pool, or will the operator only keep the ones that are currently possible to be included only?

**albusdompeldorius** 07:12
If you send 1 ETH to Alice, and you haven't confirmed it yet, it is still pending and Alice's balance is unchanged. Only after you confirm your transfer Alice's balance is increased by 1 ETH, which she may then send forward.

**killari.** 07:14
but I guess operator keeps them in "pending" I guess thats exactly the same as mempool?

**killari.** 07:21
I guess you are asking the signature only later to make sure the user has the data for the txt? Senders of txt's are required to store the txt's if they need to exit later on?

**albusdompeldorius** 07:27
A pending transaction in this system is actually part of the rollup state, not just something the operator stores in a off-chain mempool.

**killari.** 07:28
ah, hmm, can you dos the rollup by posting a lot txt's that you are never going to confirm?

**albusdompeldorius** 07:29
The reason we require confirmations is to make sure the sender is able to exit when the rollup is frozen (because you need to show all sent transfers), and so that the sender can give a witness of the transfer to the recipient so they can withdraw it (also in the case where the rollup is frozen).

**albusdompeldorius** 07:30
In a real world implementation, you would probably add a fee that goes to the operator for adding a pending transfer.

**killari.** 07:32
yeah, I guess thats fair


### 2021-10-24

**bokkusu_thebox** 13:23
can someone explain to be if the Shard chain/Beacon chain is an L2? DO I have to move my assets from L1 to the Shard chain and pay the gas fees when moving them?

**hikariws** 13:23
hello, no they are different concepts

**bokkusu_thebox** 13:23
hello

**hikariws** 13:24
sidechains are part of the network and somehow they sync with the main chain

**hikariws** 13:24
L2 is outside of the network and developed separated, the network isn't necessarily aware of L2 instances

**bokkusu_thebox** 13:24
[attachment: 0zOAQK-hEDkpV1aci.png]

**bokkusu_thebox** 13:25
so when I make a transaction, is it done on the PoW Main Chain or Shard Chain?

**bokkusu_thebox** 13:25
I'm not sure where my assets will be

**bokkusu_thebox** 13:25
PS - talking about when the shard chain gets released

**hikariws** 13:26
I had read about an execution layer, idk exactly what it is, it seems to be the software that executes dapps then its output is commited to the blockchain

**bokkusu_thebox** 13:26
hmm so I wouldn't have to bridge my assets from ETH L1 to ETH Shard chain?

**hikariws** 13:26
this model implies that beacon chain only coordinates all shards which are where data is stored

**hikariws** 13:27
I'm not sure how ETH 2.0 is being implemented, it seems we'll have to send our ETH to a sc and a bridge will mint it on the new network

**bokkusu_thebox** 13:28
damn it

**bokkusu_thebox** 13:28
that's what I wanted to avoid

**bokkusu_thebox** 13:28
I hate those bridging fees

**bokkusu_thebox** 13:28
😦

**hikariws** 13:28
most current L2 are centralized

**hikariws** 13:28
it should be like interacting with many other dapps

**bokkusu_thebox** 13:28
I thought ETH 2.0 would get rid of the need to bridge assets

**bokkusu_thebox** 13:28
😦

**hikariws** 13:29
what do u mean with bridge?

**bokkusu_thebox** 13:29
the gas fees to bridge to ETH 2.0 SC will be insane

**bokkusu_thebox** 13:29
I meant sort of like how Arbitrum needs me to send my assets from ETH L1 to Arbitrum

**hikariws** 13:29
I also read something about ETH1 blockchain be integrated on ETH 2.0 as a sidechain, idk how work is progressing

**bokkusu_thebox** 13:29
and NFTs on Arbitrum can't be transferred to L1 cause of restrictions etc..

**hikariws** 13:30
we're not forced to migrate, we can keep our current ETH on ETH1 and earn more on ETH 2.0

**hikariws** 13:30
and stay on both networks as we can stay on many others

**hikariws** 13:30
is Arbitrum a L2?

**bokkusu_thebox** 13:30
hmm I thought ETH 2.0 was basically an upgrade of ETH L1 😦

**bokkusu_thebox** 13:30
apparently Arbiturm is

**hikariws** 13:31
if they manage to integrate current blockchain to the new network it will be kindof an upgrade, if it requires transfering then they will be separated networks

**hikariws** 13:34
I like the idea of beacon chain only coordinating shards, it reduces the pressure for tps on it, maybe we could have a shard that only support ETH, some shards with only FTs, some with FTs and NFTs without dapps, and some with all kinds of transactions

**bokkusu_thebox** 13:36
I just hope there isn't a need for me to bridge my assets from ETH L1 to somewhere else to use ETH2.0

**bokkusu_thebox** 13:36
it'll be crazy expensive

**bokkusu_thebox** 13:36
😦

**bokkusu_thebox** 13:36
but I don't want to use a centralized chain like BSC or Solana

**hikariws** 13:37
yeah ETH is the easy peezy part, the issue is to transfer all other FTs and even worse all NFTs

**bokkusu_thebox** 13:37
my purple cucumber NFT is going to be super expensive to transfer over

**hikariws** 13:37
I guess it won't be more expensive than bridging with matic in example

**chinchin5598** 13:38
have you seen that people have lost their keys from using EVM's?

**bokkusu_thebox** 13:38
Optimism and Arbitrum are failures for L2s since they still cost $2 to transact

**hikariws** 13:38
a lot of ETH is owned by a few ppl who were founders and/or bought it on the initial sale, when we move to PoS these ppl will have a lot of power and it may become more centralized than now

**bokkusu_thebox** 13:38
I hope fees won't be more than $0.00001 for ETH 2.0

**bokkusu_thebox** 13:39
im screwed

**bokkusu_thebox** 13:39
I thought PoS is strictly better than PoW in decentralization?

**bokkusu_thebox** 13:40
that's what it says on the Ethereum website

**hikariws** 13:41
on PoW anybody is able to build a PC at home and frequently mine some block and actively participate on the validation, on PoS we have some nodes actually validating and many staying idle

**hikariws** 13:41
study the issues we had with EOS and Steem

**bokkusu_thebox** 13:41
then why are the ETH devs going with PoS?

**bokkusu_thebox** 13:42
they are a couple of smart cookies

**hikariws** 13:42
because PoS is much much cheaper

**pietjepuk** 13:42
Guys, https://discord.com/channels/595666850260713488/745072678079168654/745076277265825802

**bokkusu_thebox** 13:42
is it cause of climate change? I read the PoS is better for the environment\

**hikariws** 13:42
on PoW all the nods are processing all the time, on PoS only actual blocks are processed

**chinchin5598** 13:42
https://twitter.com/VitalikButerin/status/1443140175152902147?s=20

**bokkusu_thebox** 13:43
hmmm

**bokkusu_thebox** 13:44
as long as it doesn't sacrifice decentralization

**hikariws** 13:44
indeed we're going offtopic :/ it's a great topic I wonder if we can talk about it on another chat

**bokkusu_thebox** 13:45
<#595721451651465227>

**hikariws** 13:45
sure call me there, but anyway I must go afk soon


### 2021-10-25

**hikariws** 00:06
anyway, L2 is outside and independent from the network, while somehow it commits its data to the network or use it to somehow assure security

**albusdompeldorius** 07:06
Hi, I have a question regarding zk-rollups / validiums. From what I understand, the size of the input of a given zk-circuit is fixed. Does this mean that even for validiums (where tx data is not posted on-chain) there is a hardcoded limit of transactions per block? If so, is there any other way to dynamically adjust this limit depending on usage, other than having an upgrade mechanism where the whole circuit can be replaced?

**treyzania** 13:18
not if you use a recursive snark

**treyzania** 13:18
but that's more work

**albusdompeldorius** 14:11
Hmm, wouldn't you still need to encode different sizes of the inner circuit inside the outer circuit?

**treyzania** 14:12
not necessarily

**albusdompeldorius** 14:16
Do you mean that you make the inner circuit part of the private input for the outer circuit, and then the outer circuit checks that the inner circuit is an instance of a pre-defined template? Nice.

**treyzania** 14:53
the "outer" circuit verifies other snark proofs

**treyzania** 14:53
and then you repeat that and make a tree-looking thing

**treyzania** 14:54
so the deeper proofs can be computed in parallel, so the asymptotic complexity assuming parallel computation is in the depth of the tree

**treyzania** 14:59
look at how coda did it

**treyzania** 14:59
except their leaf circuits verified entire blocks

**albusdompeldorius** 15:21
Ahh, yeah now I see. That's a really cool way to do it. Thanks!


### 2021-11-04

**sky.cactus** 06:41
Are there any L2 designs currently that do not rely on L1 storing receipts/bodies forever for data availability?

**sky.cactus** 06:42
Are there any solutions to the L2 data availability problem that don't require trust?

**sky.cactus** 06:49
With L1 we have the benefit of making L1 data availability being part of the fork choice rule.  With L2s, we cannot do that (unless someone has a solution to that problem).

**albusdompeldorius** 08:46
Why would L1 need to store any data forever? L2s that rely on L1 for data availability send tx data as calldata, which is part of history and can be pruned.

**sky.cactus** 08:50
A user wanting to use an L2 must be able to acquire current state in some way.  I believe the way all current L2s handle this is by rebuilding the L2 state from L1 calldata or event history.

**sky.cactus** 08:51
Currently, L1 does *not* (largely) prune body/receipt history (it is a big part of why Geth is >500GB).  If we *do* start pruning bodies/receipts on L1, I worry that this will break L2s who rely on that data being available for constructing L2 state.

**albusdompeldorius** 08:52
I believe most L2s store the current state root in the contract storage, so you could get the current state from anyone trustlessly.

**sky.cactus** 08:53
Yes, but there are no guarantees that the network actually has the state (or is willing to give it to you) to go along with that state root.

**sky.cactus** 08:53
This is the essence of the data availability problem, just because you know the state root doesn't mean the state is actually available.  It just means that you can validate the state if you can acquire it from somewhere.

**sky.cactus** 08:54
If the state is held by some single actor (e.g., sequencer), and they disappear then no one is able to use the network, which I believe includes being able to exit the network since you need the state to exit.

**albusdompeldorius** 08:56
Which is why the sequencer is required to post state changes as calldata.

**sky.cactus** 08:57
Right, which gets us back to the fact that if L1 ever prunes body/receipt history, L2s will no longer have data availability guarantees.

**yahgwai** 08:57
zk rollups that post state changes could implement state expiry

**sky.cactus** 08:57
L2 data availability currently has a strong dependency on indefinite L1 body/history retention.

**yahgwai** 08:57
optimistic rollups dont have that option

**sky.cactus** 08:57
I think you still have a data availability problem in that case?  Though maybe I'm not fully understanding what you are proposing?

**albusdompeldorius** 08:58
You only need L1 data availability for just the time needed for anyone following the L2 chain to update their states.

**sky.cactus** 08:58
That implies that no new participants can sync the chain.

**sky.cactus** 08:59
And if you leave and come back there is no guarantee that you will be able to withdraw in the future.

**albusdompeldorius** 09:01
You just need to get a recent state from one honest node.

**albusdompeldorius** 09:03
It doesn't have to be the newest state, as long as there is L1 calldata history for the period between the state you get and the newest state.

**sky.cactus** 09:03
Correct.  However, this isn't the security assumption that L2s are built on/advertising.

**sky.cactus** 09:05
The security assumption right now is that you can rebuild current state entirely from L1 body/receipt history, and with that you can then publish a transaction on L1 to force inclusion.  This ensures that no matter what happens, you can participate in the network and/or exit, even under extreme censorship.  This is the "inherits security properties from L1".

**sky.cactus** 09:05
If, however, L1 does not include body/receipt history then those guarantees go away and you now need a *different* guarantee, which is that there will be at least one honest node that is willing to give you the current (or at least recent)  state.

**albusdompeldorius** 09:09
I agree that there is such an assumption, but I also believe that this assumption is not too bad. I believe it is *easier* to maintain an L2 node than an L1 node since 1) you only need to store the most recent state you have and 2) there is no verification since that is already handled by the zk-proof.

**albusdompeldorius** 09:12
Isn't this assumption the same as you have with snap sync etc. on L1?

**yahgwai** 09:20
Yeah, thinking this through more, I agree. You still have to come online once every "data availability window" to sync some state to store yourself.

**sky.cactus** 09:23
I think that security assumption is fine for some subset of people.  I think there are other people who are not OK with those security assumptions.  What is bugging me right now is that the stated/advertised security assumptions assume that L1 bodies/receipts will be available forever, and we have spoken a lot in this server about removing that.

**albusdompeldorius** 09:29
Yeah, if L1 data gets pruned you would need this extra assumption on L2s, but doesn't the same assumption also hold on L1 then? I.e. you would no longer be able to verify the ethereum chain from genesis, but would need to rely on honest nodes giving you a recent state.

**sky.cactus** 09:31
Sort of.  With L1 you have to make a single assumption about "I need to be able to access root state plus diff history".  At the moment, root state is genesis block but that could change to be the state of block 10,000,000.  The only difference is that the state of block 10M is bigger than the state of genesis.

**sky.cactus** 09:31
If L1 makes such a change, now all of a sudden all of those L2 networks have a sudden shift in their security model because they now are changing their assumption set.

**albusdompeldorius** 09:40
Yeah, in that case you would require a single honest L2 node willing to provide a state newer than from block 10,000,000.

**albusdompeldorius** 09:43
L2 should use have their own state provider networks like portal network for their own state, and I think this is an easier problem than for L1, because you don't need to do any validation (except checking the root hash).

**albusdompeldorius** 09:44
You could likely just use torrents/IPFS (along with an Eth light client to get the latest state hash).

**sky.cactus** 09:53
This is what I'm interested in.  How can one build out a state network like that and what (if anything) can be done to ensure the data is available?

**treyzania** 13:21
payment/state channels

**treyzania** 13:23
parties in a channel store all the state for that channel only locally and then with multihop/etc you can interact with people you don't have channels with directly

**sky.cactus** 13:23
Those are 1:1 usually.  In theory with a large payment network you can do better, but those have some distinct downsides and I wouldn't call them L2 solutions (even though they are useful in some contexts).

**treyzania** 13:24
lightning definitely falls into the category of L2

**treyzania** 13:24
it's the *original* L2

**sky.cactus** 13:24
I don't think I would classify it as L2, but I can see myself being convinced otherwise.

**sky.cactus** 13:25
The biggest issue with something like lightning is the capital lockup required.

**treyzania** 13:25
I mean I suppose that's understandable


### 2021-11-05

**qiuxiao** 14:04
Is it true that ETH can only be divided into 64 slices? And DOT can be divided into unlimited slices?

**treyzania** 14:09
No

**qiuxiao** 14:09
Can you explain?

**treyzania** 14:11
it's trivially false, there's accounts with balances of 0.01, as a counterexample

**norswap** 14:14
<@!301186049323958275> 
you only need a few entities to store the whole L1  calldata history though, as long as they can supply witnesses to other people everything is fine
that data should be provable against roots stored in the current state
in the last extremity, these few honest actors can charge for the service, so there is a last resort incentive too

I think if you get to the scenario where no-one is able or willing to provide this data, then something about the community is fundamentally broken

**norswap** 14:17
I think there are also plans at Optimism to do L2-level state sync by reusing the geth logic (it might be already the case, need to check)
so that's an alternative way to rebuild the state, which is less data-intensive and that you can validate against the roots stored in L1

**qiuxiao** 14:42
Thanks, I just didn't see what it meant.

**trent_vanepps** 15:10
see here: ETH is divisible up to 18 decimal places

https://ethereum.org/en/eth/#:~:text=ETH%20is%20divisible%20up%20to,0.000000000000000001%20ETH%20if%20you%20want.

**trent_vanepps** 15:10
another resource here: https://gwei.io/

**sky.cactus** 15:20
The fewer the number of any class of people who are required for network health, the easier it is to censor that group of people.  In the extreme case, if there is a single entity holding Ethereum state/history, it becomes trivial to censor Ethereum by just targeting that one entity.  With 2 entities, it becomes harder to censor, but still well within the realm of possibility.  The more people that need to be censored for the censorship to be effective, the harder it is to effectively censor the platform.

**sky.cactus** 15:20
This is why some of us go to great lengths to try to make it so *anyone* can run an Ethereum client, because we want to be very certain that censorship is not realistic, even for a state actor.

**pietjepuk** 18:15
Would any system where you can make sure to be in control of (at least) your own data work in your view?

**sky.cactus** 18:16
Yeah, if bein in control of your own data is enough.

**sky.cactus** 18:16
Unfortunately that isn't compatible with merkle/verkle trees.

**qiuxiao** 20:18
Sorry, I didn't make myself clear, what I meant was that the ethereum blockchain can only be "decomposed" into 64 different chains, DOT can be decomposed into many different chains, while ETH can only be decomposed into 64 chains

**pietjepuk** 20:21
There is only one Ethereum chain. You can build as many rollups as you want on top though, which you could consider "different chains"

**qiuxiao** 20:22
I think that ETH is becoming more and more like DOT.

**pietjepuk** 20:32
Except for some key things like on-chain governance,. Aside from that though, I would say it's not really unexpected that chains converge as technology matures. There probably still are some differences on that front though (BLS signature aggregation I expect).

**qiuxiao** 20:45
What do you think of NII as an L2 layer protocol?

**pietjepuk** 20:48
Don't know it.


### 2021-11-06

**treyzania** 01:01
rollups are *not* part of ethereum in the way parachains are in dot

**3xmd1559sporebraytondingo** 01:06
Is the plan still to start sharded eth with 64 shards, with an architecture that'll support 1024 shards?

**3xmd1559sporebraytondingo** 01:06
This could be the misconception Mr.Dav has.

**norswap** 01:23
A L2 with state sync is not theoretically less secure than Ethereum. It could have the same amount of non-staking validators as ETH, relative to network size. Currently rollups are smaller than mainnet, but that could change.
Such validators only need the L1 state and L2 state, not L1 historical calldata.

**qiuxiao** 01:31
Is there a limit to the number of shards?

**qiuxiao** 01:32
If most of the L2 layers, access the L1 layer at the same time, will it cause congestion and spike the GAS cost?

**qiuxiao** 01:34
Will the unchanged L1 layer drag down ETH in the future?

**qiuxiao** 01:35
ETH is known as a dirt-cheap chain, and its GAS fees are too high these days.

**sky.cactus** 04:34
A rollup with some other state distribution system would need to actually design and build this state distribution system.  I don't think anyone has actually done that.


### 2021-11-07

**badguy_op** 20:11
i am new to rollups so my apologies 

Question-do rollups pay gas fees on l1 chain

**Deleted User** 20:13
yes. but the point is you share the fee with others so it becomes smaller

**Deleted User** 20:14
for example on arbitrum you only have to pay $3 to do a transaction instead of $10 if you just used l1

**Deleted User** 20:14
maybe i misunderstood your question

**badguy_op** 20:17
<@456226577798135808> what about immutable x they dont have any gas fee

**Deleted User** 20:18
i honestly havent checked them out. and there doesent seem to be alot of community support for them so im wondering why that is.

**Deleted User** 20:19
it sounds pretty good tho

**badguy_op** 20:25
<@456226577798135808> thxz for the help

**t0biiiiii** 20:57
Afaik the gas fee gets subsidized by immutablex
so they're paying your gas fee
but since you have to pay 2% protocol fee for trades, it not really 'free'


### 2021-11-08

**Deleted User** 01:58
how many users can Ethereum safely support on rollups? Im thinking if a rollup ended up with 200,000 users. Or more. But then it went offline and everyone had to do the escape hatch thing. Would it even be possible?

**Deleted User** 01:58
i guess it can support millions of people but it would still be a bidding war to get ur funds out

**sky.cactus** 02:02
This was one of the problems with Plasma.  You had to exit within a finite period of time and it is possible that a rush of exits could clog the network so not everyone could exit if that time was too short.

**sky.cactus** 02:02
ZK Rollups are ideal on this front because there is no time limit on exiting or paying attention.  You can show up years later and still exit, even if the entire system went offline. (assuming you have access to the necessary tooling and data)

**Deleted User** 02:04
im assuming this tooling and data would not be easy to come by for the average user but there could just be restoration services then. i mean the person who did go out of his way to secure this tooling and data could help others. for a fee perhaps or something

**hikariws** 02:04
Yep. They charge fee for every NFT trade, that's their fee. IDK if they charge fee for NFT mint too. They claim that in the future they're gonna support transfering NFT to L1, but have no ETA for that. So, until that changes, any NFT u have on IMX is locked there.

**Deleted User** 02:28
so what im getting at is that zkrollups seems too good to be true. basically your deposit will always be insured against failure on the service in questions part. and this insurance is supposedly free. Something does not add up

**sky.cactus** 02:31
The downside to zkRollups is the insanely complicated math, almost no tooling (though this is getting better), and the high cost of proof generation.

**sky.cactus** 02:31
The math/tooling will eventually be abstracted/solved, but the high proof generation costs may end up being a limiter at some point.

**Deleted User** 02:32
i am presuming it will be a limitor in the way that the service in question would have higher computation costs and therefore higher prices. for example DyDx would not be able to have as low fees as coinbase since its computation costs will be higher due to using zkRollup tech. But on the other hand users deposits will have probably the best insurance you can have (the escape hatch thing.)

**Deleted User** 02:34
+ no kyc and so on. and it probably will win depending on how much it costs to run a service on/with zkrollup tech with lots of users. interesting

**sky.cactus** 02:39
With a rollup, only one person needs to generate the proof.  That person can use a super-computer to do so, and we don't need to trust that person to be honest.  This is the saving grace behind the high proof generation costs.

**Deleted User** 02:40
i dont think its gonna be able to compete with CEX tbh. DyDx that is

**sky.cactus** 02:40
It is possible (maybe even likely) that the cost of running the proof generator is insignificant compared to all of the other costs.  Similar to how the cost of running Coinbase servers is likely insignificant compared to their other operational costs.

**sky.cactus** 02:41
The L1 data availability stuff will still have non-zero costs, unlike internal Coinbase transfers.

**Deleted User** 02:42
yes thats it. i think. when you made a trade on DyDx they have to update your balance. and imagine thousands of users doing trades and these balances have to be updated in realtime? if they dont then the point kinda is lost

**Deleted User** 02:43
those updates will not be cheap computational wise if its zkrollup. where as coinbase will be able to it much cheaper becaues they dont do zkrollup. but i could be wrong.

**sky.cactus** 02:43
The cost of the proof generation likely will be insignificant compared to the L1 gas costs of data availability for the rollup.

**norswap** 09:44
Optimism's idea is to just reuse geth sync

**Deleted User** 17:14
if we are completely honest rollups are not really scaling solutions they are more like dapps

**Deleted User** 17:14
but i could be wrong

**treyzania** 17:15
yeah you're pretty wrong

**treyzania** 17:15
right now the tooling kinda sucks but that's just because they're immature

**treyzania** 17:16
rollups intended for *trading* yeah I agree but general purpose ones like zksync are really intended to be general purpose payments platforms

**Deleted User** 17:17
right so all rollups are dapps but not all rollup dapps are focused on payments

**treyzania** 17:18
I would phrase it as: "rollups are scaling solutions (that you can interact with via native dapps or other more general tools)"

**Deleted User** 17:18
i wonder if the layer2 rhetoric will be deprecated like "ETH 2.0" was 🙂 who knows

**treyzania** 17:19
like I expect that wallets in 5 years to transparently move funds around between rollups automatically as needed and users won't need to know anything about what's going on under the hood unless they want to

**hikariws** 17:22
Current solutions are proprietary and only their owners run instances. They are better than centralized exchanges because they are permissionless to withdraw funds, but they have higher computational costs.

**treyzania** 17:24
I wouldn't say they're "proprietary"

**treyzania** 17:25
they're just not cross-compatible

**Deleted User** 17:25
I dont think dydx can remain permissionless tho. how come they are able to have US customers? Their instance is not decentralized

**Deleted User** 17:25
im pretty sure it will just take an email from the SEC or whatever to the DyDx team and they will begin requiring KYC but i could be wrong

**hikariws** 17:27
proprietary as opposed to open source

**hikariws** 17:27
The advantage of centralized exchanges is that they keep higher popularity as long as ppl need to use them to transfer fiat, so there will always be ppl willing to remain on them anyway. They're also cross-network. And ppl that like to have somebody fixing their mistakes can also ask help to cex support.

**hikariws** 17:29
I see L2 as they are now as centalized server/instance where dApps are deployed and run. They have higher computational cost than RDBMS, but they are permissionless on the L1. On a off-chain service, assets are owned by the service's sc. On L2, assets are owned by us.

**hikariws** 17:30
As long as L2 instances are centralized, their owners and dApps deployed on them are subject to legislation. Financial authority may require them to do KYC.

**Deleted User** 17:31
I think we should stop calling rollups L2 and just call them rollups

**Deleted User** 17:31
but that doesent even seem accurate they are just dapps

**Deleted User** 17:31
lol sry

**hikariws** 17:32
I don't see rollups are dApps, I see them as instances that run dApps

**hikariws** 17:33
I understand L1 as the native blockchain(s) and L2 as any off-chain instance that commits to L1 some sort of data to assure security.

**Deleted User** 17:33
i wonder if coinbase fits that definition

**treyzania** 17:33
it does not

**hikariws** 17:33
isn't it a cex?

**treyzania** 17:33
coinbase derives trust from outside

**treyzania** 17:34
L2s derive trust from the ledger they are based upon

**Deleted User** 17:35
well coinbase is off-chain and it commits data to L1 every now and then when user requests withdrawal

**hikariws** 17:35
I hope eventually somebody will develop FOSS rollups

**hikariws** 17:35
but when assets are on them, blockchain see these assets as owned by them, not by their customers

**hikariws** 17:36
customers need their permission to withdraw, they're able to deny it

**treyzania** 17:39
but the trust isn't derived from the chain

**treyzania** 17:39
it's through the legal framework you enter when you use coinbase

**hikariws** 17:43
I don't see L2 ending with ETH shards. I haven't seen any1 say ETH gas price will drop or tps will scale higher than the number of shards. I think they're gonna remain and will eventually run most complex dApps.

**hikariws** 17:44
L2 for simple FTs like Synthetix use case may not be needed, but for NFT games they will remain.

**treyzania** 17:44
shards aren't L2

**hikariws** 17:44
yep

**treyzania** 17:46
oh I misinterpreted what you were saying

**hikariws** 17:47
I wonder if ETH shards will be able to do atomic swaps or if we'll need to transfer tokens among shards so we can make trades.

**treyzania** 17:49
my belief is that the entire ERC20 spec needs to be thrown out to better support multiple coordinated token contracts servicing one asset across all shards

**hikariws** 17:49
yep, but they wanna keep retrocompatibility

**treyzania** 17:49
and then someone can have a shim to wrap that spec in a shard-local ERC20 asset if they want

**hikariws** 17:50
We may have a new multi-shard-friendly standard for new stuff, but they want PoW sc to keep working on the PoS.

**hikariws** 17:52
I also think it's a bad idea to have Beacon chain inheriting PoW blockchain. I think Beacon chain should be lean and only coordinate shards, and The Merge should create a shard that inherits PoW chain. Then we could develop a new standard to make atomic swaps easier/possible.

**hikariws** 17:52
This would make L2 less needed.

**treyzania** 18:00
it's waaay too late to argue in favor of that

**hikariws** 18:00
yep I know


### 2021-11-09

**Deleted User** 20:41
[attachment: unknown.png]

**treyzania** 20:52
where is that from?

**treyzania** 20:54
and have you read this? https://ethereum-magicians.org/t/a-rollup-centric-ethereum-roadmap/4698

**sky.cactus** 21:00
Rollups are a tool/technology/technique that allow you to do more on Ethereum with less gas.  Ideally, Arbitrum, optimism, StarkWare should be a tool that apps use, rather than monolithic pieces of software that exist and are operated.

**nintendox1856** 22:23
hey guys, in ur opinion, what is the best solution to prevent tx spam?

**nintendox1856** 22:23
//high fees no count

**treyzania** 22:26
limit block space

**nintendox1856** 22:26
"The perfect L2" bibliography one day will see the world (for sure)

**nintendox1856** 22:26
yeah block space

**nintendox1856** 22:26
what else

**treyzania** 22:26
encourage people to use L2s if they don't like paying high fees

**treyzania** 22:27
to the chain there is no difference between spam and regular usage

**treyzania** 22:27
off chain protocols are the only way

**nintendox1856** 22:31
i see
off chain protocols => security issues
tx spam => chain load
please tell that i am wrong

**pietjepuk** 22:36
Could you be more specific about what you mean by "security issues"?

**nintendox1856** 22:44
double signing etc

**pietjepuk** 22:46
what is double signing?

**nintendox1856** 22:47
bad acting behavior by validators

**pietjepuk** 22:56
Again, you have to be more specific, or maybe even first read up on things like this. You're making some very vague broad statements, but there are plenty of resources available on how L2 solutions fare when it comes to censorship resistance, how much their state/transactions are secured by L1, and their guarantees (or lack thereof) of data availability.

**nintendox1856** 22:59
will do, thank you <@!397389662085185547>

**pietjepuk** 23:01
Maybe this is helpful https://www.reddit.com/r/ethereum/comments/pmvbbh/addressing_common_rollup_misconceptions/

https://www.reddit.com/r/loopringorg/comments/qq7of9/zk_rollups_explained_why_they_are_the_future_of/

**nintendox1856** 23:04
Highly appreciate!

**nintendox1856** 23:08
brilliant materials


### 2021-11-10

**hikariws** 20:38
IMO, terms are being used in different situations, many times with marketing objectives and not tech ones. As some networks that claim to be sidechains. We should avoid discussing (on the bad meaning) about that, because any terms that becomes popular will star being used by marketmen. As being a decentralized community it's tough to have someone take the authority to set what technologies should or shouldn't use a term.

**hikariws** 20:39
that text fails to explain the difference of L2 and rollup to claim they're different things, and basicaly "there are many different rollup implementations and they're useful for many use cases" doesn't make them not L2

**hikariws** 20:45
If we consider tx spam as actually flooding tx, as bots flooding the network with tx fighting each other for who commits their tx first, and that all tx are worth if commited, then I'd say the cause is indeed low cost tx and therefore the solution would be increasing tx fee.

Other solutions would be limit the minimum duration an account may submit a tx or only increase tx fee for accounts willing to flood. But all these sorts of solutions may be bypassed by the same user using hundreds of different accounts to fake as hundreds of different users. Then we'd need to throw privacy away to be able to identify when the same user is using multiple accounts.

**hikariws** 20:46
If we consider tx spam as a bad actor spamming the network for DDOS or the sorts, then the situation is more complex and only higher tx fee would be able to avoid that, I'm afraid.

**nintendox1856** 21:04
Thank you so much! This is exactly what i'm asked about

**nintendox1856** 21:08
i saw at least 3 cases with successful attacks to networks with pretty solid dev teams and it raised my concern regarding L2 reliability to keep low tx cost

**hikariws** 21:16
I feel that most L2 providers are running their instances on centralized systems. Some are charging low fees because it's very cheap and some aren't even charging tx fees and instead charge % over trades. I haven't seen any atk on any L2 yet, I also wonder how they'd react. Maybe they'd reboot the server and lock funds of attackers.

**nintendox1856** 21:17
running their instances
which is absolutely awesome but for private/corporate networks

**treyzania** 21:17
flood attacks mainly cripple networks that try to scale past what they should be able to, block space is a pretty efficient market in networks that have more constrained L1 block space which keeps verification costs relatively low

**nintendox1856** 21:17
but what about more open

**nintendox1856** 21:20
https://www.reddit.com/r/maticnetwork/comments/o1hpl7/there_is_an_active_spam_attack_happening_to/

**nintendox1856** 21:22
nano network had the same problem and I was wonder what they will do - and as you said - they increased tx fee. Not an ideal solution.

**treyzania** 21:22
That's the problem

**treyzania** 21:22
like there is no good solution that doesn't involve raising tx fees

**treyzania** 21:23
or just accepting the increased costs of verifying the ledger

**treyzania** 21:23
which is even worse because then you compromise on decentralization

**treyzania** 21:24
the way around it is by reducing the number of parties that need to be involved in a transaction in order for it to settle and/or reducing the overall cost of a transaction, which you do with L2s

**treyzania** 21:25
And anyone that says otherwise doesn't actually care about resistance to attack

**pietjepuk** 21:33
Note that L2s and their (centralized) sequencers can also decide to censor certain transactions to mitigate spam (but exit via L1 remains uncensorable, albeit costly)

**nintendox1856** 21:34
yeah, looks like solution should consider the project with understanding these dependencies, like:
a) resistance to attack => less privacy & decentralization, but low tx fees, or
b) doesn't care about resistance => more openness & decentralization, but with risk of tx cost increase

**treyzania** 21:36
this isn't an inherent property of rollups though

**treyzania** 21:36
and there's designs for blind sequencers

**treyzania** 21:37
and other L2 designs such as payment channel networks don't suffer from that issue at all

**pietjepuk** 21:38
Well, you kind of need a base layer (=L1) to always be able to exit to (bypassing the sequencer), so that's why I'd say it's only possible as an L2.

**treyzania** 21:38
sorry I meant about the sequencers being centralized and having the ability to censor

**pietjepuk** 21:39
Ah, no, there's plenty of designs that allow for such scenarios indeed

**pietjepuk** 21:40
Either way I'm interested to see how prevalent spam attacks really would be with fee markets in place. Things get really expensive really fast. (If we're talking about spam attacks as in "filling blocks with useless txs such that no one else fits in anymore")

**pietjepuk** 21:40
DDoS seems more likely imo, i.e. overloading the networking stack

**treyzania** 21:46
submit over tor lol


### 2021-11-12

**potuz** 00:54
I'm concerned about this even on L1 that we have 2 independent network stacks with a strong synchronicity assumption. Seems like calling for spam attacks.

**Deleted User** 22:24
I think there needs to be a regenesis soon and with maybe ½ the current blocksize so an Ethereum lightning network gets a chance to grow because rollups just wont cut it for every day transactions it seems. Maybe every day transactions is not the goal for ETH, but it seems to be a big use case so it would be great to have it 🙂

**Deleted User** 22:30
I think this needs to be seriously considered. In the short term there might be some pain for every day users because fees will go up, but it could actually accelerate rollup adoption which is the goal anyway. Meanwhile people can actually run and sync ETH nodes on raspi PIs etc. and begin building a lightning network that uses eth. The sooner the better 🆘

**treyzania** 22:41
> because rollups just wont cut it for every day transactions it seems.
this is really just a wallet and infra problem, not a problem with rollups themselves

**Deleted User** 22:43
afaik in order to get a cheap fee on the rollup 1) fee on base layer must not be spiking and 2) there have to be many people doing a transaction on the rollup at the same time as you. This seems a bit unreliable 🙂 And even if too many people are doing a transaction at the same time as you on the rollup the fee will actually start going up as well. So it will not be able to compete with a lightning network when it comes to every day transactions but who knows

**treyzania** 22:48
my ideal world involves a payment channel network bridging across multiple rollups

**Deleted User** 22:49
im currently looking into zkPorter which seems to adress the issue i raised but its not an inter-rollup thing afaik

**treyzania** 22:51
it's a validium


### 2021-11-13

**Deleted User** 02:43
do they have instant transactions like LN? thats def an issue for rollups i think. If you have to wait for a batch before a transaction is good. sometimes there are 15 minutes between batches

**treyzania** 03:20
yeah transactions aren't something that you sign and then exists on chain, it's a cooperative process: the destination give the sender an h = H(R) and when the sender learns the R they know the payment has been received

**treyzania** 03:20
and that all can happen in well under a second, less with fewer hops

**sky.cactus** 06:46
See https://eips.ethereum.org/EIPS/eip-4444

**treyzania** 08:11
I mean I feel like this should only be done in conjunction with a regenesis

**sky.cactus** 08:12
What do you mean by regenesis?  This is one of many forms of it.

**treyzania** 08:15
the kind where you have to recover frozen states from before the regenesis checkpoint by posting a merkle proof

**sky.cactus** 08:16
This proposal is only for block header/body/receipt history pruning, not for state expiry.

**sky.cactus** 08:16
Full current state would still be retained by all full nodes.

**treyzania** 08:20
It seems like a change in the network dynamics to keep the state around but not keep the history to get there


### 2021-11-18

**Deleted User** 14:46
Please correct me if i am wrong but exchanges will not be able to easily adopt deposits and withdrawals to rollups due to liquidity issues? they may support ETH, USDT, Maybe BTC? But each token will put a strain on them in terms of manpower etc. because they will have to manage liquidity for each token for each rollup?

**Deleted User** 14:49
That being said where there is a will there is a way 🙂

**.someoneanonymous** 15:40
I would suggest that putting enough ETH on an L2 will create a market for liquidity for other tokens. People don’t just want their ETH sitting on an L2 and not earning any yield. This will incentivize bigger liquidity providers to bridge over tokens and the will more than make up for the L1 bridge fee.

**.someoneanonymous** 15:42
I’m not sure exchanges need to support liquidity themselves.

**Deleted User** 15:44
If they want to support withrawals directly to a rollup the tokens in question must already be in their wallet on this rollup i think.

**.someoneanonymous** 15:47
My guess is that exchanges allowing users to move ETH to an L2 will be enough. If I want a token on the L2 and  can get ETH there, I can buy that token. If I have the token on an exchange and want it on the L2, I can sell the token for ETH, bridge ETH, and buy that token. The exchange could actually do that for me in the background since they’ll have the token in their custody on their exchange and will have ETH on the L2. If there isn’t enough liquidity for that token on an L2 exchange, this won’t work, but it should be good enough for the most popular tokens (which are what exchanges are likely to support).

**.someoneanonymous** 15:48
If I were an exchange, I’d only build up L2 liquidity myself for a token that was constantly being moved on/off and use the open market to handle that in the meantime.


### 2021-11-20

**ryan5th_l6840** 17:08
With the understanding that MATIC is a side chain and not a layer 2, I’ve read that coinbase does something like this, if I understand you correctly. I haven’t tested it, but apparently I can send coins from matic network directly to coinbase, and they do the bridging on their end when I want to sell, but idk if this is true. If that’s the case though, then it seems like exchanges might be willing to do the same with layer 2’s.

**treyzania** 17:12
> when I want to sell

when you transfer funds to coinbase they're no longer your funds, how they manage them is irrelevant and your buying/selling is not related to any chain activity

**treyzania** 17:13
But yes exchanges will want to use L2s and it stands to reason they'll pass on fee savings to users


### 2021-11-22

**juleslevrai** 10:27
is there a way of getting into arbitrum/optimism without using an ethereum bridge ? Maybe polygon->arbitrum/optimism is possible ?

**juleslevrai** 10:36
ok sry thank you !


### 2021-11-23

**symme7ry** 18:25
If the challenge period for rollups is about a week, why not add an extension block / data shard to ETH 1.x right now which only contains calldata for rollups and which full nodes can prune after one week? Is this a good idea in theory but just too much work for a short term hack, or is there something bad about the idea?

**treyzania** 18:41
then it would be hard to know what to do if someone publishes an invalid block that's valid in every way except the calldata is incorrect, that then gets pruned and all you have is the hash when you try to resync the chain from before it was published

**symme7ry** 18:57
ahhh I see, so new people joining the network is the main issue there. But weak subjectivity requires you to trust someone anyway when you join, going back a few months in time. So maybe if the data shard expired after 3 months it would be no worse than weak subjectivity in eth2?

**treyzania** 20:04
I don't think weak subjectivity helps with that

**treyzania** 20:04
like you'd have to tweak it anyways to the point you might as well just have the regular history expiry horizon anyways

**symme7ry** 23:06
not sure what you mean. why would you have to 'tweak it'? and what kind of tweaks do you mean?


### 2021-11-24

**treyzania** 00:48
to make it safe

**treyzania** 00:49
even with the subjectivity checkpoints there could be ambiguity if the state expired before the checkpoint


### 2021-11-25

**treyzania** 16:00
Is anyone working on a cross-L2 payment spec to reduce the effects of ecosystem fragmentation?


### 2021-11-26

**dimitry8570** 17:00
https://mirror.xyz/dcbuilder.eth/QX_ELJBQBm1Iq45ktPsz8pWLZN1C52DmEtH09boZuo0


### 2021-11-27

**Deleted User** 21:32
if/when rollups move toward decentralization will you be able to trust instant payments on them or will you have to wait for a batch and a confirmation on L1? 🤔


### 2021-12-01

**samwilsn** 21:14
Really depends on the rollup and what level of trust you want for your instant payments. As far as I understand it, you can either trust the rollup's sequencer or wait for the batch to make it on chain. Once that happens, it's pretty secure against double spends and other reordering/cancellation attacks.

For an ORU, to be 100% sure, you still have to verify yourself or wait for the fraud period to elapse. Most of the time, you won't actually need that level of security though.

I'm less familiar with zk-rollups, but as far as I understand it, generating the zk-proof can take some time, so you probably want to wait for that?


### 2021-12-02

**treyzania** 03:24
^ or if you *really want* instant payments then use a payment channel, which can be used inside of a sufficiently advanced rollup


### 2021-12-04

**randomishwalk** 14:16
I think technically speaking “proof of history” is not Solana’s consensus mechanism. It is a centralized proof of stake chain — proof of history (to simplify things) is a timestamping mechanism similar to what cell towers do in order to reduce unnecessary costs associated with messaging

**randomishwalk** 14:17
Also this is an excellent resource <@393119312350543872>!


### 2021-12-06

**joshuaisbuilding** 20:45
Hey folks 👋 We've had a PR to add Metis (http://Metis.io), to the ethereum.org layer-2-rollups page. I hadn't heard of it until today though after investigating there seems to be a bit of hype around it.

**joshuaisbuilding** 20:45
Does anyone have any thoughts/insight about this project?

**joshuaisbuilding** 20:46
L2beat has added it already (https://l2beat.com/) but the concern it is too early to point people towards it (98% of TVL is their token). On the upside: they have announced a $100 million fund to help build out their ecosystem.

**potuz** 22:26
Apologies for this <@643099918998831144> but it is somewhat of off-topic, ef decisions of what to include or not in that page, and even the extra info that a donation might influence this, I think goes against the moto in <#745072678079168654>


### 2021-12-07

**void.xyz** 22:14
https://notes.ethereum.org/@vbuterin/data_sharding_roadmap

I’m reading this article and wondering how many units of gas does it cost per byte of transaction data?

**void.xyz** 22:14
IIRC each slot contains 32 bytes of data, EIP4488 proposes to expand this to 1MB


### 2021-12-10

**bholland.eth** 19:14
If the plan is to move a majority of the network usage from L1 to L2s, via rollups or ZK proofs, since all of the actual execution will be happening on the L2 EVMs, is there a need for L1 to continue to support a full EVM since a majority of what it will be doing is just storing these proofs? (pardon my ignorance)

**codeknight** 23:49
As I understand, sharding is intended to address this. There will be shards that only support rollups and not the full EVM.


### 2021-12-11

**treyzania** 01:35
that's not necessarily accurate since rollups are implemented using the evm and it would be overly restrictive to assert one design


### 2021-12-13

**randomishwalk** 00:14
Anyone familiar with Harmony? Technically a side chain and not L2, yes? https://www.harmony.one/

**protolambda** 21:11
Afaik, it's a different (more centralized) L1, not a sidechain, not a L2

**randomishwalk** 22:24
Thanks! Yeah it didn’t seem like an L2 agree there. 

Sorry can you dumb it down for me — what’s the distinction between an EVM compatible alt-L1 vs a “sidechain”? And for the typical user / front-end dApp developer, is there a noticeable practical difference?


### 2021-12-14

**__climber__** 02:50
Not sure these distinctions are always totally clear. Sidechains in particular sit somewhere between L1s and L2s. They are separate chains but connected in some meaningful way like check pointing (posting data to). I would think a bridge isn't enough. L1s are their own chain and not posting data to another L1. EVM compatible means they can run Ethereum smart contracts. And L2s depend on the L1.

**randomishwalk** 04:14
Thanks for the thoughtful response. My impression was that L2 is a very clear definitional and technical distinction. Sidechain vs EVM compatible alt L1 seems less clear cut? 

Maybe it doesn’t really matter and it’s actually more about how “aligned” that alt chain is with the core L1 settlement layer (ie MATIC vs centralized high-throughput, EVM compatible chains)

**randomishwalk** 04:20
Ah so is the distinction the frequency with which another network posts data / messages the L1 chain? Was just thinking through the low gas fee implications vs decentralization & security trade-offs that may come with those lower gas fees. I simplistically view these centralized EVM compatible chains effectively as “load balancers” for ethereum at the moment or separate / wider lanes that ultimate feed back to the same highway (ie ethereum L1). Maybe it’s a bad analogy. Just trying to abstract away from the underlying technical detail to understand it better

**randomishwalk** 04:21
Eric Wall had a good YouTube talk on this, if I can manage to dig it up…

**__climber__** 05:01
Yeah, you may be able to clearly define what an L2 is, but I think sidechains can sometimes share some of those same properties. In the case of matic I remember hearing their validators run on ethereum and the chain wouldn't function if ethereum went away. Although they may be able to transition pretty easily into an L1 if that happened

**digitaloil** 13:39
Hi guys, good day

**digitaloil** 13:39
Wondering how composability will work in L2 regarding shards and also rollup chains.

**digitaloil** 13:39
Is there a way to make truely composable transactions? What if dApps live on different shards or different rollups?

**randomishwalk** 14:53
Is sharding a given though at this point?

**randomishwalk** 14:57
This is a good Q. I am curious about how it differs specifically based on the type of rollup (and variations of it)—ie optimistic vs zk (and within zk, SNARKs vs STARKs)?

**thetaoist** 14:59
Love it. Dibs on StarK Sqaud

**randomishwalk** 15:02
Then rolling it allll the way back up — how does this all affect me as a casual user of dApps built on blockchain and as a potential dApp builder? I’ve read all the vitalik posts on this and work from other client teams and it seems like the roadmap / timeline on making these rollup solutions 1) functional and then 2) practically usable for someone who is not an expert on the nuances at the protocol level?

I suspect the answer is “we will see what happens” but I’m not a coredev clearly nor am I deep into StarkWare’s moon math so pls someone dumb it all down for me if you can 💀

**digitaloil** 15:58
There could be advanced bridging between rollups and chains to enable true composability. But I haven't read anything about a plan to be able to allow composability, which is something needed for the ecosystem to compete against more bloated/centralized chains like AVAX, SOLANA

**treyzania** 16:45
imo the ecosystem just isn't mature enough

**treyzania** 16:46
specs for cross-rollup interactions will emerge over time

**randomishwalk** 17:18
I suspect they will / already are running into the same scalability issues without a very credible path to true scalability (centralizing to scale is not very credible. I would personally rather use AWS + Snowflake if I wanted the most performant database in the world)

**randomishwalk** 17:19
The folks over at Cosmos may have something interesting cooking. More at the L1 level though. Isn’t Hop protocol working on ethereum-centric L2 bridging?

**treyzania** 17:20
I don't know a lot about that but I meant efficient bridges between rollups through L1

**randomishwalk** 17:21
Ah yes no yeah totally understood. It’s an interesting problem. ie how something built on StarkWare for example might be able to interact with something built on arbitrum / how gas efficient would it be / txn finality speed

**randomishwalk** 17:22
Fwiw I don’t think starkware is technically 100% committed to only building on top of ethereum. That is an assumption I think & it is way too early to figure that out

**randomishwalk** 17:24
Or said differently, I don’t have high conviction that zk technology will ONLY emerge on ethereum. But it is very clear based on the latest from those guys that ethereum is the de facto settlement network, for now

**digitaloil** 19:30
good performance but no EVM on AWS

**treyzania** 22:19
I mean you can run an evm interpreter on aws


### 2021-12-21

**randomishwalk** 22:17
Anyone want to start a #layer 3 channel…https://medium.com/starkware/fractal-scaling-from-l2-to-l3-7fe238ecfb4f


### 2021-12-22

**codex0468** 01:55
hi


### 2021-12-24

**smartcontracts.eth** 01:01
Well hello there

**karl.tech** 01:02
Hihihi

**timbeiko** 01:03
<@!851595749581127740>

**smartcontracts.eth** 01:03
Let's get this party started


### 2021-12-27

**nightman4173** 19:50
can anyone suggest a good intro overview of zk rollups for a technical audience? know eth, don’t know anything about zk

**sky.cactus** 20:00
What level of technical depth do you want?  The cryptographic concepts?  The technical concepts?  Or just the user-facing concepts?

**nightman4173** 20:06
Like API documentation level. High level/abstracted overview of how to integrate it into a project without delving into low level library details. No math if possible 😬

**birdman2027** 20:09
Maybe https://loopring.org/ offers a technical deepdive

**sky.cactus** 20:12
Check out StarkWare docs and blog posts.

**birdman2027** 20:17
https://www.youtube.com/watch?v=mOm47gBMfg8


### 2021-12-29

**sky.cactus** 06:15
I'm concerned about the pattern of calling "Ether held on an L2 ETH" because I have a strong suspicion that once L2s are common, we'll see a *lot* of users sending L2 ETH to places that only accept L1 ETH or only accept certain L2 ETH.

**sky.cactus** 06:15
I think we (community) should really strive to label L2 ETH and tokens uniquely, and not call them by the same name when they are on different networks.

**sky.cactus** 06:15
For example, you may have Arbitrum-ETH or Arbitrum-USDC, but you don't have ETH on Arbitrum.

**sky.cactus** 06:16
Then when someone says, "send me ETH" it is explicit that they mean "send me L1 native ETH" which is different from "send me WETH" or "send me Arbitrum ETH".

**sky.cactus** 06:17
Various L2s can perhaps come up with short terms/symbols for their L2's, maybe it is `ARBI-ETH`  or something.

**treyzania** 06:37
I asked a while back if there was anyone working on standardization for rollup-aware address or payment url formats or anything of that nature

**treyzania** 06:38
I didn't hear anything about it but if cross-rollup swaps (hop, etc.) become popular and multi rollup wallets work well it's probably something that would go a long way to improve usability

**sky.cactus** 06:55
I *think* that is a separate problem.  There are some situations where you have a payment URL that you can open in your wallet.  There are *other* situations where someone just says "send me ETH, here is my address" (no payment URL).

**sky.cactus** 06:55
It is the latter that I'm worried is going to have a lot of confusion if we call L2 Ether "ETH".

**bearjew6187** 13:18
hey! asked in 'uncategorized' but perhaps it's more fitting here.

I'm trying to get the gist of sharding and understand the suggested rollup architecture after the sharding phase. Some questions I have so far:

1. Where exactly does EVM execution happen after sharding is introduced? Looking here https://hackmd.io/@vbuterin/sharding_proposal it seems that a shard block is just a data blob.
2. It's probably dependent on my previous question, but what shard information do I have available when executing txs. IIUC the beacon block has the headers of all shard blocks, but I'm not sure what this means for execution
3. Assuming 2 is approximately true, would I have access to all historical shard headers?

**treyzania** 16:38
I don't think we should be burdening users with having to think about which rollups other people they want to pay (or be paid by) are using, eth should be eth and the wallet should have some way of knowing if the payment can work as the users expect it to

**treyzania** 16:39
which would necessitate either a new addr format or something of that nature (or some global registry of where to send funds by default I guess?)

**sky.cactus** 17:18
Hiding this from users just makes the problem even worse.

**sky.cactus** 17:18
If some exchange accepts ETH and you send Arbi-ETH you are in for pain and suffering.

**sky.cactus** 17:19
Or if they have different receiver addresses for different L2s.

**sky.cactus** 17:19
While sure, in a perfect world the address would include something like a chain ID, that isn't the world we live in sadly.

**birdman2027** 17:20
I am not so fond of your Discord name...

**bearjew6187** 17:20
😦 how so, you don't like bears?

**moatazelmasry** 17:21
anti-bear

**treyzania** 17:23
I don't think there would be anything wrong with introducing that

**sky.cactus** 17:23
I think pragmatically, it wouldn't be trivial to get wide adoption.

**sky.cactus** 17:23
Getting people to just call something different is marginally easier.

**birdman2027** 17:23
I understand the reference to the Coen brothers movie, still it's offensive.. at least to me. I do like bears 🐻 so don't worry about that part.

**treyzania** 17:23
It adds complexity but exchanges need to do work to support L2s anyways

**bearjew6187** 17:24
it's a tarantino movie btw

**birdman2027** 17:39
you're right.

**treyzania** 17:47
I think this adds confusion though, you'll have people asking what's the difference between ETH and Arbi-ETH

**treyzania** 17:47
Which, there is

**treyzania** 17:47
But they're equivalent

**sky.cactus** 17:47
That is exactly what we want.

**sky.cactus** 17:48
It is better to have people ask "what is the difference" than assume two different things are fungible.

**treyzania** 17:48
but it leads to making rollups seem like second class citizens

**sky.cactus** 17:48
They are very much not equivalent.

**sky.cactus** 17:49
Having Arbi-USDC and Arbi-ETH I don't think means Arbitrum is a second class citizen.  And Arbitrum may have its own native tokens that aren't on Ethereum.

**sky.cactus** 17:49
I agree with you that chain specific payment URLs are superior.  I am *very* hesitant to allow the perfect to be the enemy of the good though.

**sky.cactus** 17:50
Also, even if we did have chain specific payment URLs, we would still need the ability to communicate about ETH on Arbitrum separately from ETH on Optimism.  Those are different tokens and in conversation there is value in referring to them separately.

**sky.cactus** 17:50
They have different risks, possibly different values at any given time, etc.

**treyzania** 17:56
Well yeah "equivalent" is the wrong word to use, I'm not sure what is


### 2021-12-30

**bearjew6187** 06:36
thanks for answering!

I'm still vague on some basic issues. In the original suggestion, where does EVM execution happen? I understand that the shard is just a blob, but somewhere EVM txs are sent and executed, so I'm trying to understand exactly where is this "somewhere" (just regular eth1 txs operating on the state, orthogonal to the beacon chain?) and what shard data would I have accessible there. In particular, rollups would at least need access to historical blob commitments in the execution environment.

I still need to go deeper into the new suggestion (only read the tweet so far) but it seems to focus more on the security/simplicity tradeoff rather than the relationship between execution and data shards. Perhaps I'm missing the fact that blobs can actually be a part of the tx, and the protocol specifies that if its included in a beacon block, the blob must be included in the relevant shard (this would allow synchronicity)

**bearjew6187** 07:03
Ok he's actually talking about exactly this, blob is calldata of the tx that goes to the shards in the same beacon block the tx was included in.

"Rollups do not need to implement awkward shard scanning logic. Data addressed to them can immediately be labeled using L1 transactions" - so it seems that the situation was close to my imagination, in the original suggestion, a rollup would need to find the shard block in which his data was included, and attach, say, this block number to the rollup's state update transaction (in order to have access to the blob commitment, similarly to how today we can get the hashes of previous blocks)

**treyzania** 08:56
I don't completely understand how rollup contracts have access to shard data blobs

**feedthefed** 09:03
I don't have a direct confirmation for this, but I assume that we have an opcode for
get_blob_commitment(shard, i)
which returns the blob header of the i'th last block in the given shard

In the new suggestion it is just plain old calldata, i.e. a tx is (execution_info, blob) and you have an access to the blob_header in the execution as they're coupled, but I guess you would still use the above sometimes.


### 2022-01-06

**yblue19** 15:25
n00b question on L2: I'm told that people can always circumvent L2 to withdraw fund directly from L1. Therefore, L2 can be more centralized because people have alternative in case there is censorship. Is this true? By "fund", does it mean ETH only or any other ERC20/751 tokens? I have a hard time imagine how that would work if L1 is just a pure data shard, in which case all it understands is a bunch of 010101 and I don't know how fund transfer would work.. Thanks!

**treyzania** 16:16
without talking about specific protocols it's impossible to give concrete answers

**treyzania** 16:16
there's a wide variety of L2 designs

**yblue19** 16:17
let's say Arbitrum + zkSync?

**treyzania** 17:17
so there's always going to be some amount of execution happening on L1 to manage the rollups and major infrastructure like makerdao and other ERC20 assets

**treyzania** 17:18
centralization of L2 sequencers right now is a practical concern to make it easier to build, but that's not a fundamental constraint that can't be overcome

**yblue19** 17:49
ok maybe I didn't understand the roadmap well. I thought the idea was to do sharding without the power of execution (data only) and for the purpose of only used by rollups...

**pietjepuk** 18:49
There can still be a contract of sorts no? Such that you can force a withdrawal. And said contact would then reference and check against some data on the shards to validate your request (or validate some proof you provide against it? This quickly turns into moon math to me)


### 2022-01-08

**yblue19** 02:52
I’m not really sure. Hopefully some experts could help out. By reading vitalik ‘s doc my impression was not. But I only understand 1% of what he said. ..

**yblue19** 04:24
> Is this censorship? Yes, it is, but there’s a catch here: you can always exit with your funds from Ethereum if you’re unsatisfied with the experience, and due to competitive pressures, the rollups/volitions will be well incentivized to only reject the worst offenders heuristically. So, it’s more of a weak censorship than web2-like censorship.
https://polynya.medium.com/transaction-quality-trilemma-4af36704590b


### 2022-01-23

**Deleted User** 04:07
Arbitrum's team fair-ordering research they want to implement when decentralizing the Sequencer:
https://eprint.iacr.org/2020/269.pdf 
Just dropping it here in case someone finds it interesting (I myself do not understand any of this)


### 2022-01-24

**yblue19** 03:23
I spent a bit time reading optimistic rollup but I couldn't understand why fraud proof is useful.. Still a complete n00b so highly appreciate if someone could point me to the right resources.

I assume fraud means some invalid transaction (e.g. a hacker spoof a tx to double spend my USDC elsewhere on L2). 

If there is no fraud, no one really need fraud proof.. If there is indeed a fraud, it takes up to 7 days to be detected. When the fraud is detected, what's going to happen? Revert L2 to pre-fraud block? But that seems both unlikely and ineffective. There are many other transactions unrelated to the fraud committed after the fraud tx that would have to be reverted. Even if everyone is ok to revert everything, the money is likely already gone - withdrawal to an CEX onramp or swapped away to another L1 via liquidity bridge.. Yes it didn't get committed to L1 Mainnet but that seems no longer useful.. Anyway, I'm quite puzzled.

**treyzania** 06:01
No if there's no fraud it takes the grace period for it to be locked in, if there is then it can be proved immediately

**treyzania** 06:03
the "optimisic" part is that the "compactified" txs data is mostly ignored unless there is fraud, the new state root is marked as pending and that's it


### 2022-01-26

**dcposch** 06:10
So the latest Elon tweet is him asking McDonalds to accept doge. (A ridiculous request for many reasons, starting with the fact that doge has the same fundamental scaling limits as other L1s.  People would quickly end up paying $5 transaction fees on a $5 happy meal.)

This sent me down a thought experiment, though...

**What would it take to move an  entire existing cryptocurrency onto L2?**

Not via a sequence of steps each user has to take--wrapping, going thru a bridge etc. I mean via a hard fork: "just upgrade your Doge wallet. starting at block X everything's going to be on a rollup".

Sketching out what this would take:

- Governance process on the source chain to build consensus. Similar challenges to The Merge, in the sense that miners would stand to lose their rewards.

- A smart contract on the rollup. The contract tracks the source chain like a light client, verifying proof-fo-work. I made a prototype of this for Bitcoin: https://bitcoinmirror.org/
...Doge would be a more difficult, since it uses scrypt PoW which is more expensive to verify than sha256. Should still be doable on L2.

The point of this contract is to have a trustworthy view, *within the rollup* of the state of Doge as of the fork block.

-  Another rollup contract that implements ERC20 and serves as the new canonical Doge post-fork.  This contract would also verify ECDSA signatures to allow spending from an existing Doge keypair.

You'd need cooperation from the rollup to accept transaction fees in the new token, rather than in Eth. You'd likely have something similar to Optimism's predeployed gas price oracle to report gas prices denominated in the new token.

The coin could either remove issuance, or keep the same  schedule + redirect post-fork issuance into a community DAO treasury.

Curious if anything like this has ever been spec'd in more detail.

**Deleted User** 07:39
The reasons why people don't migrate to L2s vary: some people wait for a truly secure rollup, some wait for more liquidity, some wait for more dapp integrations. Which is hard, because if everyone is waiting for other people to make the first move, nothing will change. Even though a hard fork like this would solve this problem, it could be also achieved in a more simple way by introducing incentive mechanism like calldata cost reduction in EIP-4488. A hard fork would also eliminate the migration costs, but personally I don't think they are a problem anymore. Even if you are a small user, you can just deposit to Binance & withdraw to Arbitrum.

**dcposch** 07:50
^ for clarity i'm talking about the possibility of *other, non-Ethereum-based cryptocurrencies* like DOGE using ethereum L2.

applications and tokens currently on eth L1 moving to L2 is an easier problem that's been explored pretty extensively.

**Deleted User** 16:36
ah, i see. Interesting thought, but I guess it would be hard to reach social consensus on that. I don't think you could convince every doge guy to switch, so their network would probably split into the original one and the L2 one. And things like that always scare people off.


### 2022-01-29

**un7c0rn** 03:40
I've been trying to wrap my head around the data availability problem and how it relates to L2 scaling solutions and I feel like there's a gap in my understanding / reading of the material that's out there. I think I get the idea that a node can construct a block which withholds transactions, yet is still a valid block, but I don't quite see how that creates an advantage.

**un7c0rn** 03:40
I'm also confused about how rollups solve this, e.g. by requiring transactions / calldata to be written to L1 –– couldn't the L2 operator still withhold from writing those transactions to the main chain, in the same way that it would withhold them from blocks on L2?


### 2022-01-30

**meowbroski** 10:07
Hey, i want to benchmark Ethereums L2 scalability... is this even possible ?

**meowbroski** 10:07
I also want to try to basically benchmark different ideas for scalability

**meowbroski** 10:08
im writing my CS thesis about Ethereum scalability


### 2022-01-31

**lakhoe** 10:12
Is there any optimistic rollup that has managed to implement BLS signature aggregation as mentioned here: https://ethresear.ch/t/the-optimal-snark-less-on-chain-scaling-solution/4790/6

**pietjepuk** 10:19
They often say "We at SKALE <...>", so that maybe? Not sure if it's a rollup or what though


### 2022-02-02

**randomishwalk** 06:30
not sure if appropriate for this channel but figured I’d ask around here — anyone familiar with Celestia? 

https://blog.celestia.org/celestia-launches-devnet/

**randomishwalk** 14:50
Flagging an interesting academic lit review that I found on scaling solutions. It is admittedly dated (mid-2020) but figured I'd flag for folks here to skim if of interest. Interesting how far we've gone since then! There's no mention of rollups or zk in here...<:Morty_mad:932713194521243648>
[attachment: Scaling_Blockchains_A_Comprehensive_Survey.pdf]


### 2022-02-03

**milimaxian** 08:03
Is there any place to see which L2 dapp integrations are most used? In terms of value


### 2022-02-05

**treyzania** 13:02
https://l2beat.com


### 2022-02-25

**gasolin_** 14:42
https://ethhole.link/layer2


### 2022-03-02

**Deleted User** 13:54
https://medium.com/offchainlabs/introducing-anytrust-chains-cheaper-faster-l2-chains-with-minimal-trust-assumptions-31def59eb8d7


### 2022-03-04

**Deleted User** 02:03
https://medium.com/ethereum-optimism/the-road-to-sub-dollar-transactions-part-2-compression-edition-6bb2890e3e92
TLDR: On 3/24, Optimism will implement a zlib compression (without dictionary for now) in their rollup, which is supposed to reduce fees by 30%-40%


### 2022-03-05

**rabia7933** 07:35
how the data shards in ethereum is solving the data availability problem of rollups? will it handle the smart contract data too?

**treyzania** 10:33
data availability sampling

**treyzania** 10:35
essentially blobs of data are split up and validators make some proofs that "they *really* have the data"


### 2022-03-14

**elyx0** 22:16
hello, how do they do they put `block.timestamp` back to accurate after a stop (ie:polygon) ? I had seen on ethereum.org `Check that the timestamp of the block is greater than that of the referenced previous block and less than 15 minutes into the future`

**treyzania** 22:26
Polygon is not a layer2 and also functions differently enough from Ethereum that that would be better asked in a Polygon specific setting.  That restriction might be relaxed.


### 2022-03-15

**sky.cactus** 04:11
You can jump forward by a large amount on Ethereum L1 (I know nothing about L2).  On L1 everything would just work.

**elyx0** 04:15
so if I lock 20millions to be released by the first caller on my birthday, there might be an incentive for miner to accelerate to it?

**sky.cactus** 04:18
Yes.  Timestamps on Ethereum under Proof of Work are manipulatable on short timescales.  Meaning they may be off by a minute or two, but they will (over time) always end up approximately correct over larger timescales.


### 2022-03-17

**trent_vanepps** 19:48
anyone have a comprehensive, recent overview comparing zk-rollups and optirolls?


### 2022-03-18

**abcoathup** 01:53
Norswap’s optimistic perspective of optimistic vs zk rollups

https://twitter.com/norswap/status/1494763568843132931?s=21

**sky.cactus** 06:58
Sure:  ZK Rollups are better, but harder to build.  Optimistic Rollups are worse, but easier to build.

**sky.cactus** 07:01
> The second advantage of zkRollups is the absence of a withdrawal period.
> This advantage is also a curse. You might know that Optimism recently paid the largest bug bounty in history (2M$) for an infinite money bug.
> But if the bug had been exploited, the withdrawal period would have allowed us to rollback the chain to mitigate the damage.
(╯°□°）╯︵ ┻━┻
(from that thread) This is only a viable strategy if you have a centralized/permissioned system with an intentional delay baked in and the ability to *rewrite history*.  You can build such a system with a zkRollup just fine, *or* you can build an actually permissionless system with a zkRollup.

**killari.** 07:04
Optimistic rollups can be bit cheaper as you could just use layer 1 for storage and you don't need proofs at all.

**sky.cactus** 07:05
How does that make them cheaper?

**killari.** 07:05
you just store data with no computation

**sky.cactus** 07:05
Oh, no need to validate a proof?

**killari.** 07:05
yup

**sky.cactus** 07:05
That is true, but it fades with scale to the point of inconsequentiality.

**killari.** 07:05
I think so yeah


### 2022-03-22

**awmacp** 07:33
Hi, can anyone point me to some research literature on the security model of optimistic rollups?

**killari.** 08:10
have you checked the sites of such rollups if they point to any?

**awmacp** 08:13
I've done some searching of that nature (also Google, arxiv) and will do more, as well as asking on here.

**lattechad** 11:26
I've recently read that the Ethereum Foundation are working with Loopring on a zkEVM for the Loopring protocol. Is there any info on how this is progressing and when we might see it live? Is this the only zkEVM that EF has played a part in developing?

**treyzania** 20:57
I don't know if EF worked on it but zksync has deployed a prototype of their version to a testnet


### 2022-03-23

**jadler2664** 02:08
Section 3.4 (which I now realize has a typo) https://arxiv.org/abs/1904.06441

**awmacp** 06:22
Yep, in fact I already had this paper on my reading list. Thanks!

**awmacp** 11:49
I realise I didn't correctly describe what I'm looking for. Does anyone know any work on the incentive structure for optimistic rollups? Specifically the incentives for producing fraud proofs and possible attack vectors. In the papers I've seen, the subject is only treated very lightly, if at all.

**jadler2664** 14:39
You're asking a leading question, which is a big no-no if you want to get to the truth! The verifier's dilemma only exists in academia. Thousands of full nodes are running for Bitcoin, Ethereum, Solana, etc., and all without direct in-protocol incentive.

The incentives for verifying the rollup chain and producing fraud proofs really aren't complicated in practice. See section "Fast Withdrawals: Liquidity Providers" here: https://ethresear.ch/t/trustless-two-way-bridges-with-side-chains-by-halting/5728/

**awmacp** 15:10
How is it a leading question? I'm asking if anyone has written about a subject. Yes, it is academic.

**awmacp** 15:10
Thank you for the links


### 2022-03-24

**sky.cactus** 05:45
Sadly, for a lot of projects there aren't incentives.  😢 I have participated in discussions around them, but they are relatively hard and all of the solutions I have seen proposed have some kind of tradeoff.

**awmacp** 05:59
That is indeed my understanding. Can you say anything more about proposed solutions you saw?

**sky.cactus** 06:00
Most of the solutions I have seen sacrifice censorship resistance by having a permissioned sequencer.  This sequencer usually receives money in the form of fees, but they have censorship powers and if they go offline the system stops working.

**sky.cactus** 06:02
Ideally, sequencers are not permissioned and you have some mechanism that allows for rotating through them.  One can imagine a setup where anyone can place a bond to be a sequencer and they get fees for doing their job.  This creates a troll vector where someone can produce L2 blocks but leave them empty, but they get their bond back at the end.  Because of this you really want sequencers to rotate pretty quickly so a troll can only censor for a very short period of time (like in Proof of Work or Proof of Stake).

**sky.cactus** 06:03
This still leaves the problem of how to get transactions to the right sequencer though.  You can do a gossip network, but those are hard to design/build well.  You could have people send their transactions to the "next few sequencers (which register their endpoint when they bond).  I think this is probably the best option I have seen.

**awmacp** 06:51
If I understood correctly, these sequencers are responsible for ordering messages in the rollup inbox. Does this address the matter of incentivising fraud proofs? If so I'm not seeing it.

**sky.cactus** 06:53
Ah, no.  The fraud proof incentive problem is separate, and also poorly solved IMO.

**sky.cactus** 06:53
The one nice thing about fraud proofs is that anyone can run a verifier and you only need one honest verifier.

**sky.cactus** 06:53
You still should have an incentive scheme, but you can always fallback on "you should run your own verifier".

**awmacp** 06:55
I agree. One verifier seems like a reasonably modest assumption, even if the incentive analysis doesn't quite work out

**awmacp** 06:56
thanks for the info!


### 2022-03-25

**randomishwalk** 17:19
Just read this piece here from <@!238630472522006528> and had a couple questions for the group here:

1) On the topic of DA withholding attacks for scaling solutions that employ offchain DA, have there actually been examples of this happening? Or is this more of a theoretical, “this could happen in the future maybe” type of situation? 

2) Which self-dubbed “rollups” today have robust L1 exit mechanisms? Vs others that claim to be secure rollups but actually still don’t have great exit mechanisms in case of the execution layer failing or becoming corrupted?

https://polynya.medium.com/updated-thoughts-on-modular-blockchains-ce1b159fa1b3

**Deleted User** 17:26
To question 2: this probably doesn't answer it in full but if you go to https://l2beat.com/ and click a rollup name they have some nice "Risk Summary" sections there.

**randomishwalk** 17:36
Yup! Thank you 🙏 . Yeah I’ve read through those and seems like there’s quite a few trust assumptions made even for the more trafficked rollups. Was hoping for a 2nd take here

Don’t know the L2beat research team so am asking around to make sure I don’t miss anything / in case their info is outdated!

**randomishwalk** 17:37
Tbh am much more focused on DA unavailability. Given that seems to be the key to understanding rollup economics and the realized/actual security trade-offs made amongst those and between true rollups vs off chain DA (which is obviously cheaper & an easier problem to solve)


### 2022-03-26

**sky.cactus** 15:11
L2Beat is impressively on the ball for their risk assessment page.  Right now L2s are all centralized in some way (except Fuel, which was just a prototype and isn't maintained).

**randomishwalk** 16:40
I mean if the end goal is to optimize execution, block producing / sequencing of transactions being relatively centralized is an inevitability no?   So the key to a robust system would be DA + a broad base of nodes verifying proofs + easy exit mechanisms (and I guess robust cryptoeconomics for optimistic designs) in case of sequencer downtime

**randomishwalk** 16:41
But yes L2beat is an excellent resource. Also wtf is metis…

**taulepton_** 18:18
you can decentralise the sequencer and still achieve highly performant sequencing.

**Deleted User** 19:30
Question on EIP-4844 + L2: In the FAQ vitalik mentions optimistic rollup fraud proofs will need to use the entire content of a relevant blob as calldata. At 125 kb/blob we're looking at up to 2 million gas in calldata. Is it just agreed upon that fraud proofs are gonna be extremely expensive? What about when full danksharding rolls out and x16's blob sizes?


### 2022-03-27

**randomishwalk** 01:04
That’s fair. I’m just suggesting perhaps that the bottleneck isn’t really the sequencer, which I view as more of a redundancy and network resiliency issue. Maybe there’s a happy medium where you get benefits of resiliency & uptime with distributing the sequencer set more than they are today (early days obviously) but maintaining the large design space to innovate on execution & performance (some of the StarkNet rendering stuff from guiltygyoza is kind of remarkable). 

Rather it’s having a working proof system + lots of people verifying what the rollups post to L1, and continuing to push on that via trust-minimized light clients 

I guess it’s all a matter of finding the optimal trade-offs points to maximize against 🤷‍♂️

**sky.cactus** 09:06
Too many people trade off censorship resistance IMO (see all L2s available today).  I think we need at least *some* L2s, particularly zkRollups, to be censorship resistant.  If all we have is censorship resistant L1 and a bunch of censorable L2s I feel like we haven't achieved scaling of Ethereum.

**codeknight** 23:56
While I agree, I doubt we will see much progress until the L2s are more complete and have much lower fees. If token swaps are under a penny, then focus will hopefully shift more towards censorship.

**sky.cactus** 23:59
This won't happen if the designs rely on censorability to achieve high throughput.


### 2022-03-28

**codeknight** 00:12
Thats true. L2s are claiming they can port in censorship resistance, but if they are wrong/misleading then we could hit a local maximum where they are all censorable and its difficult to get support for a completely new design.


### 2022-05-12

**sshshln** 17:02
**L2 report vol. 1**📚
A monthly update on Layer 2 protocols is out!

https://twitter.com/Paradigm_fund/status/1524794811903102977?s=20&t=JCPTZIYYvFBlxo8rE__HGg


### 2022-05-20

**chris2_2_2** 18:23
This is awesome your doing great work


### 2022-05-21

**0xsileo** 09:08
hello everybody,

**0xsileo** 09:10
I'm looking to learn more about zk rollups (how they work in practice, how the proof is computed). I've read this article https://ethereum.org/en/developers/docs/scaling/zk-rollups/ but I'd like a more in-depth explanation (math details appreciated). Where can I find such a resource ? Thanks !


### 2022-05-29

**yukiooooox** 19:03
Wrote a thread on the history and evolution of zk-proof, very interesting field, pls check it and feedback me
https://twitter.com/LuozhuZhang/status/1530984087061929984?s=20&t=_6d66haeswHBHNn4cEB46A


### 2022-06-12

**0xyicheng** 12:17
Fractal scaling security design is very interesting, hope to learn more!
https://twitter.com/ChrisYicheng/status/1535954524145299456?s=20&t=QWvpj-K39kfgLnaJNGXsLg


### 2022-07-06

**fangjianwei** 07:41
Is there any project doing rollup as a service or rollup sdk?

**treyzania** 14:23
not quite but there's a few projects reusing optimism's code


### 2022-07-08

**0xyicheng** 10:42
A summary of current rollups and scaling solutions:
https://twitter.com/ChrisYicheng/status/1545353881705623552?s=20&t=6VQUo-TGfNUn8q85oZE23Q


### 2022-07-11

**Deleted User** 19:57
https://offchain.medium.com/introducing-nova-arbitrum-anytrust-mainnet-is-open-for-developers-9a54692f345e

TLDR: Arbitrum is launching a new chain "Nova". It has a committee of 20 nodes and a trust assumption of at least 2 of them being honest. Instead of posting full transactions on L1, the committe posts only "Data Availability Certificates" (= signing of transaction batch hashes?) and exposes servers to download the data by hash. If less than 19 committees are honest, the chain falls back to a normal rollup. At least 2 of commitee members are supposed to be honest. The chain is meant for gaming and social applications.


### 2022-07-20

**Deleted User** 17:28
Today both Polygon and zkSync announced their zkEVM (EVM-equivalent) rollups. zkSync plans mainnet launch in 100 days (testnet launched in February), Polygon testnet launch in Q3 2022 and mainnet in early 2023.

https://matterlabs.medium.com/100-days-to-mainnet-6f230893bd73
https://blog.polygon.technology/the-future-is-now-for-ethereum-scaling-introducing-polygon-zkevm/


### 2022-07-21

**abcoathup** 02:48
+ Scroll pre-alpha testnet
https://mirror.xyz/scroll.eth/XQyXDgyxoefag6hcBgGJFz8qrb10rmSU-zUBvY3Q9_A


### 2022-08-07

**chris2_2_2** 21:00
Will this be like polygon on eth aka you need to bridge to it and its a PoS network?

**treyzania** 21:09
zksync is a rollup not a PoS network

**chris2_2_2** 21:24
I recall when I used rollups before on eth I had to bridge 😅😅 but it was half a year ago so I barely remember it. So I guess no need for extra nodes then.

**treyzania** 21:37
You do have to bridge or swap somehow


### 2022-08-08

**chris2_2_2** 00:06
Ty


### 2022-08-16

**itsfcl** 08:17
what's the process of requesting data from a sequencer on an optimistic rollup (eg : verifiers requesting signatures, the onchain contract requesting the previous confirmed state)

**ralexstokes** 15:19
ultimately implementation-dependent, depending on the rollup


### 2022-09-05

**vmscode** 16:19
Hey everyone, I´ve searched a lot but couldn´t find the answer to this question: Can validators of zero knowledge proof rollups manipulate the order of transactions? How does that work? What prevents a validator from front running their users or implementing sandwich attacks?

If this isn´t the place to ask let me know and I will remove the post, would appreciate any resources or insight, thank you!

**sky.cactus** 17:30
It is the sequencers that have this power, and I don't believe there is any protection provided.

**sky.cactus** 17:31
Really, dapps should be trying to minimize front-running risk for their users.


### 2022-09-07

**arjoon3307** 14:05
What did the "New Msg Count" on arbiscan represent? And why has the Nitro upgrade turned it to "n/a"?

**Deleted User** 14:08
https://discord.gg/arbitrum
You can try to ask here


### 2022-09-12

**0xyicheng** 10:35
This is a thread about Scroll rollup workflow, welcome to read
https://twitter.com/ChrisYicheng/status/1569266811635642369


### 2022-09-14

**johnydony** 08:23
<@665653393485725707> Hello. 
Can I ask your help to join Optimism discord server? 
I can't join with message that invite link is expired.

**johnydony** 08:54
<@218397452309495809> Hello. 
Can I ask your help to join Optimism discord server? 
I can't join with message that invite link is expired.

**johnydony** 08:56
Anyone help me to join Optimism discord?

**norswap** 10:25
https://discord-gateway.optimism.io/

**johnydony** 14:55
Thank you but I got the below message.
[attachment: Screen_Shot_2022-09-14_at_11.54.53_PM.png]

**johnydony** 14:56
If you don't mind, Could you check with the moderator on your side? 
I didn't do anything when I was in optimism discord.


### 2022-09-20

**paperliss** 19:58
What is the reason that everyone seems to think L2's based on honesty proofs are going to beat out L2's based on fraud proofs? Is it just the need for an honest actor to watch over a fraud proof systems and the 7 day lock up, or is it something else?

**qiuxiao** 23:12
👀 Hi, I would like to ask if anyone is interested in the domain name system? I want to make a domain name system


### 2022-09-21

**treyzania** 00:45
yeah the faster finality is a pretty big deal

**treyzania** 00:46
you also don't have to rely on any economic arguments by default to ensure it will work

**sky.cactus** 02:32
It is extremely easy to fall into an unstable equilibrium where no one is running a fraud checker because it is non-zero cost and 99.9...% of the time it isn't necessary.  Once you are in a situation where no one is running a fraud checker, the system can defraud users and not get caught.

**sky.cactus** 02:33
Incentivize fraud checkers is quite difficult.


### 2022-09-22

**endorphin0** 07:24
An app generating revenue on a fraud proof L2 already has an incentive to keep the L2 secure

**endorphin0** 07:26
And if an L2 is even somewhat successful, it means there are multiple apps, including CEXes who probably take fraud proofs very seriously

**ryanleeschneider** 17:08
Micah's point is that if fraud is rare the apps _won't_ be generating revenue from fraud proofs, and in fact are likely to lose money supporting the staff and infra to keep the fraud proof checker online, so the checker might be shut down.   Basically the lack of fraud leads to the lack of checkers, which in turn makes the chain a good target for fraud.  Sure, then once there is fraud (presumably found post-fact) checkers will come back online, but only after some fraud has actually occurred, so there will be windows of opportunity to commit fraud periodically.

 It's an inherently asymmetric issue as well, as an attacker I can always commit a "small fraud" to see if any checkers are online, if they aren't then I can proceed w/ my "big" fraud.

**yokem55** 18:19
Wouldn't 3rd party bridging apps have a pretty direct need for active fraud checking?


### 2022-09-23

**endorphin0** 07:58
Yes I agree with that point, but I was saying that apps on a successful fraud proof L2 can bear the cost of running checkers since they have outside incentives

**endorphin0** 07:59
In the same way that we all have incentives (not financially necessarily) to run Ethereum nodes

**endorphin0** 08:00
Of course checkers are more complex than nodes, but that's why I focused on apps running these

**endorphin0** 08:01
Example: if there's at least one successful exchange (centralized or not), isn't it almost guaranteed that the operators of that exchange would run checkers?

**endorphin0** 08:02
Problem still persists on an L2 without a lot of activity though

**endorphin0** 08:05
For these, there could be some community-led initiative that runs checkers on every L2 that needs it

**sky.cactus** 10:28
This is a tragedy of the commons problem.  Only one person needs to foot the bill to secure the system, and if everyone assumes someone else is doing it then you can get into a situation where no one is doing it.

**endorphin0** 11:09
This makes sense; I'm not too familiar with checkers, but I'm guessing there could be a way to map/crawl them

**endorphin0** 11:09
And see which one is active

**sky.cactus** 11:11
No one has been able to solve this in a censorship resistant and sybil resistant way yet.

**endorphin0** 11:13
This is interesting thank you, are you aware of any resources talking about checkers, except the docs of optimism/arbitrum?

**sky.cactus** 11:13
Nothing specific, sorry.

**endorphin0** 11:15
I think there'll be more talk on it where these L2s start allowing fraud proofs

**sky.cactus** 11:21
I think part of the reason these things calling themselves L2s don't have actual security is partly because it is actually really hard to build correctly.

**sky.cactus** 12:44
The power, IMO, is sourced from the government and its exclusive right to use force.  The wealthy just leverage that to get ahead.  If we stop the wealthy (somehow) from leveraging that power, the power will still exist and still be exploited by those who seek to get ahead.  At best we can do what Russia or China did and change the demographic who seizes that power from wealthy people to politicians or the military or whatever.

**sky.cactus** 12:45
If, instead, we take the power away entirely, then there is nothing left to exploit by anyone.

**itsfcl** 15:32
do non-interactive fraud proofs reduce the finality time of an optimistic rollup?

**joey_02** 19:15
Not sure if this is what you are looking for, but these were the original docs outlining ORUs https://arxiv.org/abs/1904.06441 https://ethresear.ch/t/minimal-viable-merged-consensus/5617


### 2022-09-26

**paperliss** 00:42
I understand that Arbitrum One and other L2s post all their calldata to the L1. Does that mean that deploying an instance of Arbitrum on Arbitrum One would be pointless because all the call data would need to end up on the L1 regardless?

**albusdompeldorius** 08:01
Correct. You might be interested in this article: https://vitalik.ca/general/2022/09/17/layer_3.html (E.g. under "Why you can't just keep scaling by stacking rollups on top of rollups".

**paperliss** 08:30
thank you


### 2022-11-07

**ameya** 20:03
<@486501030046203915> hi, I'm interested in working on the economic cost of censorship ROP given on RIG's notion (https://efdn.notion.site/ROPs-RIG-Open-Problems-c11382c213f949a4b89927ef4e962adf). How do I proceed?


### 2022-11-24

**sky.cactus** 15:11
<@203220829473996800> Do any L2s have a solution to long term data availability yet?  4844 is only useful for censorship resistant rollups if they solve the long term data availability problem themselves, but I haven't seen anyone do that.  If no one solves that, then we end up with L2s that use calldata, or we have L2s that aren't censorship resistant I think?

**protolambda** 15:19
Long-term data-availability is just a matter of state-storage and any form of sync by honest actors. L2s can sync that just like L1 nodes can, it's not the weakest link in L2 chain security, unlike availability of recent data

**sky.cactus** 15:20
I agree it is *possible* to solve.  I just haven't seen any L2 working toward actually solving it.

**sky.cactus** 15:20
If they don't, then 4844 won't be useful for achieving decentralized L2s, only centralized L2s.  I'm not sure we should be prioritizing support for centralized L2s.

**protolambda** 15:20
Besides, most fast L2s already sync offchain, because the L1 availability is slow. That's bad for recent data, but perfectly fine for data that hasn't changed in 2 weeks and has been widely accepted by the L2.

**sky.cactus** 15:21
Do any of them have their own gossip network they sync from?  Or just a centralized server?

**protolambda** 15:22
Optimism bedrock (next upgrade) is introducing p2p, the same gossip stack as beacon-nodes. And in the execution layer part of Bedrock we are about to introduce snap-sync ability via p2p 🙂

**protolambda** 15:23
So you'd snap-sync towards 2-week old data, and then verify it against the output-commitments that already secure the L2 funds on L1, and then sync the last part with blob-data, to not rely on any actor making the latest state available on p2p.


### 2022-12-12

**benharvey.eth** 09:32
Hey guys, hope all is well!

I'm trying to model the TAM for data availability services in 2023. It's a rough model, but my process thus far is:
- Linear regression on Ethereum gas fee revenue to predict 2023 annual revenue
- Assume 80% of transactions occur on rollups, and that all rollups utilise DA services (is this reasonable?)
- The bit I'm struggling with is estimating what % of of this 80% of gas will be spent on DA services, any suggestions on how I could make this an educated estimate?? 

Ty!

**plasmapower** 15:31
Are you including EIP-4844 blobs as a data availability service?

**benharvey.eth** 15:32
I wasn't planning on it - do you think I should?? And if so, why?


### 2022-12-17

**kevvles** 20:44
I'm largely a layman without tech or cryptographic background, so please excuse me if these are stupid questions:

In my mind, the Ethereum L2 (/L3/etc) ecosystem five years into the future will be a spectrum of both public and private networks that are laser-focused on their individual use-cases, but built on top of Ethereum so that there is underlying data composability. 

I only recently realized that I'm taking for granted that private networks can be built on top of Ethereum.

Can (ZK-EVM) L2 networks built on top of Ethereum be private?

As in, could a company build a private (ZK-EVM) L2 on the Ethereum mainnet that can only be accessed by those Ethereum accounts that they have given permission and allow to interact with the network?

Edit: Fixed terminology (I think)

**potuz** 22:08
Yes, that's a perfectly acceptable use case for a private network that wants to leverage Ethereum security


### 2022-12-18

**kevvles** 00:46
Thank you much!

**plasmapower** 05:11
You don't have to use a zk-EVM for this actually, optimistic rollups work as well. In fact, the original Arbitrum usenix paper described it as a private platform! https://www.usenix.org/system/files/conference/usenixsecurity18/sec18-kalodner.pdf

**kevvles** 05:29
Tyty for the info! Will definitely dig into this at some point 🙂

Mostly I was asking because I'm a writer that's building a Layman's guide to crypto with simple to understand language and explanations. To do that, I need to build accurate models in my head - and spot check those models for accuracy when I'm unsure, as with the above question. It's especially crucial because I don't have a computer science background - I don't want to mistakenly pass on models that are flawed representations of the underlying concepts.

I was specifically inquiring about ZK-EVMs because that's the development that is currently at the forefront of my model as the 'most advanced' - which isn't a statement as to its usefulness when comparing it to optimistic rollups, but simply a statement of where they lie in my head among the L2 ecosystem. I was trying to plot out future use-cases - such as 5 years into the future, where companies and organizations might situationally deploy their own private L2 networks atop Ethereum. 

I imagine that the underlying architecture (optimistic rollups, ZK-EVMs, ZK-Stark, etc) of those L2 networks will depend on the needs and interests of the underlying organization. For example, if medical records were to be held in such a private network, I could see the operators opting for one that maximizes security above all else - while another company that deploys a blockchain for inventory purposes seems unlikely to need that security


### 2023-01-20

**0x6c** 23:00
General question from a pleb:

Imagine 2 layer 2s, one with high traffic and one with low traffic. Do they both consume the same amount of CALLDATA/blobspace post 4844, or does the smaller L2 consume less? If so, how is the scaling?

**0x6c** 23:00
Does the answer depend significantly on what type of L2 they are?


### 2023-01-21

**ralexstokes** 00:02
we should define "traffic" and for the purpose of this answer, i'll say we mean "blobspace consumed at L1" ; i will also assume we are post-4844 and no rollup is using call data for data availability; in this case the low traffic rollup would use less data than the high traffic rollup

if traffic is used in a more general sense, or even for some L2 metric, then blobspace consumption is primarily a function of how well the rollup "compresses" to L1; e.g. i could drop a 1kb L2 transaction that has the effect in my L2 VM of doing a token swap and i can persist this entire 1kb object to a L1 blob; i could also be far more frugal w/ the blobspace and just record something 1 byte for token pair identifier, 40 bytes for each party to the trade, and say 8 bytes for the swap amount (so orders of magnitude less data at L1)

**0x6c** 00:37
I'm reading this answer as saying that given equal compression techniques and equal traffic types, the L2 with "higher traffic" will consume linearly more blobspace at L1 post-4844 than the one with "lower traffic"

**0x6c** 00:37
i.e. everything else being equal, performing 100 ERC-20 transfers on L2 costs twice as much L1-gas as performing 50 ERC-20 transfers

**ralexstokes** 00:43
if a rollup has 2x "traffic" then it would consume 2x data

**ralexstokes** 00:43
data in 4844 is priced separately from L1 gas

**0x6c** 00:43
ah, yeah, different market

**ralexstokes** 00:43
so i don't think we can say 100 token transfers on L2 has any relation to L1 token transfers

**0x6c** 00:44
understood. it can only be compared to the alternative L2

**ralexstokes** 00:44
if you take the L1 gas cost for calldata, you can get a gas/byte measure and use that to price data-gas

**ralexstokes** 00:45
but there is no formal relation and the markets fluctuate independently

**0x6c** 00:46
since I already got you cornered here 😄

**0x6c** 00:46
is data-gas the proper term? does it increase/decrease by 12.5% similarly to ordinary gas depending on congestion?

**0x6c** 00:47
ben's recent talk implied a 2 blob target, with 4 blob maximum, similar to the 15m gas target and 30m maximum


### 2023-01-22

**protolambda** 01:46
Data-gas is the proper term. And yes it increases/decreases by approximately 12.5% based on congestion, but not exactly; the mechanism behaves like EIP-1559 but is expressed in terms of total excess instead of a basefee. I think Ansgar configured it to approximate the same elasticity as that 12.5% from EIP-1559.

**protolambda** 01:48
You can read more about the gasprice update rule here: https://eips.ethereum.org/EIPS/eip-4844#data-gasprice-update-rule (also explains how the 12.5% is approximated in EIP-4844)


### 2023-01-24

**winnsterx** 01:34
Hi! Researching about eip-4844 and I keep on seeing the range of 10-100x cheaper for rollups. I understand why it would be ~10x cheaper through the multidimensional fee market and lower data gas price. Rollup's L1 cost will go from 16 gas/byte to as little as 1 gas/byte. But where does this 100x figure come from?

**pietjepuk** 08:18
Where'd you get the 1 gas/byte?

**winnsterx** 17:49
In the initials parameters of eip 4844, MIN_DATA_GASPRICE is 1 https://eips.ethereum.org/EIPS/eip-4844

**pietjepuk** 21:10
That's data gas though, not "normal" gas. They're two different markets with different prices.

**winnsterx** 21:11
I understand that difference. But rollups now post data on calldata which uses normal gas. with 4844, it will start using data gas, hence the 16x drop in fees


### 2023-01-25

**pietjepuk** 08:17
Yes to the first two premises, but I don't see how you get to that last statement/conclusion


### 2023-01-26

**gcolvin** 02:06
Deleted, thanks for calling me out <@301186049323958275>.  I thought I was typing into an ongoing DM, and when I realized much later that I hadn't I had no idea where I had typed.

**abishekbashyal** 05:40
In the context of Eth L2s
After EIP-4844: Proto-Danksharding how relevant will be separate data availability layers like Polygon Avail ?

**sambacha** 08:41
Thank you ser

**sambacha** 08:41
Bless up 🙏


### 2023-02-12

**stevugnin** 16:15
How can I develop my own Layer 2 network?


### 2023-02-13

**kelemeno** 23:39
Are there good solutions for censorship resistance for rollups? Especially wrt cross rollup txs, (forced txs from L1 are easy).


### 2023-02-14

**plasmapower** 16:46
A cross rollup tx is just a L2->L1 message + a L1->L2 message for the other rollup. So you should just need censorship resistance for each individual component, e.g. forced txs from L1 that can do a withdrawal.

**plasmapower** 16:47
and arbitrum delayed messages are fully general, so you can do as complex of an L2 tx you want without the sequencer being able to censor

**kelemeno** 19:36
Thank you, I meant direct L2->L2 transactions as described here: https://wiki.polygon.technology/docs/zkEVM/lx-ly-bridge, or here: https://blog.matter-labs.io/zksync-l3-pathfinder-to-hit-testnet-in-q1-2023-367a425592db . As I understand these do not go through L1, however they need to go through the receiving L2's sequencer  mechanism, so in this sense they are worse than forced txs.

**kelemeno** 19:41
As I understand these are unfortunately less suited for ORs


### 2023-02-15

**kelemeno** 11:38
Also, I think Celestia will also be able to have somthing like these due to their concept of Namespaced Merkle trees https://docs.celestia.org/concepts/how-celestia-works/data-availability-layer/#namespaced-merkle-trees-nmts

**plasmapower** 18:08
fundamentally, to go l2<->l2, you either need commit to l1 or have a trusted oracle. That doesn't necessarily mean you need an l1 tx but the data needs to be committed to there


### 2023-02-16

**kelemeno** 15:08
Yes, but with zk proofs you can commit the L2's state root there, and that contains everything else (the tx data can also be there as calldata or data blob after 4844). So the tx itself does not need to go through L1. But I think this is well established in the links I sent

**kelemeno** 15:08
the big guy  also describes it https://vitalik.ca/general/2022/09/17/layer_3.html

**plasmapower** 16:20
I don't think that's exclusive to zk proofs, optimistic rollups commit to the L2 state root on L1 too, though zk rollups do commit faster. But to get back to your original censorship question, it seems to me like if you can force the chain to advance you can force it to make the L2 state root commitment on L1, which would then let you make the L2<->L2 message.

**kelemeno** 17:24
Yes, so what I'm looking for is if the receiving L2 sequencer set censors (which might be the case for small L2s), then you can force it through L1, but that will be expensive. And I think that via a DA layer, you can force the rollup to look for txs on the DA layer, and receive them. This is what Celestia does to some extent.


### 2023-02-19

**adammbq** 11:24
Hi guys people always say layer 2 use ethereum layer 1 for security. How does it work exactly? Are there relevant readings?

**treyzania** 18:26
The general idea is that "good behavior" in the L2 can be enforced by contracts on L1 by punishing or making impossible misbehavior

**treyzania** 18:26
The specifics vary dramatically depending on particular designs


### 2023-02-20

**adammbq** 00:15
when l2 transactions are compressed and batched then sent to L1 as CALLDATA, how can one (who?) run checks if a L2 state transition is valid?

**sky.cactus** 02:47
Note: it is all theoretical.  At the moment, all used L2s have strictly worse security than L1.

**sky.cactus** 02:47
That is, they have all of the risk of the L1 plus L2 risks on top.


### 2023-02-21

**adammbq** 01:17
Thanks


### 2023-02-23

**_knarb** 13:28
are there any good reads or discussions about attempts or solutions to decentralize rollup sequencers?

**closer__** 20:01
https://forum.celestia.org/t/sharing-a-sequencer-set-by-separating-execution-from-aggregation/702


### 2023-03-30

**nickh663** 21:52
Hi all, quick question on 4844 - are data blobs only for transaction data (making data fees fall) or can you also put proof verification/state root commitments into them (making fixed settlement fees fall)?

**nickh663** 21:53
I'm trying to understand the difference in benefit to optimistic rollups vs zk-rollups from 4844


### 2023-04-15

**boooto** 14:41
Isn't that the fundamental property of layer 2s tho? It will always be more risky than L1 because if it wasn't, everything from L2 should be incorporated into L1

**sky.cactus** 14:43
In theory, L2s should have L1 security minus risk of bug in code.  That isn't how things work right now though.  At the moment L2s have the lesser of L1 security minus risk of bug in code and security of L2 backdoors/admin keys/upgrade keys.


### 2023-04-18

**taempark** 06:38
I'm trying to understand what you mean by "L2s should have L1 security minus the risk of a bug in code". Can you elaborate?

**taempark** 06:41
Cuz I assume the security comes down to the lowest bound at the end of the day. Would love to explore if L2s can achieve higher security than the underlying layer.

**sky.cactus** 07:22
If the L1 is compromised, then the L2 is also compromised.
If the L2 has a bug, then the L2 is compromised.

**sky.cactus** 07:22
That is for an ideal L2.

**sky.cactus** 07:23
The current set of L2s are far from ideal and instead are more like:
If the L1 is compromised, then the L2 is also compromised.
If the L2 keyholders are compromised, then the L2 is compromised.
If the L2 code is compromised, then the L2 is compromised.
If the L2 governance is compromised, then the L2 is compromised.
If the L2 changes the code, any of the above could now be possible where previously they weren't possible.

**taempark** 07:28
Gotcha. So you mean that the security comes down to the lowest bound of all components comprising L2, and current L2 has many other weak components besides L1 security and L2 code bugs.


### 2023-04-21

**0x1984** 01:29
their sequencers are the biggest concern - can crash at high load, be hacked and be shut down.

**taempark** 01:31
Gotcha. Will sequencers be concerned once they are decentralized?

**0x1984** 01:39
Yes, but I do not know how it can be decentralized - it will need to reach consensus again if decentralized, then it's other ETH chain.

**ajsutton** 01:53
There's quite a wide range of possibilities for decentralising sequencers and they don't make it split from the L1 (ETH in this case). The L1 consensus still controls the "safe" part of the chain that has batches submitted to the L1, the sequencer system just needs to reach agreement on the unsafe part that builds on top of that until it is submitted back to L1.  There's a bunch of details depending on the specifics of the system used obviously.

**ajsutton** 01:54
Also worth noting that having the L2 sequencer go down doesn't necessarily mean the chain doesn't progress and users can't perform transactions - they just have to submit them via the L1 which is more expensive, slower and generally more difficult. So definitely not ideal, but that ability is a big part of what makes an L2 an L2.


### 2023-04-27

**narl_14** 09:23
Hey, can someone help me know how are sequencers elected to sequence transactions? Are they selected from a validator set using an algorithm or are they completely controlled by the rollup operator or a trusted third party? What is the algorithm for selecting the sequencer for each rollup block? Would really appreciate a response. Thanks!

**jgm** 15:38
<@&595685821026271242> ^^

**treyzania** 19:35
It depends entirely on the rollup in question, it can be done in any way


### 2023-04-28

**ummah471** 09:00
I have a question.

**ummah471** 09:01
is a geolocked l2 over local cellular network feasible is that l2 is for minimal payments

**ummah471** 09:02
could be an l1


### 2023-04-29

**narl_14** 19:43
Thanks! Would you be able to share some example where it is rollup operated and completely decentralised? Would love to go through their documentation

**treyzania** 19:58
Most rollups at the moment just have a centralized sequencer, except Fuel I think?  I don't know if Arbitrum finished their upgrade yet.  But here read this: https://vitalik.ca/general/2021/01/05/rollup.html


### 2023-05-03

**narl_14** 16:25
Thanks <@129305432891195393> , really appreciate your response


### 2023-05-14

**manager1knordtech** 06:59
What month is the mainnet?


### 2023-06-08

**dogan.eth** 10:29
https://fuel-labs.ghost.io/token-model-layer-2-block-production/ Good read about this topic.


### 2023-06-29

**fakedev9999** 15:41
https://medium.com/@kroma-network/the-road-to-kromas-decentralization-38f8e46df442


### 2023-06-30

**varunkcs** 10:31
Hey All, Big doubt that's been bothering me. I understand that l2s will have a roll-up contract on l1 that is expensive. My question is how expensive is this contract? Are there concerns about value created in l2 flowing back to l1?


### 2023-07-06

**adammbq** 16:19
Has there been any attempts of replacing sparse merkle tree with a different cryptographic accumulator in any zk layer 2 solutions? I feel like the number of constraints might decrease drastically


### 2023-07-08

**nahid1246** 08:33
✅️@layer2


### 2023-07-25

**erayack** 22:05
If I have private permissioned L2, can the data I posted to Ethereum be made meaningful by someone else?

**erayack** 22:06
What is the encryption in here?


### 2023-07-31

**norswap** 17:25
Hey there people!
Does anybody here have strong opinions on decentralized/shared sequencing?
Or would be willing to give some thought on a sequencing proposal (outlining a basic architecture and interfaces that we could get agreement on) later in August?


### 2023-08-06

**decentmuse** 18:08
It seems to me the future is astonishingly bright (in relation to Ethereum L2 and scaling and Ethereum in general) and I'm wondering if anyone can fact check me here on the following thesis:

*Assuming in the future that L2 ecosystems experience growth and there's enough demand to do "stuff"*

Seems like the future of L1 usage will be primarily L2s posting blobs of compressed txns, individual users will gradually migrate to L2s and transact there.  

Next once there is enough demand/activity to completely saturate L2 blobs and have maximum compression then it seem to me that the gas market can be happily sustained at extremely high levels.  Especially if there are multiple L2s (perhaps more than we might imagine) and with max compression/saturating being reached, then L2s can afford to give users cheap transactions while still being able to afford high L1 gas fees.

Therefore, it seems like in this environment, where L1 blocks are filled with many L2s posting max compressed blobs, that we can have a sustained gas price of well over 1-2k gwei (maybe even much more like 10k gwei, trying to figure out how to calculate or estimate this figure actually would love if anyone can help point me in this direction).  

In this scenario users are happy as they are using L2 or L3 and paying cheap fees, L2s are max saturated and compressed and they can profitably include cheap transactions while simultaneously being able to afford high L1 gas prices of 1-2k gwei+.  

With this assumption we now have L1 chugging along at super high gas prices, everyone is happy because they are on L2/L3 and meanwhile Ethereum is max burning ETH, nice... but what else?

**::In Conclusion:: **
As long as L2s are able to profitably include user txn and pay high gas fees, then we have a scenario where we see** L2s as this massive structural demand vector where they are these price insensitive, ETH consuming machines that gobble up ETH everyday to keep running their business.**

**decentmuse** 18:13
**Question 1**:  Is this a reasonable assumption in terms of L1 gas fees at 1-2k+ and L2 ability to max compress and happily afford to pay this?  I know it's still up in the air what kind of average compression we will see and its hard to estimate as a block would almost never just contain one batch.  

**Question 2:**  Once the only L1 users are L2s, what happens to things like MEV?  Seems like MEV will entirely migrate to L2 and be captured at that level via sequencers correct?   

**Question 3**: What will happen to Tips?  Seems like once the only users of L1 are L2, then gas market will be much more smoothed out and spikes will gradually reduce or be entirely elimiated.  Would it be correct to assume that Tips would decline or be unnecessary in this scenario?  (or perhaps there could be so many L2s that we still see demand spikes as they fight to get a tx included)  

**Question 4**:  If L1 is happily chugging along at 1-2k gwei (or more) and there is less to zero MEV or TIPS, then will the pure increase in L1 gas not have any additional affect on staking APY as the benefits to high activity increasing staking APY seems to come from the increase of MEV and TIPs?

**decentmuse** 18:22
The only person I know to tag here is <@269786774660710400> but would be curious to know who might be able to help with this kind of feedback.


### 2023-08-07

**justindrake** 19:41
For question 2, the sequencer extracts the MEV but the sequencer can be the L1 (see based rollups). For question 3, tips are a subset of MEV and will continue to be required. For question 4, if the cost of money is set by the broader market than the equilibrium staking APR is invariant to the amount of MEV given to stakers.

**decentmuse** 23:02
Thank you kindly for taking the time to reply, you're the man.  

I also hear there's something interesting coming down the pipeline in terms of based rollup architecture so looking forward to learning more about that as well!


### 2023-08-14

**ind.igo** 05:28
hey all. can i ask basic questions here?

Was wondering regarding validity/fraud proofs, it makes sense that the L2 must post proofs that there was no shenanigans with any of the L1 assets that were bridged over. But does the rollup also post proofs for all other state that settles on the L2? Like does Optimism need to post proofs for a token like OP, which originated and settles on Optimism?

From what I understand, a rollup "inheriting security" is mostly the rollup ensuring valid state transitions on the L1 assets on the rollup, and the L1 doesn't necessarily have any concept of the tokens originating on the L2. Please let me know if im incorrect here.

**ajsutton** 05:58
There's no reason the bridge can't support bridging native L2 tokens back to L1 in which case you'd need a proof of the state of those native L2 tokens.

**ind.igo** 12:55
I see. But, if for some reason I wanted to make a chain with only a 1 way bridge of assets from the L1 (native L1 token to an L2, but no L2 tokens back to L1), would the L2 need to post proofs for non-L1 assets?

**ajsutton** 22:20
You likely don't need proofs at all in that case. The L2 reads its data from L1 so bridging from L1 to L2 doesn't require proofs - the L2 can see the actual transaction sent to L1 and work with that directly to make the funds available on L2.


### 2023-08-19

**0xtechdean** 21:23
hey guys, I noticed that the withdrawal period of most of the optimistic rollups is about 7 days but we can do it faster using centralized exchanges like Binance for example. If the challenger and sequencer were permissionless don't you think it is a risk?

**ajsutton** 22:04
No risk there. The centralised exchange verifies that they have received the funds on L2 before paying them out on L1 - this can be done quickly and securely because the exchange is running an L2 node which validates the transaction (and all L2 blocks). The downside is you have to completely trust the exchange because they may take your L2 funds and not pay out on L1. 

For a decentralised bridge, it’s L1 that has to verify the tx was sent on L2 and it can’t verify every block and transaction on the L2 so you need some other mechanism like fault proofs or ZK proofs to allow it to verify the L2 tx was sent.

**0xtechdean** 22:17
Thanks <@340345049063882753> for the informed answered


### 2023-08-21

**arixon.eth** 21:40
Hey <@203220829473996800>, idk if you have seen this post. Any toughts https://x.com/gluk64/status/1693716324042621241?s=46&t=XExvjwBYh2HwIMpsYWrNJw

**protolambda** 22:18
will answer on twitter, thanks for tagging


### 2023-09-01

**ryanleeschneider** 21:44
Are there any L2s that use the EL/CL separation to their advantage by basically replacing the CL side but using fully "standard" mainnet-compatible EL clients via the engine API?

**ajsutton** 23:29
You probably can’t do it with a fully standard client as you need some way to do deposits that mint eth (at least as far as the L2 is concerned - the eth is bridged from L1). 
The OP stack design is based on that approach though so it uses a custom consensus layer that drives an execution client via the engine api. The diff required from normal geth to op-geth is pretty small (https://op-geth.optimism.io)


### 2023-09-02

**ryanleeschneider** 19:58
> need some way to do deposits that mint eth

Hmm, what about using EIP-4895 withdrawals?  (basically each bridge transfer for end up as a `withdrawal` after being validated by the CL).

Anyways sounds like I need to look at the OP stack, I didn't realize it uses the engine API, and this is the 2nd time in 24h someone has directed me towards that diff link. :). Thanks for the pointer!

**ajsutton** 20:52
Yeah withdrawals would provide the ability to mint so maybe there could be some simplification from that. The other part of deposits is that they can be a full tx (call contracts etc) which is important for censorship resistance and the gas for them is paid on L1. Might still be workable to have a withdrawal for just the right amount and a normal tx included in the block. 
There are some other details that require modifications currently (like the CL being able to force inclusion of transactions).

**ajsutton** 20:55
We could make the engine api more generally applicable for L2 and things like system transactions and PBS anti censorship approaches sometimes line up quite well with what an L2 would need. But I doubt we’d ever get to using a completely standard execution client just because it wouldn’t be a priority for L1 dev.


### 2023-09-29

**velkoskiss** 13:27
Hey everyone, what is the process of obtaining larger quantities of Sepolia test ETH?


### 2023-10-03

**namngrg** 18:50
Cross posting from consensus-dev channel

Hey all, does someone here have any view/solution on - how to avoid the fragmentation of consensus stake in a multi-rollup ecosystem? 
Thanks!


### 2023-10-04

**devaviral** 19:43
<@531922991895019560> I saw your previous chat, did you make any progress on L2<->L2 censorship resistance? How can we make it scalable

**devaviral** 19:44
Can we connect over DM?

**namngrg** 19:50
<@218397452309495809> I am also interested in this, did you make any progress?


### 2023-10-12

**_drinkcoffee** 23:58
How we plan to do decentralized sequencers is to have an L2 blockchain with deterministic finality, and have that attached to a prover.


### 2023-10-18

**paulj** 23:12
discord -> tg test

**bridge-bot** 23:12
<pjickling> Ok bridge is up


### 2023-10-19

**hkalodner** 00:04
Following the call earlier, I was thinking more about the prospect of standarding L2 precompiles as independent from L1 precompiles. It seems like the generally idea of having the RIP process is that it should be able to more more efficiently than the L1 process. However I'm worried that without any significant buy-in from Ethereum, it'd be easy to get into a situation where Ethereum adopts something incompatible to what L2s are doing. One proposal to resolve this issue would be to adopt an EIP the reserves various identifier spaces as being reserved for the RIP process so that Ethereum would never use those identifiers unless it adopted something identical to the RIP

Examples of things that would be nice to reserve
1. Precompiles addresses for L2 precompiles
2. EOF format discriminators for custom virtual machine modifications
3. Transaction typecodes for custom L2 transaction types (eg. a multidimensional gas transaction to split L1 and L2 gas)

Then RIP proposals could safely operate in those spaces without any fear of fragmentation from L1

**hkalodner** 00:07
I'm interested in whether something like that would be viable and whether there are any other spaces where it would make sense to reserve space for RIP. One other one that comes to mind is potentially extensions to the RPC interface, possibly by keeping a separate namespace from `eth_` for RIP defined methods depending on whether we want to include RPC standardization in this process

**_drinkcoffee** 00:49
An additional thing that could be nice to reserve is opcode numbers.

**_drinkcoffee** 00:52
Reserving id numbers / addresses for L2 standardised things would not stop the L2 and the L1 group standardising the same concept, but with different id numbers. I think the way to help ensure there aren't clashes is to have lots of communications between the two groups.

**hkalodner** 01:00
My  concern there is based from the fact that one of the goals of creating the RIP process is the idea that it'll be able to move much more quickly than the EIP process so that leaves the danger of doing things that could directly conflict with L1. We'll certainly want to stay in a close loop with L1 development, but it seems unlikely that we'll get any committment to the specific RIGs we're standardizing or else they'd get adopted as EIPs already. To me RIG is basically a process to intentionally deviate from ethereum equivalence in an ethereum aligned way as a group. There's a big advantage there of being able to make faster progress at the execution layer, but I think it fundamentally means going without full L1 alignment or we'd basically be moving at the same pace as L1 execution layer development. That's where I end up with the view that the best we can hope for if that's the goal is for ethereum do not to anything that directly conflicts with L2 standards

I wouldn't be too worried about the specific scenario you described because in that case L2s could just adopt the L1 standard when it exists along with supporting the existing L2 standard for backwards compatibility reasons

**bridge-bot** 01:07
<SamWilsn> Hopefully the new EIP process structure I've been working on will be useful for this group.

It's a common complaint that EIPs are too slow. We are planning on dividing the EIP process into working groups, and each group would be able to define their own processes and review their own pull requests.

I'd certainly welcome an L2 working group!

I've laid out an overview of what this will look like here: https://hackmd.io/@SamWilsn/B1fWU0Aqh

This is, of course, subject to change as it moves through the EIP editors.

**bridge-bot** 01:08
<SamWilsn> tl;dr you write a document defining your organization, EIP Editors provide some document management tools/support.

**carlbeek** 01:11
So a lot of what you just mentioned here is what I was trying to get at when I was talking about "deconfliction" today. The idea being that in order to have L2s innovate on the EVM, they will have to deviate from the L1 EVM (by definition). So one of the primary goals of the RIP process is ensuring that L2 EVM changes don't do something incompatible with L1. The second order of deconfliction is between various L2 EVM implementations for similar reasons. After the above, comes the idea of trying to have each individual standard work for as many L2s as is practicable in addition to seeking feedback from L1 such that RIP L2 EVM changes may one day be backported to L1.

**carlbeek** 01:12
Yes, <@415548822983278593> mentioned this on today's call too. We've been targeting the RIP process be a working group.

**hkalodner** 01:18
Extremely on board with all of it. It'd just be nice if we could get the level of buy-in from the EIP process of provisioning space where the RIP process can operate before we go to far in deviating from Ethereum as a group. Fully agreed that L2 deconfliction is extremely important as well and a critical piece of the puzzle. The thing I like about the EIP plan, is that it'd be a one-time fairly simple move from the EIP process to fully legitimate the RIP process and eliminate the risk of L1 conflicts which would create a lot of confidence in the RIP process from my point of view

**treyzania** 01:22
regarding cross-rollup addressing I proposed this idea a while back as part of the URL/URI working group that got rolled into the wallets implementers working group https://ethereum-magicians.org/t/idea-proposal-introducing/9906/4

**treyzania** 01:24
^ this was sorta conflating a transaction request format with a more generic recipient descriptor format

**treyzania** 01:26
I *don't* think that URLs/URIs are a good format for describing how to send funds/assets, there should be some higher level format that's kinda agnostic to the underlying asset implementations and how they're represented in different contexts, and having a generic format that lets wallets abstract over the implementation at tx assembly time is useful for allowing more flourishing of different L2 designs

**treyzania** 01:29
Oh wait this channel was renamed from an older one, I thought it was a new channel with new discussion

**treyzania** 01:30
anyways this is kinda proximal to this discussion

**bridge-bot** 12:09
<zeroxverif> It looks like most of these issues fit within certain boxes of coordination topics. 

Maybe it would be best to first define what are the different categories (eg as mentioned above -issue: standard precompile addresses and functionality -category: VM compatibility) so that teams can start talking and creating issues for categories they are focusing most on?


### 2023-10-20

**abcoathup** 07:30
Was there a recording of RollCall or any notes?

**bridge-bot** 13:45
<CarlBeek> there was a recording, i’ll try get it uploaded today


### 2023-10-23

**bridge-bot** 16:54
<adietrichs> Hi all,
As discussed on the call, we will have the next instance of the call in-person in Istanbul during devconnect. You can find the details, including the preliminary schedule, here:

**bridge-bot** 16:54
<adietrichs> https://ethereum-magicians.org/t/rollcall-1-in-person-at-devconnect-instanbul/16220?u=adietrichs

**carlbeek** 20:00
As many of you have requested, the recording of RollCall #0 is live: https://youtu.be/aPvMoVI6rFE


### 2023-10-26

**bridge-bot** 05:29
<drinkcoffee2022> I am about to kick off a draft EIP / RIP for blockchain client <> prover API. I recall talk of the EIP process being split out. Has this new process come into affect? Is there any documentation on the new process?

**bridge-bot** 05:29
<SamWilsn> If it's an ERC, it goes in `ethereum/ERCs`, otherwise it stays in `ethereum/EIPs`

**bridge-bot** 05:29
<drinkcoffee2022> where the API ^^^ would help facilitate decentralized sequencers; allow any prover to connect to any blockchain client.

**bridge-bot** 05:30
<e_nyc> Yeah this split went live as of yesterday, October 25 (re @drinkcoffee2022: I am about to kick off a draft EIP / RIP for blockchain client <> prover API. I recall talk of the EIP process being split out. Has this new process come into affect? Is there any documentation on the new process?)

**bridge-bot** 05:31
<e_nyc> From the looks of it, your proposal might be an ERC

**bridge-bot** 05:31
<drinkcoffee2022> OK thanks

**bridge-bot** 05:31
<drinkcoffee2022> I think the doc will come down to defining a JSON RPC API.

**bridge-bot** 05:32
<drinkcoffee2022> However, I think this API has implications on proof of consensus and briding, as that information is part of the information the blockchain client returns to the prover.

**bridge-bot** 05:32
<SamWilsn> Is it something you expect Ethereum clients to implement? (re @drinkcoffee2022: I think the doc will come down to defining a JSON RPC API.)

**bridge-bot** 05:33
<SamWilsn> If so, https://github.com/ethereum/execution-apis might be the better location to define it.

There's a lot of ambiguity around where these kinds of things get specified right now :/

**bridge-bot** 05:34
<drinkcoffee2022> >Is it something 
>you expect Ethereum 
>clients to implement?
They could choose to. It would allow them to be used as part of a decentralized sequencer. Initially, we (Immutable) would plan to put it into our fork of Geth.

**bridge-bot** 08:44
<drinkcoffee2022> I think I will start as an eip format as, on reflection there is a range of information, the RPC is just part of it (re @SamWilsn: If so, https://github.com/ethereum/execution-apis might be the better location to define it.

There's a lot of ambiguity around where these kinds of things get specified right now :/)


### 2023-10-28

**monkins** 18:04
I'm not sure if this is relevant but you may of not heard of it, verus.io can be used as a L2 to Ethereum that has a decentralized bridge anyone can run that software if they are  miner or a staker, and earn fees.  The stateroot of each blockchain is notarized into the other blockchain ETH-> Verus every 10 blocks, and every time there is a rollup ready on verus two Notarizations are sent to Verus -> ETH.   Then once the stateroots have been sent to the other chain, and the signatures of these notarizations are checked, it can be used for a roll-up TX to be sent over in either direction.

**monkins** 18:04
Along with the roll up is the proof up to the state root.  PATRICIA trie for ETH, and Merkle mountain Range for Verus.

**monkins** 18:08
This allows you to prove any transaction on either chain.

**sky.cactus** 18:21
How does in protect against two nodes colluding and lying?

**monkins** 19:07
The foundation of the security is from all the miners and stakers (anyone on the network running a miner or has staking turned on in their node with any amount of $Verus ~15,000 nodes). There are 15 witnesses that the Ethereum bridge contract recognises that it needs the signatures of the signed state roots.
1) A block delta passes on the Verus chain and all the notaries sign and submit a TX containing a confirmed witnessed state root of Ethereum. (they get an eth proof from a bridgekeeping software that anyone can run that gets the stateroot).
2) The 15 transactions are then verified by the whole verus network as every miner and staker can validate these transactions.
3) After another block delta (~10 blocks) pass another newer stateroot of Ethereum is signed by all the notaries, then those tx's are put on verus, and then the previous notarization can be sent to the contract (As its confirmed by this new one), and the contract will only accept it if it has the correct amount of signatures and it has in it the txhash of the previous notarization.
4) the contract now has a potential notarization but it also needs another notarization containing the stateroot of verus in to confirm that, so the first one sits there as unconfirmed in a forks array.
5) finally when one more chained notarization comes into the contract on ethereum it confirms the first one mentioned in `1)`.
6) meanwhile while this notarization process is happening, and the whole network is making sure no one is making up false stateroots etc. normal Defi crosschain transactions are happening and exports to Ethereum from verus.
7) miners and stakers when they are running their nodes are periodically in a non deterministic way to combat MEV, rolling up the ETH Exports into an array of cross chain transfers, thats called a Cross Chain Export CCE TX.  This CCE is a roll up transaction that a miner puts in to verus and they earn a reward for doing it.  Once the contract confirms that it has a new enough stateroot anyone running bridge keeper will get the chance to put the rolled up tranactions into Ethereum.
8) the transaction CCE goes into Ethereum along with the MMR proof up to the state root of Verus so first. First the serialized transfers that is in the CCE, that was on the verus chain is proven all the way up to the state root.  If is agrees that the proof passes then the transfers are deserialized and processed and all the payments go out.

So it only takes  1 witness running a node decided to lie then their notarization of the stateroot would not be valid and they will be autorevoked by all the other notaries, if a majority of the notaries colluded then you would still have the whole network of people running bridge keeper and you would have a fork.

**monkins** 19:09
The key that makes this the most secure bridge there is in crypto is that the witnesses have no control over the spends.  Also any transaction cross chain is provable on either chain, and delay checked by all the network before it is confirmed and can be sent.

**sky.cactus** 19:27
Verus

**bridge-bot** 19:31
<toghrulmaharram> This is a sidechain, not an L2. The bridge asserts the correctness of the attestation, not the state transition. (re @ethrnd_rollcall_bot: <monkins> I'm not sure if this is relevant but you may of not heard of it, verus.io is a L2 to Ethereum that has a decentralized bridge anyone can run that software if they are  miner or a staker, and earn fees.  The stateroot of each blockchain is notarized into the other blockchain ETH-> Verus every 10 blocks, and every time there is a rollup ready on verus two Notarizations are sent to Verus -> ETH.   Then once the stateroots have been sent to the other chain, and the signatures of these notarizations are checked, it can be used for a roll-up TX to be sent over in either direction.)


### 2023-10-29

**bridge-bot** 23:19
<pgebheim> I expect the way this will work is that this is an addition to a client that parties who are running provers will run.

The goal here is that we dont have 15 slightly different but nearly the same APIs, and instead at least come up with a spec for a superset of what's needed and combined what we can. (re @drinkcoffee2022: >Is it something 
>you expect Ethereum 
>clients to implement?
They could choose to. It would allow them to be used as part of a decentralized sequencer. Initially, we (Immutable) would plan to put it into our fork of Geth.)


### 2023-10-31

**bridge-bot** 17:40
<e_nyc> Here’s a great article from Vitalik that covers the various systems that can be considered as an L2

https://vitalik.eth.limo/general/2023/10/31/l2types.html

**bridge-bot** 17:42
<e_nyc> For those interested in a more comprehensive outline of L2s than what Vitalik describes, here’s a brief post to check out

https://x.com/thepizzaknight_/status/1717657280135541112?s=46&t=GxyN7qBovxAqEoJW-dTZ8Q


### 2023-11-03

**bridge-bot** 05:09
<drinkcoffee2022> I have been working on three EIPs for the API between sequencers and provers. They have already had feedback and contribution from people at Polygon, Immutable and Gateway, and have leveraged the good work from Polygon, Scroll, Linea, Taiko, and MatterLabs. The EIPs are very much work in progress. Your feedback would be much appreciated. So that this channel wouldn’t become too noisy, the discussion for the drafts is in another Telegram channel. React with a 🍒 if you would like to be added to the channel.

**bridge-bot** 05:10
<drinkcoffee2022> https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXa.md (https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXa.md) defines the information returned by a JSON RPC call between the prover and the sequencer. Any profile of the other EIPs should fit into this EIP.

**bridge-bot** 05:10
<drinkcoffee2022> https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXb.md (https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXb.md) defines the consensus information returned by a JSON RPC call between the prover and a decentralised sequencer node, and related configuration and contracts. This EIP facilitates proof of consensus. That is, a zk rollup proving that decentralized sequencer nodes came to consensus on the order of blocks. At present, this EIP focuses on consensus protocols that rely on a threshold number of signers signing a block header (think QBFT and PoS on top of QBFT). I haven’t thought through how this would need to change to prove other consensus protocols that might be used by decentralized sequencer blockchains. Feedback would be appreciated.

**bridge-bot** 05:10
<drinkcoffee2022> https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XX (https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXb.md)c.md (https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXb.md) defines the minimal set of information to be proven, required for crosschain bridging from L2 to L1. I know zk bridging for zk rollups is a hot topic and welcome contributions.

**bridge-bot** 05:11
<drinkcoffee2022> https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXc.md (https://github.com/drinkcoffee/EIPs/blob/prover-client-api/EIPS/eip-75XXc.md) defines the minimal set of information to be proven, required for crosschain bridging from L2 to L1. I know zk bridging for zk rollups is a hot topic and welcome contributions.

**bridge-bot** 05:12
<drinkcoffee2022> looks like you can't react with a cherry. A strawberry will have to do (re @drinkcoffee2022: I have been working on three EIPs for the API between sequencers and provers. They have already had feedback and contribution from people at Polygon and Gateway, and have leveraged the good work from Polygon, Scroll, Linea, Taiko, and MatterLabs. The EIPs are very much work in progress. Your feedback would be much appreciated. So that this channel wouldn’t become too noisy, the discussion for the drafts is in another Telegram channel. React with a 🍒 if you would like to be added to the channel.)

**_drinkcoffee** 10:06
For those looking at this on discord, I edited the messages on Telegram- the messages are easier to read there

**bridge-bot** 21:04
<jdetychey>
[attachment: file_0.webp]


### 2023-11-04

**bridge-bot** 02:30
<CarlBeek> Hi all, an update on RollCall in Istanbul:

Due to the inability of many community members to attend Devconnect Istanbul in person and the desire not to put undue pressure on others to attend who many not feel safe doing so, we have decided not to host RollCall #1 at DevConnect. We explored the idea of remote participation, but were not happy with any of the proposed solutions. While we appreciate this may be a major disappointment to many of you (I know is it for me), we feel it is unwise to try launch a standards effort when many participants will be unable to attend. 

## How we will be proceeding:

We will be canceling the in-person RollCall #1 - Devconnect Istanbul, but many of the people who planned to attend will still be in Istanbul, so informal meet-ups are highly encouraged. In particular, it'd be great to still have discussions and make progress on some of the specific topics listed above and more generally on how RIPs can be governed and run. We can then formulate these as more concrete written proposals for wider community discussion on EthMagicians, and in upcoming RollCalls. Both myself and @adietrichs will around and would love to chat so please reach out to either of us.


### 2023-11-09

**gcolvin** 19:48
I just today decided to come, and would indeed like to meet with anyone interested.  Other than the EVM Summit (which should be of interest to many of us) my schedule is pretty open.

**gcolvin** 19:55
I just now found this channel, and don't have time to skim the whole discussion, so just a few things that might be redundant:

**gcolvin** 19:55
1) As an Editor and Magician I'd very much like to see this effort organized as a Working Group in association with the Editors and the Magicians.  As Sam mentioned, we intend to give working groups a lot of freedom in organizing their own process, acting primarily to provide you with the support you need.

**gcolvin** 19:59
2) One EIP that might be worth doing early on is to assign ranges of opcode numbers for L2 standards and for unrestricted use by implementers.  The first range of opcodes prevents conflicts with L1, (conflicts between L2 teams are what we are trying to avoid) and the second range prevents conflicts between teams. (Teams can use and reuse these opcodes however they like.)

**gcolvin** 20:01
3) The same goes for precompile addresses.  I'd suggest that for precompiles it would make sense to put actual EVM implementations at the assigned address -- L1 needs precompiles mostly for performance reasons, and these are not an issue for all L2s.

**_shemnon** 21:46
I would discourage rollups from using any other opcodes than are in mainnet EIPs, mostly because of tooling integrations.  I expect that any needed features could be more compatibly done via precompiles or system contract accesses.


### 2023-11-13

**bridge-bot** 14:24
<djaganche> Hi im Dragan from ethereum protocol fellowship, i've been learning/researching past few months on the topic of how will the verkle trie change impact layer 2s. Bandersnatch is chosen to be "zkfriendly" with the BLS12-381 proof system, but there's no "zkevm" project using this curve because of the missing pairing precompile, and many proof systems are moving towards small FRI field, which is not compatible with bandersnatch/wagon, so its a fun topic to discuss. Happy to meet anyone who wants to talk about this in-person during DevConnect

**bridge-bot** 14:29
<mratsim> I'm talking with DVT folks, L2s, we need a champion to put https://eips.ethereum.org/EIPS/eip-2537 back to discussion for a hard fork (re @djaganche: Hi im Dragan from ethereum protocol fellowship, i've been learning/researching past few months on the topic of how will the verkle trie change impact layer 2s. Bandersnatch is chosen to be "zkfriendly" with the BLS12-381 proof system, but there's no "zkevm" project using this curve because of the missing pairing precompile, and many proof systems are moving towards small FRI field, which is not compatible with bandersnatch/wagon, so its a fun topic to discuss. Happy to meet anyone who wants to talk about this in-person during DevConnect)

**bridge-bot** 14:29
<mratsim> Though you can probably use proof composition techniques.

**bridge-bot** 14:41
<namn_grg> Definitely lets talk about this.
I also asked about this to @asqyzeron today. Looking forward to his talk on wed about this.
And yeah I'm also in the city for the week and happy to meet anyone 😄

**bridge-bot** 14:41
<namn_grg> Definitely lets talk about this.
I also asked about this to @asqyzeron today. Looking forward to his talk on wed about this.
And yeah I'm also in the city for the week and happy to meet anyone 😄 (re @djaganche: Hi im Dragan from ethereum protocol fellowship, i've been learning/researching past few months on the topic of how will the verkle trie change impact layer 2s. Bandersnatch is chosen to be "zkfriendly" with the BLS12-381 proof system, but there's no "zkevm" project using this curve because of the missing pairing precompile, and many proof systems are moving towards small FRI field, which is not compatible with bandersnatch/wagon, so its a fun topic to discuss. Happy to meet anyone who wants to talk about this in-person during DevConnect)


### 2023-11-14

**bridge-bot** 08:12
<d1onys1us> hello everyone 👋

i’ve opened up a taiko improvement proposal which is suggested as an RIP standard: https://github.com/taikoxyz/TIPs/pull/1

still a draft but would be great to get some more feedback on it!

PS: if you are at EVM summit i’ll be chatting about this RIP / booster rollups at 11:25AM local time


### 2023-11-15

**bridge-bot** 19:29
<e_nyc> Hey all

If there any folks unable to be in Istanbul for Devconnect, and happen to be in the NYC area(or nearby), here's a Devconnect satellite event for you: https://lu.ma/DCxNYC

Would be awesome to have folks talk about RIPs, EOFs, and more. (Ping me if interested in speaking/presenting)

Cheers!


### 2023-11-16

**bridge-bot** 19:02
<yoavw> Hey all, we've been working on RIP-7560 - native AA (https://github.com/ethereum/RIPs/pull/3/files). We'd love to get your feedback and collaborate on this proposal.

It's one of 3 RIPs - the AA transaction, the aggregation transaction (still WiP), and the mempool validation rules (identical to 4337).

Looking forward to your feedback in the discussions thread and in the PR. Also happy to discuss it in person if you're at DCxPrague.


### 2023-11-22

**bridge-bot** 21:41
<CarlBeek> Although it was a major pitty we didn't get to host an in person RollCall in Istanbul, I had many great discussions and hope you did too.

RollCall #1 will be on Wed 13 December.
Agenda here: https://github.com/ethereum/pm/issues/907
I'd like to touch on:
- New RIPs repo: https://github.com/ethereum/rips
- RIP editors
- "Final call" for R1 precompile
- Any other topics for discussion

**bridge-bot** 21:43
<CarlBeek> (not directly related to the next call) I'd also appreciate some insight into whether anyone has been testing sending 4844 blobs in any of the devnets so far and if there is any feedback/stats that could be shared

**bridge-bot** 21:49
<mratsim> We had a discussion during ProgCrypto of the impact of Verkle Tries for zkEVM.

Discussion with at least:

- <@427491045308235776>
- @adietrichs 
- Onur Kilic
- @dankrad 
- Mary Maller
- @CPerezz 

And I'm missing some names.

Basically, introducing the BLS precompiles (https://eips.ethereum.org/EIPS/eip-2537, note they might need a refresh) could significantly ease their proving cost if zkEVMs switch to BLS12-381 curves.

Also some of the considerations that existed in the past:
- not enough production grade BLS12-381 implementations
- EVM384 (or eWASM or Weierstrudel) obsoleting the need of cryptography precompiles

are not true anymore.

Furthermore the precompile has been implemented but not activated since Berlin hardfork (except for OpenEthereum who activated it by mistake and took down Etherscan for 36h) (re @CarlBeek: Although it was a major pitty we didn't get to host an in person RollCall in Istanbul, I had many great discussions and hope you did too.

RollCall #1 will be on Wed 13 December.
Agenda here: https://github.com/ethereum/pm/issues/907
I'd like to touch on:
- New RIPs repo: https://github.com/ethereum/rips
- RIP editors
- "Final call" for R1 precompile
- Any other topics for discussion)

**bridge-bot** 21:50
<mratsim> Related: https://discord.com/channels/595666850260713488/824798757618188339/1175373672668729354

https://app.streameth.org/devconnect/epf_day/session/verkle_tries_in_circuit

**bridge-bot** 22:28
<gakonst> WDYM zkEVMs switching to bls12-381? what about the non-pairing based zk vm designs? (re @mratsim: We had a discussion during ProgCrypto of the impact of Verkle Tries for zkEVM.

Discussion with at least:

- <@427491045308235776>
- @adietrichs 
- Onur Kilic
- @dankrad 
- Mary Maller
- @CPerezz 

And I'm missing some names.

Basically, introducing the BLS precompiles (https://eips.ethereum.org/EIPS/eip-2537, note they might need a refresh) could significantly ease their proving cost if zkEVMs switch to BLS12-381 curves.

Also some of the considerations that existed in the past:
- not enough production grade BLS12-381 implementations
- EVM384 (or eWASM or Weierstrudel) obsoleting the need of cryptography precompiles

are not true anymore.

Furthermore the precompile has been implemented but not activated since Berlin hardfork (except for OpenEthereum who activated it by mistake and took down Etherscan for 36h))

**bridge-bot** 22:29
<jessepollak> @rbayardo has been doing some (re @CarlBeek: (not directly related to the next call) I'd also appreciate some insight into whether anyone has been testing sending 4844 blobs in any of the devnets so far and if there is any feedback/stats that could be shared)

**bridge-bot** 22:34
<CarlBeek> To add to this, I think there's scope to potentially include EIP-2537 in the L1 EL fork after Dencun. A smaller fork with few changes before (maybe) verkle (re @mratsim: We had a discussion during ProgCrypto of the impact of Verkle Tries for zkEVM.

Discussion with at least:

- <@427491045308235776>
- @adietrichs 
- Onur Kilic
- @dankrad 
- Mary Maller
- @CPerezz 

And I'm missing some names.

Basically, introducing the BLS precompiles (https://eips.ethereum.org/EIPS/eip-2537, note they might need a refresh) could significantly ease their proving cost if zkEVMs switch to BLS12-381 curves.

Also some of the considerations that existed in the past:
- not enough production grade BLS12-381 implementations
- EVM384 (or eWASM or Weierstrudel) obsoleting the need of cryptography precompiles

are not true anymore.

Furthermore the precompile has been implemented but not activated since Berlin hardfork (except for OpenEthereum who activated it by mistake and took down Etherscan for 36h))

**bridge-bot** 22:47
<shemnon> EVM384 has been supplanted by EVMMAX (EIP-6690 Modular Arithmetic Extension), which is built off of EOF currently, so that is the current alternate to more precompiles.  Proof of concepts have been done for BN254 and BLS12-381 ecadd as of devconnect.

However consider that 2537 was almost in berlin all clients have some (possibly rusty) code that handles it.  Likley it needs a gas cost revisit.

**bridge-bot** 22:58
<djaganche> Some in-production zkEVMs(PSE, scroll and taiko to my knowledge) need bls12-381 to verify the proof made by pairing(or any eliptic curve field technique) proof system which uses bls12-381, and it's currently very expensive to verify that without bls12-381 precompile, that's why they use bn254 in their proof system althought bn254 is not considered safe.

Reg others like FRI with small fields (risc0, starkware(kakarot), BaseFold paper, etc. seems that those are the most performant solutions but there are some security tradeoffs when making such a zkEVM since you need to configure some parameters in FRI in order to make verifier contract on L1 cheap enough. I'm not super sure about this statement but that's how i understand it (re @gakonst: WDYM zkEVMs switching to bls12-381? what about the non-pairing based zk vm designs?)

**bridge-bot** 23:17
<mratsim> They STARK -> Groth16 -> verification on-chain via BN254 pairing, Risc0 style. (re @gakonst: WDYM zkEVMs switching to bls12-381? what about the non-pairing based zk vm designs?)

**bridge-bot** 23:22
<mratsim> But even them have dedicated circuits for costly functions like keccak. Some call that syscalls, some call that circuits, some call that coprocessors.

I don't know enough to tell if that enables new potential for proof composition/cost reduction.

**bridge-bot** 23:31
<icemelon> verification is definitely expensive withou bls12-381 precopmile. proving cost with bls12-381 and recursion / aggregation cost will also become higher than bn254 because the curve field operation has more bits (381 vs 254). we need to do more performance benchmark to understand the overhead of switching over to bls12-381 curve (re @djaganche: Some in-production zkEVMs(PSE, scroll and taiko to my knowledge) need bls12-381 to verify the proof made by pairing(or any eliptic curve field technique) proof system which uses bls12-381, and it's currently very expensive to verify that without bls12-381 precompile, that's why they use bn254 in their proof system althought bn254 is not considered safe.

Reg others like FRI with small fields (risc0, starkware(kakarot), BaseFold paper, etc. seems that those are the most performant solutions but there are some security tradeoffs when making such a zkEVM since you need to configure some parameters in FRI in order to make verifier contract on L1 cheap enough. I'm not super sure about this statement but that's how i understand it)

**bridge-bot** 23:36
<djaganche> IIUC: bottleneck for zk-proving the block execution in ethereum(as is, type1) is the state trie: right now keccak, in future banderwagon scalar Mul and point addition (updating the commitment in the trie) (re @icemelon: verification is definitely expensive withou bls12-381 precopmile. proving cost with bls12-381 and recursion / aggregation cost will also become higher than bn254 because the curve field operation has more bits (381 vs 254). we need to do more performance benchmark to understand the overhead of switching over to bls12-381 curve)

**bridge-bot** 23:40
<e_nyc> Worth a read https://www.ulvetanna.io/news/binius-hardware-optimized-snark (re @djaganche: IIUC: bottleneck for zk-proving the block execution in ethereum(as is, type1) is the state trie: right now keccak, in future banderwagon scalar Mul and point addition (updating the commitment in the trie))

**bridge-bot** 23:43
<gakonst> Yeah. Binius inverts the “keccak is expensive” paradigm on the head by making bitwise operations a first class citizen. It’s IMO most promising Type-1 zkEVM candidate proof system atm due to that. Keen to see how things play out with improvements in coming months for recursion. See Justin Thaler’s post on the nuance.: https://a16zcrypto.com/posts/article/a-technical-faq-on-lasso-jolt-and-recent-advancements-in-snark-design/#section--12

**bridge-bot** 23:43
<mratsim> that would help a lot with keccak but not scalar mul.

Another concern is that there used to be debates between binary fields and prime fields to build elliptic curves and cryptographers choose prime fields because less chance of surprise findings breaking everything (looking at you isogenies).

That said, it looks very interesting, especially for consensus (see https://ethresear.ch/t/signature-merging-for-large-scale-consensus/17386/2 ) (re @e_nyc: Worth a read https://www.ulvetanna.io/news/binius-hardware-optimized-snark)


### 2023-11-23

**bridge-bot** 00:07
<djaganche> from my perspective 3 things that could happen:

1. Have validity proof in production and secure with existing MPT with keccak very performant (less than 12 seconds for 30M gas block) with proof systems like the one you just shared (binius) - (keeps everything the same)

2. Simply change keccak to something like poseidon but considered safe and well-tested(keep the 2 tries structure (account trie and storage trie) but very zk-friendly hash - in case of poseidon there's parameters debate). 

3. Together work towards having better docs and understanding for verkle for both ethereum and L2s. (verkle roadmap with 1 trie and banderwagon EC add and mul). Which includes adding BLS12-381 precompile as a good first step. This also helps having "stateless verification of the chain" with very well tested software like geth, besu, nethermind etc.


I don't see binary trie or sparse MPT as an option since that would mean not doing the verkle and most time costly thing when developing new trie in ethereum client is not the trie itself but changes to the interfaces (p2p, database, block headers ... whatever, i'm not an expert on this, but Guillaume Ballet mentioned that)

**bridge-bot** 00:09
<djaganche> consider my comments biased towards verkle since i've worked on it past 6 months

**bridge-bot** 00:12
<mratsim> verkle was motivated by space use. I.e. running a node should be possible on consumer hardware.

We need 2TB SSDs these days.

Also having verkle means we get more flexibility to augment frequency or gas limit, leaving mostly bandwidth as the bottleneck. (re @djaganche: from my perspective 3 things that could happen:

1. Have validity proof in production and secure with existing MPT with keccak very performant (less than 12 seconds for 30M gas block) with proof systems like the one you just shared (binius) - (keeps everything the same)

2. Simply change keccak to something like poseidon but considered safe and well-tested(keep the 2 tries structure (account trie and storage trie) but very zk-friendly hash - in case of poseidon there's parameters debate). 

3. Together work towards having better docs and understanding for verkle for both ethereum and L2s. (verkle roadmap with 1 trie and banderwagon EC add and mul). Which includes adding BLS12-381 precompile as a good first step. This also helps having "stateless verification of the chain" with very well tested software like geth, besu, nethermind etc.


I don't see binary trie or sparse MPT as an option since that would mean not doing the verkle and most time costly thing when developing new trie in ethereum client is not the trie itself but changes to the interfaces (p2p, database, block headers ... whatever, i'm not an expert on this, but Guillaume Ballet mentioned that))

**bridge-bot** 06:47
<asqyzeron> > Also some of the considerations that existed in the past:
> - not enough production grade BLS12-381 implementations
> - EVM384 (or eWASM or Weierstrudel) obsoleting the need of cryptography precompiles
>
> are not true anymore.

EVMMAX is still very much a topic, eventhough it doesn't attract a lot of attention at the moment.

Also, the BLS precompile was rejected at the time because of its complexity. That problem hasn't gone away, and even though it was implemented in many (but not all) clients, it never met the quality standards to be included.

None of that means the BLS precompile shouldn't be added (I think it should), but this isn't going to be part of a simple, quick fork. (re @mratsim: We had a discussion during ProgCrypto of the impact of Verkle Tries for zkEVM.

Discussion with at least:

- <@427491045308235776>
- @adietrichs 
- Onur Kilic
- @dankrad 
- Mary Maller
- @CPerezz 

And I'm missing some names.

Basically, introducing the BLS precompiles (https://eips.ethereum.org/EIPS/eip-2537, note they might need a refresh) could significantly ease their proving cost if zkEVMs switch to BLS12-381 curves.

Also some of the considerations that existed in the past:
- not enough production grade BLS12-381 implementations
- EVM384 (or eWASM or Weierstrudel) obsoleting the need of cryptography precompiles

are not true anymore.

Furthermore the precompile has been implemented but not activated since Berlin hardfork (except for OpenEthereum who activated it by mistake and took down Etherscan for 36h))

**bridge-bot** 06:54
<asqyzeron> > A smaller fork with few changes before (maybe) verkle

Pressing the point: it's not a small change (it would have been included in a previous fork otherwise).

I also don't think we should hurry  to add this precompile before verkle: unless L2 decide they want to adopt verkle, and at the same time as L1 (neither seem the consensus to me at the moment), it can be pushed back instead of delaying a time-sensitive fork. (re @CarlBeek: To add to this, I think there's scope to potentially include EIP-2537 in the L1 EL fork after Dencun. A smaller fork with few changes before (maybe) verkle)

**bridge-bot** 07:52
<mratsim> > The precompile seems to me like a small change because there is no backward compat considerations, do you know what decided people to delay it? or maybe roughly the ACD where it was decided? (re @asqyzeron: > A smaller fork with few changes before (maybe) verkle

Pressing the point: it's not a small change (it would have been included in a previous fork otherwise).

I also don't think we should hurry  to add this precompile before verkle: unless L2 decide they want to adopt verkle, and at the same time as L1 (neither seem the consensus to me at the moment), it can be pushed back instead of delaying a time-sensitive fork.)

**bridge-bot** 07:52
<mratsim> Overhead seems to be about 1.66x slower with BLS12-81 with my benches for MSM on G1 (re @icemelon: verification is definitely expensive withou bls12-381 precopmile. proving cost with bls12-381 and recursion / aggregation cost will also become higher than bn254 because the curve field operation has more bits (381 vs 254). we need to do more performance benchmark to understand the overhead of switching over to bls12-381 curve)

**bridge-bot** 07:53
<mratsim> BN254 on G1
[attachment: file_1.jpg]

**bridge-bot** 07:53
<mratsim> BLS12-381 on G1
[attachment: file_2.jpg]

**bridge-bot** 07:53
<mratsim> comparing without multithreading

**bridge-bot** 07:57
<CPerezz> Hey all!

I'll be trying to meet with all of the L2's (from PSE standpoint) to gather all the tradeoffs, difficulties and to get a better understanding about the Verkle tree integration.

Some things I've discussed so far:
- For STARK-based ZKEVMS, they seem to only need to impl the BLS-Precompile and, change their last aggregation stark to run over BLS12-381 field instead of BN.
- Reduce keccak costs can be significative enough to desire the change to Verkle for type-1 ZKEVMs or Proof of Validity.
- For non-type1 ZKEVMs, they simply don't care that much aside from the BLS Precompile. As for the slowdown in MSM (blst is fast as hell anyways)

I hope to gather feedback from everyone and get back to you in the next Verkle Implementors call as discussed with @asqyzeron (re @asqyzeron: > A smaller fork with few changes before (maybe) verkle

Pressing the point: it's not a small change (it would have been included in a previous fork otherwise).

I also don't think we should hurry  to add this precompile before verkle: unless L2 decide they want to adopt verkle, and at the same time as L1 (neither seem the consensus to me at the moment), it can be pushed back instead of delaying a time-sensitive fork.)

**bridge-bot** 07:57
<mratsim> Reproducing, install clang and nim v1.6.16 (regression in integer generic, fix scheduled in v2.0.2 for the v2 series)
```
git clone https://github.com/mratsim/constantine
cd constantine
CC=clang nimble bench_ec_msm_bn254_snarks_g1
CC=clang nimble bench_ec_msm_bls12_381_g1```

**bridge-bot** 07:57
<CPerezz> Is Bls12-381 based on Blst?? (re @mratsim: Reproducing, install clang and nim v1.6.16 (regression in integer generic, fix scheduled in v2.0.2 for the v2 series)
git clone https://github.com/mratsim/constantine
cd constantine
CC=clang nimble bench_ec_msm_bn254_snarks_g1
CC=clang nimble bench_ec_msm_bls12_381_g1)

**bridge-bot** 07:57
<mratsim> My impl is significantly faster than BLST (re @CPerezz: Is Bls12-381 based on Blst??)

**bridge-bot** 07:59
<mratsim> you have detailed serial benchmarks vs blst and gnark here: https://github.com/mratsim/constantine/pull/220 (re @CPerezz: Is Bls12-381 based on Blst??)

**bridge-bot** 07:59
<CPerezz> Unsure if 1.66x slowdonw in MSM pays off for all the keccak reductions. 
Still we need to consider Type 2/3s where they can simply not support Verkle and have still binary trees they will just loose performance as they don't support keccak either (re @mratsim: My impl is significantly faster than BLST)

**bridge-bot** 07:59
<mratsim> And for pasta-msm (from Supranational as well): https://github.com/mratsim/constantine/pull/243#issuecomment-1570232834

**bridge-bot** 08:01
<mratsim> there is also the security angle, 98~110 bit of security for BN254.

But adding the precompiles does not remove the option to use BN254.

Unless we're talking about not shipping Verkle at all? (re @CPerezz: Unsure if 1.66x slowdonw in MSM pays off for all the keccak reductions. 
Still we need to consider Type 2/3s where they can simply not support Verkle and have still binary trees they will just loose performance as they don't support keccak either)

**bridge-bot** 08:05
<mratsim> An alternative would be to stay on BN254 and use Goblin Plonk, though I can't read their Elliptic Curve Virtual Machine article here https://hackmd.io/@aztec-network/BkGNaHUJn/%2FPJWE1lpSQqaWKQbYajwf1g (cc <@427491045308235776> )

**bridge-bot** 08:09
<mratsim> Besides type-1 zkEVM, coprocessors companies (Axiom, Lagrange, ...) are probably the most impacted by the Verkle Trees change because they have no choice but to follow L1 (re @CPerezz: Unsure if 1.66x slowdonw in MSM pays off for all the keccak reductions. 
Still we need to consider Type 2/3s where they can simply not support Verkle and have still binary trees they will just loose performance as they don't support keccak either)

**bridge-bot** 08:11
<CPerezz> Fair point. But they are suffering from keccak quite a lot. In any case, agree it would be a pain. I'll also chat to them to gather more feedback!

We will always find reasons not to do somehting ofc. But it's about finding out if it benefits most of the ecosystem I assume. And how to make it less painful for the rest who aren't benefited. (re @mratsim: Besides type-1 zkEVM, coprocessors companies (Axiom, Lagrange, ...) are probably the most impacted by the Verkle Trees change because they have no choice but to follow L1)

**bridge-bot** 08:55
<mratsim> Note that for 2^16 = 65536 and 2^18 - 262k points,
Constantine BLS12-381G1 MSM is between 2x faster to 1.5x faster halo2curves BN254 MSM
[attachment: file_3.jpg]

**bridge-bot** 08:56
<mratsim> Note that for 2^16 = 65536 and 2^18 - 262k points,
Constantine BLS12-381G1 MSM is between 1.9x faster to 1.5x faster halo2curves BN254 MSM
[attachment: file_3.jpg]

**bridge-bot** 12:03
<mratsim> Adding Advaita and Agnish who are implementing Verkle Trees as part as EF Fellowship program and found an interesting Verkle Trees in circuit impl.

**bridge-bot** 12:12
<agnxsh> https://github.com/nikkolasg/halo2-circuits although this uses Pasta with Blake2 in transcript afaik

**bridge-bot** 12:31
<asqyzeron> I asked that question during our team meeting today, and here is what came out of it:

- these BLS precompiles are outdated, but upgrading them should not be a problem
- if kilic can still be used, then we have done a lot of fuzzing and we are quite confident that this could be part of a small fork
- we need to have a backup library, because none of us are crypto experts and if something goes wrong, we must be able to have a fallback. This is what we do with the kzg library.
- we didn't proceed with these BLS precompiles because EVMMAX was making progress with great strides back then, and that is still our favorite option.
- the risk with adding these precompiles in a smaller fork is that there is no such thing as a small fork and it's a slippery slope

TLDR the feedback is that the BLS precompiles shouldn't be too much work for us after all, but great care has to be taken that this doesn't turn into a major fork. (re @mratsim: > The precompile seems to me like a small change because there is no backward compat considerations, do you know what decided people to delay it? or maybe roughly the ACD where it was decided?)

**bridge-bot** 12:45
<CPerezz> Onur is in PSE with me. So no issues (I assume) on helping with anything needed there. (re @asqyzeron: I asked that question during our team meeting today, and here is what came out of it:

- these BLS precompiles are outdated, but upgrading them should not be a problem
- if kilic can still be used, then we have done a lot of fuzzing and we are quite confident that this could be part of a small fork
- we need to have a backup library, because none of us are crypto experts and if something goes wrong, we must be able to have a fallback. This is what we do with the kzg library.
- we didn't proceed with these BLS precompiles because EVMMAX was making progress with great strides back then, and that is still our favorite option.
- the risk with adding these precompiles in a smaller fork is that there is no such thing as a small fork and it's a slippery slope

TLDR the feedback is that the BLS precompiles shouldn't be too much work for us after all, but great care has to be taken that this doesn't turn into a major fork.)

**bridge-bot** 13:11
<mratsim> > - we need to have a backup library, because none of us are crypto experts and if something goes wrong, we must be able to have a fallback. This is what we do with the kzg library.

The same concern was on the Consensus side, and if BLST / BLS12-381, consensus clients are also SOL.

That said:

- Milagro-crypto / Miracl, the OG backend is still usable for precompiles, way to slow for consensus with 900k validators but for pairings here and there for rollups, it's possible. The Rust version is maintained by Sigma Prime and the Nim/C version is tested in CI by Nimbus.
- MCL has been audited in 2020 and has dedicated Go API and I still see people using it. The main audit issue, doubt on JIT compiler, has been addressed by ASM generated statically through LLVM IR. Furthermore, the JIT backend (xbyak) has been in production for 6+ years at Intel for their large scale machine learning project oneDNN (https://github.com/oneapi-src/oneDNN/tree/master/src/cpu/x64/xbyak). Also MCL has been used extensibly in libff and libsnark, the original SNARK library. MCL has also been fuzzed by cryptofuzz.
It was the backend of Prysm for a while iirc.
- BLST has been used in production by Ethereum Consensus, Filecoin (original sponsors), Algorand, Chia, Dfinity, Tezos, ...
  It has been formally transcribed and tested by Galois, fuzzed extensively through cryptofuzz
- Constantine (my own impl) has been fuzzed extensively through cryptofuzz and integrated in Google 24/7 OSS-fuzz, with @justindrake , there was talk in 2021 to go through Galois for formal verification as well.
- Gnark-crypto has been fuzzed extensively for EIP4844 / KZG and has been audited by Kudelski for use in Algorand, iirc either coinbase or binance were also looking for a go library. Iirc, the only issue is that their map_to_g1 / map_to_g2 is using the generic method instead of the optimized one (svdw instead of swu), that gives different results.

S <clipped message>

**bridge-bot** 13:24
<adietrichs> I'm not super close to the Verkle effort, so just a meta comment: Clearly L2s and L1 have somewhat different requirements. (e.g. stateless execution might not matter / matter differently for L2, total state size in L2 might be much larger, zk, bridge proofs, etc.). I think in case most L2s want to end up adopting Verkle, we should very much avoid this being yet another feature optimized for L1 and only "good enough" for L2s. If anything, it should be the other way around. I think the window before L1 commits to a specific path on this is ~3 months, so if there are any changes that would make Verkle more L2 optimized, that would be super high value to figure out asap.


### 2023-11-24

**potuz** 02:48
CC <@478484815155429376> who  has been advocating for Verkle not to be prioritized on L1, and actually implement it first on L2 where it would be presumably more urgent sooner (at least on some L2s)

**bridge-bot** 03:53
<rudolf6> FYI the next Verkle Implementers Call is this Tuesday (Nov 28th) at 14:00 UTC. 

Would be great to have more L2 folks there 🙏 

More info/link will be shared in the #verkle-trie channel in R&D discord. 

Can drop your email here if you want to be added directly to the calendar event: 
docs.google.com/forms/d/1yTN_Gf4oPGg6z4xenaYK2QCSyP2keLrhfqyeZXs851k

To add agenda items:
https://github.com/ethereum/pm/issues/902


### 2023-11-25

**bridge-bot** 01:51
<SamWilsn> On the EIPs/Working Groups front, I've put up a very early prototype of what the tooling for working groups might look like: https://eips.fyi/ (rendered), https://github.com/eips-wg (source).

You folks are probably the first candidate for forming a new working group, so I'd welcome any feedback you might have.


### 2023-11-30

**poojaranjan** 16:38
Looking into https://github.com/ethereum/RIPs  It seems to be receiving proposals already.
 
In yesterday's EIPIP meeting, we briefly discussed  about the need for RIP editors and Meta proposal to explain the RIP process to make proposals.

 <@550420431744794624> and  <@415548822983278593>  were proposed as editors. May I request to add `rip-editors.yml`  file in the repo to list editors name?


### 2023-12-02

**bridge-bot** 21:22
<e_nyc> looks like there’s an implementation of 3074 in an REVM fork

https://github.com/clabby/eip-3074-foundry


### 2023-12-03

**bridge-bot** 12:28
<vb271828> One topic I would love this group to discuss properly: *compression*

**bridge-bot** 12:29
<vb271828> One huge part of the roadmap for L2 improvement has always been increasing efficiencies by doing data compression, see:

**bridge-bot** 12:29
<vb271828>
[attachment: file_4.jpg]

**bridge-bot** 12:29
<vb271828> But so far, this basically has not happened at all

**bridge-bot** 12:31
<vb271828> My understanding as to why is twofold:

1. There are technical challenges with doing stateful compression, namely that it would require nodes to have a larger internal state, and there's a lot of work in doing this well
2. Stateless compression is totally possible, but we haven't figured out a good way to *incentivize* compression at the app level. And so even though in reality that infamous "1400 byte ERC4337 op" is actually much much smaller on-chain, the sender doesn't benefit from the compression, because they still get charged for the full 1400 bytes. And the fact that you can't save gas in your dapp by compressing means that no one bothers to compress.

**bridge-bot** 12:33
<vb271828> (2) seems fundamentally easier to solve than (1). One simple way to do it is to agree across the ecosystem on a *special-purpose* compression algorithm that's specifically optimized for EVM txs and ERC4337 ops that contain ABI calldata, apply it op-by-op, and charge gas costs based on that.

**bridge-bot** 12:33
<vb271828> Does that seem reasonable/correct to people here?

**bridge-bot** 12:36
<jordibaylina> We are activelly working in statefull compression. We are managing numbers of about 6x / 7x.

**bridge-bot** 12:38
<jordibaylina> One of the problems that we will have to face is that the TransactionHash includes the signature, which after compression there is no reason to be available. We are thinking in a proposal of an alias for txhash where the signature is not included in the hash.

**bridge-bot** 12:41
<vb271828> for ERC4337 ops we already have that by default, right

**bridge-bot** 12:42
<jordibaylina> https://www.youtube.com/live/E4HxKHRbFZ4?si=aHnyZBYHlj6xP7oW

**bridge-bot** 12:53
<vb271828> ooh nice! any chance you can dig up the slides of this for me? (re @jordibaylina: https://www.youtube.com/live/E4HxKHRbFZ4?si=aHnyZBYHlj6xP7oW)

**bridge-bot** 12:55
<jordibaylina> @krlosMata Could you share the slides? I think you did another tal in Istambul about data compression.

**bridge-bot** 13:02
<jordibaylina> mmm.  Ineresting. UserOpHash includes other fields like entryPoint or paymaster, but probably it can be adapted easilly to normal Txs... (re @vb271828: for ERC4337 ops we already have that by default, right)

**bridge-bot** 13:10
<vb271828> right but entrypoint and paymaster are going to be like 1-4 bits with proper compression

**bridge-bot** 13:11
<vb271828> because most txs will use the same entrypoint, and there would be a very short list of paymasters that almost all txs use

**bridge-bot** 16:30
<EdFelten> Our experience with Arbitrum has favored batching transactions, followed by a good general-purpose compression algorithm like brotli.  This gives you most of the benefit of fully stateless compression, without requiring any compression state in the chain's state tree.

**bridge-bot** 16:32
<EdFelten> Our previous implementation (before the August 2022 Nitro upgrade) used special-purpose compression within each transaction, but that was much less effective.  In principle one could do special-purpose compression within each tx, followed by batching and general-purpose compression, but our experiments suggest that that wouldn't improve compression by much.

**bridge-bot** 16:45
<krlosMata> Here is the talk about data compression on the evm summit: https://app.streameth.org/devconnect/evm_summit/session/custom_datacompression_in_polygon_zkevm
It basically goes deep in the specific data-compression spec with a practical example (re @jordibaylina: @krlosMata Could you share the slides? I think you did another tal in Istambul about data compression.)

**bridge-bot** 16:57
<krlosMata> sure !
here are the slides links:
- ethCC —> https://docs.google.com/presentation/d/1pZIhlN8rCKYvto6E1HgDWXtd71D0k4uUtlT2MI5nQc0/edit#slide=id.g255e5cb8e5e_0_7
- evm summit —> https://docs.google.com/presentation/d/1OeB0iV6qEobF6PxzH8vBiH4YdYN3keWEscFMZ_EDtYQ/edit#slide=id.g29a024febfd_0_61 (re @vb271828: ooh nice! any chance you can dig up the slides of this for me?)

**bridge-bot** 22:17
<rbayardo> _"We are thinking in a proposal of an alias for txhash where the signature is not included in the hash."_

Would love to see a no-signature-txhash made into a standard proposal, possibly via RIP process. Even for optimistic rollups I envision migration to aggregatable signature scheme for transactions requiring only one signature per batch instead of one per tx. This would nicely reduce L1 data fees. But that breaks ability to recover a txhash as it is currently computed.

**bridge-bot** 22:20
<rbayardo> .... even without aggregatable signatures we could drop the signatures from the batch with a zk-proof of ECDSA signature verification (e.g. https://0xparc.org/blog/batch-ecdsa) if it weren't for the txhash concern.


### 2023-12-04

**bridge-bot** 01:50
<dcposch> I'm experimenting with bundle compression. Avoids the "rollups can't easily offer a discount for compressible calldata" issue. The goal is cheaper 4337 on L2.

TLDR; instead of calling EntryPoint directly, bundler calls via a proxy which inflates a compressed bundle.

Wrote a POC last night: https://github.com/daimo-eth/bulk

(In this draft—early, not yet deployed even on testnet-—apps can register their own inflator functions.)

Just templating gets us from ~1600 bytes to ~400 bytes calldata for our common case = a singleton bundle containing a stablecoin transfer. I think we could go further. (re @vb271828: My understanding as to why is twofold:

1. There are technical challenges with doing stateful compression, namely that it would require nodes to have a larger internal state, and there's a lot of work in doing this well
2. Stateless compression is totally possible, but we haven't figured out a good way to *incentivize* compression at the app level. And so even though in reality that infamous "1400 byte ERC4337 op" is actually much much smaller on-chain, the sender doesn't benefit from the compression, because they still get charged for the full 1400 bytes. And the fact that you can't save gas in your dapp by compressing means that no one bothers to compress.)

**bridge-bot** 01:51
<dcposch> Curious if we're on the right track.

**bridge-bot** 02:23
<jessepollak> This seems like a very smart approach - I like how it composes with the 4337 standard. Good example of how us having standardization in the stack enables us to layer on additional functionality. Curious for others takes. (re @dcposch: Curious if we're on the right track.)

**bridge-bot** 08:28
<thegaram33> Scroll is also experimenting with general-purpose compression (implementing decompression in the circuits), combined with some common stateful compression approaches (re @EdFelten: Our experience with Arbitrum has favored batching transactions, followed by a good general-purpose compression algorithm like brotli.  This gives you most of the benefit of fully stateless compression, without requiring any compression state in the chain's state tree.)

**bridge-bot** 08:30
<thegaram33> in zkEVMs, assuming sequencers and provers are (will be) different entities, this batch ECDSA would need to be computed by the sequencer, since the provers are not guaranteed to have access to the original signatures. (re @rbayardo: .... even without aggregatable signatures we could drop the signatures from the batch with a zk-proof of ECDSA signature verification (e.g. https://0xparc.org/blog/batch-ecdsa) if it weren't for the txhash concern.)

**bridge-bot** 08:42
<vb271828> Here's some quick theorycrafting from me:

**bridge-bot** 08:42
<vb271828> https://hackmd.io/@vbuterin/eip4844_compression_theorycrafting

**bridge-bot** 08:43
<vb271828> I would look but github is not opening for me right at this moment, will check later (re @dcposch: I'm experimenting with bundle compression. Avoids the "rollups can't easily offer a discount for compressible calldata" issue. The goal is cheaper 4337 on L2.

TLDR; instead of calling EntryPoint directly, bundler calls via a proxy which inflates a compressed bundle.

Wrote a POC last night: https://github.com/daimo-eth/bulk

(In this draft—early, not yet deployed even on testnet-—apps can register their own inflator functions.)

Just templating gets us from ~1600 bytes to ~400 bytes calldata for our common case = a singleton bundle containing a stablecoin transfer. I think we could go further.)

**bridge-bot** 08:51
<vmihov> this looks very interesting. do you include the storage of the SMTs in the data compression calcs? I suppose these 2 trees are provided with each batch, right? (re @krlosMata: sure !
here are the slides links:
- ethCC —> https://docs.google.com/presentation/d/1pZIhlN8rCKYvto6E1HgDWXtd71D0k4uUtlT2MI5nQc0/edit#slide=id.g255e5cb8e5e_0_7
- evm summit —> https://docs.google.com/presentation/d/1OeB0iV6qEobF6PxzH8vBiH4YdYN3keWEscFMZ_EDtYQ/edit#slide=id.g29a024febfd_0_61)

**bridge-bot** 09:00
<drortirosh> We experimented with compressors.

The idea is that apps/users only deal with normal, uncompressed data.
The bundler creates a bundle, passes the encoded "handleOps" calldata into the off-chain compressor , and then call EPDecompressor(compressedData), which decompresses it on-chain and calls the entryPoint.
It requires no integration point with apps or even other bundlers.
The only downsize with current erc-4337, is that the eth_getUserOperation RPC call becomes more complex, as it has to decompress the data, instead of parse the transaction. e.g. it requires the above EPDecompressor contract to have a standardized view call to decompress a single UserOp for a bundle.

About compression types:
Stateless compression works on a bundle level. It is only effective if bundle is large (no real redundant data within a UserOp, except maybe zeroes). This part is heuristic, and can't be easily shared with users (the bundler decides which ops to include, and ultimately, what can be compressed, or not)

L2 compression (e.g Arbitrum's brotli) achieves just that.

We do have an experimental stateful compression, which compresses addresses down to 4-5 bytes. It is "un-opinionated", and thus doesn't try to have better compression for "privileged" addresses (it is not even 4337-related, but compresses any sequence of 20 bytes using the on-chain dictionary)

This compression is deterministic for each userop, and thus a bundler can report back to the app (and enforce) lower gas cost. The bundler is not incentivized directly to refund the users, but in a competitive market, the ones who do will attract more users.

As for numeric values, we could suggest apps to use that gas limits and prices with 8-bit worth of data. that adds 0.5% "slack", but reduce the nonzero footprint of those numbers to 1-2 bytes, instead of ~6-8 (assuming RLZ compresses all surrounding zeros) (re @vb271828: My understanding as to why is twofol <clipped message>

**bridge-bot** 09:19
<vb271828> I think the lowest-overhead way of doing this is to define a "canonical dictionary" for each field, and have a bitfield that specifies for each field whether you're using the "full encoding" (4-32 bytes) or the "short encoding" (1 byte). The short encoding would just be an enumeration of the 256 most commonly used values in that field

**bridge-bot** 09:19
<vb271828> this would generically cover transaction values, gas prices, token addresses, and lots of other stuff

**bridge-bot** 09:19
<vb271828> and of course you don't use RLP for the compressed form, because RLP is not byte-efficient

**bridge-bot** 09:22
<vb271828> if someone can give me a dump of all or a very huge number of 4337 ops that have been used on-chain, I can try to generate this automatically and see what the compression gains are

**bridge-bot** 09:26
<krlosMata> The `addressTree` and the `dataTree` are known for each batch (set of txs) since they can be completely build from data availability (function `uncompressed address` & `uncompressed 32 bytes` to add leafs on the trees).

Storage [`address <> index` or `32bytes <> index`] on those SMT will be done just only once. Then you can refer `address` or `32 bytes` to that `index`from now on. Therefore, the cost of adding is mitigated along the time for all txs referencing that `index` (re @vmihov: this looks very interesting. do you include the storage of the SMTs in the data compression calcs? I suppose these 2 trees are provided with each batch, right?)

**bridge-bot** 09:27
<vb271828> I do think that going from stateless -> stateful compression should be a second stage

**bridge-bot** 09:27
<vb271828> As there's huge gains from stateless compression that are not yet captured

**bridge-bot** 09:27
<vb271828> Like that infamous 1600 byte ERC4337 op

**bridge-bot** 09:27
<vb271828> like, even statelessly you can compress that down to <150 bytes

**bridge-bot** 09:53
<dcposch> 1600 bytes was about half the 4337 bundle transaction, half the single op inside

Got it down to 353 bytes here. Could def go further. (this is the raw tx size on L2 > L1 data after rollup compression should be smaller)

https://docs.google.com/spreadsheets/d/1rf3AJMmm9BCkBsmQiRq4yP3Zhne9vIW-ib0Dp4QD2Tw/edit

**bridge-bot** 09:55
<dcposch> thanks @adietrichs for the original analysis

**bridge-bot** 10:02
<vb271828> 7b2274797065223a22776562617574686e2e676574222c226368616c6c656e6765223a22415141415a5650485830567a705463726d35665a6846505f566369545433584d57484832624e7a6a6435346531774e354d32696f222c226f726967696e223a226461696d6f2e636f6d227d sig.clientDataJSON  111 1776

**bridge-bot** 10:02
<vb271828> ok wtf is this

**bridge-bot** 10:03
<kristofgazso> i think that’s part of the passkey data

**bridge-bot** 10:03
<vb271828> ```
>>> bytes.fromhex('7b2274797065223a22776562617574686e2e676574222c226368616c6c656e6765223a22415141415a5650485830567a705463726d35665a6846505f566369545433584d57484832624e7a6a6435346531774e354d32696f222c226f726967696e223a226461696d6f2e636f6d227d')
b'{"type":"webauthn.get","challenge":"AQAAZVPHX0VzpTcrm5fZhFP_VciTT3XMWHH2bNzjd54e1wN5M2io","origin":"daimo.com"}'```

**bridge-bot** 10:03
<vb271828> that is definitely an inefficient encoding...

**bridge-bot** 10:04
<vb271828> ok so that's 353 bytes including the 4337 wrapper tx?

**bridge-bot** 10:04
<vb271828> I think it's fair to not include the wrapper tx, because that's a fixed cost

**bridge-bot** 10:06
<drortirosh> - defining fields means we compress only the header, not the content.
- "most commonly used" values is biased. e.g. what paymaster values would you select? I believe the most useful one will be introduced a year from now, while all slots are already filled. making them editable requires some centralized authority on the list. (re @vb271828: I think the lowest-overhead way of doing this is to define a "canonical dictionary" for each field, and have a bitfield that specifies for each field whether you're using the "full encoding" (4-32 bytes) or the "short encoding" (1 byte). The short encoding would just be an enumeration of the 256 most commonly used values in that field)

**bridge-bot** 10:07
<vb271828> one way to do it is to just make a dynamic counter

**bridge-bot** 10:08
<vb271828> Another is an on-chain auction 😂

**bridge-bot** 10:08
<vb271828> But honestly I think in this case there is a simple credibly-neutral way to do it: *for now* just set it to be the most commonly used paymasters based on a fair count of whihc paymasters have been used on-chain so far

**bridge-bot** 10:08
<vb271828> And update it with something else later

**bridge-bot** 10:15
<kristofgazso> for this proxy contract, i was thinking of a completely unopinionated and extensible templating / expansion system

the proxy contract could just have 2 functions:

handleCompressedOps(template: address, compressedOps, bytes[])
expandCompressedOp(template: address, compressedOp: bytes)

as part of the call, a remote contract would be responsible for expanding the data for the op

the bundler would individually choose which templates to trust and whitelist them

a new rpc method, eth_sendCompressedUserOperation would be added to the bundlers

**bridge-bot** 10:16
<vb271828> the problem is that the gas pricing needs to be opinionated

**bridge-bot** 10:17
<vb271828> when a user sends a tx, it should not be possible to charge them 6x more by pushing them through a different decompressor that's less efficient

**bridge-bot** 10:18
<kristofgazso> well the user specifies the preVerificationGas they're going to spend, so if the bundler chooses a super inefficient decompressor then the bundler is the one who suffers

**bridge-bot** 10:19
<vb271828> right but I mean the total data gas that gets charged for them

**bridge-bot** 10:19
<vb271828> unless the goal is that the user just provides the max data gas they're willing to pay as a number

**bridge-bot** 10:19
<vb271828> ?

**bridge-bot** 10:20
<vb271828> so if a decompressor exists that can compress the user's op down to that number, the bundler goes through them, otherwise the bundler has no choice but to ignore the op (or lose money)

**bridge-bot** 10:21
<kristofgazso> well i was imagining the user actually specifies the decompressor as part of the eth_sendCompressedUserOperation rpc call, so the bundler isn't responsible for picking it (re @vb271828: so if a decompressor exists that can compress the user's op down to that number, the bundler goes through them, otherwise the bundler has no choice but to ignore the op (or lose money))

**bridge-bot** 10:21
<kristofgazso> the bundler just checks if the decompressor is whitelisted for them, does some super basic validation and that's it

**bridge-bot** 10:22
<vb271828> right but I mean how the malicious case gets handled

**bridge-bot** 10:22
<vb271828> I think we'd need to add a `max_blob_gas` param alongside `max_fee_per_blob_gas`

**bridge-bot** 10:23
<kristofgazso> sorry what malicious case do you mean?

as a bundler i'd personally audit the decompressor contract to make sure i can't be bamboozled (re @vb271828: right but I mean how the malicious case gets handled)

**bridge-bot** 10:25
<drortirosh> It that "1600 byte erc4337":
- RLZ compressed it down to half the gas.
- Another 110 bytes are not "outer 4337 tx" but outer TRANSACTION, unrelated to 4337 
- The protocol itself is quite heavy, as it carries a JSON inside.
I don't think this TX is a good for any comparison, since it is based on protocol that is 4337-only. A better comparison would be for protocol that is used both with and without AA. (re @vb271828: Like that infamous 1600 byte ERC4337 op)

**bridge-bot** 10:28
<vb271828> the bundler puts the user's tx through a much worse decompressor than the decompressor that the user intended, and uses that to charge the user more gas (re @kristofgazso: sorry what malicious case do you mean?

as a bundler i'd personally audit the decompressor contract to make sure i can't be bamboozled)

**bridge-bot** 10:30
<drortirosh> The bundler accepts a UserOp based on the gas written in it.
Bundlers might refuse nonprofitable userops. but if the bundler knows the actual cost for itself (by compression), and the user knows this bundler is cheaper, then the user will switch to this bunder's RPC.
I try not to involve the user with the compression: the interface is RPC: estimateUserOp to get the needed gas, and sendUserOp to send. the bundler performs all compression.

**bridge-bot** 10:34
<kristofgazso> hmm yeah i think we're thinking about two different things

i was thinking of a system where the user itself specifies the decompressor that should be used and the bundler is super unlikely to which (because in all likelyhood the user is already picking the most efficient decompressor for their usecase). the bundler simply uses a proxy contract that the bundler makes the call to the entrypoint through that actually does the decompression, not modifying the current entrypoint at all

so because of that, the decompressed useroperation struct that eventually gets submitted to the entrypoint is the same as it is right now. this means the gas the user would pay for the calldata cost, i.e. the preVerificationGas, is already predefined by the user from the get-go and there is nothing the bundler can do to increase or decrease the amount the user will pay for it

i think what you guys are thinking of is a system where the interfaces for the user don't change and its the bundler's job to figure out how which contract they're going to use to be able to compress it as much as possible.

am i understanding it correctly?

**bridge-bot** 10:35
<vb271828> Right now a user has a "max fee per gas" but it doesn't have a "max bytes" parameter

**bridge-bot** 10:35
<vb271828> What we want is, for a user to have to pay data gas based on the *compressed* UserOp size, and not the uncompressed size

**bridge-bot** 10:36
<vb271828> The challenge is: suppose my UserOp is 352 bytes uncompressed, 39 bytes compressed. I send it to a bundler expecting to pay `39 * data_gasprice` data gas. But the bundler instead sends it through a worse decompressor that just implements the identity function. And so I end up paying `352 * data_gasprice` data gas.

**bridge-bot** 10:37
<vb271828> So the user needs to either (i) specify the decompressor in the op, or (ii) specify the number 39 in the op

**bridge-bot** 10:37
<vb271828> Or of course (iii) we have one canonical decompressor across the ecosystem, but that seems more politically contentious and worse, I suppose

**bridge-bot** 10:45
<kristofgazso> sorry i still must be missing something — could you point out where my logic is going wrong?

the end user doesn't directly pay the cost for the data gas, the bundler does. the user only pays for the preVerificationGas * effective userop gas price, where the preVerificationGas is specified in advance.

therefore if for any reason the bundler uses an identity function to include it which baloons the call data cost then the only one they're hurting is themselves, it's the bundler who suffers, since the amount i pay is totally fixed in place by the preVerificationGas and can't vary at all

**bridge-bot** 10:53
<drortirosh> You pay based on what you wrote in the userop itself.
by accepting your userop, the bundler agrees to receive that amount, regardless if the bundler itself actually performs the compression (but he probably will, to be cash-positive)
You use a bundler service to estimate the gas (`eth_estimateUserOperation`). 
If there is such a market (different bundlers with different compressions), then users will "shop around" for a bundler service with best gas (cost) estimations, and continue to use that. (re @vb271828: The challenge is: suppose my UserOp is 352 bytes uncompressed, 39 bytes compressed. I send it to a bundler expecting to pay 39 * data_gasprice data gas. But the bundler instead sends it through a worse decompressor that just implements the identity function. And so I end up paying 352 * data_gasprice data gas.)

**bridge-bot** 10:55
<vb271828> right but where do you write in the userop today how much you pay? (re @drortirosh: You pay based on what you wrote in the userop itself.
by accepting your userop, the bundler agrees to receive that amount, regardless if the bundler itself actually performs the compression (but he probably will, to be cash-positive)
You use a bundler service to estimate the gas (eth_estimateUserOperation). 
If there is such a market (different bundlers with different compressions), then users will "shop around" for a bundler service with best gas (cost) estimations, and continue to use that.)

**bridge-bot** 10:55
<vb271828> I only see per-gas price fields

**bridge-bot** 10:55
<kristofgazso> in the preVerificationGas (re @vb271828: right but where do you write in the userop today how much you pay?)

**bridge-bot** 10:55
<drortirosh> Custom per-app compresions is possible, but:
1. overhead on each on-chain userop with the compressor (unless the same compressor can be used for many ops in this bundle, e.g. "compressor aggregation"...
2. integration with compression sdk for each app. while it is doable, I think it should be optional. (re @kristofgazso: hmm yeah i think we're thinking about two different things

i was thinking of a system where the user itself specifies the decompressor that should be used and the bundler is super unlikely to which (because in all likelyhood the user is already picking the most efficient decompressor for their usecase). the bundler simply uses a proxy contract that the bundler makes the call to the entrypoint through that actually does the decompression, not modifying the current entrypoint at all

so because of that, the decompressed useroperation struct that eventually gets submitted to the entrypoint is the same as it is right now. this means the gas the user would pay for the calldata cost, i.e. the preVerificationGas, is already predefined by the user from the get-go and there is nothing the bundler can do to increase or decrease the amount the user will pay for it

i think what you guys are thinking of is a system where the interfaces for the user don't change and its the bundler's job to figure out how which contract they're going to use to be able to compress it as much as possible.

am i understanding it correctly?)

**bridge-bot** 10:55
<vb271828> aaah so preVerificationGas is basically a synonym for data gas? (re @kristofgazso: in the preVerificationGas)

**bridge-bot** 10:56
<vb271828> (sorry I forget what that field was for suddenly)

**bridge-bot** 10:56
<kristofgazso> basically yeah :) (re @vb271828: aaah so preVerificationGas is basically a synonym for data gas?)

**bridge-bot** 10:56
<vb271828> aha

**bridge-bot** 10:57
<drortirosh> yes. perVerificationGas is a fixed cost for anything you don't pay on-chain - e.g. calldata cost.
(currently, it also doubles to pay for L2 costs, but it is bad at this, since L1-L2 costs vary over time, and thus you end up overpaying, just like with gasPrice pre-1559) (re @vb271828: aaah so preVerificationGas is basically a synonym for data gas?)

**bridge-bot** 11:01
<kristofgazso> yeah totally it should be optional, use should still be able to send uncompressed op structs

you could imagine making the proxy super flexible and allowing it to handle uncompressed ops too, so you would not need to segregate compressed and uncompressed ops during submission and could still bundle them together (re @drortirosh: Custom per-app compresions is possible, but:
1. overhead on each on-chain userop with the compressor (unless the same compressor can be used for many ops in this bundle, e.g. "compressor aggregation"...
2. integration with compression sdk for each app. while it is doable, I think it should be optional.)

**bridge-bot** 11:14
<drortirosh> I think compression should not be part of the core EntryPoint, but a wrapper contract.
as I said earlier, an EPDecompressor receives compressed data, and calls entryPoint.handleOps on-chain.
The decompressor is not a "trusted entity" by anyone: if it fails to decompress, the entryPoint would simply reject it on-chain.
Originally I was thinking about a generic decompressor, but a custom per-userop is also possible. 
That is, a UserOp (uncompressed) is sent to the bundler, along with a "hint" on which compressor it prefers.
It means that the custom decompressor has to register with the above EPDecompressor. There is a question who does this registration - the bundler? the project? who defines which decompressors get "privileged" ids (1 byte) (re @kristofgazso: yeah totally it should be optional, use should still be able to send uncompressed op structs

you could imagine making the proxy super flexible and allowing it to handle uncompressed ops too, so you would not need to segregate compressed and uncompressed ops during submission and could still bundle them together)

**bridge-bot** 15:18
<kristofgazso> we're totally on the same page Dror

the one thing i think that could fix privilidge issue is making it so these privilidged ids are 4 bytes instead of 1 byte. 4,294,967,296 should be enough to allow people to register freely

**bridge-bot** 15:36
<drortirosh> yes, using it with the same id as stateful address compression is great (though it reduces slightly the per-userop compression (re @kristofgazso: we're totally on the same page Dror

the one thing i think that could fix privilidge issue is making it so these privilidged ids are 4 bytes instead of 1 byte. 4,294,967,296 should be enough to allow people to register freely)

**bridge-bot** 16:49
<dcposch> Necessary for passkey support (websuthn). A big UX win, but unavoidably signs json.

Fortunately everything but the actual challenge is repeated and can be removed with (app-specific or stateful) compression.

**bridge-bot** 16:57
<SamWilsn> A (de)compression precompile might not be as contentious, especially if it can be updated to support new algorithms. (re @vb271828: Or of course (iii) we have one canonical decompressor across the ecosystem, but that seems more politically contentious and worse, I suppose)

**bridge-bot** 17:07
<shemnon> That kind of a precompile is a good candidate for progresive precompiles: https://ethereum-magicians.org/t/progressive-precompiles-via-create2-shadowing/14821/26 - That allows impls to optimize or not if an EVM form of the precompile logic already exists.

**bridge-bot** 17:08
<shemnon> Also allows for pre-deployment so it can be used prior to network upgrades, modulo gas.

**bridge-bot** 17:19
<vb271828> yeah this could work, though going up to 4 bytes has the downside that it would be a significant cost increase in the final compressed case (re @kristofgazso: we're totally on the same page Dror

the one thing i think that could fix privilidge issue is making it so these privilidged ids are 4 bytes instead of 1 byte. 4,294,967,296 should be enough to allow people to register freely)

**bridge-bot** 17:21
<vb271828> eg. take a uniswap trade, where you provide the uniswap address and the token address. With optimal compression, that could probably be reduced to ~30 bytes in almost all cases (as the uniswap address would be one of the 256 most popular, as would the token address almost all of the time). But if we do 4-byte compression, that would go up to 36 bytes

**bridge-bot** 17:21
<vb271828> there's a tradeoff between optimality and fairness

**bridge-bot** 17:22
<vb271828> though I think we can get credible neutrality by having an on-chain compressor that actually tracks how often a given contract is touched/used

**bridge-bot** 17:52
<yoavw> I wonder how much of the calldata is large round decimal numbers. Any user-provided value (gas fees, eth/token amounts, allowances...) tends to be a round decimal number shifted by at least 10**18. General purpose compression algorithms wouldn't compress it well, but a special-purpose compressor that replaces them with (base,exponent) before applying a general purpose compressor, might.

**bridge-bot** 17:56
<kristofgazso> instead of deciding globally how big to make these privilidged ids and all we could make it so there is just a standard interface for decompressors (a one function interface in all likelyhood) and they are deployed to different addresses. then its actually the bundler who maintains their own proxy contract that they send ops through, where the bundler themselves decides how to store the decompressor contracts in storage


### 2023-12-05

**bridge-bot** 01:53
<zen_llama> Gm Gm


### 2023-12-07

**poojaranjan** 19:56
Made a PR to add editors' list based on suggestions received in the last EIPIP meeting. Should there be alternate name proposals, happy to update. 
https://github.com/ethereum/RIPs/pull/4

**bridge-bot** 20:33
<drortirosh> We want compression to be deterministic, so that a user can tell how good its op will compress (and thus what will be its cost).
Obviously, bundlers can make decisions that result in a better compression (eg selecting UserOps that share dara, and thus compress better together). But we can't force bundlers to do so, and thus can't force them to share the saved cost. (re @kristofgazso: instead of deciding globally how big to make these privilidged ids and all we could make it so there is just a standard interface for decompressors (a one function interface in all likelyhood) and they are deployed to different addresses. then its actually the bundler who maintains their own proxy contract that they send ops through, where the bundler themselves decides how to store the decompressor contracts in storage)


### 2023-12-08

**protolambda** 10:20
This channel is focused more on cross L2 things. But quick answer: Canyon has been deployed to all testnets and governance approved, Delta is a small follow-up upgrade with batch efficiency improvements that was activated on devnets, but will still need public testnet work and a new governance vote. And for 4844 there is a draft in the monorepo, this may be going into Eclipse, the next upgrade after. We’re aiming to develop more iterative small upgrade proposals. Can’t comment on timelines.


### 2023-12-11

**bridge-bot** 10:22
<ulerdogan> gm! reminder for the next RollCall (https://github.com/ethereum/pm/issues/907), happening on Wednesday. the r1 precompile, EIP-7212, will be discussed as a RIP last call. sharing the EIP (https://eips.ethereum.org/EIPS/eip-7212) itself and the forum discussion (https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789?u=ulerdogan) if you want to check it out before the call.

**jmederos** 22:50
sorry, just joined the channel, how can I participate in this calls? is the link posted here or do I need an invite?


### 2023-12-12

**abcoathup** 00:28
"Zoom link shared on RIP coordination in the RollCall channel in the EthR&D Discord which is bridged to the RollCall telegram channel shortly before the call."

From: https://github.com/ethereum/pm/issues/907


### 2023-12-13

**bridge-bot** 02:13
<CarlBeek> Reminder RollCall call #1 happening in ~12 hours.

Agenda here: https://github.com/ethereum/pm/issues/907
I'll post the Zoom link here before the call
See you all there!

**dshaw7** 13:44
Zoom link?

**bridge-bot** 13:48
<CarlBeek> Call starting in 13 mins, link here :

Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

Meeting ID: 826 7357 6599
Passcode: 576777

**bridge-bot** 14:01
<CarlBeek> Call now

**bridge-bot** 14:01
<vb271828> sorry I would join but I have another call now 😅

**bridge-bot** 16:23
<yoavw> Thanks, everyone, for the call today.  Please review the RIP-7560 PR (https://github.com/ethereum/RIPs/pull/3) and let us know if you see any more necessary changes before we merge it.

**bridge-bot** 16:26
<ulerdogan> Thanks for the discussion today. Same for EIP/RIP-7212 PR (https://github.com/ethereum/RIPs/pull/5) too, we would love to hear your feedback during its Last Call.


### 2023-12-15

**bridge-bot** 17:38
<yoavw> On RollCall I promised I'll write about why EIP-3074 and ERC-4337 / RIP-7560 don't try to solve the same problem, so here: https://twitter.com/yoavw/status/1735671294274781633

**bridge-bot** 17:55
<vb271828> It's a great post!

**bridge-bot** 17:56
<SamWilsn> Is the long term goal to eventually remove enshrined EOAs at some point?

**bridge-bot** 17:57
<vb271828> My own dream definitely has been to do that from the start

**bridge-bot** 17:57
<vb271828> though imo it's okay to be pragmatic and leave that until the 10+ year long term if we have to

**bridge-bot** 17:58
<SamWilsn> Of course. I'm thinking really far afield.

**bridge-bot** 17:58
<vb271828> One motivating factor why: we do eventually need a story for quantum-security

**bridge-bot** 17:58
<vb271828> And when quantum computers come, EOAs as they exist today will be screwed

**bridge-bot** 17:58
<lightclient> what about permit?

**bridge-bot** 17:59
<SamWilsn> Like `ecrecover`? (re @lightclient: what about permit?)

**bridge-bot** 17:59
<lightclient> would we need to nerf ecrecover in the quantum story also?

**bridge-bot** 17:59
<vb271828> erc1271 sigs?

**bridge-bot** 17:59
<vb271828> well it depends on whether we get "slow takeoff" or "fast takeoff" QC

**bridge-bot** 18:00
<vb271828> In the slow takeoff case, we just tell everyone to move over to smart contract wallets in an orderly fashion

**bridge-bot** 18:00
<kristofgazso> tooling always seems like the biggest blocker for any AA developments :/ (re @SamWilsn: Like ecrecover?)

**bridge-bot** 18:00
<SamWilsn> Weren't you suggesting a new transaction type, where the arguments to `ecrecover` become an index into a signatures field in the transaction? (re @lightclient: would we need to nerf ecrecover in the quantum story also?)

**bridge-bot** 18:01
<vb271828> In the fast takeoff case, we do an emergency hardfork, where we replace any account with a smart contract wallet that requires a STARK proof of the underlying 12/24-word seed phrase (!!! this is a clever trick to rescue even most people who have sent txs and so whose privkey is exposed !!!), and then after a one week delay a STARK proof of the private key, and that same logic would be replicated for offchain sigs

**bridge-bot** 18:02
<lightclient> this still doesn't protect from stealing tokens via permit though? (re @vb271828: In the fast takeoff case, we do an emergency hardfork, where we replace any account with a smart contract wallet that requires a STARK proof of the underlying 12/24-word seed phrase (!!! this is a clever trick to rescue even most people who have sent txs and so whose privkey is exposed !!!), and then after a one week delay a STARK proof of the private key, and that same logic would be replicated for offchain sigs)

**bridge-bot** 18:03
<vb271828> aaah right because permit is logic inside of contracts

**bridge-bot** 18:03
<vb271828> One aggressive answer would be: QC is a big enough deal to justify monkeying around with user-made contracts even to the extent of replacing their permit implementations

**bridge-bot** 18:03
<vb271828> And EOF would make it easier for us to do that

**bridge-bot** 18:04
<lightclient> it seems pretty unlikely we'd ever actually change user contracts - EOF or not

**bridge-bot** 18:05
<SamWilsn> > EIP-2938 was a breakthrough in account abstraction

❤️

> ERC-4337 accounts can be built and used by anyone.

Wasn't there some restriction on what paymasters are allowed in each node's mempool? I might be misremembering though.

> EIP-3074 uses ECDSA.

Should probably mention that we do have an upgrade path to non-ECDSA algorithms.

> The key remains valid on other chains

Excellent point. I always ignore that.

—

Excellent post! I think it's a fairly clear comparison. (re @yoavw: On RollCall I promised I'll write about why EIP-3074 and ERC-4337 / RIP-7560 don't try to solve the same problem, so here: https://twitter.com/yoavw/status/1735671294274781633)

**bridge-bot** 18:05
<yoavw> Permit uses ecrecover, which uses a precompile.  Couldn't we abstract the fix by changing the precompile in the hard fork?  It could accept something that isn't really a signature but a STARK proof (re @vb271828: One aggressive answer would be: QC is a big enough deal to justify monkeying around with user-made contracts even to the extent of replacing their permit implementations)

**bridge-bot** 18:06
<SamWilsn> I think the length of arguments to ecrecover might constrain that?

**bridge-bot** 18:06
<lightclient> i think this is right, unless we do the tx hack (re @SamWilsn: I think the length of arguments to ecrecover might constrain that?)

**bridge-bot** 18:14
<yoavw> > Wasn't there some restriction on what paymasters are allowed in each node's mempool? I might be misremembering though.

There are restrictions on what the operation can do during validation (before gas payment) on all entities (account, paymaster, factory). A bit similar to the pre-PAYGAS restrictions in 2930, although less restricted since we found ways to enable some use cases like token transfers.

But my point in "ERC-4337 accounts can be built and used by anyone" was that anyone can implement an account (or a paymaster) and anyone can transact with it.  As opposed to having to whitelist it in popular wallets.

> Should probably mention that we do have an upgrade path to non-ECDSA algorithms.

I didn't remember it in the EIP but I see it's now mentioned in the "Signature in Memory" part.  I'll add it  Does this mean abstracting the signature check to a contract, or just hardforking to add another signature scheme?  And would it also invalidate the EOA's non-3074 use of the ECDSA key?

> Excellent post! I think it's a fairly clear comparison.

Thanks! (re @SamWilsn: > EIP-2938 was a breakthrough in account abstraction

❤️

> ERC-4337 accounts can be built and used by anyone.

Wasn't there some restriction on what paymasters are allowed in each node's mempool? I might be misremembering though.

> EIP-3074 uses ECDSA.

Should probably mention that we do have an upgrade path to non-ECDSA algorithms.

> The key remains valid on other chains

Excellent point. I always ignore that.

—

Excellent post! I think it's a fairly clear comparison.)

**bridge-bot** 18:16
<SamWilsn> That makes sense, okay. Don't know where I got the idea that mempool clients would only forward txs for known paymasters.

> Does this mean abstracting the signature check to a contract, or just hardforking to add another signature scheme?

Either or. I'd prefer calling into the contract and leaving validation up to it, but whatever is feasible when we have to abandon ECDSA. (re @yoavw: > Wasn't there some restriction on what paymasters are allowed in each node's mempool? I might be misremembering though.

There are restrictions on what the operation can do during validation (before gas payment) on all entities (account, paymaster, factory). A bit similar to the pre-PAYGAS restrictions in 2930, although less restricted since we found ways to enable some use cases like token transfers.

But my point in "ERC-4337 accounts can be built and used by anyone" was that anyone can implement an account (or a paymaster) and anyone can transact with it.  As opposed to having to whitelist it in popular wallets.

> Should probably mention that we do have an upgrade path to non-ECDSA algorithms.

I didn't remember it in the EIP but I see it's now mentioned in the "Signature in Memory" part.  I'll add it  Does this mean abstracting the signature check to a contract, or just hardforking to add another signature scheme?  And would it also invalidate the EOA's non-3074 use of the ECDSA key?

> Excellent post! I think it's a fairly clear comparison.

Thanks!)

**bridge-bot** 18:18
<yoavw> Right. We won't be able to fit STARK in.  We may be able to use some hacks to feed the data in, but it would be ugly.  E.g. make the precompile stateful with TLOAD/TSTORE, call the transaction as a multicall and using the first call to populate the additional data into it before using the permit.  Possible but ugly. (re @SamWilsn: I think the length of arguments to ecrecover might constrain that?)

**bridge-bot** 18:24
<tomteman> We recently set up a bounty to utilize 4337 to build a quantum resistant account in India's Billion Reasons to Build hackathon, and we just had a successful submission 😊 it's *very* much a prototype, but as a proof of concept it's pretty cool

https://x.com/bisht__13/status/1735516474838843414?s=20 (re @vb271828: And when quantum computers come, EOAs as they exist today will be screwed)

**bridge-bot** 18:24
<yoavw> > That makes sense, okay. Don't know where I got the idea that mempool clients would only forward txs for known paymasters.

It's permissionless but I can see where the confusion could come from.  Paymaster rules are more nuanced:
- If the paymaster doesn't need to access its own storage (only the account's), then it is accepted (and the UserOp is propagated). It has no way to DoS the mempool so it's equivalent to an account.
- If the paymaster does access its own storage, it could DoS the mempool by changing its behavior when used multiple times in the same bundle.  So it is only accepted and propagated if it locked a stake.  The stake serves as a sybil resistance mechanism, allowing nodes to keep a reputation and throttle paymasters that cause mass invalidations.
- A group of nodes may choose to form their own alt mempool where they waive this requirement and choose to trust a certain paymaster after auditing it. But this can't be done in the canonical mempool because the protocol is not opinionated about any specific paymaster.

I guess the confusion came from some people talking about the 3rd case.

> Either or. I'd prefer calling into the contract and leaving validation up to it, but whatever is feasible when we have to abandon ECDSA.

I think it would be important to invalidate the non-3074 use of the ECDSA key at the same time when 3074 replaces it.  Otherwise the compromised key could drain the account, bypassing the invoker. (re @SamWilsn: That makes sense, okay. Don't know where I got the idea that mempool clients would only forward txs for known paymasters.

> Does this mean abstracting the signature check to a contract, or just hardforking to add another signature scheme?

Either or. I'd prefer calling into the contract and leaving validation up to it, but whatever is feasible when we have to abandon ECDSA.)

**bridge-bot** 18:25
<SamWilsn> Ah, thanks for clearing that up.

**bridge-bot** 18:27
<SamWilsn> I think 3074 should fail whenever ecrecover would fail. Should ecrecover fail if there's code at the contract or we drop ECDSA?

**bridge-bot** 18:27
<SamWilsn> I need to proofread better 😅

**bridge-bot** 18:29
<gakonst> Why don't we do 3074+r1 curve BTW?

**bridge-bot** 18:29
<yoavw> and we need to write more readable specs 😜
(btw, we recently rewrote this part and many others, moving the validation rules to a separate ERC which is used by both ERC-4337 and RIP-7560) (re @SamWilsn: I need to proofread better 😅)

**bridge-bot** 18:30
<yoavw> If we tried to enshrine r1 in a way that affects accounts without opting in, some core devs might try to kill us due to the "backdoor argument" (re @gakonst: Why don't we do 3074+r1 curve BTW?)

**bridge-bot** 18:31
<SamWilsn> It's already impossible to get 3074 in without pulling in another crypto primitive, I can't imagine how much harder it'll be to get r1 on top of it :P (re @gakonst: Why don't we do 3074+r1 curve BTW?)

**bridge-bot** 18:32
<Doganalpaslan1> Fully agree on that, R1 should be optional. (re @SamWilsn: It's already impossible to get 3074 in without pulling in another crypto primitive, I can't imagine how much harder it'll be to get r1 on top of it :P)

**bridge-bot** 18:32
<yoavw> Yes.  When ECDSA fails, both ecrecover and 3074 fail.  As well as any EOA in its current form. (re @SamWilsn: I think 3074 should fail whenever ecrecover would fail. Should ecrecover fail if there's code at the contract or we drop ECDSA?)

**bridge-bot** 18:32
<SamWilsn> So when we kill ECDSA, we'll need to update how 3074 treats signatures

**bridge-bot** 18:32
<SamWilsn> Makes sense

**bridge-bot** 18:33
<yoavw> On L2 there's already the RIP for r1 which is being considered by a few days. But there's a diff between using it during 4337 validation (which means the account opted in to using it), and using it in 3074 which would expose every EOA to r1 (re @SamWilsn: It's already impossible to get 3074 in without pulling in another crypto primitive, I can't imagine how much harder it'll be to get r1 on top of it :P)

**bridge-bot** 18:34
<SamWilsn> I've been teetering on the edge of drafting an EIP for "when executing an empty account, treat it as if they contained a bytecode `ASSUMED_BYTECODE`". I think it's a cleaner solution than 3074 for getting rid of EOAs, but it'd require something like PAYGAS (from 2938)...

**bridge-bot** 18:35
<yoavw> Yes. That would be quite a painful hardfork (fixing EOAs, ecrecover, 3074...)
Part of the 4337 goals (and now 7560 as well) is to solve it ahead of time at the account level.  If the account uses a QC resistant scheme in its validation, the funds are safe even without a hardfork. (re @SamWilsn: So when we kill ECDSA, we'll need to update how 3074 treats signatures)

**bridge-bot** 18:35
<yoavw> Yes, I remember your EM post, and I also think ASSUMED_BYTECODE is the way to go (re @SamWilsn: I've been teetering on the edge of drafting an EIP for "when executing an empty account, treat it as if they contained a bytecode ASSUMED_BYTECODE". I think it's a cleaner solution than 3074 for getting rid of EOAs, but it'd require something like PAYGAS (from 2938)...)

**bridge-bot** 18:36
<SamWilsn> Painful indeed. Yeah, that makes sense. `tx.origin` would still need to upgrade to QC resistant signatures though, right? (re @yoavw: Yes. That would be quite a painful hardfork (fixing EOAs, ecrecover, 3074...)
Part of the 4337 goals (and now 7560 as well) is to solve it ahead of time at the account level.  If the account uses a QC resistant scheme in its validation, the funds are safe even without a hardfork.)

**bridge-bot** 18:38
<SamWilsn> The assumed bytecode is pretty simple (`if (storage[X] == 0x0) { delegatecall(Y); } else { delegatecall(storage[X]); }`) but the delegatecall target... That'd be a bit more difficult. (re @yoavw: Yes, I remember your EM post, and I also think ASSUMED_BYTECODE is the way to go)

**bridge-bot** 18:39
<yoavw> You mean the bundler in the 4337 case?  It could use each EOA just once, and move the funds to a new EOA for the next bundle as part of the current bundle.  Then, QC attacks are not a problem because the EOA is never used again.

And in 7560 there is no bundler.  tx.origin is the account itself (which uses abstracted validation and is QC) (re @SamWilsn: Painful indeed. Yeah, that makes sense. tx.origin would still need to upgrade to QC resistant signatures though, right?)

**bridge-bot** 18:39
<SamWilsn> I'm not familiar with the terminology. I mean the account whose balance is deducted at the start of the on-chain transaction. (re @yoavw: You mean the bundler in the 4337 case?  It could use each EOA just once, and move the funds to a new EOA for the next bundle as part of the current bundle.  Then, QC attacks are not a problem because the EOA is never used again.

And in 7560 there is no bundler.  tx.origin is the account itself (which uses abstracted validation and is QC))

**bridge-bot** 18:42
<yoavw> Yes, so in 4337 that's the bundler.  The node in the AA mempool that picks the UserOp and puts it on chain (as part of a bundle).  The bundler uses an EOA, but can be QC resistant by using each EOA exactly once, so the system remains QC resistant even if Ethereum doesn't HF.

In 7560 there is no such entity, since we added it as a transaction type.  It's closer to how 2930 handled it.  So no ECDSA involved. (re @SamWilsn: I'm not familiar with the terminology. I mean the account whose balance is deducted at the start of the on-chain transaction.)

**bridge-bot** 18:42
<SamWilsn> Neat!

**bridge-bot** 19:08
<gakonst> Opt in via new eip2718 type? (re @Doganalpaslan1: Fully agree on that, R1 should be optional.)

**bridge-bot** 19:09
<gakonst> Is there strong merit behind the backdoor argument? I asked recently about it on twitter and nobody had any evidence. Genuinely curious - don't have any stake in what wins here (re @yoavw: If we tried to enshrine r1 in a way that affects accounts without opting in, some core devs might try to kill us due to the "backdoor argument")

**bridge-bot** 19:11
<yoavw> No.  Opt-in because the precompile only gets called by accounts that actively use it, so the user has chose to trust r1.  Whereas if we enshrined it as a signature accepted by 3074, then every account becomes exposed to r1 and has no way to opt out. (re @gakonst: Opt in via new eip2718 type?)

**bridge-bot** 19:11
<yoavw> IMHO it's a myth.  But see the discussion in Ethereum Magicians for example.  Some core devs feel strongly about this. (re @gakonst: Is there strong merit behind the backdoor argument? I asked recently about it on twitter and nobody had any evidence. Genuinely curious - don't have any stake in what wins here)

**bridge-bot** 19:29
<lightclient> you could have opt-in r1 control of account with 3074 though by sending a one-time k1 auth to delegate control to an r1 pubkey

**bridge-bot** 19:32
<lightclient> but you'd need the precompile regardless

**bridge-bot** 19:33
<yoavw> Right.  And if 3074 is extended to abstract the signature to a contract (rather than an enshrined scheme), which the user opts into by setting a validation contract in a singleton registry, then everything becomes opt-in. It basically adds validation abstraction to 3074. (re @lightclient: you could have opt-in r1 control of account with 3074 though by sending a one-time k1 auth to delegate control to an r1 pubkey)

**bridge-bot** 19:33
<SamWilsn> EVMMAX? 😇 (re @lightclient: but you'd need the precompile regardles)

**bridge-bot** 19:34
<yoavw> Only if it's enshrined.  If you abstract it to a validation contract, it doesn't need to be a precompile.  And besides, r1 will probably have a precompile on many L2s.  That's what @Doganalpaslan1 has been working on. (re @lightclient: but you'd need the precompile regardles)

**bridge-bot** 21:14
<zen_llama> Was this recorded and posted anywhere? I messed up the timezone and didn't end up making it but would like to go back and catch up. NVM Found it (re @CarlBeek: Call starting in 13 mins, link here :

Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

Meeting ID: 826 7357 6599
Passcode: 576777)

**abcoathup** 21:56
YouTube recording of RollCall 1: https://www.youtube.com/watch?v=omgzqe72e0I


### 2024-01-04

**bridge-bot** 21:32
<vb271828> Has there been any progress on the idea of standardizing tree structure for L2s?


### 2024-01-05

**bridge-bot** 07:23
<Highlander1969> @vb271828 presume you are talking about state trees, right? If so, then one would have to first standardize the definitio(s) of state, it's components,and corresponding state representations first before standardizing on tree structures, no? I

 am not aware that such standardized definitions, components and representations exist.

**bridge-bot** 11:50
<vb271828> aren't those definitions part of the EVM?

**bridge-bot** 14:13
<thegaram33> I don't think it's uniform. Scroll for instance adds 2 new fields (CodeSize and PoseidonCodeHash) to the StateAccount data structure. and, of course, different L2s might use different tree structures, hash functions, etc. (re @vb271828: aren't those definitions part of the EVM?)

**bridge-bot** 14:14
<vb271828> right but if it makes sense to add these things then surely they can be standardized so we can have one common structure?

**bridge-bot** 14:14
<vb271828> verkle trees also have a field for code size

**bridge-bot** 14:20
<thegaram33> it might be possible but I feel like standardization is premature at this point. what's the main benefit that you have in mind? standard state proofs and on-chain state proof verifiers?

**bridge-bot** 14:20
<vb271828> light clients
CCIP verifiers for ENS names
ZK proof of state

**bridge-bot** 16:26
<Highlander1969> Then you need proper definition of e.g. core state and state extensions etc. given the different use cases

**bridge-bot** 19:45
<vb271828> I'm thinking EVM-specific here

**bridge-bot** 19:46
<vb271828> if you have extensions then of course that may need custom treatment


### 2024-01-09

**bridge-bot** 18:34
<CarlBeek> Rollcall #2 is happening in ~ 19hours 30 mins:

*Meeting Info*

- Wed Jan 10 2024, 14:00 UTC (https://savvytime.com/converter/utc-to-germany-berlin-united-kingdom-london-ny-new-york-city-ca-san-francisco-china-shanghai-japan-tokyo-australia-sydney/jan-10-2024/2pm)
- Agenda here: https://github.com/ethereum/pm/issues/925
- Zoom link shared here shortly before the call
- Recording will be available on YouTube after the fact

Feel free to add comments to the agenda issue if there are other things you'd like to discuss

**abcoathup** 23:13
Brief summary of Rollcall #2 would be appreciated after the call.


### 2024-01-10

**bridge-bot** 02:41
<CarlBeek> Happy to do so, but it will probably take me a day or two, I’m slammed at the moment

**abcoathup** 03:07
Thanks.

**carlbeek** 13:41
Reminder, RollCall #2 in 20 mins!

Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

Meeting ID: 826 7357 6599
Passcode: 576777

**bridge-bot** 14:02
<CarlBeek> Call now

**bridge-bot** 15:06
<maintainereth> EOF Implementers Call now

**spacemonkeyforta** 15:46
Hi <@550420431744794624>! My team at Forta Network, along with OpenZeppelin, have developed a new precompile we are considering submitting as an RIP. Is there a separate RIP submission and review process independent from the EIP process documented at https://eips.ethereum.org/EIPS/eip-1?

**abcoathup** 20:35
"The RIPs repository is in the startup phase, and so is undergoing many changes. This document is very much a work in progress. Both the process and how RIPs will be written and governed is still being worked on. Feedback encouraged on Ethereum Magicians."  
From RIP7559:
https://github.com/ethereum/RIPs/blob/e0ce6e9614d5bf152df9f34aee361b2456b3c752/RIPS/rip-7559.md

**spacemonkeyforta** 22:05
Thanks for sharing <@365300888354422794>. Since RIPs are optional, is this RIP process then intended to largely be a *shared* forum and public comment period for new features being considered by one or more rollups? I'm assuming any proposed feature would need to go through the governance process for each rollup after it goes through the RIP process.


### 2024-01-11

**abcoathup** 00:59
It's a standards forum for rollups.  Any proposed RIP should be useful for **two** or more rollups.  Though Carl is the best person to ask.  I'm just driving by.

**bridge-bot** 01:10
<CarlBeek> Hey hey, very cool stuff @spacemonkeyforta, your RIP is welcome pretty much exactly as <@365300888354422794> says

**abcoathup** 01:15
I assume the best approach is to create a PR in the RIPs repo, discuss with rollup teams to see who would consider implementing and present on RollCall

**bridge-bot** 03:50
<SamWilsn> I'm not suggesting it needs to be the same here, but:

The litmus test we use for EIPs is whether two different _hypothetical_ implementations could exist and would need to coordinate on a particular topic.

In other words, we don't require that authors prove that there are two implementers ready to go. Authors just need to convince us that it's reasonable two groups _might_ implement a proposal.

**abcoathup** 06:18
Can you upload the video for RollCall #2?

**bridge-bot** 15:49
<CarlBeek> Video of yesterday's Rollcall is up along with a brief summary thread:

https://twitter.com/CarlBeek/status/1745472645846482991

https://youtu.be/0OzjiHf2dF0

**bridge-bot** 15:51
<CarlBeek> Yes, this is a good point. It is not that we need a guarantee that we'll have multiple deployments of a standard for it to be a RIP, just that it would make sense for there to be a single standard and it is feasible that multiple L2s would deploy something. (re @SamWilsn: I'm not suggesting it needs to be the same here, but:

The litmus test we use for EIPs is whether two different hypothetical implementations could exist and would need to coordinate on a particular topic.

In other words, we don't require that authors prove that there are two implementers ready to go. Authors just need to convince us that it's reasonable two groups might implement a proposal.)

**bridge-bot** 15:56
<yoavw> The same applies to RIP, if for a different reason.  All RIPs are optional by definition, and in many cases one L2 will prioritize a feature and write an RIP for it while other L2s have different priorities and would implement the same one at a later time.  Therefore we don't require it to have two implementations, just to be relevant for more than one L2. (re @SamWilsn: I'm not suggesting it needs to be the same here, but:

The litmus test we use for EIPs is whether two different hypothetical implementations could exist and would need to coordinate on a particular topic.

In other words, we don't require that authors prove that there are two implementers ready to go. Authors just need to convince us that it's reasonable two groups might implement a proposal.)

**bridge-bot** 15:56
<SamWilsn> Perfect. Glad we're on the same page :3

**bridge-bot** 16:39
<iamchaals> As well as there being a clear theoretical case that two rollups would use something, I think it's good to have a *guideline* that we want more than one implementor who proposes something to say "yeah, we would be happy to implement it like that". Because we don't want 7 RIPs that propose 7 solutions to the same problem, each implementable in principle by all 7 proposers but in practice no two actually doing it in "the same way" (for values of "same" that don't mean sharing code, but do mean interoperable. Which has some implications for how to write the spec, too).

**bridge-bot** 16:40
<iamchaals> ("Guideline" != formal requirement that MUST be met in all cases)

**bridge-bot** 16:46
<jdetychey> @EdFelten 👀

**bridge-bot** 16:46
<jdetychey> welcome ser

**spacemonkeyforta** 16:49
Thanks <@550420431744794624> <@365300888354422794>! Makes sense. I'm also aware that Arbitrum for example has their own AIP process. If we wanted Arbitrum to integrate our precompile for example, would we go through the RIP process, the AIP process, or both?

**hkalodner** 16:51
For adoption on Arbitrum One you could either go directly to the AIP process or the RIP process first and then the AIP process second. This hasn't really been tested yet, but my guess would be that it'll be much easier to get changes through the AIP process if they've been adopted by the RIP process first

**spacemonkeyforta** 17:07
Thanks for the feedback. What I'm thinking through is the risk of going through the RIP process and not getting enough support vs. going straight to the AIP process.

**bridge-bot** 17:21
<yoavw> IMHO you have nothing to lose by making it an RIP. You'll have to make it an AIP in any case on Arbitrum, but making it an RIP an inviting other L2s to provide feedback before finalizing on Arbitrum will make future adoption on other chains easier, whereas if you only make it an AIP, you may have to make incompatible changes on other chains later. (re @ethrnd_rollcall_bot: <spacemonkeyforta> [reply]: Thanks for the feedback. What I'm thinking through is the risk of going through the RIP process and not getting enough support vs. going straight to the AIP process.)


### 2024-01-17

**bridge-bot** 09:42
<adietrichs> Hi all! Following up on the working group calls announced on last week's RollCall (sorry for not doing so sooner!): It took a while to sort out the details, so we decided to postpone the first topic ("Precompile RIP explorations") to the end of the call series. With that, the confirmed schedule will be:

Jan 17 (today): No call
Jan 24: EIP-4844 readiness check
Jan 31: Fee Markets for L2 EVMs
Feb 07: Precompile RIP explorations
Feb 14: RollCall #3

Always same time slots as the usual RollCall. I will post an agenda and zoom links before each call. Sorry again for the late announcement of today's postponement, and see you next week for the EIP-4844 readiness check!


### 2024-01-18

**ryanleeschneider** 20:21
In the Zoom chat on https://www.youtube.com/live/FhMBatolkOM?si=I1_EUZCabCKVK_Hf&t=1037 <@486477492434239488> mentioned:

>  Would be useful for L2s to have a guide / template "here is how to integrate blob data verification*
> Or a "blob integration guide" of sorts

Are there any documents like that available?  I'm asking since I'm still a bit unclear on what the "typical" blob workflow will look like so would be very interested in reading anything along those lines.

**bridge-bot** 20:36
<gakonst> Yup havent seen anyhting (re @ethrnd_rollcall_bot: <ryanleeschneider> In the Zoom chat on https://www.youtube.com/live/FhMBatolkOM?si=I1_EUZCabCKVK_Hf&t=1037 <@486477492434239488> mentioned:

>  Would be useful for L2s to have a guide / template "here is how to integrate blob data verification*
> Or a "blob integration guide" of sorts

Are there any documents like that available?  I'm asking since I'm still a bit unclear on what the "typical" blob workflow will look like so would be very interested in reading anything along those lines.)

**bridge-bot** 20:38
<mratsim> iirc there was one that was done 2 years ago or so. By dankrad or Protolambda maybe, I don't remember. (re @ethrnd_rollcall_bot: <ryanleeschneider> In the Zoom chat on https://www.youtube.com/live/FhMBatolkOM?si=I1_EUZCabCKVK_Hf&t=1037 <@486477492434239488> mentioned:

>  Would be useful for L2s to have a guide / template "here is how to integrate blob data verification*
> Or a "blob integration guide" of sorts

Are there any documents like that available?  I'm asking since I'm still a bit unclear on what the "typical" blob workflow will look like so would be very interested in reading anything along those lines.)

**bridge-bot** 21:30
<rudolf6> Maybe this from eip4844.com

https://hackmd.io/@protolambda/eip-4844-implementer-notes (re @mratsim: iirc there was one that was done 2 years ago or so. By dankrad or Protolambda maybe, I don't remember.)


### 2024-01-19

**bridge-bot** 00:54
<mratsim> This one: https://hackmd.io/@protolambda/blobs_l2_tx_usage (re @rudolf6: Maybe this from eip4844.com

https://hackmd.io/@protolambda/eip-4844-implementer-notes)

**bridge-bot** 00:55
<mratsim> <@388751025789468672> <@486477492434239488> ^

**bridge-bot** 00:57
<gakonst> <@203220829473996800> these up to date?

**bridge-bot** 05:25
<protolambda> the opcode was renamed from DATAHASH to BLOBHASH, and the blob-tx details changed a bit w.r.t. blob-fee param names, and the blob-count per block changed to 3 iirc, but the general diagrams all still apply. (re @gakonst: <@203220829473996800> these up to date?)

**bridge-bot** 05:27
<protolambda> . (re @mratsim: This one: https://hackmd.io/@protolambda/blobs_l2_tx_usage)

**bridge-bot** 05:28
<protolambda> (edit: meant to tag the implementer-notes hackmd) This one is more outdated. Back then there weren't as productionized KZG libs. If you work with KZG as L2 user now I recommend using https://github.com/ethereum/c-kzg-4844 or https://github.com/crate-crypto/go-kzg-4844  instead of my old KZG experimental code (re @rudolf6: Maybe this from eip4844.com

https://hackmd.io/@protolambda/eip-4844-implementer-notes)

**bridge-bot** 07:24
<mratsim> I also provide my own with C, Nim, Go and Rust API since a month ago.

Waiting on differential fuzzing (https://github.com/mratsim/constantine/pull/318 )

And independent benches are likely updated with it soon: https://github.com/sifraitech/rust-kzg/pull/254 (re @protolambda: (edit: meant to tag the implementer-notes hackmd) This one is more outdated. Back then there weren't as productionized KZG libs. If you work with KZG as L2 user now I recommend using https://github.com/ethereum/c-kzg-4844 or https://github.com/crate-crypto/go-kzg-4844  instead of my old KZG experimental code)

**bridge-bot** 17:00
<adietrichs> Announcement post for next week's 4844 testing breakout call: https://ethereum-magicians.org/t/rollcall-breakout-1-eip-4844-readiness-check/18226
Zoom link will be shared here closer to the call.

I left the agenda pretty open for now, let me know (ideally with a comment in that thread) if there are specific topics you would like to discuss on that call!

**bridge-bot** 17:01
<adietrichs> e.g. in case people want to talk about this on the call (re @ethrnd_rollcall_bot: <ryanleeschneider> In the Zoom chat on https://www.youtube.com/live/FhMBatolkOM?si=I1_EUZCabCKVK_Hf&t=1037 <@486477492434239488> mentioned:

>  Would be useful for L2s to have a guide / template "here is how to integrate blob data verification*
> Or a "blob integration guide" of sorts

Are there any documents like that available?  I'm asking since I'm still a bit unclear on what the "typical" blob workflow will look like so would be very interested in reading anything along those lines.)

**bridge-bot** 17:14
<adietrichs>  (re @adietrichs: Announcement post for next week's 4844 testing breakout call: https://ethereum-magicians.org/t/rollcall-breakout-1-eip-4844-readiness-check/18226
Zoom link will be shared here closer to the call.

I left the agenda pretty open for now, let me know (ideally with a comment in that thread) if there are specific topics you would like to discuss on that call!)

**ryanleeschneider** 20:42
Yes! This is what I was looking for thanks!


### 2024-01-23

**bridge-bot** 20:01
<adietrichs> Reminder: EIP-4844 Readiness Check breakout call in ~18 hours!
Agenda: https://ethereum-magicians.org/t/rollcall-breakout-1-eip-4844-readiness-check/18226
Zoom: https://ethereumfoundation.zoom.us/j/83134379888?pwd=kSUBgrIwYYfiNQfoYH2sOAxCptPPTZ.1

We will have two people from EF Devops deeply involved in the Dencun testing process join the call as well. The aim is to have this be a useful checkin for L2 teams that are planning to become blob consumers in the next few months - so I hope to see many of you tomorrow!

And if you have any specific topics that you'd like to discuss tomorrow, leave a comment in the agenda thread over on Ethereum Magicians.


### 2024-01-24

**bridge-bot** 08:18
<toghrulmaharram> Seems like I don't have permission to add people to this group. Could somebody with a permission add @eliastzr from Kakarot to the group? He asked if he could join

**bridge-bot** 13:56
<adietrichs> gm, call in 5min! (re @adietrichs: Reminder: EIP-4844 Readiness Check breakout call in ~18 hours!
Agenda: https://ethereum-magicians.org/t/rollcall-breakout-1-eip-4844-readiness-check/18226
Zoom: https://ethereumfoundation.zoom.us/j/83134379888?pwd=kSUBgrIwYYfiNQfoYH2sOAxCptPPTZ.1

We will have two people from EF Devops deeply involved in the Dencun testing process join the call as well. The aim is to have this be a useful checkin for L2 teams that are planning to become blob consumers in the next few months - so I hope to see many of you tomorrow!

And if you have any specific topics that you'd like to discuss tomorrow, leave a comment in the agenda thread over on Ethereum Magicians.)


### 2024-01-25

**abcoathup** 00:17
I couldn't find the recording on YouTube.  Can we get this uploaded? Are there any notes?

**carlbeek** 00:42
Absolutely, you can find the recoding here: https://www.youtube.com/watch?v=V8d0fQoMeP4


### 2024-01-29

**bridge-bot** 18:17
<adietrichs> As discussed, the breakout call this week will be on L2 fee markets! this one will be a bit more experimental, as this is more of a research topic - we will have to see to what extent a breakout call is a good format for making progress on this.

You can find the announcement & agenda here: https://ethereum-magicians.org/t/rollcall-breakout-2-fee-markets/18381

As usual, zoom link will be shared here shortly before the call. Looking forward to seeing (some of) you on the call!

**bridge-bot** 18:32
<adietrichs> also, given that this is more of a specialized topic, there might be less of an overlap of usual rollcall attendees and people within your teams thinking about fee markets. so in case you have such people that might not be in this group, it would be great if you could forward the invite 🙂


### 2024-01-30

**bridge-bot** 11:18
<vb271828> call is in 27 hours, correct?

**bridge-bot** 13:48
<prestonvanloon> Rollcall? The calendar says next one is Feb 7 (re @vb271828: call is in 27 hours, correct?)

**bridge-bot** 13:49
<prestonvanloon> Oh sorry the breakout call

**bridge-bot** 14:05
<adietrichs> Yes, fee market breakout call 27 hours from your message, 24 hours from now. (re @vb271828: call is in 27 hours, correct?)

**spacemonkeyforta** 15:41
Hi <@727296082484265073> <@550420431744794624> - we're gearing up to submit our Precompile RIP. It was previously suggested in this channel to do the following:

Create a PR in the RIPs repo
Discuss with rollup teams to see who would consider implementing (directly or via Eth Magicians?)
Present on RollCall

Is this still the process/order you would recommend? Should we post in Ethereum Magicians first?

**ulerdogan** 15:57
Posting on Magicians is great to present the idea and keep the discussion/feedback history. I'd post there first. Also, before improving the proposal and idea, I'd not discuss for implementations with rollups. The proposal can change with lots of feedback.

**ulerdogan** 15:59
You can just ask for the ideas of the rollup teams by presenting in a RollCall in the Draft period. Then, the discussion can turn into a more mature implementation discussion with a more finalized proposal in another RollCall.

**spacemonkeyforta** 18:55
Thanks <@691283857206542386>. Just so I've got it straight, you're saying...

1. Post in Ethereum Magicians
2. In parallel, present draft in RollCall and solicit ideas/feedback from L2s
3. Submit formal RIP proposal 
4. Second RollCall

**ulerdogan** 19:01
Yes. The first RollCall presence is just to get feedback in a few mins. If you can reach enough L2 teams without presenting the proposal in the RollCall, you can skip this step. Also, there is no strict submission step (for 3rd). It can be a moment that you are confident with the previous feedback and improvements.

**spacemonkeyforta** 19:06
<@691283857206542386> When should we submit the proposal in this format? https://github.com/ethereum/RIPs/blob/e0ce6e9614d5bf152df9f34aee361b2456b3c752/RIPS/rip-7559.md

**ulerdogan** 19:07
I think good to submit any time. It will be open to change until being 'Final'

**spacemonkeyforta** 19:08
Understood. But not on the Ethereum Magicians forum, correct? For that, we just need to share the rough idea for feedback

**spacemonkeyforta** 19:09
Sorry for the pedestrian questions. This is our first time submitting an EIP/RIP so just unfamiliar with the process

**ulerdogan** 19:22
You can share the post before or with the PR. Early post may helps you to get some feedback before opening the PR, but getting feedback with an opened PR is easier.

**spacemonkeyforta** 19:22
<@691283857206542386> Got it, thank you very much


### 2024-01-31

**bridge-bot** 08:01
<adietrichs> reminder: fee markets breakout call in 6 hours!
I just updated the agenda in the linked thread.
I will share the zoom link here shortly before the call. (re @adietrichs: As discussed, the breakout call this week will be on L2 fee markets! this one will be a bit more experimental, as this is more of a research topic - we will have to see to what extent a breakout call is a good format for making progress on this.

You can find the announcement & agenda here: https://ethereum-magicians.org/t/rollcall-breakout-2-fee-markets/18381

As usual, zoom link will be shared here shortly before the call. Looking forward to seeing (some of) you on the call!)

**bridge-bot** 13:58
<adietrichs> call now: https://ethereumfoundation.zoom.us/j/82622521137?pwd=njRMJe2CgoyzDIIbaK5ps2sb3UHqPN.1

**bridge-bot** 14:28
<Highlander1969> EEA - OASIS Community Projects L2 Transaction Fee Specification draft https://github.com/eea-oasis/L2/blob/main/workitems%2Fl2-transaction-fees%2Fl2-transaction-fees-v1.0-psd01.md

**bridge-bot** 14:30
<Highlander1969> While not defining transaction interfaces it does define fee components requirements for display, developers etc.

**bridge-bot** 14:31
<Highlander1969> It can be the foundation for a more technical standard on pricing

**victoria.t** 16:17
will a recording be posted? 👀

**bridge-bot** 16:49
<adietrichs> yes! I just have to figure out how 🙂 (re @ethrnd_rollcall_bot: <victoria.t> [reply]: will a recording be posted? 👀)

**bridge-bot** 16:49
<CarlBeek> i'm on it

**bridge-bot** 16:56
<CarlBeek> youtube processing being slow, it will take about 2 hours

**bridge-bot** 17:12
<CarlBeek> ok, it's up: https://youtu.be/URa8Jn-0aU4

**bridge-bot** 17:41
<timbeiko> is there a TL;DR 😬? (re @CarlBeek: ok, it's up: https://youtu.be/URa8Jn-0aU4)

**bridge-bot** 17:47
<adietrichs> basically, we talked about 3 main topics:
- repricing EVM operations (say keccak for zk)
- L1 passthrough fees, how to pay for settlement and DA cost
- potential proper multidim pricing (passthrough is basically a simple 2d version of that)

takeaway was that the topic where we might be close to having something to standardize is the L1 settlement cost. we talked a bit about what to standardize there, and the main feedback was that standardizing both a 2d tx type and a fee estimation API would be the best candidates.
So we introduce the concept of "settlement gas" (name tbd), and each L2 can have their own logic for how much settlement gas a tx consumes, and how to set the price for that gas during inclusion, but there would be a standardized way for users to specify limit and max price, and for estimating cost of a tx.
So ideally we can turn this into one or two concrete RIPs and move forward with that.

**bridge-bot** 17:48
<timbeiko> thank you 😁!

**spacemonkeyforta** 18:10
<@691283857206542386> How do we get an RIP number assigned to our proposal? It looks like posts on Eth Magicians with an EIP/ERC/RIP # have much more engagement than those without.

**ulerdogan** 18:13
After opening a PR, EIP Editors assign a number. You can change the topic name in Magicians when you have a number.


### 2024-02-01

**abcoathup** 01:49
I check the RIP repo most week days and will assign a RIP number.

**abcoathup** 01:53
<@415548822983278593> It would be good to publish a summary of each call somewhere publicly accessible.  e.g. with the agenda on Eth Magicians/PM repo, or Twitter/Farcaster.


### 2024-02-05

**bridge-bot** 15:59
<adietrichs> agreed! Will post a summary of this week's breakout session (announcement coming in a bit) as an experiment and see how that goes. (re @ethrnd_rollcall_bot: <abcoathup> [reply]: <@415548822983278593> It would be good to publish a summary of each call somewhere publicly accessible.  e.g. with the agenda on Eth Magicians/PM repo, or Twitter/Farcaster.)

**bridge-bot** 16:00
<yezhang1998> We are doing that for every rollcall :)

https://twitter.com/Scroll_ZKP/status/1753015855078903931

**bridge-bot** 16:01
<yezhang1998> https://twitter.com/Scroll_ZKP/status/1747347925150400685

**bridge-bot** 16:02
<adietrichs> ah, that's amazing! I saw that the other day, just wasn't sure whether you wanted to make that a regular thing 🙂
I think you are doing a better job than I would, so maybe there is no need for me to do my own summaries then

**bridge-bot** 16:02
<yezhang1998> Yes, we want to make that regular, credit to @thegaram33 (re @adietrichs: ah, that's amazing! I saw that the other day, just wasn't sure whether you wanted to make that a regular thing 🙂
I think you are doing a better job than I would, so maybe there is no need for me to do my own summaries then)

**bridge-bot** 16:03
<yezhang1998> Can decide on that format or make that more open & collaborative going forward for everyone to contribute

**bridge-bot** 16:05
<adietrichs> amazing! well let me know if there is anything I can help with! and feel free to dm me after calls if you e.g. missed a portion of the call, or for clarifications or whatever comes up

**spacemonkeyforta** 17:17
<@365300888354422794> I saw the agenda for the next few weeks of calls. Two questions:

1. What's the agenda for the Precompile RIP call? We are posting a Precompile RIP proposal on Magicians tmrw and would like to join if relevant to us. 
2. How do we get added to agenda for Rollcall #3?

**bridge-bot** 19:04
<Highlander1969> @adietrichs sent you a DM about RIP editors


### 2024-02-06

**abcoathup** 03:32
Ideally notes would come out a day or two (maximum) after the call.

**abcoathup** 03:34
<@833892305525407754> I'm a friendly passerby gathering news for my day job, and assigning EIP/RIP/ERC numbers in my spare time.  
<@415548822983278593> is the person to contact.

**bridge-bot** 05:07
<adietrichs> for rollcall #3, once you have the magicians post, leave a comment with the link here: https://github.com/ethereum/pm/issues/944 (re @ethrnd_rollcall_bot: <spacemonkeyforta> [reply]: <@365300888354422794> I saw the agenda for the next few weeks of calls. Two questions:

1. What's the agenda for the Precompile RIP call? We are posting a Precompile RIP proposal on Magicians tmrw and would like to join if relevant to us. 
2. How do we get added to agenda for Rollcall #3?)

**bridge-bot** 05:07
<adietrichs> for the precompile breakout call this week, I am putting together the announcement post right now, will link here within the next hour, should have all the details you need to see if it's a good fit for you to join!

**bridge-bot** 06:44
<adietrichs> Okay - this week's breakout session on Wednesday will be on precompiles in the RIP context. The idea is to also talk about related general RIP process questions, like how to best keep track of implementation status of finalized RIPs by individual teams.

As always, you can find the full agenda (and suggest additions) in the announcement post: https://ethereum-magicians.org/t/rollcall-breakout-3-precompiles-and-the-rip-process/18508?u=adietrichs

I will share the link shortly before the call again. See you all on the call!

**spacemonkeyforta** 15:57
RollCall #3 is **February** 14 correct?

**bridge-bot** 16:01
<adietrichs> that's correct! Always the second Wednesday of the month.

**bridge-bot** 16:02
<adietrichs> ah I see why you highlighted the February, it's indeed a typo in the corresponding github issue. yes, Feb 14.

**carlbeek** 16:04
thanks <@833892305525407754>, fixed


### 2024-02-07

**bridge-bot** 13:35
<CarlBeek> Reminder: Rollcall breakout in 25 minutes (re @adietrichs: Okay - this week's breakout session on Wednesday will be on precompiles in the RIP context. The idea is to also talk about related general RIP process questions, like how to best keep track of implementation status of finalized RIPs by individual teams.

As always, you can find the full agenda (and suggest additions) in the announcement post: https://ethereum-magicians.org/t/rollcall-breakout-3-precompiles-and-the-rip-process/18508?u=adietrichs

I will share the link shortly before the call again. See you all on the call!)

**bridge-bot** 13:46
<adietrichs> zoom link: https://ethereumfoundation.zoom.us/j/83147332372?pwd=PxKtAHIBCahtCN1kWKHoviHvpTvK4Z.1

See you in 15min! (re @CarlBeek: Reminder: Rollcall breakout in 25 minutes)

**bridge-bot** 15:07
<CarlBeek> Carl Beekhuizen is inviting you to a scheduled Zoom meeting.

Topic: Carl Beekhuizen's Personal Meeting Room

Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/4736346155

Meeting ID: 473 634 6155

---

One tap mobile
+31207940854,,4736346155# Netherlands
+31207946519,,4736346155# Netherlands

---

Dial by your location
• +31 20 794 0854 Netherlands
• +31 20 794 6519 Netherlands
• +31 20 794 6520 Netherlands
• +31 20 794 7345 Netherlands
• +31 707 006 526 Netherlands
• +31 20 241 0288 Netherlands
• +1 719 359 4580 US
• +1 253 215 8782 US (Tacoma)
• +1 346 248 7799 US (Houston)
• +1 408 638 0968 US (San Jose)
• +1 669 444 9171 US
• +1 669 900 6833 US (San Jose)
• +1 253 205 0468 US
• +1 646 931 3860 US
• +1 689 278 1000 US
• +1 301 715 8592 US (Washington DC)
• +1 305 224 1968 US
• +1 309 205 3325 US
• +1 312 626 6799 US (Chicago)
• +1 360 209 5623 US
• +1 386 347 5053 US
• +1 507 473 4847 US
• +1 564 217 2000 US
• +1 646 876 9923 US (New York)

Meeting ID: 473 634 6155

Find your local number: https://ethereumfoundation.zoom.us/u/kcWwQg2ieg

**bridge-bot** 18:50
<CarlBeek> Rollcall Precompile Breakout recording is up: https://youtu.be/tg01COfxi_M


### 2024-02-08

**abcoathup** 03:11
Has anyone got a summary/notes of the Rollcall Precompile breakout?

**bridge-bot** 08:58
<thegaram33> here's a quick summary:

- RIP-7212: adopted by Polygon (live on testnet), zkSync (ready, rollout ETA April), Optimism, Kakarot
- Rollup registry wip: https://github.com/ethereum/RIPs/tree/rips_registry/registry. Chains that support an RIP on mainnet can be added here. Which chains -> inclusion by default, we don't want to define what a rollup is.
- What if a rollup is not fully compliant with a RIP, e.g. changes gas schedule? Generally it would count as not implementing the RIP. Multi-dimensional fees might address this.
- How to check if an RIP is implemented correctly? We could set up something similar to execution-spec-tests and reuse some of the testing setup from L1.
- Devex issues around partial support for precompiles, devs need to ensure support on each L2 they deploy on. We could use progressive precompiles but that proposal is not compatible with the RIP address range. Suggestion by @yoavw: new precompile that would allow checking RIP support on-chain in a standard way (re @ethrnd_rollcall_bot: <abcoathup> Has anyone got a summary/notes of the Rollcall Precompile breakout?)

**abcoathup** 10:25
Thanks have added to Eth Magicians: https://ethereum-magicians.org/t/rollcall-breakout-3-precompiles-and-the-rip-process/18508/3

**sm_stack** 11:53
Does anyone get the link for the rollcall telegram?

**bridge-bot** 13:58
<oneski22> when a chain adds themselves as supporting a RIP, is there a field to indicate what block number it went live at? or no need to include (re @thegaram33: here's a quick summary:

- RIP-7212: adopted by Polygon (live on testnet), zkSync (ready, rollout ETA April), Optimism, Kakarot
- Rollup registry wip: https://github.com/ethereum/RIPs/tree/rips_registry/registry. Chains that support an RIP on mainnet can be added here. Which chains -> inclusion by default, we don't want to define what a rollup is.
- What if a rollup is not fully compliant with a RIP, e.g. changes gas schedule? Generally it would count as not implementing the RIP. Multi-dimensional fees might address this.
- How to check if an RIP is implemented correctly? We could set up something similar to execution-spec-tests and reuse some of the testing setup from L1.
- Devex issues around partial support for precompiles, devs need to ensure support on each L2 they deploy on. We could use progressive precompiles but that proposal is not compatible with the RIP address range. Suggestion by @yoavw: new precompile that would allow checking RIP support on-chain in a standard way)

**bridge-bot** 14:21
<CarlBeek> EIP-4844 L1 mainnet fork was just scheduled on ACD. Fork date is 13/03

**bridge-bot** 14:24
<CarlBeek> I'm not convinced there is much use for having that information in there, I'm imagining it just being something that shows the current state and if people want more details they can dig into a chain's local docs/repo. Open to pushback tho (re @oneski22: when a chain adds themselves as supporting a RIP, is there a field to indicate what block number it went live at? or no need to include)

**bridge-bot** 18:40
<shemnon> Perhaps this is better served by non-normative aggregation sites like https://www.rollup.codes/ . Much like https://chainlist.org/, which could also add the compliance claims.


### 2024-02-09

**spacemonkeyforta** 22:00
<@550420431744794624> is there a format for presenting our RIP on next Wednesday's RollCall #3? What do people usually do?

**carlbeek** 22:06
This is 7614 - expose callstack, right? Just added that to the schedule on https://github.com/ethereum/pm/issues/944

happy to allocate some time for an overview :) (dm's are open if you want to discuss details)


### 2024-02-12

**spacemonkeyforta** 16:12
Thanks - DM sent


### 2024-02-13

**bridge-bot** 16:54
<Andrew_Beal> Hi RollCall Community - Just a reminder that OpenZeppelin/Forta will be presenting RIP-7614 on tomorrow's RollCall #3. This proposal is seeking to add a new precompile that exposes the full call stack to called contracts.

The authors are very interested in feedback from rollups, so I hope everyone has an opportunity to review 7614 and think about feedback/questions prior to the call. Post RollCall, we are also interested in setting up one-on-one discussions with rollup teams to dive deeper into specific concerns and willingness to adopt. 

https://ethereum-magicians.org/t/rip-7614-expose-call-stack-to-contracts/18535

**treyzania** 20:46
^ this seems like it would weaken optimization techniques by exposing more implementation details

**carlbeek** 22:19
on tomorrow's rollcall, I want to sync up on the status of L2 4844 testing. so, if you have been working on this, it'd be great to get at least someone from your team on the call

**bridge-bot** 23:08
<mratsim> I'm not even sure how to start proving this in a zkEVM. (re @Andrew_Beal: Hi RollCall Community - Just a reminder that OpenZeppelin/Forta will be presenting RIP-7614 on tomorrow's RollCall #3. This proposal is seeking to add a new precompile that exposes the full call stack to called contracts.

The authors are very interested in feedback from rollups, so I hope everyone has an opportunity to review 7614 and think about feedback/questions prior to the call. Post RollCall, we are also interested in setting up one-on-one discussions with rollup teams to dive deeper into specific concerns and willingness to adopt. 

https://ethereum-magicians.org/t/rip-7614-expose-call-stack-to-contracts/18535)

**bridge-bot** 23:41
<stanbreadless> It would be interesting to also see more concrete examples on which of the recent attacks it could have prevented. 

And example from the EIP:

> Moreover, blackhats deploy attack contracts before launching the attack and that gives a time frame to scan and detect the malicious contract. If the attack transaction does a DELEGATECALL from a proxy to the attack contract, to call the victim contract, then the msg.sender observed by the victim contract is the proxy contract (and not the actual malicious attack contract). The call stack breaks this evasion by exposing the DELEGATECALLed addresses in the call stack.

For instance, this defense can be circuimvented by having a single tx where there is firstly a contract deployed and then called. This could be done through private mempool not giving enough time for anyone to react. Even if it is done on an L2 (which at this moment dont usually have private mempool), the first-come-first-serve which employed by most of the rollups today would still let this transaction into mempool faster than any off-chain service for malicious contract detection could blacklist the sender (re @Andrew_Beal: Hi RollCall Community - Just a reminder that OpenZeppelin/Forta will be presenting RIP-7614 on tomorrow's RollCall #3. This proposal is seeking to add a new precompile that exposes the full call stack to called contracts.

The authors are very interested in feedback from rollups, so I hope everyone has an opportunity to review 7614 and think about feedback/questions prior to the call. Post RollCall, we are also interested in setting up one-on-one discussions with rollup teams to dive deeper into specific concerns and willingness to adopt. 

https://ethereum-magicians.org/t/rip-7614-expose-call-stack-to-contracts/18535)


### 2024-02-14

**bridge-bot** 01:13
<Andrew_Beal> Would like to discuss this. It's been a common piece of feedback from L2s (re @mratsim: I'm not even sure how to start proving this in a zkEVM.)

**bridge-bot** 01:25
<Andrew_Beal> Great question. One point of clarification - RIP 7614 would simply provide DeFi protocols, for example, with more visibility about incoming transactions.  It won't prevent an exploit by itself - it needs to be coupled with a prevention mechanism, of which transaction screening is just one option. 

A majority of exploits can be detected early today, either by identifying the malicious smart contract or by monitoring the mempool. The challenge is prevention after the detection.

Yes, an atomic exploit via a private mempool might be difficult to detect in advance, but the majority of attacks don't have that pattern. But we are anticipating more of this behavior as attackers grow more sophisticated, and in response are working on a complimentary mechanism that would check contract age. If a contract is deployed in the same transaction, a dapp could decide to block that tx. (re @stanbreadless: It would be interesting to also see more concrete examples on which of the recent attacks it could have prevented. 

And example from the EIP:

> Moreover, blackhats deploy attack contracts before launching the attack and that gives a time frame to scan and detect the malicious contract. If the attack transaction does a DELEGATECALL from a proxy to the attack contract, to call the victim contract, then the msg.sender observed by the victim contract is the proxy contract (and not the actual malicious attack contract). The call stack breaks this evasion by exposing the DELEGATECALLed addresses in the call stack.

For instance, this defense can be circuimvented by having a single tx where there is firstly a contract deployed and then called. This could be done through private mempool not giving enough time for anyone to react. Even if it is done on an L2 (which at this moment dont usually have private mempool), the first-come-first-serve which employed by most of the rollups today would still let this transaction int <clipped message>

**bridge-bot** 13:00
<CarlBeek> Reminder: RollCall #3 in 1 hour:

- Agenda - https://github.com/ethereum/pm/issues/944
- Zoom link to follow in this chat
- Recording will be on YouTube

**bridge-bot** 13:45
<CarlBeek> Rollcall starting in 15 mins: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:24
<Highlander1969> What happens if the attack is executed in the constructor of the attacking contract deployed by the proxy? Token approvals for the attack can be given to the attacking contract using create2 to predetermine the contract address. (re @Andrew_Beal: Great question. One point of clarification - RIP 7614 would simply provide DeFi protocols, for example, with more visibility about incoming transactions.  It won't prevent an exploit by itself - it needs to be coupled with a prevention mechanism, of which transaction screening is just one option. 

A majority of exploits can be detected early today, either by identifying the malicious smart contract or by monitoring the mempool. The challenge is prevention after the detection.

Yes, an atomic exploit via a private mempool might be difficult to detect in advance, but the majority of attacks don't have that pattern. But we are anticipating more of this behavior as attackers grow more sophisticated, and in response are working on a complimentary mechanism that would check contract age. If a contract is deployed in the same transaction, a dapp could decide to block that tx.)

**bridge-bot** 18:01
<CarlBeek> RollCall recording from earlier is up: https://youtu.be/rwDpX08PiXQ

**bridge-bot** 18:12
<canercdm> If I understand correctly, then the attacker contract would either be called or delegatecalled, then that contract would call the victim contract so the attack logic contract would appear in the call stack. The victim contract can elect to refuse the transaction by checking either the contract age (somehow) or checking a whitelist. Since the logic contract wouldn't be known to the offchain actors yet, the risk/reputation data wouldn't exist and the transaction would be reverted. (re @Highlander1969: What happens if the attack is executed in the constructor of the attacking contract deployed by the proxy? Token approvals for the attack can be given to the attacking contract using create2 to predetermine the contract address.)


### 2024-02-15

**abcoathup** 00:14
Does anyone have public summary/notes for RollCall #3?

**bridge-bot** 09:12
<thegaram33> - EIP-4844 readiness. zkSync reported they’ll roll out the feature on Sepolia this week and they’re soon ready for mainnet. Taiko has also started integration. Arbitrum has submitted the upgrade DAO proposal this week.
- With 4844 comes the blob transaction mempool (aka blobpool), which is completely separate from the mempool for non-blob transactions. In geth’s implementation, if you already have a pending transaction in the txpool, you cannot submit a transaction into the blobpool ("address already reserved"). <@266231791369715713> reported that this causes challenges since they use the same sender account to submit batches (blob transaction) and validity proofs (normal transaction).
- <@459963806450450432> mentioned that they have ongoing discussions with RPC providers about beacon chain RPC availability and support for archive blob, used for node syncing.
- Reminder from @CarlBeek to use the correct version of the KZG trusted setup parameters (see link in the agenda).
- Summary and feedback on breakout calls. Main feedback is that they're useful but could be less frequent. The next one will be in 2 weeks (28 Feb) about shared sequencing, led by <@269786774660710400> .
- <@880092147150389319> presented RIP-7614, a new precompile RIP, proposed by OpenZeppelin, Forta, and other contributors. The goal is to expose the call stack to contracts, so that dapps can use libraries and on-chain oracles / detection engines to reject malicious transactions.
- Some concerns raised: Are these mechanisms generally applicable, can they be circumvented? E.g. a freshly created contract could not have been flagged, and if it's created in tx1 and used in tx2 in the same block then we couldn't detect that it's a new contract. Other concerns are about added complexity and zk proving cost.
- New RIP editor: @ulerdogan.

**parithosh** 10:24
I just listened to the recording now, 
re: Zach (sorry unsure which zach to tag here), you can only have txs in a blobpool or in the txpool. But nothing should stop you from lining up multiple blobs or txs, you just can't have tx & blobs from the same address at the same time on the same node. This behaviour is a long term choice afaik, so it can be assumed it'll behave this way long term. 

The entire txpool/blobpool explanation (for geth, but most ELs are similar if not same): https://github.com/ethereum/go-ethereum/pull/26940

**bridge-bot** 10:36
<thegaram33> a simple solution (also discussed on the call) is to use separate sender accounts for commitment and finalization transactions. the former will operate in the blobpool, the latter in the txpool. Scroll already does this but I see that managing two accounts is less convenient.

**bridge-bot** 19:24
<rbayardo> Apologies for not making the RollCall sync this week. Wanted to share the OP Stack readiness for mainnet: the work is complete we are just awaiting governance approval to activate. If all goes well we'll activate on OP and Base mainnets on 3/18.   Sepolia fork will happen on Feb 21.  It's already live on our Goerli testnets. https://gov.optimism.io/t/upgrade-proposal-5-ecotone-network-upgrade/7669


### 2024-02-16

**abcoathup** 00:30
Added copy of the notes to Agenda in pm repo: https://github.com/ethereum/pm/issues/944#issuecomment-1947556305


### 2024-02-19

**bridge-bot** 21:56
<tomteman> @CarlBeek I think the bot might be broken 🤖🦠

**bridge-bot** 21:57
<yoavw> I deleted the spam, but wonder if the bot could filter the discord spam (re @tomteman: @CarlBeek I think the bot might be broken 🤖🦠)


### 2024-02-20

**bridge-bot** 16:52
<CarlBeek> Oh really? Testing discord bot

**carlbeek** 16:53
That worked! testing in reverse

**bridge-bot** 16:53
<yoavw> He meant that it sent spam/scam messages here, originating from discord.  I deleted the message itself already. (re @CarlBeek: Oh really? Testing discord bot)

**bridge-bot** 21:17
<Highlander1969> Following up on the RollCall on fee markets and possible transaction fee API. The EEA-Oasis L2 Standards WG is starting to discuss an L2 transaction fee API spec. A 1st proposal is here: https://github.com/eea-oasis/L2/issues/51

Thought to share it here to inspire discussions. Those interested to directly discuss can also join the WG call tomorrow at 7 am pst/10 am est/4 pm CET/6:30 pm IST.

DM me if you are interested and want to attend and I will either share the zoom link or add you to the meeting invite.


### 2024-02-26

**bridge-bot** 16:10
<toghrulmaharram> Can someone add <@792404665068158998> to this group?

**bridge-bot** 16:10
<CarlBeek> sent invite

**bridge-bot** 16:10
<toghrulmaharram> Thanks! (re @CarlBeek: sent invite)

**bridge-bot** 23:44
<adietrichs> As announced on last RollCall, <@269786774660710400> will lead a breakout session this Wednesday on shared sequencing and pre-confirmations: https://github.com/ethereum/pm/issues/970

Note that due to overlap with an allcoredevs call on account abstraction, this breakout call will be 1h later than the usual rollcall time slot. See you all on Wednesday!


### 2024-02-27

**bridge-bot** 18:11
<kalmanlajko> Will the topics of this call be similar to the "Shared sequencing and preconfirmations" calls? Or because it is a rollcall, maybe it will be more rollup focused?


### 2024-02-28

**bridge-bot** 03:17
<CarlBeek> It's a good question which I'll leave to <@269786774660710400> to respond to, but I expect it to be more focused on L2s specifically.

**bridge-bot** 06:37
<justindrake> This RollCall is definitely targeted at rollups (and validiums). Hoping to expand the audience beyond the based sequencing calls.

We have a lot of time (1.5h) so I hope to cover significant technical ground and answer questions rollup team members may have :) (re @kalmanlajko: Will the topics of this call be similar to the "Shared sequencing and preconfirmations" calls? Or because it is a rollcall, maybe it will be more rollup focused?)

**bridge-bot** 06:37
<justindrake> (If you're on Discord and want a calendar invite please DM me.)

**bridge-bot** 13:50
<justindrake> Here (https://docs.google.com/presentation/d/1qkdSJu6DmPnxK5OC9n1k-IE8kJhY4uVA0E-w79OgoXA/edit?usp=sharing) are the slides for today :) The RollCall starts in 1 hour and 10 minutes.

**bridge-bot** 15:04
<HAOYUatHZ> will the meeting link also be sent here? (forget to ask for an invite before)

**bridge-bot** 15:05
<adietrichs> ah, apologies. Link: https://ethereumfoundation.zoom.us/j/87480526789?pwd=Bu8chM0hc6wa9aIvUZEKNqD0VeMgad.1

**bridge-bot** 15:05
<adietrichs> (Call starting now!) (re @adietrichs: ah, apologies. Link: https://ethereumfoundation.zoom.us/j/87480526789?pwd=Bu8chM0hc6wa9aIvUZEKNqD0VeMgad.1)

**bridge-bot** 16:38
<zkLumi> <@269786774660710400> is there a separate sequencing group on tg or were you referring to this group?

**bridge-bot** 16:40
<justindrake> yes! I manually moderate it, please DM me :) (re @zkLumi: <@269786774660710400> is there a separate sequencing group on tg or were you referring to this group?)


### 2024-02-29

**bridge-bot** 07:43
<vb271828> What has the progress around "L2s natively reading L1 state" been lately?

**bridge-bot** 17:22
<justindrake> The recording of the RollCall breakout on Ethereum sequencing and preconfirmations is available here (https://www.youtube.com/watch?v=eycLQCaqDsk)—1.5 hours of fairly technical content :) Many thanks to those who attended!


### 2024-03-01

**bridge-bot** 16:10
<vb271828> What has the progress around "L2s natively reading L1 state" been lately?


### 2024-03-02

**bridge-bot** 06:24
<d1onys1us> The latest on Taiko’s approach, booster rollups, can be found here: https://x.com/brechtpd/status/1763743411591344156?s=46 (https://x.com/brechtpd/status/1763743411591344156?s=46)

Any feedback would be appreciated :) (re @vb271828: What has the progress around "L2s natively reading L1 state" been lately?)

**bridge-bot** 07:15
<vb271828> oooh fun!


### 2024-03-04

**bridge-bot** 22:58
<ulerdogan> New discussion on Github (https://github.com/ethereum/RIPs/issues/16#issue-2167375146)
a precompile on L2 that returns an L1 blockhash given a blocknumber


### 2024-03-05

**bridge-bot** 23:08
<Highlander1969> The EEA - OASIS L2 Standards WG will meet tomorrow morning 10 am EST/7 am PST to discuss the latest draft for a pair of L2 Transaction Fee API specs (estimation and and get fees of submitted l2 transactions) https://github.com/eea-oasis/L2/issues/51#issuecomment-1957367454

**bridge-bot** 23:09
<Highlander1969> Please comment if interested

**bridge-bot** 23:09
<Highlander1969> Here is the zoom link for anyone interested 
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-03-06

**bridge-bot** 14:55
<Highlander1969> To those interested. The  EEA - OASIS L2 Standards WG Call starts at the top of the hour: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-03-07

**bridge-bot** 04:34
<gakonst> Dumb Q, is there any solc fork with secp256r1 support?

**bridge-bot** 04:35
<ulerdogan> I don't think so (re @gakonst: Dumb Q, is there any solc fork with secp256r1 support?)


### 2024-03-08

**bridge-bot** 04:18
<Gregthegreek> 👋

**bridge-bot** 17:33
<ralexstokes> Hello! I’m one of the EIP champions for EIP-2537 adding BLS precompiles including BLS12-381 arithmetic and also logic for BLS signature verification. This EIP has been scheduled for inclusion in Pectra and I’m looking for feedback as we finalize the functionality and interfaces. Please have relevant parties from your teams present on the next call if you’d like your input to be considered!

https://github.com/ethereum/pm/issues/960#issuecomment-1986114502

**bridge-bot** 18:09
<mratsim> The EIP was not change since Berlin (?) right? https://eips.ethereum.org/EIPS/eip-2537 (re @ralexstokes: Hello! I’m one of the EIP champions for EIP-2537 adding BLS precompiles including BLS12-381 arithmetic and also logic for BLS signature verification. This EIP has been scheduled for inclusion in Pectra and I’m looking for feedback as we finalize the functionality and interfaces. Please have relevant parties from your teams present on the next call if you’d like your input to be considered!

https://github.com/ethereum/pm/issues/960#issuecomment-1986114502)

**bridge-bot** 18:16
<ralexstokes> yeah it hasn't been substanstially changed in while

we will be doing a gas costs analysis in the next few months

but i also want ensure the APIs and exact EIPs provided are the best for the most people

**bridge-bot** 18:18
<ralexstokes> here are some other comments:

https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/35

https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/54

https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/55

**bridge-bot** 19:20
<mratsim> I can provide exact metering if you need:
from constant time code, except MSM

See: https://github.com/mratsim/constantine/blob/master/metering%2FREADME.md (re @ralexstokes: yeah it hasn't been substanstially changed in while

we will be doing a gas costs analysis in the next few months

but i also want ensure the APIs and exact EIPs provided are the best for the most people)

**bridge-bot** 19:28
<ralexstokes> yes, this is great, ill keep track of this when we go to update the precompile costs!


### 2024-03-09

**bridge-bot** 02:40
<francksyd> @ralexstokes is there already some bytecode (or Yul code) for this precompile?

**bridge-bot** 02:54
<mratsim> In 2019~2020 there was an EVM384 project for this but it for sure never went as far as MSM. People will have to use external libraries (re @francksyd: @ralexstokes is there already some bytecode (or Yul code) for this precompile?)

**bridge-bot** 03:00
<mratsim> https://ethereum-magicians.org/t/evm384-feedback-and-discussion/4533/8

https://github.com/ethereum/pm/issues/239

https://notes.ethereum.org/@axic/evm384-preview

https://notes.ethereum.org/@axic/evm384

https://notes.ethereum.org/@poemm/evm384-update5 (re @francksyd: @ralexstokes is there already some bytecode (or Yul code) for this precompile?)

**bridge-bot** 07:10
<nero_eth> Let me join you @ralexstokes and post this EIP here:
https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647

The EIP proposes to raise calldata cost for Electra. As this impacts rollups, I'm super curious to hear opinions on the design suggested.

**bridge-bot** 09:23
<mratsim> Regarding 3

has any bridge dev team encountered difficulty in converting their architecture over to blobs? what is a reasonable timeline to expect most/all of them to blobify?

Blobs are annoying for zkVMs, though I think the issues will be solved within 2 months:

- cross-lang compilations issue: https://github.com/ethereum/c-kzg-4844/issues/398#issuecomment-1960929643
- loading trusted setup issues (syscalls and lots of unneeded ops) vs hardcoding it in zkVMs
- perf or implementing proof-of-equivalence (re @nero_eth: Let me join you @ralexstokes and post this EIP here:
https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647

The EIP proposes to raise calldata cost for Electra. As this impacts rollups, I'm super curious to hear opinions on the design suggested.)

**bridge-bot** 17:36
<ralexstokes> the idea would be to implement these routines natively, the gas costs for the BLS arithmetic is _massive_ (re @francksyd: @ralexstokes is there already some bytecode (or Yul code) for this precompile?)

**bridge-bot** 17:38
<shemnon> EVMMAX has modular math extensions that can bring gas down 10x, but given verkle's place in the axhedule I wouldn't expect it to ship until late 25 or early 26

**bridge-bot** 17:39
<ralexstokes> yeah EVMMAX et al are interesting directions but i don't see the R&D getting ready anytime soon and the benefits of EIP-2537 are clear enough to motivate shipping ASAP, even if that means more precompiles

**bridge-bot** 17:40
<shemnon> IMHO 2537 should have shipped years ago.

**bridge-bot** 17:41
<shemnon> But EVMMAX should put a throttle on precompile requests since gas will merely be bad and not awful.

**bridge-bot** 17:51
<mratsim> even if we had evmmax, MSM is too much of a bottleneck not too have a precompile. (re @ralexstokes: yeah EVMMAX et al are interesting directions but i don't see the R&D getting ready anytime soon and the benefits of EIP-2537 are clear enough to motivate shipping ASAP, even if that means more precompiles)

**bridge-bot** 17:52
<mratsim> we don't really have that many arithmetic precompiles.

MODEXP, ECADD, ECMUL, ECPAIRING and 2537. (re @shemnon: But EVMMAX should put a throttle on precompile requests since gas will merely be bad and not awful.)

**bridge-bot** 17:59
<gakonst> When should something be a precompile vs an opcode?

**bridge-bot** 18:00
<vb271828> opcodes are generally very basic operations

**bridge-bot** 18:00
<vb271828> keccak is an unprincipled exception; it's in there because it's so fundamental to ethereum (for now 😁)

**bridge-bot** 18:01
<shemnon> Op code space is much more limited too. Default is precompile for me.  Only if gas is less than 100 should it even be considered IMHO.


### 2024-03-12

**bridge-bot** 16:27
<CarlBeek> RollCall tomorrow at 15:00 UTC, I've pushed it back an hour due to conflicts with the Dencun fork timing. Also note that due to daylight savings time changes, if you're in the USA it may be 2 hours later than previous editions.

Agenda:   https://github.com/ethereum/pm/issues/960
Time:       *15:00 UTC*
Link:         will be posted here ~15 mins before the call

**bridge-bot** 23:33
<CarlBeek> I've had a number of people reach out about not being able to make the call as a result of the L1 fork, or shipping forks for L2. Additionally, the main topics for discussion are non-urgent, but are high priority for L2 feedback.

As such, I've decided to cancel tomorrow's call and we can pick up in April when everyone is able to dedicate the time.

**bridge-bot** 23:47
<timbeiko> See you on the Dencun livestream https://www.youtube.com/live/iL0cZRkyrV0?feature=share (https://www.youtube.com/live/iL0cZRkyrV0?feature=share) .oO!


### 2024-03-18

**bridge-bot** 18:20
<Highlander1969> @adietrichs pls check your DMs 🙏


### 2024-03-19

**bridge-bot** 16:16
<Highlander1969> HI everyone, the EEA - OASIS L2 Standards WG will meet tomorrow morning (20 March) at 7 am PST/10 am EST/14:00 UTC /15:00 CET/11 pm JST  to discuss the latest draft for a pair of L2 Transaction Fee API specs (estimation and and get fees of submitted l2 transactions) https://github.com/eea-oasis/L2/issues/51#issuecomment-1957367454

This is the zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-03-20

**bridge-bot** 13:47
<Highlander1969> For those interested,  the L2 WG starts at the top of the hour 👆

**bridge-bot** 18:40
<oneski22> https://x.com/0xPolygon/status/1770512887632613553?s=20

RIP-7212 live on PoS as of today (live on zkSync and a few other chains soon) 🙂 h/t to @yoavw @CarlBeek @adietrichs for getting this group setup and pushing us all to work together to extend the EVM1


### 2024-03-21

**sky.cactus** 11:17
This is unreadable over here on Discord, not sure if it is readable on Telegram?


### 2024-03-26

**bridge-bot** 09:13
<eliastzr> Is there a chat for rollup core devs to talk about their common hardships?

Example: integrating https://github.com/paradigmxyz/flood into a rollup’s integration test suite and running into issues such as mentioned in https://github.com/paradigmxyz/flood/issues/57 (running flood on non-L1 envs)

I think it could be really nice I don’t know if it exists yet.

Other examples where it can be super useful:
- challenges on some edge cases on L1 data formats (fee market & base fee, block hash computation choices, etc.)
- ethereum foundation tests choices and tradeoffs


### 2024-03-28

**bridge-bot** 19:48
<randomishwalk> mainnet reorg<>impact on different rollups might be another topic to add to that list

i’m not aware tbh to your Q. i was hoping the L2beat gov forum could eventually become such a venue but im not sure it’s really used at the moment? (re @eliastzr: Is there a chat for rollup core devs to talk about their common hardships?

Example: integrating https://github.com/paradigmxyz/flood into a rollup’s integration test suite and running into issues such as mentioned in https://github.com/paradigmxyz/flood/issues/57 (running flood on non-L1 envs)

I think it could be really nice I don’t know if it exists yet.

Other examples where it can be super useful:
- challenges on some edge cases on L1 data formats (fee market & base fee, block hash computation choices, etc.)
- ethereum foundation tests choices and tradeoffs)


### 2024-03-29

**gakonst** 09:12
Happy to mentor anyone that wants to help with Flood. We're also working on a Rust rewrite of it with more configurable load shapes with an external contributor. We think such tooling is needed even more and we're very happy with Flood so far.


### 2024-04-02

**bridge-bot** 14:41
<Highlander1969> HI everyone, for those interested the Ethereum - OASIS (new name) L2 Standards WG will meet tomorrow (April 3) at 7 am PST/10 am EST/14:00 UTC /15:00 CET/11 pm JST 

Agenda for our Wednesday
 1. Welcome, and a reminder of the WG meeting rule
2.  Selection of scribe
3. Introduction of new participants
4. Discuss new discussion draft of article and WG feedback (https://docs.google.com/document/d/1oLEZVaTSDMVTjMbB2rbbLXRZOQP81_hY_82UpjDGBdY/edit?usp=drivesdk)
5. Review of updated draft of our L2 Transaction Fee API spec -- we will also review a draft of the full spec with requirements (PR#53 -- https://github.com/eea-oasis/L2/pull/53)
6. Review Open Issues
7. Open Forum for other items

This is the zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 20:59
<pememoni> Hey is anyone from Optimism team here?


### 2024-04-03

**ajsutton** 11:37
There are a few of us around yes.

**bridge-bot** 13:47
<Highlander1969> For those interested,  the L2 WG starts at the top of the hour 👆


### 2024-04-06

**bridge-bot** 17:10
<mratsim> Relevant for zkRollups: https://ethereum-magicians.org/t/eip-7667-raise-gas-costs-of-hash-functions/19446


### 2024-04-09

**bridge-bot** 16:55
<CarlBeek> RollCall tomorrow 04/10 14:00 UTC.

Agenda: https://github.com/ethereum/pm/issues/1013
Link: Posted in this channel just before the call


Topics of especial note:

- Alex Stokes will be hosting a discussion on BLS precompiles in the L1 EVM (https://eips.ethereum.org/EIPS/eip-2537)
- Toni Wahrstätter will be hosting a discussion on his & Vitalik's EIP on increasing L1 Calldata costs now that we have blobs. (https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647)

**bridge-bot** 17:22
<mratsim> Would be nice to have a discussion on EIP-7667, as well: https://ethereum-magicians.org/t/eip-7667-raise-gas-costs-of-hash-functions/19446

Raising 10x the cost of hash functions to reflect ZK proving costs (re @CarlBeek: RollCall tomorrow 04/10 14:00 UTC.

Agenda: https://github.com/ethereum/pm/issues/1013
Link: Posted in this channel just before the call


Topics of especial note:

- Alex Stokes will be hosting a discussion on BLS precompiles in the L1 EVM (https://eips.ethereum.org/EIPS/eip-2537)
- Toni Wahrstätter will be hosting a discussion on his & Vitalik's EIP on increasing L1 Calldata costs now that we have blobs. (https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647))

**bridge-bot** 17:52
<CarlBeek> added to the schedule, thanks Mamy

**bridge-bot** 17:58
<mratsim> re EIP-2537, I have implementation concerns, and test vector needs related to subgroup checks. Will Anthony Sanso attend (cc <@539495253418180618> he is not part of this group chat) I'll add 2 proposals to the Ethereum magician topics ahead of time. (re @CarlBeek: RollCall tomorrow 04/10 14:00 UTC.

Agenda: https://github.com/ethereum/pm/issues/1013
Link: Posted in this channel just before the call


Topics of especial note:

- Alex Stokes will be hosting a discussion on BLS precompiles in the L1 EVM (https://eips.ethereum.org/EIPS/eip-2537)
- Toni Wahrstätter will be hosting a discussion on his & Vitalik's EIP on increasing L1 Calldata costs now that we have blobs. (https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647))

**bridge-bot** 17:59
<mratsim> concerns: https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/63?u=mratsim

**bridge-bot** 20:40
<ralexstokes> PTAL: https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/65?u=ralexstokes

im not sure ill be able to join the call tomorrow but we should get these questions sorted (re @mratsim: concerns: https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/63?u=mratsim)

**bridge-bot** 20:45
<mratsim> Yes I have a reply with 3 proposals,
1. no subgroup check, price like double-and-add like today, add test vectors. For G1 not a problem, endomorphism acceleration is even not needed beyond 2^10 sized MSM, the overhead is too large. This is the pragmatic approach. (no change to EIP)
2. enforce subgroup check. This is the misuse resistance approach
3. provide subgroup check, and clear cofactor separate primitives, so people can do it themselves, this is the performance and modularity approach, (re @ralexstokes: PTAL: https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/65?u=ralexstokes

im not sure ill be able to join the call tomorrow but we should get these questions sorted)

**bridge-bot** 20:46
<mratsim> There is one caveat to 1 that I need to bench, it's MSM on G2, because endomorphism on G2 divides size by 4 so the perf gap is significantly larger

**bridge-bot** 20:51
<mratsim> Another question is the pricing, EIP-7667 is a proposal to raise hash costs by 10x for snarkifying the EVM.
Do we need the same for elliptic curve precompiles?
This affects zkBridges, L3, verifying KZG in L2, zkCoprocessors on L2, ...

**bridge-bot** 20:53
<mratsim> on the other hand, there are techniques like Goblin Plonk, CycleFold and https://eprint.iacr.org/2022/596 that can accelerate EC in ZK


### 2024-04-10

**bridge-bot** 06:20
<GottfriedHerold> To add to 1: We could also add GLV decomposition and endomorphism precompiles later (requiring careful agreement in algorithmic choices there), so the caller can opt-in to it by calling a double-sized MSM. This would require the gas price to depend on the (maximum of the) bitlengths of the exponents to be meaningful. Note that 1. is forward-compatible with this approach. (re @mratsim: Yes I have a reply with 3 proposals,
1. no subgroup check, price like double-and-add like today, add test vectors. For G1 not a problem, endomorphism acceleration is even not needed beyond 2^10 sized MSM, the overhead is too large. This is the pragmatic approach. (no change to EIP)
2. enforce subgroup check. This is the misuse resistance approach
3. provide subgroup check, and clear cofactor separate primitives, so people can do it themselves, this is the performance and modularity approach,)

**bridge-bot** 06:35
<asanso81> Hi Mamy thanks a lot for your comment Re test vectors I am on it (about half way through). Re subgrouo issues: we have already been discussing this in https://github.com/ethereum/EIPs/pull/8322 (and the GLV concern was one of it). My proposal would be the same ihat the one I placed in the comment. Namely enforce subgroup check for everything but for 'BLS12_G1ADD' and 'BLS12_G2ADD\ Thoughts ? (re @mratsim: Yes I have a reply with 3 proposals,
1. no subgroup check, price like double-and-add like today, add test vectors. For G1 not a problem, endomorphism acceleration is even not needed beyond 2^10 sized MSM, the overhead is too large. This is the pragmatic approach. (no change to EIP)
2. enforce subgroup check. This is the misuse resistance approach
3. provide subgroup check, and clear cofactor separate primitives, so people can do it themselves, this is the performance and modularity approach,)

**bridge-bot** 06:36
<asanso81> I think we have have an easier path than this, see my comment below (re @GottfriedHerold: To add to 1: We could also add GLV decomposition and endomorphism precompiles later (requiring careful agreement in algorithmic choices there), so the caller can opt-in to it by calling a double-sized MSM. This would require the gas price to depend on the (maximum of the) bitlengths of the exponents to be meaningful. Note that 1. is forward-compatible with this approach.)

**bridge-bot** 08:21
<mratsim> I think that's a lot of burden on implementers to open an internal repr. And decomposition isn't unique, some use lattice reductions some use divisions (re @GottfriedHerold: To add to 1: We could also add GLV decomposition and endomorphism precompiles later (requiring careful agreement in algorithmic choices there), so the caller can opt-in to it by calling a double-sized MSM. This would require the gas price to depend on the (maximum of the) bitlengths of the exponents to be meaningful. Note that 1. is forward-compatible with this approach.)

**bridge-bot** 08:22
<mratsim> Just did endomorphism benchmarks on G2, for MSMs they don't matter when over >8192 points, so I'm also OK with saying "don't use endomorphism acceleration. will lay out the various proposal in the github and ethereum magician (re @asanso81: Hi Mamy thanks a lot for your comment Re test vectors I am on it (about half way through). Re subgrouo issues: we have already been discussing this in https://github.com/ethereum/EIPs/pull/8322 (and the GLV concern was one of it). My proposal would be the same ihat the one I placed in the comment. Namely enforce subgroup check for everything but for 'BLS12_G1ADD' and 'BLS12_G2ADD\ Thoughts ?)

**bridge-bot** 08:24
<mratsim>
[attachment: spectacle_20240410_101453.png]

**bridge-bot** 08:24
<mratsim>
[attachment: spectacle_20240410_100945.png]

**bridge-bot** 08:27
<GottfriedHerold> Thanks for the benchmarks. Just to confirm: In those figures, EC scalar muls means to just #number of individual independent muls, right? What is the algorithm used in baseline?

**bridge-bot** 08:32
<mratsim> constant-time with 4-way endomorphism decomposition.
Compararison with other impl here
[attachment: file_8.jpg]

**bridge-bot** 08:33
<mratsim> the fastest is vartime wNAF with size 3 window + 4-way endomorphism decomposition, but only 15% faster.

**bridge-bot** 08:34
<mratsim> Note that Gnark only decomposes 2-way even on G2 iirc.

**bridge-bot** 08:37
<mratsim> and yes, I timed n individual scalar muls (re @GottfriedHerold: Thanks for the benchmarks. Just to confirm: In those figures, EC scalar muls means to just #number of individual independent muls, right? What is the algorithm used in baseline?)

**bridge-bot** 09:31
<asanso81> For single scalar multiplication over G1 and G2 glv is a lot faster though (re @mratsim: Just did endomorphism benchmarks on G2, for MSMs they don't matter when over >8192 points, so I'm also OK with saying "don't use endomorphism acceleration. will lay out the various proposal in the github and ethereum magician)

**bridge-bot** 09:31
<mratsim> but you add 1/3 (G1) or 1/5 (G2) due to subgroup check cost. (re @asanso81: For single scalar multiplication over G1 and G2 glv is a lot faster though)

**bridge-bot** 09:32
<asanso81> So how is scalar multiplication gas wise with or subgroup check?

**bridge-bot** 09:32
<mratsim> I think it's an okay tradeoff for security, but well ideally we have a Groth16 BLS12-381 full contract to see the total gas cost.

**bridge-bot** 09:34
<mratsim> I did not understand the question, I think there is one "scalar multiplication" that should be something else (re @asanso81: So how is scalar multiplication gas wise with or without scalar multiplication?)

**bridge-bot** 09:42
<asanso81> What I meant how much would it cost 1 singular scalar multiplication over G1/G2 with glv and subgroups vs double-and-add

**bridge-bot** 09:43
<mratsim> Ah, I see, let me create a detailed bench. (re @asanso81: What I meant how much would it cost 1 singular scalar multiplication over G1/G2 with glv and subgroups vs double-and-add)

**bridge-bot** 09:44
<GottfriedHerold> Well, I guess the fair comparison is wNAF-3/4 for both cases rather than double-and-add.

**bridge-bot** 09:47
<mratsim> gas pricing is double-add but I'll do all (re @GottfriedHerold: Well, I guess the fair comparison is wNAF-3/4 for both cases rather than double-and-add.)

**bridge-bot** 10:12
<mratsim> Still faster, will upload the bench for reproducibility:
[attachment: file_9.jpg]

**bridge-bot** 10:13
<mratsim> Still faster than double-and-add, but slower than wNAF, will upload the bench for reproducibility:
[attachment: file_9.jpg]

**bridge-bot** 10:18
<asanso81> what algorithm are u using for doing subgroup check though ?

**bridge-bot** 10:25
<mratsim>
[attachment: file_10.jpg]

**bridge-bot** 10:26
<mratsim> and exponentiation is using addition chain
[attachment: file_11.jpg]

**bridge-bot** 10:27
<asanso81> any chance you can add a column that specifies the gas cost 🙂 ? (re @mratsim: Still faster than double-and-add, but slower than wNAF, will upload the bench for reproducibility:)

**bridge-bot** 10:28
<mratsim> gas cost is fixed, though, don't you want Mgas/s? (re @asanso81: any chance you can add a column that specifies the gas cost 🙂 ?)

**bridge-bot** 10:28
<asanso81> i would really be interested about the fixed gas cost for scalar multiplication in G1 and G2 (re @mratsim: gas cost is fixed, though, don't you want Mgas/s?)

**bridge-bot** 10:29
<mratsim> note that there is no EVM serialization/deserialization, this only benches the underlying crypto. Though I assume the serialization (converting to Montgomery and curve arithmetic) is cheap

**bridge-bot** 10:30
<mratsim> ah, I see what you mean, I put double-and-add at 12000 and you want the corresponding cost of eac with a simple ratio (re @asanso81: i would really be interested about the fixed gas cost for scalar multiplication in G1 and G2)

**bridge-bot** 10:31
<asanso81> this would be sweet! (re @mratsim: ah, I see what you mean, I put double-and-add at 12000 and you want the corresponding cost of eac with a simple ratio)

**bridge-bot** 10:31
<mratsim> let me have lunch first :P

**bridge-bot** 10:31
<asanso81> so we have the full picture and could take the best choice

**bridge-bot** 10:32
<asanso81> for sure!! well deserved lunch I would say 😄 (re @mratsim: let me have lunch first :P)

**bridge-bot** 12:39
<drortirosh> A question about BLS381 gas usage:
We currently have a reference implementation of BLS aggregation based on hubble implementation using existing BN256 precompiles 
Compared to BN256, how much gas should BLS381 take for pairing and signature validation?
(signature aggregator and copy of the library are here (https://github.com/eth-infinitism/account-abstraction/tree/main/contracts/samples/bls)))

**bridge-bot** 12:53
<mratsim> I just did a spreadsheet because it's annoying to modify the bench to capture time for later comparison.
[attachment: file_12.jpg]

**bridge-bot** 12:55
<mratsim> Here are the original: https://gist.github.com/mratsim/6785a29e72865cfa94e1174fae1e1168

**bridge-bot** 12:57
<asanso81> EC ScalarMul 255-bit G1 (vartime endomorphism + wNAF-5)   is pretty decent

**bridge-bot** 12:57
<asanso81> looks the fastest isn't it ?

**bridge-bot** 12:58
<mratsim> it should be, and wNAF-3 or wNAF-4 for G2 (re @asanso81: looks the fastest isn't it ?)

**bridge-bot** 12:58
<asanso81> but the result would be bogus right ?

**bridge-bot** 12:58
<mratsim> repro

```
git clone https://github.com/mratsim/constantine
cd constantine
git checkout eip2537
CC=clang nimble bench_eip2537_subgroup_checks_impact```

**bridge-bot** 12:59
<mratsim> if not in proper subgroup, yes. And it may be that the "bogus" part differ depending on lattice (gnark, constantine, MCL, kilic) vs division (BLST) for scalar splitting, and if lattice, which lattice is chosen. (re @asanso81: but the result would be bogus right ?)

**bridge-bot** 13:00
<mratsim> And the G2 gas cost looks overpriced.

**bridge-bot** 13:31
<CarlBeek> RollCall in 30 mins, zoom link: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1 (re @CarlBeek: RollCall tomorrow 04/10 14:00 UTC.

Agenda: https://github.com/ethereum/pm/issues/1013
Link: Posted in this channel just before the call


Topics of especial note:

- Alex Stokes will be hosting a discussion on BLS precompiles in the L1 EVM (https://eips.ethereum.org/EIPS/eip-2537)
- Toni Wahrstätter will be hosting a discussion on his & Vitalik's EIP on increasing L1 Calldata costs now that we have blobs. (https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647))

**bridge-bot** 14:00
<CarlBeek> RollCall starting now!

**bridge-bot** 17:56
<Jose_Tapia> he


### 2024-04-12

**bridge-bot** 14:07
<CarlBeek> incase anyone missed it, the rollcall recording: https://youtu.be/M2v6Rv2XE_o

**bridge-bot** 16:25
<oneski22> h/t to @amarrazza for flagging
At Polygon we are working towards a change in our next hard fork to raise the max contract size to 32kb (https://forum.polygon.technology/t/pip-30-increase-max-code-size-limit-to-32kb/13266)

If interest from other teams we are more than happy to convert this into a RIP and align with others to ensure we all go about this in a standardized way!


### 2024-04-15

**abcoathup** 02:05
Are there any notes/actions from the call?


### 2024-04-17

**bridge-bot** 03:47
<Highlander1969> HI everyone, for those interested the Ethereum - OASIS (new name) L2 Standards WG will meet tomorrow (April 17) at 7 am PST/10 am EST/14:00 UTC /15:00 CET/11 pm JST 

Agenda for Wednesday 17
 1. Welcome, and a reminder of the WG meeting rule
2.  Selection of scribe
3. Introduction of new participants
4. Discuss draft of article and WG feedback (https://docs.google.com/document/d/1oLEZVaTSDMVTjMbB2rbbLXRZOQP81_hY_82UpjDGBdY/edit?usp=drivesdk)
5. Review full L2 Transaction Fee API spec PR (PR#53 -- https://github.com/eea-oasis/L2/pull/53)
6. Review Open Issues
7. Open Forum for other items

This is the zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 13:30
<Highlander1969> For those interested, the L2 Standards WG starts at the top of the hour discussing the L2 Transaction Fee API spec and a new article about account abstraction, key management across chains and self-sovereign identity. 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-05-01

**bridge-bot** 05:01
<Highlander1969> HI everyone, for those interested the Ethereum - OASIS (new name) L2 Standards WG will meet tomorrow (May 1) at 7 am PST/10 am EST/14:00 UTC /15:00 CET/11 pm JST 

Agenda
 1. Welcome, and a reminder of the WG meeting rule
2.  Selection of scribe
3. Introduction of new participants
4. Finalize draft of article and WG feedback (https://docs.google.com/document/d/1oLEZVaTSDMVTjMbB2rbbLXRZOQP81_hY_82UpjDGBdY/edit?usp=drivesdk)
5. Continue review of full L2 Transaction Fee API spec PR (PR#53 -- https://github.com/eea-oasis/L2/pull/53)
6. Review Open Issues
7. Open Forum for other items

This is the zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**barnabasbusa** 11:55
Should we have some more L2 channels in R&D Discord?
I feel like as more and more L2s become relevant to Ethereum design decisions it would probably make sense to try to attract some L2 peeps also over to this discord.
Wouldn't create like OP channel or Base channel, but rather L2 general channels. Rollcall channel could be the first in a new group.

**bridge-bot** 13:28
<Highlander1969> For those interested, the L2 Standards WG starts in 33 min discussing the L2 Transaction Fee API spec and a new article about account abstraction, key management across chains and self-sovereign identity. 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**carlbeek** 20:32
Should we have some more L2 channels in


### 2024-05-08

**bridge-bot** 13:01
<CarlBeek> Rollcall #5 coming up in in ~ 1 hr

Agenda: https://github.com/ethereum/pm/issues/1025
Zoom link: shared in this chat just before the call
Recording available after the fact

**bridge-bot** 13:52
<CarlBeek> Rollcall in ~8 mins

Link here: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:00
<CarlBeek> Call now


### 2024-05-09

**bridge-bot** 16:42
<eliastzr> Hi, question about pre-eip155 transactions, how do other rollups handle them?

I saw https://docs.scroll.io/en/technology/chain/transactions/ for scroll

We’re debating enabling pre-eip155 txs on Kakarot to allow people to replay txs to deploy universal deployers contracts

**bridge-bot** 16:46
<Gregthegreek> I highly advise against this

**bridge-bot** 16:46
<eliastzr> How would you allow deployment of forge deterministic deployer (re @Gregthegreek: I highly advise against this)

**bridge-bot** 16:46
<Gregthegreek> It opens up too many potential griefing issues back to eth mainnet

**bridge-bot** 16:47
<Gregthegreek> and with everyone deploying 4337 wallets with the same address it opens up the possibility of actual malicious txs being replayed.

**bridge-bot** 16:47
<Gregthegreek> This is why Geth explicitly blocks pre-155 in the mempool, its to protect mainnet

**bridge-bot** 16:48
<Gregthegreek> Not overly familiar with the underlying implementation (re @eliastzr: How would you allow deployment of forge deterministic deployer)

**bridge-bot** 16:51
<eliastzr> How did other rollups deploy the singleton factory though

**bridge-bot** 16:53
<drortirosh> Dont open it for the public: allow a single transaction, to deploy the "deterministic deployer" by arachnid. Once a deployer is deployed, it is usable by anyone.
(that's the same in Ethereum and Polygon, for example: the deployer was deployed before EIP-155 came into effect, but it is still perfectly usable today) (re @eliastzr: Hi, question about pre-eip155 transactions, how do other rollups handle them?

I saw https://docs.scroll.io/en/technology/chain/transactions/ for scroll

We’re debating enabling pre-eip155 txs on Kakarot to allow people to replay txs to deploy universal deployers contracts)

**bridge-bot** 16:54
<Gregthegreek> i like that!

**bridge-bot** 16:55
<eliastzr> Ok! We may want to do permissioned pre-eip155 then!

**bridge-bot** 17:01
<drortirosh> I know it was already done on some networks - e.g. Base is an EIP-155 network, but they did add the deployer using such "nonstandard state change"
(This is basically a "hard-fork" but a very simple one) (re @eliastzr: Ok! We may want to do permissioned pre-eip155 then!)


### 2024-05-12

**.fjl** 11:42
Wouldn't it also be possible to just include  the deployer-creating tx in a block? It doesn't have to go through the mempool.


### 2024-05-14

**bridge-bot** 23:55
<Highlander1969> HI everyone, for those interested the Ethereum - OASIS (new name) L2 Standards WG will meet tomorrow (May 15) at 7 am PST/10 am EST/14:00 UTC /15:00 CET/11 pm JST 

Agenda
 1. Welcome, and a reminder of the WG meeting rule
2.  Selection of scribe
3. Introduction of new participants
4. Finalize new article (https://docs.google.com/document/d/1oLEZVaTSDMVTjMbB2rbbLXRZOQP81_hY_82UpjDGBdY/edit?usp=drivesdk)
5. Collect Apprivals for L2 Transaction Fee API spec PR (PR#53 -- https://github.com/eea-oasis/L2/pull/53)
6. Review Open Issues
7. Open Forum for other items

This is the zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-05-15

**bridge-bot** 09:15
<CarlBeek> EIP-2935 will modify `BLOCKHASH` to return historical block hashes. It has a buffer that needs to be (back)filled with historical hashes, and the easiest way for L1 clients to do so is to have `BLOCKHASH` return `0x00` for ~45 mins (256 blocks). I'm interested in hearing if this would break things for you and how badly?

**bridge-bot** 11:51
<tyneslol> This design would require manual intervention during that timeframe to keep op stack withdrawals secure. The fault proof relies on a reliable blockhash opcode (re @CarlBeek: EIP-2935 will modify BLOCKHASH to return historical block hashes. It has a buffer that needs to be (back)filled with historical hashes, and the easiest way for L1 clients to do so is to have BLOCKHASH return 0x00 for ~45 mins (256 blocks). I'm interested in hearing if this would break things for you and how badly?)

**_shemnon** 11:56
This is persuasive, so I doubt it (a window of broken BLOCKHASH) will happen now.

**bridge-bot** 12:00
<lightclient> sounds like clients pref now is to not modify blockhash to use the 2935 contract until verkle

**bridge-bot** 12:24
<gakonst> The blockhash opcode still behaves as before, it can lookback 256 blocks at Pectra.

The System Contract gets filled as the Pectra blocks get added to the chain, and the buffer is full 8192 blocks later.

If you want to access longer than 256 blocks in the last between Pectra and Osaka you use the contract.

At Osaka, the block hash opcodes start to route to the system contract. (re @tyneslol: This design would require manual intervention during that timeframe to keep op stack withdrawals secure. The fault proof relies on a reliable blockhash opcode)

**bridge-bot** 12:26
<gakonst> One idea is you do a fault proof upgrade once the buffer is filled to always use the system contract. 

If you don't want to do an upgrade, you could also detect if the system contract 8192th item is non zero and transition to the post Osaka fault proof.

Another way to hack it could be to detect Osaka activation by checking the gas used of blockhash and make your contract route to the opcode or the system contract in between.

**bridge-bot** 12:36
<tyneslol> Sounds like we could just do nothing and be fine, ty <@486477492434239488> for the explanation

**bridge-bot** 13:21
<Highlander1969> For those interested, the L2 Standards WG starts in 40 min (7 am PT) discussing the L2 Transaction Fee API spec PR and the article about account abstraction, key management across chains and self-sovereign identity. 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-05-16

**bridge-bot** 01:17
<nibnalin> It looks like the recommended address for the P256VERIFY precompile is different between EIP-7212 and RIP-7212 -- I think it would be better to redirect both proposals to the same page to avoid confusion, not sure who runs the website -- https://eips.ethereum.org/EIPS/eip-7212

cc @adietrichs

**bridge-bot** 01:17
<nibnalin> ^cc @adietrichs

**bridge-bot** 01:25
<SamWilsn> I do

**bridge-bot** 01:25
<SamWilsn> I'm not entirely sure what to do with 7212

**bridge-bot** 01:26
<SamWilsn> Would make the most sense to integrate rendering the two sites, but I'm not sure what the plan is overall.

**bridge-bot** 01:27
<nibnalin> Makes sense, the most immediate thing is that PRECOMPILED_ADDRESS in the EIP is not the same as the RIP, and I can imagine this causing confusion, should I make a PR to make them the same?

**bridge-bot** 01:35
<SamWilsn> That'd be up to the authors of it

**abcoathup** 05:03
EIP7212 was meant to be removed, as it was moved from an EIP to a RIP.  Otherwise RIP would have been issued a new number.  
As per the discussion in the PR:
https://github.com/ethereum/RIPs/pull/5#pullrequestreview-1789799774

**bridge-bot** 06:30
<ulerdogan> I think the plan should be removing EIP-7212 as it migrated to an RIP and there is kind of conflict by numbers. There is an open PR for that, but have blockers: https://github.com/ethereum/EIPs/pull/8101 (re @nibnalin: Makes sense, the most immediate thing is that PRECOMPILED_ADDRESS in the EIP is not the same as the RIP, and I can imagine this causing confusion, should I make a PR to make them the same?)

**bridge-bot** 06:54
<dcposch> I don't quite understand why the RIP returns empty data instead of 0 / 1 now. https://github.com/ethereum/RIPs/pull/19/files#r1602718444

In that case, how does a contract tell whether the precompile exists?

**bridge-bot** 07:13
<drortirosh> Is there an rips site yet? Last time I checked, there isn't even a DNS entry for rips.ethereum.org (re @SamWilsn: Would make the most sense to integrate rendering the two sites, but I'm not sure what the plan is overall.)

**bridge-bot** 07:15
<CarlBeek> There is not, need to do a bunch of work to make RIPs into a site, even ercs.ethereum.org doesn't really work. since the EIPs/ERCs split the site(s) need some work (re @drortirosh: Is there an rips site yet? Last time I checked, there isn't even a DNS entry for rips.ethereum.org)

**bridge-bot** 07:51
<ulerdogan> The spec has not changed, just changed to address misunderstandings. It's aligned with chain implementation. (re @dcposch: I don't quite understand why the RIP returns empty data instead of 0 / 1 now. https://github.com/ethereum/RIPs/pull/19/files#r1602718444

In that case, how does a contract tell whether the precompile exists?)

**bridge-bot** 07:52
<ulerdogan> Is this work not enough to render?
https://github.com/ethereum/RIPs/pull/17 (re @CarlBeek: There is not, need to do a bunch of work to make RIPs into a site, even ercs.ethereum.org doesn't really work. since the EIPs/ERCs split the site(s) need some work)

**bridge-bot** 07:54
<CarlBeek> i’ll dm not to blow up this channel (re @ulerdogan: Is this work not enough to render?
https://github.com/ethereum/RIPs/pull/17)


### 2024-05-20

**bridge-bot** 01:14
<dcposch> I did some digging.

7212 (both EIP and RIP) originally specified a 32byte return value. Implementations differed, some returning *empty data* for invalid signatures. This is now live on Polygon. The spec was updated retroactively to match the deployed implementation.

It's not a huge deal, but it is unfortunate, since it means there can't be a clean fallback: (invalid signature) is now indistinguishable from (7212 not deployed). In both cases, you get a successful call returning no data.

Lastly, (mark Final) > (deploy to mainnet) > (retroactively update spec) is a bad precedent for the very first RIP.

This is not a criticism of Ulas/Clave—congratulations on getting it to the finish line—but I think the RIP process could use improvement.

Details here:
https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789/96 (re @ulerdogan: The spec has not changed, just changed to address misunderstandings. It's aligned with chain implementation.)

**bridge-bot** 01:18
<jessepollak> cc @rbayardo (re @dcposch: I did some digging.

7212 (both EIP and RIP) originally specified a 32byte return value. Implementations differed, some returning *empty data* for invalid signatures. This is now live on Polygon. The spec was updated retroactively to match the deployed implementation.

It's not a huge deal, but it is unfortunate, since it means there can't be a clean fallback: (invalid signature) is now indistinguishable from (7212 not deployed). In both cases, you get a successful call returning no data.

Lastly, (mark Final) > (deploy to mainnet) > (retroactively update spec) is a bad precedent for the very first RIP.

This is not a criticism of Ulas/Clave—congratulations on getting it to the finish line—but I think the RIP process could use improvement.

Details here:
https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789/96)

**bridge-bot** 01:58
<rbayardo> This does seem unfortunate (re: fallback issue with 7212). It's not too bad for an L2 to hard fork to update a previous deploy (Base did it for the universal deployer) if we do want to change this.

**bridge-bot** 06:58
<eliastzr> What did Base do specifically for the universal deployer? (re @rbayardo: This does seem unfortunate (re: fallback issue with 7212). It's not too bad for an L2 to hard fork to update a previous deploy (Base did it for the universal deployer) if we do want to change this.)

**bridge-bot** 12:17
<jdetychey> I was reading through the cross shard communication related research posts here and there

**bridge-bot** 12:17
<jdetychey> and it the "YANK" opcode

**bridge-bot** 12:18
<jdetychey> came out as something we could reconsider for rollup improvements

**bridge-bot** 12:19
<jdetychey> instead of shard-ID using chain-ID for example (although chain-IDs are not well defined)

**bridge-bot** 12:19
<jdetychey> throwback from 2018 (https://ethresear.ch/t/cross-shard-contract-yanking/1450 )

**bridge-bot** 12:20
<jdetychey> has anyone had a look at this (in the context of facilitating cross layer contract state synchronization and cross layer communications) ?

**bridge-bot** 12:22
<vb271828> have you guys talked about multidimensional gas recently?

**bridge-bot** 12:22
<vb271828> https://github.com/ethereum/EIPs/blob/4020064d72da32adc691cf1906f466a2c03b00f5/EIPS/eip-7706.md

**bridge-bot** 12:22
<vb271828> I know this has been a topic of interest for a while, because rollups have to do 2D gas for calldata anyway

**bridge-bot** 12:22
<vb271828> above is an EIP for one way to implement it

**bridge-bot** 15:18
<pgebheim> Bad precedent maybe but also possible for us to fix methinks (re @dcposch: I did some digging.

7212 (both EIP and RIP) originally specified a 32byte return value. Implementations differed, some returning *empty data* for invalid signatures. This is now live on Polygon. The spec was updated retroactively to match the deployed implementation.

It's not a huge deal, but it is unfortunate, since it means there can't be a clean fallback: (invalid signature) is now indistinguishable from (7212 not deployed). In both cases, you get a successful call returning no data.

Lastly, (mark Final) > (deploy to mainnet) > (retroactively update spec) is a bad precedent for the very first RIP.

This is not a criticism of Ulas/Clave—congratulations on getting it to the finish line—but I think the RIP process could use improvement.

Details here:
https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789/96)

**bridge-bot** 16:24
<rbayardo> See https://blog.oplabs.co/canyon-hardfork/
Section about the create2Deployer.  It was unable to deploy at the appropriate address on Base because the dev didn't realize bridging funds to the account on Base would increment the nonce, hence making it active in a hardfork. (re @eliastzr: What did Base do specifically for the universal deployer?)

**bridge-bot** 16:45
<stanbreadless> This is actually the same implementation as on zkSync in the upcoming upgrade, when we reached out to the EIP team in March we were told to never return 0 in any case (i.e. either empty result or bytes32(1)). I believe this is how the example geth implementation worked (re @dcposch: I did some digging.

7212 (both EIP and RIP) originally specified a 32byte return value. Implementations differed, some returning *empty data* for invalid signatures. This is now live on Polygon. The spec was updated retroactively to match the deployed implementation.

It's not a huge deal, but it is unfortunate, since it means there can't be a clean fallback: (invalid signature) is now indistinguishable from (7212 not deployed). In both cases, you get a successful call returning no data.

Lastly, (mark Final) > (deploy to mainnet) > (retroactively update spec) is a bad precedent for the very first RIP.

This is not a criticism of Ulas/Clave—congratulations on getting it to the finish line—but I think the RIP process could use improvement.

Details here:
https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789/96)

**bridge-bot** 16:48
<ulerdogan> Current RIP version is the expected stage/implementation by all rollups which is also discussed in Rollcalls. I don't think it's been changed retroactively to adapt Polygon. (re @stanbreadless: This is actually the same implementation as on zkSync in the upcoming upgrade, when we reached out to the EIP team in March we were told to never return 0 in any case (i.e. either empty result or bytes32(1)). I believe this is how the example geth implementation worked)

**bridge-bot** 16:48
<ulerdogan> If the community thinks it's wrong and should return 0 and 1, it should be a new RIP to change the specs.

**bridge-bot** 16:49
<ulerdogan> Also, a precompile registry has been discussed here before to differentiate implementations.

**bridge-bot** 18:39
<dcposch> I don't think it's been changed retroactively to adapt Polygon.
in March we were told to never return 0 in any case (i.e. either empty result or bytes32(1))
I understand this was decided earlier and discussed on RollCalls, but it wasn't actually updated in the RIP until April 25. I linked to the PR.

It's OK--it's shipped, and I don't think it's worth changing.

The lack of clean fallback is not disastrous because luckily, fallback is still possible in the common case: a _valid_ signature can be verified by precompile > fallback to EVM smoothly on non-7212 chains. The problem just renders the precompile moot for _invalid_ signatures, which are rarely onchain. It's also not a security issue, as far as I can tell.

I do think it's worth coming up with a better process going forward.

I'd like to see future RIPs have a machine-readable spec or test of some kind that client implementations can be validated against. Curious to hear people's ideas.

**bridge-bot** 18:47
<rjected> One thing I see missing in too many EIPs is test vectors, so bringing the bar higher w.r.t. tests in RIPs would be a great outcome of this

**bridge-bot** 18:49
<rjected> Machine readable specs, to me, seems like overengineering in the existence of tests. The main goal of a spec is to be unambiguous (in words) and allow the reader to very easily understand how to create an implementation that matches the spec.

**bridge-bot** 18:50
<eliastzr> What is a machine readable specs? Just a fork of EELS no? 
https://github.com/ethereum/execution-specs

**bridge-bot** 18:55
<rjected> I mean, sort of? No new "spec infrastructure" needs to be created is my main point - authors of RIPs / EIPs should focus on writing quality and creating comprehensive test vectors that do things like:
* test important spec details, for example any detail that would warrant a `NB: ` comment
* test edge cases
* common cases, etc.
* or even a reference implementation (this is eels essentially)

once this bar is met for existing specs, then maybe ppl can start thinking about more complex tools

**bridge-bot** 18:58
<rjected> Not that this isn't encouraged already, 7212 was pretty good on this front actually

**bridge-bot** 18:58
<eliastzr> But then they need to develop the client update that allows to run the test? (re @rjected: I mean, sort of? No new "spec infrastructure" needs to be created is my main point - authors of RIPs / EIPs should focus on writing quality and creating comprehensive test vectors that do things like:
* test important spec details, for example any detail that would warrant a NB:  comment
* test edge cases
* common cases, etc.
* or even a reference implementation (this is eels essentially)

once this bar is met for existing specs, then maybe ppl can start thinking about more complex tools)

**bridge-bot** 18:58
<SamWilsn> That's where EELS comes in

**bridge-bot** 18:58
<SamWilsn> We're super easy to prototype in


### 2024-05-21

**bridge-bot** 02:04
<iamchaals> Agreed - and the absence of tests seems like correspondingly under-engineering. (Testing is hard, and making tests is really hard work, but it leads pretty quickly to better quality specs and implementations when done thoughtfully) (re @rjected: Machine readable specs, to me, seems like overengineering in the existence of tests. The main goal of a spec is to be unambiguous (in words) and allow the reader to very easily understand how to create an implementation that matches the spec.)

**bridge-bot** 04:10
<francksyd> Alternatively, there is a proved, formal, executable spec for the EVM: https://github.com/Consensys/evm-dafny (re @eliastzr: What is a machine readable specs? Just a fork of EELS no? 
https://github.com/ethereum/execution-specs)


### 2024-05-29

**bridge-bot** 06:15
<Highlander1969> No L2 Standards WG call tomorrow due to Consensus.


### 2024-06-02

**bridge-bot** 07:03
<vb271828> Have these been discussions about adopting https://eips.ethereum.org/EIPS/eip-7667 on L2s?

**bridge-bot** 13:34
<eliastzr> I don’t recall being part of a conversation about this in roll call but from the point of view of Kakarot or other zkevms I think it’d be a good RIP to push (re @vb271828: Have these been discussions about adopting https://eips.ethereum.org/EIPS/eip-7667 on L2s?)

**bridge-bot** 14:08
<MauroT> Is the cost of running the l2 mainly proving ? Do we have any predictions with circle starks now that they can hash very cheaply ?

Increasing hashes cost will increase more the verification of hashed based snarks, fiat shamir, and acceding to merklerized public inputs. It also tilts more the balance in favor of groth16 wrappers, which adds computational overhead.


### 2024-06-03

**bridge-bot** 16:35
<MMJahanara> The general direction of the EIP makes perfect sense to me! Is it actively being considered for L1?

The only part that seems a bit uncertain to me is the 10x factor. Why not 5x or 20x? Especially since the cost would vary for each proof system. A multi-dimensional fee market, which charges a proof fee per opcode proportional to the number of constraints it costs (or rows in the constraint table), would be more accommodating of different proof systems. (re @vb271828: Have these been discussions about adopting https://eips.ethereum.org/EIPS/eip-7667 on L2s?)

**bridge-bot** 16:38
<eliastzr> It’d be interesting to transform this EIP into an RIP and ship it to ZK-Rollups first? (re @MMJahanara: The general direction of the EIP makes perfect sense to me! Is it actively being considered for L1?

The only part that seems a bit uncertain to me is the 10x factor. Why not 5x or 20x? Especially since the cost would vary for each proof system. A multi-dimensional fee market, which charges a proof fee per opcode proportional to the number of constraints it costs (or rows in the constraint table), would be more accommodating of different proof systems.)

**bridge-bot** 16:39
<mratsim> type 2~3~4 zk rollups already reprice hash functions, and type 1 cannot reprice them (re @eliastzr: It’d be interesting to transform this EIP into an RIP and ship it to ZK-Rollups first?)

**bridge-bot** 16:43
<eliastzr> might as well make it more standard 
scroll just censors keccak after a certain threshold per block,
kakarot missprices keccak (same pricing as l1) (re @mratsim: type 2~3~4 zk rollups already reprice hash functions, and type 1 cannot reprice them)

**bridge-bot** 16:44
<vb271828> yeah this is why I care about this, it feels like zkrollups are all using these incredibly ugly and harmful tricks to get around what is ultimately just an opcode mispricing problem

**bridge-bot** 16:45
<vb271828> So I started asking around for some concrete numbers about a month ago, this is what I have so far:

https://notes.ethereum.org/@vbuterin/evm_vs_keccak_benchmarks (re @MMJahanara: The general direction of the EIP makes perfect sense to me! Is it actively being considered for L1?

The only part that seems a bit uncertain to me is the 10x factor. Why not 5x or 20x? Especially since the cost would vary for each proof system. A multi-dimensional fee market, which charges a proof fee per opcode proportional to the number of constraints it costs (or rows in the constraint table), would be more accommodating of different proof systems.)

**bridge-bot** 16:46
<vb271828> Honestly, the 10x was a bit of a placeholder; it's the most by which you can bump up the price without increasing the cost of some critical stuff (eg. merkle branch verifications) by more than 2x

**bridge-bot** 16:47
<vb271828> but this is very rough, it could be improved a lot if we really took the benchmarking effort seriously (re @vb271828: So I started asking around for some concrete numbers about a month ago, this is what I have so far:

https://notes.ethereum.org/@vbuterin/evm_vs_keccak_benchmarks)

**bridge-bot** 16:47
<vb271828> which I think we should

**bridge-bot** 17:34
<RenoRen79> Very interesting, we really need those benchmarks. But i don't understand the ratios computed

Linea: 30us per gas = 30K gas/sec
kakarot 20 min for 4M = 3K gas/sec, why the displayed ratio is greater for linea (smaller=better).

A ratio on proving is given here at 12m30s
https://youtu.be/_eha0QqAbIA?si=rJ4iUBdi06CaNKEV (https://youtu.be/_eha0QqAbIA?si=rJ4iUBdi06CaNKEV) (re @vb271828: So I started asking around for some concrete numbers about a month ago, this is what I have so far:

https://notes.ethereum.org/@vbuterin/evm_vs_keccak_benchmarks)

**bridge-bot** 17:35
<RenoRen79> The speaker also states that risc0 last results is 25K, thus 20% better than S2

**bridge-bot** 17:36
<RenoRen79> It would be really helpfull for crosschain developpers to have a reference benchmarks (maybe initiated by the EF as impartial).

**bridge-bot** 18:11
<vb271828> the ratios are (N gas of keccak) / (N avg gas)

**bridge-bot** 18:11
<vb271828> the point is to compare keccak vs avg gas within each zkevm

**bridge-bot** 18:11
<vb271828> without even trying to compare zkevms against each other

**bridge-bot** 19:37
<MauroT> I think we should be able to measure the numbers with a Devnet of Era and SP1 Reth. I'll see how to run everything, try to bench, and come back. If non EVMs are also interested we could also check with that ones. (re @vb271828: So I started asking around for some concrete numbers about a month ago, this is what I have so far:

https://notes.ethereum.org/@vbuterin/evm_vs_keccak_benchmarks)

**bridge-bot** 19:39
<eliastzr> As soon as Stone and later Stwo is easily runnable in a docker on Kakarot I’d be happy to contribute to the open benchmark effort (re @MauroT: I think we should be able to measure the numbers with a Devnet of Era and SP1 Reth. I'll see how to run everything, try to bench, and come back. If non EVMs are also interested we could also check with that ones.)

**bridge-bot** 20:51
<tyneslol> If L1 adopted it we would certainly adopt it in the OP Stack but premature to think about it otherwise. We are working towards zk proving our fault proof but realistically it will be awhile (re @vb271828: Have these been discussions about adopting https://eips.ethereum.org/EIPS/eip-7667 on L2s?)

**bridge-bot** 23:11
<gakonst> How does OP Stack in general think of not-L1 adopted EIPs, for example EOF? (re @tyneslol: If L1 adopted it we would certainly adopt it in the OP Stack but premature to think about it otherwise. We are working towards zk proving our fault proof but realistically it will be awhile)


### 2024-06-04

**bridge-bot** 00:33
<tyneslol> Maybe a better way to frame it is there is the OP Stack and then there is OP Mainnet. I'm very into the idea of the OP Stack including not L1 adopted EIPs given it doesn't result in a ton of technical debt. Reth ExEx is great for this. Adding not L1 adopted EIPs to OP Mainnet likely won't happen anytime soon given there are higher priorities like Stage 1 + 2. We are adopting RIP 7272 but the scope was small and it was already implemented (re @gakonst: How does OP Stack in general think of not-L1 adopted EIPs, for example EOF?)

**bridge-bot** 03:31
<gakonst> in practice would upstream OP Stack merge code that won't make it to OP Mainnet from a third party? Always using eof as the example of an EIP where people are saying "L2 should innovate" and I'm saying "It won't unless L1 given their priorities" (re @tyneslol: Maybe a better way to frame it is there is the OP Stack and then there is OP Mainnet. I'm very into the idea of the OP Stack including not L1 adopted EIPs given it doesn't result in a ton of technical debt. Reth ExEx is great for this. Adding not L1 adopted EIPs to OP Mainnet likely won't happen anytime soon given there are higher priorities like Stage 1 + 2. We are adopting RIP 7272 but the scope was small and it was already implemented)

**daniellehrner** 09:17
IMO one of the main problem with RIPs is that most (all?) tooling providers will only add support for EIPs that are on mainnet. Taking EOF as example, the Solidity team stated that it will only merge their EOF branch into main if it's added to mainnet.

Not sure how support for 7272 will be added, if it's  done via a forked version of Solidity or simply by using assembly code. If a Solidity fork is used the EOF branch could be added as well. But that's a DX nightmare, because one would need different Solidity versions for mainnet and L2s.

**bridge-bot** 09:17
<vb271828> ok I see, so the problem is basically that the RIP process has still not come close to achieving its goal of legitimizing EVM-on-L2s to easily diverge from EVM on L1

**daniellehrner** 09:20
The wallet providers said the same for 3047 / 7702. If it's not on mainnet they will not allocate resources to work on it. Not sure how to overcome that. Right now it looks we have to wait until most activity is on L2s and mainnet becomes less important for user interactions, but this could take years...

**bridge-bot** 09:20
<eliastzr> i think it’s a hard task, since the strength of the ethereum ecosystem lies partially in its compatibility across environments and absence of fragmentation 
we must be sure every RIP that increases fragmentation is “worth it” (re @vb271828: ok I see, so the problem is basically that the RIP process has still not come close to achieving its goal of legitimizing EVM-on-L2s to easily diverge from EVM on L1)

**bridge-bot** 09:21
<vb271828> Gas increases and precompiles feel like the easiest possible thing to allow to diverge

**bridge-bot** 09:21
<eliastzr> yes i agree (re @vb271828: Gas increases and precompiles feel like the easiest possible thing to allow to diverge)

**bridge-bot** 09:21
<vb271828> There are *way* more harmful instances of fragmentation that are already live, eg. some L2s having versions of account abstraction that are incompatible with 4337

**bridge-bot** 09:21
<eliastzr> erc, precompile, gas repricing, early adoption of eips

**bridge-bot** 09:22
<eliastzr> harder ones but interesting: new tx types because they require wallets to follow

**bridge-bot** 09:23
<vb271828> right

**bridge-bot** 09:23
<vb271828> https://eips.ethereum.org/EIPS/eip-7706 maybe

**bridge-bot** 09:23
<vb271828> Because right now L2s have big problems dealing with calldata pricing, and while this EIP originally had a different purpose, it's ideal for simplifying that whole situation

**bridge-bot** 09:24
<vb271828> like, if L1 adopts 7706, rollups would have to adopt a different version of 7706 anyway, because it doesn't make sense for them to have internal calldata pricing, they should just read and reuse the calldata pricing of L1

**bridge-bot** 09:25
<vb271828> So, 7212 was meant to be a testcase RIP, to get the wheels in motion on legitimizing L2s and ethereum having different standards

**bridge-bot** 09:25
<eliastzr> depends if they use state diffs no? (re @vb271828: like, if L1 adopts 7706, rollups would have to adopt a different version of 7706 anyway, because it doesn't make sense for them to have internal calldata pricing, they should just read and reuse the calldata pricing of L1)

**bridge-bot** 09:25
<vb271828> ah fair! though in that case you ultimately want a dimension for state read/write gas that tracks L1 😝 (re @eliastzr: depends if they use state diffs no?)

**bridge-bot** 09:26
<vb271828> So maybe it's worth exploring what has been failing there so far, and how we can fix that? (re @vb271828: So, 7212 was meant to be a testcase RIP, to get the wheels in motion on legitimizing L2s and ethereum having different standards)

**bridge-bot** 09:26
<vb271828> also, perhaps if we add hash precompile repricing, that creates more incentive for L2s to care?

**bridge-bot** 09:33
<adietrichs> my take: For now, RIPs are fundamentally blocked by missing L2 client support (as in, most L2s use geth, and geth has made it very clear that it will continue to exclusively target and support L1). We are exploring ways to unblock this, and will present them soon.

In the meantime, the only RIPs that can realistically be shipped are ones that have minimal implementation overhead, like 7212. But those are not enough to establish RIPs as a category to pay attention to, or some sort of "common core" L2 EVM (as in, L1 EVM extended by some common core set of RIPs) as worth targeting separately for tooling.

I am not overly worried that tooling support would remain an issue once we start to enable more RIP shipping velocity. L2s by now have a substantial enough share of the overall Ethereum userbase to warrant such support.

**bridge-bot** 09:35
<mratsim> for legitimacy, you also need to track RIP impl state, for example for 7212 you need to hunt for announcements in social media / generic cryptonews and DAO votes. (re @adietrichs: my take: For now, RIPs are fundamentally blocked by missing L2 client support (as in, most L2s use geth, and geth has made it very clear that it will continue to exclusively target and support L1). We are exploring ways to unblock this, and will present them soon.

In the meantime, the only RIPs that can realistically be shipped are ones that have minimal implementation overhead, like 7212. But those are not enough to establish RIPs as a category to pay attention to, or some sort of "common core" L2 EVM (as in, L1 EVM extended by some common core set of RIPs) as worth targeting separately for tooling.

I am not overly worried that tooling support would remain an issue once we start to enable more RIP shipping velocity. L2s by now have a substantial enough share of the overall Ethereum userbase to warrant such support.)

**bridge-bot** 09:48
<eliastzr> maybe ecosystem support for https://www.rollup.codes/
and impeccable maintenance (re @mratsim: for legitimacy, you also need to track RIP impl state, for example for 7212 you need to hunt for announcements in social media / generic cryptonews and DAO votes.)

**bridge-bot** 11:15
<eliastzr> Another hardship we’ve experienced is the lack of easy integration with the global test suite:

- simple example, adding RIP-7212 broke some EF executions test (which had EOAs or SCs at 0x100), we had to make a few changes on the ef tests repo 
- another example, gas pricing has ramifications in many tests (since gas opcodes are used in some tests as addition or compute inputs) 

since ef tests runs in CI, adding a RIP that adds precompile or gas difference requires a modification in official test vectors;
luckily this is becoming increasingly very easy thanks to EF effort (with python rewrite of test framework) (re @adietrichs: my take: For now, RIPs are fundamentally blocked by missing L2 client support (as in, most L2s use geth, and geth has made it very clear that it will continue to exclusively target and support L1). We are exploring ways to unblock this, and will present them soon.

In the meantime, the only RIPs that can realistically be shipped are ones that have minimal implementation overhead, like 7212. But those are not enough to establish RIPs as a category to pay attention to, or some sort of "common core" L2 EVM (as in, L1 EVM extended by some common core set of RIPs) as worth targeting separately for tooling.

I am not overly worried that tooling support would remain an issue once we start to enable more RIP shipping velocity. L2s by now have a substantial enough share of the overall Ethereum userbase to warrant such support.)

**bridge-bot** 12:02
<thegaram33> I'm curious how Reth ExEx makes this easier. is it just that it provides a convenient framework for modifying/extending OP Stack? (re @tyneslol: Maybe a better way to frame it is there is the OP Stack and then there is OP Mainnet. I'm very into the idea of the OP Stack including not L1 adopted EIPs given it doesn't result in a ton of technical debt. Reth ExEx is great for this. Adding not L1 adopted EIPs to OP Mainnet likely won't happen anytime soon given there are higher priorities like Stage 1 + 2. We are adopting RIP 7272 but the scope was small and it was already implemented)

**bridge-bot** 15:56
<tyneslol> Reth ExEx gives an API for building a full node where you can decorate it with new functionality. You import reth as a library and then can hook directly into things like the rpc to add new endpoints or the evm to add new precompiles/opcodes. The idea is to remove the need to maintain a fork of a client and instead maintain an ExEx (re @thegaram33: I'm curious how Reth ExEx makes this easier. is it just that it provides a convenient framework for modifying/extending OP Stack?)

**bridge-bot** 15:58
<tyneslol> This is useful because it allows devs to experiment with new features without adding tech debt to the main codebase

**bridge-bot** 18:19
<Gregthegreek> this is not as hard as most make it out to seem tbh (re @eliastzr: harder ones but interesting: new tx types because they require wallets to follow)

**bridge-bot** 18:20
<Gregthegreek> wallet space is highly competitive and most teams are willing to prioritize getting an edge on everyon else.

**bridge-bot** 18:22
<Gregthegreek> would be really nice to have non k based signatures expand the tx type space. Pretty low hanigng fruit for getting some wider compatibility of alternative signers and help push the AA roadmap along

**bridge-bot** 19:21
<eliastzr> fair, but you’ll need to change SDKs, frontend libraries, wallets, and a lot of test data?

whereas you can play around with it with 4337 (re @Gregthegreek: this is not as hard as most make it out to seem tbh)

**bridge-bot** 19:33
<tyneslol> This is a tradeoff that takes on tech debt for growth (re @Gregthegreek: would be really nice to have non k based signatures expand the tx type space. Pretty low hanigng fruit for getting some wider compatibility of alternative signers and help push the AA roadmap along)


### 2024-06-05

**bridge-bot** 13:59
<Gregthegreek> its not massive tech debt unless its moon math (speaking from the discussions back in the day about supporting BLS) (re @tyneslol: This is a tradeoff that takes on tech debt for growth)


### 2024-06-10

**bridge-bot** 23:48
<CarlBeek> I've decided to cancel Wednesday's RollCall. It's not worth having a call with no urgent topics to discuss, we can handle everything here async or in the next one.


### 2024-06-11

**bridge-bot** 20:31
<zombiwagen90210> @dankrad @justindrake @vb271828 <@552133098075193354> 
https://x.com/dani_who_daniel/status/1800623974340005982

**bridge-bot** 20:32
<zombiwagen90210> TLDR: I was able to deploy a contract to an EOA which had funds and transaction history before.

**bridge-bot** 20:32
<zombiwagen90210> I know the EIP-3607 is trying to avoid the other way around (not allow the TXN if the tx.origin has code), but what is mitigating this ?

**bridge-bot** 20:33
<eliastzr> How so? Randomly deployed to an existing eoa address by chance? (re @zombiwagen90210: TLDR: I was able to deploy a contract to an EOA which had funds and transaction history before.)

**bridge-bot** 20:33
<zombiwagen90210> If i understood correctly it shall be so rare, that we should not even find this.

**bridge-bot** 20:33
<zombiwagen90210> Correct. Full randomly. (re @eliastzr: How so? Randomly deployed to an existing eoa address by chance?)

**bridge-bot** 20:33
<zombiwagen90210> I'm happy to give more details, but maybe first to a reduced set of people - to make sure i'm right. Currently shared with @Brechtp , he is looking at it.

**bridge-bot** 20:35
<ulerdogan> Interesting! As you said, can you share the address by dm? (re @zombiwagen90210: @dankrad @justindrake @vb271828 <@552133098075193354> 
https://x.com/dani_who_daniel/status/1800623974340005982)

**bridge-bot** 20:35
<timbeiko> DMing you (re @zombiwagen90210: I'm happy to give more details, but maybe first to a reduced set of people - to make sure i'm right. Currently shared with @Brechtp , he is looking at it.)

**bridge-bot** 20:37
<shemnon> Confirmation of the technique would be useful, but I understand if you want to keep it limited disclosure.  Was this a create transaction, a CREATE opcode call, or a CREATE2 opcode call?

**bridge-bot** 20:37
<eliastzr> https://github.com/ethereum/execution-specs/blob/master/src/ethereum/shanghai/vm/interpreter.py#L108 (re @zombiwagen90210: TLDR: I was able to deploy a contract to an EOA which had funds and transaction history before.)

**bridge-bot** 20:38
<eliastzr> https://github.com/ethereum/execution-specs/blob/master/src/ethereum/shanghai/vm/instructions/system.py#L103

**bridge-bot** 20:38
<zombiwagen90210> not going to disclose for now. (re @shemnon: Confirmation of the technique would be useful, but I understand if you want to keep it limited disclosure.  Was this a create transaction, a CREATE opcode call, or a CREATE2 opcode call?)

**bridge-bot** 20:38
<zombiwagen90210> First let us clarify if i'm not an absolute idiot.

**bridge-bot** 20:38
<eliastzr> Normally your deployment should revert if the target address has nonce > 0 afaik 
Linked the EELS above ^

**bridge-bot** 20:40
<shemnon> Honestly just tripping the condition in this part of the spec is interesting.

**bridge-bot** 20:40
<eliastzr> tripping? (re @shemnon: Honestly just tripping the condition in this part of the spec is interesting.)

**bridge-bot** 20:41
<dankrad> This should be extremely unlikely

**bridge-bot** 20:42
<shemnon> Tripping, like it's a safety wire in an alarm.  Extremely unlikely by design, but with guards in place just in case.  Glad we have them.

**bridge-bot** 20:42
<eliastzr> Deploy in which network though? If a network implements the spec it should have reverted since for create, create2 and create tx, if your eoa has nonce > 0 it counts as collision (re @zombiwagen90210: TLDR: I was able to deploy a contract to an EOA which had funds and transaction history before.)

**bridge-bot** 20:44
<ramoncanales> Probably stupid question, but did the address have actual outgoing txs, or only incoming ones? (re @zombiwagen90210: TLDR: I was able to deploy a contract to an EOA which had funds and transaction history before.)

**bridge-bot** 20:45
<dankrad> yeah do you have the private key to that address?

**bridge-bot** 20:46
<dankrad> otherwise this is just counterfactual contract creation. no EOA collision

**bridge-bot** 20:48
<zombiwagen90210> ah yeah, great question. Only incoming ! (re @ramoncanales: Probably stupid question, but did the address have actual outgoing txs, or only incoming ones?)

**bridge-bot** 20:48
<ramoncanales> Not a problem then :)

**bridge-bot** 20:48
<zombiwagen90210> cool cool ! all good then 🙂 (re @dankrad: otherwise this is just counterfactual contract creation. no EOA collision)

**bridge-bot** 20:48
<zombiwagen90210>
[attachment: tom-and-jerry-tom-the-cat.mp4]

**bridge-bot** 21:13
<zombiwagen90210> Still bugs my head, how easy would it be to scan for “incoming txn only” addresses and deploy a contract with withdraw functionality ? Simply just machinate my salt/rand generation ? (re @ramoncanales: Not a problem then :))

**bridge-bot** 21:14
<eliastzr> Well you’re only supposed to send tokens or coins to an address you trust / control (re @zombiwagen90210: Still bugs my head, how easy would it be to scan for “incoming txn only” addresses and deploy a contract with withdraw functionality ? Simply just machinate my salt/rand generation ?)

**bridge-bot** 21:18
<zombiwagen90210> Some exchanges also generate deposit only addresses. Which could result in the above scenario, no? (re @eliastzr: Well you’re only supposed to send tokens or coins to an address you trust / control)

**bridge-bot** 21:20
<eliastzr> But I think they need to control these addresses for eventual withdrawal? Otherwise it’s either lost forever or, they know how to deploy a contract at this address in the future to withdraw (re @zombiwagen90210: Some exchanges also generate deposit only addresses. Which could result in the above scenario, no?)

**bridge-bot** 21:21
<zombiwagen90210> In an ideal case yes. But i’m not 100% sure about the latter part… :) anyways, good that it is not a direct vulnerability, but def. an attack surface. (re @eliastzr: But I think they need to control these addresses for eventual withdrawal? Otherwise it’s either lost forever or, they know how to deploy a contract at this address in the future to withdraw)

**bridge-bot** 21:21
<eliastzr> How is it an attack surface? (re @zombiwagen90210: In an ideal case yes. But i’m not 100% sure about the latter part… :) anyways, good that it is not a direct vulnerability, but def. an attack surface.)

**bridge-bot** 21:21
<zombiwagen90210> I just need to figure out why/how my rand resulted in this

**bridge-bot** 21:22
<eliastzr> Was it with create2? (re @zombiwagen90210: I just need to figure out why/how my rand resulted in this)

**bridge-bot** 21:22
<zombiwagen90210> Maybe i’m misunderstanding it, but one simply can search for addresses via different apis, and find an address which has incoming only TXNs, with funds, then trying to deploy a contract on it. (re @eliastzr: How is it an attack surface?)

**bridge-bot** 21:24
<shemnon> salt is uint256, it's the same brute-force attack surface as any other method.  Searching uint256 is not achievable with current hardware.  Maybe quantum can hose us.

**bridge-bot** 21:24
<zombiwagen90210> Create (re @eliastzr: Was it with create2?)

**bridge-bot** 21:24
<shemnon> Just as likely to guess the private key, size wise.

**bridge-bot** 21:25
<eliastzr> https://github.com/ethereum/execution-specs/blob/master/src/ethereum/shanghai/utils/address.py

this amounts to what is said ^ (re @zombiwagen90210: Create)

**bridge-bot** 21:25
<zombiwagen90210> Ok so it was fully coincidence, even if i tried / searched for it , would not have landed me such easily. Thanks!

**bridge-bot** 21:26
<eliastzr> Create means the address is computed using the deployer address and their nonce, is it possible that your redeployed a factory and used create for the first time on a new evm chain? (re @zombiwagen90210: Ok so it was fully coincidence, even if i tried / searched for it , would not have landed me such easily. Thanks!)

**bridge-bot** 21:27
<eliastzr> Anyway sorry for length of messages this is likely not the right chat for this! Gn

**bridge-bot** 21:28
<zombiwagen90210> Nah! Thanks for the infos! We can keep it “offline” , i’m also interested figuring it out how i landed on this address. (re @eliastzr: Anyway sorry for length of messages this is likely not the right chat for this! Gn)


### 2024-06-12

**bridge-bot** 10:51
<eliastzr> Participating in preconfirmation conversations at Zuberlin,
Question to rollups that perform preconfs, afaik Arbitrum and Optimism? 
Is there documentation on those preconfs?

Here in the current L2 meta, preconf is the ability for a centralized sequencer to “promise” a holder that their tx will be included as soon as possible, thus providing subsecond ux feedback instead of ~2 seconds response (== OP block time)

**bridge-bot** 11:31
<EdFelten> In Arbitrum, the sequencer publishes a real-time feed which is a public promise of which transactions will be included and in which order.

**bridge-bot** 11:36
<hkalodner> It doesn’t provide anything faster than the block time. Blocks themselves are issued as pre confirmations when you see them as opposed to waiting for a batch containing those blocks to be posted to Ethereum which takes minutes to accumulate enough transactions to amortize over fixed costs

**bridge-bot** 11:37
<EdFelten> The block time in Arbitrum is typically 250 milliseconds.

**bridge-bot** 11:44
<Florian_Huc> Hi uh

**bridge-bot** 12:13
<eliastzr> Ok thanks!

**bridge-bot** 12:15
<eliastzr> So there are no actual “preconfs”, and transactions receipts are only emitted once the transactions are mined?

**bridge-bot** 12:49
<hkalodner> I haven't been too deeply in the pre-conf conversation, but are L2 blocks issued before they've been included in an L1 block not considered pre-confs? But yeah, there's no ordering commitments made before blocks are produced, it's just that the blocks that are produced are dependent on trusting the sequencer until they've been posted to ethereum

**bridge-bot** 12:55
<stonecoldpat> I’m having same debate online lol. 

It feels like “preconf” is a type of signed receipt from the Sequencer which promises a transaction will be included otherwise they get slashed? An accountability gadget. 

Would be nice if someone can confirm if this is what people mean by preconf.

**bridge-bot** 13:00
<Florian_Huc> I also feel it is somewhat equivalent functionalities. In one case preconf is done by a single sequencer and backed by the reputation/stake of this sequencer, and on the other case it's backed by the nodes participating in the consensus to build the block.

**bridge-bot** 13:03
<eliastzr> I confirm (re @stonecoldpat: I’m having same debate online lol. 

It feels like “preconf” is a type of signed receipt from the Sequencer which promises a transaction will be included otherwise they get slashed? An accountability gadget. 

Would be nice if someone can confirm if this is what people mean by preconf.)

**bridge-bot** 13:04
<eliastzr> This for instance exists on Starknet currently, blocks are around 5mns so this fast feedback to users is at the tx level (re @stonecoldpat: I’m having same debate online lol. 

It feels like “preconf” is a type of signed receipt from the Sequencer which promises a transaction will be included otherwise they get slashed? An accountability gadget. 

Would be nice if someone can confirm if this is what people mean by preconf.)

**bridge-bot** 13:04
<eliastzr> I think the main difference is that for Arbitrum, the block time being so short enables preconfs to be grouped at the block level

**bridge-bot** 13:04
<eliastzr> And are indistinguishable from soft finality of blocks?

**bridge-bot** 13:10
<hkalodner> Yeah there’s certainly different ways you can present the UX around transaction ordering commitments. At the security level it shouldn’t make any difference but at the user level it might be perceived differently or affect node operating costs

**bridge-bot** 13:10
<eliastzr> I think the main spirit is around UX and competing with fast blockchains
While safeguarding main values of Ethereum

**bridge-bot** 13:13
<tyneslol> OP Stack works by having a configurable key sign blocks before gossiping them across a p2p network for preconfs. We call these unsafe blocks and they represent a pinky promise that the same blocks will be published to the DA. The security model is based on reputation. We have thought of some ways to improve that but users have other things they care about more right now. Flashbots told us that preconfs have real economic security so sometimes we call them sequencer-confs (re @eliastzr: Participating in preconfirmation conversations at Zuberlin,
Question to rollups that perform preconfs, afaik Arbitrum and Optimism? 
Is there documentation on those preconfs?

Here in the current L2 meta, preconf is the ability for a centralized sequencer to “promise” a holder that their tx will be included as soon as possible, thus providing subsecond ux feedback instead of ~2 seconds response (== OP block time))

**bridge-bot** 13:15
<hkalodner> Absolutely. My point is just that what trust assumptions are being made is the important thing (re @eliastzr: I think the main spirit is around UX and competing with fast blockchains
While safeguarding main values of Ethereum)

**bridge-bot** 13:17
<eliastzr> Current systems: centralized preconfs, that are uncollateralized (except by reputation)

Governance goal: decentralized and collateralised preconfs

**bridge-bot** 13:17
<eliastzr> But those block preconfs are bounded by block time (re @tyneslol: OP Stack works by having a configurable key sign blocks before gossiping them across a p2p network for preconfs. We call these unsafe blocks and they represent a pinky promise that the same blocks will be published to the DA. The security model is based on reputation. We have thought of some ways to improve that but users have other things they care about more right now. Flashbots told us that preconfs have real economic security so sometimes we call them sequencer-confs)

**bridge-bot** 13:17
<eliastzr> Rollups like Kakarot that rely on state diffs have a direct incentive to lengthen block time and give tx preconfs

**bridge-bot** 13:20
<eliastzr> preconfs have more subtleties such as if you only care about being included or the resulting state root derived from your inclusion, which competes with PBS / builders mev

but it doesn’t matter for our conversation (re @eliastzr: Current systems: centralized preconfs, that are uncollateralized (except by reputation)

Governance goal: decentralized and collateralised preconfs)

**bridge-bot** 13:36
<EdFelten> Many rollups require the sequencer to include all valid transactions, so a mere promise of inclusion (without any promise about ordering) doesn't give any confidence beyond the default--either way, your transaction will be included if the sequencer is honest.

**bridge-bot** 13:37
<tyneslol> Ah yes, you are right. It's certainly possible to build it on the level of the transaction, which would ~require a first come first serve ordering policy if you want accuracy (re @eliastzr: But those block preconfs are bounded by block time)

**bridge-bot** 13:38
<stonecoldpat> I think the base case is simply: “it will be included in the next block*” and sequencer needs to make sure it doesn’t over extend its promise. ie block is full and it can’t be included. 

A nonce could be included in the receipt to provide first come first serve guarantees, but it’d rely on users to enforce that by showing two receipts with same nonce. (re @tyneslol: Ah yes, you are right. It's certainly possible to build it on the level of the transaction, which would ~require a first come first serve ordering policy if you want accuracy)

**bridge-bot** 13:42
<tyneslol> That's true, the preconf doesn't need to commit to the execution but it's def ideal that the preconf does so it's backwards compatible with all of the existing tooling out there that polls for a receipt (re @stonecoldpat: I think the base case is simply: “it will be included in the next block*” and sequencer needs to make sure it doesn’t over extend its promise. ie block is full and it can’t be included. 

A nonce could be included in the receipt to provide first come first serve guarantees, but it’d rely on users to enforce that by showing two receipts with same nonce.)

**bridge-bot** 13:52
<eliastzr> True, the user is already “entitled” to this treatment, but getting the “rollup centralized formal preconf” enable tooling compatibility (your metamask will ✅ in ~400ms regardless of whether the block time is 10s and the batch posting interval is 1 hour) (re @EdFelten: Many rollups require the sequencer to include all valid transactions, so a mere promise of inclusion (without any promise about ordering) doesn't give any confidence beyond the default--either way, your transaction will be included if the sequencer is honest.)

**bridge-bot** 13:54
<eliastzr> Regarding tx-level preconfs, I think it’s not so practical/compatible with tooling today and I’d love for it to become more compatible; to the best of my knowledge, many tools wait for new blocks to be mined to give the OK ✅ to users

This directly affects the UX on rollups that have longer block time (Kakarot has currently ~14s)

**bridge-bot** 13:56
<eliastzr> On Starknet the simple case is to say that a transaction is: pending & promised for inclusion | mined (successful or reverted) | rejected

whereas in EVM world there is no concept of “pending” from the tooling’s perspective (re @stonecoldpat: I think the base case is simply: “it will be included in the next block*” and sequencer needs to make sure it doesn’t over extend its promise. ie block is full and it can’t be included. 

A nonce could be included in the receipt to provide first come first serve guarantees, but it’d rely on users to enforce that by showing two receipts with same nonce.)


### 2024-06-18

**bridge-bot** 18:20
<drortirosh> why not? on ethereum, a tx is "pending" until mined (~12 sec for next block, or higher if prio is too low)
IIUC, on Starknet you get a promise for inclusion (from the sequencer) faster, but it will get commited to L1 later.
(and the same is true for arbitrum, etc). the difference is that the pending time doesn't depend on the user-supplied priority fee, but by the protocol's L1 schedule. ) (re @eliastzr: On Starknet the simple case is to say that a transaction is: pending & promised for inclusion | mined (successful or reverted) | rejected

whereas in EVM world there is no concept of “pending” from the tooling’s perspective)

**bridge-bot** 18:33
<eliastzr> i guess the important aspect is the ability for tools to give you a reasonable ✅ feedback in under a couple of seconds (re @drortirosh: why not? on ethereum, a tx is "pending" until mined (~12 sec for next block, or higher if prio is too low)
IIUC, on Starknet you get a promise for inclusion (from the sequencer) faster, but it will get commited to L1 later.
(and the same is true for arbitrum, etc). the difference is that the pending time doesn't depend on the user-supplied priority fee, but by the protocol's L1 schedule. ))

**bridge-bot** 20:04
<drortirosh> define "reasonable" ...
for normal use-cases, "received by node" is enough, and usually means it will get included.
but this is something you can't trust, so you do wait for mining, and in many cases, for multiple confirmations, against the less-likely reorgs.
with L2, there is an implicit trust on the sequencer. as long as you trust it, "pending" is strong enough, but if you're paranoid (or doing transactions with really high value), then you'd want to a higher confirmation (namely, inclusion on L1)
And if you're even more paranoid, you should also check the forced-inclusion mechanism of the chain, which bypasses the sequencer (AFAIK, only Arbitrum currently has one, but I might be wrong on that)
So your mileage on "reasonable" varies. (re @eliastzr: i guess the important aspect is the ability for tools to give you a reasonable ✅ feedback in under a couple of seconds)


### 2024-06-19

**bridge-bot** 08:24
<eliastzr> I think reasonable would be the ability for evm tooling to display these 3 states to users:
- trusted pending
- mined on l2 
- mined on l1 (+ no forced inclusion or l1 reorg) (re @drortirosh: define "reasonable" ...
for normal use-cases, "received by node" is enough, and usually means it will get included.
but this is something you can't trust, so you do wait for mining, and in many cases, for multiple confirmations, against the less-likely reorgs.
with L2, there is an implicit trust on the sequencer. as long as you trust it, "pending" is strong enough, but if you're paranoid (or doing transactions with really high value), then you'd want to a higher confirmation (namely, inclusion on L1)
And if you're even more paranoid, you should also check the forced-inclusion mechanism of the chain, which bypasses the sequencer (AFAIK, only Arbitrum currently has one, but I might be wrong on that)
So your mileage on "reasonable" varies.)

**bridge-bot** 08:54
<drortirosh> what's the difference between "mined on L2" and "trusted pending" ? (re @eliastzr: I think reasonable would be the ability for evm tooling to display these 3 states to users:
- trusted pending
- mined on l2 
- mined on l1 (+ no forced inclusion or l1 reorg))

**bridge-bot** 08:54
<eliastzr> Something that resembles this:
https://explorer.zksync.io/tx/0xbe8937c5f390aaf16f3f89a72809725813a48b3c8bf3d50cc2f16ea9b1e72536
[attachment: file_14.jpg]

**bridge-bot** 08:55
<eliastzr> Ah the difference is if the block time on L2 is 30s or 5mn (re @drortirosh: what's the difference between "mined on L2" and "trusted pending" ?)

**bridge-bot** 12:29
<eliastzr> I think wallets and block explorers should be able to convey similar levels of heuristics about a tx status (though block explorers display a lot more info)

Every rollup has on their block explorer some notion of soft finality vs. strong finality 

Maybe we could unite into an RIP and name those 3 to 4 states a tx goes through so wallets accurately help users navigate this security space (could simply end up being the color of the ✅)
Same for etherjs and similar tools that rely on logic such as block mining to confirm a tx 
(this also paves the way for supporting preconfs on L1) (re @drortirosh: define "reasonable" ...
for normal use-cases, "received by node" is enough, and usually means it will get included.
but this is something you can't trust, so you do wait for mining, and in many cases, for multiple confirmations, against the less-likely reorgs.
with L2, there is an implicit trust on the sequencer. as long as you trust it, "pending" is strong enough, but if you're paranoid (or doing transactions with really high value), then you'd want to a higher confirmation (namely, inclusion on L1)
And if you're even more paranoid, you should also check the forced-inclusion mechanism of the chain, which bypasses the sequencer (AFAIK, only Arbitrum currently has one, but I might be wrong on that)
So your mileage on "reasonable" varies.)


### 2024-06-20

**bridge-bot** 16:56
<thegaram33> anyone knows what's going on with blobs? blobscans hows 5k gwei base fee

**bridge-bot** 17:09
<justindrake> 5k gwei/blob is correct :) Price discovery, seemingly led by Arbitrum consuming many more blobs recently.
[attachment: file_15.jpg]

**bridge-bot** 17:10
<justindrake> Arbitrum in black at the bottom
[attachment: file_16.jpg]

**bridge-bot** 17:10
<hkalodner> Btw Arbitrum automatically switched over to posting with calldata once that became cheaper

**bridge-bot** 17:10
<SamWilsn> Base seems to be increasing as well. Is there a non-stacked version of the graph?

**bridge-bot** 17:11
<justindrake> Oh you're right, base too in blue (clear when you remove Arbitrum)
[attachment: file_17.jpg]

**bridge-bot** 17:11
<thegaram33> looks like Arbitrum is the only rollup that has this feature implemented (re @hkalodner: Btw Arbitrum automatically switched over to posting with calldata once that became cheaper)

**bridge-bot** 17:12
<SamWilsn> Is that a feature we want?

**bridge-bot** 17:13
<vb271828> in the long run, calldata will be negligible compared to blob data

**bridge-bot** 17:13
<vb271828> once we have DAS

**bridge-bot** 17:14
<SamWilsn> If I understand blobs correctly (and I'm sure I don't), isn't it Pretty Bad for blobs to be more expensive than calldata because blobs can get thrown away while calldata cannot?

**bridge-bot** 17:14
<thegaram33> I think so, since blob throughput is still fairly limited. this was discussed briefly at one of the rollcall breakout rooms. but with zk it's non-trivial to maintain two DA encodings. (re @SamWilsn: Is that a feature we want?)

**bridge-bot** 17:15
<vb271828> actually if pectra gets both 7623 and blob count increase, then calldata becomes 2.5x more expensive and blobs become 3x more plentiful, so it starts not making sense at all

**bridge-bot** 17:15
<vb271828> so yeah, I don't expect hybrid calldata/blob architectures to make any sense in the long or even medium term

**bridge-bot** 17:15
<vb271828> but it's of course good that arbitrum has this now so we can get some offload

**bridge-bot** 17:20
<adietrichs> yes, for now it's great for everyone if a few L2s retain the ability to switch to calldata. but agree, this will become irrelevant as we move further along our DA scaling roadmap (starting with Pectra)

**bridge-bot** 17:27
<vb271828> blob price is at 125 gwei now, a 200 byte tx (assuming no/awful compression) would cost 25k gwei ~= 90m nanodollars = $0.09

**bridge-bot** 17:27
<vb271828> ok wow we're still impressively not-too-expensive

**bridge-bot** 17:27
<vb271828> But it does mean we're back to having an incentive to actually care about putting compression in 🙂

**bridge-bot** 17:35
<zkLumi> We also have the ability to switch but kept it manual for now. In this case we didn’t need to. (re @adietrichs: yes, for now it's great for everyone if a few L2s retain the ability to switch to calldata. but agree, this will become irrelevant as we move further along our DA scaling roadmap (starting with Pectra))

**bridge-bot** 19:12
<justindrake> 5k gwei/blob is correct :) Price discovery, seemingly led by Arbitrum consuming many more blobs recently.
[attachment: file_15.jpg]

**bridge-bot** 19:14
<mcutler95> Hi all. We're actively investigating the impressive spike in the Blob Base Fee that started at around block 20134107. Here Blob Base Fee is ~2 Gwei. By block 20134110 it hit ~3 Gwei and then began to run up. So far, my spot analysis suggests that the Blob Base Fee peaked at 7471 Gwei at block 20134272 (https://etherscan.io/block/20134272#blobinfo). This cause L2 Type 3 batches to 'go negative' at around block 20134175 (when the Blob Base Fee hit 323 Gwei). Here we can see that a Taiko Type 3 transaction 'overpaid' vs Calldata by about 10%. https://www.ethernow.xyz/tx/0x48b8001f2b26222f85b9b3d19e4f6bb2549d2e83622ec9be40b5711c01a12a15?txTab=blobs
[attachment: file_18.jpg]

**bridge-bot** 19:23
<mcutler95> As the Blob Base Fee climbed, pretty much all Type 3 transactions were 'underwater'... many rather substantially. For instance, here's a Blast Batch that 'overpaid' by >4.5 ETH (!!). https://www.ethernow.xyz/tx/0x13684351276dc01bc75347ab78db451ab35f06d3ff9e67e078a2f25ed15c6010?txTab=blobs
[attachment: file_19.jpg]

**bridge-bot** 19:23
<mcutler95> Anyone else digging on in this situation? If so, please DM me!

**bridge-bot** 19:23
<mcutler95> Hi all. We're actively investigating the impressive spike in the Blob Base Fee that started at around block 20134107. Here Blob Base Fee is ~2 Gwei. By block 20134110 it hit ~3 Gwei and then began to run up. So far, my spot analysis suggests that the Blob Base Fee peaked at 7471 Gwei at block 20134272 (https://etherscan.io/block/20134272#blobinfo). This caused L2 Type 3 batches to 'go negative' at around block 20134175 (when the Blob Base Fee hit 323 Gwei). Here we can see that a Taiko Type 3 transaction 'overpaid' vs Calldata by about 10%. https://www.ethernow.xyz/tx/0x48b8001f2b26222f85b9b3d19e4f6bb2549d2e83622ec9be40b5711c01a12a15?txTab=blobs
[attachment: file_18.jpg]

**bridge-bot** 19:24
<mcutler95> As the Blob Base Fee climbed, pretty much all Type 3 transactions were 'underwater'... many rather substantially. Many by 10x. A few by 50x. For instance, here's a Blast Batch that 'overpaid' by >4.5 ETH (!!). https://www.ethernow.xyz/tx/0x13684351276dc01bc75347ab78db451ab35f06d3ff9e67e078a2f25ed15c6010?txTab=blobs
[attachment: file_19.jpg]

**bridge-bot** 19:41
<thegaram33> we've also noticed something weird about blob propagation. observed this after the spike, so blocks were not congested anymore, but we had a backlog of batches to commit to L1:

when we sent multiple blob-carrying transactions to a geth node (the default limit is 16 txs / account), it seems that many of these were not propagated to the network. we've observed multiple times that either Etherscan didn't even pick up these transactions, or they were pending for a long time, even though fees were above market. blobs were only included after we replaced the transactions a few minutes later.

I wonder if nodes implement certain heuristic to rate limit blobs from the same node or sender account? or maybe the p2p layer was congested? has anyone experienced this before?


### 2024-06-21

**bridge-bot** 12:55
<thegaram33> probably the same issue: https://x.com/potuz_eth/status/1803885465445240901 (re @thegaram33: we've also noticed something weird about blob propagation. observed this after the spike, so blocks were not congested anymore, but we had a backlog of batches to commit to L1:

when we sent multiple blob-carrying transactions to a geth node (the default limit is 16 txs / account), it seems that many of these were not propagated to the network. we've observed multiple times that either Etherscan didn't even pick up these transactions, or they were pending for a long time, even though fees were above market. blobs were only included after we replaced the transactions a few minutes later.

I wonder if nodes implement certain heuristic to rate limit blobs from the same node or sender account? or maybe the p2p layer was congested? has anyone experienced this before?)

**bridge-bot** 14:21
<henrli> hello everyone! Henri from Starknet foundation here 🙂

**bridge-bot** 16:13
<EdFelten> It looks like the market for blobspace was not being cleared efficiently at times yesterday. One of the takeaways is that the standard mempool is not a very efficient way for blob posters and builders to match up supply and demand for blobs.  During times of low demand this doesn't really matter, but when demand goes up, a better mechanism would help.

**bridge-bot** 16:19
<gakonst> + Matt who may have thoughts on txpool / blobs (re @EdFelten: It looks like the market for blobspace was not being cleared efficiently at times yesterday. One of the takeaways is that the standard mempool is not a very efficient way for blob posters and builders to match up supply and demand for blobs.  During times of low demand this doesn't really matter, but when demand goes up, a better mechanism would help.)

**bridge-bot** 16:28
<rjected> Question for rollup teams: does anyone have timestamps for when they submitted their blob txs, with hash + nonce?

**bridge-bot** 16:29
<rjected> Would be appreciative of that data, I'd like to see if there are connections with mempool policy and highlight potential improvements

**bridge-bot** 16:33
<bertcmiller> If you do have those timestamps, Flashbots runs an open source dataset of timestamped mempool data pulling from several high performance mempool sources: https://mempool-dumpster.flashbots.net/index.html

We can hopefully use this to understand how long it is taking blobs to propagate through the p2p layer and more precisely identify where the problems are with clearing demand for blobs.

**bridge-bot** 16:35
<bertcmiller> There are some mempool policy rules that might explain some of how the market cleared last night and we'd see that in the data hopefully

**bridge-bot** 16:50
<EdFelten> Here are two examples of issues that make clearing more difficult:

1. A rollup needs to submit a transaction with a fixed number of blobs, but the best number to submit depends on what others are doing. For example it's most efficient to submit a 6-blob tx if others aren't posting. But if someone else posts a 1-blob tx with high tip, then our best strategy is to post a 5-blob tx, and so on.  The upshot is that there might not be txs in the mempool that add up to 6 blobs even if there is demand for 6 or more.

2. Builders use tips to prioritize blob txs, but the tip is paid per L1 gas independent of the number of blobs. Different rollups consume different L1 gas amounts in their blob txs, so the tip-per-gas gets multiplied by different gas amounts. But builders seem not to account for these differences (which is understandable given the challenges in doing so). The result is that builders aren't maximizing their tips from blob txs, and rollups don't necessarily get placement by offering the highest actual tip payment. In fact this creates a disincentive for rollups to use blob space more efficiently. if doing so would require using a bit more L1 gas.

**bridge-bot** 17:29
<bertcmiller> > Different rollups consume different L1 gas amounts in their blob txs, so the tip-per-gas gets multiplied by different gas amounts. But builders seem not to account for these differences.

What do you mean? Each builder simulates transactions and sees how much the transaction pays, that accounts for any variations in gas price/gas usage because we can see the difference in the balance of the builder before and after the tx is simulated to figure out the total payment.

**bridge-bot** 17:31
<EdFelten> Based on the blocks being built yesterday, we believe that at least some builders were not maximizing their total tips over blob-carrying transactions.

**bridge-bot** 17:33
<bertcmiller> Do you have any timestamps you can share of when you were sending these transactions? Because the job of a builder is to maximize tips and a lot of work goes into that. So I'd be a bit surprised if the answer was "builders aren't properly valuing blob transactions" instead of "builders aren't always seeing the best blob transactions" or something else.

**bridge-bot** 17:34
<adietrichs> we were wondering about this when designing 4844, and decided that a separate blob fee dimension was not necessary. to the extent that some builders use per-gas tip for blob tx ordering, that seems like a temporary inefficiency in their logic only, right?

wondering just if there is anything on the protocol level we could do (keeping the super long lead times for protocol changes in mind ofc) to improve the efficiency of the market here

**bridge-bot** 17:36
<adietrichs> for context, Dankrad and I a while ago had an EIP draft for always charging the tx tip (for any tx, not just 4844) based on gas limit, not actual gas used. would effectively turn the tip into a static field, but in a backward compatible way.

draft here: (re @adietrichs: we were wondering about this when designing 4844, and decided that a separate blob fee dimension was not necessary. to the extent that some builders use per-gas tip for blob tx ordering, that seems like a temporary inefficiency in their logic only, right?

wondering just if there is anything on the protocol level we could do (keeping the super long lead times for protocol changes in mind ofc) to improve the efficiency of the market here)

**bridge-bot** 17:36
<adietrichs> https://notes.ethereum.org/@ansgar/execution-independent-priority-fee

**bridge-bot** 17:37
<adietrichs> would there be any value in exploring whether this could be a last minute addition to Pectra? my feeling is that by the time that hf goes live, builder logic will likely already be sophisticated enough to deal with execution-dependent tip levels anyway

**bridge-bot** 17:42
<bertcmiller> again, I'm pretty skeptical the problem is in how builders are valuing tips - the baseline for block builders for a long time has been to value txs based off the overall prio fee (e.g. the fee after simulating its execution top of block) they pay rather than just their gas price

**bridge-bot** 17:44
<bertcmiller> open to being wrong here but don’t want to collapse the space of where the problem could be to that just yet

**bridge-bot** 18:16
<EdFelten> Regardless, it's a problem that rollups have to guess how many blobs to offer in their next blob tx, and the results don't always allow full utilization.

**bridge-bot** 18:22
<adietrichs> this seems like a reasonable concern, but also made relevant mostly by two (short term) factors, right?

- a large portion of builders rn seem to be categorically unwilling to include blobs. that's why a close-to-max utilization of blobs in the remaining blocks becomes important to retain full throughput
- the low absolute throughput numbers (3/6) rn are in conflict with L2s' desire to batch multiple blobs for efficiency. this tension will ease as L1 blob throughput increases over time (re @EdFelten: Regardless, it's a problem that rollups have to guess how many blobs to offer in their next blob tx, and the results don't always allow full utilization.)

**bridge-bot** 18:24
<adietrichs> on the general point of builders not including blob txs sometimes, @nero_eth had a good analysis of the increased reorg risk posed by blobs last week:

**bridge-bot** 18:24
<adietrichs> https://ethresear.ch/t/blobs-reorgs-and-the-role-of-mev-boost/19783

**bridge-bot** 18:27
<adietrichs> I would like to understand the situation here better. in particular, it looks like only flashbots builder is categorically not including blob txs, but that some other builders are including them at a lower rate than would be expected. does that hint at them having special logic to account for the increased reorg risk? it would be great if we could make this more legible so that we can help the market clear efficiently. (re @adietrichs: https://ethresear.ch/t/blobs-reorgs-and-the-role-of-mev-boost/19783)

**bridge-bot** 18:38
<EdFelten> To see the problem, suppose rollup A has 6 blobs it wants to post, so it submits a 6-blob tx. But then rollup B submits a 1-blob tx with high tip.  Now only rollup B's tx will be included due to the higher tip--even though rollup A probably would have wanted to post 5 blobs.  So only 1 blob is included, and the blob price goes down despite the high demand.

**bridge-bot** 18:49
<EdFelten> The cause of this is not that builders are irrational somehow. It's because the mempool requires each submitter to submit a single tx with a single number of blobs, at the next nonce, so submitters have to guess how many blobs to attach--they can't say they want to post 6, but would take 5 if 6 isn't available, etc.

**bridge-bot** 21:33
<drortirosh> Why would you ever want to submit anything but a single blob per block? 
(Eg with calldata, did you ever submit more than one tx in a block?) (re @EdFelten: The cause of this is not that builders are irrational somehow. It's because the mempool requires each submitter to submit a single tx with a single number of blobs, at the next nonce, so submitters have to guess how many blobs to attach--they can't say they want to post 6, but would take 5 if 6 isn't available, etc.)

**ajsutton** 22:52
It's way more efficient to submit as much data in a single tx as possible, so 6 blobs is the cheapest option if it gets included on chain reliably/fast enough.  If nothing else, for each transaction you pay 21k gas which is amortised over the number of blobs in each tx.

**ajsutton** 22:53
One simple option here would be to restrict the maximum number of blobs per tx to 3. Then you guarantee you can fit at least two blob tx into each block.  You'd still have some inefficiency if someone posts a single blob tx as you'd likely wind  up with 4 in a block but that's better than currently where you typically wind up with just the 1 because you can't fix a 6 blob tx in. Of course that increases the cost a little for L2s as they can't amortise the tx cost as much.

**ajsutton** 22:55
It also assumes that the problem is just one of packing and not things like efficient replication.  Ultimately the market will sort itself out because if 6 blob tx aren't getting included reliably L2s will naturally reduce the number of blobs to something that is more likely to fit (eg op-mainnet reduced to 5 blobs a little while back so that we could fit in alongside 1 blob transactions and didn't need to bump gas prices as often).


### 2024-06-22

**bridge-bot** 01:24
<james_parillo> Good research done before: https://ethresear.ch/t/slot-inclusion-rates-and-blob-market-combinatorics/19817

**bridge-bot** 01:25
<james_parillo> Much of this discussion is just making these points

**bridge-bot** 01:26
<SamWilsn> What's the size limit of a single blob? (re @ethrnd_rollcall_bot: <ajsutton> [reply]: It's way more efficient to submit as much data in a single tx as possible, so 6 blobs is the cheapest option if it gets included on chain reliably/fast enough.  If nothing else, for each transaction you pay 21k gas which is amortised over the number of blobs in each tx.)

**bridge-bot** 01:34
<Highlander1969> 128kb (re @SamWilsn: What's the size limit of a single blob?)


### 2024-06-25

**bridge-bot** 20:49
<Highlander1969> For those interested, the L2 Standards WG will be discussing tomorrow (6/26 at 7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the L2 Transaction Fee API spec PR (https://github.com/ethereum-oasis-op/L2/pull/53). In particular L2 tx statuses and their drfinitions. 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09 (re @eliastzr: I think wallets and block explorers should be able to convey similar levels of heuristics about a tx status (though block explorers display a lot more info)

Every rollup has on their block explorer some notion of soft finality vs. strong finality 

Maybe we could unite into an RIP and name those 3 to 4 states a tx goes through so wallets accurately help users navigate this security space (could simply end up being the color of the ✅)
Same for etherjs and similar tools that rely on logic such as block mining to confirm a tx 
(this also paves the way for supporting preconfs on L1))


### 2024-06-26

**convexityjunkie** 10:01
Hi all, I built a toy project to demonstrate allowing blob senders to specify pre-execution blob tips

Would love to hear your opinions

https://github.com/lu-bann/blob-middleware

**bridge-bot** 13:25
<Highlander1969> For those interested, the L2 Standards WG will be discussing    in a few minutes today (6/26 at 7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the L2 Transaction Fee API spec PR (https://github.com/ethereum-oasis-op/L2/pull/53). In particular L2 tx statuses and their drfinitions. 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-06-27

**bridge-bot** 12:54
<thegaram33> interesting approach, but it seems like this would only work if the blob-carrying transaction does not require any additional evm execution. in Scroll's case we currently do rely on a contract to calculate an on-chain commitment and do some bookkeeping on the l1 message queue. (re @ethrnd_rollcall_bot: <convexityjunkie> Hi all, I built a toy project to demonstrate allowing blob senders to specify pre-execution blob tips

Would love to hear your opinions

https://github.com/lu-bann/blob-middleware)

**bridge-bot** 16:38
<icemelon> hi all, we would like to share a new RIP (https://ethereum-magicians.org/t/rip-7728-l1sload-precompile/20388) that we recently proposed. The RIP proposes a new precompiled contract `L1SLOAD` that allows contracts to read L1 storage slots from L2 without providing Merkle proofs. We want to hear feedbacks and throughts here first before the next rollcall

**bridge-bot** 16:39
<vb271828> I know some other L2s (just optimism, or also others?) also have L1STATICCALL. Would it make sense to standardize both as RIPs?

**bridge-bot** 16:40
<vb271828> It definitely feels like an important functionality to have as a standard, and if there's two "natural" form factors of it with different tradeoffs, may as well make both versions available

**bridge-bot** 16:40
<eliastzr> So that every rollup standardizes the way they currently do L2->L1 messaging? (re @vb271828: I know some other L2s (just optimism, or also others?) also have L1STATICCALL. Would it make sense to standardize both as RIPs?)

**bridge-bot** 16:42
<icemelon> Yes, we mentioned it in the RIP. I think the `L1SLOAD` can be a first step and a building block towards it. As I explained in the proposal, the `L1STATICCALL` is a more heavy-weight precompile that forces L2s to embed the L1 evm execution to be part of L2. This may stop some L2s from adopting it (re @vb271828: I know some other L2s (just optimism, or also others?) also have L1STATICCALL. Would it make sense to standardize both as RIPs?)

**bridge-bot** 16:42
<vb271828> So there's two versions of "L2s reading L1" that make sense: (i) staticcall, and (ii) sload. Staticcall is more powerful, but it requires type-1 zkevm and is more complex to implement (and unviable entirely for non-evm L2s). Sload is weaker, and harder to work with because eg. if you use it to interact with "pluggable" contracts that follow some ERC, you need to impose additional standards about the locations of storage slots and not just the ABI interface, but OTOH it's very easy to use and implement

**bridge-bot** 16:44
<vb271828> I think the RIP should explicitly say that if it is adopted, any ERCs meant for cross-L2 use (eg. keystores) should explicitly specify storage slot locations for exposed info, and not just an ABI interface

**bridge-bot** 16:46
<RenoRen79> Another solution would be to have the L1 root hash available on each L2, and a cheap proof of storage. This would delegate the burden of reading slots from L2 from nodes to the Dapp. (re @icemelon: hi all, we would like to share a new RIP that we recently proposed. The RIP proposes a new precompiled contract L1SLOAD that allows contracts to read L1 storage slots from L2 without providing Merkle proofs. We want to hear feedbacks and throughts here first before the next rollcall)

**bridge-bot** 16:46
<vb271828> that one is much weaker imo

**bridge-bot** 16:46
<vb271828> Because proofs of storage on L2 are not "cheap"

**bridge-bot** 16:47
<vb271828> they're data heavy, and ultimately it's easier for L2s to make computation cheaper than to make data cheaper

**bridge-bot** 16:47
<RenoRen79> For ZK Rollups, indeed it is expensive

**bridge-bot** 16:47
<vb271828> optimistic too

**bridge-bot** 16:47
<vb271828> the problem is the data size of a merkle proof

**bridge-bot** 16:48
<vb271828> actually if you zk-snark the proof, and have good snark aggregation, it gets easier, so I guess ultimately you can get to the same place and it's just a question of where the infrastructure lives, but I think it would be easier on dapps if that infrastructure lives as part of the L2 itself

**bridge-bot** 16:49
<eliastzr> Why don’t dApps use dApps that propose this L1Sload trustlessly? Such as Herodotus or other zk co-processors? 

Why make it an RIP?

**bridge-bot** 16:50
<RenoRen79> Because for Developpers that would like to have cross chain deployments, they dont want to rely to a different proof of storage system, and an ocean of different messenging systems.

To solve cross chain fragmentation, L1<>L2 messenging shall be a standard.

**bridge-bot** 16:51
<vb271828> I don't think you can make something equivalent to l1sload trustlessly?

**bridge-bot** 16:52
<vb271828> I guess L2s already have access to recent L1 state roots to process deposits, and you can overload that functionality, and then have a system where contracts can ask for specific sloads, and then there is some incentive to bulk-respond every slot or two

**bridge-bot** 16:52
<vb271828> but that's asynchronous

**bridge-bot** 16:52
<vb271828> and it's much harder for devs to work with

**bridge-bot** 16:52
<vb271828> than just an opcode

**bridge-bot** 16:52
<eliastzr> yes I meant async*

**bridge-bot** 16:53
<vb271828> Like, think of the keystore use case

**bridge-bot** 16:53
<vb271828> You want to read L1 to get the account's current public key, and then use that info immediately, within the same transaction

**bridge-bot** 16:53
<vb271828> that's inherently synchronous

**bridge-bot** 16:53
<eliastzr> you could technically have some kind of “pull oracle” system for cross-chain storage proof?

**bridge-bot** 16:53
<eliastzr> that’d make it synchronous?

**bridge-bot** 16:54
<yezhang1998> context for l1sload, check out our post about keystore:
https://scroll.io/blog/towards-the-wallet-endgame-with-keystore (re @vb271828: Like, think of the keystore use case)

**bridge-bot** 16:54
<vb271828> right but that just feels so heavy duty if we're expecting a future world where literally the average transaction uses this feature

**bridge-bot** 16:57
<eliastzr> So it’s essentially enabling people to use synchronously L1 storage, and adding to the L2 protocol the responsibility of asynchronously (during prover job) to validate the inclusion data?

**bridge-bot** 17:01
<vb271828> right

**bridge-bot** 17:01
<vb271828> And in principle, L2s need to track the L1 already, to handle deposits

**bridge-bot** 17:02
<vb271828> So why not also piggyback on that visibility into L1 to do sloads (or staticcalls)

**bridge-bot** 17:03
<vb271828> btw @icemelon that's one approach I would consider for the rationale section of the RIP: say "as a first step, L2s implementing this can use the same delay that they already use for deposits, though we recommend working hard to reduce that duration over time"

**bridge-bot** 17:05
<vb271828> I think realistically, there are three durations that make sense:

1. Finality (15 mins normally, up to 3 weeks in inactivity leak / 51% attack case). So the L2 literally never reverts
2. The ~10 slot range. So the L2 reverts rarely enough that you can make parts of revert handling manual
3. The ~1-2 slot range. Basically, as fast as possible; once you have the programmatic ability to handle reverts easily, you just crank it up and rely on it fully, in order to get the most seamless interoperability

**bridge-bot** 17:06
<icemelon> Sounds good and will update it (re @vb271828: btw @icemelon that's one approach I would consider for the rationale section of the RIP: say "as a first step, L2s implementing this can use the same delay that they already use for deposits, though we recommend working hard to reduce that duration over time")

**bridge-bot** 17:07
<icemelon> The three-tier makes a lot sense (re @vb271828: I think realistically, there are three durations that make sense:

1. Finality (15 mins normally, up to 3 weeks in inactivity leak / 51% attack case). So the L2 literally never reverts
2. The ~10 slot range. So the L2 reverts rarely enough that you can make parts of revert handling manual
3. The ~1-2 slot range. Basically, as fast as possible; once you have the programmatic ability to handle reverts easily, you just crank it up and rely on it fully, in order to get the most seamless interoperability)

**bridge-bot** 17:09
<eliastzr> I’m not sure I understand? Durations of what? (re @vb271828: I think realistically, there are three durations that make sense:

1. Finality (15 mins normally, up to 3 weeks in inactivity leak / 51% attack case). So the L2 literally never reverts
2. The ~10 slot range. So the L2 reverts rarely enough that you can make parts of revert handling manual
3. The ~1-2 slot range. Basically, as fast as possible; once you have the programmatic ability to handle reverts easily, you just crank it up and rely on it fully, in order to get the most seamless interoperability)

**bridge-bot** 17:10
<vb271828> Durations of how far back the L1 block that you're reading is

**bridge-bot** 17:10
<icemelon> In fact, to make the L1SLOAD work, it needs the L2 to have a system contract that stores the last known L1 block to the L2 (see here (https://github.com/ethereum/RIPs/blob/d75e5bb4cd4a3a642090ba15249c11bfccb064db/RIPS/rip-7728.md#which-l1-block-does-l1sload-read-the-storage-value-at) in the RIP) in order to have a consistent return for the precompile. But the design of such system contract is out of the scope of this RIP (re @RenoRen79: Another solution would be to have the L1 root hash available on each L2, and a cheap proof of storage. This would delegate the burden of reading slots from L2 from nodes to the Dapp.)

**bridge-bot** 17:13
<vb271828> technically you don't need a system contract, you could just have the L2 block contain a pointer to the most recent L1 block that it knows about, and the STF read that directly

**bridge-bot** 17:13
<RenoRen79> But if the block rate is lower, and many blocks are processed in a single proving L2 block, doesn't it means that the L2 shall store a window of blocks instead of just one ? It seems necessary to include the block number processed, and then the prover need an oracle to provide the value of the associated (slot, blocknumber) value. (re @icemelon: In fact, to make the L1SLOAD work, it needs the L2 to have a system contract that stores the last known L1 block to the L2 (see here in the RIP) in order to have a consistent return for the precompile. But the design of such system contract is out of the scope of this RIP)

**bridge-bot** 17:14
<vb271828> but I can see how a system contract would be the easiest way to implement it for many people

**bridge-bot** 17:18
<Florian_Huc> Personally I feel that requiring L2 nodes to follow the L1 is a really strong requirement. I would expect light clients to be able to attest the validity of an L2 block without needing to follow L1.
I am not sure how we could avoid this with S1sload for instance.

**bridge-bot** 17:20
<tyneslol> The OP Stack has a remote static call precompile proof of concept, its not used in production anywhere: https://github.com/ethereum-optimism/op-geth/pull/114

I also opened an issue on the RIPs repo for a L1 blockhash precompile/predeploy but like what was mentioned already, the proof size isn't ideal. With verkle it would get better but still not great
https://github.com/ethereum/RIPs/issues/16 (re @vb271828: I know some other L2s (just optimism, or also others?) also have L1STATICCALL. Would it make sense to standardize both as RIPs?)

**bridge-bot** 17:22
<vb271828> One other challenge with the blockhash approach is, it requires proofs to be bound to a particular hash, and so txs can expire. There's probably ways to manage it, but it adds complexity

**bridge-bot** 17:22
<vb271828> Whereas with L1sload or L1staticcall, you don't have this issue

**bridge-bot** 17:22
<thegaram33> how would such client verify deposits without following L1? I expect all rollup nodes already require access to L1 nodes (or they trust whatever block the sequencer produces) (re @Florian_Huc: Personally I feel that requiring L2 nodes to follow the L1 is a really strong requirement. I would expect light clients to be able to attest the validity of an L2 block without needing to follow L1.
I am not sure how we could avoid this with S1sload for instance.)

**bridge-bot** 17:25
<tyneslol> The problem with remote static call that we found was the requirement of an L1 archive node for historical sync, which is mentioned in the RIP. A way around this could be to use EIP-7685 (https://github.com/ethereum/EIPs/blob/72523ee3f865e09f8a6117c1b5e74cbb2df4f60e/EIPS/eip-7685.md) and embed the data in the block itself

**bridge-bot** 17:42
<RenoRen79> It depends on the use targetted. Having instant L1 state reading from L2 appears a large task. While propagating last block hash is really easy (L2 nodes needs to read at least settlement contract) .


For some applications knowing that "a recent value of this slot was ...", might suffice. For Key management, having a latency for revocation/update equal to the slowest block rate seems tolerable. (It shall be rare event). 

For balances, ofc, it is not. Can be solve with timelock procedures, but it is dangerous. (re @vb271828: One other challenge with the blockhash approach is, it requires proofs to be bound to a particular hash, and so txs can expire. There's probably ways to manage it, but it adds complexity)

**bridge-bot** 17:47
<eliastzr> From the work of herodotus (colleagues) on starknet, the process of:
=== Preprocessing ===
generate a huge MMR with all historical L1 blockhashes.
Starkify this computation.
=== Consumption ===
Verify an MPT proof onchain against a state root retrieved from the MMR

This costs 0.04$ currently on starknet

**bridge-bot** 17:48
<eliastzr> there is merit in using a shared infra for l2s no?

**bridge-bot** 17:48
<eliastzr> maybe some state proof market

**bridge-bot** 18:39
<Florian_Huc> We have two types of finality: L2 finality where you indeed need to trust the sequencer or the L2 consensus but you don't need to track L1 at all  and the L1 finality where you need to track L1 to know when an L2 block is L1 final. But to evaluate an L2 block you don't need to track L1. (re @thegaram33: how would such client verify deposits without following L1? I expect all rollup nodes already require access to L1 nodes (or they trust whatever block the sequencer produces))

**bridge-bot** 18:45
<thegaram33> I see your point. as an L2 follower node, you can process deposit txs even without having access to an L1 node (though you cannot verify them). but to process calls to `L1SLOAD`, you must have access to an L1 node.

**bridge-bot** 18:46
<Florian_Huc> Exact (re @thegaram33: I see your point. as an L2 follower node, you can process deposit txs even without having access to an L1 node (though you cannot verify them). but to process calls to L1SLOAD, you must have access to an L1 node.)


### 2024-07-03

**bridge-bot** 07:01
<thegaram33> hey @CarlBeek, fyi the Ethereum Protocol Calls calendar shows RollCall for today, but based on your agenda PR it's next week

**bridge-bot** 14:05
<eliastzr> Is there a rollcall in the end? (re @thegaram33: hey @CarlBeek, fyi the Ethereum Protocol Calls calendar shows RollCall for today, but based on your agenda PR it's next week)

**bridge-bot** 14:11
<CarlBeek> There isn’t today. Always on the 2nd wednesday of the month

**bridge-bot** 14:11
<CarlBeek> I’ll ask the people with calendar access to fix


### 2024-07-04

**bridge-bot** 17:19
<yashasvi_yc7> Hey 7560 team, @yoavw @drortirosh @forshtat 
I was catching up on the latest changes on 7560 and saw a lot of stuff that has been moved to new and smaller RIPs. 
One thing I am unable to find are RPC methods that were previously defined but deleted in this PR: https://github.com/ethereum/RIPs/pull/21
Are they added in a different RIP?

**bridge-bot** 17:42
<forshtat> Hello @yashasvi_yc7, right, we have removed them from the RIP and have not yet created a new one with a full specification for the RPC calls. There is also a number of smart-accounts related ERCs being created right now. (re @yashasvi_yc7: Hey 7560 team, @yoavw @drortirosh @forshtat 
I was catching up on the latest changes on 7560 and saw a lot of stuff that has been moved to new and smaller RIPs. 
One thing I am unable to find are RPC methods that were previously defined but deleted in this PR: https://github.com/ethereum/RIPs/pull/21
Are they added in a different RIP?)

**bridge-bot** 17:49
<yashasvi_yc7> I see, thanks Alex! 
I assume the RPCs would more or less remain the same as what was initially in the spec, or will there be any major changes? 

Also, what are these smart accounts ERCs? Is there a PR or Ethereum Magician thread for these? (re @forshtat: Hello @yashasvi_yc7, right, we have removed them from the RIP and have not yet created a new one with a full specification for the RPC calls. There is also a number of smart-accounts related ERCs being created right now.)

**bridge-bot** 22:37
<forshtat> I remember these two for sure:
ERC-5792: Wallet Call API
ERC-7677: Paymaster Web Service Capability

There are probably others, people in this group should know more. 

Re: major changes, I think not. But it seems like there is also a demand for some RPCs not to be set in stone as part of the protocol, but instead to be more agile. We will need to try to balance that with a need for a standardized RPC API. (re @yashasvi_yc7: I see, thanks Alex! 
I assume the RPCs would more or less remain the same as what was initially in the spec, or will there be any major changes? 

Also, what are these smart accounts ERCs? Is there a PR or Ethereum Magician thread for these?)


### 2024-07-05

**bridge-bot** 01:45
<yashasvi_yc7> Ah yes, I am aware of these two, I have been working with them. 

Cool, thanks for the information @forshtat (re @forshtat: I remember these two for sure:
ERC-5792: Wallet Call API
ERC-7677: Paymaster Web Service Capability

There are probably others, people in this group should know more. 

Re: major changes, I think not. But it seems like there is also a demand for some RPCs not to be set in stone as part of the protocol, but instead to be more agile. We will need to try to balance that with a need for a standardized RPC API.)

**bridge-bot** 13:07
<eliastzr> Can I ask what you’re trying to do? (re @yashasvi_yc7: Ah yes, I am aware of these two, I have been working with them. 

Cool, thanks for the information @forshtat)

**bridge-bot** 13:09
<yashasvi_yc7> Do you mean in regards to 7560, 5792 or 7677? (re @eliastzr: Can I ask what you’re trying to do?)

**bridge-bot** 13:10
<eliastzr> Like what is your work on 7560 in general (re @yashasvi_yc7: Do you mean in regards to 7560, 5792 or 7677?)

**bridge-bot** 13:21
<yashasvi_yc7> I am deep into 4337 Bundlers and Paymasters, so I am generally researching and keeping myself up to date with 7560 and other AA EIPs/ERCs and also to figure out how the landscape will look like in a post Native AA world. 
Have also looked at implementing it in Reth
Happy to chat further in DMs on this! :) (re @eliastzr: Like what is your work on 7560 in general)


### 2024-07-09

**bridge-bot** 22:08
<CarlBeek> RollCall #6 in ~16 hours:

In particular, keen to have a discussion on the L1 blob-basefee spike

- Agenda: https://github.com/ethereum/pm/issues/1071
- July 10, 14:00 UTC
- Zoom link posted here just before the call


### 2024-07-10

**bridge-bot** 13:36
<CarlBeek> RollCall #6 in ~25 mins:

- Agenda: https://github.com/ethereum/pm/issues/1071
- Call: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:00
<CarlBeek> Call now

**bridge-bot** 15:50
<Highlander1969> Based on the discussion here a few weeks ago on L2 Transaction Statuses, the Ethereum Open Projects L2 WG has drafted a proposal for L2 Transaction Statuses, as also discussed in today's RollCall, on Eth Magicians. Looking forward.to feedback ... https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511

**bridge-bot** 18:24
<CarlBeek> Summary and recording from today's call:

Summary: https://notes.ethereum.org/@CarlBeek/RollCall-6-Summary
Recording: https://youtu.be/k-7z6lgleLw


### 2024-07-11

**bridge-bot** 11:54
<NicolasCsgy> Hey hey, 
Ethereum magicians townhall right now we will be discussing the L2 standards and the RIP process ! 
Join us in the streetfighter stage in the main venue

**bridge-bot** 12:04
<cyp0x> omw!


### 2024-07-23

**bridge-bot** 23:45
<Highlander1969> For those interested, the L2 Standards WG will be discussing     tomorrow (7/24 at 7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-07-24

**bridge-bot** 10:34
<sambacha> I posted on the forums regarding implementing an rpc method “getTransactionBySenderAndNonce” which has been discussed previously, i dont see why this wouldnt work for L2s as well (re @Highlander1969: For those interested, the L2 Standards WG will be discussing     tomorrow (7/24 at 7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09)

**bridge-bot** 13:29
<Highlander1969> Reminder, for those interested, the L2 Standards WG will be discussing      at the top of the hour  (7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 15:03
<eliastzr> do you mean 6pm CET? (re @Highlander1969: Reminder, for those interested, the L2 Standards WG will be discussing      at the top of the hour  (7 am PT / 10 am ET / 16:0]0GMT /17:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09)

**bridge-bot** 15:05
<sambacha> no 8am CET it just finished (re @eliastzr: do you mean 6pm CET?)

**bridge-bot** 15:06
<eliastzr> I’m confused isn’t it written 16:00 GMT / 17:00 CET? (re @sambacha: no 8am CET it just finished)

**bridge-bot** 15:13
<Highlander1969> Sorry my bad ... I messed up the EU times. Should have been 15:00 GMT / 16:00 CET

**bridge-bot** 15:13
<Highlander1969> Will correct for next time

**bridge-bot** 15:14
<eliastzr> Arf:(
Is there a recording, I’m curious to follow the advancements of transactions statuses for L2s

**bridge-bot** 15:15
<Highlander1969> @eliastzr will post meeting minutes. No recording. Enterprises are a bit sensitive (re @eliastzr: Arf:(
Is there a recording, I’m curious to follow the advancements of transactions statuses for L2s)


### 2024-07-25

**abcoathup** 00:35
EIP.tools added support for displaying RIPs
https://eip.tools/rip/rip-7212.md
https://eip.tools/rip/7711
https://eip.tools/rip/7712


### 2024-08-04

**bridge-bot** 17:08
<mratsim> it links with Eth R&D discord #rollcall channel

**ajsutton** 21:21
Removed on the discord side.  zkLumi, I'm going to delete your reply to it on the discord side as well as it quotes all the original text.


### 2024-08-07

**bridge-bot** 00:19
<Highlander1969> For those interested, the L2 Standards WG will be discussing     tomorrow (8/7 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standards draft should be ready.for.review tomorrow 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 13:47
<Highlander1969> For those interested, the L2 Standards WG will be discussing     at the top.of the hour (8/7 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standards draft should be ready.for.review tomorrow 

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-08-13

**bridge-bot** 10:07
<eliastzr> Re L1SLOAD conversation, seeing that next year there’ll be probably the first Keystore rollups + namespace rollups (e.g. ENS) in production

How can we take this RIP further? I think it’s interesting that it also leaves to rollups the freedom to include in protocol or not the inclusion proof etc.

https://github.com/ethereum/RIPs/pull/27

**bridge-bot** 10:53
<thegaram33> would be great to see who's interested in adopting L1Sload. so far it seems it's Scroll and Kakarot (?)

then, the main outstanding questions are whether everyone is happy with the current interface, and to define reasonable gas costs.

any other comments are welcome here: https://ethereum-magicians.org/t/rip-7728-l1sload-precompile/20388 (or in this group) (re @eliastzr: Re L1SLOAD conversation, seeing that next year there’ll be probably the first Keystore rollups + namespace rollups (e.g. ENS) in production

How can we take this RIP further? I think it’s interesting that it also leaves to rollups the freedom to include in protocol or not the inclusion proof etc.

https://github.com/ethereum/RIPs/pull/27)

**bridge-bot** 11:18
<eliastzr> we can help defining reasonable gas costs with early benchmarks of what it costs to prove in a stark a specific l1 storage slot (that’s the design we are looking to go with, to keep the storage inclusion proof verification off protocol) (re @thegaram33: would be great to see who's interested in adopting L1Sload. so far it seems it's Scroll and Kakarot (?)

then, the main outstanding questions are whether everyone is happy with the current interface, and to define reasonable gas costs.

any other comments are welcome here: https://ethereum-magicians.org/t/rip-7728-l1sload-precompile/20388 (or in this group))

**bridge-bot** 11:20
<eliastzr> my intuition is that this RIP is a generic version of the ccip-read implementations that i’ve seen pop up on twitter, where Linea, Zksync and Scroll support ENS, right? (re @thegaram33: would be great to see who's interested in adopting L1Sload. so far it seems it's Scroll and Kakarot (?)

then, the main outstanding questions are whether everyone is happy with the current interface, and to define reasonable gas costs.

any other comments are welcome here: https://ethereum-magicians.org/t/rip-7728-l1sload-precompile/20388 (or in this group))

**bridge-bot** 11:58
<thegaram33> in some ways ccip-read is more generic, since it allows multiple off-chain sources and any client can relay data. on the other hand l1sload can be a general building block for any use case that needs to read L1 state.

another difference is that l1sload is a service that the rollup provides to its users, so users / devs don't need to deal with the complexity of verifying the results (re @eliastzr: my intuition is that this RIP is a generic version of the ccip-read implementations that i’ve seen pop up on twitter, where Linea, Zksync and Scroll support ENS, right?)

**bridge-bot** 12:20
<eliastzr> technically we could have multiple off protocol sources for l1sload but that’s abstracted by the rollup itself (re @thegaram33: in some ways ccip-read is more generic, since it allows multiple off-chain sources and any client can relay data. on the other hand l1sload can be a general building block for any use case that needs to read L1 state.

another difference is that l1sload is a service that the rollup provides to its users, so users / devs don't need to deal with the complexity of verifying the results)

**bridge-bot** 12:22
<eliastzr> like some pull oracle model

**bridge-bot** 12:37
<thegaram33> what other sources you have in mind?

L1 state as a data source is a great fit for rollups, because rollup nodes already need to connect to L1 (at least sequencers do), and we can make verification trustless by passing the correct L1 state root to the zk verifier on L1. not sure we could guarantee the same level of verifiability for other data sources. (re @eliastzr: technically we could have multiple off protocol sources for l1sload but that’s abstracted by the rollup itself)

**bridge-bot** 12:42
<eliastzr> As zk rollup, if you don’t want to change your core contract on L1, or if you’re optimistic you could want to verify the L1 state directly in your L2 transaction (re @thegaram33: what other sources you have in mind?

L1 state as a data source is a great fit for rollups, because rollup nodes already need to connect to L1 (at least sequencers do), and we can make verification trustless by passing the correct L1 state root to the zk verifier on L1. not sure we could guarantee the same level of verifiability for other data sources.)

**bridge-bot** 14:32
<toml01> Thanks for bringing this up, it's an interesting proposal and it would be useful for us at Fhenix.
I also think it's useful to have block height as an additional optional parameter (commented that in ethereum-magicians too).

Anyways, would be great to be involved @eliastzr @thegaram33 , let me know if we can help! (re @thegaram33: would be great to see who's interested in adopting L1Sload. so far it seems it's Scroll and Kakarot (?)

then, the main outstanding questions are whether everyone is happy with the current interface, and to define reasonable gas costs.

any other comments are welcome here: https://ethereum-magicians.org/t/rip-7728-l1sload-precompile/20388 (or in this group))

**bridge-bot** 14:37
<eliastzr> In my mind L1SLOAD solves keystore rollups and anytype of appchain which state needs to be read by other L2s, such as ENS v2 (appchain)

Not sure if it is true / if it makes sense to make this feature generic (re @thegaram33: in some ways ccip-read is more generic, since it allows multiple off-chain sources and any client can relay data. on the other hand l1sload can be a general building block for any use case that needs to read L1 state.

another difference is that l1sload is a service that the rollup provides to its users, so users / devs don't need to deal with the complexity of verifying the results)

**bridge-bot** 14:38
<vb271828> yeah, I don't see L1SLOAD and 3668 as being competitive

**bridge-bot** 14:38
<vb271828> L1SLOAD is for reading L1 from L2s

**bridge-bot** 14:38
<vb271828> 3668 is for reading L2s from L1

**bridge-bot** 14:39
<vb271828> (btw how do people feel about calling it 3668 instead of ccip-read? I worry that with the name CCIP people keep getting confused and thinking that it has something to do with chainlink 😂)

**bridge-bot** 14:39
<eliastzr> happened to me last week (re @vb271828: (btw how do people feel about calling it 3668 instead of ccip-read? I worry that with the name CCIP people keep getting confused and thinking that it has something to do with chainlink 😂))

**bridge-bot** 14:43
<eliastzr> But how about trustlessly reading an L2 from another L2, you’d need L1SLOAD + reading the L2’s core contract right + some type of inclusion proofs (re @vb271828: 3668 is for reading L2s from L1)

**bridge-bot** 14:46
<vb271828> correct, you would have to stack both

**bridge-bot** 14:47
<vb271828> if we want full standards compliance "for free", technically you would want not just L1SLOAD, but L1STATICCALL

**bridge-bot** 14:47
<vb271828> you L1STATICCALL an L2 state proof

**bridge-bot** 14:48
<vb271828> In some sense, this difficulty is unavoidable

**bridge-bot** 14:48
<vb271828> Because if our philosophy is that an L2's config is its contract, and so the L2 defines its state proof verification function in EVM code, then for your L2 to process that natively, it needs to run the EVM code

**bridge-bot** 14:50
<Florian_Huc> In case of decentralized sequencing, ie if we have multiple validator voting on a block then using the latest block is ambiguous. Different validators could have different views, no?

**bridge-bot** 14:52
<vb271828> right, so you would have to specify a "speculative" version and a "safe" version

**bridge-bot** 14:52
<vb271828> that has to be part of any light client spec

**bridge-bot** 14:52
<Florian_Huc> Also I didn't get how you can determine what was the latest l1 block known by the sequencer when you replay the history. You would need to store it no?

**bridge-bot** 14:53
<vb271828> For anything that needs to be cross-L2 atomic, you would have to use the "safe" option

**bridge-bot** 14:53
<vb271828> you use the same mechanism that the L2 uses already to process deposits (re @Florian_Huc: Also I didn't get how you can determine what was the latest l1 block known by the sequencer when you replay the history. You would need to store it no?)

**bridge-bot** 14:53
<vb271828> to process deposits you have to be aware of some L1 blocks at some point. So you can piggyback off of that functionality

**bridge-bot** 14:54
<Florian_Huc> Also to deal with l1 reorg, we may need to use the latest finalized block?

**bridge-bot** 14:56
<eliastzr> are you assuming that a specific L2 core contract exposes an endpoint on L1 to verify inclusion in its tree? Is that why someone would need to use L1STATICCALL? (re @vb271828: if we want full standards compliance "for free", technically you would want not just L1SLOAD, but L1STATICCALL)

**bridge-bot** 14:56
<toml01> it depends on the implementation i guess? if you can get the current known l1 block but the precompile interface is a more generic `l1sload(l1Address, key, blockHeight)` - then it should be no issue in replay (re @Florian_Huc: Also I didn't get how you can determine what was the latest l1 block known by the sequencer when you replay the history. You would need to store it no?)

**bridge-bot** 16:52
<thegaram33> > Different validators could have different views, no?

> didn't get how you can determine what was the latest l1 block known by the sequencer when you replay the history

the exact mechanism is not in scope for rip-7728. but there are ways to do this.

for instance, we can allow (and incentivize) the current sequencer to relay one or more L1 blocks as part of their L2 block. other nodes can easily check this. if the relayed L1 block is part of the L2 state, then all nodes can evaluate l1sload calls on this consistent state.

there are different error cases:
1. sequencer relays the wrong L1 block => easy to detect and won't pass validity proof
2. sequencer does not relay available L1 blocks => could offer some incentives here
3. sequencer relays very recent blocks not yet seen by other nodes => hard to check, other nodes can only wait (re @Florian_Huc: In case of decentralized sequencing, ie if we have multiple validator voting on a block then using the latest block is ambiguous. Different validators could have different views, no?)

**bridge-bot** 16:55
<thegaram33> waiting for L1 finalization is the most conservative way. (but it conflicts with point 3. in the previous message: if a sequencer decides to relay more recent blocks, do you reject these?)

or you can optimistically relay more recent blocks (knowing that post-merge Ethereum almost never has deep reorgs). if there is an L1 reorg, the L2 ledger must reorg along with it. (re @Florian_Huc: Also to deal with l1 reorg, we may need to use the latest finalized block?)

**bridge-bot** 16:56
<thegaram33> btw here are the l1sload slides presented at the last RollCall, for anyone interested https://bit.ly/l1sload-rollcall-6

**bridge-bot** 17:40
<eliastzr> I wonder if we can build this RIP to cater the needs of the people who most need it; it seems keystore rollups and ens v2 are the most direct candidates?
are there other protocols or dapps that need this?

**bridge-bot** 22:29
<CarlBeek> As we don't have any new topics added to the RollCall agenda and I don't like having unnecessary calls, I'm canceling the upcoming call.

**bridge-bot** 22:57
<toml01> Yup, token balance snapshots for confidential voting is interesting for us too (re @eliastzr: I wonder if we can build this RIP to cater the needs of the people who most need it; it seems keystore rollups and ens v2 are the most direct candidates?
are there other protocols or dapps that need this?)


### 2024-08-14

**bridge-bot** 12:34
<thegaram33> sure, do you have any changes/additions in mind?

as Vitalik said L2 state proofs vary, so something like l1staticcall would be more suitable for these. and asking the sequencer to fetch state proofs from any (arbitrary?) L2s might be too much to build into the protocol (re @eliastzr: I wonder if we can build this RIP to cater the needs of the people who most need it; it seems keystore rollups and ens v2 are the most direct candidates?
are there other protocols or dapps that need this?)

**bridge-bot** 12:36
<eliastzr> what l1 contract do you need to call from your l2 in order to need l1staticcall? (re @thegaram33: sure, do you have any changes/additions in mind?

as Vitalik said L2 state proofs vary, so something like l1staticcall would be more suitable for these. and asking the sequencer to fetch state proofs from any (arbitrary?) L2s might be too much to build into the protocol)

**bridge-bot** 12:42
<thegaram33> since each rollup might have a different state proof, they could each deploy a verifier contract on L1 and yo'd call that from L2 using l1staticcall. this is the most generic approach.

or, building on l1sload, you can deploy the rollup-x verifier on your L2, and ask someone (e.g. the user) to submit a proof from rollup-x

**bridge-bot** 12:46
<eliastzr> as rollup sequencer, how do you prove you called the l1 contract with integrity?

**bridge-bot** 12:53
<thegaram33> create a validity proof of L1 EVM execution (that's why l1staticcall is much more complex than l1sload, at least for zkRollups 😅) (re @eliastzr: as rollup sequencer, how do you prove you called the l1 contract with integrity?)

**bridge-bot** 12:54
<RenoRen79> Using a groth proof, and the pairing precompile which shall exist, you could design a circuit proving the assessment: "i called this contract, and executed it correctly".

(you were faster)

**bridge-bot** 12:56
<eliastzr> could just run the compute statelessly in a ZK-EVM and verify a STARK? Given these inputs, the EVM execution was correct and here is the output?

**bridge-bot** 12:56
<RenoRen79> Yes you could. The thing is stark is not standardized on L1, (but definitely should), while you have pairings to run Groth.

**bridge-bot** 12:57
<vb271828> > are you assuming that a specific L2 core contract exposes an endpoint on L1 to verify inclusion in its tree?

Right. That is EIP-3668, it's something that I am trying to push to become a standard among L2s (re @eliastzr: are you assuming that a specific L2 core contract exposes an endpoint on L1 to verify inclusion in its tree? Is that why someone would need to use L1STATICCALL?)

**bridge-bot** 12:57
<eliastzr> Should it be an entrypoint in the L2’s core contract? (re @vb271828: > are you assuming that a specific L2 core contract exposes an endpoint on L1 to verify inclusion in its tree?

Right. That is EIP-3668, it's something that I am trying to push to become a standard among L2s)

**bridge-bot** 12:58
<vb271828> yeah erc3668 already specifies the name and params of a view function

**bridge-bot** 12:58
<vb271828> so you would just have the L2 core contract implement that function

**bridge-bot** 12:59
<eliastzr> I’ll push for Starknet to implement it

**bridge-bot** 13:01
<vb271828> One of the other idea that we're in the process of figuring out, btw, is moving the de-facto "config" of an L2 to _all_ being callable functions in the L2's core contract on L1

**bridge-bot** 13:01
<vb271828> So the only thing you need to know to interact with an L2 (except for RPC URLs) can just be the address

**bridge-bot** 13:02
<vb271828> similar to how ERC20 works in that sense


### 2024-08-15

**bridge-bot** 09:56
<RenoRen79> Waking up this morning with this interrogation : how to incentive L2s to respect ERC/EIPs, to improve their level ? How can we talk about mass adoption if normies are taken responsible for their L2 choices, requiring understanding of very complex concepts such as escape hatch, multisigs, optimistic vs zk roll ups ?

L2s got EIP4844 for free, related benefits shall be partially spend in security improvments. Right now L2s have more interest in distributing this value via airdrop/rewards (spring/summers/merits programms) to drag users and increase their TVL.

One possible lever would be blob costs set according to the level reached, level of compatibility with proposals.

**bridge-bot** 09:57
<vb271828> My hope is that if we make a habit of L2s and wallets upgrading and improving on various key ERCs/EIPs, then compatibility with that ecosystem becomes its own reward

**bridge-bot** 09:58
<eliastzr> > Right now L2s have more interest in distributing this value via airdrop/rewards (spring/summers/merits programms) to drag users and increase their TVL.


Not sure, it’s worth it to analyze how much of blobs “rebate” L2s translated into fee reduction for users (most fees L2s dropped 10x after blobs)

**bridge-bot** 16:03
<df0x9> We've implemented CCIP-Read (3668) to enable ENS subnames on Linea. All open source in case folks want to check it out. Happy to answer any q's and help this get adopted further (re @vb271828: > are you assuming that a specific L2 core contract exposes an endpoint on L1 to verify inclusion in its tree?

Right. That is EIP-3668, it's something that I am trying to push to become a standard among L2s)

**bridge-bot** 17:08
<eliastzr> is the entry point located in the core contract of linea? (re @df0x9: We've implemented CCIP-Read (3668) to enable ENS subnames on Linea. All open source in case folks want to check it out. Happy to answer any q's and help this get adopted further)

**bridge-bot** 17:45
<df0x9> no direct tie (re @eliastzr: is the entry point located in the core contract of linea?)


### 2024-08-17

**bridge-bot** 17:41
<eliastzr> Looking for review:D
https://github.com/starknet-io/SNIPs/pull/106 (re @eliastzr: I’ll push for Starknet to implement it)


### 2024-08-18

**bridge-bot** 16:56
<NicolasCsgy> Reverse uno you need to review mine first so you can be sure that  `storage layout is stable for the next quarter`
https://github.com/starknet-io/SNIPs/pull/102 (re @eliastzr: Looking for review:D
https://github.com/starknet-io/SNIPs/pull/106)


### 2024-08-20

**bridge-bot** 19:28
<Highlander1969> For those interested, the L2 Standards WG will be discussing     tomorrow (August 21 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-08-21

**bridge-bot** 13:21
<Highlander1969> Remimder: For those interested, the L2 Standards WG will be discussing  at the top.pf the hour  (todax, August 21 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**barnabasbusa** 14:03
15:00 GMT != 16:00 CET

**bridge-bot** 14:03
<mratsim> CET != CEST (re @ethrnd_rollcall_bot: <Barnabas> [reply]: 15:00 GMT != 16:00 CET)


### 2024-09-04

**bridge-bot** 00:30
<Highlander1969> For those interested, the L2 Standards WG will be discussing     tomorrow (September 4 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 13:32
<Highlander1969> Remimder: For those interested, the L2 Standards WG will be discussing  at the top.pf the hour  (todax, September 4 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) the WGs L2 Transaction Status proposal 
https://ethereum-magicians.org/t/rip-idea-l2-transaction-status-standard/20511/5 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-09-09

**ioana2515** 22:24
Do you plan to schedule some calls on discord as well? It’s challenging to keep up with the notifications. <:eth:595688122163920896>


### 2024-09-10

**bridge-bot** 12:14
<Indistinguishible> Has anyone already started thinking about standardizing the APIs for TEE attestations for L2 blocks? I understand that everyone does it slightly differently, but for the integration with various block explorers it would make sense to have at least some consistency across different APIs

**bridge-bot** 12:33
<RenoRen79> Hi, interesting topic !

By the way TEE attestations always use the same public key. We did not have a lot of success with our "precomputations-powered'  verification for passkeys, because the required tx to amortize them is around 20. While uncertain for wallet, it is quickly amortized for TEE.

Once there, the cost of any curve verification with precomputation is 3 times lower than without (Daimo/FCL/SCL without prec). 

While EIP7212 not deployed on mainet, or for any other curve, do not hesitate to reach us for a large gas fee reduction (from 340/220 using Daimo/FCL).

(We authored https://eprint.iacr.org/2023/939, https://github.com/rdubois-crypto/FreshCryptoLib, and https://github.com/get-smooth/crypto-lib, deployed by SoulWallet, Coinbase Smartwallet, etc). (re @Indistinguishible: Has anyone already started thinking about standardizing the APIs for TEE attestations for L2 blocks? I understand that everyone does it slightly differently, but for the integration with various block explorers it would make sense to have at least some consistency across different APIs)

**bridge-bot** 19:58
<adietrichs> RollCall #7 in ~18 hours:

We'll have some topics related to the planned future L1 Pectra hard fork, and then a section on L2 transaction standards.

- Agenda: https://github.com/ethereum/pm/issues/1134
- September 11, 14:00 UTC
- Zoom link posted here just before the call


### 2024-09-11

**bridge-bot** 13:40
<adietrichs> RollCall #7 in ~20 mins:

- Agenda: https://github.com/ethereum/pm/issues/1134
- Call: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**ioana2515** 18:22
Can we download <@826829234685214772> from some App Store?

**empir.ether** 19:32
What is it you want to download?

**ioana2515** 19:35
The schedule of the meeting

**empir.ether** 19:37
I just think it’s with GitHub


### 2024-09-12

**abcoathup** 01:52
<@415548822983278593> is there a summary of decisions/actions for RollCall #7 that I can add to: https://ethereum-magicians.org/t/rollcall-7-september-11-2024/20707

**ioana2515** 02:08
Could you please post the link?


### 2024-09-13

**abcoathup** 22:59
RIP-7767: https://github.com/ethereum/RIPs/pull/37


### 2024-09-16

**bridge-bot** 15:47
<Highlander1969> For those of you who are interested, the Ethereum Open Communities L2 Standards WG just released a paper on the usage of existing identity standards and tooling with regard to a cross-chain L2 keystone. Feedback is welcome:
https://entethalliance.org/w3cs-did-and-vc-technology-can-help-with-ethereums-three-transitions/


### 2024-09-18

**bridge-bot** 07:38
<Highlander1969> For those interested, no Ethereum Open Community Projects L2 WG meeting tomorrow due to breakout rollcall session on L2 Transaction Status spec next Wednesday.

https://github.com/ethereum-oasis-op/L2/pull/55


### 2024-09-23

**bridge-bot** 19:22
<Highlander1969> @adietrichs @CarlBeek just circling back on the action items from the last roll call meeting -- can we schedule and promote.the RollCall Breakout session for the L2 Transaction Status for October 2 same time as RollCall 14:00 UTC and the RollCall Breakout session on the L2 Traansaction Fee API spec on October 23 at 14:00 UTC?

You can use the following zoom link: https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 19:22
<Highlander1969> Lmk


### 2024-09-25

**bridge-bot** 18:12
<Highlander1969> @adietrichs @CarlBeek 👆


### 2024-10-02

**bridge-bot** 02:04
<Highlander1969> Remimder: RollCall Breakout Session on L2 Transaction Status spec will be October 2 at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 13:26
<Highlander1969> Remimder: RollCall Breakout Session on L2 Transaction Status spec will be today at 7 am PT / 10 am ET / 14:00 GMT / 16:00 CET / 6:30 pm IST 

PR for standard is here: https://github.com/ethereum-oasis-op/L2/pull/55

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-10-08

**bridge-bot** 20:32
<CarlBeek> RollCall #8 in ~17.5 hours:

- @wilsoncusack from Base will be presenting RIP-7755 on Cross-L2 calls.
- Updates on the L1 Pectra hard-fork
- Announcement of a breakout on the future of the EVM on L2


Info:
- Agenda: https://github.com/ethereum/pm/issues/1170
- October 9, 14:00 UTC
- Zoom link posted here just before the call


### 2024-10-09

**abcoathup** 01:48
<@550420431744794624> can someone after the call share a summary of actions/decisions either here or on Eth Magicians: https://ethereum-magicians.org/t/rollcall-7-october-9-2024/21311

**bridge-bot** 03:55
<CarlBeek> absolutely!

**bridge-bot** 13:01
<CarlBeek> RollCall #8 in 1 hour:

- @wilsoncusack from Base will be presenting RIP-7755 on Cross-L2 calls.
- Updates on the L1 Pectra hard-fork
- Announcement of a breakout on the future of the EVM on L2


Info:
- Agenda: https://github.com/ethereum/pm/issues/1170
- October 9, 14:00 UTC
- Zoom link: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:00
<CarlBeek> RollCall now

**bridge-bot** 21:32
<cyp0x> what was the breakout on the future of EVM on L2? 👀

**bridge-bot** 21:33
<shemnon> Announcement of the breakout room in 2 weeks.  Same time - eth o'clock


### 2024-10-10

**abcoathup** 22:45
<@550420431744794624> Are you still going to do a summary of actions/decisions from RollCall #8?

Looks like it was:
* RIP7755 cross-L2 calls presentation (Wilson said he sent you the PDF of the presentation, can you share it?)
* Pectra upgrade expected Q1 2025 
* upcoming breakout on future of EVM on L2

**carlbeek** 22:45
yup, I’ll post it tomorrow


### 2024-10-22

**bridge-bot** 19:24
<adietrichs> RollCall breakout in ~19 hours:

I'll be giving a presentation on our view on the paths forward for L2 EVM equivalence, and the next phase of RollCall.
Should be a good one, looking forward to seeing you tomorrow!

Info:
- Agenda: https://github.com/ethereum/pm/issues/1171
- October 23, 14:00 UTC
- Zoom link posted here just before the call

**bridge-bot** 20:41
<adietrichs> Also filled in a basic agenda just now, and slightly changed the title to "EVM Equivalence on L2: Past, Present, Future", to be a bit more precise. (re @adietrichs: RollCall breakout in ~19 hours:

I'll be giving a presentation on our view on the paths forward for L2 EVM equivalence, and the next phase of RollCall.
Should be a good one, looking forward to seeing you tomorrow!

Info:
- Agenda: https://github.com/ethereum/pm/issues/1171
- October 23, 14:00 UTC
- Zoom link posted here just before the call)

**abcoathup** 23:36
<@415548822983278593> can you please share the slides for your presentation?  
Also can we get a short summary of any actions/decisions either in the agenda/here/EthMagicians. Thanks.  https://ethereum-magicians.org/t/rollcall-8-1-breakout-future-of-the-evm-on-l2-october-23-2024/21312


### 2024-10-23

**bridge-bot** 13:02
<CarlBeek> RollCall breakout on EVM Equivalence on L2: Past, Present, Future in ~1 hour:

Info:
- Agenda: https://github.com/ethereum/pm/issues/1171
- October 23, 14:00 UTC
- Zoom Link: Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/85171504447?pwd=bB20IxMapBtuDcTHxzKIZAofOwL7gK.1


### 2024-10-24

**abcoathup** 05:45
<@415548822983278593> & <@550420431744794624> can you please share the slides?
Can we get a short summary of any actions/decisions either in the agenda/here/EthMagicians. Also can you upload the video.  Thanks. 
https://ethereum-magicians.org/t/rollcall-8-1-breakout-future-of-the-evm-on-l2-october-23-2024/21312

**bridge-bot** 08:32
<jmederos> Hello everyone. Here is a revised version of the doc I shared yesterday regarding rollup-geth, as an ethmagicias post. Looking forward to your feedback.

 https://ethereum-magicians.org/t/introducing-rollup-geth/21458


### 2024-10-25

**abcoathup** 23:30
Pinging again for the slides/video of RollCall 8.1.


### 2024-10-26

**bridge-bot** 01:25
<adietrichs> Link to the slides:

**bridge-bot** 01:25
<adietrichs> https://docs.google.com/presentation/d/12t-7bG7bgOh02wQlmrcJrwkEuV5HI_CJux7bIepertE/

**bridge-bot** 01:26
<adietrichs> @CarlBeek will share the video when it is up on youtube. (re @ethrnd_rollcall_bot: <abcoathup> Pinging again for the slides/video of RollCall 8.1.)

**abcoathup** 01:36
Thank you.  I have added slides to Eth Magicians and will look out for the video.

**abcoathup** 01:38
RollCall 8.1 recording: https://www.youtube.com/watch?v=fDIiO63QJog


### 2024-11-01

**bridge-bot** 20:15
<rudolf6> Quick plug for this event, as it's especially relevant for folks here :)
https://ethinteropforum.com

- Nov 16th in Bangkok
- limited in-person capacity (~200), priority to those actively working on interop
- also will be recorded / public livestream
- event kicks off with panel of L2 founders discussing eth-wide interop, followed by breakout room discussions

Please rsvp asap if interested! DM w/ any questions 🙏


### 2024-11-11

**bridge-bot** 04:42
<thegaram33> hey all, we'll have 2 sessions about L1SLOAD at Devcon. (we previously presented this at Rollcall.)

workshop on Tuesday at 2pm: https://app.devcon.org/schedule/ERQ7N3

talk on Thursday at 5:50pm: https://app.devcon.org/schedule/VRXWFH

RIP: https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7728.md

would love to discuss this topic with other L2 teams after either of these sessions (or find me anytime during Devcon)


### 2024-11-12

**bridge-bot** 05:52
<pajicf> Does someone know where the "L2 Collaboration ground" is located at the venue?


### 2024-11-19

**bridge-bot** 07:08
<NicolasCsgy> Welcome brothers 🤗 (re @NatanGranit: )

**bridge-bot** 08:09
<abdelstark> Thank you brother 🫶 (re @NicolasCsgy: Welcome brothers 🤗)

**bridge-bot** 09:31
<OhadStarkWare> Hey @NicolasCsgy and everyone, great to be here! 

When is the next rollcall? Looking forward to join! (ohad@starkware.co)

**bridge-bot** 09:43
<NicolasCsgy> Edit : The next rollcall is december 11th. The 4th we will have a breakout about the L2 EVM common core. But don't run away Starknet brothers the L2 EVM loves you too.

You can find all the calls listed here : 
https://github.com/ethereum/pm/issues/
The zoom link will be shared on the Eth R&D discord https://discord.com/invite/qGpsxSA

The google agenda for all the protocol calls is : https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t (re @OhadStarkWare: Hey @NicolasCsgy and everyone, great to be here! 

When is the next rollcall? Looking forward to join! (ohad@starkware.co))

**bridge-bot** 10:41
<adietrichs> Dec 4th is the "L2 EVM Common Core" breakout call. I'll add a separate github issue for it.
The next rollcall then is indeed on the 11th. (re @NicolasCsgy: The next rollcall is december 11th but we could maybe have it december 4th @CarlBeek ? The 4th was the date in Ansgar's talk at Devcon. And the 11th seems a bit far. 

You can find all the calls listed here : 
https://github.com/ethereum/pm/issues/
The zoom link will be shared on the Eth R&D discord https://discord.com/invite/qGpsxSA

The google agenda for all the protocol calls is : https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t)


### 2024-11-26

**bridge-bot** 18:59
<Highlander1969> For those interested, the L2 Standards WG will be discussing     tomorrow (November 27, at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) 

PR for L2 Transaction Status standard: https://github.com/ethereum-oasis-op/L2/pull/55

PR for L2 Transaction Fee API standard: https://github.com/ethereum-oasis-op/L2/pull/53

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-11-27

**bridge-bot** 04:48
<ranchalp> I wanted to share a write-up on rollups and their trade-offs. While rollups improve scalability with higher throughput and lower costs, they don’t reduce latency at Ethereum L1-level security. Faster-than-Ethereum latencies come with risks like double spends, and it’s important we address these transparently.
Would love to hear your thoughts! Full write-up here: https://hackmd.io/HjhzbAu3SkGsNW_Q3-veJg?both.

**bridge-bot** 06:47
<NatanGranit> @OhadStarkWare (re @Highlander1969: For those interested, the L2 Standards WG will be discussing     tomorrow (November 27, at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) 

PR for L2 Transaction Status standard: https://github.com/ethereum-oasis-op/L2/pull/55

PR for L2 Transaction Fee API standard: https://github.com/ethereum-oasis-op/L2/pull/53

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09)

**bridge-bot** 11:20
<OhadStarkWare> hey @ranchalp  a real interesting piece that indeed show-cases a real issue. I want to offer another potential mitigation which we consider whether to include within Starknet decentralization - have proofs for consensus available relatively soon after a block is finalized (probably order of magnitude slower than block-time on SN, but also multiple orders of magnitude faster than L1 finality).

People that are afraid from this kind of attack can wait until tx reaches this status and then immediately submit the state on L1 (its not a perfect mitigation - because there could be a race condition here with a malicious revert, but nonetheless could be a worthwhile direction to explore) (re @ranchalp: I wanted to share a write-up on rollups and their trade-offs. While rollups improve scalability with higher throughput and lower costs, they don’t reduce latency at Ethereum L1-level security. Faster-than-Ethereum latencies come with risks like double spends, and it’s important we address these transparently.
Would love to hear your thoughts! Full write-up here: https://hackmd.io/HjhzbAu3SkGsNW_Q3-veJg?both.)

**bridge-bot** 11:37
<ranchalp> Interesting approach! I will add it to the doc (re @OhadStarkWare: hey @ranchalp  a real interesting piece that indeed show-cases a real issue. I want to offer another potential mitigation which we consider whether to include within Starknet decentralization - have proofs for consensus available relatively soon after a block is finalized (probably order of magnitude slower than block-time on SN, but also multiple orders of magnitude faster than L1 finality).

People that are afraid from this kind of attack can wait until tx reaches this status and then immediately submit the state on L1 (its not a perfect mitigation - because there could be a race condition here with a malicious revert, but nonetheless could be a worthwhile direction to explore))

**bridge-bot** 14:35
<Highlander1969> Reminder gor those interested, the L2 Standards WG will be discussing  today (November 27, at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) 

PR for L2 Transaction Status standard: https://github.com/ethereum-oasis-op/L2/pull/55

PR for L2 Transaction Fee API standard: https://github.com/ethereum-oasis-op/L2/pull/53

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09


### 2024-12-04

**bridge-bot** 11:04
<adietrichs> Reminder: RollCall breakout in ~3 hours!
Agenda: https://github.com/ethereum/pm/issues/1201
Zoom link posted here just before the call

**bridge-bot** 11:04
<adietrichs> This one hopefully going to be an interesting one! It's the L2 EVM Common Core kickoff.
The idea is to discuss the general approach, and then review candidate RIPs / EIPs / features for a potential first common core version.

If you can't make it - no worries! We'll give a summary of the call on next week's regular next RollCall.

**bridge-bot** 13:52
<adietrichs> call in ~8min.
zoom link:
https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1 (re @adietrichs: Reminder: RollCall breakout in ~3 hours!
Agenda: https://github.com/ethereum/pm/issues/1201
Zoom link posted here just before the call)

**bridge-bot** 15:09
<thegaram33> the distinction between Common Core and rollup-geth cleared things up for me.

Common Core is a "rollup standard" that devs, wallets, etc. can use to figure out which EIPs/RIPs a rollup supports. I, as a rollup operator, can claim that my rollup is "CCv1 compliant" (and this is verifiable through audits, standard tests, etc.)

rollup-geth will implement the Common Core, and maybe many other EIPs and RIPs as well on an opt-in basis.

from a zk rollup perspective I'm not sure how useful rollup-geth will be. since the main complexity of our work is not implementing features on the node/sequencer, but implementing the zk verification part. and geth is not something that you can easily run on a zkVM.

**bridge-bot** 15:13
<n_0_0_0_0_0> What we aim to do is to write encapsulated/modular code and we plan to look into the different`L2-geth` implementations when designing "features";  this is to say, what you could get "for free" from `rollup-geth` is easier, or hopefully even cherry-pick or copy/paste,  "feature implementation"

**bridge-bot** 15:15
<eliastzr> this sounds like it intersects with conversations we had about rollup configuration registries on L1

one could technically make CCv1 a set of standards that rollups could pick from and notify in their L1 config contracts which rips they follow?

cc @vb271828 (re @thegaram33: the distinction between Common Core and rollup-geth cleared things up for me.

Common Core is a "rollup standard" that devs, wallets, etc. can use to figure out which EIPs/RIPs a rollup supports. I, as a rollup operator, can claim that my rollup is "CCv1 compliant" (and this is verifiable through audits, standard tests, etc.)

rollup-geth will implement the Common Core, and maybe many other EIPs and RIPs as well on an opt-in basis.

from a zk rollup perspective I'm not sure how useful rollup-geth will be. since the main complexity of our work is not implementing features on the node/sequencer, but implementing the zk verification part. and geth is not something that you can easily run on a zkVM.)


### 2024-12-05

**abcoathup** 02:34
<@415548822983278593> can you share the recording, any slides and a summary of the breakout including any decisions/actions?
https://ethereum-magicians.org/t/rollcall-8-2-breakout-l2-evm-common-core-kickoff-december-4-2024/21964


### 2024-12-09

**bridge-bot** 22:48
<lightclient> does anyone use eth_feeHistory for info on blob fee market? if so do you use the gas used ratio?


### 2024-12-10

**bridge-bot** 17:12
<Highlander1969> Reminder for those interested, the L2 Standards WG will continue discussing tomorrow, Wednesday (December 11, at 7 am PT / 10 am ET / 15:00 GMT / 16:00 CET / 6:30 pm IST ) 

PR for L2 Transaction Status standard: https://github.com/ethereum-oasis-op/L2/pull/55

PR for L2 Transaction Fee API standard: https://github.com/ethereum-oasis-op/L2/pull/53

Meeting zoom link is here:
https://us02web.zoom.us/j/81599021689?pwd=VmxPVUNCVmE5RkkweGY1YmN1OWMrZz09

**bridge-bot** 23:08
<CarlBeek> RollCall #9 is happening in 15 hours,

Notable discussion points are:
- EIP-7762 - Increase `MIN_BASE_FEE_PER_BLOB_GAS`
- Discussion about removing `eth_feeHistory`, of specfic interest to L2s is [`blobGasUsedRatio`](https://github.com/ethereum/execution-apis/blob/7c9772f95c2472ccfc6f6128dc2e1b568284a2da/src/eth/fee_market.yaml#L102)

Your feedback on these points will help shape decisions made on the L1, so if either of these are relevant to you, make sure you have a representative present.

When: Dec 11, 14h00 UTC
Agenda: https://github.com/ethereum/pm/issues/1172
Zoom link posted here just before the call

**bridge-bot** 23:13
<timbeiko> > Your feedback on these points will help shape decisions made on the L1, so if either of these are relevant to you, make sure you have a representative present.

To make this even more explicit: we are making final decisions on Pectra specs on this Thursday's AllCoreDevs. Whether to include EIP-7762 or not is the biggest remaining item. *If you have feedback, whether positive or negative, please try and communicate it on the call (or async ahead of time if you can't join).* (re @CarlBeek: RollCall #9 is happening in 15 hours,

Notable discussion points are:
- EIP-7762 - Increase MIN_BASE_FEE_PER_BLOB_GAS
- Discussion about removing eth_feeHistory, of specfic interest to L2s is [blobGasUsedRatio](https://github.com/ethereum/execution-apis/blob/7c9772f95c2472ccfc6f6128dc2e1b568284a2da/src/eth/fee_market.yaml#L102)

Your feedback on these points will help shape decisions made on the L1, so if either of these are relevant to you, make sure you have a representative present.

When: Dec 11, 14h00 UTC
Agenda: https://github.com/ethereum/pm/issues/1172
Zoom link posted here just before the call)


### 2024-12-11

**bridge-bot** 00:35
<ivokub> Hi, I'm Ivo from Linea and just joined the group. Has there been any additional discussion/consensus on EIP-7667 (hash function gas repricing) after it was discussed last time in spring? I'd volunteer to collect benchmarks for proving costs on different zkEVMs and effect on transaction gas cost for some samples of transactions to figure out what should the gas multiplier be. (re @eliastzr: As soon as Stone and later Stwo is easily runnable in a docker on Kakarot I’d be happy to contribute to the open benchmark effort)

**bridge-bot** 07:16
<eliastzr> benchmarks would be welcome!! 🙏 (re @ivokub: Hi, I'm Ivo from Linea and just joined the group. Has there been any additional discussion/consensus on EIP-7667 (hash function gas repricing) after it was discussed last time in spring? I'd volunteer to collect benchmarks for proving costs on different zkEVMs and effect on transaction gas cost for some samples of transactions to figure out what should the gas multiplier be.)

**bridge-bot** 07:18
<eliastzr> my guess is that what you’ll be benchmarking are the builtin/precompiles/accelerated chips for hashes by different zkevm(/zkvm) teams for non-zk friendly hashes

**bridge-bot** 07:18
<eliastzr> but this is a great idea 💡 (re @ivokub: Hi, I'm Ivo from Linea and just joined the group. Has there been any additional discussion/consensus on EIP-7667 (hash function gas repricing) after it was discussed last time in spring? I'd volunteer to collect benchmarks for proving costs on different zkEVMs and effect on transaction gas cost for some samples of transactions to figure out what should the gas multiplier be.)

**bridge-bot** 08:12
<ivokub> Exactly - to see what is the runtime for proving hashes only compared to average transaction (per gas). And to figure out what is the overhead. There has been a lot of improvements recently. (re @eliastzr: my guess is that what you’ll be benchmarking are the builtin/precompiles/accelerated chips for hashes by different zkevm(/zkvm) teams for non-zk friendly hashes)

**bridge-bot** 08:13
<eliastzr> would love to help for kakarot (re @ivokub: Exactly - to see what is the runtime for proving hashes only compared to average transaction (per gas). And to figure out what is the overhead. There has been a lot of improvements recently.)

**bridge-bot** 10:26
<drortirosh> /zkvm

**bridge-bot** 13:00
<CarlBeek> Reminder RollCall #9 starts in 1 hour:

Agenda: https://github.com/ethereum/pm/issues/1172
Zoom: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 13:18
<adietrichs> I think a more abstract question here is the L2 EVM angle. Traditionally, with L2s following the L1 EVM changes, it would be a reasonable discussion to ask "should the L1 change its pricing in a way to make L2s that copy that spec change run more efficiently?", but a big part of my intentions behind embracing RIPs and the L2ECC is to give each layer the execution system that is optimally tailored to its needs.

So in that sense, I would much prefer having the conversation of "what would it take for just the zk rollups to ship this as an RIP?", with the idea that optimistic rollups and L1 would only ship it once zk proving performance becomes relevant there. (re @ivokub: Hi, I'm Ivo from Linea and just joined the group. Has there been any additional discussion/consensus on EIP-7667 (hash function gas repricing) after it was discussed last time in spring? I'd volunteer to collect benchmarks for proving costs on different zkEVMs and effect on transaction gas cost for some samples of transactions to figure out what should the gas multiplier be.)

**bridge-bot** 13:20
<eliastzr> So step 1: make it a optional RIP, that ZK-EVMs will probably adopt
step 2: when ORUs switch to ZK they’ll adopt it too
step 3: when L1 becomes Zk, this RIP will be converted to an EIP (re @adietrichs: I think a more abstract question here is the L2 EVM angle. Traditionally, with L2s following the L1 EVM changes, it would be a reasonable discussion to ask "should the L1 change its pricing in a way to make L2s that copy that spec change run more efficiently?", but a big part of my intentions behind embracing RIPs and the L2ECC is to give each layer the execution system that is optimally tailored to its needs.

So in that sense, I would much prefer having the conversation of "what would it take for just the zk rollups to ship this as an RIP?", with the idea that optimistic rollups and L1 would only ship it once zk proving performance becomes relevant there.)

**bridge-bot** 13:20
<adietrichs> yes, at least that would be the "rollcall philosophy" approach to that!

**bridge-bot** 13:20
<eliastzr> But time lapses between spaces might change the reality of this

**bridge-bot** 13:21
<eliastzr> since keccak was v expensive a year ago in ZK, now it’s less true

**bridge-bot** 13:21
<adietrichs> yes, good example

**bridge-bot** 13:24
<adietrichs> to flag this though - this is a general conversation we should be having as we are nearing the point where we have the tools that would enable L2s to more decisively fork off of the L1 execution spec (enabled by L2ECC and having all clients (in the geth case via rollup-geth) now embracing RIPs). E.g. my understanding is that @justindrake and @vb271828 have in the past argued for keeping L1 and L2 execution specs tightly coupled, to keep a path open to native rollups in the future (re @adietrichs: yes, at least that would be the "rollcall philosophy" approach to that!)

**bridge-bot** 13:25
<adietrichs> of course, we could get to a similar future via L2ECC - maybe if we ever ship enshrined rollup verification, there could be two targets available, L1 and L2 common core

**bridge-bot** 13:25
<adietrichs> (it's of course currently highly speculative whether L1 will ever go in that direction to begin with)

**bridge-bot** 13:55
<ivokub> I guess it could be also interesting to see how it could work as a RIP - if it doesn't work out there is always an option to fallback to EIP process.

From Linea's point of view, we want to keep supporting multiple clients and in this case adapting RIPs would require maintaining several forks (for now geth, Besu, Erigon and Nethermind). And in that context, I am not too sure it would be sustainable.

**bridge-bot** 13:57
<CarlBeek> EIPs are always an option and if you have reason to think that some feature is important for mainnet and is likely to ship on L1, then you should start with an EIP.

**bridge-bot** 13:59
<adietrichs> bumping call link for the call now, see you all on there 🙂 (re @CarlBeek: Reminder RollCall #9 starts in 1 hour:

Agenda: https://github.com/ethereum/pm/issues/1172
Zoom: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1)

**bridge-bot** 14:00
<CarlBeek> RollCall #9 starts now

Agenda: https://github.com/ethereum/pm/issues/1172
Zoom: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:42
<adietrichs> As discussed on the call just now, two next steps for the L2 Execution Common Core (formerly L2 EVM Common Core):

- we have a working group for exploring the possible scope for a L2ECC v1: https://t.me/+gadsOqat4K01ZDhi

- we'll have a second L2ECC brekout call on January 22: https://github.com/ethereum/pm/issues/1215

**bridge-bot** 14:43
<adietrichs> no worries if you don't have the bandwidth for joining the working group, the intention is just to keep the conversation going so that we have progress to talk about on that next breakout call. there won't be any decisions made within the working group before then.

**bridge-bot** 15:17
<stanbreadless> Just in case to follow up: the feeHistory changes / EIP7762 don’t affect zkSync

Also, about the 32-byte chain id, I was referring to this ERC: https://github.com/ethereum/ERCs/pull/735 <@543900561460822016>

**bridge-bot** 17:11
<francisli000> Hey y'all, Francis from Base here 👋, looking forward to working together!

**bridge-bot** 17:29
<cyp0x> should we create a shared calendar that people here can subscribe to so that we can block the slot in our agendas? i keep missing it because of other calls 🤦‍♂️

**bridge-bot** 17:30
<cyp0x> that would probably increase attendance and engagement

**bridge-bot** 17:32
<NicolasCsgy> Hello and welcome, 

You can find all the calls listed here : 
https://github.com/ethereum/pm/issues/
The zoom link will be shared on the Eth R&D discord https://discord.com/invite/qGpsxSA

The google agenda for all the protocol calls is : https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

Recordings are here :
https://www.youtube.com/@EthereumProtocol/videos (re @cyp0x: should we create a shared calendar that people here can subscribe to so that we can block the slot in our agendas? i keep missing it because of other calls 🤦‍♂️)

**bridge-bot** 17:33
<NicolasCsgy>  (re @NicolasCsgy: Hello and welcome, 

You can find all the calls listed here : 
https://github.com/ethereum/pm/issues/
The zoom link will be shared on the Eth R&D discord https://discord.com/invite/qGpsxSA

The google agenda for all the protocol calls is : https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

Recordings are here :
https://www.youtube.com/@EthereumProtocol/videos)

**bridge-bot** 17:52
<cyp0x> this is great - thank you so much! (re @NicolasCsgy: Hello and welcome, 

You can find all the calls listed here : 
https://github.com/ethereum/pm/issues/
The zoom link will be shared on the Eth R&D discord https://discord.com/invite/qGpsxSA

The google agenda for all the protocol calls is : https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

Recordings are here :
https://www.youtube.com/@EthereumProtocol/videos)


### 2024-12-12

**abcoathup** 00:45
RollCall #9: https://ethereum-magicians.org/t/rollcall-9-december-11-2024/21322

Can anyone provide a summary of actions/decisions?

**bridge-bot** 09:17
<thegaram33> here are my notes:

- Pectra scope is almost final (see EIP-7600). earliest it will happen in March/April 2025.

- EIP-7702 will be included in Pectra. spec is almost final, no big changes expected.

- Pectra will increase target/max block count from 3/6 to 6/9 (i.e. base fee can change -14% ~ +8% in each block). more throughput for DA!

- there's a proposal EIP-7762 to set a floor price for blob base fee so that it does not fluctuate that much during price discovery. based on this call this EIP probably won't be included in Pectra.

- discussed some possible changes to how blob gas is tracked in the `eth_feeHistory` API. it seems most rollups don't use this API extensively.

- "Common Core" discussion (aka L2ECC) is still ongoing, the next breakout call will happen on 22 Jan, and there is a working group Telegram channel.

I guess there are no action items, apart form getting involved in L2ECC. (re @ethrnd_rollcall_bot: <abcoathup> RollCall #9: https://ethereum-magicians.org/t/rollcall-9-december-11-2024/21322

Can anyone provide a summary of actions/decisions?)

**bridge-bot** 13:13
<cyp0x> thank you!! what is the common core telegram group? (re @thegaram33: here are my notes:

- Pectra scope is almost final (see EIP-7600). earliest it will happen in March/April 2025.

- EIP-7702 will be included in Pectra. spec is almost final, no big changes expected.

- Pectra will increase target/max block count from 3/6 to 6/9 (i.e. base fee can change -14% ~ +8% in each block). more throughput for DA!

- there's a proposal EIP-7762 to set a floor price for blob base fee so that it does not fluctuate that much during price discovery. based on this call this EIP probably won't be included in Pectra.

- discussed some possible changes to how blob gas is tracked in the eth_feeHistory API. it seems most rollups don't use this API extensively.

- "Common Core" discussion (aka L2ECC) is still ongoing, the next breakout call will happen on 22 Jan, and there is a working group Telegram channel.

I guess there are no action items, apart form getting involved in L2ECC.)

**bridge-bot** 13:35
<thegaram33> this one :) (re @adietrichs: As discussed on the call just now, two next steps for the L2 Execution Common Core (formerly L2 EVM Common Core):

- we have a working group for exploring the possible scope for a L2ECC v1: https://t.me/+gadsOqat4K01ZDhi

- we'll have a second L2ECC brekout call on January 22: https://github.com/ethereum/pm/issues/1215)


### 2024-12-13

**abcoathup** 00:19
Thanks thegaram33 for the notes 🙏

**bridge-bot** 02:21
<randomishwalk> not directly rollcall related but if L2 folks have thoughts on statelessness, reach out :)

https://x.com/rudolf6_/status/1867370874271412589?s=46

**bridge-bot** 08:27
<eliastzr> who is working on stark binary trees? we’d love to chat 💬 (re @randomishwalk: not directly rollcall related but if L2 folks have thoughts on statelessness, reach out :)

https://x.com/rudolf6_/status/1867370874271412589?s=46)

**bridge-bot** 12:03
<NicolasCsgy> Sure let me connect you guys

**bridge-bot** 12:21
<n_0_0_0_0_0> As many of you already know, we've been experimenting with implementing various RIPs/EIPs in `rollup-geth`, here is link to ETHMagicians post summarising our experience and learning so far. As always any feedback is appreciated :)
https://ethereum-magicians.org/t/introducing-rollup-geth/21458/7


### 2024-12-24

**bridge-bot** 15:50
<arikgal> Hi all,
I hope this fits in here:
Trying to make sense of all the permutations of Gas calculation schemes in the ecosystem.
my initial mapping is:
1. EVM compatible - post-london fork calculation
2. Old EVM compatible - pre-london fork calculation
3. Two-level fee - Splitting the fee for L2 costs (hopefully EVM compatible) and L1 (DA) costs
4. eip-4844 blob calculation (maybe part of #1?)

Then there are some other schemes I consider more "custom".
Do you agree or have a better framework for this?

**bridge-bot** 15:52
<arikgal> and no urgency can wait after the holiday for anyone celebrating, appreciate the different opinions here - happy holidays :)

**bridge-bot** 16:01
<Highlander1969> @arikgal we are talking about multi-dimensional fee markets. There are different notions of gas and those are priced differently. L2s can have additional fees too. Happy to chat in more detail. DM me if you want (re @arikgal: Hi all,
I hope this fits in here:
Trying to make sense of all the permutations of Gas calculation schemes in the ecosystem.
my initial mapping is:
1. EVM compatible - post-london fork calculation
2. Old EVM compatible - pre-london fork calculation
3. Two-level fee - Splitting the fee for L2 costs (hopefully EVM compatible) and L1 (DA) costs
4. eip-4844 blob calculation (maybe part of #1?)

Then there are some other schemes I consider more "custom".
Do you agree or have a better framework for this?)

**bridge-bot** 17:18
<arikgal> Thanks - reached out to discuss further - understanding it's probably a future looking discussion.
Looking at today's situation - an L2 might be "EVM compatible" and have pre-london gas calculation or separate fees for Execution/Data and this is one of the places where divergence of implementations is one of the most diverse in EVM compatible chains (as far as I see them). So some level of agreed upon categorization here might be interesting/useful.

I'm assuming CommonCore would calculate the basic post-london fork way, right?


### 2025-01-13

**cesinha1230931** 04:20
<@826829234685214772>


### 2025-01-15

**bridge-bot** 15:31
<NicolasCsgy> Hey guys - L2 Interop Working Group in 90 min -  https://github.com/ethereum/pm/issues/1229

Meeting Info:
Time/Date: Jan 15, 2025, 17:00-18:00 UTC
sign up for calendar invite here
Zoom: https://ethereumfoundation.zoom.us/j/89569077828?pwd=sACQiWQLKbDxI5vEEyAz5QHi490uRK.1

Agenda
chain-specific addresses (ERC-7828 (https://ethereum-magicians.org/t/erc-7828-chain-specific-addresses-using-ens/21930))
cross-chain messaging standards (see list here (https://notes.ethereum.org/-iCuX3YpTHK-GAkaMOu6oQ?view#3-Cross-chain-messaging-amp-shared-bridges))
RIP-7859 (https://github.com/ethereum/RIPs/blob/master/RIPS/rip-xxxx.md): Store L1 origin data and historic L2 block hashes in L2 state


### 2025-01-21

**bridge-bot** 14:40
<stanbreadless> Hey, was there any update on whether chain id could be amended to be 32 bytes in EIP7702 to be future compatilbe with the other eips?

cc @lightclient (re @stanbreadless: Just in case to follow up: the feeHistory changes / EIP7762 don’t affect zkSync

Also, about the 32-byte chain id, I was referring to this ERC: https://github.com/ethereum/ERCs/pull/735 @lightclient)

**bridge-bot** 14:47
<lightclient> it’s already been updated to 32 bytes


### 2025-01-23

**bridge-bot** 09:48
<drjones1> Hi all! Anyone thoughts on tx data vs state diff compression efficiency? 

https://x.com/jonastheis_/status/1882349755763986460

**bridge-bot** 15:21
<Highlander1969> @drjones1 the tweet talks about L2 costs per blob. The reason why there is no significant difference between, for example, era and linea, is because both post the tx call data to the blob. The same holds for optimistic rollups.

The primary difference between the rollups is what is still posted on the L1 and there the difference between e.g. starknet and a zk rollup is the proof size kb vs bytes (re @drjones1: Hi all! Anyone thoughts on tx data vs state diff compression efficiency? 

https://x.com/jonastheis_/status/1882349755763986460)

**bridge-bot** 15:38
<thegaram33> zksync era posts state diffs, not transaction data.

**bridge-bot** 15:38
<thegaram33> the avg cost associated with proof size and verification cost can be reduced very effectively by proof aggregation. the same does not apply to DA costs, there's a limit to how well you can compress tx data.

**bridge-bot** 16:04
<Highlander1969> Proof aggregation and recursion is already done by the zk-rollups. All except starknet post zk-snarks where the primary difference on the snark side is the number and size of public inputs. Snarks are by definition succinct aka small aka a few hundred bytes. Starknet also uses proof aggregation but of starks and the final starkproof is about vs bytes. FYI all rollups use starks because of proof generation costs, and then most wrap the final stark proof into a snark. (re @thegaram33: the avg cost associated with proof size and verification cost can be reduced very effectively by proof aggregation. the same does not apply to DA costs, there's a limit to how well you can compress tx data.)

**bridge-bot** 16:44
<thegaram33> yeah. my point is that you can reduce on-chain proof verification cost by aggregating multiple proofs into a single proof (most zk rollups already do this).

that's why there's more concern about DA cost (as opposed to finalization costs) as blobs are getting more expensive.

and, as @drjones1 is pointing out, DA for state diff rollups is supposed to be cheaper than DA for transaction data rollups. but of course this also depends on the tx state access pattern, aggregation window, how they encode state diffs, etc.

**bridge-bot** 17:18
<eliastzr> i would argue that we need more validiums, for most chains having alternative DA is good enough

**bridge-bot** 17:49
<Highlander1969> Verifiably correct, and available with enough economic security guarantees. Remember, you can sue the DTCC if they screw up ... but not ... (re @eliastzr: i would argue that we need more validiums, for most chains having alternative DA is good enough)


### 2025-01-29

**robocopsgonemad** 16:00
anyone know where the L2 Interop Working group call is? no zoom link on the calendar

**protolambda** 16:02
+1, can’t find the link. cc <@415548822983278593> <@550420431744794624>

**bridge-bot** 16:04
<lightclient> +1

**carlbeek** 16:04
DMed

**javierchatruc** 16:06
Hi, can I get the link for it as well?


### 2025-02-03

**bridge-bot** 16:08
<francisli000> Same


### 2025-02-05

**bridge-bot** 05:43
<adietrichs> We’ll have an L2 Execution Common Core Breakout call in a bit over 8h.

Agenda: https://github.com/ethereum/pm/issues/1215

- general update on Common Core
  - timeline / approach
  - relation to native rollups
- RIP candidates with broad L2 interest:
  - L1 sload / staticcall
  - native L2 tx type
  - others

I will share the zoom link closer to the call.

**bridge-bot** 05:44
<adietrichs> The next regular rollcall call will then be a week from now.

**bridge-bot** 05:45
<adietrichs> Apologies, that was supposed to say a bit over 8 hours from now. (re @adietrichs: We’ll have an L2 Execution Common Core Breakout call in a bit over 8h.

Agenda: https://github.com/ethereum/pm/issues/1215

- general update on Common Core
  - timeline / approach
  - relation to native rollups
- RIP candidates with broad L2 interest:
  - L1 sload / staticcall
  - native L2 tx type
  - others

I will share the zoom link closer to the call.)

**bridge-bot** 06:00
<francisli000> no worries, Although it's 6am PST, is there recordings or the call in case we can't make it?

**bridge-bot** 06:03
<francisli000> Curious is there a recording in case folks can't make it?

**bridge-bot** 12:24
<adietrichs> yes, there will be! (re @francisli000: Curious is there a recording in case folks can't make it?)

**orestta** 13:28
<@415548822983278593> zoom link? 🙂

**bridge-bot** 13:57
<adietrichs> Call in 3min! Link: https://ethereumfoundation.zoom.us/j/84391679557?pwd=x9tWWWMfThx3yOGAL40FFwY00ph5mm.1

**bridge-bot** 15:10
<Highlander1969> Invalid meeting id @adietrichs

**bridge-bot** 15:13
<adietrichs> ah sorry, call already ended!

**bridge-bot** 15:14
<adietrichs> but we will upload the recording.

**bridge-bot** 15:16
<Highlander1969> Sorry was off by an hour

**bridge-bot** 15:16
<Highlander1969> My apologies

**bridge-bot** 22:13
<iamchaals> (The two hardest things to solve in computer science: Naming things, the halting problem, and off-by one errors) (re @Highlander1969: Sorry was off by an hour)

**bridge-bot** 22:14
<iamchaals> (Unfortunately I generally have a standing clash with the time, so I will be looking for ward to the recording too)


### 2025-02-06

**bridge-bot** 16:21
<francisli000> Hey team, curious where I could watch the recordings? 🙏


### 2025-02-11

**bridge-bot** 23:01
<CarlBeek> Reminder RollCall #10 in ~15 Hours:
- Wed 12 Feb @ 14:00 UTC
- Agenda: https://github.com/ethereum/pm/issues/1216
- Zoom link posted here ~20 mins before the call
- Especially notable topic:
  - Discussion around allowing L1 block builders to set a Maximum # blobs when local building


### 2025-02-12

**bridge-bot** 13:40
<CarlBeek> RollCall # 10 in 20 mins:
https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:00
<CarlBeek> RollCall starting now


### 2025-02-13

**robocopsgonemad** 18:11
does anyone know of any rollups using Reths ExEx framework? I'd like to talk to them for my EthDenver talk

**robocopsgonemad** 18:45
same question on Nethermind too


### 2025-02-20

**bridge-bot** 05:26
<levs57> Hi everyone. I've written some suggestions on improving security committees for rollups (and potential implications for native rollup roadmap).
https://hackmd.io/@levs57/HkKKfyEdkl

Can any1 tell me if there is a way of turning it into a standard? It is probably too broad for an EIP... maybe RIP?

also, if this is standardized it will likely have some major implications for native rollups roadmap, but I want to first see if there is any real interest / feedback on it

**bridge-bot** 05:28
<levs57> tl;dr - if your security committee contradicts itself, it is because it got hacked. if your proof system contradicts itself - it is faulty

**bridge-bot** 06:56
<mratsim> Discussing with L2Beat has the best chance to work. (re @levs57: Hi everyone. I've written some suggestions on improving security committees for rollups (and potential implications for native rollup roadmap).
https://hackmd.io/@levs57/HkKKfyEdkl

Can any1 tell me if there is a way of turning it into a standard? It is probably too broad for an EIP... maybe RIP?

also, if this is standardized it will likely have some major implications for native rollups roadmap, but I want to first see if there is any real interest / feedback on it)

**bridge-bot** 06:57
<levs57> hm, you mean adding that metric to their site, potentially? that sounds great, but I think this needs some more thought / at least preliminary feedback first (re @mratsim: Discussing with L2Beat has the best chance to work.)

**bridge-bot** 06:58
<mratsim> oh for sure, but they also choose their metrics carefully so getting their thoughts is also valuable. And they can point you to who to talk to about protocol design at each rollup. (re @levs57: hm, you mean adding that metric to their site, potentially? that sounds great, but I think this needs some more thought / at least preliminary feedback first)

**bridge-bot** 07:12
<eliastzr> i recommend getting in contact with existing security councils (re @levs57: hm, you mean adding that metric to their site, potentially? that sounds great, but I think this needs some more thought / at least preliminary feedback first)

**bridge-bot** 07:12
<shrutigandhi8> What’s up?

**bridge-bot** 20:35
<levs57> @donnoh what do you think? (re @mratsim: Discussing with L2Beat has the best chance to work.)

**bridge-bot** 20:57
<donnoh> i’ll have a look (re @levs57: @donnoh what do you think?)


### 2025-03-04

**bridge-bot** 13:31
<timbeiko> Post-PeerDAS, is there a use case for L2s to have a max blob count *per transaction* exceed, say, 10 blobs/txn? If so, what is it? Is there a higher value that is a reasonable maximum?

**bridge-bot** 13:53
<vb271828> I lean no

**bridge-bot** 13:54
<vb271828> and I also support the EIP limiting individual transaction gas consumption (I would put the limit at `2**24` or even `2**23`)

**bridge-bot** 13:54
<vb271828> there is value in starting to enforce a rule that a tx is a small-sized part of a block and cannot fill up a block

**bridge-bot** 13:58
<alexanderlhicks> naive question: Is there a reason for enforcing this strictly rather than with some progressive gas cost curve?

**sky.cactus** 14:14
Why would we want people to distribute their transaction over multiple transactions?

**sky.cactus** 14:14
That increases block/receipt size.

**sky.cactus** 14:14
And they can still fill a block, just not with atomicity and ordering guarantees, which is annoying but not a roadblock.

**bridge-bot** 14:51
<iamchaals> Looks like it would make sense to write it somewhere as a Pattern that standards can refer to... (re @levs57: Hi everyone. I've written some suggestions on improving security committees for rollups (and potential implications for native rollup roadmap).
https://hackmd.io/@levs57/HkKKfyEdkl

Can any1 tell me if there is a way of turning it into a standard? It is probably too broad for an EIP... maybe RIP?

also, if this is standardized it will likely have some major implications for native rollups roadmap, but I want to first see if there is any real interest / feedback on it)

**bridge-bot** 14:58
<iamchaals> I'm thinking for example of https://entethalliance.github.io/eta-registry/security-levels-spec.html#req-3-timelock-for-privileged-actions

**bridge-bot** 15:15
<iamchaals> (Which isn't directly specific to L2s, but where it seems it could be relevant)

**bridge-bot** 15:52
<shemnon> Given the mainnet gas limit I expect we could see limits in excess of 2**25 (32M). So we would need to turn it on as part of a fork definition.  This will also be the new limit on contract size if the cap were to be removed (~76k at 2**24 depending on zero count), probably fine for a while. (re @vb271828: and I also support the EIP limiting individual transaction gas consumption (I would put the limit at 2**24 or even 2**23))

**bridge-bot** 16:51
<vb271828> yeah I meant including it in a fork (re @shemnon: Given the mainnet gas limit I expect we could see limits in excess of 2**25 (32M). So we would need to turn it on as part of a fork definition.  This will also be the new limit on contract size if the cap were to be removed (~76k at 2**24 depending on zero count), probably fine for a while.)

**bridge-bot** 16:54
<levs57> what should I do / whom should I contact to do this? (re @iamchaals: (Which isn't directly specific to L2s, but where it seems it could be relevant))

**bridge-bot** 16:55
<shemnon> I really like the idea, but it is too late for fusaka probably (the testing is the real limiter). But the idea definitely needs to be put out there. (re @vb271828: yeah I meant including it in a fork)

**bridge-bot** 17:09
<vb271828> yeah I agree, my operating assumption is that fusaka is peerdas + eof best case, peerdas only worst case, only exception is security critical (eg. modexp reprice)


### 2025-03-05

**bridge-bot** 08:35
<thegaram33> is there a Pectra/Sepolia war room channel? most blocks are empty, not sure if this is being discussed anywhere

**bridge-bot** 08:36
<ralexstokes> some of us are looking into it

**bridge-bot** 08:44
<NicolasCsgy> Going to communicate asap. Very likely an issue linked to the custom deposit contract


### 2025-03-07

**bridge-bot** 08:59
<NicolasCsgy> https://x.com/TimBeiko/status/1895219970356949418

**bridge-bot** 08:59
<NicolasCsgy> The interop channel on the R&D discord would be the best place (re @thegaram33: is there a Pectra/Sepolia war room channel? most blocks are empty, not sure if this is being discussed anywhere)

**bridge-bot** 09:28
<Souptacular> For those who aren't in the Eth R&D Discord here is a link - https://discord.gg/mynTVZC9nQ. It's public, but to keep it spam free and prevent bots from grabbing the link and joining to scam people, the link isn't shared super publicly. Anyone interested in Ethereum R&D topics are welcome. (re @NicolasCsgy: The interop channel on the R&D discord would be the best place)

**bridge-bot** 12:47
<NicolasCsgy>  (re @Souptacular: For those who aren't in the Eth R&D Discord here is a link - https://discord.gg/mynTVZC9nQ. It's public, but to keep it spam free and prevent bots from grabbing the link and joining to scam people, the link isn't shared super publicly. Anyone interested in Ethereum R&D topics are welcome.)


### 2025-03-10

**bridge-bot** 19:20
<NicolasCsgy> https://x.com/ethPandaOps/status/1899063127313924528

Update on the holesky events


### 2025-03-11

**bridge-bot** 19:39
<CarlBeek> Hey everyone, just a friendly reminder that RollCall #11 is happening in ~ 18.5 hours

Interesting topics include:
-PeerDAS: Moving blob proof computation to the TX sender (RollUp Sequencers)
- Discussion on limiting the number of blobs/TX in PeerDAS

Details:
- When: 14h00 UTC, Mar 12
- Agenda: https://github.com/ethereum/pm/issues/1294
- Where: Zoom link shared here ~20 mins before the call


### 2025-03-12

**bridge-bot** 13:43
<CarlBeek> RollCall #11 starts in ~20 mins

Zoom: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 14:00
<CarlBeek> RollCall starting now,
If you have opinions on limiting blobs/tx to eg 10, or haven't heard the proposals around requiring sequencers be th ones who have to create the cell proofs in PeerDAS, it'd be useful to tune in. (re @CarlBeek: RollCall #11 starts in ~20 mins

Zoom: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1)


### 2025-04-07

**bridge-bot** 17:49
<CarlBeek> Currently there is nothing on the agenda for RollCall #12 this week. Please feel free to add anything you think is worth discussing, if it is still empty by Tues 14:00 UTC, I will cancel the call.

Agenda here: https://github.com/ethereum/pm/issues/1431

**bridge-bot** 17:51
<adietrichs> On a more general note - Ethereum L1 is currently going through a cycle of major updates to the overall roadmap and strategy. I would expect that there will be more clarity over the next ~3 months on topics like the future of the L1 execution system and the relationship with L2s around that.

We plan to re-assess the situation of RollCall and the RIPs (and common core) effort once that reaches stability, to see how this group can be maximally useful going forward.


### 2025-04-08

**bridge-bot** 23:04
<CarlBeek> re: **@CarlBeek**
> Currently there is nothing on the agenda for RollCall #12 this week. Please feel free to add anything you think is worth discussing, if it is still empty by Tues 14:00 UTC, I will cancel the call.

Agenda here: https://github.com/ethereum/pm/issues/1431
As promised, tomorrow's call is cancelled.


### 2025-05-08

**bridge-bot** 14:42
<schaliasos> Is there any limit on batches that a rollup might commit per Ethereum block?

**bridge-bot** 14:43
<schaliasos> i.e., if a rollup have a huge amount of usage can it commit two batches in a single Ethereum block?

**bridge-bot** 14:46
<schaliasos> and if the transactions processed in that time period in an L2 require a lot of DA (e.g., 12 blobs in ethereum), will the rollup send 2 transactions (each containing 6 blobs) in the Ethereum mempool

**bridge-bot** 14:52
<thegaram33> re: **@schaliasos**
> Is there any limit on batches that a rollup might commit per Ethereum block?
current limit is 9 blobs per Ethereum block. a rollup can commit batches with 1-9 blobs per transaction. this depends mainly on submission strategy. having more blobs per tx is generally cheaper, but I suspect inclusion of 9-blob transactions might be slower (not sure).

**bridge-bot** 14:52
<thegaram33> example tx with 6 blobs: https://etherscan.io/tx/0xa75595a6152bc4634cfea76d236996cb88b086345339e7cf896a3197636068bc

**bridge-bot** 14:55
<schaliasos> what is the target of the EIP-1559 mechanism? 3?

**bridge-bot** 14:56
<schaliasos> (unrelated question 😄 )

**bridge-bot** 14:58
<schaliasos> btw isn't 6 blobs ber transaction? https://info.etherscan.com/what-is-a-blob/

**bridge-bot** 15:00
<thegaram33> max was increased to 9 in yesterday's Pectra upgrade 😎 https://eips.ethereum.org/EIPS/eip-7691

**bridge-bot** 15:05
<schaliasos> and target 6, cool cool

**bridge-bot** 15:13
<schaliasos> so, my question is what rollups are doing if they have a lot of usage (with high DA requirements), do they submit 2 transactions (with one batch each) on the L1 mempool (although only one will be picked if submitted with the same price)?

**bridge-bot** 15:15
<thegaram33> they can submit 2 or more commit transactions in parallel by using different transaction nonces.

**bridge-bot** 15:23
<schaliasos> though won't be included sequentially I guess because of the price increase (and their users had paid for DA in the current DA price), so some cool down period needs to pass so the second commit transactions will be included in the L1

**bridge-bot** 15:26
<Highlander1969> If the L2 is willing to pay for it, why not. It's an auction process for block building

**bridge-bot** 21:59
<tsahizid> re: **@schaliasos**
> so, my question is what rollups are doing if they have a lot of usage (with high DA requirements), do they submit 2 transactions (with one batch each) on the L1 mempool (although only one will be picked if submitted with the same price)?
We will many times have multiple outgoing batch-posting transactions that could be included in the same block. We generally have 3 blobs per transaction.


### 2025-05-09

**bridge-bot** 03:42
<schaliasos> re: **@tsahizid**
> We will many times have multiple outgoing batch-posting transactions that could be included in the same block. We generally have 3 blobs per transaction.
which rollup is this one?

**bridge-bot** 12:20
<thegaram33> has anyone managed to submit a transaction with 9 blobs? running into this issue, seems like a bug in geth blobpool validation https://github.com/ethereum/go-ethereum/issues/31792

**bridge-bot** 12:38
<NicolasCsgy> re: **@thegaram33**
> has anyone managed to submit a transaction with 9 blobs? running into this issue, seems like a bug in geth blobpool validation https://github.com/ethereum/go-ethereum/issues/31792
Asking to the geth team

**bridge-bot** 12:38
<thegaram33> re: **@thegaram33**
> has anyone managed to submit a transaction with 9 blobs? running into this issue, seems like a bug in geth blobpool validation https://github.com/ethereum/go-ethereum/issues/31792
to avoid running into this I recommend that rollup teams set their max blob per tx count to 7 for now.

**bridge-bot** 13:15
<tsahizid> re: **@schaliasos**
> which rollup is this one?
Arbitrum.
A tx with more than 3 blobs has a chance to find itself not included for a long time while blob price remains constant.

**bridge-bot** 15:35
<schaliasos> re: **@tsahizid**
> Arbitrum.
A tx with more than 3 blobs has a chance to find itself not included for a long time while blob price remains constant.
but one transactions always submit just one batch, right?

**bridge-bot** 18:01
<tsahizid> re: **@schaliasos**
> but one transactions always submit just one batch, right?
Yes


### 2025-05-12

**bridge-bot** 13:50
<CarlBeek> RollCall is normally on the 2nd Wednesday of the month, but as that would conflict with the L1 research call this week, RollCall #12 will happen May 21


### 2025-05-13

**bridge-bot** 22:03
<adietrichs> If you are then free tomorrow during what would have been the RollCall slot, there is another call that might be interesting to people here:

Barnabe and I are hosting the second instance of our new protocol research calls. Topic will be L1 features for near-term execution scaling. Might be interesting for the EVM-equivalent L2s here, to get a feeling for the latest thinking on the L1 side around scaling-related execution layer changes.

Agenda with links here: https://github.com/ethereum/pm/issues/1532


### 2025-05-14

**potuz** 19:24
During the protocol call today the issue of mutltidimensional pricing appeared. I am wondering if this has been talked about during RollCall? it seems something that teams here may want to try to find some common ground


### 2025-05-20

**bridge-bot** 18:05
<CarlBeek> RollCall #12 tomorrow Wed 21, 14:00 UTC

It should be a quick one as we're still figuring out the L1 <> L2 R&D dynamic, so the major agenda items are:

1. Discussion of introducing a limit on the number of Blobs per L1 Tx
2. L1 R&D updates

If you have any other topics you'd like to discuss, leave a comment on the issue: https://github.com/ethereum/pm/issues/1461


### 2025-05-21

**bridge-bot** 13:40
<CarlBeek> Rollcall #12 is in 20 mins:
Call link: https://ethereumfoundation.zoom.us/j/82673576599?pwd=5eM5d0bqTKZvCeXIWEAmMc8Hk6zm2k.1

**bridge-bot** 13:54
<CarlBeek> Actually : Rollcall
Meeting ID: 857 1853 2657 https://ethereumfoundation.zoom.us/j/85718532657?pwd=uEvAKxM0LznseYkmwuPUhah7SDizs9.1

**bridge-bot** 14:00
<CarlBeek> RollCall starting now


### 2025-05-23

**bridge-bot** 17:31
<tomlehman> Hi! I’m working on Unstoppable Rollups under an EF grant and our first Community Call unfortunately conflicted with Rollcall!

I would love the opportunity to give my presentation to the Rollcallers who missed it. The topic is “The Religion of Stage 2”—an argument that the viewpoint that Stage 2 rollups meaningfully secure user assets cannot be rationally defended.

Here is the video but I’d love to do something live to enable Q&A and debate! Thanks!

https://www.youtube.com/watch?v=-DdFrUo1T5A


### 2025-06-05

**bridge-bot** 11:29
<thegaram33> question about EIP-7823: Set upper bounds for MODEXP https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7823.md

does anyone know if there are any open discussions regarding this EIP? or is it expected to be included in Fusaka in its current form?

**bridge-bot** 13:55
<CarlBeek> It's scheduled for inclusion in Fusaka which means there will be a decent bias against making any changes (but still very possible). That said, if there are things that you would like to see change, please raise them ASAP. There isn't a dedicated thread on the magicians forum yet, so please go ahead and create one. I'd be happy to help put you in contact with the right people to make sure whatever concerns/changes are addressed

**bridge-bot** 15:15
<thegaram33> thank you! we don't have any change suggestions at this point. rather, we're considering shipping EIPs 7823, 7883, and 7951 before Fusaka. we can only do this if we believe the EIP is unlikely to change (even if it is not yet officially in final status).

**trent_vanepps** 18:48
who is "we" here?

**bridge-bot** 19:06
<thegaram33> Scroll


### 2025-06-10

**bridge-bot** 21:13
<CarlBeek> RollCall won't be happening this month in light of many people being in-person for Berlin Blockchain Week.

**bridge-bot** 22:09
<odyslam> re: **@CarlBeek**
> RollCall won't be happening this month in light of many people being in-person for Berlin Blockchain Week.
how can we keep up to date with the discussions there? is it open to visit for us who are in town for protocol berg


### 2025-07-23

**bridge-bot** 17:57
<corcoranwill> https://x.com/distributedmarz/status/1948065954019090566?s=46


### 2025-08-07

**nflaig** 14:46
Would be good to get more feedback on https://github.com/ethereum/beacon-APIs/pull/546 before merging it, mostly from L2s which will be the primary consumer of the blobs api.

Open questions are
- response content: KZG commitments / versioned hash together with the blob vs. just the blob
- query parameters/filters: indices vs. versioned hashes

Feedback can be provided async on the PR


### 2025-09-03

**corcoranwill** 01:20
<@&595685821026271242>


### 2026-05-04

**nixo.eth** 06:59
this channel hasn't been used in ~9 months and the rollcall breakout series is no longer happening. if no one has any objections, will archive in ~48 hours

