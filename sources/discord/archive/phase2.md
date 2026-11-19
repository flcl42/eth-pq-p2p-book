# #phase2

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2019-08-15

**bitfalls** 05:43
Can we get this room bridged with the phase 2 telegram channel?


### 2019-08-20

**bitfalls** 19:58
<@203220829473996800>

**protolambda** 20:13
All the phase 2 people are already on the telegram, and spambots are a concern. Will ask for others what they like to have

**bitfalls** 20:14
I see. I can go to TG instead, but would love to follow along here, search makes it esp. useful. But can do TG, can you invite me please? Swader

**protolambda** 20:14
Ok


### 2019-09-15

**wemeetagain** 17:22
here are some incomplete notes i took from the phase 2 /ewasm meeting at interop: https://hackmd.io/u8B3MTeSTTGoduErYIfSAQ

**wemeetagain** 17:22
feel free to edit/etc

**kiwi.eth** 17:27
Thanks!

**kiwi.eth** 20:52
Cleaned it up a bit <@534934855113506836> 🙂


### 2019-09-16

**wemeetagain** 00:28
thanks Ivan


### 2019-11-19

**djrtwo** 13:51
New WIP optimized WASM interpreter -- https://github.com/vshymanskyy/wasm3

**wemeetagain** 22:04
Phase 2 Progress from the Quilt team 🚀 - https://medium.com/@william.j.villanueva/ethereum-2-0-phase-2-progress-7673b57eabff


### 2019-12-05

**mratsim** 11:10
FYI WASM SIMD meeting, (tommorrow?): https://github.com/WebAssembly/simd/issues/150

**huntingisland** 18:41
Single instruction multiple data? Nice!


### 2019-12-13

**ethdreamer** 19:00
Where can I find the proposals & discussion around fee burning in eth2?


### 2019-12-17

**evanvanness** 04:38
https://github.com/ethereum/eth2.0-specs/pull/1383


### 2019-12-18

**trent_vanepps** 02:18
<@!554799849288105986> I haven't come across any concrete implementation of this for ETH2. EIP 1559 could potentially burn a portion of fees but that is being developed for ETH1 first, with the intent to eventually port it over once battle tested


### 2020-02-19

**jonny.derp** 18:58
https://twitter.com/JonnyRhea/status/1230195894236086277

**jonny.derp** 18:59
Let me or Matt Garnett know if anyone wants to help.  We could use more proof backend implementations


### 2020-02-20

**mratsim** 09:43
Is a proof just a hashTreeRoot(merkleizedState) ?


### 2020-02-21

**jonny.derp** 03:12
> Is a proof just a hashTreeRoot(merkleizedState) ?
<@570268431522201601> 

The input to the simple transfer EE is made up of one or more txs, plus a merkle proof of the various pieces of state required to perform the state transition and calculate a post state.  We are using a binary merkle tree for this proof backend, but it would be cool to have other implementations.  It's ultimately up to the designer of the EE to choose their own proof format so it would be nice to experiment and build up a library of them so they can be reused.

**jonny.derp** 03:14
Here's a link to the one we use as the default option in Ease.

https://github.com/quilt/oof


### 2020-04-07

**80raghavendra** 09:06
I have described a natural way of staging user-level ETH transfers on top of netted-balance approach for EE-level transfers here: https://ethresear.ch/t/asynchronous-user-level-eth-transfers-over-netted-balance-approach-for-ee-level-eth-transfers/7246 . Inputs / comments / questions invited.


### 2020-04-14

**80raghavendra** 07:31
A refinement of the approach where the scenarios of use level ETH loss have been rectified. https://ethresear.ch/t/atomic-asynchronous-cross-shard-user-level-eth-transfers-over-netted-ee-transfers/7277


### 2020-04-15

**80raghavendra** 14:41
A video recording of a presentation explaining the above proposal is here: https://youtu.be/abdY4yOThLc


### 2020-04-27

**owocki** 21:26
hiya <@!386690701343326219>

**owocki** 21:26
Hey ETH2 researchers, from Gitcoin 👋 

I've been chatting with <@!386690701343326219> about possibly having a few of u on the Gitcoin livesteam.  We did an ETH2 livestream a couple of months ago ( https://www.youtube.com/watch?list=PLvTrX8LNPbPkOOTmVqjljLs2vk5-YZwLG&v=td750o3xf8k&feature=emb_title) and the community really seemed to love it.

We'd love to do a more phase2 centric livestream in the coming days.  Is there interest?  If so, is there a Friday in May that works for u?

Our goals are to build excitement about ETH2 roadmap and combat misinformation.  Plus our community of devs would really love to learn about the ETH2 Phase 2 roadmap.

**owocki** 21:34
If interestd pls LMK what Fridays in May are available for u


### 2020-04-29

**will7466** 14:22
Thanks <@!378595508748550145> - Right now we're mostly focused on getting us to a phase 1.5 and eth 1 & 2  merge right now and iterating on eth1. Ewasm team has been supporting a lot of the eth1.x efforts in addition to investigating eth1x64. We've been implementing account abstraction and other efforts to begin expanding into a phase 2 vision down the road. Here is where an expanded, full phase 2 has been left at for now - https://ethresear.ch/t/a-short-history-and-a-way-forward-for-phase-2/6982

**will7466** 14:23
I would recommend a session like this being more focused on the vision of phase 1.5 or a minimal phase 2 which has eth executing shards interacting with a large pool of data shards.


### 2020-05-01

**owocki** 15:26
that makes sense to me.


### 2020-05-07

**s1na** 11:34
Hey all, <@!425279588009246720> and me wrote down one eth1x64 variant, any comments are welcome https://ethresear.ch/t/eth1x64-variant-1-apostille/7365


### 2020-05-11

**0xalizk** 21:43
What *exactly* is an execution environment?

**kiwi.eth** 21:45
https://medium.com/@william.j.villanueva/a-journey-through-phase-2-of-ethereum-2-0-c7a2397a36cb This is a great post that goes over a lot of phase 2 concepts

**kiwi.eth** 21:45
If you scroll you'll eventually find the EE stuff

**0xalizk** 22:22
Are these beacon chain contracts just examples, or will they in fact be implemented as part of the protocol? In other words, is what's being defined a message standard that let's a shard verify the state of **arbitrary** beacon chain contracts and vice versa? or are these first-class contracts ..

**kiwi.eth** 22:32
They're currently the intended design, theres still lots of prototyping and research to be done so there is possibility for them to change

**kiwi.eth** 22:32
But the essense of it is to abstract contract processing from consensus


### 2021-06-30

**brockzillla5849** 00:32
should be easy to find the chain info listen address   for beacon chain 0.0.0.0:9000


### 2021-07-01

**turbinezach** 02:30
has the altair upgrade already occured?

**ajsutton** 02:54
No. We'll discuss setting a fork epoch for a testnet on this weeks call.

**turbinezach** 02:59
ok, good to know!


### 2021-07-06

**djrtwo** 16:17
altair devnts and testnet forks are i nthe works

**djrtwo** 16:17
moving this channel to graveyard. if/when execution on shards picks up in convo and r&d we can make an appropriately named channel then

