# #chat

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-03-22

**ansgar.eth** 16:06
hi!

**pipermerriam** 16:06
hi?

**obi0837** 16:06
Hello

**protolambda** 16:07
For anyone who likes to chat during voice channels, or just share that they are online, you're welcome to chat here.

**protolambda** 16:11
fun with MEV: https://github.com/Defi-Cartel/salmonella

**samwilsn** 16:25
<@!427491045308235776> hi!

**kevaundray** 16:25
https://github.com/crate-crypto/rust-verkle

**protolambda** 16:25
Awesome

**jc6763** 16:38
In the future will people mainly be taking about verkles rather than merkles? 🙃

**protolambda** 16:39
https://github.com/protolambda/go-kzg <- readme has links to optimizations, fk20 etc.


### 2021-03-26

**ansgar.eth** 16:00
👋


### 2021-03-29

**samwilsn** 16:06
🎉


### 2021-04-02

**samwilsn** 15:34
🧀

**lightclient** 15:49
https://github.com/ethereum/EIPs/issues/726

**protolambda** 15:56
https://github.com/ethereum-optimism/contracts/blob/master/bin/gen_safety_checker_constants.py


### 2021-04-09

**sky.cactus** 09:53
<@688748669268132001> How are you doing the swaps?

**protolambda** 09:57
Each round can be computed independently (or in groups, e.g. rounds 0-10, 10-20, etc.), and then you can merge them afterwards. If you use some webworker approach, that may be may improve things. Weird that swapping numbers in an array is so slow in JS

**dapplion** 10:04
https://github.com/ChainSafe/lodestar/blob/ec065635ca7da7f3788da018bd68c4900f0427d2/packages/beacon-state-transition/src/util/shuffle.ts#L126
```ts
const tmp = input[j];
input[j] = input[i];
input[i] = tmp;
```

**sky.cactus** 10:04
You are sure that is the bottleneck?

**sky.cactus** 10:05
How big are the numbers in the array?  8 bits?

**protolambda** 10:05
Stupid, but true, suggestion: can you try `var` instead of `const`? The transpiler may be adding more checks because it is const. And/or the VM may have more trouble with `const` than `var`

**protolambda** 10:05
For the tmp var

**sky.cactus** 10:06
If it is TypeScript, transpiler isn't doing anything there.  Can't speak to the VM being dumb though.

**sky.cactus** 10:06
Would surprise me if it is doing something that silly.  As much as I deplore JavaScript, the VMs for it are pretty well optimized.

**dapplion** 10:07
Just did profiling and those three lines are a significant hot path

**dapplion** 10:07
Did a quick bench and doing swaps with regular arrays in javascript is x185 times slower than with Uint32Array

**dapplion** 10:07
That's a great suggestion I'll try

**sky.cactus** 10:07
Was going to suggest switching to a typed array.  🙂

**protolambda** 10:08
And if you move the `tmp` outside of the loop, and use `var`? Super curious

**sky.cactus** 10:08
Side note: Use `===` not `==`.

**sky.cactus** 10:09
(largely unrelated to performance, but `==` may be more expensive since it is more permissive)

**sky.cactus** 10:10
🤔 I suppose we are talking about a really tight loop.  Just realized the other code in that function don't actually get hit every time other than some simple checks and math.  So we are essentially comparing pure math against arrays, in which case "swapping items in an array is very expensive" is relative to "adding two numbers".

**dapplion** 10:22
There is no noticeable difference from using var vs const, nor declaring the tmp var in the outer function scope

**protolambda** 10:22
`Uint32Array` it will be then 😅

**dapplion** 10:23
This is a profile of the hottest part of the function body, some parts the times are off by one line, it's a bit of guessing too. Function run for exactly 60 sec
[attachment: Screenshot_from_2021-04-09_11-37-37.png]

**protolambda** 10:27
I wonder about the bit comparisons like Micah now, e.g. the `bitV == 1` on line 125 seems critical. It could be `bitV === 1`

**underbasic** 10:28
it shouldn't matter but what if you hoist the varibles that you are hitting into the function? like let internalJ = j; and at the end j = internalJ ?

**underbasic** 10:28
and yeah the ===

**underbasic** 10:29
and using internalJ (or some better name) inside your function?

**underbasic** 10:30
and passing source and input as params

**protolambda** 10:31
the j is the same(var, value changes) throughout the whole code, it's meant to be shared. The function definitions are only to reduce duplicate code, but the logic is still a big thing

**underbasic** 10:32
yeah but sometimes the compilers do funny things when you capture external vars into a function

**protolambda** 10:32
If you're curious, here's the original Go implementation of the list-wise shuffle optimization; https://github.com/protolambda/eth2-shuffle/blob/master/shuffle.go

**underbasic** 10:35
I am not saying logically its wrong, just that when you have a function that is being called via a closure it (at least used to I haven't looked deeply at more recent JS VM's and they have become amazing) can cause performance issues

**protolambda** 10:36
interesting. Duplicating that bit of code may be worth it then.

**sky.cactus** 10:36
Ah, those numbers aren't as bad as I thought.  That actually looks pretty reasonable to me.

**sky.cactus** 10:37
The core of the problem here is that you are doing so many iterations of `step`, but the time spent looks pretty evenly distributed across the function.

**underbasic** 10:37
closures vs pure functions can have a decent perf impact

**sky.cactus** 10:37
The swaps are costing similar amounts to the math operations, which suggests there isn't a ton of room for performance improvements.

**sky.cactus** 10:37
You may be able to squeeze out a little more from Uint8Array, but probably not much.

**sky.cactus** 10:38
You sure you hit compile?  Those off line numbers imply that your source maps are out of date or something.

**underbasic** 10:39
anyway, the closures thing might be a red herring, only an experiment will really be able to say

**dapplion** 11:18
I did an error on the benchmark, swapping in regular arrays in javascript have same performance as Uint32Array

**dapplion** 11:34
By inline-ing the clousers reduces the cpu time not spent hashing by 50%. Thanks for the suggestion! Would be cool to have macros in JS

**dapplion** 12:25
Same performance for equals == and strict equals ===

**protolambda** 12:27
After the `bitV = input & 1`, the if can be `if (bitV)` instead of `if (bitV == 1) {`, that might be faster. <@!688748669268132001>

**protolambda** 12:30
It runs that `if` almost a million times on Prater (`210000/2*90=9.45M`), so every little bit of performance helps there.

**dapplion** 12:39
Oh good point! Tho perf is the same too. Will look into parallelizing, it's a great suggestion thanks

**protolambda** 12:44
The parallelizing thing works like:
- create a list of `0...N` for each worker
- assign a `round` start and end to each worker. E.g.  worker 2 does rounds `20...30` of the total 90 rounds.
- every worker runs the list shuffle for their range of rounds, effectively computing a mapping: the result tells you were each original index was.
- a final merge step: apply the "mapping" of each worker to the input, in the order of the rounds
<@!688748669268132001>

**protolambda** 12:46
If you already run the hash function in WASM, then running this worker in WASM may be a good idea. It avoids a lot of repeated hash calls to WASM, and should parallelize more easily.

**dapplion** 12:47
You mean running the entire swap or not routine in WASM?

**protolambda** 12:48
yes

**protolambda** 12:49
And you can either try to run WASM workers in parallel, or run the non-parallel algorithm in WASM.

**dapplion** 12:52
Do you know how much extra memory does your algo require?

**dapplion** 12:52
The biggest bottleneck in our shuffle function now is hashing, so I was looking into going the other way, running sha256 in a faster native binding for our nodeJS based node

**protolambda** 12:52
The parallel one? Each worker basically requires as much memory as the original algo: N uint32 values.

**protolambda** 12:53
Plus some small constant, to cover memory of the hash function and temporary variables.


### 2021-04-16

**protolambda** 09:30
https://www.youtube.com/watch?v=XyxWH008tzM

**nishant0** 10:09
Can only listen in for now

**samwilsn** 15:45
👋

**lightclient** 16:14
https://github.com/ethereum/EIPs/pull/3476

**sky.cactus** 16:17
God, what am I doing with my life (I got curious):
[attachment: unknown.png]

**sky.cactus** 16:17
[attachment: unknown.png]

**sky.cactus** 16:25
https://github.com/ethereum-lists

**ansgar.eth** 17:41
https://www.reddit.com/r/ethereum/comments/41ohhr/the_doge_connection_bounty_dao_is_live_and_working/


### 2021-04-18

**protolambda** 15:43
Deleted a youtube meme link (3 yo video, ages ago). This chat is meant for links/comments during the calls in this voice-channel category. Redirect memes to <#595721451651465227> if you must.

**sky.cactus** 18:33
I don't know what the video was, but my guess is it was related to whatever we were talking about in the ACD after-party call.

**sky.cactus** 18:33
Which is a fairly... casual... event.


### 2021-04-19

**trent_vanepps** 17:08
weird. hear anything in the voice chat. has it started yet?

**trent_vanepps** 17:10
works on mobile tho

**protolambda** 17:26
https://github.com/protolambda/mergenet-tutorial/


### 2021-04-20

**Deleted User** 20:06
Can anybody help? How to invest or how to stake in eth 2.0?

**Deleted User** 20:06
[attachment: Screenshot_20210420-220339_Instagram.jpg]


### 2021-04-21

**sky.cactus** 05:17
https://discord.gg/QQchakkd

**Deleted User** 07:05
Thanka

**Deleted User** 07:05
Thanks


### 2021-04-23

**samwilsn** 15:06
👋

**lightclient** 15:30
https://twitter.com/JoshuaWBaron/status/1384220146529538051?s=20

**sky.cactus** 15:35
https://noir-lang.github.io/book/index.html


### 2021-04-30

**samwilsn** 15:29
👋


### 2021-05-14

**triexmusic** 08:45
Hi, am I allowed to seek out developers/help for solidity work in here?

**abcoathup** 09:31
Try Crypto Devs Discord

**sky.cactus** 15:07
I'll save you a trip:
[attachment: 1200px-Mona_Lisa_-_the_Louvre.png]

**lightclient** 15:08
noooo you can't just screenshot the artwork

**sky.cactus** 15:08
Sure you can, people do it all the time.

**sky.cactus** 15:08
And now you attach an NFT to it.

**djrtwo** 15:08
gotta bounce! need to cut spec release
have a great weekend!

**sky.cactus** 15:10
June 2021 is when I started taking it seriously.

**timbeiko** 15:10
https://lessonsfromthecrisis.substack.com

**lightclient** 15:10
see ya <@!291925846556540928>

**sky.cactus** 15:36
Your mic is very quiet <@360491619402776577>.

**sky.cactus** 15:37
Clear, just quiet.

**m.kalinin** 15:43
Gotta go! thanks everyone! see you soon

**protolambda** 15:44
same here. Time to ship the altair specs alpha release and try some teku fixes on nocturne. 👋

**sky.cactus** 16:02
👋

**samwilsn** 16:47
[attachment: unknown.png]

**axic3354** 16:49
[attachment: Screenshot_20210514-174832_Discord.jpg]

**samwilsn** 16:50
https://store.steampowered.com/app/526870/Satisfactory/


### 2021-05-15

**sky.cactus** 07:35
Great game if you like factory builders.


### 2021-05-20

**kevaundray** 13:33
<@!265281687594860545> https://vitalik.ca/

**kevaundray** 13:35
<@!265281687594860545> https://discord.gg/crdywaza

**kevaundray** 13:36
<@!265281687594860545> https://the.dev/posts/


### 2021-05-22

**steelyeyedspaceman** 16:14
.ca ❤️


### 2021-05-25

**ssh4098** 02:59
<@&595685821026271242> ^


### 2021-05-28

**samwilsn** 15:32
👋


### 2021-06-02

**mrcryptorino** 03:05
Hi guys. last week my average daily Hashrate has been decreasing a lot! and im receiving a lot less eth while i mine the same time as always. Whats the problem???

**turbinezach** 03:08
https://www.investopedia.com/news/what-ethereums-difficulty-bomb/

**mrcryptorino** 05:05
so this involve every minner? Cause i been looking if in these two weeks someone was having same issue and i dont found anyone

**turbinezach** 13:34
from what I know, every miner will be affected by that


### 2021-06-03

**hunter.__** 08:30
the current low ETH reward has nothing to do with the difficulty bomb, it is simply that less people are using the ETH network so there are less people paying miners


### 2021-06-07

**alacey19** 17:46
Does anyone know what day in July the London fork will happen?

**lightclient** 17:47
was planned for 14th i think, not sure if that's still the expected date

**timbeiko** 17:48
Def not the expected date anymore

**timbeiko** 17:48
We should set testnet dates this Friday, assuming nothing comes up before then


### 2021-06-11

**samwilsn** 15:33
👋

**krustybunkers** 15:34
https://etherscan.io/chart/tx

**lightclient** 15:35
<@!535381042928812042> i muted you btw because of the feedback in your mic

**clyze** 15:49
I need to take off. Thanks and take care, everyone...

**lightclient** 15:55
bye <@!535381042928812042> thanks for coming on today!

**kevaundray** 16:41
https://youtu.be/LXuvAhBSVnQ

**kevaundray** 16:41
https://youtu.be/wwrf87bq6jo

**kevaundray** 16:49
Think my discord is playing up

**ansgar.eth** 16:50
might be in the discord audio input/output settings


### 2021-06-21

**justanapproachablegasstation** 00:45
Yo how long you been in there?

**dj_zorbas** 06:36
Hi tim, sorry to tag you but I have watched a lot of videos with you here and there explaining how London is going to work but I have a question (and dont consider it as a pro miner profits rant or something I genuinely dont understand this particular thing I am going to ask) 

So  EIP 1559 is aimed at reducing high fees on Ethereum. right? 
I understand how potentially having the ability to increase block sizes up to 200% depending on EVM utilization/traffic is going to help towards that.

What I don't get is how burning a portion of the gas fees is doing anything else than lowering miner income especially considering the scenario of 200% blocks which on its turn potentially means people/bots increasing the gas fee/tip to be included in the block first so what changes if you are going to burn some of the gweis/gas  after the fact?  

To put it more simply as far as I understand fees are going to stay the "same" (like as a mechanic) as far as "client" (traders etc) side of things go, traders or ones that move coins between wallets wont get a "refund" from the burned gas. 

So how is burned gas helping towards lowering high fees? With my current understanding it seems like it is just a miner profit handicap

**sky.cactus** 06:38
No, 1559 does not attempt to reduce fees at all.  That isn't a goal nor an expected outcome.

**sky.cactus** 06:41
The primary benefit of 1559 IMO is to improve user experience around gas prices.  This requires adjusting incentives in a way that prevents profitable miner manipulation.

**dj_zorbas** 06:46
I thought that was what this paragraph implies on the abstract of EIP 1559 "Inefficiencies of first price auctions: The current approach, where transaction senders publish a transaction with a bid a maximum fee, miners choose the highest-paying transactions, and everyone pays what they bid. This is well-known in mechanism design literature to be highly inefficient, and so complex fee estimation algorithms are required. But even these algorithms often end up not working very well, leading to frequent fee overpayment."

**dj_zorbas** 06:48
As for your second response how do you think/know burning a portion of the gas is going to prevent miner manipulation in terms of transaction priority since there still will be a "tip" +MEV ? I only see reduced income on miners without any other effect that I could think of

**sky.cactus** 07:10
When they say "fee overpayment here" it is being used in the economic sense.  Some people pay 18 when they could have paid 17.

**sky.cactus** 07:10
Not "gas prices are 200, but we want them to be 5".

**sky.cactus** 07:11
When designing the system, the simplest way to design it is to give miners the entire fee.  However, that creates an incentive alignment problem where miners can profitably do certain things that increase cost to users and work around the system.  By burning the fees instead, we can solve that problem.

**sky.cactus** 07:12
Burning the fees is a solution to a problem *create* by the actual solution of creating a better auction system.  Burning the fees isn't the primary target.

**dj_zorbas** 07:12
but this is what I ask and dont get

**dj_zorbas** 07:12
how burning fees solves this problem

**sky.cactus** 07:13
I recommend checking out https://hackmd.io/@timbeiko/1559-resources, it has a large volume of great material that covers what you are trying to understand with a varying range of depth (some purely mathematic models, some simulations, some high level overviews, etc.).

**dj_zorbas** 07:13
Thanks I will look into it


### 2021-06-23

**sky.cactus** 14:20
Anyone lounging after the state expiry call cc <@543900561460822016> <@415548822983278593>?

**ansgar.eth** 14:21
Sounds good!


### 2021-06-25

**lightclient** 15:18
quilt = the soft development team

**samwilsn** 15:19
qeth, the most comfortable client.

**lightclient** 15:19
let's you snuggly track the head of the chain

**samwilsn** 15:38
Oh, I have the eips[.]fyi domain

**samwilsn** 15:38
If we ever want to build something neat to go with eips.

**samwilsn** 15:50
Just make geth quiz you on recent ACD calls when it starts up.

**samwilsn** 15:50
Mandatory command line arguments that refuse to start unless you put a code given out during ACD 😉

**lightclient** 15:50
haha

**samwilsn** 15:54
brb

**djrtwo** 15:57
gotta run. later!

**lightclient** 15:57
c ya

**lightclient** 16:12
idk what happened but my mic stopped working

**samwilsn** 16:12
😦

**samwilsn** 16:12
*lightclient goes brrr*

**samwilsn** 16:14
<@!543900561460822016> you're muted in discord?

**samwilsn** 16:14
I can see it.

**lightclient** 16:14
it's not working at the system level

**samwilsn** 16:14
Ahh

**sky.cactus** 16:16
boom/ing

**lightclient** 16:16
is anyone talking?

**samwilsn** 16:16
foo

**sky.cactus** 16:16
hello

**sky.cactus** 16:31
<@543900561460822016> https://eips.ethereum.org/EIPS/eip-2938#motivation

**sky.cactus** 16:31
See the 5 points there.

**lightclient** 16:32
i helped write those haha

**samwilsn** 16:34
"helped"

**samwilsn** 16:35
definitely a coauthor.

**lightclient** 16:35
i am significantly stretching the definition of help

**ansgar.eth** 16:40
https://notes.ethereum.org/@vbuterin/alt_abstraction


### 2021-06-30

**dj_zorbas** 13:03
Is there any kind of user friendly guide on smart contracts?

**dj_zorbas** 13:04
by user friendly I mean that being already an establish programmer with background in the industry is not needed inorder to read it

**norswap** 15:32
not really a user guide, and there might be something better, but https://cryptozombies.io/en/course/ covers the basics

**dj_zorbas** 15:39
thanks dude seems nice and noob friendly I will check it later on 🙂

**bt029087** 20:36
What is the date of the triple halving, might someone know?


### 2021-07-06

**babyxbt** 03:48
Has there ever been a Twitter spaces event to explain some of this stuff live?


### 2021-07-07

**babyxbt** 06:42
1559 looks like august 4th.. the triple halving won’t happen until The Merge (PoS) … so late 2021 or early 2022? “There is little to "believe" in: it is just a matter at looking at PoW versus PoS issuance. Right now PoW issuance is roughly 13,500 ETH/day. In comparison PoS issuance with 14M ETH staking is roughly 1,700 ETH/day ETH per day. So even with 14M ETH staking (for context we currently have 5.7M ETH staking) 1,700 ETH/day is roughly 8x less than 13,500 ETH/day and an 8x issuance reduction is the equivalent of three halvings in Bitcoin land.”

