# #validator-set-bounds

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2024-03-08

**hsiaowei** 18:30
Hello MaxEB fellows!

**philngo** 22:56
Thanks for creating the channel <@415109946682769408> ! Will also tag some people based on the last ACDC conversation about complexity concerns and where we can work together to get some consensus on the state of maxEB. Ideally we'll have some rough consensus on how this looks for client teams at the next ACDC cc: <@688748669268132001> <@792822129019584562> <@755590043632140352> <@750824368438771842> <@554799849288105986> <@881905303011086387>

**potuz** 22:57
Cc <@399309815517544451>

**prestonvanloon** 23:31
Thanks for the heads up. We are reviewing maxeb in depth between now and next ACDC


### 2024-03-18

**nc1234** 15:07
Are we pushing maxEB like we do on IL to have some sort of poc ready before the interop?

**philngo** 19:16
Good question to coordinate on. I think <@554799849288105986> has setup a poll to get a call rolling this week. Ideally before ACDC if possible, please add to poll here: 
https://calendly.com/d/cpxb-mzv-fqw/maxeb-discussion


### 2024-03-19

**philngo** 15:05
Hi all, question about the current state of the slashing penalities for consolidated validators. What is the current status of this portion of the spec and is there any material (posts, docs, etc.) that outline the context of it? Referencing this comment here: https://github.com/ethereum/consensus-specs/pull/3618#discussion_r1522780297 cc: <@1035747431461167125>

**m.kalinin** 17:38
I have  replied here: https://github.com/ethereum/consensus-specs/pull/3618#discussion_r1522780297


### 2024-03-20

**philngo** 18:28
Added notes from today's maxEB discussions:
https://hackmd.io/@philknows/BkEL0Fu0p


### 2024-03-21

**philngo** 01:34
Please also see next breakout room session here: https://github.com/ethereum/pm/issues/989

