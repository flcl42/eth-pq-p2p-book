# #4844-testing

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2022-10-18

**protolambda** 18:41
This is a new channel for EIP-4844 testing. Client test discussion is welcome, spec issues should be discussed in <#595701195843174434> to loop in everyone on the Telegram bridge.

**jessepollak** 19:05
❤️‍🔥  excited to build with everyone

**protolambda** 19:34
https://t.me/+nGDpaLk5QY40MmMx new 4844 testing telegram channel. (bridge to discord is being deployed. You can join, but people on discord may miss your message until it's fully set up)


### 2022-10-19

**paulj** 00:18
bridge is ready

**bridge-bot** 00:21
<timbeiko> 🎉!

**__flcl** 13:32
I remove jaeger tracing and the entire local network stops progressing, quite a surprise 😆

**__flcl** 13:46
I mention this cos it may be that some tracing hides an issue causing panic, saw some of it in the logs on CL side

**jessepollak** 17:23
just posted a post-devcon update on 4844 that covers all the progress and changes we made throughput the conference: https://twitter.com/jessepollak/status/1582784133121859585

**timbeiko** 19:56
Over the past few months, we've been having regular calls with the teams working on 4844 prototypes. At first it was mostly Optimism people, and then some Coinbase & Prysm folks joined, and recently Worldcoin, Paradigm and more started showing up. This seems like the right time to make the calls public so that anyone from client/research/testing teams, or otherwise contributing to 4844 can join, and everyone has access to notes/recordings 😄 ! 

We've been using 14:30-15:30 UTC on Tuesdays and will keep rolling with that. First agenda, and link to the notes from this week's call (last not public/recorded one) can be found here: https://github.com/ethereum/pm/issues/647

**kanagwa** 22:22
Hey <@973581740734050334> I wonder if you have a repo already to help contributing to the spam tooling for 4844 Blobs Txs. Will be handy pretty soon to fill the devnet with some mock data

**bridge-bot** 22:36
<timbeiko> > <timbeiko>  replying to: 
 ```@testing4844_bot wrote: 
 <gabi> Hey <@973581740734050334> I wonder if you have a repo already to help contributing to the spam tooling for 4844 Blobs Txs. Will be handy pretty soon to fill the d...```
 Might be worth looking whether this is extensible: https://github.com/MariusVanDerWijden/tx-fuzz

**kanagwa** 22:37
Thanks, I’ll take a look

**mariusvanderwijden** 23:21
I wanted to do that today but got a bit sick

**mariusvanderwijden** 23:22
You need to pull the inphi repository and replace the path in the go.mod.
Then you should be able to use the blob transaction type. Dm me if you need more help


### 2022-10-20

**booklearner** 00:57
Hey <@665236020312145930>! Am currently out of town but back next week -- happy to touch base then!

**booklearner** 00:58
This is another repository for reference, along with the tx-fuzz one shared https://github.com/Inphi/blob-utils


### 2022-10-21

**kanagwa** 22:56
Hey we were able to sync the blobscan explorer with the current devnet. Now you can explore blobs at: https://www.blobscan.com/

**kanagwa** 22:58
Would be great to hear others opinions on what data is relevant to show


### 2022-10-22

**jimmygchen** 08:13
Hey <@665236020312145930> great work on the explorer! i'm curious if it's possible to read the blob data from the explorer yet?

**jimmygchen** 08:40
<@665236020312145930> I just noticed there's PR in the tx-fuzz repo re 4844 support  in case you're interested https://github.com/MariusVanDerWijden/tx-fuzz/pull/7


### 2022-10-23

**mbrain** 06:36
It isn't clear to me how 4844 will interact with the Builder API. The Builder specs are fork versioned and currently reference e.g. Bellatrix.ExecutionPayload. The ExecutionPayload includes an additional field (excess_data_gas) in 4844. Seems like we will need to update the Builder specs.

**kanagwa** 21:24
Thanks, yes you can view the blob data as hex, utf8 string and base64 image

**kanagwa** 21:24
Awesome, good timing


### 2022-10-24

**jimmygchen** 01:12
Ah! didn't realise some of the text are clickable. I am able to see to the blob data via block > transaction hash > blob data hash. Thanks 🙂

**bridge-bot** 15:49
<timbeiko> Friendly reminder about our 4844 implementers' call tomorrow 14:30 UTC 😁 https://github.com/ethereum/pm/issues/647

Will share a zoom link here shortly before starting!


### 2022-10-25

**mariusvanderwijden** 10:50
Can anyone send me a (bigger) amount of testnet eth on the 4844 testnet: 0xb02A2EdA1b317FBd16760128836B0Ac59B560e9D thanks!

**mariusvanderwijden** 10:51
Ah wait there are two testnets?

**bridge-bot** 10:53
<flcl42> Yeah, https://hackmd.io/@inphi/SJMXL1P6c https://hackmd.io/@inphi/SJKLtgJXs

**timbeiko** 14:09
4844 Implementers' call in 20 minutes 😄 
Agenda: https://github.com/ethereum/pm/issues/647
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**pmckelvy** 15:37
+1 .... im not sure the devnet2 faucet is working bc it gave me an error when i made my first request and now im getting a 24hr rate limit...

**inphi** 15:39
Devnet 2 is borked right now. Should be online again sometime this week.

**jessepollak** 15:41
Thanks everyone for attending. Full notes are here: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#.

**Overall goal by next week is to have all the spec PRs merged and to align on a scope for Devnet 3.**

Specific action items:

[Ansgar] Set minimum fee to 1 wei, open new PR to discuss what constant should be, merge the existing PR request
[Ansgar / Dankrad] Open new PR to let the point evaluation precompile output the modulus
[Tim] Confirm +1 to Terrence on and coupling blocks and blobs and the reduction to 18 days
[Tim] Bring up Rebase EIP-4844 on Capella on CL call next week
[Tim] Figure out offline how to best get Rust and Nim bindings done

Feel free to ask questions

**terencechain** 15:49
woah! those are amazing notes. Thanks <@561275259454619659> !

**timbeiko** 18:32
Just uploaded the recording for today's call: https://youtu.be/hAa1b4m7tsI

**timbeiko** 18:35
And created the agenda for next week: https://github.com/ethereum/pm/issues/650


### 2022-10-26

**terencechain** 14:53
I haven't been following the latest beacon-api proposal for retrieving blobs. I think the latest proposal is to use `beacon_root` or `beacon_slot` to retrieve blobs. How about `execution_block_hash`? Would that be useful to others?

**bridge-bot** 14:54
<realbigsean> Me and pawan were actually just talking about this, if you don’t need to sign the blobs then the beacon apu could be unchanged

**realbigsean** 20:28
Regarding whether to sign blobs in gossip -  from the call it sounded like one reason to still sign blobs is to avoid making `validate_blobs_sidecar` (validating commitments against blobs using the kzg proof) a gossip condition. 

Me and pawan are benchmarking with this library - https://github.com/crate-crypto/proto-danksharding-crypto - and seeing this  verification take 10-20 ms. Does this sound about right?

**inphi** 21:56
Yup, that matches the benchmarks we've done using go-kzg and c-kzg.

**inphi** 21:57
does anyone have benchmarks on single signature verification? Curious to know how that compares.

**realbigsean** 22:04
I think <@361447803194441738> is gonna benchmark blob signature verification today, and if not I'll check it out tomorrow

**timbeiko** 22:33
https://notes.ethereum.org/@timbeiko/4844-devnet-3

**timbeiko** 22:33
rough draft of a target "spec" for devnet 3

**timbeiko** 22:33
will add to the agenda for the call next week, but just wanted to gather everything that's current WIP in one place. there may be things we think are worth keeping out of scope for now, but I think that's at least the (current) scope of things being worked on


### 2022-10-27

**realbigsean** 14:50
Some benchmarking results (TD;DR very similar so I don't think we need to sign blobs):

2mb blobs
- Sig verification: ~11ms (1.5ms sig verify, 9.5 root calc)
- Kzg proof verification: ~12ms

500kb blobs
- Sig verification: ~4ms (1.5ms sig verify, 2.5 root calc)
- Kzg proof verification: ~5ms

256kb blobs
- Sig verification: ~2.6ms (1.5ms sig verify, 1.1 root calc)
- Kzg proof verification: ~3.8ms


### 2022-10-28

**mbrain** 20:34
<@159152274659082240> <@898563924440543283> so the Geth fork in the interop repo doesn't have any knowledge of the Capella fields. How do we want to move forward with 4844 as an upgrade on top of Capella?

**mbrain** 20:39
I will have to remove the Capella fields from CL for now -- to allow it to talk to geth.

**mariusvanderwijden** 20:45
wdym with capella fields?

**mariusvanderwijden** 20:46
and which cl implementation are you talking about?

**mbrain** 20:46
withdrawals in ExecutionPayload, withdrawalsRoot in ExecutionPayloadHeader

**mbrain** 20:47
I'm currently working in Lodestar which does have Capella https://github.com/ChainSafe/lodestar/commit/81c090fb7adbebd44d94511fde16391d4642af5b

**mariusvanderwijden** 20:49
I see, yeah the geth branch needs to be rebased on top of our withdrawal pr (once we get it in)

**mbrain** 20:53
Yep. Rough idea of when that could happen?

**roberto.bayardo** 20:58
I created a devnet-v3 branch for all eip-4844 repos (eip4844-interop, prym, geth + erigon).  I'd recommend checking in any "Capella rebase" work into those branches so we don't introduce breaking changes to devnet2 <@281887943579271178> .  You should also add your lodestar submodule there.  yes we'll have to add knowledge of capella fields to each.

**roberto.bayardo** 20:59
Unless <@360491619402776577> or someone from the geth team is doing it, I can add capella fields to our geth fork.   I'm already looking at Erigon.  I believe <@159152274659082240> has made good progress on prysm.  [edit: Missed Marius' response above that withdrawal PR is in progress : we can wait on that before starting w/ Capella-enabling our 4844 Geth]

**mbrain** 21:03
Depending on Marius' timeline, we might prefer a quick stub impl in our geth fork?

**mariusvanderwijden** 21:11
the code is here: https://github.com/ethereum/go-ethereum/pull/25838

**mariusvanderwijden** 21:13
I don't have the capacity to rebase, and I don't know if it makes sense to enable withdrawals for devnet3 if no other client than lodestar has withdrawals yet, but it can also work as a forcing function to get teams to finally ship withdrawals so we can start a withdrawal testnet ;)

**inphi** 21:15
Thanks Marius. We don't need full withdrawals functionality, but only enough to stub out the updated payload. <@898563924440543283> wanna take a look at rebasing Marius' branch with the eip4844 fork?

**sproul** 21:26
it’s also easier for Lighthouse if withdrawals are enabled, they’re part of our 4844 branch

**mariusvanderwijden** 21:34
Why do you guys have withdrawals and don't tell me about it 😭  We could've started a withdrawal testnet already

**sproul** 21:35
I’m not sure they work 100% yet 😅 cc <@554799849288105986>

**bridge-bot** 21:35
<parithoshj> > <parithoshj>  replying to: 
 ```@testing4844_bot wrote: 
 <MariusVanDerWijden> Why do you guys have withdrawals and don't tell me about it 😭  We could've started a withdrawal testnet already```
 shandong re-genesis?

**bridge-bot** 21:35
<parithoshj> wait, geth isnt even in shandong - pfft marius

**mariusvanderwijden** 21:36
we have a branch for shangdong

**mariusvanderwijden** 21:36
I thought you set up some nodes for us?

**bridge-bot** 21:36
<parithoshj> I did, but then got rid of it cause of peering issues with ethereumjs 😅

**bridge-bot** 21:37
<parithoshj> issue here: https://github.com/ethereumjs/ethereumjs-monorepo/issues/2357

**roberto.bayardo** 21:47
yes exactly, and yes will take a look!

**ethdreamer** 22:12
Hold on there cowboy lol we're still implementing

**ethdreamer** 22:12
In fact I'm not sure withdrawals is fully spec'd yet..
https://discord.com/channels/595666850260713488/748530848470663208/1035619064397168750

**inphi** 22:19
the updated withdrawal payload spec is all we need right now. which i believe is finalized.

**inphi** 22:21
lmao is that what we're calling the shanghai testnet?

**realbigsean** 23:54
we have the consensus types, not the block/state processing logic

**realbigsean** 23:55
replied to the wrong thread - i think mark is aware of our progress lmao


### 2022-10-29

**potuz** 09:10
I don't even think the consensus types are fully specd either

**bridge-bot** 13:58
<terencechain> We can just use the latest release

**bridge-bot** 13:58
<terencechain> No point in waiting imo

**roberto.bayardo** 23:30
<@159152274659082240> <@360491619402776577> hit a bit of a speed-bump with the rlp decoder when including both the new Capella and EIP-4844 header fields into our types. I have a simple reproduction of the bug I am encountering here. I don't think it should be too hard to fix and can take a look during the week if a fix is not already known.
https://github.com/ethereum/go-ethereum/issues/26069


### 2022-10-30

**inphi** 17:00
Nil optional fields that precede non-nil fields need to be included in the rlp encoding. Otherwise, the decoder cannot know which fields to skip as that info isn't in the codec.

This shouldn't be a problem post-fork because the "optional" capella and 4844 headers must be included anyways. So I'm not sure this is a bug per se, just a known limitation with using rlp for optional fields.

**roberto.bayardo** 17:19
Ah, so perhaps the encoder should be returning the error too?

**inphi** 17:25
yup, it should!

**roberto.bayardo** 17:27
ok will update the issue, but won't worry about it, and just make sure the test cases either specify both or neither (Our blob tests were failing I guess because the withdrawal field wasn't getting set)


### 2022-11-01

**jimmygchen** 07:51
hi, I have newbie question - what does the tx `to` address mean in the context of a blob transaction?

**mariusvanderwijden** 08:00
A blob transaction can trigger evm execution, so it's exactly the same as the to field for every other transaction type

**jimmygchen** 08:02
Thanks Marius. In the case where it doesn't trigger an evm execution, does the value simply get ignored?

**mariusvanderwijden** 08:10
No, it will send the 'value' to this address, if there's no value attached, nothing happens, just like a normal zero send

**jimmygchen** 08:11
I see, thanks!

**timbeiko** 13:22
**4844 Implementers' Call in ~1h (14:30 UTC)**
Agenda: https://github.com/ethereum/pm/issues/650
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09
Notes from prev calls: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

Not livestreamed, but will be recorded and uploaded to YT later today.

**inphi** 14:35
I'm not going to be able to attend the community call.
Missed a flight and got rebooked on another for 10:30 Eastern 😠 
My current status: Implementing the Capella rebase (https://github.com/ethereum/consensus-specs/pull/3052) for prysm. Capella isn't fully implemented in prysm and there's some missing functionality needed for the rebase. So I'm implementing them myself, which is taking a bit of time. I'll be done by EOD tomorrow.
Next step for me is to merge the changes to Terence's 4844 branch.
A note: Very nice to see some 4844 stuff (https://github.com/prysmaticlabs/prysm/pull/11596) upstreamed to prysm.

**kanagwa** 15:29
Hey <@159152274659082240> I wonder if you got a chance to debug what was the issue with devnet 2

**kanagwa** 15:31
Do you think it make sense to keep track of the issue for devnet 3?

**jimmygchen** 15:55
<@665236020312145930> what was the size of the blob that you used to test on devnet 2? wonder if we could reproduce it locally

**jessepollak** 17:10
Hi all - thanks for attending the implementers call today. 

**Action items**

- <@552133098075193354> Follow up on whitelisting the external links in the EIP4844 specification
- @adietrichs Merge the PR that returns the modulus from the precompile
- @adietrichs Add spec update 4844 for specifying that blobs must only be announced
- <@552133098075193354>  Discuss engine API PR with Mikhail / Matt to see if they have any objections
- <@862973562243252234> Confirm with Romana that crypto interfaces changes can be implemented in c-kzg
- <@203220829473996800> Merge the consensus spec PR related to fee market change
- <@607055410104500244> Connect Poan to Dankrad/Romana to work on Rust bindings for c-kzg

Full notes here: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#. Please feel free to ask any questions here!

**timbeiko** 17:22
And the recording 🙂 https://youtu.be/sNXSAhBHg9Q

**inphi** 21:36
Caught up on the recording. Thanks to everyone that participated.

Re Capella on 4844: We should work towards the Capella rebase PR for devnet-3 rather than wait for Danny's changes to the capella beacon state. At least, assuming we don't the the beacon state updates aren't decided on Thursday's consensus call. This is so devnet-3 implementooors have a spec they can work towards today. (Or could we disable 4844 pyspec tests in the PR and merge it in, so Ryan's PR can be merged later without CI? <@415109946682769408>)
From the pov of a devnet-3 implementooor, Danny's proposed changes to the beacon state are minimal because we'll be stubbing out all withdrawals functionality. Even if we later decide to use the updated beacon state for devnet-3, it shouldn't be difficult for implementooors to make changes.
The whole reason why we want devnet-3 to include Capella is so clients can easily implement 4844 on top of the current work on capella.

**inphi** 21:38
Hey Inphi2946 I wonder if you got a

**terencechain** 21:54
The issue is current capella spec is highly unstable with the following two prs in flux:
https://github.com/ethereum/consensus-specs/pull/3068
https://github.com/ethereum/consensus-specs/pull/3042

Beacon state and block objects are looking different in various proposals which will lead to incorrect HTR even if we stub all the fields to emptyies or 0s. I think this thursday, we should have some clarify on which direction to go

**inphi** 21:58
The instability is manageable I think. We just need to agree on which proposal we're going with for devnet-3 as early as possible. Let's see how the Thursday consensus call goes.

**terencechain** 22:01
It's manageable, and it's just time spent cost. We don't want to spend half a day implementing a withdrawal queue to the beacon state and then rip it all out tomorrow 🙂
I'll be happy to bite the bullet if there's no strong consensus on Thursday.

**inphi** 22:02
For the devnet, we don't need a full-blown withdrawal logic. But only need to add the withdrawal_queue (and any other proposed fields) to the beacon state.

**terencechain** 22:06
Yeah but the withdrawal queue might be gone very very soon


### 2022-11-02

**potuz** 01:38
I doubt we'll reach consensus, or at least not without some people complaining. I don't really understand why do you guys need to couple withdrawals with 4844 testing. It's much easier to remove the withdrawal paths from clients that implement something that may need to be gone.

**terencechain** 01:56
My guess is some teams already have withdrawals as part of state and block. It's cleaner to rebase 4844 on top than on top of Bellatrix

**terencechain** 01:57
But it's worst to add withdrawals queue to state if you haven't that's at a risk of having them removed in a week

**realbigsean** 02:47
In lighthouse we can’t easily support “turning off a fork” in our consensus types (we can feature flag the processing logic easily though), so the following would be implemented as 3 separate forks.  

Merge -> capella 
Merge -> capella -> 4844
Merge -> 4844

Since the general consensus is that withdrawals *will* go into capella, for us, building out Merge -> 4844 looks like wasted effort.  The instability in the withdrawals spec is unfortunate but I don’t think people expected 4844 to be moving along more quickly than withdrawals.  I think we should still target building on the capella types it seems most likely we’ll go with. But if it really looks up in the air and this is a lot of trouble for other teams it will be some more work on our end but that’s ok, we will make it work

**.paulharris** 02:50
i cant see 4844 shipping pre-withdrawals, spec instability or no...

**.paulharris** 02:51
with all the trips etc i'm only really starting on capella now, but i'd expect that 4844 either gets built on that or somehow we have a dev flag until we know where it lives

**.paulharris** 02:52
would be nice to just call it `deneb` or something

**.paulharris** 02:53
guessing at some time soon we need to decide if it's in capella or not though

**hsiaowei** 04:06
I think it’s not okay to disable it in this way in `dev` branch. Plus, CL clients do need it + test vectors as the sanity check before interop. I guess what you want is maintaining a `devnet-3` specific branch? Spec can do it, but I hope we can reduce the complexity of versioning. e.g., there will be 4844 and non-4844 spec test vectors simultaneously and CL clients may be more confused.

**hsiaowei** 04:07
Beyond 4844, I think [withdrawal, 4844] probably won’t be the last feature set that clients will work on in parallel, so it is worth considering the in-parallel patches (multiple separate forks of the same parent fork) style design for the long term.

**.paulharris** 04:11
it's a fair point that they need to be worked on in parallel, we're basically in a similar boat to lighthouse where we would have to do a little trickery at the moment to make something work - feature toggle or similar, the infrastructure for forks doesn't really lend itself well to this kind of development, at least our model doesn't...

**potuz** 08:32
It's the same for us. My point is not to make a different fork but that I'm more likely to revert the capella PRs that went into prysm than to continue implementing the current specification for the sake of 4844 testing

**tersec** 09:00
Agree.

Nimbus isn't participating yet in 4844 testing, but definitely will not do so with a 4844 being part of merge, as far as I understand the relative likelihoods of 4844 and withdrawals (already-capella) being included. That is to say, I'm operating on the assumption/belief that withdrawals _will_ be in Capella, while there's a strong push for 4844, but it's still a bit uncertain.

**tersec** 09:01
Our approach is to broadly treat 4844 as part of Capella, and since it's not actually part of Capella, yet, it's not in scope for testing, yet

**paulhauner** 09:28
It’s definitely something we’ve considered but implementing it generically in a strongly typed language whilst with decent compile-time guarantees isn’t trivial. For example, trying to describe to a compiler that fork C can exist without fork B, but fork D needs B but not C can get a bit out of hand.

Once we know that we should be working on two forks in parallel then we can easily make that work. However, if we think we’re doing them in series and we can keep the code simpler by not adding toggling, then we’ll do that.

I think the problem here is that we don’t have the direction we need in order to work efficiently; we’re trying to save time but then making the wrong call which costs us more time. I’m not blaming anyone for it, I think it’s just a significant (and well known) problem with how we’re all positioned for withdrawals and 4844.

**roberto.bayardo** 14:01
4844 is a complex change, so one goal is to minimize any rebase pain if it does get approved for Shanghai/Capella.   This is why I favor implementing on top of the withdrawal changes rather than in parallel.

**roberto.bayardo** 14:06
...and hoping we get some clarity around withdrawal queue issue during the call tomorrow.


### 2022-11-03

**jessepollak** 16:39
given it looks like we're convering to the queueless withdrawals approach (https://hackmd.io/@benjaminion/SkCPPHZHs), is that what we should point our nose towards in terms of rebasing on top of capella for devnet-3?

cc <@363800010518822915> <@898563924440543283>

**terencechain** 16:40
Correct. The withdrawal pr in the consensus spec should be merged in the next 2 days so we can rebase on top of that 🙂

**jessepollak** 16:48
awesome, glad we have clarity

**__flcl** 17:21
EL should have Shanghai too, right?

**terencechain** 17:29
Yeah. And this: https://github.com/ethereum/execution-apis/pull/197

**potuz** 22:39
<@561275259454619659> prysm develop already contains all the Capella structures, we need to change some names, but that should be fine for your testing I suppose, you can just mock all validators to have 31ETH and not be exited

**potuz** 22:39
Or simply not use any Capella code

**terencechain** 22:43
TLDR: prysm can support 4844 on top of capella or not-capella. It should be simple to support one of two. We should finalize the devnet3 scope 🔜

**jessepollak** 23:12
<@159152274659082240> would you mind updating your Capella rebase spec change (https://github.com/ethereum/consensus-specs/pull/3052) to mirror the latest structures from the consensus call?

Once we have that, we can lock that in as included in devnet3 scope. once that's confirmed, i believe we will have a fully finalized spec, which we can review and confirm at the implementers call on Tuesday.

https://notes.ethereum.org/@timbeiko/4844-devnet-3


### 2022-11-04

**paulhauner** 00:43
<@607055410104500244> made a good point that neither he or I have noticed any works on the builder API to support 4844 yet. I'm wondering if there's anyone taking on that effort, yet? Perhaps we missed it.

Getting the builders involved as soon as reasonably possible seems like a good idea, given past experiences. We are happy to contribute to this, but we have our hands full with client development and wouldn't be able to start until that cools down a bit.

**terencechain** 00:56
This is certainly a good point, and we should start as early as possible to prevent last min scramble.
I'm hoping for minimal CL client changes. Probably the only invasive change is `submitBlindBlock` v2 will include `blobs_sidecar` in the response 
For the relayer side, there's more work, they probably want to verify blobs, the commitments, and the version hashes are valid. Those will be coming from the builders 

cc <@388610194608750595>

**metachris_** 08:10
Thanks for the heads-up. Will make an update to builder specs (adding submitBlindBlockV2 - seems we can't reuse the v1 API because adding/changing fields breaks the SSZ encoding, and also mev-boost rejects payloads with unknown fields, thus older mev-boost versions would break when doing that call with new fields.).

Created an issue in the mev-boost repo to track this: https://github.com/flashbots/mev-boost/issues/392

**stefanbratanov** 09:27
Shouldn't there be v2 which will be the Capella change only (withdrawals in the header and the payload)  and then v3 4844 on top?

**ajsutton** 09:33
We typically haven’t added a new version for each hard for. There’s a header added when using SSZ to indicate which hard fork the data is from which allows it to be parsed. That matches the json representation which has a metadata field to indicate which milestone is in use.

**metachris_** 09:36
I see. I wonder how that works with the current SSZ encodings, also pinging <@144468805697929216> here... I don't think the current types respect that header when doing the SSZ encoding/decoding. 

Also, mev-boost disallows unknown fields in the JSON payloads, so sending a signed-blinded-beacon-block with a new field would be rejected, and the slot would be missed because the payload isn't even forwarded to the relays. Maybe this is too strict and should be loosened (was added after the first audit to prevent resource exhaustion attack vectors).

**ajsutton** 09:37
You would need to add support for the new hard fork which would make those fields not unknown anymore.

**metachris_** 09:37
yes, but users running older mev-boost versions wouldn't be able to complete the getPayload call (meaning they'd miss the slot)

**ajsutton** 09:38
And we’ve gone through bellatrix with this approach fine without needing to add a new version of apis.

**ajsutton** 09:38
I wouldn’t expect they would be able to anyway given it wouldn’t parse the block right.

**metachris_** 09:42
Hmmm, yeah right, if the builders/relays return the new payloads that would break the mev-boost flow too 🤔 

How to best approach this... if this is rolled out without a new API version, all mev-boost users (80% of all proposers) would need to upgrade to a new mev-boost version that at least is more liberal with unknown fields, otherwise they are guaranteed to miss their slots.

**metachris_** 09:50
maybe a good first step would be to remove the strict JSON payload decoding requirements in mev-boost (disallowing unknown fields), which would allow the requests to pass through even if the new fields are not yet known (so these changes wouldn't strictly require a new API version): https://github.com/flashbots/mev-boost/pull/393

**metachris_** 10:18
I guess there's two options to make these changes (payload changes in Capella and EIP-4844) compatible with mev-boost:

1. allow unkown json payload fields in mev-boost (https://github.com/flashbots/mev-boost/pull/393) and have all users upgrade to at least this version of mev-boost (otherwise they might miss their slots), and/or have relays not return payloads for any lower mev-boost version to ensure proposers are not missing slots
2. create a new getPayload API version in the builder-specs for each change to the payloads

**ajsutton** 11:00
Bear in mind that all users will have to upgrade their EL and CL to support the hard fork as well. Seems pretty reasonable to also require an upgrade to MeV-boost. But if we can smoothly detect the not upgraded version and not try to build a block obviously that’s a nice feature to have


### 2022-11-07

**realbigsean** 15:16
Since transactions in the block  include blob versioned hashes, I think blob building has to be a builder responsibility. So the builder bid will need to include `blob_kzg_commitments` , and the revealed payload will have to include the blobs and kzg proof

**terencechain** 15:26
Well, the proposer no longer needs to sign over the sidecar. I think the most simple interaction is just to have the relayer broadcasts the `SignedBeaconBlockAndBlobsSidecar` and `submitBlindBlock` returns the `SignedBeaconBlockAndBlobsSidecar`

**terencechain** 15:26
What do you have in mind that the validator should do with the returned `blob_kzg_commitments` from `bid`?

**realbigsean** 15:27
Agree on this

**realbigsean** 15:27
This so that it can include it in the block and create a valid signature over the block

**realbigsean** 15:27
can't do any validation on it otherwise

**abdel2285** 15:37
Hello everyone, sorry if this is not the appropriate channel to ask this, i am joining EFP as a permisonless candidate , i got interested by EIP4844 especially data-availability sampling & (Blob space, KZG-commitments)
i read enough docs to get a clear idea about the process but i still not figure out the repos or implementations to explore in detail, check for issues and give my help
i have solid knowledge in C and C++ and whiling to learn any new language
please anyone can point me to some resources where i dive deep into the points mentioned above , thanks in advance & all the best

**realbigsean** 16:26
This would be a good place to start, it includes tracking for each client, although not sure if it's out of date https://github.com/ethereum/pm/blob/master/Breakout-Room/4844-readiness-checklist.md


### 2022-11-08

**terencechain** 00:49
ah yes, that's a subtle detail I completely missed and I dont think there's a way around it

**tbenr** 10:32
Hey, is there any discussion around the opportunity to have BlobsSidecarsByRoot V1 in p2p? which I guess is BlobsSidecarsByBlockRoot V1.
How client are dealing with (or planning to deal with) missed `SignedBeaconBlockAndBlobsSidecar`  from `beacon_block_and_blobs_sidecar`  topic?

**tbenr** 10:33
I feel like we should have it

**__flcl** 12:01
It's not planned to have block number based forks post-Shanghai, right?
Shall we use timestamps in genesis for sharding?

**__flcl** 13:29
~~Another question: we do not verify Blobs to contain elements < BLS_MODULUS, should we do it in point evaluation precompile?~~

**__flcl** 13:32
~~3. Looks like ECDSASignature's r and s in geth is four int64s with implications for encoding. For some reason I expected just plain 256 bits to be there, what do you guys think? Should it be like that or we can change it? It looks a bit weird because seems to revel details of internal implementation~~

**terencechain** 14:34
Hi <@504202741933932544> , indeed we should have it. I've opened an issue to track: https://github.com/ethereum/consensus-specs/issues/3088

**terencechain** 14:35
Question is `BlobsSidecarsByRoot` or `SignedBeaconBlockAndBlobsSidecarByRoot`, I'm leaning towards the later to avoid two calls

**jessepollak** 14:40
**4844 Implementers' Call in ~1h (15:30 UTC)**

Agenda: https://github.com/ethereum/pm/issues/655
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09
Notes from prev calls: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

Not livestreamed, but will be recorded and uploaded to YT later today.

**tbenr** 14:55
agreed, makes sense to mimic the coupled approach we have in gossip

**realbigsean** 15:22
I think the latter as well

**jessepollak** 16:49
Thanks everyone for joining the call!

**Key takeaway: we're targeting launching devnet-3 by 11/30 with support from 6 clients**

Action  items:

- [@adietrichs] Add spec update 4844 for specifying that blobs must only be announced
- [@adietrichsr] Merge the modulus PR and the throughput reduction PR
- [<@862973562243252234> / <@427491045308235776>] Discuss whether c-kzg interface should be updated to better handle asserts
- [<@159152274659082240>] Merge the PR (#3052) rebasing EIP-4844 on Capella following merge of #3068
- [<@159152274659082240>] Open and merge PRs for including withdrawals field on engine-api spec and EIP-4844
- [<@363800010518822915>] Create and merge PR clarifying replacement of beacon_block topic with beacon_block_and_blobs_sidecar topic
- [<@363800010518822915>] Open PR and drive alignment on method for retrieving blobs by root
- [<@363800010518822915>] Continue driving alignment on the range PR (#3087)/

**terencechain** 18:45
Thanks for the summary! Here is the PR for retrieving blobs by root. Feedback is welcome 😄
https://github.com/ethereum/consensus-specs/pull/3089

**terencechain** 18:55
Deprecation of `beacon_block` topic PR is here: https://github.com/ethereum/consensus-specs/pull/3090  (Thanks <@539495253418180618> )

**ralexstokes** 19:18
i couldn't make the call today but wondering what this TODO item was about for devnet-3:
> Upcoming PR to include withdrawals fields as part of the Engine API

**ralexstokes** 19:19
depending on what we are talking about, they are already there in the "v2" set of methods

**jessepollak** 19:47
cc <@159152274659082240>

**inphi** 19:52
Basically need to merge https://github.com/ethereum/execution-apis/pull/195 with https://github.com/ethereum/execution-apis/pull/197. So we have updated ExecutionPayload headers


### 2022-11-09

**timbeiko** 12:29
Recording of the call: https://youtu.be/GoUTXA9cPpA

**ralexstokes** 18:23
ok i don’t think i have enough context to know what we want here — looks like we could keep the blobs method separate and just base them off the current V2 or we make a V3 that combines it all

**inphi** 19:22
We'll be reusing the current V2 spec but it needs to be explicit in the spec.

**ralexstokes** 20:17
and we will keep the shard blob extension as a separate thing for now?

**inphi** 20:17
yup

**ralexstokes** 20:18
also, here's a suggestion on making EIP-4895 (withdrawals) an explicit dependency of 4844:

https://github.com/ethereum/EIPs/pull/5906

**inphi** 20:38
ahh perfect! Thanks for that.


### 2022-11-10

**paulhauner** 03:56
I understand that Prysm and Lodestar are ready for interop testing with EEs, are y'all using the queue or Potuz's (unmerged) PR?

**paulhauner** 03:56
cc <@&595683609080365088> <@&595681771690000403>

**terencechain** 03:57
hi <@361447803194441738> ours is based on the queueless PR (potuz's)

**sproul** 04:14
Given Potuz's PR is still in flux are we going to wait for it to merge and get regenerated spec tests before launching a devnet? This would be my preference, otherwise I think we're likely to waste a bunch of time on a broken devnet

**paulhauner** 04:18
I probably should have started this convo in <#748530848470663208>

**paulhauner** 04:18
I've moved over there.

**inphi** 05:20
Updated the eip-4844 execution api specs to include withdrawals
https://github.com/ethereum/execution-apis/pull/322.


### 2022-11-15

**timbeiko** 01:21
4844 call tomorrow, 15:30 UTC
Agenda: https://github.com/ethereum/pm/issues/663
Zoom link will be posted here shortly before!

**dapplion** 11:01
If this is not the best place to put EIP4844 Qs please re-direct me. Have clients extended their beacon API already? Didn't found any PR in ethereum/beacon-APIs for discussion

**sproul** 11:02
I don’t think we have

**dapplion** 11:03
So not able to propose post eip4844 blocks yet?

**dapplion** 11:08
From the current spec the validator client doesn't need to do anything with the blobs_sidecar so that could be omitted from the API.

**dapplion** 11:09
I recall <@291925846556540928> suggesting to sign the blobs to guard gossip against junk, which makes sense. What's the opinion on that attack vector?

**dapplion** 11:11
Also, in case of Medalla style incident with 2 weeks of non finality and two competing forks, is a full node required to store the blobs for both forks?

**sproul** 11:37
hmm now I’m less sure, I’ll pass to <@607055410104500244> who is across 4844

**dapplion** 13:08
<@363800010518822915> Have you modified the route `/eth/v1/beacon/blocks`? Currently it states

> Instructs the beacon node to broadcast a newly signed beacon block to the beacon network,
>     to be included in the beacon chain. A success response (20x) indicates that the block
>     passed gossip validation and was successfully broadcast onto the network.

To do that it needs to be aware of the block's blobs now that gossip is coupled. If the validator client won't have to do any signature over the blobs we add a new `publishBlobs` route. I haven't though about validation dependencies tho

**dapplion** 13:09
When proposing the beacon node can keep an internal cache of produced blobs to not have to send them over the validator client

**terencechain** 13:24
I have not

**timbeiko** 14:37
4844 Implementers' call in ~55m (15:30 UTC)
Agenda: https://github.com/ethereum/pm/issues/663
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**realbigsean** 14:40
We haven't made beacon API changes, we previously were signing blobs but removed them (can add it back if we decide to go this direction)

If we add `validate_blobs_sidecar` as a gossip condition, we can rely on that to make sure blobs match commitments in the block, and we can rely on the block's signature otherwise. `validate_blobs_sidecar` takes around 4ms with 256kb blobs vs a signature verification would take under 2ms if we sign over `sha2(ssz(blob))`. I think adding signing for this might be a bit of a premature optimization if we're targeting blobs around that size

**bridge-bot** 16:42
<hwwang> merged consensus-specs/pull/3089

**timbeiko** 19:11
Recording from today's call: https://youtu.be/3vWBTEJSeSY

**timbeiko** 19:12
And notes with open action items: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

**mbrain** 23:25
`is_data_available` mentions downloading the blobs sidecar. That's not necessary since the blobs sidecar is now coupled to the block, correct?

https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/beacon-chain.md#is_data_available

**mbrain** 23:26
Or I guess maybe `retrieve_blobs_sidecar` mean, retrieve it from your database, where you're expected to have persisted it earlier

**mbrain** 23:30
Yeah that's what Prysm did


### 2022-11-16

**henridf** 09:28
Is there any place that tracks the various branches/forks representing the current development head for the different repos?  If not maybe a pinned message here with the list would be helpful.

Foraging around, I've found: https://github.com/dankrad/c-kzg/commits/4844 for `c-kzg`. For geth is this the fork with the latest stuff? https://github.com/mdehoog/go-ethereum/tree/devnet-v3 
And for Prysm looks like some 4844-related commits are landing in develop, but there's also 4844 and 4844-containers 🤔

**kevaundray** 13:05
Yes for ckzg and geth forks, I’m not sure about prysm

**terencechain** 13:21
Prysm branch is here: https://github.com/prysmaticlabs/prysm/pull/11621

**terencechain** 13:22
Still WIP

**dapplion** 22:32
When having to retrieve an unknown parent of block around the eip-4844 fork, which ReqResp method should I use; beaconBlockAndBlobsSidecarByRoot or beaconBlocksByRoot?
- beaconBlockAndBlobsSidecarByRoot: If the block happens to be before the fork will clients error the request or return empty?
- beaconBlocksByRoot: If the block happens to be after the eip-4844 will this method return empty, error code, or no longer by suported?

Is the best strategy then to just try both around the fork?

**dapplion** 22:32
For `beaconBlockAndBlobsSidecarByRoot` what should happen if you request multiple roots, some of which are pre eip-4844 and some after?

**dapplion** 22:34
Why has `BeaconBlocksByRootV2` to be disabled after eip-4844 fork? If we will eventually decouple blocks and blobs makes sense to keep it. It may also unlock some optimizations that clients may want to implement


### 2022-11-17

**dapplion** 10:39
To clarify, the constants here will be part of the config and thus configurable at runtime? https://github.com/ethereum/consensus-specs/blob/11a037fd9227e29ee809c9397b09f8cc3383a8c0/specs/eip4844/p2p-interface.md#configuration
If not I think they should, specially `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS` is a critical parameter that should be customizable per network

**ralexstokes** 15:16
it is listed as "configuration"

**ralexstokes** 15:17
i think this is the key bit from the spec:

> After EIP4844_FORK_EPOCH, BeaconBlocksByRootV2 is replaced by BeaconBlockAndBlobsSidecarByRootV1 clients MUST support requesting blocks by root for pre-fork-epoch blocks.

**ralexstokes** 15:20
hmm ok it looks like we are keeping `BeaconBlocksByRootV2`  and then imo this statement is confusing

<@363800010518822915> what did you have in mind here? can we reword this bit i quoted? or just remove it?

**terencechain** 15:27
I think we can remove it but clients do want to support blocks by root request for pre 4844 fork blocks. Not sure where is the best place to explicitly state that

**ralexstokes** 15:36
i was thinking we would add a `context` value so that `BeaconBlockAndBlobsSidecarByRootV1` would *also* provide pre-4844 data

**ralexstokes** 15:36
otherwise we should just have both and then i think we should remove that quoted stmt

**terencechain** 23:55
Either option sounds great to me. I don't have a strong preference. Do you have a preference?


### 2022-11-18

**ralexstokes** 15:30
not really other than it may be simplest to just keep the existing stuff and only use the new endpoint for the new data

client devs should chime in tho

**bridge-bot** 15:41
<divagant_martian> for us in LH it would probably be easier allowing BeaconBlockAndBlobsSidecarByRootV1 to serve pre and post data. But wouldn't actually remove the old BeaconBlocksByRootV2

**timbeiko** 19:59
<@804047680195395675> I updated the 4844 readiness checklist today with (AFAICT) the latest links for all clients 👍 https://github.com/ethereum/pm/blob/master/Breakout-Room/4844-readiness-checklist.md

**waltsmith.** 20:09
Tim saw you comment on Twitter abt 4844 spec, specifically propagation in the CL making it impossible to implement on Polygon & BSC -- are other EVM-based chains also effected? Avax or Near for instance?

**timbeiko** 20:10
Any EVM chain without a beacon chain can't do 4844 'as is'

**timbeiko** 20:10
but this is also true of, say, withdrawals or even EIP-4399

**waltsmith.** 20:11
got it; essentially this means rollups settling to other networks won't have differentiated fee mrkts (better resource pricing) and their rollups will be more expensive

**waltsmith.** 20:11
right?

**timbeiko** 20:16
first part is correct, second part is hard to know (I have no idea what Polygon or Near gas prices are)

**timbeiko** 20:16
if Near was 100x cheaper than L2s and 4844 make rollups 10x cheaper, then it might still be cheaper?

**waltsmith.** 20:21
makes sense, thanks!

**dapplion** 23:57
<@203220829473996800> Are this statements true for a tx of type blob tx? (fields from BlobTransaction container)
- to field Union always of type Address (i.e. never None)
- Always have empty data field
- Always have empty access_list field


### 2022-11-19

**protolambda** 00:03
3x false

**protolambda** 00:04
A blob tx can do everything a regular tx can, but just adds payment and commitment to include blobs, stored by the CL

**bridge-bot** 09:05
<xrchz> A note for anyone using the C-KZG 4844 library, the canonical repo is now at https://github.com/ethereum/c-kzg-4844


### 2022-11-20

**bridge-bot** 23:01
<gakonst> I’ve started submitting 128kb txs to goerli one by one, making this more configurable and gonna leave it to run for a few minutes ina. sec

**bridge-bot** 23:01
<gakonst> I hit the 128KB limit so if there’s a builder RPC I can use to bypass that that works. Else I’ll find one


### 2022-11-21

**bridge-bot** 00:10
<gakonst>
[attachment: file_0.jpg]

**bridge-bot** 00:16
<gakonst> https://goerli.etherscan.io/block/7990078 had 11 of my txs

**bridge-bot** 00:16
<gakonst> im using this address as the receiver https://goerli.etherscan.io/address/0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

**bridge-bot** 00:18
<gakonst> https://goerli.beaconcha.in/block/7990078 and seems fine?

**bridge-bot** 00:18
<gakonst> i dont think i can reliably max out a block w/o submitting a full block template to a builder

**bridge-bot** 00:19
<gakonst> so next step ill get us a builder for 512kb-1024kb txs as-is now

**bridge-bot** 00:19
<gakonst> and then i’ll see if i can do full block templates, but caveating i havent submitted a post mev-boost bundle before so may take some more time (if it’s the same as before mev-boost then i have all the code i need)

**bridge-bot** 00:28
<protolambda> Nice progress @gakonst ! I'm working on some on-chain data analysis; to look into attestation performance etc. during bursts like this, compared to normal usage. Will share when I make progress there.

**bridge-bot** 00:32
<gakonst> https://github.com/gakonst/stress4844, pretty simple as expected, good thing is it uses the rust infra so can extend it later to use proper blobs

**bridge-bot** 00:33
<gakonst> i could make it spam faster by pre-signing and submitting everything at once

**bridge-bot** 00:33
<gakonst> if the sub-second burst matters

**bridge-bot** 00:33
<gakonst> although it seems to me that shouldn’t matter

**bridge-bot** 00:33
<gakonst> i would think about edge cases around deserialization and big packet buffers breaking

**bridge-bot** 00:33
<gakonst> vs ingress bandwidth etc becoming a problem

**bridge-bot** 00:33
<gakonst> I’d look for CPU consumption on nodes, taht will be prob significant post 4844 due to the verification crypto

**bridge-bot** 00:34
<gakonst> Anyway - LMK. Anyone should be able to run this, I’ll keep it running for a bunch of blocks later in the day, gonna be afk for couple hours

**bridge-bot** 00:35
<gakonst> And will find a builder by EOD to run this with 512/1024kb (or if you have one that can whitelist my address 0xf5f02208279382cb8e6af943dafa8eac418bbdd3, pls lmk in private or here)

**bridge-bot** 00:45
<terencechain> > <terencechain>  replying to: 
 ```@protolambda wrote: 
 Nice progress @gakonst ! I'm working on some on-chain data analysis; to look into attestation performance etc. during bursts like this, compared to normal usage...```
 feel free to dm if you need help modifying any part of prysm, I dont think client captures much info on attestation arrival latency. I started in this branch: https://github.com/prysmaticlabs/prysm/compare/2mb?expand=1

**bridge-bot** 00:46
<gakonst> I would recommend going crazy with observability on everything

**bridge-bot** 00:46
<gakonst> Ingress/Egress, CPU, Memory

**bridge-bot** 00:47
<protolambda> I’m currently focused on onchain data, but can help with offchain metrics if you have ideas @terencechain

**bridge-bot** 00:50
<terencechain> We should have most like ingress/engress, cpu, memory... etc
We just dont have metrics for attestation's arrival latency. Clients dont like to monitor individual attestations due to the increase of the cardinality of the DB. Tomorrow, I'll make sure my branch is ready for that

**bridge-bot** 00:53
<gakonst> Awesome thx

**bridge-bot** 14:04
<flcl42> https://github.com/NethermindEth/eip4844-interop/blob/e95ffc9b3a7abf403cf0ca84ba2332ade84c7df7/docker-compose.yml#L148  small improvement: increase numbers for host ports, so they do not intersect with prysm; 
https://github.com/NethermindEth/eip4844-interop/blob/e95ffc9b3a7abf403cf0ca84ba2332ade84c7df7/docker-compose.yml#L150 beacon_node_follower_data/beacon_node_data is the same storage as for prysm, not sure if it's OK

**bridge-bot** 14:07
<flcl42> Could you guys reveal how eip4844-interop docker-compose will map to devnet3? Is a testnet just a docker compose run with configuration from the repo?

**timbeiko** 20:02
**4844 Implementers' call tomorrow 15:30 UTC**
Agenda: https://github.com/ethereum/pm/issues/670
Zoom to be shared here before the call


### 2022-11-22

**timbeiko** 15:12
4844 call in ~15m! 
Agenda: https://github.com/ethereum/pm/issues/670
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**jessepollak** 18:04
**Summary: we remain on track with 6 clients for devnet-3 next week; spec issues are resolved and EIP is moving to "Review" status**

Action items:

- <@862973562243252234> to merge #3093
- <@363800010518822915> to clarify #3099 in the spec
- Ansgar to close #5862
- <@862973562243252234> to work with Ramana to make the library configurable
- Georgios to run the big blocks test on Goerli today
- <@552133098075193354>  to ensure we have sentry nodes up and running today
- <@688748669268132001>  to share out the documentation for metrics configuration on Lodestar
- <@607055410104500244>  to share out the documentation for metrics configuration on Lighthouse
- <@203220829473996800> will work on the Hive testing next week to enable client swapping
- Alexey to open a PR for additional beacon nodes connected to Netheremind 
- Ansgar to add some rationale around managing risk of adversarial attacks on the mempool
- <@552133098075193354> to put together a hackMD for devnet-3 milestones including interop repo


Full notes here: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

**kevaundray** 18:12
I think the big block tests will be ran by Georgios

**realbigsean** 18:16
<@688748669268132001> shared a link in the call for a doc with specific metric names to track for all clients (can't find it at the moment)

This is a link to lighthouse specific documentation for setting up metrics: https://lighthouse-book.sigmaprime.io/advanced_metrics.html#prometheus-metrics

**dapplion** 18:42
Here! Beacon block received timing metrics
 https://hackmd.io/@dapplion/rJWMXd98j

**bridge-bot** 19:10
<gakonst> Again, wanted to proactively make clear that I really appreciate what everybody is doing for this. And respect that everyone is very busy. And I may have thought that we’re later in the process than we are. And if I offended anyone with my tone in the call, I apologize, just care about this a lot and want it to succeed :)

**hsiaowei** 19:11
Hey CL teams,

We just released CL spec tests for `v1.3.0-alpha.1-hotfix`: 
https://github.com/ethereum/consensus-spec-tests/releases/tag/v1.3.0-alpha.1-hotfix

- It includes the `VERSIONED_HASH_VERSION_KZG` fix: https://github.com/ethereum/consensus-specs/pull/3123 (Thank <@425907307621122049> for finding this bug. 🙏)
- It only changed files under `<minimal | mainnet>/eip4844/sanity`and `<minimal | mainnet>/eip4844/random` test vectors (https://github.com/ethereum/consensus-spec-tests/commit/208a091a1f9033a751925a173afb036aa42bb78a)

**terencechain** 19:22
Has anyone passed `ssz_static` spec tests for 4844? <@607055410104500244> <@688748669268132001> <@504202741933932544> ?

**timbeiko** 19:22
On that note, if client teams have metrics that would allow us to capture the data listed here (https://notes.ethereum.org/lQ_75o64R9q8ddt3M9M3tg?view#Data-collection) but that aren't listed in Dapplion's doc, please add them 🙂

**protolambda** 19:35
Note: I believe those spec tests may be broken due to an issue described in https://github.com/protolambda/remerkleable/issues/15 which is fixed by https://github.com/ethereum/consensus-specs/pull/3123 (the issue announced on the call today, which will soon get a release).

**terencechain** 19:37
Looks like hww just released it, I'll try it again

**hsiaowei** 19:44
Right, it's fixed in the latest test vector release.  https://discord.com/channels/595666850260713488/1031999860997619843/1044691663647420417

since `VERSIONED_HASH_VERSION_KZG` is not used in SSZ objects directly, no SSZ static changes with this fix.

**terencechain** 19:47
Yeah. I can confirm it's unrelated. 

The 4844 `ssz_static` spec test passes for Prysm. I forgot <@159152274659082240> had fixed a `merkleizeWithMixin` bug. With his great fix, everything passes

**terencechain** 20:38
Hi <@415109946682769408> , the `upgrade_to_eip4844` spec test is not clear to me. Are we suppose to go from (1) `Bellatrix->EIP4844`  or (2) `Capella->EIP4844`. ?
(1) works except for `fork_next_epoch_with_block` where withdrawal root is non zero but pre state has zero withdrawal root
(2) doesn't work because pre state is always versioned Bellatrix

Looking at the spec, seems like (2) is expected

**hsiaowei** 21:00
You're right. It's (2) and one pyspec testing tool (not spec) change was missed during Capella rebase (https://github.com/ethereum/consensus-specs/blob/a6c4b9ae9e609735d0d056a26799df7909b0c030/tests/core/pyspec/eth2spec/test/helpers/genesis.py#L63 should be `CAPELLA_FORK_VERSION`). I will fix it and make another pre-release 😭 Thank you!

**timbeiko** 22:41
Recording from today's call: https://youtu.be/tTF2VHcAMzE


### 2022-11-23

**tbenr** 08:38
Not yet tried!

**timbeiko** 18:38
Working on the 4844 milestone doc now, and wondering if there's an explicit commit on the EIP we want to target (and release on the CL side?

**timbeiko** 18:40
Previously, we had agreed to include the modulus output for the precompile and the dependency on withdrawals, and specifically excluded eth/68 and disabling blob txn gossip. Is that still what we want to aim for?

**timbeiko** 18:43
Similarly, on the CL side, the two only "pending" PRs we had discussed (both now merged) were #3052 (Rebase on Capella) & #3089 (Blob retrieval by root). Should we instead target the latest/next release of the specs?

**timbeiko** 19:46
Took a first stab at putting together the milestone tracker for the devnet: https://notes.ethereum.org/@timbeiko/4844-devnet-3 

Feedback welcome if you think something is wrong / could be phrased better!


### 2022-11-24

**hugo.eth** 15:06
Hey guys anyone knows the impact on L1 fees that 4844 will have?
Another way to look at this can be calculating the total fees payed by L2 and remove a large percentage right?

**protolambda** 15:44
It completely depends on the demand for data-gas. The supply increases by about 5x, and does not wrongly utilize the calldata in the EVM gas market anymore, so data-gas will likely be priced lower than gas in the EVM. So anywhere between a 5 and 20x reduction for L2 I estimate, although this is super speculative. And it would free up a round 800K gas per L1 block worth of calldata usage, which means a 0.8K/15K= 5.3% reduction in L1 EVM gas demand that moves to separately priced data-gas, which should reduce the stress on EVM gas market a bit.

**hugo.eth** 17:18
Thank you so much <@203220829473996800> appreciate the explanation 😊

**bridge-bot** 17:44
<gakonst> 512 / 1024 bundles coming today

**bridge-bot** 17:44
<gakonst> Got sidetracked- thanks for the patience

**timbeiko** 17:47
"Go**d**" sidetrack sounds serious 😛

**bridge-bot** 17:47
<gakonst> Oops

**bridge-bot** 17:47
<gakonst> Got!


### 2022-11-26

**bridge-bot** 00:37
<gakonst> > <gakonst>  replying to: 
 ```@gakonst wrote: 
 512 / 1024 bundles coming today```
 Erhm, today 😄 Sorry for delay again. Bundle code written, submitting once i’m back home

**realbigsean** 21:28
Running into a couple issues trying out some of the tests in the interop repo https://github.com/Inphi/eip4844-interop

`CAPELLA_FORK_EPOCH` is set to `3` but `CAPELLA_FORK_VERSION` isn't configured, not sure if the intent here is disable to fork or not?

I'm peering a prysm node with a lighthouse node and at epoch three, it looks like prysm continues producing bellatrix blocks, then in the 4844 fork the withdrawals fields aren't present in blocks (seems like the rebase on top of capella changes aren't there)

**bridge-bot** 21:32
<gakonst> > <gakonst>  replying to: 
 ```@gakonst wrote: 
 Erhm, today 😄 Sorry for delay again. Bundle code written, submitting once i’m back home```
 stuck debugging a bundle error lol almost there


### 2022-11-28

**holiman** 13:17
I did some benchmarking of the point eval precompile, based on go-ethereum (which is based on go-kzg). Results are here: https://github.com/ethereum/benchmarking/blob/master/shanghai/README.md  -- based on that, I'd recommend pricing it at 100K (bump by 2x).

**holiman** 13:19
The actual test vectors used can be found on this branch: https://github.com/holiman/go-ethereum/commits/eip-4844

**realbigsean** 14:50
So I've found a more up to date prysm impl here: https://github.com/prysmaticlabs/prysm/commits/eip4844

Is there a geth/erigon implementation that includes withdrawals fields in the APIs?

**jimmygchen** 14:57
geth: https://github.com/mdehoog/go-ethereum (eip-4844 branch)

**realbigsean** 15:14
When testing against this, I got errors saying `V2` endpoints don't exist. It does look like withdrawals support is included there, so maybe support is included on `V1`  endpoints?

**potuz** 15:19
which endpoints? the `bls_to_execution_changes` one for example is a `v1` endpoint

**realbigsean** 15:20
endpoints related to payloads (getPayload, newPayload )

**inphi** 19:05
AFAIK, the endpoints haven't been implemented in any EL client yet. <@390327547038007297> is working on adding them to geth.

**roberto.bayardo** 19:07
Yup, let me see if I can get to this today. <@607055410104500244> if you dm me your github ID I can tag you on any PRs?

**realbigsean** 19:08
thanks! can do

**timbeiko** 19:12
**4844 Implementers' Call tomorrow 15:30 UTC**
Agenda: https://github.com/ethereum/pm/issues/679

**terencechain** 19:36
Hi <@415109946682769408> have we had a chance to re-build spec tests with https://github.com/ethereum/consensus-specs/pull/3127 ?
Would love for all of us to to be passing 4844 spec tests before any testnet

**inphi** 20:30
Thanks for doing this. Yeah it makes sense to me that it should be 100K for the average worse case.
Are the other precompiles priced using a similarly using worse case benchmarks?

**holiman** 20:32
Yes, we have tried to find the worst cases, and price based off of that. 

However, the go-kzg might be not the final form, or fully optimized yet (?).

**inphi** 20:35
Its performance characteristic is similar to the final form c-kzg. They both use the same algo pairing algo so I imagine the worst expensive fuzz corpuses will have identical benchmarks.

**kevaundray** 22:02
~~I tried running the test cases directly on go-kzg and I’m getting sporadic results, did this happen for you?~~ Linter added an implicit conversion

**kevaundray** 22:02
Ie the worse case changes depending on the benchmark run. Asking because its not 100% intuitive to me that the failure case takes longer than the correct case, I would have expected the failure cases to be faster due to not passing some precondition checks or around the same

**kevaundray** 22:30
Here is the branch I'm using to benchmark the failure cases on go-kzg for critique: https://github.com/kevaundray/go-kzg/blob/kw/benchmark-gas-cost/eth/eth_test.go#L26

**kevaundray** 22:31
So the benchmark decodes the hex string into bytes, calls the precompile and benchmarks how long it takes to execute the pointEval function. Let me know if theres a discrepancy between those benchmarks and the ones that produced the increase in memory usage


### 2022-11-29

**hsiaowei** 02:50
Yes, I will share the new test vectors in the next few hours  🙏 (running testgen now)

**hsiaowei** 05:34
Hi all CLs, spec tests for `v1.3.0-alpha.1-hotfix.2` released: https://github.com/ethereum/consensus-spec-tests/releases/tag/v1.3.0-alpha.1-hotfix.2

It fixed the EIP4844 `previous_version` issue (#3127, thanks to <@363800010518822915>).

**holiman** 06:19
Which one is worst may vary a bit, yes. However, looking at the mem stats, it seems some fail cases do more allocation than the happy-path case. Which indicates that they are actually worse, for some reason.

**holiman** 07:56
Case in point:
```
[user@work vm]$ go test . -run - -bench BenchmarkPrecompiledPointEvaluation/point --count 5
goos: linux
goarch: amd64
pkg: github.com/ethereum/go-ethereum/core/vm
cpu: Intel(R) Core(TM) i9-10885H CPU @ 2.40GHz
BenchmarkPrecompiledPointEvaluation/pointEvaluation1-Gas=50000-8                  909       1288215 ns/op         50000 gas/op            38.81 mgas/s       54802 B/op         351 allocs/op
BenchmarkPrecompiledPointEvaluation/pointEvaluation1-Gas=50000-8                  883       1278805 ns/op         50000 gas/op            39.09 mgas/s       54800 B/op         351 allocs/op
BenchmarkPrecompiledPointEvaluation/pointEvaluation1-Gas=50000-8                  927       1287673 ns/op         50000 gas/op            38.82 mgas/s       54800 B/op         351 allocs/op
BenchmarkPrecompiledPointEvaluation/pointEvaluation1-Gas=50000-8                  926       1327074 ns/op         50000 gas/op            37.67 mgas/s       54800 B/op         351 allocs/op
BenchmarkPrecompiledPointEvaluation/pointEvaluation1-Gas=50000-8                  909       1290959 ns/op         50000 gas/op            38.72 mgas/s       54800 B/op         351 allocs/op
```

**holiman** 07:56
vs
```
[user@work vm]$ go test . -run - -bench BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4 --count 5
goos: linux
goarch: amd64
pkg: github.com/ethereum/go-ethereum/core/vm
cpu: Intel(R) Core(TM) i9-10885H CPU @ 2.40GHz
BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8                  808       1464602 ns/op         50000 gas/op            34.11 mgas/s       58819 B/op         363 allocs/op
BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8                  804       1446054 ns/op         50000 gas/op            34.57 mgas/s       58816 B/op         363 allocs/op
BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8                  798       1445463 ns/op         50000 gas/op            34.58 mgas/s       58816 B/op         363 allocs/op
BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8                  812       1449572 ns/op         50000 gas/op            34.49 mgas/s       58816 B/op         363 allocs/op
BenchmarkPrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8                  794       1492131 ns/op         50000 gas/op            33.50 mgas/s       58816 B/op         363 allocs/op
```

**holiman** 07:56
`351` vs `363` allocs/op.

**holiman** 07:58
And it seems it may vary exaclty _which_ case is the worst, but it seems pretty clear to me that e.g `fuzzcorp-4` is worse than the happy-path-case `pointEvaluation1`.

**holiman** 07:58
I _guess_ that this is due to the implementation rather than some inherent trait

**holiman** 09:17
On another note, btw: I think it would be good if someone opened a PR against geth, with the 4844 changes. We should get started on reviewing that as soon as possible if you seriously pursue it for shanghai

**kevaundray** 09:33
can I run those exact benchmarks based off of your branch? Would like to see if its an implementation trait as you mentioned or whether I've made a wrong assumption somewhere

Okay found it

**holiman** 09:42
Yes, but -- I just updated the corpus, so if you want run the exact same ones, you need to ignore the latest commit

**inphi** 14:57
cc <@898563924440543283>

**timbeiko** 15:22
Sorry for the late link, but 4844 call starting in ~8 mins!

Agenda: https://github.com/ethereum/pm/issues/679
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**roberto.bayardo** 15:24
on it

**bridge-bot** 16:50
<flcl42> Hey guys, how can Nethermind benchmark the precompile? Could you direct me, please?

**terencechain** 17:59
Question, would it be easier for CL clients not to upgrade to an intermediate Capella state before EIP444?

Currently 
`Bellatrix -> Capella[1] -> EIP4844[2]`

What I believe will be easier
`Bellatrix -> EIP4844(rebased)`

The only difference between `[1]` and `[2]` is just `payloadHeader.ExcessiveDataGas`. It's more work maintain two Capella states where one has `ExcessiveDataGas` and one doesn't have it

<@607055410104500244> <@504202741933932544> <@688748669268132001>

**dapplion** 18:00
I'm testing bellatrix -> eip4844 (rebased) locally now because life is short

**terencechain** 18:01
Us too but it looks like spec test wants `Bellatrix` -> `Capella` -> `EIP4844`. Just wanted to make sure everyone is on the same page

**realbigsean** 18:01
We've been testing with `Bellatrix -> Capella -> EIP4844` but Capella + Eip4844 have the same fork epoch*

**realbigsean** 18:02
the quirk that exist is in the previous fork version

**realbigsean** 18:02
we can change it though, not a big deal

**terencechain** 18:03
ok I'll try to open a PR on this, if everyone likes it, we can merge it

**dapplion** 18:15
Noted that clients must persist blocks beyond MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS if the network is not finalizing. Also for all forks, so in choppy network conditions disk can grow significantly. Spec text is correct in that regard, where
- BlobsSidecarsByRange: Clients MUST keep a record of signed blobs sidecars seen on the epoch range
`[max(GENESIS_EPOCH, current_epoch - MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS), current_epoch]`
- BeaconBlockAndBlobsSidecarByRoot: Clients MUST support requesting blocks and sidecars since the latest finalized epoch

Not sure if a note would be necessary to clarify

**tbenr** 18:35
we can't do the double upgrade on the same epoch. We need to do them one epoch after the other

**terencechain** 18:38
Can we just skip Capella and go straight to EIP4844?

**terencechain** 18:38
What I propose: https://github.com/ethereum/consensus-specs/pull/3140

**bridge-bot** 18:53
<timbeiko> > <timbeiko>  replying to: 
 ```@flcl42 wrote: 
 Hey guys, how can Nethermind benchmark the precompile? Could you direct me, please?```
 @flcl42 this is what Martin used: https://github.com/ethereum/benchmarking/tree/master/shanghai

Not sure if it works "out of the box" for Nethermind or if there are significant modifications needed. If it's easy for you to run, then it'd be great to just get that done. OTOH, if you think it's a lot of work to get nethermind set up, I can see if there are testing people who have bandwidth 😊

**dapplion** 19:00
If unfinalized blocks older than MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS must be checked for data availability a form of optimistic sync appears necessary https://github.com/ethereum/consensus-specs/pull/3141

**tbenr** 19:19
This is a bit weird to me. We already implemented that state upgrade. Resetting the withdrawal fields is weird too.. I might be missing the complexity you have in mind that is being simplified by doing that.

**terencechain** 19:21
Does Teku also maintain a capella state without `excessive_data_gas` ?

**terencechain** 19:22
I want to simplify having to maintain two different states which are capella and eip4844. I thought the whole point to rebase 4844 on top of Capella is so we can avoid that

**tbenr** 19:23
Yes we have a Capella state with payload header without excessive_data_gas

**terencechain** 19:27
I see. Wonder if I'm missing a good reason to stick to a no-op Capella intermediate state before 4844 state. Feels a bit redundant and somewhat wasted work

**dapplion** 19:29
The rebase should allow both EIP4844_EPOCH > CAPELLA_EPOCH in case eip4844 is delayed, which isn't unreasonable. In that case the intermediary state is necessary right?

**dapplion** 19:29
I agree that + disabled withdrawals are mutually exclusive work, shouldn't be too much

**terencechain** 19:30
Yeah. That's a good reason

**terencechain** 19:31
I agree. Will be happy to work on the intermediary state. Sounds like we are in alignment 🫡

**tbenr** 19:38
well, the point of rebasing 4844 on top of capella is also to be able to roll them out in sequence 🙂

**paulhauner** 20:06
I haven’t been following the testnets so closely, but Im told we’re using 3 slots per epoch for the 4844 devnets. Can we please abandon that and use 8 like the minimal spec? I think we should focus on testing 4844 rather than exotic new spec configurations.

If we all follow the spec exactly then 3 shouldn’t be a problem, but as we all know there’s lots of optimisations going on in clients and I don’t see the value in seeing what happens with arbitrary slots per epochs values.

**terencechain** 20:07
From the 4844 implementer's call, we all decided not to use 3 (odd values). We'll be using normal values from minimal or mainnet from now on. 🫡

**timbeiko** 20:07
On that note, here are the notes from the call today, and video linked inside 🙂 https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

**paulhauner** 20:08
Thank you, sorry for being outdated!

**timbeiko** 20:08
3h behind, still pretty good 😛 !

**parithosh** 21:12
I thought Australians lived in the future 😝

**ajsutton** 21:14
I knew you were going to say that...

**inphi** 21:19
Writing some 4844 hive tests. Anyone know how to run a sim for a specific test case? The `--sim.limit` flag doesn't do anything.

**holiman** 21:31
Yes, there's a regex flag that can be used to pinpoint a specific simulator. But perhaps you are using the consensus simulator and want to pinpoint a testcase name?

**holiman** 21:31
Not sure that is supported. Can check tomorrow, or <@194432762315407360> might know

**marioevz** 21:32
What string are you passing to that flag ?

**inphi** 21:35
nvmind figured it out. I was passing `<testname>` where i should have been using `<simulator>/<testname>`

**.fjl** 21:40
Yeah it can be confusing because it expects the suite as well

**.fjl** 21:40
We only have one multi-suite simulator so far

**kevaundray** 22:14
If you have time tomorrow, can you re-run your benchmarks on this fork of your branch to extrapolate new numbers please: <https://github.com/kevaundray/go-ethereum/tree/kw/martinsFork4844-50f>

Will also create interop test vectors for correctness/soundness of the precompile.

Preliminary results from my laptop show the allocations being a lot more uniform and a healthy speedup but need to do more investigation before confirming


### 2022-11-30

**inphi** 00:15
<@607055410104500244> <@898563924440543283> has implemented the execution API changes for geth. You should be able to run interop between lighthouse and geth. The interop repo hasn't synced the latest geth changes. You'll have to update the geth submodule in your PR to use the APIs.

**roberto.bayardo** 00:18
yes just checkout the eip-4844 branch of https://github.com/mdehoog/go-ethereum

**bridge-bot** 00:27
<realbigsean> Nice! I’ll see if I can get it working tomorrow

**holiman** 08:25
Yes, a lot better. It doesn't show in absolute numbers on the `time`or `mgas/s`, but the allocs are _way_ down, and that definitely brings down the benchmark fluctuations a lot, since it's not as affected by the gc.  Some numbers - the gas per second oddly enough went _down_ for some of them
```
name                                                    old mgas/s     new mgas/s     delta
PrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8       43.5 ± 3%      44.1 ± 6%     ~     (p=0.548 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-40-Gas=50000-8      42.8 ± 4%      43.3 ± 6%     ~     (p=0.841 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-42-Gas=50000-8      36.0 ± 3%      38.2 ±15%     ~     (p=0.151 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-44-Gas=50000-8      41.0 ± 6%      38.3 ±24%     ~     (p=0.310 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8      42.0 ± 4%      34.1 ±12%  -18.91%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-46-Gas=50000-8      40.6 ± 4%      37.7 ±21%     ~     (p=0.222 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-49-Gas=50000-8      42.0 ± 2%      33.6 ± 3%  -19.98%  (p=0.008 n=5+5)
```

**holiman** 08:26
The allocs went down a _lot_:
```
name                                                    old alloc/op   new alloc/op   delta
PrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8     58.8kB ± 0%     7.1kB ± 0%  -87.97%  (p=0.029 n=4+4)
PrecompiledPointEvaluationFail/fuzzcorp-40-Gas=50000-8    58.8kB ± 0%     7.1kB ± 0%  -87.96%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-42-Gas=50000-8    58.8kB ± 0%     7.1kB ± 0%  -87.96%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-44-Gas=50000-8    56.9kB ± 0%     7.1kB ± 0%  -87.56%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8    56.8kB ± 0%     7.1kB ± 0%  -87.53%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-46-Gas=50000-8    58.8kB ± 0%     7.1kB ± 0%  -87.96%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-49-Gas=50000-8    56.8kB ± 0%     7.1kB ± 0%  -87.52%  (p=0.000 n=5+4)

name                                                    old allocs/op  new allocs/op  delta
PrecompiledPointEvaluationFail/fuzzcorp-4-Gas=50000-8        363 ± 0%        60 ± 0%  -83.47%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-40-Gas=50000-8       363 ± 0%        60 ± 0%  -83.47%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-42-Gas=50000-8       363 ± 0%        60 ± 0%  -83.47%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-44-Gas=50000-8       359 ± 0%        60 ± 0%  -83.29%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8       356 ± 0%        60 ± 0%  -83.15%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-46-Gas=50000-8       363 ± 0%        60 ± 0%  -83.47%  (p=0.008 n=5+5)
PrecompiledPointEvaluationFail/fuzzcorp-49-Gas=50000-8       355 ± 0%        60 ± 0%  -83.10%  (p=0.008 n=5+5)
```

**holiman** 08:28
Quite odd, actually. Contrary to what I said, the fluctuations are larger now
```
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8    1.19ms ± 5%    1.48ms ±11%  +24.01%  (p=0.008 n=5+5)
```

**holiman** 08:30
I did an extra check on that specific one. It is ever so slightly slower, and larger variance, despite a much improved memory usage
```
name                                                    old time/op    new time/op    delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8    1.13ms ± 3%    1.16ms ± 7%     ~     (p=0.529 n=10+10)

name                                                    old mgas/s     new mgas/s     delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8      44.1 ± 3%      43.3 ± 7%     ~     (p=0.529 n=10+10)

name                                                    old alloc/op   new alloc/op   delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8    56.8kB ± 0%     7.1kB ± 0%  -87.53%  (p=0.000 n=9+10)

name                                                    old allocs/op  new allocs/op  delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8       356 ± 0%        60 ± 0%  -83.15%  (p=0.000 n=10+10)
```

**kevaundray** 12:26
Thanks so much for this!

I'll check out 45 in a bit more detail, and remove the failing test cases which exit early which may be skewing

**kevaundray** 12:27
How do I parse those last two lines?

```
name                                                    old alloc/op   new alloc/op   delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8    56.8kB ± 0%     7.1kB ± 0%  -87.53%  (p=0.000 n=9+10)

name                                                    old allocs/op  new allocs/op  delta
PrecompiledPointEvaluationFail/fuzzcorp-45-Gas=50000-8       356 ± 0%        60 ± 0%  -83.15%  (p=0.000 n=10+10)
```

It seems like the same test was ran but with different old and new allocs?

**mariusvanderwijden** 12:28
Yes, and the delta is how much the allocs went down

**mariusvanderwijden** 12:30
It's a tool that can compute the difference between two test runs

**kevaundray** 12:33
Here old is both 56.8kB and 356

**mariusvanderwijden** 12:35
~~I think one is overall and one for one single call, don't know though, haven't looked at the tests (allocs vs alloc)~~ nope number of allocs vs allocated amount as per <@211091239112671234>

**holiman** 12:45
I _think_ it's that one is in `kB`, and one is the number of times that allocation is performed (?)

**holiman** 12:46
So one is how much was allocated, and one is how many times did allocation happen

**holiman** 12:46
The tool is `benchstat` btw. Pretty neat

**holiman** 12:47
`n=10+10` means that the stat was based on data with 10 benchmark executions each

**holiman** 12:47
`golang.org/x/perf/cmd/benchstat`

**kevaundray** 12:52
Ahh okay thanks, super helpful, will look more into that as I would have expected the mgas/s to also increase

**holiman** 12:59
Yep, me too, it's suprising to see such a _massive_ reduction in allocs but no improvement in speed

**holiman** 13:00
Well, I guess, it being what it is, the resource expenditure on allocs is marginal compared to the math it does

**kevaundray** 13:05
Thats a good point, also because the test cases that you noted are the ones that give "invalid kzg proof" which means that those cases executed the whole function.

I'll do more pprof on the underlying functions and see if I can arrive at a logical answer. The one with the less allocs should be more efficient imo, not only due to the allocs but also due to the optimisations done on the maths

**holiman** 13:11
cc <@898563924440543283> you don't have to open it as  a PR. <@206016661470314496> is back now, and will pick it up from our side

**__flcl** 18:34
Thanks we will add this benchmark too. Do such benchmarks exist in some common repo? ethereum/benchmarking holds output only, looks like cc: <@552133098075193354>

**roberto.bayardo** 20:22
https://github.com/ethereum/go-ethereum/pull/26283

**dcbuilder** 20:27
At Worldcoin we are working on preparing our infra for devnet v3 by trying to run a local instance of devnet v2. What is the best way to tweak the setup guide to not have to connect to the nodes specified in the guide, and set it up from scratch? referencing https://hackmd.io/@inphi/SJKLtgJXs. Also <@159152274659082240> I see you deleted your prysm branch for devnet v2 any way I can recover it? or what would you suggest to prepare our infra for devnet v3?

**roberto.bayardo** 21:16
oops, misread this as "open it as a PR" 🙂 <@206016661470314496> feel free to close it.

**holiman** 21:29
Yeah, I saw 🙂 ... didn't quite know how to react 🙂

**timbeiko** 21:37
it's <@211091239112671234>'s repo 🙂


### 2022-12-01

**holiman** 06:23
The benchmarks are available as json files here: https://github.com/ethereum/go-ethereum/tree/master/core/vm/testdata/precompiles . Happy to answer any questions

**holiman** 06:24
(the new benchmarks for 4844 are not yet in master branch. Those are on eip-4844 on `holiman` fork of go-ethereum)

**pawandhananjay** 07:17
Hey <@898563924440543283> , i'm trying to start a local testnet with this branch. For some reason, it's not starting the auth server. I have set the ttd in my `genesis.json` .

**henridf** 13:44
What's the status of `SHARDING_FORK_{VERSION,EPOCH}` ? 

They're not in the consensus-specs repo, yet they are in https://github.com/eth-clients/eth2-networks/blob/master/shared/mainnet/config.yaml#L43

**henridf** 13:46
(and the current SHARDING_FORK_VERSION in eth2-networks collides with EIP4844_FORK_VERSION in consensus-specs...)

**hsiaowei** 14:00
It is not in use anywhere. CL spec `sharding` is the full dandsharding draft now, but we haven't added `fork.md` yet. We likely won't need `SHARDING_FORK_{VERSION,EPOCH}` config before EIP-4844 is done.

**henridf** 14:03
ok - I have a PR open ( https://github.com/eth-clients/eth2-networks/pull/81) to add `EIP4844_FORK_VERSION` there; currently it bumps `SHARDING_FORK_VERSION` but I guess the correct thing to do would be to remove it altogether then.

**henridf** 14:04
I know Nimbus has refs to `SHARDING_FORK_VERSION` but we might remove it there; do any other clients foresee issues if we remove SHARDING_FORK_VERSION from the eth2-networks config?

**tersec** 15:04
I'll echo <@804047680195395675> 's questions

**inphi** 16:29
hey dcbuilder. Devnet v2 is no longer healthy and one can no longer peer with it. Once CL clients are ready I'll prepare another guide for devnet v3.

**roberto.bayardo** 18:41
Is this when running the eip4844 interop tests or something else?

**realbigsean** 18:54
Pawan's working on a separate setup that starts post-merge 

This is unrelated but I'm getting `null` s in resposnes to `engine_getBlobsBundleV1` where I would have expected empty lists

```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "blockHash": "0x79aa468188a22f8956a769e3798eb7e0e31031ea7c3144f7763aff53f0fca828",
    "kzgs": null,
    "blobs": null
  }
}
```

**roberto.bayardo** 19:10
For the interop tests I noticed the interop dockerfile needed an update to specify the shanghai block: https://github.com/Inphi/eip4844-interop/pull/72/files

**roberto.bayardo** 19:10
will take a look at why we're getting those nulls

**roberto.bayardo** 19:36
<@607055410104500244> fix for the null issue https://github.com/mdehoog/go-ethereum/pull/68

**terencechain** 23:33
Prysm passing every 4844 spec test 🎉  (Thanks again <@415109946682769408> )

**terencechain** 23:33
I'm ready to interop with an EL client. 
Is https://github.com/mdehoog/go-ethereum/commit/d5563a130124ad7035f0e1685ca95961a15647f3 the best one?


### 2022-12-02

**roberto.bayardo** 02:04
yes!

**roberto.bayardo** 02:34
one more update will be incoming which is time-based forking, not sure if you need that <@363800010518822915>

**terencechain** 02:35
Def need that, no rush though, I will go work on syncing

**realbigsean** 17:03
I'm noticing that `engine_newPayloadV2` isn't available prior to the capella fork, but I thought it was supposed to available at least starting at bellatrix so we can use it across the fork transition

**realbigsean** 17:03
in geth

**terencechain** 17:13
I've noticed some disparity, and maybe I'm missing something. The current consensus spec and spec tests rebase 4844 on top of capella, and go through Capella. Meaning `bellatrx` -> `capella` -> `4844`
The engine API is assuming capella and 4844 are the same fork: https://github.com/ethereum/execution-apis/pull/322/files
If we do that then the actual capella block processing will fail. We will need `ExecutionPayloadV3` to align with the consensus spec

**terencechain** 17:14
cc <@159152274659082240>

**realbigsean** 17:16
That seems right, we should be able to use `engine_newPayloadV2` for serving `ExecutionPayloadV1` + `V2` + `V3` structs though right?

**realbigsean** 17:16
I thought the intent here was to decouple endpoint upgrades from struct upgrades (forks)

**terencechain** 17:20
That's fine, we can use `engine_newPayloadV2` to serve `V1`, `V2`, `V3` but we shouldn't add `excessDataGas` to `V2` right? That's my question

**terencechain** 17:20
`V2` should just be about withdrawals

**realbigsean** 17:21
yea that seems right to me

**terencechain** 17:21
thanks for confirming, I left a comment on 322 👍

**realbigsean** 17:23
Looks like lightclient noticed this as well at least with regard to structs I think it matters, don't think it matters for the method version  https://github.com/ethereum/execution-apis/pull/322#pullrequestreview-1198372357


### 2022-12-05

**arnetheduck** 10:04
regarding coupled gossip, what's a good reference to the discussion points? since data streaming  is starting to appear as an issue (ie the time it takes to transmit bytes for each hop), it would seem that a decoupled gossip will be better at propagating blocks throughout the network because the two parts can travel in parallel cc <@363800010518822915> <@607055410104500244>

**m.kalinin** 10:08
I was always curious how big of an overhead can additionally streamed data impose. Say you propagate 100KB vs 1MB, what will the time diff be?

**bridge-bot** 10:31
<henridf> If the transfer is bandwidth-constrained then sending in parallel vs sequential should be roughly similar. If it's latency-constrained, then parallel would result in a speed up, the multiple depends on RTT, but assuming connections are already open, then gains probably not that high.

**bridge-bot** 10:33
<henridf> Actually aren't all gossip topics multiplexed over a single TCP connection?

**arnetheduck** 11:01
well, the basic idea is that one can verify then re-transmit each part independently - that means that if you stream first block then blob, the receiver can verify the block and repropagate it while waiting for the blob - in a coupled design, all streaming must happen first, then validation of the two parts together (so the latency introduced is the worst of the blob and block), then repropagation

**arnetheduck** 11:05
this means even in a bandwidth-bound scenario, others (presumably with more bandwidth) can start repropagating parts earlier

**arnetheduck** 11:08
early on we also discussed more advanced distribution patterns, ie propagating block header via gossip (which is expensive) then fetching contents via p2p (which is cheaper) - we dismissed it because the overhead was negligible for 10kb-blocks vs the complexity it introduced - but the math is a bit different now

**arnetheduck** 11:09
https://notes.ethereum.org/lQ_75o64R9q8ddt3M9M3tg?view= - I'm curious if anyone has looked into this for example?

**m.kalinin** 11:09
You can't propagate header unless you downloaded a body. Otherwise, you can disseminate unavailable block

**arnetheduck** 11:10
you can, optimistically, just like we optimistically assume blocks will pass state validation

**henridf** 11:10
Agreed! (Hence my second question on multiplexing. So separating topics doesn't lead to parallel transfer, but allows to parallelize processing with transfer.)

**m.kalinin** 11:11
Remote peer may not yet download a body when your node is asking it for because it may not yet be downloaded by that peer. That's complicated

**arnetheduck** 11:11
multiplexing does indeed happen at the socket/libp2p level, but that's a design choice in the libp2p library - it can just as well choose to prio one stream over another

**arnetheduck** 11:12
well, yes - that's why we discarded it for early versions - nonetheless - the problem is more complex now and might warrant a more complex solution

**m.kalinin** 11:13
In the parallel design a client may ~~process a block~~ verify proposer's signature while the blob is yet being streamed. Is this the optimisation that we can get?

**m.kalinin** 11:30
Can you read a block from SSZ stream, pass it to sig verification and then start reading a blob?

**arnetheduck** 11:54
eh, possible, but I'm guessing quite tricky - the blobs as compressed so you'd have to do partial decompression (and you still can't start sending the block to others)

**arnetheduck** 11:54
verify sig and start sending to others

**m.kalinin** 12:19
Not sending a block to others may be fine if sig verification takes longer than streaming a blob

**arnetheduck** 12:21
assuming a 10mbit line, it takes 1s to stream 1mb (not counting overhead, compression and so on) - on a 100mbit line, that's ~0.8s to stream to the 8 peers typically in your mesh

**arnetheduck** 12:22
I hope we're doing better than that on the sig verification front 😉

**m.kalinin** 12:25
I feel like sig verification is about 1ms + computing the sate if needed which I don't know the numbers about. It looks like disseminating data would be the main overhead while sig verification is a tip of an iceberg. And doesn't sound like something worth care about

**arnetheduck** 12:27
well, the advantage is to be able to start sending the block to the next peer earlier - the sig verification is  cream on top

**arnetheduck** 12:30
this is, as they call it, an "embarrassingly parallel" problem - in the coupled design, we more or less force serialization, which maybe is reasonable for "complexity" reasons - but it's worth keeping in view, specially if we want to increase blob sizes or do multiple blobs

**m.kalinin** 12:42
The spec states that a block can't be applied unless availability of the corresponding blob is verified. The outcome of parallel design is a node finishes processing a block before a blob is received if blob is bigger than a block. Considering execution payload verification it may actually be a good increase. But with 4844 I don't think we will sidecars bigger than 128KB, this is the limitation that 4844 design can't overcome, it is aimed to be removed by the full sharding.

**m.kalinin** 12:44
I think we need more accurate numbers and consider the complexity which parallel dissemination comes with. Probably, it's really worth to unbundle them

**realbigsean** 14:56
This is probably the best reference: https://notes.ethereum.org/RLOGb1hYQ0aWt3hcVgzhgQ?#Gossip

**realbigsean** 15:06
Yes this is currently being worked on but I don't think we have results yet. It could reveal that decoupling is necessary.

**inphi** 19:44
I'm not opposed to making a V3 version since this is causing some confusion. But couldn't clients avoid adding 4844 fields (or make them optional) in the V2 payload when processing Capella blocks?

**terencechain** 19:49
It can be done, but that'll take longer for Prysm to implement. We match the type with versioning. Harder to handle two types under the same version. Also, making them v3 gets us closer to the future, since it's unlikely to be v2 at this point

**inphi** 19:53
eh, it didn't take long to do this on devnet v[12]; using the engine API V1 types for the bellatrix -> 4844 upgrade. But I admit that it was messy code change.
Thanks for bringing this up, I'll update the spec to use V3.

**inphi** 20:05
<@607055410104500244> are you OK with having V3 methods to match the new `ExecutionPayloadV3`?

**realbigsean** 20:33
My understandings that the execution endpoints are meant to function across forks.  So if the V3 method serves V1 + V2 + V3 structs depending on the fork, that’d be what we currently expect.
 The point about having the V2 and V3 *structs* separate is that we want to make sure a populated V3 field is invalid for a V2 object. If we’re sent a non-null `excessDataGas` during cappella we’ll fail.

**inphi** 20:38
This isn't always the case. We have V2 APIs that do not support V1 structures because those APIs have withdrawals specific behavior. I originally thought we could overload the V2 methods for 4844 since we don't need special handling for 4844 payloads. Now I'd rather keep things consistent with the V3 payloads.

**terencechain** 20:41
Yes, I would prefer V3 structs to V3 end points. I dont think we need V3 to function across forks for devnet purpose

**realbigsean** 20:51
Yea I mean I don't think it's very clearly spec'd out.. but this PR essentially does this by making V2 objects able to represent V1 objects with null fields https://github.com/ethereum/execution-apis/pull/332

On the withdrawals testnet we query the same endpoints across forks now, but the execution spec versioning is a bit confusing to me so I'm OK with just working with <@363800010518822915>'s suggestion for now.. especially if that's already what's implemented for 4844 in geth


### 2022-12-06

**roberto.bayardo** 00:17
I've merged the time-based forking PR if you are ready to give it a try.

**timbeiko** 15:07
**4844 Implementers' Call in ~25 min (15:30 UTC)**
Agenda: https://github.com/ethereum/pm/issues/684
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**realbigsean** 18:17
I'm getting `"withdrawals": null`  in responses from geth for `engine_getPayloadV3` and `engine_getPayloadV2` where we'd expect them to be empty lists

**timbeiko** 21:55
Recording from this AM's call: https://youtu.be/2lSGS9weOv0


### 2022-12-07

**terencechain** 01:13
I'm getting `Could not connect to execution endpoint error=Post "http://localhost:8551": net/http: invalid header field value for "Authorization"` when interop with 4844-geth. Did anyone see the same?

**terencechain** 01:40
I can confirm this only happens on the eip4844 geth branch and not on the withdrawal or master geth branches. It happens after merging this commit. I'll look more into this

https://github.com/Inphi/prysm/pull/35

**inphi** 04:12
This should be fixed now. Lemme know if it works for you.

**roberto.bayardo** 05:21
do you see any panic or unusual errors in the geth logs?

**terencechain** 05:22
nothing, and I will check if there's any jwt related changes on geth tomorrow

**jimmygchen** 05:24
<@159152274659082240> <@898563924440543283> I'm not able to run interop with the latest geth version which has the shardingForkTime changes, does this need to be dynamically computed and added to geth genesis before starting interop?

**roberto.bayardo** 05:24
right the interop stuff no longer works with those changes as we need an updated CL client

**roberto.bayardo** 05:25
a bunch of changes going on in parallel ... hopefully we can start to converge again and then make all the interop tests start post-merge

**jimmygchen** 05:26
ah i see, thanks!

**roberto.bayardo** 05:38
Hmm, this might be similar to what Jimmy is seeing: the latest 4844 interop geth is no longer compatible with the older 4844 interop prysm which has fallen quite behind. So pulling in older commits from that prysm repo could prove problematic.

**dapplion** 07:59
Listening to call EIP-4844 Implementers' Call #7, want to double check: Is Geth or any EL ready to interop with a CL on eip-4844 rebased on capella?

**__flcl** 08:43
Nethermind is trying to confirm, a CL configuration to run post-merge network with shanghai/sharding fork applied instantly could help a lot

**dapplion** 08:47
Sure just set all *_FORK_EPOCH values here to 0. https://github.com/ethereum/consensus-specs/blob/9839ed49346a85f95af4f8b0cb9c4d98b2308af8/configs/mainnet.yaml#L52 AFAIK all clients can support boostraping from that

**dapplion** 08:53
Is your Prysm eip-4844 branch rebased on capella already? How far have you got interoping with Geth?

**tbenr** 09:37
<@456226577798135808> <@199561711278227457> I increased flashbots relay usage on goerli from 5k to 45k validators

**g11tech** 12:13
hi <@159152274659082240> , is the geth image/branch rebased on withdrawals available? we want to test full interop with everything activated

**inphi** 14:16
Yes. It's the `eip-4844` branch on this repo - https://github.com/mdehoog/go-ethereum/

**terencechain** 14:49
it is rebased, I've been trying to interop with geth but getting auth error with any engine calls, will look more into this today

**roberto.bayardo** 15:04
Let me know if I can help. I do expect there to be more issues in the geth fork since the latest changes have not yet been tested while interoperating with an appropriately updated CL client.  Hopefully any issues should be minor.

**bridge-bot** 15:36
<gakonst> > <gakonst>  replying to: 
 ```@testing4844_bot wrote: 
 <tbenr> @gakonst <@199561711278227457> I increased flashbots relay usage on goerli from 5k to 45k validators```
 Yooo

**bridge-bot** 15:36
<gakonst> Awesome

**bridge-bot** 15:36
<gakonst> > <gakonst>  replying to: 
 ```@testing4844_bot wrote: 
 <tbenr> @gakonst <@199561711278227457> I increased flashbots relay usage on goerli from 5k to 45k validators```
 @sourdzl wanna give it a try

**terencechain** 17:03
Yeah. I'm still trying to pin point the commit. `4ace6f3331a187408d9bef2eff1afc62c4e68523` works for me

**roberto.bayardo** 17:38
If you have a way I can repro I'm happy to jump in and help debug.

**terencechain** 18:43
Made this: https://hackmd.io/q1SLCaubTIWw_1zsEjW_Vg?view. Hope it's helpful

You dont need to start the validator client, it's enough to just start beacon node and geth to observe the error at startup

**roberto.bayardo** 21:26
In the process of firing this up, noticed in the genesis.json config you have shanghaiBlock whereas it should be shanghaiTime

**terencechain** 21:34
got it thanks, I'm working on simplifying the instructions too, it should be easier to produce where we just need a beacon node and geth to connect at start-up

**terencechain** 21:44
<@898563924440543283> I dont think the issue is on your end. It's most likely us. I was able to reproduce something similar on latest develop and latest geth on a different testnet: https://hackmd.io/@vianq8jgSjC9fiZvnjcAvw/rJqbHtRvs

**dcbuilder** 23:25
hello, could someone please give me an estimate whether a c5.2xlarge is enough to run devnet3? Wondering what specs would our infra need https://aws.amazon.com/ec2/instance-types/c5/

**inphi** 23:36
I think that machine size should suffice. The requirements for devnet3 are similar to what CL clients recommend. One other thing is an additional 100 GB disk for blob storage. Though I doubt devnet3 will be online long enough to require that much storage.


### 2022-12-08

**dcbuilder** 00:52
thanks

**g11tech** 05:16
it seems like its not scheduling shanghai/sharding hfs
[attachment: image.png]

**g11tech** 05:17
here is the corresponding geth genesis config
[attachment: image.png]

**inphi** 05:38
We're using block times to schedule hfs. The geth config should use `shanghaiTime` and `shardingForkTime` instead.

**g11tech** 05:38
ok, let me try with that

**g11tech** 05:41
getting this: I am assuming sharding is on V3 endpoints now? i think we missed that change
[attachment: image.png]

**inphi** 05:42
yeah it's on the V3 endpoints. We recently updated the blob extension PR to do this - https://github.com/ethereum/execution-apis/blob/ff95a01d34bcf4e0fb945baffc135271d84611c5/src/engine/blob-extension.md

**g11tech** 05:42
ok thanks!

**tersec** 10:26
for EIP4844 fork choice spec tests, the starting states have `forks` of `previous_version: 02000000, current_version: 04000000, epoch: 0)` -- is this intentional? it doesn't match what would happen in an actual network, and Nimbus sanity checks this

**tersec** 10:27
and https://github.com/ethereum/consensus-specs/issues/2902 was never fixed and basically no one cared, so that configuration doesn't even make sense

**__flcl** 11:33
Sure just set all FORK EPOCH values here

**kevaundray** 12:55
Precompile benchmarks

**realbigsean** 18:24
We got a lighthouse and geth local testnet working on this branch https://github.com/sigp/lighthouse/pull/3783. If anyone’s interested in trying it out, there’s some instructions on that PR, let me know if there are issues. It starts post-merge, and spawns a few lighthouse and geth pairs via a bunch of bash scripts. 

I’m interested in trying out any other EL’s that are ready (I think nethermind said they were ready on the last call?).

We’ll be working on porting this over to the interop repo so we can more easily test with other clients. On the last 4844 call it sounded like we wanted the interop repo to start post-merge ? If people are ok with that I’m happy to help work on that as well

**inphi** 19:39
I'm up for interop post merge only if all clients can support it. It's murky to me which clients can.

**inphi** 21:56
Build software better, together


### 2022-12-09

**terencechain** 00:46
Interop works between 4844 prysm and geth. Thanks <@898563924440543283> for the help. I'll work on documenting the steps tomorrow so more people can try

https://github.com/prysmaticlabs/prysm/pull/11621
[attachment: Screenshot_2022-12-08_at_4.42.18_PM.png]

**g11tech** 12:12
<@159152274659082240> , could you help me finding where geth's trusted setup file is, i think lodestar's and geths differ

**g11tech** 12:12
want to just copy over and  see if the things match

**bridge-bot** 12:14
<asn_d6> i suspect it's https://github.com/protolambda/go-kzg/blob/master/eth/trusted_setup.json

**g11tech** 12:16
so its just part of the go-kzg lib?

**bridge-bot** 12:16
<asn_d6> i think since https://github.com/mdehoog/go-ethereum/pull/59 that's the case

**bridge-bot** 12:17
<asn_d6> seems like #59 strips out the geth-specific trusted setup and inherits the go-kzg one. which is introduced here: https://github.com/protolambda/go-kzg/commit/e941ac64dde787324cab1099a2f9e8dd6b401acc#diff-accaf0d1cf514f50e76f5152c6642b7623b52a3bf2069603d6d6f12d247a58daR43

**bridge-bot** 12:17
<asn_d6> that's based on some rudimentary checking. good luck! :)

**g11tech** 12:18
ok thanks!

**kevaundray** 12:52
All of the clients should be using the one in the consensus-specs as of two or three weeks ago

**g11tech** 12:53
i am trying to submit a tx to geth and it says kzg invalid

**g11tech** 12:53
so was wondering

**g11tech** 12:54
branch i am using is <@159152274659082240> 's fork eip-4844 which is withdrawals rebased

**kevaundray** 12:54
So you are making a blob proof with lodestar via c-kzg and verifying the blob proof via geth?

**g11tech** 12:56
i am using <@403636673914863626> 's work https://github.com/ethereumjs/ethereumjs-monorepo/pull/2349/files#diff-8c2051d1c38e267882e001fac5dee3e8267faad65d95197dcb143c430a54f441

**g11tech** 12:56
on generating the tx

**g11tech** 12:58
which is using c-kzg

**g11tech** 12:58
and trying to post this to geth<>lodestar interop

**kevaundray** 12:58
It uses the dependency c-kzg 1.0.7, might need to ping Dan to see if he cut a new release with the recent changes

**g11tech** 12:58
geth doesn't accept this and says ```
{
  jsonrpc: '2.0',
  id: 2,
  error: { code: -32000, message: 'failed to verify kzg' }
}
```

**kevaundray** 12:59
Im on mobile right now, so I can’t check

**g11tech** 13:00
but we/ethereumjs are externally loading the kzg setup file, which seems to be updated one i think

**g11tech** 13:00
let me double check with consensus specs

**kevaundray** 13:01
The cryptography also changed slightly just recently, go-kzg should be using the updated one and if the node dependency was not updated, then I suspect that c-kzg 1.0.7 might be the wrong one

**g11tech** 13:01
ahhh ok

**kevaundray** 13:02
Is it possible for you to work around for now as this is something for the cryptographers to deal (or whoever is maintaining the c-kzg libs) with? Or is it a hard blocker?

**acolytec3** 13:24
I can try rebuilding the node bindings.  Is the c-kzg library master branch the one we should use?

**g11tech** 13:26
yea its a blocker unfortunately 😦

**kevaundray** 15:20
Yep!

**acolytec3** 15:20
ok, will give it a shot

**terencechain** 15:29
Are we using https://github.com/ethereum/consensus-specs/pull/3145 yet? cc <@898563924440543283>

**inphi** 15:46
yup

**inphi** 15:46
at least geth uses this anyways

**terencechain** 15:50
Finding it odd that prysm is using the old value but "nothing is failing".  I haven't sent any blobs though, that's probably why

**inphi** 15:51
that's probably why. You won't see any problems until you send >4 blobs in a tx/block

**terencechain** 16:15
Here is how to getup geth and prysm (256 validators) for a local devnet: https://hackmd.io/q1SLCaubTIWw_1zsEjW_Vg?view

Let me know if there's any questions. I'll work on sync today. Saw a few subscription errors. I think we still need some work there

**g11tech** 16:25
i think there is again bug introduced in the latest commit on this branch, engine api doesnt start at specified engine port

**g11tech** 16:26
and instead gives this suspicious looking log
[attachment: image.png]

**g11tech** 16:27
where it starts normal eth_ at 8545, closes it and then throws error that port is occupied (no other client is running occupyting the port)

**g11tech** 16:28
the previous commit of 6 december, worked fine to start the interop

**inphi** 16:29
thanks for the report. Taking a look.

**inphi** 16:54
The latest eip-4844 branch merges upstream geth changes. This changes the default behavior of geth a bit. Geth now launches an authenticated RPC server for the engine API. Please ensure that your `--authrpc.port` isn't set to `8545`.

**inphi** 16:55
(or ensure that the unauthenticated `--http.port` isn't set to  `8545`)

**terencechain** 18:28
hi <@415109946682769408>, when is the next spec & spec test release?


### 2022-12-10

**hsiaowei** 02:00
Sorry about the delay. I think early-mid next week so that we can include more Capella updates+tests. Is it blocking eip-4844 interop due to PR#3145?. If it's urgent, I can make another hotfix with #3145 this weekend.

**terencechain** 02:16
It's not blocking! Next week is good. Just curious about timeline. Thank you!


### 2022-12-13

**realbigsean** 14:50
Won’t be able to make the call today but Pawan will be on for LH

**timbeiko** 15:00
**4844 call in 30m**: https://github.com/ethereum/pm/issues/686

**g11tech** 15:18
but geth generally works `--http.port 8545 --authrpc.port 8551` and this is the setting that we run geth with

**g11tech** 15:24
and it worked at this commit
[attachment: image.png]

**g11tech** 15:25
although submitting a blob tx to geth resulted in  this error: ```
{
  jsonrpc: '2.0',
  id: 2,
  error: { code: -32000, message: 'failed to verify kzg' }
}
```

**kevaundray** 16:13
<@360491619402776577> mentioned in the call about taking N iterations on the average case, since the "worse case" changes per run and is not influenced by the input, what do you think? (For the 4844 precompile)

**kevaundray** 22:40
<@792822129019584562> or <@403636673914863626> Dan Coffman released v1.0.8 which now includes the verifyKzgProof. I ran that version through the test vectors and it passes, so it should be interopable with go-kzg

**acolytec3** 23:10
Awesome! Just saw the update so will incorporate into our code tomorrow and proceed with the remaining bits of the spec we haven't implemented and then test our transaction code against Geth to validate


### 2022-12-14

**g11tech** 07:58
super! will try it out

**g11tech** 09:55
hey <@427491045308235776> ! i am able to now get the tx generated using ethereumjs's tx generator and included by geth<>lodestar on this geth commit: `c4b56fddf79f13147ede662549b325f770800cb7` 
! cc <@403636673914863626> <@688748669268132001> <@578356786889752586> !

**kevaundray** 10:00
Great! Let me know if you have anymore problems 🙂

**g11tech** 10:00
i might still have problem starting geth  on latest commit

**g11tech** 10:00
this one

**g11tech** 10:01
commit i tested on was a previous one which was working

**kevaundray** 10:20
I haven't looked into launching clients or the interop code, so cc Inphi/Roberto/Marius 😄

**inphi** 15:40
<@792822129019584562> i'm unable to reproduce the port bind issue. Could you post the full set of flags you're using to launch geth?

**g11tech** 16:19
ok, let me try on latest

**g11tech** 16:29
```
docker run --rm -u 1000:1000 --name custom-execution --network host -v /home/user/l4844/lodestar/packages/beacon-node/lodestar-test-4844m4Zypw:/data g11tech/geth:4844-c3121 --http -http.api engine,net,eth,miner --http.port 8545 --authrpc.port 8545 --authrpc.jwtsecret /data/jwtsecret --allow-insecure-unlock --unlock 0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b --password /data/password.txt --datadir /data/geth --syncmode full --verbosity 4
```

**g11tech** 16:29
aahh sorry i see where its being messed up

**g11tech** 16:41
yes it all works good now! thanks <@159152274659082240> , there was some remnant hiding in plain sight from the time when 4844 branch worked on 8545 only

**g11tech** 16:45
one Question: does this branch take `shardingTime`/`shanghaiForkTime` or `shardingBlock`/`shanghaiForkBlock`?

**inphi** 16:45
It takes `shardingTime/shanghaiForkTime`


### 2022-12-15

**gezero** 12:52
sorry for bothering, I am from besu, trying to get the ssz encoding for transaction network payload up and running. I am using these test vectors https://github.com/Inphi/blob-utils/blob/master/resources/eip4844_test_vectors_sample_1.json, but it seams to me that the `max_fee_per_data_gas` field is missing from the vectors. Can someone confirm if these transactions network payloads are valid? if not, can someone share their test vectors please?

**inphi** 16:08
hi gezero. The test vectors are out of date. I'll update them in a moment.

**robocopsgonemad** 20:08
speaking of test vectors... I am working on the KZGPointEval pre-compile for Besu. I saw these https://github.com/holiman/go-ethereum/blob/50fed98730f6ddbb376936adc5149a1af1644c0d/core/vm/testdata/precompiles/fail-pointEvaluation.json and was going to use them in Besu, but i can't seem to find the corresponding trusted setup that goes with them.  I tried both the 4bit and 4096bit ones to no avail, though it is very possible i'm doing something else wrong.

**robocopsgonemad** 20:25
i'm pretty sure it is the 4bit setup. i have about 25 of 'em failing exceptionally, the others fail as expected.

**kevaundray** 21:01
Can you give an example of failing exceptionally? maybe there is an error message or something?

**kevaundray** 21:03
If you have the wrong setup, then they should all fail as expected. The way to figure out if you have the wrong setup would be to try it on input that should pass.

If failing exceptionally means that an exception is raised, then I think thats possibly a bug in the cryptography code, since it should be able to handle malformed points

**robocopsgonemad** 21:11
yes, i mean the later. all of the exceptional failures seem to have a problem with the bytes_to_g1 function:  https://github.com/ethereum/c-kzg-4844/blob/1768321fc386973a4dd0b299d307327ce3db03b6/src/c_kzg_4844.c#L761

**robocopsgonemad** 21:12
error messages are all `There was an error while converting commitment bytes to g1: C_KZG_BADARGS`

**robocopsgonemad** 21:12
sometimes proof instead of commitment though

**robocopsgonemad** 21:16
and when it complains of proof, is is aligning with an expected error that contains "kzg proof" in it per the geth vectors.

**kevaundray** 21:40
Ah it seems that the exception is being thrown in the wrapper code, so `bytes_to_g1` is return `C_KZG_BADARGS` to the java wrapper, then the java wrapper is returning an exception

**robocopsgonemad** 21:40
i think it is doing the right thing, it is just inconsistent and confusing with the messaging

**kevaundray** 21:40
I think it makes sense to return a false here instead of throwing, though I haven't coded in java for a while, so maybe throwing here is the correct option

**kevaundray** 21:41
Would it be consistent if that method never threw and simply returned a false value if anything was wrong with the input?

**robocopsgonemad** 21:41
yes, it would

**robocopsgonemad** 21:42
however, we then become blind as to why.  might be ok though? i'm curious how geth is doing it.

**robocopsgonemad** 21:42
seems like their vectors include expected error messages. we'd need to get those through exceptions.

**kevaundray** 21:43
In geth, there is an error object. If you check those test vectors, the error object has a string which tells you what the error is

**kevaundray** 21:47
Since in golang, an error is just another type that gets returned. 

Though I don't think it would be good to have the code try to use the exact same error messages as in geth/the test vectors since those strings are not stable afaik. 

The essence of those error messages are helpful though (maybe this is what you originally meant)

**robocopsgonemad** 21:52
right now the wrapper returns a bool and maybe throws an exception. we could change to a struct return type and include the error optionally there

**kevaundray** 21:54
Yeah I think thats a good idea.

For visibility, here is the passing test from that repo:  <https://github.com/holiman/go-ethereum/blob/50fed98730f6ddbb376936adc5149a1af1644c0d/core/vm/testdata/precompiles/pointEvaluation.json>

It seems to be a bit out of date, since it does not specify a return value in "Expected", if it passes. 

If that fails, I can increase the scope of the cryptography test vectors to also include the precompile with version hashing etc

**robocopsgonemad** 21:55
I can talk to Stefan about this, it seems he's contributing to the java binding.

**kevaundray** 21:55
<@641548687813902336> linking  for visibility... ahh nevermind Justin can talk to you


### 2022-12-16

**robocopsgonemad** 13:16
is there going to be a .dll build of the KZGlibrary for windows users?

**pietjepuk** 13:21
Isn't there already? Or is this not the repo you're referring to https://github.com/ethereum/c-kzg-4844/suites/9880664201/artifacts/476995124

**inphi** 15:33
<@386930523815149571> the test vectors are updated - https://github.com/Inphi/blob-utils/blob/master/resources/eip4844_test_vectors_sample_1.json

**__flcl** 22:03
Just to be precise, the build is for the simplified version(sort of façade https://github.com/ethereum/c-kzg-4844/blob/main/bindings/csharp/ckzg.h).
There are macos/linux and arm builds also, and it's unstable for linux, I'm fixing that

**kanagwa** 23:47
Hi, is there a Rust crate with EIP-4844 types?

**kanagwa** 23:48
Would be great to have both EL/CL types


### 2022-12-17

**sproul** 00:03
just DMed you info on how to use Lighthouse as a dependency

**kanagwa** 00:03
Thank you for the quick answer Michael

**kanagwa** 00:04
> we don’t publish the crate to crates.io but you can pull the consensus/types crate from Lighthouse by adding a types dependency pointing at the Lighthouse github repo (the eip4844 branch). You need to use some patch overrides to make sure all the dependency versions match, there’s an example of this here: https://github.com/michaelsproul/blockdreamer/blob/main/Cargo.toml

Sharing here for reference.

**elessar.eth** 13:53
Hey everyone, I'm running Lighthouse local testnet and I was  wondering if there's a script or tool I can use to create and send blob txs 🤔

**inphi** 14:25
hey <@460149781562523650> . you can use blob-utils to send blob transactions - https://github.com/Inphi/blob-utils

**elessar.eth** 15:02
Hey inphi, it seems not to be working, I'll dm you to not clutter the chat

**__flcl** 18:14
Works fine with some adjustments, thanks! Geth + prysm + nethermind => 4844-v3. I can share shell scripts made for convenience if someone needs

**inphi** 19:00
Nice FLCL. lfg!

**jessepollak** 20:20
🙌🏼🙌🏼🙌🏼🙌🏼

**__flcl** 22:05
||Kudos from you guys is better than any NFT||


### 2022-12-19

**__flcl** 15:33
I saw a mention of devops for V3 somewhere, but I can't find the thread. Does an EL need to be added to some ansible/compose? Just to appear in the interop repo seems not enough.

**inphi** 15:35
<@277500722655002624> OP Labs and Coinbase will be doing the devops for v3.


### 2022-12-20

**terencechain** 08:10
I wrote down some quick notes on how 4844 impacts mev builders, relayers and mev-boost. What are the technical externalities and what to watch out for. Questions welcome. https://arbitrum.notion.site/4844-with-builders-and-relayers-983d73528390468c89edb3f8be2ed482

**bridge-bot** 14:33
<henridf> does anyone have testcases for BeaconBlockAndBlobsSidecar gossip validation?

**jessepollak** 15:21
Reminder that i won’t be around today because i’m heading in to wrist surgery. Thanks everyone for their hard work! 🙏🏼

**kevaundray** 15:22
All the best with your wrist surgery 🙏

**robocopsgonemad** 15:25
so it is, thanks! where did you find that? i didn't see it under releases/packages etc.

**pietjepuk** 15:26
just looking through the github actions (and their artifacts)

**robocopsgonemad** 15:26
is anyone working on reftests for the KZG precompile?

**robocopsgonemad** 15:30
and is todays call cancelled?

**philngo** 15:31
Call is on now

**kevaundray** 15:32
I have reftests for the `verify_kzg_proof` function which I think Stefan already integrated into your java wrapper. 

I can add the precompile since its just a few more lines, though I've been hesitant since I was not sure if they should be coupled with the cryptography test vectors

**robocopsgonemad** 15:33
my calendar must be borked....

**philngo** 15:34
https://ethereumfoundation.zoom.us/j/84746360696?pwd=V1BrS0xGTTZubTgvbGlrcTdJQzdqZz09

**robocopsgonemad** 15:34
i'm good, thx. iCal import was wrong (out of date?)

**robocopsgonemad** 15:40
I was thinking more along the lines of a test here:  https://github.com/ethereum/tests/tree/develop/GeneralStateTests/stPreCompiledContracts2

**kevaundray** 15:43
Oh I see, I don't think anyone is working on tests like that. 

I was referring to something closer to https://github.com/holiman/go-ethereum/blob/50fed98730f6ddbb376936adc5149a1af1644c0d/core/vm/testdata/precompiles/pointEvaluation.json

**robocopsgonemad** 15:43
awesome, thx kev. will suggest it on the call

**g11tech** 16:20
<@159152274659082240> could you re-share link to the current devnet config/hackmd 🙏

**inphi** 16:20
yeah in a bit...

**inphi** 16:41
@here Devnet 3 (tentative) is up and running. I've written a guide on how to interact with it - https://hackmd.io/@inphi/Hk_cLBJFo. 
We're only running one type of node combination; geth/prysm. I'd like to add more client interops to the devnet soon. This devnet is _tentative_ as running only a EL/CL interop can hide consensus failures that would arise if the network contains multiple client implementations. Once we get another EL/CL client added to the network, we can make it official.

Client devs: Please attempt to peer with devnet 3 and let me know if you run into any consensus issues. Feel free to run experiments on the devnet, just try not to get your nodes banned.

Peering with the devnet using Prysm doesn't work right now due to an issue with historical syncing on the client-side. Once the issues have been fixed, I'll update the guide with instructions on how to peer with the devnet using Prysm. However, other clients that have fully implemented the devnet-3 spec should be able to peer with the network.

Thanks to everyone that made this possible. Let's get at least 2 more clients into the mix before the holidays.

**g11tech** 18:43
can you share me what geth docker image you are using if you have pushed it to dockerhub/some registry?, will try to run lodestar with same image

**g11tech** 18:45
also is capella withdrawals enabled or is the newtwork running them with disabled?

**roberto.bayardo** 19:58
Withdrawals need to technically be enabled I believe as the 4844 execution apis assume withdrawals, but they may not fully work if you try to execute one.

**inphi** 20:19
geth is `inphi/geth:eip-4844` on docker hub.

**jimmygchen** 23:18
Hey <@159152274659082240>, where is the `testnet` preset used here defined?
https://github.com/Inphi/eip4844-testnet/blob/devnet-3/config.yml#L2

**inphi** 23:19
That should be `mainnet` not `testnet`. The devnet is based off of mainnet's.

**jimmygchen** 23:19
Thanks!


### 2022-12-21

**terencechain** 00:03
Update: Prysm has an issue on devnet3, its having trouble syncing past 2000 due to rate limiter is getting shared between block and blob. Peers will getting dropped after a while. I'll attemp to fix this today

**g11tech** 09:10
am getting invalid stateroot as soon as capella starts
[attachment: image.png]

**g11tech** 09:12
does this testnet includes bounded withdrawals?

**terencechain** 09:18
iirc withdrawal is treated as no-op

**terencechain** 09:18
are you passing the latest spec test?

**g11tech** 09:18
so disabled withdrawals?

**g11tech** 09:19
yes by disabling withdrawals in spec tests via some configuration

**g11tech** 09:19
thats why i asked this but from reply i inferred that withdrawals is enabled

**terencechain** 09:22
Prysm follows the spec here
[attachment: IMG_4949.png]

**terencechain** 09:22
If people want withdrawal we can restart devnet with withdrawal enabled

**g11tech** 09:23
ok, let me disable withdrawals and try to sync, but it would be good that we now run with proper withdrawals

**g11tech** 09:24
yes am able to sync past capella now

**g11tech** 09:26
am getting stuck on slot 159, so not syncing slot 160

**terencechain** 09:27
Maybe we can run withdrawals starting devnet4. Withdrawal also has alignment issues such as blockValue and bounded check. It will be good to wait for it to be more stable

**terencechain** 09:27
What is the error?

**g11tech** 09:27
ahh getting this error
[attachment: image.png]

**terencechain** 09:28
Ah forkDigest. <@159152274659082240> and I were talking about it

**terencechain** 09:28
I haven't had time. I'll look into it soon

**g11tech** 09:56
these are the forkdigest mappings we got: ```typescript
{
  forkNameByForkDigest: Map(5) {
    '30dcb640' => 'phase0',
    '77fcecf8' => 'altair',
    '48f5acb3' => 'bellatrix',
    '47052036' => 'capella',
    '3715b697' => 'eip4844'
  },

```

**g11tech** 10:19
one other thing, the config.yaml in the config, can we restore PRESET_BASE to mainnet, CONFIG_NAME can stay testnet i guess

**g11tech** 10:21
also i guess now am being rate limited  with all the random experiments i been trying 😅

**terencechain** 10:26
Yeah prysm is being really strict, pushed a fix in the morning

**terencechain** 10:26
Need to update nodes cc <@159152274659082240>

**terencechain** 13:14
This matches what I have locally

**g11tech** 13:16
okk, so how would we be getting the `5cff0600` in req/res response 🤔

**terencechain** 13:21
this is what I got from peer `16Uiu2HAm1oEch6uXffoGZ32kPTiyjycfX9yDuBJSWtmagBSk9HTN`. Not sure who that is
```
local   3715b697
remote  4a26c58b
```

**terencechain** 13:21
I think we should set up a real bootnode

**g11tech** 13:22
so bad remote here as well

**g11tech** 13:22
i got this `5cff0600` from the first enr which was listed in the hackmd i think

**g11tech** 15:01
<@159152274659082240> / <@427491045308235776> i was trying to generate a tx test for minimal preset for lodestar using java script binding for c-kzg, but i discovered that FIELD_ELEMENTS_PER_BLOB is hardcoded , would it be possible to have an "init" function which can set these values in the lib, else we should just make the minimal preset value for FIELD_ELEMENTS_PER_BLOB same as mainnet

**inphi** 15:20
I don't see your peer connection or request on the first enr node. Not sure where that fork digest comes from. Could you try using the other two enrs?

**inphi** 15:48
I think i see the issue. A context isn't written in the response. <@363800010518822915> according to the code this is because `blobs_sidecar_by_range` uses the `v1` schema. Though I don't see this behavior explained in the spec. Shouldn't the fork digest always be included after atlair regardless of the schema version?

**inphi** 15:49
So the invalid context you were seeing is probably the first 4 bytes of the `BlobsSidecar` message.

**realbigsean** 16:23
Yea this also wasn't clear to me ^ I think we might as well include context bytes even though we don't technically need them so long as blobs exist in one fork

**realbigsean** 16:25
we should probably include context bytes to future proof it .. I'm not sure if this necessitates this becoming a V2? or if we can just label it a V1 and be explicit it includes context bytes?

**inphi** 16:26
yup let's do that. Leaving it as V1 with context.

**g11tech** 16:28
that way there would be no need for v2 😆

**kevaundray** 17:24
I don’t think you can make the minimal preset the same as Mainnet because the minimal one is used for performance purposes.

I asked Dan a week or so ago about this and it would require you to rebuild the bindings because that constant is hardcoded at compile time

**kevaundray** 17:24
So it’s possible to have a minimal npm package and a Mainnet npm package, but that’s quite messy imo

**g11tech** 17:35
yes it would be super messy,  but apart from spec tests, it effectively undermines using the minimal so the compile time setting is not ideal. i think the better UX would be to specify the values on init/loading the lib, but i am not sure how much work it would be to make them dynamic

**kevaundray** 18:30
Its a property of the c library, so its a bit of effort to config that at runtime. I can look into solutions and get back to you 🙂 

In the meantime I guess you can use mainnet preset and its not a hard blocker?

**g11tech** 18:35
yes, its not a blocker and probably can figure out a way to overrdde it in my tests
and thanks for looking into this 🙏

**bridge-bot** 18:47
<asn_d6> we could make it a dynamic parameter the same way the trusted setup is loaded in runtime but we should have a strong reason for it. feature bloating the c lib is no bueno. (apart from the extra function we would also probably need to add a bunch of sanity checks to make sure that the specified parameter is reasonable)

**g11tech** 19:09
^^^ agreed, then we should just do away with differences in minimal and mainnet settings

**kevaundray** 19:10
I think they were there for a reason related to the consensus-specs being in python

**g11tech** 19:23
how are the other go/rust libs dealing with it?

**realbigsean** 19:38
pawan is sick, but I think he's adding a compile time flag for the minimal and mainnet `FIELD_ELEMENTS_PER_BLOB` config to the rust bindings

**realbigsean** 19:56
https://github.com/ethereum/c-kzg-4844/pull/16


### 2022-12-22

**inphi** 23:26
We just merged a change to the interop repo that integrates Lighthouse and it's passing tests.
huge shoutout to <@466006586477772831> and <@607055410104500244> for getting this done.

**jimmygchen** 23:32
Thanks for your help and great work! 🥳   <@159152274659082240>


### 2022-12-23

**jessepollak** 00:39
Way to go y'all - awesome news

**terencechain** 01:10
This is weird. my node is requesting blobs from `16Uiu2HAkwy4MJBLsCvmuPwrfVX9GqNiGeppshnsbn2BgKskCtRDE`, the peer keeps returning 0 blobs instead of returning any error. Anyone else seeing this?

**inphi** 04:46
I only see this for slots that did not process any blobs. which RPC is returning 0 blobs?

**terencechain** 04:59
this is `blobs_by_range`

**inphi** 05:01
There aren't any blobs until slot 1637. Unless your request includes that then this is expected. In the same way nodes respond with 0 blocks for missed slots

**terencechain** 05:03
Currently prysm replies empty blobs, I'm guessing that's the wrong behavior then

**inphi** 05:03
Yeah that's wrong behavior.

**inphi** 05:04
tho the peer ID you posted was patched recently to not respond with empty blobs. Made a change while debugging issues syncing with lodestar. I haven't deployed the fix to the other nodes in the devnet tho

**terencechain** 05:07
Worth clarifying this in the spec that we should not be sending empty blobs? 

It's a little confusing because validators do gossip empty sidecar along side block

**terencechain** 05:07
Happy to open a draft PR

**inphi** 05:07
Yup, please do. Thanks.

**terencechain** 05:21
Stiill something smells here, if we dont reply back empty blob, how could a node confidently validate that a chain has a data but it's just an empty data. Meaning `is_data_available` is not `false` for a slot with empty blob. I think there is a missing distinction here

**terencechain** 05:22
Ex:
 - Ask peer for blob at slot N
 - Peer replies nothing
 - how can I tell if the blob is missing or the blob is empty

**terencechain** 05:23
i suppose i can look at block's kzg commitments and decide

**inphi** 05:23
i guess it depends on what you mean by empty blob.

**inphi** 05:24
>  - how can I tell if the blob is missing or the blob is empty
isn't this the same thing?

**inphi** 05:26
I see what you mean. You can tell whether there should be a blob or not for a given slot by checking the kzg commitments in the beacon block.

**terencechain** 05:26
Yep. I'll do that. Thanks for talking me through this

**inphi** 05:27
np. this is probably worth clarifying in the spec as <@792822129019584562> asked a similar question earlier.

**terencechain** 06:07
https://github.com/ethereum/consensus-specs/pull/3174 🙏

**g11tech** 07:02
i think it would be just sufficient if we change it to `"blobs_sidecar" **may be** skipped.` since someone sending a valid empty sidecar will not hurt


### 2022-12-24

**terencechain** 00:59
Heads up, we probably want to support this moving forward or else it could become a nighmare for the code to rebase on top of capella: https://github.com/ethereum/execution-apis/pull/314/files

Once it's merged, I'll open an engine API PR to align that with v3 endpoint

**terencechain** 03:43
Also, do we want https://github.com/ethereum/consensus-specs/pull/3095 ? I'd love to include this and blockValue for devnet3 so it'll make the rebasing life easier down the line. Perhaps we can name the current devnet3 as pre-devnet3 and do another devnet3 with the latest engine api and withdrawal spec

**g11tech** 08:17
yes pls for above two PRs, they are already part of lodestar code base, for 314, we also have some handling for old format, but it would be difficult to revert 3095 and have withdrawals

**g11tech** 08:17
so for devnet 4, i vote for withdrawals enabled with both PRs included

**__flcl** 16:01
Hi! Prysm says no peers for any devnet, what can it be? Can it be a a peer ban or like that? I check all the options  --bootstrap-node, yaml and ssz configs

**terencechain** 16:06
Yeah we need to fix the rate limiter

**inphi** 17:12
<@277500722655002624> the rate limiter is disabled for `enr:-MK4QEQUiHckAlC6duc6G8WhYTG6bhFIcoeJgln3JCkoU7CoIfTMychYanKew-KnbwRk1xZusLJk6fKMwk_Q0h97Ih6GAYU7UzG4h2F0dG5ldHOIAAAAAAAAAACEZXRoMpA3FbaXIAAAk___________gmlkgnY0gmlwhCJ5ITWJc2VjcDI1NmsxoQIlwaxycUgJ_Ht4lYdDlInbIuRxu0HcHcFbu0D7As2SLYhzeW5jbmV0cwCDdGNwgjLIg3VkcIIu4A`. You should be able to connect to it unless your IP got banned 😨

**__flcl** 17:24
It works! Many thanks!

**__flcl** 18:19
It works Many thanks


### 2022-12-26

**m.kalinin** 11:31
The PR is merged

**acolytec3** 19:53
I'm researching an issue where EthereumJS is producing a different state root than geth for block 1543 on devnet-3.  There's a single blob transaction with a single blob attached to it in this block but I'm noticing some odd errors.  1) If I call `debug_traceTransaction` with geth for the one transaction in the block, it returns an error of `block data gas exceeded` which doesn't seem correct since there's only 1 blob in the block.  2) If I call `eth_getBalance` on the sending account for the transaction on the previous block, I get a reported balance but Geth throws an error about missing trie nodes if I query the balance for the same account on block 1543 or later

**acolytec3** 19:56
I'm using the geth docker image from `eip4844-testnet` repo so curious if I'm imagining this or if it's possible geth is computing the data gas wrong somehow internally?

**acolytec3** 20:10
<@159152274659082240> is that something you could look at?

**acolytec3** 20:11
the tx in question is `0x45319d0c79c68f2795a627318fc908edbdbccd702bd5539ed00ce568fd58ba73`


### 2022-12-27

**terencechain** 00:30
https://github.com/ethereum/execution-apis/pull/341 thanks! 🙏

**terencechain** 07:02
https://github.com/ethereum/execution-apis/pull/342 another one 🙏


### 2022-12-29

**inphi** 02:37
thanks. Yeah I'm seeing the same behavior too. Weird thing is that account state becomes inaccessible only after several thousand blocks get imported. Not sure exactly what's going on but I'll take a look at it.

**acolytec3** 02:40
Thanks!

**terencechain** 02:49
https://github.com/ethereum/consensus-specs/pull/3181

**inphi** 04:02
<@403636673914863626> I've updated the docker image at `inphi/geth:eip-4844` with a fix for the debug tracer error. As for the account balance issue, try running geth with `--gcmode=archive`. I think the issue was that the old state was getting deleted.


### 2022-12-30

**acolytec3** 00:40
Thanks!  Works now.  Also, I was finally able to sync the entirety of devnet-3 up to the head slot/block with the EthereumJS client <> Lodestar

**g11tech** 07:59
yes even i can sync the devnet 3 with ethereumjs <> lodestar 🚀
[attachment: image.png]

**g11tech** 07:59
calls for a tweet! 😆

**g11tech** 07:59
amazing work <@403636673914863626>

**jessepollak** 16:07
LFG - awesome work y'all.


### 2023-01-01

**dcbuilder** 20:06
gm everyone and happy new year🎉! I have an EC2 instance on AWS. Happy to run any client combination on devnet3 to help test interop🙂


### 2023-01-02

**timbeiko** 22:37
Happy new year! 4844 calls are back tomorrow 15:30 UTC 😄 See you then!

https://github.com/ethereum/pm/issues/701


### 2023-01-03

**timbeiko** 15:34
Oops - zoom above was wrong - please use https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**timbeiko** 15:35
cc: <@203220829473996800> <@415548822983278593> <@827653956955406406> & everyone else 😅


### 2023-01-04

**g11tech** 11:09
<@159152274659082240> / <@363800010518822915>  since we are rebasing on capella, now the the getpayload will have the {blockValue,executionPayload} respose structure ?

**terencechain** 13:57
Yes for devnet 4

**realbigsean** 14:01
<@466006586477772831> made a docker-compose setup for  geth + lighthouse on devnet 3 if people are interested https://github.com/jimmygchen/devnet-v3

**pawandhananjay** 15:30
do we have any hive tests for 4844?

**henridf** 15:47
Question on  `BeaconBlocksByRoot`  and `BeaconBlockAndBlobsSidecarByRoot` RPCs. If `BeaconBlocksByRoot` is called with a post-`EIP4844_FORK_EPOCH` root, what should the RPC return ? And likewise if `BeaconBlockAndBlobsSidecarByRoot` is called with a pre-`EIP4844_FORK_EPOCH`  root?

**realbigsean** 17:39
> BeaconBlocksByRoot is called with a post-EIP4844_FORK_EPOCH root

My assumption has been that this should just return the beacon block

> BeaconBlockAndBlobsSidecarByRoot is called with a pre-EIP4844_FORK_EPOCH  root

This one I think is sepc'd out as a `Resource Unavailable`, right?

**henridf** 17:51
> My assumption has been that this should just return the beacon block

If we go with that, I think this phrasing should be removed/clarified
`After EIP4844_FORK_EPOCH, BeaconBlocksByRootV2 is replaced by BeaconBlockAndBlobsSidecarByRootV1`

**henridf** 17:56
> This one I think is sepc'd out as a Resource Unavailable, right?

Oh right! I misread that. Ok so this one is clear in the spec. So with that clarified, it seems a little inconsistent with phase0/BeaconBlockByRange, where you return Resource Unavailable if you are unable to answer requests _within_  MIN_EPOCHS_FOR_BLOCK_REQUESTS, and you get descored/disconnected as a results. But that's a separate issue.

**protolambda** 20:50
not yet, but soon-ish. Will have time end this week to update the libs/tools in Hive for 4844 support


### 2023-01-07

**terencechain** 16:52
Prysm passes latest consensus spec tests with withdrawal enabled + historical summaires

**terencechain** 16:53
Only thing left is adding blockValue to getPayload API. <@898563924440543283> is that in your latest geth branch?

**__flcl** 18:32
CL-side calculates hashes using ssz merkle root, right? Do you guys calculate hash for a transaction for any needs or you just pick what EL says?

**roberto.bayardo** 19:33
oh didn't realize that was missing, let me look into it.


### 2023-01-09

**g11tech** 11:03
on EL side, if the EL is also rebased on capella devnet targets, these EIPs should be also part of next devnet (in shanghai activation) (from https://notes.ethereum.org/@parithosh/zhejiang-testnet-spec): ```
EIP-3651: Warm COINBASE
EIP-3855 : PUSH0
EIP-3860 : Limit/meter initcode
```

**g11tech** 11:05
yes (to CL using ssz for roots/hashes), but i don't think CL worries itself with transaction hash calc, but ELs should be in consensus (for tx broadcasting and for tx reference/signing)

**robocopsgonemad** 19:24
does anyone have a copy of <@203220829473996800> slides from Paris? as seen here: https://www.youtube.com/watch?v=KQ_kIlxg3QA

**protolambda** 21:03
Old slides, things may have changed a little. I would watch back the devcon presentation instead: https://www.youtube.com/watch?v=8L2C6RDMV9Q&t=3095s

**terencechain** 22:13
<@898563924440543283> <@159152274659082240> blockValue unmarshal fails for me. I think you are missing this: https://github.com/ethereum/go-ethereum/commit/561f8e6cbcbcdf2b31f4cebb92b23db69fb57101

**roberto.bayardo** 23:28
yep looks that way!

**roberto.bayardo** 23:43
https://github.com/mdehoog/go-ethereum/pull/89


### 2023-01-10

**inphi** 22:54
Yup, the CL computes a merkle root of the txs. It doesn't use the transaction hash.


### 2023-01-11

**jimmygchen** 01:17
We've had a some previous discussions on whether we introduce a `submitBlindedBlockV2` or reuse existing `submitBlindedBlock` for the builder flow. The current proposal is to reuse the existing endpoint (although we may want to add consensus version to request header), <@792822129019584562> raised that adding a V2 would be a lot cleaner (I'm assuming in the CL). I'd be interested to hear if there's any strong opinions on this?
https://github.com/ethereum/builder-specs/pull/61

**jimmygchen** 01:18
cc <@539495253418180618> <@340345049063882753>

**ajsutton** 02:32
The other hard forks have used the existing api. I don’t see any reason we wouldn’t just follow that existing pattern now. It would be bad to have to have a new api for very hard fork.

**jimmygchen** 02:45
Yeah I agree. I think the argument is that it now returns the payload in a different structure (and not just adding a field), and makes type handling more complicated. Maybe I'm missing something but I don't see this as a major concern if CL needs to handle the payload differently anyway. However, I think we might want to include consensus version in the request payload - there is an open mev-boost PR to decode using Capella and fallback to Bellatrix, but this would get more complicated when the payload changes again in 4844. Would be nice to adopt the existing pattern of using the consensus version header to determine how to parse it

**g11tech** 07:24
adding version (fork) is a good thing, plus if the response structure is changing, i would prefer to version(v2) the api for cleaner and straightforward typing (and hence cleaner and more maintainable code)

**ralexstokes** 15:20
i think the versioning rules are clear on the beacon API specs docs: https://ethereum.github.io/beacon-APIs/ (just top of the page here)

**ralexstokes** 15:20
if we want to change those rules we can have that discussion but that happens separately from the capella and 4844 work that needs to happen in parallel anyway

**ralexstokes** 15:22
i don't see why we can't just follow the same pattern for versioning that the beacon APIs has settled on <@466006586477772831> , where the fork description is given in a `version` metadata key

**tersec** 15:27
ideally in a way where it's guaranteed to be serialized first, so one doesn't have to buffer up an entire input and then figure out post hoc which type it is

**henridf** 16:44
Why does the `BeaconBlockAndBlobsSidecarByRoot` RPC return `ResourceUnavailable` for finalized roots? This seems inconsistent with `BeaconBlocksByRoot` which doesn't return an error for finalized roots.

**ralexstokes** 17:48
im not sure we can get this guarantee from JSON? but agree that's preferable if possible

**ralexstokes** 17:48
perhaps you can get stronger guarantees here by leveraging the HTTP header structure

**ralexstokes** 17:48
(so then we want the `Consensus Version` tag as well)

**tersec** 18:37
agree, JSON is not defined to readily allow this, but it's one of the bigger headaches in the REST API

**acolytec3** 18:42
<@159152274659082240> Not sure if you can answer this but do you know which commit on your prysm fork I should be using for "devnet-4" ready interop testing?  I'm trying to build prysm locally from the current head commit of your 4844 branch following the instructions in INTEROP.md but the build fails part way through

**inphi** 18:45
That fork is no longer maintained. Development is now at https://github.com/prysmaticlabs/prysm/tree/eip4844

**acolytec3** 18:45
ah, ok, thanks!

**g11tech** 18:45
so the change in format of the respose from directly execution payload to : {execution_payload, blobs_sidecar} should warrant the new version i guess

**robocopsgonemad** 20:43
is there a pandaops type of page that has all the relevant genesis files etc for the 4844 devnets?

**henridf** 20:52
https://github.com/ethereum/consensus-specs/issues/3204

**jimmygchen** 23:48
<@792822129019584562> <@539495253418180618> thanks for bringing up the versioning rules. I think that gives us a good reason to bump up the version. I hear that we shouldn't bump version just because it's a new fork or introducing new fields, and I agree - however this change requires a structural change to the response rather than just adding new fields, so I think what <@792822129019584562> suggested make sense and adheres to the rules on the beacon API spec (I think it helps to add that to the builder spec as well). On top of that, I'll add the `Consensus Version` to the HTTP request header. Any other suggestions please let me know 🙂

**jgm** 23:59
What is the structural change here?


### 2023-01-12

**jgm** 00:02
If it is the change in the addition of the blobs sidecar then that isn't what would usually be considered enough to increment the version.  The entire introduction of the execution payload didn't come with a version bump, for example.

**jimmygchen** 00:02
the response is now `{execution_payload, blobs_sidecar}` instead of just the `execution_payload`

**jimmygchen** 00:03
so execution payload is moved one level down in the json

**jimmygchen** 00:04
yep, although thats an addition to the existing `BeaconBlock` structure

**jgm** 00:05
It's actually a new `BeaconBlock` structure, I believe, specific to the hard fork in which EIP-4844 lands.

**jimmygchen** 00:06
ah that's true, I thought you were referring to the bellatrix change

**jimmygchen** 00:07
I'm not sure if we have the same versioning rules in p2p interface?

**jgm** 00:08
The idea of the `/v2/beacon/blocks/{block_id}` endpoint is that it is versioned both in the JSON response and in the HTTP header, allowing consumers to be able to decode it based on that metadata.  Otherwise it requires clients to know in advance when hard forks occurred to call the correct endpoint for the block's ID.

**jgm** 00:08
Not sure how the p2p part of it works, sorry.

**jimmygchen** 00:16
I should've probably started a thread, sorry 🙂 .. adding the responses here so it's bit clearer on the propose changes:
existing `getHeader` response:
```
{
  "version": "capella",
  "data": {
    "parent_hash": "0xcf8e0d4e9587369b2301d0790347320302cc0943d5a1884560367e8208d920f2",
    "fee_recipient": "0xabcf8e0d4e9587369b2301d0790347320302cc09",
    "state_root": "0xcf8e0d4e9587369b2301d0790347320302cc0943d5a1884560367e8208d920f2",
    ...
  }
}
```
new response with blobs
```
{
  "version": "eip4844",
  "data": {
    "execution_payload": {
        ...
    },
    "blobs_sidecar": {
        ...
    }
  }
}
```

**jgm** 00:20
Why wouldn't that be:
```
{
  "version": "eop4844",
  "data": {
    "header": {
      ...
    },
    "blobs": {
      ...
    }
  }
```

The general form of all responses is to put the data in the `data` section.

**.paulharris** 00:22
data is generally the actual object, and because the version string isnt part of the object, it's kept outside, otherwise its all kinds of messy

**.paulharris** 00:23
so the `data` is the executionPayload object if its just returning that

**.paulharris** 00:24
which is basically what <@144468805697929216> said heh sorry

**jgm** 00:24
As long as `header` and `blobs` are spec objects (or there is a spec object that has both of these in it) then that format should be okay.

**jgm** 00:25
(Otherwise we go back to creating objects specifically for decoding the responses, which then often requires shifting the data around between objects and gets ugly.)

**jimmygchen** 00:25
ah sorry good catch! the new response example is incorrect - yes, the proposed change matches what <@144468805697929216> was suggesting -

**jimmygchen** 00:28
so  if data now becomes `"data": { "header": {}, "blobs": {} }`  instead of `"data": {header object}` - would this require a version change? I'm new and not trying to break the existing patterns here - just trying to figure what it should be

**.paulharris** 00:29
generally data is pretty much an ssz object... i'll try to read more on what you're looking at and see if i can say something less generic

**jimmygchen** 00:29
thank you! 🙏

**.paulharris** 00:30
im working from teh assumption you're talking about beacon-api etc so i'd like to make sure 🙂

**jimmygchen** 00:33
oh this is builder api, PR here: 
https://github.com/ethereum/builder-specs/pull/61
I've updated the json example, thanks <@144468805697929216>

**jgm** 00:36
This PR seems to be assuming that blobs are coming from relays.  Is this correct?

**jimmygchen** 00:39
yes, thinking about this again, I'm not sure if this is necessary if the relays also publish the signed block and blobs

**jimmygchen** 00:39
(not sure if this is the current behaviour though)

**.paulharris** 00:42
given this is all effectively coming from a spec object, i'd be putting it in the same spot as in the spec object for 4844
I can't find the blobs in this version of the spec https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/beacon-chain.md#beaconblockbody 
the location in the spec will map where they go in the api...

**jimmygchen** 00:45
it's under fork choice https://github.com/ethereum/consensus-specs/blob/ed1c6be132e12850a50119f0f3815ca7cf8bb46c/specs/eip4844/fork-choice.md#blobssidecar

**jgm** 00:45
Looking at https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/beacon-chain.md there is no direct reference to the blobs, just the KZG commitments.  So not sure why the blobs would need to be passed to the relay.

**.paulharris** 00:46
if its going to map into the block, it needs to make its way to the beacon-chain spec and be in the block object, or we're deviating from spec, and that would be bad

**.paulharris** 00:47
once it's there (on the bright side) you know exactly where its needed 🙂

**tersec** 00:58
it doesn't exactly map to the block though?

**tersec** 00:59
it's ... akin to optimistic sync somewhat

**tersec** 00:59
it's this additional side-condition which must pass (like EL validation) for a block to be valid, for gossip only. but it's not part of the block, and one can sync later with no reference to the sidecar

**jimmygchen** 02:02
I don't know how else the blobs make their way to the proposer beacon node, this is my understanding how the builder flow would work - please correct me if i'm wrong
[attachment: image.png]

**jimmygchen** 02:03
would it be possible for the local EL to request the blobs (that aren't included in a block yet) from its peers?

**.paulharris** 02:05
i'm not really up on the design, i thought they were going to be part of the block but i haven't been paying close attention

**realbigsean** 02:10
transactions in the block include blob versioned hashes, and the relays are providing us the tx root to sign over

**realbigsean** 02:17
blobs are necessary to validate a block when they're referenced by the new blob tx type, so blob inclusion seems like it should be a responsibility of the builder

**g11tech** 06:34
right, but i think it should return blobs as well since a CL can do its own separate publish of the block (here with sidecar) like we do in lodestar

**g11tech** 06:37
i don't think EL will sync blobs ever, their processing just works off on commitments

**acolytec3** 09:56
Correct, at least in the current specs, the only time the EL touches the blobs is when the transactions are in the mempool. So, if the EL gets a payload from its CL for a block via the route <@466006586477772831> described, inclusive of transactions, the EL may never have retrieved corresponding blob txns from other EL nodes while those txns were in the mempool


### 2023-01-13

**acolytec3** 00:08
If anyone wants to run prysm <> EthJS on the devnet 4 setup, here is a really brief write-up https://github.com/ethereumjs/ethereumjs-monorepo/blob/eip4844-tx-changes/packages/client/test/sim/configs/prysm/INTEROP.md


### 2023-01-16

**robocopsgonemad** 21:26
anyone have devnet4 connection info? bootnodes, genesis files, forkids etc?

**terencechain** 21:50
I think we should finalize configs first. There are more withdrawal changes in the last few days and I wanna make sure everyone is on the same page. Let's discuss this tomorrow's call

**terencechain** 21:50
In terms of devnet4 setup files, I dont think we have one yet. <@159152274659082240> are you the person for this?

**inphi** 21:59
Yup, I'll provide the configuration for devnet 4.


### 2023-01-17

**g11tech** 10:59
+ 1, need to  have devnet-4 feature target list a little before so that we can prep for devnet-4 if there are any changes required

**timbeiko** 20:01
https://notes.ethereum.org/@timbeiko/4844-devnet-4

**timbeiko** 20:01
here it is 🙂 ! I think I got everything from this AM's call, but please LMK if there's anything missing


### 2023-01-18

**inphi** 16:14
What do CL client devs think about having a Capella genesis for devnet-4? This way nodes only have to fork once to EIP-4844/Deneb. Are there any clients that do not support Capella genesis?

**g11tech** 16:14
lodestar is good with capella genesis 👍

**terencechain** 16:18
I personally haven't worked with Prysm starting non-phase 0 genesis, but I know my team has and it was working for withdrawal testnets. I think Prysm will be fine

**marioevz** 16:25
I tried this just yesterday and had some issues when starting from merged genesis on prysm, we also have a hive test to start from capella, but it's not working either, who can I reach out to ask for help with this ? 🙂

**bridge-bot** 16:30
<realbigsean> I'd support a capella genesis, we've dont post merge not sure if we've specifically tried capella but don't see why it wouldn't work

**terencechain** 16:33
<@833706406699073536>, <@755590043632140352> and <@476250636548308992> would know best

**bridge-bot** 16:54
<realbigsean> > <realbigsean>  replying to: 
 ```<@607055410104500244> wrote: 
 I'd support a capella genesis, we've dont post merge not sure if we've specifically tried capella but don't see why it wouldn't work```
 dont -> done *

**henridf** 18:05
will check for Nimbus and report back


### 2023-01-19

**henridf** 14:21
to clarify - this is what we'll use for interop next week, correct?  because nimbus *should* work but it hasn't been tested yet, so some risk of issues there

**inphi** 14:23
Thanks. I'll stick with bellatrix genesis since there's some uncertainty on what works.

**henridf** 14:28
Sounds good

**__flcl** 14:47
Can we start devnets with difficulty != 0 for genesis if the network is not postmerge from the beginning, as it is simpler to handle and seems more logical. What do you think guys?

**parithosh** 14:49
You'd be getting a PoW testnet then, is the idea that its easier for you to test something specific in a pow setup so you don't have to setup validators?

**__flcl** 14:55
OK https://github.com/Inphi/eip4844-interop/commits/master/geth/geth-genesis.json is insta-PoS already from December. Not a question anymore👍


### 2023-01-21

**zkgpt** 06:05
hi, I'd appreciate it if anybody could share a faucet where I can get some test ETHs on `EIP-4844 Devnet`, tried to use https://eip4844-faucet.vercel.app/ 1 hour ago but did not receive any tokens yet

**tersec** 16:13
Is `BlobsBundleV1` in https://github.com/ethereum/execution-apis/blob/main/src/engine/experimental/blob-extension.md#blobsbundlev1 meant to bea compatible with minimal-preset EIP-4844 as defined in https://github.com/ethereum/consensus-specs/blob/dev/presets/minimal/eip4844.yaml where `FIELD_ELEMENTS_PER_BLOB: 4`, which leads to a `Blob` according to https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/polynomial-commitments.md#custom-types having a length of `4 * 32`, not `4096 * 32`?

**tersec** 16:14
If it is, how? If it's not, is that documented somewhere, and what's the intended error fallback?

**terencechain** 16:21
I dont think the minimal preset will work as of today. How does 1.) CL signals EL or 2.) user input EL client to use minimal config?

**tersec** 16:21
so right now, EIP4844 is mainnet-preset only?

**terencechain** 16:21
Yep

**tersec** 16:21
okay

**tersec** 16:22
(my answers to those questions would be, by separately configuring each, the way networks are configured to be compatible in general)

**terencechain** 16:22
But I believe there's minimal spec test which tests `4 * 32` if you are interested

**tersec** 16:23
yes, the `consensus-spec-tests` repo includes tests based on `4 * 32`, and Nimbus passes those fine

**tersec** 16:23
it's hooking them up to the engine API which is causing issues

**tersec** 16:23
but, alright, for now will just treat this as mainnet-only

**__flcl** 16:48
As for the point evaluation precompile, we do not check length of data passed to it to be exactly 192 bytes, right?

**henridf** 17:35
We're using `c-kzg-4844/src/trusted_setup.txt` as our trusted setup, correct?

**inphi** 17:51
that's right. It's also in JSON at https://github.com/ethereum/consensus-specs/blob/dev/presets/mainnet/trusted_setups/testing_trusted_setups.json

**inphi** 18:01
Spec only needs the input to be at least 192 bytes. But we probably should update it to check that it's exactly 192 bytes.


### 2023-01-22

**roberto.bayardo** 16:40
go-kzg currently checks that it is exactly 192 bytes ... agree we should update spec.


### 2023-01-23

**g11tech** 17:51
thanks <@159152274659082240> for the interop integration for lodestar: https://github.com/Inphi/eip4844-interop/commit/5cd5e0240f8f6501d5b90b30e4d5350a3ce10d73 🙏  cc: <@688748669268132001> <@534934855113506836> <@578356786889752586>


### 2023-01-24

**tbenr** 08:19
Does https://github.com/Inphi/eip4844-interop/blob/master/shared/trusted_setup.txt supposed to be the same as https://github.com/ethereum/c-kzg-4844/blob/main/src/trusted_setup.txt ?

**inphi** 08:56
<@508125616940515329> 
here's a sample blob tx and hash:
```
{
  "type": "0x5",
  "nonce": "0x0",
  "gasPrice": null,
  "maxPriorityFeePerGas": "0x12a05f200",
  "maxFeePerGas": "0x12a05f200",
  "gas": "0x33450",
  "value": "0xbc614e",
  "input": "0x",
  "v": "0x0",
  "r": "0x8a83833ec07806485a4ded33f24f5cea4b8d4d24dc8f357e6d446bcdae5e58a7",
  "s": "0x68a2ba422a50cf84c0b5fcbda32ee142196910c97198ffd99035d920c2b557f8",
  "to": "0xffb38a7a99e3e2335be83fc74b7faa19d5531243",
  "chainId": "0x28757b3",
  "accessList": null,
  "maxFeePerDataGas": "0xb2d05e00",
  "blobVersionedHashes": [
    "0x01b0a4cdd5f55589f5c5b4d46c76704bb6ce95c0a8c09f77f197a57808dded28"
  ],
  "kzgAggregatedProof": "0x000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  "hash": "0xd5455662e76b193a84ce57d4c0a3b6fd609fdfca21cc93b93408de62be3c5708"
}
```

**ralexstokes** 10:44
anyone have a rationale for "unbundling" the `getPayload` endpoint from the Engine API from the `getBlobsSidecar` endpoint so that a block producer must call both to assemble a valid message for gossip?

**ralexstokes** 10:44
looking at the builder specs for this and wondering what the arguments are on each side

**henridf** 13:03
update: Nimbus is now ok with starting from post-Bellatrix.

**g11tech** 13:24
<@159152274659082240> i can't get the tx hash to match, here is the testcase that I put together: https://github.com/ethereumjs/ethereumjs-monorepo/blob/94eeb1108f4e05aaf3adc6b59eb615ad9f7379e3/packages/tx/test/eip4844.spec.ts#L57
 <@758579010027782144> <@360491619402776577> could you guys confirm what txhash you get for this cc: <@508125616940515329> <@403636673914863626>

**g11tech** 13:24
if you are able to match the hash, then would need some help in debugging by matching the ssz encoding

**g11tech** 13:35
<@159152274659082240> would it be possible to provide the serialized buffer of this tx? that would make things a bit clearer

**marekm3498** 13:48
<@628018527470616606> <@334704997122179072> <@277500722655002624>

**inphi** 13:48
rlp encoding:  ```
054500000000a7585eaecd6b446d7e358fdc244d8d4bea5c4ff233ed4d5a480678c03e83838af857b5c220d93590d9ff9871c910691942e12ea3bdfcb5c084cf502a42baa268b357870200000000000000000000000000000000000000000000000000000000000000000000000000f2052a0100000000000000000000000000000000000000000000000000000000f2052a010000000000000000000000000000000000000000000000000000005034030000000000c00000004e61bc0000000000000000000000000000000000000000000000000000000000d5000000d5000000005ed0b200000000000000000000000000000000000000000000000000000000d500000001ffb38a7a99e3e2335be83fc74b7faa19d553124301b0a4cdd5f55589f5c5b4d46c76704bb6ce95c0a8c09f77f197a57808dded28
```
hash=`0xd5455662e76b193a84ce57d4c0a3b6fd609fdfca21cc93b93408de62be3c5708`

```
{"type":"0x5","nonce":"0x0","gasPrice":null,"maxPriorityFeePerGas":"0x12a05f200","maxFeePerGas":"0x12a05f200","gas":"0x33450","value":"0xbc614e","input":"0x","v":"0x0","r":"0x8a83833ec07806485a4ded33f24f5cea4b8d4d24dc8f357e6d446bcdae5e58a7","s":"0x68a2ba422a50cf84c0b5fcbda32ee142196910c97198ffd99035d920c2b557f8","to":"0xffb38a7a99e3e2335be83fc74b7faa19d5531243","chainId":"0x28757b3","accessList":null,"maxFeePerDataGas":"0xb2d05e00","blobVersionedHashes":["0x01b0a4cdd5f55589f5c5b4d46c76704bb6ce95c0a8c09f77f197a57808dded28"],"kzgAggregatedProof":"0x000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000","hash":"0xd5455662e76b193a84ce57d4c0a3b6fd609fdfca21cc93b93408de62be3c5708"}
```

**g11tech** 13:51
you mean ssz serialize ~~ours~~ yours is: ```
054500000000a7585eaecd6b446d7e358fdc244d8d4bea5c4ff233ed4d5a480678c03e83838af857b5c220d93590d9ff9871c910691942e12ea3bdfcb5c084cf502a42baa268b357870200000000000000000000000000000000000000000000000000000000000000000000000000f2052a0100000000000000000000000000000000000000000000000000000000f2052a010000000000000000000000000000000000000000000000000000000000000000000000c00000004e61bc0000000000000000000000000000000000000000000000000000000000d5000000d5000000005ed0b200000000000000000000000000000000000000000000000000000000d500000001ffb38a7a99e3e2335be83fc74b7faa19d5531243
```

**inphi** 13:52
no I mean that's mine/geth's. Trying your testcase rn...

**g11tech** 13:52
yes sorry, its ssz not rlp i meant

**g11tech** 13:52
we seem to be missing some part in the end

**g11tech** 13:53
let me unserialize yours and see what i have

**inphi** 13:54
sorry. You're right. That's the ssz encoded tx

**inphi** 13:55
what's your ssz encoding?

**g11tech** 13:55
this is ours, we are missing some chunk in end

**inphi** 13:57
looks like you're missing the blob versioned hashes?

**g11tech** 13:58
ahh yes

**g11tech** 13:58
its coming as empty

**g11tech** 13:59
i think thats the issue

**g11tech** 14:00
seems to be the case of mismatching field names

**g11tech** 14:01
for blob versioned hashes

**g11tech** 14:10
got the versioned hash to match, but one other field is mismatching (more so like we not reading it from the json) will see what is missed
[attachment: image.png]

**mariusvanderwijden** 14:11
gas

**mariusvanderwijden** 14:12
gas":"0x33450"

**mariusvanderwijden** 14:12
in LE

**g11tech** 14:13
yes

**samcm** 14:13
If any clients teams would like a handful of validators for eip4844-devnet-4 to run some validators themselves pls ping myself or <@131476523050860545>

**samcm** 14:14
We plan to run every possible client combination ourselves eventually, but if you'd like to additionally run some yourself lmk 👍

**g11tech** 14:15
awesome! able to match 🥳 thanks <@159152274659082240> <@360491619402776577> !!!

**g11tech** 14:16
ok, so we were earlier using unsigned hash as hash so that was one problem, other issues were mismatching field names thanks for resolution

**acolytec3** 14:47
Has there been any discussion about what all fields are required in JSON when submitting a blob transaction over RPC via `sendRawTransaction`?  I was just looking at our code again following the above and we currently allow (but don't require) blob txns from RPC to have blobs and commitments but dont even look for the aggregateKzgProof.  We do validate all 3 following the EIP when we get a serialized one gossiped in the mempool but don't do so for local transactions received from RPC and the EIP doesn't specifiy anything here unless I'm missing it. In theory, the EL client could just require the blobs and then construct the commitments, proofs, and versioned hashes itself but not sure what Geth/Nethermind are doing for this

**roberto.bayardo** 14:53
I believe the mdehoog/geth prototype expects them to be computed by the tx submitter.

**acolytec3** 14:54
cool, easy enough to enforce that

**acolytec3** 15:22
one follow-up question, I'm assuming the EIP is saying this in other words but we should always provide the `network wrapper` version of a transaction when gossipng over devp2p and reject an inbound tx that is the minimal version?

**roberto.bayardo** 15:33
that's been my assumption

**mariusvanderwijden** 15:47
If the 4844-devnet breaks it might be because the geth fork doesn't have the wei-> gwei change (just fyi)

**inphi** 16:01
is the gwei harmonization change in geth's master branch? We recently merged the master to the 4844 fork.

**mariusvanderwijden** 16:03
no its on withdrawals-timestamp

**inphi** 16:03
gotcha. thanks for the heads-up.

**inphi** 17:08
When providing withdrawals payload attributes via engine API, what's the behavior of EL clients if the withdrawals array field is omitted? Should the client return an error or treat that as an empty array?

**mariusvanderwijden** 18:19
Return an error I think. There's a difference between empty withdrawals and withdrawals not set

**inphi** 20:43
Agreed. But the withdrawals root is included either way in the block header. So why not default to an empty list if it's unspecified in the payload attributes?


### 2023-01-25

**g11tech** 05:53
you mean in new payload?

**g11tech** 05:55
ethereumjs sets it to default [] and the root will be validated against the  withdrawals ([] here)

**inphi** 08:46
you mean "null" withdrawals (i.e. not empty) is a valid input to ethereumjs' fcu API?

**m.kalinin** 08:48
Currently spec says that withdrawals must be provided if `timestamp >= SHANGHAI_FORK_TIMESTAMP`, EL must respond with error if the request doesn't adhere to this requirement

**samcm** 09:57
4844-devnet-4 is up! https://eip4844-devnet-4.ethpandaops.io

**terencechain** 10:20
Having a hard time peering 😦
```
[2023-01-25 11:19:02] DEBUG sync: Peer has sent a goodbye message Reason=client has too many peers peer=16Uiu2HAmUqMHCFaBgFm58WP6B9wNXk5p94WANXQt3Mqu1oyRycYY
```

**inphi** 10:21
cc: <@84562395988508672> . what's the target number of peers used?

**skylenet** 10:34
```
enr:-Iq4QAw-ZQb0IiosZgDDcK5ehLs1XmwT0BWU1E1W3ZnhlAAwAE3I46dgCsCbeB5QUwcpDmpFfveTfKF7-tiIg0KWGjqGAYXoIfe6gmlkgnY0gmlwhKEjXcqJc2VjcDI1NmsxoQN4HpB2GMFY2MzwO9hGFjqRG47OX4hGDliAG-mJNWkEr4N1ZHCCIyk
enr:-MK4QKy-o1mGzPEnDTQSmhHczjitkyULtpGBt5ib2fBf00GLDZFB06iQ6Xvs9A9RvxnjMHrLvCv74PsrPvn5Q3QoLcmGAYXoKuPih2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhKEjW7iJc2VjcDI1NmsxoQLg9Z3MhyIWJ9pULZB3W-vJqbVZDre7VuibgNl1mWEQc4hzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
enr:-MK4QHLMafGZPujqU-QNEY3cyswRjan-egFaipxWrjQlUNaFXljiuUH74_LurPLMWdYIUpTMRiDWrhLYiISHZJuPhcyGAYXoLyoVh2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhKRcnzuJc2VjcDI1NmsxoQM8GBbGvc9O56EnBTOwGdJFwacWpUHNEzE0L4JvmHOpU4hzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
enr:-MK4QFbPKUsxNqHuV7H53kpfLPwlYKFDPec61LmPb_--1gPIPzFPAvJzlnEGhrqAhsR_q9FctUqhuyMNRvCjJyB0SgCGAYXoLygkh2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhKRcm-CJc2VjcDI1NmsxoQNezhpVE_BGkTkg2sm1P1t7ycxHJlR8Nwfe0j5SXu4JqIhzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
enr:-MK4QBiLIUfIDTYXfjDHW8jNKiTcZzK9WmOzFSJLhwWR2fLqbPzQtQPEh_Xfd0Mf_IMVHXtdpCaZTO9bROBUvYSOXimGAYXoLysuh2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhKEjWoyJc2VjcDI1NmsxoQNifFwiGfNe-Kpg022Xc3ScCuskfDWeM6u2gLAgAcdGMohzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
enr:-Ly4QAve7AsaQgzIfN0lVtsPu-JjogzF7AXwPJ-qL96aqsWrGf8w__5BGxMq9796A7IoKf-e2BsilPDb9Rt1E6Ul7LNHh2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhEDhSueJc2VjcDI1NmsxoQKM7bYghB_tL3VjTspz10jVCl5wekQRhiLiuXHmD2T2HIhzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
enr:-Ly4QFXTS5fYSkzgLVLRGYpNf2nyu4u81-oQB6_PLapzzoBmAZaXK4EML6ujMQnF_Qi0Jdm9QzSMzB0IBeAngXDEzyZHh2F0dG5ldHOI__________-EZXRoMpCd_HSQUEhEBP__________gmlkgnY0gmlwhKRc08yJc2VjcDI1NmsxoQPgExTiCNI3j9cm_OfcgsySCB4aMpSGA7dpM8EgjnkRpohzeW5jbmV0cw-DdGNwgiMog3VkcIIjKA
```

The peer you mentioned `16Uiu2HAmUqMHCFaBgFm58WP6B9wNXk5p94WANXQt3Mqu1oyRycYY` is not part of our nodes. Maybe wrong bootnode configured? You should be able to use one of those in the list.

**terencechain** 10:36
Bootnode is `enr:-Iq4QAw-ZQb0IiosZgDDcK5ehLs1XmwT0BWU1E1W3ZnhlAAwAE3I46dgCsCbeB5QUwcpDmpFfveTfKF7-tiIg0KWGjqGAYXoIfe6gmlkgnY0gmlwhKEjXcqJc2VjcDI1NmsxoQN4HpB2GMFY2MzwO9hGFjqRG47OX4hGDliAG-mJNWkEr4N1ZHCCIyk` right?

**skylenet** 10:38
looks right

**terencechain** 10:38
My bad. I used the wrong prysm parameter `--peer` istead of `--bootstrap-node`

**terencechain** 10:39
Works. Synced to the head! Thanks!

**terencechain** 10:40
Is Geth's `8545` exposed? Anyone wanna send some blobs for fun? 🙂

**robocopsgonemad** 10:49
what trusted setup file are we using? the same one from CKZG?

**inphi** 10:51
coming soon...

**g11tech** 10:52
i haven't tested for null but it might accept as long as withdrawals root is empty rlp list hash is matched

**inphi** 10:55
I think it does. Lodestar is accepting null withdrawals with prysm inteorp

**g11tech** 11:02
yes lodestar handles it because geth was earlier giving null response in one of their early builds

**g11tech** 12:06
<@84562395988508672> i can't find the inventory list

**g11tech** 12:06
https://github.com/ethpandaops/4844-testnet/blob/master/ansible/inventories/devnet-4/inventory.ini

**g11tech** 12:06
want to ssh into the machines and see how is lodestar doing

**g11tech** 12:07
also could you deploy `g11tech/lodestar:jan25` image if not already, has the enr fixes

**samcm** 12:10
We need to deploy a fix for lodestar to get it running, looking at it now

**g11tech** 12:10
this has the fix

**g11tech** 12:11
would i be able to ssh into lodestar machines?

**g11tech** 12:11
also pls share the node inventory

**samcm** 12:11
https://github.com/ethpandaops/4844-testnet/blob/master/terraform/environments/devnet-4/inventory.ini

**samcm** 12:11
We're just setting up the lodestar nodes now 👍

**g11tech** 12:11
thanks!

**samcm** 12:11
Will ping you when ready

**g11tech** 12:11
🙏

**g11tech** 12:12
also could you include ethereumjs in testnet as well, it should also be working with prysm and lodestar

**skylenet** 12:32
what's the image that should be used for ethereumjs?

**samcm** 12:40
https://rpc.eip4844-devnet-4.ethpandaops.io

**__flcl** 12:44
`inphi/prysm:eip4844` seems to use `GetPayloadV2` for the first 4844 block, do you guys know about something like that? <@84562395988508672>

**g11tech** 12:45
let me build a fresh one with some fixes in it

**__flcl** 13:05
Yeah, diffidently a build from the latest source handles it properly, but not the image

**g11tech** 13:07
`g11tech/ethereumjs:jan25` try with prysm as lodestar issue not yet resolved

**terencechain** 13:25
Can I get some testnet eths for `0x123463a4b065722e99115d6c222f267d9cabb524` ? 😄

**skylenet** 13:28
done. Sent you 1000 ETH

**skylenet** 13:39
```
ssh devops@prysm-ethereumjs-1.server.4844-devnet-4.ethpandaops.io
ssh devops@lighthouse-ethereumjs-1.server.4844-devnet-4.ethpandaops.io
```
I've just started those 2 pairs some minutes ago

**g11tech** 13:44
inventory is updated? will try sshing and seeing how it does

**terencechain** 13:50
Heads up, I'm samming testnet with 500kB of blobs. Holla if you want me to stop

**skylenet** 13:58
yes. most recent changes have been merged to master on  https://github.com/ethpandaops/4844-testnet

**g11tech** 14:11
could you deploy this image for lodestar: `g11tech/lodestar:4844-jan25-1` <@131476523050860545> ?

**g11tech** 14:14
ethereumjs looks good 👍  have there been any blobs txes yet? cc <@425269142615097345> <@403636673914863626>

**skylenet** 14:21
done! new version seems to work now. it's not crashing anymore with the bootnode enr

**g11tech** 14:30
awesome let me check

**g11tech** 14:34
yea lodestar is synced on devnet-4 🥳 🎉

**acolytec3** 19:09
Are any of the client combinations able to sync 4844-devnet4 past Slot 1215/ EL block 1109?  I have synced ethjs <> prysm and ethjs <> lodestar and both get stuck at this point

**g11tech** 19:11
seems like req/resp from peers keep failing

**inphi** 21:05
any particular peers?


### 2023-01-26

**g11tech** 06:34
no peer seems to be responding post this slot

**samcm** 08:29
https://forkmon.eip4844-devnet-4.ethpandaops.io indicates that most running combos are past that slot 🤔

**inphi** 08:32
looks like a historical syncing issue. 👀

**g11tech** 08:32
yes, syncing local node from genesis

**g11tech** 08:34
also seems to be some deployment issue for lodestar<>ethereumjs as containers can't seem to find the config volume-check the restarting containers log

**samcm** 10:30
https://grafana.observability.ethpandaops.io/d/MRfYwus7k/nodes?orgId=1&var-consensus_client=All&var-execution_client=All&var-network=4844-devnet-4&var-filter=ingress_user%7C%21~%7Csynctest.%2A&from=now-15m&to=now&refresh=10s Overview dashboard of eip4844-devnet-4, if you need access to that Grafana instance pls PM me

**__flcl** 10:58
Guys how many blobs can we expect in a tx? In a block?

**mandrigin** 11:00
I am trying to join 4844-devnet-4 with LH + Erigon, and LH gives me 
`Jan 26 10:55:05.713 WARN Falling back to slow block hash verification, error: BlockHashMismatch { computed: 0x9b4ba0649f46b79582f5b9cf899d9d1cfafc3a1fbb8bc6786644b1f729e66028, payload: 0xbf3f37ed7165804dba948af9ab68fcc66f2931ed3a5c3e9ba7a7b937c1e68b11, transactions_root: 0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421 }, info: you can silence this warning with --disable-optimistic-finalized-sync, block_number: 530, service: beacon` 
And also it is not progressing in the sync. What can I do about it? The image I use is `inphi/lighthouse:eip4844`

**inphi** 11:09
Has anyone initiated withdrawals on devnet 4?

**inphi** 11:09
Is there an easy way to check?

**inphi** 11:14
nvmind. The latest withdrawals root is the empty list.

**acolytec3** 11:18
Unless I'm forgetting, should be Max 2 per txn and then 4 per block

**__flcl** 11:19
1124 is a block with tx of 4 blobs

**__flcl** 11:19
And many more after it

**__flcl** 11:26
~~Plz restart the map~~

**realbigsean** 11:32
I'm seeing something similar with lighthouse <> geth on the devnet, I'm digging into it now

**realbigsean** 11:37
can you try running with `sigp/lighthouse:eip4844` ?

**inphi** 12:30
we just tried running the latest lighthouse. no dice. <@131476523050860545>  maybe we could try using sigp's image?

**mandrigin** 12:42
Will try now

**__flcl** 12:55
**Devnet4: max blobs per transaction ~~2~~ -> 4**
Let's fix it later, wdyt?

**mandrigin** 12:59
I don’t see the image in Docker, only https://hub.docker.com/layers/sigp/lighthouse/eip4844-amd64/images/sha256-e7b35132cfa12cd2a254e371f4bfac3b7c75dc3403938c08f2da5a9b445f173f?context=explore but that is 1 day old, is that okay?

**mandrigin** 12:59
Or should I just build some branch?

**realbigsean** 13:03
Ahhh yea I think that is the correct name can you let me know what that looks like and also share `DEBG` logs? The `WARN` from before indicates an optimization isn't working but shouldn't keep you from syncing

**samcm** 13:04
Can use `ethpandaops/lighthouse:eip4844-1dd9812`

**realbigsean** 13:04
I suspect a different issue

**mandrigin** 13:04
Sure, I can enable debug logs and share here

**mandrigin** 13:05
Funnily, while I was on lunch, LH got some blocks and Erigon synced 201 block and is stuck again

**realbigsean** 13:07
interesting, that might  be from a newer version of lighthouse being deployed to the devnet? maybe you were able to sync from that for a bit.. then maybe we're having rate limiting trouble 🤔

**inphi** 13:08
yup. Let's do this.

**mandrigin** 13:10
Trying to enable more logs on sigp/lighthouse:eip4844-amd64 for now

**realbigsean** 13:12
`--debug-level debug` or by default they're written to [datadir]/beacon/logs/beacon.log

**mandrigin** 13:12
Yep, I enabled

**mandrigin** 13:13
Btw, what is the hash of block 201 on the devnet on EL?

**mandrigin** 13:13
Just to check its on the right fork

**mandrigin** 13:13
`0x99a56821c5def179a4291451a5d8774b7c419754a595c48fc7ef512ce4f1ca09` is mine

**robocopsgonemad** 13:15
Besu has `0x99a56821c5def179a4291451a5d8774b7c419754a595c48fc7ef512ce4f1ca09`

**mandrigin** 13:15
Okay, at least it looks like it is the same fork, good

**robocopsgonemad** 13:16
did we find an explanation for this reorg?

**robocopsgonemad** 13:16
```2023-01-26 13:55:28.456+01:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineNewPayload | Imported #1,107 / 0 tx / base fee 7 wei / 0 (0.0%) gas / (0xdaaa7c37248df64b0821505618436eb9ace6793e5e6a253ce13336f9c72ee49f) in 0.001s. Peers: 0
2023-01-26 13:55:28.460+01:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineNewPayload | Imported #1,108 / 0 tx / base fee 7 wei / 0 (0.0%) gas / (0x518e53a45363bcd5d5f87a447296d0972738a38840c51997f0b491a620b66c6e) in 0.001s. Peers: 0
2023-01-26 13:55:28.472+01:00 | vert.x-worker-thread-0 | WARN  | DefaultBlockchain | Chain Reorganization +60 new / -0 old
       Old - hash: 0x157963370ccdfa939a66c047cdb43154446e41a833af46ef2b91bbce91e869be, height: 1048
       New - hash: 0x518e53a45363bcd5d5f87a447296d0972738a38840c51997f0b491a620b66c6e, height: 1108
  Ancestor - hash: 0x157963370ccdfa939a66c047cdb43154446e41a833af46ef2b91bbce91e869be, height: 1048```

**robocopsgonemad** 13:20
i have seen this on both besu/teku and besu/prysm so I'm assuming we broke the net

**inphi** 13:43
<@277500722655002624> <@607055410104500244> <@520564582196969472> Correction regarding blob tx validity. Blob txs are permitted to an arbitrary amount of blobs (subject to ssz type limits). But since a block is constrained to a max of 4 blobs/commitments, clients' mempools should reject txs containing more than 4 blobs.

**acolytec3** 17:47
Does geth not report dataGasConsumed as part of the total gas used in a transaction receipt?  I'm looking at block 1177 on 4844 devnet-4 (where Ethjs is producing a different stateroot than geth) and there's 1 transaction with 4 blobs in it and the tx receipt from geth says 21000 gas consumed, and that can't be right

**acolytec3** 17:57
here's the transaction hash - `0x36f8d87f754810e898806ea1b5e020aea475bbed505627ffb4fe2f377dabb5a5`

**__flcl** 19:02
Datagas seems to be cool to be mentioned, ELs actually substract datagas*datagas_price, but is not very visible in the receipts

**__flcl** 19:03
2D pricing cannot be expressed by old two fields of the receipts

**acolytec3** 19:07
So maybe we should add a new field to the receipt?

**acolytec3** 19:07
<@898563924440543283> any thoughts here?

**acolytec3** 19:08
or other EL implementers, Nethermind, Besu, etc?

**__flcl** 19:14
Traces, block description can benefit too from this info. The only what prevents from adding it is that is possible to calculate based on other fields. Like parent ExcessDataGas and blob count, I'd add it as lazy fields, that are visible on request, but are not stored

**roberto.bayardo** 20:32
datagas & gas are different units so it wouldn't make sense to sum them.   Yes you can easily compute datagas just by counting blobs in the block, but if we want to be able to change how datagas is computed in the future then another field in the receipt might be best.


### 2023-01-27

**acolytec3** 02:19
hmm, I guess I see what you're saying but when it comes to the "total cost" of the transaction, the data gas paid (data gas * blobs in txn * data gas fee for the block) is included there but not reported in the receipt so there's no simple way to derive a total balance change/state transition for the sending account based on just the transaction and transaction receipt now , unless I'm not thinking clearly here.  I don't know that it's mission critical for 4844 but seems like a missing data point that takes a fair amount of legwork to identify

**inphi** 08:39
Blobscan/xplorer is up - https://blobscan.eip4844-devnet-4.ethpandaops.io/

**inphi** 08:42
This is the way to go. Though computing this introduces an additional lookup for the parent header. But maybe we should add a new `includeExcessDataGas` param to the JSON-RPC control this.

**__flcl** 08:59
Blobscan

**roberto.bayardo** 09:19
no this is correct, you need the data gas fee from the block to compute this. I think putting this in the receipt is best since if we change the computation later, then all clients that need to compute this need to update.

**mandrigin** 09:46
Any news/updates on that Lighthouse issue? I know <@898563924440543283> is using Prysm for testing/developing, so I wanted to use LH for devnet.

**realbigsean** 09:56
Yea so when I run lighthouse with this geth commit, I can sync the first 5 or so epochs https://github.com/mdehoog/go-ethereum/commit/2e2980d1cc67ab5772208a32540f288183329499

When I run with this commit https://github.com/mdehoog/go-ethereum/commit/20d3ce887b3c16a7f9ba44613ccc7ebe0a83addc -- which I think the devnet nodes are currently running, geth rejects the payloads lighthouse syncs. So this generally seems like there might be a discrepancy between these two versions and that the devnet finalized something that's not valid anymore? sneaky hard fork on the execution side? 

But we should be seeing similar in all consensus clients if this is the actual issue

**mandrigin** 10:13
yeah, <@898563924440543283> if you are here, until what block can you sync Prysm with Erigon?

**inphi** 10:18
Looking into this. The changes introduced added stricter block validity checks to geth to this fits.

**bridge-bot** 10:19
<timbeiko> 4844 precompile benchmarks: https://github.com/imapp-pl/benchmarking/tree/precompiles_benchmark/shanghai (https://github.com/imapp-pl/benchmarking/tree/precompiles_benchmark/shanghai)

**bridge-bot** 10:19
<timbeiko> cc: @kevaundray

**bridge-bot** 10:19
<timbeiko> <@555483069038198827>

**inphi** 10:25
~~ok. figured out the issue. Good news is we don't have to redo the devnet. There is a bug in the new geth  and fixing this will allow you to sync.~~

**roberto.bayardo** 10:48
yep I'm here, I think I just fixed the last bug preventing interop tests from passing. I do see however some invocation of the tx replay code in the txpool which I don't quite understand... shouldn't that only happen from reorgs?  (Right now we can't replay blob transactions since at the time of replay we've discarded the blob data ... this is also the case for Geth right now.)

**roberto.bayardo** 10:50
(BTW I'm testing standalone testnet not on devnet ... I will try devnet in a bit and let you know how far it gets.)

**axic3354** 13:28
Where can I find test cases for the pointeval precompile? https://github.com/ethereum/tests/search?q=4844 yields no results

**axic3354** 13:32
Found one test case in this: https://github.com/imapp-pl/benchmarking/blob/precompiles_benchmark/shanghai/spec.md#point-evaluation

**realbigsean** 17:58
<@504202741933932544> We're getting `ResourceUnavailable` as a response to `BlobsByRange` from Teku in the first epoch after the 4844 fork (epoch 5) on the devnet

```
Jan 27 17:17:57.230 DEBG Requesting batch                        start_slot: 160, end_slot: 191, downloaded: 2, processed: 0, processed_no_penalty: 0, state: Downloading(16Uiu2HAmUUw5hbSpk21MwtF9SmnQ4uhvFJsVs8qcwuS3AefRCW4E, 0 blocks, 17), batch_ty: blocks_and_blobs, epoch: 5, chain: 9598337991019099848, service: sync
Jan 27 17:17:57.244 DEBG RPC Error                               direction: Outgoing, score: 0, peer_id: 16Uiu2HAmUUw5hbSpk21MwtF9SmnQ4uhvFJsVs8qcwuS3AefRCW4E, client: Teku: version: vUNKNOWN+gb77016c, os_version: linux-x86_64, err: RPC response was an error: Resource unavailable with reason: Requested blobs sidecars are not available., protocol: blobs_sidecars_by_range, service: libp2p
```

**tbenr** 18:01
Thanks for sharing. We'll check the pruner

**tbenr** 18:06
are you receiving more recent blobs?

**realbigsean** 18:08
right now we insta-ban when this happens within the DA period so not sure if it works 😆

**acolytec3** 18:34
Not sure if you need more but <@427491045308235776> pointed me to this repo of his. https://github.com/crate-crypto/proto-danksharding-fuzzy-test/blob/master/nodejs-ckzg/src/index.ts I generated a couple of test vectors from there for our unit tests in ethereumjs


### 2023-01-28

**terencechain** 18:08
Working on Prysm's blob decoupling with Jacek's notes here: https://github.com/prysmaticlabs/prysm/pull/11930 Feel free to follow along


### 2023-01-29

**realbigsean** 08:23
Are we able to update the devnet 4 lighthouse nodes to sigp/lighthouse:eip4844-amd64-modern

Or latest of the eip4844 branch

**axic3354** 09:49
Nice, thank you! Do you have the unit tests committed to ethereumjs?

**acolytec3** 11:48
https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/evm/test/precompiles/14-pointevaluation.spec.ts yep, here it is

**kevaundray** 16:45
That repo is for testing the cryptography functions, so initially it did not have any direct test vectors for the precompile -- I'm currently refactoring and adding these in on a local branch anyways, with the assumption that they will be moved somewhere higher up in the protocol

**kevaundray** 16:48
Here is what my local branch currently spits out; <@403636673914863626> I think this should make your tests easier to read as the input is exactly what you would pass into the precompile function
[attachment: message.json]

**kevaundray** 16:50
`FailureMode` is there only for debugging, so I would not add any asserts on those as they are likely to change

**kevaundray** 17:05
Just pushed the code to master, so you should be able to generate these yourselves. 

There are tests against go-kzg, so if any of the test vectors fail, you can also cross-reference and work backwards from that codebase


### 2023-01-30

**acolytec3** 14:16
Ah, yes, that would be easier.  I was just too lazy put all back together before coding so let the code do that for me 😬


### 2023-01-31

**timbeiko** 01:12
Friendly reminder that after a week off, our weekly 4844 call is back tomorrow 15:30 UTC 😄 

Agenda: https://github.com/ethereum/pm/issues/716

**tbenr** 10:34
any chance to add teku nodes to forkmon?

**timbeiko** 15:32
Call now 😄 https://github.com/ethereum/pm/issues/716
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**realbigsean** 17:14
We mentioned wanting to discuss decoupling on the CL call, I assumed it was thursday but ACD is thursday and CL call is a week later. Are we able to discuss it at ACD? And just try to get more CL people on the call

**timbeiko** 19:43
Yes, let's try and get CL folks on this Thursday's call if possible 🙂


### 2023-02-01

**samcm** 00:33
Added teku & erigon instances to forkmon 🚀

**samcm** 01:22
All the devnet-4 instances are now running https://github.com/sigp/lighthouse/commit/6d2dff66a079654cd5faad2ba334040618af50c4

**__flcl** 08:23
Could you reset nethermind-lighthouse pair, please?

**marcinds** 09:07
lighthouse-nethermind is still on `ethpandaops/lighthouse:eip4844-1dd9812`, would you be able to update it? 🙂
[attachment: lighthouse.PNG]

**skylenet** 09:21
having a look now.

**skylenet** 09:25
They're all updated now <@334704997122179072> 👍

**skylenet** 09:37
I'll do the reset now

**skylenet** 09:41
<@277500722655002624> reset done on `lighthouse-nethermind-1` . Completely wiped nethermind + lighthouse data dirs and started again.

**__flcl** 09:43
Thank you!

**fab_10** 11:51
Unable to build prysm-beacon-node image using the eip4844-interop repo, see https://github.com/Inphi/eip4844-interop/issues/91

**inphi** 11:55
I'll take a look later. Let me know if you can run prysm using this image `ethpandaops/prysm:eip4844-1-67ba2c4`:
```diff
diff --git a/docker-compose.yml b/docker-compose.yml
index ca33f51..011a682 100644
--- a/docker-compose.yml
+++ b/docker-compose.yml
@@ -59,9 +59,7 @@ x-prysm-beacon-node: &prysm-bn
       condition: service_started
     genesis-generator:
       condition: service_completed_successfully
-  build:
-    context: ./prysm
-    dockerfile: Dockerfile.prysm
+  image: ethpandaops/prysm:eip4844-1-67ba2c4
   healthcheck:
     test: ["CMD", "curl", "--fail", "localhost:3500/eth/v1/node/health"]
     interval: 2s
@@ -232,9 +230,7 @@ services:
         condition: service_started
       genesis-generator:
         condition: service_completed_successfully
-    build:
-      context: ./prysm
-      dockerfile: Dockerfile.prysm
+    image: ethpandaops/prysm:eip4844-1-67ba2c4
     command: >
       validator
       --accept-terms-of-use
```

**fab_10** 12:06
yes it works, but just found that the issue is local to me, and due to a bad interaction between company security suite and docker, so just ignore it

**tbenr** 13:41
hey <@159152274659082240> can you refresh teku's docker images for devnet-4 ? once you do that i'll resync those nodes and we should start providing blobs sidecars within the DA window to syncing nodes

**inphi** 14:07
<@84562395988508672> could we update teku running on the devnet to the latest changes.


### 2023-02-02

**samcm** 03:22
<@504202741933932544> could you please merge https://github.com/ConsenSys/teku/pull/6743 in to the `consensys/teku` `4844-interop` branch?

**samcm** 03:23
cc <@680234424037670912> if you're around 🙏

**.paulharris** 03:40
more likely around than snoozy eu ppl at this part of the day, looking at that now.

**.paulharris** 03:47
oh that branch was unprotected, so my automerge went straight through

**.paulharris** 03:47
shoudl be better now <@84562395988508672>

**samcm** 03:48
Sweeeet, tyvm!!

**samcm** 05:10
`ethpandaops/teku:4844-interop-e74d915` is now running on all the teku nodes, i'll resync them now

**samcm** 05:11
if any client teams would like to run a new version on `eip4844-devnet-4` feel free to ping me

**samcm** 05:11
Running versions are being tracked here: https://notes.ethereum.org/38XNCSRmR7CCElI6w7zqzQ?view

**tbenr** 10:07
Thanks!

**bridge-bot** 15:26
<henridf> I'm trying to sync with devnet 4 but getting ResourceUnavailable for my `BeaconBlockAndBlobsSidecarByR`ange messages from multiple peers. Shouldn't those blobs be available given that `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS` is ~ 17 days?

**bridge-bot** 15:30
<realbigsean> you would also get that response if the request was for a pre 4844 fork block

**bridge-bot** 15:31
<realbigsean> ah actually also pre finalization you can get that

**bridge-bot** 15:31
<henridf> True

**bridge-bot** 15:31
<henridf> but this is epoch 5

**bridge-bot** 15:32
<realbigsean> yes if it's finalized we aren't required to serve the blobs by root, only by range

**bridge-bot** 15:33
<henridf> Oops, sorry, I meant byRange (corrected initial message)

**bridge-bot** 15:35
<realbigsean> Oh yea by range you shouldn't get that reponse there then, any idea which client is sending it?

**bridge-bot** 15:36
<henridf> Hmm, I have the peer ID, is there a place/way to get the client from that?

**bridge-bot** 15:38
<realbigsean> in lighthouse we log our client info with peer ID somewhere so grepping the logs usually works. Checking your /eth/v1/node/peers endpoint would help too cause you can see the libp2p multiaddr and enr

**bridge-bot** 15:54
<henridf> it looks like there's a mix of nodes. three are definitely teku, but two others are not (can't tell which client they are though)

**tbenr** 16:33
We still have something to fix there, due to empty blobs handling.. checking right now..

**skylenet** 17:04
fyi: I'm restarting all nodes (with some minutes in between restarts) to apply some new bootnodes

**skylenet** 17:40
I've created this endpoint that spits out some infos for all clients that we're running, including the peer_id: https://bootnode-1.server.4844-devnet-4.ethpandaops.io/meta/api/v1/inventory.json

**bridge-bot** 19:54
<henridf> Ah nice! Yep so all nodes returning ResourceUnavailable are Teku. Next I need to look into why I'm not peering with other clients...


### 2023-02-03

**arnetheduck** 16:09
https://hackmd.io/@arnetheduck/BJiJw012j - latest decoupling design
TODO:
* naming and phrasing cleanup
* historical and root request specs
  * for by-root requests, it makes sense to be able to request one blob at a time
  * for by-range requests, this seems less useful, aka we should probably introduce a wrapper that contains a list of `BlobSidecar` objects

**skylenet** 17:58
I'm doing some updates on devnet-4. Will cause some short downtime. I need to change all DNS names for our servers.

**tbenr** 18:01
ok let us know when done 🙂

**skylenet** 18:08
done. The inventory and updated dns names can now be checked in here: https://bootnode-1.srv.4844-devnet-4.ethpandaops.io/meta/api/v1/inventory.json . Note that the rpc / beacon api endpoints changed.


### 2023-02-06

**realbigsean** 21:25
I'm testing a sync fix in lighthouse and running into an issue with geth. The `accessList` field in responses from geth is `null` in blob transactions (seeing this in `eth_getTransactionByHash` and `eth_getBlockByHash`).  In the blob tx definition in the EIP, this fields non-nullable, so I think this should be an empty list (assuming this is actually what the EIP intends).  If this field is represented in geth as a `Union` SSZ type, this will affect the SSZ serialization (not sure this is the case, haven't been able to verify the tx root yet)


### 2023-02-07

**roberto.bayardo** 01:50
Yeah looks like accesslist will deserialize as nil if it's empty. I can fix.

**roberto.bayardo** 02:15
I don't think it affected the ssz serialization though, as it would still serialize properly to an empty list when nil.

**roberto.bayardo** 03:14
https://github.com/mdehoog/go-ethereum/pull/99

**arnetheduck** 10:18
https://github.com/ethereum/consensus-specs/pull/3244 - decoupled spec draft

**__flcl** 10:54
<@131476523050860545> hello! Could you guys help us to test lighthouse-nethermind sync with a setting changed https://github.com/ethpandaops/4844-testnet/pull/49 ? The node can be fully reset after the update, let's see if it will help sync better

**skylenet** 11:44
done. wiped lighthouse and nethermind data on `lighthouse-nethermind-1` and started with that flag adjusted.

**__flcl** 11:48
Thank you!

**realbigsean** 15:11
If we're able to deploy this geth upate https://github.com/mdehoog/go-ethereum/pull/99

plus the latest `eip4844` lighthouse branch on the devent nodes, it should help other nodes sync. Right now the lighthouse nodes aren't serving finalized blocks that include blob transactions

**inphi** 15:14
we don't need to make changes to the EL for decoupled blobs. The blobs bundle will contain multiple blobs as before. The CL will then have to break up the bundle for gossip.

**realbigsean** 15:15
sorry wrong link 😆

**realbigsean** 15:15
edited to fix

**skylenet** 18:10
I've just updated all lighthouse nodes. Will update geth once the PR gets merged

**roberto.bayardo** 21:13
Just merged this PR.

**realbigsean** 23:03
Nice I was able to get a sync from genesis with that branch along with this one:

https://github.com/realbigsean/lighthouse/tree/devnet-4-compat

We did a rebase of our `eip4844` branch onto `capella` , and now require the `engine_exchangeCapabilities` endpoint there. So that `devnet-4-compat` branch is the one to use with the EL versions present on devnet 4

I don't think we'll end up merging it to `eip4844` because it's a bit hacky but we can if anyone's interested

**samcm** 23:40
Will deploy this now


### 2023-02-09

**samcm** 02:59
It appears `prysm-geth-2` has a different view of the world as of ~11 hours ago if anyone wants to have a look:

https://forkmon.4844-devnet-4.ethpandaops.io/

`ssh devops@prysm-geth-2.srv.4844-devnet-4.ethpandaops.io`

**realbigsean** 14:54
<@898563924440543283> You might be interested in this discussion? It's a proposal to switch back to hash tee root for blob tx hash so that it's forward compatible with a future where all tx types are SSZ encoded https://github.com/ethereum/EIPs/pull/6385

**bridge-bot** 15:24
<henridf> > <henridf>  replying to: 
 ```@testing4844_bot wrote: 
 <skylenet> [reply]: I've created this endpoint that spits out some infos for all clients that we're running, including the peer_id: https://bootnode-1.server.48...```
 I'm getting an SSL error (handshake failure) on this endpoint... was working fine last week.

**skylenet** 15:59
henridf: https://bootnode-1.srv.4844-devnet-4.ethpandaops.io/meta/api/v1/inventory.json We had to change the dns names a bit.

**roberto.bayardo** 17:37
Yes aware of it, though I don't believe it sufficiently addresses forward compatibility like, say, https://ethereum-magicians.org/t/eip-6404-ssz-transactions-root/12783 which is being discussing in <#779922457631916064>

**roberto.bayardo** 17:41
My preference is we either leave the hashes as-is for the next hard fork (keeping SSZ merkelization out of the EL entirely), or we address it through one of these more complete SSZ migrations.


### 2023-02-10

**tbenr** 11:54
<@84562395988508672> we have a teku new version for 4844 branch. Can you refresh our images? Thanks!

**skylenet** 12:17
done https://github.com/ethpandaops/4844-testnet/pull/58

**tbenr** 12:19
great, thanks

**henridf** 14:57
Not entirely sure if this is worthy of posting here, but I'm getting ServerError "Failed fetching blocks" on both block and blob by range requests from a LH node.

**henridf** 14:58
<@504202741933932544> roughly how long is it taking your new teku nodes to sync? (curious as nimbus is having a hard time making progress)

**realbigsean** 15:34
Oh yep, we may need to update the testnet nodes to this branch to fix that: https://github.com/realbigsean/lighthouse/tree/devnet-4-compat

**realbigsean** 16:02
just pushed more updates here FYI

**tbenr** 17:51
I resynced from genesis teku-nethermind-1 and took 1h ish

**tbenr** 17:52
how long nimbus is taking?

**tbenr** 18:01
but now i'm resyncing teku-geth-1 and it is struggling in peering

**bridge-bot** 20:13
<henridf> Same, it took about 1h-ish. Kept importing runs of blocks/blobs then getting rate limited, pause, and repeat


### 2023-02-14

**fab_10** 14:30
<@84562395988508672> <@131476523050860545> we are ready to include Besu to devnet-4, you can use this PR https://github.com/Inphi/eip4844-interop/pull/92 as reference for building a docker image and for the startup script

**skylenet** 19:30
Perfect. I've added besu to devnet-4 in here: https://github.com/ethpandaops/4844-testnet/pull/64 

Btw, there's a permission issue on the besu docker image. We had the same problem with Teku. I've created a PR to fix it in here: https://github.com/hyperledger/besu/pull/5092


### 2023-02-15

**fab_10** 09:08
thanks for the PR, I have merged it on main and on the 4844 branch


### 2023-02-16

**fab_10** 11:01
<@131476523050860545> I would like to connect to the Besu instances on devnet-4 to debug them, could you help?

**bridge-bot** 11:18
<henridf>
[attachment: file_1.oga.ogg]

**skylenet** 13:00
you should have access to all besu servers if you use one of the keys that you have on github. try `ssh devops@lighthouse-besu-1.srv.4844-devnet-4.ethpandaops.io`

**fab_10** 13:01
it works, I was trying with my GH handle 😅  thanks

**fab_10** 16:11
<@131476523050860545> I have created a PR to update Besu https://github.com/ethpandaops/4844-testnet/pull/66

**skylenet** 16:16
great! Btw, we do have already some automatic process that watches the 4844 besu branch and pushes images to dockerhub. I just didn't use it before because the permissions fix wasn't there yet. Can you update the PR to use `ethpandaops/besu:eip-4844-interop-17a4928` instead ? (If you're curious, this is where we watch and build all the custom branches across the different eth clients: https://github.com/ethpandaops/eth-client-docker-image-builder/blob/master/config.yaml#L11 )

**fab_10** 16:19
Great! PR updated

**skylenet** 16:26
The new version is deployed 👍


### 2023-02-19

**trimetilo** 10:37
Hello all! 👋

This is Pablo. I have recently joined Blossom Labs and will be working on the infrastructure/devops side of Blobscan, the EIP-4844 blobs explorer.

My current task is setting up a node and reestablishing the connection to the eip4844 devnet. If I got it correctly, it worked fine until devnet-3. So far I have checked out the 4844 testnet repositories but can't get geth+lighthouse working and synced for different reasons, probably misconfiguration. Do you have any guide or repository that I can use to setup a minimal devnet-4 node?

**trimetilo** 11:06
Also, geth will complain when I run it  with `--eip4844` . Is it expected?

```
Failed to register the Ethereum service: database contains incompatible genesis (have 37d4fce0f355f3e872cb63b6fa9b7b1a0a628f675c068af1fdc34869224bcbd6, new 879f5ee46274b55b2428bdf5ea0d1f27a3cee5b405762bc563f5a0edd0e
```


### 2023-02-20

**jimmygchen** 02:06
Hey <@675104584481374226> , check out EF devops'  `4844-testnet` testnet repo - it's got configuration for geth, prysm and `blobscan` for `devnet-4`
https://github.com/ethpandaops/4844-testnet/blob/master/kubernetes/devnet-4/node-001/values.yaml#L1


### 2023-02-21

**trimetilo** 09:20
Thanks! That was useful. However there are still some issues somewhere in my setup.

geth peercount doesn't seem to go above 0 and shows `Post-merge network, but no beacon client seen. Please launch one to follow the chain!` 

while prysm seems to be slowly syncing but shows `level=error msg="Could not connect to execution client endpoint" error="wanted chain ID 4844001004, got 1: wanted chain ID 4844001004, got 1" prefix=powchain` from time to time.

This is the repo I am working on: https://github.com/PabloCastellano/devnet-v4

**jimmygchen** 12:09
<@675104584481374226> it looks like geth is not detecting the genesis file initialised from `4844-testnet`, as it's showing `chain ID = 1`. Adding `--datadir /data` to your geth args should fix this.

**trimetilo** 12:37
Nice! That fixed it 🎉

**c_jacksparo** 17:27
What’s the ballpark estimate on when mainnet release is going to be?


### 2023-02-23

**trimetilo** 16:20
Any idea why is my geth showing `Previously seen beacon client is offline. Please ensure it is operational to follow the chain!` like every 5-10 minutes?

**inphi** 16:30
Usually it's because geth hasn't received a new payload from consensus in a while. But sometimes geth logs the error even if that's not the case, could be a bug. It's harmless.

**trimetilo** 16:45
Last big issue I have in my devnet-v4 docker-compose setup is that whenever I restart prysm, the sync begins from zero again. The volume is persisted though.

**trimetilo** 16:45
Any idea? code is here https://github.com/PabloCastellano/devnet-v4

**inphi** 16:47
do you have `--force-clear-db` flag enabled in prysm?

**trimetilo** 16:47
oh yes 😅  I blindly copied it from the k8s config 🙂

**inphi** 16:50
yeah that flag is the cause

**trimetilo** 16:53
Is it in the k8s config for any particular reason?

**inphi** 16:57
which k8s config are you referring to?

**trimetilo** 17:12
https://github.com/ethpandaops/4844-testnet/blob/master/kubernetes/devnet-4/node-001/values.yaml (oh, the flag was removed yesterday)

**samcm** 23:21
Yeah I removed it yesterday, sorry! It was there for debugging reasons initially 🙏


### 2023-02-28

**__kasey__** 22:09
question on deneb fork choice specs[1] 
`The block MUST NOT be considered valid until all valid Blobs have been downloaded`
- `on_block` has the line: `assert is_data_available(hash_tree_root(block), block.body.blob_kzg_commitments)`
- `is_data_available` has the following note `The implementation of is_data_available will become more sophisticated during later scaling upgrades`:
  - and this comment `Note: the p2p network does not guarantee sidecar retrieval outside of MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS`

Consider a node processing deneb blocks that are older than `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS` -  in order for the assertion to not fail, should I assume that we'll eventually add something like this to `is_data_available`?:
```if get_current_slot(store) - signed_beacon_block.block.slot > (MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS * SLOTS_PER_EPOCH):
    return true
```
[1] https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/fork-choice.md#is_data_available

**inphi** 23:25
Yes, you can forgo data availability, i.e. `is_data_available` is true, for deneb blocks that are older than `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS`


### 2023-03-01

**bridge-bot** 17:33
<realbigsean> There’s some discussion around this here:

https://github.com/ethereum/consensus-specs/pull/3141

And another pr related:

https://github.com/ethereum/consensus-specs/pull/3169

You should still make the is data availability check, but if you’ve made the check already, it doesn’t expire. This means you won’t be able to sync from genesis in the scenario where the chain hasn’t finalized in more than` MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS `so the way to recover would be to weak subjectivity sync from somewhere within the data availability period and consider all blocks in this chain available

**__kasey__** 18:43
Thanks for the extra context. My concern is exactly the same as dapplion, syncing from genesis. Same would apply to backfilled blocks in a checkpoint synced node. However I just realized that this line in `on_block`  already precluded processing older finalized blocks in the manner specified by on_block in previous versions of the spec:
```
finalized_slot = compute_start_slot_at_epoch(store.finalized_checkpoint.epoch)
assert block.slot > finalized_slot
```
So I guess genesis sync and backfill are already left as an exercise for the reader (which explains why your comment assumes this is only an issue for periods of non-finality > `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS`).

**__kasey__** 18:51
actually only a non-issue for backfill. Sync from genesis would still be an issue.


### 2023-03-06

**trimetilo** 20:50
Today we found our devnet-v4 node was partially halted because prysm had crashed. These were the last lines in the log. Any idea? 🧐 

```
prysm_1  | time="2023-03-06 02:40:12" level=info msg="Validating blobs" aggregatedProof=0xc00000000000 commitments=0 root=0x9332496d3de2 sidecarBlobs=0 slot=285941
prysm_1  | time="2023-03-06 02:40:12" level=info msg="Synced new block" block=0x9332496d... epoch=8935 finalizedEpoch=8933 finalizedRoot=0xded58594... prefix=blockchain slot=285941 version=deneb
prysm_1  | Error grabbing logs: unexpected EOF
```

**prestonvanloon** 21:26
<@675104584481374226> can you give any other info? What commit were you running? Was there any other logs? I don't see a crash or exit log from prysm


### 2023-03-07

**trimetilo** 10:25
<@399309815517544451> You are right, I meant the process was hung (no crash). We are running the same docker images that are defined in the 4844-testnet repo (https://github.com/ethpandaops/4844-testnet/blob/master/kubernetes/devnet-4/node-001/values.yaml)

`ethpandaops/geth:mdehoog-eip4844-20d3ce8` and `ethpandaops/prysm:eip4844-1-08a910e`

prysm was not syncing and that was the last error shown. The node had been out of sync for like 20 hours until we realized. It worked fine again after restart.


### 2023-03-11

**g11tech** 16:13
The lodestar decoupled blobs branch (https://github.com/ChainSafe/lodestar/pull/5181) is now functional (still on the indepedent blob/block production/publishing + some cleanup and  blob gossip validations still wip) 🥳 

Have been able to set a local devnet (with a corresponding ethereumjs  branch:https://github.com/ethereumjs/ethereumjs-monorepo/pull/2567) where 
a) peer1 is producing blobs
b) And peer2 syncs block and blobs

1. Initially via req/resp to get Synced
2. Then via gossip to stay Synced

Onto now plugging missing parts
[attachment: 224494375-af94db14-b531-45f7-8d08-f76ef11a5142.png]


### 2023-03-13

**henridf** 14:15
<@552133098075193354> it looks like the now-fortnightly calls have moved to Monday on the shared calendar... is that intentional?

**timbeiko** 14:32
<@804047680195395675> yes, see: https://discord.com/channels/595666850260713488/595701195843174434/1083104993063751843


### 2023-03-14

**jessepollak** 00:36
<@552133098075193354> confirming that we do *not* have a call tomorrow AM? It looks like it's still on my calendar.

**bridge-bot** 01:50
<timbeiko> > <timbeiko>  replying to: 
 ```@testing4844_bot wrote: 
 <jessepollak> <@552133098075193354> confirming that we do *not* have a call tomorrow AM? It looks like it's still on my calendar.```
 Correct, yes. Protocols calendar should be updated but there’s also an email invite which stubbornly refuses to be deleted 😅

**__flcl** 09:17
If someone wants to test decoupled blobs with nethermind here is the image: `nethermindeth/nethermind:eip-4844-v5`. We are testing w lodestar rn.


### 2023-03-15

**__flcl** 13:35
Tested with lodestar, a fix has been added under the same tag. Works fine now!

**jennie.slut** 16:04
What is the current ETA on EIP-4844 specs being finalized, end of Q2 realistic?


### 2023-03-16

**terencechain** 22:05
I'm testing out prysm with https://github.com/mdehoog/go-ethereum. One CL and one EL combo. Post deneb fork, the `ExecutionPayload` returned from the above geth fork seems off. The `StateRoot` field is always empty. cc <@898563924440543283> <@159152274659082240> 

Any CL team tested local interop with the geth above?

**roberto.bayardo** 22:09
Thx, we might want to hold off on too much testing until my PR merging upstream is in but tomorrow I can take a look at this specific concern.

**bridge-bot** 22:11
<kevaundray>
[attachment: file_2.oga.ogg]


### 2023-03-20

**timbeiko** 13:51
4844 call in 40m
Agenda: https://github.com/ethereum/pm/issues/739
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**bridge-bot** 14:18
<hwwang> > <hwwang>  replying to: 
 ```@testing4844_bot wrote: 
 <timbeiko> 4844 call in 40m
Agenda: https://github.com/ethereum/pm/issues/739
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmN...```
 Isn’t UTC 15:30 in 1h15min?

**bridge-bot** 14:18
<timbeiko> It was in 40m when I posted the message 😃

**bridge-bot** 14:18
<timbeiko> 12 minutes now

**bridge-bot** 14:18
<hwwang> ah typo: I meant, 1h15m

**bridge-bot** 14:18
<hwwang> the agenda links to: https://savvytime.com/converter/utc-to-germany-berlin-united-kingdom-london-ny-new-york-city-ca-san-francisco-china-shanghai-japan-tokyo-australia-sydney/mar-20-2023/15-30

**bridge-bot** 14:19
<timbeiko> Oh you are right, my bad! yes: 1h12m now. Sorry for the false alarm 😅


### 2023-03-21

**terencechain** 15:53
Hi <@159152274659082240> and <@898563924440543283> , any idea if `blobs-util` is updated? I'm getting the following error sending gms...
```
2023/03/21 08:50:11 App failed: offset 0 is incorrect, expected 16, got 60: unable to send transaction
```
Geth:
```
> WARN [03-21|08:46:49.730] Served eth_sendRawTransaction            conn=127.0.0.1:55884 reqid=2 duration=8.477791ms err="offset 0 is incorrect, expected 16, got 60"
```

**inphi** 15:54
it hasn't been updated. Fixing.

**inphi** 18:11
I've updated blob-utils. Lemme know if it doesn't work for you.

**roberto.bayardo** 21:45
Should we move blob-utils into eip8844-interop rather than have it separate <@159152274659082240> ?  We could put something in the CI to make sure it doesn't get out of sync

**terencechain** 22:57
New error now 🙂
```
./blob-utils tx --blob-file <(echo hello) --private-key 2e0834786285daccd064ca17f1654f67b4aef298acbb82cef9ec422fb4975622 --to 0x0 --gas-price 100000000000 --gas-limit 1000000 --chain-id 32382 --rpc-url http://localhost:8545

2023/03/21 15:56:54 App failed: error during proof verification: can't verify opening proof: unable to send transaction
```


### 2023-03-22

**inphi** 02:39
I think it's best it's a standalone repo. That way it's easiest to install blob-utils

**inphi** 03:22
The issue is a geth bug. I'll have the fix merged tomorrow.

**trimetilo** 09:54
For how long are blobs being stored  in devnet-v4 validators?

**inphi** 23:25
18 days minimum.


### 2023-03-27

**lukaszrozmej** 12:21
not sure if here but:
<@360491619402776577> <@206016661470314496> what would you say in changing eth/69 or adding eth/70 that when propagating tx hashes we would also propagate: `Sender` and `Nonce`? Would be helpful to know if tx is in the future and if it is not DL it at the moment.

**mariusvanderwijden** 12:24
DL?

**lukaszrozmej** 12:24
download

**mariusvanderwijden** 12:24
Ah 🙈

**lukaszrozmej** 12:25
I am wondering if it would be useful or not. It could generally lead to more sophisticated tx pull mechanism

**mariusvanderwijden** 12:26
Hmm I have to think a bit about it. Might be useful if we switch to a pull-only strategy in the future

**lukaszrozmej** 12:37
ok, let me know when you will have some ideas

**lukaszrozmej** 12:40
I do see one problem though, malicious peers sending proper tx hashes with fake sender/nonce

**lukaszrozmej** 12:43
It wouldn't be a problem if we pulled this tx, verified and rejected it, then drop the malicious peer. It might be a problem if the malicious peer would convince us not to pull the tx at all. although we would need to make our hash cache smart and keep also sender/nonce there, so if other peer announces same tx hash with different sender/nonce we would DL it.

So overall doable but implementation is complicated. Very flexible though


### 2023-03-29

**bridge-bot** 12:12
<divagant_martian> Can someone please add me to the tg group dealing with c-kzg?

**bridge-bot** 12:14
<henridf> > <henridf>  replying to: 
 ```@divagant_martian wrote: 
 Can someone please add me to the tg group dealing with c-kzg?```
 done!

**jimmygchen** 13:11
<@159152274659082240> I started testing Lighthouse's blob decoupling branch using your `eip4844-interop` repo again - I haven't got LH to transition past Deneb yet, but I've pushed my interop repo changes here, just in case some of it may be useful to you. I also had to update `etheruem-genesis-generator` slightly.
https://github.com/Inphi/eip4844-interop/compare/master...jimmygchen:eip4844-interop:master


### 2023-03-30

**jimmygchen** 05:20
Hey <@159152274659082240> or anyone working on the 4844 fork of geth, is this the latest 4844 branch?
Looks like the payload V3 methods are missing in the `engine_exchangeCapabilities` response:
https://github.com/mdehoog/go-ethereum/blob/eip-4844/eth/catalyst/api.go#L83

**inphi** 05:55
I'll have that fixed later today.

**jimmygchen** 05:56
Thanks!

**inphi** 15:53
<@466006586477772831> should be fixed now

**jimmygchen** 20:13
Thanks, I'll try it out!


### 2023-04-03

**timbeiko** 14:26
4844 call in ~1h (15:30 UTC)

Agenda: https://github.com/ethereum/pm/issues/745
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09


### 2023-04-04

**samcm** 00:07
Is there a youtube recording for that meeting anywhere? Can't find it on the `@ethereumprotocol` youtube 🙏

**__flcl** 18:09
Hello guys, could you remind me please, do we have an agreement what to do with 0-blob txs (reject/let them in)?

**__flcl** 18:10
Seems to me we postponed discussion about banning 0-blobs till SSZfication times, but I'm not sure

**marioevz** 18:25
I have the same question, we have a test case for this in the execution spec reference tests (coming soon) but it's currently disabled: https://github.com/ethereum/execution-spec-tests/blob/caa614f1d41f4ef07b6433b3f0d4c7a4b150de1b/fillers/eips/eip4844/excess_data_gas.py#L530-L534

**terencechain** 19:56
<@159152274659082240> <@898563924440543283> quick question, does the geth coinbase branch support `eth_getBlockByHash` request post deneb? asking beccause currnetly prysm stores blind block to DB as default.

cc <@833706406699073536>

**mariusvanderwijden** 20:02
Scrolling through the code it looks like eth_getBlockByHash should work

**inphi** 20:24
yeah that method should work post deneb.


### 2023-04-05

**lukaszrozmej** 12:50
<@552133098075193354> <@360491619402776577> I'm quite sure on one of latest calls (ACD or consensus?) it was decided that 0 blob tx's are banned from protocol, have this been put to writing in spec? Or I confused something.

**jimmygchen** 13:00
perhaps this PR from <@415548822983278593> ? although its still in draft
https://github.com/ethereum/EIPs/pull/6583/files#diff-c72ce77807acfea9e9693b7999f247841df938c9645be37013903805fa8b0c09R313

**lukaszrozmej** 13:05
Wonder if we should implement that now, or wait for the PR to finalize?

**timbeiko** 14:43
We should definitely get the PR merged, yeah. Good catch! It was pretty unanimous that we wanted to do this, so I think it's probably fine to implement it now?

**__kasey__** 17:04
<@308223150725005322> brought up an interesting point re EL specs for 4844, re:
`blob_versioned_hashes: List[VersionedHash, MAX_VERSIONED_HASHES_LIST_SIZE]` MAX_VERSIONED_HASHES_LIST_SIZE is 2**24, so a single tx can carry a number of VersionedHashes that shoots significantly past the number of blobs that can be included in a block presently, and Presumably a tx cannot be included across multiple blocks, so the EL limit at runtime will always need to be at least the same as the CL limit. I'm guessing this is future proofing so we can raise limits without changing the EIP, with the intent of implementations setting a lower limit at first? Will this always be set to match the CL's `MAX_BLOBS_PER_BLOCK` (=4 currently) param?

**ansgar.eth** 18:06
ah, sorry, this is on me. wanted to just add the 0 blob ban, but realized that the conditions are currently a bit mis-specified in the EIP, and the refactor got stuck. Will merge the minimal 0 blob ban tomorrow to have it in the specs, and then finish up the proper refactor (that's the draft PR) afterwards

**ansgar.eth** 18:08
but yes, decision has already been made to ban 0 blob txs.

**acolytec3** 18:53
I'm working through my PR to the execution apis to add datagas to the tx receipt and just wanted to confirm which value we should be reporting in the receipt (`dataGasConsumed` or `dataGasConsumed * feePerDataGas`).  I'm assuming we just want `dataGasConsumed` following `gasUsed` but wanted to confirm

**acolytec3** 19:10
https://github.com/ethereum/execution-apis/pull/398  Here's the early draft.  I've started a PR on `ethereumjs` to add the data gas field in our client and will work on getting a test generated as well


### 2023-04-06

**acolytec3** 16:58
Generating hive tests

**roberto.bayardo** 18:39
Why dataGasConsumed and not dataGasUsed for the name?   While I assumed we would add just dataGasUsed to the receipt, your question does bring up the issue of how would one actually compute the contribution to gasprice from blobs.  You'd need the feePerDataGas (as computed by get_data_gasprice from the spec) but that's a nontrivial function with parameters that might change. Instead of dataGasUsed*dataGasPrice, we might just provide both separately?

**acolytec3** 18:50
Sorry if above wording is off, in the PR, it is `dataGasUsed` and that's what my implementation in EthereumJS does is just reports the actual data gas used


### 2023-04-07

**__flcl** 14:10
https://github.com/ethereum/execution-apis/blob/main/src/engine/experimental/blob-extension.md#specification-2 says BlobsBundleV1 may return -32001: Unknown payload, the same error message but different number are used by engine_getPayload*  -38001: Unknown payload. Is it by purpose to have these codes different?

**jessepollak** 14:46
just saw this update on Deneb in from ACDC:

> Prysm: Working on gossip features, blocks by range, and blocks by route. Does not yet have backfilling functionality. Ready to pair and interop with other clients on testnets.
> 
> Lighthouse: Working on single blob lookups and pre-processing functionality. Gearing up to releasing a testable client version that could run on a testnet.
> 
> Lodestar: Ready to pair and interop with other clients on testnets.
> 
> Teku: In a building phase. Working on the API for signing, cashing, gossiping, and deconstructing bundles from blobs and blocks. Not ready to interop with other clients at the moment.

honestly, incredible progress. way to go everyone!

**inphi** 17:39
I don't think the codes should be different. Unless <@203220829473996800> you had a particular reason for using a different code?

**roberto.bayardo** 18:20
I am now more convinced we should also have dataGasPrice as a separate field, which is consistent with the fact that effectiveGasPrice is in the receipt already. This way from a receipt you can calculate total gas cost easily (effectiveGasPrice * gasUsed) + (dataGasPrice * dataGasUsed) that should be forward compatible with any fee parameter changes.

**acolytec3** 18:45
Makes sense to me and will add to the PR.  Thanks for pointing this out

**protolambda** 18:45
nice catch! The error code used for "Unknown Payload" changed mid last year. The 4844 spec still uses the old code. See https://github.com/ethereum/go-ethereum/commit/4a4d531052324fb26c32868d26aa5f1e085a98ff and https://github.com/ethereum/execution-apis/pull/214/files

**protolambda** 18:46
I'll make a PR to update it

**protolambda** 18:53
PR: https://github.com/ethereum/execution-apis/pull/399


### 2023-04-11

**__flcl** 12:14
<@159152274659082240> <@203220829473996800> Btw, getting blobs bundle is a separate call from engine_getPayloadV3, do CLs find it more convenient to have as another request? It looks like it's requested every time with getPayload post dencun.

**__flcl** 12:15
Does not seem hard to merge this two rpcs. On other side, you can make two requests in parallel to make it faster. But I'm not sure why it can be useful to have them separated. ~~And payload may improve between calls, providing different set of blobs/kzgs~~

**g11tech** 14:02
I agree, although its already there and isn't much pain maintaining but can be merged nevertheless, unless it could be potentially be of use to third party blob availability services or to builders

**g11tech** 14:05
If Prysm is ready, may be we can try for a devnet with lodestar? EL side: geth/nethermind/ethereumjs?

**inphi** 14:13
Yeah we originally separated both RPCs for easier maintenance. We should have a proper discussion on what API should look like soon now that Shapella is imminent and APIs locked in.

**m.kalinin** 15:43
Maybe it make sense to have Engine API discussion during the next implementers call? I was thinking about outlining Cancun spec soon ™️ and having a discussion before that would be really helpful


### 2023-04-13

**__flcl** 12:43
Could you guys advise a source of test vectors? Can be cited one, I suppose. It's outdated (proof field is now proofs), so happy to help with updating/adding more

**inphi** 13:42
Those test vectors were generated using this script - https://github.com/Inphi/blob-utils/blob/master/gen_vectors_test.go.

**inphi** 13:44
I can update them later today.

**inphi** 13:50
I don't remember why we have two separate test vectors. But the other one is up to date - https://github.com/Inphi/blob-utils/blob/master/resources/eip4844_test_vectors.json. I'll remove one of them.

**__flcl** 14:07
Thank you! Looks like I've miss-read the commit history, thought it was 3 months old, not weeks

**inphi** 14:17
No you're right. It was the other test vector that wasn't updated. That's been fixed now.

**__flcl** 14:44
Btw, there are get blockbodies and pooled transactions eth_ APIs that contain transactions too, can be good to have in tests probably


### 2023-04-19

**dimitry8570** 08:09
Does anyone have ssz tests? I see many implementation repos are old or unmaintained, even the spec pages.  I think we need to develop basic serialization/deserialization test vectors so to be in sync. As it now gets on mainnet tx, more implementation will come up.

**__flcl** 08:47
Does anyone have ssz tests I see many


### 2023-04-20

**realbigsean** 19:42
Want to double check if these will be included in devnet v5? Also wondering if it's been implemented by any EL clients? 
- https://github.com/ethereum/execution-apis/pull/402 
- https://github.com/ethereum/execution-apis/pull/392

**marioevz** 19:44
Pari shared this doc on the Shapella-Interop channel: https://hackmd.io/@inphi/HJZo4vQGn#
It seems like it includes both of these PRs

**realbigsean** 19:47
thanks, wanted to make sure it's still up to date


### 2023-04-21

**__flcl** 08:23
If CL teams could comment a bit more on https://github.com/ethereum/execution-apis/pull/402#issuecomment-1514650896  it would really help. I'm not sure whether I have to make one more PR or the idea is worthless. For me it's a good simplification and unification.

**terencechain** 08:29
I like how it is now, and it's simple and easy to reason. I also don't mind your suggestion either. It's a bit extra work for CL but not too bad. I dont have a strong stance on this one

**realbigsean** 16:43
from what I can tell these two changes haven't been implemented in this geth fork https://github.com/mdehoog/go-ethereum/

Is the plan to implement them there?

**inphi** 17:29
<@607055410104500244>Yes they'll be implemented in geth soon

**marioevz** 18:23
We are also working on a hive sim for Execution Clients to test the Engine API 4844 changes, and we plan on making this compatible with devnet-5 included changes, all updates are going into this branch:
https://github.com/ethereum/hive/pull/759


### 2023-04-23

**realbigsean** 20:39
Saw the updates have been made, one thing that's still outdated though is the `kzgs` field has been renamed to `commitments` in the `getPayloadV3` response <@159152274659082240>


### 2023-04-24

**marioevz** 15:57
The Hive sim (https://github.com/ethereum/hive/pull/759) was just updated to support blobs in GetPayloadV3.

To run:
```
./hive --client <Exec client> --sim ethereum/engine --sim.limit "engine-blobs/Blob Transactions On Genesis"
```

This is just an Engine API test for the execution clients, it does not involve the Consensus clients just yet.

**inphi** 16:00
Fixing...

**inphi** 16:43
<@607055410104500244> Geth has been updated for the rename. Thanks for pointing this out.

**karalabe** 21:02
Hey all. Integrated KZG into Geth today. I think I broke it tho' 😛

Computing commitments and proofs is 5-6x slower in C than in Go on Apple M2
Verifying proofs is about 50% faster in C than in Go on Apple M2
The C KZG library crashes with an illegal instruction on Intel i7 (older version)

It's a bit of a shitshow y'all 😛

**karalabe** 21:03
The SIGILL is due to CKZG using a BLS lib that said fuck it, buy a new CPU

**karalabe** 21:03
Alternatively you need to disable compile time the fancy instruction because I guess the authors couldn't be bothered to detect it runtime like every other crypto library that exists like ever in the world

**karalabe** 21:05
But from my persopective, I cannot disable it in Geth, because it needs to be disabled in the compiling scope (ckzg CGO flags), so I cant make it be portable. We could hack it into CKZG, but it should be fixed in BLS

**karalabe** 21:05
As for the performance on Apple M2, I have no clue why CKZG is so bad at it, 6x worse performance than Go means something's broken there too

**karalabe** 21:08
Got a benchmark result from Jared, the speed issue is present on Intel Xeon too, tohugh there C is "just" 4 times slower than Go

**__flcl** 21:14
Yeah, the Intel 4th generation doesn't support enough instructions. Let me know if it's worth fixing. I have a workaround.

**__flcl** 21:16
(modern c compilers do not allow to disable specific one, so you need to change /proc/cpuinfo to get compatible output from the compilers)

**karalabe** 21:18
Usually crypto libs have various implementations for various capabilities and pick the one to run when initializing themselves

**karalabe** 21:19
So the compiler builds all the flavors into the binary and it gets picked runtime

**karalabe** 21:20
But this is really a fault in the BLS lib, not CKZG

**__flcl** 21:23
The mentioned flavors are provided by C compiler looks like, so it replaces new instructions with old ones, if find they are not supported.

**karalabe** 21:25
nah https://github.com/cloudflare/bn256/blob/master/gfp_amd64.s#L113

**__flcl** 21:25
(=compile time solution only for now)

**karalabe** 21:25
https://github.com/cloudflare/bn256/blob/66a4f6353b47b94f61ac466b3f21b28adb76ae29/gfp_decl.go#L12

**__flcl** 21:25
Btw the problem is in https://en.wikipedia.org/wiki/Intel_ADX (if you try to disable with a flag, it will ignore the flag)

**karalabe** 21:26
cloudflare does it like this, detects it at runtime and uses the flag to run one code or antoher

**__flcl** 21:28
So blst can be improved to have a runtime switch, you mean?

**__flcl** 21:29
I'm still not sure if it's important to care about the 4th gen

**karalabe** 21:30
well at least fail compile time

**karalabe** 21:30
blowing up runtime is extremely bad practice

**karalabe** 21:30
but then again, there's no other way

**__flcl** 21:31
You can try to compile with ADX disabled, I did not test it but should not affect performance a lot

**karalabe** 21:37
I cannot control the CGO build flags of an external package

**karalabe** 21:37
And I will not make everyone use a custom build system just to inject an env var

**karalabe** 21:38
I get it that kicking the can down the road is an easy path to take

**karalabe** 21:38
But we need to build solid code that people can rely on at all levels

**karalabe** 21:38
And a crypto lib shoudl work out of the box, not needing patching on various systems

**__flcl** 21:40
It'd be great if we could fix blst with a runtime switch for sure, and the audit guys could additionally check that change

**bridge-bot** 22:06
<dankrad> > <dankrad>  replying to: 
 ```@testing4844_bot wrote: 
 <Péter Szilágyi (karalabe)> As for the performance on Apple M2, I have no clue why CKZG is so bad at it, 6x worse performance than Go means something's broken t...```
 it's just not parallelized? so it's 6x difference in latency but not cpu time.

I think I did write the parallel code at one point but it was probably not considered important? Nodes don't really have to compute any commitments in normal operation, even when they create a block. Only creating blob transactions requires this, which is a very specialized function

**bridge-bot** 22:11
<asn_d6> <@206016661470314496> btw, how come you are not using `go-kzg-4844` as was initially the plan for geth and prysm?

**bridge-bot** 22:13
<asn_d6> go-kzg-4844 is written in pure go, should be easy to integrate with geth and has comparable performance

**bridge-bot** 22:19
<asn_d6> the only reason c-kzg has go bindings atm is because justin has been using them for fuzzing :)

**jtraglia** 22:34
Yeah, that's right. We recommended Go clients use Go-KZG-4844.


### 2023-04-25

**g11tech** 06:09
awesome will try it out on ethereumjs!

**karalabe** 07:29
I want the faster one, and I have no problems integrating both at the same time

**karalabe** 07:30
The SIGILL issue seems to be something very nasty really that will bite everyone randomly

**karalabe** 07:30
According to an upstream bugreport, 25% of cloud VMs will run CPUs that crash

**karalabe** 07:30
(unless you shell out for really high env VMs)\

**karalabe** 07:31
I don't think it will be acceptable to have KZG crash randomly at runtime

**karalabe** 07:31
We *really* should have that fixed before shipping it out

**karalabe** 07:31
Extremely strongly suggest fixing that

**karalabe** 07:32
I am the plan for Geth and I hve yet to see which library is better. For now, both have blocking shrotcomings

**karalabe** 07:43
Note, my fit now is not that this issue exists, that's natural and I opened a bugreport. My very serious fit is that this was a known issue and everyone was like "myeah, we don't care". How can such a thing happen?

**kevaundray** 07:45
What’s the blocking shortcoming of the pure golang version?

**karalabe** 07:51
https://github.com/crate-crypto/go-kzg-4844/issues/44

**kevaundray** 08:18
I can look into this now -- exposing that parameter should not be hard -- let me know if any other issues arise

**kevaundray** 08:41
I've released a 0.1.2 that you can use which by default sets the number of go routines to 1 and allows you to set it to a different number via an exposed function

**karalabe** 14:02
Seems that's not enough, the underlying lib that go-kzg uses does not honour its own concurrency config

**karalabe** 14:02
it goes ahead and spins up goroutines anyway for certain operations, even if configured not to

**karalabe** 14:02
<@555483069038198827> feel free to name this situation appropriately since you didn't like me calling it a shitshow 😛

**bridge-bot** 14:03
<dankrad> a missing feature?

**bridge-bot** 14:04
<dankrad> is spinning up goroutines in any way a danger? worst case it just wastes some resources, right?

**karalabe** 14:06
performance is unpredictable

**karalabe** 14:07
Running it on "1 thread" takes 6.7ms, running it on "20 threads" takes 6ms

**bridge-bot** 14:07
<dankrad> so?

**karalabe** 14:08
it highlights that it's threading is mostly moot and I can't disable it

**karalabe** 14:08
nor control it to be more meaningful

**karalabe** 14:08
I don't like it when a low level library makes high level decisions, expecially when those are wrong

**bridge-bot** 14:09
<dankrad> your numbers feel wrong, what operation is this for? I would be very surprised if you can compute a commitment in 6.7 ms on one thread

**karalabe** 14:10
hence why I placed them in quotation marks 🙂

**karalabe** 14:10
becuse you cannot control it

**karalabe** 14:10
from the outside the numbers are arbitrary rollercoasters

**karalabe** 14:10
you cannot meaningfully measure it, nor optimise with it, nor figure out what's the best way for your specific use case

**karalabe** 14:11
the library makes internal decisions on something it should not

**bridge-bot** 14:11
<dankrad> fair enough. You are running in open doors here, I also like to get single thread numbers for benchmarks. Still it works and I don't see an obvious problem for the user.

**bridge-bot** 14:11
<dankrad> You have made your feature request and it's going to get implemented, what more do you want?

**karalabe** 14:12
It needs rto be implemented in gnark-crypto

**karalabe** 14:12
because that's what's broken

**karalabe** 14:12
and designing it will be extremely hard because of how the code is architected

**karalabe** 14:12
so no, it won't get implemented, trust me

**bridge-bot** 14:14
<dankrad> that seems unlikely, that it is so hard to implement

**karalabe** 14:14
disabling concurrency? maybe someone will hack it in. making it fully configurable so that you can optimise for it? I'm not even sure how you can model that to meaningfully configure

**karalabe** 14:15
implementing it is probably trivial, designing the config meaningfully is probably hard

**karalabe** 14:15
surprise me I guess 😛

**karalabe** 14:15
I just don't see anyone putting the effort into it - to truly elegantly do it - and get it upstreamed, sorry

**bridge-bot** 14:16
<dankrad> what about simply having two functions so you can choose between concurrency or no? Seems fine to me

**bridge-bot** 14:17
<dankrad> alternatively specify number of threads as a param

**bridge-bot** 14:17
<dankrad> like I just don't see your behaviour here as very constructive

"Hey, I want the library to behave like this. Haha and by the way what I want is actually impossible so deal with it"

**bridge-bot** 14:18
<dankrad> I would love to have more constructive discussions with you on how to make the libraries better, ideally back in January and not now. I guess that would be the advantage of doing something hacky first, so that you can find out about these things.

**karalabe** 14:19
Ah yes, sure. I would also prefer not to have to write production code and be able to yolo my whole fucking life, wouldn't it be grant

**karalabe** 14:19
Oh, hope you remember all those things we said to you last year about Verkel

**karalabe** 14:20
Because we did tell you where it fails and what won't work and the perf issues

**karalabe** 14:20
Just so you don't tell me in a year that you didn't know

**karalabe** 14:20
peace out

**bridge-bot** 14:21
<dankrad> but you were not open to understanding how your objections could be resolved. When we talked about some of the details that you claimed were impossible to solve, we did actually find solutions

**bridge-bot** 14:21
<dankrad> it's an iterative process

**potuz** 15:28
This is a public complain for BLST everywhere, we rolled out our own hashing assembly with CPU detection instead of bothering trying to open PRs to them in part because of this.

**potuz** 15:29
I don't really understand how this piece of software that was funded in large part by the EF (AFAIK) has this feature that multiple coredevs from multiple teams asked them to do and they still managed to ignore these requests

**potuz** 15:31
we have had several validators crashing when we defaulted to BSLT + ADX, we had to revert it and by it not being default I suspect that the vast majority of prysm nodes run a really underperforming BLS signature verification library

**potuz** 15:36
Is not that we didn't care, the first request was before mainnet launch https://github.com/supranational/blst/issues/10  and every single team requested this. Surely enough, soon we started crashing on runtime https://github.com/supranational/blst/issues/31 
But what can we do, options are we either roll out our own assembly (as we did with SHA256) or we have to take it. At least now we have Gnark to test with. Although in my personal computers it benchmarks slower than BLST.


### 2023-04-26

**spencer_tb** 17:32
Hey, we have started running all of our current 4844 fixtures from `execution-spec-tests`, within our `pyspec` simulator in hive (only for `go-ethereum` using the `mdehoog/eip-4844` branch). 

I was wondering if any other execution client teams have a 4844 branch they are open to sharing with us, so we can run these tests against them 🧪 ?

**__flcl** 17:58
Will post nethermind's one tomorrow

**funnygiulio** 20:21
Do somebody have the go-kzg repo?

**funnygiulio** 20:21
I found <@203220829473996800> one but says it is experimental

**bridge-bot** 20:21
<asn_d6> https://github.com/crate-crypto/go-kzg-4844

**funnygiulio** 20:21
Oh thank you

**bridge-bot** 20:22
<asn_d6> np!

**funnygiulio** 20:22
Oh this is cool actually, we dont have to implement anything crypto wise

**funnygiulio** 20:22
Thanks 🙂

**roberto.bayardo** 21:27
racytech (github username) has already upstreamed inclusion of go-kzg-4844 into erigon, though I would like to move the context initialization into erigon-lib since kzg functions are also needed in the external txpool service.


### 2023-04-28

**ppf.** 13:34
is devnet5 the last 4844 before hitting goerli?

**dimitry8570** 14:03
can someone explain me the logic of serializing an ssz container ? 

```

{A: '0x3e', B: '0x02', C: '0x01', D: '0x75', E: '0x1d'} 
==>
0b00000002010c0000001d3e75

0b000000 (11) uint32
02
01

0c000000  (12) uint32
1d
3e
75
```

**__flcl** 15:08
0b and 0c seem to be offsets

**__flcl** 15:10
4bytes offset dynamic entity A
1byte fixed-size entity B
1byte fixed-size entity C
4bytes offset dynamic entity D
1byte fixed-size entity E
value of 1st dynamic entity A
value of 2nd dynamic entity D

**__flcl** 15:11
static part contains offsets and fixed-size entities; dynamic part goes after and contains dynamic-size entities

**__flcl** 15:12
0xb = sizeof(offset) + sizeof(B) + sizeof(C) + sizeof(offset)  + sizeof(E)
0xc = 0xb + sizeof(A)

sizeof(offset) is always 4

**dimitry8570** 15:13
how do I tell which entity is dynamic and which is fixed-size?

**dimitry8570** 15:15
it just looks as a container. all values are the same

**__flcl** 15:15
SSZ does not contain type info, you need to know your type structure. When you know it you can choose using https://github.com/ethereum/consensus-specs/blob/dev/ssz/simple-serialize.md#variable-size-and-fixed-size

**__flcl** 15:15
Some of them may be List[byte, N]

**dimitry8570** 15:16
ah so It is just that I don't know the structure still from this test

**__flcl** 15:18
Yeah, no RLP-like markers

**dimitry8570** 15:20
found a good tutorial https://eth2book.info/bellatrix/part2/building_blocks/ssz/


### 2023-04-29

**barnabasbusa** 07:57
Most likely not, we don’t yet have final spec. And lots of clients still haven’t joined this devnet.


### 2023-04-30

**roberto.bayardo** 04:48
right, there are a couple other spec updates around updating signing and tx id hashes for the blob tx, and then the open issue of how to handle resubmitting blob txs due to reorgs which we'll probably want to test in a devnet before goerli.

**spencer_tb** 22:21
We have released our initial 4844 fixtures here: https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5 under the name `fixtures-cancun.tar.gz`. 

More information on these tests: https://execution-spec-tests.readthedocs.io/en/latest/test_case_descriptions/eip4844/


### 2023-05-01

**terencechain** 14:34
When requesting blobs by range. How are clients interpret `count`? Are we using it as a slot parameter or the number of commitment parameters? 
The spec currently has it as a slot parameter, and I wonder if we need further clarification

**henridf** 14:39
I've used it as slots, thought it seemed pretty natural that way

**g11tech** 14:52
number of commitments (blob side cars) , since those are the items piped back, also count limit is max deneb blocks * max blobs per block

**g11tech** 14:52
seems like clarification will be a good thing to have

**terencechain** 15:00
Prysm is using it as slots. Looks like we have a split 😄 
So number of commitments is preferred here? I can open PR a a little bit to clarify

**realbigsean** 15:04
Wait yeah, thinking about this, when requesting you won't know how many blobs are in each slot, right? so should you just assume the max then at every block? it is actually odd

**__kasey__** 15:05
this is the reason slots seems more natural to me. also aligns with blocks by range.

**g11tech** 15:05
thats correct, so i guess both limits are essentially the same?

**g11tech** 15:07
but count should map to sidecars in my opinion

**g11tech** 15:07
as its more predictive (a client can specify lower limit of blobs)

**__kasey__** 15:07
re limit, currently defined as 
`The response MUST contain no more than count * MAX_BLOBS_PER_BLOCK blob sidecars.`

**__kasey__** 15:07
which seems consistent

**g11tech** 15:08
hmmm ... then it def implies slots

**realbigsean** 15:08
> Requests blob sidecars in the slot range [start_slot, start_slot + count), leading up to the current head block as selected by fork choice.
This is in the spec, and implies count is slots

**__kasey__** 15:09
yeah it's blobs /with reference to slots/

**g11tech** 15:09
although it would be more preditable for a client to specify side cars in terms of size (and bandwidth), but its fine with current specfication as well

**g11tech** 15:09
since slot boundaries need to be respected anyway

**__kasey__** 15:10
IMO clients control bandwidth by how quickly the read chunks

**g11tech** 15:11
not sure if there are any tests of long lived req/resp  connections/transfers (more than couple of seconds)

**g11tech** 15:13
although ping-pong  does keeps on going i think, so no reason not to suspect any issues

**__kasey__** 15:20
BeaconBlocksByRange v2 specifies `No more than MAX_REQUEST_BLOCKS_DENEB may be requested at a time.` but there is nothing like this for `BlobSidecarsByRange`. it is sort of implied that count should not be more than `MAX_REQUEST_BLOCKS_DENEB` maybe that could be made explicit.

**henridf** 15:20
Requesting by slot also makes it more straightforward to sync blocks and blobs in parallel, since by blob you don't know how many slots' worth you will get

**__kasey__** 15:20
considering part of the cost of responding is determining the canonical chain of blocks for blobs.

**henridf** 16:49
could someone able give me +w rights on <#892088344438255616>  ?


### 2023-05-03

**henridf** 15:27
Fwiw to lighthouse peeps: while syncing nimbus on devnet-5 , i'm connecting to a LH node (16Uiu2HAmDoLmZYb2S36Z92xy1kZi2A6KvNWNeJVJ3DPvwvVwtxmJ) and making successive blocks and blobs by range requests. After around 64 requests, I get disconnected with reason 250 (`GoodbyeReason::BadScore`). I guess it doesn't like the rapid succession of requests - is this expected?

**henridf** 15:31
(also should I be using <#892088344438255616> for this ?)

**pawandhananjay** 20:20
our peer scoring for blobs is a bit WIP right now, will check it out

**bridge-bot** 21:54
<gakonst> Is there a blobpool spec beyond Peter’s original guidance for EL? Might have missed it


### 2023-05-04

**mariusvanderwijden** 06:23
<@412614104222531604> Do you have an rpc port for me for the newest devnet? I would like to start some blob fuzzing

**barnabasbusa** 06:24
Have you got the auth key from the previous testnet still?

**mariusvanderwijden** 06:24
Probably not

**mariusvanderwijden** 06:24
You mean the access to the denver office?

**mariusvanderwijden** 06:24
I still have that yes

**parithosh** 06:54
Tx fuzz getting blob support? ❤️

**mariusvanderwijden** 07:03
yes

**0x_dl** 08:43
Hello! I noticed blob transactions are pending on 4844-devnet-5. Does anyone get any idea?

**mariusvanderwijden** 08:48
Probably some that I send with my fuzzer

**mariusvanderwijden** 08:48
My fuzzer is currently broken (I think)

**mariusvanderwijden** 08:49
Meaning it might not produce correct txs

**mariusvanderwijden** 08:49
I have to set up my own node to have greater control into whats happening, might have some time for that this afternoon

**0x_dl** 09:09
I'm using  latest blob-utils though. And I saw from ethstats that my tx is the first pending one since about 4 hours ago.

**mariusvanderwijden** 09:11
Oh that may be a different issue then


### 2023-05-05

**dimitry8570** 17:48
Is there a consensus on ssz usage in execution layer blob transactions?

**timbeiko** 17:50
Not yet, no


### 2023-05-06

**0x_dl** 02:14
How were your txs? Any confirmed blobs?


### 2023-05-08

**jimmygchen** 14:08
For anyone interested in testing 4844, here's a docker-compose script to start a lighthouse/geth node on devnet v5
https://github.com/jimmygchen/eip4844-devnet
Some docs for testing (send / download blobs)
https://hackmd.io/@jimmygchen/H1XUtBIfn

**barnabasbusa** 14:47
would recommend using these as your enr, enodes:
https://config.4844-devnet-5.ethpandaops.io/enr.txt
https://config.4844-devnet-5.ethpandaops.io/enode.txt


### 2023-05-09

**chfast** 11:05
Are there any EVM tests for 4844?

**mariusvanderwijden** 11:57
https://github.com/ethereum/execution-spec-tests/tree/main/fillers/eips/eip4844

**marioevz** 18:59
Compiled fixtures over here too: https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5 under `fixtures-cancun.tar.gz`

**chfast** 19:00
oh, that's great


### 2023-05-14

**robocopsgonemad** 18:15
i need a trace of an old block on the 4844-devnet-5 testnet, is anyone running an archive node by chance?

**__flcl** 21:07
i need a trace of an old block on the


### 2023-05-15

**robocopsgonemad** 01:53
For anyone interested in testing 4844


### 2023-05-16

**chfast** 09:55
Actually... these are only blockchain tests. Do you have state tests?

**marioevz** 15:06
We currently don't have those, we need to implement support for that specific format, at the moment we only have blockchain tests

**chfast** 16:00
Are there any timelines for EIP-4844 release? Or switching to old-fashioned ethereum/tests?

**marioevz** 17:53
Are there any timelines for EIP 4844


### 2023-05-17

**trimetilo** 07:15
Hello! it looks like the devnet5 explorer at http://134.209.87.158:8080/ is not sync. Any idea?

**jochembrouwer** 14:59
I just noticed this, I assume that the `signer(tx).balance` check should also include `tx.value`?
[attachment: image.png]

**ralexstokes** 15:17
the idea is that the EIP gives things _beyond_ what the client would already do; so all of the existing checks apply and this one is called out bc you also need to incorporate the data gas as part of the fee payment

**jochembrouwer** 15:36
I completely understand why you want to make this complex EIP spec to be minimized as much as possible without dumping semi-unrelated checks in there.

However, it does incorporate the `tx.gas * tx_max_fee_per_gas` as well, and the client already checked that previously, so that point would also apply to that part, right?

**jochembrouwer** 15:37
I don't want to start bike shedding here though, feel free to dismiss my point

**jochembrouwer** 16:03
> The precompile MUST reject non-canonical field elements (i.e. provided field elements MUST be strictly less than `BLS_MODULUS`).

I have no idea what inputs are the "field elements" as a crypto novice. Which inputs should I check against `BLS_MODULUS`?
[attachment: image.png]

**bridge-bot** 16:08
<asn_d6> > <asn_d6>  replying to: 
 ```@testing4844_bot wrote: 
 <Jochem Brouwer (jochem-brouwer)> > The precompile MUST reject non-canonical field elements (i.e. provided field elements MUST be strictly less than `BLS_MODULU...```
 this is done by the precompile itself

**bridge-bot** 16:08
<asn_d6> u just pass bytes to it and it does the verification internally

**jochembrouwer** 16:08
I see. Is this in the 4844 tests also? https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5

**marioevz** 17:45
that release I think it's missing the precompile tests, the tests are already merged on the main branch (https://github.com/ethereum/execution-spec-tests/pull/104) but we have not yet released them

**marioevz** 17:47
give me a second I'll fill them out and post the file here

**jochembrouwer** 17:48
Great, thanks 🙂

**marioevz** 17:51
[attachment: fixtures-4844-precompile.tar.gz]

**marioevz** 17:53
These do not yet implement the endianess change though, so just keep that in mind 🙂

**jochembrouwer** 17:56
Great, thanks 😄

**jochembrouwer** 20:15
Hi Mario, for all tests which fail on our side we get `Error: versioned hash does not start with KZG commitment version`

I checked, and if I run this: https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5 then there are 3 tests which produce this error as well (but in those tests, this error should indeed be raised). 

On this fixture you sent, these data hashes indeed do not start with 1. Did something change in the spec or in the test format? (Maybe we are loading them wrong as well)

**marioevz** 20:16
You're right, it's missing this PR 😓 
https://github.com/ethereum/execution-spec-tests/pull/126

**jochembrouwer** 20:18
Ahh ok, np 🙂

**jochembrouwer** 20:18
I will disable this KZG commitment version check to see if we pass 🙂

**jochembrouwer** 20:20
Cool, we do 👍

**marioevz** 20:53
Updated the fixtures 🙌  <@508125616940515329>
[attachment: fixtures-4844-precompile.tar.gz]

**jochembrouwer** 20:56
Thanks, we also pass those 😄


### 2023-05-18

**jochembrouwer** 09:20
Can someone verify my logic of understanding how to calculate `excess_data_gas`?

The first post-fork block is the first block which meets the fork requirements (so the first Cancun block).

This block will assume that `parent.excess_data_gas` is 0, but if it (the first post-fork block) has "excess blobs" (in current spec more than 2 blobs), then the `excess_data_gas` field of this "first post-fork block" will be nonzero.
[attachment: image.png]

**jochembrouwer** 09:20
I know this is somewhat rubber duck stuff but I just want to verify. If this is true then this is currently not tested, since we currently hardcode the `excess_data_gas` of the first post-fork block as 0. (CC <@892053833121923094>, I think that there are no tests of the fork transition yet (?) - or at least this specific test: the post-fork block has nonzero excess data gas, if there are > 2 blobs in the first post-fork block)

**spencer_tb** 13:03
This was my understanding as well!

We have 2 fork transition tests in our current release: https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5 (`fixtures-cancun.tar.gz` - blobs don't have the kzg version yet) with one test that adds an invalid blob (0 excess data gas) to the first Cancun block and another that adds an array of correct blobs I believe 😄

We could have another where the first invalid blob contains data gas < target but not zero

**jochembrouwer** 13:07
Oh wait a second I just realized that I never ran the transition tests

**jochembrouwer** 13:07
If there is a test in there where the first block has > target (so excessDataGas > 0) then we should fail it I think

**jochembrouwer** 13:07
I will try to run it soon

**jochembrouwer** 13:11
Is this the fork network or are there more? `ShanghaiToCancunAtTime15k`

**marioevz** 13:11
That's the only one, it forks to Cancun on 15,000 timestamp

**jochembrouwer** 13:12
Great 😄

**jochembrouwer** 13:12
Disregard my comment about the tests, I don't know why I did not realize I didn't even look if there were transition tests 😂

**jochembrouwer** 13:12
Or realized that if there were I never ran them 😅

**marioevz** 13:13
no worries 🙌  I think we should have that test case you mention, but I will double-check


### 2023-05-19

**jochembrouwer** 17:48
The test `002/correct_initial_data_gas_calc/shanghaitocancunattime15k` has at the first fork block a BlobTransaction with 4 blobs, so this should report nonzero excess data gas (which it does 🙂 )

**jochembrouwer** 17:48
So the previously mentioned test case is indeed there 😄


### 2023-05-22

**__flcl** 10:05
Just for a note: it could be great to have some of the nodes running on legacy CPUs next devnet

**parithosh** 14:33
We mainly use Digital ocean for running the devnets, i dont think you have fine grained control on what CPU you end up with there. Is there some cloud provider and CPU type you wanted us to integrate?

**0xtylerholmes_** 15:42
Could we get minimal presets working for the EL clients? It uses a different trusted setup with a smaller FIELD_ELEMENTS_PER_BLOB. I looked at geth and it would need some work to support. I'm not sure about the other ELs.

**g11tech** 15:44
these are hardcoded at kzg lib level, unless there is a kzg lib with minimal preset this wouldn't be possible

**bridge-bot** 15:51
<asn_d6> you can compile c-kzg with minimal preset

**bridge-bot** 15:51
<asn_d6> see `FIELD_ELEMENTS_PER_BLOB` in its makefile

**bridge-bot** 15:52
<asn_d6> https://github.com/ethereum/c-kzg-4844/blob/main/src/Makefile#L23

**bridge-bot** 15:52
<asn_d6> or the bindings here https://github.com/ethereum/c-kzg-4844/blob/main/bindings/rust/src/bindings/mod.rs#L575

**__flcl** 15:52
4th gen Intel CPUs like 4790k will fail in case ckzg is compiled with adx support

**__flcl** 15:53
<@206016661470314496>  might be you have some specific cloud providers in mind?

**0xtylerholmes_** 17:10
Gotcha, the way geth accesses the API then should be safe then as long as I compile minimal support with c-kzg and use a minimal trusted_setup? I'll need to check how geth loads the trusted_setup for ckzg. Not sure if geth initializes the trusted_setup or if c-kzg does. Do you know if anyone is doing this on any of the other ELs?

**potuz** 20:44
We'll need these to be runtime selectable to pass spectests when they are available, or are spec tests going to be made on one preset only?

**bridge-bot** 20:45
<gakonst> > <gakonst>  replying to: 
 ```@testing4844_bot wrote: 
 <FLCL> Just for a note: it could be great to have some of the nodes running on legacy CPUs next devnet```
 This is a very interesting point. Are you worried about DoS on lower end machines due to the math?


### 2023-05-23

**bridge-bot** 08:59
<asn_d6> > <asn_d6>  replying to: 
 ```@testing4844_bot wrote: 
 <z3nchada> [reply]: Gotcha, the way geth accesses the API then should be safe then as long as I compile minimal support with c-kzg and use a minimal trusted_set...```
 geth initializes the trusted_setup by calling the c-kzg function `load_trusted_setup()` somewhere around here https://github.com/karalabe/go-ethereum/blob/6de8078d809d553d61863c8702faaa0336419d7f/crypto/kzg4844/kzg4844_ckzg_cgo.go#L38

**bridge-bot** 08:59
<asn_d6> > <asn_d6>  replying to: 
 ```@testing4844_bot wrote: 
 <z3nchada> [reply]: Gotcha, the way geth accesses the API then should be safe then as long as I compile minimal support with c-kzg and use a minimal trusted_set...```
 i don't know if anyone is doing this on any other EL :/ you might want to pop into the c-kzg channel and ask.

**bridge-bot** 09:48
<flcl42> > <flcl42>  replying to: 
 ```<@486477492434239488> wrote: 
 This is a very interesting point. Are you worried about DoS on lower end machines due to the math?```
 - runs at all and properly detected
- produces the same results
- performant enough indeed

**karalabe** 13:20
Plop 😛

**karalabe** 13:20
So, been integrating 4844 some more into Geth

**karalabe** 13:20
I may be misunderstanding something, but does validating the excessDataGas header field require the paren't tx list?

**karalabe** 13:20
Since the header only contains a tx root, I don't know how many blobs there are in the block without the body

**karalabe** 13:21
so to validate a header, I need the previous body?

**__flcl** 13:23
No, you need just parent's excess data gas only

**karalabe** 13:23
And the number of blobs?

**__flcl** 13:23
It's taken from the current block

**karalabe** 13:24
the current excess data gas depends on the parent data gas and parent blobs afaik

**karalabe** 13:24
wither way, you can't have header field validation depend on the block bodies

**karalabe** 13:24
soooo 😄 we have a big problem

**__flcl** 13:25
https://eips.ethereum.org/EIPS/eip-4844#header-extension new_blobs mean current block's blobs I suppose

**karalabe** 13:25
that wouldn't be possible because the current blob price would depebd on the currently being included blobs

**karalabe** 13:26
hmmm, or I'm getting confused

**__flcl** 13:26
Nope, it depends on previous block only

**__flcl** 13:27
You are probably confused by `def get_data_gasprice(header: Header) -> int:`
where header is actually parent header

**__flcl** 13:27
(`def calc_data_fee(tx: SignedBlobTransaction, parent: Header) -> int:`)

**karalabe** 13:27
:/

**karalabe** 13:27
so the basefee used is the one from teh current header and the blobfee used is the one from the parent

**karalabe** 13:27
that seems like a very wild idea

**__flcl** 13:29
EIP-1559 says this which seems the same as for blobs
> There is a base fee per gas in protocol, which can move up or down each block according to a formula which is a function of gas used in parent block

**karalabe** 13:30
Yes, and the tx price in the current block is defined by teh basefee in the current block

**karalabe** 13:30
obviously the basefee in the current block changes based on what was in the parent block, but the current fee is the one from the current block

**karalabe** 13:31
it seems that the basefee field is pre-execution and the exessdatagas field it post-execution, which feels a bit wonky given that they both define the gas price

**__flcl** 13:34
What I can say for sure is that we know parent's and current block's ExcessDataGas before execution

**karalabe** 13:34
you don't know the current block's exessdatagas before mining though

**karalabe** 13:35
if the excessdatagas depends on the *current* blob count

**karalabe** 13:35
since you don't know what will fit inside in the end

**__flcl** 13:36
Yes, we need to know txs

**__flcl** 13:37
But at least current block's ExcessDataGas does not effect current block's execution at all

**karalabe** 13:39
well yes because it does not exist yet during execution

**karalabe** 13:39
but it's a bad design, the price field should be advertised in the current block, not in the parent

**karalabe** 13:40
just like all the other gas fields

**karalabe** 13:41
It just feels wonky

**karalabe** 13:41
tehcnically doesn't matter, just the design feels off

**karalabe** 13:42
The current interpretation is "how much data gas was consumed in excess of the allowance at the end of the block, after all blob txs were processed" and I'd like it to mean "how much data gas was consumed in excess of the allowance at the beginning of the block, before starting transaction execution"

**karalabe** 14:00
I guess we could also make the analogy that excessDataGas follows the design of gasUsed? Feels a bit convoluted that price and capacity is mixed in a single field vs the old gas accounting

**__flcl** 14:20
I see, do you mean it'd be better to have a different field in the current block that could be used to calculate data gas price instead of parent block's ExcessDataGas? Like shift it to one block to the future?

**__flcl** 14:24
I find at least one useful application for that: you do not need to pass parentExcessDataGas everywhere

**robocopsgonemad** 16:00
just opened this to update besu version on devnet 5 - https://github.com/ethpandaops/4844-testnet/pull/111

**robocopsgonemad** 16:10
has anyone started collecting the list of reqs for devnet 6 yet?

**robocopsgonemad** 16:14
ahhhh https://discord.com/channels/595666850260713488/892088344438255616/1110531435489661008

**bridge-bot** 19:14
<dankrad> @Peter I don't see your objection, excess_data_gas is just an accounting field, similar to gas_used. It does not advertise the current gas limit, that has to be computed from it. I don't understand why we would want an additional field if we can do everything using one field?

**bridge-bot** 19:15
<dankrad> The exponential form of eip1559 is considered superior because it strictly only depends on the total excess gas (which is only approximately true in the traditional form). See here for an explainer: https://dankradfeist.de/ethereum/2022/03/16/exponential-eip1559.html

**karalabe** 19:35
<@555483069038198827> I guess the question boils down to interpretation. is excessDataGas akin to gasUsed or to baseFee?

**karalabe** 19:35
I can see both versions give or take so I can live with both, but both ways it's a bit of a new mechanism that does not fit well into the existing ones

**bridge-bot** 19:36
<dankrad> The aim is to also change current mechanism to this long term

**roberto.bayardo** 20:06
in the geth fork <@159152274659082240> implemented the verification by passing in a chain reader for fetching the parent block in order to count # of blobs https://github.com/mdehoog/go-ethereum/commit/b6f59c206ab1aea7ac91669c9bb71d690c1ac205

the need to refer to parent header/block throughout the implementation did prove more than a bit inconvenient.

**roberto.bayardo** 20:14
FWIW the name "excessDataGas" always makes me think it's a surplus of gas rather than an overage. Maybe "excessDataGasUsed" would be more descriptive.


### 2023-05-24

**karalabe** 04:38
Myweah it makes things a bit different, becauae then this header field becomes something that "validates" the body, but does not define the header chain

**karalabe** 04:38
Workable I guess, it's all semantics, but it's one less field that can be verified header-only

**karalabe** 08:29
Hey all, I found a missing validation in the 4844 spec which could lead to either a consensus fault or an infinite blob-capacity issue 😅

**karalabe** 08:30
The blocks are targeting 2 blobs are are capped to 4

**karalabe** 08:30
The cap is not validated anywhere according to the spec

**karalabe** 08:30
```
def validate_block(block: Block) -> None:
    ...

    num_blobs = 0
    for tx in block.transactions:
        ...

        # the signer must be able to afford the transaction
        assert signer(tx).balance >= tx.gas * tx.max_fee_per_gas + get_total_data_gas(tx) * tx.max_fee_per_data_gas

        # ensure that the user was willing to at least pay the current data gasprice
        assert tx.max_fee_per_data_gas >= get_data_gasprice(parent(block).header)

        num_blobs += len(tx.blob_versioned_hashes)

    # check that the excess data gas is correct
    expected_edg = calc_excess_data_gas(parent(block).header, num_blobs)
    assert expected_edg == block.excess_data_gas
```

**karalabe** 08:31
Note, `num_blobs` is permitted to be arbitrary, so whilst a single tx might at max contain 4 blobs, there's nothing stopping every single tx in a block to contain 4 blobs each

**karalabe** 08:32
The Go code from Optimism/Coinbase actually conforms to the above spec and will allow arbitrarily many blobs https://github.com/ethereum/go-ethereum/pull/26283/files#diff-066287ece438b27f896b9c7e86fc3283328e35d0cc07f83a259bcbfc3a773b26R82

**karalabe** 08:32
So at best, it's a consensus fault if other clients implemented it correctly - and not conforming to the spec

**karalabe** 08:32
Or at worse a DoS vector if all clients implemented the spec to the letter

**karalabe** 08:34
We need a check of num_blobs against MAX_DATA_GAS_PER_BLOCK

**karalabe** 08:35
Proposal:

**karalabe** 08:36
```
def validate_block(block: Block) -> None:
    ...

    num_blobs = 0
    for tx in block.transactions:
        ...

        # the signer must be able to afford the transaction
        assert signer(tx).balance >= tx.gas * tx.max_fee_per_gas + get_total_data_gas(tx) * tx.max_fee_per_data_gas

        # ensure that the user was willing to at least pay the current data gasprice
        assert tx.max_fee_per_data_gas >= get_data_gasprice(parent(block).header)

        num_blobs += len(tx.blob_versioned_hashes)

    # check that the excess data gas is correct
    asset num_blobs <= MAX_DATA_GAS_PER_BLOCK / DATA_GAS_PER_BLOB // <----------------------- ADDED
    expected_edg = calc_excess_data_gas(parent(block).header, num_blobs)
    assert expected_edg == block.excess_data_gas
```

**__flcl** 08:36
Or 
asset num_blocks * DATA_GAS_PER_BLOB  <= MAX_DATA_GAS_PER_BLOCK

**karalabe** 08:37
for sure

**bridge-bot** 11:46
<dankrad> @peter this is currently verified by the CL spec: https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/beacon-chain.md#execution-payload

**karalabe** 12:16
I don't really see a reason to not have the check in el tho (or rather in el too)

**karalabe** 12:19
Also there's no mention of this is the spec, would be nice to add it there too

**bridge-bot** 12:19
<dankrad> this is the spec

**bridge-bot** 12:19
<dankrad> the full 4844 spec is the EL (part of the EIP) and CL (which is what I sent)

**karalabe** 12:23
still at least a note should be added to the el then why it's not necessary, as it stands, the el spec is ambiguous in itself

**karalabe** 12:24
another thing to keep in mind is that you might want to validate a block outside of newPayload

**karalabe** 12:24
e.g. snap sync

**karalabe** 12:24
in that case should you or should you not detect these errors?

**karalabe** 12:25
these are kind of the reasons it feels strange that we so storngly not want to check something that we could check

**karalabe** 12:26
e.g. the spec says I should verify that excessDataGas is correct?

**karalabe** 12:26
Why not have the CL verify that?

**karalabe** 12:26
Seems arbitrary a bit

**karalabe** 12:26
My expectation is that we should veryfy everything as strongly as can

**karalabe** 12:27
and I'd rather check in 2 places than none by some strange accident

**__flcl** 14:42
I guess tx hash is `keccak256(BLOB_TX_TYPE || rlp([chain_id, nonce, max_priority_fee_per_gas, max_fee_per_gas, gas_limit, to, value, data, access_list, max_fee_per_data_gas, blob_versioned_hashes, y_parity, r, s]))`. Found no mention of it in the spec

**kevaundray** 22:08
go-kzg-4844 has just released new version 0.3.0 -- The main change being the endian switch in consensus-specs PR 3354 : <https://github.com/ethereum/consensus-specs/pull/3354>

The doc comments in go-kzg-4844 have been updated to note that it now conforms to the consensus-specs at commit `017a8495f7671f5fff2075a9bfc9238c1a0982f8`

**robocopsgonemad** 23:39
greetings other 4844 friends, I wanna introduce <@680245613258211336> who is going to be working with me getting 4844 implemented on Besu.


### 2023-05-25

**robocopsgonemad** 01:13
has anyone published any test vectors for the new rlp encodings for the blob transactions we're gonna use on devnet-6?

**holgerd77** 06:40
Gajinder <@792822129019584562> has added some test JSON files along implementation here https://github.com/ethereumjs/ethereumjs-monorepo/pull/2708/files#diff-a76b6dcee5e3a2d517d29f68ffde0072b1b7f601eea65d80b5f6d898dc84397c , not sure if this already helps as a start or if you are looking for something more generic. 🙂

**g11tech** 06:42
yes it would be nice if someone else can also confirm the encoding

**g11tech** 06:43
actually the rest of stuff derives from `EIP-2718`:```
We introduce a new EIP-2718 transaction, "blob transaction", where the TransactionType is BLOB_TX_TYPE and the TransactionPayload is the following RLP value:
```

**__flcl** 13:09
Could be even more awesome to have hashes alongside

**__flcl** 13:14
I've tried with nethermind, seems OK

**__flcl** 13:44
Here some more tests https://github.com/NethermindEth/nethermind/blob/35a4e7e91b3483419809964078999491ac3cd517/src/Nethermind/Nethermind.Core.Test/Encoding/ShardBlobTxDecoderTests.TestCases.cs
Most are in the network from, the 4th is RLP wrapped additionally

**robocopsgonemad** 14:24
very helpful, thx both of you!


### 2023-05-29

**stefanbratanov** 14:02
Hi for the CL 4844 implementers, how did you handle the ssz handling of the `PostBlock` endpoint? in Teku pre-Deneb, we retrieve the slot from the ssz bytes (that's easy just get the first uint64 field offset by 4 bytes, then we get the correct schema depending on the milestone of the slot. Post-Deneb, `SignedBlockContents` the first field of the container is the signed block container itself, so the slot is deeper nested and same logic doesn't apply. Any thoughts how you achieved it?


### 2023-05-30

**jimmygchen** 03:45
would it help to use the `Eth-Consensus-Version` header ?

**jimmygchen** 03:50
hmm just realized it's optional though

**karalabe** 06:30
The excessDataGas and dataGasUsed fields in the headers should be uint64, right?

**karalabe** 06:31
Currently the Optimism Go code uses big.Int, which doesn't make much sense

**karalabe** 06:31
at 76M excess data gas, the price is higher than the total ether in existence

**karalabe** 06:32
I mean I guess this doesn't matter much because RLP truncates the integer encoding anyway, do client's can parse it into whatever

**karalabe** 06:33
same for json, neither big.Int not uint64 is a fixed length type in these encodings

**karalabe** 06:33
But if they are in SSZ on consensus side, it's an interesting question?

**bridge-bot** 06:40
<hwwang> > <hwwang>  replying to: 
 ```@testing4844_bot wrote: 
 <Péter Szilágyi (karalabe)> But if they are in SSZ on consensus side, it's an interesting question?```
 They are `uint256` in CL

**bridge-bot** 06:42
<hwwang> `base_fee_per_gas` is also `uint256` in CL

**karalabe** 06:50
gasUsed ?

**karalabe** 06:50
If that is uint64, then imho the 4844 fields should also be changed

**karalabe** 06:50
baseFeePerGas has to be uint256 because that's a wei value which can baloow up

**karalabe** 06:51
But the excessDataGas is just a gas counter that is very heavily capped by the protocol

**bridge-bot** 06:51
<hwwang> > <hwwang>  replying to: 
 ```@testing4844_bot wrote: 
 <Péter Szilágyi (karalabe)> gasUsed ?```
 `block_number`, `gas_limit`, `gas_used`, `timestamp` are `uint64`

**bridge-bot** 07:10
<hwwang> > <hwwang>  replying to: 
 ```@hwwang wrote: 
 base_fee_per_gas is also uint256 in CL```
 I git-blamed it

In EIP, it was a field `excess_blobs: uint256`, and use this field to calculate the gas. But it was changed to use `excess_data_gas` directly in this PR (https://github.com/ethereum/EIPs/pull/5707). It seems the type of it has not been discussed.

Nice catch Péter 👍

**hsiaowei** 07:21
<@543900561460822016> should it be included and discussed in your EIP PR together?

**stefanbratanov** 07:36
yeah, managed to make it work by checking if the first field data offset is equal to 100 (4 + 96 bytes fixed signature), In that case it is `SignedBeaconBlock`. Otherwise it should be `SignedBlockContents` and handled differently. Sounds a bit hacky, but covered it with tests. 😄

**lightclient** 08:26
imo they are separate and per the 4844 call yesterday we were okay with adding the data_gas_used field

**lightclient** 08:27
happy to also make that PR though

**lightclient** 08:27
e.g. i think we should change this

**jochembrouwer** 12:15
Hi all, is there a new test set with the versioned hashes starting with KZG commitment version?


### 2023-05-31

**0x_qz** 02:58
Hi all, has devnet 5 been stopped? It seems that the block number always be 0x29125. And what is the schedule of devnet 6? We could not find a working devnet now...

**mariusvanderwijden** 06:01
Yes devnet 5 stopped, see dencun interop channel

**mariusvanderwijden** 06:02
<@552133098075193354> maybe we can get rid of this channel and only have the dencun testing channel?

**karalabe** 07:43
Seems there's another quirk in the 4844 type spec

**karalabe** 07:43
The transaction is defined as `rlp([chain_id, nonce, max_priority_fee_per_gas, max_fee_per_gas, gas_limit, to, value, data, access_list, max_fee_per_data_gas, blob_versioned_hashes, y_parity, r, s])`

**karalabe** 07:43
i.e. a few new fields, otherwise the old format

**karalabe** 07:44
Then in validation, we go on to explicitly reject the `to` field being `nil`:

```
            # destination must be not be empty
            assert tx.to != None
```

**karalabe** 07:44
Shouldn't we instead have the `to` filed be mandatory instead of optional like other txs?

**karalabe** 07:45
Then a nil field could never happen, it would be rejected already during parsing from RLP or JSON or whereever

**karalabe** 07:45
So we w2ould remove a whole class of issues by allowing nil in the data struct bot forbidding it in reality

**karalabe** 07:45
Or do we envision enabling it in the future at some point and keeping it optional for that purpose?

**karalabe** 07:53
cc <@415109946682769408>

**karalabe** 07:53
cc <@543900561460822016>

**mariusvanderwijden** 08:04
I think any future blob tx type will have a different structure, so I would vote for making to mandatory in the rlp

**karalabe** 08:05
Hmmm, interestingly, an EL client *could* just ignore the spec and make it mandatory itself only

**karalabe** 08:05
Then Geth would reject the tx when it arrives at the network / from the engine API as invalid

**karalabe** 08:05
whereas "spec conforming" clients would accept it from the wire, but reject it later during validation

**karalabe** 08:06
The end result would be kind of the same, just a weird quirk

**mariusvanderwijden** 08:06
Uh but that sounds like it could cause a bunch of issues

**mariusvanderwijden** 08:07
Better to fail the same check on all clients

**karalabe** 08:07
yes, it could get werid, so my 2c is to fix the spec

**karalabe** 08:07
(I mean I doubt it would, but still)

**__flcl** 09:09
Nethermind plans to decline early on deserialization as for other non nullable fields

**lightclient** 09:59
so this check was _intended_ to convey that you could early reject blob txs with nil `to`, but i realize it isn't so clear so i will make it clearer

**hsiaowei** 10:07
fyi CL now has no tx validation after we changed it to RLP

**lightclient** 10:17
pr to update: https://github.com/ethereum/EIPs/pull/7100

**g11tech** 10:53
correct, lodestar now treats it like any other opaque tx leaving the computed versioned hashes to tx versioned hashes matching to EL via new payload

**timbeiko** 14:36
How about we do that after devnet-6, the last 4844-only devnet? 

Not a strong opinion, though: if people want to nuke it now and move to <#892088344438255616>, I'm happy with that too!


### 2023-06-01

**barnabasbusa** 07:09
Hopefully we can get devnet 6 up in a couple of weeks. There are quite a bit of changes between devnet 5 and 6. For almost all clients it’s still a wip.

**g11tech** 15:34
I have added another harcoded testvector for network serialized tx for easy confirmation : https://github.com/ethereumjs/ethereumjs-monorepo/pull/2744/files

**g11tech** 15:48
just realized this is on little endian c-kzg, updating for big endian c-kzg

**robocopsgonemad** 18:23
Anyone got vectors for the network variants of blob txs with valid commitments and proofs?

**__flcl** 18:54
Anyone got vectors for the network


### 2023-06-02

**robocopsgonemad** 19:59
out of curiousity, does anyone know if there are any conventions yet among the L2s for rendering their data into field elements? I'm writing some tests for storing arbitrary text, and i've realized you can't just commit to truly arbitrary data, it has to be massaged a bit to fit into 32 byte field elements. Which can be done a bajillion different ways. Anyone been talking to L2s on this?

**ralexstokes** 20:04
the straightforward thing is to just partition in 31 bytes and “waste” the extra bits you could squeeze out

**ralexstokes** 20:04
you can also be smart and pack up to the field modulus

**ralexstokes** 20:05
as long as the application knows how to interpret the committed data the particular scheme doesn’t really matter

**robocopsgonemad** 20:06
right, thats my naive implementation: `0x00...31 more bytes of ascii`


### 2023-06-03

**shishirhome** 22:29
Hi, is any devnet available to test 4844? I tried with one of the github repo and opened a new issue there: https://github.com/Inphi/eip4844-interop/issues/94 . Let me know if there is any working devnet available to test 4844 ?


### 2023-06-04

**barnabasbusa** 08:25
https://discord.com/channels/595666850260713488/892088344438255616/1112825495407562864

**barnabasbusa** 08:26
We are currently waiting for client teams to implement the devnet 6 spec. Depends on their timeline when that’s going to launch.

**shishirhome** 08:38
Thanks <@412614104222531604> meantime is there any way I can try out 4844? e.g i want is to compose KZG commitment, write that into blob, read it on chain and later read the blob data off-chain. I am using c-kzg library for now that it. Nothing beyond that?

**barnabasbusa** 08:40
You gonna have a hard time finding a working client right now tbh. Some clients are still on pre devnet 5 designs where it was rlp instead of ssz, then some are on devnet 5 design where we used some ssz, and now devnet 6 is going back to using rlp again. So I would hold off for about a week or so, when we have client releases, that’s when I will also be able to spin a new devnet up.

**shishirhome** 08:42
Thanks <@412614104222531604> for the info. i will stay tune..


### 2023-06-05

**__flcl** 12:03
<@792822129019584562> <@425572898787426305> <@543900561460822016> <@898563924440543283> 
I'm a bit uncertain about header fields order, currently assuming
```
data_gas_used,
excess_data_gas
```
or you guys think this is better:
```
excess_data_gas,
data_gas_used,
```

**m.kalinin** 12:07
I don't see any difference here, the change proposed to the EIP uses the former. Whatever we choose should work but it should be consistent across the specs

**hsiaowei** 12:08
I have no preference but the (released) CL spec now follows EIP order.

**m.kalinin** 12:08
So, this is why I think in Engine API PR the order should be reversed considering an EIP as a source of it -- this is the only reasoning I have

**m.kalinin** 12:08
ok, then Engine API should follow it as well

**__flcl** 12:11
Cool, I see not big difference too. Just do not want to remake it. 
data_gas_used, excess_data_gas

**g11tech** 12:14
i have used data_gas_used first

**g11tech** 12:14
as per the EIP

**stefanbratanov** 12:14
I think the engine api PR https://github.com/ethereum/execution-apis/pull/417 already has the correct order. Just the file that is being commented on is outdated.

**kanagwa** 18:03
Hi, I'm Gabi from the Blobscan team. We're collecting valuable feedback regarding the usage of the blob transactions under the upcoming Dencun fork by users and rollup chains.

We're interested in your insights and creative ideas for potential features you'd like to see incorporated into the block explorer web app (https://blobscan.com/) we're developing for this new type of transactions. Perhaps there are certain types of metrics, specific analytical components, visualization elements, or transaction details you would like to see? . We're also in the process of creating a dedicated API and would appreciate any input you have to offer. If you can spare a few minutes, please complete our Google form: https://forms.gle/KXASChJXCuwVcAxs6

In addition, if you're involved with a rollup project, we'd love the opportunity to connect with you directly. Please feel free to send me a private message here on Discord, contact us on our discord (https://discord.gg/WdgDVK2UPA) or schedule a time to chat via my Calendly link: https://calendly.com/0xgabi/30

**marioevz** 18:09
Hi all, the hive engine-api test suite for devnet-6 has been updated and I have posted the instructions to run them over here: https://notes.ethereum.org/@marioevz/hive-engine-api-blobs

If any clients need help running their branches with this test suite just let me know and I can help with that.

**jochembrouwer** 18:44
Great!! Thanks 🙏👍


### 2023-06-07

**potuz** 00:47
I *think* arbitrum was thinking on using something intermediate, using slightly more than the 31 bytes but not the optimal approach of using several chunks to use the partial extra bits. But <@165550481156866048> would definitely know better

**plasmapower** 04:21
For reference, `math.log2(BLS_MODULUS)` is ~254.86 . That's ~31.86 bytes. The simplest solution would be to just encode 31 bytes of data into each field element, but that's only 97.3% efficiency. I believe Offchain Labs is currently looking at encoding 254 bits of data into each field element, which is 99.7% efficiency. You could theoretically encode even more data than that into each field element, but that complexity might not be worth the extra 0.3% of efficiency.

**tbenr** 10:50
hey <@412614104222531604> , just want to let you know that we are one merged PR away from  being ready for devnet6 testing

**barnabasbusa** 10:54
<#892088344438255616> is probably the more suitable channel for devnet 6 stuff.

**mariusvanderwijden** 12:26
<@412614104222531604> I think I found an issue that will block geth from syncing the devnet. I try to fix it asap, but I can't guarantee to get it fixed by devnet launch

**barnabasbusa** 12:35
geth won't have any validators to begin with, so no rush.

**barnabasbusa** 12:35
Let me know when you have a potential fix, and I'll just update the geth images.


### 2023-06-08

**jimmygchen** 05:19
<@412614104222531604> not sure if all clients have implemented the publish (blinded) block v2 endpoints, but looks like it's in scope on the devnet-6 spec?

PR: https://github.com/ethereum/beacon-APIs/pull/321

devnet-6 spec
https://notes.ethereum.org/@bbusa/dencun-devnet-6

**jimmygchen** 05:26
ah i see the publish block v2 endpoint (PR-317) in devnet-7 PR candidates, PR-321 is the Deneb changes for the same endpoint, so i think it can go to devnet-7 candidate

**.paulharris** 23:46
Apparently we're going to need all the blobs for the entire availability window to be able to contribute once we're on deneb? is there somewhere that has an overview of why that decision was made? it seems like a big step backwards and i'd like to get across the reasoning...


### 2023-06-09

**kushagrajindal** 16:27
Hi everyone, how do i run the devnet6 in my infrastructure. Is there any guide or references for help to setup the consensys node as well as the execution node in my local?

**parithosh** 18:43
Its still in a pre-launch state, i'd probably wait till more clients are on there and it feels more stable unless there's something you want to urgently test

**kushagrajindal** 19:26
<@199561711278227457> thanks for the update. Not something that i need to urgently test, just curious to learn more about it.

**barnabasbusa** 19:29
If you have ever participated in any earlier devnets/testnets, its going to be quite similar. We provide a genesis.ssz and you can set that as the initial state, and sync off of other peers provided here: https://4844-devnet-6.ethpandaops.io

**kushagrajindal** 20:07
Thanks <@412614104222531604>


### 2023-06-10

**jochembrouwer** 14:15
I would like to re-run the execution spec tests for the new 4844 transition tests (like https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5). Would there be a release soon, or should I build those locally?


### 2023-06-12

**0x_qz** 05:46
Hi, I've tried the https://4844-devnet-6.ethpandaops.io/, and I can send normal transactions, but does anyone know what is api url of beacon chain to download the blobs? In devnet 5, it is http://xxx:5052/eth/v1/beacon/blobs/head, so wonder what is it on devnet6

**barnabasbusa** 07:43
We don’t offer a public beacon API. Only authenticated access.

**0x_qz** 07:56
oh, thanks for the reply. so if I understand right, the only way to access the beacon API is to setup our own node, join devnet 6 and sync with other node, right?

**barnabasbusa** 07:57
Right, but I would hold off. As currently we have pre-devnet-6 up, and we should be launching devnet-6 this week.

**barnabasbusa** 07:57
It’s not really a network for the public just yet, as we still have lots of tiny iterations

**0x_qz** 08:00
Thanks for the update! I've followed this guide(https://hackmd.io/@jimmygchen/H1XUtBIfn) to setup our devnet5 node. Will there be a similar guide for the community to setup a devnet-6 node once the devnet-6 is ready for public join?

**parithosh** 08:19
yea, we'll have some basic documentation up but expect rough edges at this stage

**0x_qz** 08:37
sure, thanks!

**spencer_tb** 17:54
Hey! We are close to finalizing the devnet-6 changes for all our 4844 tests!! The v0.2.5 release will fail almost all tests now as the tx format is ssz so best to wait for the new release. It will be ready soon after we can validate the new tests can be consumed  🧪 🛠️ 

Currently they can't be consumed due to genesis related issues, as we have dataGasUsed/excessDataGas in the genesis block header but we are working on a workaround swiftly!

**jochembrouwer** 18:08
Great, thanks!

**marioevz** 18:09
I think the only open question on this new release is whether we should assume 2/4 blobs or 3/6, to match devnets

**bridge-bot** 18:47
<timbeiko> > <timbeiko>  replying to: 
 ```@testing4844_bot wrote: 
 <Mario Vega> [reply]: I think the only open question on this new release is whether we should assume 2/4 blobs or 3/6, to match devnets```
 I'd lean 3/6 given we've already updated the EIP + other specs?


### 2023-06-13

**jochembrouwer** 00:19
Same RE: <@552133098075193354>, I would also lean to 3/6 instead of 2/4. It would make sense to get the tests match the devnet spec (otherwise you would need to manage "test"  and "devnet" versions of the spec to test/run it)

**marioevz** 00:58
Yes that sounds good, you can actually fill tests that follows devnet 6 (only 4844 eip) using this branch: https://github.com/ethereum/execution-spec-tests/pull/139

I updated just today to include the data gas formula change but requires a modified geth branch also: https://github.com/marioevz/go-ethereum/tree/big-endian-pre-compile-vectors-rlp-txs

**marioevz** 03:33
Compiled BlockchainTest fixtures for devnet-6 in this file, contains up to PR https://github.com/ethereum/EIPs/pull/7154, _not_ including https://github.com/ethereum/EIPs/pull/7172

**marioevz** 18:53
Updated version which fixes some invalid genesis block headers <@508125616940515329>
[attachment: fixtures-4844-devnet-6-v2.tar.gz]

**jochembrouwer** 23:40
Thanks!


### 2023-06-14

**jochembrouwer** 08:50
For this tx:
```json
                    {
                        "type": "0x03",
                        "chainId": "0x01",
                        "nonce": "0x00",
                        "maxPriorityFeePerGas": "0x00",
                        "maxFeePerGas": "0x64",
                        "value": "0x01",
                        "to": "0x0000000000000000000000000000000000000100",
                        "accessList": [],
                        "protected": true,
                        "secretKey": "0x45a915e4d060149eb4365960e6a7a45f334393093061116b197e3240065ff2d8",
                        "maxFeePerDataGas": "0x03",
                        "blobVersionedHashes": [
                            "0x0100000000000000000000000000000000000000000000000000000000000000"
                        ],
                        "data": "0x",
                        "gasLimit": "0x07a120"
                    }
```

The upfront cost (sender has to have at least this amount of eth to send the tx) should be:

`0x64 * 0x07a120 + 1 + 3 * 2^17` - right?

(`maxFeePerGas * gasLimit + value + maxFeePerDataGas * common.param('dataGasPerBlob')`)

The test in question here is `blob_txs/blob_tx_attribute_gasprice_opcode.json test: 002-fork=Cancun-tx_gas=500000-opcode=GASPRICE-tx_max_fee_per_gas=100-tx_max_fee_per_data_gas=3-tx_max_priority_fee_per_gas=0`. On EthereumJS we fail this tx because the sender does not have enough eth. However, if you calculate the data gas price (this is 1), then the tx should be able to cover this.

**jochembrouwer** 08:52
Per EIP spec:

```
        # modify the check for sufficient balance
        max_total_fee = tx.gas * tx.max_fee_per_gas
        if type(tx) is SignedBlobTransaction:
            max_total_fee += get_total_data_gas(tx) * tx.max_fee_per_data_gas
        assert signer(tx).balance >= max_total_fee
```

It seems that this test filler instead checks:

```
        # modify the check for sufficient balance
        max_total_fee = tx.gas * tx.max_fee_per_gas
        if type(tx) is SignedBlobTransaction:
            max_total_fee += calc_data_fee(header, tx) * tx.max_fee_per_data_gas
        assert signer(tx).balance >= max_total_fee
```

Might be wrong here though 🤔 But I think according to the spec this tx should be invalid

**jochembrouwer** 09:03
The same goes for all the `excess_data_gas` tests

**jochembrouwer** 09:08
This is a good example: "000-fork=Cancun-new_blobs=1-parent_blobs=2-parent_excess_blobs=18-expected_excess_data_gas:0x220000"

Here we have: maxFeePerGas: 7, maxFeePerDataGas: 131072, value: 1, this tx has 1 blob, gasLimit: 21000

Upfront cost should be `1 + 7 * 21000  + 131072 * 1 * 131072`. However, account only has 278073,
This is the same as: `1 + 7 * 21000 + 131072 * 1 * 1` (here the final 1 is not the maxFeePerDataGas, but is instead the gas price of that block). I am rather certain now that this does not match the spec. CC <@892053833121923094> <@755913785620824175>

**satyajitsato** 11:42
I am new to 4844 and exploring. I want to be able to send a simple blob transaction to my local network. Could someone point me to any codebase that can do it? Thanks!

**__flcl** 11:54
Having this tool in drafts, do you want to send something specific in blobs?

**marioevz** 14:55
This is a good example 000 fork Cancun

**mariusvanderwijden** 18:39
You're right, the implementation doesn't match the spec

**mariusvanderwijden** 18:41
Implementing the right thing makes it a bit complicated, because we use one value for the check and the other immediately after for the actual computation
I think the argument would be that you can not send transactions with a max fee per data gas that you can't cover, but this should be checked in the txpools already


### 2023-06-15

**jochembrouwer** 04:28
Correct me if I'm wrong, but isn't this the same logic as for 1559? There is the maxFeePerGas (checked upon txPool) and then at some point the actual fee is deducted (which thus could be *much less* than the max fee) (in this case thus the data fee) (so maxFeePerGas -> maxFeePerDataGas in this case)

**barnabasbusa** 06:37
<@892053833121923094> are there any checkpoint sync checks in hive? 4844 coming closer, its going to be more and more urgent to ensure every client can sync off of every other client.

**jimmygchen** 12:51
I've updated the docker compose scripts for devent-6, and able to sync lighthouse/geth if you're still interested:
https://github.com/jimmygchen/eip4844-devnet

**jimmygchen** 12:53
thanks to @ ethpandaops - the instructions are pretty good!

**0x_qz** 13:17
Cool!

**trimetilo** 13:19
Hey! Blobscan is working again and syncing devnet6 - https://blobscan.com/

**jimmygchen** 13:47
looks like the block explorer (blockscout) isn't able import blocks with blobs 🙈

**parithosh** 14:03
Yea there isn't a blob supported blockscout version yet

**marioevz** 14:24
Not really, I think this can be improved, what did you have in mind? I'm thinking of starting a client, then build the chain with one of them, start a second one and then instructing this one to do a checkpoint sync to the first one and verify, ideally chain having full blobs. (And do this in a simulator that runs for all CL pairs)


### 2023-06-16

**0x_dl** 03:44
Hi Jimmy, appreciate the update! However, I got an error to start the docker containers: geth_1        | Fatal: Failed to write genesis block: database contains incompatible genesis (have 8aa19a93cdc8cd78b8f847150515ed05245083770b6946f118d14952f2885db3, new 50ad7c6870979376bfcc19e12220e4f86dec89474761b1041daa76860000e085) . Can you help? I filed an issue on the repo where you can see the complete debug log.

**jimmygchen** 04:55
Thanks for filing an issue - I've responded. Let me know if you still have issues

**barnabasbusa** 09:40
yes, something like that would be great. The issue is that blob expiry is 2w, so we would potentially need to wait 2 weeks to check if this works as expected. But any checkpoint sync testing would be better than nothing.

**jimmygchen** 10:49
Testing lighthouse / geth and seeing some issues in geth after sending a blob tx (can't send message in <#892088344438255616> , be great if i can have send access please - I'm from the Lighthouse team)

```
ERROR[06-16|10:43:11.802]
########## BAD BLOCK #########
Block: 367 (0xf051656573bad8df606bf5dc778b662f943d4642917db47d22257e5d04f6101f)
Error: data gas used mismatch (header 0, calculated 262144)
Platform: geth (devel) go1.20.5 arm64 linux
VCS: 0ee653a0-20230614
Chain config: &params.ChainConfig{ChainID:7011893055, HomesteadBlock:0, DAOForkBlock:<nil>, DAOForkSupport:false, EIP150Block:0, EIP155Block:0, EIP158Block:0, ByzantiumBlock:0, ConstantinopleBlock:0, PetersburgBlock:0, IstanbulBlock:0, MuirGlacierBlock:<nil>, BerlinBlock:0, LondonBlock:0, ArrowGlacierBlock:<nil>, GrayGlacierBlock:<nil>, MergeNetsplitBlock:<nil>, ShanghaiTime:(*uint64)(0x4000642c78), CancunTime:(*uint64)(0x4000642c90), PragueTime:(*uint64)(nil), TerminalTotalDifficulty:0, TerminalTotalDifficultyPassed:true, Ethash:(*params.EthashConfig)(nil), Clique:(*params.CliqueConfig)(nil)}
Receipts:
##############################
WARN [06-16|10:43:11.802] NewPayloadV1: inserting block failed     error="data gas used mismatch (header 0, calculated 262144)"
```

**parithosh** 10:53
You should now have access

**jimmygchen** 10:56
thanks <@199561711278227457> !

**jimmygchen** 13:25
oops sorry jsut realized I still don't have permission to send in <#892088344438255616>

**parithosh** 13:31
ah i thought you were talking about SSH access to the testnet nodes 😅 
<@552133098075193354> should be able to help give you the lighthouse role and access to `interop`

**jimmygchen** 13:32
ah thanks, I haven't tried accessing the testnet nodes, but that would be handy 😄 
<@552133098075193354> could you please provide me access to <#892088344438255616> , thanks!

**robocopsgonemad** 18:07
anyone got test vectors for the excessDataGas to dataGasPrice equation?

**spencer_tb** 19:00
Here are some specific fixtures you can try!
[attachment: datagas_calc.tar.gz]

**spencer_tb** 19:01
These are included in Mario's v4:
[attachment: fixtures-4844-devnet-6-v4.tar.gz]

**spencer_tb** 19:01
We will have a release out very soon!

**robocopsgonemad** 19:20
you rock, thx


### 2023-06-17

**barnabasbusa** 12:56
Cc <@86976728848687104>

**paulj** 16:44
added


### 2023-06-20

**jochembrouwer** 10:22
Hi <@892053833121923094> <@755913785620824175> , I just ran the v4 tests on EthereumJS (one failing test, so looking (almost) good). I was wondering though if there is  a test where there is a post-4844 fork header test where the `dataGasUsed` field is undefined (there are some at the ShanghaiToCancunAtTime15k tests which have headers with `excessDataGas` undefined, but I can't seem to find a test where it tests this scenario for the other (so `dataGasUsed`))

**jochembrouwer** 11:38
Ok, we now pass all fixtures 🙂

**spencer_tb** 15:20
Nice catch! I don't think we have one for this! We are planning to add tests for > uint64 `excessDataGas`/`dataGasUsed` header fields, so we could add specific undefined tests alongside these! 😄

**marioevz** 15:23
I sneakily added those tests in this PR over here yesterday: https://github.com/ethereum/execution-spec-tests/pull/151/commits/0102a7ab121d63ccdaf93150a4fdaf2e36b143f3

Tests all possible combinations pre and post merge of missing/present fields for excessDataGas and dataGasUsed 👌


### 2023-06-25

**chfast** 16:29
Why Blob transaction (type 3) cannot have empty list of blobs?

**bridge-bot** 16:37
<timbeiko> Made the mempool design simpler, as you can assume type 3 transactions are data heavy + low volume given the max blobs per block


### 2023-06-26

**holgerd77** 09:25
Does anyone dare an estimate where we are with 4844 stability, maybe measured with terms of software release types? Can we already call this (all specs bundled) a **release candidate**? Or are we still more in **alpha** or **beta** stage? 🙂 

I know this question is highly subjective but I find it nevertheless meaningful since changes on 4844 specs where so heavy during the last weeks and I have lost a bit my intuition if this will go on an on or if we are rather stablizing.

**chfast** 12:32
How to interpret `excess_data_gas`? Is this just a param to compute data gas price?

**chfast** 12:37
Because it is not `data_gas_used - target`, isn't it?

**chfast** 12:46
<@393119312350543872> are you working on more state tests for 4844?

**__flcl** 12:52
It's ~~indeed ~~ `max(excess_data_gas + data_gas_used - target, 0)`. But calculated using parent block's `data_gas_used`  and `excess_data_gas `

**dimitry8570** 12:55
Yes, some merged already. Nimbus client implemented 4844

**dimitry8570** 12:57
For data gas used and excess data gas need more tests though. I just did basics blobtx checks

**chfast** 12:57
I used tests from ethereum/tests by <@393119312350543872> (🙏 ) to implement `BLOBHASH` and blob transactions validation. But some things seem horrible wrong in the implementation so tests cases are still missing. https://github.com/ethereum/evmone/pull/668

**dimitry8570** 12:58
Which things?

**dimitry8570** 12:59
This tests are based on nimbus if you find implementation issue difference to the specs, lets investigate

**jochembrouwer** 15:23
`excess_data_gas` aggregates over blocks. The `data_gas_used` is a param which stores how much data gas is used (this scales with the amount of blobs per block)

**jochembrouwer** 15:25
Currently the target blobs are 3 and the max blobs per block are 6.
If a block has more blobs than the target blobs, the excessDataGas will increase. If it has less blobs than target blobs, it will decrease. (I think the data gas used in the header is to ensure that as a header verifier you do not need to download all txs, you can just take previous header and then calculate the excess data gas)


### 2023-06-27

**__kasey__** 22:57
<@360491619402776577> do you have a cli utility to replace `inphi/blob-utils` for the newer tx encoding? Or should I hack something up based on https://github.com/MariusVanDerWijden/blob-me-baby


### 2023-06-28

**0x_qz** 01:29
I am also facing the same issue to migrate the blob-utils from devnet-5 codebase to devnet-6, but it seems that the change will be a lot and need to dive into Geth to figure out how to do the change. It would be nice to have some sample code or simple guide.

**mariusvanderwijden** 05:55
I can build something today :) should be a nice break

**__flcl** 07:33
There is also working "send-blobs tool", via docker : `docker run ghcr.io/flcl42/send-blobs:latest https://localhost:8545 1 0x0000000000000000000000000000000000000000000000000000000000000000 0x0000000000000000000000000000000000000000` 

(https://github.com/NethermindEth/nethermind/tree/feature/send-blobs-tool/src/Nethermind/Nethermind.SendBlobs)

**__flcl** 07:34
(just for mass-sending blobs with random content)

**mariusvanderwijden** 08:04
https://github.com/MariusVanDerWijden/blob-me-baby/blob/b7db98fad1ce94525bbc5e2d3f931b975421f9cd/main.go#L70
This should do the trick, will add some more utilities to create actual transactions to tx-fuzz

**0x_qz** 09:37
It will be nice to have the code to demo how to create actual tx for devnet-6🙏

**parithosh** 09:41
sure, i've some internal doc for the send-blob tool, i can write a similar one for blob-me-baby and make it public

**mariusvanderwijden** 09:43
I'm already working on something like that for tx-fuzz

**mariusvanderwijden** 09:44
https://github.com/MariusVanDerWijden/tx-fuzz/pull/8/files#diff-14a0f5707575b4b65004a08c3ab243d5f503e99d2b6f2d7424a9d9c7e6d2e6edR194

**mariusvanderwijden** 09:45
It's not 100% working yet because the blobTxType is not a transaction so we need to rlp encode it ourselves before sending it via send_rawtransaction

**__kasey__** 12:35
Thanks <@360491619402776577> and <@277500722655002624>


### 2023-06-29

**0x_qz** 08:23
Hi, I've submitted a pr to blob-utils to support devnet-6: https://github.com/Inphi/blob-utils/pull/12, and all credits to <@360491619402776577> 's tx-fuzz code

**__kasey__** 15:38
Using either this, or lightly modified tx-fuzz, I get the same error from `BlobToCommitment` `scalar is not canonical when interpreted as a big integer in big-endian`
Does anyone know what the issue is? Here is the fork of tx-fuzz where I resolved some build issues I ran into + added some cli flags: https://github.com/kasey/tx-fuzz/tree/4844


### 2023-06-30

**0x_qz** 01:30
You may need to make sure every scalar(32 bytes) in the blob data is less than the modulus. The Encode function may need to be modified

**__flcl** 14:07
If you guys see an ugly stack trace with  `InMempoolForm` at the beginning of a line in nethermind logs - it's OK, we just log every place where infamous mempool form of the transactions is used. Totally fine to have it in `TransactionsMessageSerializer`

**robocopsgonemad** 15:27
Am I correct in understanding that the list of blob_versioned_hashes in the type 03 tx is unbounded in length? the spec offers no constraints on it.

**robocopsgonemad** 16:23
we are assuming the data_gas limits govern that, right?

**mariusvanderwijden** 17:59
```diff
diff --git a/transactions.go b/transactions.go
index 47e8a40..4649fa0 100644
--- a/transactions.go
+++ b/transactions.go
@@ -245,7 +245,7 @@ func encodeBlobs(data []byte) []kzg4844.Blob {
                if max > len(data) {
                        max = len(data)
                }
-               copy(blobs[blobIndex][fieldIndex*32:], data[i:max])
+               copy(blobs[blobIndex][fieldIndex*32+1:], data[i:max])
        }
        return blobs
 }
```
Sorry about that

**__kasey__** 23:47
<@199561711278227457> what tool have you been using to send blobs?


### 2023-07-01

**parithosh** 06:57
Like this:
```
docker run ghcr.io/flcl42/send-blobs:latest $RPC_ENDPOINT \
    <number-of-blobs-to-submit> <0xethereum-private-key> <0xreceiver-address>
```
You can use https://rpc.4844-devnet-7.ethpandaops.io and get some ETH from  https://faucet-2.4844-devnet-7.ethpandaops.io (or i can send you some if you give me an address)


### 2023-07-03

**__flcl** 10:16
I've added some args to the tool, they can help with the feetoolow issue - just try to increase fee multiplier to compete with other fuzzing txs if it show the error.
And now it's possible to send any blobs count per tx!
https://github.com/NethermindEth/nethermind/tree/feature/send-blobs-tool/src/Nethermind/Nethermind.SendBlobs

**__flcl** 10:17
cc: <@199561711278227457>

**parithosh** 10:18
tysm! has the docker image been updated as well (afaik our builder isn't setup for this)

**__flcl** 10:19
Yep should be there already

**parithosh** 10:21
Would you guys be able to update blobscan to sync devnet-7? 👉 👈 

afaik there's a new mock-storage requirement that made our helm charts out of date😅
and we're facing some other issue with the older version

**0x_dl** 11:47
<@466006586477772831> Hi Jimmy,  just let us know when you update the devnet 7 setup repo, will you? Thanks in advance!

**parithosh** 11:50
I made a PR here: https://github.com/jimmygchen/eip4844-devnet/pull/4

**0x_dl** 11:59
Nice!👍

**jimmygchen** 12:37
Awesome, thanks <@199561711278227457> 🙏

**0x_dl** 12:48
Got some error starting lighthouse, would you please take a look:
lighthouse_1  | Unable to open testnet dir at "/config/testnet": Unable to parse boot_enr.yaml: Message("invalid type: string \"enr:-MS4QPy930QKEBORr...

**parithosh** 12:49
just fixed it and pushed

**jimmygchen** 12:51
oops, merged too quick, let me merge again to the main fork

**0x_dl** 12:51
Wow!

**parithosh** 12:51
thanks!

**jimmygchen** 12:56
hmm I'm not seeing any peers on lighthouse with this version, looking into it

**jimmygchen** 13:01
🤦‍♂️ my earlier git pull failed and i didn't notice, rebuilding images now

**jimmygchen** 13:37
looking good now, syncing thanks <@199561711278227457>

**0x_dl** 13:42
good+1

**_tachyonic** 15:58
[attachment: voice-message.ogg]

**trimetilo** 18:59
I will look into that tomorrow 👍


### 2023-07-05

**trimetilo** 09:58
Hello. I am still investigating why blobscan is not indexing any blobs atm.

In devnet6 we moved from lighthouse to lodestar and apparently the endpoints are different.
Could you help me understanding why the endpoint to retrieve blobs in lodestar is `/eth/v1/beacon/blob_sidecars/<block_id>` while in lighthouse is `/eth/v1/beacon/blobs/<blob_id>`? Are they the correct endpoints to query?

**parithosh** 10:11
I think the API says it should be: `/eth/v1/beacon/blob_sidecars/{block_id}` (https://ethereum.github.io/beacon-APIs/?urls.primaryName=v2.4.1), so the lh one must be wrong? <@491624610215886849> <@607055410104500244>

**realbigsean** 13:13
Right! Thanks, working on a fix!

**realbigsean** 16:05
just merged a fix into this branch https://github.com/sigp/lighthouse/tree/deneb-free-blobs


### 2023-07-06

**0x_dl** 05:05
<@199561711278227457> <@466006586477772831>  Hey guys! It seems my devnet7 node cannot handle blob tx submission (rpc query works) , while the public rpc endpoint can handle submission but no receipt got (you can find it pending on block Explorer but actually confirmed).  For some reason we need to use our own node to handle blobs, so do you guys have any idea if it is a configuration issue or something else?

**jimmygchen** 05:07
are you getting any error when submitting blob tx to your node?

**0x_dl** 05:10
no error. no response

**jimmygchen** 05:11
🤔 that's strange. what tool are you using to submit blob tx?

**0x_dl** 05:13
here's the key part of the code:

**0x_dl** 05:13
tx := types.NewTx(&types.BlobTx{
        ChainID:    uint256.MustFromBig(chainId),
        Nonce:      uint64(nonce),
        GasTipCap:  priorityGasPrice256,
        GasFeeCap:  gasPrice256,
        Gas:        gasLimit,
        To:         to,
        Value:      value256,
        Data:       calldataBytes,
        BlobFeeCap: maxFeePerDataGas256,
        BlobHashes: versionedHashes,
    })

    txWithBlobs := types.NewBlobTxWithBlobs(tx, blobs, commitments, proofs)
    signedTx, _ := types.SignTx(&txWithBlobs.Transaction, types.NewCancunSigner(chainId), key)
    txWithBlobs.Transaction = *signedTx

    rlpData, _ := rlp.EncodeToBytes(txWithBlobs)
    err = client.Client().CallContext(context.Background(), nil, "eth_sendRawTransaction", hexutil.Encode(rlpData))
    if err != nil {
        log.Crit("unable to send transaction", "error", err)
    }

**0x_dl** 05:14
note that same code works for the public endpoint

**jimmygchen** 05:16
do you see any errors in the EL logs? I was able to submit a few couple of days ago, will try again now

**0x_dl** 05:20
no. it scrolls fast but surely at least no obvious errors

**jimmygchen** 05:41
parithosh Jimmy Chen Hey guys It seems

**0x_dl** 06:23
The latest commit of your repo works like a charm, thanks!


### 2023-07-07

**trimetilo** 20:06
Blobscan (https://blobscan.com/) is working again. cc <@199561711278227457>


### 2023-07-16

**kushagrajindal** 07:29
Hi everyone, I am trying to use testnet 7 and send a blob, but tx keep on failing with this error 2023/07/16 12:57:01 send tx failed: Invalid. Can someone help me with a reason. Attaching the command in thread.


### 2023-07-20

**chfast** 15:01
I'm running execution-spec-tests for 4844 finally. There are some test txs the gas limit is 21000 and there is a one blob hash. The test expect these to be valid. Am I missing something?

**__flcl** 15:22
Blob gas is counted separately and is limited by constants (max data gas per block, max data gas per tx) but not by any tx fields

**__flcl** 15:26
So you can form a transaction that does nothing but sends a blob to a non-contract address. Costs 21000 gas * eip_1559_price  + 131072 data gas * data_gas_price

**chfast** 15:26
Maybe that's it. Thanks


### 2023-07-21

**chfast** 10:21
I'm confused by this test case https://github.com/ethereum/execution-spec-tests/blob/main/tests/cancun/eip4844_blobs/test_blob_txs.py#L420-L426.
It suggests that the data gas price will be 2, but I'm getting 1 because test env looks like
```json
    "currentDataGasUsed": "0",
    "currentExcessDataGas": "0"
```


### 2023-07-31

**0x_qz** 08:58
Hello, does anyone know is there any JS version implementation for blob-utils?

**parithosh** 12:40
I think <@792822129019584562> had some way to send blobs and i'd wager it was in JS

**acolytec3** 14:40
I haven't tested this on the most recent devnets but we do have this - https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/test/sim/txGenerator.ts

**acolytec3** 14:40
that was originally based on the `blob_utils` code

**acolytec3** 14:40
<@792822129019584562> is this what you still use?

**holgerd77** 14:46
Quick additional note: there is a `4844.md` file in the same directly with some instructions on usage.

**g11tech** 15:05
this was working as last tested on devnet - 7 : https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/test/sim/4844devnet5.spec.ts (might need to match chainId for whatever network is being tested)

**g11tech** 15:05
this has instructions to use it: https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/test/sim/4844-devnet-5.md

**g11tech** 15:07
this is the actual helper to build blob tx: https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/test/sim/simutils.ts#L351

**g11tech** 15:09
seems to be similar vode in txgenerator, may be we should consolidate


### 2023-08-03

**acolytec3** 20:28
Cancun Hive test - "Request Blob Pooled Transactions"


### 2023-08-07

**0x_qz** 03:21
Hi, I am trying to launch a new devnet-7 node by following this link: https://github.com/jimmygchen/eip4844-devnet, but it failed to start the sync and report the following error, does anyone know how to resolve it?

**0x_qz** 03:22
"geth_1        | WARN [08-07|03:16:49.565] Served engine_newPayloadV3               conn=172.18.0.3:33508     reqid=1 duration="66.783µs"  err="Invalid parameters"                     errdata="{Error:nil excessBlobGas post-cancun}"
lighthouse_1  | Aug 07 03:16:49.565 WARN Execution engine call failed            error: ServerMessage { code: -32602, message: "Invalid parameters" }, service: exec
lighthouse_1  | Aug 07 03:16:49.565 WARN Error whilst processing payload status  error: Api { error: ServerMessage { code: -32602, message: "Invalid parameters" } }, service: exec"

**jimmygchen** 03:25
Hi, I ran into the same issue a couple of days ago, it looks like the geth / lighthouse versions on the devnet branches are no longer compatible, might need to go with older client versions if you'd like to test on devnet 7. I'll quickly check if the devnet7 client versions are documented anywhere

**jimmygchen** 03:54
I've pushed a `devnet-7 branch` here that uses the same commits as what EF devops uses for devnet-7 (https://github.com/ethpandaops/4844-testnet/blob/master/ansible/inventories/devnet-7/group_vars/all/images.yaml), still compiling on my machine but feel free to give it a try:
https://github.com/jimmygchen/eip4844-devnet/tree/devnet-7

**0x_qz** 04:18
Cool, will try it!

**timbeiko** 15:31
Dencun tesing call **now**
Agenda: https://github.com/ethereum/pm/issues/839
Stream: https://youtube.com/live/fQ6ugSRi3DA
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09


### 2023-08-08

**lvxing** 07:03
Hi guys, how to get the maxFeePerblobGas value of course?

**tristan_wilson** 23:52
Hi, I'm Tristan from Offchain labs working on 4844 support for our Nitro node software. We take geth as a dependency and I'm working off of https://github.com/MariusVanDerWijden/go-ethereum/tree/4844-devnet-6 and I'm looking for how to send the network representation of the blob txs. I found types.BlobTxWithBlobs which looks like the network representation but I can't figure out if there's a way currently to use ethclient.Client to send it.


### 2023-08-09

**lvxing** 01:50
hello, currently the blob gas fee in blob-utils is a fixed value, is there any RPC method that can return the current maxFeePerDataGas value?

**lvxing** 01:53
[attachment: image.png]

**__flcl** 06:45
No such method yet, but you can relatively easily calculate it knowing previous block's values

**tristan_wilson** 21:49
Marius pointed me towards tx-fuzz, it has some examples https://github.com/MariusVanDerWijden/tx-fuzz/tree/4844


### 2023-08-10

**0x_dl** 06:47
Hi guys, is devnet 7 supposed to still work normally?

**__flcl** 07:20
It's been deleted, see https://discord.com/channels/595666850260713488/692062809701482577/1138402748388356136

**0x_dl** 07:25
Thanks!


### 2023-08-11

**0x_dl** 08:23
<@466006586477772831>  <@159152274659082240> hi guys! Is it possible that I can run a local devnet with a single node,  say lighthouse+geth with the repo eip4844-interop? what changes should I make if possible?

**parithosh** 08:51
Yeah we were writing a guide to do so 😄

**barnabasbusa** 08:51
I'd recommend getting up to speed with kurtosis for a small local devnet.

**parithosh** 08:52
wait till EoD for this without bugs: https://notes.ethereum.org/@parithosh/kurtosis-example

or try it now with potential bugs (images are old!!!)

**0x_dl** 09:20
Good to know! thank you guys!

**0x_dl** 11:15
wonderful tool!  a question: how can I fund/prefund an address?

**parithosh** 11:45
Its already pre-funded 🙂
You can just use the default privkeys: https://github.com/kurtosis-tech/eth-network-package/blob/9295b3997aef6678f670d5d99c5ca7e6ff64d281/src/prelaunch_data_generator/genesis_constants/genesis_constants.star#L4

**0x_dl** 13:25
Lovely! And you saved my day!👍


### 2023-08-17

**0x_dl** 10:40
.<@466006586477772831> let us know if the repo is ready for devnet-8, will you? 😄

**jimmygchen** 10:45
It should be ready! I was able to sync with devnet-8 and send blobs

**0x_dl** 11:00
Good to know! Just pulled and ran but got devnet-7 chainID... try again..

**jimmygchen** 17:37
Are you on the main branch?


### 2023-08-18

**0x_dl** 02:33
Yes I'm on the main branch. And I did setup devnet7 before

**0x_dl** 02:35
I tried docker-compose rm -v and build --no-cache but no luck

**jimmygchen** 03:08
Good to know Just pulled and ran but got


### 2023-08-24

**chfast** 14:57
So the `maxFeePerDataGas` is now `maxFeePerBlobGas`?

**chfast** 19:36
Is this a spec change? Or only in tests?

**marioevz** 19:37
Is this PR I believe: https://github.com/ethereum/EIPs/pull/7354

**chfast** 19:38
Ok, so is this enough to track the EIP changes or should I also tack some meeting notes?


### 2023-08-29

**__flcl** 15:17
Hi guys! We are observing `engine_newPayloadV3` requests that look broken a bit in part of `blobVersionedHashes` field, which does not contain all the hashes from the transactions sometimes, from different CL clients. Do you know what it's caused by? Reorgs as a guess?

**__flcl** 15:43
And some block hashes are reported as invalid also 🤔


### 2023-08-30

**0x_qz** 07:09
Hi, we just updated our Geth dependency from devnet-7 to devnet-8, and found there is no types.NewBlobTxWithBlobs anyone, so the blob-utils that was used to upload blobs is broken now. So is there any code snippet to demo how to send blob tx based on Geth devnet-8 code base?

**jimmygchen** 08:55
`blob-utils` now supports devnet-8 if you rebuild it
https://github.com/Inphi/blob-utils

**0x_qz** 10:29
Thanks for the reply, Jimmy. I can rebuild the blob-utils, but it depends on the commit #946a2dae2e9e of lightclient's Geth repo on 8/14.  If  setting the dependency as the latest commit 79f3c2d9c96b of lightclient's Geth devnet-8 branch, the compile will failed because types.NewBlobTxWithBlobs is removed from the repo. And I think the devnet-8 network is based on the latest commit of lightclient's Geth devnet-8 branch.

**jimmygchen** 13:01
ah i see, I'm not familiar with geth code, but I'm not aware of any recent changes to sending transactions on devnet-8. The type might have been renamed or moved in latest geth, but if you just want to use the old commit as depenency to send blobs, it should still work. (I've sent blob txs to `devnet-8` using this version of `blob-utils`)

**mariusvanderwijden** 13:58
Yes we changed the way the type works,but as long as they are built correctly they work


### 2023-08-31

**0x_qz** 01:21
Cool!


### 2023-09-10

**terencechain** 23:21
I’ve observed on devnet8 that blobs are received significantly later than blocks - around 500ms late. While we expected some delay, this extent is concerning as it could lead to increased reorgs. Do the other consensus client teams see the same?


### 2023-09-11

**parithosh** 08:11
qq, do you guys already have blob metrics and a potential grafana dashboard for blob arrival data?

**terencechain** 13:14
Just logs. I'll add metrics today


### 2023-09-12

**pawandhananjay** 18:33
seeing the same thing on Lighthouse


### 2023-09-13

**pawandhananjay** 01:47
could you please run this branch for lighthouse nodes 
https://github.com/pawanjay176/lighthouse/tree/devnet8
Also, I made a grafana dash for a few blob metrics we want to check, can you add it to your setup? no rush

**pawandhananjay** 02:19
[attachment: blob_metrics.json]


### 2023-09-15

**macfarla** 02:22
Are there any hive or other tests to check the validation that blob transactions can't have an empty `to` field?

**parithosh** 08:52
rolling the cluster now, but the grafana dash already has data: https://grafana.observability.ethpandaops.io/d/b3aedc8d-cb07-41fa-aed5-c8a3bb78f1ec/blob-metrics?orgId=1

**spencer_tb** 11:05
We have a test for it here (https://github.com/ethereum/execution-spec-tests/blob/c95b81c11459449c02d7fa2681b8b40bf1fcc6f3/tests/cancun/eip4844_blobs/test_blob_txs.py#L767-L787) - but we need to hack a t8n tool to allow us to generate it, we can add it to the next `execution-spec-tests` release before devnet-9 😄


### 2023-09-18

**terencechain** 16:28
Attached are my not-so-good testing call notes. Wish I am a good note-taker, like <@898563924440543283> one day 🙂
[attachment: notes.md]

**terencechain** 16:28
cc <@552133098075193354>


### 2023-09-19

**abcoathup** 03:42
Can you post this publicly so it can be easily shared?

**terencechain** 03:47
yep, ill do it tomorrow!


### 2023-09-22

**abcoathup** 05:27
I copy pasted to hackmd https://hackmd.io/@oiYljOkuS1KY6mgjjbfQww/BJwFNsc1a

**0x_dl** 07:42
Hello, anyone aware that the latest finalized block of dencun-devnet-8 was 10 hours ago?

**parithosh** 08:16
Yeah we're debugging it


### 2023-09-28

**lukaszrozmej** 19:27
Is there a reason why the block is propagated separately from its blobs? It looks like a potential latency issue to me. Wouldn't it be better to propagate them together?


### 2023-09-29

**potuz** 00:51
Take a look at the explanation here, and the discussion that happened also in the corresponding EIP. And do it without much noise cause if Jacek hears you he'll start an argument just in case 😝 <https://github.com/ethereum/consensus-specs/pull/3244>

**lukaszrozmej** 05:05
Cool thx, were there empirical tests confirming this gives better chain latency?

**pawandhananjay** 14:01
yeah there were simulations https://github.com/ethereum/consensus-specs/pull/3244#issuecomment-1425827481

**robocopsgonemad** 22:58
i have a challenge with this test:  `ForkchoiceUpdatedV2 then ForkchoiceUpdatedV3 Valid Payload Building Requests` I was under the impression that we do not accept blob transactions into mempool till we cross the hardfork. This test timesout because we are rejecting them.  Would it be possible send the transactions just after the fork instead?


### 2023-09-30

**marioevz** 17:06
Yes definitely, it’s been a request by basically all teams and there’s no mention in the spec or EIP that they should be accepted before the fork so we’ll remove it from the test

**robocopsgonemad** 22:15
here's another one:  `ForkchoiceUpdatedV3 Set Head to Shanghai Payload, Nil Payload Attributes (Cancun)` is expecting a non-error response when it tries to call `engine_forkchoiceUpdatedV4`, which.... isn't a thing.


### 2023-10-03

**chfast** 18:24
Why is this a part of the precompile? This can be easily done outside.

```python
    # Verify commitment matches versioned_hash
    assert kzg_to_versioned_hash(commitment) == versioned_hash
```


### 2023-10-04

**lollo9015** 12:31
is it only here that the devnet9 blobscan doesnt' display any data for the blobs? https://blobscan.com/blob/0x010000defa1ae65649659e89534c0f31b86089bc9abb8f61192e036cedc7e7de

**jimmygchen** 15:15
that instance doesn't seem to be loading it, but the EF devops hosted one does, try: https://blobscan.dencun-devnet-9.ethpandaops.io/blob/0x010000defa1ae65649659e89534c0f31b86089bc9abb8f61192e036cedc7e7de


### 2023-10-09

**karalabe** 06:49
<@427491045308235776> Plop. Just saw that gokzg changed the definition of a Blob to be a dynamic type. Any particular reason for this?

**karalabe** 06:50
With no major version change, anyone who depends on go-ethereum as a library now gets a broken dep hierarchy, because Go just fetches the new gokzg

**karalabe** 06:50
Which is not backwards compatible with the old one

**kevaundray** 06:51
Hey, prysm wanted a way to do both Mainnet tests and Minimal tests

**karalabe** 06:53
Are the minimal tests different blob sizes?

**kevaundray** 06:53
yeah kind of annoying that go doesn’t respect semver, pre 1.0

**kevaundray** 06:53
Yeah they are not 4096, they are sized 4

**karalabe** 06:53
Was just wondering if this is long term teh direction and then just pull the change ourselves too

**karalabe** 06:54
Ok, will open a PR to update our code too

**karalabe** 06:54
thx

**kevaundray** 06:54
Will you be okay with supporting minimal configs too?

**kevaundray** 06:55
Alright let me know when the PR is open and I can review

**karalabe** 06:55
No, I just need to unfuckup the types 😄

**karalabe** 06:56
I just need to fix https://github.com/ethereum/go-ethereum/issues/28285

**karalabe** 06:56
Curious question tho, do we need to support minimal configs?

**karalabe** 06:56
I guess yes

**karalabe** 06:56
But how does that work?

**karalabe** 06:57
That would mean blobs thoughout can be arbitrary size

**karalabe** 06:57
Does CKZG support it? We depend on both libs, so that's would be a prerequisite

**karalabe** 07:01
Oh, btw

> Because we use generics, the minimum golang version is 1.18, which seems to be fairly conservative. However, if a lower version is needed, replacing the generics is fairly straightforward.

Go only backports security fixes to one previous version (e.g. now 1.21 and 1.20), so my suggestion is - especially for crypto libs - to be very agressive in cutting off old versions of Go. You won't be able to track what weird big.Int bug isn't hotfixed and how it might impact you.

**kevaundray** 07:01
It’s mainly used for testing, so technically no, but it’s a CL concept that I think most EL clients are looking to support

CKzg currently supports it but required a separate compile to get it working, I’ll check if that’s changed to compile time

**kevaundray** 07:05
Good point — I didn’t want to be too aggressive and maybe cause issues for geth which may be more conservative with the minimum supported geth version

**karalabe** 07:05
We only ever support the last 2 versions of Go due to the same reasons

**karalabe** 07:06
+it allows us to semi-reasonably fast use new features of the language

**karalabe** 07:06
I mean, it's up to you. Just saying what we do and why 🙂

**kevaundray** 07:07
<@206016661470314496> If geth doesn’t plan to support minimal, let me go back to the previous minor bump and then open a conversation with prysm as to how we can move forward

**kevaundray** 07:08
You won’t need to make any changes in that respects

**karalabe** 07:11
Do you have a rundown of what exactly minimal would need from EL side?

**karalabe** 07:11
I'm somewhat reluctant though to support it if there's no real network need behind it

**kevaundray** 07:13
Mainly to support two blob sizes, which implies two trusted setup files and two initialiser methods

I’m not aware of anything else, though <@755590043632140352> can give more context here

**kevaundray** 07:15
The second trusted setup for minimal is small because you only need to support blobs of size 4. You can probably hide that complexity by using the init in go-kzg that embeds the minimal trusted setup

**kevaundray** 08:33
Have made two releases:

- 0.5.0 fixes the issue by going back to mainnet only blobs
- 0.6.0 bumps the MSGV and updates the policy to what you noted above. We now test for 1.18, one version behind latest and latest.

I cherrypicked the changes for minimal onto a new branch (opened a PR) so that prysm folks are not completely blocked while we discuss support for minimal.

**parithosh** 08:55
Does geth support trusted setup files via flags already?
e.g in Teku: `  - --Xtrusted-setup=/network-config/trusted_setup.txt`. We use that to change setup files early on when things weren't stable yet. But if the feature exists, then you don't need to do anything to support minimal tests since the test runner can pass a minimal trusted setup file.

**kevaundray** 09:05
It doesn't look like you can change it currently as it uses go:embed -- so main thing to implement would be a runtime flag and the change to slices

**potuz** 10:13
Afaik there's no real network need for it. However a big chunk of our testing depends on minimal configs. Prysm runs a network from genesis and runs all forks on CI, for this we use minimal configs or it would take several hours per run. Other test environments like antithesis also run on minimal configs. It's not really required that geth supports it but it would make our life much easier instead of having to fork presumably geth just for our testing environment

**potuz** 16:58
Probably posted in the wrong channel, so reposting here, I think we can safely make minimal and mainnet blob sizes be the same, this should require no changes to client codes and no addition of runtime checks. CC <@415109946682769408> do you feel anything against this on the pyspec tests?


### 2023-10-10

**nishant0** 02:44
This would be the easiest for everyone, the alternative is that all clients ( both CL and EL) will need to load 2 trusted setups in order to work with both mainnet and minimal configs

**bridge-bot** 08:51
<hwwang> > <hwwang>  replying to: 
 ```@testing4844_bot wrote: 
 <potuz> Probably posted in the wrong channel, so reposting here, I think we can safely make minimal and mainnet blob sizes be the same, this should require no c...```
 replied on github.

**bridge-bot** 09:14
<hwwang> > <hwwang>  replying to: 
 ```@hwwang wrote: 
 replied on github.```
 If the question is "do you feel anything against this on the pyspec tests?”, the answer is yes because it slows down pyspec tests.

If the question is “if it’s bearable?”, the anwser is likely yes, but I want to run testgen to double confirm it when I’m back home later this week.

**bridge-bot** 09:32
<asn_d6> > <asn_d6>  replying to: 
 ```@hwwang wrote: 
 If the question is "do you feel anything against this on the pyspec tests?”, the answer is yes because it slows down pyspec tests.

If the question is “if it’s ...```
 is this something i can also benchmark on my machine?i would be hoping that with kev's arkworks python bindings it would be fast enough.

**potuz** 10:54
Do we have these tests on mainnet settings? I see you removed one from minimal in that PR <@415109946682769408> just want to be sure that we are still covered

**bridge-bot** 13:27
<hwwang> > <hwwang>  replying to: 
 ```@testing4844_bot wrote: 
 <potuz> Do we have these tests on mainnet settings? I see you removed one from minimal in that PR @hsiaowei just want to be sure that we are still covered```
 The test case I deleted was a unit test that was only run by pyspec CI with minimal preset. By unit test I meant there is no shared test vector output of this test case.

**marioevz** 19:12
Hey folks, I'm writing the test cases for p2p blob/block gossiping, and I was writing the happy path sanity test case where I gossip the block+blobs without corruption or delay and found that if I broadcast the block first and then the blobs, some of the clients have trouble following the chain.
If I gossip the blobs first and then the block it's all good.

Is there a part of the spec I'm missing that we should gossip first the blobs and then the block or have I just found an issue?

**bridge-bot** 19:32
<realbigsean> this could be an issue, clients should be able to handle either order

**marioevz** 19:44
I can send you some logs if that's ok, I was using an outdated version so that might be the issue

**bridge-bot** 19:48
<realbigsean> yea sure, if lighthouse is having issues. Even if it's an old version, I would have expected we'd handle it fine


### 2023-10-12

**0x_dl** 11:36
Hello! With devnet-9, I sometimes get zeros by calling blockhash(blockNumber)  in the solidity contract, where blockNumber is within the latest 256 blocks. Does anyone have any idea why?

**parithosh** 12:35
which contract do you refer to?


### 2023-10-13

**0x_dl** 03:24
Sorry I mean no particular contract, just a test contract that uses `blockhash()`

**parithosh** 07:01
hmm, gotta try it myself - cc <@360491619402776577>

**mariusvanderwijden** 07:13
I would be extremely suprised if that was to happen, especially since all clients seem to agree on i

**0x_dl** 09:32
could be less than a 1% probability according to my abservation, but just let you know in case it happens to anyone else

**__flcl** 09:58
Is the probability near 0.004? (I guess you query the current block's hash or query N-257 one)

**0x_dl** 11:33
This is the code in use:          require(block.number - blockNumber <= 64, "block number too old");
        bytes32 bh = blockhash(blockNumber);
        require(bh != bytes32(0), "failed to obtain blockhash");  // this is the error being caught

**0x_dl** 11:41
And it is unlikely that blockNumber is current block since there was a long process after the block is produced and before the contract is called. Any other possibilities?

**__flcl** 13:05
Can't argue a lot about internal logic of an unknown program, but a formal `require(block.number > blockNumber, "just in case");` might reveal some not expected behavior. Like if the contract was called twice by another contract in the same transaction.


### 2023-10-16

**0x_dl** 01:59
Ok, that is something we can try, thanks!


### 2023-10-17

**marioevz** 01:22
Teku - Hive


### 2023-10-18

**robocopsgonemad** 14:38
do we have any ideas on why 2 hive tests in the engine-cancun test are still timing out for all clients?

**spencer_tb** 15:07
Planning to look into to this later today - hopefully a quick fix 😄


### 2023-10-19

**potuz** 11:52
<@427491045308235776> <@206016661470314496> Hi, I'm wondering if there's a better way of dealing with the crypto library dependency graph for Prysm and was hoping you could help me. We depend on geth for many types, and geth depends on go-kzg. Now in order to pass spectests for example with the new trusted setup, the following steps need to be coordinated:
- Go-kzg adds the changes
- geth points to those
- prysm then points to that version of geth and go-kzg
- go-kzg releases a new version
- geth points to that
- only then prysm points to the released version of go-kzg.

This is in big part a prysm caused problem cause we depend on geth presumably it's not so bad for geth cause geth can simply wait until it sees fit to update to a new go-kzg version (did I get this right?), but this does not seem to be maintainable for us as is. cc. <@476250636548308992>

**kevaundray** 12:16
If geth is okay not pointing to an official released version, then we can point to master of go-kzg and also master of c-kzg, then have prysm use that branch until its merged.

If go-kzg makes a release now, then since golang doesn't respect semver pre 1.0, we may have some users being automatically updated to the new breaking change version

**robocopsgonemad** 12:26
idk if this is a clue, but those two do not timeout for me running locally with a single instance of besu.

**kevaundray** 12:40
I've made this PR to geth to update it to use the latest commits from c-kzg and go-kzg: https://github.com/ethereum/go-ethereum/pull/28383

The main change is the trusted setup file

**potuz** 12:49
It's sorta silly that three different repos are replicating this trusted setup file because none can trust the other 🙂

**parithosh** 12:53
cc <@543900561460822016> , could you add this to your devnet-10 branch please ? 😄

**kevaundray** 12:57
go-kzg has a method which uses the mainnet trusted setup, so it does not require you to pass it as input, though I think its reasonable that clients store their own json file and use the generic method due to the importance of the trusted setup file

**potuz** 12:59
yea we know that you keep the file, but we can't rely on this, so we download the trusted setup from the spec repo, parse it at startup with go-kzg. I assume geth does the same


### 2023-10-20

**robocopsgonemad** 12:52
hmmmm we are using what is in c-kzg lib, not spec repo... guess we could get "closer to the truth"

**cheeky_gorilla** 15:49
Any chance someone has an up-to-date source on the expected reduction in cost for L2s posting data after 4844? "10x" and "orders of magnitude" cheaper gets thrown around, but maybe there's something more exact? Or otherwise, a rough estimate based on recent testing?

And perhaps a source on how this impacts the overall TPS? I have the below from Ben Edgington, but it's relatively old! https://docs.google.com/presentation/d/1p5Q32odNNhK1d8fAXc7O4u7CWiUtYSBuGn9IiemcRa8/edit#slide=id.g1d5931c790e_0_1747

Need this for "Impact Metrics" for Protocol Guild's RPGF 3 application! 😋

**abcoathup** 19:01
Given it's retroactive PGF maybe wait for Dencun to go live (assuming this will happen after RPGF 3 voted on) and include EIP4844 in RPGF 4 with actual metrics.

**cheeky_gorilla** 19:30
Yeah I get where you're coming from, but although the implementation isnt 100% done yet, the research is! So that's work that could be retroactively rewarded! In any case, we're just trying to be thorough in the application, mentioning as many things as the character count allows 🙂

**potuz** 20:15
<@561890759897382912> no one knows but I will put money that it's neither 10x nor orders of magnitude more. Happy to set up a friendly bet with someone I trust here

**potuz** 20:17
Although it's going to be very hard to collect that bet cause we will start to read about the generated demand and the corresponding increase in gas price

**robocopsgonemad** 20:52
i'd bet <@561275259454619659> must have some kind of estimated expectation... i wonder where he would set the line on that bet


### 2023-10-21

**cheeky_gorilla** 08:12
If there's no clear metric at this time then no problem, we wont make one up. But thanks for everyone's thoughts! I recuse myself from any bet 😚


### 2023-10-27

**0x_dl** 10:16
Hello again! Any idea how this is working in devnet-10? It seems no pre-fund now.

**parithosh** 10:49
we use a different mnemonic for public devnets. You can find a faucet here: https://faucet.dencun-devnet-10.ethpandaops.io/


### 2023-10-30

**0x_dl** 02:13
OK thanks!


### 2023-11-01

**0x_dl** 02:13
<@466006586477772831> Hi Jimmy!  I hope you are not too busy updating your eip4844-devnet repo, but we are already used to depending on your repo for devnet node updates. Thanks in advance!

**0x_qz** 02:53
We are also waiting for the devnet-11 node setup guide update when you have time, Jimmy  🙂

**jimmygchen** 03:27
Hi <@810328055917707278> <@709649004559859772> the `docker-compose` setup has been updated to work with devnet-11! I've been able to sync on my machine

**0x_dl** 04:20
👍 Great job Jimmy! Now it's running smoothly!


### 2023-11-03

**lvxing** 02:29
Hi, is the devnet network undergoing stress testing now? The gas has not dropped for a long time.

**lvxing** 02:29
Also, is there any rpc method to get the blob gas price?

**__flcl** 06:23
We are discussing adding of it, wanna test a prototype?

**parithosh** 08:30
Yeah, its being spammed with tx and blobs

**parithosh** 08:30
i can stop it if its needed

**__flcl** 08:57
Could you keep it going for an hour at least, want to test estimation

**parithosh** 09:00
sure, ill leave it alone 🙂

**__flcl** 09:20
Thanks!

**__flcl** 09:23
Seems working! To test `eth_gasPrices`  check https://hackmd.io/hwscuUSBQaGAfa3dbYt9zA#Prototype
The API is just an idea and a subject to change, feedback is highly appreciated!


### 2023-11-07

**karalabe** 09:32
Doing some polishes in Geth's VM code. I kind of realized that there's an opcode assymetry:

We have BASEFEE and GASPRICE
But we only have BLOBBASEFEE and have no BLOBGASPRICE

Would it make sense to add the latter to make thing symemtric and expose the blob fee cap to the EVM too?

**karalabe** 09:33
cc <@360491619402776577> <@543900561460822016>

**karalabe** 09:38
or call it BLOBFEECAP for all it matters

**yperbasis** 12:07
There's no priority fee for blob gas, so no distinction between blob base fee and effective fee.

**karalabe** 14:13
Ah yeah. no way to retrieve the gasfeecap either, ok

**_shemnon** 15:16
So MEV markets will need to get the tip from the transaction delivering the blob rather than the blob itself then?


### 2023-11-09

**qizhou** 08:15
FYI: we have performed ~ 6 days stress test on devnet-11 with 19678 txs and blobs (1 blob per tx).  So far so good!


### 2023-11-16

**trimetilo** 13:25
Hello! I am updating blob-utils to make it work with devnet-11 and I have a branch which can send transactions with blobs now. However the txs remain in the mempool without confirmation. Any idea anyone?

```
eth.getTransaction('0x46387e6754b4275ac940a0f9e309499bce097114a3dc91e2ca70beec8f3db687');
{
  accessList: [],
  blobVersionedHashes: ["0x018df59ea0e06856600198dbab80039388ca10e1ce150489c32ee19e319fd4e7"],
  blockHash: null,
  blockNumber: null,
  chainId: "0x1a1f0ff45",
  from: "0x760005deaae1c79146529dbb6eed12a7b15d015a",
  gas: 21000,
  gasPrice: 10000000000000,
  hash: "0x46387e6754b4275ac940a0f9e309499bce097114a3dc91e2ca70beec8f3db687",
  input: "0x",
  maxFeePerBlobGas: "0xb2d05e00",
  maxFeePerGas: 10000000000000,
  maxPriorityFeePerGas: 2000000000,
  nonce: 2,
  r: "0xfc0e4dd9e678b4fbc5085ce1ecda549cbf5ec8ac2f7b0c3dc29846c91717e06a",
  s: "0x5130b05134bfdffdc3a1b4907f43e18fefbb7fc2344ac7c77e3dd7783bd8e380",
  to: "0x0000000000000000000000000000000000000000",
  transactionIndex: null,
  type: "0x3",
  v: "0x1",
  value: 0,
  yParity: "0x1"
}
```

**trimetilo** 14:15
Ok got it working! (the account I was using had already sent many txs that were unconfirmed due to low gas - using a new account solved it)


### 2023-11-17

**lvxing** 06:07
Hello, what will happen if geth synchronization fails?
[attachment: image.png]

**lvxing** 06:39
<@548344914572869636> Hi, I run https://github.com/jimmygchen/eip4844-devnet on the server and the synchronization keeps failing.

**lvxing** 06:39
Is there something wrong with the configuration?

**trimetilo** 11:58
We are running it for blobscan without any issue. Make sure your ports are open and the hard drive is fast enough


### 2023-11-23

**proxima424** 19:26
What will be the actual gas costs of a blob uploading transaction and will it affect gas prices of other simple txs in the mempool?

**proxima424** 19:27
sorry if the doubt sounds silly 🫨


### 2023-11-28

**chfast** 19:16
What are possible values for `excess_blob_gas`. Is this `[0, TARGET_BLOB_GAS_PER_BLOCK]`?

**__flcl** 20:51
If you have blocks full of blobs for a long time, it accumulates without limit. (I guess the only indirect limit is price, which raises faster than excess blob gas)


### 2023-11-29

**0x_qz** 05:57
hi, we were using RPC to query the history state data from the official geth node (like 400 blocks before), but it reports that "missing trie node, the state is not available", does anyone know what is wrong? (The issue can be reproduced by "curl -H 'Content-Type: application/json' -X POST --data '{"jsonrpc":"2.0","method":"eth_getBalance","params":["0x8943545177806ED17B9F23F0a21ee5948eCaa776", "0x320C8"],"id":1}' https://rpc.dencun-devnet-11.ethpandaops.io/")

**parithosh** 07:44
I don't think we're running an archive node for the rpc there. So I'd recommend running your own node as an archive and querying that.


### 2023-11-30

**0x_dl** 02:51
<@466006586477772831> Hi Jimmy! You won't let us wait too long before your repo update to devnet-12, won't you? 😛

**jimmygchen** 05:12
Hi, I'm going to test it now - will let you know when I've pushed the updates.

**jimmygchen** 05:31
Updated now

**barnabasbusa** 11:41
give it a few  more months and Jimmy gonna have the config before we do 😂

**0x_dl** 11:46
You can always count on Jimmy.👍

**skottie3916** 17:36
can anyone point me to a resource to create blob transactions using foundry cast?

**skottie3916** 17:38
looks like blob-utils on github is roughly what im looking for


### 2023-12-02

**qizhou** 04:10
We would like to perform another large stress test on devnet-12 and EIP-4844 BLOBs, which needs about 5000 test ETH.  Could anyone from ACD send us?  Our test address is 0x8591a34Dc89E7A801F1f7e1F5eCaB48Dd4a7c9e6.  Thanks in advance!


### 2023-12-04

**parithosh** 08:31
just sent 🙂
`0xbd862319251633d362ac616501b67a3eeb4de960a8b9947f892e4ef8ab1304fd`

**qizhou** 16:27
Thx!


### 2023-12-06

**lvxing** 09:19
<@466006586477772831> hello, I have a question, why can’t I start the lighthouse now?

**lvxing** 09:19
[attachment: image.png]

**lvxing** 09:20
eip4844-devnet-lighthouse-1 exited with code 1

**lvxing** 09:20
[attachment: image.png]

**pawandhananjay** 09:29
looks like you are starting a new network so might need to nuke your existing db's

**lvxing** 09:45
I executed "docker-compose rm -v", is there anything else I need to remove?

**pawandhananjay** 09:46
removing datadirs for geth and lighthouse should be sufficient i think

**lvxing** 09:51
I use the "https://github.com/jimmygchen/eip4844-devnet" library to run it. Where are the files they save? Thanks!

**pawandhananjay** 09:55
the volume seems to be in `lighthouse_data`, doing `docker-compose rm -v` seems like the way to go according to the readme

**lvxing** 09:56
"docker-compose rm -v" was executed multiple times, but still failed.

**pawandhananjay** 10:07
not sure in that case, might have to wait for jimmy to chime in when he's online

**lvxing** 10:15
OK, thanks

**jimmygchen** 20:24
Starting Lighthouse on devnet-12


### 2023-12-10

**bridge-bot** 10:29
<flcl42> > <flcl42>  replying to: 
 ```@testing4844_bot wrote: 
 <iugin> hiring  ||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​||||​|...```
 Are you hiring a pipe?


### 2023-12-12

**killari.** 12:00
hey. I want to understand more about what blob transactions inputs are and what they can do. Is there some documentation about them? They contain `data`, `value` and `to` field. So I guess you can send a blob, attach eth and also execute contract as well?

**killari.** 12:01
is the blob payload valid already for that contract execution?

**__flcl** 13:03
It's a regular transaction, a contract can be called with data passed, and balances may be changed, but you can't create contracts with it, `to` **must** be set

**__flcl** 13:04
Another difference is that you can access blob versioned hashes from code.

**killari.** 13:05
can you access the blob that you create on that transaction?

**__flcl** 13:07
Only its versioned hash, not a bit of actual blob data

**killari.** 13:24
okay, so then it would make sense to add blobs to `eth_call` is there spec for that?

**__flcl** 13:36
Hm it seems like it's already there https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/schemas/transaction.yaml

**__flcl** 13:36
Referenced in https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/eth/execute.yaml#L1

**killari.** 13:43
okay thank you!

**killari.** 13:44
hmm, that takes in just versioned hashes. Eventhought when you send such transaction, you need to include the actual blobs

**killari.** 13:44
so the API is different to transaction sending?

**__flcl** 13:46
Not sure why, may be to confirm their validity. EL can validate blobs have correct data(you cannot post any data via blobs, there are limitations), and also calculate hashes from them to compare

**__flcl** 13:47
You can send blob transaction vis eth_sendrawtransaction, all stuff should be sent there in rlp format, including blobs, commitments and proofs

**killari.** 13:47
hmm, `eth_sendTransaction` doesn't have support for blobs?

**__flcl** 13:48
Yes, and I don't expect it will be

**killari.** 13:48
hmm, why not?

**__flcl** 13:49
Why do you need it?

**killari.** 13:50
so you can request to send such transaction

**__flcl** 13:56
https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/eth/submit.yaml#L1 actually use the same structure as for eth_call, so I guess some EL may actually handle it

**killari.** 13:57
just with the hashes, not with the full blob data thought 🤔

**__flcl** 13:57
Actually it has blobs: https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/schemas/transaction.yaml#L414

**killari.** 13:58
I am asking about this, as I am working with `eth_multicallV1` and we are adding support for blobs. And I am not sure on what the API should look like

**killari.** 13:59
hmm still `commitments` and `proofs` are missing from that

**killari.** 14:00
as when sending a raw transaction, those are also needed

**__flcl** 14:02
Nice question! Yes,  but in theory you can generate them from blobs on el side, let me ask the team about that.


### 2023-12-14

**qizhou** 02:50
Summary on EIP-4844 stress test on devnet-12: we spent 6.3 days to send 21485 Txs with 44455 BLOBs.  All Txs use 2000 ETH.  We also download all uploaded BLOBs from CL and store them in our EthStorage BLOB network.   All are running well!  (except that https://rpc.dencun-devnet-12.ethpandaops.io seems to be out of sync).

**killari.** 08:54
did you get any replies for it?

**killari.** 08:55
I wonder if the idea is that when user does `eth_sendTransaction` with blob, the client would calculate the proofs and commitments, and then sign it and send the raw transaction to node?

**__flcl** 09:05
We discussed it a bit in <#804019759934078987>. Seems to me that you don't need full "network" form of tx  for `eth_multicallV1`, just `blobVersionedHashes` field. You can't access proof/commitments/blobs anyway.

**__flcl** 09:07
But in this way proofs and commitments will not be accessible by your code, which may be important for contract call(you might want to pass commitment and proof for precompile I guess). `eth_fillTransaction` is a separate method that may help with calculation of them

**killari.** 09:08
that's right. However, we feel that it would be also useful to be able to simulate exact transactions multicall and eth_call. So you can just take existing transaction, remove signature fields and you are good to go

**killari.** 09:09
before, you could estimate gas cost of transaction by just passing it to estimate gas method. You can no longer do that with the current spec

**__flcl** 09:09
Why?

**killari.** 09:09
because the transaction object is different

**__flcl** 09:10
Do you mean network form?

**killari.** 09:10
yea

**killari.** 09:11
I think it would make sense to be able to take in all the fields as the normal transaction has, and then add support for only passing the hashes

**__flcl** 09:17
Yeah, seems like you have to store payload form and blobs/commitments/proofs container separately for `eth_multicallv1` and then make network form later when really call `eth_sendTransaction` or so

**killari.** 09:18
well, we are planning to support both: 
1) pass just hashes
2) pass blobs, hashes, commitments and proofs

we feel just the other methods should be doing that as well

**__flcl** 09:23
My intuition says more specialized and simple methods are better. It also says that a lot of EL implementers will provide a lot more arguments against handling both forms by methods

**killari.** 09:24
right. I feel its more complex that multicall would not take a normal transaction to do simulation for

**killari.** 09:25
the current methods support that, after 4844 they won't be. Which I feel is a big mistake

**__flcl** 09:30
I see your point. Which is also inconvenient is that you cannot even have payload form as a subarray of the network form

**__flcl** 09:31
We can describe it as an issue or a hackmd note and discucss during ACDE or so

**killari.** 09:31
yeah. I don't understand why the network form adds one layer to the transaction, that we didn't have before

**__flcl** 09:35
Wrapper data (blob/commitments/proofs) belongs to DA layer which is separate from EL. If we had it in transaction we had to store it forever on EL side, but by definition it should be on DA layer(CL plays this role) and disappear after some time. EL executes payload form if it wants to sync blocks.

**killari.** 09:35
hmm ah i see

**sky.cactus** 09:35
How does a dapp (which only connects to the EL via JSON-RPC API) submit a blob?

**killari.** 09:35
so I feel eth_call and such methods should be able to take the whole wrapper

**__flcl** 09:37
<@543900561460822016>  has a solution for it in form of `eth_fillTransaction` to prepare blob related fields and then you can just send it via `eth_sendRawTransaction`

**killari.** 09:37
```ts
{
    method: 'eth_sendTransaction'
    params: [{
        ...,
        blobs: [0x..., 0x..]
    }]
}
```
like this I think?

**__flcl** 09:38
If you have kzg lib (I think it's possible for web) you can do it fully on client side and just send raw tx

**killari.** 09:38
and then a wallet would bundle the rawtransaction from eth_sendtransaction

**killari.** 09:40
<https://etclabscore.github.io/core-geth/JSON-RPC-API/modules/eth/#eth_filltransaction> hmm I didn't know about this method

**__flcl** 09:41
Cos it's not a standard method yet and it does not yet help with blobs, we are just discussing it

**killari.** 09:42
yeah. I failed to find a proper spec for it :D

**sky.cactus** 09:45
So the application doesn't need to create proof/commitment/hashes?  It just needs the blob data?

**sky.cactus** 09:45
`eth_sendRawTransaction` includes both the `blobs` array as well as the commitments/proofs/hashes (all RLP encoded)?

**killari.** 09:45
it can be outsourced to wallet as well

**killari.** 09:46
thats right

**__flcl** 09:48
Just fyi: it's one of approaches in discussion that is not implemented afaik. The only working way for now is to send `eth_sendRawTransaction`

**sky.cactus** 09:52
Ewe, that seems terrible on the surface (only being able to send via raw transaction).  Is there an argument *against* making blob transactions work with `eth_call` or `eth_sendTransaction`?

**killari.** 09:52
complexity, also the wrapped transaction is bit ugly as the other transactions are not wrapped

**sky.cactus** 09:53
What do you mean "wrapped transaction"?

**killari.** 09:54
"Blob transactions have two network representations. During transaction gossip responses (PooledTransactions), the EIP-2718 TransactionPayload of the blob transaction is wrapped to become:

`rlp([tx_payload_body, blobs, commitments, proofs])`
"

**killari.** 09:55
eth_call just takes `tx_payload_body`

**__flcl** 09:56
Need to mention tx type byte also

**killari.** 09:57
oh right

**__flcl** 09:59
network form `BLOB_TX_TYPE || rlp([tx_payload_body, blobs, commitments, proofs])` vs payload form `BLOB_TX_TYPE || rlp(tx_payload_body)`

**__flcl** 09:59
~~Hm the eip does not have it~~ Nevermind, I guess mention of EIP-2718 there is enough

**sky.cactus** 10:06
Hmm, this feels wrong.  Can we still change this?

**sky.cactus** 10:06
It doesn't follow the paradigm of the rest of the API, which is that you pass human readable JSON and do not need an RLP encoder in your app.

**sky.cactus** 10:07
Oh, I see.

**sky.cactus** 10:07
Hmm, if the commitments and proofs are derived, why are they passed around the network?

**sky.cactus** 10:07
Seems like it would make more sense to *not* pass around commitments and proofs and instead derive them on each client, rather than wasting network bytes on it.

**__flcl** 10:10
You need to know them in advance

**killari.** 10:14
this is my understanding of the situation: https://hackmd.io/dBHSRpVRTVi3KEnw4MJuSQ

**sky.cactus** 10:18
Then how does `eth_sendTransaction` work with only the blob data supplied?

**__flcl** 10:18
> Just fyi: it's one of approaches in discussion that is not implemented afaik. The only working way for now is to send `eth_sendRawTransaction`

**killari.** 10:19
<https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/eth/submit.yaml#L1> spec says it works, so it must :D

**sky.cactus** 10:19
OK.  So blob body, commitments, and proofs are all required.  It is only the hashes that can be derived from those?

**killari.** 10:19
oh. I thought commitments and proofs can be derived from blob?

**killari.** 10:20
hmm seems like you cannot

**sky.cactus** 10:21
This is what I would expect:
```json
{
    ...
    "method": "eth_call",
    "params": [{
        "type": "0x3",
        "to": ...,
        "data": ...,
        "blobs": [
            {
                "payload": "0x...",
                "commitment": "0x...",
                "proof": "0x...",
            },
            {
                "payload": "0x...",
                "commitment": "0x...",
                "proof": "0x...",
            }
        ]
    ...
    }
}
```

**sky.cactus** 10:22
Same format for `eth_sendTransaction`.

**__flcl** 10:23
You can

**__flcl** 10:23
And hash is made from commitment

**sky.cactus** 10:23
Recommend changing the suggestion to have the blobs be an array of objects, not 3 arrays that all have to be exactly the same length and align.

**killari.** 10:24
I feel that array format aligns more to the rlp representation, but I guess it doesn't need to align that

**__flcl** 10:24
<:crazycry:932693133546889216>

**sky.cactus** 10:24
Hmm, ☝️ you implied that the payload alone isn't sufficient?  Did I misunderstand?

**sky.cactus** 10:25
Network format has very different requirements from JSON-RPC.  Network format cares about size on wire and speed of decoding, JSON-RPC cares about readability and dev UX.

**__flcl** 10:25
I mean when you post blobs you may sometimes want to pass commitments and proofs via calldata. And you need to calculate them on client side before sending

**sky.cactus** 10:26
Commitments and proofs can be computed from the blob payload though?  They are derived purely from the blob alone?

**__flcl** 10:26
Yes

**sky.cactus** 10:26
Is the derivation time for the commitments and proofs significant enough that we don't want clients generating them for some reason?

**sky.cactus** 10:27
Like is the proof a zkProof of some kind that is incredibly expensive to compute, or is it more like a merkle proof?

**__flcl** 10:28
Quite a quick process, you just need kzg library to do this work on client side which is not always the case(we do not expect it to present in all clients (like web ones for example))

**sky.cactus** 10:29
OK, in that case I think `eth_sendTransaction` and `eth_call` should have `commitment` and `proof` fields optional.  If they are present and they don't match the `payload`, then an error is returned (INVALID_PARAMETERS probably).

**sky.cactus** 10:30
This gives application developers a way to verify that they generated commitment and proof correctly, and also a way to provide blob data without having to have all of the necessary libraries to compute the commitment and proof themselves if they don't need it.

**sky.cactus** 10:30
We may want to consider providing a mechanism for applications to ask the client to generate the commitment and proof for them (and return it), but I think that is out of scope for `eth_sendTransaction` and `eth_call`/`eth_multicallV1`.

**__flcl** 10:31
Sounds exactly like `eth_fillTransaction`

**sky.cactus** 10:33
Similar discussion happening in https://discord.com/channels/595666850260713488/1184595055055470762/1184596394049282108, we should probably consolidate.


### 2023-12-15

**koloz193** 13:48
hey all, i trying to test out some blob transactions locally and on devnet12 but regardless of if i use the nethermind sendblobs tool or blob-utils i still seem to get `2023/12/15 08:45:40 failed to send transaction: invalid blob 0: can't verify opening proof` i saw a similar issue from someone back in march https://discord.com/channels/595666850260713488/1031999860997619843/1087872628670341150 but it sounded like it was a geth issue that shouldve been resolved by now. any ideas or better ways to send blob txns?

**__flcl** 13:59
hey all, i trying to test out some blob


### 2023-12-18

**0xtylerholmes_** 19:51
I heard there was some devnet testing around slashable blobs, curious if anyone knows who wrote the broadcast impl for this, wanted to test a few things on some local testnets around this behaviour.

**marioevz** 19:52
Hey, it's all here: https://github.com/marioevz/blobber/tree/main/proposal_actions

**marioevz** 19:53
for the broadcast we are importing prysm code, it generates a dummy devp2p peer and broadcasts from there

**marioevz** 19:53
Here's the broadcast code: https://github.com/marioevz/blobber/blob/main/p2p/broadcast.go

**0xtylerholmes_** 19:59
thanks

**parithosh** 20:02
If you're doing basic things and using kurtosis already, its built in: https://github.com/kurtosis-tech/ethereum-package/pull/401
we haven't tested slashing in kt yet


### 2023-12-19

**koloz193** 20:36
any idea when there's going to be solidity support for the `HASH_OPCODE_BYTE` opcode?


### 2023-12-26

**__flcl** 14:38
It's not exactly what you are asking about, but in case you just need to call the opcode: https://github.com/ethstorage/eip4844-blob-hash-getter/blob/main/contracts/BlobHashGetter.sol

**koloz193** 17:04
Yea I did something similar in yul with `verbatim_1i_1o` but was curious when we’d have access via something like `tx.versioned_hashes`.  From the solidity gitter it looks like it will come sometime in January


### 2023-12-28

**lvxing** 06:31
https://rpc.dencun-devnet-12.ethpandaops.io  Hi, has this rpc problem been fixed? Recently, transactions sent through this rpc directly failed.

**parithosh** 08:53
RPC was being hammered by an explorer afaik. It should be fine now, give it a shot?

**phillux__** 15:25
Hey ethereans, I have some questions about how eip4844 blobspace txns work in practice. I hope this is the right channel, lmk if there’s a better channel for this…

One part about getting a blob on-chain is that there are two transactions, one to get the blob and one to fill it. A few things about this I want to know:
- if I get a blob that is included, must it be filled with anything?
- if I get a blob that is included, and I want to fill it with data, can i procure the blob in one step, then fill it with data “later”? Even if it’s just a few seconds delayed within the window before the block is included on-chain?
- can I only get a blob in the next block, or can I get one in X blocks ahead? (Can I plan the exact slot/block this happens if so?)

**rjected** 20:14
> One part about getting a blob on-chain is that there are two transactions, one to get the blob and one to fill it
I don't think this is correct, you just send a transaction with a blob attached. It cannot be filled, the blob _is_ the data

**rjected** 20:21
to answer the questions:
1. blob == data that you care about, there is no fill step
2. everything happens in one step, you send `(transaction, blobs)`, it gets included in a block like any other transaction
3. refer to normal 1559 transaction / block inclusion - your blob tx may not be competitive enough to be included in the next block, or other blob txs may have a higher priority fee. There can be max 6 blob txs per block. If the validator for the slot is using mev-boost then maybe you could send the blob tx as a bundle to control when it is included.


### 2024-01-02

**satyajitsato** 15:30
In the progress tracker of Cancun (https://github.com/ethereum/execution-specs/blob/master/network-upgrades/mainnet-upgrades/cancun.md) for Geth's 4844 only this PR is mentioned: https://github.com/ethereum/go-ethereum/pull/26940

Does it mean this PR itself covers all or most changes related to 4844 in Geth or are there other PRs related to 4844 in Geth as well which should be part of the table?

Just wanted to have all the related PRs at one place to have full detailed understanding of the implementation. 🙂

**qizhou** 18:09
Upload a file (image) via EIP-4844 blobs on devnet-12.  Cheers!  https://0x9bc02c1aa4f26ea4786558b1b312a2f0f9a74373.3333.w3link.io/tower.jpg


### 2024-01-03

**0x_qz** 02:22
Hi, it appears that blobscan was down 13 hours ago. Does anyone know what happened?

**gibson.ether** 07:54
Working fine here

**0x_qz** 10:04
it shows the latest block was 21 hours ago on my side
[attachment: image.png]

**parithosh** 10:48
probably a space thing, we'll look into it - cc <@412614104222531604>

**barnabasbusa** 10:50
this is hosted by us: https://blobscan.dencun-devnet-12.ethpandaops.io/ (working)
blobscan.com is not hosted by us, that’s the one that hasn’t been updated in over a day.

**barnabasbusa** 10:50
cc: <@675104584481374226>

**mariusvanderwijden** 14:15
This is the list of all prs needed for 4844: https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+4844+is%3Aclosed

**mariusvanderwijden** 14:15
We decided to break up the change into multiple PRs to make the review easier


### 2024-01-04

**__kasey__** 15:25
Have we considered running an additional goerli shadow fork once we have all the goerli release binaries (before 1/17)? This would allow us to get early data on potential issues, which seems warranted given last-minute changes in prysm. cc <@199561711278227457> <@412614104222531604>

**parithosh** 15:27
Yeah we can plan for it, small scale though - but should knock out trivial bugs. Takes ~2 days for sync + fork on our side.

**__kasey__** 15:27
That would be awesome!


### 2024-01-08

**catwith1hat** 20:28
Are there estimates for the bandwidth increase of Deneb/Cancun from EIP-4844 for Mainnet? RX is +500kbit/s to receive maximum 0.75mb every 12 seconds, but what could I estimate for TX? +1.5mbit/s assuming a fanout of 3?


### 2024-01-09

**untouchable2k** 02:25
Will EIP4844 lower maxFeePerGas and not the gas Limit of a transaction on Layer 2??


### 2024-01-10

**0x_qz** 01:53
Hi, is there any timeline for shutting down devnet-12? Will it happen immediately after the Goerli upgrade?


### 2024-01-14

**0xevan** 23:27
does the base fee get burned in the blob market as well?


### 2024-01-15

**kanagwa** 16:59
Apologies for the delay, the site is back in sync. We detect the issue was cause by a re-org

**0xevan** 23:10
in the blob market, is nonzero byte data priced the same as zero byte data?


### 2024-01-16

**__flcl** 08:34
Yes


### 2024-01-20

**mikirov** 12:22
Has anybody tried sending an EIP4844 transaction using `cast` ?

**mikirov** 20:01
Has somebody managed to test the blob transactions on goerli? I am using the following script and tried using the Alchemy Goerli RPC as a Node Provider: https://github.com/mikirov/ethers-blobs/blob/main/src/index.ts

**__flcl** 23:15
Seems broken at least on line 60

**__flcl** 23:15
blobVersionedHashes is an array and the very first byte should be 0x01

**__flcl** 23:17
And tx is sent without actual blobs looks like


### 2024-01-27

**rjected** 17:35
cast doesn't support sending blobs _yet_


### 2024-02-11

**somnergy** 13:21
Hey all,
Can anyone comment if the mempool/Txpool's RPC for filters has any use for blobs themselves to be returned/processed?
For instance, `eth_newPendingTransactionFilter` `eth_getFilterChanges` or similar. Otherwise, it should be dropped, and only the contents of tx_payload_Body should be returned (with non-blob tx parameters json)

**.fjl** 17:33
It's an interesting question

**.fjl** 17:33
I also think they should be dropped probably


### 2024-02-18

**rjected** 22:29
does anyone here have a spare `aarch64-unknown-linux-gnu` target we can use to benchmark c-kzg-4844?
ref https://github.com/ethereum/c-kzg-4844/pull/390, the benchmarks on the runners are extremely slow and I'd like to confirm that this is just a problem with the github runners and not a more universal problem

**rjected** 22:29
cc <@592004585506340885>

**emhane** 23:27
<@412614104222531604> ?


### 2024-02-19

**jtraglia** 01:57
Yeah this is interesting problem. I'm pretty sure it's the runners. I just re-tested this using vmcli on my M1 macbook. It's just a little slower on Linux but that's somewhat expected. The benchmarks:

**jtraglia** 01:57
https://gist.github.com/jtraglia/b04d734a35ad1e062fbcec7d7a361ae2

**jtraglia** 01:57
https://github.com/gyf304/vmcli

**rjected** 01:58
still important to do a real test imo. vm might be good at translation to something we know is already good at kzg (m1)

**jtraglia** 02:03
Yeah that's fair. I've also tested on a Rock5 model B. I'm not at home right now and can't re-run benchmarks, but here's some benchmarks for the new DAS functions. Should give an idea of how much slower it is. It's ~6x slower than my macbook. But this is also expected as it's a pretty weak CPU.

**jtraglia** 02:03
https://notes.ethereum.org/@dankrad/SyvaiqUC2

**jtraglia** 02:06
It's about 3x less powerful on geekbench & it doesn't support ARM64_CRYPTO instructions.

**jtraglia** 02:06
https://browser.geekbench.com/v6/cpu/compare/4973629?baseline=2818821

**jtraglia** 02:07
Err I mean `__ARM_FEATURE_CRYPTO`

**jtraglia** 02:08
Do we know which CPU the github runners use?

**rjected** 02:13
hmmm, not sure, possible the runners are both weak and don't support the right instructions, trying to find more info online

**rjected** 02:20
https://browser.geekbench.com/v5/cpu/compare/22236423?baseline=21070727
github mentions they use some ampere altra family chip
https://github.blog/changelog/2023-10-30-accelerate-your-ci-cd-with-arm-based-hosted-runners-in-github-actions/

**rjected** 02:20
so the M1 is probably just way better

**jtraglia** 02:32
So I hadn't actually looked at the benchmarks in that PR (https://github.com/ethereum/c-kzg-4844/actions/runs/7769552403/job/21191010428 then click benchmark) until just now. Wow it's extremely slow. It takes 76ms to verify a kzg proof. This takes about 1ms on other arm64/x86 CPUs. It's hard to believe the Altra core is that slow here. The geekbench link you shared claims that single core performance is 2x worse than the M1, which doesn't really track what we see.

**parithosh** 07:44
We have a rocks5b that we could use for testing and otherwise I think the hetzner cloud arm machines are not a bad benchmark target.

**0xevan** 16:16
do any propsers store blobs on goerli or holesky yet on the beacon chain?


### 2024-02-23

**mratsim** 07:14
When looking into ARM, on most ARM multiplication cost 3x addition, except on Apple see https://github.com/mratsim/constantine/issues/200#issuecomment-1937901275

So you need Karatsuba multiplication for field as large as BLS12-381.

**jtraglia** 14:06
That's quite interesting. The image with the big url doesn't exist btw. But this isn't the issue we're having exactly. I think the ampere altra's single core performance is just really bad for some reason. Or maybe related to the cpu having so many cores, up to 80. I can look more into this today.

**mratsim** 14:12
the image is the one that appears below

**mratsim** 14:13
[attachment: 303952381-dc89a94e-5f9d-4a93-9fd6-8773a79857c6.png]

**mratsim** 14:13
Yeah when I removed the URL the image disappeared ^

**barnabasbusa** 15:51
Some results from benchmarks on rock5b:

```
running 7 tests
test bindings::tests::test_verify_kzg_proof ... ok
test bindings::tests::test_verify_blob_kzg_proof ... ok
test bindings::tests::test_compute_blob_kzg_proof ... ok
test bindings::tests::test_blob_to_kzg_commitment ... ok
test bindings::tests::test_verify_blob_kzg_proof_batch ... ok
test bindings::tests::test_end_to_end ... ok
test bindings::tests::test_compute_kzg_proof ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 10.37s

   Doc-tests c-kzg

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

**barnabasbusa** 15:52
```
Running benches/kzg_benches.rs (target/aarch64-unknown-linux-gnu/release/deps/kzg_benches-655ecbc1f3b93a56)
Gnuplot not found, using plotters backend
Benchmarking blob_to_kzg_commitment: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 28.7s, or reduce sample count to 10.
blob_to_kzg_commitment  time:   [287.44 ms 287.45 ms 287.46 ms]
Found 1 outliers among 100 measurements (1.00%)
  1 (1.00%) high mild

Benchmarking compute_kzg_proof: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 30.4s, or reduce sample count to 10.
compute_kzg_proof       time:   [301.91 ms 301.93 ms 301.95 ms]
Found 1 outliers among 100 measurements (1.00%)
  1 (1.00%) high mild

Benchmarking compute_blob_kzg_proof: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 30.5s, or reduce sample count to 10.
compute_blob_kzg_proof  time:   [302.66 ms 302.67 ms 302.69 ms]

verify_kzg_proof        time:   [6.1956 ms 6.1957 ms 6.1957 ms]
Found 4 outliers among 100 measurements (4.00%)
  3 (3.00%) low mild
  1 (1.00%) high mild

verify_blob_kzg_proof   time:   [9.6999 ms 9.7007 ms 9.7016 ms]
Found 2 outliers among 100 measurements (2.00%)
  1 (1.00%) high mild
  1 (1.00%) high severe

verify_blob_kzg_proof_batch/1
                        time:   [9.6826 ms 9.6833 ms 9.6840 ms]
                        thrpt:  [103.26  elem/s 103.27  elem/s 103.28  elem/s]
Found 10 outliers among 100 measurements (10.00%)
  6 (6.00%) high mild
  4 (4.00%) high severe
```

**barnabasbusa** 15:52
```verify_blob_kzg_proof_batch/2
                        time:   [15.929 ms 15.930 ms 15.932 ms]
                        thrpt:  [125.54  elem/s 125.55  elem/s 125.55  elem/s]
Found 6 outliers among 100 measurements (6.00%)
  4 (4.00%) high mild
  2 (2.00%) high severe
verify_blob_kzg_proof_batch/4
                        time:   [27.629 ms 27.632 ms 27.635 ms]
                        thrpt:  [144.74  elem/s 144.76  elem/s 144.77  elem/s]
Found 9 outliers among 100 measurements (9.00%)
  3 (3.00%) high mild
  6 (6.00%) high severe
Benchmarking verify_blob_kzg_proof_batch/8: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 5.2s, or reduce sample count to 90.
verify_blob_kzg_proof_batch/8
                        time:   [51.116 ms 51.126 ms 51.137 ms]
                        thrpt:  [156.44  elem/s 156.48  elem/s 156.51  elem/s]
Found 11 outliers among 100 measurements (11.00%)
  3 (3.00%) high mild
  8 (8.00%) high severe
Benchmarking verify_blob_kzg_proof_batch/16: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 10.0s, or reduce sample count to 50.
verify_blob_kzg_proof_batch/16
                        time:   [98.078 ms 98.102 ms 98.128 ms]
                        thrpt:  [163.05  elem/s 163.10  elem/s 163.14  elem/s]
```

**barnabasbusa** 15:52
```
Found 9 outliers among 100 measurements (9.00%)
  9 (9.00%) high mild
Benchmarking verify_blob_kzg_proof_batch/32: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 19.5s, or reduce sample count to 20.
verify_blob_kzg_proof_batch/32
                        time:   [192.60 ms 192.62 ms 192.64 ms]
                        thrpt:  [166.11  elem/s 166.13  elem/s 166.15  elem/s]
Found 1 outliers among 100 measurements (1.00%)
  1 (1.00%) high mild
Benchmarking verify_blob_kzg_proof_batch/64: Warming up for 3.0000 s
Warning: Unable to complete 100 samples in 5.0s. You may wish to increase target time to 38.7s, or reduce sample count to 10.
verify_blob_kzg_proof_batch/64
                        time:   [381.22 ms 381.27 ms 381.34 ms]
                        thrpt:  [167.83  elem/s 167.86  elem/s 167.88  elem/s]
Found 3 outliers among 100 measurements (3.00%)
  3 (3.00%) high severe
```

**kedieo** 16:21
Hey there! Is there any difference querying blob transactions to normal transactions (like transfer and contract txs)? And is there a way of querying all blob transactions related to a rollup? Like namespaces on Celestia.

**tristan_wilson** 18:18
not sure how other rollups are doing it, but for Arbitrum you would need to look for txs to the sequencer inbox contract

**rjected** 18:28
ARM benchmarks :thread:


### 2024-03-01

**christopherbrumm** 11:12
Are there docs or articles explaining that in more detail?

**tristan_wilson** 22:57
You can take a look at the txs to our sequencer inbox contract on our sepolia testnet: https://sepolia.etherscan.io/address/0x6c97864ce4bef387de0b3310a44230f7e3f1be0d


### 2024-03-03

**christopherbrumm** 08:37
Thanks for sharing!


### 2024-03-04

**rackhael** 21:18
Thank you


### 2024-03-08

**lvxing** 07:43
Hello, how do I bring blobs with me when estimating Gas?

**lvxing** 07:45
bytes32 dataHash = blobhash(blobIdx);
require(dataHash != 0, "failed to get blob hash");

**lvxing** 07:45
I need to determine whether the transaction has a blob, but this determination will cause an error in estimatingGas.

**0x_qz** 19:26
Same issue from my side, we are calling a smart contract function which use the blobhash function to get the blob hash, but the estimatedGas function failed because we require the blob hash must be not equal to zero. The tx can be submitted successfully, but estimateGas failed, do we have another estimatedGas for blob tx?

**ryanleeschneider** 21:15
Which client and version are you testing against?

**ryanleeschneider** 21:48
I just tried adding a test case to geth 1.13.14 and it seems to work, using this code on a stateoverride: `5f495f5260205ff3` 

```
00000000: PUSH0
00000001: BLOBHASH
00000002: PUSH0
00000003: MSTORE
00000004: PUSH1 0x20
00000006: PUSH0
00000007: RETURN
```

Stepping through I saw it return the blobhash w/o failing.  I've gotta run so cant test it further atm but should be doable to craft that into a `eth_estimateGas` RPC payload as well.

**shrimp0** 22:09
Anyone know of a 1.13.14 deployed testnet node?

**ryanleeschneider** 22:09
Ya this payload works for me: `{"id": 1, "jsonrpc": "2.0", "method": "eth_estimateGas", "params": [{"from": "0x1111111111111111111111111111111111111111", "to": "0x2222222222222222222222222222222222222222", "blobVersionedHashes": ["0x01f24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"] }, "latest", {"0x2222222222222222222222222222222222222222": { "code": "0x5f495f5260205ff3"}}] }`

**ryanleeschneider** 22:10
sepolia.infura.io

**ryanleeschneider** 22:11
Changing the `eth_estimateGas` to an `eth_call` call correctly returns `0x01f24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824` for me as well.

**0x_qz** 22:55
oh, cool, we may not use the blobVersionedHashes params before


### 2024-03-09

**controlcthenv** 02:22
Does anyone have a tool for making EIP-4844 type transactions?

**controlcthenv** 02:22
and uploading like arbitrary data


### 2024-03-10

**rjected** 00:16
blob-utils in go for now, will let u know when the rust version out


### 2024-03-11

**merklefruit** 18:05
Hi all, I have a dumb question on blobs: is it safe (if so, how safe?) to assume that two blobs with the same `commitment` will have the same blob data?

**bridge-bot** 22:14
<dankrad> yes, it is cryptographically secure. Finding two blobs with the same commitment data would require 2^128 operations and is practically impossible (collision attack). Finding a second set of data matching an already existing commitment is even more difficult (2^256/ second preimage attack)


### 2024-03-12

**shrimp0** 00:38
Hi. Dumb question here too: kzg-wasm is intended for browser execution, correct? Just discovered it but getting import errors

**acolytec3** 08:53
Yes, I rolled it as a stop-gap for usage in the ethereumjs libraries since we intend for our libraries to be browser compatible.  Unfortunately, it's not perfect and the `emscripten` toolchain I used has a lot of very unclear documentation

**acolytec3** 08:54
It work under the `vite` framework though I'm aware of nextjs complaining when you try to import it.  Will be looking more at that incompatibility in coming days/weeks

**shrimp0** 13:06
[attachment: image0.gif]

**0xevan** 16:28
I understand that beacon blocks are propagated with compression - are blob sidecars propagated with compression as well?


### 2024-03-13

**ethan000** 18:13
the blobs are in a a different and independent market from general transactions right?


### 2024-03-14

**abcoathup** 00:05
Yes: https://domothy.com/blobspace/#the-blob-market


### 2024-03-20

**ryanleeschneider** 16:22
I vaguely remember there being some writeups around why the blob replacement fee was raised to 100%, am I thinking of Peter's PR to geth (https://github.com/ethereum/go-ethereum/pull/26940) or is there something more "article-y" I can point people to that have questions around this?  Also I assume it'd be a generally bad idea for someone to change the price bump value on their local node, in that since all the ELs I checked at least default to a 100% price bump lowering the value in my local node would just result in my replacement tx never getting propagated to blobk builders, right?


### 2024-03-21

**ray_coconuttree** 09:00
Hi! is this the right channel to talk abt the 4844 data challenge? https://esp.ethereum.foundation/data-challenge-4844

**ray_coconuttree** 09:00
looking for other participants, to share ideas and exchange feedback!

**matt.nelson** 14:08
Curious about this - if you find the answer, let me know. we are evaluating this value again in Besu


### 2024-03-22

**0xevan** 00:20
there probably needs to be a new channel for 4844 data challenge specifically...since there isn't, I don't see why this wouldn't be a good channel to talk about it

**0xevan** 00:23
```Also I assume it'd be a generally bad idea for someone to change the price bump value on their local node, in that since all the ELs I checked at least default to a 100% price bump lowering the value in my local node would just result in my replacement tx never getting propagated to blobk builders, right?
```

I don't think it would never get propagated to the block builders. It's more that you risk having the tx sitting there with an ineffective new price that you have to update yet again.

It's better to update a single time with a 100% price bump than to update twice with two 50% price bumps


### 2024-03-25

**m0_ox** 03:15
Are there any official or unofficial 4844 / blob transaction tests? I saw some general state tests but are there tests with known private key transaction signing, serializing, deserializing... with known hashes etc?


### 2024-04-07

**0xevan** 16:23
where are the right places to talk about peerdas in this discord?


### 2024-04-08

**terencechain** 03:28
probably <#988798065894907934>

**hduoc2003** 12:32
Can I ask a technical question here? It's about ZK rollups after 4844 😄

**0xevan** 20:13
how is it possible to have a single reference hash over many txs/slots?

0x01d6ec33ab0e33abdde980fca2e8752266f73a51317292b0915e80708cd8cc40

**0xevan** 20:13
https://blobscan.com/blob/0x01d6ec33ab0e33abdde980fca2e8752266f73a51317292b0915e80708cd8cc40


### 2024-04-09

**ryanleeschneider** 14:52
That would imply to me that all those multiple txs included the same blob, which is kind of odd tbh but as far as I know nothing prevents it.  Converting the blob to binary you can see that there's a content type header of PNG, so guessing this is NFT related:

```
00000000: 00b9 0002 6b63 6f6e 7465 6e74 5479 7065  ....kcontentType
00000010: 6969 6d61 6765 2f70 6e67 6763 6f6e 7465  iimage/pnggconte
00000020: 006e 745a 0001 c8aa 1f8b 0800 0000 0000  .ntZ............
```


### 2024-04-10

**0xevan** 14:54
Right. It's a blobscription specific problem.

It appears that if you have the same PNG file in the blob and make multiple copies, then they will all have the same reference hash.

**0xevan** 14:55
Seems bizarre but I agree nothing seems to prevent this

**__flcl** 15:35
Blobs actually might be useful for something opposite to nfts, for some collectible content that has more value because it expires. Like newspaper that everyone reads, but few collect as an evidence of epoch.

**mariusvanderwijden** 15:36
I think there was some website that did podcasts in blobs


### 2024-04-11

**skponchain** 09:15
4844 Data Challenge | Ethereum Foundatio...


### 2024-06-17

**timbeiko** 16:49
Going to move this channel to the graveyard now that we have a whole Testing category 🪦


### 2024-07-08

**tushar3694** 13:40
Hi Everyone,

Could someone please help with one query regarding EIP-4844? Is it possible to invoke a function and pass its parameter as blob? 

Via passing those parameter as blob , I am aiming to reduce the gas consumed in a transaction.

**ryanleeschneider** 22:19
This channel is archived (in the "graveyard") but I'll answer: no you can't do that.  The EVM doesn't have access to any of the blob data.  The blob data is designed for "L2s" and other systems built on top of Ethereum that need some data availability.


### 2024-07-09

**tushar3694** 13:43
Thank you for your answer <@388751025789468672>


### 2024-10-10

**saurabhb** 18:50
Hi all, 
Inviting all EIP 4844 researchers to review and analyze Blobs data.
Get insights on blob data sizes from L2s and more info.

It is built on top of Substreams & Subgraphs.

https://blobs.guru

**saurabhb** 18:52
Syncing all  blob submitters, top of them
[attachment: Screenshot_2024-10-11_at_12.21.45_AM.png]

**saurabhb** 21:51
Please give me suggestions on data points that can be introduced for a more detailed overview of blobs


### 2024-10-25

**saurabhb** 17:17
[attachment: Screenshot_2024-10-25_at_10.44.56_PM.png]


### 2025-12-01

**nomypython** 15:58
guys i need some sepolia test token please

**nomypython** 15:58
i even have eth in my account but because of no activity i cant claim faucet


### 2026-01-21

**abcoathup** 01:36
This Discord isn't the place to ask for testnet ETH.  Suggest trying somewhere like r/ethdev

