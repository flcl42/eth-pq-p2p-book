# #8198-quick-slots

Eth R&D Discord, category: EIP-development. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-01

**jtraglia** 16:36
Hey <@486501030046203915> here's a channel for devs to discuss this EIP 🙂


### 2026-10-08

**jtraglia** 19:43
Hey <@486501030046203915> <@412614104222531604> <@363800010518822915> <@755590043632140352> I had created an `8198-quick-slots` channel last week, but I just realized a channel in the cross-layer category already existed for this 🤦‍♂️ So I deleted the new channel & renamed/moved the old one to here. Wanted to send a message just in case you looked for it & couldn't find it. I would like for this to be the standard for EIPs going forward.

**barnabasbusa** 19:48
Wen 8198 in beta release ?

**jtraglia** 19:49
If/when we decide to include it in a devnet 😄  so as soon as next week.

**.paulharris** 23:15
i wasn't sure if we wanted a branch for 8198 without the other 2 cfi... kinda sounded like we're yolo'ing all 3 in devnet-0 branch and just toggling this off if theres not enough that support quick slots?

**jtraglia** 23:35
Pretty much lol. At least that's my proposal. Toggle 8198 off (by keeping 12s slots) if fewer than 3 clients support quick slots by October 28th.


### 2026-10-09

**barnabasbusa** 07:47
So basically make it optional?

**barnabasbusa** 07:47
if we make it optional than we could still merge the spec in <@592004585506340885>

**barnabasbusa** 07:47
and we could still try to test the tooling

**barnabasbusa** 07:47
but obviously its not gonna be so easy to see if its working or not lol

**barnabasbusa** 07:53
could we cut a new release once we merge in [5718](https://github.com/ethereum/consensus-specs/pull/5718/changes) please, and then we can still discuss on monday if we wanna target beta 4 or beta 5 release for the next devnet.

**barnabemonnot** 07:59
I'd love to make progress on 8198 implementation to surface any future blockers quicker, but ofc understand the priority for the headliners to have stable implementations. At the moment I'm aware of four ongoing implementations,
- Prysm by <@363800010518822915> here: https://github.com/OffchainLabs/prysm/pull/17260
- Teku by <@680234424037670912>. an earlier PR with some work is now closed tho
- Lighthouse, reported by <@358120958726373381> (found a few branches including https://github.com/eserilev/lighthouse/tree/eip8198-slot-duration-schedule)
- Lodestar by <@586161934425128960> here: https://github.com/ChainSafe/lodestar/pull/9933 ("no stf changes yet, it's not on par with the spec pr that merged")

I understand that early iterations particularly might surface necessary spec changes, so I thought I should at least ask if there is appetite for something like a breakout to have sync time on this. I'm happy to keep it async as well, but would be remiss if I didn't ask as champion 🙂

**.paulharris** 11:18
its going to be a matter of whether ppl have capacity

**barnabemonnot** 14:53
totally, and if there isn't it's understandable, just seeing some initial efforts and some suggestions to push for certain deadlines, so if there is capacity, just want to make the best use of it

**jtraglia** 15:11
Hey <@486501030046203915> next week, after ACDT, we should start working on tests for eip8198. I would suggest waiting until a decision on whether or not to merge into Heze is made.