**nc1234** 09:12
In the spec [here](https://github.com/dapplion/consensus-specs/blob/eip-7251/specs/_features/eip7251/beacon-chain.md?plain=1#L756) it looks to me that `apply_deposit` now doesn't credit the validator balance directly but instead add it to the `state.pending_balance_deposits` which will be processed during epoch transition. What's the implication of changing from crediting validator balance per block to per epoch?

**nc1234** 09:19
Only thing I can think of off the top of my head is deposit will not only be subject to (MAX_DEPOSIT_RECEIPTS_PER_PAYLOAD if 6110, or MAX_DEPOSITS if not), it will also be subject to a new churn limit which is shared by activation, exit and consolidation

**m.kalinin** 09:30
This is to make top ups through the activation churn. It should be possible to process deposits per block but there will be a need to cache outstanding deposits if the churn limit is exhausted for the current epoch.

**m.kalinin** 09:32
This is also the case for deposits that create a new validator but not sufficient for activating this validator

**nc1234** 09:46
Also I am wondering if `ExecutionLayerWithdrawRequest.amount = 0` implies full exit has been discussed before? It looks dangerous to me since 0 is default value of int type in a lot of languages and this could initiate a full exit request unintentionally. Ignore me if this has been brought up before

**m.kalinin** 11:08
This is not yet set in stone, I think that full exit should have `UINT64_MAX` amount instead

**potuz** 23:38
I haven't followed the conversations, was the issue of depositing pre-fork addressed? that is, during the fork assign the extra balance to the deposit churn and increase the effective balance gradually? last I checked the PR (before it was an EIP) didn't have a fork.md


### 2024-03-26

**philngo** 12:02
https://zoom.us/j/91236718558 for maxEB #3 call


### 2024-04-03

**nc1234** 13:06
Are we having a meeting now? https://github.com/ethereum/pm/issues/996

**philngo** 13:07
Yeah we had to make a new link: https://chainsafe-io.zoom.us/j/88016168517?pwd=WHZSVVBNWmJySWl1REhINVpHeTMxUT09

**philngo** 22:41
Summary published here for breakout call #4: https://hackmd.io/@philknows/Sy2kQAq1C


### 2024-04-10

**philngo** 01:43
Notes from Breakout Call #5: https://hackmd.io/@philknows/S1JbLXmlA

Please also share far and wide to all staking pools, we need their participation if they have opinions on current design and implementation. Questions are covered here: https://hackmd.io/@wmoBhF17RAOH2NZ5bNXJVg/S1U86pzgR


### 2024-04-11

**philngo** 02:07
Hey <@688748669268132001> <@554799849288105986> , I got a question for you in regards to custom ceilings... if we don't implement it in Electra, what is the complexity of adding that feature into a future hard fork? And what would that look like from a staker's perspective since by that time any 0x02 validators would already have a maxEB of 2048? cc: <@731289513942450317>

**potuz** 13:26
Has anyone published the rationale for the estimation on the number of transactions that we'd be averaging for partial withdrawals if we didn't have any custom ceilings?

**lightclient** 13:27
also curious

**eawosika** 14:43
Hi <@578356786889752586> Will be there a breakout room for maxEB today?

**philngo** 15:25
Tuesday at 1200 UTC is the next call: https://github.com/ethereum/pm/issues/1012

**philngo** 15:31
Based on Call #4, Lido estimated that it won't be often that node operators will skim balances: https://hackmd.io/@philknows/Sy2kQAq1C. We should encourage more response from other pools here

**eawosika** 15:40
Thanks!

**eawosika** 15:44
Yeah. But it's hard to know where to find all staking pools in one place--I tried asking for a Telegram community for staking pools (e.g., similar to what Ethstaker does for solo stakers), but turned up no leads. I could make a tweet and tag a few staking pools, though.

Also, does this feature seem more important for solo stakers for whom paying gas fees for partial withdrawals has more impact? I'd send a message to the Ethstaker group to run a mini-survey, but my Reddit account is still under a shadow ban. <@731289513942450317> could help here.

**potuz** 15:55
There's nothing as to rationale in that: it's explicitly stated as a guess

**philngo** 15:55
Yes it's definitely more of a feature requested by solo stakers as they benefit more from the partial sweep by setting a ceiling lower than 2048. So it'd be good to at least get indications from the most likely users (pools) of partial withdrawals about how often they would use it. I believe <@731289513942450317> is working on something to gather more feedback from solo stakers

**potuz** 15:56
I don't even understand why solo stakers will benefit from this

**potuz** 15:57
I am a solo staker and definitely don't want this, I will compound my validators and will withdraw whenever I need money, I don't see why solo stakers will want to have this done automatically

**potuz** 15:57
Gas savings is not it IMO

**philngo** 16:04
I think it partially is. But UX of the sweep is also useful for some. It just works without much intervention. 2048 ceiling in order to benefit from the sweep is useless to a lot of us individuals

**eawosika** 16:11
Yeah! That's the part I forgot to mention. Solo stakers will need to get to 2048 ETH under the current design before they can benefit from the sweep. I think the idea of receiving automatic withdrawals without, say, setting up a daemon/bot or worrying about sending an on-chain transaction to withdraw may sound compelling to some stakers? Depends on what <@731289513942450317> turns up, though.

**eawosika** 16:13
The question imo would be: do solo stakers benefit from skimming in the status quo? If it's an overwhelming yes, then keeping it in should incentivize consolidation among solo stakers because they can sidestep waiting until > 2048 ETH to skim rewards for free.

My two wei, though.

**potuz** 16:20
A little bit of history here should give some perspective: the only reason we have the skimming is because we didn't have a mechanism to send partial withdrawals in Capella. We did not want to add an extra messaging layer on the CL and we assumed this would have to be solved anyway eventually with 7002. Skimming was just an interin solution to prevent the horrible UX of having to remove the whole validator and redeposit. In a world with 7002 and Max EB, we could in principle remove completely skimming and ONLY do full withdrawals from the CL. IMO in this fork we should aim for the interim solution of continuing skimming 0x1 vals and not apply these custom ceilings that seem mostly useless and extra techdebt without much proof that they help in a considerable way

**eawosika** 17:25
That's good context. So, since EIP-7002 already allows for partial withdrawals (of arbitrary amounts over 16 ETH), the automated skimming for > 32 ETH validators isn't necessary since they can set up infra on their side to withdraw periodically? I can definitely see where you're coming from, especially now that EIP-7251 has a lot of moving parts right now.

Let me get in touch with a few people who've self-identified as solo stakers in Twitter and see if they can run a poll to gauge sentiment. Twitter polls wouldn't be the most accurate, but it could help to an extent. I guess the most concern I'll see here is that we don't include custom ceilings now because no one seems to be speaking for it, but Pectra launches and suddenly everyone is clamoring for the feature (then it needs to come in a separate fork).

It'll also depend on how much R&D overhead that particular feature incurs. If it's something that can be thrown in w/ other features, then hedging bets by including it doesn't sound terrible. If it's major, knowing someone has an immediate use for it is definitely important.

**eawosika** 17:26
<@578356786889752586>: Is the deposit frontrunning mitigation feature proposed by the Lido team going into the EIP-7251 spec as well? I heard it was big enough to make it into a separate EIP.

**philngo** 18:42
Last I heard about it from breakout #4 was that <@688748669268132001> was working with Lido to include another EIP that mitigates the front-running. Haven't seen anything from it yet.

**eawosika** 18:55
That makes sense. Here's the document from Lido with the proposed design: https://hackmd.io/@lido/S1gtK9q1C

If the EIP was done up in the next few months, would it be included in Pectra? Btw, I left some comments about the sync committee slashing EIP on your Twitter. Can I send a DM on Discord with the information instead?

**jgm** 19:38
There were other reasons as well. Not having to pay gas to (partially) withdraw was one, and avoiding having to manage a withdrawal queue was another.

Allowing partial withdrawals from the consensus layer using an operation signed by the validating key would be something that would allow (non-custodial) staking services to continue to provide a similar service to what is available today.

**jgm** 19:44
Most solo validators have taxes to pay on the staking income, so purely compounding is often problematic from a financial perspective. Being able to withdraw some but not all earnings is of some interest, but I'm not sure that relative costs are in the favour of execution-layer-initiated withdrawals.

**eawosika** 19:55
Now that I think of it, that's a great point. If a staker agrees to consolidate their validators, they'd need to sign for partial withdrawals all the time. But they can trade off instant withdrawals by choosing to (automatically) skim rewards at a set balance without needing to use the withdrawal key ever so often.

This is likely one reason I said to be careful about ditching the feature because "no one seems to want it". Your use-case is the first one I've heard that relies on automatic withdrawals, but there are likely other arrangements that depend on the feature too. And those people may be unaware until the EIP has shipped.

**jgm** 19:56
Non-custodial staking (service holding the validator key, ETH owner holding the withdrawal key) should definitely be considered, it's a pretty common situation.

**potuz** 19:58
Let's put some actual numbers to this, a typical withdrawal today is about 18 000 000 Gwei every 8.6 days. I don't know the gas cost of the withdrawal for 7002, but if it's even compatible with transfers of 21 000 this is absolutely negligible to keep the exact same as today. If validators even compound then the cost will be one single transaction per all validators at the same time

**potuz** 19:58
I honestly think that all gas-related considerations are over blown

**jgm** 20:03
Even if we assume 21000 at current base fee that's ~2.5% of the amount you quoted.  I need to take a closer look at this stuff, but I suspect that the actual cost of the transaction will be significantly higher.  But I can't find a version of 7002 that allows partial withdrawals; any pointers?

**potuz** 20:06
I don't follow the EL side so I can't help you, but from the CL side enabling partial withdrawals was trivial cause it only involved sending the amount in the tx. Not sure what the gas cost is. However: the above numbers need to be divided by the number of validators compounded (necessarily more than 1 ) and by the appropriate frequency

**potuz** 20:08
In any case this can actually be rolled in stages if it does happen that validators send often these txs (which again I see no actual data pointing to it)

**potuz** 20:10
I would have expected the intersection of 
a) Home validator that holds enough keys to make it worth to compound
b) Needing to actually withdraw very often instead of using funds from elsewhere
To be close to zero.

