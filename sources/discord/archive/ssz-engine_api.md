# #ssz-engine_api

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**nflaig** 19:44
<@&1460290804898861117> what the state of ssz engine api on el side, I know nethermind has a implementation but it's buggy (issue is open), what about others, we wanna ship this before glamsterdam ideally

**nflaig** 19:44
cc <@534934855113506836>

**mariusvanderwijden** 19:46
No way we can make pre-glamsterdam

**__flcl** 19:46
Wondering if it can be added to the benchmarks. It could motivate a bit

**nflaig** 19:56
not a fan of isolated benchmarks, I would like to see this on a running mainnet/devnet node, but need 1 EL that works

**nflaig** 19:56
nethermind is closest from what I can see

**ivanlitteri** 19:57
Ours is in a PR, should be ready but I’ll resume the review later this week

**nflaig** 19:58
same for us, planning to merge this week, but would be good to have a working interop with 2-3 els, can even just be the devnet


### 2026-10-06

**__flcl** 10:40
<@586161934425128960>  how can we test it with lodestar? [(fix)](https://github.com/NethermindEth/nethermind/pull/14302)

**nflaig** 10:50
nice, we can also retest your branch, I have a image `nflaig/lodestar:ssz-engine-api` you can use

**barnabasbusa** 12:17
maybe bundle it with focil?

**barnabasbusa** 12:18
lol

**barnabasbusa** 12:18
then we have a devnet to test it on

**sameerag19** 12:19
Reth has a working implementation of the REST-SSZ engine

I have been working on REST-SSZ engine implementation for Lighthouse and for local devnet gloas runs, I have been using Reth's 2.6.0 release image for testing on the local devnet. Captured certain metrics with Reth with a Lighthouse REST-SSZ CL mentioned in [REST-SSZ impl PR comment](https://github.com/sigp/lighthouse/pull/9652#issuecomment-5992794940)

**sameerag19** 12:21
Based on the REST-SSZ refactor spec, REST-SSZ engine support is till Gloas. The spec will need to be updated for Heze

**__flcl** 12:25
Thanks! Tested a bit and it seems working, VALID payloads

**barnabasbusa** 12:25
Now that we have Marius' pr merged, I think whoever is going to update to heze spec should just do json/ssz both

**barnabasbusa** 12:28
I guess the json spec was already merged in

**barnabasbusa** 12:28
https://github.com/ethereum/execution-apis/pull/920 ssz should be here

**barnabasbusa** 12:29
<@845691100072509460> would you please check this? And also going forward if you update the spec for focil please do so for ssz too

**barnabasbusa** 12:29
so we won't have a config drift in there

**nflaig** 12:36
ah yes reth is working, I don't run reth on my mainnet nodes which is why I focused on nethermind for now, but we can deploy this on the devnet to get some data, it matters much more with gas limit increase and bals anyways

**nflaig** 12:37
<@412614104222531604> are we still refusing to deploy new code to devnet-8? maybe we can get the reth<>lodestar testing going there until end of the week to capture real data

**barnabasbusa** 12:39
yeah just for another couple hours tho 😄

**barnabasbusa** 12:39
can roll latest trunks again post fork

**__flcl** 14:19
Nethermind's master should work now


### 2026-10-07

**nflaig** 09:58
cc <@604453604769923092>

**nflaig** 09:59
<@277500722655002624> Nazar did some testing and it works now, but we wanna enable "auto mode" in lodestar in our next release, meaning if you say you support ssz we will use it, but nethermin 2.1.0 is broken, when do you plan to have a release with a fix?

**nazarhussain** 09:59
Yes it worked and I posted my analysis on https://github.com/ChainSafe/lodestar/pull/10204#issuecomment-6035378195

**__flcl** 10:08
That is really cool! Asked to include it in the next release(2.1.1), needs like a week at least to release. Let me ping you guys here when it's published, adoption is usually slow though, new version becomes standard in a month or more

**nflaig** 10:09
I think it's fine as long as there is a release, I mean this is only a problem if a user is running 2.1.0 already


### 2026-10-09

**nflaig** 09:52
do you think you have a release candidate soon, kinda wanna run that on my mainnet node to get good data, but I am still pre 2.0 nethermind, I hope you guys didn't break too much stuff 😁

**__flcl** 11:31
All I can say, it's very probably next week as we are only starting testing new release rn

**nflaig** 11:31
is your master good for mainnet?

**nflaig** 11:32
but anyways, would be more interested to test on devnet-8 with bals

**__flcl** 11:39
Let me share a tag that we count as stable enough for such asap (on Monday most likely)

