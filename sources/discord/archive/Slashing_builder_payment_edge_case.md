# #Slashing_builder_payment_edge_case

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-07

**jtraglia** 19:12
Hey <@1557217203034521660> thanks for reporting this, I believe this is a valid issue! I've just created this PR (https://github.com/ethereum/consensus-specs/pull/5719) which I believe fixes it. Curious to hear what <@755590043632140352>, <@586161934425128960>, and others think about it.

**potuz** 20:22
I did post how you don't get around this right after the message, can you explain me how this attack works? I read it while still asleep this morning and replied, perhaps I missunderstood something?

**potuz** 20:26
Oh I think you used different parameters in your description? you are including the bid in the same block where the slashing is included

**potuz** 20:29
in this case if this block becomes canonical AND the builder does not reveal, then we didn't clear the pending payment in the processing of the slashing and there won't be any other process of the slashing because the  proposer is already slashed

**potuz** 20:29
so the proposer does not even need to reveal any equivocation at all

**potuz** 20:32
I don't understand still the issue though

**potuz** 20:33
I think I covered the case originally posted where the bid and the slashing are in different blocks, in your own description though when processing the proposer slashing that happens on operations we will clear any pending payments

**jtraglia** 20:34
Yeah the bid & self-slashing are both in B. The proposer still has to equivocate though. If B were the only block, the builder would reveal for B and its payload would be included, so nothing is lost. The trick is to also sign A with the same bid and try to only show it to the builder, who reveals for A, but the rest of the network accepts B. If the builder waits for N% of the network to attest before revealing, this doesn't really work. It's a bit of a foot gun though and I think we should fix it.

**potuz** 20:36
I replied to your issue

**jtraglia** 20:36
In the past, you said something along the lines of the builder should reveal the payload asap, right? If they did that, this attack could abuse that.

**potuz** 20:36
I don't understand the issue, can you describe the steps to exploit this?

**potuz** 20:37
I analized these cases: A and B are equivocations. A contains the slashing and the bid and is canonicel, no problem. A contains the slashing and the bid and is not canonical, no problem. A contains the slashing and B the bid, also no problem

**potuz** 20:37
so which one is the issue?

**jtraglia** 20:39
* At its slot, the proposer gets a signed bid from a builder.
* It signs two blocks, A and B, both carrying that same bid.
* In B, it also includes an attester slashing of itself, built from two conflicting attestations it signs.
* It sends A only to the builder, and B to everyone else.
* The builder sees A as the head and reveals its payload for A.
* The attesters vote for B, so B becomes canonical but has no payload.
* B still records the builder's payment, which is paid once B has enough votes.
* The A/B proof can't cancel the payment, because the proposer is already slashed on B's chain.
* The builder pays the proposer's fee recipient for a block without its payload.

**jtraglia** 20:40
The safest thing to do is to evict all payments for any slashed validator.

**jtraglia** 20:41
Which happens to also be the easiest thing to do.

**jtraglia** 20:41
<@586161934425128960> said this fixed another issue, but I didn't fully understand it.

**potuz** 20:41
oh so it's not about a proposer_slashing but about being slashed by something else! crap

**jtraglia** 20:42
Yep it's a very good finding & I'm surprised we didn't notice this earlier 🤦‍♂️

**jtraglia** 20:42
A bit difficult to pull off (needing to slash yourself) but still.

**jtraglia** 20:42
If the builder reward is large enough, it could be worth it.

**potuz** 20:42
yeah this can't happen only with proposer slashings, which is what threw me off

**potuz** 20:43
and indeed <@1557217203034521660> explicitly mentions attester slashings

**potuz** 20:43
yeah and the fix is fine, to move it to slash validator it would work.

**potuz** 20:43
and cover both cases