**lightclient** 20:11
it's here https://github.com/lightclient/7002asm

i am working on an update to the eip now

**potuz** 20:11
Institutional validators that are in the middle range of say 1024 ETH instead of 2048, those may be a bit more, but then again a single transaction is zero gas compared to what they withdraw

**jgm** 20:11
I disagree with that.  If a home validator can compound by incrementing their validator in 1 ETH increments then they'd be more likely to have very little additional funds so would need to access rewards.

**jgm** 20:12
There is also the point that this requires signing by the withdrawal address, where at current this happens automatically.

**potuz** 20:14
yeah, there's no doubt that for validators that need to withdraw often this is a "convenience", I don't deny that. I claim that this is just too much of a hack (encoding values within the zero bytes of a slice), and complication, and adding spectests and techdebt to guarantee this convenience.

**jgm** 20:15
So the plan is to remove the current skimming system and only allow withdrawals from the EL side (once validators have consolidated, anyway)?

**potuz** 20:16
no, that's not the plan

**potuz** 20:16
Skimming remains AFAIK, what I don't want to add is the custom ceilings

**potuz** 20:17
I would eventually like to remove skimming though, but for that there's no consensus nor has it been discussed officially AFAIK

**jgm** 20:17
I tend to agree at first thought that the custom ceilings seem to be a bit of a waste of time.

**jgm** 20:17
But if (for example) two validators are consolidated, no skimming will take place under the current proposal?

**potuz** 20:18
that's right, if two validators are consolidated there won't be skimming. This will be my situation for example

**jgm** 20:18
That's going to be a problem for non-custodial staking.

**potuz** 20:18
IMO we don't really care about the few homestakers that have 2 keys to consolidate

**potuz** 20:19
we care about the large stakers holding thousands to do so

**potuz** 20:19
Ahh I imagine that service providers will have to do something with their accounting if they want to use this

**jgm** 20:38
Or they just won't consolidate, which defeats the purpose as far as I can see.

**jgm** 20:39
Is there a specification somewhere?  I'd hoped my days of reading assembly were (far) behind me.

Mainly trying to understand gas costs, so the obvious questions are around storage.

**lightclient** 20:40
the gas costs are roughly the same as in the current spec, we continue packing the data into 3 storage slots which make up a single time in the queue

**lightclient** 20:42
generally that should be around 5k per slot because the slots are never cleared, they’re just over written and then queue indices are manipulated

**potuz** 20:47
Well, yeah, it's again a trade-off of complexity for a convenience of some validators. If there's data that points towards supporting the extra convenience I'm all for it. But in general I think we need to have these numbers to justify the change, instead of doing the change because some such custodial service exists

**jgm** 20:49
Not sure what that data would even look like: given that we aren't in a situation where it's possible to consolidate today it's going to be pretty hard to know how many validators won't consoildate at some point in the future.

**jgm** 20:51
I figure that this is the time to raise these issues, though.  If there are going to be one-off changes such as consolidation that will remain around as tech debt well after they are useful, then having something that has use for the entire validator's lifespan seems reasonable.

**potuz** 20:51
More than not consolidating the issue here is how many won't because of the lack of skimming

**potuz** 20:52
How many will actually take this feature as the tipping point?

**jgm** 20:54
I do need to take a look at the spec, but are there any advantages to stakers (as opposed to validators) in consolidating at current?  I'd need to look at them to see what there is, but if consolidating results in a net worse experience (and, commonly, changes from what people are used to are seen as initially negative so there need to be positives to outweigh them) then it's going to be a tough sell.

**eawosika** 21:19
Speaking of data points, I asked a few contributors from Lido about custom ceilings and got this response:

> Can’t imagine any pool not being pro

> It’s a  huge cost savings compared to having to pay for a 7002 withdrawal.

> Plus it allows for organic form of stake reallocation but not all pools benefit from this.

**jgm** 21:22
Pools are different beasts from staking services, of course.  I can somewhat see it being useful for pools, but I'd imagine that if custom ceilings didn't exist they'd just top up validators to the new max effective balance and carry on as they do today.

**eawosika** 21:29
The way I see things now, we have three different groups of stakers that may have different reasons for wanting custom ceilings:

- Solo stakers: Will gas costs for accessing partial rewards add up over time? I think there was a feeling partial withdrawals would be free and not compete with full withdrawals, which isn't the case now.

- Institutional staking services: <@144468805697929216>'s point about skimming for consolidated validators is worth considering imo. Having to sign for partial withdrawals with WCs frequently--is that a tradeoff staking services are willing to accept?