**babyxbt** 06:43
But I’m not on the team. Just reading tweets, AMA’s , etc


### 2021-07-08

**trent_vanepps** 20:49
what topics are you thinking of?


### 2021-07-09

**babyxbt** 06:17
Super simple stuff. I have about a dozen “spaces” every time I open Twitter. Majority are influencers / market makers taking about doge or some other insignificant token they’re trying to pump. And in everyone without fail they end up trying to speak on blockchain fundamentals. 90% of it is misinformation. I’ve participated in a few BTC spaces with miners that are  proposing new geothermal mining ops in El Salvador. I always try to share info on the Ether Genesis Enigma mine in Iceland and if they’re serious maybe it’s a good idea to speak with the ppl who currently run the worlds  largest geothermal mine. But just broad topics like - what does eip1559 REALLY do. Dispel all of the misinformation about 1559. And maybe speak about validating and how to put your 32 staked ETH to work. I think a Twitter spaces on staking and EIP1559 would be incredible.

**babyxbt** 06:38
1. EIP1559 2. staking and how PoS combined with validating nodes will create a more secure and decentralized Network - I’m just starting to use Twitter on the daily - but ethereum has been the most talked about project on Reddit the past 2 days.. ppl are super interested and finally starting to understand the potential Ethereum has to change the world.

**trent_vanepps** 13:27
cool! yeah i've definitely been wanting to use Spaces more as a community & education tool, your comments only add to that

**trent_vanepps** 13:28
I think Tim is going to do something in the next few weeks

**lightclient** 16:00
gotta hop to another call, cheers

**timbeiko** 16:01
Need to hop too

**axic3354** 16:25
Need to leave too 👋

**sexymedenjak** 18:24
i have a question

**sexymedenjak** 18:25
i recived message that i won 0.34 bitcoin from one member of this server

**sexymedenjak** 18:25
is it real of should i ignore

**wolfofbagholdstreet** 18:25
Scam

**wolfofbagholdstreet** 18:25
Ignore it, I have like 15 unopened ones right now

**krustybunkers** 18:25
report it in the <#844188570101350470> channel

**sexymedenjak** 18:25
i got promo code for bitcpex

**sexymedenjak** 18:28
thanks doe

**asproy** 18:31
<@!301186049323958275> what are you talking about sir ?

**asproy** 18:31
life ?

**sky.cactus** 18:31
Longevity/lifespan/healthspan.

**asproy** 18:31
i see


### 2021-07-11

**babyxbt** 00:36
People are foaming at the mouth for this. I proposed the question on Twitter & Reddit - I participated in one good spaces yesterday but Bitcoin maxies ended up being the loudest voice. They had government officials (foreign), fund managers, and miners participation .. I can request US Senator Pat Toomey’s participation (owns ETH via grayscale and big believer in ether) US senator Bob Casey & US congressman Matt Cartwright through my personal contacts - just throwing out some ideas

**vegeta9503** 19:10
Looking for an Ethereum API


### 2021-07-12

**Deleted User** 05:01
Lowkey, his profile picture is making me contemplate if he's a troll or not lol

**Deleted User** 05:01
feels like an obvious scam you avoid <:KEKW:827273532609921025>


### 2021-07-23

**sky.cactus** 16:23
~~Your mic is live <@543900561460822016>.~~ Fixed.


### 2021-08-02

**qiuxiao** 03:19
Can you share a good space

**babyxbt** 03:21
yes i am pretty plugged into the community

**babyxbt** 03:22
it would be a very big event though. there would need be be a few speakers and i could help hosting to make sure it stays synced up and ppl dont talk over other people. - id also wanna advertise it -- kill all the disinformation and try to educate

**qiuxiao** 03:23
Do you have a telegraph group or channel address?

**qiuxiao** 03:26
I have Chinese WeChat groups and invite you to join

**babyxbt** 03:27
i think twitter is the best space. verified accounts or accounts we know are legit. telegram is filled with spam and bots

**qiuxiao** 03:34
Which expert do you follow?

**odinfree** 15:03
Where to pop?

**odinfree** 15:03
Poap?

**sky.cactus** 15:13
https://discord.gg/DRByFkQK


### 2021-08-05

**hamzajaved4513** 14:27
Is there any good news ethereum is pumping?

**sky.cactus** 14:29
This isn't an appropriate server for price speculation.


### 2021-08-06

**djrtwo** 15:15
gotta run. later

**lightclient** 15:15
c ya

**terence0083** 15:27
one second

**terence0083** 15:27
fixing microphone

**trent_vanepps** 15:28
<@!543900561460822016> 

http://migalabs.es/crawler/dashboard

**timbeiko** 15:32
I need to hop! See you!

**lightclient** 15:32
boutta be the shortest acd thread ever

**timbeiko** 15:39
"london went alright, see yesterday's tweets"


### 2021-08-19

**qiuxiao** 12:34
May I ask, if ETH2 is very successful, is there any need for other public chains to exist? Or how should other public chains survive? Become a sidechain of ETH?

**sky.cactus** 12:50
The introduction of sharding to Ethereum, which I suspect is what you are referring to, would enhance Ethereum's throughput but I don't think that predicates other useful chains from existing.  At best, it just makes it so you don't *need* another full chain just to have a reasonable amount of throughput.

**qiuxiao** 12:52
After the success of ETH 2.0, how can other public chains compete with ETH?

**qiuxiao** 12:53
dot, ada, sol, is there still a need for them in the ETH 2.0 era?

**sky.cactus** 12:57
There is no ETH 2.0.  There is a consensus change upcoming (where we switch to Proof of Stake), and there is the introduction of Sharding, which is further off.

**sky.cactus** 12:58
In parallel with all of that there is also the state network, state expiry, and maybe zero-knowledge stuff.

**sky.cactus** 12:59
Ethereum is (intentionally) very general purpose.  Just because we have CPUs doesn't mean there is no value in GPUs or ASICs.  Specialization can be very valuable.

**qiuxiao** 13:15
Thank you very much

**pala03022** 15:59
who gets the tips that are received now by the miners after the merge?

**sky.cactus** 16:52
Priority fee will always go to the block's beneficiary, whoever that may be.

**sky.cactus** 16:52
Generally, the person who creates the block sets themself as the beneficiary.

**pala03022** 17:24
thank you!


### 2021-08-20

**Deleted User** 05:52
Hi

**Deleted User** 05:52
if im mining ethereum

**Deleted User** 05:52
and it has my metamask wallet in it

**Deleted User** 05:52
why doesnt it show the amount mines in metamask

**Deleted User** 05:53
[attachment: image0.png]
[attachment: image1.png]

**Deleted User** 05:53
like-

**nabsku** 06:43
<@456226577798135808>, there's a minimum payout threshold you need to reach. 4th panel in your first screenshot.

**samwilsn** 15:13
https://www.youtube.com/watch?v=USADM5Gk9Gs

**lightclient** 15:34
[attachment: E9Oq6UuXIAIOx1d.png]

**samwilsn** 15:46
broken meter?

**timbeiko** 15:46
https://arxiv.org/abs/1909.07220

**timbeiko** 15:46
<@!689161464829050960> ^

**samwilsn** 15:47
Ah, where real costs are much worse than gas costs?

**timbeiko** 15:47
yeah exact

**samwilsn** 15:47
Good name

**timbeiko** 15:47
that's the first paper on it, where the name came from I think?

**lightclient** 15:47
amazing paper

**samwilsn** 15:48
Speaking of metre, I still think we should use Canadian spelling in eth1.0-specs (aka. execution-specs)

**samwilsn** 15:48
Isn't Ethereum partially Canadian anyways? 😉

**lightclient** 15:48
haha

**samwilsn** 16:08
oof

**lightclient** 17:16
hopping off now - cheers


### 2021-09-03

**lightclient** 15:39
can u hear me?

**sky.cactus** 15:45
Your mic is quite a bit louder than everyone else <@543900561460822016>.

**lightclient** 15:45
i'm overcompensating

**sky.cactus** 15:45
But if you try to fix it you'll probably lose all connection.  😛

**sky.cactus** 15:45
Is that how you fixed it?  Just turn it up until it works?

**lightclient** 15:45
usually

**lightclient** 15:52
gtg let me know if y'all solve soft forking


### 2021-09-09

**sky.cactus** 14:33
Do we do post PoS call #party-lounging?

**lightclient** 17:01
nah


### 2021-09-14

**timbeiko** 22:20
Deleted a thread about scam websites because a couple of them were linked. In case anyone is lurking: **any website/person/etc. claiming to give you ETH if you send them some before is lying. DO NOT send your funds to such schemes, and always try and double check the address you are sending funds to.**


### 2021-09-15

**engineer_23** 04:52
l2fees.info   stop working...


### 2021-09-17

**mariusvanderwijden** 16:06
This is what they published at first

**mariusvanderwijden** 16:06
```
Hey all,

According to a received report, a Public repository forked from another one could file a pull request (standard functionality e.g. in GitHub, BitBucket, Assembla) and while doing it, obtain unauthorized access to secret from the original Public repository with a condition of printing some of the flies during the build process. In this scenario secrets are still encrypted in the Travis CI database.

The issue is valid only for public repositories not Private repositories. (In case of Private repository, Repository Owner has a full control on ability of someone to fork the repository.)

Travis CI implemented a series of security patches starting on Sept 3rd that resolves this issue.

As a reminder, cycling your secrets is something that all users should do on a regular basis. If you are unsure how to do this please contact Support.

Travis CI Team.
```

**trent_vanepps** 16:08
lol tim beat me to it

**trent_vanepps** 16:08
was just going to bring this up

**trent_vanepps** 16:08
how can we parallelize consensus changes?

**lightclient** 16:10
i think a lot of evm changes can be done in parallel of larger execution engine changes

**trent_vanepps** 16:14
lol i'm mixing terms now, didn't mean consensus to be clear. i meant backwards incompatible "changes requiring a network upgrade"

**lightclient** 16:16
i know, i still mean that we should be able to upgrade different parts of the execution engine in parallel for network upgrades

**trent_vanepps** 16:16
yes

**sky.cactus** 16:16
Break up the clients.

**sky.cactus** 16:16
I think we need to do that now.

**trent_vanepps** 16:16
omg do u know about erigon??

**lightclient** 16:16
[attachment: 9k.png]

**trent_vanepps** 16:20
i imagine the executable spec will help here?

**timbeiko** 16:35
love Marius saying 1559 was perfect ❤️‍🔥

**timbeiko** 16:49
Have to jump, thanks all for the chat!

**mariusvanderwijden** 16:55
Damn 😄

**mariusvanderwijden** 16:56
I swear I never said that

**lightclient** 16:56
@coindesk

**trent_vanepps** 16:56
@NYT

**trent_vanepps** 16:56
"Core Dev says 1559 is perfection in all aspects" - SOURCES

**lightclient** 16:57
“especially the part that paid miners less”

**mariusvanderwijden** 17:01
🤮

**axic3354** 17:22
network is really bad, getting disconnected frequently

**axic3354** 17:23
also battery at 8% 😁

**trent_vanepps** 17:37
https://twitter.com/optimismpbc/status/1438918529101729797?s=21

**trent_vanepps** 17:37
Lol this is literally what we were just talking about

**sky.cactus** 17:55
<@!425279588009246720> No, just forgot to disconnect.  Already unplugged my mic though.

**axic3354** 17:56
The special mic 🙂

**axic3354** 17:56
I was mostly traveling during the call, so it was hard to follow


### 2021-09-21

**robetorobatox186** 17:26
Hello, I would like to know and with ethereum you can make an independent blockchain, that is, a clone only that I am going to change the PoS and other things

**lightclient** 17:26
ethereum


### 2021-09-22

**sky.cactus** 00:36
Yes.  You can pick any of the clients and swap out the consensus engine.  They all have a few already built, including various forms of Proof of Authority.


### 2021-09-24

**hm2219** 20:39
Hi, I have a question about December update. I saw they are trying to merge and push back difficulty bomb. I know it could be delay but my question is why we need to push back the diff bomb as long as we will merge pow chain to pos chain? What happens to pow chain if we merge and push back the diffculty bomb


### 2021-09-25

**sky.cactus** 04:40
This is better for <#595721451651465227>, but December update is *either* The Merge **or** delaying the bomb.  It is not both.


### 2021-09-27

**nintendox1856** 03:58
guys, please explain this case. A developer sold 10k copies of his erc1155 through his website (minting). Now he is planing a drop of new 10k of erc721 tokens to all holders of erc1155 copies. Please explain, what will be his gas expenses? I heard they can be much lower comparing with the case if he sold 10k erc721 tokens throughout his website directly (especially in a short period of time)


### 2021-10-01

**timbeiko** 14:43
https://github.com/MariusVanDerWijden/go-ethereum/pull/20

**samwilsn** 16:08
See ya!

**peter.davies** 16:10
<@!415548822983278593> Proportional slashing penalties: if you get slashed, you lose 3s/D of your deposit, where s is the total ETH of other validators that got slashed in the time period between 2 eeks before you were slashed and 2 eeks after you are slashed, and D is total deposits. For example, if there is 10 million ETH staking, you get slashed, and 300,000 ETH worth of validators got slashed within 2 eeks of you, you lose 9% of your deposit (this is in addition to the fixed 1/32 minimum penalty).

**peter.davies** 16:11
^ This is from the annotated-specs


### 2021-10-10

**dozip** 05:33
<@456226577798135808> ??


### 2021-10-15

**sky.cactus** 15:18
Where is <@427491045308235776>?  The most regular afterparty attendee.  😛

**cbrzn** 15:19
Hey guys I just started the apprenticeship cohort one today and wanted to see what you were talking about - Hope there's no problem 🙏

**samwilsn** 15:25
Not at all! Everyone is welcome to join.

**kevaundray** 15:28
Currently away 🥲going to attend the eth workshop on Sunday 😆

**djrtwo** 15:30
https://github.com/karalabe/minority

**lightclient** 15:32
<@555252496164192266> what project are you gonna work on?

**cbrzn** 15:34
Actually I am on research phase 😛 Getting to know the details and what gets my attention, but today I saw the issues and these two that attracted me:
- https://github.com/ethereum-cdap/cohort-one/issues/31
- https://github.com/ethereum-cdap/cohort-one/issues/9

Will decide next week! 😄

**lightclient** 15:34
highly recommend 31 😜

**lightclient** 15:35
what timezone are you in?

**cbrzn** 15:35
EST

**cbrzn** 15:35
That's the one with more chances 😄

**cbrzn** 15:35
and you?

**mariusvanderwijden** 16:08
Got to go, cheers

**sky.cactus** 16:15
_takes notes from Peter..._

**peter.davies** 16:31
Reddit also does shadowbanning.

**sky.cactus** 16:55
Me: State Expiry => Portal => Stateless => Sharding

**sky.cactus** 16:59
No geth!

**sky.cactus** 17:28
Camera working.

**timbeiko** 17:32
I joined at the right time!

**lightclient** 17:32
<a:cketh:595706272658227251>

**pipermerriam** 17:32
https://medlineplus.gov/druginfo/meds/a696005.html


### 2021-10-19

**sky.cactus** 09:28
<@415548822983278593> Would it be correct to summarize your feelings about our Twitter censorship discussion as follows:
1. Building censorship resistant financial software is high effort (`build_effort`) but, if successful, extremely effective in the fight against censorship (`build_effect`).
2. Quitting Twitter is low effort (`twitter_effort`), but has a tiny impact on the censorship of speech in the world (`twitter_effect`).
3. `build_effect / build_effort > twitter_effect / twitter_effort`
4. `twitter_effect / twitter_effort` doesn't cross your personal threshold of "things worth doing", but `build_effect / build_effort` does cross your personal threshold of "things worth doing".

**trent_vanepps** 19:37
you were on camera??

**sky.cactus** 19:37
Not I.  Marius.

**trent_vanepps** 19:39
i was just thinking today how ive never seen the face behind the voice.. and then saw this comment 😆 

though for all we know you've borrowed the picture from a generator. and followed up with the matching emoji haha

**pipermerriam** 19:40
thismicahdoesnotexist.com


### 2021-10-21

**thetaoist** 22:47
Hey all. Looking for threshold support. I have been lurking and learning as suggested and would appreciate being specifically tasked to earn any help or guidance to where I could best participate.

**pipermerriam** 22:50
try inverting that.  handing out tasks isn't exactly how this work.  find a project you are interested in, figure out how you are able to contribute and add value, ask specific questions when you've done your homework and still can't figure something out.


### 2021-10-23

**gerbilio.** 20:37
Hi

**gerbilio.** 20:38
anyone could lead me to a support chat about running an eth node please, I cannot seam to find it

**pietjepuk** 20:46
If it's about staking, check out the EthStaker Discord ( https://discord.io/ethstaker ) , more resources here: https://ethereum.org/en/community/

**gerbilio.** 21:25
thanks. it is not staking, my node does not work when running in full syncmode. Probably due to space, thank you


### 2021-10-24

**sky.cactus** 05:09
Your best but is to reach out to one of the client teams.  Geth, Nethermind, Erigon, Besu.  I weakly recommend Nethermind as it is a minority client (we need more people running it) and it has a relatively low-disk-space mode (compared to Erigon/Geth).

**gerbilio.** 08:46
Thank you


### 2021-10-26

**madeof_tin7509** 16:43
so fast

**madeof_tin7509** 16:43
just got the ping


### 2021-10-29

**lightclient** 15:42
<@!425572898787426305> https://twitter.com/lightclients/status/1298680048287809536?s=20

**m.kalinin** 15:43
😂

**peter.davies** 15:52
a^2 + b^2 < (a + b)^2

**ansgar.eth** 15:54
https://ethresear.ch/t/make-eip-1559-more-like-an-amm-curve/9082

**trent_vanepps** 15:59
i'm pretty sure it's just matt saying that

**lightclient** 16:00
shh

**lightclient** 16:06
[attachment: FCPSXbIXsAQ0uF0.png]

**m.kalinin** 16:07
gotta go home! thanks for chatting everyone

**lightclient** 16:07
h/t <@!689161464829050960>

**samwilsn** 16:12
I've gotta go, nice chatting though!