**jtraglia** 23:25
Hey <@1557217203034521660> please retroactively submit this issue to the [bug bounty program](https://ethereum.org/bug-bounty/) and DM me an etherscan link to the submission transaction. I would consider this to be a low severity vulnerability which is eligible for a reward! I appreciate that you shared this here in a concise/readable way, thanks! And no need to share a proof-of-concept; your explanation was sufficient 🙂

**potuz** 23:37
➕

**potuz** 23:37
There may be more edge cases from self slashing in the same block actually

**potuz** 23:38
<@592004585506340885> do we have tests where the proposer sends both an attester slashing AND a proposer slashing at the same time for the block?

**blueiridium.** 23:55
Thank you!


### 2026-10-08

**jtraglia** 00:15
I don't see any. So I just made this PR with a couple:
* https://github.com/ethereum/consensus-specs/pull/5720

**potuz** 00:17
I wonder what other edge cases can there be most likely with balances and very minor with forkchoice I guess

**nflaig** 01:05
as we discussed earlier, the report is valid, and I think your fix is the simplest way to solve this and looks correct to me, didn't find anything wrong with it or unwanted side effects

**nflaig** 01:09
<@1557217203034521660> did you by chance use lodestar in your five-node network?

**potuz** 01:11
BTW, I wonder not only about STF that the tests will cover but block production, I added a unit test to check that Prysm will actually not produce such a block with both slashings.

**nflaig** 01:12
so you are saying we should add spec tests for block production?

**potuz** 01:13
And there's a few more edge cases that came for this when proposing: actually Prysm has a bug here, if there's a slashing in the pool for a validator that will withdraw, when we miss the cache we will produce an invalid payload I believe

**potuz** 01:13
no, but saying that these types of bugs are tricky cause spectests won't cover them even when we add the cases

**nflaig** 01:23
now I am paranoid, having AI scan our code for bunch of stuff, there definitely been a lot of bugs in the past were client reject their own blocks

**blueiridium.** 01:23
No I used lighthouse and geth

**nflaig** 01:24
https://github.com/ChainSafe/lodestar/pull/10300 I have a branch with Justin's PR implemented, passing the new spec test of that PR

**potuz** 01:24
I found a few bugs on Prysm already due to this, they are unrelated but they are all in the form of "what happens if two slashings come in for the same validator"? All in minor places. One funny one is the rewards API that processes slashings in the wrong order

**potuz** 01:26
Block production is what I'm covering the most cause a slashing can poisson the pool of the whole fleet

**potuz** 01:26
so it's more important than STF for liveness

**potuz** 01:27
But it seems we're clear

**nflaig** 01:29
having stale data in the pool and not re-validating all or most conditions is problematic, eg. https://github.com/ChainSafe/lodestar/pull/10217 (also reported by <@1557217203034521660>)

**nflaig** 01:30
I believe prysm is fine, you always re-validate signatures which imo is bad perf wise but least error prone

**nflaig** 01:37
`nflaig/lodestar:clear-builder-payments-on-slash` in case you can easily swap out lighthouse with lodestar

**blueiridium.** 01:50
Ill give it a try now but it might take me some time.

**blueiridium.** 04:16
<@586161934425128960> I tested nflaig/lodestar:clear-builder-payments-on-slash with the 5 node test. The builder saw A first; the honest validators saw the self-slashing B first, and B finalized without a payload. B carried a positive 0.101 ETH bid, but all five Lodestar nodes cleared its pending payment, and no corresponding withdrawal occurred at settlement. Your fix prevented the payment-loss path.

**nflaig** 08:00
<@592004585506340885> this requires a spec release, do we aim to have it in hoodi releases? we probably should

**potuz** 09:31
We were bitten so many times by bugs like this

**jtraglia** 11:14
Yes. I would like to wait until Monday if possible. But we can make a release sooner if necessary. cc <@&1417820113981145228>

**nflaig** 11:17
we wanna cut an rc for hoodi tomorrow

**jtraglia** 12:05
Okay. We will make a release today.

**nflaig** 12:05
need all focil devnet stuff too?

**jtraglia** 12:05
Nah, just going to keep what's in there currently. 8015+8365, no 8198.

**jtraglia** 12:06
We can make another release next week if we decide to include 8198.

**jtraglia** 12:08
Releases are cheap/easy these days 🙂

**jtraglia** 12:46
Hey <@654267572107083777> could you review the PR?
https://github.com/ethereum/consensus-specs/pull/5719

**jtraglia** 12:46
(haha I'm loving the whip reaction <@586161934425128960>)

**tersec** 12:49
looking

**jih2nn** 12:55
I want Heze releases not tied to Gloas ones. I have some other changes in mind so I want Heze releases have its own cadence.

**tersec** 12:58
typically, as one hardfork nears/reaches shipping, what drives the releases is the next hardfork, so...

**tersec** 12:59
but I will specifically say I do _not_ want a special set of "FOCIL" spec releases, insofar as they become a distinct set of things to download and run which have to be reconciled with the "Gloas" ones. There's one set of consensus specs

**tersec** 12:59
And Nimbus targets that

**tersec** 13:00
Also consider that we still run all the Altair, Bellatrix, etc etc tests too. There's nothing special about Heze (there's no separate "FOCIL" anymore)

**jih2nn** 13:06
There are people already working on Heze. focil-devnet having to wait for Glamsterdam release will slow it down.

**tersec** 13:06
The point is there's no "Glamsterdam release" or "Heze release"

**jih2nn** 13:06
Why you do not want a release for focil-devnet when Nimbus doesn't even have Heze implementation?

**tersec** 13:06
there's just a consensus-specs release

**tersec** 13:07
Incidentally, Nimbus has been passing all Heze test vectors for a while now, since they appeared

**tersec** 13:07
but that's not really the point, it's that there's no separate "Heze" spec. There's a consensus spec

**nflaig** 13:07
be ready for fireworks on the next release

**jtraglia** 13:09
<@654267572107083777> so what do you think about that PR? 😅

**jtraglia** 13:09
Remember what thread we're in lol

**jtraglia** 13:09
And maybe move this heze stuff elsewhere.

**jih2nn** 13:09
I meant a release that will be a target for a specific focil-devnet. I'm kinda speechless about this lol.

**jtraglia** 13:11
I would appreciate eyes on this from <@&836981489430036500> & <@&595683849225240704> too. Currently, my plan is to merge this PR and make a release if the Hoodi Glamsterdam upgrade is scheduled at ACDE here in a bit.

**tersec** 14:14
LGTM


### 2026-10-09

**pawandhananjay** 00:58
LGTM as well