- Staking pools: Gas savings from automatic withdrawals also figure into the equation here. I think some pools have the automatic rewards flow baked into the stake reallocation process, so rewards come in → new validator is deposited → operator is assigned validator (I'm probably mangling things up a bit).

So, ideally, we'd need numbers from three different sets of players.

**eawosika** 21:31
Staking 2048 ETH is probably a great leap of faith for most pools. I expect most will start out small (e.g., 128 ETH, 640 ETH, etc) and only complete full consolidation when DVT is  battle-tested enough. So, some skimming below 2048 ETH will likely be necessary.

**jgm** 21:34
Solo stakers will usually have to pay tax.  Obviously this is quite country-dependent, but there are various reasons why you may not be able to consider rewards in address A to be the same as ETH in address B, especially when one is on the consensus layer and the other on the execution layer.  But if they want to consolidate then they are likely to want to take a portion of the rewards each tax period, rather than either all or none of them.  So I don't see how custom ceilings help here.

**jgm** 21:39
I can't speak for every staking service, but those that are non-custodial (and realistically all institutional ones will be) are currently in a situation where staking rewards are returned automatically to the ETH holder.  Requiring additional work to obtain the rewards is not something that these entities are likely to be interested in undertaking.  The keys that protect these funds are often heavily secured, making any relatively frequent requirement to sign onerous.  I think that the question they would ask here is "why would I bother signing withdrawal requests when I can leave the validators at 32 ETH and the rewards come back to me automatically?"

**jgm** 21:39
I can't talk to staking pools.

**potuz** 21:39
> t’s a  huge cost savings compared to having to pay for a 7002 withdrawal.
I claim that's blatantly false, I want to see the actual numbers, a pool with 100 validators will need to pay 0.2% in 8 days **if they don't propose a single block** which will not happen ever.

**potuz** 21:41
instead of just guessing over here, I want to see what the frequency and values of required withdrawals will actually be. I don´t buy any of the above and it sounds to me like this is just *yeah, it'll save us from doing some special accounting*

**jgm** 21:42
Given what was said above aren't the numbers roughly 40K gas for a withdrawal transaction?  So around 5% of rewards for a single validator at 32 ETH withdrawing every 8 days, and scaling accordingly.

**eawosika** 21:43
And what makes this problematic imo is that it's harder to know who didn’t consolidate--especially if it's an institutional staking service, not a DAO w/ public metrics (or at least a visible way to cluster validators run by the same pool). So companies could quietly choose to run 32 ETH validators and never consolidate...even if they're running thousands of validators atm.

**potuz** 21:43
that's the point, a 100 consolidated validator will make aprox 180 000 000 Gwei in that time **plus all execution and consensus earnings from blocks**

**potuz** 21:44
so we are talking several orders of magnitude more for just 40K Gwei, this is zero

**eawosika** 21:45
So, it'd need to be an actual data job and not informal heuristics? I think we've been mostly guessing as to who needs or doesn't need it, but it ultimately boils down to economics.

**potuz** 21:46
Definitely, but I think the work is in producing the data to justify the complexity, not the other way around. At any rate my napking math is infinitely better than "huge savings.."

**jgm** 21:47
I don't think that execution rewards are relevant, given that they will come in on the execution chain regardless.

I think that the gas fees may be less relevant than the fact that an action is required to obtain the rewards, in the use case I'm looking at.  But we've seen gas prices at 10-50x where they are right now, so picking a single figure and saying that it's cheap isn't taking into account the possible situations out there.

**jgm** 21:48
(If partial withdrawals could be consensus layer operations this whole discussion would vanish.)

**potuz** 21:48
> I don't think that execution rewards are relevant, given that they will come in on the execution chain regardless.
Ahh that's right... it's only the consensus part of the blocks

**potuz** 21:48
> I think that the gas fees may be less relevant than the fact that an action is required to obtain the rewards, in the use case I'm looking at
Yes, this is something I agree with

**potuz** 21:52
At any rate, I would favor a new list in the beacon state with 6-11 bits per validator to encode a number between 32 and 2048 for these ceilings instead of overloading the withdrawal credentials

**jgm** 21:55
Having skimmed the spec it looks like there really isn't any incentive for stakers (i.e. those putting in ETH, separate to those running the validators) to consolidate.  Having to go through the hassle (and maybe expense) of execution layer transactions for partial withdrawals (assuming they aren't at 2048 ETH, which was mentioned above as being apparently unrealistic to begin with) and having more ETH at risk in a slashing event seem to be the downsides.

