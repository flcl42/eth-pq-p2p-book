# #We_should_take_a_look_at_scoping_out

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**barnabasbusa** 15:18
<@486501030046203915> do we want shorter slots to be triggered by heze fork epoch instead of the eip number, now that it has been cfi-ed?

**barnabasbusa** 15:18
<@592004585506340885> <@845691100072509460> cc

**jtraglia** 15:20
It's not entirely clear to me what the question is lol. We intend to move eip8198 specs into heze soon.

**barnabasbusa** 15:20
yeah thats what I mean

**barnabasbusa** 15:20
Discussion is about do we want this for focil-devnet-2 or wait for hegota-devnet-0

**barnabemonnot** 15:23
what needs to be done if we want to have it in focil-devnet-2?

**barnabasbusa** 15:25
we need to have clients implement it in the next couple of weeks 😄

**barnabasbusa** 15:43
my main concern is having lodestar/lighthouse/teku ready with shorter slots by next week 😄

**barnabasbusa** 15:43
<@1035747431461167125> <@504202741933932544> <@358120958726373381> doable right?

**jtraglia** 15:44
I think that eip8198 support should be optional in focil-devnet-2. It would be if we set `SLOT_DURATION_HEZE` to 12 seconds.

**jih2nn** 15:45
FYI, EIP-8015 and EIP-8365 are added to Heze. Justin and I are working on EIP-8198 at the moment, and I expect it will be included in Heze in a couple of days.

**tbenr** 15:45
Sure ! <:crazycry:932693133546889216>  btw i believe <@680234424037670912> has something

**jtraglia** 15:45
But if all clients are ready before then, _maybe_ use 10 seconds.

**barnabasbusa** 15:45
it would be great if we could have a scope set by ACD this week

**jih2nn** 15:45
<@586161934425128960> told me Lodestar already has 8198 PR.

**barnabasbusa** 15:46
I honestly don't care if we use 10 sec or 11.9s, I just want the change in 😂

**barnabasbusa** 15:46
Sounds like its in then 😂

**jtraglia** 15:46
Well that would make it not optional then lol.

**barnabasbusa** 15:46
alpha 0 wen?

**jtraglia** 15:47
The v1.8.0-alpha.0 version will be used for the first release after glamsterdam goes live on mainnet.

**jtraglia** 15:47
We can include heze changes in v1.7.0 releases.

**barnabasbusa** 15:47
oh neat

**barnabasbusa** 15:47
but then we doing beta updates?

**barnabasbusa** 15:47
or a v1.7.0-beta-0-alpha1 ?

**barnabasbusa** 15:47
😂

**jtraglia** 15:48
We're going to make the first stable v1.7.0 release after Hoodi is updated. Then probably v1.7.1 and v1.7.2 before mainnet is upgraded.

**barnabasbusa** 15:48
damn ok

**barnabasbusa** 15:49
you do you, let me know which version we should be all aiming at then for next week, once 8198 is included

**jtraglia** 15:49
It's up to Jihoon (he's running the show for Heze 😄) but I would expect the beta.4 soonish. Maybe end of this week, early next week.

**barnabasbusa** 15:50
Lets aim to have end of this week, and we can have client imgs out by early next week and launch devnet 2 by mid next week

**jtraglia** 15:51
It's up to Jihoon lol.

**jih2nn** 15:53
We can aim to end of this week, with 8198 and other a few PRs that Justin and I have in mind. But clients can always frontrun us for their implementation.

**spencer_tb** 15:53
EL clients will need spec changes for 8198 following this right?
https://github.com/ethereum/execution-specs/pull/3703

So a `focil-devnet-2` release from EELS wen?

**spencer_tb** 15:54
>  But clients can always frontrun us for their implementation.
i love it when this happens

**nflaig** 15:56
> But clients can always frontrun us for their implementation.
that's becasue spec is copying what lodestar does

**jih2nn** 15:57
CL would like to have 8198 in their devnets. Can we have some EL implemented 8198 to support this? We're aiming to launch a devnet with 8198 some time next week. The change can be found here (mostly base fee stuff): https://discord.com/channels/595666850260713488/1557047083939143701/1557058197070815263 cc <@741651225576996935> <@348512261955911691> <@281967554572976128> <@1122553751983628349>

**jih2nn** 15:58
If spec is wrong, it's on Lodestar 🤷‍♂️

**nc1234** 16:00
shouldn't you call this something else? focil-devnet-x should be focil and/or frame transaction only. Quick slot should have its own devnet name

**jih2nn** 16:00
Didn't we have EIPs other than 7732 in ePBS devnets?

**nflaig** 16:00
not even close

**nflaig** 16:01
we merged some CFI'd eips for glamsterdam starting in svalbard

**barnabasbusa** 16:02
Headliners get their named devnets only

**nc1234** 16:03
feels like the main point of 8015 + 8365 + 8198 is to test 8198 and not focil

**nc1234** 16:05
should I write a spec for 8365 <@592004585506340885> ? Looks like the change is <10 lines and I dont think it warrants its own feature folder in the spec

**jih2nn** 16:06
https://github.com/ethereum/consensus-specs/pull/5713

**jih2nn** 16:07
Not sure about the optics, but the main reason is to test all CFI'd EIPs earlier in the process.

**0xunclebill** 16:11
we have a branch

**jtraglia** 16:16
As shared above, this is already in Heze 😁

**0xunclebill** 16:30
anyone have a kurtosis config to test quick slots + focil against?

**barnabasbusa** 17:09
yes