**sky.cactus** 16:13
Are you aware that you have your sound muted <@427491045308235776> (so you can't hear us).

**mariusvanderwijden** 16:49
gtg, see ya

**kevaundray** 17:06
just unmuted 😄

**djrtwo** 17:14
y'all can't hear me?

**sky.cactus** 17:14
We can't hear you if you are talking <@291925846556540928>

**djrtwo** 17:14
damn

**sky.cactus** 17:14
Just see your mic on/off.

**djrtwo** 17:15
having truble speaking

**djrtwo** 17:15
sorryyyyy

**djrtwo** 17:15
will be back

**djrtwo** 17:15
did that

**lightclient** 17:16
did u get a new laptop?

**djrtwo** 17:16
y'all just sounded like insane mice

**sky.cactus** 17:16
That is normal and correct.

**djrtwo** 17:30
mic potentially fixed

**sky.cactus** 17:31
Now we don't want to hear from you.  😛

**djrtwo** 17:31
yeah, working on engine API PRs  instead

**0xraino** 17:35
I gotta jump! Death to Ethereum Carbon.

**sky.cactus** 17:36
BRB, headphone battery switch.

**sky.cactus** 17:36
Back.

**sky.cactus** 18:04
Your mic is broken Ansgar.

**peter.davies** 18:16
https://etherscan.io/address/0xde0b295669a9fd93d5f28d9ec85e40f4cb697bae

**kevaundray** 18:16
https://ethereum.org/en/eth2/get-involved/bug-bounty/

**worldofrice** 18:19
what are u guys talking about

**worldofrice** 18:19
im so lost

**worldofrice** 18:19
smh

**sky.cactus** 18:19
Executable specs at the moment.

**worldofrice** 18:20
what are those

**sky.cactus** 18:20
[attachment: unknown.png]

**worldofrice** 18:21
hmm

**worldofrice** 18:21
ok

**peter.davies** 18:22
https://bounty.ethereum.org/

**worldofrice** 18:22
only 15k 😂

**worldofrice** 18:25
whats this server about

**worldofrice** 18:25
i joined to ask when the merge is lol

**sky.cactus** 18:25
This is the Ethereum Research and Development.

**worldofrice** 18:25
well i can see that

**worldofrice** 18:25
i aint that tough

**sky.cactus** 18:26
You are welcome to hang out and listen, but you probably are looking for a different server.  😄

**jacknelson** 18:26
soon TM

**worldofrice** 18:26
i only mine idk

**sky.cactus** 18:26
I personally wouldn't buy any additional hardware.

**worldofrice** 18:26
wdym 😂

**worldofrice** 18:27
GPUs?

**worldofrice** 18:28
okay guys im gonna go

**worldofrice** 18:28
also eth = bonzai sceme? 😂

**sky.cactus** 18:29
Yeah.  The Merge is soon enough that I wouldn't buy new hardware.

**worldofrice** 18:29
nvm im back

**worldofrice** 18:29
lmao

**worldofrice** 18:30
i mean id say its still worth it

**worldofrice** 18:30
gpus have resale value

**worldofrice** 18:30
but i dont buy hardware lol i just rock with my 30mh/s

**peter.davies** 18:31
The Merge will probably crash GPU prices somewhat, much to the rejoicing of gamers.

**worldofrice** 18:31
eh

**worldofrice** 18:31
not really

**worldofrice** 18:31
miners will move over to other shitcoins

**worldofrice** 18:32
RVN, FIRO, ERGO, stuff like that

**worldofrice** 18:37
are u guys researchers or developers or something like that

**jacknelson** 18:38
we are both

**worldofrice** 18:38
aaaaaaaaaaaaaaaaaaaaaaaaaaaaa

**worldofrice** 18:38
are u sure about that?

**jacknelson** 18:38
??

**worldofrice** 18:39
bitcoin is surely not the only one

**worldofrice** 18:39
ethash

**worldofrice** 18:39
iirc

**peter.davies** 18:39
There is a voice chat that gitty is responding to.

**jacknelson** 18:39
oooh

**worldofrice** 18:39
oh yeah

**worldofrice** 18:39
totally

**jacknelson** 18:39
thank you for clearing that up

**jacknelson** 18:39
i was very confused

**worldofrice** 18:40
lol sorry

**worldofrice** 18:49
wdym bitcoin will be attackable

**worldofrice** 18:58
idk im just saying this proof of stake sounds bad to me

**worldofrice** 18:58
obviously

**worldofrice** 19:00
bye peter

**worldofrice** 19:01
bye micah

**worldofrice** 19:01
bye kev


### 2021-11-10

**thetaoist** 20:10
If anyone can help me secure some hardware for a close friend it would be greatly appreciated. This was her ask......Urgency in acquiring a new GPU for work. Any leads on a Nvidia RTX 3070 ti aftermarket (no founders edition- my pc runs too hot) or above plz keep me in mind! Currently operating a 2060 ti w/ only 6 gb of vram.


### 2021-11-11

**jacktan3797** 03:55
Can anyone give me a goerli test network to bootstrap? My nodes are always out of sync. tks.


### 2021-11-12

**djrtwo** 15:48
This is just an extended work call

**lightclient** 15:52
[attachment: 5txspi.png]

**robocopsgonemad** 15:53
thats more like it

**djrtwo** 15:57
p2p fork

**djrtwo** 15:57
gotta run

**djrtwo** 15:57
later

**sky.cactus** 15:59
Sadly, these always start as that.  You have to show up much later in the evening (or day) to get the tail end of terribleness.... after everyone is drunk.

**ansgar.eth** 16:01
(deleted, Justin's link is the proper one)

**robocopsgonemad** 16:01
https://ethresear.ch/t/mev-boost-merge-ready-flashbots-architecture/11177

**mariusvanderwijden** 16:06
"The situation shouldn't be happy" - <@!301186049323958275>

**Deleted User** 16:08
hello, new here

**Deleted User** 16:08
what are u doing here? research?

**sky.cactus** 16:08
Yes.  Ethereum Research discussions.

**Deleted User** 16:08
cool place

**Deleted User** 16:09
never see before a lot of people in voice in smart ethereum channels

**trent_vanepps** 16:13
agree with tim

**trent_vanepps** 16:24
did not expect~~ to be relitigating ~~progpow therapy today haha

**0xraino** 16:24
less relitigation more feelings mostmortem

**trent_vanepps** 16:25
sure, yeah

**lightclient** 16:29
[attachment: image0.jpg]

**lightclient** 16:29
health of ethereum network before attack

**trent_vanepps** 16:30
matt u are a 50 pound turkey

**trent_vanepps** 16:30
would the president even pardon you?

**trent_vanepps** 16:30
unclear

**lightclient** 16:31
sounds plump - i hope they don’t pardon me

**trent_vanepps** 16:31
all simps in service of papa biden

**trent_vanepps** 16:32
let me fill ur plate

**trent_vanepps** 16:32
cover me in gravy

**mariusvanderwijden** 16:32
WTF is going on here

**0xraino** 16:33
[attachment: Screen_Shot_2021-11-12_at_10.32.57_AM.png]

**trent_vanepps** 16:33
marius u are a christmas goose

**lightclient** 16:33
re a goose

**lightclient** 16:33
foreign

**trent_vanepps** 16:34
are you trying to screenshot me in case i delete haha

**trent_vanepps** 16:35
ANSGAR IS BEING PAID TO FORK

**lightclient** 16:35
that’s going in my folder of random shit trent does

**0xraino** 16:35
Just so you know I have it. 😈

**trent_vanepps** 16:35
chaotic evil ansgar right here

**trent_vanepps** 16:38
https://twitter.com/trent_vanepps/status/1459199002826747912?s=20

**mariusvanderwijden** 16:44
Ethereum Ethereum Classic

**mariusvanderwijden** 16:45
Most likely we fuck something up...

**trent_vanepps** 16:46
who is we

**mariusvanderwijden** 16:47
I

**sky.cactus** 16:47
Also on ACD Zoom calls.

**trent_vanepps** 16:49
micah knows the way

**robocopsgonemad** 16:50
I'm out. bugs to fix, good weekend to y'all

**sky.cactus** 16:51
Ŧ

**lightclient** 16:57
wait lol i'm on the consensys tag

**trent_vanepps** 16:58
you have both

**lightclient** 17:01
trent is now chain jesus

**ansgar.eth** 17:01
always was

**trent_vanepps** 17:03
every significant culture has its subcultures and cults.. it's only a matter of time imo

**mariusvanderwijden** 17:03
So all EOA's are stuck

**kevaundray** 17:04
Micah, can you get me access to this address : https://etherscan.io/address/0x0000000000000000000000000000000000000000 ?

**kevaundray** 17:04
I think nobody can access it

**lightclient** 17:04
his point only works for smart contracts not eoas

**mariusvanderwijden** 17:04
Haha just started typing the same thing

**Deleted User** 17:05
why you trolling

**lightclient** 17:05
okay enough shitposting for today, gonna hop

**mariusvanderwijden** 17:05
Noooo

**mariusvanderwijden** 17:06
My address is only a hamming distance of 255 away from 0x000, can you unlock it pls

**lightclient** 17:08
btw i read <@213672586264051717>’s twitter bio as “ethereum core dev cto”

**lightclient** 17:08
🤝

**0xraino** 17:09
I am the CTO of Ethereum. AMA

**mariusvanderwijden** 17:09
when merge

**Deleted User** 17:09
When sharding ser, my familia

**0xraino** 17:09
By christmas. Guaranteed.

**mariusvanderwijden** 17:09
which year

**mariusvanderwijden** 17:10
every year

**0xraino** 17:10
2021 christmas for merge

**0xraino** 17:10
For sharding we release 1 new shard every christmas for the next 64 years

**.someoneanonymous** 17:10
I can’t wait for this to get tweeted and then people will complain it got delayed.

**Deleted User** 17:11
👀  alpha to long the sharding chart

**trent_vanepps** 17:11
dropping, see everyone around

**0xraino** 17:12
byeee

**peter.davies** 17:16
also dropping

**peter.davies** 17:16
bye

**mariusvanderwijden** 17:25
So with verkle tries, making a light client for optimistic rollups would be way easier

**sky.cactus** 17:59
The EIP that shall not be named.

**sky.cactus** 18:26
[attachment: unknown.png]

**axic3354** 18:27
You have this party chat going for liek 3 hours at this point?

**sky.cactus** 18:27
🥳

**djrtwo** 18:27
mic problems. y'all ar still here

**djrtwo** 18:27
nuts

**sky.cactus** 18:27
🥥 🌰

**djrtwo** 18:27
I will leave the room. no time to fix mic

**mariusvanderwijden** 18:28
😭

**mariusvanderwijden** 18:44
```
> debug.traceTransaction("0x28d01c44d46217e141e02783a89ffff35d3f91fd9ce91649fad6375fd5c0beca")
{
  failed: false,
  gas: 23204,
  returnValue: "",
  structLogs: [{
      depth: 1,
      gas: 19979000,
      gasCost: 2,
      op: "DIFFICULTY",
      pc: 0,
      stack: []
  }, {
      depth: 1,
      gas: 19978998,
      gasCost: 2,
      op: "DIFFICULTY",
      pc: 1,
      stack: ["0x0"]
  }, {
      depth: 1,
      gas: 19978996,
      gasCost: 2200,
      op: "SSTORE",
      pc: 2,
      stack: ["0x0", "0x0"],
      storage: {
        0000000000000000000000000000000000000000000000000000000000000000: "0000000000000000000000000000000000000000000000000000000000000000"
      }
  }, {
      depth: 1,
      gas: 19976796,
      gasCost: 0,
      op: "STOP",
      pc: 3,
      stack: []
  }]
}
```


### 2021-11-17

**mahirabbas** 10:25
couldnt zk snarks/starks be implemented on main chain in the future?

**mahirabbas** 10:25
then more scalability on main chain

**mahirabbas** 10:26
wouldnt that increase scalability from rollups by a huge amount

**sky.cactus** 10:37
Yes, but this is far in the future.

**muddlebee** 12:54
not tooo far 🚀

**mahirabbas** 20:14
Im assuming when the maths reach more maturity as well as implementation details?

**sky.cactus** 20:16
Improvements in the underlying math (more efficient), and tooling to actually build/test/operate zk systems.


### 2021-11-21

**4d8c** 04:36
General question about gas fees. Shouldnt gas fees always rise to the point of profitability of using the network? And that's for any network.

**sky.cactus** 05:28
<#692078615269212180> for further discussion, but yes more or less.  It reduces to a simple supply/demand problem where each block has a fixed supply of block space, and there is some public demand for blockspace at that time.  The price will rise, reducing demand, until the two are equal.

**4d8c** 05:30
But if there is X profit to be obtained then shouldn't the transaction cost rise to meet that? So the more profitable it is to be making transactions the higher fees will rise?

**4d8c** 05:34
Regardless of capacity

**sky.cactus** 06:47
The "profitability" of using Ethereum just increases demand, but otherwise doesn't change the calculus.

**4d8c** 07:57
So we should expect cost of using the network to rise to meet it's most profitable users?

**sky.cactus** 09:17
I wouldn't say "most profitable users" as much as "the users willing to pay the most".

**4d8c** 23:46
Mmm good point. I'm making the assumption that those willing to pay the most intend to eventually accrue more than that expense

**4d8c** 23:48
I guess my concern is around gas fees always rising as those using the network become more profitable, regardless of mitigations against that, effectively leading to an inevitable pricing out of most users, and if this has been considered.


### 2021-11-22

**4d8c** 00:08
Another way of putting it might be can we make the system useful and valuable for users without pricing them out?

**sky.cactus** 03:15
We can increase supply (stuff is being worked on to enable this like state expiry, layer 2s, regenesis, portal network, etc.).

**4d8c** 03:16
Sure, but doesn't this hold regardless of supply?

**4d8c** 03:16
as in any measure will be temporary if its just capacity increase

**sky.cactus** 03:16
One can imagine a supply that is large enough that everyone can transact as much as they desire and there is still space left.

**4d8c** 03:16
So profit opportunities will cap out at some point?

**sky.cactus** 03:17
We cannot predict how much supply is "enough", but we can assert that there does exist some level of supply that matches demand.

**sky.cactus** 03:17
Again, I think calling this "profit opportunity" is the wrong mental model.  It is a simple economic supply/demand curve intersection problem.

**sky.cactus** 03:20
There is demand for blockspace by users (for any reason), and there is a supply of blockspace.  An increase in fees decreases demand, as people are no longer interested in utilizing the network at a higher price.  An increase of supply results in a decrease in fees due to the auto-adjustment algorithm.

**4d8c** 03:41
Sure, so you are assuming demand is limited?

**4d8c** 03:42
or rather there is a world where supply is large enough for any demand?

**sky.cactus** 05:51
If you want to continue discussing this the conversation should really be moved over to <#692078615269212180>.

**roguedealer3678** 21:25
Struggling to get onto someone from EF — we’re looking to host ETHDownUnder 2022 — Australia — near Uluru [middle of Australia] — can anyone point me in the right direction. Sorry for using Eth r&D discord for this. I too hate noise pollution haha

**timbeiko** 22:18
https://esp.ethereum.foundation/en/ is probably the best place to get help!


### 2021-11-24

**Deleted User** 23:26
[attachment: Screen_Shot_2021-11-24_at_11.03.04_PM.png]

**Deleted User** 23:26
<@456226577798135808> ===scam

**Deleted User** 23:26
<@&595685821026271242>

**trent_vanepps** 23:27
do you have proof?

**Deleted User** 23:30
Do you need proof to someone add role ''Administrator ''

**Deleted User** 23:31
This shit scam banned from Solana,Augur,1Inch.Stratos

**Deleted User** 23:31
I don't care if you ban him or not just warning community

**Deleted User** 23:31
You can checked who I'm

**Deleted User** 23:32
We share same server Ethereum.org

**Deleted User** 23:32
go and check

**unleashtheheesh** 23:54
I think he's right


### 2021-11-25

**sky.cactus** 10:42
It is a common scam to utilize the about section of ones profile to add things like "support" and "moderator" and "help desk" to trick users into thinking the person has some official role within the community.

**ashhh26.** 11:54
Do anyone have idea about forking the BSC ?

**trent_vanepps** 13:23
Yes, but I need a screenshot of them dming at least. Can’t just ban people randomly

**sky.cactus** 13:24
I can appreciate your hesitancy.  All I can say is that my team bans probably 100s of accounts per day that do this type of scam and we have become proactive about it because it is so common.

**sky.cactus** 13:25
It is certainly possible that there is some legitimate user that thought putting `ADMINISTRATOR` in their Discord "about me" section was a reasonable non-scammy thing to do, but we also *know* that there are bots out there that do this *exact* thing in droves every day to scam people.

**sky.cactus** 13:25
I weigh it around 99.95% chance this is a scammer based on that about me, just based on my personal experience.

**sky.cactus** 13:26
Another similar common scam is to name the account "Help Desk" or "Support" or "Administrator" or Moderator".  I think they shifted away from this because that is *really* easy to notice and auto-ban with a bot, so they switched to putting that in the about me section of Discord because that is harder to automatically detect/notice.

**Deleted User** 18:42
[attachment: Screen_Shot_2021-11-25_at_7.41.55_PM.png]

**Deleted User** 18:42
<@!897654941412388905> ==scam

**pietjepuk** 18:58
<#844188570101350470>


### 2021-11-26

**trent_vanepps** 15:33
disrespect to tim's closing
[attachment: unknown.png]

**peter.davies** 15:34
Droopy drawers

**sky.cactus** 15:35
Double Droopy Drawers.

**djrtwo** 15:35
3D

**robocopsgonemad** 15:36
did socials blow up yet for potential drop in gas?

**trent_vanepps** 15:39
there was some chatter when the EIP dropped

**djrtwo** 15:40
can we do a redirect of this page to eip-4488
https://eips.ethereum.org/EIPS/eip-2428

**djrtwo** 15:49
gotta run! talk to y'all soon

**suburbandad_** 15:49
about 4444 - wouldn't that prevent new execution clients from being able to bootstrap once TTD is more than 1 year old?

**sky.cactus** 15:50
You won't be able to sync from genesis.  You can still do things like snap sync and whatnot.

**robocopsgonemad** 15:50
i think the portals are supposed to handle a need to sync from gen

**suburbandad_** 15:51
currently sync stops at TTD, and we rely on reverse sync for blocks post TTD though right?

**djrtwo** 15:51
you can reverse header sync to the bound provided by 4444

**djrtwo** 15:52
and then if you want anything else, you go to an out-of-band (out of standard ethereum p2p network at least) standard

**djrtwo** 15:52
e.g. torrent, portal, or something

**suburbandad_** 15:52
hopefully 1 year post TTD we have a better solution for EL sync than reverse sync anyway ?

**djrtwo** 15:53
I mean, EL sync is reverse header sync, forward body sync for historic blocks

**djrtwo** 15:53
but state sync is fast/snap/etc

**djrtwo** 15:53
(for those not erigon)

**djrtwo** 15:54
so state sync is orthogonal and doesn't require all historic blocks anyway

**djrtwo** 15:54
and as mentioned on the call, erigon seems happy to use a non-p2p distribution mechanism for historic blocks

**suburbandad_** 15:55
we have been discussing out-of-protocol sync options for besu as well, with trust tradeoffs

**suburbandad_** 15:55
the only problem, presumably is TTD -> 4444 cutoff for headers then

**kevaundray** 15:56
What am I listening to <@415548822983278593> 😂

**suburbandad_** 15:58
next call,  👋

**peter.davies** 16:32
https://en.wikipedia.org/wiki/Second-system_effect

**robocopsgonemad** 16:45
i'm gonna go look at address compression, instead of expansion... sorry for tossing that grenade into the convo then leaving 🙂

**sky.cactus** 16:53
<@427491045308235776> This should answer your question: https://github.com/binance-chain/bsc/issues/553

**ansgar.eth** 17:27
https://www.youtube.com/watch?v=2Q26XIKtwXQ

**lightclient** 18:06
[attachment: 817A1C13-F721-4603-81A1-AE53BB5C5299.jpg]

**0xraino** 18:49
<@!427491045308235776> , what team do you work with?

**kevaundray** 18:50
I don't work for a team, but I'm working on verkle tries at the moment

**0xraino** 18:50
Nice!

**0xraino** 18:50
Just wanted to get some context cause I hadn't seen you around

**kevaundray** 18:51
ah yeah np 🙂

**axic3354** 18:51
<@!427491045308235776> is on every party chat

**kevaundray** 18:51
😄

**ansgar.eth** 18:52
He is basically paid by the EF for his Friday evening party time

**0xraino** 18:52
hahaha

**0xraino** 18:55
spikeball a baby

**axic3354** 19:10
<@!301186049323958275> pure evil or just have a "very simple fitness function"?

**sky.cactus** 19:11
My gut says pure evil.
My neocortex says "very simple fitness function".

**axic3354** 19:12
aight 👋

**axic3354** 19:27
wanted to leave but kept listening 😅

**axic3354** 19:28
<@!213672586264051717> https://ipsilon.xyz <<<

**0xraino** 19:48
https://info.uniswap.org/#/tokens/0x7a58c0be72be218b41c608b7fe7c5bb630736c71

**0xraino** 20:21
I have successfully swapped my PEOPLE for WETH. Take that <@!415548822983278593>.

**ansgar.eth** 20:25
ngmi

**axic3354** 20:32
So <@!360491619402776577> is saying he wasn't coding *before the internet*?!

**mariusvanderwijden** 20:33
I'm pretty young :p

**axic3354** 20:40
Not many ethrd people were coding before early 70s though 🙊

**lightclient** 20:48
fuk

**.vbuterin** 20:49
?

**lightclient** 20:49
haha

**sky.cactus** 20:49
Only people in #party-lounge understand what happens in <#823588372743323658>.  😄

**.vbuterin** 20:49
Sorry when I hear someone saying an unexpected "fuk" in a developer discord I immediately worry if we got a consensus failure on mainnet 🤣

**randomishwalk** 20:50
Fuk

**lightclient** 20:50
i can't get my mic working

**sky.cactus** 20:50
We can tell.

**.vbuterin** 20:50
Oh dear did I just create a meme

**mariusvanderwijden** 20:50
Why do you guys have `chat` unmuted?

**sky.cactus** 20:50
It is the new version of "u up?"

**randomishwalk** 20:50
Fukcoin ERC20

**randomishwalk** 20:50
Thx <@273808422753796097>

**axic3354** 20:51
<@!543900561460822016> you need to use your human mic and not the AI one

**lightclient** 20:52
my b

**0xraino** 20:52
[attachment: Screen_Shot_2021-11-27_at_2.22.40_AM.png]

**kevaundray** 20:54
👋

**mariusvanderwijden** 20:58
4x4

**phybrackets** 21:02
https://www.reddit.com/r/rust/comments/qzme1z/moderation_team_resignation/

**phybrackets** 21:02
:/

**randomishwalk** 21:08
That’s sad to see. Anyone know the full backstory? I’m not as familiar with Rust

**void.xyz** 21:08
hi everyone <:PES3_Wave:689493304316002471>

**void.xyz** 21:09
can we pin this for the memes

**axic3354** 21:18
aight, really for this time 👋

**ansgar.eth** 21:18
haha, bye Alex!

**void.xyz** 21:22
<@!360491619402776577> do you have a link to this discussion?

**mariusvanderwijden** 21:24
No

**void.xyz** 21:24
i'm generally opposed to twitter spaces because the quality of discussion is so much lower

**void.xyz** 21:26
"Ethereum Protocol Q&A"


### 2021-12-01

**3xmd1559sporebraytondingo** 12:46
Perhaps this is a bit heavy for chat, but I'm wondering how the core devs feel about "the human cost of Ethereum", or "Ethereum is one of the missions of my life", or both of these being true together.

**3xmd1559sporebraytondingo** 12:50
There is a devcon diary of Greg on Youtube, where he mentions a feeling that there's a transition from a family to a community, and how it feels somewhat different. The culture of Ethereum-adjacency feels to me as rather distinct from those of the wider open source space for instance, and also a little different from the energy of academic economics, and people who like maths and CS, etc. I'm confident these perceptions are particular to me, though I'd love to hear what perceptions others have that they suspect are particular to themselves.

**3xmd1559sporebraytondingo** 12:52
The recent tweetstorms stemming from Avalanche <> Ethereum relations unlocked quite a lot of energy. It was strangely bliss-evoking to see the latent become the expressed.

**3xmd1559sporebraytondingo** 12:54
One type of thread that arose was of the sort "here I am, in some part of my home, at some peculiar hour, working on Ethereum".

**3xmd1559sporebraytondingo** 12:55
I have witnessed incredible excitement from academics, and seemingly destructive intensities of drive by founders, for instance.

**3xmd1559sporebraytondingo** 12:57
I suppose the kernal-pursuit of this open-ended waterfall of text is "what is it like to be a deep Etherean", and "what is the true price of Ether".


### 2021-12-04

**muddlebee** 15:43
I didn't get the point you are trying to make?

is it still around `the human cost of Ethereum` ? where it started from 

and got deviated to `"what is it like to be a deep Etherean", and "what is the true price of Ether".` ?


### 2021-12-10

**timbeiko** 15:36
I don't know how y'all can just jump into the lounge like that 😅 I need a break, might pop in later!

**trent_vanepps** 15:46
I would never micah

**barnabemonnot** 15:46
popping in to see what kind of party is happening over there 🙂

**trent_vanepps** 15:54
lol no he didn't win

**trent_vanepps** 15:57
micah owns ethereum classic as well

**trent_vanepps** 15:57
hEdGe uR bEts

**trent_vanepps** 16:00
is this a meme?

**trent_vanepps** 16:00
lol marius would remember that guy

**peter.davies** 16:00
https://www.youtube.com/watch?v=lCcwn6bGUtU

**trent_vanepps** 16:01
he's got it memorized

**trent_vanepps** 16:01
yah devconnect

**barnabemonnot** 16:03
good fun 🙂 enjoy your friday all! see you

**trent_vanepps** 16:04
lol vacuuming

**trent_vanepps** 16:04
got it

**trent_vanepps** 16:04
that is a very quiet vacuum

**void.xyz** 16:48
hi everyone 🙂

**mariusvanderwijden** 16:49
gtg

**mariusvanderwijden** 16:49
cya

**lightclient** 16:55
LFG

**peter.davies** 17:04
https://en.wikipedia.org/wiki/No-trade_theorem

**trent_vanepps** 17:15
<@!99602475178295296> i hope you don't get the wrong idea about all this conversation 😅

**trent_vanepps** 17:16
geth devs are not blackhats, no one is bribing core devs

**sky.cactus** 17:16
Or are they...

**void.xyz** 17:16
that's exactly what a black hat would say

**void.xyz** 17:16
<:KEK:586240877358350341>

**void.xyz** 17:25
[attachment: unknown.png]

**timbeiko** 17:25
wow, seems I misssed a good after party

**trent_vanepps** 17:26
i think nothing of value was created

**trent_vanepps** 17:26
or missed

**trent_vanepps** 17:26
just shenanigans

**lightclient** 17:32
per usual

**ansgar.eth** 17:36
is there even such a thing as objective value of anything?

**ansgar.eth** 17:36
I would definitely invest in $LOUNGE, very bullish

**trent_vanepps** 17:52
kk dropping off! have a good weekend all

**void.xyz** 17:53
it sounds like there is an epistemological limit to getting multiple individuals to agree on what happened in the meatspace/physical world

**void.xyz** 17:58
[attachment: iu.png]

**kevaundray** 18:09
Got to go 👋

**void.xyz** 18:11
i think the concept of forking touches on the concept of negative freedom

**void.xyz** 18:12
which IMO is the more liberating freedom compared to positive freedom

**sky.cactus** 18:13
Negative freedom?

**ansgar.eth** 18:13
"freedom from" vs "freedom to" (I assume)

**void.xyz** 18:17
positive freedom allows the individual to choose from a given set of choices, but negative freedom completely negates the given and allows for something completely novel to be created

**void.xyz** 18:43
gn

**void.xyz** 18:43
👋

**sky.cactus** 18:45
I'm a *huge* fan of negative freedoms.

**sky.cactus** 18:45
"These are the things you aren't allowed to do, everything else goes."

**mariusvanderwijden** 18:57
😱


### 2021-12-12

**Deleted User** 05:44
What makes ethereum PoS different from other PoS on the market?

**vorot93** 11:28
potentially huge size of validator set for one


### 2021-12-13

**sky.cactus** 01:29
This is a better question for <#595701173944713277>.


### 2021-12-18

**kkvvkmuup** 05:02
收算力，说明：每天结算前一天的收益，结算时间为每日 上午10:00
计算公式：24H算力/总算力*收益E*当前E价格*人民币价格*0.98
每天收益高于0.005e，自动结算，每天一次
特色：提供ali精品线路，稳定，延迟低，ssl证书，线路加密，安全，eth第一大池：ethermine，pplns模式，长期高，延迟份额算65%收益

详细加群tg：https://t.me/+QZ8a-RS-wYwzYTRl

**for3ternity** 14:47
anyone remember an article from spring where buterin commented on the so far not utilized potentials of blockchain?

**for3ternity** 14:47
specific organisations etc


### 2021-12-19

**mpj** 17:18
Is this what you mean https://youtu.be/oLsb7clrXMQ ?

**mpj** 17:18
<@718714499422617680>

**for3ternity** 20:29
Thanks probably that's it! I'll check it. It's one of my 3 Todo for 2022!


### 2021-12-27

**sky.cactus** 19:46
<@&595685821026271242> https://discord.com/channels/595666850260713488/823588372743323658/925081972018126848

**eztrades3294** 20:49
Hello


### 2021-12-30

**_btc.eth** 06:27
hi

**_btc.eth** 06:28
Do you have a Chinese channel

**abcoathup** 21:04
Channels are in English.  This Discord is for Ethereum R&D
https://discordapp.com/channels/595666850260713488/745072678079168654/745076277265825802


### 2022-01-03

**jeffamazon** 19:02
https://old.reddit.com/r/ethereum/comments/ruw62b/there_is_a_very_dangerous_disgusting_scam_going/

**jeffamazon** 19:02
Has this been made aware?


### 2022-01-04

**sky.cactus** 05:34
<#844188570101350470> please.

**jeffamazon** 05:40
Thanks


### 2022-01-07

**dawn5274** 07:08
Did you find the Chinese channel?

**0xraino** 15:29
https://github.com/philipl/pifs

**samwilsn** 15:32
<@!301186049323958275> https://en.wikipedia.org/wiki/AACS_encryption_key_controversy

**samwilsn** 15:34
https://en.wikipedia.org/wiki/Safe_harbor_(law)

**mariusvanderwijden** 15:44
Bikeshedding

**samwilsn** 15:55
If we were to have an official Ethereum cocktail...

**0xraino** 15:55
Martin-tini

**samwilsn** 15:55
😮

**samwilsn** 15:56
How about an official list of Ethereum drinks.

**samwilsn** 15:56
I'll make an EIP 😄

**parithosh** 15:56
first 3D Blockchain

**0xraino** 15:56
SLOAD Fashioned

**timbeiko** 15:57
hoping off, talk soon 👋

**trent_vanepps** 15:58
this one?

https://ethereum-magicians.org/t/idea-adding-block-in-two-way-order-of-genesis-block/7916

**torchhorse4830** 15:59
I’d be really interested to know the philosophical implications of this.

**trent_vanepps** 16:02
i dont understand the concept, tbh

**parithosh** 16:02
ngmi

**lightclient** 16:05
https://www.reddit.com/r/ethereum/comments/rwojtk/ama_we_are_the_efs_research_team_pt_7_07_january/

**lightclient** 16:05
wtf the ef research team is now competing with the party lounge

**lightclient** 16:06
i thought we had monopoly on the 6 hrs after acd

**sky.cactus** 16:07
(╯°□°）╯︵ ┻━┻

**parithosh** 16:10
I feel like they are cheating on the AMA tho
[attachment: Screenshot_2022-01-07_at_17.10.03.png]

**lightclient** 16:10
pathetic

**parithosh** 16:10
[attachment: coverpower.jpg]

**trent_vanepps** 16:13
<@!415548822983278593> i was an architect before crypto

**ansgar.eth** 16:17
oh nice!

**samwilsn** 16:22
Inside Job on Netflix is pretty funny and references a bunch of these kind of theories.

**mariusvanderwijden** 16:27
And this is why we shouldn't let people send transactions on ethereum...

**ansgar.eth** 16:29
me when talking about human cognitive biases
[attachment: Screen_Shot_2017_07_13_at_1.09.20_PM.0.jpeg]

**trent_vanepps** 16:45
babylon bee is soooo bad lol

**sky.cactus** 16:45
Die!  Babylon Bee for life!  Down with Onion!

**parithosh** 16:46
https://www.ruginsider.com/rug-industry-news

**trent_vanepps** 16:46
i really enjoyed this 

https://www.youtube.com/watch?v=KSXKzPOcYDU

**joeysantoro** 19:06
<@!301186049323958275> <@!415548822983278593> fyi I'm just listening in. Have a few zoomed out qs when the convo permits

**trent_vanepps** 19:34
damn micah that's bleak 😆

**sky.cactus** 19:34
The future is what it is.  😛

**trent_vanepps** 19:35
ya'll really be talking over each other damn haha

**joeysantoro** 19:35
sorry hahah

**trent_vanepps** 19:35
not you haha

**trent_vanepps** 19:36
voice chats are hard

**jetjadeja** 19:36
had to head out but it was great listening to you guys

**jetjadeja** 19:36
take care!

**joeysantoro** 19:37
exactly, fully agree with <@!543900561460822016>

**trent_vanepps** 19:41
i don't understand, aren't arbitrum and optimism already starting with these exact compromises? no fraud proofs, centralized sequencing

**joeysantoro** 19:41
they are but something seems to still be off, no?

**joeysantoro** 19:42
Narratively they are not close to solana

**joeysantoro** 19:42
Possibly the lack of a token

**ansgar.eth** 19:42
they are! I am a fan of their approach, but many core developers criticise them for it

**djrtwo** 19:42
Centralized sequencing is secure on a real l2! A tradeoff in some spaxe but secure

**ansgar.eth** 19:42
right, if anything, I think rollups need more business development effort

**djrtwo** 19:42
And arbitrum has fruad proofs, no?

**djrtwo** 19:43
Or do they still have the fraud proof submission white lsit?

**trent_vanepps** 19:43
Micah "noah building the ark" zoltu

**notnotstorm** 19:43
the decentralized replacements for twitter already exist, but network effects mean they won't gain traction

**trent_vanepps** 19:44
lol danny you're not even listening, get in here

**ansgar.eth** 19:45
that's why I am even a fan of polygon - definitely the one most unclear about their decentralization roadmap, but I like that we also have "l2 projects" (in the broad sense) with a more aggressive startup attitude

**joeysantoro** 19:45
yes definitely

**ansgar.eth** 19:45
because that's what's needed to compete with the solanas of the world in the short-term

**trent_vanepps** 19:46
this conversation is 1000x more productive than the typical post-ACD chats lol

**sky.cactus** 19:46
Pft, all of these are super productive.  😛

**sky.cactus** 19:52
👋 <@427491045308235776>.

**sky.cactus** 19:54
I think the fundamental disagreement here is metric of success.  For me, the metric of success is that when a human finds themselves unable to use the legacy financial system due to state restrictions/censorship, Ethereum is there to catch them.  For many, the metric of success is users or market cap.

**ansgar.eth** 19:59
I think this discussion highlights the value a quick EIP-4488 could have provided though - it seems to me most core developers simply weren't aware of the urgency for action many application developers felt and still feel

**trent_vanepps** 20:03
i think both of these are true:

1. the lack of connection of core devs to the application/ L2 layer is a persistent problem

2. 4488 was rushed, and a change of this level needs more time to be evaluated

**sky.cactus** 20:08
Can I be a core dapp dev?

**ansgar.eth** 20:09
AllCoreDapps

**lightclient** 20:11
[attachment: image0.jpg]


### 2022-01-08

**vorot93** 10:59
4488 is both rushed _and_ one of those overcomplicated proposals that change semantics of existing entities.

_If_ we are so willing to heavily bank on tx data for storage, maybe make a new tx type instead, with its own semantics (no execution) and pricing (cheap data)?

**vorot93** 11:00
<@415548822983278593> <@273808422753796097>

**.vbuterin** 11:17
That's exactly what the sharding proposals are doing; the likely roadmap has a step 1 which has the new data in the final format, but no actual sharding, and then step 2 adds shared validation and increases the block size

**.vbuterin** 11:20
Honestly, I know this is controversial in crypto but I think we should not be so quick to view "rushed" as necessarily bad. The building IS burning. High fees ARE a de facto liveness failure. Users ARE losing more to high fees than they are to security bugs, which implies that thinking high fees are an issue of equal severity to security bugs, to be patched with wartime measures if necessary until cleaner solutions can pick up the slack, is a very reasonable mindset to have

**.vbuterin** 11:24
Of course this doesn't imply any particular conclusion wrt any specific EIPs, but it does imply a direction of thought. Maybe that direction of thought could lead to more clever short term compromises!

**.vbuterin** 11:26
The "new transaction type" approach has the issue that it's much more complex, it's not a 5 line change, neither for the core protocol nor for the rollup devs. So if we do that, we need to make the new txs be in the format that they will be in for sharding, so we at least push the rollup teams through the effort of updating once instead of twice

**.vbuterin** 11:26
And I do think we are not that far away from having exactly such a proposal

**.vbuterin** 11:27
Though even still, it's far from a 4488 in terms of ease of implementation

**vorot93** 11:45
No it isn’t, we have tx type envelope exactly for such occasions

**vorot93** 11:45
Not executing special tx type transactions is like one if clause

**.vbuterin** 11:46
Ok that's good to know!

**.vbuterin** 11:46
Good news for the proto-sharding approach

**.vbuterin** 11:46
Though rollups still would need to rearchitect

**vorot93** 11:47
It’s always possible to increase block gas limit, Erigon family of nodes won’t break a sweat

**.vbuterin** 11:47
I'd support doing more gas limit increases

**.vbuterin** 11:49
If the roadmap is "gas limit up a little soon, data txs in sharding format before EOY" then I think that's very workable!

**pietjepuk** 11:50
On that topic (and the multidimensional EIP-1559), is there a difference in pricing envisioned for data that grows the state size, and data that just becomes part of history (but doesn't grow state size)?

**.vbuterin** 11:50
That's already status quo, no?

**pietjepuk** 11:52
I meant more along the lines of, a gas limit increase is more acceptable if we can guarantee the state size won't grow as much (or at all). Because EIP-4444 and stuff are easier to realize than state expiry.

**sky.cactus** 11:52
This implies that the metric of success for what we are building is "more users" or "bigger market cap".  Those aren't metrics I'm building toward.  I'm building toward, "robust censorship resistant system that people can fallback to when nations censor their financial transactions".  I would much rather build for users in 5 years (who I think will need that more than users today) than build for today (where relatively few users need what Ethereum offers).

**sky.cactus** 11:53
This means not taking on technical debt today, because future users are more voluminous than today users.

**vorot93** 11:53
You are building towards the metrics of playground for rich kids, I get that

**vorot93** 11:53
I’m not that rich, sorry

**sky.cactus** 11:53
No.  I want to not make sacrifices today that we pay for tomorrow so we can attract users today.

**sky.cactus** 11:54
I would rather focus on building toward the Ethereum of 5 years from now, because the world will need Ethereum more then than now.

**vorot93** 11:54
Then Solana will take this Discord’s place and we can all retire

**sky.cactus** 11:54
Every time we eat tech debt today, we are hurting Ethereum in the future.

**sky.cactus** 11:55
If a centralized system is sufficient, then we don't need Ethereum and I'm OK with that.  I don't believe that is the case.

**vorot93** 11:55
There’s nothing more hurting to Ethereum than the gas fees screen on MetaMask

**.vbuterin** 11:55
I don't think short term gas limit increase is a long term debt or sacrifice! Any increase can be pre-agreed to be temporary, even add an ice-age-like decrease over time

**sky.cactus** 11:55
The state growth is permanent at the moment.

**.vbuterin** 11:55
Post-PBS state will be much less of an issue

**vorot93** 11:56
State growth is negligible and keeps being negated by improvements in db layout

**sky.cactus** 11:56
Once we have stateless or state expiry, I'll be much more open to gas increases.  Until then, I don't like making changes in *hopes* that we land state expiry or stateless soon™️ .

**vorot93** 11:56
It can and will be slowed down enough to not outpace the growth of SSDs over time

**sky.cactus** 11:57
We are already way past what I think is healthy, because I think we should be targeting consumer hardware (which runs other things at the same time).

**pietjepuk** 11:57
Doesn't this assume a Verkle tree as well? Or can I "Don't trust, verify!" / partake as a user in sending transactions without having the full state without verkle trees?

**sky.cactus** 11:57
Stateless *functionally* depends on verkle trees.

**vorot93** 11:57
Yeah so? Ethereum state fits on a phone

**sky.cactus** 11:57
In theory it doesn't, but witness sizes are too big with MPTs to be useful.

**pietjepuk** 11:57
"I'm not rich enough for a phone like that"

**vorot93** 11:58
64GB enough for unhashed state table

**sky.cactus** 11:58
Does Erigon have full state pruning yet?

**sky.cactus** 11:58
Does anyone?

**sky.cactus** 11:58
(in production, not beta)

**vorot93** 11:59
What is state pruning?

**vorot93** 12:00
We don’t prune block headers and bodies because they are required for bootstrapping over devp2p

**sky.cactus** 12:00
Meaning you only store the latest state (and maybe the state for some small number of blocks back).

**sky.cactus** 12:00
And you don't have any extraneous data that you need to store beyond that.

**vorot93** 12:01
Yes we can do that, it works

**sky.cactus** 12:01
The general point is that if you look at the size on disk for *any* Ethereum client, it is well over 64GB at any given point in time.

**sky.cactus** 12:01
Last I checked, Nethermind is the smallest right now and only if you run in "I don't care about network health mode".

**sky.cactus** 12:01
And even they are hundreds of GB last I checked (maybe close to 200GB, though their pruning isn't perfect so it grows over time unless you resync from scratch).

**alexsharov** 12:03
Yes, Erigon’s pruned node is 600gb (300gb of them are blocks - to serve by p2p).

**sky.cactus** 12:03
My employees have 250GB drives (one of the most common drive sizes for commodity hardware), and a good chunk of that is needed for OS, applications, etc. if you install a couple games, download a movie or two, and you now can't run Ethereum (even Nethermind).

**sky.cactus** 12:04
I think history pruning (4444 or the like) would also make me less hardcore about no gas limit increases.

**sky.cactus** 12:04
Pruning + state expiry + stateless all together would turn me into an "Ethereum big blocker" I suspect.

**sky.cactus** 12:05
Within reason, but certainly much more lenient than I currently am.

**sky.cactus** 12:07
I would *like* to see almost all of our effort going toward those things, plus data sharding, so that in 5 years (after even more nations crackdown on financial freedom) we have a system that is as cost competitive as possible for all of those future users, while still being as resistant as possible against state actors.

**sky.cactus** 12:09
Solana (or whatever) can continue to build their basically centralized services, and if state actors never target them then we don't need Ethereum and people can just use Solana.  If state actors do target Solana (because it is centralized and easy to target), then Ethereum will be as robust as possible to deal with the influx of all those stranded Solana users.

**cf0009** 15:44
That sounds like a great idea

**cf0009** 16:03
When you tell everyone who is building on the system, to go away, what do you think is gonna happen when you want them back

**sky.cactus** 16:12
If there is somewhere else that they *can* build on, then they should.

**sky.cactus** 16:12
I'm not an Ethereum maximalist.  I believe Ethereum provides an essential tool for censorship resistance, but not everyone needs/wants that right now.

**sky.cactus** 16:13
I personally encourage people to use Ethereum if they can afford it and care about financial freedom, but I also tell them that it is expensive right now and the developers are working on getting the costs down but it will take years.

**sky.cactus** 16:13
For many people, coming back in a couple years may make the most sense, assuming there isn't a global crackdown on financial freedom between now and then.

**pietjepuk** 16:23
Just to get a feeling, are you OK with increasing the gas limit if somehow it can be guaranteed that it doesn't lead to a higher state growth than now (i.e. just more historical data growth)? Or is something like EIP-4444 _first_ a must for that?

**cf0009** 18:18
If that's the case shouldn't you be aiming for the long term health of Ethereum?

**cf0009** 18:21
Another thing. The small cap itself is also a censorship tool, allowing just the rich to use the network

**sky.cactus** 18:22
I need one of history expiry, state expiry, or stateless to be willing to consider increasing the gas limit.  If we can increase the gas limit without increasing state growth yes... like if we put a per block hardcap on state growth that aligns with recent history.

**cf0009** 18:24
this comment is meant for the next line. wrong quote

**trent_vanepps** 18:24
this seems years away tho..

**sky.cactus** 18:24
I wouldn't call that censorship, but I understand the argument.  I think it is more important that we have something great in 5 years than something slightly better today and less than great in 5 years.  This is because I think the need for censorship resistant finance is only going to increase, and we should be skating to where the puck is going, not where it is.

**cf0009** 18:25
why not have both?

**sky.cactus** 18:25
Because engineering isn't free.

**trent_vanepps** 18:25
this is not censorship, one chain will never be able to accommodate the needs of every person in the world. trying to design for that will only result in failure

**cf0009** 18:26
This doesn't describe the current state of things

**pietjepuk** 18:27
Yes, that resembles my feelings as well. This is somewhat in line with VB's post on multi-dimensional EIP-1559, which is why I brought it up. I personally feel that, hypothetically, increasing the gas limit to allow more history growth _now_ is acceptable because EIP-4444 is not technically _that_ hard to implement. But we don't have this multi-dimensional gas pricing, so it's just a what-if.
Although I have hope, I'm a bit more skeptical that we'll ever see The Verge, ASE, and state expiry happen...

**cf0009** 18:27
If everyone moves to a different network, there won't be any engineering

**cf0009** 18:28
Ghostchains tend to be forks of where the money is

**sky.cactus** 18:31
I'm incredibly hesitant to raise the gas fee on the promise of future changes.  We need them actually implemented.

**sky.cactus** 18:31
I think there will always be demand for censorship resistance.

**cf0009** 18:32
I thought you wanted to skate to where the puck is going, not where it is

**sky.cactus** 18:34
My confidence in predicting where the puck is going with regards to what gets implemented on Ethereum and when is very low.  😃

**sky.cactus** 18:35
My confidence that the world will be *more* in need of censorship resistant platforms in 5 years compared to today is very high.

**sky.cactus** 18:35
Also, if the world doesn't need censorship resistance in 5 years then we don't need Ethereum!

**trent_vanepps** 18:36
not sure what you mean by this?

**cf0009** 18:45
I agree with both statements. Everything will take time. And that's why the gas limit should be raised. If Ethereum exists as a viable censorship resistance tool, there's far less gain in blanket censoring

**cf0009** 18:48
The gas limit is too low for our times

**sky.cactus** 18:49
The gas limit is correct.  The fee is too high.

**sky.cactus** 18:49
And we don't set the gas limit to target a specific fee, we set it to target specific operational requirements,

**sky.cactus** 18:50
If you want the gas limit raised, we need to do something that lowers the operational requirements of all Ethereum clients, then the gas limit will increase accordingly.

**sky.cactus** 18:51
It is entirely possible that raising the gas limit wouldn't even change the price.  It depends how much latent demand there is (something we can't really know/measure easily).

**pietjepuk** 18:57
I understand that sentiment. For me it's a bit less absolute, especially because there's historically quite some time between the "let's do this" and "hard fork activation". If there is a working implementation for just about every client and there's rough consensus amongst core devs to get it in some future hard fork, I wouldn't mind raising gas limit well before said hard fork activates.

For my example of EIP-4444, I think I now agree with you that a gas limit raise is unwise. We'd end up with a period of potentially significant state growth that cannot easily be alleviated (by a to-be-included EIP that just limits the state growth). Hpothetically though, if we had working to-be-included implementations of EIP-4444 _and_ state expiry, I wouldn't mind as much to get a little bit ahead of ourselves with the gas limit.
Same goes for getting EIP-4488 in a few months before EIP-4444 (and keeping gas limit as-is). I would have little issue with that provided the conditions I mentioned are satisfied. Again, this is just how I (currently) feel about it; it's not like I make any decisions around here though 😉

**cf0009** 19:01
So you want ethereum to be a ghostchain? Is that the goal here?

**cf0009** 19:02
Here is the biggest pool 6 months ago on the same exact topic, telling you that disk space is getting cheaper and cheaper all the time (nvm inflation) https://discord.com/channels/595666850260713488/745077610685661265/878965428389560361

**sky.cactus** 19:04
Ethereum's disk usage is already too high.  Gas limit needs to go down or stay the same for a while so disks can catch back up.

**cf0009** 19:23
Maybe it is and maybe it's not. But the current situation is far from tragic

**cf0009** 19:26
The tradeoff is not comparable. You now have a network that only the rich can use. Meanwhile, $20-50 (an average tx fee for a single transaction) more spent on storage gets you a far more accessible network for YEARS, helping the network and buying developers time for all the aforementioned solutions. No need to cheapskate on storage. Storage is cheap!

**pietjepuk** 19:48
I personally think there's not much point to a blockchain if only those rich enough to afford powerful/large computers can trustlessly use it. I feel that we've already passed the point of just about everyone being able to run a node or trustlessly interact with Ethereum (mostly due to storage requirements), but at least for me that doesn't mean we should just say "Well, we tried, let's just turn Ethereum into Infuracoin" when gas gets expensive.


### 2022-01-10

**killari.** 16:07
arent there many chains with different strategies on this? Why should eth try to be everything?

**pietjepuk** 16:11
I'm not sure what you mean by Ethereum trying to be everything. Isn't Ethereum focusing on decentralization, off-chain governance, diverse clients, etc, a strategy that sets it apart from others?

**killari.** 16:12
well, it depends who you ask those. I think you get quite many answers what eth should be

**pietjepuk** 18:21
Sure, you can argue about what it should be, but at least on some of those points I mentioned it already _is_ different. I'm also still not sure what you mean by "eth try to be everything". Can you make "everything" more concrete?

**killari.** 18:24
cannot be decentralized currently with very cheap transactions

**pietjepuk** 18:25
I'm not following. You said "eth is trying to be everything", but now you're saying "eth is prioritizing decentralization/trustlessness over cheap transactions, so it isn't trying to be everything".

**killari.** 18:27
ah sorry. I misunderstood, thats one of the everything things

**killari.** 18:27
I am not saying thats what eth is doing, thats what some people want it to be, some other people want it to be something else. Eth cannot be all at aonce

**pietjepuk** 18:29
Ah, yes, on that I agree. I am hopeful though that it's possible to inch ever closer to that ideal with all the improvements on the roadmap, but it'll take years.

**circle.toshi** 18:54
Hey if you're interested in some cultural crypto things. I moved to El Salvador for a couple months to see how bitcoin is working down there. If you're interested here's the first post in a series of posts about things I learned

**circle.toshi** 18:54
https://mirror.xyz/dill.eth/1GLUuipq-e9EW7wRpmUxOuw4k5Yp6SS7SRBZq3ToNGc

**moatazelmasry** 18:58
"loose money" 😬

**circle.toshi** 19:04
Thats an NFT so my shitty grammar is now on permanent record 😢


### 2022-01-11

**sky.cactus** 07:45
<@&595685821026271242>

**sky.cactus** 07:45
Reminder: This server isn't the appropriate place to meme, advertise, or discuss ETH price.

**srisht** 07:46
No

**circle.toshi** 08:26
My bad about the memes. And I was just sharing.. not really selling anything haha

**curiousapple** 20:28
Hi Guys 
Can you please guide me to any article or post 
Which explains **layout of memory** in EVM

**curiousapple** 20:29
How dynamic data types are stored in memory and all 
Also the reason why we dont support memory mappings


### 2022-01-12

**lightclient** 14:05
<@!720912526765850665> this has to do with how your programming language decides to store data: https://docs.soliditylang.org/en/v0.8.11/internals/layout_in_storage.html

**curiousapple** 14:10
Hey <@!543900561460822016> 
Thanks for the reply 
If I unserstand correctly, the given link explains how data is stored in storage 
storing length in slot and starting from h(slot) , and all 
Is it same for memory ?

**curiousapple** 14:10
Is dynamic array stored in same way for memory

**lightclient** 14:11
memory: https://docs.soliditylang.org/en/v0.8.11/internals/layout_in_memory.html

**curiousapple** 14:14
i came across article which says differently for dynamic array for memory 
https://ethdebug.github.io/solidity-data-representation/#user-content-locations-in-detail-memory-in-detail

here i didnt understnad how this is possible
If its seq then cant two conseq dynamic array override each other.

I am in this hunch 
To find why mappings cant be memory ?
I wanted to pass it as functional param in my project, but couldnt do 
so finding reason 🙂
[attachment: unknown.png]

**curiousapple** 14:15
cool will check this out

**curiousapple** 14:20
Reading this I had created my own theory 😁  on why memory mappings maybe are not supported 
I dont know but,  if anyway my understading is true  😐 

I think mappings not being memory is related to the memory expansion being costly ?
if i understand correctly 
mappings are stored in h(key. initial slot), hence value slot can go anywhere in 0 to 2 ** 256 
so if use memory, for any key, we may have to expand the memory to any point, where in between slots are not utilized
which would infact maybe is more gas costly due to quadratic increase of cost for memory 
I came to this conclusion as for even dynamic array as mentioned in above article, in memory they are stored seq and not like storage where we store length in slot and then take h(slot) and start

**cf0009** 23:06
(pic is not about the price of ETH)
[attachment: Screenshot_2022-01-13_at_01.04.05.png]


### 2022-01-13

**Deleted User** 21:55
anyone knows when exactly this (https://devconnect.org/) is supposed to take place? website just says "1 week" + "April" or did I overlook something? Would be nice to be able to plan a bit, even if I'd love to spend all April in Amsterdam 😛

**trent_vanepps** 21:56
i believe April 18-22

**Deleted User** 22:00
thx 👍

**trent_vanepps** 22:00
weird that it's not on the site or in the blog post. i wonder if they expect that might change?

**Deleted User** 22:06
agree it feels weird, that's why I doubted if I had overlooked smthg. Probably they fear changes yes, but if Covid situation gets really bad again, a week or 2 is not going to make a diff imo


### 2022-01-16

**randomishwalk** 13:52
I suspect it’s COVID uncertainty yes 👀

**randomishwalk** 13:57
Anyone confirmed for ETHDenver? Hope to see ppl there

**Deleted User** 14:05
not yet, applied last week for virtual access. next admission batch supposed to be sent out 2morrow and they say on Discord it's "very likely" to get accepted. Do you plan to take part in the hackathons?

**randomishwalk** 14:09
I’m looking for a team now yeah. Interested in doing something more on the data / analytics side. But tbd, am rly just there for the food trucks and good vibes


### 2022-01-17

**altair9732** 13:36
i am just diving into EVM and opcodes and now all the operations that happen makes much more sense, but i am curious on this bytecode for a smart contract deployment. you can see after codecopy, 00 has been pushed into the stack and then right after it has been pop, isn't that some sort of inefficiency, thanks in advance
[attachment: why.PNG]


### 2022-01-20

**sky.cactus** 09:01
<@&595685821026271242> ☝️ (appears to have spammed many channels)

**psst8353** 22:32
Is this channel/discord an appropriate place to ask questions about solidity/solc?


### 2022-01-21

**abcoathup** 05:04
This Discord is for Eth R&D.  

For questions on using Solidity you can try CryptoDevs, see the welcome post: https://discordapp.com/channels/595666850260713488/745072678079168654/745076277265825802

For discussions on the language design, compiler you can post in: https://forum.soliditylang.org/

**samwilsn** 15:35
🎉

**0xraino** 15:36
it's discord :/

**0xraino** 15:36
brb

**0xraino** 15:36
also, micah is right

**0xraino** 15:36
I'm holding the microwave

**peter.davies** 15:43
I'm glad you think I am reasonable, Micah

**Deleted User** 15:47
There are many people chatting young here.

**suburbandad_** 15:47
chatting young?

**jacknelson** 15:47
i think he means young people

**jacknelson** 15:48
or kids

**suburbandad_** 15:48
I thought maybe he meant inexperienced at chat 😉

**jacknelson** 15:48
ah lol

**0xraino** 15:48
hi <@!137094067015122944> 👋 I don't think I've seen you before! What are you working on?

**0xraino** 15:49
likewise <@!102543970525011968>

**sky.cactus** 15:49
https://github.com/Keydonix/uniswap-oracle/blob/master/contracts/source/BlockVerifier.sol#L48-L49

**killari.** 15:49
mostly blog posts :P, This is my recent one: <https://killari.medium.com/recursive-zk-snarks-improving-tornado-cash-security-and-note-management-903d8249e801>

**jacknelson** 15:51
I just lurk and provide some opinions of my own. I personally work at chia but i always like to see whats going on at eth.

**suburbandad_** 15:59
<@!243183686562873344> altruist solution to state expiry.

**samwilsn** 16:05
https://www.youtube.com/watch?v=u8qgehH3kEQ

**peter.davies** 16:06
https://etherscan.io/tx/0xf955834bfa097458a9cf6b719705a443d32e7f43f20b9b0294098c205b4bcc3d

**sky.cactus** 16:09
https://movies.stackexchange.com/questions/113608/is-ncis-self-parodying-in-that-two-people-one-keyboard-scene

**killari.** 16:16
https://etherscan.io/address/0x6a02dcb5ea2e3b507be47ed1dd9422750b6ffddf#code

**killari.** 16:16
why it shows "0x"

**sky.cactus** 16:17
Oh, self destructed I assume.

**killari.** 16:17
ah, etherscan doesn't show it more nincely

**sky.cactus** 16:17
Does it in the constructor I'm guessing.

**killari.** 16:19
have to go, cya

**samwilsn** 16:19
See ya!

**peter.davies** 16:20
<@!689161464829050960> https://pastebin.com/WFiwbj71

**peter.davies** 16:20
Then you append a list of accounts

**samwilsn** 16:21
That is... compact.

**0xraino** 16:23
aaahhhhhh I'm prooooving

**peter.davies** 16:23
If I was code golfing, I would have replaced all the `push1 0` with `balance`, but that would be going to far.

**samwilsn** 16:24
You can't write an ETK contract without golfing the shit out of it.

**axic3354** 16:24
`returndatasize`, as much as i hate that 🙂

**samwilsn** 16:24
Them's the rules

**mariusvanderwijden** 16:30
I would work on your farm

**samwilsn** 16:32
I would visit.

**robocopsgonemad** 16:35
i would vacation there. A farm is like a boat.

**mariusvanderwijden** 16:35
Yeah better rent than own

**robocopsgonemad** 16:36
or have a friend with one!

**mariusvanderwijden** 16:36
Yes!

**mariusvanderwijden** 16:37
I also play factorio a lot

**mariusvanderwijden** 16:38
We should start a server

**mariusvanderwijden** 16:39
Gtg bye

**robocopsgonemad** 16:44
renames DIFFICULTY as RANDOM, breaks <@!301186049323958275> s energy oracle

**robocopsgonemad** 16:59
https://medium.com/manifoldfinance/introducing-openmev-297079911627

**robocopsgonemad** 16:59
this is an old PR release, but was new to me

**axic3354** 17:05
Sorry can't do a 6 hour party-lounge, too weak 😬

**robocopsgonemad** 17:08
i'm out, lunchtime here. have a good weekend y'all

**0xraino** 17:09
Micah said the word "piece" at the same time I clicked the "peace" emoji and now my mind feels violated

**sky.cactus** 17:09
That is because I did violate your mind.  🧠

**0xraino** 17:10
going to get frontal lobotomy asap

**samwilsn** 17:11
https://facepng.art

**sky.cactus** 17:14
https://youtu.be/NIrtZaPrwSk?t=61

**samwilsn** 17:15
https://sequence.app/

**samwilsn** 21:58
<@!301186049323958275> Here's a chart of the USD value of ETH divided by the USD value of the NASDAQ

Didn't really find anything better.
[attachment: Screenshot_from_2022-01-21_16-56-45.png]

**samwilsn** 21:59
Oh, and the raw USD value.
[attachment: Screenshot_from_2022-01-21_16-58-54.png]


### 2022-01-22

**sky.cactus** 00:28
Meh, NASDAQ is about as useful as USD IMO.

**samwilsn** 02:10
What comparison would you like to see? Dumping everything into sqlite is pretty easy.

**sky.cactus** 02:11
Some proxy for "cost of energy".

**samwilsn** 02:11
Price of oil?

**sky.cactus** 02:11
Instantaneous price of energy would be better, but oil is superior IMO to USD or NASDAQ.

**sky.cactus** 02:12
Hmm, maybe something that can be banked is actually what is desired.  🤔

**sky.cactus** 02:12
If so then oil is ideal.

**samwilsn** 02:20
On  log scale this time
[attachment: Screenshot_from_2022-01-21_21-20-12.png]

**samwilsn** 02:21
Using `Crude Oil Mar 22 (CL=F)`, whatever that is.

I don't commodity at all 😅

**sky.cactus** 07:25
Is that both priced in USD?

**sky.cactus** 07:25
Is it possible/easy to get a chart that is one line which is ETH in Crude Oil or something?

**Deleted User** 09:47
😀😀Hi, I saw your comment in the crypto community, I'm looking for some more friends with a common hobby to be able to exchange and learn from each other, I don't know much about crypto trends, do you have any good views on this?

**samwilsn** 16:52
Yes.

Will do!

**samwilsn** 16:53
If you're looking for more stuff about crypto finance specifically, this probably isn't the right server. This conversation is _wildly_ off topic lol

If you're looking to connect with people about Ethereum development and research, this is definitely the right place! Say hi in the <#595701895700676644> channel and talk a little about yourself and what you're hoping to find.

**samwilsn** 16:57
`Price of ETH` divided by `Price of Oil`, back on a linear scale.
[attachment: Screenshot_from_2022-01-22_11-56-24.png]

**moatazelmasry** 16:57
That is the price of oil for march 2022 delivery, so the data point for 2018 isn't a true representation of the price of oil at that time as it would be factoring in the cost of storing that oil all the way up to march 2022

**moatazelmasry** 16:58
I would recommend using CL1 ticker which is a forward roll of the prompt oil contract: https://www.bloomberg.com/quote/CL1:COM

**moatazelmasry** 16:59
So at any given point in time, CL1 will be the price of crude with earliest delivery in the futures market (spot market trades different contracts and delivery is earlier)

**samwilsn** 17:00
Hm, I need to get that data in a tractable format. Yahoo finance has a nice CSV export option...

**moatazelmasry** 17:06
is the above price data from yahoo finance? Yahoo calls it March 22 but the historic data would be for the corresponding prompt contract. So you can ignore what I said above if you are pulling the CL data from Yahoo.

**samwilsn** 17:20
Yes, that's where I'm grabbing it from

**samwilsn** 17:21
Specifically: https://ca.finance.yahoo.com/quote/CL%3DF/history?p=CL%3DF&.tsrc=fin-srch

**moatazelmasry** 17:22
you are looking at the right price then 👍

**samwilsn** 17:25
Looking at the charts, seems like ETH is falling compared to the "price of energy" (or our proxy for it). What does that mean exactly? 😛

**moatazelmasry** 17:35
With recent geo-political incidents in the Middle East and Russia, hard to tell if the price of oil is going up because of supply / demand or speculation.

**moatazelmasry** 17:39
Maybe use a commodity index instead? It includes commodities like precious metals and agriculture: https://finance.yahoo.com/quote/%5EBCOM/


### 2022-01-24

**robocopsgonemad** 22:53
idk who managed the When Merge? nft collection, but it'd be awesome to see it on the LOOKSRARE marketplace:  https://docs.looksrare.org/guides/collection-management/adding-collection-information


### 2022-01-25

**0xraino** 14:37
<@!689161464829050960> <@!301186049323958275> https://xkcd.com/2327/


### 2022-02-02

**umairmalik8112** 17:38
Hello Everyone!
My name is Umair Malik and i am new to the development of blockchain i want to ask you guys about the guide line so that i didn't waste my time and follow the right path 
Thanks! 🙂


### 2022-02-04

**mariusvanderwijden** 15:02
[attachment: 20220204_132702.jpg]
[attachment: 20220204_135023.jpg]
[attachment: 20220204_145840.jpg]

**mariusvanderwijden** 15:02
cc <@543900561460822016>

**lightclient** 15:03
fuck dude

**mariusvanderwijden** 15:05
I've been rebuilding it myself today

**mariusvanderwijden** 15:05
Had to remove it a couple of days ago, since a leak occured in the upstairs bathroom

**mariusvanderwijden** 15:05
Can't get any workers atm, so I had to do it myself

**mariusvanderwijden** 15:06
Not super pretty though^^

**lightclient** 15:07
damn that's crazy

**lightclient** 15:07
good luck!!

**timbeiko** 15:31
I think this was one of my fav ACDs in a while 😄

**lightclient** 15:34
<@!552133098075193354> excellent job keep us focused and moving through the agenda

**samwilsn** 15:45
WETH10?

**samwilsn** 15:46
Oh hey, we're both dealing with the same thing!

**mariusvanderwijden** 15:46
Damn :/

**samwilsn** 15:49
[attachment: photo_2022-02-04_10-49-13.jpg]

**parithosh** 15:55
danny giving off some asian dad vibes

**sky.cactus** 15:59
What does KCG stand for?

**lightclient** 15:59
KZG

**0xraino** 15:59
I think it's just his german

**lightclient** 15:59
https://alinush.github.io/2020/05/06/kzg-polynomial-commitments.html

**samwilsn** 16:01
It's six fours, obviously.

**lightclient** 16:01
the law of 4

**mariusvanderwijden** 16:17
😦

**0xraino** 16:17
I love your accent

**0xraino** 16:18
esp the way you say sync

**sky.cactus** 16:27
It is me.  My internet is being annoying.

**samwilsn** 16:32
Y'all need to stop talking over Marius 😠

**bhargavasomu** 16:34
I got to hop out, catch you guys later!

**mariusvanderwijden** 16:43
https://github.com/gballet/go-libpcsclite

**mariusvanderwijden** 16:46
https://github.com/ethereum/go-ethereum/blob/6ce4670bc03602bb6638c490f892e848647c15c0/accounts/keystore/wallet.go#L97

**axic3354** 17:18
What up with the party chat people? Today's only went for an hour or so?!

**samwilsn** 18:18
Too many holes in ceilings I think

**0xraino** 19:27
Typically the reaction requires ansgar <> micah resonance to remain supercritical


### 2022-02-08

**randomishwalk** 14:57
T-3 days till ETHdenver 🤩

Anyone tryna meet up and partake in food trucks?


### 2022-02-13

**jc6763** 09:37
If anyone had time and interest to engage with some skeptics, here’s a good chance: https://twitter.com/markrussinovich/status/1492585719398686720?s=21


### 2022-02-18

**3xmd1559sporebraytondingo** 13:48
How often would zero-gas tx occur pre-1559? [context: https://eips.ethereum.org/EIPS/eip-4803]
[attachment: IMG_6836.png]

**3xmd1559sporebraytondingo** 13:48
Would Flashbots bundles generally pay out-of-band, for instance?

**timbeiko** 14:02
<@!339771292884664320> yes, and miner payouts would pay 0 gas too

**timbeiko** 14:03
I'm not sure if a 0 gas txn would actually get propagated on the p2p network, but if you could send it to a miner and one way or another get them to include it, it would be valid.

**djrtwo** 15:32
https://gist.github.com/axic/b5f2f27f4eb342fd0eb5539aa92fce15
for the interested

**djrtwo** 15:33
I think going with contract massively reduces complexity, regardless of how the CL ETH is transported back into EL

**sky.cactus** 15:34
Fight in #party-lounge

**djrtwo** 15:34
my pref is irregular state change at shanghai that deploys the bytecode and drops in  `2^42069` into the contract
my second pref is irregular state change at shanghai that deploys the bytecode and adds an exceptional rule for sending regardless of blaance of that contract

**timbeiko** 15:34
I can't really join the breakout room today, but I would go towards your second pref.

**axic3354** 15:41
Re withdrawals. I would like to also rectify the total supply problem. Potentially at the beginning of a block both the withdrawal and deposit contracts balances could be synchronised according to the beacon state.

**m.kalinin** 15:42
very interesting discussion, i hope we will get back to it sometime soon. but gotta drop off 👋

**timbeiko** 15:42
Does that imply that withdrawals need to be done at the start of the block?

**axic3354** 15:42
No

**timbeiko** 15:42
Ah, so during a block’s execution, you end up with different balances, but it resets each block?

**axic3354** 15:43
yes

**axic3354** 15:47
i dont think it is cosmetic, but rather removing the need for precompiles and or special transfer rules

**axic3354** 15:48
initially i was like "lets replace the deposit contract code" to have withdrawals, but i think setting at the block is nicer / less riskier

**timbeiko** 15:48
Is there a way to do this with "perfect" accounting, e.g. at a transaction level rather than block? I feel we should at least consider the option before we dismiss it as being too complex.

**axic3354** 15:49
basically balances over execution+consensus are 100% correct at the beginning of the block, so if anyone needs that figure they need to check it at the beginning

**axic3354** 15:50
not sure the complexity to do it at tx level is worth it

**sky.cactus** 15:50
I think it will be correct for the entire block.

**axic3354** 15:51
i think so too, but havent verified my assumption

**peter.davies** 15:51
People can use `SELFDESTRUCT` to send eth to the withdrawal contract.

**timbeiko** 15:52
AH! I just realized I had misunderstood your proposal, Alex. You are saying that, at the start of the block you deduct from the deposit contract the sum of all the withdrawal receipts which will be processed in this block?

**sky.cactus** 15:53
You just set the deposit contract to 0.

**sky.cactus** 15:53
And you set the withdraw contract to the "balance of consensus layer ETH".

**axic3354** 15:53
☝️

**timbeiko** 15:53
Ahhh! That means that you are then bringing in the validator rewards in the EL, correct?

**timbeiko** 15:54
(accounting-wise)

**axic3354** 15:54
could also set deposit to `balance - pending_withdraw`, and withdrawal to `pending_withdraw`

**timbeiko** 15:54
I prefer this, but both options are much simpler/cleaner than what I had in mind 😄

**axic3354** 15:54
if we want to make it more complicated :)

**timbeiko** 15:56
This might also make it easier to test for edge cases, right, because we'd expect the withdrawal contract to end the block at >0, but close, rather than `balance-pending_withdraw`

**parithosh** 16:36
https://www.smithsonianmag.com/history/how-the-potato-changed-the-world-108470605/

**3xmd1559sporebraytondingo** 16:40
I'm under the impression that potatos caused Maori warfare to be far more damaging, since expeditions could last longer. It didn't help that firearms were introduced at the same time.

**djrtwo** 16:40
this conversation has evolved in an interesting direction

**parithosh** 16:53
https://www.youtube.com/watch?v=sKjHvpiHk3s

**mariusvanderwijden** 17:15
Gtg, cya

**parithosh** 17:17
https://www.effectivealtruism.org/

**parithosh** 17:22
https://en.wikipedia.org/wiki/The_Man_Who_Knew_Infinity

**sky.cactus** 17:30
Let us know when you are back and fixed <@!199561711278227457>.

**axic3354** 18:04
omg, the call is still on?

**axic3354** 18:05
did a walk on the coast, survived a blizzard, and I get back to seeing the call being on?!

**sky.cactus** 18:11
<@!243183686562873344> You should fix the formatting on that EIP:
[attachment: unknown.png]

**sky.cactus** 18:11
https://eips.ethereum.org/EIPS/eip-4747#abstract

**axic3354** 18:12
I think just the hiding block is not working with quotes

**parithosh** 18:25
Thanks for the great chat!

**sky.cactus** 18:53
`30000000*1.0009765625^x=2^31-1`

**axic3354** 19:15
https://github.com/ethereumjs/rustbn.js

**kevaundray** 19:17
```rust
use std::os::raw::c_char;
#[cfg(native)]
extern "C" {
    fn call_func(name: *const c_char, inputs: *const [u8; 32], outputs: *mut [u8; 32]);
}
```


### 2022-02-21

**cryptobacon** 15:15
Is anyone else getting spam communication (DM's) from this server?


### 2022-02-24

**.skretch** 14:57
With the proposer builder seperation in dank-sharding what prevents a builder from creating optimal blocks from the tx pool then just replace the transactions they want to sensor with their own tx with a higher tip resulting in them always having blocks with higher tip then the builders that only use transactions from the tx pool?

**sky.cactus** 20:24
Nothing.

**sky.cactus** 20:25
Builders aren't forced to include any specific transactions.  Unless you are talking about the forced inclusion list, in which case the proposer would have to fill the block to avoid including from that which will cost them money.

**.skretch** 21:02
Isn't censorship a little too easy then? a  company or country could censor addresses indefinitely just by paying a little more then their specific transactions


### 2022-02-25

**sky.cactus** 03:58
If a user offers to pay x for their transaction, the censor will have to pay some multiple of x forever to censor.

**sky.cactus** 03:58
If the user offers a higher fee, the censor will have to pay a multiple of that new offer every block forever.


### 2022-02-27

**mr.producer9522** 16:16
<@!688748669268132001> am not a bot brother

**mr.producer9522** 16:17
hello there am new in coding and i want to become a blockchain developer if you have any advices i appreciate it man thanks


### 2022-02-28

**dapplion** 04:10
Hey <@!801128369265311776> ! That's great welcome to the rabbit hole. <@!364458974906548225> is running an apprentice program to become a core developer. Do you want to dive into the app layer or protocol layer?

**sky.cactus** 04:17
Nethermind also has an internship program.

**ja_0001** 04:18
Thanks for sharing. Who is the contact ?

**sky.cactus** 04:20
https://discord.gg/DR2T5CCR

**ja_0001** 04:20
Ty !

**3xmd1559sporebraytondingo** 12:22
Was the 'transaction malleability fix' (only take upper-half s-values) in Homestead entirely preventative, or was it reactionary? [https://eips.ethereum.org/EIPS/eip-2]

**mr.producer9522** 13:42
i can't tell, can you define them both ?? DM If you can


### 2022-03-01

**sky.cactus** 02:12
Pretty sure it was a simplification/preventative?


### 2022-03-04

**3xmd1559sporebraytondingo** 15:36
Does each additional EIP exponentially increase testing required? Is this due to interaction effects, or just a convenient phrase that doesn't contain as much truth as one may hope.

**mariusvanderwijden** 15:44
https://github.com/MariusVanDerWijden/tx-fuzz/blob/master/main.go

**3xmd1559sporebraytondingo** 15:46
Feels just like professors including easter eggs and free marks in (encouraged/required) readings.

**djrtwo** 15:47
funds not SAFU

**djrtwo** 15:48
marius recovery fork

**killari.** 15:48
https://goerli.etherscan.io/tx/0x22e0b6356b1c6a16cb9ed2e21f83758b954e9821d5d1a1c394726e398840ef3b

**killari.** 15:54
https://twitter.com/vdWijden/status/1499773017299333121

**suburbandad_** 15:58
oh damn .  just noticed the to address

**suburbandad_** 15:58
0x000000009087a732b2299648212952b4fb92af71

**protolambda** 15:59
it's weird yes, 32 hex chars, 16 bytes

**sky.cactus** 16:00
Bots very often do that to save gas.

**sky.cactus** 16:00
(zeros in calldata are cheaper)

**suburbandad_** 16:00
I figured an address with that many leading zeros would have had some activity on mainnet

**mariusvanderwijden** 16:01
I saved my POAPs

**samwilsn** 16:04
https://github.com/ethereum/execution-specs/issues/374 <- list of tests we need to upstream (we don't run _all_ tests yet.)

**samwilsn** 16:08
https://goerli.vanity.farm

**sky.cactus** 16:09
Your mic is still coming/going <@!415548822983278593>.  Audible, but requires some effort.

**samwilsn** 16:18
Aha, I found it: `0xdead...c0de` (https://opensea.io/assets/0xe3125964f8869f8ce5b0e56c2205a5f96bc7b124/1271264798157860491318541928806133826890501505246)

**trent_vanepps** 16:27
why is ansgar so quiet

**timbeiko** 16:27
I need to hop, see you guys!

**lightclient** 16:33
c ya

**parithosh** 16:53
heading out! cya 😄

**mariusvanderwijden** 17:03
same cya

**sky.cactus** 17:08
Mining rubbery toast, yes.

**samwilsn** 17:16
Can we make "Alice wants their microwave to mine toast" an idiom for "Alice does not represent a significant portion of users"? 🤣

**peter.davies** 17:22
I need to head off. See you later.

**sky.cactus** 17:50
<@!420951281910284289> Did you know you are joined and muted/deafened this whole time?

**trent_vanepps** 17:55
lol oops

**trent_vanepps** 17:55
forgot to drop fully

**sky.cactus** 18:18
BRB, can hear but not speak.

**sky.cactus** 21:04
Does Keypass have a browser plugin?

**samwilsn** 21:05
Not by the original developers, no.

**samwilsn** 21:05
There are several

**samwilsn** 21:05
I just use the autotype feature

**sky.cactus** 21:05
What is this?

**samwilsn** 21:06
Press a global keyboard shortcut, it reads the name of the current window, and types a sequence of commands, like: `{USERNAME}{TAB}{PASSWORD}`

**sky.cactus** 21:07
I feel like that would result in frequently mistyping your password into the wrong field.

**samwilsn** 21:07
Each entry has its own pattern. It happens occasionally if the form changes without me noticing.

**samwilsn** 21:08
If I were to guess for you, your biggest objection might be that it's C#

**sky.cactus** 21:09
I used to write C# for a living, it used to be my favorite language (no longer is).

**samwilsn** 21:10
Did you run it on osx or linux? 😛

**sky.cactus** 21:10
No.

**sky.cactus** 21:10
Windows 4 Life.

**samwilsn** 21:10
Yeeeahhh

**samwilsn** 21:10
haha

**sky.cactus** 21:10
:gangster:

**samwilsn** 21:10
How about android or iOS?

**samwilsn** 21:10
Cause it ain't great

**sky.cactus** 21:10
C# on Android you mean?

**sky.cactus** 21:10
It is baller.

**sky.cactus** 21:11
Anyone who tells you different is lying.  😬

**samwilsn** 21:11
I've tried Xamarin back in the day

**sky.cactus** 21:12
And it was amazing, right?

**sky.cactus** 21:13
Sun is coming up, I think I'm out all.


### 2022-03-18

**0xraino** 15:39
gonna go find a kickoff question

**0xraino** 15:39
a juicy one to generate a lot of debate

**sky.cactus** 15:39
Can you hear us RAI?

**0xraino** 15:39
yeah

**parithosh** 15:46
ai generated images ftw

**parithosh** 15:46
how's that different from long distance then?

**0xraino** 15:50
pre-PBS-scent

**m.kalinin** 16:01
sry, gotta go 👋

**galaxybloom.** 16:25
https://etherscan.io/blocks/label/flashbots sorry don't have mic but this shows 8 of last 10 blocks are flashbots

**galaxybloom.** 16:26
(small sample size lol)

**galaxybloom.** 16:28
https://t.co/btXKOQHbSD

**sky.cactus** 16:28
<https://www.eip4844.com/>

**trent_vanepps** 16:28
this is the thread

https://twitter.com/peter_szilagyi/status/1504833407234228229

**djrtwo** 16:41
gotta run!

**trent_vanepps** 16:42
byeeeee

**0xraino** 16:43
luv u

**trent_vanepps** 16:43
the bye was to danny

**trent_vanepps** 16:43
lol

**0xraino** 16:43
Oh

**0xraino** 16:43
Awk

**0xraino** 16:48
micoshi nakazoltu

**mariusvanderwijden** 16:48
Depends on how much of the initial distribution we get

**trent_vanepps** 16:49
micosh-AI

**sky.cactus** 16:57
There is pushback against 10x programmers?

**sky.cactus** 17:03
Your mic is cutting in and out <@!213672586264051717>

**0xraino** 17:03
ugh

**sky.cactus** 17:03
Sounds like voice activation is missing/hitting.

**0xraino** 17:03
I think my roommate talking is messing with it

**0xraino** 17:03
in the other room

**trent_vanepps** 17:04
rude

**0xraino** 17:04
ikr?

**mariusvanderwijden** 17:04
full regenesis into zkevm

**lightclient** 17:05
gm

**parithosh** 17:06
regenesis 2025

**mariusvanderwijden** 17:07
cya 👋

**0xraino** 17:10
nvm

**0xraino** 17:10
ignore me

**parithosh** 17:13
cya

**trent_vanepps** 17:14
dropping as welll byeeee


### 2022-03-29

**0xkitsune** 05:00
<@!755691709630775298> can you message me here instead of dm. that or ping me in the crypto devs server.

**tushardesale8424** 05:01
Hello sir

**tushardesale8424** 05:01
Actually I am facing some issues in NFTs can you please help me regarding this

**sky.cactus** 05:10
This isn't the right server to see assistance with end user or dapp developer issues.  For dapp developers, crypto-devs is a good place to start.  For end users, you should contact the authors of the dapp you are trying to use.


### 2022-03-30

**tushardesale8424** 08:05
Can you please provide me dapp devlopers server link <@301186049323958275>

**pietjepuk** 08:06
https://discord.com/channels/595666850260713488/745072678079168654/745076277265825802

**tushardesale8424** 08:08
Thanks <@397389662085185547> 🙏


### 2022-04-01

**lightclient** 15:46
g2g

**lightclient** 15:46
good luck on this crusade

**sky.cactus** 15:51
Did <@!427491045308235776> die?

**axic3354** 15:52
busy building

**sky.cactus** 15:52
Who does that these days?

**axic3354** 15:52
<@427491045308235776>

**kevaundray** 15:54
Ah Im in Mexico so I forgot the time

**sky.cactus** 15:54
You decided to move... last week?

**axic3354** 15:54
ah okay definitely not building just chilling then

**kevaundray** 15:55
I’m building something top secret in Mexico 😅

~~A new eth blockchain~~

**samwilsn** 16:09
I left as a joke, but I do also have to go, so take care!

**kevaundray** 16:23
Discord is not working anymore for me


### 2022-04-06

**the_vampiire** 21:23
<@!129305432891195393> 👋


### 2022-04-11

**Deleted User** 20:02
Hello

**max_rl2800** 20:21
Hi guys new to blockchain ,just wanted to u derstand what are different categories of blockhaij developers  for e.g web3 dev,solidity dev,blochain dev etc?


### 2022-04-12

**Deleted User** 09:43
Sup guys


### 2022-04-15

**sky.cactus** 15:20
Mic broken.  😢

**sky.cactus** 15:20
I have a new one ordered.

**samwilsn** 15:21
💔

**sky.cactus** 15:22
I have a backup mic, but it is really terrible and it makes my audio output terrible too, so I refuse to use it on principle.  I don't want to give it the satisfaction of being used.

**samwilsn** 15:23
You can't configure discord to use your current output device, and the backup input device?

Or is it a headset, so it'd be pointless?

**sky.cactus** 15:24
They were spraying the floors with something that likely will kill you if you inhale it.

**sky.cactus** 15:25
They do that here... spraying chlorine mist to "clean" public areas.

**samwilsn** 15:25
Isn't that a chemical weapon?

**ja_0001** 15:25
Where are you ?

**sky.cactus** 15:25
It is a bluetooth headset where I can get good audio out, or I can get crappy audio out + audio in.

**samwilsn** 15:31
I said enjinx instead of enginx for way too long 😦

**peter.davies** 15:32
Same

**samwilsn** 15:33
This was a good question.

**peter.davies** 15:34
IIRC, there is a 50/50 split for having a internal monologue or not. Both sides are really surprised the other exists.

**samwilsn** 15:35
Just like sitting/standing!

**samwilsn** 15:35
🤣

**samwilsn** 15:36
[attachment: unknown.png]

**robocopsgonemad** 15:36
https://en.wikipedia.org/wiki/Rubber_duck_debugging

**0xraino** 15:37
but do you need to speak or do you do it as a way to preemptively debug as a habit?

**robocopsgonemad** 15:37
need to speak

**samwilsn** 15:37
This one is neat. When you imagine an apple, how detailed is it?

**0xraino** 15:37
"I'm really annoyed with philosophy" - Ansgar

**robocopsgonemad** 15:37
it's like teaching something to someone helps you learn it

**0xraino** 15:37
1

**samwilsn** 15:38
Same

**sky.cactus** 15:40
https://mynoise.net/

**samwilsn** 15:50
Have fun with the philosophy!

**robocopsgonemad** 16:01
can't fit EVM traces and the nature of consciousness in my tiny mind at once. gonna go be a meathead and hit the weights till i figure this out.

**robocopsgonemad** 16:02
y'all are now my workout mix

**robocopsgonemad** 16:05
ok, i do find the idea that the space/time model is evolutionary compelling

**0xraino** 16:19
https://www.youtube.com/watch?v=k1BneeJTDcU

**sky.cactus** 17:42
BRB: battery dying.

**sky.cactus** 17:43
Back.

**kevaundray** 19:36
4c0eae3a425d922b7c4dfc530127c05179cd538232a7ede1c12c1faa74c3355e

**kevaundray** 19:36
^ sha256 hash of the thing

**sky.cactus** 19:37
Kev owes Micah the preimage of ☝️


### 2022-04-21

**0xraino** 21:14
^ what was this a commitment of?


### 2022-04-22

**sky.cactus** 04:54
<@427491045308235776> won't tell.  He just promised me something good and "committed" to it by giving me the hash of whatever "something good" is.

**sky.cactus** 04:54
I guess you can think of it as a wrapped box.  Kev promises what is inside the box is good, but I cannot open the box yet.

**sky.cactus** 04:55
Maybe the box is empty, or maybe Key will never give me the ability to unwrap it.

**sky.cactus** 04:55
Or maybe it contains a billion dollars.  🤷

**0xraino** 04:56
big if true

**sky.cactus** 04:56
This is the conundrum of presents, one does not actually know if they are interesting/good or not until after they are opened.  You can only speculate.


### 2022-04-23

**randomishwalk** 15:48
<@552133098075193354> and <@642887713246150666> - an event organizer for the upcoming MIT Bitcoin Expo reached out to me and asked if there was anyone from EF or deep in protocol research to give a talk on ethereum R&D updates. Thoughts on who I should connect them with?

**randomishwalk** 15:48
For reference on the event: https://www.mitbitcoinexpo.org

**randomishwalk** 15:49
Yes it is indeed a bitcoin event 😮‍💨


### 2022-04-26

**poojaranjan** 10:12
Thanks for sharing. We have many researchers on this channel.


### 2022-04-27

**randomishwalk** 11:07
Thanks Pooja! Please lmk if anyone is interested in attending / speaking


### 2022-04-28

**tushardesale8424** 06:34
Hey is there any hacker I need some help


### 2022-04-29

**sky.cactus** 15:46
<@415548822983278593> Your mic is going in and out again.

**galaxybloom.** 15:51
It seems like arguably the call should have been made before allowing users to stake (and be locked in) with the validators who are subject to unknown rules/punishments. 😅

**samwilsn** 15:51
Would these standards of conduct be suitable as an EIP?

**samwilsn** 15:52
I gotta dip though, see ya!

**timbeiko** 15:57
agreed, probably something we can only fully formalize with withdrawals live

**galaxybloom.** 16:00
e.g., If Coinbase “has to” do something to comply with the US govt sanctions that causes slashing, all the users who staked with Coinbase are going to feel baited and switched for having staked their ETH years before. The recent snafu with Bitriver sanctions and Compass Mining is a good example of “yikes US govt”…

Formalizing the norms as suggested would be a good start.

**trent_vanepps** 16:01
ok i see we are having a time here

**trent_vanepps** 16:01
what are these rules

**galaxybloom.** 16:01
That’s already the reality.

**galaxybloom.** 16:01
It’s already awkward people just don’t realize it.

**sky.cactus** 16:01
The Rule: That if you 51% attack the network as a validator we will hard fork and take your money.

**trent_vanepps** 16:02
oh lol

**trent_vanepps** 16:02
nothing about current events and only unlikely future scenarios

**galaxybloom.** 16:04
This is all going to be enforced by human devs on a “if we see it” basis?

**galaxybloom.** 16:05
So no slashing happens as a matter of code?

**sky.cactus** 16:05
Not for 51% censorship attacks.

**galaxybloom.** 16:06
Where are “code slashing” rules human-readable?

**galaxybloom.** 16:08
Do we have a breakdown of the % of staked ETH staked with the major exchanges, such as Coinbase?

**galaxybloom.** 16:08
How sophisticated are the Coinbase and other exchange devs?

**peter.davies** 16:08
https://beaconcha.in/charts/deposits_distribution

**sky.cactus** 16:09
It varies heavily.

**sky.cactus** 16:15
If I wasn't boycotting Gitcoin, I would setup such a grant.

**galaxybloom.** 16:33
😂

**trent_vanepps** 16:42
wait why do u boycott?

**samwilsn** 16:43
Iran?

**0xraino** 16:43
they kicked his dog

**sky.cactus** 16:43
I think because of their KYC requirements, but I don't remember exactly.

**trent_vanepps** 16:43
ah yeah, it's kinda bs

**0xraino** 16:43
<@301186049323958275> boycotts too many things to remember why for each one

**sky.cactus** 16:43
This is 100% true.

**sky.cactus** 16:44
I only know for certain that past Micah found something the company did offensive enough to update a record in memory for "boycott X".

**axic3354** 16:44
don't you boycott the term "100%" too?

**axic3354** 16:44
or are you this sure

**samwilsn** 16:44
Random aside, there was a chromium issue from like 2017 that came up in the AllWalletDevs discord, and guess who filed it?

**sky.cactus** 16:45
I am quite certain that I don't remember the why for each one, because I only need one example to prove it (like GitCoin).

**axic3354** 16:45
what's up with gitcoin?

**sky.cactus** 16:45
Link?  I don't know how I'm not in that Discord already.

**samwilsn** 16:45
Because I didn't know you were a wallet dev 😛

**axic3354** 16:46
_is a wallet dev_

**sky.cactus** 16:46
Same.  I have actually written a browser wallet.

**sky.cactus** 16:46
It has all of the features I want.

**sky.cactus** 16:46
Except usability.

**samwilsn** 16:46
And not being in a browser?

**axic3354** 16:46
me did ethereumjs-wallet, which is not actually a wallet 😅

**sky.cactus** 16:47
Mine is a browser wallet, it runs in a browser.

**sky.cactus** 16:47
And fixes all of MetaMask's problems.

**axic3354** 16:47
in `links`?

**sky.cactus** 16:49
https://github.com/Zoltu/ethereum-browser-sdk

**samwilsn** 16:50
If it's in a browser, I think it's a bad wallet. Sorry not sorry 😉

**galaxybloom.** 17:01
Brave browser wallet?

**samwilsn** 17:02
Even worse than an extension.

**galaxybloom.** 17:02
Doesn’t work with ens either.

**axic3354** 17:06
was fun chatting, need to head off 👋

**galaxybloom.** 17:07
BettaMask

**galaxybloom.** 17:17
🥹

**sky.cactus** 17:39
Gotta get going.   👋

**peter.davies** 17:50
https://cffi.readthedocs.io/en/latest/

**kevaundray** 17:51
<https://realpython.com/pypy-faster-python/>

**peter.davies** 17:53
https://docs.python.org/3/c-api/index.html

**galaxybloom.** 19:13
This comment from the YouTube ACD re: Goerli shadow fork 😆
[attachment: IMG_0116.png]


### 2022-05-13

**galaxybloom.** 15:38
I can hear Sam.

**3xmd1559sporebraytondingo** 15:41
<@301186049323958275> could "mildly rich tx" work for expiring tx, where the only code execution allowed is checking a couple of validity conditions (and otherwise the tx stops there / reverts, with a gas charge)?

**3xmd1559sporebraytondingo** 15:41
So for complex tx, the gas charge is likely to be low

**3xmd1559sporebraytondingo** 15:41
if invalid

**sky.cactus** 15:41
I would be fine with expired transactions being valid and just being *really* cheap.

**sky.cactus** 15:41
Like less than 21,000 gas.

**3xmd1559sporebraytondingo** 15:42
Would the minimum be ~7500 due to signature verification?

**3xmd1559sporebraytondingo** 15:42
Or could we get trickier?

**sky.cactus** 15:42
Signature verification, account load, balance decrease, nonce increase.

**3xmd1559sporebraytondingo** 15:43
Imposing some non-zero charge (and ensuring that the same tx cannot be spent again of course) would prevent a fair bit of spam

**sky.cactus** 15:43
Less than an ETH transfer, but probably not 7500.

**3xmd1559sporebraytondingo** 15:46
For context: https://eips.ethereum.org/EIPS/eip-2803

**3xmd1559sporebraytondingo** 15:47
Would be fun to use a term like "(upper) middle class" for "mildly rich"

**lightclient** 15:55
i can’t wait until acd is on april 1

**trent_vanepps** 15:55
gonna need you to run the numbers on this one

**lightclient** 15:56
wait i’m stupid that happened this year lol

**lightclient** 15:56
we should’ve had a joke sponsor

**trent_vanepps** 15:57
tor this tor that i am here for the Bit Coin

**trent_vanepps** 15:57
who put these jokers on the show

**parithosh** 16:00
"The merge" sponsored by a GPU reseller

**trent_vanepps** 16:01
wait haha

**trent_vanepps** 16:01
you played urself boss

**lightclient** 16:02
gg

**trent_vanepps** 16:06
https://www.youtube.com/watch?v=8nJ71mbpjJo

**galaxybloom.** 16:06
https://youtu.be/N7UnqIulVyQ

**trent_vanepps** 16:06
here u go <@339771292884664320>

**galaxybloom.** 16:06
😂

**3xmd1559sporebraytondingo** 16:06
oh no

**3xmd1559sporebraytondingo** 16:07
this is dangerous to be exposed to: https://www.youtube.com/watch?v=EFDMum1vs7Q

**3xmd1559sporebraytondingo** 16:07
memetic power is too intense

**3xmd1559sporebraytondingo** 16:07
however both ACD+wingedvictory and this have the montage

**3xmd1559sporebraytondingo** 16:08
the video footage is a crucial component

**samwilsn** 16:09
I'm also taking suggestions for the AllWalletDevs live stream music

**3xmd1559sporebraytondingo** 16:09
I've been looking for a potential EthMagicians tune

**3xmd1559sporebraytondingo** 16:10
however gcolvin can play guitar

**3xmd1559sporebraytondingo** 16:10
so having him compose would be wonderful

**mariusvanderwijden** 16:10
https://github.com/ethereum/go-ethereum/pull/24876

**mariusvanderwijden** 16:12
> ​I think y’all have to stop w the shadow forks. It’s brought a darkness to the blockchain and is hurting sentiment
> ​I suggest we shut down all shadow chains and their demonic nodes.

**samwilsn** 16:12
So... new client called demon?

**3xmd1559sporebraytondingo** 16:13
Personally I'd love for there to be a special fork for all the retroactive changes (applied since genesis since they haven't made a difference yet)

**3xmd1559sporebraytondingo** 16:13
unfork or so

**pipermerriam** 16:13
spork

**3xmd1559sporebraytondingo** 16:13
https://eips.ethereum.org/EIPS/eip-1985

**pipermerriam** 16:13
sorta-a-fork

**trent_vanepps** 16:14
BTC client also ships with checkpoints

**3xmd1559sporebraytondingo** 16:15
I suppose it could make a difference if they were applied at a non-genesis date and there was a really deep reorg + exploit

**3xmd1559sporebraytondingo** 16:15
though if it's impossible to reach the values... not sure

**peter.davies** 16:22
https://github.com/adiasg/eth2-ws-provider

**trent_vanepps** 16:22
<@543900561460822016> https://medium.datadriveninvestor.com/itcoin-unhackable-it-happened-twice-not-blowing-smoke-9e16bcddd5ab

**samwilsn** 16:23
The sun never sets on AllCoreDevs

**trent_vanepps** 16:24
a thousand years of core devs calls morty

**trent_vanepps** 16:24
<@689161464829050960> your mic is always louder than everyone else lol

**samwilsn** 16:24
I'm more important.

**samwilsn** 16:24
(my mic volume resets to max every time I'm unplug/replug my headset 😦 )

**galaxybloom.** 16:26
https://www.psypost.org/2022/05/people-with-dark-personality-traits-tend-to-be-more-enthusiastic-about-bitcoin-study-finds-63131

**galaxybloom.** 16:26
😂

**samwilsn** 16:28
Won't the economic cost of an attack on the PoW chain significantly drop?

**trent_vanepps** 16:31
completely agree with tim

**3xmd1559sporebraytondingo** 16:32
I'm not sure how zcash's R&D funds have been used

**3xmd1559sporebraytondingo** 16:32
cryptography is expensive though

**3xmd1559sporebraytondingo** 16:33
it's likely all transparent of course

**3xmd1559sporebraytondingo** 16:34
is it plausible ethereum / L2 R&D has semi-captured the zcash R&D?

**trent_vanepps** 16:35
no there's still a lot of people doing great work there!

**3xmd1559sporebraytondingo** 16:36
"captured" in the sense of directing research to have positive spillovers for ethereum!

**3xmd1559sporebraytondingo** 16:36
R&D typically sees some of the strongest economies of *scope*

**3xmd1559sporebraytondingo** 16:37
(high overlap in community members (and token stakeholders) could make this rather legitimate too, so it's not necessarily bad)

**kevaundray** 16:38
yeah same, I think that in terms of tech, most companies are somewhat in the same region

**kevaundray** 16:39
A few years back, I'd agree that Zcash was miles ahead

**robocopsgonemad** 16:39
have a good weekend, loungers. i'm out.

**3xmd1559sporebraytondingo** 16:52
<@552133098075193354> would your perspective on "privacy on L1 vs privacy on L2" shift if we saw a dominant *private* settlement rollup in a modular context (non-private DA layer)?

**3xmd1559sporebraytondingo** 16:52
Having a single L2 that everyone uses doesn't provide scalability of course, but it could provide new features (e.g. if Ethereum calcifies).

**3xmd1559sporebraytondingo** 16:53
It's plausible to imagine a world where Mastercoin would've consumed a majority of Bitcoin L1 blockspace, and we *might've* seen blocksize increases at L1 but nothing spicy like Taproot.

**galaxybloom.** 16:54
https://twitter.com/LidoFinance/status/1525129266689622016 👀

**samwilsn** 16:56
Tim new member of MicDAO.

**samwilsn** 16:59
<@552133098075193354> what do you use? 😮

I did mine by hand in a google sheet

**kevaundray** 16:59
I use Koinly, but might look into CoinTracker

**kevaundray** 17:00
Koinly is free to use, but you pay for the tax report

**timbeiko** 17:02
Need to hop, fun chat!

**timbeiko** 17:02
Driving - sorry!

**timbeiko** 17:03
I switched to coin tracker this year. Pretty good, esp. for Canadians. It calculates superficial losses well, too, which are useful to Canadians if use you use USD-denominated stable coins <@689161464829050960>

**samwilsn** 17:03
Oo

**samwilsn** 17:03
Thanks!

**timbeiko** 17:04
I don’t think it’s a binary - generally in favour of solutions where the anonymity set is as large as possible, and want to make sure that “normie” users get defaulted to privacy vs. having it happen only on chains/apps for very technical users

**samwilsn** 17:04
Stop typing while driving 😠

**timbeiko** 17:04
Oh I never typed driving - I’ve arrived now

**timbeiko** 17:04
Driving was the poor mic quality

**samwilsn** 17:06
<@301186049323958275> for later, if you're interested: https://gitlab.torproject.org/tpo/core/arti

**galaxybloom.** 17:12
can’t be fucked 😂

**kevaundray** 17:14
https://www.coindesk.com/tech/2022/05/05/decentralized-exchange-mmfinance-suffers-2m-exploit/

**kevaundray** 17:15
> MM.Finance has given the attacker 48 hours to return 90% of the stolen funds, stating that it will contact the FBI if the deadline isn't met.
 
^ Like what Micah said

**samwilsn** 17:20
MiChain.

**parithosh** 17:29
https://www.npci.org.in/what-we-do/upi/3rd-party-apps

**parithosh** 17:32
https://www.npci.org.in/what-we-do/upi/upi-ecosystem-statistics

**parithosh** 17:38
see ya!

**galaxybloom.** 17:52
Could we create a whitelist of acceptable link outs?

**galaxybloom.** 18:02
There’s so much stigma in the professional and academic worlds.

**3xmd1559sporebraytondingo** 18:02
a huge amount

**galaxybloom.** 18:02
People talk all the time about wanting to jump in but worrying about tanking their career / reputation.

**3xmd1559sporebraytondingo** 18:03
I wasn't as aware of that, though it doesn't sound too surprising

**galaxybloom.** 18:04
Coming from both of those sides, I’m in Slack and Discord convos about it daily.

**galaxybloom.** 18:04
It’s even true for engineers.

**galaxybloom.** 18:28
😂


### 2022-05-16

**3xmd1559sporebraytondingo** 17:06
Just to follow up on the "R&D capture" idea: https://forum.zcashcommunity.com/t/re-monero-false-flags/41592
[attachment: IMG_0257.png]

**trent_vanepps** 17:13
dang, looks like there's a lot going on over in z land


### 2022-05-18

**hell_pike** 02:55
Guys does ethereum have a plan to actually finish development, where the code is actually done and the devs walk away?

**hell_pike** 03:00
Or is it just constantly going to be developed... I mean eventually dishonest actors may become involved in the development process. They will cash in on all the hard work of the current team and abuse ethereum for their own goals

**hell_pike** 03:01
Burn it out for 10 years until it's totally worthless

**sky.cactus** 07:08
There isn't a concrete plan, but what you describe is a well known and somewhat understood attack vector.

**sky.cactus** 07:08
One of the defenses is to have a development process that is somewhat vague and involves multiple teams and people.

**sky.cactus** 07:10
So an attacker can't take over just one thing and start forcing change.  However, this isn't a perfect protection and there are examples of it being defeated.

**sky.cactus** 07:11
A more long term solution is as you suggested, to calcify the protocol as Bitcoin has done.  However, timing that is tricky because once calcified you start to fall behind competitors that are continuing to advance/adapt.

**sky.cactus** 07:12
If we can succeed in getting a great rollup baselayer then we have the option of continuing to iterate on that while the base layer calcifies.

**3xmd1559sporebraytondingo** 10:18
As mentioned in party lounge, (context was EIP editing, which Micah claimed wasn't particularly sophisticated) this is where Vitalik mentions ~ "it's difficult to decentralise... sophisticated and subjective things" 
https://youtu.be/3nFdFgAHzo0?t=1710

**3xmd1559sporebraytondingo** 10:23
maths ~ sophisticated + objective

law ~ sophisticated + subjective-with-extensive-guidelines

EIP editing ~ allegedly-unsophisticated + objective-ish-for-now

stuff that's easy to manually automate ~ unsophisticated + objective?

if we wish to seperate sophistication and subjectivity into axes

**3xmd1559sporebraytondingo** 10:27
I'm not sure about law here, but my first interpretation of the talk was that much of sophistication of law (as a field) comes from the attempt to reduce it's subjectivity... though of course there's also some centralisation that occurs (there aren't many judges, and jurisprudence isn't particularly legible to most of us despite or due to judges wanting the public to perceive the law favourably)

image for (tangential) enjoyment (from the classic https://medium.com/@VitalikButerin/the-meaning-of-decentralization-a0c92b76a274 )
[attachment: decent1.png]

**sky.cactus** 10:41
I think people *want* the EIP process to be subjective, but in order to do that we need to have full time staff who are ethos aligned to deal with that subjectivity.  Sophistication is very low for the majority of tasks, but there are a handful of tasks that one one may consider sophisticated.


### 2022-05-19

**hell_pike** 02:22
Thanks for your reply, I am hoping the same things

**3xmd1559sporebraytondingo** 04:38
Do you think EIP *reviewing* should/could be a "formal" duty with a membership list (similar to the EIP editor membership list with github permissions)?

(vs today's situation of twitter + blogs + ethresearch + ethmagicians + devcon(nect) + client implementations + robust-incentives-group + academic papers)

**sky.cactus** 05:11
I don't think we would benefit significantly from that.  There may be value in some ecosystem funding being put toward paying highly qualified individuals review EIPs, but I don't think we should do anything that puts up any kind of barrier to entry into reviewing content.

**3xmd1559sporebraytondingo** 05:22
very fair

I was imagining it not as a barrier but as a floor // fallback

such that there'd also be review by at least someone in the review-set, regardless of any community discussion

**sky.cactus** 05:27
I think we can achieve that just through ecosystem funding of highly qualified reviewers.

**sky.cactus** 05:28
These reviewers wouldn't have any special powers or influence, they would just be there to ensure a keen eye was reviewing everything.


### 2022-05-22

**goodman326** 14:52
how to get test ETH on the Kiln network ?


### 2022-05-23

**abcoathup** 07:30
Low supply -> currently only available for ENS domains
https://faucet.kiln.ethdevops.io/


### 2022-05-26

**0xyicheng** 08:35
Wrote a study record about DA, hope you like it
https://twitter.com/ChrisYicheng/status/1529739553484861440?s=20&t=fzgCdqDXK176MwfpKGicPw
https://mirror.xyz/yicheng.eth/jqscSZ6AUD1EcCHGhgLdiQcv2RkyoDY1OHYRI9kgumI


### 2022-05-27

**3xmd1559sporebraytondingo** 15:27
Just wondering: is there any reason // history behind CL issues being discussed before EL issues (including the difficulty bomb)

**3xmd1559sporebraytondingo** 15:28
(of course there must be some order: the above isn't laden with bad energies)

**3xmd1559sporebraytondingo** 15:30
<@301186049323958275> (mentioned last time): state channels deploying on L2s: https://medium.com/raiden-network/the-raiden-network-now-live-on-arbitrum-3d57fedf7961

**sky.cactus** 15:36
You mean in ACD?

**timbeiko** 15:39
Merge stuff has been first for the past year on both EL and CL calls 🙂

**timbeiko** 15:39
not useful to discuss, say, the bomb, without context on the merge work

**0xraino** 15:42
I'm gonna miss party lounge today guys :(

**0xraino** 15:42
so sad

**3xmd1559sporebraytondingo** 15:42
I've just always wondered

**3xmd1559sporebraytondingo** 15:42
indeed

**0xraino** 15:43
<@301186049323958275> you were right. Businesses are a lot of work.

**samwilsn** 15:44
I want a "moon math" t-shirt

**lightclient** 15:44
if u were a minor?

**parithosh** 15:45
Unlimited pizza 2022

**samwilsn** 15:45
pizza → merge

**ralexstokes** 15:47
pizza dao

**samwilsn** 15:47
pronounced pizza dough.

**ralexstokes** 15:47
EASSSY

**parithosh** 15:47
... its already a thing: https://twitter.com/Pizza_DAO

**lightclient** 15:48
okay real question, if i want to run 10,000 validators what hardware do i need

**lightclient** 15:48
rasberry pi no work?

**sky.cactus** 15:49
That is some fancy math.

**mariusvanderwijden** 15:50
I'm going to get some pizza now 😄

**samwilsn** 15:50
320,000 eth, sorry.

**ralexstokes** 15:52
this is getting serious

**lightclient** 15:55
`0x0000006916a87b82333f4245046623b23794C65C`

**timbeiko** 15:56
https://goerli.etherscan.io/tx/0x12be79eeb1b6391cc068b1ca5de068647da0d5e29d9f371a9da7ad796d85f9b1

**samwilsn** 15:57
nice.

**lightclient** 16:00
okay gonna go drop off and start setting up some infra 😄

**samwilsn** 16:00
Someone go make a collateralized stablecoin pegged to one ether that is backed by all the different staking pool tokens.

**axic3354** 16:00
is that the "ether CPI" ? 🙂

**axic3354** 16:01
should also include the basefee in that cpi basket

**samwilsn** 16:01
consumer price index?

**axic3354** 16:01
yup

**axic3354** 16:01
includes the price of transactions and price of staking

**samwilsn** 16:01
Ah interesting

**samwilsn** 16:02
I was mostly thinking of a way to avoid entrenching a single staking token as a cornerstone of DeFi

**samwilsn** 16:02
\*cough\* stETH

**parithosh** 16:07
I say Marius should now just get 50% of the pizza

**samwilsn** 16:19
ass-ets

**ansgar.eth** 16:19
lol, was thinking the same

**samwilsn** 16:23
[attachment: unknown.png]

**parithosh** 16:25
see ya! 😄

**killari.** 16:40
see ya

**ansgar.eth** 16:47
https://www.paradigm.xyz/2021/10/a-guide-to-designing-effective-nft-launches


### 2022-05-28

**sky.cactus** 03:35
We still don't have censorship resistant L2s, sadly.  So deploying a state channel onto an L2 doesn't make sense to me right now as it is building on an unstable foundation.

**sky.cactus** 06:43
<@415548822983278593> I would like to discuss your feelings about EIP number sale more in depth at some point if you are interested.


### 2022-05-30

**0xyicheng** 04:02
Wrote a thread on the history and evolution of zk-proof, very interesting field, pls check it and feedback me
https://twitter.com/LuozhuZhang/status/1530984087061929984?s=20&t=_6d66haeswHBHNn4cEB46A

**sky.cactus** 15:03
I wonder if <@360491619402776577> has Discord notifications enabled...  Sadly no.  😢

**mariusvanderwijden** 15:09
😄


### 2022-06-04

**m0rty_** 06:24
what is the best course to learn blockchain according to you guys? (Pls ping me while replying)

**m0rty_** 06:25
if possible directly tell me in personal

**cesarvspr** 20:46
I want to create a microservice for submiting contracts and transactions to network. What is the best way to interact with the blockchain using nodejs or golang?


### 2022-06-05

**sky.cactus** 05:33
https://discord.gg/ZgcHACckmg is a more appropriate location to ask such questions.

**bonsai1603** 09:25
hi - sorry but I was wondering what the process is for voting on diff bomb delay? Can just see github but there are no comments - where is the discussion and formal agreement - at allcoredevs maybe? Thanks a lot

https://github.com/ethereum/EIPs/commit/a42f27aa2d1ece9d96b87098d6b3520e51359ec2

**sky.cactus** 09:27
There is no voting.  You can check out this article to get a better understanding of how Ethereum Governance works.  Also, this server isn't the right place to discuss governance: <https://micah-zoltu.medium.com/how-ethereum-governance-works-71856426b63a>

**bonsai1603** 09:28
thanks

**sky.cactus** 10:07
<@&595685821026271242> https://discord.com/channels/595666850260713488/823588372743323658/982947665870483486

**sky.cactus** 10:47
We may want to consider bringing on one or more Asian/Australian time zone moderators so this stuff gets handled quicker.

**potuz** 12:48
It's also Sunday, just people without a life are lurking here

**sky.cactus** 12:48
Sure, but I would still expect an `@mod` mention to attract attention sooner than many hours.

**sky.cactus** 12:50
<@&595685821026271242> https://discord.com/channels/595666850260713488/823588372743323658/982984500520845312 is also a repeat offender, having been asked to not spam multiple channels in the past and also their participation in chat historically has always just been a link to one of their tweets.


### 2022-06-06

**haminhami** 09:48
Hello all


### 2022-06-10

**galaxybloom.** 15:52
😂

**galaxybloom.** 15:53
could have installed but not updated windows in that time 😂

**sky.cactus** 15:56
That should be fine for Windows 11.  😄

**sky.cactus** 15:56
The mic would work, which is what matters.

**sky.cactus** 15:56
You would have to join the zoom call via Edge.  🤷


### 2022-06-17

**joshuaisbuilding** 13:26
<@&595685821026271242> 👆


### 2022-06-21

**uhot** 15:26
people install an eth node on their wearable devices, the node generates eth and transfers it to a wallet to which other app subscriptions are connected. Everyone is involved, everyone owns the eth.


### 2022-06-24

**mariusvanderwijden** 15:35
I wanted the Micah quick mute button

**mariusvanderwijden** 15:35
If you want to also get a word in

**mariusvanderwijden** 15:35
😜

**ralexstokes** 15:38
can yall hear me

**mariusvanderwijden** 15:38
no

**ralexstokes** 15:40
having audio issues, also gotta run, ttyl

**lightclient** 15:41
gg

**3xmd1559sporebraytondingo** 15:47
reached Nazis within 12 minutes this time

**sky.cactus** 15:50
New record.

**lightclient** 16:05
👋

**mariusvanderwijden** 16:08
👋

**3xmd1559sporebraytondingo** 16:16
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3334674
[attachment: Screen_Shot_2022-06-25_at_2.16.36_am.png]

**3xmd1559sporebraytondingo** 16:18
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3537314
[attachment: Screen_Shot_2022-06-25_at_2.18.27_am.png]

**galaxybloom.** 16:26
The Parable first appeared in his 1929 book The Thing:

“In the matter of reforming things, as distinct from deforming them, there is one plain and simple principle; a principle which will probably be called a paradox. There exists in such a case a certain institution or law; let us say, for the sake of simplicity, a fence or gate erected across a road. The more modern type of reformer goes gaily up to it and says, “I don’t see the use of this; let us clear it away.” To which the more intelligent type of reformer will do well to answer: “If you don’t see the use of it, I certainly won’t let you clear it away. Go away and think. Then, when you can come back and tell me that you do see the use of it, I may allow you to destroy it.”

“This paradox rests on the most elementary common sense. The gate or fence did not grow there. It was not set up by somnambulists who built it in their sleep. It is highly improbable that it was put there by escaped lunatics who were for some reason loose in the street. Some person had some reason for thinking it would be a good thing for somebody. And until we know what the reason was, we really cannot judge whether the reason was reasonable. It is extremely probable that we have overlooked some whole aspect of the question, if something set up by human beings like ourselves seems to be entirely meaningless and mysterious. There are reformers who get over this difficulty by assuming that all their fathers were fools; but if that be so, we can only say that folly appears to be a hereditary disease. But the truth is that nobody has any business to destroy a social institution until he has really seen it as an historical institution. If he knows how it arose, and what purposes it was supposed to serve, he may really be able to say that they were bad purposes, that they have since become bad purposes, or that they are purposes which are no longer served. But if he simply stares at the thing as a senseless monstrosity that has somehow sprung up in his path, it is he and not the traditionalist who is suffering from an illusion.”

**3xmd1559sporebraytondingo** 16:28
"internalise the externalities"

**sky.cactus** 17:06
> There are reformers who get over this difficulty by assuming that all their fathers were fools; but if that be so, we can only say that folly appears to be a hereditary disease.