**jgm** 21:57
(The initial slashing penalty has moved from being a slap on the wrist to being a hard stare, but that appears to be regardless of if the validator is consolidated or not.  That's the only significant change I can see.)

**potuz** 22:02
There's an incentive for stakers to push operators to consolidate since the rewards will be higher the more operators consolidate

**jgm** 22:03
On what basis?

**jgm** 22:04
As far as I can see two separate validators with the same votes will have the same rewards as if those two validators were consolidated.  Where do the higher rewards come from?

**eawosika** 22:05
The automatic part of the skimming process is something we shouldn't underrate as well. Staking pools can operate infra to perform partial withdrawals, but I expect a solo staker doesn't have something similar.

**potuz** 22:06
Most of the missed attestations are due to reorgs and late blocks: validators struggle to reinsert attestations either because of failing to pack them or bad aggregation. If every pool consolidates we would go back to less than 1% bad head votes

**eawosika** 22:08
Best thing I can see is that excess ETH doesn't sit in the withdrawal queue when maxEB exceeds > 32 ETH.

**jgm** 22:09
Late blocks don't just come from network overload, we live in a world where relays are the critical path for most blocks and they don't deal with attestations themselves.

But even if that were totally true it leads to a tragedy of the commons: the best solution is for me to let everyone else consolidate, and me to keep my validators separate.  But that's true for everyone, so no-one will consolidate.

**jgm** 22:14
It can allow faster increases in effective balance, yes, but I think I ran some numbers on that a while go on ethresearch and the difference over a period measured in single-digit years wasn't significant.  Compounding will always win over a long enough timeframe, but you know what they say about the long term.

**potuz** 22:18
I don't mean that late blocks will stop coming. I mean that the effect they cause on reorgs and less profitable attestations which make them less likely to be included is highly attenuated if everyone consolidates

**jgm** 22:21
Is this a fork choice thing?  I really must go read up on that one day...

But regardless, that still sounds like an "other people" problem.  No-one is jumping up and down with the level of reorgs and sub-optimal attestations we are seeing today, as far as I'm aware, so getting people to consolidate to fix it still sounds unlikely to happen without some sort of benefit to themselves (or, at the least, a neutral outcome for them).

**potuz** 22:22
I'm also not convinced by the statement about benefits: I'm a small staker and I will consolidate. My biggest problem is having different withdrawal addresses. I was hoping for a system that allowed me to consolidate to a different one

**jgm** 22:29
I think there may be some optimal out-of-protocol strategies if 7251 comes in as-is, but I don't see it being any sort of slam dunk in terms of people consolidating.  The increased slashing event impact (with correlation penalty) could be enough to put most people off all by itself.

**eawosika** 22:31
I honestly don't want they say about the long term. I think there's some hidden wisdom there, though. I'd like to know.

On a related note, I'd probably weigh up being able to stake 40 ETH vs. needing to stake exactly 64 ETH as a boost. Even if the rewards are small.

**jgm** 22:34
"In the long run we are all dead."  Looking at compounded returns over a long period appears good, but reality is likely to cause much larger pertubations in the meantime.

Staking an additional <32 ETH is something that becomes possible, but the question is why someone would consolidate their validators so they have multiples of 32 ETH by definition.  The remainder may or may not be significant, but in most larger cases it wouldn't and they're the entities that will need to consolidate to bring the total number of validators down significantly.


### 2024-04-12

**m.kalinin** 09:37
It would be good to know validators per owning entity distribution to estimate potential effect of consolidation of validators run by such services. Could it be the case that most of the validators they run belong to different entities which prevents achieving high consolidation levels within such services in principle?

**jgm** 09:41
I can't speak to the others, but certainly for Attestant there is a lot of potential for consolidation.

**m.kalinin** 09:42
Do you think that with the existing 7251 design Attestant would not consolidate?

**jgm** 09:59
It would be up to our customers, but I don't think that we would recommend it.  There are no benefits to the customer, it would likely result in them having to sign additional transactions (which would be additional effort and/or cost to them) and any slashing event would have a higher impact if their validators were caught in it.

**m.kalinin** 10:01
Could you please elaborate more on the slashing impact? And how many validators are run per node on the average?

**jgm** 10:05
If you have 32 separate validators each running with 32 ETH and there is a slashing event due to local operational issues, the chances are that only 1 or 2 of the validators will be caught up in it before the issue is picked up and validating shut down, so 32 or 64 ETH worth of stake is slashed.  If you only have a single validator with 2048 ETH then as soon as the slashing event occurs you have 2048 ETH worth of stake slashed.

Obviously this varies with the number of validators, but I don't think that there is ever a situation where consolidating validators can result in the same level of risk as not consolidating.

**m.kalinin** 10:17
What kind of rationale are you seeking for? I think that assuming no more than `MAX_PARTIAL_WITHDRAWALS_PER_PAYLOAD` transactions per block is reasonable. Currently this parameter is set to `8`, which allows for partially withdrawing 1M validators within ~18 days

**potuz** 10:27
I'm looking for rationale in how many actual transactions and how often validators will submit them to justify the custom ceiling feature. I think adding this just on a hunch is plain wrong


### 2024-04-13

**eawosika** 06:07
From the r/ethstaker Discord: https://www.reddit.com/r/ethstaker/comments/1c18tav/max_effective_balance_custom_ceiling_discussion/

**eawosika** 06:10
It didn't attract lots of comments (simply because it's hard to coordinate the community), but I think this one captures what most solo stakers think:

_"I think that a custom ceiling must be included for solo validators.

WHY?

I think it's important for the Ethereum protocol to help solo validators as much as possible.

Solo validators are the lifeblood of Ethereum. They are the most decentralized in terms of geography, internet provider, hardware, and client distribution. In my opinion the solo validator community is the most aligned to Ethereum because they are choosing to forgo the benefits of pooling their stake for what can be presumed decentralization's sake. Additionally, they retain their voting power and don't delegate it to these huge pools that can potentially be swayed to chase short-term profits to the long-term detriment of Ethereum.

2. The manual withdrawal mechanism can be spammed by large actors to the detriment of small actors whether it be solo validators or smaller competitor pools.

"If we do not have a custom ceiling, then partial rewards must be manually withdrawn as a new type of transaction. There would be a target of 2 withdrawals per block with a fee mechanism like EIP-1559. It would be a real shame if large pools 'nudged' smaller pools or solo validators to consolidate with the big pools by keeping the fee to withdraw high. Additionally, there are a lot of validators, so even honest withdrawals would keep that fee high.

"Finally, we know that pools are likely to use these transactions because they are not likely to consolidate their validators to the max 2048 for slashing protection. They are likely to consolidate maybe 10-20 validators so let's say 320 ETH. They would need to withdrawal ETH every time a user wanted their ETH back, or every time a consolidated validator needed to be brought back down to their 320 ETH comfort zone."_

**eawosika** 06:17
Is there a precedent for gathering data on which features will be included? I mean, someone could run a full-blown survey, but I thought most decisions came down to rough consensus and making assumptions with limited information?

I don't which EIP it was, but I recall Danny saying something like "we don't know what this will do yet, but it feels too useful to leave out." I feel that probably applies here as well: more info will come in, but for now, it looks like there are more reasons to include the custom ceiling than there are to exclude it.

**eawosika** 06:18
I had a conversation with someone I believe probably runs a few solo validators about the custom ceiling. Same arguments around quality of life and convenience <@144468805697929216> mentioned.
[attachment: Screenshot_20240413-021658.png]

