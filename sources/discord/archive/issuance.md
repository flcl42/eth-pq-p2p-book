# #issuance

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-08-05

**nixo.eth** 03:05
This channel is being opened as a discussion venue for an EIP being proposed for the Hegotá upgrade. Issuance curve changes are a heavily contentious topic - as a result, this channel will be more rigorously moderated than usual: please keep discussion civil, research-oriented, and on-topic. This server is strictly for R&D. Users engaging in anything remotely resembling personal attacks, overly aggressive messages, or brigading will be timed out.

**potuz** 09:51
Oh I feel this one will give headaches to moderators, hardly expect things to keep technical here  😅

**arxis75** 09:56
Hi. Could you provide us with a link to the EIP please?

**sky.cactus** 09:57
I'm curious why this EIP specifically is getting a discussion channel in here rather than the normal forums for EIP discussion (e.g., ethereum-magicians)?  Normally things don't escalate to discord until it is time for implementation, and I thought the EIP in question (which I also don't know the number of) was just something someone proposed, not something that had even made it through CFI process?

**nixo.eth** 10:37
EIP PR: <https://github.com/ethereum/EIPs/pull/12081>
Ethereum Magicians discussion link: <https://ethereum-magicians.org/t/eip-8363-tapered-issuance-burn/29263>

**barnabasbusa** 13:09
because by its nature its a very controversial EIP, and we wanna make sure that we have enough places to have a proper discussion around it.

**barnabasbusa** 13:10
and discord by design is a lot better for quick back and forth vs something like eth mag forum

**sky.cactus** 13:17
Is this a change in prior policy?  <#745072678079168654> has the "no governance discussion", which has been pretty strongly enforced in the past, and the discussion around this is almost certainly going to be governance ("should we") rather than technical ("how do we").
> ❌  Governance discussions. While the line can get blurry, try to err on the side of technical debate.

**barnabasbusa** 13:18
I think we can aim to keep it technical

**sky.cactus** 13:19
Isn't the technical on this one pretty trivial?  And doesn't that usually come *after* the "should we" question?

**nixo.eth** 14:27
yes, this channel is for R&D on issuance, in line with this server. governance discussions can go to the ethmag thread. if it becomes overly problematic and people can't stay on topic, we'll lock the channel

**jeromedetychey** 19:03
👋


### 2026-08-06

**schone_wizard** 15:25
Why are burning mechanisms spending not prioritized? Burning of MEV. Auctioning slots in return for a burn. Etc.

As opposed to the issuance reaction EIP

**schone_wizard** 15:30
To say this EIP is unpopular is an understatement but I think the timing was seriously off on this. Don’t know why now this suddenly seemed like the call of the hour to discuss when clearly lack of demand is the real problem we’re facing.

**potuz** 15:47
Together with Anders we were working on a MEV burn proposal, but there are somewhat open questions and we couldn't (mostly my fault) get the EIP ready for the aggressive timeline for H* proposals. Will try to have it ready to propose for I*

**jeromedetychey** 16:37
meanwhile in solana land
https://www.helius.dev/blog/simd-550-solana-disinflation

**jeromedetychey** 16:39
https://www.linkedin.com/pulse/guiding-solanas-next-chapter-why-forward-industries-tzqbf?utm_source=share&utm_medium=member_android&utm_campaign=share_via

**schone_wizard** 16:39
Solana has over half a BILLION coins with 3.7% inflation currently.

**jeromedetychey** 16:40
and unlock schedule from its foundation

**schone_wizard** 16:41
Glad this is being worked on, and no judgment on the timeline. These are hard open questions.

The thing I keep coming back to: if supply matters enough to us to have produced the issuance reduction EIP, which got a pretty rough reception, why isn't MEV burn getting more attention and more hands? The more popular lever seems to be the one bottlenecked on a couple of people's spare cycles.

Is there something structural making it hard to pull more people in, or is it just bandwidth? Either way it feels worth sorting out before I* rather than after.

**jeromedetychey** 16:42
MEV Burn is definitely an important addition and it's good to hear work is being done on it. EIP-8363 complements it, they would do good together because it further reduce the solo staker competitive disadvantages

**schone_wizard** 16:43
Maybe I don’t understand something but how is EIP-8363 advantageous for the solo staker?

**knoshua** 16:45
I understand this channel is meant for technical discussion. I believe this question qualifies but feel free to let me know if it doesnt. The specification implements the issuance change by adding a `process_issuance_burn` after `process_rewards_and_penalties` instead of  directly reducing rewards and increasing penalties as described by Anders (<https://ethresear.ch/t/properties-of-issuance-offsets-and-increased-penalties-under-low-zero-negative-issuance-policies/25292>). As far as I can tell, this leads to the same end result and I'm wondering if there is a technical reason to prefer one over the other.

**jeromedetychey** 16:46
the timing matters because the longer we wait the harder it is to make this change. 
I do recognise that reception on Crypto Twitter is mostly negative but to quote <@420951281910284289> on the matter:
```
this site: 

- is an adversarial + chaotic media environment 
- sustains itself on contention and controversy
- produces no fixed or verifiable constituency: there is no "ethereum stakeholder" badge, no COI disclosure, no proof of legitimacy. anyone can make any claims of impact and affiliation

overindexing on this context makes our existing tyranny of structureless even more difficult. stakeholders should certainly be consulted - but vague gestures to "CT sentiment" in isolation cannot be an input to decisions

this venue does not bear the responsibility of the chain or its components becoming deficient longterm. core devs are tasked with making difficult but necessary decisions, and are be blamed for downtime, major issues.
```

Issuance on the strawmap was planned for I*. The 50% at stake threshold will most likely be crossed during the year 2028. Our reception and collection of comments have the advantage of clarifying the problem and helping people form informed opinion

**schone_wizard** 16:48
Okay but so far the reception where stakeholders do have badges and identifying marks (ethva.net) is showing an even more hostile reception. 45,000 ETH and counting all saying NO.

**schone_wizard** 16:49
How disconnected does one need to be to realize that even if there is some technical justification (credible neutrality) this is the worst timing possible to introduce this cutting into people’s livelihoods.

**schone_wizard** 16:52
Solving demand first or if that’s impossible then auctioning every piece possible to the highest bidder should be the ways to increase ETHBTC ratio first. If we can’t do that you’d be hard pressed to find concensus on taking away people’s income. Doesn’t matter how logical it may sound.

**jeromedetychey** 17:00
There are many advantages for the solo staker s health. First of the status quo is the worst option, the exclusion of Solo Stakers arrives anyway but with extra dilution on top and no equilibrium to stop it.

Solo staker have to  consider post tax post dilution yield, in many jurisdictions this goes to 0 at 60% so this exit per reservation yield start much sooner.

**pintail_xyz** 17:45
I haven't seen ethva before but would point out that it appears the 45,000 ETH is from 5 votes.

**greystroke** 19:35
I am not in the issuance should not be touched again camp. I actually think we will need to adjust issuance in order to incentivize a credibly neutral zkprover set as part of the lean ethereum roadmap. 

However, I think changes to the issuance curve need to be much less dramatic (eg. issuance curve should never hit 0%) and needs to first be preceeded by mitigating eips to offset the centralizing pressure an issuance reduction will likely cause (mev burn, encrypted mempools, correlation penalities, etc).

I do think though the next time should be the final time we commit as a community to touch issuance. Otherwise, it will undermine ETH's SoV narrative from which much of its investment value is derived.

**jasper.the.friendly.ghost** 20:03
The ACD call and forum post spend a considerable amount of time discussing dilution adjusted yields. I believe an over emphasis on this will lead to incorrect assumption about node operator behavior causing a dramatic fall in the number of home stakers on Ethereum. 


There are currently substantial costs associated with node operation. It’s well established that bandwidth and storage requirements have increased in lock step over the years. Most new node operators have to actively buy a separate new PC (the ideal security practice, anyways) for their node. This runs anywhere from $800-$1500. On top of hardware, individuals often have to upgrade their Internet (shout out Ben Edington among many others) so that they can run their nodes. Some years ago, vitalik wrote an essay in which he used 0.8% per year as a cost for running the node with a single validator (this is justified - the average Rocket Pool node has a single minipool). The exact value doesn’t really matter - what matters is that there’s some cost associated with running a node that is a hurdle to overcome. 

You can only recoup or pay expenses with nominal yield. If ETH deflates 5% but the nominal yield is only 0.001%, your supply adjusted yield is a wonderful 5% with a rounding error. The fact of the matter is that positive issuance is the only incentive we can offer to someone to run a node. 

Any curve that has a 0 intercept will create a race to the bottom of reservation yields. Home node operators have fixed costs - coinbase and co barely do. They are more than happy to stake their customers ETH for them at 0.5% or at 0.01%. They get that customer into their ecosystem and earn most of their money off their trading fees and order flow. In the game of reservation yields, CEXs always win. 

I cannot support any curve that intercepts 0% yield.

**gkoumout** 20:32
>  The 50% at stake threshold will most likely be crossed during the year 2028.

How can you extract this assumption? what does "most likely"  mean? Do you have some models giving the probability of stake ratio in 2028? 

Coz I see that 2.5 years ago the stake ratio was > 25% and today is < 34% so overall less than 9% increase. 

And still, as I said many times, if the goal is to avoid extreme staking ratio, why do we need to change issuance in <30% ETH staked? Why couln't even in the EIP-8363 approach have burn 0 up to some threshold and then start the burning afterwards?

**potuz** 20:46
Oh man I wanna be one of those 5 guys voting there!... apologies <@731289513942450317> but this thread called for it 😛

**dago.duck** 21:04
What happens at 50 % of stake? Why do you consider it a “threshold”?

**nixo.eth** 21:13
this channel is for technical discussion of the EIP - as in: the specs, the parameters, the implementation, even alternate proposals. governance discussion, aka "should we" or "shouldn't we" should go to the ethereum magicians thread: https://ethmag.org/t/eip-8363-tapered-issuance-burn/29263

them's just the server rules, as micah pointed out:
> ❌  Governance discussions. While the line can get blurry, try to err on the side of technical debate.

if this isn't possible, we can nuke the attempt, but it would be nice to have a place for technical discussion that *doesn't* get overwhelmed by governance debate

**pinedegen** 21:17
can we create a channel in this discord for "should we" or "shouldn't we" discussion?  discord is a better venue comparatively to eth magicians for the conversation since it's a hot topic

**nixo.eth** 21:18
anybody is welcome to in a different server. eth r&d is not an appropriate place for it.

**gkoumout** 21:23
So I don't understand why do we need this thread for this particular EIP if it's only for technical discussion. 

Looks like most people  want to discuss not technical details but the high-level of it. What problem is being solved? Does the solution solve the problem? Why need this? etc. If you don't know what is the goal and why you need such an EIP, commenting on the technical details of it is just a rabbit hole.

**jasper.the.friendly.ghost** 21:27
I want to bump this message since people are already promoting the EIP based on the "burn" language. Seems sufficiently technical to me as it's a discrepancy between spec and research.

**potuz** 21:36
Discord and Governance

**coinerhermes** 21:36
The EIP not only necessitates a discussion at the technical specification level, but formal process level as well (i.e. issuing forward guidance for changing the terminal interest rate) bc it will impact its stakeholder constituents as well as entities building atop the infrastructure layer bc Lean Ethereum roadmap would necessitate another change.

The contentious nature of the EIP shouldn't let ppl shy away from discussing this.

**gkoumout** 21:47
sure, but there are several questions that could be in the intersection and the lines are blurry. I am fine doing technical discussion here, and I honestly I have many technical questions, mainly how many design choices are based on data and models, but the question of "why need this" or "what problem is being solved" should not be dismissed at this stage IMO

**greystroke** 22:39
I think much is the disagreements regarding how to approach changes to issuance is whether or not a significany reduction in the issuance curve is likely to result in further centralization of the validator set. The argument is that it will be more difficult for solo stakers and smaller operators to operate sustainably than larger operators when issuance is decreased. Depending on your position to this question, it determines how one think ls we should move forward technically. 

If you are of the perception that lower issuance is likely to disproportionately harm solo stakers and smaller operators, you"d want to see some EIPs implemented prior to adjusting the issuance curve to mitigate these centralizing pressure.  Four mitigating EIPs that come to mind are MEV burn, encrypted mempools, correlation penalties, and rainbow staking. There are also alternate options to help decrease the validator set such as making the kacimum validator size for 0x02 validators a variable as opposed to a fixed 2048 ETH.

**schone_wizard** 22:41
So at what number of signals do we consider this metric as the community has spoken?

**greystroke** 23:04
I think you need to look at it as another potentially useful data point for input on sentiment, not as a definitive vote.

**schone_wizard** 23:43
I don’t think we have a true vote system so I’d think this is a highly suggestive of the environment data point. Between this and Twitter what else do we need?


### 2026-08-07

**schone_wizard** 01:47
Is there any EIP or discussion about stopping to give away blob space for free and turning it into a real gas auction market like all other data?

**schone_wizard** 18:06
What’s the next step for this EIP. Is it argued for in the next ACD or is it put to rest now?

**potuz** 18:21
why is it not a real gas auction market?


### 2026-08-08

**schone_wizard** 01:03
Because the price is set artificially low

**potuz** 23:37
the price is not set low, is set by demand, it's literally a gas auction just like normal transactions.

**schone_wizard** 23:46
Correct me if I’m wrong. Are we not selling blobs at the moment even with the normal auction market at close to their base fee?


### 2026-08-09

**greystroke** 00:19
I feel like one avenue that this whole issuance debate isn't really addressing is the effect that a proposal like eip-8363, which will greatly reduce issuance, will have on the Lean Ethereum roadmap. 

In my opinion, the only credibly neutral way to compensate ZK provers to avoid a highly centralized prover set will be to pay them with some amount of issuance. I always figured when that time came, we would take some percentage of issuance away from validators and give it to the ZK provers. At that time, if we felt that there was excess issuance left over, that would be a good moment to debate that adjusting the curve would make some sense. Especially if we had some mitigatjng EIPs in place by that time to help attenuate the centralizing forces of lower issuance (eg. correlation penalties, mev-burn, encrypted menpool, rainbow staking,  etc).

 What are we going to do if an EIP like this goes through that drastically lowers issuanc and then there's not enough issuance left to give to the ZK provers? Are we going to then increase issuance?! I honestly can't think of anything that would be more destructive to the store of value narrative of ETH the asset than if something like that were to occur.


### 2026-08-10

**greystroke** 22:45
Any thoughts on an EIP where Ethereum would retain the existing issuance curve until roughly 50% of all ETH is staked, after which total consensus issuance would stay approximately constant instead of continuing to rise. At the same time, newly committed stake would initially earn only 80% of normal consensus issuance, gradually approaching 100% over roughly a decade. Existing validators do not gain extra consensus power, and withheld issuance isn't redistributed to them. The goal is to reduce incentives for increasing marginal staking without driving consensus issuance to zero or making yields extremely sensitive to the staking ratio. It's largest potential problem is that maturity can create incumbent advantages, particularly for established staking pools and make validator exits economically sticky.

**greystroke** 23:45
Any thoughts on an EIP where Ethereum would retain the existing issuance curve until roughly 50% of all ETH is staked, after which total consensus issuance would stay approximately constant instead of continuing to rise? At the same time, newly committed stake would initially earn only 80% of normal consensus issuance, gradually approaching 100% over a year.

 Existing validators would not gain extra consensus power, and withheld issuance isn't redistributed to them. The goal is to reduce incentives for increasing marginal staking without driving consensus issuance to zero or making yields extremely sensitive to the staking ratio.


### 2026-08-12

**ladidan** 21:11
It is very much unclear if it will be necessary to subsidise zk proving in-protocol at all:

a) by contrast to consensus which assumes N/2-of-N ('51%') honest participants, zk proving comes with a generous 1-of-N assumption

b) the cost of zk proving are largely TBD - and more likely than not will significantly decrease going forward
(make sure to follow the latest autoresearch developments, e.g. <http://snark.fast> among others)

Also noteworthy: it has been community consensus to introduce FOCIL (i.e. an added validator duty) without touching validator rewards


### 2026-08-14

**schone_wizard** 18:10
I don’t understand. Why are the ones who brought this EIP so hung up on this? It’s almost like this is some personal insult that the community isn’t receptive to this EIP.


### 2026-08-15

**potuz** 11:11
can we please keep the channel rather technical?

**greystroke** 13:26
Any thoughts to implementing a new issuance curve that instead of reaching 0% issuance at an arbitrary percentage of total staked ETH, to instead take the current issuance curve, and at some arbitrary percent staked, to freeze the issuance rate? Meaning above that percent stake, any additional ETH staked does not increase issuance, instead it's just even distributed among all stakers. 

If we want to try and further disincentivize new stake (at the cost of additional complexity), we could add a maturity weighting factor, where newly staked ETH gets, say, only 80% of their allotment, which slowly increases to 100% after a year or some other time period. 

It seems like a less drastic change to the issuance curve than eip-8363 which might be more palpable to the community while still moving things in the right direction. It also avoids overly aggressively reducing issuance, so we are not in a situation where we may need to reverse course in the future due to the security of the chain being undermined or insufficient issuance available to incentivize ZK provers.


### 2026-08-18

**knoshua** 15:49
It's my understanding that the initial choice of issuance curve was driven by considerations around epsilon discouragement attacks. After looking at this myself, it appears that EIP-8363 changes profitability constraints of them in a major way for realistic scenarios due to the changed yield-elasticity. 

So I'm kind of wondering if I'm missing something or why this isn't part of the discussion at all and not even mentioned in Security Considerations.


## Thread: Discord and Governance


### 2026-08-06

**potuz** 21:36
FWIW, I raised the issue in <#745077610685661265> right before this was presented in ACD and I believe this channel has been anyway the venue for governance discussions for a while now.  I would much rather have this be the place of governance discussions than either 

- Twitter
- Small Corridors or closed Telegram/Signal channels
- Behind some restaurant doors during meetings

The three of which seem to be the top places before this one.  So yes, I'm happy if this server becomes a place for governance outside of Twitter, I'd just keep every single discussion on it on a single channel that can be ignored (as the message above perhaps suggest)  instead of having it spread across multiple channels

**gkoumout** 21:52
Thanks <@755590043632140352> , totally agree

**abcoathup** 23:48
Eth Magicians is best suited for longer form thoughtful discussion, so IMHO it is the better venue for should we/shouldn't we.


### 2026-08-07

**gkoumout** 07:55
but then in this case people should not spam it with huge AI-written messages that look like "I know everything" and keep the arguments short, to the point and understandable by humans.

**greystroke** 15:48
https://x.com/i/status/2085696058185666682

**greystroke** 15:53
I think this is a very good take by Sharplink.


### 2026-08-10

**greystroke** 01:54
https://x.com/adietrichs/status/2086540292153540986

