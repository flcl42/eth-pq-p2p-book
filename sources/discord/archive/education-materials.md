# #education-materials

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2020-01-29

**protolambda** 12:47
This new channel is to share educational resources on Eth2, and collaborate on new resources.

**protolambda** 12:50
Twitter thread with lots of good Eth2 resources: https://twitter.com/dannyryan/status/1217823276652613632?s=20
The main aggregate educational resource: https://eth2.info

**protolambda** 12:52
And a new initiative, to collaborate on here: a write-up that covers eth2, but from a client point of view. Networking, sync, database choices, api, etc. included.

**protolambda** 12:52
Starting off with a minimal hackmd to set up some direction tomorrow.

**protolambda** 12:54
And thank you <@!570268431522201601> and <@!478543974156730369> for offering your help with this. Others are welcome to help too. Client design is interesting, if not more than just the spec, and compiling a client-resource should help a lot of people understand/contribute

**mratsim** 12:56
Hackmd sounds good, once we have more flesh we can migrate it to Github, for example: https://github.com/eth2-clients

**mratsim** 12:56
or maybe eth2-docs (I think there is one right)

**mratsim** 12:57
ah it's yours

**protolambda** 12:58
Yes, there's this resource with a lot of diagrams and state-transition details. https://github.com/protolambda/eth2-docs But don't think that's the right place for a client-write-up. Eth2-clients repo will work. Maybe make it a static site, if it outgrows a single document.

**leobago** 13:11
Yes, I think it would be beneficial to have a document that compiles all that information in a self-contained fashion

**leobago** 13:13
it would also be good to think of it like a "school class" where the difficulty increases by chapters and even a person with zero coding skill could understand at least the first chapter


### 2020-01-30

**protolambda** 14:04
Made a start: https://hackmd.io/Zc8wlp_LRfChQ6TyLC1kxA

**jonny.derp** 14:17
> Made a start: https://hackmd.io/Zc8wlp_LRfChQ6TyLC1kxA
<@203220829473996800>

isn't <@573787335796326400> working on something like this?

**protolambda** 14:20
He's working on an annotated beacon chain spec (since there is so much python). This is more focused on an actual client. With the beacon-chain spec only being the last TOC point. Not planning to go into depth as much there, hence just the optimizations in there. Will reference his work for state-transition too.

**protolambda** 14:21
If I understood it wrong, and he is covering more than the transition and general phase0 direction, then I am happy to join the efforts.

**jonny.derp** 14:24
> He's working on an annotated beacon chain spec (since there is so much python). This is more focused on an actual client. With the beacon-chain spec only being the last TOC point. Not planning to go into depth as much there, hence just the optimizations in there. Will reference his work for state-transition too.
<@203220829473996800>

ya, that is my understanding as well.  I just glanced at the ToC and it seemed like there was overlap so I mentioned it just in case

**protolambda** 14:27
Thanks, I am sure we can work together on some of this. Added you to (yet another) telegram group were the work of Ben, and other edu stuff, was discussed. There is always a lot going on. But given that this client write-up is meant to grow to something pretty comprehensive, I thought it should be done in the open, with whoever likes to contribute

**benjaminion** 14:46
Yo, indeed <@203220829473996800>  speaks correctly. I'm completely failing to make progress at the moment, but determined to get there eventually. I'm also hooking up with Kelvin around the Eth2 book. The annotated spec might form part of that.

**jonny.derp** 14:58
I'll shut up then

**leobago** 15:24
thanks <@!203220829473996800> , that looks great, the  TOC seems to cover everything necessary to develop a client. My idea is to make something that can be read in two ways: i) linearly from begin to end, or ii) by complexity  skipping the advanced parts if desired.

**leobago** 15:25
we could have multiple levels of complexity, maybe 3 or 4 and tag chapters with colors to signal those

**raulj** 15:25
<@203220829473996800> happy to help as well on the client design angle

**terencechain** 15:28
<@203220829473996800> same here

**protolambda** 19:28
<@!311971895828283393> <@!363800010518822915> Awesome, appreciate that. Will ask for feedback/in-depth things when I get stuck. But also feel free to just append your work to the end, and I'll try to integrate it.

**protolambda** 19:41
<@!478543974156730369> Thank you for contributions, but thinking of more technical contents, and less prose. Or maybe we should do that "easy, intermediate, advanced" pattern. E.g. I want it also to be useful to people that already know what fork-choice is, without hiding the details in a wall of text.

**leobago** 20:21
I see. I thought a short introductory paragraph at the beginning of each section was not too much of an overhead.

**leobago** 20:22
Will try to shorten those

**collin.myersobolnetwork** 23:36
https://docs.google.com/spreadsheets/d/15tmPOvOgi3wKxJw7KQJKoUe-uonbYR6HF7u83LR5Mj4/edit#gid=107311254


### 2020-01-31

**bobcat6146** 18:44
<@!203220829473996800> may follow ethereum.org template, role oriented. set up 2 roles: developer, staker. Because different actors have different interests. developer normally won't bother staking operation, while stakers don't have to code, just need to know enough of how eth2 works, but need to go very deep on operation.

**collin.myersobolnetwork** 20:40
I encourage a validator and developer dedicated section - different actors with different intentions - both equally important to its success

**protolambda** 20:43
Can't put everything in one document, think I'll focus on developers first. We need more protocol devs. More material for stakers comes when we're deeper into testnets


### 2020-02-03

**mratsim** 16:49
Should we set a target for EthBarcelona for a first iteration (organized by <@!478543974156730369> ) http://ethbarcelona.io/

**leobago** 16:55
Yes, I agree that would be a good target


### 2020-02-19

**Deleted User** 03:24
Working on this little toy in rust  🦀 https://github.com/hermanjunge/eth2-reward-simulation it runs a state with validators, applying rewards and penalties, relying on probabilities to model what happened with votes. At the moment. If you compile it with `cargo build --release`, an epoch  takes around 900 microseconds (0.9 milliseconds). I know <@!203220829473996800> will like it 🦀 🦀

**protolambda** 03:28
🦀 👏

**arnetheduck** 07:42
ah nice - we have a similar toy here: https://github.com/status-im/nim-beacon-chain/blob/master/research/state_sim.nim (also online: https://arnetheduck.github.io/state_sim/index.html - this is an early wasm edition of that about 6 months old - it needs updating) - we're using just a simple uniform randomness filter for the probabilities - I imagine it could be fun to see what happens in certain scenarios like 1/3 or 1/2 splitting off in to a different network and other similar experiments..


### 2020-02-21

**alex.g.t** 14:59
not sure they fit here because the articles are nowhere near the quality of the work posted in this channel, but i wrote a couple of Eth2 related stories, targeted for mostly to non technical people

**alex.g.t** 14:59
https://medium.com/alethio/ethereum-2-0-terms-demystified-8398357429d7

**alex.g.t** 14:59
https://medium.com/alethio/ethereum-2-a-validators-journey-through-the-beacon-chain-843f70aaab2e


### 2020-03-02

**Deleted User** 20:28
My attempt to explain Rewards and Penalties on Ethereum 2.0 [Phase 0] https://codefi.consensys.net/blog/rewards-and-penalties-on-ethereum-20-phase-0

**.paulharris** 20:41
it'll be super interesting to see how often slashing penalties get applied

**Deleted User** 20:44
> it'll be super interesting to see how often slashing penalties get applied
<@!680234424037670912> We can model one probability of a validator "being honest", and other for "whistleblowing sucess". The thing is getting the data... Would the testnets be a good source?

**.paulharris** 20:46
I have no idea what a good source would be at this point 😦 it just seems that the penalties are *huge* so more than 1 validator getting slashed every 12 epochs and you're generating effectively 0 eth? or losing eth?

**jgm** 20:47
I can think of three causes of slashing:
  1) individual validator failure (e.g. double voting due to misconfigured HA setup)
  2) client failure (i.e. bug in prysm/lighthouse/whatever)
  3) attack

I suspect we'll see a spate of 1), and none of 3).  Hoping we never see 2), but that's the one with the biggest combined (probability * impact).

**.paulharris** 20:48
with 2 it'd be interesting to see the litigation that came out :/

**.paulharris** 20:49
i completely agree that it wouldnt make financial sense to use this as an attack vector


### 2020-05-13

**jgm** 16:55
Interesting (although I haven't gone through it for correctness): https://github.com/in3rsha/sha256-animation


### 2020-06-19

**_0xuser** 07:39
My attempt to explain how and when ERC20 tokens will be affected by Ethereum 2.0: https://blog.icofunding.com/ethereum-20-tokens/
Any feedback is welcome. I will try to keep it up to date.


### 2020-07-27

**magicking** 16:58
Hi hi, I'm looking for the Solidity version of the eth2 deposit contract, any idea where I can find that?

**djrtwo** 17:18
https://github.com/axic/eth2-deposit-contract

**djrtwo** 17:18
Sorry this isnt in the specs repo yet. Had some software licensing issues to sort out

**djrtwo** 17:19
Note the compiler version and optimizations to use in the makefile

**djrtwo** 17:19
If you want to make the precise bytecode to be used


### 2020-07-28

**donschoe** 07:59
it's also verified on etherscan, this is the medalla contract: https://goerli.etherscan.io/address/0x07b39f4fde4a38bace212b546dac87c58dfe3fdc#code


### 2020-08-28

**superphiz** 03:32
Some of you know that I've been developing a program called Eth2-Studymaster where participants can read ten articles over ten weeks and earn a POAP after completing quizzes based on the articles. (Reference: https://www.reddit.com/r/ethstaker/comments/iej8uo/announcing_the_eth2_studymaster_program_earn_a/ and https://discordapp.com/channels/694822223575384095/746732830691688467/746733307609350235). So far In the first week a hundred people have participated in the quiz and are on their way to earning a POAP (The window is still open for about 48 hours if you'd like to participate!). I'm planning to develop a solid repetoire of articles located in reputable sources, but I realize that you all might have awesome suggestions for selected readings. I have a few basic goals for the readings: 
1) They should target a tenth grade reading level 
2) They should not rely heavily on equations 
3)  They should introduce users to reputable sources for further study

Here is a non-exhaustive list of sources I'd like to draw from:
https://blog.ethereum.org/
https://ethereum-magicians.org/
https://vitalik.ca/
https://www.attestant.io/posts/
https://docs.ethhub.io/
https://kb.beaconcha.in/
https://arxiv.org/search/?query=ethereum+staking&searchtype=all&source=header

What suggestions can you provide for articles?


### 2020-09-08

**schone_wizard** 14:09
can someone explain how the eth1 in eth2 demo works? didn't they have to reprogram geth ?

**djrtwo** 15:59
Geth has a notion of "consensus engines". The current two are PoW and clique. This demo creates a third that is controlled via RPC (insert block, update head, etc) and the eth2 client (the driver of the consensus) controls geth via this RPC

**schone_wizard** 16:21
Huh didn’t know that!

**schone_wizard** 16:21
Thanks for explaining that <@291925846556540928>


### 2020-09-13

**alita85** 05:07
does anyone have access to this and can send me the pdf?

**alita85** 05:07
https://link.springer.com/chapter/10.1007/978-3-319-04873-4_11


### 2020-09-28

**radekkapka** 08:38
One of Prysm's Discord user asked when exactly withdrawals will be available because he found some inconsistencies in Prysm's docs (which were based on the launchpad) and the ethereum.org website.

Launchpad:
> Validators will have to wait until phase 2 (around two years) to be able to withdraw to a specific shard.

https://ethereum.org/en/eth2/
> You won't be able to withdraw your ETH until the shard chains are available in Phase 1.

**radekkapka** 08:40
It would be nice to align this part since it's a very important piece of knowledge for potential stakers.

**superphiz** 12:22
I can confirm that this confusion exists in the ethstaker community.


### 2020-10-05

**treyzania** 06:32
this is like a daily question on /r/ethstaker

**treyzania** 06:32
oh wait that was 7 days ago oops


### 2020-12-14

**sky.cactus** 04:05
I just wanted to say kudos to whoever built launchpad.ethereum.org.  Very informative and helpful, without being too daunting.


### 2020-12-15

**lmat1** 21:56
I'm learning about Eth2 and have some questions. From some that I've read, it seems that smart contract (computation) support is a pretty low priority. There is talk of having no computation shards or perhaps 6 of the 64 shards are capable of computing, etc. In my brief experience with Ethereum, smart contract execution is the bread and butter of the protocol. For instance, gas usage for smart contract execution vs gas usage for "simple" eth transfers aren't even comparable, right? What am I missing?

**lmat1** 22:02
I hope this is the best channel for this sort of channel. If not, please let me know where I should be. Thank you!

**ralexstokes** 22:57
i would not say it is a "low priority"

**ralexstokes** 22:58
i think our understanding of how we will scale on-chain computation has evolved over the last 2-3 years w/ lots of research and development

**ralexstokes** 22:58
the most promising direction i currently see is the "executable beacon chain" proposal: https://ethresear.ch/t/executable-beacon-chain/8271

**ralexstokes** 22:59
in this setting, the "shards" from the sharded eth2 are primarily used to hold data for roll-ups

**ralexstokes** 23:00
and the minimum amount of computation required to advance the on-chain state of the roll-ups is performed by all clients of the beacon chain

**ralexstokes** 23:02
along side this is the work in-progress to merge eth1 into eth2 -- a very straightforward path is to just drop the eth1 state "into" the beacon chain and then proceed as usual

**ralexstokes** 23:03
and then the shards are still available as a "data layer" for all of today's dapps

**ralexstokes** 23:03
from there, we can consider extending how much base layer computation is under consensus by bringing more shards online as "computation shards" but we may not need to

**ralexstokes** 23:04
L1 sharded computation seems to introduce a bunch of base layer complexity that we are better off not bringing under the core consensus if we can get away with it (bc then we will only need consensus over a "simpler" thing... and the easier we can make our collective jobs on this the better)

**ralexstokes** 23:09
> gas usage for smart contract execution vs gas usage for "simple" eth transfers aren't even comparable, right
one can be much higher than the other (e.g. 1.2million gas vs 21000) -- but ultimately every transaction on ethereum today just consumes a given amount of gas proportional to the resources it consumes


### 2020-12-16

**lmat1** 20:53
<@!539495253418180618> Thank you for your response!

**ralexstokes** 21:27
sure, hope it was helpful


### 2020-12-17

**lmat1** 22:05
Are "rollups" in use in ethereum 1 mainnet? On one hand, it sounds like rollups have been in use for at least several months. However, I've been reading and reading about the various strategies for rollups (zero-knowledge, optimistic, shadow-chain, etc.), but the more I read the more it sounds like the ethereum mainnet needs to be "in on the game". That is, the Ethereum protocol needs to be adjusted to handle rollups (handle penalties, rewards, validation (or not), and applying state transitions to the mainnet from the rollup). But with so many competing strategies, surely Ethereum doesn't support them all...it makes me think that Ethereum doesn't support any of them. Or, then again, perhaps someone smart has come up with a way to do rollups without adjusting the Ethereum protocol? But where do I read about that?
I trust my ramblings above demonstrate my utter confusion on the topic. Are rollups currently in use? (If so, I have many more questions!)


### 2020-12-18

**sky.cactus** 02:40
There are a few groups building Rollup solutions.  All of them are "close" to mainnet release I think.

**sky.cactus** 02:41
No changes to Ethereum are necessary for rollups to exist.  It is unclear what specific changes would make rollups easier either.

**lmat1** 14:33
<@!301186049323958275> Thank you for that clarification. One thing that has helped me understand the whole idea a bit better is Compound Chain (whitepaper published some 18 hours ago). I assume this is one way "rollups" are intended to look as Mr. Buterin has been espousing the idea for quite some time.

**sky.cactus** 14:34
I have no idea if Compound is using a rollup or if they are using something that they *call* a rollup.

**lmat1** 14:40
<@!301186049323958275> Right, no telling! Well... time will tell.

**evanvanness** 17:29
loopring and matterlabs zk-rollup have both been live for 6+ months.    Deverisifi also has a rollup-ish type thing where they give the data to a 10 member committee (instead of on-chain) and if there's fraud then only 1 of the committee needs to be honest.  they call that Validium


### 2021-01-01

**rjmc.** 13:46
Good point <@!308223150725005322>. Just to add another location with slightly different wording: "Withdrawals should be available once mainnet has docked with the Beacon Chain system." (https://ethereum.org/en/eth2/staking/#stake)


### 2021-01-21

**ethdreamer** 18:06
I'm trying to understand the new rollup-centric roadmap. I remember a year ago, the eth2 roadmap had a concept of multiple execution environments, which would abstract the execution semantics of any conceivable programmable blockchain. They were kind of analogous to virtual machines.

It kind of looks like (in this rollup-centric roadmap) that rollups are analogous to execution environments. If that's the case then the experience is basically the same to the end user?

It looks like composability is preserved within a roll-up, and Vitalik said cross roll-up transactions present are the same problem as cross-shard transactions

**ralexstokes** 19:25
yeah, we could always bring EEs back to L1 at some future point -- but if we end up with a robust L2 ecosystem then we likely won't need to as the benefits can be had w/o adding a bunch of base layer complexity

**ralexstokes** 19:25
yeah cross-rollup transactions are much like cross-shard transactions -- i've heard vitalik call these "domains" and i like the terminology

**ralexstokes** 19:26
so you have synchronous vs async domains -- b/t two rollups would be asynchronous

**ralexstokes** 19:28
although now that i'm thinking about it -- it may be more straightforward to do some kinds of things b/t rollups that would be clunkier b/t shards, e.g. two rollups could be connected by a state channel to quickly move assets w/o have to go through the base layer

**ralexstokes** 19:29
the closest thing to that w/ shards is optimistic execution but is easier wrt base layer complexity bc the effects are limited to only those L2 participants in the system, rather than everyone on L1

**ethdreamer** 19:59
So Vitalik also addressed a situation where one roll-up might absorb a significant amount of the transaction space on Ethereum, and he said if they became too exploitative then we would essentially "nationalize" them by enshrining the roll-up in the base layer and making ETH the roll-up token.

Wouldn't a better way to prevent this be to just have an 'official' permissionless roll-up that's open source and developed and maintained by the ecosystem? Basically a 'public option' that other rollups compete with? Wouldn't that ensure that no roll-up could become exploitative?

**ralexstokes** 20:01
i think we have to define what "official" means

**zerowei4320** 20:01
Iirc we don’t want to start by providing a way that hinders users exploring viable alternatives. The market will do a better job of finding a good shelling point and if any one ends up really controlling the narrative, we “acquire” them

**ralexstokes** 20:01
but generally we will see multiple deployments of rollups competing over the coming months

**ralexstokes** 20:02
yeah -- i'm not too worried about this right now

**ralexstokes** 20:02
fwiw a reason to support eip-1559 is that it enshrines ETH as part of this "takeover rollup" token

**ethdreamer** 20:02
Not official in terms of special abilities at the base layer but I guess in terms of funding for continuous development and all assets being open sourced for censorship resistance

**ralexstokes** 20:03
i think all the serious L2 efforts are funded by various ecosystem stakeholders rn

**ethdreamer** 20:03
I don't see how we can maintain censorship resistance without an open source permissionless roll-up

**ralexstokes** 20:03
and they are certainly all open-sourced or will be

**ralexstokes** 20:03
maybe parts of starkware/cairo are not

**ethdreamer** 20:04
Ah but zkSync will be?

**ralexstokes** 20:04
i would personally prefer to only put assets into an opensource L2

**ralexstokes** 20:04
is it not already?

**ethdreamer** 20:05
I'm not sure. It's just that if something is entirely open source then there's no need to "nationalize" it as we can just fork

**ralexstokes** 20:05
https://github.com/matter-labs/zksync ?

**ralexstokes** 20:06
i'm hoping L2 ecosystems are complimentary w/ L1 community

**ethdreamer** 20:08
I guess I had more questions about the UX - let's suppose that zk roll-up are supported inside wallets, if that's the case, is it possible for a user to operate entirely inside a roll-up without even knowing it (meaning they wouldn't have to transact from their wallet to the roll-up first)?

**ethdreamer** 20:09
They could create a roll-up address in the same way they create an ethereum address now and direct an exchange to send funds to it and then utilize any of the dapps inside the roll-up in the same way they interact with L1 today?

**ethdreamer** 20:12
Thanks for your help btw!

**ralexstokes** 20:14
sure, happy to chat about this stuff 🙂

**ralexstokes** 20:14
they probably could

**ralexstokes** 20:14
the missing step would just be a "liquidity provider" who would have spare assets to front the deposit

**ralexstokes** 20:15
the normal flow is: I have some DAI on L1; i deposit the DAI to the rollup contract, i can blah blah blah the DAI in the L2; when i want, i can withdraw from the smart contract back to wherever on L1

**ralexstokes** 20:15
actually you wouldn't even need the LP i had in mind

**ralexstokes** 20:16
let's say i want to send you zkDAI; assuming i already had the dai in the rollup, i would just send to you

**ralexstokes** 20:16
and you would get a zksync aware wallet that would show your balance

**ralexstokes** 20:17
generally the UX is all the same, with the additional step of withdrawal/deposits to L1/L2 as desired

**ralexstokes** 20:17
there are edge cases to think about, e.g. if the rollup operator(s) are malicious bc then you have a "mass exit" scenario

**ralexstokes** 20:17
but for the most part, things should look and feel like they do today (just w/ much lower  fees and ideally much faster confirmation times)

**ethdreamer** 20:18
I guess my question is more like suppose I have no assets on any roll-up or even on L1

**ethdreamer** 20:19
Will I need to do 2 steps?
1. Generate public/private key for L1
2. Generate public/private key for L2

**ethdreamer** 20:20
Or can I just do step 2 and then operate inside the L2 the exact same way I would operate on L1 today

**ethdreamer** 20:22
And I won't even have to think about the fact that I'm on an L2 until I wish to exit it?

**ralexstokes** 20:23
(2) is sufficient

**ralexstokes** 20:23
someone will have to send you assets inside the L2

**ethdreamer** 20:23
But that's the same experience you have on L1 today

**ralexstokes** 20:24
yeah, i'm saying the UX should look mostly the same

**ethdreamer** 20:24
So if I bought assets on an exchange I could presumably give them my L2 address and they'll just send it right there

**ralexstokes** 20:24
right

**ralexstokes** 20:24
the exchange may have to move some assets around on their end

**ralexstokes** 20:24
but they could do this for users, and i don't see why they wouldn't for very popular L2s

**ethdreamer** 20:24
Then I guess the only question is what they use to pay for gas

**ralexstokes** 20:25
until the rollup has to settle to L1, no gas 🙂

**ralexstokes** 20:25
but then they just use ETH like today

**ethdreamer** 20:26
If it's the non-optimistic type, wouldn't it need to publish every time the state changes?

**ralexstokes** 20:27
generally but depends on the security model of the rollup

**ethdreamer** 20:27
In which case, if you submitted an L2 transaction, your tx would be part of the state change, at which point you pay a fraction of the gas fees to be included

**ralexstokes** 20:27
if an exchange anchors to an L2 they could do a bunch of transactions and only settle the net flows after some time

**ralexstokes** 20:28
or the operator pays for gas

**ralexstokes** 20:28
again, depends on arrangment b/t users and rollup operators

**ethdreamer** 20:28
Ah I suppose I skipped ahead to the part where the exchange has sent you some funds and now you're using smart contracts within the roll-up

**ethdreamer** 20:29
I would think you'd pay fees to the operator to get you tx included in the block

**ethdreamer** 20:29
Operator replaces miner in the current user experience essentially

**ralexstokes** 20:32
yep

**ralexstokes** 20:32
you could imagine sponsoring rollup usage though and paying fees for users or something

**ethdreamer** 20:36
Gotcha. So to mimic the current UX with the same security guarantees & censorship resistance you would need an L2 that:
1) uses ZK-rollups with validity proofs
2) is entirely permissionless & opensource
3) allows anyone to be an operator
4) crypto-economically incentivizes operators to compete

**ethdreamer** 20:37
I would think the simplest way to achieve 3/4 would be to pay fees to the operator with each tx just like at the base layer

**ralexstokes** 20:38
thats generally the idea

**ethdreamer** 20:39
Are there any L2s currently working towards this model? I know cairo isn't entirely open source. I think zkSync still has a validator system for operators

**ralexstokes** 20:55
im not sure


### 2021-01-22

**ethdreamer** 15:34
So do I understand this correctly?

ZK rollups with validity proofs do NOT rely on crypto-economic incentives (like a capital lockup) for security. They don't need liveness. Even if everyone left the roll-up and you came back years later you could still submit your own transaction to withdraw your funds?

Although I'm also guessing that if you submit a validity proof for a block of roll-up transactions, there may be a minimum threshold for the number of roll-up transactions included in the block in order for the block to be more succinct than regular L1 transactions. Below that threshold, the validity proof may introduce too much overhead so that submitting that block ends up consuming more gas than a regular L1 transaction.

If that's the case, then submitting a single withdrawal transaction might be quite expensive..

**ralexstokes** 18:10
> ZK rollups with validity proofs do NOT rely on crypto-economic incentives (like a capital lockup) for security. They don't need liveness. Even if everyone left the roll-up and you came back years later you could still submit your own transaction to withdraw your funds?
right, the idea is that the validity proof is verified on-chain such that only valid state roots are accepted. withdrawal proofs can be made against this state root. if you lack the state or relevant parts of it, you can recompute it (regardless of operator status/liveness) as everything you need is on-chain (why this is a "rollup"vs a channel or plasma construction)

**ralexstokes** 18:11
afaiu you don't need a validity proof to make a withdrawal -- the validity proof is only to advance the state of the off-chain state as agreed by the L1 contract

**ralexstokes** 18:12
but yeah, if you deploy a zk-rollup and not enough people are using it, you could see fee revenue below the cost to verify a L1 transition -- but given demand on L1 today i don't really see this being a common outcome


### 2021-01-23

**ethdreamer** 00:54
Really? That's cool. I just don't know how that would work given that your funds are stored in an L2 wallet that exists inside the state tree of the roll-up, so I would think withdrawing would necessarily change the roll-up stateroot, thus requiring a validity proof.

Do you know how oracles would work inside a roll-up? I suppose you would only be submitting an L2 tx for each update..


### 2021-01-26

**ralexstokes** 18:26
i was thinking about this some more and it is not as straightforward as i thought but it seems like you can just keep a pending list of withdrawals on L1 and then require a sequencer to incorporate the L1 withdrawals before mutating the state further. it may be tricky to define fraud proofs for this as well

**ralexstokes** 18:27
i'm not sure how zk L2s are handling this today -- you essentially have to guarantee that i as a user will be able to access proving hardware (which is not trivial)


### 2021-01-30

**ethdreamer** 18:37
Ok so... it feels like receipts, witnesses, merkle proofs, and merkle branches all the same thing..

**djrtwo** 23:05
Merkle proofs and branches are generally the same thing. I suppose a branch might jut lead to one leaf, whereas a proof could be more expansive to many leaves

**djrtwo** 23:05
Receipts are something checked into a commitment that can later be consumed

**djrtwo** 23:06
Witnesses are more general than just merkle trees

**djrtwo** 23:07
Its generally a proof against some commitment. We use witnesses when talking more abstractly about things becusse there are viable alternatives to merkle trees/proofs, e.g. polynomial commitments


### 2021-01-31

**ethdreamer** 05:05
Looks like zkSync has a withdrawal queue that you can enter with a transaction on L1. If your tx is not processed within a week by the operator, the contract changes state and lets everyone withdraw with a single L1 transaction

**davy7913** 08:35
Hey. I’m a STEM teacher who has a love for Ethereum. I would love to help any way I can with the education side of things.  Are there any problems (education) that need to be solved?

**sky.cactus** 08:49
So many.

**sky.cactus** 08:50
* Teaching people how to appropriately secure their assets.
* Teaching people how gas works (though probably best to wait until EIP-1559 launches).
* Teaching people how to secure recovery words.

**sky.cactus** 08:50
* Teaching people what it means to be ones own bank.

**davy7913** 08:51
Writing guides / videos? Or more hands on aka workshops?

**sky.cactus** 08:52
Guides/videos I think are valuable.  There is a ton of stuff already out there, but it is difficult to find *quality* content in my experience.

**davy7913** 08:52
Agreed. Most of it is written for the wrong audience

**sky.cactus** 08:53
I would like to see more stuff targeting total newbies.

**sky.cactus** 08:54
That helps them get a grasp on the basics like what it means to "be your own bank" and when it is appropriate/reasonable to choose that over a custodial solution.

**sky.cactus** 08:54
Not everyone *should* be their own bank, but also not everyone should use a custodial solution.

**davy7913** 08:54
Now that is something I could work with. Teaching Elementary kid students how to use Python is my speciality. 🙂 if I can get kids to understand something I can try helping adults 😛

**sky.cactus** 08:55
In my experience, children are *far* easier to teach than adults.  😛

**sky.cactus** 08:55
Though, maybe we should just teach the kids, and then the kids will teach the adults.  😄

**davy7913** 08:55
😛 sounds like bad experiences haha

**sky.cactus** 08:56
Perhaps some online educational content targeting 4-10 year olds on monetary policy?  😬

**davy7913** 08:56
That’s what I usually do. Kids teaching the adults. Might be a good way to go about doing it actually

**sky.cactus** 08:56
Unfortunately, at the moment Ethereum is too expensive for "kids" to use.  😢

**davy7913** 08:57
Testnet idea maybe?

**sky.cactus** 08:57
I think we would want to get some layer 2 solution out there specifically for that if we wanted to target that demographic.

**davy7913** 08:57
Or layer 2. I’ve been using loopring lately and it’s been super fun

**sky.cactus** 08:57
Yeah, testnet content could work.  Or private network.

**davy7913** 08:58
Teaching kids how to code a smart contract could be fun

**davy7913** 08:59
By kids probably middle school/ high school for that

**davy7913** 09:00
I currently use Minecraft to teach kids Python

**sky.cactus** 09:01
Are you familiar with CrypotZombies?

**davy7913** 09:01
Of course

**davy7913** 09:01
I did the tutorials last year

**davy7913** 09:01
Really fun and interactive

**sky.cactus** 09:02
If you want to teach people to code (not just use Ethereum) then there is a lot of opportunity similar to CryptoZombies I think.

**davy7913** 09:02
But something where people with no coding knowledge can also participate. Artist can design the website. Etc

**sky.cactus** 09:02
I have had a number of people express interest to me in learning to write dapps, but they aren't starting with a programming background and they get a bit stuck on CryptoZombies.

**davy7913** 09:03
Exactly!

**davy7913** 09:04
Thanks for the ideas. I’ll let them stew for a bit and come back with some proposals. Mind if I dm them to you?

**sky.cactus** 09:44
You can, though I recommend proposing them here to get more eyes.

**sky.cactus** 09:44
🤔 just realized this channel is in ETH2-RESEARCH category, I wonder why that is.

**davy7913** 09:45
Will do!  If you want me to post somewhere else just let me know 🙂

**protolambda** 14:47
Originally this whole discord server was focused on Eth2. The education channel just stuck in place. We could either move it to another category, or create an additional eth1 education channel. What do you think is better?

**sky.cactus** 14:50
I would prefer a general education channel I think.  Based on history of this channel, I don't think we need to worry about too much content to overwhelm a single shared channel.  🙂


### 2021-02-05

**bah2368** 06:11
Hey so I have a question about block withholding attacks

**bah2368** 06:11
https://eprint.iacr.org/2018/1211.pdf

**bah2368** 06:11
Someone sent me this

**bah2368** 06:12
But what stops the attacker for reconnecting over a proxy and creating new wallets with random hashrates?

**bah2368** 06:12
It seems like you can easily defeat this type of countermeasure


### 2021-02-06

**paperliss** 09:04
Can someone please explain to me is https://ethresear.ch/t/executable-beacon-chain/8271 happening for sure? Also is it happening "within the next few weeks" as the block put it realistic?

**sky.cactus** 09:23
Beacon chain is live.  Executable beacon chain is not.  Getting executable beacon chain within "the next few weeks" would require a catastrophic emergency and major re-ordering of priorities.


### 2021-02-08

**faraggi** 09:40
What would happen if the POS algo is found to be somehow corrupt in the future? or simply stops working.
Can the eth2 chain be reversed to POW? or be (temporarily?) pointed to the eth1 shard ?

(any)Where can I read more about this?

**m.kalinin** 09:40
Bringing execution to the beacon chain is the preferable approach for merging eth1 into eth2. The merge is one of the two major upgrades of the beacon chain (alongside with sharding) and definitely not something that is planned to happen within next weeks.

**m.kalinin** 09:50
If beacon chain stopped working or became corrupted it would mean that eth1 shard wouldn't be secured as well. Security properties and quality of new PoS chain are going to be highly evaluated before switching off the PoW. IMO, there is no way back to PoW once it's been turned off and the beacon chain will have to be fixed if something bad happens, though, after months of evaluation it seems to be much less realistic scenario.

**faraggi** 09:52
ah, that makes obvious sense now


### 2021-02-09

**andrius.a** 11:38
Hi, so I need some help/ ideas. I'm in final year in Bachelor of Applied Mathematics and I need to write this final paper. So I was thinking about AI (since University gives money for that and AI is kinda future topic) combinedwith Ethereum.  So  Our profesor offered me a topic about "authenticity and anonymity" in Ethereum combined with AI or machine learning. In other words I want to ask any ideas or links what would help with this topic. I guess writing in private would be better. Also profesor pointed to investigate how public key is kept in transaction, what is the format of v, r, s values in it? So I have like 4 months to do this project and I think I can do an experiment or something in that time. Maybe You guys spare some time for that? Thank u so much.

**protolambda** 15:50
<@!404008509114417154> If you want to look into anonymity I recommend you look at Nansen and Dune analytics, who are analyzing ethereum as a service. Nansen has a discord too I think. And you name reminds me of https://amberdata.io/, also an analytics platform. Regarding v,r,s: it's part of the way transactions are confirmed to be of the sender. Signature data and such. You can find these technical details in the ethereum yellow paper: https://ethereum.github.io/yellowpaper/paper.pdf


### 2021-02-11

**beyondgodlikebot7425** 09:27
Hi all, I've got a few questions that I'm hoping to find answers for:

From my understanding of the scalability problem: 
```
as a blockchain scales, the number of transactions per second a node needs to process increases which translates into increasing costs of running a node. Higher and higher costs lead to less and less participants who can afford to run a node, incentivizing them to pool together, raising the risk of centralization to unacceptable levels.
```

The understood way to avoid this is to: 
```
Keep the costs of running a node trivially small compared to a participant’s profit/income
```

What I don't understand is:
1. Is sharding just a temporary solution? Splitting a blockchain into multiple smaller blockchains, thereby reducing the costs of running a node, will only be a temporary solution as shards will inevitable scale...?
2. How does the shift to PoS help at all? The real world already shows us that when people can compound their wealth without risk (e.g. land ownership), the rich gets richer, poor gets poorer, and it tends to a pareto distribution (i.e. centralization)??
3. PoS + DeFi has been highlighted by researchers to create a chaotic feedback loop which makes the decentralization/security model very unclear... based on profit maximization, whether the rational participant stakes his coins, or loans it out via some DeFi app is purely dependent on price. This means that the amount of staked coins can fluctuate.. leading to high risk of centralization. This does not happen with PoW because it is decoupled from the price 
4. Is PoS not very suspectible to state actors covertly taking over? It seems to me that governments like the US will not conceed the domainance of the USD that lightly.. 
5. Why are we abandoning PoW? It seems to me that PoW is by far the best for decentralization?? You need to actually risk your investment (mining costs) in order to stand a chance of gaining rewards...

**sky.cactus** 10:07
(1) The design doesn't need to infinity, just to "very big".  Sharding + rollups are likely to give us many orders of magnitude improvement, which may be "big enough".

**sky.cactus** 10:08
(2) PoS isn't a scaling solution, it solves a different set of problems like finality and certain classes of attacks against the network.

**sky.cactus** 10:10
(3) The system is designed to decrease rewards as more people stake, and increase rewards as fewer people stake.  You can see a chart of this in the Staking and Rewards section of <https://launchpad.ethereum.org/>

**sky.cactus** 10:12
(4) A state actor can take over, but with PoS we can at least ensure that they will be severely punished (they lose their money) if they execute a censorship attack, and they cannot execute reorg attacks like PoW can.  Also, with PoS if the current stakers are truly evil (e.g., they halt the chain or prevent all transactions from being accepted) users can fork them and (assuming the market accepts the fork instead of the original) they'll lose their money executing the attack.  This cycle can repeat until the attacker runs out of money.  🙂

**beyondgodlikebot7425** 10:15
hi <@!301186049323958275> , thanks for answering my questions. However, from your replies its still not clear to me why the shift from PoW to PoS... you are trading strong decentralization for non-probablistic finality? but it doesn't seem to be worth it as decentralization is the raison d’être of non-permissioned blockchains...

**sky.cactus** 10:15
Speaking more personally (above are just the "facts"), the shift is from a system where we cannot punish attackers to a system where we can punish attackers.

**beyondgodlikebot7425** 10:16
compounding effects of money will inevitably lead to centralization... at least PoW has a consistent variable running cost of mining

**sky.cactus** 10:16
Also, decentralization is *not* the raison d'être of Ethereum.  Censorship resistance is.  This is an incredibly common misconception in my experience (despite all my efforts to clarify it whenever it comes up).  Decentralization is one mechanism of creating a censorship system, but it isn't a goal, just a means to a goal.

**beyondgodlikebot7425** 10:18
decentralization = incorruptibility (such as immutability and censorship resistant)
it is the only known way in existence to achieve that
how do you justify that you can achieve censorship reistance without decentralization?

**beyondgodlikebot7425** 10:20
if you do not have decentralization, i.e. one person has majority control, that is highly suspectible to external incentives overpowering the built in incentives...
say for example Tesla owned majority of ETH2, the US government can easily force them to censor certain things on their behalf

**eaoe** 11:41
does anyone know how to capture a smart contracts function call outputs using web3j

**djrtwo** 12:59
My moving the consensus participant into the protocol with PoS, it also opens up the design landscape for things like sharding. Randomly sampling PoW consensus participants is non-trivial and not really practical in many senses.

Also, PoS has better security properties than PoW under many threat models. For example, in PoW, if there is a 51% attack, that's game over (spawn camp attack) unless you change the mining algorithm which then negatively affects the good guys too. In PoS, there are attributable faults that make such an attack a one-time thing because the capital used for the attack will be burned.

**paperliss** 22:04
Is there any plan to implement Callbacks and promises into the EVM? Also please elaborate on any technical issues in doing this.


### 2021-02-12

**sky.cactus** 00:55
Can you be more specific about exactly what feature you want?  Callbacks and promises are higher level constructs that don't exist at the bytecode level for any language that I know of.

**paperliss** 02:08
I mean something that will make smart contracts like Maker and Compound not be dependant on external actors to liquidate funds

**timbeiko** 02:09
You probably want to look into Account Abstraction

**timbeiko** 02:09
https://eips.ethereum.org/EIPS/eip-2938

**sky.cactus** 02:12
Someone has to pay for transaction execution, and there is no mechanism for time based or block based triggers nor for state change triggers built into the EVM.  You can write a contract that calls a callback anytime some particular state in that contract changes if you want though.

**marcoh00** 14:08
Hello everyone! I began reading about eth2 and its protocols a few weeks ago and now everything starts to make a little more sense everyday. The most useful overview certainly was the Gasper Paper, but in the last few days I began looking at the specs and some client implementations (namely prysm and lighthouse) and noticed that there seem to be quite a few differences by now! One thing I wasn't able to understand until now is the handling of Casper FFG votes. While the Gasper paper states that votes usually occur on (EBB, Epoch) pairs, where EBB ist the epoch's first slot or any block seen right before that, the eth2 spec always uses the epoch's first block. When looking at the clients' codebases I noticed that (according to spec) everytime they generate an attestation, they include the epoch's first block root and fail when they can't look it up. Wouldn't that mean that if a proposer failed to propose a block in the first slot, the clients wouldn't be able to generate valid attestations for the whole epoch?

**marcoh00** 14:14
Oh and in general, does anyone know some good resources which document the actual differences between the papers and the specification (a little bit like bejaminion's great annotated beacon chain spec does, but for the other documents as well)? Until now I was able to find most of reasonings behind changes by git blaming certain passages of the spec and identifying the corresponding PRs or by googling and finding relevant discussions on ethresear.ch, but this turned out to be very very time consuming and not always successful. Anyway, thanks a lot for your help - and the very insightful discussions around here 🙂

**protolambda** 15:12
> epoch's first block root and fail when they can't look it up.
They should be reading it from the state. If there is no block in that slot, the state will hold a copy of the last actual block before it. That's why the Checkpoint type has both the block root and epoch number: the block root alone is not sufficient for voting purposes.

**protolambda** 15:16
Here are a few more resources:
- Alternative annotated spec, by Vitalik: https://github.com/ethereum/annotated-spec
- The old information hub, contains a lot of context, but may lag behind the very latest: https://hackmd.io/@benjaminion/eth2_info
- A recent workshop about sharding and eth1-eth2 merge, for the latest eth2 info: https://www.youtube.com/watch?v=uGeIDNEwHjs
<@!708049324495601745>

**marcoh00** 15:39
> Thanks for pointing this out, now I knew where to look. I missed that `process_slots` is called inside the attestation creation code, too in case the requested slot is greater than the `headState`'s slot. And I missed that `process_slot` actually copies the the previous block's information. And I see vitalik created an annotated version of the fork-choice's spec, I'm sure this will be very helpful as well. I will checkout the other links, too when I find some time. Thanks again 🙂


### 2021-02-17

**serondil** 12:45
could someone recommend me a good starting point for a course / tutorial chain for Ethereum in general  and Ethereum development? I came to the conclusion that I am still missing some basics. Would like to be able to get an A to Z perspective.


### 2021-02-18

**th4s_** 17:09
uhm... https://ethereum.org/ has become very good, and also https://123eth.org/ but dunno about a course or tutorial 🙂


### 2021-02-21

**andrewhong5297** 15:40
Okay I feel like I confuse myself everytime I try to understand the patricia tree and how that links to mining. I kind of get this (https://eth.wiki/fundamentals/patricia-tree), but when I look at this https://docs.ethhub.io/using-ethereum/mining/ I get confused on how the three roots get connected

**andrewhong5297** 15:41
how is state mapped to transaction and receipt if in different trees, and where do logs go 🤣

**andrewhong5297** 15:41
any help appreciated, thanks 🙂

**andrewhong5297** 15:43
also a more basic question, when people say "distributed ledger" are the referring to the whole block, or just one of the three roots?

**sky.cactus** 18:27
They aren't linked together at all.

**sky.cactus** 18:28
Logs are in the receipts.

**sky.cactus** 18:28
A distributed ledger is the general idea of a lockstep ledger with an incredibly high replication factor.


### 2021-02-26

**davegunna** 20:07
<@301186049323958275> Hi, you have mentioned Mev Geth on the stream, how do i get started on that. Saw some stuff on github is that it? Any hints appreciated 🤗

**chris2_2_2** 20:15
Is there anything that determines what # you give an eip or is it up to you. Also would it be rude of me to propose my POC EIP as a future ETH 3.0 advancement? <@!301186049323958275>

**timbeiko** 20:32
EIP # is determined by the PR against the ethereum/eips number


### 2021-02-27

**sky.cactus** 03:38
https://discord.gg/8Fnbg3FU9h is a great place to get started, that is where all of the MEV advocates hang out.

**davegunna** 04:39
<@301186049323958275> thank you! 🥳

**andrius.a** 14:25
Hi, can anyone give some pointers or show some good articles about ethereum traceability problem, I tried to google but so far it's only more questions

**sky.cactus** 14:26
What is Ethereum's Traceability Problem?

**sky.cactus** 14:27
Do you mean the lake of transaction privacy?

**andrius.a** 14:27
I will write about traceability and protection so I just look for info

**andrius.a** 14:27
ways to trace and ways to protects from tracing and so on

**sky.cactus** 14:28
What do you mean by "tracing"?  Do you mean identifying where ETH came from when looking at a particular account?

**andrius.a** 14:31
yeah, like location of origins and how much money comes and gets out

**andrius.a** 14:33
You know, in some cases if You buy something You contact bank to give You e- money and after that it's confirmations and so on. So I guess I will read about wallet step in eth anyway but I might need more ideas.

**sky.cactus** 14:36
Ethereum simply doesn't offer any transaction privacy.  That is pretty much the whole story.  🙂

**andrius.a** 14:39
ok, thanks, I will think about what prof. had in mind by saying 'You should write about traceability in Ethereum' 😄

**sky.cactus** 14:41
Maybe they were suggesting you look into tools to break traceability on Ethereum like Tornado.cash?

**andrius.a** 15:04
Yeah, I kinda found this https://cryptoticker.io/en/ethereum-transactions-traceable/

**andrius.a** 15:04
I asume this is what he had in mind

**andrius.a** 15:06
But I still will have to talk more with him and check. He also said, I can cover entire protection protocol with this topic so I guess it's not a big trouble.

**sky.cactus** 15:15
Ethereum is fully traceable (other than Tornado.cash).  It is sometimes a bit challenging to trace, but significantly easier to trace than Bitcoin.


### 2021-02-28

**andrius.a** 12:08
Ok, looks like he wanted for me to check safty protocols and for traceability part to check for ways to find cheating (like 'money laundering', not sure if that's the term in english). I guess I can add AI part to this and make kinda nice project. Thanks for help 🙂


### 2021-03-03

**andrius.a** 08:03
Hi, if You have ideas about tracking down manipulations or articles, that would help a lot. I think I might use dataset gathered by XBlock to make work faster.

**zkfloof** 22:20
is it possible to have 2 EVMS? maybe one thats backward compatible and one thats bleeding edge

**zkfloof** 23:16
just realized it makes more sense to do that on layer 2 now


### 2021-03-04

**lightclient** 01:46
<@!387536747476549632>, not sure i fully understand the question. If you use optimism then you only have control over the vm semantics (call structure, account properties, etc), at the instruction-level it will always execute according to the current version of mainnet. If you implement a full evm in evm interpreter then yes, you have complete flexibility - even at the instruction level.

**zkfloof** 01:55
yeah thats the lines along which i was thinking ie. execution is moving offchain and mainchain used for data.. if we're going in that direction anyway..

**zkfloof** 02:04
is it really evm inside evm or just evm <-> evm

**zkfloof** 02:05
sorry my understanding is poor, will read more first

**sky.cactus** 03:55
I believe zkRollups will allow layer 2 solutions to run against different VMs than layer1?

**sky.cactus** 03:56
But those VMs have a lot of constraints (not a bad thing).

**davegunna** 19:18
Guys, what’s the best source to learn everything the eth, architecture & including coding part

**sky.cactus** 19:28
Depends on your starting point I suspect.

**dkdkdkdkdkdk** 20:32
I've been trying to learn about eth for a month now and I feel like the more I read the less I know

**davegunna** 22:25
<@301186049323958275> I have a tech background i work in Data & Analytics, not a programmer tho

**davegunna** 22:26
i’ve worked in Tech for 15 years


### 2021-03-05

**andrius.a** 10:14
<@!700069341047291924> maybe try https://ethereum.github.io/yellowpaper/paper.pdf but I know just basics so hard to say

**andrius.a** 10:16
And this covers basic info with examples https://ethereum.org/en/eth2/


### 2021-03-06

**davegunna** 09:27
<@404008509114417154> Thanks

**.muradon** 18:08
best way for a php developer as myself to dive into blockchain programming? especially on the ethereum network?

**davegunna** 19:24
I will start with eth...org official documentation

**sky.cactus** 21:47
My first recommendation is to learn a language besides PHP.  Shouldn't be too hard, but worth it as PHP is not particularly good at doing any kind of security critical engineering and there are basically no integrations with PHP.

**sky.cactus** 21:47
If you want to write contracts, then Solidity.  For applications, TypeScript.  For clients, Rust, Go, C#, Java.

**.muradon** 21:50
I'm not even sure still what aspect is more interesting to me - contracts, apps or clients.. Is there any general tutorial that will at least point me to the right references?

**.muradon** 21:50
I mean, when you say clients - what exactly do u mean? Clients for me are basically frontend apps that interact with the backend in some way

**.muradon** 21:51
I guess the approach is somewhat different when talking about ethereum, or about blockchain, in general..

**sky.cactus** 21:51
You can think of clients as the "backend" and webapps as the "frontend".


### 2021-03-07

**mala8105** 15:15
Do we use “client” “miner” “validator” and “node” interchangeably, aside from the POS/POW distinction?

**mala8105** 15:17
Also, I’d love to connect with a project that needs some eng bandwidth - I’m best in C++, Python and React, but fair enough with Go and Java.

**sky.cactus** 16:01
Yes-ish.


### 2021-03-08

**racarr.** 08:29
Hi all, I am a single computer OS developer humbled by your world computer. I've been studying Ether 2.0 sharding, and trying to evaluate the challenges in Ether scaling to provide a service like Twitter as a dapp. Just as a curiosity to myself about where the direction of computer science is going (free software developer frustrated by takeover of centralized services, excited to see if the tide is really turning). Anyway what I noticed is that many of the issues in sharding were essentially much easier in a reduced model (e.g. no arbitrary contract execution, just a few operations built in to the protocol). Likewise state management seems much easier if all your state is associated with a few semantically meaningful buckets (can impose state expiry on tweets that run out of gas from likes, etc...). While ether can always make progress here and much of this can be implemented in contracts on ether, a more specialized blockchain could always scale more efficiently in its domain. Computer Science has always featured squeezing out performance by specializing, and so I guess it will continue too. In particular block chains which aren't trying to achieve solve finance levels of accuracy may have a lot more freedom. I know people are thinking about linking other blockchains to ether via oracles, etc...but I am wondering if anyone is thinking of this as closer to a built in feature of ether? e.g. "Shard per dapp, and the shard can play by house rules". I think this would effectively mean: Ether is easily "forkable", it's easy to scale down a fork (it seems 2.0 doesn't scale down well/easily unless im misunderstanding), it's easy to link this forks native token to a contract on the main chain. What other solutions are people considering? I don't see us building all the dapps the world needs in 64 shards but I also don't want the world writing the basic block chain protocol and infrastructure code over and over. Anyway, hope it's not too much misinformed rambling 🙂 Thanks

**paperliss** 23:15
I know its kind of late for this but I feel like we should consider decreasing the block reward in Berlin considering both ethash asic's and GPU's are sold out everywhere

**ajsutton** 23:19
Far too late - Berlin has gone out in client releases. 🙂 The current increase in hash rate is driven largely by the spike in ETH price and the high transaction fees.  Both are highly variable so most of the time you just let them play out rather than trying to constantly adjust the block reward to get the perfect level.  1559 in London will significantly reduce the volatility of rewards from tx fees because of the burning mechanism.  That's also a good reason not to reduce the block reward since payments to miners will already be dropping as part of London.

**ryanleeschneider** 23:45
Please contact Infura support via https://community.infura.io/c/questions/6 this Discord is for on-going Ethereum research and development not for product support.  Thanks!


### 2021-03-10

**viking8870** 16:33
What do you think are further seminal articles sorting concepts like ETH2, rollups, plasma, channels, sidechains.. i.e. all things supporting ETH scalability but not necessary on base layer.
Example:
https://ethereum-magicians.org/t/a-rollup-centric-ethereum-roadmap/4698


### 2021-03-11

**thehacktivist** 17:01
<@!542953954473148427> https://ethereum.org/en/eth2/


### 2021-03-12

**redzeno** 13:02
Hey Guys, bit of a novice question. Will ETH validator PoS requirements ever be reduced from 32ETH? If not will there be a way to trustlessly stake less than 32ETH ?

**pietjepuk** 13:20
> Will ETH validator PoS requirements ever be reduced from 32ETH
Probably not for the foreseeable future

> If not will there be a way to trustlessly stake less than 32ETH ?
That is definitely the idea yes! Some functionality needed for that was recently merged to the spec, but there's still more work to be done.

**chris2_2_2** 23:03
Rocketpool allows for mini pools where you stake 16 eth and 16 eth comes from them in trust.


### 2021-03-14

**evanvanness** 02:09
It's hard for me to consider your idea without prejudice when you sum up the Ethereum community's opposition to onchain governance with "i know Vitalik has spoken negatively...."

**fliguy.eth** 02:15
its because that is what is put out by other alt coins and bitcoin maximilists, that Vitalik makes the decisions and everyone follows, even though this is not the case,  its the perception, recently Dan Held put out a video saying this was the difference between Bitcoin and Ethereum.

**evanvanness** 02:41
Solution: don't listen to those who spread misinformation

**paperliss** 03:35
I don't feel like I did that. I addressed the con's listed on the document I linked to. Regardless I will do more research on the issue. If I am misunderstanding the arguments surrounding this issue, please feel free to direct me to some resources where I can further educate myself

**paperliss** 03:48
Also, it probability was a mistake bringing up Vitalik in my post. I'm fully aware he doesn't have the power over the Ethereum network that bitcoin maximalists think he does. I posted this to point out that on-chain governance could be the solution to some of the technical issues surrounding the merge, but then it kind of turned into a rant about on-chain governance more generally.

**sky.cactus** 03:55
There is no functional off chain governance in Ethereum either.  Client developers write code.  Users choose whether to run the code or not.

**sky.cactus** 03:56
The value of ETH is an indicator of Ethereum's long term value proposition and doesn't drive decisions.

**sky.cactus** 03:57
It is possible that the right decisions for Ethereum include some that decrease the value of ETH, and that is okay if it means Ethereum is more successful (fulfills the needs of users better) long term.

**paperliss** 07:36
I have taken the time to read https://medium.com/@Vlad_Zamfir/against-on-chain-governance-a4ceacd040ca and https://vitalik.ca/general/2017/12/17/voting.html and I have changed my mind about on-chain governance in general, but I'm still willing to stand by a more watered-down version of the point I was trying to make. An on-chain vote could be helpful to validate the state of eth1 on eth2 at the point of the merge if no other solution is found.

**ajsutton** 07:38
There is already a voting process in the beacon chain to agree on the eth1 chain to recognise.  I wouldn't call that on-chain governance, that's just cross chain consensus - same as both eth1 and eth2 have technical means to reach consensus on the canonical chain.

**sky.cactus** 07:38
Specifically, it works reasonably well when it doesn't really matter what choice is made, only that everyone agrees.

**sky.cactus** 07:39
Such as when deciding which block is head, given two competing head blocks, it is most important that we choose one of them (and quickly) and less important *which one* is chosen.


### 2021-03-17

**underbasic** 19:21
So I didn't know where to post this but I have a question. Is there a way to "burn" a wallet address and make it provable. Maybe some kind of contract or similar or is it just impossible?

**pietjepuk** 20:50
I think most people just transfer to 0x000...to burn ETH/tokens. Proving you got rid of a private key is not possible. You could just make the private key public on the chain itself or the internet, that'd effectively render it useless.

**underbasic** 20:56
yeah the problem is more, there is a wallet address that can trigger a contract, but you want to prove that you could no longer trigger that contract

**underbasic** 20:58
I don't think there is a provable trustless way of doing it, not that I can think of

**pietjepuk** 21:11
I'd assume that, if such a setup were desirable, it should be possible for those that can trigger the contract to also be able to relinquish that position by triggering the contract (using a different function).

**jgm** 21:13
The way you would do this is by having the smart contract have an address variable that defines who can trigger the contract (or change the variable).  If you want to destroy that functionality then set the variable to `0x00`

**underbasic** 21:13
let me explain fully, there was this really old contract that was forgotten (moon cats not sure if you have heard of it) anyway, recently rediscovered. the problem is there is a function to release some "special tokens" on it, and the devs are like "look it was long dead, we are happy not to release them" but how could you actually destroy the ability to do it?

**underbasic** 21:13
yes if you were writing the contract today, but the contract has been written

**underbasic** 21:14
in 2017

**jgm** 21:14
In that case there is nothing you can do.  The devs hold the key, they can mint (or whatever) if they so desire.

**underbasic** 21:14
as I said, I am not sure anything can be done, but was just canvasing the bigger brains than mine in here to see if there were any ideas

**underbasic** 21:15
yeah, they want to "give it up" but.. they also don't know if there is a way to prove it

**underbasic** 21:15
i mean they can say "we have destroyed it" but in a trustless system that requires trust 😦

**jgm** 21:16
If the number of special tokens are limited they could burn the tokens by sending them to `0x00`


### 2021-03-18

**edson.eth** 06:58
Where's the best place to figure out how to develop this? https://ethresear.ch/t/native-dapps-with-deep-linking/8950

**paperliss** 23:55
I'm not sure what kind of a response I'm hoping to get from this, but I figured someone in this chat would likely have some helpful advice. I'm very interested in blockchain technology and would like to have a career in it. However, I find there is quite a lot of things to know in this space, and I sometimes find it hard to know where I should be focusing my energy or even what my end goal should be (front end dev, solidity dev, something else).

My current skills/ Knowledge (Intermediate understanding):
    Javascript
    Python 
    C++
    Complexity Analisys 
    Data Structers
    Algorithems
    Consepts related to blockchain:
        Hashing Algorithems
        Private key / Public key cryptography (surface level)
        Consensus (PoW, PoS)
        Governance (Hard forks vs Soft foks vs On-Chain)
        Smart Contracts (Solidity)
        Terminology (Blocks, Transactions, Roll-ups, 
Composability, etc.)

Things I'm interested in learning:
    Rust
    Web Assembly 
    Machine Learning 
    ZKproofs
    React
    More about:
        Eth2 Consensus
        Smart Contract development
        Web3
        EVM / Ewasm

About me:
I was enrolled in university studying computer science until (among other reasons) I realized how old the curriculum I was learning was, so, at the start of the pandemic, I decided to advance my education through online educational resources instead. I had become very interested in the space (Ethereum in particular) starting in 2017. I have recently been reading articles, GitHub conversations, and listings to core dev meetings on youtube to understand everything that's going on.

Any advice / Educational resources would be appreciated!

**ralexstokes** 23:59
not sure if this immediately aligns bc it is fairly open-ended but have you considered something along these lines?

**ralexstokes** 23:59
https://notes.ethereum.org/@lsankar/security-rfp


### 2021-03-19

**ralexstokes** 00:00
if you scoped down a project to appropriate size you would definitely learn a lot about how all this stuff works 🙂

**andrewhong5297** 02:07
I've been trying to find a good explainer of bonsai tries, does it affect blocksize? or just queries?

**radekkapka** 11:21
Hi there. From my personal experience my only advice is to find a blockchain open-source project that you're interested in and start contributing.

**radekkapka** 11:22
And learn on the go

**radekkapka** 11:22
As you said, there is so much theory out there, you'll never be able to catch up with all of it

**radekkapka** 11:22
You just need to pick something and start making the world a ~~better~~newer place 😉

**timbeiko** 17:36
<@!403707149043105803>

**_shemnon** 17:43
I should have a better explainer up, but i've been heads down getting it at least full loop, then other issues got in the way.  It impacts disk storage size.  No intermediate hashes outside the current block are stored and we use rollback logs to work with re-orgs.  These rollback logs have the potential to drive witness style trace executions (without the actual, you know, witness proof) but the besu team is still finishing that part of the project before the db format is finalized.

**_shemnon** 17:44
The disc impacts are >10x total size for a full sync, much less for an initial fast sync.  Disc growth rates are much more sustainable than besu's old full-forest technique.

**timbeiko** 17:44
cc: <@!494908382889639977>

**_shemnon** 17:46
There is also a 30% or so performance increase at mainnet scale for block processing.  Not the original design intent but to a degree an expected improvement as a side effect of disc storage size and table partitioning.

**andrewhong5297** 17:54
Oh wow thats nice

**andrewhong5297** 17:55
Thanks <@403707149043105803>!


### 2021-03-24

**paperliss** 21:43
is the merge going to effect TPS?


### 2021-03-25

**m.kalinin** 04:36
The merge or consensus upgrade (from PoW to PoS) should not affect TPS by itself. But, in perspective, it provides native access to the data availability layer (i.e. shards) which is important for rollups that are about to significantly increase TPS.

**paperliss** 23:39
I have recently found out that there is a validator limit in eth2, which initially felt like an odd design decision considering total network issuance increases as the number of validators do. My thought process being we increase issuance as the validator count goes up because we want more of them, but then we also impose a hard limit? So I read https://github.com/ethereum/research/blob/master/papers/discouragement/discouragement.pdf, which explains that the network issuance increase discourages a "discouragement attack". Then I tried to find a resource that explained the hard limit, but the best I could do was a statement in https://blog.ethereum.org/2020/03/27/sharding-consensus/ that suggests that the eth2 consensus algorithm is not constant time with respect to validator count (O(n) I would assume).

I still have a few questions. Are there factors I have not considered in either of the design decisions mentioned above? If the number of validators reaches its limit and more want to join, who gets left out? Could a validator hard limit be used as a centralization vector? In the event of a "discouragement attack" could we not just fork away the attacker's eth?

**ajsutton** 23:44
The limit on the number of validators is currently 1,099,511,627,776 and I don't think there's enough ETH in existence to actually reach that.  You are right that the consensus process is not constant time or resources in the number of validators (network bandwidth and CPU are both issues as the number of validators increase).  There's a proposal from Vitalik somewhere to provide a much lower cap on the number of active validator and validators would be randomly cycled between active and dormant if that cap is exceeded.


### 2021-03-26

**paperliss** 00:31
Can you please link me to this EIP? particularly after your comment I don't understand why we would want to limit the validator count.

**ajsutton** 00:35
I don't have the link at the moment - it's just a proposal from <@!273808422753796097> at the moment and not currently scheduled for a hard fork because the limits it was planning to be applied can't be reached for quite a while due to the limits on how fast the validator set changes.

It's likely to be required at some point because as I mentioned, the CPU and network bandwidth requirements continue to increase as the number of validators increase.  Without a reasonable limit on the number of active validators the resources required to be a validator will become too great and lead to centralisation and instability of the chain.

**.vbuterin** 00:36
This is my latest proposal

**.vbuterin** 00:36
https://notes.ethereum.org/@vbuterin/validator_rotation_proposal

**paperliss** 01:50
maybe I should finish looking through the eth2.0-specs repo before asking these kinds of questions, as I don't 100% understand
return set(
            active_validators[compute_shuffled_index(i, validator_count, seed)]
            for i in range(len(excess_validators // ROTATION_RATE))
        )
in "get_slept_validators" but am I incorrect in thinking that the "slept" validators are chosen randomly?

**.vbuterin** 02:01
Yes they are

**paperliss** 02:56
Why not have the validator incentive be lowered sometime before the validator count becomes an issue and letting validators self-select? Ether way past some validator number, the yield is going to decrease whether it be from lowering total issuance or forcing some validators to sit out for an Epoch. Generally, I prefer the idea of working these kinds of problems out with economics rather than a hard cap

**pietjepuk** 02:59
It's not really a hard cap in the sense that you're thinking of. Validators can still enter, but they'll just have an additional state of "sleeping"

**ajsutton** 03:00
Same effect really as the way you get fewer and fewer block proposals as more validators enter.

**ajsutton** 03:00
Now you just aren't guaranteed an attestation slot each epoch either.

**paperliss** 03:06
I don't see a mechanism by which a validator can become active again. would a validator need to un-stake then re-stake their eth?

**ajsutton** 03:10
No the set of "sleeping" validators is rotated randomly periodically.

**paperliss** 03:16
generally, the idea of increasing issuance for every new validator that comes online right up until the point where we need to limit it feels wrong to me

**paperliss** 03:22
Although I understand the "status quo" point of view

**ajsutton** 03:26
I think this is just an argument for simplicity.  The rewards to validators drop as the number of validators increases so there's already reduced incentive for new validators to join.  Theoretically that could tail off further as the limit is reached but its unnecessary complexity.  The aim is that the limit would be able to be increased as hardware and client implementations advance to be able to handle it.  Keeping that limit independent of the issuance rate makes such changes a lot simpler.

And, it's just a proposal if we need it.  Last time it was discussed it was decided we didn't need it so its not currently scheduled for implementation.


### 2021-03-27

**etaipo** 08:10
is ETH.Build still a good tool for learning, or is it outdated?

**protolambda** 09:19
<@!243164460636700672> If you want to learn about development on the application layer of ethereum then eth.build should be a great start. If you want to get more in-depth after that, I'd recommend to look at tooling such as Remix (online solidity IDE) and Hardhat (dapp dev environment). This server is mostly focused on protocol engineering however, so maybe try the r/ethdev subreddit or other dapp-focused discords if you're looking to get into dapp development.

**etaipo** 10:26
ok I'll take a look into those. thanks

**.vbuterin** 13:45
I think my main worry with that approach is that it would make it too easy for some wealthy participants to put a lot of their ETH in and force everyone else out


### 2021-03-29

**redigaffi** 08:43
Hello guys, not sure if this is the correct place, but how can I develop an android app with metamask and web3?

**redigaffi** 08:43
If I want my android app to interact with a smart contract I would need something like metamask on android, but metamask is only for browser

**zkfloof** 08:56
<@!248919883155243008> this discord is mostly R&D focused but a good place to ask would be the CryptoDevs discord: https://discord.gg/5W5tVb3

**redigaffi** 09:27
ty for the info

**protolambda** 17:38
Some resources that may help:
- lots of community docs: https://docs.ethhub.io/
- about dapps: https://ethereum.org/en/dapps/
- eth1 protocol core, state representation: https://dzone.com/articles/ethereum-yellow-paper-walkthrough-27
- https://eips.ethereum.org/EIPS/eip-20
- eth2.info
- eth2.news
- https://benjaminion.xyz/eth2-annotated-spec/
- https://github.com/ethereum/eth2.0-specs

**protolambda** 17:38
<@!821008587924176917>

**tinaslt** 17:40
Thanks a lot👍 🙏


### 2021-04-04

**paperliss** 02:30
Is it possible to have a zk-STARK that verifies zk-STARKs?

**sky.cactus** 03:00
May get a better answer in <#800773302213279784> .


### 2021-04-05

**zkfloof** 00:21
is it possible to hand over the private keys of an account onto the control of another account?

**zkfloof** 00:21
for example when users move their funds onto a new address but want to keep control of all of their previous addresses

**zkfloof** 00:22
would be nice not to have to store private keys for all your historical accounts but just pass on control to your latest active account

**zkfloof** 00:23
would eip3071 make something like this possible for non smart contract accounts?

**halfinney.** 03:22
can someone tell me if Filecoin has the same existing spec for 1559 in prod?

**ajsutton** 03:23
Same mechanics but not the same spec because the 1559 spec is necessarily about how to fit those mechanics into Ethereum

**halfinney.** 03:25
thanks <@340345049063882753>!

**sky.cactus** 10:22
It is for 3074.  This is actually a great use case that you should mention in <#718596092828057631>!

**sky.cactus** 10:23
Well, it *sort of* is possible.  Before you burn your private key you can sign over full control to a contract, and then that contract's owner could be your new keys.  When you burn your new keys (to rotate them again), you would change ownership of the contract to your new keys and then do a 3074 transaction to give total power to the root contract again.

**mightypenguin** 17:13
Aren't these validator payment methods equal though?
A) Validator active all the time making 0.8 ETH per year.
B)  Validator sleeping 20% of the time with a reward of 1.0ETH per year. (Effectively 0.8ETH/year)

Scenario A) is much easier to reason about (I know I will always make .00xxxxx ETH per day per validator).
While B) has more payment jank. So it's less "home" user friendly.
Or am I missing something?

**.vbuterin** 17:58
The difference is that in case A, if you perform poorly, 20% of the time you still get the maximum reward


### 2021-04-10

**andrius.a** 09:43
Hi guys, maybe someone know scam rates in Eth or any "legendary" Eth scams? I'm writing a work about scam traceability in Eth and I guess all unique scams and stats would help. Thank You for help...


### 2021-04-29

**timhc22** 16:08
hey is this the best place to ask a question about indexing for Ethereum, or is this space for speaking about how to educate others into the ecosystem? (Shame Discord doesn't include description text for channels)

**sky.cactus** 23:12
This channel is more for discussing how to go about educating people on how Ethereum works.


### 2021-05-01

**eris1913** 08:56
Any projects working on educational tools, I'd be happy to contribute. Working on my own resource atm and currently seeking out other projects to contribute to as well.


### 2021-05-02

**manasbrahmarshiparashuramajankha** 01:18
Hey guys, im wondering what read and write speeds would be optimum for future proofing a external ssd drive


### 2021-05-04

**redzeno** 18:05
Im on the goerli test-net but failing to hold any peers. I keep getting "retrieved hash chain is invalid: block in the future". Any recommendations for firewall settings as im guessing thats the issue?

**protolambda** 19:00
It sounds like your system clock is set wrong, doesn't sound like a networking issue


### 2021-05-05

**manasbrahmarshiparashuramajankha** 15:01
in the future for people that are staking ethereum where will the ethereum rewards come from? im assuming for the time being they are comming from the 3 million ether that hasnt yet been mined/validated. what happens when that runs out or is close to running out

**pietjepuk** 15:02
Why are you double posting?

**manasbrahmarshiparashuramajankha** 15:02
cause you were bullying me in eth2

**pietjepuk** 15:03
🤷‍♂️

**manasbrahmarshiparashuramajankha** 16:55
im an idiot


### 2021-05-12

**andrewhong5297** 11:37
does anyone know if there's a history of Ethereum wallets somewhere? i.e. how different standards for wallet products evolved since the first few years? I'm trying to put together the order in which these features were/will be built up into wallet products. Thanks!

**3xmd1559sporebraytondingo** 11:42
Chapter 5 of Mastering Ethereum is about wallets, but it seems to be a decent overview rather than an account of history.

**andrewhong5297** 11:46
very helpful start, thank you!

**pipermerriam** 22:58
This discord server is not the place to get the type of  support your posts are asking for. This discord is focused on protocol development.


### 2021-05-13

**timhc22** 14:37
<@!364458974906548225> I've still not been able to quantify exactly what the purpose of this specific channel is, any thoughts on what an appropriate post for this specific channel would be?

**timhc22** 14:38
say, for example, I was meant to be writing some 'technical content', aimed at explaining ethereum in an easier-to-understand way, would this be a good space for questions about that?

**pipermerriam** 14:38
Education efforts focused outward.  Topics related to informing people about protocol changes or teaching people about the protocol itself.

**pipermerriam** 14:39
Yes, if you wrote up an educational piece and wanted to get some 👀 on it for review/correctness/whatever this would be a great place for that

**pipermerriam** 14:40
<@!767574621229678622> is working on an educational website for SSZ, I'll take this as a moment to embarrass him a little, this would be a good channel for him to make his work known and get feedback on it.

**timhc22** 14:43
without wanting to cause any unnecessary arguments, if <@!478336955378171927> had been asked by an investor: "I don't understand Ethereum, I want to invest to give my money to help grow the protocol, but I don't quite understand where my ROI will come from", as this is not the place for support posts (but that is focussed on educating people outside of the ethereum space), where would be a better place to ask a question like that?

**timhc22** 14:43
I look forward to seeing <@!767574621229678622> 's site, what does SSZ stand for by the way?

**timhc22** 14:45
(without wanting to embarrass myself with my lack of knowledge here)

**sky.cactus** 14:45
I would start with the Ethereum website.  It has links out to other places that help explain things.

**protolambda** 14:50
Simple SerialiZe https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md

**pipermerriam** 14:51
Roughly what Micah said.  I typically don't actually know where the best place for people to ask these types of questions is, but it isn't this server.  I get that it's unfortunate.  I'd like to help everyone but I have to be somewhat aggressively strategic with my time (and with everyone else's time on this server).  For example, people regularly email me asking me questions about open source projects that I've written.  I always make them post their question publicly in something like a Github issue because it's not feasible for me to do 1:1 support like that.  It's not feasible for "us" to do individual end-user support that isn't directly tangible to advancing the protocol in this discord.

**timhc22** 14:52
perfect answer

**timhc22** 14:54
ah so it is just a function (opcode?) in Eth2.0 for converting to a stream of bytes?

**pipermerriam** 14:54
For example, I'll drop this in here.  I think it's on topic 😬  

https://blog.ethereum.org/2021/05/13/core-dev-apprenticeship/

If anyone wants to tweet or otherwise help promote that I'd appreciate the help spreading awareness

**pipermerriam** 14:55
No, independent of the EVM.  It's a serialization scheme (like CBOR, protobuf, etc)

**timhc22** 14:55
I was having a chat with someone the other day about the accountability structure within the core dev team, EIPs first go through a peripheral team before hitting the core devs is that correct?

**timhc22** 14:57
I guess someone would become a peripheral dev before becoming a core dev? (sorry if that is not at all the language you are using over there)

**sky.cactus** 14:57
If by "peripheral team" you mean "the EIP editors" which is really just a lone madman, then yes.

**timhc22** 14:58
oh there is only one?

**sky.cactus** 14:58
Also, yes, if you are interested in doing EIP editing you are welcome to join!

**sky.cactus** 14:58
Technically there are several, but there is one who does most of the editing.

**sky.cactus** 14:59
https://discord.gg/QZ9sgXuc to get more information on how to participate in EIP editing.

**timhc22** 15:00
<@!301186049323958275> you really are the best person to know who to talk to about where everything is! thanks for pointing me to where I should submit a pull request previously!

**timhc22** 15:04
which would be the best channel over there for talking about developing some sort of flow for translating enterprise level feedback into protocol development proposals? (or maybe that isn't the right server for that)

**timhc22** 15:05
didn't it start out as a qt wallet, I know bitcoin had one

**timhc22** 15:05
ah no it wasn't sorry https://ethereum.stackexchange.com/questions/29751/qt-wallet-equivalent-in-ethereum

**timhc22** 15:06
this might be a good link for you though if you didn't find anything <@!494908382889639977> (check releases by clicking the 'here' link)

**timhc22** 15:10
the <#595721451651465227> channel could be a good place for more general questions like this

**andrewhong5297** 15:22
Thank you for this! I went down the eip rabbithole with metamasks documentation since they did a pretty good job of linking the history from their start date. Don't know as much from pre hd wallet so this is a good start :)

**timhc22** 15:41
I remember downloading the whole Ethereum blockchain back in 2014, you could check this one too: https://geth.ethereum.org/

**trent_vanepps** 15:48
any protocol "feedback" would all end up flowing through the EIP or ERC process regardless, but a lot of discussions start on https://ethereum-magicians.org/

**trent_vanepps** 15:49
Micah is talking about himself here 😉

**timhc22** 16:07
Useful to know thanks

**timhc22** 16:08
just quickly going back to the history of Ethereum, was Ethereum 'Ethercoin' before Ethereum? (the ETC now being Ethereum classic obviously)..

**timhc22** 16:08
[attachment: Screenshot_2015-07-03-22-18-46.png]

**timhc22** 16:08
don't look too hard at the price of Doge

**timhc22** 16:08
(#25 for Ethercoin)

**timhc22** 16:14
(I'm hoping 'History' falls under 'Education' in regards to this 😉)

**trent_vanepps** 16:20
https://twitter.com/trent_vanepps/status/1392877013157961732?s=20

**timhc22** 16:23
retweeted and shared in a few groups

**trent_vanepps** 16:23
awesome, thanks!

**scottypoi** 16:44
Working on getting a rough version deployed, at which point I hope those of you who know more than I can swoop in and help.  I am a newcomer to Ethereum, and programming in general, so this is my attempt to contribute something to get my foot in the door.

**timhc22** 16:44
if you need any help with deploying the site <@!767574621229678622>, I'd be more than happy to help if everyone else has too much on their plate

**timhc22** 16:47
(I also need to get my foot in the door 😉 )

**timhc22** 16:48
(feel free to dm me)

**trent_vanepps** 16:50
love to see this initiative, as well as new people!

**trent_vanepps** 16:51
what's your background? maybe a good fit for Piper's apprenticeship?

**timhc22** 16:53
I'm more a website developer, although I'm focussing mainly on being the bridge between techies and non techies at the moment, so kinda more like technical content writing (a translator)

**timhc22** 16:54
although I've done a fair amount of coding too: https://github.com/timhc22

**timhc22** 16:55
(I also help run the Ethereum community in London, we are finally able to start having meetings again 🎉)

**trent_vanepps** 17:27
maybe you'd be interested in contributing to https://ethmerge.com/

**timhc22** 18:23
Maybe this is one you could contribute to as well <@!478336955378171927>: https://github.com/InsideTheSim/ethmerge.com-content/pull/44

**timhc22** 18:24
(assuming you found an answer to what you were looking for)

**timhc22** 18:46
Done (i.e have made suggestions based on the current issues)! https://github.com/InsideTheSim/ethmerge.com-content/pull/43/files/aa6cdc4ad2aadbbc479512387181ea62515836b7#

Learnt a few things in there too which I didn't quite realise as differences between PoW and PoS, looks like a very informative site.

**timhc22** 18:47
For anyone who knows, would this be a decent way to articulate the drawbacks of attacking a PoS network? I'm not completely sure I captured the essence quite well enough:

"In PoS, if caught, an attacker's attack power is reduced by a percentage of their total stake after each unsuccessful attack attempt. As the staked amount gets lower, so does the voting power".


### 2021-05-14

**colin1509x3305** 07:00
Hello, sorry to ask one question. I came across this sentence "when you run a full node on Bitcoin, you can sync all the way from the genesis block (first block ever mined) to today's latest transaction. With Ethereum, you can only sync up to the latest three months. So if you've been disconnected from the Ethereum network for more than three months, the only way to sync up is to ask a few semi-trusted sources what the current state is and accept it as an assumption." Is this statement "with Ethereum, you can only sync up to the latest three months" correct? I thought when a new node comes into Ethereum network, it can sync from the genesis block to the latest block.

**colin1509x3305** 07:03
Source: the last paragraph from this article https://michaelmcguiness.com/essays/why-eth-will-win-store-of-value

**sky.cactus** 07:57
It can, source is wrong.

**colin1509x3305** 09:57
Thanks <@!301186049323958275> how about Eth2 nodes?

**colin1509x3305** 10:20
And the author thanks Justin Drake (Eth2 researcher) for "reading the draft of this article" 😅 So I'm curious about the correctness of this part.

**pietjepuk** 14:19
They're probably referring to the weak subjectivity period (/long range attacks) . Also, having been offline for more than 3 months on Bitcoin in the past (a looong time ago), I very much still needed to ask a semi-trusted source (or multiple, if you include block explorers) for whatever the latest version of the Bitcoin client/protocol was. That is why I think it doesn't really matter overall.

So I would say that, yes, you can sync from genesis for both protocols. Assuming will never be any upgrades to the protocol and you never have to update you client _ever_, you could argue that that is more secure against long-range attacks (you only have to trust your source once). In the real world though, we tend to have to upgrade software (for whatever reason), so there's always a recurring element of trust.

**timhc22** 14:19
It is full nodes which sync the whole chain right? But just validators which do the last 3 months?

**timhc22** 14:21
Also, for anyone interested in digging further into zero knowledge, the team over at zero knowledge podcast has an event coming up. Definitely interesting if you are looking into scaling and privacy:

https://hopin.com/events/zksessions-the-zk-languages-showdown

**timhc22** 14:21
<@801024474442235925> *


### 2021-05-15

**andrewhong5297** 12:04
Finished my deep dive through these kinds of links, metamask and other wallet repo history proved to be very helpful too. Wrote an analysis article if anyone else might be interested https://twitter.com/andrewhong5297/status/1393529973126860801?s=19

**timhc22** 13:08
Are you working at Consensys <@494908382889639977> ?

**andrewhong5297** 13:10
Yeah!

**timhc22** 13:12
I have had a quick skim of the article, I'll read in more detail at some point soon, but (from reading the article), and from some other conversations recently, it seems that web3 is really starting to get to a stage where UX and UI are coming to the forefront, would you agree?

**timhc22** 13:15
Quote from a talk yesterday, Ian Lee (IDEO Co-Lab Ventures) on 'Hero moments' being REALLY important, but that it needs to be simple (i.e. good UX/UI) to get there:

* setting up meta mask
* buying first NFT
* joining and then voting in your first NFT DAO
* etc

**andrewhong5297** 13:18
Completely agree! So much so that I've started taking UX design courses on the side since engineering alone doesn't cut it anymore.

**andrewhong5297** 13:19
There are so many disparate user flows that it is really hard to design and educate for, on top of engineering for. It isn't just engineering a product that works through one dapp flow, it needs to work with all the possible flows in the ecosystem.

**timhc22** 13:23
one of the big ones is ENS in my opinion, I've spoken a few times with the team about it, and they are aware of what is needed, but currently there are 2 steps for getting an ENS domain: setting the record, and then separately setting the reverse record.

If these were consolidated into one flow (and even better, if everyone could be given one for free, #impossible?) then I personally think it would solve a huge part of the onboarding process to Web3. I don't want to assert this too hard though because, the Ethereum team will know better

**andrewhong5297** 13:25
yeah that's true! I did see a movement to give all the famous people free ENS names a day or two ago, maybe one day it will be free for all 🤣

**timhc22** 14:41
yea someone was trying to get one for Paris Hilton. Does anyone on the Ethereum team know her and could get her an ENS?

**Deleted User** 15:28
<@!420951281910284289> hey, I'm interested in the apprenticeship that was announced. I'm mainly a front-end developer, graduated with an EE degree recently so I also know some C/C++. what kind of applicants are you guys accepting? do I have a chance?

**Deleted User** 15:31
<@!364458974906548225>

**Deleted User** 15:31
sorry to bother, it just looks like a very cool opportunity!

**trent_vanepps** 15:34
i would still apply regardless! can't hurt 😉

**pipermerriam** 16:03
Not a bother.  I'm running the program for a reason and by my own volition

**pipermerriam** 16:06
We are not placing any firm restrictions on prior experience or expertise.  The best applicant is one that is intrinsically motivated, capable of learning "all-the-things", and ideologically aligned (working on open source protocols is worth more to you than cashing out big working for Defi or otherwise doubling down on the capitalism game).

**pipermerriam** 16:07
And there's things that "signal" those things, but ultimately, there's very few firm qualifications that we could put into place that wouldn't potentially filter out the wrong people.

**Deleted User** 16:09
I see, that's good to hear. I really like this sort of stuff, I'm just inexperienced, so I hope I can find a place in this.

**pipermerriam** 16:17
The best way to find that place is to be bold.  Join publicly posted calls and lurk.  Ask for invites to calls that sound potentially interesting.  Read the discussions that are happening here in this server.  Ask a clarifying question when you have one.  But mostly, take personal responsibility for your own learning.  When you think you understand something, write it down and post it somewhere public to get feedback on whether you've got it right.


### 2021-05-17

**timhc22** 05:15
https://capitalgram.com/posts/history-of-cryptocurrencies/

<@494908382889639977> MOAR history
<@364458974906548225> I hope this falls under 'all-the-things' as you mentioned (those who forget history doomed to repeat its mistakes and all that jazz)

**protolambda** 10:24
Deleted a message: This channel is for ethereum protocol education, not random services that help students cheat at writing essays.

**velorum6** 10:51
Hi, I'm doing some research on consensus methods and I'm stuck on the part of how the network understands that transactions hashed by miners have not been manipulated and therefore are valid.

I have tried to look for information about this exactly on the internet but all the texts that talk about this topic, simply assume that this happens this way and I have not found what I want exactly, I know that here you do not answer those questions, but is there any place where I can ask these questions or where there are more technical explanations?. Thank you.

**3xmd1559sporebraytondingo** 11:13
The transactions can be reordered without their validity changing in the case of bitcoin. I'm not sure whether this is the case in ethereum.

**3xmd1559sporebraytondingo** 11:14
Miners still don't know the private keys to the addresses signing the transactions, so they can't change the contents of the transactions nor which address may receive funds.

**3xmd1559sporebraytondingo** 11:16
There's a vitalik.ca article that words it along the lines of "MEV (miner extractable value) is large but bounded" since miners can reorder or censor (exclude a transaction) but they can't sign fraudulent transactions. If there were a fraudulent tx then when someone checks it, they'll realise it's invalid. Can't recall the article, but this is a solid explainer: https://youtu.be/bBC-nXj3Ng4

**velorum6** 12:08
That makes sense, I was aware of how MEV worked and seeing that the miners had some freedom in how to place transactions I wanted to find out exactly how the method worked to confirm that the transactions were valid and not manipulated by the miners.

I watched the video and it helped me to understand how the transactions are verified with the user's signature.

Thank you <@!339771292884664320>

**timhc22** 17:43
hey <@!344069590009118723> I put together some notes on the FlashBoys essay, you are welcome to use them in your essay if they are helpful, it deals mainly with how miners can be paid to order transactions within blocks:  https://docs.google.com/document/d/1KPx9Vwf9yHJy0LGIEu42sL4n7B4QyEN507mT7AXKNoM/edit

**timhc22** 17:44
I don't know if this addresses the specific point you made above, but it might be helpful in getting there. Would be interested in reading the article when you finish!

**scottypoi** 19:53
I have been putting together a website as a resource for SSZ - SimpleSerialize.  Here you can find the actual specs, as well as an overview and guide that I have compiled from various people's blogs and message boards.  As an 'outsider' looking in, I have done my best to organize the information out in a helpful way.  Now that a 'mostly' functioning website is deployed, I would appreciate any feedback or contributions from the community, both from those trying to learn about SSZ, and from those who know it better than I and can correct my mistakes, and fill in the gaps. 

Currently I am working on the next phase of the site, which involves actually visualizing and demonstrating the functions of SSZ in an interactive playground.

https://www.ssz.dev/

https://github.com/ScottyPoi/SSZ-SimpleSerialize/tree/deploy

**velorum6** 20:21
Thank you I will take a look, it seems interesting. 🙂

**3xmd1559sporebraytondingo** 22:05
Would it be an improvement to include the current Yellow Paper Cheat Sheet[0] in the Yellow Paper[1] itself?

It resembles / functions much like the appendices we already have. It could be possible to merge the cheat sheet with Appendix L. (List of mathematical symbols).

The overlap with Appendix A. (Terminology) doesn’t seem to be an issue. Opcodes already receive 2 appendices... On that topic, I wouldn't want to see the opcode appendices (G. and H.) merged, though it could be feasible. 

The main point here is that Appendix L., inclusive of the cheat sheet, could coexist with Appendix A. The readability justifies the overlap. Thoughts? 

[0]: https://github.com/benjaminion/YellowPaper_CheatSheet/blob/master/YPCheatSheet.pdf

[1]:  https://github.com/ethereum/yellowpaper


### 2021-05-18

**timhc22** 08:09
<@!767574621229678622> one piece of feedback, I'd make the menu font on the left a bit bigger, I think 16px is the standard, but it is better practice to set it to the user's browser preferences

**timhc22** 08:10
looking forward to seeing the playground! Visual POCs are always very effective in my opinion

**dkdkdkdkdkdk** 08:20
I tried to read the yellow paper to see if I can handle it and I'm already stuck on page 4
(6) applies the "collapse function for the set of key/value pairs in the trie" to σ[a]s, which is a hash - how does it work?

**pythonic** 08:38
Is there (or will there be) a TLA+ spec/model for the formal specification? (specifically eth2/pos)

**timhc22** 10:21
https://github.com/benjaminion/YellowPaper_CheatSheet/blob/master/YPCheatSheet.pdf

Page 4 on this one?

**dkdkdkdkdkdk** 10:44
no, this https://ethereum.github.io/yellowpaper/paper.pdf

**ralexstokes** 15:14
so imo the syntax is dense and a bit confusing here

**ralexstokes** 15:14
every account can have a "storage root" (or hash), which is a commitment to a particular account's storage (if they have it)

**ralexstokes** 15:15
you can only write to storage w/ `SSTORE` so if this storage root is non-empty, it also implies there is bytecode attached to this account, aka it is a "smart contract"

**ralexstokes** 15:16
all that bit of the yellow paper is saying is: to compute the storage hash, you want to take every key that exists ("storage slot") along with its associated value, which is an RLP-encoded thing

**ralexstokes** 15:17
you hash the key and the pair `(KEC(k), RLP(v))` is one input to the trie

**ralexstokes** 15:17
you compute these pairs for all storage slots that have been written to and then use them as inputs to the merkle patricia-trie we use for the ethereum state

**ralexstokes** 15:17
so that if you look up the key `KEC(k)` in the trie, you will get back `RLP(v)`

**ralexstokes** 15:18
the root of this trie is `σ[a]_s`

**ralexstokes** 15:20
does that help?

**dkdkdkdkdkdk** 15:49
is "every key that exists ("storage slot") along with its associated value" denoted as `σ[a]_s`?

**scottypoi** 15:56
👍  thanks, noted!

**timhc22** 16:31
https://zk.contact/

Hey everyone, I've been putting together an index of ZK projects, please feel free to let me know of any which would be good to get on there, or feel free to submit a pull request! Should be helpful for educations

**boop3247** 16:49
Bit of a random question... Is a contract creator always able to withdraw the balance of the contract? Or is that only possible if the contract specifies a custom function that will do so?

**morten** 17:59
That's only possible if the contract has some kind of functionality to withdraw balance (e.g. a withdraw function), it's not possible by default

**elky** 19:07
Common one is using openzeplin's payment splitter https://docs.openzeppelin.com/contracts/2.x/api/payment

**elky** 19:07
I was working on a project that needed to hard-code some of the values at construction so had to copy and paste in

**elky** 19:07
https://github.com/asciipunks/asciipunks--contract/blob/main/contracts/PaymentSplitter.sol

**boop3247** 21:08
Ah interesting... Is OpenZeppeling fairly commonly used for contract development in the wild?

**sir7160** 21:09
Open zep is basically the only contracts used

**elky** 21:10
Yeah I mean you could code it yourself, but it's nice to not have to figure out every little edge case

**elky** 21:10
as long as it abides by the desired interface it doesn't matter if it uses openzeppelin or not

**boop3247** 21:10
sorry, I'm trying to interpret what you said - you're saying that most non-trivial contracts will use OpenZeppelin?

**boop3247** 21:12
Also, would you folks say that if I wanted to get my hands a little dirty with contract development... What would be a good tool to use? Remix? Or Truffle?

**elky** 21:12
haha I was actually just starting to write a blog post/series on this

**elky** 21:13
tooling can be a bit tenuous at times, I used truffle and found it mostly alright

**elky** 21:13
truffle + vim + syntax highlighting for me

**ralexstokes** 21:45
`sigma` is the "world state", the global state that can be derived by starting from the genesis state of ethereum and executing every transaction, the "index" of `a` refers to a particular account in this state, like you have an account with an address, the `a` is the address and it acts as an index into the top-level "world state", so every `sigma[a]` is an account and those accounts that are "smart contracts" may have a non-empty storage hash (the root hash of the MP trie used to encode storage keys/values), the subscript `s` is used to single out the storage hash, as opposed to the nonce or balance or code hash, i forget which subscripts are used to get these other properties of a single account

**boop3247** 21:52
Any resource for starting out you would care to recommend? Sorry, I'm sure I'd find plenty of articles via Google, just figured someone might have a recommendation.

**elky** 21:53
Haha no worries ,honestly I was mostly sifting through truffle's docs

**boop3247** 21:53
Maybe I should just start with https://docs.openzeppelin.com/learn/

**elky** 21:53
that's a good one

**elky** 21:53
if you're just starting with solidity stuff in general, I loved cryptozombies

**elky** 21:53
https://cryptozombies.io/en/course

**elky** 21:54
that's a fantastic one, despite the silly nature of the premise haha

**dock_boss** 21:54
yeah I really liked that one too

**boop3247** 21:54
Oh interesting! Will check it out. Thanks so much!!

**elky** 21:54
but takes you from like "here's what a contract is in solidity" through how to build DApps

**elky** 21:54
np!

**boop3247** 21:54
I've been putting this off for about 6 years now 😄

**elky** 21:54
hahaha

**elky** 21:54
I feel you

**elky** 21:54
I remember installing a hardware wallet in 2011 and being like "am I mining now? is this it?"

**dock_boss** 21:56
https://www.youtube.com/c/DappUniversity

**dock_boss** 21:57
he definitely has some click bait but he has a lot of tutorials.

**dock_boss** 21:57
https://www.youtube.com/channel/UCZM8XQjNOyG2ElPpEUtNasA

**dock_boss** 21:58
This one is also nice though a little outdated in some videos.

**joshuaisbuilding** 22:06
Found this in gem buried in the eip-editing channel: https://www.youtube.com/watch?v=Vnu4m4bBqCs

**boop3247** 22:28
I don't know... That kind of smells like a Siraj Raval type of channel 😁


### 2021-05-19

**ryan5th_l6840** 08:43
How do programmers estimate the amount of gas a line of code will require to execute? 
For instance: if I wrote a code to order pizza on the chain, how do I know or estimate that it will use 100,000 units of gas (arbitrary number) to fulfill the transaction? (Fwiw, I’m not a programmer and don’t intend to write code to order pizza on chain… yet…)

**morten** 08:50
There's a JSONRPC call `eth_estimateGas`, which basically dry runs a transaction and records the gas used by it

**ryan5th_l6840** 08:57
Ah, got it, thanks.
So, what is gas in a block? Is it a measure of data like a bit, or a measure of energy use like a watt? I found this article on ethereum magicians where aj sutton says 
> no gas is used (in terms of block space)

And 

> taking up gas on the block

The mental visual I’m getting isn’t making sense. (Sorry if this seems rudimentary, I’ve been reading everything I could find about gas all day, but everything I read seems super vague on it)

https://ethereum-magicians.org/t/charging-gas-for-reading-a-view-function-in-a-transaction-seems-odd/5766

**morten** 09:00
I think the easiest is to look at it as a unit of computational resources. It takes an amount of computational resources to complete a transaction, and the more complex your transaction is (e.g. interaction with smart contracts that execute code), the more it will require

**dkdkdkdkdkdk** 09:01
so is `σ[a]_s` a hash or a set of key/value pairs?

**ryan5th_l6840** 09:06
<@!112897513618456576> Yeah, that’s the answer I got on Reddit (almost word for word, so there’s definitely a knowledge gap I need to fill to make the connection I think), but I’m still not fully understanding. Well, I’ll sleep on it and keep reading tomorrow. Thanks for the help 🙂

**3xmd1559sporebraytondingo** 16:22
Gas is essentially an accounting tool, so a transaction has gas 'associated' with it but it's not like a bit where it takes up 'space'. In some sense gas only exists at the moment the transaction is being performed; after this the associated gas becomes relevant again if the transaction is replayed / a contract is called. 

There is a block gas limit, which is just like it sounds: how much gas you can fit into a given block. Each block has it's own gas limit in the blockhead. Since nodes computing transactions has a cost in the real world, and since sending blocks between nodes takes time and bandwidth, and since transactions are being stored (their data takes up bytes somewhere), the idea is to have the gas costs of transactions closely match the imposed costs on the network. 

Your hard drive has a fixed capacity of bytes it can store: in natural language we might say that a file takes up 'space' even though we're not really talking about something spatial. Since blocks have limited gas capacity, when a block is at or near capacity and running out of 'space' for more transactions, we say the block is 'full'.

**3xmd1559sporebraytondingo** 16:22
Reminder
[attachment: unknown.png]

**ryan5th_l6840** 16:41
Yes, of course and I mean, how does this apply to ETH2… 🧐

In seriousness, thank you for the reply. I went to reddit first but got impatient and wasn’t entirely sure where to go. That above was especially helpful I think, and I’ll keep it to ETH2 here in the future.

**ryan5th_l6840** 16:48
Can we get a channel description with that same line in the pic that <@339771292884664320> just shared?

**agod2** 17:19
hello, i'm a new miner, can someone help me setup ethminer.exe

**boop3247** 18:08
This is quite the random question... but - I've been reading through the "Flash Boys 2.0" paper and there's a reference to an address that engages in arbitrarge. They mention in their comment section on etherscan that people leave comments "asking for their money back" (see https://etherscan.io/address/0x0000F7F39325076881E5fC566E99595542532aE2#comments). I'm trying to understand how is folks money being "taken from them" by that address if all it does is engage in arbitrarge?

**jetjadeja** 18:19
Those are scammers/spammers lol

**boop3247** 18:20
Are you sure? That's not exactly an address with a high balance (or maybe it was at the time?) so I figured it might be genuine gullibles

**ralexstokes** 18:31
well i think the point being made there in the yellow paper is that they are equivalent, or you can treat them that way, depending on context

**ralexstokes** 18:32
i would think of the value `sigma[a]_s` as the hash

**ralexstokes** 18:32
e.g. https://github.com/ethereum/go-ethereum/blob/master/core/state/state_object.go#L102

**ralexstokes** 18:32
the `Root` is the storage trie root hash

**trent_vanepps** 18:35
PoW mining is set to end in the next 6-12 months. If you're looking to invest or expand your investment please plan accordingly. 

The subreddits r/ethermining or r/GPUmining are probably going to be the best place for this

**dkdkdkdkdkdk** 18:36
so it's "overloaded"? I didn't expect that from a paper that defines everything so precisely...

**ralexstokes** 18:37
i guess you could say that

**ralexstokes** 18:37
> Since we typically wish to refer not to the trie’s root
> hash but to the underlying set of key/value pairs stored
> within, we define a convenient equivalence:

**ralexstokes** 18:38
this is the "convenient equivalence"

**nunchi__** 20:54
Hello, can I ask questions regarding the ABI of smart contracts and Solidity here?

**timhc22** 21:49
If you ask it, someone may be able to point you in the right direction of the best channel/forum to get the help you need

**timhc22** 21:50
If you want my notes on the paper for future reference, they are available here:
https://docs.google.com/document/d/1KPx9Vwf9yHJy0LGIEu42sL4n7B4QyEN507mT7AXKNoM/edit

I created an 'index' on there too so it is obvious where to find different sections

**boop3247** 22:09
Thank you! Much appreciated, I will give it a look.


### 2021-05-20

**underbasic** 14:11
I am writing my own contract as an education exercise, and I notice that a lot of contracts use openzeppelin and it has the following line in the approval function

**underbasic** 14:11
function _transfer(address sender, address recipient, uint256 amount) internal {
        require(sender != address(0), "ERC20: transfer from the zero address");
        require(recipient != address(0), "ERC20: transfer to the zero address");

        _balances[sender] = _balances[sender].sub(amount);
        _balances[recipient] = _balances[recipient].add(amount);
        emit Transfer(sender, recipient, amount);
    }

**underbasic** 14:11
I am wondering why the require(sender != address(0)

**underbasic** 14:11
now I understand that you wouldn't want that to happen but is there a reason to check for it explicitly?

**sky.cactus** 14:14
https://discord.gg/CZxgjrFx

**underbasic** 14:15
thanks


### 2021-05-21

**thegoldchef7542** 06:51
Whoopsy ! Sorry.
[attachment: image0.png]


### 2021-05-22

**steelyeyedspaceman** 16:16
What databases do ya'll like to use? I've been looking into graph Dbs, and just curious what the ETH team uses

**theamarishow** 17:30
I've done presentations in the past regarding data schemas and relational, document and graph DBs. It's usually more a matter of how to best fit the data than anything. Feel free to ask away though 😄  (I'm not part of the eth team though)


### 2021-05-23

**timhc22** 02:48
<@!221704135714668556>, <@!84772078993039360>, do you have any knowledge of how projects like lazy (the NFT displaying site) and Opensea are able to provide a list of NFTs in one's wallet? I guess they would have a (centralised) caching system constantly monitoring the blockchain and creating a new data set right?

**steelyeyedspaceman** 15:28
<@597792256837156971> they probably have a local DB that stores contract addresses as people upload the contract address. Once you have the address you can get the url that links to the NFT offchain metadata via web3. Opensea just hosts all their NFT metadata themselves though, so it makes it easy to bring up and display. Although it goes against the spirit of decentralization

**steelyeyedspaceman** 15:29
I use IPFS for my NFTs, cuz decentralized is fun. Although I'll admit, even IPFS isnt decentralized unless someone else pins your data

**timhc22** 18:42
Yea but, if I want to see all the nfts  (or tokens) in someone's wallet, before I can even get the meta data, I have to scan every contract on ethereum for every appearance of my wallet address, and then find the current 'state' of what I own for each one (at least if I understand correctly)

**timhc22** 18:49
So.. (and I hope this is an OK place for this conversation, <@301186049323958275> please let me know if it isn't), so every time anything new is minted, it would need to be scanned and constantly checking for the appearance of my interacting with it

**timhc22** 18:51
The only project I really know of doing something in this area, is The Graph, but that is more of a tool than a decentralised indexing system. Are there any decentralised indexing systems out that that anyone knows of? (or maybe I'm completely misunderstanding something fundamentally re how the tech works here)

**timhc22** 18:52
Also, re meta data, I helped out a bit with this project https://checkmynft.com, it's an interesting tool, so maybe add to the répertoire if you haven't already!

**hunnenkoenig** 21:12
I created an Erc20 token in the ETH Robsten test network. I added 1.5 eth liquidity to this test token, but now it is possible to buy this token completely with 10.5 eth. is this normal or is it the test network


### 2021-05-24

**rapemachine90008932** 01:07
so ummm stupid question but, if I make a smart contract and token and leave it for a while. Can I come back and edit it later?

**bartinthetrulyepic** 01:09
once the smart contract is deployed, it is not editable. if you wanted to make changes you would have to deploy an entirely new smart contract

**steelyeyedspaceman** 01:09
one can make an indexing smart contract relatively simply. Either one can emit an event when you purchase an nft/contract (then search the event list), or store it in a list in the state.. address -> list of owned contracts. The later method is more expensive. If one is feeling really cheeky, they could make 'buy' events and 'sell' events, but it requires a little more thought on the overall NFT deploy pipeline.

**rapemachine90008932** 01:13
thanks <@!137730961830969344> but what about when communities says stuff like "we'll be updating our crypto soon" how does that work?

**steelyeyedspaceman** 01:14
<@!391776424228290561> Every 'node' in the network is really a program that is interfacing with the network's protocol. These 'clients, nodes, or programs' can be upgraded

**rapemachine90008932** 01:15
So you would have to own the node itself?

**rapemachine90008932** 01:15
in order to upgrade it

**steelyeyedspaceman** 01:16
I may not be following exactly what you are asking.. (i'm just a hobbyist, there are lots of people here more knowledgeable here than me). If the whole network is upgrading, then all the clients (or > 51%) of them need to upgrade.

**rapemachine90008932** 01:17
well heres an example

**rapemachine90008932** 01:17
ETH 1 & 2

**steelyeyedspaceman** 01:17
it gets harder if there are protocol changes, these revisions require version numbers and require shunning some nodes ect.

**rapemachine90008932** 01:17
are they the same thing or different in terms of smart contract

**rapemachine90008932** 01:18
or another example where I want to create a coin, I fork eth and don't touch it for a while. I now know that I can't edit it once it has been deployed but whats the best way to go about updating that coin if I want

**rapemachine90008932** 01:18
or the contract

**steelyeyedspaceman** 01:19
If one wants to change a contract, their best bet is to deploy a new contract. Eth is generous with their architecture and offer test nets to practice on so we don't accidentally screw it up.

**rapemachine90008932** 01:20
that's it? and get people to transfer their money there

**rapemachine90008932** 01:20
and the old one is obsolete?

**rapemachine90008932** 01:20
well that's a good explanation I guess

**steelyeyedspaceman** 01:21
if you still own the old contract, you can send eth from old contract to the new one. You can also recapture eth by 'destroying it' which i don't recall exactly how to do

**rapemachine90008932** 01:22
I didn't even know that was possible

**rapemachine90008932** 01:22
did you mean burned tokens?

**dr.mortal6969** 01:23
Contracts deployed on a blockchain are immutable. This means that the address and the code of that Smart Contract can't be modified since it's permanently written on the blockchain. However there are ways to use a new contract instead of that one, which is similar to “updating” a contract.

**rapemachine90008932** 01:24
I see thank you <@!730609958638321694>

**dr.mortal6969** 01:24
np

**rapemachine90008932** 01:24
I have more questions but i'll ask another time

**steelyeyedspaceman** 01:24
I'm not an expert either, just a hobby right now, need to satiate the inner distributed nerd sometimes

**dr.mortal6969** 01:25
I just entered the server maybe i can help

**rapemachine90008932** 01:25
are you familiar with ETH and crypto?

**dr.mortal6969** 01:26
I been learning to create a Defi on this 2 mounts

**dr.mortal6969** 01:27
but im still learning

**rapemachine90008932** 01:28
ok good 🙂

**rapemachine90008932** 01:28
I am trying to learn solidarity right now but I'm now sure if it's tottally needed for the contract I want to create

**rapemachine90008932** 01:29
I think I'll release the first version and then create a new smartcontract with better code

**dr.mortal6969** 01:30
u need to be familiar with python, java script

**rapemachine90008932** 01:31
I know that, altho i'm learning from a youtube tutorial

**dr.mortal6969** 01:31
if you want there is some good tutorials in ethereum.org

**dr.mortal6969** 01:32
github can help

**rapemachine90008932** 01:33
I see

**rapemachine90008932** 01:33
can I ask what you are building on your dAPP

**dr.mortal6969** 01:34
it help investors to find potential startups and have an investment deal by the help of smart contracts

**dr.mortal6969** 01:36
we already created a centrelized version of this software but dAPP will fit the need of the market

**dr.mortal6969** 01:37
have you think about smart contract gas fees ?

**dr.mortal6969** 01:37
A simple smart contract with no complex business logic costs around $7,000. More advanced contracts cost up to $45,000 and more. It's not uncommon large organizations with specialized knowledge ask up to $100,000

**rapemachine90008932** 01:38
no i haven't thought about the gas fees

**dr.mortal6969** 01:40
it kinda expensive and also take fees percentage after the using of ur smart contracts

**steelyeyedspaceman** 01:40
use 'events' where you can to cut down on costs, as well as off chain storage is becoming more acceptable (think NFTs)

**dr.mortal6969** 01:46
Bottom line: Although there's no avoiding gas fees if you want to use DeFi, there are ways to minimize the amount paid.
Organize transaction types efficiently. ...
Check the network for congestion and plan ahead when possible. ...
Calculate Ethereum gas fees according to the conditions.

**dr.mortal6969** 01:46
can i know what is your smart contract

**rapemachine90008932** 01:48
A fork of ETH, but what will make it unique is that it'll be based around a forum

**rapemachine90008932** 01:48
so whenever a user posts someting it'll effect the price of the token

**rapemachine90008932** 01:48
idk if something like that exists yet

**steelyeyedspaceman** 01:49
ah cool.

**steelyeyedspaceman** 01:49
I made a fork of eth and an App for my old University  (ty Geth, you're amazing)

**rapemachine90008932** 01:50
cool, is it still in use?

**steelyeyedspaceman** 01:50
naw

**steelyeyedspaceman** 01:50
it was shite

**rapemachine90008932** 01:50
lol well atleast you tried

**steelyeyedspaceman** 01:50
lol

**rapemachine90008932** 01:50
wait, would what I'm creating be considered a dAPP

**steelyeyedspaceman** 01:51
the problem is I commit to too many things... had to drop it

**steelyeyedspaceman** 01:51
sure, its a dapp

**steelyeyedspaceman** 01:51
welllllll

**steelyeyedspaceman** 01:51
if your forum is decentralized then its a true dapp

**rapemachine90008932** 01:52
That's something to think about I guess

**rapemachine90008932** 01:52
idk what I would call it at the moment

**dr.mortal6969** 01:54
the idea is smart but imagin your dapp a game like decentraland u create and posted a virtual avatar and u put it for sell for an amount of token "LAND"

**steelyeyedspaceman** 01:54
yea, you could look at Matrix or Holochain maybe to go full Dapp mode

**rapemachine90008932** 01:55
that is an intresting way to look at it

**rapemachine90008932** 01:55
personally I just want it to be used to see how far it would go

**dr.mortal6969** 01:56
someone need to mine or buy LAND tokens for the price to go up

**rapemachine90008932** 01:56
not entirely the forum I believe, it's not mine. But I could ask the admin to implement it

**steelyeyedspaceman** 01:56
good luck, i'm going to go whoop my friends who always try to make me play call of duty. no means no. lol

**rapemachine90008932** 01:56
ok see you SudoSu

**dr.mortal6969** 01:56
bye

**steelyeyedspaceman** 01:56
👋  🙂

**rapemachine90008932** 01:57
in the case of the forum, what would be considered "mining?"

**dr.mortal6969** 01:57
maybe u can do lke pepeth made people pay an amount of tokens to post in the platform

**rapemachine90008932** 01:58
no

**rapemachine90008932** 01:58
admin would not allow it

**rapemachine90008932** 01:58
this token would just be for fun and could be used as a form of "meme" transactions if you want to say it like that

**dr.mortal6969** 01:59
oh do u have any idea

**dr.mortal6969** 02:00
most of developpers create a token using ERC 20

**rapemachine90008932** 02:00
well there are a lot of files uploaded on the forum

**rapemachine90008932** 02:00
so maybe they could get rewarded that way

**rapemachine90008932** 02:00
so for uploading a file it would reward you in some way

**dr.mortal6969** 02:01
is it a university forum

**rapemachine90008932** 02:01
it has a little bit more things but people use it to post mods and games

**dr.mortal6969** 02:02
ohhh let people upload things has to do with modes like gta modes ...

**rapemachine90008932** 02:02
yep

**dr.mortal6969** 02:03
and other users buy it for an amount of ETH or a token u created it by using ERC  20

**dr.mortal6969** 02:03
but i recommend using ETH u can do that by supporting metamask wallet in ur dapp

**dr.mortal6969** 02:04
bcuz if u create a token u need time effort and more users for it

**rapemachine90008932** 02:05
I know , I've thought about that 🙂

**rapemachine90008932** 02:05
and yes i am creating it on ETH

**rapemachine90008932** 02:07
the first thing i have to do is code it though

**rapemachine90008932** 02:07
and that will take tiem

**dr.mortal6969** 02:10
i can send u a tutorial

**dr.mortal6969** 02:10
its easy and actually not that hard to write code of the smart contracts

**rapemachine90008932** 02:11
ok, please do 🙂

**dr.mortal6969** 02:11
https://ethereum.org/en/developers/tutorials/create-and-deploy-a-defi-app/

**dr.mortal6969** 02:12
its open source project so u can look at it in github

**rapemachine90008932** 02:12
amazing thank you

**dr.mortal6969** 02:14
and btw if u want to write code use visual studio code is the best choice

**dr.mortal6969** 02:14
for this mission

**rapemachine90008932** 02:15
I have my own IDE and have tried VS code

**rapemachine90008932** 02:15
I know they have some great plugins

**dr.mortal6969** 02:15
what is it ?

**dr.mortal6969** 02:16
i use vs code and atom

**rapemachine90008932** 02:16
I use neovim

**dr.mortal6969** 02:17
oh i v never try it

**rapemachine90008932** 02:29
it's great, I personally like microsoft windows studio

**rapemachine90008932** 02:29
not visual studio code

**rapemachine90008932** 02:29
just visual studio

**dr.mortal6969** 02:40
when u spend a lot of time coding u realize ur favorite spot

**dr.mortal6969** 02:40
like sitting on a couch

**dr.mortal6969** 02:41
<@!391776424228290561> what u think bouy my dapp idea  ?

**bartinthetrulyepic** 02:41
not sure if this was already answered but basically while the smart contract itself is not able to be 'updated' there could be code inside of it that can basically forward to a newer smart contract

**bartinthetrulyepic** 02:42
like a variable that only the smart contract owner would be able to set, that could be updated with the contract address for a newer version of the smart contract

**rapemachine90008932** 02:42
I like it and I hope it succeed

**bartinthetrulyepic** 02:42
the old smart contract would still exist, deployed on the previous address, of course... but thats how they get around that

**dr.mortal6969** 02:43
tnx 😃

**dr.mortal6969** 02:44
good luck for u too in ur project

**rapemachine90008932** 02:44
So ETH 2 is totally different from ETH 1 in terms of smart contracts

**bartinthetrulyepic** 02:45
no eth 2 is just changing the validation mechanism

**bartinthetrulyepic** 02:46
but thats kind of beyond my understanding.. i was more just referring to smart contracts on eth

**rapemachine90008932** 02:46
from PoW to PoS

**bartinthetrulyepic** 02:46
yes exactly

**rapemachine90008932** 02:46
Ok sorry noob question

**bartinthetrulyepic** 02:46
no no its ok

**bartinthetrulyepic** 02:46
you should go through the crypto zombies tutorial

**rapemachine90008932** 02:47
what does he do?

**bartinthetrulyepic** 02:47
its a very good intro for beginners

**bartinthetrulyepic** 02:47
https://cryptozombies.io/

**bartinthetrulyepic** 02:47
its just an online interactive tutorial for programming smart contracts on ethereum

**bartinthetrulyepic** 02:47
its basically framed around making a crypto-kitties style clone

**rapemachine90008932** 02:49
whoa

**rapemachine90008932** 02:49
thats cool

**rapemachine90008932** 02:49
thanks, I'll use this to program then

**dr.mortal6969** 02:57
that one is reall cool tho

**mahirabbas** 08:11
<@&595685821026271242>

**timhc22** 09:47
<@!391776424228290561> 

There are some great eductation-al resources on the Ethereum website too: https://ethereum.org/en/learn/
I can't see cryptozombies on there, <@!301186049323958275>, I can submit a pull request to add that on if you think it will be allowed on there? (I'm not sure on the criteria for getting listed on that page, but it is definitely a very important and well known and used community resource)

**sky.cactus** 09:50
I don't know who runs that page, but it isn't me.  🙂  My recommendation is to submit a PR just to get a temperature check.

**timhc22** 09:51
Awesome, thanks Micah!

**dr.mortal6969** 11:21
yeah, I started whit this one and i still use it also it have a lot of tutorials  that can help you create your smart contract

**timhc22** 11:28
https://github.com/ethereum/ethereum-org-website/pull/3111#issuecomment-846957537

So we have added a link on the Ethereum.org learn page which goes to the developer resources (0n which can be found cryptozombies), this made more sense than adding a link to cryptozombies on the learn page. The link should appear next time the website is deployed.

**timhc22** 11:29
https://ethereum.org/en/learn/

**rapemachine90008932** 20:11
alright cool, much appreciated

**dr.mortal6969** 21:59
also I think as a small project like yours u can upload ur smart contract in eth 2 it's better

**dr.mortal6969** 21:59
and cheaper


### 2021-05-25

**p1ge0nh8er** 03:35
could anyone tell me why whisper is not used widely now?

**trent_vanepps** 13:03
I'd look into vacp2p (research group that works with Status) and waku (messaging protocol they designed). there were fundamental issues with the whisper design that vacp2p has tried to design around for peer to peer comms

**tersec** 13:45
https://our.status.im/peer-to-peer-messaging-where-whisper-falls-short-and-waku-picks-up/ and https://vac.dev/waku-v2-update address this question

**tersec** 13:45
<@!548729752748294164>

**p1ge0nh8er** 14:37
thanks <@420951281910284289> and <@654267572107083777> , I'll look through it now!

**samajammin** 18:18
Passionate about Ethereum education & community? The Ethereum Foundation is hiring a Community Lead on the ethereum.org team! https://twitter.com/ethdotorg/status/1397253126227439632


### 2021-05-26

**timhc22** 12:26
That looks like a very much needed role <@!485238712415027221> ! Have retweeted

**odyslam** 20:25
is there a community/devrel team?

**mohamed.mansour** 21:03
Hello, my mind is going bonkers. This might be about Zero Knowledge Proofs. When I deposit funds (1ETH) in L1 Contract so I can transact with an L2 network. Then my friend does the same thing deposit 1ETH. 

- In L2 , how does it communicate to L1 to know what the current funds are, do they just have an ETH1 connection open to their contract and just read it (0 gas)? L2 needs to know about the deposit information.
- When my friend sends me 1 ETH from L2, only L2 keeps the state of the funds right? So how does the contract in L1 update so that the transactions are 100% trusted? 

Assuming this has something to do with zk rollups / optimistic rollups, is the basic idea is that we can prove that I have 2 ETH and my friend has 0 ETH, we don't need the transaction history? 

I am having a hard way to understand how the protocol works how does both layers L1 and L2 communicate.

**p1ge0nh8er** 22:02
Hi mohamed, essentially for any rollup-based L2 solution, the list of transactions is bundled into one, and then persists it on mainnet


### 2021-05-27

**mohamed.mansour** 00:02
When you mean bundled into one, does that mean it is represented as a merkle tree? Or just the merkle root is persisted on mainnet? Rollups just verify that root?

**mohamed.mansour** 00:04
I have read some dev doc for eth2 light clients, where they use zk proofs to verify that lyou just need a few leaf nodes in a merkle tree to compute the root. That seems like magic

**timhc22** 00:56
it is a really excellent question <@!147269256042643456> , I'm also trying to get my head around how this all works. I initially thought that when data is 'rolled up', it can't be unwrapped to get the original data, but I'm not not sure I was correct in thinking that..

I'd be really interested in validating my own understanding on this, especially in regards to: "Can a solution which uses rollups, be used to recreate a list of all transactions again (in human readable form), so that they can be replayed from the start to the finish in order to get the current state?"

**timhc22** 00:57
someone said I should read this: https://vitalik.ca/general/2021/01/05/rollup.html, I've tried, but I'm not quite as smart as Vitalik just yet 😉 (and never will be I'm sure: I can only speak 3 languages, and not perfectly haha)

**mohamed.mansour** 01:32
Aha thanks <@!597792256837156971> https://vitalik.ca/general/2021/01/05/rollup.html#ok-so-how-exactly-does-a-rollup-work the contract in a rollup has just one variable, the state root, the L2 chain has all transactions. To verify, they use fraud proofs or zk-snark. I am going to dig deeper in this

**marcel1no** 08:37
someone willing to shed some light on the idea of dapps to a blockchain newbie in the voice channel? 👀

**ganant_** 23:56
Hi,

I have been reading up for the past day and have a sufficient understanding of Merkle Patricia Tries and RLP encoding and verifying Merkle proofs in Solidity (https://github.com/lorenzb/proveth).

I am planning to create a contract on one block chain which gets a state root from another blockchain (this part is done) and then an account can submit a Merkle proof to show that some state existed within a certain contract given that state root. I'm getting stuck and can't seem to find any good resources for how to create such a proof and just how state roots are determined in general.

Any help is appreciated 🙂

Thanks.


### 2021-05-30

**Deleted User** 10:11
Hi all! 
I have been persistently trying to deploy couple contracts in the past days... Developed in remix, deployed with no problem on ropsten with everything being functional. 

When moving to local env and "truffle deploy"
I get this error: 
```
2_deploy.js
===========

/usr/local/lib/node_modules/truffle/build/459.bundled.js:25541
        throw new Error("Could not find artifacts for " + import_path + " from any sources");
        ^

Error: Could not find artifacts for Token from any sources
    at Resolver.require (/usr/local/lib/node_modules/truffle/build/webpack:/packages/resolver/dist/lib/resolver.js:61:1)
```

I would highly appriciate any help, because I have been stuck locally with this error for days now.

**akshay09125** 11:18
@here 

I am planning to build a mobile-first NFT marketplace. But I am running into an issue where I need to make the transaction from the mobile application (native ios) and mint the token. 

on the front end, We usually have Metamask, and the minting/payment process is really easy.

since I am building a native ios app there is no Metamask extension support. How can I mint and get the payment from the native mobile/backend?

**thehacktivist** 17:04
Hey, guys need to discuss something related with EIP712 hashstructs
Consider what a normal hashStruct looks like 
```bytes32 public constant PERMIT_TYPEHASH = keccak256("Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)");

bytes32 structHash = keccak256(abi.encode(PERMIT_TYPEHASH, owner, spender, rawAmount, nonces[owner]++, deadline));```

**thehacktivist** 17:04
From the EIP712 👇  https://eips.ethereum.org/EIPS/eip-712

**thehacktivist** 17:04
https://cdn.discordapp.com/attachments/626292098303393792/848587334207537202/unknown.png

**thehacktivist** 17:05
Now, can the encodeData(s) be in a different order than the typehash?
for ref: I got a piece of code, where the developers have implemented it like: 

```bytes32 public immutable PERMIT_TYPEHASH = keccak256("Permit(address owner, address spender, uint256 value, uint256 deadline, uint8 v, bytes32 r, bytes32 s)");

bytes32 hashStruct = keccak256(abi.encode(PERMIT_TYPEHASH, owner, spender, value, nonces[owner]++, deadline));```
Like nonce was not defined in the typehash, but used in the hashStruct. Also the v, r and s are not used in the hashStruct
Is it all fine?

**thehacktivist** 17:05
https://cdn.discordapp.com/attachments/626292098303393792/848589399591878676/unknown.png

**thehacktivist** 17:05
@ me while answering

**thehacktivist** 17:05
Thank you


### 2021-06-02

**Deleted User** 14:47
Hey everyone. This might be a bit off topic but I always get the most informed, intelligent answers from ETH devs, so I'll ask anyway.

What's the long term value prop for ether as a token being a sound investment given gas is about to drop by 99.95%, which could curb demand by a lot? I understand that staking returns come into play, but you can safely get similar returns on USD these days through DeFi. So what would be your number one reason for ether reaching new heights in the long term?

Thank you all


### 2021-06-03

**gritty698** 05:15
Hi there! I had a question regarding **statelessness**. Am watching the ETHGlobal ETHOnline talk by Danny Ryan in Oct 2020. He mentions that having statelessness means we can move the state & execution layers easily on multiple shards. Does this also mean we could have multiple validator nodes, decentralizing it further or is this an entirely different thing? If so on the former, does that mean lighter client nodes? Thanks in advance 🙂


### 2021-06-07

**pipermerriam** 16:11
<@!312779550230708225> take a look at this for what it's likely going to take to have stateless result in actually useful lighter client nodes: https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md

**djrtwo** 23:29
My comments are mainly that you *cannot* have multiple shards with independent states/execution unless you solve state growth (likely via consensus level statelessness)

As piper notes, that is just a core consensus level statement. There is much more work for such statelessness to be useful to end users in a decentralized way


### 2021-06-08

**taoie** 00:21
Not necessarily from a dev POV but this DCF model is how I rationalize holding/buying ETH to myself
[attachment: ETH_valuation_build.xlsx]

**murrrrpy** 14:10
how do i know that Phoenix miner is going to my wallet?

**trent_vanepps** 14:24
i'd get miner support directly with the mining community, maybe r/ethermining or r/gpumining

**murrrrpy** 14:24
discord servers or reddit>?

**trent_vanepps** 14:32
reddit

**schattian** 15:22
Do you think RLP is important to understand to achieve any practical goal? Concretely, is there any progression about that or its just the best-in-class encoding, just useful to know when sniffing?

**reselbob** 19:45
Hi: I am trying to learn about how the Ethereum website renders the documentation that is created and stored in GitHub. I am very much interested in the binding mechanism in play. Any help will be greatly appreciated. If this is the wrong place to make such a post, please let me know.

**Deleted User** 19:48
<@713202765664616499> If you’re referring to ethereum.org, you’re probably better off asking in their dedicated discord server which can be found on the site

**reselbob** 19:53
Thanks <@456226577798135808>


### 2021-06-11

**madhavanmalolan** 14:54
I've been trying to learn more about governance and governance tokens & i have a question. 
Most other platforms like MakerDAO have a different token MKR for governance and a different token for the core utility Dai. Whereas Ethereum seems to be using ETH for both gas and staking (staking itself is a _form of governance_, right?). 

Can someone help me with understanding these decision tradeoffs? What can i start reading?

**pietjepuk** 16:27
What is "most other platforms"? I'm not very familiar with the DeFi space, but RocketPool, Aave, Uniswap all seem to have a single token? I think it's more that Dai is a product of the DAO, just like exchanges/betting markets/etc are products of other DAOs.

As far as on-chain governance is concerned (and why Ethereum _doesn't_ do it), you can start here:
https://vitalik.ca/general/2017/12/17/voting.html
https://vitalik.ca/general/2018/03/28/plutocracy.html
https://vitalik.ca/general/2021/03/23/legitimacy.html

**timhc22** 16:36
Did you find out more on all this?

I'm interested in finding out at the moment whether batches of rolled up transactions are taken across multiple smart contracts, or you need separate batches for each smart contract

**timhc22** 16:36
If that makes sense (my knowledge is limited)

**trent_vanepps** 21:16
staking plays no part in Ethereum governance

**trent_vanepps** 21:17
many token communities built on Ethereum and other Layer 1s (separate blockchains like Polkadot) have onchain governance that uses the native token to vote in governance. this is not something that Ethereum has or plans to have


### 2021-06-12

**Deleted User** 09:56
Hello! 
I have been wondering, does anyone here know how to make a function in an erc20 contract to take 1% from each buy and sell and send it to a designated wallet?
Please and Thank you

**joshuaisbuilding** 11:53
Does anyone have any information  on what will happen to the existing testnets after the merge?

**timbeiko** 15:51
It hasn’t been decided yet <@643099918998831144> but I suspect like for current upgrades, we’ll likely run the merge on one of the existing testnets before mainnet

**norswap** 22:34
Hey everyone, I had a few questions regarding verkle trees. I figured this would be a better place than <#824798757618188339> to ask, but let me know if I'm wrong.

1) As far as I understand, the inner nodes in the tree are being labelled with the hash of a Kate vector commitment for its children. I'm not sure I understand why this needs to be a hash and not the commitment directly. Any reason? We still need to know the unhashed commitment in order to evaluate the Kate proofs, right?

2) This article seems to propose a branching factor of 2^10 (1024) in the verkle tree. Isn't that huge? (each nodes needs to occupy > 1024*X bytes of memory). Is this to guard against "attacks" on the verkle tree, by keeping the average depth very small?

3) What exactly are these attacks against the verkle tree? To which tries do they apply? How bad are they, even in the worst case, with the maximum number of collisions?

Here are some notes I took on verkle trees, if additional context is needed to understand the questions: https://www.notion.so/Stage-0-Discovery-dcbb7318ba664687ba83adca727ff283#1323d81058d64e10944e47e48d1599b9


### 2021-06-13

**kevaundray** 16:17
Maybe I can help a bit with these questions;

For Elliptic curves there are usually two important items; Points and Scalars/Field elements.

1) From what I understand, all inner nodes can be transformed into polynomials by taking the Hash of their children. If the child is also an inner node, then we take the commitment of that child inner node and then hash it. I believe your question is why do we take the hash in this case and why we cannot use the commitment of the child inner node. A commitment is a point, while the polynomial is a vector of scalars, so we hash the commitment to turn it into a scalar. (losing it's linearity property) and also strengthening the trie against collisions

2) Yeah I agree, but the tree will be sparse so you don't need to have 1024 * X bytes of memory until it is necessary. You could use something like a HashMap, where if the key is not there, then it means that that node is empty.

**kevaundray** 16:17
3) I think the attack you are talking about is when two leaves have very similar keys. IIUC the more parts of the key which are similar, the more expensive it will be to create an inclusion proof, because each similar part adds another polynomial to the KZG opening proof. In the very worse case, it would be num_bits_in_key / width . In your second question, the width would be 10, so if the key size is 32 bytes, then the  maximum number of collisions will be floor(256/10), so everything collides except for the the very last part.

I'm not too familiar with PMT to give any context on how/whether it applies there unfortunately.

The worse case of 25 is more of a theoretical worse case because the keys are not chosen directly by the attacker, I believe they will be the hashes, so pseudo random which makes it improbable to get 25 collisions unless the hash function is broken. 

Hopefully that helps 🙂 Let me know if you spot any mistakes!

**norswap** 18:26
Those are very helpful answers and they make perfect sense, thanks a bunch!

I'm not sure what you mean by "losing its linear property" however?

If someone else wants to chime in on how much of a concerns the collisions attacks against the verkle trees (or even merkle trees) are, I'm still interested in that.

**kevaundray** 18:29
Oh I meant that if you have a commitment C and B, you can add them together to get their sum, but once you hash the commitment, adding the hashes together have no meaning

**kevaundray** 18:32
I believe collision attacks against the verkle tree reduce to finding collisions with sha256 which gets more impractical the more bits you want to collide, because the keys are not controlled by the attacker

**potuz** 22:52
As for 1. A point in G2 (for BLS12-381) takes 96 bytes at least (on one coordinate) while a hash takes 32. Given a few nodes this adds up


### 2021-06-14

**norswap** 00:51
Makes sense. Is that linearity undesirable somehow however?

**kevaundray** 09:47
Hmm, I don't think G2 points are used for commitments. The hash function is not that important IIUC because you always reduce to a field, so you could use sha512 and then reduce for example, instead of sha256

**kevaundray** 09:48
I don't think it is undesirable, but because polynomials are over fields, you need to convert the commitment to a field which can be done using `hash_to_field(bytes : Vec<u8>) -> Field`

**mrsometwo** 14:10
I'm confused. Why is chosen to make withdrawals only possible after the merge instead of directly accepting withdrawals towards other ETH2 addresses? Also, is there anywhere a roadmap with approximate dates towards withdrawals or next phases?

**pietjepuk** 18:17
There is no such thing as ETH2 addresses, so I'm not quite sure what it is you are referring to. There is no approximate dates roadmap, best is to just lurk here from time to time to see what the progress / rough consensus is among client teams.

**Deleted User** 21:12
Hi! I hope this is the right channel, anyway I'm new to Ethereum and I was wondering.... What's the point of publishing a contract on Swarm ? I can't find anything in the docs


### 2021-06-15

**norswap** 02:05
How important is EVM performance to the Ethereum ecosystem in general? I see some effort has been put into optimizing it (there's a WASM backend via LLVM, and not just a naive interpreter), so it must not be irrelevant. Is there any point of trying to squeeze more performance out of this thing? (And what was the point to being with? Help miners construct a blog faster?)

**rapemachine90008932** 02:32
how would one go and fork monero

**rapemachine90008932** 02:32
is it possible?

**empiricalidiot** 02:43
hey everyone
how is iveryone doing
i work at a crypto research newsletter im looking for an ethereum developer that develops with Rust to do a small interview
anyone interested pm me

**kolbyml** 02:55
Yeah you could fork Monero pretty easily.

**kolbyml** 02:55
I mean fork Monero can mean many things though

**darrenso7817** 08:31
Hey, everyone! It's been a while since I coded Solidity on Remix (mainly use my own TextEditor) and i was wondering if remix removed the "Deploy & Run Transaction" plugin? I can't seem to find it.

**yperbasis** 08:44
EVM performance is important, but at the moment pure computational performance is not the main bottleneck (though it probably holds the second place). The top performance bottleneck is state (accounts, storage) access (reading & writing). That's why efforts like improved DB layout in Erigon are so important (https://github.com/ledgerwatch/erigon#key-features). For potential future improvements see Vitalik's https://hackmd.io/@vbuterin/state_expiry_paths

**norswap** 11:04
Thanks! That's helpful. Besides improved DB layout, is there also some caching being done in Ethereum nodes typically? There must be some state that is accessed exponentially more often than other, no?

**yperbasis** 11:09
Yes, typically Ethereum nodes cache hot data


### 2021-06-17

**madhavanmalolan** 04:49
Makes sense, thanks <@!420951281910284289>

**newweiv** 13:12
i'm trying to learn about computer networks, and have a question abt the devp2p protocol. Is ethereum built on top of the internet, that is, does it use TCP/IP as its underlying transport and network layers?

**norswap** 14:01
I'm trying to wrap my head around EVM CALL vs CALLCODE vs DELEGATECALL
- in CALL,  we have the "default sender" (i.e. the origin for the initial call, or the contract that caused the call), the value and the recipient are freely specifieid
- in CALLCODE, we still have the default sender, but the recipient is the current account (= default sender), value still freely specified
- in DELEGATECALL, we the sender is delegated (i.e. it's the current call's sender), the recipient is the current account, and the value is also delegated

What I don't get:
1) Why is the value delegated in DELEGATECALL? Aren't there cases where we would like to delegate the sender but not the value?
2) There is a notion of memory I'm probably hazy on. Contracts can access memory (e.g. data declaration in solidity). Memory is addressed via some sort of key (right?) and scoped per account (you can't touch other's account's memory - can you read it however?).
3) When using CALLCODE or DELEGATECALL, you let code you don't own make modifications to your memory (as you set the current account as the recipient). Does this code (typically library/utility function) perform some kind of check to see what recipient it is called with? (e.g. via a check on `this` in solidity) ? (This would avoid cluttering the utility contract's state - though of course the sender would pay for it if that's the case.)
4) On the net, many people seem to say that CALLCODE is essentially deprecated in favour of DELEGATECALL. Are there any legitimate uses for CALLCODE?

**norswap** 14:05
Yes, see https://github.com/ethereum/devp2p/blob/master/rlpx.md
At this point in time, it's not really possible to send things that are not IP over the internet. It's very difficult (because of all the middleboxes) to send things that are not either TCP or UDP.

**newweiv** 16:10
thank you. is this just because all the ISPs run IP on their routers and infrastructure, and how the internet has already been designed?

**norswap** 16:26
Yes, IP is the network layer, which allows routing packets between hosts on the network. Underneath is the datalink layer, which only allows point-to-point (two directly connected nodes) communication. It's not that we couldn't do something else than IP, but all intermediate nodes on the network would need to know about it.

If you're interested in pure networking, I very highly recommend this textbook: https://www.computer-networking.info/2nd/html/
here's the part about the networking layer: https://www.computer-networking.info/2nd/html/protocols/ipv6.html


### 2021-06-18

**newweiv** 01:54
awesome, thank you!

**expandrums** 18:57
is this the right discord for eth mining?

**timbeiko** 19:24
<@!542445068204769289> not really, no. I'm not sure if there is a server dedicated to mining.

**expandrums** 19:24
thanks

**kattyman** 19:41
How do i set up a solidity smart contract to always automatically execute whenever the contract receives money? Please reply to this message so i get a notifcation.

**trent_vanepps** 21:34
i'd check out r/ethermining or /gpumining on reddit


### 2021-06-19

**sky.cactus** 02:52
https://discord.gg/ZgcHACckmg

**uink45** 05:48
As Ethereum is going through updates, will the yellow paper be updated with the changes made?

**pietjepuk** 07:21
it has been so far

**dr.mortal6969** 14:33
hi I'm so confused

**dr.mortal6969** 14:34
so EVM have every copy of every smart contract in the network

**dr.mortal6969** 14:34
[attachment: Screenshot_20210619_003346.jpg]

**dr.mortal6969** 14:35
but really i don't understand this

**dr.mortal6969** 14:35
the state updated in every node bcuz they are related on hashes.

**dr.mortal6969** 14:35
now I'm onto the learning

**dr.mortal6969** 14:35
process

**dr.mortal6969** 14:36
If u can pls help me on this?

**dr.mortal6969** 14:36
the question is how EVM change the state of eth network

**modernlegend.** 21:31
Hi guys, Eth-curious normie backend-dev here. Echoing <@!730609958638321694> 's question a bit, I've been reading Andreas' 'Mastering Ethereum', and noticed he mentioned that each transaction, when mined, updates the "singleton state" of Ethereum. I'm trying to understand what the quality of "state" is here - is each node holding an in-memory store of the entire current state of ethereum (seems like an impractically large ask), or is the singleton state simply the modified stored ledger. That is, is the "singleton state" 's representation an in-memory one, or a storage one?


### 2021-06-20

**sky.cactus** 02:28
Yes, every node has a full copy of the entire state of Ethereum.  Essentially replication factor of as many nodes as there are in the network.

**sky.cactus** 02:29
As to whether each node stores state in memory or on disk is dependent on the specific client, but most store everything on disk with perhaps some in memory caching for performance optimization.


### 2021-06-21

**justanapproachablegasstation** 00:34
Like how it changes on the image you provided, or in general?

**modernlegend.** 03:50
Got it, thank you! And when it's time for a node to execute the transactions of the newest mined block (that has been approved by the network), for each transaction, I imagine the node is loading into memory the state of the two accounts involved (i.e. an EOA transferring ether to another EOA, or an EOA calling a function in a contract account), executing the relevant code, causing state transition, and then persisting the state changes to disk (e.g. persisting new account balances or contract state). Is that right?

**jammutkarsh** 05:26
Hey, I being learning about roll ups in ETH, and what in simple terms i can conclude its functioning is like git/github. we creates a project(a blockchain like ETH). Create a branch(the roll ups){branch in branch is also possible}{Layer 2 and so on }, test features(Validate small transactions of EThH or data). Then when the process is complete you merge the sub branch to the master branch(Layer 1 of ETH). 

Correct me if I am wrong?

**.themystery** 10:40
I was going through ERC777. But couldn't figure out if there is a way to find which token is received is received by a contract through the data received in the tokensReceived hook?

**jgm** 11:01
`msg.sender` will be the address of the token contract.

(Note that this is not really an R&D question; you'd be better off in the CryptoDevs discord)

**sriharshakaramchati** 14:11
We will be mastering Ethereum along with a group of 7 curated crypto enthusiasts. We read this book together and have discussions whenever someone is stuck. We start this Wednesday. If you are interested fill this up, I'll reach out to you. : https://forms.gle/oEt8N7sPKYmz5yP46
[attachment: WhatsApp_Image_2021-06-18_at_4.02.17_PM.jpeg]

**zak1the1** 15:44
Is ethereum good

**.themystery** 17:31
Thanks. Will ask in the appropriate channel going forward.

**scottypoi** 19:35
Want to learn about SSZ - SimpleSerialize?
Now www.ssz.dev has a VISUALIZER that offers a window into the Merkle-Trees that enable Eth2.0.
https://youtu.be/rUe53fSrN2M

**zak1the1** 22:02
Yo

**zak1the1** 22:02
Do u guys think I should get some ethereum rn as a first time

**djrtwo** 22:06
This is not a good chat for asset speculation. I suggest you checkout ethfinance subreddit -- https://www.reddit.com/r/ethfinance

**modernlegend.** 23:41
Hey guys, question about smart contract destruction. I read that the original author can destroy any smart contracts they created with a "SELFDESTRUCT" opcode.  Wouldn't this be a vector for malicious activity? Presumably most participants engaged in such contracts are not considering the option of the author destroying the contract and its associated state, which could potentially wipe funds the participants had believed to be securely held in escrow via the contract.


### 2021-06-22

**dr.sadge** 03:50
gonna checkout this book too

**sky.cactus** 04:03
Users should be very cautious about any code that can be destructed.

**modernlegend.** 04:21
Okay, so is the implication here that the onus is on the participant to audit the contract first and see if it permits the destructive opcode?

**sky.cactus** 04:34
Yes, people should not be using random contracts that they don't have some reason to trust.

**sky.cactus** 04:34
Usually this means via some preexisting trust network.

**modernlegend.** 04:41
Got it, thank you

**dr.mortal6969** 17:36
what type of smart contracts should ppl trust? I'm creating a DeFi so I'm concerned

**timbeiko** 21:43
<@!437879562894966785> it's not the number of zeros that matter, but the fact that you _start_ with the address, vs. the private key. It's easy to go from private key -> address but impossible to go from address -> private key, so if you choose an address at random, then the odds are that it is a "burn address" because no one has the key for it

**jgm** 21:57
Is there any reason not to just use `0x00` as your burn address?

Anything with a lower number of leading 0s will have lower security, by definition.

**trent_vanepps** 22:06
for anyone learning solidity / application layer development, there's a growing community on Reddit

https://reddit.com/r/Decentralized101/

**jgm** 22:08
https://etherscan.io/address/0x000000000000000000000000000000000000dead is a relatively well-known alternative if `0x00` is not suitable

**sandra_johnson** 22:19
Apologies to interrupt this interesting conversation! I am looking at uncle rates, and wondering what I should consider to be a low, medium or high uncle rate (e.g. is any rate less than or equal to 5% low, etc?)

**paperliss** 22:22
Never mind, after looking closer, I realised the rest of the digits are just meme numbers

**timbeiko** 22:28
<@!437879562894966785> they are, but given the large combination of potential "meme endings", it may be worth being a bit skeptical of the address. They could have included 1 or more instances of "42069" and mined for any address that finished in N occurrences of that (or other "meme strings")


### 2021-06-23

**norswap** 13:45
Question about https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients-part-3/
> By addressing the data by it's path in the trie, we can eliminate the need to walk down the trie and instead have O(1) access for leaf data. If you recall, the naive GetNodeData style approach ends up requiring on average seven network round trips to access the data stored in the trie leaves.

I'm not sure I understand why that is. <@!364458974906548225>

**norswap** 14:16
Other question: do non-miner nodes validate transactions before propagating them via gossip?

**pipermerriam** 14:54
You can probably answer this with a little reading of client TX pool code

**norswap** 14:58
Alright, I'll put that on my todo then

**norswap** 15:01
What about that other questions, I thought that with `GetNodeData`  you could simply pass a hash (=key) in the trie and get back the node?
Unless I'm misinterpreting the spec and the hashes passed to `GetNodeData` are actually the hashes of the nodes along the path?

**Deleted User** 18:39
hi, I'm new here to Ethereum in general. I've gone through & setup a GETH full node (fully synced already). I'm curious if I need to do anything like port forwarding to allow incoming connections so I can begin being useful & contributing to the Ethereum network as a whole. I've been able to do this for other projects like running a full Dogecoin Core node, but I can't find anything similar to how to set up for incoming connections for GETH. Any place I should be looking, or am I barking up the wrong tree? 🙂 Sorry in advance is this is not the correct place to post this question - I'll happily move it to where ever is suggested. Thank you 🙂

**Deleted User** 18:40
first thing I'd like to do is become useful to the network with my full node, second is figuring out how to use it for my own transactions to reduce fees


### 2021-06-24

**trent_vanepps** 02:27
if no one is able to help here, I'm happy to link you to the Geth discord, there should be someone there who can help!

**Deleted User** 03:45
Appreciate it! Think I got it going now. Got the right ports, etc. 🙂 appreciate it

**samsaffarian5116** 12:54
Hi all! For my master's dissertation I am aiming to interview a bunch of developers to explore blockchain governance mechanisms in detail. I would really appreciate it if anyone would be willing to participate. Please let me know if this is something that sounds interesting to you, and I will provide more detail.

**norswap** 14:16
for posterity: they validate account nonces & balances
https://github.com/ethereum/go-ethereum/blob/9e23610b0f49c5b9b173825d74507461452741cf/core/tx_pool.go#L596-L604

**trent_vanepps** 17:35
do you have a link to a description of your research?

**trent_vanepps** 17:35
will help people decide if they can be of help

**modernlegend.** 18:05
Hey friends, qq about Ethereum and relational data. If Ethereum is going to be the "app store" but for dapps, I'd imagine the infra needs some sort of analogue to the relational databases of the app world. E.g., say I wanted to build a decentralized ride share app (same concept, just no middlemen taking cuts), in order to pull that off I'd still need users with accounts, ride history etc, and would need to both store/query that info. Does Ethereum natively offer this functionality, and if not, how would I obtain it?

**hydralisk5274** 20:09
Hello!
I am doing a postgraduate course (Strategic Management in Software Engineering) and I want to do a job related to Ethereum, is there a place where you can see the lines of research or topics to investigate?
I calculate that I can do some job around 100 hours of work


### 2021-06-25

**samsaffarian5116** 10:54
Hi Trent! I have an informed consent form which provides all relevant details. As far as judging whether people can be of help, all that is required is that the developer has spent time developing on blockchain platforms so far as they can speak about their experiences and thoughts regarding the governance mechanisms they are subject to in detail.

**norswap** 14:22
In https://dankradfeist.de/ethereum/2021/02/14/why-stateless.html

> Because if we go all the way, the executable Eth1 blocks can become a shard. Note that in the executable beacon chain proposal, all validators have to run the full Eth1 execution all the time (or they risk signing invalid blocks).

I'm don't get this. After the merge, why should validators on other shards need to know about the state of the Eth1 shard (or risk signing invalid blocks)? Shouldn't the state of the beacon chain be enough?

**potuz** 14:59
There are no validators on other shards that are not validating the beacon chain. And for the latter you need the ETH 1 state

**newweiv** 21:34
when you download a client, like geth or parity, does this include mining software for solving pow? i'm reading about the devp2p protocols, and it says "nodes must exchange pending tx in order to relay them to miners"...from what i understand, a node is not trying to solve the PoW hash puzzle that miners are, but is doing everything else like verifying, relaying tx, keeping track of blockchain state etc. Is there some option in the client software that "turns on mining". what's the difference between miner & node at an implementation level?


### 2021-06-26

**sky.cactus** 03:50
Some clients including mining capabilities.

**newweiv** 20:10
thanks, just continuing past convo here but anyone feel free to chip in. i read the RLPx transport protocol u linked. it says in the 1st line that it is a "TCP-based transport protocol used for communication amongst Ethereum nodes". 

So does this mean RLPx is built on top of TCP? In that case, would the networking stack look something like (from bottom-up): PHYSICAL:LINK:IP:TCP:RLPx:ethereum wire protocol. And why are two transport protocols needed? Does TCP provide the RDT service and RLPx something else?

**newweiv** 20:10
also, are there any other resources to learn about these protocols/background besides the devp2p github repo


### 2021-06-27

**andrewhong5297** 18:05
I started playing with rust and solana to see the differences between solidity smart contracts, and am already starting to see how rust is much better. Theoretically, what would it take to implement rust based EVM smart contract compiler?

**andrewhong5297** 18:05
trying to understand the barriers here better, thanks 🙂


### 2021-06-29

**norswap** 13:29
Stack: Yes that's a correct assessment.
TCP just lets you transport a "byte stream"
From what I gather here https://github.com/ethereum/devp2p/blob/master/rlpx.md, RLPx adds encryption, a packet format, and "capabilities" which seems to a scheme for versioning the protocol and adding extensions to it (such that if both nodes support the same capability, they can do extra fancy stuff). Unclear from skimming the spec if there are any standardized capabilities besides "p2p" which seems is always required.

**norswap** 13:29
Probably looking at implementations is your best bet

**newweiv** 22:26
is there a lot of active research being done on the networking layer? or is that more or less stable. it seems to me that there is much more activity on the consensus, application layers with PoS, cryptoeconomics, cryptography, evm, etc.


### 2021-06-30

**norswap** 12:20
check this: https://www.notion.so/norswap/State-Expiry-Statelessness-in-Review-8d531abcc2984babb9bf76a44459e611#621e2a542e8c4bc683089e7955ce0d36
(you might have to read the rest for context though 😅 )
but tl;dr: as there is a lot of work ongoing with state management, adapted network protocols might be needed
one such initiative that is already underway is the portal network, whose goal is to have light clients be able to request and share state while not holding onto the full state

**trent_vanepps** 14:05
you might be interested to check out Fe - syntax inspired by Rust and Python

https://fe.ethereum.org/

**andrewhong5297** 17:08
Oh awesome - thanks!

**newweiv** 18:48
I have a couple questions related to gas and tx:
1. If gas price can be set to 0, what incentivizes a miner to include it in
their block?
2. What if gas price is 0, but gas limit is incredibly high? Then this is a very
expensive or resource intensive computation, but there is no compensation for
the miner. What happens to this transaction? Does it stay in the pool or is it
eventually removed somehow? Since transactions can't be canceled, is the
sender's wallet now "stuck" and can never send transactions (due to nonces)?
if this is the wrong discord to ask these questions, feel free to direct me to the right one.

**trent_vanepps** 21:37
> 1. If gas price can be set to 0, what incentivizes a miner to include it in their block?

0 gas price tx are likely one of two things:

1. the miner sending their own transactions: eg. payout to mining pool participants. however, it's not truly "0 gas price," because there is the opportunity cost of including someone else's paying transaction + the MEV opportunity that might arise from that.

2. the result of an off-chain agreement, where the Miner is still paid, but it doesn't get recorded onchain. this can be either in ETH, or some other token. eg. Flashbots and MEV use this. this is also sometimes called a "Direct to Miner" transaction


### 2021-07-01

**newweiv** 01:19
i see. thank you. this might not be possible, but what if i created my own wallet, and sent a transaction with nonce 3, skipping 1 and 2. Then I generated thousands of transactions, with nonces 3, 4, 5, 6,...etc. and sent them to the network. Based on my understanding of nonces, they are not part of account state and are generated dynamically and keep track of an accounts confirmed txs. Also, they establish an order to transactions, in that if nonce n-1 is not confirmed, then tx with nonce n will not be. so since i didn't create tx with nonce 1 and 2, then will these just sit in the network and take up resources?

**newweiv** 01:19
wait the above is flawed cuz wallets don't decide nonces, its calculated dynamically by clients counting the number of confirmed tx from an account

**newweiv** 01:21
wait so what if i sent a tx with 0 gas price, and this will probably not be included in a block for awhile (idk how long). then i spammed a few thousand transactions, all with 0 gas. they would just sit in the miners tx pools, right? is there some way to mitigate this, perhaps clients have some rule to drop tx after some time?

**chopsueyiscool** 02:54
So this is the "main" eth discord right?

**trent_vanepps** 04:05
there might be others. but yes, this is the main research discord

**pelumi.** 06:59
Sad i missed this...is it still on? and how can I participate?


### 2021-07-04

**hrkrshnn** 20:24
Do you have specific comments on what's better?

**andrewhong5297** 20:31
Better compiler/vs code extensions, math support (with any module crate too), standardized error/revert messages using crates to start with

**andrewhong5297** 20:32
I also like traits + structs + impl better for complex data types

**andrewhong5297** 20:33
Also just the main language used by top other chains in general

**andrewhong5297** 20:33
Overall dev experience is still better on EVM tho but can't say for what that might be like a year from now

**andrewhong5297** 20:34
Doing a write up on this rn

**hrkrshnn** 20:37
Nice. I would like to read it after it's finished!


### 2021-07-06

**andrewhong5297** 02:26
not really a comparison of rust and solidity, but I did do an ecosystem comparison of solana and ethereum https://twitter.com/andrewhong5297/status/1412233198101319686

**andrewhong5297** 02:26
or the notion page if you want to skip the thread summary https://www.notion.so/Solana-Rust-Intro-for-Solidity-Devs-e27d881a14794a3199514336ee032d0c#eb143eaecb5c4ff4a5d7129826df83c8

**newweiv** 21:51
why does node discovery protocol use UDP as underlying transport protocol, and not something else like TCP? I've brainstormed some reasons as to why, but I'm not sure if my reasoning is sound:
- Node discovery requires low latency. But what is so important about finding nodes quickly?
- Node discovery can tolerate some packet loss. This means that ping, pong, find_node, or nodes packets may be lost, and it is said in specs that the sender should not resend the request. This seems like an added pain—why wouldn't we want reliable data transfer? But I suppose the network can tolerate loss since losing a NODES packet is not critical—the sender can always send a request later
- The biggest reason why I can come up with why UDP was chosen over something like TCP is that the services provided by TCP are simply *not needed*, and just cause additional unnecessary overhead. The req/res pairs such as ping&pong, find_nodes&nodes, aren't really "connection-oriented". Nodes aren't going to maintain lengthy connections with each other, and continually transfer data—instead, they just periodically send pings, and send node requests when they need one. This fact, plus the fact that UDP has lower latency, makes UDP the transport protocol of choice.


### 2021-07-07

**nishant0** 03:33
This also might help explaining the reasons UDP was used
https://github.com/ethereum/devp2p/blob/master/discv5/discv5-rationale.md#why-udp

> Node discovery can tolerate some packet loss. This means that ping, pong, find_node, or nodes packets may be lost, and it is said in specs that the sender should not resend the request. This seems like an added pain—why wouldn't we want reliable data transfer?

Being able to tolerate packet loss is a good thing, especially in the context of building your internal peer table quickly. It would give nodes the ability to function in the event of bad connectivity or allow implementations to throttle excessive inbound traffic.    The purpose of discovery isn't to be relaying real-time data, so packet loss isn't a big deal here.

**modernlegend.** 14:53
what makes rust better in your opinion?

**andrewhong5297** 16:56
See my latest messages here


### 2021-07-10

**Deleted User** 12:49
Hey guys, Im sorry if its the wrong place to ask this, but why do uncle blocks rewarded in ethereum blockchain, but orphaned blocks on bitcoin are not rewarded. Im looking to learn a bit more on this

**ghosts_in_the_code** 13:00
eth has 13-15 second block time, bitcoin has 10 minute. its possible for eth miners to accidentally mine uncles due to a few seconds of communication latency, so they are also rewarded to smooth variability in rewards. not so for bitcoin miners

**Deleted User** 13:01
Okay, that brings me to another question, why does eth have variable blocktime?

**djrtwo** 13:02
that is a target and is a parameter set in a mining protocol. mining is a poission process around that target. Bitcoin has variable block time as well

**Deleted User** 14:18
Is there a resource with the list of all operations that can be done are listed with their fixed gas limits? I want to learn why those operations have been fixed with that specific gas limit. (ex : addition requires 4 gas, sending transactions has 21000 gas limit etc)

**jgm** 14:21
https://ethereum.github.io/yellowpaper/paper.pdf gives the values.  The "why" is generally down the relative amount of resources used by the opcode (for some theoretical combined cpu/storage resource)


### 2021-07-12

**alyeska_97** 20:09
What is the difference between the priorityFee and the regular Fee? I thought everything but the baseFee was sprinkles on top of the cupcake for the miner to eat?

**timbeiko** 20:22
<@!606706391809392650> the priority fee is the part of the transaction fee that goes to miners, whereas the base fee is what gets burnt. Because the base fee can vary from block to block, transactions set a "max fee" (the max total they want to pay) and if the base fee ends up being lower than that, they get a refund for the difference.

**timbeiko** 20:22
For example, if the base fee is 10, I set a max fee of 20 and priority fee of 2, then I'll pay 10 + 2, and get a "refund" of 8 gwei


### 2021-07-15

**Deleted User** 10:58
Hello guys, I was wondering if you are aware of any staking smart contract taking time into consideration? many thanks!

**sky.cactus** 11:06
This isn't the appropriate Discord server to ask about such things.  This server is for Ethereum core development and research.

**Deleted User** 11:15
I am doing research... where should I ask then?

**sky.cactus** 11:26
This server is for research about the Ethereum core protocol and client development.  You can try Reddit or Twitter for questions about apps built on Ethereum, or just internet searches.

**seroze1** 18:03
1) what is the use of merkle trees, so given two lists of data of same size,  merkle trees can help us figure the index at which first mismatch occurs, across  those two lists.

**alyeska_97** 18:29
Let us say that there is a block of tx limit `n` that a miner is mining.   There are more than `n` txs in the tx pool to pick from.

People can get MEV by front-running a tx, or buying an asset before someone else buys it, so that they can sell their shares for a higher price.  The method for doing this is to make their tx’s gas price is higher than the tx price of the tx they are front running (still a bit confused why miners look at gas price instead of just gas price * gas used?)

When the miner is adding txs to a block, as long as they add the n most profitable txs, in ANY order, they will make the same profit (unless they are front-running txs in the block themselves :P)

So how exactly does making your tx price higher than another tx help you front-run?

**alyeska_97** 18:37
Thank you! Also, do you have any idea why we are calling the max priority fee the `maxPriorityFeePerGas` and the max totalFee `maxTotalFeePerGas`? It seems from name that these two things should be acting as conversion rates, but instead they "are" the fees.

**timbeiko** 18:48
Because the fee is a per-gas cost

**timbeiko** 18:48
So if the maxPriorityFee is 10 gwei, you aren't paying "10 gwei" for your transaction, you are paying 10 gwei * gasUsed

**seroze1** 19:01
can you point out the repo where i can check this?

**alyeska_97** 19:07
So the actual maximum total Fee you can Pay is:
Min( `baseFeePerGas` +`maxPriorityFeePerGas`, `maxFeePerGas`)?

**timbeiko** 19:26
There isn't really a repository for this... it's basically just that `maxPriorityFeePerGas` and `maxFeePerGas` replace `gasPrice`.

**timbeiko** 19:26
`gasPrice` is the same: a gas price of 10 gwei doesn't mean you pay 10 gwei for your transaction, it means you pay 10 gwei _per unit of `gasUsed`. In a way, the 1559 terms just make this more explicit

**timbeiko** 19:29
There only time where you pay `maxFeePerGas` is if `baseFeePerGas` + `maxPriorityFeePerGas` == `maxFeePerGas`, so in other words, that `min()` function is a bit redundant given the only time where the right term is the `min`, it's equivalent to the left one.

**timbeiko** 19:29
The best way to think of `maxFee`, imo, is as a "buffer" in case the `baseFee` moves between when you send the txn and when it gets included.

**timbeiko** 19:30
For example, if the current base fee is 100, and you send a txn with a `maxFee` of 100, and the block was >50% full, then you wouldn't get included because the next block's `baseFee` would be >100

**timbeiko** 19:32
So if, instead, you use a `maxFee` of 200 (and say a tip of 5), then you get the following scenarios:

If included in current block (`baseFee` =100), then you pay 100+5, and get a 95 gwei per gas refund. 

If that block was 100% full, `baseFee` in next block = 112.5, so you pay 117.5 and get 82.5 as a refund. 

If _that_ block was also full, then you'd pay ~130, and get a refund of ~70, etc.

**alyeska_97** 19:50
Got it, that is helpful! Kind of like a safety mechanism 😄 

I am curious to know if you guys check the `maxPriorityFeePerGas` to make sure that the current `baseFeePerGas` + `maxPriorityFeePerGas` is <= `maxFeePerGas`?

**timbeiko** 19:51
You can't check against the `baseFee` easily, but the clients don't allow `maxPriorityFee` to be larger than `maxFee`

**timbeiko** 19:51
It's OK to send a txn where `maxFee` < `baseFee` (but it may get removed from the txn pool), it's equivalent to sending a transaction today which is lower than the current `gasPrice`: it likely won't get mined, can get forgotten, etc. but if you're lucky it may be mined cheap when prices drop


### 2021-07-16

**sky.cactus** 05:02
<@606706391809392650> <https://eips.ethereum.org/EIPS/eip-1559> See the code, which actually calls the variables `xPerGas` to be explicitly clear.  People often shorthand that in casual conversation is all.

**jnftfi** 11:27
Greetings all, we just open-sourced a python (cadCAD) based Ethereum Economic Model that we built in collaboration with the Ethereum Robust Incentives Group, and that was funded by the EF ESP. The following tweet has most info. In case there would be interest, we are happy to answer questions of researchers intending to use the model, or to do private onboarding sessions. We hope it will be useful to the community.

**jnftfi** 11:28
https://twitter.com/CADLabs_org/status/1415986905485910023?s=20


### 2021-07-19

**0xrajeev** 15:01
Hi Folks. Some of you (may know someone who) may be interested in an upcoming bootcamp for smart contract security auditing. This is funded by an EF ESP grant and sponsor partnerships with ConsenSys Diligence, Sigma Prime and Trail of Bits. Please consider taking a look and spreading the word.

See: https://twitter.com/0xRajeev/status/1416793642182737920


### 2021-07-21

**hack3r_0m** 14:10
hello,

can anyone help to calculate “probability of reorg” vs “no of confirmation/blocks” ?
I didn’t found anything which gives detailed calculation on this for e.g 6 block after given block will have x% probability of reorg, etc.

**hack3r_0m** 14:12
not sure which is correct channel to ask this question, any help is much appericiated:).

**seroze1** 18:03
can an account be associated with multiple codes or only atmost one code

```py
@dataclass
class Account:
    """
    State associated with an address.
    """

    nonce: Uint
    balance: Uint
    code: bytes
    storage: Storage
```

**seroze1** 18:04
here the code attribute is of type bytes,

**seroze1** 18:06
are my statements correct
1) if code of an account is empty, it is a normal account of a user. 
2) if code of an account is non-empty, then it is a contract account. 
3) an account can be associated with atmost one code (one contract )

**seroze1** 19:23
what do we store in storage trie


### 2021-07-22

**dr.sadge** 05:14
Finished mastering ethereum book. What should I learn next? Interested in both protocol and dApp topics

**seroze1** 06:32
can you tell me what is the usage of storage trie?

**dr.sadge** 07:41
try this? https://ethereum.stackexchange.com/questions/67968/what-kind-of-data-is-in-storage-trie

**ralexstokes** 15:52
sounds right! once some EVM bytecode has been deployed to a particular address, there is no way to change it (although if you are curious i believe CREATE2 opcode has introduced some caveats to this...)

**seroze1** 19:46
<@!272599329426898947>  i went throught the post that you shared, and also through this link mentioned in that (https://medium.com/cybermiles/diving-into-ethereums-world-state-c893102030ed),

it said "The storage trie is where the smart contract data is stored,"

There is an attribute called codeHash per account right,  i am assuming that will store the hash of the contract created by the account. 

also ``Storage = Dict[Bytes32, U256]``  is mentioned in eth1.0-specs repo,  for me this seems like per account you are storing multiple (Bytes32 is key, U256 is value) pairs, what  does this key, value pair mean for an account.

**olivamadrigal** 22:37
May someone please clarify for me what is the crypto used on Ethereum: 
This book says: https://www.oreilly.com/library/view/mastering-ethereum/9781491971932/ch04.html
Says that “There is no encryption as part of the Ethereum protocol—all messages that are sent as part of the operation of the Ethereum network can (necessarily) be read by everyone. As such, private keys are only used to create digital signatures for transaction authentication.”

But this source https://research.nccgroup.com/2019/12/20/passive-decryption-of-ethereum-peer-to-peer-traffic/ says the opposite: 
“The RLPx protocol, used in the current version of Ethereum, defines the transport protocol used to encapsulate Ethereum RPC messages. …
In short, Ethereum nodes use Elliptic Curve Diffie-Hellman to derive a shared secret for the RLPx session. This shared secret is then used with a key derivation function to derive a key for encryption and authentication. The derived keys are used by the peers to encrypt and authenticate network-layer messages.”

**protolambda** 22:38
The first is about public data, the second about communication between two peers on the network.

**protolambda** 22:40
Just like this discord is readable by everyone, but we still use TLS. Two entirely different security concerns

**olivamadrigal** 23:31
The application data gets encrypted by RPLx (transport security (L4), and that which becomes the layer 3 payload, is also encrypted?

**olivamadrigal** 23:46
Ethereum uses RLPx as transport layer security to establish tunnels between peers?

**olivamadrigal** 23:47
In other words, can someone give me a crypto relveant list of the protocol stack used in layer 4 and layer 3 for Ethereum?


### 2021-07-23

**sky.cactus** 06:06
No.  No code could mean not-yet-deployed contract or self destructed contract.

**sky.cactus** 06:07
Also, create2 allows replacing code for an account if you use it in certain way.


### 2021-07-24

**catalina.jpg** 16:44
hey is this where we can ask for help about ETH?

**pietjepuk** 16:48
I'd say this server is about R&D discussion (and <#672059911034634243> is related to R&D). You can try <#595721451651465227> , or ethereum's stack exchange, reddit, or a discord more specific to your question

**catalina.jpg** 16:50
Well I have one small problem with my code

**catalina.jpg** 16:50
and I much prefer if it was over on discord

**pietjepuk** 16:50
I guess the dApp discord is better suited for that

**catalina.jpg** 16:51
let me see if I can find an invite for it

**pietjepuk** 16:51
https://discord.gg/5W5tVb3

**catalina.jpg** 16:51
Thanks


### 2021-07-29

**sriharshakaramchati** 12:17
**Write your first smart contract using Solidity from scratch in 30 minutes.**

Hello!

I have crafted a 30-minute blog to get you started with Solidity programming language. You will learn to build a smart bank with Solidity that isn’t a toy; Purely for beginners. I'll be guiding you whenever you are stuck.

DM me to get the link to the blog if you are interested. Also, feel free to ask the dumbest of the dumbest questions, I am more than happy to help.


### 2021-08-01

**jammutkarsh** 14:14
What is the size of a block in a blockchain? is it incremental(increasing) or static?

If its *incremental* then if I'm a participant  then how will I store the block in ever increasing network if I have limited space on the device?

if it's *static* then how is data distributed in the block in ever increasing network? will I not have the copy of every data in the chain?

**pietjepuk** 14:31
If you google for something like "ethereum blockchain size stackexchange", you'll find plenty of discussion. See e.g. https://ethereum.stackexchange.com/questions/95029/ethereum-blockchain-size-growing-forever


### 2021-08-03

**jacknelson** 20:03
anyone have any recommendations for learning about smart contracts

**jacobkaufmann** 21:58
The solidity and open zeppelin docs are a great place to start. And if you want something hands on, the cryptozombies tutorial is really nice

**jacknelson** 22:17
Thanks!


### 2021-08-04

**slavaukrop** 08:23
Hello guys! I want to learn solidity and smart contracts, but i don`t like Remix ide. I tried to set up vscode and truffle, and deployed my contract to ganache. How do i access contract methods from ganache CLI? Help me pls

**sky.cactus** 08:24
Please seek out ganache support.  This server is for research and development of Ethereum itself, not all of the stuff built on top of it.

**slavaukrop** 08:25
oh, sorry, thx

**burpnado** 14:29
How do I get current miner.gasLimit setting from a running geth node?

**timbeiko** 17:53
I don't think you can (might be wrong!) but you can set it via JSON RPC to what you'd like it to be: https://geth.ethereum.org/docs/rpc/ns-miner#miner_setGasLimit


### 2021-08-05

**jnftfi** 12:39
Just in time for EIP-1559 launch: we just added a little web front-end to the open-source cadCAD/radCAD model Ethereum Economic Model shared here earlier. It's quite fun, hope some here will find it useful. We are always super grateful for feedback and suggestions (contact@cadlabs.org).

**jnftfi** 12:39
https://twitter.com/CADLabs_org/status/1423254314370441216?s=20

**saspiron** 14:55
Hey guys, having issues with @walletconnect/truffle-provider not sending the transcation after being connected?

**saspiron** 14:56
I also having issues with truffle-ledger-provider

**saspiron** 14:56
Looking for a good way to use my ledger to deploy a contract

**trent_vanepps** 15:26
you'd probably be best served reaching out to truffle or walletconnect


### 2021-08-08

**dod4ufn** 17:19
Where could I request for some Kovan testnet ETH? I tried some faucets but 0.1 keth isn't enough 😅

**jazzy0verflow** 17:19
my bad didn’t see that .1 wasn’t enough

**jazzy0verflow** 17:19
But yeah huge bummer official faucet has been down for a while


### 2021-08-09

**fleefromevil** 22:45
Hello!
I bet this question has been asked a million times before, but where should one start in learning development on the Ethereum blockchain? Are there any really good free guides out there that everyone who is involved knows about?

**jeffamazon** 22:46
https://cryptozombies.io/en/lesson/1/chapter/1

**fleefromevil** 22:46
Thank you so much!

**jeffamazon** 22:48
My pleasure


### 2021-08-10

**_hashes** 02:43
With the london hard fork, do I need to send my ethereum to a conversion contract? I am wondering if I need to take my crypto out of my hardware wallet.

**juliantg** 07:48
No basically only a new transaction type was added, this does not influence your balance

**abcoathup** 11:01
https://docs.openzeppelin.com/learn

Disclosure: I used to be the Community Manager at OpenZeppelin and worked on the Learn Guides

**fleefromevil** 12:08
Thank you man! I really appreciate it!

**urban306** 22:52
I there anyone here I can talk to about being scammed?

**abcoathup** 23:40
MyCrypto have info on staying safe
https://support.mycrypto.com/staying-safe


### 2021-08-11

**strangenoob** 10:50
Hello Everyone,
I am working on a DeFi App for a College minor project. Where can I get help to ask some doubt?

**pietjepuk** 11:39
r/ethdev, maybe on the cryptodevs discord (https://discord.gg/5W5tVb3), stackexchange

**strangenoob** 12:02
Okay Thanks

**eaoe** 16:39
We are looking to read the data from a 3 dimensional mapping on solidity using assembly 
Example : `mapping (address => mapping (address => uint256)) private _allowances;`

We know reading a two dimensional array could be done with the code below

`function getStorageValue(uint num, uint slot) public view returns (address result) {
    assembly {
        // Store num in memory scratch space (note: lookup "free memory pointer" if you need to allocate space)
        mstore(0, num)
        // Store slot number in scratch space after num
        mstore(32, slot)
        // Create hash from previously stored num and slot
        let hash := keccak256(0, 64)
        // Load mapping value using the just calculated hash
        result := sload(hash)
    } `

But failed to figure out 3 dimensional arrays.

To any Dev who knows how to do it, please share us your knowledge

**protolambda** 18:28
<@363955106850275331> I'm not a solidity dev, but iirc, for a nested map the separate keys are hashed together into one. You probably want to join an application-layer focused server for this kind of question. Here we just focus on protocol related things

**narli14** 23:07
Hi Everyone,

We're helping developers jump ship into crypto. We've been running courses and have been getting flat 10 NPS over the last two months. These courses are completely asynchronous.By the end of this month, we will cover all the competency path for beginners and intermediate level Ethereum and Solana development.

We're a Y - combinator backed company looking to help as many developers get started with crypto.DM me or join our Discord group to get started! 

Discord group link : https://discord.gg/hjgq5uzJ

Thanks!


### 2021-08-15

**seroze1** 19:34
how to check the java version  for EthereumJ?it is a depreicated project though

**marcel1no** 20:48
how can I decode log topics into something readable, e.g. `0x1d4adb0d180bb2314e75eb92129e14464833f51e8850e15230eac6ef66ba8048`?


### 2021-08-16

**norswap** 11:30
the build.gradle doesn't specify a version so it wil run with whatever you have installed
from a a quick glance it doesn't seem to use java 8 features, so anything 7+ should work
but yeah, don't use that - if you want a java node, use Besu

**norswap** 11:31
you need to know the topics you're interested in
you can just take a random topic and decipher it, because it's a hash
more info: https://ethereum.stackexchange.com/a/12951

**jacq404** 15:07
Hello, where to start with eth ecosystem and DeFi with a software engineer background ? Is the book "Mastering Ethereum" worth diving in (published in 2018) ? Which educational content would you recommend please ?

**alexanderg3458** 16:55
Hello ser, check dapp University on YouTube, I find his (Greg) tutorials to be a great way to get started with the Ethereum blockchain programing basics

**jacq404** 17:11
Thank you, will check !

**newweiv** 17:14
i found that book to be a really helpful overview. the dapp university i found to be less helpful, but that is just my personal experience since i tend to just end up copying on video tutorials

**alexanderg3458** 17:25
Good point. Maybe dapp University is alright for like a guided approach until you feel comfortable enough to develop by yourself

**jacq404** 17:49
Nice thanks, have you read any other book that would recommend ? I tend to prefer books than videos to be honest but both can be complementary

**newweiv** 19:19
it depends on what you want to work on ultimately in the eth ecosystem, but ethereum.org has good articles and the princeton bitcoin & cryptocurrencies also gives a pretty in-depth & rigorous overview of the tech in general


### 2021-08-17

**gman7968** 21:36
Anyone have an answer to this solidity question on stack overflow? It's regarding catching out of gas errors on internal tx calls

**marcel1no** 21:52
Will a transaction where the input bytes form an invalid request to the contract of the recipient address be considered as valid and added to the blockchain?

**gman7968** 22:51
https://ethereum.stackexchange.com/questions/107196/how-to-detect-out-of-gas-errors-on-internal-transactions-without-a-return/107229?noredirect=1#comment130892_107229

**gman7968** 23:04
https://ethereum.stackexchange.com/q/83836/

**gman7968** 23:04
neither of these have an answer it seems


### 2021-08-18

**void.xyz** 06:05
Hey guys, I have a (newbie) question about nonces and the mempool. My basic understanding is that the Ethereum network processes transactions sequentially, based on the nonce. So let's say I submit one transaction starting with nonce 0. But then I submit 5 other transactions with nonces ranging from 2-6. Then these transactions won't be included in the current block and will be waiting in the mempool (because the network is waiting for the transaction with nonce 1, which was never received).

**void.xyz** 06:05
So what's stopping someone from flooding the network with a bunch of transactions that don't have a sequential increment of nonces?

**void.xyz** 06:05
Would all these transactions just be stored in the mempool? Or is there a timeout mechanism?

**plebhash** 17:12
Hi everyone!

Once eWasm is introduced, will Ethereum 2.0 allow for forkless upgrades in a Polkadot-fashion?

**pietjepuk** 19:23
Ethereum doesn't do on-chain governance (by choice), so no?

**plebhash** 19:23
thanks! 🙏

**trent_vanepps** 20:00
ewasm has been shelved for now, is not an active research area


### 2021-08-21

**Deleted User** 09:08
Hi, can smart contract addresses be assigned ENS names?

**wingsofheaven** 18:39
Yes, the Ethereum foundation donation smart contract is set up with the ens address ethereumfoundation.eth for example.


### 2021-08-24

**Deleted User** 12:14
Noob question: Is it possible to create an ERC-20 token withouth gas-fee?

**sky.cactus** 12:17
No, and this isn't really the right place to ask that kind of question.  This server is for research and development of the main Ethereum protocol.  You may want to try Ethereum stack exchange, Reddit, or CryptoDevs Discord server for that class of inquiry.  Alternatively, the answer will reveal itself naturally with additional learning about how gas works and what purpose it serves.  🙂

**Deleted User** 12:20
All rights, thanks !

**marcel1no** 22:40
*From the yellow paper:*
> 4 Paid for every zero byte of data or code for a transaction

What is meant by zero byte? 0x0? What is the idea behind this?

**_shemnon** 23:42
One advantage charging less for zero is to not penalize calls that align data on (typically) 256-bit boundaries. Otherwise it becomes economical to engage in opaque encoding schemes.  It still is, just less so.


### 2021-08-25

**sky.cactus** 02:51
In theory, lots of zeros can compress well.  I have never been a fan of that rule personally though.

**eugeen001** 06:15
0 is just empty byte, it represents `empty`
here's the way how I am getting rid of zeros in my contracts
```c++
object "Contract" {
    code {
        datacopy(0, dataoffset("runtime"), datasize("runtime"))
        return(0, datasize("runtime"))
    }
    object "runtime" {
        code {
            if iszero(eq(0x0000000000000000000000000000000000001111, caller())) { revert(0, 0) } // checks if called by owner
            switch shr(0xf8, calldataload(0))     // call switch statement on 1 byte function selector
            case 0 {                              // selector 0x00
                mstore(0, decodeAsUint112(0x01))
                return(0, 0x20)                   // return mem-data from 0 to 32 bytes
            }
            case 1 {                              // selector 0x01
                mstore(0, "Hello, World")         // store 32 bytes padded hex-encoded `Hello, World` in memory
                return(0, 0x20)                   // return mem-data from 0 to 32 bytes
            }
            default { revert(0, 0) }              // revert if calldata is 0x

            function decodeAsUint112(_pos) -> v { // 2^112-1, 14 bytes
                v := shr(sub(0x100, mul(8, sub(calldatasize(), _pos))), calldataload(_pos))
            }
        }
    }
}
```
calldata `0x` will revert
calldata `0x002a` will return 32 bytes padded `2a`
calldata `0x00ffffffffffffffffffffffffffff` will return 32 bytes padded `ffffffffffffffffffffffffffff`
calldata `0x01` will return 32 bytes padded hex-encoded `Hello, World`

you can parse any calldata by using `Yul` or by using inline assembly in `Solidity`, you can find more info about it here: https://docs.soliditylang.org/en/develop/yul.html

**marcel1no** 09:03
thank you so much everybody, especially for the code example <@!871765808748056606> . I will have to learn some more Solidity to understand what is going on here, but I will!

**marcel1no** 09:11
Another question: The gas limit in a block is currently 30 million. In theory, could I publish a single transaction that contains around  `30 million * 68 non-zero bytes ≈ 2 GB` of data?
And in practice, what would hold be back (despite the cost!)? An unlikeliness for my tx to get mined into a single block? What is perhaps a more realistic tx size limit?

**eugeen001** 09:17
assert(gas_price*gas_limit < 10^18)
but I am not sure

**sky.cactus** 09:43
30,000,000 divided by 68, not times.

**.vbuterin** 09:44
Divided by 16, not 68

**.vbuterin** 09:44
well, technically you could do 30000000/4 if all the bytes are zero bytes but that's pointless and would get compressed down to nothing at network layer anyway

**.vbuterin** 09:45
30000000 / 15.953125 for random data, strictly speaking 🤣

**marcel1no** 09:54
😂😂😂 oh... right. ok then it is about 1.8 MB

**marcel1no** 09:54
could that be considered a limit for transaction inputs containing only non-zero bytes? 🤔

**elyx0** 15:36
I have a contract A with `    mapping(address => mapping(address => uint256)) private balances;` and I want to init another contract B (clone of A) with the same mapping with the values from A, how would you do so?

**elyx0** 15:37
Trying to migrate staking balances from A to B

**ganant_** 22:47
Can anyone suggest any good resources for learning the technicals of zkproofs and their application to blockchain?


### 2021-08-26

**reon4778** 05:45
Hi I had a question regarding legacy transactions using metamask. Say I’m using an older version of meta mask that does not include miner tip. The old version does not include a spot for miner tip so how is the miner tip included? Or does it default to a 1 gwei tip? Or is no tip included only the base fee?

**reon4778** 05:47
Sorry I’m new to all this so if there are any resources for this feel free to let me know

**potuz** 07:44
I suppose the old version will just send a legacy transaction and not an EIP 1559 one. So miner tip will not be part of it

**pietjepuk** 07:47
A legacy transaction is interpreted as having `max_fee_per_gas` = `max_priority_fee_per_gas` = `gas_price` (<- that last one is the value you set).

**reon4778** 08:40
Makes sense thank you!

**reon4778** 09:05
If you happen to have a link to where you found that information I would appreciate that.

**pietjepuk** 09:08
https://eips.ethereum.org/EIPS/eip-1559

**pietjepuk** 09:08
see `def normalize_transaction`

**pietjepuk** 09:08
[attachment: unknown.png]

**reon4778** 09:39
Thanks again I appreciate both of your help

**hikariws** 13:13
Will all ETH 2.0 shards be equal, or will they be optimized in some way for some kinds of services? How will a service provider choose in which shard he should deploy his smartcontract?

**sky.cactus** 14:05
I believe that is unknown at this time.

**hikariws** 14:15
tnx, so it's only known that there will be 64 shards, but now how they will be?

**sky.cactus** 14:23
Nothing with sharding is 100% certain, even that it will happen.  🙂

**hikariws** 14:23
not even that it will happen? :-x

**protolambda** 14:28
218k active validators currently, we need `32*128*64=262144` validators to maintain 64 shards every slot, that seems very close

**protolambda** 14:30
There is a sharding specification (big update in latest consensus-specs beta release), active development of prototypes (thanks to TXRX/teku team), and work on L2 for sharding (working on compat with execution clients of today), so there are some ideas of how it will look like. Maybe I should write a post about it

**hikariws** 14:30
nice

**hikariws** 14:31
is there some website I can follow to keep updated on the work?

**protolambda** 14:32
This discord + the consensus-specs repository, twitter for recent updates, and I'll start writing that post, it's been quiet about the bigger picture lately

**hikariws** 14:33
tnx 🙂 which twitter profile?

**protolambda** 14:35
I shouldn't have mentioned twitter, it's good for recent stuff, but also chaos and noise 😅 . You can find 95% of this server there

**hikariws** 14:36
I also don't like twitter :p

**hikariws** 14:36
ok I'll keep around on this server, I joined it yesterday

**protolambda** 14:37
If you are interested in eth research in general, there also is a forum for that: https://ethresear.ch/

**hikariws** 14:38
nice!


### 2021-08-27

**norswap** 08:53
haven't read yet but intend to:
https://www.zeroknowledgeblog.com/index.php/zk-snarks
http://people.cs.georgetown.edu/jthaler/ProofsArgsAndZK.pdf

**jacobkaufmann** 13:32
I would also suggest this https://github.com/matter-labs/awesome-zero-knowledge-proofs

**eugeen001** 13:35
https://github.com/JetJadeja/huff

**ganant_** 13:41
Awesome thanks! <@!218397452309495809>  <@!694014391288332358> :salute:

**treyzania** 20:17
Oh I love this

**0xfazi** 21:04
Is there is any book on ethereum ?? From where we can understand what ethereum is in details how layer 2 solution is ?? 
What ETH 2.0 is??
Like the mastering Bitcoin ? Book [ the author also have the mastering ethereum but that one is old ]

**0xfazi** 21:05
Plz recommend boom keeping in mind that I'm a beginner 
Knows very basic of Blockchain


### 2021-08-28

**0x_oracle** 23:27
Quick question, apologies if it's the wrong channel. If I want to monitor Ethereum transaction inputs for some data analysis, are there (non-limited) end points to get the txInfo from the hash, or is it best if I just run my own node?

**treyzania** 23:28
would probably be less effort to just run your own node

**0x_oracle** 23:29
Perfect, appreciate the fast answer! Am I correct in assuming that the fast syncmode for geth will give me access to the full info of new transactions?


### 2021-08-29

**treyzania** 03:18
yes

**treyzania** 03:18
you just need to listen to the network gossip, you don't need all historical states


### 2021-08-30

**hikariws** 16:28
on smartcontracts that we store our money, like staking or L2, what procedure assures that only us and nobody else is able to withdraw our money?
blockchain-wise, is it possible to know how much money each address has staked on the sc?

**hikariws** 17:23
same thing regarding some games that require us to transfer our NFT to their smartcontract so we can play with them, is there risk of somebody else stealing our NFT, or the smartcontract denying sending them back when we ask?

**treyzania** 17:40
staking and L2s are very different beasts

**treyzania** 17:40
for L2s the smart contract enforces it

**treyzania** 17:41
but the smart contract is enforced by the consensus protocol

**hikariws** 17:41
I mean transfer resources to sc then borrow it back

**treyzania** 17:41
I'm not sure what you're asking then

**hikariws** 17:43
somebody lent 5 NFT to a game sc, how can we be sure that these NFT won't be stolen and the sc will deliver them back when requested?

**treyzania** 17:43
you can't, generally

**treyzania** 17:43
you would have to know how the smart contract works

**hikariws** 17:44
we must read its source?

**treyzania** 17:44
then the rules for getting sole ownership of the NFT back are dependent on the rules described by the smart contract

**treyzania** 17:44
so yes

**hikariws** 17:45
so the owner of the sc can change it and steal all resources stored on it?

**treyzania** 17:45
smart contracts don't have owners

**treyzania** 17:45
smart contracts once deployed are immutable

**treyzania** 17:46
but you can write a smart contract that allows certain accounts to modify its behavior, potentially by replacing its implementation

**hikariws** 17:46
I thought new versions could be deployed

**hikariws** 17:46
what happens if a sc has some bug?

**treyzania** 17:46
then you need to design the smart contract in such a way that the implementation can be swapped out in the future

**treyzania** 17:47
how this is decided is dependent on the smart contract

**treyzania** 17:47
you can have a governance token system where a user can propose an update and token holders vote on whether or not to accept it

**treyzania** 17:48
but *all* of that is visible on-chain

**treyzania** 17:48
it is possible to *know* with certainty how a contract will behave in the future

**hikariws** 17:48
and how is this swap/update done?

**treyzania** 17:48
it depends

**treyzania** 17:48
look up the "proxy contract pattern"

**treyzania** 17:49
updatable behavior is something that must be opted into when developing the contract system initially, by default contracts are immutable and cannot not modify their behavior

**hikariws** 17:50
interesting

**hikariws** 17:51
so we must trust the sc to lend resources to it but we can read it and see what it does with these resources?

**jacknelson** 17:51
yes

**treyzania** 17:51
you don't *have* to *trust* anything, you can read the code

**treyzania** 17:52
if there's a mechanism that allows a certain account to swap out the behavior without any delay then that's a red flag

**treyzania** 17:53
but if it *is* possible to swap out the behavior, it is possible to design these updatable systems in a way that users will have a grace period before an update can be applied

**jacknelson** 17:53
what is a standard grace period?

**jacknelson** 17:53
and im assuming in blocks right

**treyzania** 17:53
there is no standard, it's entirely dependent on the situation

**treyzania** 17:54
if it's something users are very involved with then that could be on the order of a day, for something more involved like a game that could be on the order of weeks/months

**treyzania** 17:55
if it's something like a game then it might be worthwhile to issue some governance token so users have to vote to accept an update, or vote to have an update applied sooner, but this could lead to bad incentives

**hikariws** 18:01
so if a bug is found and no block behavior exists then it can be exploited and nobody is able to stop it?

**treyzania** 18:05
yup

**treyzania** 18:06
which *is* a liability

**treyzania** 18:06
but it's also a strength, because it means that service providers can't just *decide* to change the rules on you

**piku3141** 21:51
Hopefully this is a decent place for this.  Is there any merit to the daggers that are thrown by Cardano folks about Casper?  Specifically that it isn't mathematically proven.  Those daggers were thrown in video a while ago so maybe that has changed.

**potuz** 23:28
Have no clue about Cardano nor any daggers, also don't know what lack of proof they refer to. What ultimately got implemented in Ethereum is very different than the original Casper paper, but the Casper paper in particular contains a couple of theorems 
: Theorem 1 proving accountable safety and theorem 2 proving plausible liveness, that can be read by any highschool student. If they claim those two are wrong or not proved, then I'd suspect anything else they say

**potuz** 23:28
<@585239806007574538>

**ajsutton** 23:29
Also worth noting that the phase0 beacon chain spec has been formally verified.


### 2021-08-31

**piku3141** 01:56
Interesting thanks for that.  I am really trying to dig deep into both systems

**asna_0101** 21:34
Does anyone have a basic understanding regarding bridges from ETH to other Chains and would be willing to talk a bit via PM?


### 2021-09-01

**just2sticky** 02:06
Finished reading the whitepaper, but looking for more information so as to have a more complete understanding. Any books, webpages etc would be much appreciated. Thanks. Feel free to pm me if you want.

**cyph.err** 04:24
have some basic idea. will dm

**ncsyannex** 11:27
Hi, are stakers also rewarded a fixed 2eth fee for validating a block or is the reward system different?

**ncsyannex** 11:37
also are ethereum proof of stake and proof of work running in parallel

**pietjepuk** 14:29
To answer both your questions: They are indeed running in parallel. There already is a reward system for stakers (generating ETH), and that won't change (and it's not 2 ETH a block).

**pietjepuk** 14:29
Yearly inflation (pre EIP-1559 anyway) was about ~4% due to the 2 ETH a block for miners, and 0.5% due to rewards to stakers

**ncsyannex** 14:42
Thanks for your reply makes a lot more sense now

**ncsyannex** 14:43
btw for those that are interested I found this excel sheet on consensys which allows for the calculation of new issued ether and validator rewards: https://docs.google.com/spreadsheets/d/15tmPOvOgi3wKxJw7KQJKoUe-uonbYR6HF7u83LR5Mj4/edit#gid=1548910165

**trent_vanepps** 15:16
yes, both chains are running in parallel currently - hopefully this graphic helps!

https://twitter.com/trent_vanepps/status/1415741658067517441?s=20

**treyzania** 15:57
is that Q3 target for altair still correct?

**protolambda** 15:58
<@!129305432891195393> yes, unless we find unexpected testnet problems (that's what testnets are for though, not ruling it out yet)

**treyzania** 15:59
exciting stuff

**duncancmt4886** 16:38
Do non-EIP155 transactions still work? I know they can't be submitted over RPC, but can they still be included and mined under the right conditions? Follow-up: are there plans to completely remove EVM support for non-EIP155 transactions?

**a7med_khalid** 18:31
How can i start in contributing to etherum

**sky.cactus** 18:40
Yes, they still work.  No current plans to remove cross-chain transactions, but I don't recommend building something under the assumption that will be true forever.

**duncancmt4886** 19:02
Hmm... Is there another good way to trustlessly deploy the same contract to the same address on every EVM-based chain? My solution right now involves deploying a foothold contract using a single-use address in a non-EIP155 transaction and then using CREATE2 from that foothold contract to deploy the rest of the protocol. It's not a perfect solution (I can think of misleading ways to get different bytecode on different chains), but it prevents shenanigans with the foothold contract

**treyzania** 23:34
does the value added by having the same addresses on every chain outweigh the added complexity?

**treyzania** 23:34
that seems excessive

**kaiz06** 23:55
how do you get a URI like this https://ipfs.io/ipfs/QmPdwnZDFbZQ8F5WbcsyBgiGGD7RnmQfLemX5QEj9jkqzC/1, so the base URI is stays same but each token has a different URI ending like /1, /2 etc, thank you.

**duncancmt4886** 23:57
It makes a number of things simpler. Yes, it is worth the additional complexity

**duncancmt4886** 23:57
It also prevents some obvious errors, like sending tokens to the right address but on the wrong chain


### 2021-09-02

**treyzania** 00:03
couldn't you eliminate this concern with a custom interface?

**treyzania** 00:03
I suppose it depends on the workflow

**dj_zorbas** 00:22
hi, can someone help me to understand how fees are calculated (like not explain me the basics of what they are but like the mathematical formula for them)  for a simple transfer of ETH from wallet A to wallet B ? 

Like I thought that 1 gwei =  0,000000001 ETH , and that in order for a tx to be included in a block it costs 21000 gas so if e.g I give 100gas as fee to the pool in order to pay me out I thoughtt that the current price would be (21000+100)*0,000000001 *"current price of eth" but I get way too low a price if I calculate it this way

so how to calculate the tx fees ?

**dj_zorbas** 00:30
I also thought that "gas" in EVM terms may be an layer of abstraction above what we call gas in the mining lingo so I did `(21000*100)*0,000000001 * "current price of eth"` but again I dont get a valid result in dollars

**sky.cactus** 00:37
Use something like this, which has already been deployed to some/many chains: <https://github.com/Zoltu/deterministic-deployment-proxy>

**sky.cactus** 00:38
Yes.  Simplifies a lot of things in real apps.

**3xmd1559sporebraytondingo** 04:40
The transaction may consume 21000 gas, but the fees you pay when a miner includes the transaction is paid in wei (1 gwei = 1 billion wei), which is a unit of Ether. So it isn't "fee = 100gas", it'd be "fee = 100gwei". The transaction fee = (gas consumed) * (Ether per gas)

**dj_zorbas** 05:22
Thank you I knew what gwei means/is (that's why I multiplied `0,000000001 *"current price of eth" ` cause 1 giga wei (or gwei ) is 0,000000001th of an Ether. but the issue is I dont know how much gas is consumed. 

I know that 21000 gas is consumed for adding the tx to the block, I gave an example of giving 100 gwei to the miner as fee, but the calculation ` (21000+100)*0,000000001 *"current price of eth" ` doesnt add up, or in other words the result of that calculation equals to a few cents while in practice at current rates giving a pool 100 gwei for a payout ends up talking like 8$ or so from the amount that is to be transferred  

and what you said ` (gas consumed) * (Ether per gas)` makes no sense to me because `(gas consumed)` is basically my question (I dont know how to calculate the total gass that gets consumed apperntly since it looks that its not just 21000 gwei + the miner fee) ,  also what do you mean by `(Ether per gas)` ? 
like `("N ETH"/miner gas fee)` ?  where N is the ammount of eth I want to transfer?

**jree3577** 13:59
Hey all, what's the best way to start contributing to eth? I've been looking in the pow/merkle trees  I find that pretty interesting, but that's changing in PoS right? I guess I should pull in a repository and just start digging in... where would be the best place to start from a code perspective? geth?

**pandas9** 14:22
Had similar question, are there requirements for git account? and is it possible to build eth full time? or do all devs have job on a side?

**hikariws** 14:37
could anybody suggest any educational material for experienced developer start learning Solidity and smartcontract development?

**andy77729** 17:45
hey https://dapp-world.com/smartbooks has some pretty amazing codes for experienced developers
just read those smartbooks try doing it practically and you will get to know solidity


### 2021-09-03

**jbt05** 13:43
Hi all, I'm working on creating a private blockchain in my office and deploy the ERC20 token for internal use only. I'm confused where to start and what resources to use.

I was thinking to go with geth and all for private ETH blockchain but how will I deploy the token and all on it. And how to create my private wallet for it ?
You all geniuses advice will be very helpful for me.


### 2021-09-04

**maxbronstein** 18:55
what is the easiest way to generate a new pub/priv key pair from the terminal? working with ethers and want to be able to create a new priv key without having to go through metamask


### 2021-09-05

**potuz** 10:33
You can use geth for example
<https://geth.ethereum.org/docs/interface/managing-your-accounts>
Or a Python library:
<https://pypi.org/project/hdwallet/>

**pietjepuk** 11:30
Or if you feel particularly unixy: https://kobl.one/blog/create-full-ethereum-keypair-and-address/

**elkins2337** 18:18
Hello, I'm new at this. I have a question. Whenever a wallet is created on the Ethereum network, does it have a private key?

**Deleted User** 18:19
There's always a private key to every public key

**Deleted User** 18:19
Weather someone has no knowledge and deleted that is a different measure

**Deleted User** 18:20
Also I'm not sure if the fee burning does

**elkins2337** 18:25
OK. Ammm and when the wallet is created in Eth Network automatically the same address is created on the bsc network?  I send funds from my binance chain wallet to erc-20 address on a platform. I see my funds in that address but within the binance network 😦

**elkins2337** 18:26
When I registered on the platform they only gave me a public address without a private key or anything to import 😦

**Deleted User** 19:30
Are you talking about using an exchange? Like binance? You don't own your coins when they're on an exchange, they hold the keys.


Not your keys, not your coins

**treyzania** 21:22
On exchanges they hold the private key

**elkins2337** 23:17
The platform is Rollercoin


### 2021-09-06

**hikariws** 11:59
An address isn't "created" on the network, an address is just the public key. When a blockchain is started, all public keys in the world have 0 balance. Creating a wallet is generating a random private key and calculating its public key. To write any transaction on the blockchain on an address, we need that address' private key to sign that transaction. U can send funds to any address, but if the private key of that address is unknown to everybody or lost by its owner, that fund will be untouchable until somebody calculates the private key for it.

**hikariws** 12:00
If u sent funds to an address and saw it on BSC, it means u sent it in BSC instead of ETH network. Every modern ETH wallet supports choosing the network and all updated web-based service should be able to identify which network we're using and warn us if we're using the wrong one.

**hikariws** 12:34
.

**elkins2337** 16:06
Thank you bro,

**elkins2337** 16:08
i lost my funds, but i am learning 😦

**hikariws** 16:08
keep ur seed very secure :p

**elkins2337** 16:09
Thank you.

**treyzania** 18:51
if it's an address you controlled then you may be able to recover it with a tool

**treyzania** 18:52
that uses privkeys from one network on the other

**treyzania** 18:52
otherwise contact the support team for rollercoin, this isn't the place for project specific support like that

**elkins2337** 19:47
Yes I did it. I just wanted to know how it worked from that case.

**elkins2337** 19:48
Thank you, so much.


### 2021-09-07

**rhomber98** 15:23
If I wanted to build a messaging or twitter like app as a dapp is there a resource/channel/youtube e.t.c. you could recommend for me? I'm a senior software dev but new to dapps...  in "my world" i would use something like web-sockets and a database e.t.c... but am kind of green to this .. any advice? 🙂 🙂

**rhomber98** 15:24
also would every "post" require gas?

**frenzoid** 15:26
Yes, any function call requires a transaction, yet method calls are free since you just read data, this is due that functions usually have a computational charge, and gas is (one of the reasons) for people to not abuse it and create infinite loops etc.. since those resources are limited

**rhomber98** 15:28
understandable.. but a post would presumably cost $20-200 at the moment because of NFT's?

**frenzoid** 15:29
as a post, you mean like, posting a text post to your dapp? same as a twitter post?

**rhomber98** 15:29
as an example, sure.. lets just say some text .. < 500 words

**frenzoid** 15:31
nah, gas depends on 2 things, the current gas price which you can check atm, and also the computational cost of the function you call

**frenzoid** 15:32
the price of gas based on supply and demand for the computational power of the network needed to process smart contracts and other transactions, so it varies, but usually its low, atleast for now, each year it increases, but with ETH2 it should go smoother soon

**rhomber98** 15:35
i want to make like something that overlays (any) website.. where you can comment freely, to bypass censorship..  It's probably not a new idea, I just think we need it..  but yeah, if it costs money its going to be hard to get much momentum.. but also.. making such a thing a dapp makes it safer

**frenzoid** 15:37
its not that expensive, it does cost money thats for sure, but gas usually is 1 or 2 cents, and depending on how many opcodes you run on your contract, it increases

**frenzoid** 15:37
https://docs.google.com/spreadsheets/d/1n6mRqkBz3iWcOlRem_mO09GtSKEKrAsfO7Frgx18pNU/edit#gid=0

**frenzoid** 15:37
for example

**frenzoid** 15:38
ADD op code is 3 gas

**frenzoid** 15:38
so if you have a function that sums 2 numbers, it will be the current gas price * opcode gas used

**frenzoid** 15:38
if gas price atm is 1cent for example, summing 2 numbers would be 1 * 3 cents

**rhomber98** 15:40
interesting.. and for like posts for example.. if i used the website URL (hashed) as a key..  i could load some paginated data from that? (for free?)

**frenzoid** 15:41
oh no no, the gas is only related to the contract, since theres where you'll be doing the storing and computing, think of the smart contract as a backend and database in one, then you can connect your website to the contract using libraries such as web3 or ethers, and call functions to your contract from your website

**frenzoid** 15:43
I've learned watching yt videos like these https://www.youtube.com/watch?v=a0osIaAOFSE but also doing challenges with scaffold-eth, those are very guided and teach you everything

**frenzoid** 15:43
for example

**frenzoid** 15:43
https://docs.scaffoldeth.io/scaffold-eth/challenges/untitled

**rhomber98** 15:44
cool, i'll check it out

**eugeen001** 15:44
how is that related? ETH2 is transition from current  PoW(Proof of Work) to the PoS(Proof of Stake).

**frenzoid** 15:46
Yep, but since miners wont need a powerful node to mine, there will be more miners, this should make gas cheaper since its easier to mine a block, or perhaps _expensiver_ since there will be more miners to incentive

**frenzoid** 15:46
disclaimer: im still a noob, i've learned solidity 4 months ago :p

**eugeen001** 15:49
https://notes.ethereum.org/@axic/evm384

**frenzoid** 15:50
ohh

**frenzoid** 15:51
thats nice, it would be opcode easier to compute

**rhomber98** 15:55
It's kinda annoying.. cuz.. I have dozens of industrial grade servers that I'd be running ETH nodes on if I could.. but I can't afford 10E per node

**rhomber98** 15:56
like, each server is worth about the same as 1ETH lol and the returns wouldn't be enough

**treyzania** 17:26
running a bunch of nodes on servers owned by the same entities only marginally improves network health and decentralization compared to just one node, bandwidth bottlenecks aside

**jree3577** 18:31
im learning how PoW works, it seems that when doing PoW there are 2 variables that are changing the nonce, and the current blocks merkle root (as new transactions come in the root hash changes?) .. is this correct?

**treyzania** 23:12
the whole header contributes to the PoW hashes


### 2021-09-08

**newweiv** 01:20
does anyone have any good resources for merkle trees, or the data structures eth uses? i haven't looked much for resources beyond merkle trees, but i can't seem to find any good ones explaining the supposed efficiency of the trees and how the proofs work

**Deleted User** 02:42
In this case i'd use something like ipfs to host the website and data (json files), contracts (as far as i know) take care of accounting logic and simple associations. I dont think contracts can store paragraphs of posts, besides itd be expensive because of gas making the ux poor. With ipfs you can store anything and be censorship resistant. Theres services like fleek.co that help you host single page applications

**Deleted User** 02:53
Any one know a good resource to understanding json rpc api? Ive limited experience interacting with it, would love to fully grasp whats going on in/with it

**treyzania** 03:43
honestly the wikipedia article for merkle trees explains it pretty well imo https://en.wikipedia.org/wiki/Merkle_tree

**treyzania** 03:44
Ethereum technically uses a merkle-patricia trie, which in eth's variant each node has 16 children, which decreases the amount of lookups that nodes need to do to traverse the tree to find an account's state, but it increases the size of proofs for those states

**protolambda** 11:51
https://dzone.com/articles/ethereum-yellow-paper-walkthrough-27

**jgm** 12:41
https://www.wealdtech.com/articles/understanding-merkle-pollards/ gives an overview of simple merkle trees and proofs, and https://www.wealdtech.com/articles/understanding-sparse-merkle-multiproofs/ talks about sparse multiproofs

**jnftfi** 12:53
The open-source Ethereum Economic Model we built with Ethereum's Robust Incentive Group now features a full-fledged, researcher-oriented Masterclass MOOC. It’s free. Oh and the model features Vitalik’s Validator Cap now and pulls The Geaph subgraph data 😎

**jnftfi** 12:54
https://twitter.com/cadCAD_Edu/status/1435580548957749250?s=08

**john_89** 19:33
Hello I have a question, what does ETH 2.0 mean? I know that the consensus goes from proof of work to proof of stake. But does that mean that "ETH 1.0" will not be used in the future? So it will be shut down? Or does it mean that it will be upgraded, and all people will start using 2.0?

**john_89** 19:33
Thanks for the explanation.

**pietjepuk** 20:08
Tim did a great write-up of how the terminology/goals/etc changed over time: https://tim.mirror.xyz/CHQtTJb1NDxCK41JpULL-zAJe7YOtw-m4UDw6KDju6c

**pietjepuk** 20:09
Safe to say that for the upcoming merge, unless you're a miner or a validator, you won't notice a thing. It's just a switching out of consensus protocol under the hood.


### 2021-09-09

**sky.cactus** 02:20
There is no ETH 2.  There is a change in consensus engine at The Merge from Proof of Work to Proof of Stake.  There are also a number of scaling solutions/mitigations in the works like state expiry, state network, and regenesis.

**sky.cactus** 02:20
We have been trying to remove the ETH2.0 terminology from the public docs, where did you see it?

**Deleted User** 08:10
Can someone help me out with this? Here’s my question: https://ethereum.stackexchange.com/questions/109602/how-to-integrate-eip-2981-with-this-basic-erc-721-contract

**Deleted User** 08:10
I’m trying to write a super basic contract for a 1 of 1 NFT that also has a royalty system to pay me every time it’s resold.

**segment5522** 15:38
The official ethereum page on stable coins says:
> In 2010, someone bought 2 pizzas for 10,000 bitcoin. At the time these were worth ~$41 USD. In today’s market that’s millions of dollars. There are many similar regretful transactions in Ethereum’s history. Stablecoins solve this problem, so you can enjoy your pizza and hold on to your ETH.

Could someone please explain how a stable coin helps to profit from the price increase of a token after selling it? I don’t really understand the example

**treyzania** 15:52
that quote is a bit of an oversimplification

**treyzania** 15:53
the example there you *could* set up a dai vault and put your ether in that and use the dai dollars you get to buy the pizza

**treyzania** 15:53
it's not just "having stablecoins" solves the problem of price volatility

**sky.cactus** 16:13
I think this is a poor example and could use an update.

**sky.cactus** 16:14
I *believe* what the author is trying to get at is that you can use a crypto-currency platform *either* for buying/selling stuff (like Pizzas) or you can use it for speculating on the future value of ETH.

**sky.cactus** 16:14
I don't think they are suggesting that you engage in some complex leverage position to buy a pizza.

**Deleted User** 17:57
Why did the Ethereum node count drop so dramatically this week?

**treyzania** 18:20
*maybe* because of the chain split incident the other day

**neery1218** 20:01
hello, i was reading the yellow paper and had some questions. is this the right channel / server?

**pietjepuk** 20:35
This is a server to discuss about research & development of the core protocol, although as long as it pertains to the latter it's usually fine. So if your question is not already answered on Ethereum stackexchange/reddit/etc, I'd say to go ahead and ask 🙂

**neery1218** 22:20
might have missed this in the paper, but is there anything stopping a miner from only including 1 transaction in a block (ie well under the block gas limit) to try and produce as many valid blocks as fast as possible and collect block rewards?

**ajsutton** 22:27
Nothing stopping it and they don't even need to include one transaction, but leaving out transactions won't help them solve PoW any faster.  They'd just be leaving money on the table by not collecting the inclusion fees from transactions.

You do see empty blocks turn up fairly regularly which is when by chance the miner finds the PoW solution before they've finished processing transactions to add to the block.  There's no reason for them to not just publish it.  But as soon as they can they get transactions included and try to find the PoW solution for a full block because that earns them more.

**neery1218** 22:36
> but leaving out transactions won't help them solve PoW any faster
hmm i don't understand this part. my understanding was that you can only start solving for the PoW solution _after_ processing the transactions and creating the new block header. hence processing less transactions => start solving PoW faster => create block faster. 

are you saying that the time to process transactions <<< solving PoW? so the extra time gained by leaving out transactions is inconsequential

**treyzania** 22:37
that's correct

**treyzania** 22:38
and it's depending on the setup it's actually not uncommon for empty blocks to be mined if a miner gets lucky in the very small amount of time it takes between getting a block over the network and when they've fully validated it

**treyzania** 22:39
they just mine an empty block on top of the previous block if the pow checks out

**ajsutton** 22:41
Miners may wind up creating multiple blocks they try and find the PoW solution for - first an empty one which is as quick as possible to create, then one filled with the available transactions but if a higher paying transaction comes along before they've found the PoW solution they may create a different block again to include that.

**neery1218** 22:42
ah, makes sense, very cool. thank you both! 🙂


### 2021-09-10

**john_89** 05:23
I did not read it from official docs. But on some blog.

**john_89** 05:28
I have another question: What will happen to the web3.js when you change the consensus under the hood?

**sky.cactus** 05:29
Likely nothing, or very little.

**ja_0001** 17:01
Hi mate. Please correct it if I am mistaken the consensus incoming era: Everything beside becoming deflationary, ultra scalable and greener ! Will stay the same or at least would improve!

**sky.cactus** 17:37
From an end-user perspective, there should be no visible change other than block production will become more reliable.  There are some significant security benefits from the shift as well, and a reduction in cost of security, but those won't be directly visible to users.

**ja_0001** 18:32
Thanks for sharing. Agreed. Thats what really matters satisfied customers in a reliable block production consensus.

**ja_0001** 18:32
Imho


### 2021-09-11

**newweiv** 20:28
So I understand a merkle proof goes something like this: Given a piece of data, d, a set of intermediate hashes, I, and the Merkle root of the tree r, we can prove d is in that tree if we produce a Merkle root r' such that r' = r.

I understand how we can do the hashes to recreate the path from the data piece all the way to the merkle root. However, this requires that
1. the root of the tree is the legitimate root
2. the set of intermediate hashes are correct

How do we verify the legitimacy/integrity of the root we are comparing against, and how do we obtain the intermediate hashes in the first place? in the context of ethereum, whe, why, and how is a merkle proof executed?

**newweiv** 20:32
so ig one scenario is I would like to prove a transaction is in the transaction tree of a particular block. So I have the data I wish to prove, and I can also find the merkle root of the tree in the canonical block. Now, where do I get the intermediate hashes? I was under the assumption that only the root of the tree is stored by clients, and the intermediate hashes are not stored to save space. Also, who am "I"--another node, a wallet?

**newweiv** 20:33
In the portal network, we talk a lot about requesting proofs. when we say requesting a proof, what does this proof consist of? i suppose i understand how merkle proofs work, but not about the context surrounding the proof

**jgm** 20:50
The root is trusted, in your example because it is part of the data confirmed by consensus.   The Intermediate hashes come from an off-chain store of the entire tree, and is requested from a provider of some sort.  The important point is that the provider doesn't need to be trusted, because the proof it provides can be easily verified.

**duncancmt4886** 22:38
Anybody know of any EIP712 implementations that _don't_ use both the `name` and `version` fields (or that don't expose those `name` or `version` fields in their ABI)?

(Is this the right channel for that question?)


### 2021-09-12

**sky.cactus** 02:16
This channel is supposed to be for discussion about educational material related to Ethereum.  <@291925846556540928> maybe we should rename this channel to <#672059911034634243>al-material or something?

**duncancmt4886** 02:17
Is there a better channel for that kind of question? There's a lot of channels and it's not really clear the specific purpose of each (or maybe I'm just not good enough at reading 🤪)

**sky.cactus** 02:17
JSON-RPC is probably the best place.

**duncancmt4886** 02:18
Hmm... that's extremely counterintuitive, but thank you very much

**sky.cactus** 02:19
You are asking about a JSON-RPC method aren't you?

**duncancmt4886** 02:19
No, no. I'm asking about deployed EIP712 verifiers. Contracts that respond to EIP712 metatransactions

**sky.cactus** 02:20
Oh, this isn't the right server to discuss stuff built on top of Ethereum.

**sky.cactus** 02:20
This server is for Ethereum core development discussion.

**duncancmt4886** 02:21
Ahh, I see. My mistake. Can you point me in the right direction? Thanks

**sky.cactus** 02:21
You can try https://discord.gg/9tGNGedk

**duncancmt4886** 02:21
🙏 much appreciated

**newweiv** 22:53
so the intermediate hashes come from a provider? what is the provider?

**djrtwo** 23:14
Im game but trying to see if I can think of a better name


### 2021-09-13

**jgm** 21:43
Anyone that has all the data, and a mechanism to provide proofs. Off-chain and our of protocol, so not rigidly defined.


### 2021-09-14

**riveraaa222** 22:47
Alright ethereum experts So currently new ethereum is issued by the miners. My question is how will new ethereum be issued to stakers after 2.0 and how much?

**ajsutton** 22:59
Same as it is today on the beacon chain. New ETH is issued to pay validators.


### 2021-09-15

**gutenblock** 17:24
Hello, I’m building a dapp where the client web3 app utilizes the smart contract event log extensively.  What is the risk that the logs become unavailable over time?  Do nodes have to maintain the event logs or do they get cleared ?  Could t find in yellow paper

**kikindic** 18:21
Hi guys! I started mining yesterday, I use lolminer and I connected coinbase.
Now when I will get payment for that on coinbase?


### 2021-09-16

**_yifanw** 01:24
It should be available over time. It's part of the block receipts.

**tsuigeo** 02:20
Simple question about gas: why does the protocol require gasprice and gaslimit when in the end it just gets converted to an all in price in wei? Why not just a simpler system where the sender lists his maximum limit in wei?

**treyzania** 04:42
because evm metering is measured in gas as the real-world computational costs are approximately fixed

**fxmonkey42069** 13:33
https://finance.yahoo.com/news/proof-stake-ethereum-2-0-153221744.html

**treyzania** 13:45
this is such a terrible article, it's so sparse on details and does the trope of assuming energy usage is inherently bad


### 2021-09-17

**djrtwo** 14:58
The research group's methodology is fundamentally flawed

**djrtwo** 14:59
They assume that 1 validator equates to 1 node, whereas 1 validator in the becon chain protocol just represents 32 eth in the consensus

**djrtwo** 14:59
and many validators are often run on a single node

**djrtwo** 14:59
through empirical analysis, we see something like 3k to 4k nodes on the network

**djrtwo** 15:00
rather then 200k+ nodes as they write in their paper...

**potuz** 17:05
how did you get to the research? that pseudo-article in yahoo finance doesn't have a link, and the UCL centre for blockchain site is just dead https://blockchain.cs.ucl.ac.uk/ 
I wonder if the article even exists.

**jgm** 17:57
The paper is at http://blockchain.cs.ucl.ac.uk/wp-content/uploads/2021/09/UCL_CBT_DPS_Q32021_updated-1.pdf but doesn't seem to be final.  Wonder if they will fix it before full publication?

**potuz** 18:05
Can't access that domain from here, it timesout

**jgm** 18:06
Here is the paper
[attachment: UCL_CBT_DPS_Q32021_updated-1.pdf]

**djrtwo** 19:31
Someone sent it to me
I think mamy from nimbus is responding

**djrtwo** 19:31
Also seems like the work has some conflict of interest..

**treyzania** 19:44
not surprising

**trent_vanepps** 21:34
yes, the UCL faculty is on the hedera governing council

**potuz** 22:30
Yeah the article reads like an ad, but I'm a bit shocked that it seems like a fairly basic error to make. I'm not sure how serious peer review is in that field, but I'm afraid in mine we got to a position where besides the top say probably 10-20 journals, you can publish whatever you want in a random journal

**potuz** 22:31
I kind of suspect in other fields like yours where money is a player, it may be worse


### 2021-09-18

**newweiv** 13:41
does ssz replace rlp? on eth wiki it says rlp is to be replaced by a new serialization format, and links this discussion https://ethresear.ch/t/blob-serialisation/1705, but that thread doesn't explicitly mention it

**trent_vanepps** 15:28
can you link which wiki you're referring to?


### 2021-09-20

**mfreisl** 11:19
Hi Guys, I hope someone can help me - noob question here. Can someone tell me how I can retreive informations stored in a transaction on eth? If I have a transaction on ethscanner, how is it possible to get those informations in a format that is more user-friendly?

**treyzania** 13:54
Pretty sure etherscan has a developer API


### 2021-09-21

**ghosts_in_the_code** 09:33
also check out dune analytics / bigQuery

**mfreisl** 09:37
Thanks looks very jnteresting!

**cube7893** 21:48
hi

**cube7893** 21:49
what happens with a transaction if I already transferred the etherum out?

**dtb_** 22:55
i'm not sure i follow. are you saying you've initiated a tx that transferred/removed the ETH out of your account, and where does this tx go / what happens to the tx?

**dtb_** 22:56
if so, this is a good intro on the tx lifecyle: https://ethereum.org/en/developers/docs/transactions/#transaction-lifecycle


### 2021-09-22

**webdotm** 10:41
hi team - I'm a researcher and created this L1 evaluation framework for Cosmos vs Solana vs Ethereum.

Any feedback/improvements are greatly appreciated - thank you 🙂

https://twitter.com/ShiftPrintBlog/status/1440620620031553541

**sudesh3296** 13:17
Hello guys,
I'm new to the ethereum. i'm finding a way to check bls12 signature verification in Ethereum(solidity). 
Can anyone help me on this?
Plz share any snippet of verification code or any link/document of bls12 verification in ethereum.

**treyzania** 13:25
How does that adoption metric work?

**treyzania** 13:27
those numbers don't really tell a lot

**sky.cactus** 17:43
There is discussion of adding a BLS precompile to Ethereum, but it hasn't managed to get included yet.  I'm not sure how to do BLS signature verification directly in Solidity.

**haochizzle** 21:43
Hey y’all, tim from ChainSafe here 🙂 

Is the official language Ethereum Consensus now in replacement of eth2? I still see references to eth2 around

**timbeiko** 22:00
Yes, we're moving towards Consensus and Execution layers to replace Eth2/Eth1 given that, post-merge, there won't be "two" Ethereums

**trent_vanepps** 22:01
it's in the process of being phased out! 

it will persist in some places (eg. on ethereum.org) for some time as the nomenclature transitions, for users to get used to it as well as for seo

if you see places on ethereum.org where "eth2" exists without "consensus" or "POS," add an issue to the ethereum.org repo

https://github.com/ethereum/ethereum-org-website


### 2021-09-23

**sky.cactus** 03:52
Misinforming/confusing users in the name of SEO makes me seethe with rage.

**sky.cactus** 03:52
This is how we ended up with fear mongering MSM.  It gets clicks, and that trumps truth and journalistic integrity.

**evanvanness** 03:54
<nomenclature police> 👮 👮‍♂️ 👮‍♀️  Ahem, the fulfillment of the nomenclature shift toward "consensus and execution" layers is...capricious.  I happened to hear <@!552133098075193354> and <@!291925846556540928> use deprecated nomenclature on a recent podcast appearance.  🚔  </nomenclature police>         
(yes, i realize this sort of pedantry is why no one likes me)   😂

**sky.cactus** 03:58
This is why it is critical that we get everyone switched off of ETH2 nomenclature ASAP, because changing the way people speak is *really hard*.  I'm probably one of the biggest advocates against ETH2 nomenclature, and even I slip up from time to time.

**madhavanmalolan** 08:44
I'd love some feedback on "Learn DAO - retrofunding for education"
https://ethresear.ch/t/retrofunding-dao-for-education/10821

**ghosts_in_the_code** 10:16
I guess usage of "eth2" as a term will naturally reduce after the Merge - does it matter what average users call it until then?

**sky.cactus** 10:17
Yes, because people will get scammed around the merge.

**sky.cactus** 10:17
Also, names are very sticky, and there is no guarantee that people will stop calling it ETH2 after the merge.

**ghosts_in_the_code** 10:18
What kind of scam?

**sky.cactus** 10:18
Coinbase even has (or at least did last I checked) an ETH2 token, and people will buy ETH2 tokens on other exchanges thinking that is what they are getting when in reality they are getting some worthless piece of junk.

**sky.cactus** 10:18
The scam is people selling ETH2 coins to people who think there is a new blockchain coming out soon (pre merge), or just released (post merge).

**ghosts_in_the_code** 10:19
Oh okay. Does calling it "consensus and execution layers" help though?

**ghosts_in_the_code** 10:19
Users may not adopt nomenclature they dont understand

**sky.cactus** 10:19
The vast majority of people don't need to understand or use these terms.

**sky.cactus** 10:20
We just need to make it clear to users that there is not a new blockchain coming out, and not calling one tiny piece of Ethereum "ETH2" will help tremendously with that.

**ghosts_in_the_code** 10:21
But there are two chains right now - some users do need to know that.

**celestial_cheetah_53805** 10:21
R u talking about This <@!301186049323958275>
[attachment: unknown.png]

**sky.cactus** 10:21
Yes. (╯°□°）╯︵ ┻━┻

**zkdid** 10:21
Once its merged it will just be ETH but right now the Beaconchain is ETH 2.0 imho 😘

**celestial_cheetah_53805** 10:22
Both belongs to Ethereum
[attachment: unknown.png]

**celestial_cheetah_53805** 10:23
Right One is Tradable and One is Not

**sky.cactus** 10:23
The beacon chain is **not** Ethereum 2.  It is part of Ethereum already.

**tek_effekt** 16:06
Hey guys random question. Who is responsible for ethereum’s upgrades? Is it a small group of devs, as opposed to the wider community? I had this pointed question thrown at me earlier today and I didn’t know how to respond

**sky.cactus** 16:49
Its complicated.  https://medium.com/coinmonks/how-ethereum-governance-works-71856426b63a

**tek_effekt** 16:52
Thanks!

**treyzania** 17:38
There should be a massive warning sign on this lmao


### 2021-09-24

**yorickdowne** 02:27
This guy at least asked. And that kind of confusion is why moving away from “eth2” is worth the effort. <https://www.reddit.com/r/ethereum/comments/pty1y8/if_i_buy_ethereum_will_it_also_be_ethereum_20/?utm_source=share&utm_medium=ios_app&utm_name=iossmf>

**haochizzle** 02:58
<@552133098075193354> <@301186049323958275> <@420951281910284289> thank you for your input. I’ll do my part pushing the Eth consensus/execution nomenclature 🙏🏾

**sky.cactus** 03:00
Ugh, reading over that thread shows how confused people are (even those that are helping/answering) by the naming convention.  😖

**sky.cactus** 03:01
Like this comment, that just increases the liklihood that someone gets scammed around The Merge by someone selling "ETH2 coins":
> If you buy ETH now it is ETH2 when the POS launch.

**jiekai9348** 05:16
Anyone familiar with https://eth.wiki/ ?  It seems the wiki is not open for edit?

**timbeiko** 13:44
<@250259755484839957> would know

**xoheb** 13:45
could we add more resources on the proposed Statelessness to the Ethereum Wiki?

**timbeiko** 14:08
The enitre wiki is a bit out of date. In general, ethereum.org is more actively maintained.

**trent_vanepps** 14:32
the wiki will be deprecated in the near future in favor of ethereum.org


### 2021-09-25

**jiekai9348** 03:09
wiki


### 2021-09-27

**ncsyannex** 07:24
Hi everyone, quick question regarding a block's gas limit.  Is the added tip  taken into consideration when determining the block's gas limit ? And pre-EIP-1559 would it have been possible to have a single transaction in 1 block providing the gas associated with it would fill the block's gas limit ?

**3xmd1559sporebraytondingo** 07:26
The block gas limit is in gas however, not gwei. A single transaction can still consume all of the gas in a block.

**3xmd1559sporebraytondingo** 07:27
As far as I know there isn't a relevant limit to how much wei (Ether) a tx or block may contain (or the tx fee side).

**ncsyannex** 07:36
Thanks for the clarification !

**alyeska_97** 16:38
I have some general Ethereum questions I hope I can ask here.

From what I know, each transaction has to be verified by every validator before they can be added to the transaction pool. This seems necessary, because any one validator could change their client's software to approve of an invalid transaction (for example, to not consider the nonce of the transaction when hashing it with the public key to get the signature). But this process seems very unclear to me and I had some questions about it.

1. Do validators whose verification result does not match with the majority of the validators get penalized? 
2. How exactly does a transaction propagate to each validator? Does it start by going to one validator, and then all the validator's peers (if the validator hasn't seen it yet)? 
2b. If a transaction is only sent to one validator initially, how do we choose the first validator to send it to?
3. How does a transaction go from being approved to going into the transaction pool of a miner? Is this also sent to one miner and propagated on the peer-to-peer network?

If there is a resource that has this information, please guide me to it; thank you!

**djrtwo** 16:58
1. yes, you make less reward *or* can even be penalized depending on how wrong your attestation is
2. yes, this uses gossip which involves each node forwarding to some of their peers. Specifically we use libp2p's gossipsub algorithm
2b. Note, a message is sent to many peers on the initial hop. not just one. If you sent to just one peer, it would be too easy for it to be accidentally dropped or even censored
3. I'm not sure I understand the question. Essentially, if a TX can pay for itself and has a correct nonce and signature, it can be added to a mempool

**djrtwo** 16:58
Also note, I just changed the name of this channel to <#672059911034634243>  as it is less about answering education questions but more focused on creating education materials (blog posts, diagrams, wikis, etc)

**alyeska_97** 18:33
Thank you so much! Where can I ask you follow-up questions about this?

**alyeska_97** 18:34
And where should we ask questions instead?


### 2021-09-28

**sabnock** 11:06
I sure wish he finished that series

**potuz** 16:52
Someone posted this on the LH Discord
```
There’s no way for you to re-activate your validator, and you won’t be able to transfer or withdraw your funds until the merge (which means your funds will remain inaccessible until then).
```
Which is in the official Launchpad. <https://launchpad.ethereum.org/en/faq>
Perhaps the EF can avoid mixing withdrawals and the merge since there may be lots of people complaining when the merge comes and there's no withdrawals

**djrtwo** 18:50
https://github.com/ethereum/staking-launchpad/pull/429


### 2021-09-30

**newweiv** 22:29
I have a question regarding ssz--how does a machine know whether an offset is an actual offset, or just another uint32? For example, suppose we have a container type:
struct example {
       id: uint32,
       bytes: List[uint8, 64],
       next: uint64
}

**newweiv** 22:29
then instantiating it: ex = example(14, [0,1,2], 45)

**newweiv** 22:31
this returns a single byte array after being encoded as ssz: [14,0,0,0, 12, 0, 0, 0, 45, 0, 0, 0, 0, 1, 2]

**newweiv** 22:32
since ssz is stateless, as i understand it has no notion of what the struct looks like, so how would it be able to tell that 12,0,0,0 is a uint32 that represents an offset, and not just another uint32?

**newweiv** 22:33
i guess for that matter then, how would the machine know 14,0,0,0 is a single uint32 field, and not 4 separate uint8 fields?

**newweiv** 22:35
okay after typing this out i see that the machine performing the demarshaling must know the struct it is decoding the byte array from. the data structure maybe like "blocks" and we want this to be publicly available knowledge

**pipermerriam** 22:36
SSZ can only decode if it knows the schema.  JSON on the other hand is self describing, so it doesn't need a schema.  SSZ knows because the SSZ type (the schema) dictates exactly how the data would be laid out.

**newweiv** 22:43
hmm, so since ssz has various types, vectors, containers, lists, etc., and each machine knows the structure of these types as defined by the specification, does this mean that there is a specific "field" in each type, telling the machine that, eg this incoming byte stream is a "container" as indicated by some field in the stream.

or by schema do you mean that each ssz type has a particular structure that is unique to it, and this automatically lets the demarshaling side know which type it is dealing with

**newweiv** 22:45
wait i think i got it

**potuz** 22:49
The latter, you can only decode an ssz stream if you know the encoded type

**newweiv** 22:49
to confirm: by the "SSZ type" having a schema, you mean the specific struct we are dealing with at the application level, e.g. a Ping, findcontent, msg, or my example struct, *not* the SSZ types as defined in the spec like container, list. It wouldn't make sense for those to have a set schema since the container types for ex have infinite possible structures

**newweiv** 22:51
so in my example above then with the "struct example", the demarshaling side would see 14,0,0,0 know that that fits a uint32 field, then see that the next field is a List of bytes, so thus it knows that 12,0,0,0 is an offset as this is a variable length

**potuz** 22:52
You request a "beaconstate" and get back an ssz encoded list of bytes. You can decode it as a beaconstate by knowing that this is a container containing these precise fields that have to be encoded in a precise manner

**newweiv** 22:53
that makes sense, thanks! i was getting confused by "ssz type" as i thought that was referring to the specific types in the spec

**potuz** 22:53
I just read your example: the offsets are interleaved in precise positions

**potuz** 22:54
so for a  container that has some fixed size fields and then some variable size fields you expect to see some offsets at precise positions indicating where the variable sized field are going to be located

**potuz** 22:55
the layout of the offsets is dictated by the structure itself. So you request a particular kind of structure and when you get some set of bytes, you are in charge of determining if these bytes actually decode to a valid instance of your structure

**newweiv** 23:04
so everything comes back to the specific structure then. the particular structure provides a sort of "metadata" for ssz to be able to decode the byte stream properly

**potuz** 23:05
Right.  I think Piper chose the right wording, it's really a schema


### 2021-10-11

**stringer7412** 19:05
Hello everyone, here's a blog post we just published on building a simple version of Ethereum in < 200 lines of Python: https://medium.com/brexeng/building-ethereum-from-scratch-in-10-minutes-fe74519ef8c8

When I first started learning Ethereum I googled around "How to build Ethereum from scratch" and found nothing. There are many blog posts explaining how to build Bitcoin from scratch (like https://hackernoon.com/learn-blockchains-by-building-one-117428612f46), but none on Ethereum, so I decided to give it a shot with the post above. Any feedback is extremely appreciated


### 2021-10-18

**pietjepuk** 21:32
I would ask in the respective client's Discord. This really is a server for discussions on the base protocol(s), not implementations.

**pborgen** 21:32
opps....Thanks

**pborgen** 21:33
<@!397389662085185547> Any idea where that is...Having trouble finding a chat room for geth talk

**pietjepuk** 21:34
https://discord.gg/Gdvafm6F


### 2021-10-20

**lem888** 00:41
Hi Guys! I need some help for research purposes. I hope someone could help me out! So specifically I am looking for information on slashings/whistleblowing in Ethereum 2.0 network. Ideally, the data I am looking for is to let me know whether any whistleblowing messages were censored (at least temporarily) so that they failed to impose a deserved slashing. I am wondering if (1) such data exists, (2) if there is some kind of API tool that I could use to get it?

I'd really appreciate any help!

**potuz** 01:42
Sounds like a very cool project. I guess the very first thing you can do is check all slashings for the inclusion slot. If it was right after the offending attestation/proposal you'll know they weren't censored


### 2021-10-21

**lem888** 16:38
Hi Guys! I need a bit of help again. Could someone help me with the following? Specifically, as mentioned above, I am looking for information on possible whistleblowing messages being censored (at least temporarily) in Ethereum 2.0 network. Thanks to <@!755590043632140352> I used beaconcha.in (Validators > Slashing tab) and checked each case individually. But what confuses me is how to determine WHEN the first whistleblow message happened. Take example of https://beaconcha.in/validator/4390#blocks . It says that this validator was "Slashed by 11111 at Slot 17,184, Reason: Attestation Violation". But how do I check when the first whistleblowing message actually took place?

Please help me with this, I would be eternally grateful for any kind of help!

**pipermerriam** 16:44
<@!386593326402633741> you will probably have a higher success rate here if you show your work.  In this specific example, what have you done or looked into to try and find out how these messages are transmitted?  What research have you done to try and answer this question yourself?  If you want to continue this discussion, I'll encourage you to use <#595721451651465227> as this discussion isn't appropriate for this channel.

**lem888** 18:35
Sure! Thank you 🙂


### 2021-10-24

**jacknelson** 19:00
<@&595685821026271242>

**trent_vanepps** 19:00
🙏


### 2021-10-27

**hikariws** 22:12
could somebody suggest some article explaining how PoS works on ETH? as how it's chosen the validator that's gonna process each block


### 2021-10-28

**pietjepuk** 07:17
I liked this short video to give a quick overview: https://www.youtube.com/watch?v=-qwSAFcicg8

If you want more detail, I suggest checking out the annotated specs:
- https://github.com/ethereum/annotated-spec
- https://benjaminion.xyz/eth2-annotated-spec/phase0/beacon-chain/

As far as choosing the slot proposer, search for `compute_proposer_index`


### 2021-10-31

**sky.cactus** 11:47
Calling things eth2 in educational material makes me (╯°□°）╯︵ ┻━┻

**muddlebee** 13:56
haha like? can you give a few examples?

**sky.cactus** 15:05
The three links immediately above.


### 2021-11-01

**aberkie** 21:23
If ethereum 2.0 is out-dated terminology why does ethereum.org still use it?

**djrtwo** 21:24
it becomes out of date from the perspective of users as we go through the Merge. There are plans to revamp the terminology soon

**djrtwo** 21:24
step one was to get all the repos changed and devs aligned on terminology as we work on the merge

now that will ripple outwrad more and more as the merge approaches

**timbeiko** 21:49
As for ethereum.org, a bit concern is also SEO: it is the main destination for searches related to "Ethereum 2.0", and changing the terminology would affect that. This means the change will have to be more gradual and over a longer period of time.

**djrtwo** 21:50
yeah, if you create a vacuum, less informative (or misinformative) sites would take over that search term


### 2021-11-03

**sky.cactus** 11:10
That reduces down to "lets make it easier for people to scam users in the name of making it harder for people to find the scams".  I don't agree with this tactic, though I understand the line of argumentation.

**sky.cactus** 11:11
In reality, I think if ethereum.org loses SEO over ETH2 then you'll just end up with coindesk and coinbase at the top of the list.  Hopefully we can get Coinbase to stop using the term, so that puts coindesk next.  I think it would be quite difficult for a scammer to overtake coindesk.

**djrtwo** 17:25
yeah, I see that. I just note that the transition *will* occur and that those who manage the site want to handle it with care

**djrtwo** 17:25
it's time to kill the term 😅


### 2021-11-04

**zktriumph** 15:32
I had an idea about making a database where users report addresses or contract addresses with a functionality that could add warning ⚠️ or red flag 🚩 on those addresses   on blockchainscan to mitigate more users being scammed.

**sky.cactus** 16:48
Etherscan already does this to some extent.


### 2021-11-05

**uink45** 04:35
Hello <@!543900561460822016>, I really enjoyed reading this article you wrote! I was curious whether you have plans in the future to write more on the topic of centralized infrastructure and what would be the potential alternatives for it: https://coinmarketcap.com/alexandria/article/a-deep-dive-into-infrastructure-centralization-in-ethereum

**lightclient** 04:43
hi thank you! hopefully at some point, but have been pretty busy with projects lately and so i haven’t had the chance to write much

**abcoathup** 05:55
Addresses can also be reported to https://cryptoscamdb.org/


### 2021-11-09

**ncsyannex** 11:02
Could anyone give me a realistic rough estimate of profit margins for Ethereum miners ? I found that justin drake's estimate of 5% is way to conservative compared to some articles I read.

**trent_vanepps** 16:51
you're probably best asking miners directly in dedicated subreddits like r/ethermining or r/gpumining

**ncsyannex** 17:56
Thanks a lot for the pointers


### 2021-11-11

**darth_dewey** 07:03
can anyone recommend a good discord for ethereum that isn't as technical as this one, but more general, and with a good solid intelligent community?

**darth_dewey** 07:04
all the people in this discord seem amazing and super professional but it's all way over my head 😛

**darth_dewey** 07:04
(sorry if this is the wrong place to ask)

**muddlebee** 14:00
<@196715063070031872> check ethereum.org discord. 👍

**darth_dewey** 18:38
Thanks, will do!


### 2021-11-22

**Deleted User** 10:35
Hello folks, I need some inputs for the scenario , links/article/analogies

What if in a Blockchain all nodes die for some reasons what happens to DLT ?
Can it be recovered, what if all the data dies with nodes any backup kinda facility ?

Happy to know/learn more on this


### 2021-11-23

**Deleted User** 12:26
Hey guys, quick question. When discussing ETH/Ether the currency in an article or story or whatnot what is the correct term to use? Should I use ETH or Ether? What is the policy you guys adhere to?

**Deleted User** 12:26
(Putting in education as this is in relation to a book on Ethereum).

**3xmd1559sporebraytondingo** 12:56
I believe the terminology is "Ether is the currency, ETH is the ticker symbol". (I may be wrong here).

**randomishwalk** 12:56
Ether is the token which is a currency, asset, and a utility-based commodity. ETH is the ticker. Ethereum is the technology platform

**3xmd1559sporebraytondingo** 12:56
For Bitcoin, it's both the currency and the protocol I suppose.

**3xmd1559sporebraytondingo** 12:57
Whereas Ethereum is the protocol.

**randomishwalk** 12:57
Ethereum is more of a way of life tbh

**randomishwalk** 12:57
Like being vegan

**3xmd1559sporebraytondingo** 12:57
All ways of life are protocols 🙂

**randomishwalk** 12:57
Haha yup

**Deleted User** 16:32
Thanks guys! What I am trying to find out is should I use the currency (Ether) or ticker symbol (ETH)? They both refer to the same thing in different ways.

**Deleted User** 16:33
From the ethereum.org Discord it seems more like ETH is more commonly used. Would that chime with people? What would you expect to see used in a book when discussing Ether/ETH?


### 2021-11-26

**Deleted User** 07:41
<@!301186049323958275> (since you seem to have a good focus on how terms are used, help would be much appreciated).

**pbright2194** 07:48
Check out The Daily Gwei

**sky.cactus** 08:03
Depends on your target audience.  Random traders will recognize ETH faster, a more erudite audience will likely prefer Ether.

**Deleted User** 10:11
A non-technical generalist audience encountering Ethereum for the first time. It sounds like Ether would be the more formal or official version.

**sky.cactus** 10:13
Yeah.  Like saying "United States Dollar" instead of "USD".

**sky.cactus** 10:13
If your audience is unfamiliar with the shorthand, it is better to use the long form.

**sky.cactus** 10:13
Especially in this case, since the long form is only 2 characters longer.

**potuz** 10:33
Perhaps it's a matter of language or regions. But here, the very few people with whom I've spoken about this. Refer colloquially to Ether the token as "Ethereum" as a countable noun, eg "I just sold two Ethereums". I know it's wrong, just pointing out that "Ether" may throw some people off

**Deleted User** 10:44
Excellent, thanks <@!301186049323958275>

**Deleted User** 10:45
I will definitely make clear the correct way to distinguish them. Often hear that myself.


### 2021-11-27

**asna_0101** 13:00
hey guys, what source would you recommend to understand/learn about Solidity and Web3.0. Are there any guides/tutorials for Solidity that have stood the test of time?

**jacknelson** 13:13
stop asking in every channel


### 2021-11-30

**void.xyz** 10:57
I have a question meant for the core developers, or those who are intimately familiar with Ethereum protocol development. How long did it take you to acquire the knowledge/skill set you have today? 

I find myself wanting to dive even deeper into Ethereum beyond smart contracts and even perhaps even be competent enough to contribute to core development one day. A quick glance through the Ethereum Research forum, Github repos and this Discord channel shows the heavy theoretical basis that Ethereum is built on. I understand that this project is ever-evolving and constantly changing, to the point where it seems like a race to keep up with its rapid development, but I still want to be involved 🙂

I feel like the answer is to just stick around and learn as I go. Any other direction or guidance would be greatly appreciated!

**sky.cactus** 11:01
Pick a very narrow area that piques your interest and focus on learning that rather than trying to learn everything.

**void.xyz** 15:09
thanks 👍


### 2021-12-01

**ja_0001** 02:53
If it helps in Spanish speaking countries “Ethereum” is what it is.

**ja_0001** 03:15
For me is like Golf. You can not stop loving it.

**muddlebee** 04:30
we had a long discussion over this. Headover to  ⬇️   for inspiration https://discord.com/channels/595666850260713488/595721451651465227/910226864751140904

**muddlebee** 04:30
<@!99602475178295296>

**randomishwalk** 23:51
A good talk here with a transcript & show notes on open-source building: https://www.joincolossus.com/episodes/24984086/puttagunta-open-source-crash-course?tab=shownotes


### 2021-12-04

**muddlebee** 05:02
> Red Hat is a particularly interesting story because in '93, Red Hat was actually two different companies that came together. One was a catalog business that sold Linux and Unix software accessories and then a second business which was actually 
> 
> Red Hat Linux which was its own Linux distribution that Mark Ewing had started. The two companies actually came together in 1995 and that was how Red Hat, the software company came together. Red Hat became public in 1999 and, lost in history, but Red Hat had I think like the eighth biggest or the 10th biggest first day gain in the history of Wall Street.
> 
> It sort of brought this open source business into the limelight in such a dramatic way. 

Coooool

**randomishwalk** 05:15
One potential theory is that open source is inherently less revenue generative at the onset, but doesn’t need much in marketing and R&D spend so maybe it is similar profitability levels. And certainly more durable given community driven network effects, lots of fork dependencies, and higher quality code assuming there is a healthy and actively engaged community

**randomishwalk** 05:15
Researching the history of open source would be fascinating

**randomishwalk** 05:18
May be the best business model out there at scale when combined with censorship resistance, full onchain transparency, and tokenomics


### 2021-12-10

**randomishwalk** 21:10
Good interview here with joe lubin from consensys (just one POV): https://podcasts.google.com?feed=aHR0cHM6Ly9mZWVkcy5zaW1wbGVjYXN0LmNvbS9wdVB1TGoyNQ%3D%3D&episode=MWFlODA5ZTctMjRmNy00YWUyLWIzYzctZDI2Nzk4NGRmOGJj


### 2021-12-11

**muddlebee** 01:56
https://eth.build/


### 2021-12-12

**muddlebee** 08:47
https://link.medium.com/QBJn6pzcVlb

**muddlebee** 08:52
This is really lit 🔥


### 2021-12-14

**renderjuice** 08:39
Hey R&D team, I’m a 22 year old currently diving into the web3 wormhole. This is the future & I may need some help / resources on developing a DOA. Anything helps, dms are open 🙂

**mpj** 11:39
Welcome <@712791285244887061>

**renderjuice** 12:12
🤝

**randomishwalk** 14:17
**Re-posting here from the ethereum.org discord**👇

I rediscovered this article (“The Cathedral and the Bazaar”) recently—nice to reread it now in the context of crypto + “web3” + all the loud twitter cross-chain FUD. But curious what you guys think about this piece: https://cryptoshire-my.sharepoint.com/:b:/g/personal/esiu_cryptoshire_io/ESF_OcnIqztLj0wBProoSIgBNyspqKbm4FDxS4VtC1C0CA?e=FbAV5N

**randomishwalk** 14:28
Separately does anyone have suggestions for good (preferably intro-level or just moderately technical) textbooks on game theory?

**trent_vanepps** 15:19
check out the Raidguild community, they may be able to provide some support on DAO development

**lightclient** 15:44
<@!712791285244887061> welcome

**ncsyannex** 18:48
Quick question: what would happen to the ethereum network if hypothetically ALL archive nodes crashed at the same time for an extended period of time ( let's say 1 week ) ?

**pietjepuk** 18:49
then someone would sync up a new archive node for those few questions/queries they need it for

**ncsyannex** 19:48
But archive nodes are not required for the safety of the network ? We would just not have access to historical data ?

**pietjepuk** 19:48
Without archive nodes you still have all historical data, but you just don't have readily available access to historical state

**pietjepuk** 19:48
https://www.reddit.com/r/ethereum/comments/jsertm/archive_nodes_vs_full_nodes/

**pietjepuk** 19:51
Note that EIP-4444 [0] proposes to remove this historical data availability requirement from the clients' p2p layer. Of course historical data can still be made available and/or imported by other means (outside of the devp2p/libp2p network for short-term historical data). See also the current discussion in <#745077610685661265> 

[0] https://eips.ethereum.org/EIPS/eip-4444

**ncsyannex** 19:54
Thanks a lot for the info

**pietjepuk** 19:59
Note that this Eth R&D server aims to promote discussion on core protocol development, and tries to avoid creating too much room for "beginner" questions to keep things focused (see also the <#745072678079168654> message). See https://ethereum.org/en/community/online/ for a list of online resources and other Discord servers if you have any follow-up questions 🙂


### 2021-12-17

**muddlebee** 18:34
https://github.com/protolambda/eth2-docs

**muddlebee** 18:35
<@!203220829473996800>  which tool did you use for the architecture diagrams? quite neat 👀

**protolambda** 23:33
<@!812903897072402473> diagrams.net, previously known as draw.io, it's open source and you can run it offline as well


### 2021-12-18

**void.xyz** 08:38
does anyone have any useful resources to learn the more theoretical background behind how ZK-roll ups and optimistic roll ups work? something that dives into the math and code aspect?

**erichfi** 12:24
https://vitalik.ca/general/2021/01/05/rollup.html


### 2021-12-19

**muddlebee** 14:21
https://bisontrails.co/eth2/ben-edgington/

**muddlebee** 14:22
> Ben Edgington, Product Owner for the ConsenSys Teku eth2 client, on the speed of eth2’s origins, the key elements to bringing eth2 to fruition, and surprises discovered along the way.

**muddlebee** 14:22
It was quite an interesting read around the history of Ethereum 2.0

**muddlebee** 14:28
https://bisontrails.co/images/news/2021/2021-03-07-whos-who-eth2-be-g2.png


### 2021-12-20

**rabia7933** 12:11
Is there any recent work undergoing for data availability in shards? <@!273808422753796097>


### 2021-12-23

**80raghavendra** 13:06
If we do NOT consider light clients then what are the use cases that necessitates Merkle Tries?  Isn't rocksDB or levelDB enough?

**80raghavendra** 13:07
We could just keep the hash of the entire state in the block header in place of Merkle state root.

**pipermerriam** 15:40
can you describe how one would "hash the entire state" in the context of rocksdb or leveldb


### 2021-12-24

**potuz** 01:16
I suppose he means to hash the serialization of the state as a single byte buffer instead of as a Merkle tree. This takes essentially half the time than hashing it as a tree. But Merkle proofs, while not being used today in the beacon chain. Will surely be useful

**80raghavendra** 02:53
I understand the role of Merkle proofs (and hence Merkle trees / MPT) in case of light clients and stateless clients. But I do not understand the necessity of it when all the nodes in the system are full-current-state nodes and they are already storing it inside rocksDB which provides faster retrieval and insertion times. 

I understand a full-current-state-node's operations as:
- Load from on-disk rocksDB and convert it to MPT
- Do all the operations like reading data, writing data onto MPT
- Periodically write onto rocksDB 
Is my understanding correct? If so, I see one can do all reads and writes on rocksDB (perhaps in-memory).

Thanks <@364458974906548225> for the question. Yes, thanks <@!755590043632140352> I did mean that serialise and take the hash... How long does it take to serialise and hashing it? Any ideas..

**m.kalinin** 05:58
It would be too costly to re-hash an entire state every time, this would be needed when transactions in a block affect left-most leaves of a state tree and there is no way to re-use the state of hashing instance

**potuz** 10:30
Oh I thought the question was purely about proofs, but yes as Mikhail explains, hashing it as a tree allows you to cache most of the state hashtree and only recompute dirty leaves on state transitions. Last I checked a few months ago hashing a full beacon state from scratch took about 300ms on all clients but Teku. That can be a bit longer these days

**80raghavendra** 13:39
Thanks <@!425572898787426305> and <@!755590043632140352> I now understand the problem with just hashing.

BTW <@!755590043632140352> do you know the size of the full Beacon state when you tried hashing?

**potuz** 13:57
I've been working on hashing for a while now, I'm finishing an assembly library optimized for Merkle Trees, you can take a look at <https://hackmd.io/80mJ75A5QeeRcrNmqcuU-g> and <https://hackmd.io/hOZnkh50RKehsOyf0b3CdQ> I'm not sure if the sizes are there, but the dates are right, I remember the state to be around 30Mb when I checked, but I may be wrong. I'll run a new set of benchmarks with the new library soon cause I want to try to convince at least the non-vm clients to run with it instead of blst/openssl or whatever hashing library they use


### 2021-12-26

**thehacktivist** 09:12
Good day everyone 😊
I wonder how can I put a record on thr blockchain as an NFT?
Do we've to use IPFS for this
Well nfts have a URI field, for eg. the URI for images are the url at the IPFS. We can do something similar i guess
In case of records, can we upload them on IPFS and share the URL in URI field?
@ me while answering
Thanks


### 2021-12-27

**abcoathup** 01:09
<@!548796709031903232> This discord is for Ethereum protocol R&D, try asking in CryptoDevs discord https://discordapp.com/channels/595666850260713488/745072678079168654/745076277265825802

**thehacktivist** 03:43
Apologies but I asked in various Discord communities but did not receiv an answer.


### 2021-12-28

**abcoathup** 07:49
It is possible. Have a look at some of the NFT marketplaces for music NFTs and open the contracts in Etherscan to see how other projects have done this.

**thehacktivist** 07:57
Alright

**thehacktivist** 07:57
Thanks


### 2021-12-29

**sabnock** 10:08
Never came across the EthHub website until now. Filled with lots of high level info

**sabnock** 10:08
Very nice


### 2022-01-04

**ja_0001** 18:03
May be you will enjoy either <#843176491386667018>

**sabnock** 18:07
I applied once but didn't make it

**sabnock** 18:07
for cohort 0

**sabnock** 18:07
If they do cohort-2, I will try again


### 2022-01-06

**wqed.** 00:43
Hello folks, I'm interested in the MEV problem, but I have many gaps in my basic understandings that I'm trying to work out.  Was wondering if someone could point me to resources or a set of concepts which expose the answer to this question:

Why is MEV inevitable?  Many solutions I see being proposed seem to lean into the idea that MEV is going to exist because some block proposer always has the ability to order transactions to maximize self interest, so instead of elimination of the possibility of MEV, it's harnessed in PBS.  My stupid question is: why can't MEV be eliminated by imposing some transaction ordering in proposed blocks?   Sorry if this is super basic, Thanks for any insight or pointers!

**abcoathup** 01:31
Try the Flashbots documentation: https://docs.flashbots.net/new-to-mev

**3xmd1559sporebraytondingo** 02:42
> My stupid question is: why can't MEV be eliminated by imposing some transaction ordering in proposed blocks?

In this case transactions could be omitted from a block to make the block more favourable, or the ordering method (e.g. time of arrival) may be difficult to implement without being gamed or without leading to centralisation (flashboys-style latency wars).

I haven't thought enough about the downsides it brings about other than computational cost (which is significant) but one could require a minimum Spearman's rank correlation coefficient on tipfees vs transaction position within a block. I like the idea of 'higher tipfees = access to earlier gas in a block' like we saw with PGAs (Priority Gas Auctions): currently it's easier to land at the top of a block through flashbots, and the payments for preferred ordering can be out-of-band / non-ETH. This economic abstraction can occur for the tipfee but not the basefee, since tipfees bidding is essentially a first price auction. In principle there's no reason why in the PGA days (pre-EIP-1559) for high gas price bids to land one at the top of a block (miners could place you anywhere) but in practice they would tend to order it with highest fee transactions at the top (leading to users to bid more to secure the early gas in each block).


### 2022-01-07

**astarinmymind** 03:21
<@!211091239112671234> Any recommendations (books, blog posts, etc) for learning about security that we can apply to the blockchain umbrella?

**holiman** 06:31
Good question, I don't have any off the top of my head. I'll think about it

**nibnalin** 22:58
wrote up a summary of all the theory underlying zkps:, might be interesting to folks here 🙂 https://twitter.com/nibnalin/status/1477814031490580480?s=20 (x-post <#595721451651465227>)


### 2022-01-09

**sabnock** 17:29
https://devansh.xyz/blockchain-security/2021/09/17/genesis-0x01.html

**sabnock** 17:46
The Uncommon Core podcast with gakonst was a good intro to MEV, but I'd rather read those papers to get deeper info

**randomishwalk** 23:08
what do folks here think about this debate? Trigger warning it is very long and technical but I think this is probably a crowd that doesn’t mind either of those things <:coffeegm:875406318373048351> 

https://podcasts.google.com?feed=aHR0cHM6Ly9mZWVkcy5idXp6c3Byb3V0LmNvbS83NjcwMzMucnNz&episode=QnV6enNwcm91dC04ODQyMDE2

**randomishwalk** 23:09
Also realized I had been mispronouncing Dankrad’s name for months 💀


### 2022-01-10

**randomishwalk** 05:08
Think the flashbot GitHub should have good resources. Hasu from paradigm has good writings/talks on the topic as well as you pointed out w/ uncommon core

**randomishwalk** 05:18
Perhaps yet another dumber question than the one first asked by <@427013411004612618> — why is MEV a problem at all? Is MEV that much of a deadweight loss to the system vs being a source of revenue capture to allow block proposers to operate profitably, thereby being part of the “necessary” security budget of ethereum?

To use the “ethereum is a nation-state” analogy, I’d rather have a well-funded defense budget that is deployed in the best interests of the commonwealth but have a little bit of “corruption” than a squeaky clean one that is ineffective and would need to be funded with seigniorage

**3xmd1559sporebraytondingo** 05:47
One issue is that capturing MEV creates negative externalities / degrades throughput, and another is that MEV can lead to consensus instability (reorgs at a minimum degrade UX of accepting payments, and be even nastier). 

Consider a humble sandwich attack: a single Uniswap tx that consumes about 105,000 gas leads to another transaction on either side. Now there's 315,000 gas consumed for the utility of a single person swapping, at the expense of the primary swapper.

(there are 'triple stacked sandwiches' with three 'authentic' tx with the two MEV-capture tx (the bread) on either side, but these are far rarer than the single-stacked, humble sandwich).

**randomishwalk** 07:14
Thanks that’s helpful. Yeah agree sandwich attacks / MEV in general seems to be a “non-productive” use of gas (could make a similar claim in tradfi about usage of bandwidth for HFT / algo hedge funds which is probably the right analogy here). 

That said, it seems like explicitly tagged “MEV bots” actually account for a very small portion of gas used per this: https://ultrasound.money/

I wonder if anyone has done a study / crunched the data on how much more incremental slippage MEV causes on DEXs or how much of the total gas usage around DeFi-specifically (not sure how MEV works in the context of NFTs for example?) comes from productive activities vs MEV

**xenonmind** 08:54
Hey. I want to get into blockchain development on ethereum. I am fully fluent in python and above average in java. Can someone suggest me a path from where I can begin the blockchain development?

**chris2_2_2** 10:30
I'm waiting on actual Yakuza MEV. ETH organizations like exchanges paying protection fees to ensure their stuff is included or paying mercenary fees to ensure their competitions transactions are excluded. There's a lot of real world examples of practices that were banned that haven't been tried yet.

**3xmd1559sporebraytondingo** 12:55
I'm not well read on HFT, but I think there are claims that liquidity commands a premium: if a stock trades close to the stock exchange's tick size then the market might function worse / be less efficient (e.g. respondant to information). Share splits / redomination shouldn't add value (outside of the psychological) except in unit issues like this.

**3xmd1559sporebraytondingo** 12:55
There are other arguments for the value of liquidity, so at least HFT provides some positive externality.

**3xmd1559sporebraytondingo** 12:57
If miners took smaller cuts from Flashbots Searchers, then DEX prices might be a little better, since they'd accept making smaller arbitrages than they do now.

**3xmd1559sporebraytondingo** 12:59
Do Ethermine reorgs come close enough?

**chris2_2_2** 13:09
I’ll admit my ignorance there. They don’t have enough hashrate to reorganize eth I think?

**muddlebee** 18:18
check the pinned post at <#745072678079168654>

**3xmd1559sporebraytondingo** 23:38
Assuming they have 25-35% hashrate, they'd be able to pull off short-term reorgs with decent probability. If the MEV eclipses the tx fees it could be worth risking. https://miningpoolstats.stream/ethereum places them at 32%, and miningpools.com/ethereum/ places them at 27%. I'm not sure about my statements here though.


### 2022-01-11

**chris2_2_2** 03:31
I mean are they doing so though? Ethermine seems like the pool with the most invested in eth2

**johnydony** 06:39
Hello guys. 
I have a wonder that how's transaction full lifecycle Post-Merge. 
In my understanding like below. 
```
(user): sign_transaction >> (user) send_rawTransaction >> (EL client)receive transaction from user >> (EL client)Received_transaction_in_the_mempool >>(CL client) send engine_preparePayload to EL client >> (EL client) send engine_getpayload with Execution_payload which has user transaction to CL client >> (CL Client) get Execution_payload and send to EL client wich engine_execution_payload >> (EL client) respond to engine_execution_payload with blockHash and status to CL client >> (CL client) started to consensus process 
```

**johnydony** 06:39
Is this correct process ??

**johnydony** 06:43
I have seen the https://hackmd.io/@n0ble/consensus_api_design_space#Block-proposal-flow 
This one <@!425572898787426305>  written. 
But I'm not sure that process is same as actual implementation.

**m.kalinin** 08:21
You better look here, https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md -- this is the spec we ended up with.

The transaction flow you have outlined looks correct in general, except fo `preparePayload` has been unified with `forkchoiceUpdated` which you can find in the spec

**johnydony** 08:37
Thank you so much Mikhail. 
I already have seen that specification, But those spec can't be understand easily. 
That's why I look your kind of `annotated`specification.

**m.kalinin** 09:04
you're welcome!

**monkeyontheloose.eth** 09:45
GM!

**monkeyontheloose.eth** 09:45
anyone seen any good illustrations of eth blocks?

**monkeyontheloose.eth** 12:34
for documentation purposes

**johnydony** 14:40
Regarding with PBS proposal <@!273808422753796097>  written, It's quite hard to understand why this research came out. 
Because of CALLDATA gas cost and related with EIP 4488?? 
That the hybrid PBS proposal possibly adopted in practice when verkle tree deployed.  Isn't it?

**johnydony** 14:41
https://notes.ethereum.org/@vbuterin/pbs_censorship_resistance#Solution-2-can-we-still-use-proposers-%E2%80%9Chybrid-PBS%E2%80%9D-but-only-for-inclusion-of-last-resort

**johnydony** 14:43
If someone provided some context would be so much appreciated.

**johnydony** 15:00
I don't think that this PBS research doesn't comes out because of MEV only.

**randomishwalk** 16:32
You do raise a good point on cartel formation and IRL market practices (cornering the market / outright collusion / using non-public info, basically what whales do often in less well trafficked ethereum DeFi protocols) that are clearly banned in most credible meat space economies that are either rampant in crypto or are nascent but likely to be rampant and cause negative externalities for all other users. The question of what is or isn’t “legitimate” network activity begins to get murky i think once you go beyond blatant manipulation of gas market mechanisms

**randomishwalk** 16:35
I suppose this comes down to a couple issues: 1) protocol and incentive design (this point of this discord), 2) crypto education (the point of many other orgs within and beyond ethereum), and 3) fuzzy but very important alignment of cultural/social values that dictate onchain behavior (yes we need to design cryptoeconomic/cryptographic secure networks but values are impt too imo). But sorry this is veering off into a tangent. Back into my hole now

**randomishwalk** 16:38
That’s essentially a market structure problem no? Ie the relative market concentration of miners vs the bargaining power of searchers? I guess tbd how that evolves in a post-merge state of the world and how the validator set concentrates or (ideally) fragments over time

**randomishwalk** 16:39
Hasu did a good MEV deep dive on his pod with MEVintern. Way over my head so need to learn a bit more

**chris2_2_2** 19:28
Yep. And as soon as more money is involved and someone wises up it’ll happen. Some Eth mining pools  figured out they could use MEV 2+ years ago and did it for themselves to benefit their own trades. I completely expect some exchanges to prioritize themselves.

**randomishwalk** 19:52
Yes probably happens today too tbh. But post-merge, I suspect it'll show up when you see exchanges or other custodial-staking pools offering yields *well above* what should "naturally" occur, assuming they don't fund that incremental staking yield that their customers can earn themselves (wouldn't put it past the CEXs to "bribe" retail consumers given it may be beneficial for them to do so from a customer retention and new customer win rate standpoint)

**chris2_2_2** 19:54
Binance could offer 1-2% over market and use their power to block other cexs

**chris2_2_2** 19:55
Your totally right.


### 2022-01-12

**j2121_** 18:09
Hey everyone, hope all is great. Curious if there is anyone who could help me as I'm contemplating whether it's realistic for me to set up an eth validator / and have some questions. I'm not technically savvy either, so it's been a bit of a challenge to say the least. Anyone here that I can chat with? Thank you, much appreciated

**sky.cactus** 19:52
Have you already reviewed <https://launchpad.ethereum.org/>?

**j2121_** 19:57
<@!301186049323958275> - I haven't but I will now, and revert back with questions  - if that's cool with you?

**chris2_2_2** 20:07
Setup is pretty simple if you’ve used eth before

**j2121_** 20:36
<@!636289909359116290> - ok that's good to hear 🙂


### 2022-01-13

**samajammin** 01:43
Hey folks! We just had our ethereum.org sprint planning meeting yesterday & our main focus is the "Eth2 rebrand": https://www.notion.so/efdn/Eth2-rebrand-ethereum-org-a799a4dbbcc14a0a94ad913206ecdb65

Our team has committed to shipping updates on this by the end of the month & we'd appreciate content reviews from you folks if you have capacity! I can share preview deploys here as they become ready. Thanks in advance!

**samajammin** 01:44
Related to this, <@!397809066115727383> created a PR to update our client docs to add consensus clients: https://github.com/ethereum/ethereum-org-website/pull/5064

We'd appreciate any feedback on this! Feel free to comment or suggest changes directly in the PR.


### 2022-01-16

**mpj** 16:26
Is this notion page not public?


### 2022-01-17

**abcoathup** 09:48
Looks like you need a Notion account to view.  They are free to create

**haochizzle** 18:45
Hey y'all! We recently released a new blog post (https://medium.com/chainsafe-systems/on-client-diversity-in-decentralized-networks-848aeedfb49d) on the importance of client diversity in blockchain networks, including ofcourse Ethereum! 

Would love to get a signal boost on this educational piece 😊  

https://twitter.com/ChainSafeth/status/1483144684109287428


### 2022-01-20

**samajammin** 14:46
Bummer that’s lame they require that now 😕

**samajammin** 14:49
Hey folks! Following up on our Eth2 content updates, we have a PR we’d love feedback on. Feel free to check out the pages via the preview deploy (don’t worry about reviewing all files in the PR - many are link updates & translation file updates) https://github.com/ethereum/ethereum-org-website/pull/4915

**samajammin** 14:49
Thanks in advance 🐼


### 2022-01-23

**donnoh** 12:27
gm! a couple of days ago I published an Awesome Blockchain Scalability repo that lists all the resources I find along the way about the topic! I started building it for my thesis but I realized it could be useful for the community too 😊

https://github.com/lucadonnoh/awesome-blockchain-scalability


### 2022-01-24

**samajammin** 18:51
<@!301186049323958275> finally 🎉 https://twitter.com/ethdotorg/status/1485644472880877572?s=20

**samajammin** 18:51
It's happening! 🙂 https://twitter.com/MyCrypto/status/1485685131578806273


### 2022-01-25

**80raghavendra** 06:23
Are the precompiles for BLS_12_381 operations scheduled to go on Mainnet?

**m.kalinin** 06:47
It's not yet scheduled, but it's been considered for inclusion into Shanghai fork that is planned after the Merge. A bit of discussion around this was at the end of this call https://github.com/ethereum/pm/issues/449


### 2022-01-26

**80raghavendra** 10:43
Is there a work around till then?

**m.kalinin** 12:24
I am not aware of any. But using an oracle might work depending on the case


### 2022-01-27

**80raghavendra** 01:27
Thanks

**80raghavendra** 12:58
Is my understanding correct?
- We can use Alt_BN_254 curve for threshold signing now. The precompiles on 7 and 8 support the verification of aggregated signature.
- The security of Alt_BN_254 curve is lower around 80 bits as compared to BLS_12_381 (~117bits)
- Is threshold signing on ECDSA, any better?


### 2022-01-30

**treyzania** 20:08
if I'm understanding what you're asking right, there isn't any threshold ECDSA signing

**treyzania** 20:08
although 2p-ECDSA is a thing

**treyzania** 20:08
oops this is 3 days old


### 2022-01-31

**meowbroski** 21:27
How do you plan on measuring Scalability?

**potuz** 22:30
What sort of benchmark are you interested in? Some measures are inherent to the protocol and do not need to be measured: things like "blocks per day" for example. Others can be benchmarked in an application basis, things like, "synced blocks per second". I suspect you are interested in a mixture of those: things that pertain to scalability of the form "how many transactions per block can we process?" Where there's a component of the protocol and another of the implementation

**potuz** 22:31
> why different applications though?
Because different clients (may) perform differently the same task. Some may optimize for disk space others for fast state transition and so forth

**potuz** 22:31
> is there a place I can read?
I don't think I understand exactly what you want to measure, but if you want to benchmark for example state transition processing time as a function of block size I'd look into the repositories of Besu, Erigorn, Geth and Nethermind

**potuz** 22:32
> yes, throughput latency in transactions
Then you shouldn't be benchmarking the protocol, but rather different applications. The bottleneck currently seems to be dictated by state growth and it's a can of worms that I don't want to open here. But what I want to say is that there's no "number" that to can get that is the current "number of transactions we can process per block". Rather you can get a table where the gas limit is an entry, the number of transactions is another, and then you get biproducts like block size, etc

**potuz** 22:33
> I want to measure Ethereum scalability
TPS is dependant on block size, of you increase block gas size you will get more TPS. This is not something that you can "measure" more than you can compute it. Scalability is a broad term, do you mean TPS > N while keeping M validators?

**potuz** 22:33
Things get complicated if you want to start including all parameters that enter the equation: user demand, disk space, CPU, bandwidth, etc

**potuz** 22:34
Moved from <#745077610685661265>  what I could


### 2022-02-01

**symme7ry** 04:13
I was listening to an interview with John Adler, and he was saying that the algorithm to find a surround slashing offence is N^2, where I think N is the number of validators (or attestations?). He also claimed N could be several million in the worst case, and it sounded like he was saying it was infeasible to check thoroughly. Is this accurate? Is it possible that validators are doing surround voting and getting away with it because checking is too difficult?

**pietjepuk** 09:08
https://github.com/protolambda/eth2-surround

**meowbroski** 10:15
Hi guys, what top private Ethereum networks are there? Also, do they have scalability benchmarks?

**meowbroski** 10:17
*Im basically looking for:*
**1.** Top 3 private Ethereum networks
**2. **Each one of these Ethereum networks benchmarks in terms of scalability (trhoughput & latency) (graphs & numbers) 
**3.** Actual benchmark analysis for the public Ethereum networks scalability

**pietjepuk** 13:19
I'd suggest you start with a literature study on what metrics may or may not make sense for EVM-chains or Ethereum clients. You keep throwing the term "benchmark" around, but that is really rather broad and vague. Same goes for scalability, latency, and throughput. 

I'd also say that this is not really the server for support questions (like formulating your research question/hypothesis), see the message in <#745072678079168654> . Maybe Ethereum stack exchange or Reddit would be better, but even then I'd still suggest starting with diving into the literature yourself first. Take a look at some Ethereum conference talks/presentations/papers, ethresear.ch, or just browse related/cited papers with scholar.google.com. 

One general suggestion I'd have is though is to narrow your scope, by _a lot_.

**meowbroski** 14:37
interesting, thank you, i will ofcourse read more into it. But when you say `narrow your scope`, can you give me an example?

**timbeiko** 15:06
Focusing on a subset of the entire problem, because they each have different bottlenecks. Here's one example of a very influential paper on the topic <@!741734991767142470> https://www.ndss-symposium.org/ndss-paper/broken-metre-attacking-resource-metering-in-evm/

**timbeiko** 15:08
This is a bit more tangential, but covers the interactions of the fee market changes and throughput https://arxiv.org/pdf/2201.05574.pdf

**meowbroski** 15:17
OMG Tim

**meowbroski** 15:17
yes my man

**meowbroski** 15:18
This is extremely good, but now im wondering about one thing

**meowbroski** 15:18
idk if you specifically know about this

**meowbroski** 15:19
but in the first link, i clicked no the video button

**meowbroski** 15:19
which took me to their presentation

**meowbroski** 15:19
they said they `Replayed transactions and record stats`

**meowbroski** 15:19
where/how can i replay and record transactions?

**timbeiko** 15:20
There are a lot of ways to do that: either running your own node, using a service like blocknative, or something like hardhat which allows you to shadow fork mainnet. Really depends on what you are trying to do

**meowbroski** 15:21
and i can replay transactions from other users?

**meowbroski** 15:22
or only my transactions


### 2022-03-01

**sabnock** 17:21
https://twitter.com/0x_doggie/status/1496507944803848194?t=aAOKRD5M6wpSW-Ysywxcuw&s=19

**sabnock** 17:23
https://twitter.com/noxx3xxon/status/1498012273201360908?t=tlH15BrvLO-0tNk78Jqkfg&s=19

**sabnock** 17:23
All the best resources for the EVM


### 2022-03-03

**xhellaketchup** 01:43
yo looks like some great reading. im new to this but id like to learn more about solidity so thank you

**sabnock** 01:44
Best way to learn about Solidity is the official documentation.

**sabnock** 01:45
https://github.com/gakonst/solidity-book

**sabnock** 01:45
Good stuff in here too

**xhellaketchup** 01:46
thank you much appreciated will get my reading on asap 🙏

**ja_0001** 02:39
Hi. Any one knows where to read about blocks creation after the merge ? Eip ?


### 2022-03-06

**king___arthur** 02:14
hey everyone, just want to ask, i have a client asking me to do a relaunch of their token. but in order to do that, I'm thinking how can I extract the liquidity of the old token that I can use for the liquidity of the relaunched token?
i'm assuming this isnt possible but just want to be sure that my assumption is correct

**sky.cactus** 05:41
This Discord server is for discussion about R&D related to the core protocol and not the appropriate place to seek guidance/suggestions about development of applications built on top of Ethereum.


### 2022-03-11

**80raghavendra** 06:54
Are Merkle proofs used anywhere apart from light clients? 

I was under the impression that dapps will require Merkle proofs to trust the data provided from JSON_RPC queries. Am I right? How do all dapps currently work?

**killari.** 07:01
they are used in various places in dapps (airdrops, whitelists, zk proofs...), but not sure if you think that as part of "anywhere". Dapps are generally blindly trusting the JSON_RPC queries and they don't validate the results

**80raghavendra** 07:05
Can you expand how Merkle proofs are used in Airdrops, Whitelists, Zk proofs?

**killari.** 10:57
google for "merkledrop" "merkle whitelist" "merkle vector zk proof"


### 2022-03-12

**80raghavendra** 01:21
Thanks. Will do


### 2022-03-14

**frankiefab** 15:11
I made this collection of Free Blockchain Development learning resources months ago. 

https://github.com/frankiefab100/Blockchain-Development-Resources


### 2022-03-16

**nickcrow_** 09:36
Hey everyone, I lead the in-house research team at Mycelium. We have recently gone through a bit of an upskilling phase which has left us with a series of educational deep dives. We only have a few up on our site atm but we will be pushing them out weekly. 

The complete collection covers a pretty varied range of topics, but we will be focusing more on zk and cryptography work in the near future. I hope these docs are beneficial to you.

(edit: Also if anyone is interested in providing feedback on some of our unreleased docs please reach out)
https://mycelium.xyz/research


### 2022-03-17

**80raghavendra** 11:03
I looked into Merkle drops, whitelists etc. But those appear to orthogonal to what I was looking.

I am kind of surprised that dapps blindly assume a node serving JSON-RPC data. The whole consensus algorithm is built tolerating Byzantine nodes. What if the back-end node is a Byzantine?

What exactly is the reason for not using Merkle proofs? I guess the API get_proof() is already there. Is it because proof sizes and verification times?


### 2022-03-18

**killari.** 10:30
how would the client use the merkle proof here?

**80raghavendra** 12:50
Suppose the client queries for an account balance, and the client is keeping track of the state-root. Then when a RPC node returns the balance, it should also come with a Merkle proof. The client then checks this Merkle proof with the tracked state-root and proceeds.

This means you do not have trust blindly the RPC node. With Merkle proof validation, the trustless promise of Ethereum extends to dapps as well then.

Yes it also means that the client is running a light client to keep track of the state-root

**sky.cactus** 14:00
One problem is that merkle proofs are very large, which is part of why we want to switch to verkle trees.

**sky.cactus** 14:01
When you execute a contract call, you may access many storage slots, and you need a proof for each (or an aggregate proof of them all).

**sky.cactus** 14:01
Unfortunately, merkle proofs don't compress well when they aggregate, and the current state layout isn't particularly conducive to slimming this down.

**killari.** 14:50
yeah, and you need good access to the state-root


### 2022-03-21

**80raghavendra** 05:16
Yup, I see that Verkle proofs will greatly reduce the aggregated proof sizes

**nomypython** 10:28
https://www.linkedin.com/posts/naumanalimurad_privacy-blockchain-web3-activity-6911613703477964800-d0P_

**nomypython** 10:28
I'm not good at writing


### 2022-03-22

**sma4321** 17:27
is there a list anywhere of the various bits of infrastructure that need to be run for eth and the various (decentralised or otherwise) options that exist? The first cut of that list is probably the infura services list, but there should be multiple options for everything. Maybe an ECH project to encourage diversity and show where competition is needed? (and give a path to market/discovery for new services who might want to compete with infura)


### 2022-03-28

**80raghavendra** 14:15
A basic question. Why do we need two things - state tree (Merkle Patricia Trie) and a state db (rocksdb / leveldb)? Isn't data duplicated? 

I know state tree provides state root and Merkle proofs, then why do we need state db, use just state tree all the time?

**kevaundray** 16:13
It seems your question is: **If we have a trie/tree why do we also need a database?**

If you have a **trie data structure**, you will also need a **storage layer** to store the original data and also any intermediate data that the trie may produce such as hashes.

The storage layer could be in-memory or it could be persistent like rocksdb or leveldb.

The trie is able to access the storage layer in order to do operations such as make merkle proofs, compute/update the state root. 

Sometimes implementations do duplicate data by creating two storage layers. One is persistent and could be rocksdb/leveldb. The other is in-memory and is referred to as a cache. The cache is much faster to access, so you put commonly retrieved items in it to make trie operations faster.

(This is in general, I don't know how it works exactly in Ethereum)

**80raghavendra** 22:16
Thanks <@!427491045308235776> 

Suppose we do not need Merkle roots for some reason, then is rocksdb not enough?

Suppose also that I take care of cache. Then do I need state tree at all? I can work on rocksdb directly. It too provides efficient read and write accesses

**kevaundray** 22:31
Yeah exactly, if you don’t need to create merkle proofs or a merkle root, then you could store the data directly in a key value database.

**kevaundray** 22:31
You will still be able to verify merkle proofs given a root, but you would need to get the root from some trusted source

**muddlebee** 23:55
miss your blogs ser

**kevaundray** 23:57
I don’t understand, can you rephrase?


### 2022-03-29

**muddlebee** 00:00
Hey Kev. I remember reading something around Number Theory and Cryptography <:PES_SusThink:672161498080215050>  which I found out while staking your github repo. I don't exactly remember 🥲

**muddlebee** 00:01
It was a good read. probably have it bookmarked somewhere..

**kevaundray** 00:02
Oh that might have been from the notepad on my site. Glad it was helpful 🙂

**muddlebee** 00:05
Some interesting stuff by Kev https://github.com/crate-crypto


### 2022-03-31

**paperliss** 01:06
Looking into resources to learn web3 development I have been recommended cryptozombies + freecodecamp or chainlinks Smart Contract Developer Bootcamp both of which look to be about 2 days worth of material. Surly 2 days is not enough time to become a smart contract developer, especially considering that consensys's bootcamp is 11 weeks?

**gurukamath** 10:19
https://ethernaut.openzeppelin.com

**trent_vanepps** 14:34
https://twitter.com/trent_vanepps/status/1509538632016801792?s=20&t=RQzPSM9y-R56aF0lAhcILQ


### 2022-04-07

**balkage.** 15:16
In gossipsub when a node wants to publish a message does it knows if the message sent was consumed by other nodes, like a "proof of delivery"?


### 2022-04-09

**krsna2683** 14:47
Hi, I came to this server from Eth2 hacker start (https://notes.ethereum.org/@protolambda/eth2_start). 

I have been mainly building Web3 applications and would like to do something at the protocol level. 

I thought of getting started by working on a project like the ones listed on the page but I noted that the page is 2 years old. I wonder if someone could tell me which of the projects would be most relevant at this time or alternatively point me to other resources. 

Thanks.


### 2022-04-10

**sky.cactus** 02:24
Depends on what interests you.  There is certainly lots of work to be done, ranging from the portal network, EIP championing, EIP editing, research projects, cryptography, etc.  Generally I just recommend finding something interesting and start submitting PRs.


### 2022-04-14

**80raghavendra** 05:27
A basic question regarding Ethereum clients. Are they required to maintain a full Merkle Tree for the entire state? or Do they maintain a partial tree?

**sky.cactus** 05:47
You need a full tree to calculate the state root every block.

**80raghavendra** 05:48
Can such a big tree be stored in RAM?

**sky.cactus** 05:48
Depends on how much RAM you have.  😄

**sky.cactus** 05:49
To calculate the state root, you only actually need the mutated branches, which is a *much* smaller set than the full tree.

**sky.cactus** 05:49
So one can imagine a design where you keep the recently touched set of branches in RAM or something, and you only go to disk when you need to read in a new one.

**sky.cactus** 05:50
That being said, for failure recovery you *do* want to constantly be writing updates to disk.  Maybe you only write every 100th update to disk though, since you can just re-execute the last 100 transactions on failure recovery.

**80raghavendra** 05:50
Hmm... Thanks...

**80raghavendra** 05:51
I guess Erigon approach is a little different.., Or is it?

**yperbasis** 10:27
We maintain the upper part of the Merkle-Patrcia trie in the DB.


### 2022-04-19

**caseygardiner** 00:58
Is this really educational?

**pwnh4** 12:53
Hey everyone, I recently published a post on The Merge to explain how it will work and what the `#TestingTheMerge` community is doing. I used the Merge section of this discord to give an update on the testing effort. If you have any feedback, feel free to reach out!
 https://pwnh4.com/posts/the-merge
https://twitter.com/pwnh4/status/1516394142645035017


### 2022-04-21

**ryan.fitbit** 01:54
hey guys, my company is the first, to my knowledge, OOH media company to form a full-fledged crypto division. We are getting lots of RFPs in for upcoming ETH conferences. I know lots of crypto companies are starting to look at high impact, strategic OOH to get their brand/project in front of real world audiences, b2b, and specifically crypto audiences-what is the best way to share our one-sheet? Would this be the right part of the server? I want to ask first before posting.


### 2022-04-30

**donnoh** 07:42
gm just published the first article on scalability.guide: https://scalability.guide/posts/decentralization_and_scalability/


### 2022-05-05

**aeitro04** 03:12
can anyone help me in calculating the gas fees for my collection of 5000

**abcoathup** 05:08
This Discord is for Ethereum R&D.  Try asking in CryptoDevs discord: https://discord.gg/5W5tVb3

**aeitro04** 05:11
ok

**trent_vanepps** 14:44
https://twitter.com/trent_vanepps/status/1522221779732811776


### 2022-05-07

**andrei12750755** 15:17
<#672059911034634243>


### 2022-05-09

**chris2_2_2** 13:58
Were working on our own client. How did you guys pick cool sounding client names like prysm or teku?


### 2022-05-11

**protolambda** 13:21
<@636289909359116290> tell us more about the client and we can help name it 🙂

**chris2_2_2** 13:25
It’s a go client for the chia chain. Flex gochia just doesn’t roll off the tongue 😅

**protolambda** 13:34
Not sure if you're into spanish names, but maybe something like "Zapo". It's from a verb to sap a tree, or to mine. Seems suitable for a blockchain with an organic theme.

**chris2_2_2** 13:35
We were thinking of tree themes

**chris2_2_2** 13:36
Eth client names are just really good 😅

**jgm** 13:36
Call it 'mint'.

**chris2_2_2** 13:36
That’s a cute one

**chris2_2_2** 13:37
The mint node went out of sync yesterday 🤔

**protolambda** 13:37
Burning has a whole new meaning in the organic theme <:hmmm:854160624560111626>

**chris2_2_2** 13:38
Yeah not sure given the current world focus on the environment that the burning term should be used anymore. Composting?

**chris2_2_2** 14:42
Crap its so hard to think of a name

**timbeiko** 16:30
tria - mix of chia/trees/and 'time' given PoST

**timbeiko** 16:31
also, no obvious google search duplicates
[attachment: Screen_Shot_2022-05-11_at_9.30.59_AM.png]
[attachment: Screen_Shot_2022-05-11_at_9.31.05_AM.png]


### 2022-05-13

**louis_pli** 16:48
Hi, I'm trying to find a technical description of the consensus mechanism of PoS ethereum, I've found https://ethereum.org/en/developers/docs/consensus-mechanisms/pos/ but it has very little details

is there a detailed description of it (in a paper, not a youtube beginner's friendly explanation)? or a link to the consensus algorithm it's based on (i think i've heard the name but forgot it)

Thanks in advance 🙏

**louis_pli** 17:11
ok found the casper protocol: https://github.com/cbc-casper/cbc-casper-paper/blob/master/cbc-casper-paper-draft.pdf

**faraz3920** 22:38
Question on how are eth2 shards  secured ? If the main chain and beacon chain have 3000 validators and say eth2 execution shard has only 300 nodes.      To compromise the the eth2 **execution** shards does the attacker have to control 300 nodes or 3000 nodes ?

**faraz3920** 22:39
with data only shards each shard benefits from shared security of ETH2. Does this break with execution shards ?


### 2022-05-16

**ralexstokes** 16:01
this is what you are looking for: https://arxiv.org/pdf/2003.03052.pdf

**ralexstokes** 16:03
i wouldn't really think about mapping "nodes" to a "shard" -- better to think about: how many validators are attesting to the validity of a state transition?

if we had a sharded execution world then you would see something like a subset of all validators attesting to the shard transition

so the security of that transition would be limited by a majority of the validators in that subset

(presuming you don't have any kind of fault proofs)


### 2022-05-17

**louis_pli** 07:29
Thanks a lot 🙏


### 2022-05-23

**nevermore_evermore** 00:58
Will the last 2 papers posted in this channel be including concepts of the beacon chain and shard chain also?

**nevermore_evermore** 01:30
also of the 2 which should i read first


### 2022-05-29

**donnoh** 19:14
https://scalability.guide/posts/maximising_light_clients_security/


### 2022-06-01

**samajammin** 10:54
Hey folks! Just updated this PR from draft to ready for review: https://github.com/ethereum/ethereum-org-website/pull/6144

Appreciate feedback from anyone/everyone. Feel free to add any juicy links or resources that you think would be a good addition 😄

**samajammin** 10:56
Shout out to <@840137734768689163> who wrote most of the content here 🙂

**samajammin** 10:56
Thanks to <@486501030046203915> & <@520034910149410861> for the feedback. We tried to incorporate all your suggestions if you'd like to take another look!

**barnabemonnot** 11:01
will do so very soon, thanks sam!


### 2022-06-03

**samajammin** 17:27
Annnnnd we're live 🎉 https://ethereum.org/en/community/research/

**samajammin** 17:27
Feedback & edits to this page still appreciated!

**samajammin** 17:30
Areas we'd love help with are dedicated sections to specific areas of research, e.g. around single slot finality, data availability sampling, PBS, etc.

**carter_0369** 21:30
Pardon if this is the wrong place to ask. Would you guys have anything on Automated Market Makers and deploying them?


### 2022-06-04

**sky.cactus** 02:27
This isn't the right server for such questions/discussions.

**carter_0369** 13:34
Would you happen to have any suggestions?

**potuz** 14:42
<#745072678079168654>

**carter_0369** 14:44
Thank you! I appreciate all the resources in this server


### 2022-06-06

**Deleted User** 07:53
Correct me if I am wrong, but ETH PoS will work like this for most users:  
-Users send their ETH to a staking pool, and have no control over their ETH
-Pool wallet is basically as safe as an exchange wallet at this point, and exchange might go wild and steal all staked ETH ?

**obi0837** 08:18
Hi, Have been studying soulbound NFT's/tokens. Technically souldbound NFT's are ERC721 without transfer and transferFrom function right ?

**timbeiko** 16:20
Depends what you mean by "most users". If you are just sending transactions on the network, basically nothing changes from the user PoV. You send your transaction to your node/MetaMask/etc. and it gets propagated over the network. The validator which produces the next block will include it (assuming gas price is high enough like today). 

For users who want to be validators, there are many options: if you have 32 ETH, you can run your own validator. With 16 ETH, you can run a rocket pool one. If you have less than that, there are different pools or exchanges you can use. In that case, you do trust the pool or exchange with the security of your funds. You can check out this page for more info: https://ethereum.org/en/staking/


### 2022-06-07

**jiekai9348** 01:56
I remember reading a pdf (probably by Vitalik) about timing issues in PoS.  
The pdf article has a discussion about whether block timing should be computed block by block (like adding 12 secs every block) or from genesis (block number multiply 12 secs)

If anyone also read this, could you share a link please 🙏🏼

**Deleted User** 14:49
I mean most users as in the biggest portion of active addresses probably dont have over 16 ETH in their address right, by a large margin?

**timbeiko** 15:31
Right, but you are linking users and stakers here

**timbeiko** 15:31
"most users" don't mine today


### 2022-06-08

**Deleted User** 06:09
True, but mining requires hardware, joining a staking pool does not. Compared to other coins; ADA 72% staked, SOL 74% staked.

**sky.cactus** 08:09
It is unlikely that we'll see that much ETH staked, as staking is a risky endeavor that requires locking your funds for an extended period of time and operating/maintaining validating clients.  For many people, this isn't worth the ~5% annual returns you would get (assuming you do your job perfectly and don't get penalized in any way).


### 2022-06-10

**sky.cactus** 12:57
This server isn't the right place to promote your tweets.


### 2022-06-11

**0xsadcat** 13:13
I think he's right, just it's going to take years. Staked eth token fundamentally superior.
Hopefully there's a rocketpool-tier solution that doesn't require massive token lockups (rpl)


### 2022-06-12

**killari.** 08:51
Staked eth token is not fundamentally superior as it poses more risk

**killari.** 08:51
it doesn't have the same risk profile

**sky.cactus** 12:10
The network will stop finalizing a while.  Eventually that 40% will leak out and the network will automatically start finalizing again.  It can take up to ~3 weeks though, so there will be a period of degraded service while the system recovers on its own.

**sky.cactus** 12:50
I don't know the specifics, but I believe that would slow down the rate of leaking, but the attacker would still lose money and eventually run out.

**sky.cactus** 12:51
But the chain would be finalizing intermittently during that time.

**sky.cactus** 13:16
Lets move this conversation to the #Deep Reorgs thread.


### 2022-06-13

**nevermore_evermore** 03:28
Hi, can anyone explain the difference between Eth planned-PoS and Cardano's Ouroboros protocol?

**nevermore_evermore** 03:29
Ignoring some of the nitty details on slashing conditions, I don't see how they are fundamentally different

**sky.cactus** 06:05
You leak a *tiny* bit every missed slots.  The more often you miss, the more you leak with each miss.  I don't know the formal so I don't know how on/off would affect the leak rate compared to consistently off.  I *suspect* it is more acceptable to flicker on/off because at even in the worst case, at least the chain is likely still finalizing (just less regularly).

**killari.** 07:40
do you have data on which is more decentralized? I think that sounds like speculation?

**killari.** 07:41
and how do you define decentralization?

**killari.** 07:42
are there? do you have data on this?

**daniellehrner** 07:42
In PoW hobbyists need to join mining pools, in PoS they need to join staking pools. Where do you see the difference?

**killari.** 07:43
"ETH is mineable with gpus still so there are a lot more hobbyists miners than there will be hobbyist validators. Especially in poorer countries "

**killari.** 07:45
I don't have contacts to ask from pools admins, do you? :P

**killari.** 07:45
and where to get the same data for eth pos?

**killari.** 07:47
mining requires gpu ownership

**killari.** 07:47
and if you mine with your gaming pc, your contribution to the security is next to 0

**killari.** 07:49
yeah, and you pay more for electricity for that. So you really shouldn't be doing it

**jgm** 07:50
Folks, this discord is for *research & development*, please can such discussions be taken elsewhere so as not to reduce the signal-to-noise ratio here?

**killari.** 07:50
this was in a thread but then <@456226577798135808> moved it back :)

**killari.** 07:51
cryptodevs discord is probably better venue for the discussion

**jgm** 07:53
It isn't.  It is not related to Ethereum research and development.  This is not a general-purpose discord, there are plenty of those out there.

**pietjepuk** 08:10
Not really though. This stuff has been rehashed time and again (here and on the wider internet) and basically in the past as far as Ethereum is concerned. Feel free to discuss elsewhere though, just not in this highly focused Discord server.

**poojaranjan** 14:06
**TheMerge transition with Mikhail Kalinin** 
(Paris, Bellatrix & TTD explained) 
https://youtu.be/kTcJqThCdns


### 2022-06-17

**joshuaisbuilding** 13:29
Is anyone able to review an article on data availability before we put it live on ethereum.org 🙏❤️?

**joshuaisbuilding** 13:29
<https://github.com/ethereum/ethereum-org-website/pull/6621/files>

**joshuaisbuilding** 13:29
If it helps... there might be POAPs 🤐

**protolambda** 15:18
I can help review it


### 2022-06-18

**chris2_2_2** 23:51
When Ethereum was released with PoW I assume there was a program released with it for cpu mining, any idea what the name of it was?


### 2022-06-19

**potuz** 01:10
Probably geth with CPU mining

**chris2_2_2** 01:14
Ty


### 2022-07-15

**booklearner** 19:05
Anyone aware of a resource covering a sequence to follow when reading the specs (both execution and consensus)? I'm wanting to grok client implementation details but unsure where/how to start with the specs. Where do you start _before_ you start reading the changes proposed in the fork specifications?

If such a resource does not exist, any value in working on something along the lines of a "client implementers guide"?

**timbeiko** 19:38
<@973581740734050334> I'd recommend something like https://benjaminion.xyz/eth2-annotated-spec/#design-goals as an entry point for the consensus layer.

**timbeiko** 19:40
A lot of EL "intro" stuff is wildly out of date, but this might be a good entry point. I'd just caution against assuming things still work the exact same way, and you can likely assume that the older the doc you are looking at is, the less accurate any "future predictions" are 🙂 https://ethereum.org/en/whitepaper/

**booklearner** 19:42
Awesome, annotated spec looks great! Thanks for sharing the links 🙂

**timbeiko** 19:46
If you ever feel ambitious, a team is working on an EL spec but there is no annotated version: https://github.com/ethereum/execution-specs#consensus-specification-work-in-progress

Annotating that similarly to the CL annotated ones would be a great learning exercise that's super valuable to the community

**timbeiko** 19:48
Actually, it seems like the EL spec has a fair amount of context/notes, so probably submitting PRs to that to extend the annotations would be more valuable than starting one from scratch like on the CL side 🙂

**booklearner** 19:50
noted! thanks again

**booklearner** 20:01
alright so the annotated spec led me to this wonderful resource by Ben
https://eth2book.info/
> My old Phase 0 Annotated Spec remains available, but is superseded by this one.
Posting for posterity!


### 2022-07-16

**nimrodyo** 13:14
I've read somewhere that for The Merge to "go genesis" there's a certain amount of ETHs needs to be overall staked or a minimum number of validators... But I can't find it anymore 😦

**nimrodyo** 13:14
If someone knows what I'm talking about and can refer me to the relevant link I'll appreciate that.

**jgm** 15:03
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#genesis-settings the `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT` value.


### 2022-07-18

**djrtwo** 14:19
this was phase 0's genesis requirement. The *merge* does not have any requirement of eth staked to go through. but depending on timelines, it is unlikely it's even possible to get below that active validator count pre-merge

**sky.cactus** 14:22
If we hit mid September for The Merge, what is the *fewest* validators we could have (due to exit rate limits)?

**djrtwo** 14:35
This is the number of validators that can leave the exit queue per epoch -- https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#get_validator_churn_limit

The value is currently 6 at the active validator set and is a minimum of 4. Active validator set is about 409k. There are about About 225 epochs per day so about 16000 exits (assumed no activations) would happen in about 12 days at the 6 threshold. Then it would step down to the 5 per epoch threshold.

If we assume 60 days until merge, we get a 12 day window of 6 per epoch, then a 48 day window of 5 per epoch
* 409k - 6\*225\*12 = 393k
* 393k - 5\*225\*48 = 339k

so certainly more than 300k active validators at the merge. The above math assumes full exit queue and no new entrants

**sky.cactus** 14:37
So we are robustly safe at the moment, with the current very tentative (and wishy washy) schedule, even assuming the worst case scenario?

**sky.cactus** 14:39
Quick question on your math though (probably something silly), how is `409k - 622512 = 393k`?

**sky.cactus** 14:39
Wouldn't that be -213,512?

**arnetheduck** 15:09
assuming no mass slashing event 😉

**djrtwo** 15:38
wait, my asterisks for multiplicaiton got messed up

**djrtwo** 15:38
lol

**djrtwo** 15:38
it italicized the numbers

**djrtwo** 15:38
fixed!

**djrtwo** 15:39
slashed validators enter the exit queue

**arnetheduck** 19:25
afair, they don't count towards justification/finalization though, no?

**djrtwo** 22:09
not in the numerator


### 2022-07-28

**water_42** 18:55
Hi, sorry if this is not the right place to ask - is there any resource on the tech details of how Eth PoS works, other than reading the code? Thank you.

**sky.cactus** 19:02
https://github.com/ethereum/consensus-specs/

**sky.cactus** 19:03
Still *highly* technical, but has English language descriptions for stuff.

**water_42** 19:05
Thanks!

**timbeiko** 20:54
two more accesible ones: https://github.com/ethereum/annotated-spec

https://eth2book.info/altair/

**water_42** 21:46
Oh wow those seem very helpful. First time I've heard of them today. Thanks!


### 2022-07-29

**daniellehrner** 08:47
I started to read this one, I think it is quite accurate so far: https://eth2.incessant.ink/book/00__introduction/00__foreword.html


### 2022-08-11

**01ahmad** 16:53
hey all, thinking this might not be the right channel to ask this but does anyone have guidance on how to purchase DevCon 2022 tickets?


### 2022-08-18

**.mkrypto** 22:34
Can someone tell me what “PR” stands for - Tim used it on the ACD call today when discussing the merge. I just cannot recall and feel like a muppet asking. Thank you

**ajsutton** 22:57
Pull Request.

**ajsutton** 22:58
As in a proposed change to the contents of a repository (typically on GitHub)


### 2022-08-19

**.mkrypto** 01:45
Thank you - I had forgotten that.


### 2022-08-20

**yashkamalchaturvedi** 06:54
Here is my extensive research report on the evolution of the Ethereum testnets from genesis till **TheMerge** upgrade.

https://etherworld.co/2022/08/19/the-evolution-of-ethereum-testnet/

**potuz** 10:43
PoS does not stand for proof of State

**yashkamalchaturvedi** 10:44
Yes <@755590043632140352> sir we will edit that

**yashkamalchaturvedi** 11:01
It was a typo error.


### 2022-08-26

**trent_vanepps** 21:58
this is an excellent report, i've made sure to mention to Pooja as well!


### 2022-08-31

**0xmerp** 06:26
Is there any really barebones library that'll handle just the networking side of both the execution and consensus layers? 

Like, something that'll let me pass in a hex-encoded SSZ for CL or hex-encoded RLP for EL, and have it send onto the network for me and give me a true/false.

**0xmerp** 06:39
I couldnt tell if the whole p2p handshake setup was necessary if I just wanted to publish 1 message and disconnect?

**nishant0** 06:44
could you clarify your usecase ? Sending random messages to other peers doesn't work very well, and isn't the function of the p2p network

**0xmerp** 06:50
i have some scripts that generate raw transactions in RLP format and signedvalidatorexit messages in JSON or SSZ format, and i am curious if it is possible to publish these directly using the p2p port of a random public node. not sure yet if i'm actually going to use it, but it seems like it should be possible and then it's not reliant on infura or a local json-rpc node being online

**0xmerp** 07:09
also because i'd like to publish using Tor, but setting up a full node to connect via Tor probably will have issues syncing, so having such a light client would be useful for that

**nishant0** 07:12
You will need to perform a status handshake, along with the ability to discover these new nodes to broadcast all this data to. Even then, if you don't participate in gossip or respond to other p2p rpc req/resp methods other peers might just disconnect with you. Possibly you could modify a network crawler to do what you want, but there isn't a guarantee that peering will be stable enough that you could reliably carry this out

**0xmerp** 07:13
i don't have to *subscribe* to gossip to publish a gossip message, right?

**nishant0** 07:13
for the consensus layer, there is this one that you can modify:
https://github.com/migalabs/armiarma

**nishant0** 07:14
no, you don't. You just need to have peers which are subscribed to it

**0xmerp** 07:46
so the minimum it would have to do is the Libp2p noise handshake, a `/eth2/beacon_chain/req/status/1/` message encoded as SSZ then the gossipsub publish message encoded as protobuf,


### 2022-09-07

**sambacha** 14:53
Hello

**sambacha** 14:54
I have been working on a centralized RPC docsite

**sambacha** 14:54
https://eth2docs.vercel.app

**sambacha** 14:54
also in general docs site for clients


### 2022-09-10

**philcares** 20:32
where can I find current ideas/eips/information how withdrawals with shanghai will work?

**ralexstokes** 20:36
this is a good resource

**pietjepuk** 20:36
https://github.com/ethereum/consensus-specs/issues/2758, https://github.com/ethereum/consensus-specs/tree/dev/specs/capella, https://eips.ethereum.org/EIPS/eip-4895

**ralexstokes** 20:37
https://notes.ethereum.org/@ralexstokes/validator-withdrawals-meta-spec

**philcares** 20:37
Thank you!


### 2022-09-12

**chris2_2_2** 14:56
Is there anything that goes in depth into ethereums early history? Specifically I'm curious whether geth launched with olympic/frontier and was spun off later or if there existed a predecessor?

Lots of material on the common history but I can't find much on the technical history.

**wackerow** 16:49
Hey folks! With the merge approaching, I'm sure everyone is busy, but wanted to post a link to the PR and preview for the "post-merge" content updates we're bringing to ethereum.org. Any eyes on this would be appreciated.

There are a lot of changes, so if you only have time for laying eyes on a couple pages, the `/upgrades/merge` page specifically would probably be where I'd suggest (or also maybe the `/energy-consumption page`)

Preview: https://build-eae1f9b7-2544-4fb3-9d3f-abe2b5e5c4e7.gtsb.io/en/upgrades/merge
PR: https://github.com/ethereum/ethereum-org-website/pull/7190

Cheer and happy merge week!


### 2022-09-22

**philcares** 17:08
<@397389662085185547> or <@539495253418180618> What happens to the ether in the deposit contract after withdrawals are enabled? Is it like a burn address?

**ralexstokes** 17:18
the eth stays there

**ralexstokes** 17:18
eth in the deposit contract does not count towards the total supply


### 2022-09-23

**potuz** 00:06
For accounting purposes isn't it simpler to not count the ETH in the beaconchain?

**potuz** 00:07
So that the issuance that we've been giving since 2020 is not really counted until it's realized in the execution layer

**ralexstokes** 07:41
it’s certainly simpler but also inaccurate :p if say 25% of all eth is on the CL, i think it’s important to include

**jgm** 07:44
There was some discussion about zeroing out the Ether held in the deposit contract each block, is that no longer going to happen?

Alternatively, is there any plan to reduce the balance in the deposit contract with amounts withdrawn from the CL (up to the limit of the balance in the contract, of course)?

**ralexstokes** 07:58
i don’t see why we need to complicate the implementation, supply calcs can simply ignore eth in that one contract as a special case

**ralexstokes** 07:59
issuance on the beacon chain means eth in the deposit contract cannot be matched 1:1 with withdrawals

**jgm** 08:03
That's pushing the complication to all downstream systems rather than addressing it at the protocol.

**jgm** 08:05
Yes, hence "up to the limit of the balance in the contract of course".

Is zeroing the contract balance each block that difficult to do?  It seems that it would allow a simpler calculation of total supply being execution chain balance + consensus chain balance, and non-validating supply being execution chain balance.

**ralexstokes** 08:11
if we wanted to do that i’d just suggest a hard fork where that one contract has different semantics that all eth transfers are simply ignored, can clear the balance one-time at that fork

**ajsutton** 08:12
I’m not entirely sure that’s a reasonable definition even if the deposit contract was zeroed. You’d want to ignore the balance of the zero contract as well since that’s usually considered “burnt” but actually is just transferred to a place no one can control it anymore.

**jgm** 08:19
True, but the common request is to know "total supply" rather than "circulating supply".  At current it's reasonable to sum all balances on the execution chain, but if we end up double counting anything that's gone to the CL and come back it seems that the number will become increasing out of whack over time.

Sum of EL + CL balances with deposit contract balance reset to 0 each block seems reasonable*, sum of EL + CL balances where deposit contract balance is reduced with withdrawal amount seems reasonable, but having to explain to the world why you subtract a big chunk of Ether each time someone asks will no doubt become painful, and another stick with which to beat Ethereum with for those who take the simple sum.

*perhaps not until we have immediate deposits, though, as otherwise the combined balance will yo-yo with each new validator.

**sky.cactus** 10:26
I would be surprised if people want "total supply" to mean "including coins that can never move" like those sent to 0 address or deposit contract.

**sky.cactus** 10:26
I can't think of any legitimate reason for wanting that particular number.


### 2022-09-24

**behkod** 13:07
But we're already counting some coins that can never move, like the ones w/ lost keys (that we consider those as being HODL)

**sky.cactus** 13:07
Why would you do that?

**behkod** 13:09
I don't intentionally do that. I mean this is a mistake that's already being made by chart/report providers. We're already counting "coins that never move"

**behkod** 13:10
Does anyone know a more complete (or updated) version of "Ethereum EVM illustrated" by "Takenobu T."?

**randomishwalk** 16:15
Hi all - I'm helping dartmouth blockchain (a very student-run club and effort) find interesting/high-impact open source projects to start contributing to. Any ideas? Would be awesome if you can respond in the thread given I'm hoping this can all be somewhat consolidated in one place for the students. Thank you guys 🙏 

https://twitter.com/randomishwalk/status/1573701918031073280?s=20&t=Ad3r1caobGyDcQjnVjjzyQ

**potuz** 21:56
What I mean is consider whatever is in the deposit contract and not consider the beacon chain. Whenever a full withdrawal is made, subtract 32ETH from the contract. This does not have the problem of having to check a bound as in <@144468805697929216> comment's, but there's the issue of distinguising full withdrawals from partial ones. If we didn't have BLS accounts it would be easy to just consider full anything that has above ejection balance.


### 2022-09-25

**ralexstokes** 08:42
but full withdrawals can be anything over 16eth

**ralexstokes** 08:42
so you would need to try to match eth coming in to coming going out and it just sounds like a lot of work for not much gain — not accounting for the issuance on the beacon chain

**potuz** 10:50
that's why I mean if we didn't have BLS accounts: there are no ETH1 prefix accounts with more than 48ETH currently.

**potuz** 10:51
The edge cases are mass slashings were validators make full withdrawals with less than the ejection balance


### 2022-09-26

**sky.cactus** 01:45
Please don't just still your Twitter account in here.  Lots of people here write Twitter threads about things, but there is no need to link to them in this server.  If you want to discuss a topic you can start a conversation in here, but linking out to Twitter should only happen if it is relevant to a discussion that is going on.


### 2022-09-30

**.faiqkhan** 19:45
Hi, can some one share some resource on where to read about 1/64 rule


### 2022-10-04

**ctrl_alt_lulz** 14:34
Would anyone here know of any good 1-page style summaries of run/space time complexity for math functions? 

Ideally it would function like a sparknotes for these sorts of books: Modern Computer Arithmetic - Richard P. Brent and Paul Zimmermann

Eg. Something along this crude csv style example in attachment would help me make rough back of the envelope approximations for system design planning a bit easier. It'd also make it easier to see the relationships between runtimes to the math functions, and make optimizations easier to spot (eg if transforming some trig func to an equivalent form could be more efficient over xyz cases)

update: found this wikipage which covers lots of basics, would be great to find a more comprehensive one though: https://en.wikipedia.org/wiki/Computational_complexity_of_mathematical_operations

a +1000 version though would let you write symbolic math -> generate a table of what math funcs get called to solve the equation (or at least a guess, or different iterative paths) to find the shortest cost path (using param boxing). i doubt something like this exists though that is free? been awhile since ive used matlab that sort of software before, wonder if anyone has an practical experience using symbolic math toolkits and how well they perform?

update1: found this cool article on symbolic math solving, unfortunately doesn't look like the code is public or that it's production ready: 

article: https://www.quantamagazine.org/symbolic-mathematics-finally-yields-to-neural-networks-20200520/
paper: https://openreview.net/forum?id=S1eZYeHFDS

update2: this wikipage is promising https://en.wikipedia.org/wiki/List_of_computer_algebra_systems

symPy looks decently easy to use, I'll play around with that to start with: 
symPyTutorial: https://scipy-lectures.org/packages/sympy.html

mathematica looks like the most mature symbolic solver (but closed source): https://reference.wolfram.com/language/tutorial/AlgebraicManipulation.html#13694
[attachment: Screen_Shot_2022-10-04_at_7.34.17_AM.png]

**potuz** 15:47
I'm not really sure what you're looking for, one of the links that got you excited above is a list of CAS, in that case, if you're looking for open source I'd concentrate on Sage and its dependencies. Sage itself is incredibly slow based on Python, it's strength is in its categorical approach in that you can implement some algebraic structure and essentially get for free the graded/super/finite dimensional,... versions.  However the libraries it's built on top are top notch, Singular for polynomial and commutative ring computations (think Gröbner bases), GAP for groups,  Maxima, etc...
If you're looking for closed source but serious mathematical software you may also look into Magma.

**hurricane_mitch99** 15:58
hello. I'm heading for Devcon, and I wanted to ask - - are there any tutorials or resources for Core ETH Development? cant find many

**ctrl_alt_lulz** 15:59
use cases for me (short term, long term potentially)

1. high quality playground tools and reference pages with breadth to refresh on math related to sharding, and crypto funcs, and how math translates into efficient hardware solutions. not too focused on the libraries being super fast, would only be toy problems here

2. much later on, exploring techniques on iterating computer symbolic math to solve paths over different hardware + algorithm combos. to help answer questions like can this run on consumer hardware reliably, meet etc timing requirements, use GPUs or an alternative, etc

eg this is made up right now, but something like this fnEquationSolver(symbolic equation, accuracy level needed, confidence level on accuracy) 
-> taylor series solution 1
-> other solution type 2
-> N

then using that to automate testing -> pipeline(run taylor series, hardware params) -> report statistics

-- <@755590043632140352> thanks for those tips! hmm I'll have to take a look at magma. using something closed source would be fine for my use case 1, esp if it's more user friendly/easier to conceptualize in eg. if it has great graphics and detailed solution solving to walk you through vs getting stuck in the weeds on something unimportant

**rodrigoh0623** 18:38
Check EIP 150


### 2022-10-07

**yashkamalchaturvedi** 15:24
https://twitter.com/ether_world/status/1578390667406979073

**yashkamalchaturvedi** 17:14
https://etherworld.co/2022/10/07/ethereum-post-merge-hardfork-for-execution-layer/


### 2022-10-09

**potuz** 18:09
<@&595685821026271242>


### 2022-10-10

**80raghavendra** 12:51
I was reading about the committee sizes. The blogs I read say the committee size is at least 128. I previously thought it is exactly 128. Can someone confirm if it is =128 or >= 128? And I believe the required number of attestations for a block is >= 85. Correct?

**ralexstokes** 14:35
the protocol targets a committee size of 128 but they grow in size so that every validator is in exactly one committee each epoch, eg on mainnet committees are already larger than 128

**ralexstokes** 14:36
blocks don’t require a certain number of attestations, but the more that attest to a block, the more weight that block has in the fork choice

**80raghavendra** 20:49
Thanks. 1. Where can I get to know the exact sizes of the committee and the public keys of the committee nodes?
2. When are validators kicked out and new validators added?

**ralexstokes** 20:51
you can get committee assignments from the beacon apis

**ralexstokes** 20:51
validators are shuffled into new committees each epoch

**80raghavendra** 21:29
Yes I understand that they are shuffled each epoch. But for the whole set of validators, how does a new validators make entry?


### 2022-10-11

**80raghavendra** 07:00
How many committees are assigned to each slot?


### 2022-10-14

**jsign** 21:46
AFAIK, at the start of every epoch there's a random sortition to generate the committees for each slot of the epoch. Each slot only has one committee.


### 2022-10-16

**ralexstokes** 17:06
there is a deposit process where anyone can submit the required stake to a smart contract on the EL, which then eventually turns into an active validator

**ralexstokes** 17:08
each slot can have multiple committees per slot

if we tried to fit all validators into SLOTS_PER_EPOCH committees the aggregation overhead for attestations would start to become an issue


### 2022-10-19

**djdabs_** 16:11
preaching some Azuki praise.. these guys have been building all year long improving the space. Pretty cool to see https://twitter.com/djdabs_/status/1582761848520048640


### 2022-10-20

**80raghavendra** 03:46
Regarding finality. I read in many places that a block is probabilistically final inside an epoch. But after an epoch is final then it is cryptoeconomically final. I intuitively understand cryptoeconomic finality, but I don't understand the probabilistic finality inside an unfinalized epoch. Please throw some light on this


### 2022-10-23

**frozenfire.eth** 18:19
I'm writing a semi-technical article on how ENS gateways should work, and part of the explanation needs to be rooted in how Ethereum's state tree works.

I'm avoiding devolving into a hamfisted explanation of merkle trees in the article. Does anyone have a good existing explainer for how Ethereum's state tree works, which a relatively non-technical audience could understand?

**frozenfire.eth** 18:20
Someone suggested https://ethereum.stackexchange.com/questions/6415/eli5-how-does-a-merkle-patricia-trie-tree-work, but that seems about 20% too technical for the average crypto user.


### 2022-10-24

**sky.cactus** 10:19
I think if you want to go less than that you'll need to just say "given a single 256-bit value, the magic cryptography allows us to create a proof that any specific piece of data exists in a set of data without needing to provide the entire set of data."

**sky.cactus** 10:19
Even that uses terminology like "set" that may be daunting depending on the audience.


### 2022-10-26

**nevermore_evermore** 14:27
Hi, just for educational purpose: I am just wondering the original PoW Ethereum, does valid transactions from ommer blocks are also included, or are we just using its hashes?

**ralexstokes** 16:40
you can get rewarded for including valid ommer headers, but the bodies are not executed in any fashion

**ralexstokes** 16:41
if you came across ommers and they had transactions new to you and not yet included on chain they could go into future blocks


### 2022-10-27

**nevermore_evermore** 01:29
Why don't miners run the hashimoto_light function of ethash instead of hashimoto_full? Why would it not be the same for them since they are have to test out nonces anyway? What is the benefit of storing and mining on the full dataset, instead of just storing the cache and mine by calculating slice of the dataset on the fly?


### 2022-11-04

**jakrypto.** 17:34
Hi I want to deploy a local devnet ideally with https://github.com/ethereum/consensus-deployment-ansible. But I get several errors via this repo it starts with version errors in requirements.yml (robertdebock.bootstrap) and ends with missing .yml's if try to playbook "deploy_devnet_from_scratch.yml"

What are the steps to make this happen, help appreciated

**jakrypto.** 17:35
<@199561711278227457>

**parithosh** 18:33
Hey! I'm working on an updated guide for using the repo, I think we fixed the `robertdebock.bootstrap` version error (i hope i remembered to push it). I'll DM you the half completed docs in the meantime 😄


### 2022-11-18

**ziad_ghali** 18:55
While my journey to understand Go-Ethereum Project, I already read its documentation and already install the Project and try to call some commands for it but I found the project is really BIG, and by chance found this Repo with PDF material explaining the geth project structure with some code exploring, I recommend it and I am open for any discussion about it 
https://github.com/miguelmota/ethereum-development-with-go-book


### 2022-11-19

**nevermore_evermore** 01:44
Hi, does anyone have a comprehensive list of committees in Eth 2.0, how they are selected, how many of them are, what their jobs are, and how they can achieve it?


### 2022-11-20

**joeysantoro** 03:12
https://ethereum.org/en/developers/docs/


### 2022-12-06

**wslyvh** 23:02
I'd also check out the Protocol fellowship repo. Lots of resources, ideas, etc. Cohort 3 is currently running, so the program guide, suggested reading, but also all the updates from individual projects are a great source of information as you can see how others are approaching it https://github.com/eth-protocol-fellows/


### 2022-12-09

**zainab6779** 07:43
Since ethereum shifted to PoS, does that mean it is absolute finality now?

**opmichael_eth** 22:32
Hey all, I made a slightly-less-technical and shorter overview of EIP-4844. I would love feedback and if the details are correct, it might be good to add as a quicker overview on EIP4844.com
Here it is: https://youtu.be/Hl7ANnenRUQ


### 2022-12-12

**.iriez** 01:58
Hey guys I saw this thread on /r/ethdev with a comment that claimed that there is a Ethereum certified development cert And I was wondering if anyone could provide more information about this? Does this exist or is this just a bot or some chat GPt response?

https://www.reddit.com/r/ethdev/comments/zin04y/road_map_to_becomeing_an_ethereum_expert/izrsp0o?utm_medium=android_app&utm_source=share&context=3

**abcoathup** 05:02
I’ve never heard of it. Assume it is a bot response.


### 2022-12-13

**flyingninja.** 09:00
Help - I want to run a full node and a validator on the  Windows platform. Can anyone point me to an installation guide on the software part e.g. (Windows setup, security, account, VPN) I can only find it on Linux  😟   Hope someone can help, thanks 🙏


### 2022-12-17

**pandapip1** 18:46
I would highly recommend using WSL (Windows Subsystem for Linux)

**pandapip1** 18:47
Basically lets you run Windows and Linux at the same time


### 2022-12-18

**sky.cactus** 02:19
I think that is akin to telling someone "just learn/use a different OS" with the caveat that it doesn't require uninstalling current OS. Most users who choose Windows will have a very hard time using WSL I suspect.

**sky.cactus** 02:19
I recommend asking in https://discord.gg/zjfUVZ9Z


### 2022-12-19

**codexpert.007** 13:18
Hi, I am a software developer but new to Ethereum development. Although I have theoretical understanding for Ethereum architecture, I have never coded anything here. I would like to contribute to Ethereum ecosystem. Can anyone please guide me? Thanks! 🙂

**codexpert.007** 13:21
Also, is there a way I can get code structure of a GitHub repo and understand it properly ?


### 2022-12-20

**sky.cactus** 04:54
There are clients written in a variety of languages.  One option would be to pick a language you are most familiar with and start with a client written in that.  Also, the space of "Ethereum development" is quite large, so I recommend picking a small sliver to start with and focus on that.

**codexpert.007** 13:47
<@301186049323958275> Thanks for your kind reply. I am comfortable with Go as well as Rust. Can you please give me some idea on sub-topic I should focus on? Thanks a lot! 🙂

**sky.cactus** 13:57
Look into geth (go-ethereum) and Erigon if you want to do client dev.  I think one of the consensus layer clients may also be in rust or go (not sure what language they are all written in).

**pietjepuk** 14:11
Lighthouse is Rust, Prysm is Go

**leruaa** 21:00
Hello, where can I find some documentation on how CL and EL interacts, and what exactly the purpose of the Engine API is? I've read the Engine API specs, but I fail to understand the workflow


### 2022-12-21

**ralexstokes** 01:49
https://notes.ethereum.org/@ralexstokes/HypWUVCF9

**donschoe** 12:10
https://dev.to/q9/how-to-merge-an-ethereum-network-right-from-the-genesis-block-3454

**parithosh** 12:16
That's an awesome explainer! 😄
We also wrapped most of those commands into this easy to configure docker image 😉

https://github.com/ethpandaops/ethereum-genesis-generator/

- Configure values in `config-example/values.env `
- Run docker container
- Take config files and profit 😄


### 2022-12-23

**adammbq** 01:58
hi guys, I'm doing sharding (EIP 4844) research atm at university. Just wondering if the hardware requirement of doing local development and testing of ethereum is the same as running a full node?

**sky.cactus** 05:36
No, not even close.

**sky.cactus** 05:37
A private dev/test network has quite low operating requirements.

**sky.cactus** 05:37
Any computer/mobile device will probably be sufficient for a private dev/test network.

**sky.cactus** 05:38
Unless your plan is to do load/stress testing.

**adammbq** 05:56
Thanks

**abcoathup** 09:52
In case you haven't seen these:
notes on setting up a local EIP4844 devnet: https://hackmd.io/q1SLCaubTIWw_1zsEjW_Vg?view
Devnet3 user guide: https://hackmd.io/@inphi/Hk_cLBJFo


### 2022-12-27

**adammbq** 05:39
thanks


### 2023-01-03

**yukiooooox** 13:49
Current Ethereum!
Based on ACD#151
https://twitter.com/LuozhuZhang/status/1609305890011897857?s=20&t=CIJ2L55W_e0_JUweFI_Xsw


### 2023-01-07

**logarithmicrex** 00:38
Does anyone have any good sources on Verifiable Delay Functions (VDFs) and their application to Ethereum? Thanks!!

**jgm** 08:04
There is https://vdfresearch.org/

**logarithmicrex** 14:42
Ya thanks! I found that yesterday is very very useful!!


### 2023-01-16

**blueavm.eth** 10:12
https://ethereumstudymaster.com/ --> is this down ? any alternatives ?


### 2023-01-29

**armagan.gnosis** 14:05
hey everyone! i compiled this list of resources that i find the most helpful to learn how to really master the Ethereum staking. check it out 

https://hackmd.io/@jyeAs_6oRjeDk2Mx5CZyBw/awesome-ethereum-staking


### 2023-02-01

**fundedcrypto** 00:02
Someone should do a ELI5 or TLDR of this amazing chart work by <@456226577798135808>  https://twitter.com/jon_charb/status/1619705380875169794, I grasp 20% of it but want to  more

**Deleted User** 17:26
Can lmk if u have specific questions. I'm planning to write a long upcoming piece though on Ethereum economics and monetary policy/how I think they should evolve with rollups/re-staking/MEV burn etc.


### 2023-02-02

**chris2_2_2** 19:19
I replied to Tim's post on twitter about the best investment and mentioned childhood education. That actually brings up a topic I'm passionate about, testnets. I mean, kids could learn off of a L2 or ETHW but what would really be best is to have an ETH testnet that mirrors mainnet that allows people learning eth to interact with the network and test contracts. I think there would be a lot of value in encouraging dapps and others like uniswap, 1inch, etc. to maintaining a mirror/reflection on a testnet that new users to ETH could experiment with.

I don't know about others cities, but here childhood education in programming/mechanics is taking off and the next logical step is getting them into crypto. I think eth-focused education materials oriented towards beginners/children are lacking.


### 2023-02-03

**c.cordyceps** 05:50
Hello there, can someone lead me into the ethereum architecture or ethereum ecosystem roadmap resources? Looking at the map it becomes easier to know the learning curve starting from basic to complex.
Any architecture or ecosystem roadmap chart? [threads, notion, docs any resources could be helpful]
<@550420431744794624>

**carlbeek** 14:25
Without knowing a little more about what you'd like to know/dig into it's a little hard to know what you are after. Are you wanting to understand the protocol or do you want to understand more the the ecosystem that its built on top?

The Ethereum.org website has a surprising amount of info on many topics and is a good starting point for most people: https://ethereum.org/en/learn/


### 2023-02-06

**kinetickoala** 22:36
hello, can i use someones public key for encryption of data? so, for example, i get the pubkey of vitalik.eth then encrypt a file, send it to him and he can open it with his private key (to discover awesome cat pics 🙂 ). Or these keys sign only? If yes, are there any tools for this?


### 2023-02-07

**rohit.zoro** 06:47
Hey guys! I am working on zk bridging. Can you guys refer me to some resources present on zkSNARKS and how we can develop smart contracts and circuits for the same?

**fundedcrypto** 19:22
Replied to you on DM (friend inv sent), won't bother too much here, if I have anything in the mean time more important I will comment


### 2023-02-09

**seroze1** 04:21
does anyone have a good explainer about of uncle/ommer blocks. https://blog.ethereum.org/2014/07/11/toward-a-12-second-block-time is little bit hard to digest.


### 2023-02-23

**luozhu5633** 05:50
There have been some explanations on reddit/ethereum

**timbeiko** 18:51
this might be too general/short, but there's: https://ethereum.org/en/glossary/#ommer


### 2023-02-25

**synacktra** 04:19
How can I obtain the Merkle tree `tree.json` file for the beacon chain state?


### 2023-03-08

**fishy0** 20:30
How is a correct timestamp obtained in Ethereum? To my knowledge there is a hash created in a KZG ceremony called the RanDAO (responsible for generating randomness), which chooses the next validator (who has 12s to propose a block)


### 2023-03-11

**80raghavendra** 15:24
A question on Account Abstraction. Why should paymasters stake?

**80raghavendra** 15:40
In the EIP documentation, it is said:
> Paymasters need not stake if the UserOp uses only the sender's storage.
Suppose we have a sender A with a UserOp that calls B.foo(). Here the storage of B could be used. Say B is not the paymaster. Then is the paymaster required to stake?

**80raghavendra** 15:54
Another question. How to implement session keys using AA?


### 2023-03-17

**kassandra.eth** 02:48
hi, not sure where to post this (and I am new to the discord - apologies if it's bad form) but I've been motivated recently to get a basic understanding of kzg polynomial commitments. After digesting dankrad feist's `kate-polynomial-commitments` blog post, I attempted to test my understanding by implementing a "toy" version of kzg commitment generation, proof generation, and proof verification over bls12-381 ec pairing in python (see it here: https://github.com/kassandraoftroy/kzg-python-toy). And I think I've got it working now. While nowhere near the "real thing" a toy impl could be a useful reference for others like me, also trying to grasp the main constructions without all the extra requirements and optimizations that invariably come with a complete spec or client's implementation. Maybe it's useful to someone!

I definitely have some lingering questions about the official polynomial commitment spec (e.g. I'm not sure I understand what `KZG_LAGRANGE_SETUP` is from the trusted setup and why we use these and not `KZG_SETUP_G1` when doing G1 linear combination to get the commitment `C = P(s)*G1` ) but idk this may not be the venue for those types of questions. Any resources to dive even deeper into these cryptographic primitives and efficiently implementing them is def appreciated!

**timbeiko** 13:54
hi not sure where to post this and I am


### 2023-03-22

**jameshe5018** 13:45
opened this PR a while back to update some old information, not sure if this is the right place to mention https://github.com/ethereum/annotated-spec/pull/32


### 2023-03-24

**sambacha** 11:59
Hello, nix support for running Prysm and Geth is now stable : https://nix-community.github.io/ethereum.nix/


### 2023-03-30

**joyvoister** 06:31
wow, nice

**sambacha** 07:06
If you have any issues let me know we are sponsoring the development. 

inshallah all clients supported soon

**joyvoister** 07:18
inshallah i will try later


### 2023-04-04

**sonic.1337** 12:20
Hello, I'm in the process of building a website about execution layer client diversity. <https://execution-diversity.info/>
If there is any feedback/suggestions, it would be very welcome.

**cheeky_gorilla** 13:54
This is a great initiative <@648121539887366144> !

I have thoughts on this: "[if] I am already using a minority client" [..] "Your ETH is safe from possible supermajority bugs"

If a buggy client has > 2/3 of the staked supply, it would finalize its own chain, as you mentioned. If that happens, the options arent great;

"If the affected validators try to rejoin the correct chain after applying a fix they would be slashed with the maximum correlation penalty.

The only other option is for the remaining non-affected clients to accept the bug, join the new chain and agree that the bug becomes the expected behavior of Ethereum's consensus layer from then on. Those minority clients would then be subject to inactivity penalties on the new chain even though they acted properly. 

The former option is extremely expensive for the affected validators and logistically awkward to correct. The latter option would deeply undermine trust in Ethereum and cause us to accept a permanently tarnished chain."

Quoted text from here: https://mirror.xyz/jmcook.eth/S7ONEka_0RgtKTZ3-dakPmAHQNPvuj15nh0YGKPFriA

Given the above, I agree with your final paragraph ("It is in the best interest of all ETH holders and network users to get the network diversified"). But I wouldnt say that ETH is "safe" from supermajority bugs, as there's still a chance that the buggy chain becomes the canonical chain, purely due to the amount of staked ETH that supported it, which means the "correct validators" would still be penalized.

**sonic.1337** 13:57
Thanks, I get your point, and you are right, I will edit it. 🙏

**ajsutton** 21:00
The amount of staked ETH does not define the canonical chain.  You can easily have the majority of staked ETH using client A which has a bug but the majority of key users (and thus the majority of real "value" of the chain) uses client B (or multiple clients etc).


### 2023-04-05

**cheeky_gorilla** 06:34
Right, for example if USDC/Circle said they'd only support the "non-buggy" chain. Thanks for the clarification Adrian!

**ajsutton** 06:43
Yep. Or say if a major infrastructure provider like Infura used a minority client like say Teku a lot. 🙂 There’s a lot of factors involved and amount of eth staked is one of the least significant ones because stakers who followed an invalid chain didn’t do their job properly and really deserve to lose out - otherwise you get the nothing at stake problem.

**sky.cactus** 07:18
I have long lobbied that if a bug in a majority client resulted in a fork, regardless of the severity of the issue we (the community) should refuse to follow it.

**sky.cactus** 07:19
Anyone who runs a majority client should understand that they are just putting themselves at risk and they will be punished if those risks come to pass, they will not be bailed out.

**sky.cactus** 07:19
That being said, I believe client diversity has improved to the point where this isn't a huge risk anymore.

**sonic.1337** 07:31
> That being said, I believe client diversity has improved to the point where this isn't a huge risk anymore.
I strongly disagree. The data I have collected so far (by asking the services/pools), seems to result with Geth at around 80 - 90%.
As you likely already know, it's not possible to get a full dataset, but assuming the data is somewhat reliable, we are still way above 2/3 Geth usage.
The project is work in progress, so I don't want to make a final statement yet.

**sky.cactus** 07:32
If that is true then I will return to my original argument that there should be no bailout for a consensus bug in Geth.

**sky.cactus** 07:33
If there is a 2 week long fork of Geth behaving different from minority clients, then Geth will get patched and rolled back 2 weeks.

**sky.cactus** 07:33
IMO this point should be made *very* clearly to everyone, especially infrastructure providers and exchanges.  There is no excuse at this point for continuing to use a majority client.

**sonic.1337** 07:37
I agree 👍 

I would really like help to get the data from larger exchanges, it's often impossible for me to get the data which I would need to make my data set complete. The first level support often does not understand what I want.

**daniellehrner** 08:13
Maybe <@561275259454619659> could help with the numbers for Coinbase? It would really be important to get a good estimate about the situation. 

Have you tried to reach out on Twitter to people working for other exchanges? Like that you would not need to go through the support channels.

**cheeky_gorilla** 08:57
If you're not already aware, rated.network has compiled this data for consensus clients (not execution clients afaik), though I cant speak to the methodology or accuracy. 

https://www.rated.network/o/Coinbase?network=mainnet&timeWindow=1d (see "Client Distribution" towards the bottom)

**siladu** 09:00
Would be really handy if they put ELs on there too

**sonic.1337** 11:18
> Maybe <@561275259454619659> could help with the numbers for Coinbase? It would really be important to get a good estimate about the situation. 
> 
> Have you tried to reach out on Twitter to people working for other exchanges? Like that you would not need to go through the support channels.

<@905058765022310460>
Thanks for getting me in touch with the right person. Let's wait for a response.
I'm not on Twitter at the moment, but that sounds like a good idea. 👍

> If you're not already aware, rated.network has compiled this data for consensus clients (not execution clients afaik), though I cant speak to the methodology or accuracy.

<@561890759897382912>
I'm aware of the consensus layer data, thanks. My project is dedicated to the execution layer only on purpose. The consensus layer distribution is well know thanks to the `blockprint` project from Michael Sproul / Lighthouse (<https://github.com/sigp/blockprint>). While there's room for improvement in the consensus layer, my current focus is on the execution layer. I will add a section about the consensus layer to the FAQ.

> Would be really handy if they put ELs on there too

<@341574016160497665>
The data I'm gathering will be made available as an open-source JSON file, allowing anyone interested to easily access and utilize it. It's possible that I could collaborate with the team at rated.network as well.

> IMO this point should be made very clearly to everyone, especially infrastructure providers and exchanges.  There is no excuse at this point for continuing to use a majority client.

<@301186049323958275>
I'm helping a lot of people on the EthStaker Discord, and I run into folks who don't know anything about this risk all the time. I assume those using staking services or liquid staking coins know nothing about this risk mostly.
It is not in the interest of the services/exchanges to inform the user about the risk, except in the small prints of the ToS, of course.
To be honest, I think the services wouldn't take any responsibility if a supermajority consensus bug occurs.

The problem goes even deeper, even the `ethereum.org` webpage shows services with **100% Geth** as **"DIVERSE CLIENTS"** (<https://github.com/ethereum/ethereum-org-website/issues/9840>, comments highly welcome 😉)

The risk is not communicated good enough at many location, unfortunately. I'm trying to improve this, obviously.

Thank you all, that's more feedback than expected. 🙏

**jessepollak** 12:25
shoot me an email at jesse@base.org with the information you're looking for and I can try my best! thanks for doing this research 🙏🏼


### 2023-04-06

**Deleted User** 11:00
hello

**Deleted User** 11:00
I have a question please

**Deleted User** 11:01
How do I choose the order of the solidity files that are deployed please? I would like my solidity custom file to be deployed before the dependencies. By default, my custom file is the last one that gets deployed.

**Deleted User** 11:02
Thanks


### 2023-04-07

**abcoathup** 01:01
For Solidity education / feedback please check out the CryptoDevs discord: https://discord.gg/5W5tVb3

**armagan.gnosis** 10:52
Hey everyone Rhino Review - Ethereum Staking Journal #4 is out! https://rhinoreview.substack.com/p/rhino-review-ethereum-staking-journal-c8c

**abcoathup** 21:50
Best to avoid anything that looks like self promotion as it is against the rules in <#745072678079168654> "Promoting one's business, proprietary solution, or token: we have a zero tolerance policy on this."


### 2023-05-05

**kassandra.eth** 23:03
Hi there, excuse the long post. 

I'm helping to organize a reading/study group with a bunch of cryptography PhDs (and some cryptography students) who are basically super well versed in all the technical topics (particularly MPC and ZKP) but know almost nothing about "cryptocurrency." Pretty low key thing (one meeting every week or two weeks throughout summer and fall)

So far I've been the "resident cryptocurrency one" who can help give some intuition for what's at stake, and the interesting crypto problems that need to be solved etc. except the problem is I am NOT a PhD nor a true "expert" in all the ways the math is being plugged into the base layer (i'm more of an application layer / defi dev in reality)

So two questions:

1. **Are there resources that are good for this kind of audience?** It's sort of the REVERSE of typical resources/audience (where the math is what's expected to be opaque to them, but a lot of knowledge of the "cryptocurrrency space" is assumed). I'm sure that an expert in cryptography + cryptocurrency could get them on the right path quickly, they just need to understand the "why" of the particular blockchain settings and the important trade-offs

2. Does someone who thinks they could be that kind of role interested in attending (one or more sessions)? Can give more details if it sounds interesting/approriate for you. Feel free to dm me. In general those reading this who might be interested in such a reading group feel free to dm.

Thanks!


### 2023-05-06

**kassandra.eth** 01:04
Just as an example https://hackmd.io/@vbuterin/das?utm_source=preview-mode&utm_medium=rec seems very much in the rdirection of what I'm looking for resource-wise (if the topic was specifcally DAS on ethereum) but it's maybe a little too focused on details of the actual implementation and also doesn't provide any context for the rollup centric roadmap and why all of this is being done in the first place or why the particular cryptographic tools that were chosen are considered best for what's trying to be achieved. However the full mathematical clarity of the spec is super helpful here and hard to find elsewhere. So my conundrum is intro resources to this stuff either have the math and assumes you know the basic cryptocurrency prerequisites, or they give more intro to the cryptocurrency prerequisites but don't have enough of the "real" math/constructions. It's been hard to "put it all together" and I'm too noob to fill in the gaps of the different resources for this level of audience without saying some things that are probably way off-base/wrong.

**kassandra.eth** 01:16
TLDR: I am looking for "Intro to cryptocurrency _for cryptographers_" covering hopefully any or all of {economic security, scaling, rollups, privacy} etc


### 2023-05-21

**adammbq** 16:42
https://books.google.com.au/books/about/Proof_of_Stake.html?id=IiVdEAAAQBAJ&source=kp_book_description&redir_esc=y

**adammbq** 16:43
This book is a collection of Vitalik’s blog posts it kinda contains economic security, scaling, roll ups, privacy

**adammbq** 16:44
This is also a good introductory course on blockchain 
https://ocw.mit.edu/courses/15-s12-blockchain-and-money-fall-2018/resources/session-1-introduction/


### 2023-05-22

**kassandra.eth** 13:14
random but here's an amazing class/lecture (for Spanish Speakers) describing PLONK in depth https://www.youtube.com/watch?v=nN6kKyFhwjE&list=PLeld-Hlf3EnrwZnvOT4IH5-2a-6HRaTG0&index=17


### 2023-05-29

**erayack** 01:35
PLONK, Noir and Aztec https://hackmd.io/XZX9_pZ8Q1aa_ySDPeQopg


### 2023-06-01

**sergiomazariego** 02:09
https://medium.com/@sergiomazariego/calculating-dates-and-times-on-the-blockchain-a-maia-dao-case-study-ca580233c3dc


### 2023-06-03

**mis4nthr0pic** 03:16
https://www.youtube.com/watch?v=BDtbTCuJoOM


### 2023-06-04

**ajsutton** 03:02
That’s correct. Validators do receive the unburnt portion of gas fees.

**chris2_2_2** 03:02
Ah are the priority fees part of gas? My mistake then. Will delete my message

Ty

**ajsutton** 03:11
Yes it’s priority fee per gas.


### 2023-06-12

**moizwwww** 21:06
Hello, I recently started looking into Eth core development after hearing about the fellowship program and I feel very overwhelmed after looking at all the projects and not understanding much. I know how blockchain works and have general understanding of Ethereum and how it operates but I find it difficult to understand that how should i start contributing , where to start and what to learn next for core development. I feel like I should start with playing around with Ethereum go client? I am not sure if anyone have any suggestions or resources please let me know!
Thanks


### 2023-06-13

**kolbyml** 05:53
Come to terms with not understanding much. "Eth core development" is a very wide ecosystem and you will probably always feel "wow this is a big place", but treat that as an opportunity to learn.

I would read the ethereum yellow paper once, then look through all of the projects there are. After that is done pick one which shares the same synergy as you and just start small, can be as simple as 1 line. Then slowly roll a snowball. I hope that helps.


### 2023-06-21

**sky.cactus** 21:57
<@&595685821026271242> self promotion


### 2023-06-29

**.mkrypto** 14:33
Hello I find this very helpful. I am an Ethereum institutional investor in ETH. Please can someone share the location where I find upcoming calls for any of the layers  inc community calls? I dont know. THanks sorry for being a nube on this

**pietjepuk** 19:58
https://github.com/ethereum/pm  -> https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t


### 2023-07-11

**80raghavendra** 14:03
Is there any dedicated channel for Account Abstraction?


### 2023-07-17

**cyberroninn** 16:17
It's in the graveyard <#700028534114222171>


### 2023-07-25

**leruaa** 11:23
Hello guys, what are the best books to learn Solidity ?

**eth0x1** 15:26
Please check this  https://cryptozombies.io/


### 2023-07-26

**abcoathup** 00:20
This Discord is for Ethereum R&D.  For Solidity education. check out the CryptoDevs discord: https://discord.gg/5W5tVb3 (from the <#745072678079168654> message).


### 2023-08-17

**safa0182** 22:12
good evening to all I have some questions about the installation and the infrastructure of noued is it possible to find someone who helps me


### 2023-08-20

**__naman_** 20:12
https://twitter.com/naman_1402/status/1693354959528698245


### 2023-08-21

**abcoathup** 02:22
This Discord is for Ethereum R&D.  For self promoting application layer education please try elsewhere.

**__naman_** 10:17
alright ser my bad !


### 2023-08-23

**.bfs** 15:34
https://blog.trailofbits.com/2023/08/23/the-engineers-guide-to-blockchain-finality/


### 2023-08-27

**richa311** 08:51
Hey can someone list out some of the projects or topics to start with for getting into ethereum research? Or any good resources to start with?Have been developing on ethereum for a while now,looking for some core projects to try out.

**potuz** 09:10
Read everything you can in <#843176491386667018>


### 2023-09-18

**joohhnnn8** 17:00
I hope this article about sequencer can help anyone who wants to understand how the l2 block is generated in sequencer mode. It will be updated continuously.  https://github.com/joohhnnn/Understanding-Optimism-Codebase/blob/main/sequencer/00-how-sequencer-generates-L2-blocks.md


### 2023-10-09

**joohhnnn8** 09:08
If you want to know how Optimism uses P2P networking (libp2p), this article might be able to help you. https://hackmd.io/@joohhnnn/libp2p-In-Optimsim


### 2023-10-12

**jstar.** 15:03
Hoping this 'one-pager' on StakeWise V3 proves fruitful: https://docsend.com/view/t97fhxsmdaxxpy9g

The StakeWise V3 upgrade is going live imminently and very relevant given the latest blog post by <@273808422753796097> on protocol/staking pool changes to improve decentralisation. Worth a read to quickly get up to speed on a new innovation coming to market in the delegated/liquid ETH staking space.


### 2023-10-14

**fakedev9999** 15:08
Hi guys I'm from Kroma, an Ethereum L2, and we are building an open source ZKP accelerating library called "Tachyon". We've published a medium article explaning what it is and why we need it. I would really appreciate having a look at our repo and a star please!
github: https://github.com/kroma-network/tachyon
medium: https://medium.com/kroma-network/why-tachyon-7f6201e9029b


### 2023-10-16

**matt.nelson** 16:24
Hey who is a good person to discuss dead links on the launchpad? Besu links have some old ones that 404


### 2023-10-17

**sky.cactus** 11:59
https://discord.gg/YPd4nYx2


### 2023-11-05

**potuz** 11:56
<@&595685821026271242>


### 2023-11-30

**iamchandan.eth** 17:03
https://mirror.xyz/iamchandan.eth/O6SZARHjV0zqcXbJhtdiRavFPbi4CLZAXD_QPq0oz2U


### 2023-12-01

**ang3lo8197** 10:06
can anyone recommend a book to understand core ethereum

**potuz** 12:03
https://eth2book.info/

**ang3lo8197** 12:10
This is precisely what I need, but it's still incomplete. Is there a comparable alternative available?

**potuz** 12:12
unaware of such. I'd try that and the yellow paper


### 2023-12-03

**dragonfly010309** 02:32
What about the Andreas Antonopoulos book on ETH?

**dragonfly010309** 02:33
https://amzn.to/3R6eNZx


### 2023-12-04

**frankwiz** 17:12
I'm looking for a old github deposited back in the merge time for education purposes 

Its called mainnet readiness checklist...  Is there somewhere I can find them again? Or does anyone sti have a copy of the merge  readiness checklist? 

https://github.com/ethereum/pm/blob/master/Merge/mainnet-readiness.md

**_shemnon** 22:08
This?  Looks like it was archived.  https://github.com/ethereum/pm/blob/master/Archive/Merge/mainnet-readiness.md


### 2023-12-07

**nc1234** 06:14
Just want to share a tiny side project I was working on (literally 20 minutes). I created a chatGPT trained on Ben's eth2book and see if it can serve as a general reference on the CL protocol, and it works quite well! See https://x.com/ensi321/status/1732639680758489128 . I think it has potential to become a one-stop shop for all protocol's related questions including latest protocol development, tooling, testing, ecosystem etc. Let me know what you think🙂

**m.kalinin** 08:49
Great idea! cc <@573787335796326400>


### 2023-12-09

**dragonfly010309** 20:20
I found these videos excellent also. https://youtube.com/playlist?list=PL6gx4Cwl9DGBrtymuJUiv9Lq5CAYpN8Gl&si=bcnIwLtuNmzxbNs2


### 2023-12-15

**eawosika** 22:02
Wrote a post on Verkle trees ahead of The Verge: https://ethereum2077.substack.com/p/verkle-trees-for-the-rest-of-us-part-1


### 2023-12-21

**ryanleeschneider** 17:46
Please re-read: https://discord.com/channels/595666850260713488/745072678079168654/745076277265825802

> Promoting one's business, proprietary solution, or token: we have a zero tolerance policy on this

Your previous message Inscription Spam was 50/50 content and content marketing, but this one seems 100% promotion so definitely crosses the line.  I'm not going to at-mod you but someone else might.

**sky.cactus** 21:01
I will though!  <@&595685821026271242>


### 2023-12-22

**kassandra.eth** 17:29
https://xn--2-umb.com/22/bls-signatures/#:~:text=Threshold%20signatures&text=Use%20a%20distributed%20key%20generation,xi%E2%8B%85G2 I thought this was a really nice BLS signatures intro/primer, really helped me to get up to speed again quickly


### 2023-12-23

**eawosika** 11:50
Hi everyone. I recently wrote a comprehensive overview of data availability policies in (Ethereum) rollups: https://ethereum2077.substack.com/p/data-availability-in-ethereum-rollups. 

With the ideas of "modular data availability" and "modular settlement layers" gaining more adoption, I believe it's important to re-iterate the core design principles underpinning Ethereum rollups (i.e., rollups entirely secured by L1). And it's even more important to clarify the implications of rollups using external data availability services (whilst settling on Ethereum)--especially for the benefit of users interacting with applications on said rollups.


### 2024-01-04

**billhwang** 21:58
Could account abstraction solve the issue of liquidity and bad UX design of having to use multiple rollups? Say, could you have a smart contract that automatically routes through different rollups?


### 2024-01-09

**eawosika** 21:44
That could help. Although, the smart contract will likely require integrating with some bridging/interoperability protocol that has enough liquidity to support cross-rollup movement. Omni (https://omni.network/) and Polymer (https://www.polymerlabs.org/) are two projects I know that are building the kind of interoperability infrastructure to reduce UX issues around fragmented liquidity in rollups. If two or more rollups integrate with the same liquidity layer, then a solution like the one you describe should work.

**eawosika** 21:49
EIP-7002 (https://eips.ethereum.org/EIPS/eip-7002) introduces a mechanism for stakers to exit validators from the Ethereum's Beacon Chain using a validator's withdrawal credentials instead of relying on a validator's signing key to trigger voluntary exits. This reduces the trust element required in delegated staking by allowing stakers to retain control over their funds (since signing keys will be controlled by the node operator, not the staker). *EIPs For Nerds #2: EIP-7002* (https://ethereum2077.substack.com/p/eip-7002-execution-layer-exits) provides a comprehensive overview of EIP-7002 and answers questions like:  

1. What is the current process for exiting a validator, and what problem does it introduce for delegated staking? 

2. How does EIP-7002 propose to address this by changing how validators can be exited?   

3. What other potential advantages does EIP-7002 have, especially for solo stakers and distributed validator technology (DVT) staking setups? 

4. What are some potential risks or drawbacks around implementing EIP-7002? 

Read the full article here: https://ethereum2077.substack.com/p/eip-7002-execution-layer-exits


### 2024-01-12

**eawosika** 21:51
Hi all. I Published an in-depth explainer on EIP-7251 for those interested in learning more about the proposal to increase `MAX_EFFECTIVE_BALANCE` from 32 ETH to 2048 ETH and implement in-protocol validator consolidation as a solution to the problem of contracting the Beacon Chain's validator set: https://ethereum2077.substack.com/p/eip-7251-increase-max-effective-balance. 

The article explains how EIP-7251 modifies aspects of the consensus protocol like validator activation, deposits, withdrawals, and slashing penalties to enable validator consolidation while preserving the Beacon Chain’s existing security properties. It also addresses issues regarding increased slashing risk for large validators and (potential) regulatory issues arising from implementing EIP-7251's auto-compounding rewards feature. 

All comments/feedback are welcome.


### 2024-01-14

**notthesearchengine** 15:28
hi folks, was trying to understand 4844 and kzg so I ported c-kzg-4844 to zig. Repo here if anyone is interested: https://github.com/bingcicle/kzigg This port isn't 100% faithful to the spec though, did just enough to understand the scheme. Also wrote a non-scientific, somewhat braindumpy article that I wrote mostly to explain concepts to myself: https://bingcicle.github.io/posts/grug-brained-guide-to-kzg-polynomial-commitments.html. Any feedback/comments appreciated!


### 2024-01-28

**sambacha** 20:08
https://github.com/sambacha/openevm

https://github.com/sambacha/eth_wiki/tree/master this is the old eth wiki

https://github.com/sambacha/evm-wiki

https://eth2docs.vercel.app

These are historical adhoc docs.
Really the yellow paper and reading the client documentation and code is the best way, tho the yellow paper needs updating i believe


### 2024-02-04

**sonic.1337** 10:22
Hello, I have updated my execution layer client distribution info page. <https://supermajority.info/>

1. There is still a lot of data missing. I have done my best, but some services are pretty resistant about revealing their client usage.
2. Every reported dataset includes a source link, so it can be verified. The data is always lagging behind a little bit, of course. (Lido didn't publish their Q4 data yet, for example.)
3. It's open source <https://github.com/one-three-three-seven/Supermajority>


### 2024-02-08

**tmiychao** 19:00
Core protocol study group launching soon, check out https://discord.com/channels/595666850260713488/843176491386667018/1205204063176630293


### 2024-02-28

**jfht** 00:31
not sure if this is the right place to ask this, but are there any references / implementations of EIP 712 in C++? (i do see several python and javascript ones)


### 2024-03-06

**yaxir137** 14:39
where can i find material on how to create bridges between two different EVM-based chains?


### 2024-03-13

**eawosika** 20:45
Hi Ethereum magicians, I recently published an in-depth explainer on EIP-7251 for those interested in learning more about EIP-6110’s proposal to introduce on-chain validator deposits and deprecate the Eth1-Eth2 bridge in favor of a simple, secure, and more efficient system for delivering deposits to the Beacon Chain: EIPs For Nerds #4: EIP-6110 (Supply Validator Deposits On-Chain): https://ethereum2077.substack.com/p/eip-6110-supply-validator-deposits-onchain 

The article provides historical context for the Eth1-Eth2 bridge and Eth1Data polling mechanism (which underpin the Beacon Chain’s existing deposit processing mechanism) and explores the impact of maintaining both components on node operator UX and the Beacon Chain’s economic security (among other things). It also explores EIP-6110’s approach to reforming the validator deposit process and analyzes the advantages and potential drawbacks of replacing the existing deposit processing workflow with an in-protocol deposit processing mechanism.

All comments/feedback are welcome.


### 2024-03-27

**eawosika** 15:25
**EIP-7503: Zero-Knowledge Wormholes** introduces a mechanism for privacy-preserving transfers based on zero-knowledge proofs and removes one of the biggest obstacles to Ethereum’s adoption (a lack of transaction privacy). Unlike opt-in privacy tools like Tornado Cash, EIP-7503 makes it possible to transact privately and natively on Ethereum and has the benefit of providing a larger anonymity set and stronger guarantees of plausible deniability for users conducting private transfers.

*EIPs For Nerds #5: EIP-7503 (Zero-Knowledge Wormholes)* provides a comprehensive overview of EIP-7503 and answers related to the proposal, such as:

1. What do ‘private transfers’ and ‘anonymous transactions’ mean? Aren’t blockchains like Ethereum supposed to be “anonymous and private” already?

2. Why is financial privacy important? Is privacy only for people with something to hide? Are there legitimate use-cases that require a feature for executing private transfers of funds on Ethereum?

3. How do existing privacy solutions like cryptocurrency mixers (Tornado Cash) and privacy blockchains based on ring signatures & ZK-SNARKs (Monero/Zcash) maintain privacy?

4. What issues do privacy applications like Tornado Cash face that make a protocol-level privacy solution desirable?

5. What are the considerations for a base-layer privacy solution?

Read the full article on the Ethereum 2077 blog: https://ethereum2077.substack.com/p/eip-7503-zero-knowledge-wormholes.


### 2024-03-30

**hercc02** 20:32
Hey folks 👋🏻👋🏻

I wrote a report covering the entire Ethereum roadmap!

https://herccc.substack.com/p/the-ethereum-roadmap

The merge, the surge, the scourge, the verge, the purge, and the splurge are all covered. It’s super long, and will take a while to read at once, so I would recommend reading it in parts and using the report as a reference point for whatever sections interest you. 

Thanks! Enjoy 🙂


### 2024-04-04

**jameshe5018** 21:18
EIPs For Nerds #4: EIP-6110 (Supply Vali...


### 2024-04-23

**marvin3888** 21:34
Hello ,
I am currently researching anomaly detection in validator behavior with the use of classification models, for my computer science bachelor's thesis. I am interested in understanding the lifecycle of validators, their decision-making motivations, issues related to censorship and areas where they can influence or gain advantages in the network. There are a lot of diagrams and overviews online, but it is hard to find detailed documentation on what validators attest. From my understanding of the yellow paper and the EIPs github, during the attestation phase the validators only look at block header reference and ordering of the blocks and not necessarily look into the transactions inside the block. For me this seems problematic, as block proposers now have a certain monopoly in their 12 second slot to put any transactions they want without external verification.  Another question I had was that the protocol ensures that only one validator is designated as the proposer for a particular slot, and therefore not allowing concurrency, how the network is able to scale with such a large network. Is this solved by sharding or is the concurrency at another level?
I am looking for the same kind of conceptual abstraction as in this book: 
https://eth2book.info/capella/part2/

As a student I am still learning about the protocol and I believe that these problems are already solved, but I would be very curious to know how.

Would anyone be interested in discussing these topics or providing further insights?  
I am particularly interested in gaining information from validators themselves to better understand their incentives and learn more about the general experiences. 
Thank you in advance (sorry for  the long message)


### 2024-05-03

**tmiychao** 12:13
The EPF.wiki is live! With the current version of the content, we consider the wiki ready for public. But it still needs a lot of work, contributors are very welcomed. It contains all materials from EPF Study Group and Protocol Wiki which documents all important parts of the protocol. 
https://epf.wiki


### 2024-05-07

**zorozor1** 03:29
Does anyone have any resources on the thought process behind the design of the Engine API?


### 2024-05-14

**ken_kaneki420** 07:32
https://hackmd.io/@n0ble/consensus_api_design_space#Engine-API-design-space maybe this is useful to you

**zorozor1** 08:26
thank u

**m.kalinin** 09:10
one caveat is that this doc is super old


### 2024-06-03

**joakimeq** 11:37
Any generic or crypto specific books folks here would recommend for people looking to understand the world of blockchains betteR?

**joakimeq** 11:37
I already have the dragon book + "serious cryptography"

**joakimeq** 11:37
short nonfition books also welcomed


### 2024-06-14

**gerceboss2109** 18:01
I am looking to research more about light client data fetching over p2p networks and DAS,PeerDAS recently

**gerceboss2109** 18:02
Can someone please provide me some materials to research and understand these topics in depth?

**adityagupta1010** 19:44
https://github.com/1010adigupta/ethereum-research-resources/blob/main/README.md
these articles will give all needed overview of current works, you can deep dive in into references of each article for further deeper info


### 2024-06-15

**kboom_ro** 09:22
The EPS week 6 research covered this
https://epf.wiki/#/eps/week6-research?id=study-group-week-6-sharding-and-das

**gerceboss2109** 09:34
Thanks <@421011679963381761> , I went through the video , going through the materials currently


### 2024-07-10

**loooooooooole** 08:42
are there some erc/eip that someone would like that eip or erc be implemented ? if so please contact me, i can work on it


### 2024-07-23

**hercc02** 02:25
ICYMI

**kboom_ro** 15:50
we didn't, at EPF study group 🫡 
https://epf.wiki//#/wiki/research/roadmap (WIP)


### 2024-07-30

**irina_everstake** 16:19
Hello everyone! 

As Ethereum celebrates 9 years since its genesis, I took a helicopter view of the events that made up Ethereum's history over the past nine years and what it may become tomorrow, as well as summarized the staking ecosystem as of mid-2024.

Happy to share with you my material on this: https://stake.is/ethereum-is-nine-d

If any question or something worth mentioning was missed, let me know 🙌


### 2024-08-06

**joohhnnn8** 15:39
https://github.com/joohhnnn/The-book-of-optimism-fault-proof Here are some resources about optmism-fault-proof, hope it could help if you are interested in fault proof


### 2024-08-15

**gerceboss2109** 09:18
What are some materials I need to read, for understanding research going on in SNARKifying EVM and verkle?


### 2024-09-16

**0xmolochh** 16:54
can anyone recommend a good resource about blockchain sec i wanna learn it after cybert security

**empir.ether** 17:40
What exactly you want to know about?


### 2024-09-23

**sonic.1337** 10:22
Hello everyone,

I recently checked how well IPv6 works in the **Consensus Layer** network and shared my results on <https://ipv6eth.info>.

**Summary**

1. Most clients can use both IPv4 and IPv6 at the same time. (With Prysm being the only exception.)
2. Even though IPv6 is supported, it’s not enabled by default because it hasn’t been tested enough.
3. It would be helpful to run more nodes in a dual-stack configuration. This will help collect more data, get feedback, and find any bugs.
4. The bootnodes should be ready to handle IPv6 traffic. Right now, only the Lighthouse provided bootnodes are IPv6-ready.

This might also be interesting for the EF DevOps. <@199561711278227457>

**parithosh** 10:24
Thanks for the writeup! 

<@412614104222531604> actually spent some cycles last quarter looking into this and ran into some blockers on our stack. But we did make some changes to help move ipv6 adoption further ahead. Huge fan of dual stack setups in general 😄

**barnabasbusa** 10:27
All of our devnets are now running on dual stack. Our bootnodes should also soon get dual stack, currently they are not running it due to lack of static ipv6 addresses in the cloud provider that we are using. The feature is coming soon, so hopefully we should be able to have dual stack on all of our bootnodes by EOY.


### 2024-11-11

**akachi0905** 20:37
Did you try chainlink ccip?


### 2024-11-22

**manunlp** 08:02
Little primer about peerDAS: https://peerdas.net


### 2024-11-23

**raxhvl** 09:35
> When EIP-4844 was proposed, Chuck Norris didn't just endorse it, he roundhouse-kicked consensus into existence. Now, every Ethereum node secretly bears a small engraving: "Approved by Chuck Norris."

Pure gold ✨️


### 2025-02-04

**jameshe5018** 20:06
has someone created guides for submitting execution requests post pectra?


### 2025-02-12

**ramshreyas.rao** 10:23
<@880152584730578944> and I have started a small newsletter where we explore possible futures of Ethereum based on the work people like all of you create. 

We're currently sending it directly to a list we maintain but thought it would be worth sharing here as well for feedback and comments - Here are our latest articles:

https://paragraph.xyz/@chaskin/why-is-everyone-in-ethereum-talking-about-tees
Why Is Everyone in Ethereum Talking About TEEs? (5 minute read)

TEEs are emerging as part of Ethereum’s infrastructure. This piece provides a high-level overview of what they are and how Flashbots, Scroll, and Taiko are using them to shift MEV dynamics, enable rollup innovation, and improve bridge security.

https://hackmd.io/@Ramshreyas/HJ_5E6fFkl
RISC-V Business part 2: The Road to Real-time Proving (11 minute read)

In Part 1 of this series, we explored at a high level how the adoption of RISC-V as an open standard is likely to be the foundation on which the programmable cryptography future of Ethereum will be built, using Glue and Coprocessor architectures. We then used Risc0's VM to 'host' a simple piece of external code, executed it, and then produced a proof that it was executed correctly, to get a concrete, albeit simple caricature of this paradigm.

In Part 2, we will dive deeper first with an overview of the recently launched ETHProofs.org, followed by an in depth examination of how we can achieve real-time proving in the execution layer by looking at the anatomy of an Ethereum State Transition, identifying which steps can be 'coprocessed', and finally addressing how the proving of the entire execution trace can itself be sped up.

Once we have the lay of the land, we can proceed to lay out the road to real time proving and discuss how RISC-V can help get us there.

**bkoshy** 12:20
hey y'all, curious, what kind of content would you like to read or learn about on rollups?

**lmbd** 15:19
I've found this to be quite good:
https://members.delphidigital.io/reports/the-complete-guide-to-rollups#introduction-337d

**manunlp** 20:40
The best videos so far I saw about explaining in simple words elliptic curves, trusted setups, KZK commitments, blobs...
https://www.youtube.com/@zkmarek


### 2025-02-13

**l_guy** 01:44
These are really good


### 2025-04-30

**ariiellus** 16:03
is there any site where I can see more info about future eth clients like ethrex or zeam?

**boma_naps** 20:05
Here: https://beamroadmap.org/

**lferrigno.** 20:50
If by rethrex you meant ethrex we have the public repo https://github.com/lambdaclass/ethrex and a tg channel @ethrex_client


### 2025-05-19

**notnotstorm** 00:31
some really nice points in <@122421399213047814>'s thread about how to improve ethereum's docs  https://x.com/Rjected/status/1924242369441906935


### 2025-05-25

**samyxandy** 07:18
we have a tg!
@zeamETH


### 2025-06-03

**brucexu** 11:11
Hey guys, not sure if it's appropriate to share this here — https://x.com/LXDAO_Official/status/1929276575570149491 — but I could really use your help.

We're trying to bring more attention to EIP-7702 and encourage people to build on it and experiment with its new features. After the event, the GitHub repo will serve as a valuable educational resource, with documentation, project ideas, examples, and demos all in one place.

If you have suggestions, want to contribute, or know someone who might be interested, please share this with them or help us spread the word. Thanks so much!


### 2025-06-27

**jveer634** 12:54
Hi

are there any video tutorials on explaining the CL specs and how to use them ?

**manunlp** 13:02
Not sure for videos, but this book is the best explainer on CL specs:
https://eth2book.info/

**kimmich03** 15:41
As Manu provided, eth2book is the best explainer for the CL specs, and apart from that
you can watch these 2 lectures from epf study group
https://epf.wiki/#/eps/week6-dev
https://epf.wiki/#/eps/day16

**jveer634** 17:25
Thanks <@324537016161271822> I can't understand docs or blogs before watching a video.. 😅


### 2025-07-08

**parithosh** 08:56
Please don't spam multiple channels with the same message.

**bitz0099** 08:58
Apologies for the that — I'm new to this channel and wasn't sure which one would get a response.


### 2025-07-30

**savevsgreg** 19:51
This may seem like a naive question, as it should, but where can I learn about all the advances in crypto over time? 

I'm new to the space because I had other less lucrative hobbies and I've recently taken the plunge. I've taken some courses and built simple chains but it feels like I've only learned about the past and not much about the future. Its like most of the learning material is stuck in 2018. There is alot of innovation going on and I have some ideas of my own too; I imagine some have been done already and others are not possible, but does anyone know of a good way to learn about the "big events" in the space? Ie. ETH Rolling out their PoS would definitely qualify as a major event imo. 
I just feel like I could spend a year working on something that other people have done already and not know it.


### 2025-08-01

**julio4** 03:18
Read the https://epf.wiki/

**savevsgreg** 23:26
Thanx Julio. I saw the link for that wiki but didn't realize that I might want to be part of a study group.


### 2025-08-02

**julio4** 04:35
It's all open you can go through the content without officially join the study group


### 2025-08-10

**jveer634** 17:52
Does anybody have guide on how the electra block building takes place?
I tried to go through the specs but could hardly understand the full process.


### 2025-10-08

**greystroke** 18:30
Christine Kim just released her new weekly podcast "Ready for Merge". It the spiritual successor to her excellent prior Ethereum Infinite Jungle podcast before she left Galaxy Digital. It will alternate weekly between biweekly core development reviews and biweekly core developer interviews.
https://www.youtube.com/watch?v=U8cZN0pqNAw


### 2025-10-16

**greystroke** 02:27
Worth a listen.  Discusses Fusaka changes from a staker's perspective. https://youtu.be/1iqWg4cAp7o?si=AkP16h7Pyema2vpr


### 2025-10-22

**greystroke** 17:46
https://youtu.be/HCIowMWyFmc?si=2OsTnsPH4JT41NOj


### 2025-11-10

**greystroke** 16:43
https://x.com/ready4merge/status/1987917965019250911?t=2jKMirbokA60iUifimkKIQ&s=19


### 2025-11-25

**greystroke** 17:42
https://native-rollups.l2beat.com/


### 2026-01-22

**greystroke** 02:12
Interesting interview about Commit-Boost 
https://blog.lambdaclass.com/commit-boost/


### 2026-02-02

**kapil_22410** 18:36
Hi Everyone,

I’m Kapil. I currently work on crypto forensics and blockchain analysis, including running and instrumenting full nodes and tracing execution-level data.
Through this work, I’ve developed a strong interest in Ethereum protocol development. 

My plan is to deepen my theoretical understanding (Eth2 book, epf.wiki, specs) while simultaneously working hands-on with the Geth execution client.

Since you people already worked extensively in this area, I’d really value your perspective, does this sound like the right direction to transition into a protocol engineering role, or is there something you’d suggest I prioritize differently to shorten the path?

Thanks for your time, I’d greatly appreciate any guidance.

Best regards,
Kapil

**wolovim** 19:11
epf


### 2026-02-03

**jannik031153** 11:22
We're hosting a Q&A and discussion session on EIP-8105 (encrypted mempools), today 9am EST / 3pm CET / 10 PM HKT, anyone feel free to join! https://calendar.google.com/calendar/event?&eid=NHU1ZTFwYW1ycDJ2MGJ0azdwcXJoM2FmZmcgY185ZTEzYWFmYjc4Mjk5Nzc4MDJmOWRhZGFhMzM0ZmY2NDhkN2FjOTZkNDRmYjQzZjJiZmM4NmIzOTdjMGRiZjVjQGc&tmsrc=c_9e13aafb7829977802f9dadaa334ff648d7ac96d44fb43f2bfc86b397c0dbf5c


### 2026-02-10

**greystroke** 19:56
https://christinedkim.substack.com/p/acdt-69


### 2026-02-19

**greystroke** 00:34
https://youtu.be/aYwUNklmhHg?si=AVKDx7_1Chd_BEpN


### 2026-03-05

**adam.smolarek** 14:55
blog post walking through how execution traces work in zk circuits with range check as the example, bit decomposition, and how execution trace is constructed. all code is rust and it is runnable in the browser. this is 3rd part, you can find links to previos two at the beginning

https://rustarians.com/execution-traces/


### 2026-03-11

**greystroke** 17:28
For anyone interested in the backstory behind Prysm developer Preston Van Loon, here's an interview Christine Kim did with him last fall on his journey as an Ethereum developer, founder, and businessman! https://www.youtube.com/watch?v=EUn2eFZL32o


### 2026-03-17

**charlesfreeborn** 17:49
Today, I published my first distributed system research article to explore how a 1978 distributed systems theory became the backbone of the Bitcoin Whitepaper.

What Lamport's 1978 paper tells us about why Nakamoto chose the longest chain rule.

1. https://x.com/charliecodes/status/2033893866152079682?s=20

2. Link to the article https://freeborncharles.com/posts/lamport-nakamoto/

Thanks


### 2026-03-19

**0xjuliaglxy** 09:32
hi guys, might be a noob question but can someone link me to the official full ETH2030 roadmap?


### 2026-03-20

**abcoathup** 00:58
https://strawmap.org/


### 2026-03-23

**obaone** 19:12
We love public goods

We love Ethereum 

So why not build a Public Goods Staking Protocol.
🌍⚙️✨
 
https://paragraph.com/@greenpilldevguild/the-public-goods-staking-protocol-v0

Powered by Lido, Dappnode, Obol & Octant 💪


### 2026-04-09

**obajunior1** 02:21
Please 🙏 
Does anyone know why Protocol Guild administrators don’t act to unpause their Deprecated Pilot Contract Pass-through wallet that held certain guild members assets since few years ago ? Now the contract has 0$ completion and inactivity but still Guild Administrators still not able to unpause their Deprecated Pilot pass-through wallet to keep Ethereum Transparency.


### 2026-04-19

**sahil.sojitra** 05:43
If anyone wants to deep dive into BAL (EIP-7928) and understand it properly from a theoretical + practical angle, I’ve written a blog on it based on my understanding. Tried to break it down step by step — how it works, why it’s needed, tradeoffs, edge cases, etc.

Feel free to read and drop feedback / corrections if something doesn’t match the actual spec - would really help improve it.

https://hackmd.io/@Sahil4555/r10wmtC3bx


### 2026-04-21

**ss18_** 01:50
anchorage digital


### 2026-06-03

**greystroke** 15:15
https://www.youtube.com/live/zVWbSEIgLVE?si=jyQkItrMVxBWLsne


### 2026-08-19

**certifiedcryp** 03:39
we aren't going to be eth native just eth functional; that said -- what is L2 ETH?  yes we really have been at it for over a year & yes it really is beyond true famlial legacy project at this point for us to optimize where btc eth & sol haven't ... 

it's L1 Ethereum, expressed in terms of supply & demand.  Or for those us who werent econ majors/minors - Supply & Demand are often expressed as terms Q (quantity) & D (demand) .... L1QD


## Thread: epf


### 2026-02-02

**wolovim** 19:11
EPF (ethereum protocol fellowship) could be a good fit/guide next steps. stay tuned for upcoming date announcements in <#843176491386667018>


### 2026-02-03

**kapil_22410** 04:27
Noted 
Thanks


### 2026-03-17

**gaurangbrdv1608** 10:38
hey, if you want to understand the internal workings, this repository can surly help you. basically i have written this articles for all learners from beginner to advance level. who wants to grasp actual knowledge with example on core concepts.

**gaurangbrdv1608** 10:39
i hope you will find it good. 
https://github.com/GHexxerBrdv/Core-Articles.git