**eawosika** 06:23
Autocompounding feels like a low-risk, medium-return activity for solo stakers. As in, if I stake 45 ETH, I'll earn more (at the risk of getting slashed for higher amounts if I commit a slashable offense). But what's the alternative? Save up until I have 32 ETH and fund a new validator (the ETH withdrawn to the EL doesn’t earn rewards while I'm saving up as well).

It's not a lot, but it doesn't leave stakers worse off. I think in any situations, the more money you have, the more benefits you can extract from any activity--compounding rewards being an example.

**jgm** 10:30
I think that we're talking about different things, I was discussing consolidation not custom ceilings.

I know that the protocol folks won't like it so much, but rather than custom ceilings a far more useful function would be for the sweep to withdraw a percentage of rewards earned since the last sweep.

**jgm** 10:38
This can then be set anywhere from 0 to 100, with 0 being fully compounding and 100 being fully sweeping.  And if I have to pay x% tax on my staking rewards I can set it to x and have the benefits of maximum compounding within the bounds of my tax requirements.

(You can argue that there are various realities that may make this non-optimal, e.g. tax paid annually, but it's a more flexible option than the custom ceilings being proposed, and works well when paired with EL-based withdrawals.  It should also be relatively easy to fit into the current sweep system.  Downside is that there will need to be another list in the state of the validator balances at the last time a sweep was carried out.)

**potuz** 10:54
Hmm, I can see the usefulness of this for tax purposes for example. Problem is you need to keep two new  validator size lists for this. The percentage they want and the last sweep's balance.

**jgm** 10:54
Yep.  But it's only one more than the custom ceilings suggestion.

**potuz** 10:58
I think I've been quite vocal of protecting home stakers generally so I doubt anyone will take this as malice, but I really think solo stakers are not the target of Max EB. This feature is purely to reduce bandwidth and aggregation time and home staker adoption is not something that is critical to that.

**jgm** 12:19
Yeah as per above I think that consolidation and compounding are two different things.  But MaxEB was sold as a Good Thing for solo stakers, so I think that it needs to have something in there for compounding.

**nixo.eth** 12:23
fwiw, solo stakers are quite engaged in that subreddit. if there aren't a lot of comments on the discussion post, i would say that it's lack of interest and demand

**jgm** 12:24
Or understanding as to the implications.

**nixo.eth** 12:25
help me educate - i painted the biggest cons as:
- Once your ceiling is 2048, you can never decrease it. Ceilings are up-only
- Partial withdrawals cost gas
am i missing anything?

**jgm** 12:26
Increased penalties if your large validator is slashed, compared to having a small validator slashed and then being able to stop validating before other validators are slashed as well.

**jgm** 12:26
(Are ceilings up-only?  I haven't seen this bit of the spec, but I don't see a reason for this being the case.)

**nixo.eth** 12:26
not really aimed at solo stakers, though, right? that sounds more consequential for large operators

**jgm** 12:28
It's for anyone that has >1 validators.

**nixo.eth** 12:36
i still think it's minimal impact on small operators. if i have 2 validators, i'm either going to consolidate or not - custom ceiling doesn't really affect my slashing risk. with 3 validators, i could potentially consolidate into a 64 ETH validator and leave a 32 ETH validator to minimize slashing risk, but even then the 2 can be consolidated into a 2048maxEB while leaving the 32maxEB. so this probably doesn't really affect people until you have numbers that you can portion out. and even then, you could still portion out into multiple 2048maxEB validators, right? if i have 10 validators, i could create 5 x 2048maxEB validators?

still seems like large operator concerns to me (i'm just trying to accurately represent the pros and cons to solo stakers)

**nixo.eth** 12:39
scratch the 10 -> 5 comment. that would require exiting if they all have the same withdrawal cred

**jgm** 12:40
If you have 2x32 ETH validators and one is slashed, you may have some time (between 0 and 62 slots) in which you can stop your validating systems before your other validator is slashed (assuming a systemic issue).  If you have 1x64 ETH validator then your entire stake is slashed without a chance for you to protect some of your funds.

**nixo.eth** 12:42
but if you have 2x32ETH, increased slashing risk doesn't factor in. because you can't create a new validator with a custom ceiling. you don't have enough ETH to make up 2 new validators, one with a custom ceiling. you're either going to consolidate or not

**jgm** 12:45
Perhaps I'm misunderstanding custom ceilings, but if you have 2x32 ETH validators why can't you consolidate them into a single MaxEB validator with whatever ceiling you desire?

The benefit of doing so is that you will compound your rewards faster.

**nixo.eth** 12:45
you can, but your slashing risk is going to be the same with or without custom ceilings

**jgm** 12:48
I assumed that you cannot have custom ceilings without consolidating validators, perhaps I'm wrong.  Is there a spec for custom ceilings somewhere?  I haven't seen one.

**nixo.eth** 12:51
i haven't seen one. but i think yes - in the case where custom ceilings existed, you'd have to go to 0x02 credentials to take advantage. i think i saw there was a necessary 1 ETH deposit to go to 0x02

**nixo.eth** 12:52
there's a writeup of informal discussion on custom ceilings here though: <https://hackmd.io/@philknows/BJCaLJf1A>

**jgm** 13:01
Thanks.  Odd that for "How do individual validators update to 0x02 compounding" there appears to be no discussion aroud a beacon chain operation to do this when that seems the obvious place to do so.


### 2024-04-14

**eawosika** 01:23
Same sentiments here. Perhaps the thinking is: "Not every staking pool will do a full consolidation, so it doesn't hurt if we have home stakers consolidating as well."

**eawosika** 01:26
Here's a document: https://notes.ethereum.org/@fradamt/maxeb-consolidation

Also updated the consolidation section in this article with more details on the consolidation operation: https://ethereum2077.substack.com/p/eip-7251-increase-max-effective-balance


### 2024-04-15

**jgm** 08:40
Thank you.  Can't say I'm convinced by the arguments in "Why should we do EIP-7251 if we can’t guarantee consolidation?" though.

1) The idea that it's harder to look after 139,000 keys rather than ~8,600 keys doesn't fit with the reality that I have seen of managing keys at scale.  They are either all off the same HD seed, or managed through a process that largely doesn't care how many keys there are.

2) "solo stakers immediately can start to benefit from auto-compounding of their staking rewards" I have stated before that this isn't a very accurate summarization of what 7251 brings, and given that at current it appears to be that you have to at least deposit an additional 1 ETH into your validator before you can take advantage of a validator cap above 32 ETH it's also somewhat selective.

3) option 2 of the document linked in the argument here doesn't require variable balances.