**barnabasbusa** 17:10
https://discord.com/channels/595666850260713488/1388254528457015317/1554508778949312666

**barnabasbusa** 17:10
try this pls

**barnabasbusa** 17:10
consensoor isn’t the most stable lol so pls let me know if you find something

**0xunclebill** 17:16
we’re still keeping quick slots on its own feature fork? is that the plan for devnet-2?

**barnabasbusa** 17:34
it’s not, but if you want to test today that’s what the spec says

**barnabasbusa** 17:34
how do you want to test it?

**barnabasbusa** 17:35
We can have the modified spec by eow and i can do the tooling change by eotomorrow

**0xunclebill** 17:38
all good no rush. i can do the feature fork for now, was just wondering what the plan was for next week

**barnabasbusa** 17:38
next week was with heze

**barnabasbusa** 17:38
that’s what we are discussing in this thread

**0xunclebill** 17:38
uhh tldr 😅

**barnabasbusa** 17:39
trying to see what client teams want

**0xunclebill** 17:39
sounds good, i would rather just send it on heze but we can do either or

**barnabasbusa** 17:39
we also want the other 2 small eips in next devnet

**barnabasbusa** 17:40
I can fix the tooling for heze by tomorrow

**barnabasbusa** 17:40
and spec will be out for it by eow

**0xunclebill** 17:40
awesome, ty

**barnabasbusa** 17:48
<@1035747431461167125> <@680234424037670912> <@586161934425128960> you also ok if i change all the tooling accordingly?

**barnabemonnot** 18:07
I don't think I've seen either Lighthouse or Lodestar, would you guys share if they are already public?

**barnabasbusa** 18:16
so do we do different fork digest for each slot time change ?

**barnabasbusa** 18:18
or we agree to do slot time change at a named fork only and no Slot time change only forks lol

**barnabasbusa** 19:22
<@281967554572976128>

**ivanlitteri** 19:41
I think the decision should take into account how likely it is that we would want to change the slot time between hard forks

**ivanlitteri** 19:41
Whether waiting until the next hard fork is enough or not

**barnabasbusa** 19:41
Yeah i mean this is pretty unlikely to happen imo

**barnabasbusa** 19:42
Probably not worth the extra boilerplate for cls

**ivanlitteri** 19:42
Exactly, I see it like once in a while, which tends to go more to the "change at a named fork only"

**barnabemonnot** 19:43
yeah we had discussed it in the specs too https://github.com/ethereum/consensus-specs/pull/5592#discussion_r3917062198

It feels like too much ecosystem coordination for an out-of-fork upgrade honestly. I don't mind keeping it minimal

**nflaig** 19:44
what changes?

**nflaig** 19:45
https://github.com/ChainSafe/lodestar/pull/9933 has no stf changes yet, it's not on par with the spec pr that merged

**nflaig** 19:45
please no 😄

**barnabasbusa** 19:46
tomorrow i wanna be able to trigger shorter slots code with heze fork epoch

**barnabasbusa** 19:46
not eip8198_fork_epoch

**nflaig** 19:47
like now? or what's the timeline we are talking about, I kinda wanna merge our focil to trunk first, we can hack a branch but not sure how useful that is

**nflaig** 19:47
and do you wanna test the slot duration change, or also other stf changes that come with 8198?

**barnabasbusa** 19:47
like we will have the spec merged by eow

**barnabasbusa** 19:49
That’s a question to the other cls not me

**barnabasbusa** 19:49
I’m just looking at the tooling side for which we just need the variable slot time itself


### 2026-10-07

**jih2nn** 09:53
A concern has raised that clients should've had a chance to look and weigh what goes into the devnet. This is a valid concern so I'd hold off merging CFI'd EIPs into Heze for now, which will leave the PR that includes 8198 to Heze opened but not merged. (I can pull off 8365 and 8015, if people want to.)

As we don't have a breakout or ACDC this week, we can socialize this at the next ACDT or FOCIL breakout to invite more people to this decision. In the meantime, we can discuss it async and please feel free to implement those CFI'd EIPs if you have resources to do so.

**barnabasbusa** 09:57
I brought up this thread to discuss it

**barnabasbusa** 09:57
as if we wait till acdt we gonna need to wait like another week before we can have clients branches out

**barnabasbusa** 09:57
and in that pace, we won't be able to do a merged devnet by devcon

**barnabasbusa** 09:57
so ideally we discuss what should go into a devnet in this thread

**nflaig** 10:17
what's the big deal having 8365 and 8015 in a devnet? we haven't even tested focil unhappy/censoring path

**barnabasbusa** 10:23
we don't need them in the next devnet, but it should be fairly straightforward I thought.

**barnabasbusa** 11:58
this can be done parallel also

**nflaig** 11:59
yes but just questioning the urgency of having this before devcon, this has 0 user impact unless you wanna demo that a 0x00 deposit is now burned

**nc1234** 16:12
I also don't understand the devcon reasoning. Is it because we will see each other irl that we can debug stuff easier? Or is it because we think people will start taking vacations after devcon?

**barnabasbusa** 16:39
in person reasons mainly


### 2026-10-08

**m0_ox** 16:11
did we decide 8198 for focil devnet 2?

**m0_ox** 16:11
👀

**m0_ox** 16:12
nit: can we rename this thread to `focil-devnet-2 scope` or something

**jtraglia** 16:25
I moved the CL scoping discussion here (https://discord.com/channels/595666850260713488/1557442447074787438). Nothing has been decided yet.