But it appears that the ship has sailed regarding including 7251 in the next hard fork or not.

**jgm** 08:42
Separately, has consideration been given to delegation rather than consolidation?

**potuz** 11:23
delegation as in my old PR? https://github.com/ethereum/consensus-specs/pull/2763

**potuz** 11:24
that PR makes things worse with regards to slice size. I think you are underestimating the benefits of running a single key vs many. Not having to track many subnets, aggregate constantly and so on are clear winners.

**jgm** 11:25
No, more of a consolidation but without moving the balance, and allowing undelegation.  So fewer validators still, but a more flexible system.

**potuz** 11:26
that would be worse UX than sending from time to time a tx with the amount you want to withdraw... any "undelegation"  has to be churned on the exit queue

**jgm** 11:27
Those benefits cap out at what would currently be around 2048 validators, I think.

**jgm** 11:29
For security reasons?  Perhaps, but although the stake could drop it couldn't go below 32 ETH in undelgating so there would still be stake at risk.

But I haven't thought it through, it was more a case of wondering if we can do something better than consolidation.

**potuz** 11:29
not really I mean if you run 60 keys you' re most likely aggregating every single epoch, signing multiple messages per epoch and subscribed to a bunch of unnecessary subnets. If you instead consolidated, your node will run much lighter with less contention and if moreover everyone does this your attestation will get earlier and safer into blocks.

**jgm** 11:30
Agree, but once you have >2048 validators then it wouldn't make much difference.

**potuz** 11:30
yes, you can' t have effective balance changes being immediate, that's why we churn both in deposits and exits.

**jgm** 11:31
We can't have major changes (to or from 0), but we can we have partial changes?  Or does that upset shuffling too much (although if that were the case, could they only change on epoch boundaries to avoid the issue).

**potuz** 11:31
right for the running node, but not for the attestations making it on-chain. If you send just a few already aggregated messages those attestations are much more likely to be included than single bit attestations floating around after a reorg

**potuz** 11:32
They only change on epoch boundary, but still we churn them.

**jgm** 11:33
What do you mean by "already aggregated"?  I didn't think that we were allowing validators to aggregate attestations themselves (although I'd be very happy if that were to change, but get that it would require additional work with the signature).

**potuz** 11:34
I meant that if you hold say 2048*N keys, you will be sedning N messages instead of 2048*N such messages. Those "big bit"  attestations are much more likely to be included than single bit ones

**potuz** 11:35
ahhh crap, discord italizized everything between the \dot = \* signs

**jgm** 11:36
But they're both single-bit attestations, no?  They just have more weight due to the balance behind the validator.

And thinking about it, isn't it a worry that an aggregate with the correct vote could be not included, whereas a partially incorrect vote could, due to the incorrect aggregate having more weight and so being worth more overall?

**potuz** 11:38
yeah they are both single bit... but still it' s more valuable for me to include the big one than a single (small) bit one (unless I can aggregate it)

**potuz** 11:39
I didn' t get the issue of the weights here, attestations are only worth for the proposer when they are right

**jgm** 11:50
Say you had one aggregate with 128 correct (head, target) votes, but the validators are all 32 ETH validators.  And you have another aggregate with 3 partially correct (incorrect head, correct target) votes but with each validator being a 2048ETH validator.  The second aggregate is worth more to the proposer than the first, but doesn't have any correct head votes.

**potuz** 11:53
well, yeah but rewards are actually compatible here, the second one is more valuable for the network as well to be included, since it helps to justify the target.

**jgm** 11:56
In the extreme, though, we could end up with minimal (or 0) correct head votes due to this.  This isn't a concern?

**potuz** 11:58
I don't think it is, if attestations fit today, they'll continue fitting on Max EB. Bad inclusion happens always when there is a mandatory "bad" head vote since it happens on inclusion distance > 1. I get your point that LMD can be affected by this, but I don't think this is really an issue.

**potuz** 11:59
Forkchoice is still off-chain and validators will count attestations even if not included.

**m.kalinin** 19:10
I guess it depends on many things. Lido is saying that they will be submitting several hundred withdraw requests every 24 hrs. And operators likely will submit them in batches


### 2024-04-16

**langers** 10:28
Hey everyone, here are some perspectives from Rocket Pool.

**Will the Rocket Pool protocol use MaxEB to consolidate validators?**
- Each validator in Rocket Pool has its own withdrawal credential smart contract
- We would not be able to consolidate our validators using the consolidation feature
- We will use 0x02 validators in our next release
- But for our current node operators to take advantage, they will have to exit and reenter
- Rocket Pool has a median node to validator count of 2 so we wouldn't make much difference anyway
- There will be an incentive for large operators to migrate and consolidate but we would expect them to do it gradually

**Would the Rocket Pool protocol use the partial withdrawal feature?**
- It is unlikely the Rocket Pool protocol would use the partial withdrawal feature directly
- We leave it up to node operators to decide when and how to withdraw funds
- The protocol currently redeposits rewards for compounding - MaxEB makes this much more efficient

**How often will Rocket Pool node operators use the partial withdrawal feature?**
- This is hard to tell - I am trying to calculate a proxy metric from how often they withdraw now
- But the game changes with auto-compounding 
- It is likely that some node operators withdraw rewards for tax but many operators would prefer the compounding effect
- I hope to get some empirical data but failing that we can run a poll on our forum
- From a MaxEB perspective, Rocket Pool == a bunch of solo stakers

I am in contact with a few staking pools. If it is helpful I can create a group (probs Telegram) to aid the conversation.


### 2024-04-17

**eawosika** 02:46
1. I think <@755590043632140352> does a better job of describing what I had in mind by "operational complexity of managing so many keys". Having to sign multiple attestations, participate in multiple committees, and send multiple messages, because you happen to run a large number of validators doesn’t seem ideal. At least, I'd assume any operations manager wants to reduce redundancy to a large extent (and validator consolidation helps cut down significantly on redundancy for node operators).

2. Fair point on the appeal of autocompounding for solo stakers. After writing the article, I started to see autocompounding for solo stakers as more of a "nice- to-have" and not EIP-7251's killer feature. Like <@755590043632140352> mentioned, the key objective to reduce the validator set (it's nearing 1M validators based on a post I saw from <@731289513942450317> recently). But it's also not that disadvantageous for solo stakers imo, so it doesn't hurt if a small fraction of solo stakers (especially wealthier solo stakers) consolidate for that reason.

<@755590043632140352> is more familiar with the validator set contraction effort, but IIRC EIP-7251 is the lesser of three "evils" (validator consolidation, validator set capping, and validator set rotation). Changing rewards formula as a way of disincentivizing growth in validator set has also been floated in the past, but the pushback against modifying the issuance curve (which was proposed for a different reason) is evidence that it won't really work out smoothly.

**eawosika** 03:03
<@755590043632140352> I know there's some work on making sure two validators that share the same withdrawal address can be consolidated if an EL transaction signed by the withdrawal address makes it to the Beacon Chain. Is there a parallel effort to have _two_ withdrawal addresses (one for source validator and one for target validator) jointly sign a consolidation object--so two validators that don't same share the same withdrawal credentials can be consolidated?

I'm assuming this might increase the scope of EIP-7251 (and that scope is large already), but is there a possibility the feature is included in another fork? That might allow RocketPool validators consolidate, for example.

**eawosika** 03:05
A poll (in the absence of empirical data) sounds great. <@755590043632140352> had concerns about making the decision to include partial withdrawals based on gut feelings alone. But if the biggest staking pools (e.g., Lido, RocketPool, etc.) ran polls and asked community members to engage, that should provide some evidence as to whether node operators consider the feature useful or not.

**jgm** 05:43
Are there notes from the last breakout session (#6) anywhere I can look at?

**potuz** 09:43
There is no effort in this direction afaik. I for one, would be a user of such system if available

**m.kalinin** 12:46
i don't know if anyone took notes, but here is the recording: https://www.youtube.com/watch?v=J1i3WtLE-6o

**philngo** 13:11
I have rough notes that I took, wanted to double check with some people before posting for accuracy, but here it is: https://hackmd.io/@philknows/Hywht12eR


### 2024-04-18

**potuz** 22:00
Am I tripping or at some point in the early Max EB specs there was an uint8 for the `slashed` field of the Validator and flags to check if the validator was a proposer slashed or attester slashed?

**potuz** 22:45
Perhaps <@688748669268132001> knows?


### 2024-04-19

**dapplion** 00:31
It was briefly a uin8 with packed bits during an earlier iteration of maxeb that needed to separate the tracking of proposer slashing / attester slashing

**potuz** 00:40
ahhh THANK YOU, I am indeed not going crazy

**potuz** 00:40
cc <@399309815517544451>


### 2024-07-02

**robocopsgonemad** 13:58
has anyone heard of any projects to use MaxEB for DIY communal staking?

i.e. lets say i have friends with <32 eth, and they trust someone already running a 32E validator. I would think that it would be trivial to setup a series of contracts to maintain and control each contributors stake and profits.


### 2024-10-23

**lucassaldanhaconsensys** 21:10
Not only that! They can have their smart contract have the functionality to trigger partial withdrawals up to the balance that they put in. So potentially they can get in/out at anytime 🙂


### 2024-10-24

**robocopsgonemad** 12:49
adds to list of "solidity i'll never write"..... 😦


### 2024-11-01

**nixo.eth** 02:48
with the current 7251 spec, will there be a period of downtime for source validators during the consolidation request to a target validator?

**m.kalinin** 05:03
Yes, this period is equal to the `MIN_WITHDRAWABILITY_DELAY` (~27hrs), after that the source' balance is move to the target and becomes active again

**nixo.eth** 05:03
no penalities, right? just not earning rewards?

**m.kalinin** 05:04
yes, exactly

**nixo.eth** 05:04
thank you!

**m.kalinin** 05:04
you're welcome!


### 2026-01-21

**nicks11** 18:02
hi all, I'm the cofounder of NodeSet, a staking company that distributes depositor assets noncustodially to independent home stakers all over the world. We currently operate a vault on StakeWise.

I've been chatting with Nixo on and off about the staking queue mechanics. Excited to see both EIP 8061 and 8080! 

I'm curious as to the reason why the EIPs are limited to addressing the exit queue/consolidation queues only? Why not consider increasing the entry queue throughput? 

Are there still concerns around validator set security or putting upward pressure on validator count (and the P2P layer) if people are running a lot of 0x1 validators? Or, is this simply an effort to reduce EIP scope? 

Thanks for any and all insights!


### 2026-02-26

**.paulharris** 03:57
We had placed limitations on entry queue a while ago due to the constantly increasing demand, and a potential issue with the state growing for ever, so restricting the entry queue was in part to make sure the state can't grow too quickly. 
Also was a driver for maxEB, but unfortunately maxEB is largely not used still and we still have a huge changeover of validator keys.
Fragmentation of the validator set is something like 50%, so i think before we were to address the entry queue rate, we'd have to revisit what the key reasons that we restricted that are, and implement some of the potential solutions to the validator set fragmentation / size.
validator set is a source of pain in epoch transition etc, so theres not really 'easy' unlocks that im aware of currently, and certainly any changes in that area would need to be well thought out.


### 2026-04-10

**nicks11** 20:11
thx for feedback Paul

**nicks11** 20:11
its nice to see accumulator adoption rising substantively

