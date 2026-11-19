# #devnet_scoping_for_heze

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-07

**jtraglia** 17:20
Hey <@&1557338191604748319> I'm creating a new thread (following up from https://discord.com/channels/595666850260713488/1557047083939143701) to discuss which EIPs should go into devnets for the consensus layer specifically. I would like to discuss this here async and try to make a decision at the upcoming ACDT meeting. To kick things off, I propose the following:

* Aim to launch the next devnet October 28th with at least 3 clients.
* Name it `heze-devnet-0` instead of `focil-devnet-2`.
* Include FOCIL + all currently CFI'd features (8015, 8198, 8365).
* If that's too much, make 8198 optional by keeping 12 second slots.

Yes, this will be difficult but it's possible. 8365 should be very easy. 8015 will be annoying but straightforward. 8198 is a bit contentious, but including it in heze sooner should make prototyping/testing easier in the long run. This devnet does not need to be launched before devcon, but it would be cool to see. These EIPs are fairly independent of each other, so it should be clear where bugs are.

**nc1234** 17:26
>  8015 should be very easy. 8365 will be annoying but straightforward
I think its the other way around 😅

**jtraglia** 17:26
Oops yes. My mistake. It's the other way around. Going to edit my message!

**wemeetagain** 17:27
We're quite busy this week trying to get a lot of PRs merged for a hoodi release. We have next week scheduled to get our focil branch merged to unstable and work on heze more.

**jtraglia** 17:31
I'm proposing we launch the next devnet 3 weeks from today.
[attachment: image.png]

**jtraglia** 17:31
Is that enough time to implement those EIPs?

**barnabasbusa** 17:33
who wants to be a hegota cl dev btw? I just created as a placeholder

**jtraglia** 18:48
To be clear, Barnabas is asking who wants to be added to the `hegota-cl` group 😄

**barnabasbusa** 18:49
oh it wasn’t obvious enough? lol

**jtraglia** 18:49
It took me like 30 seconds to understand, but I was also a bit distracted lol.

**jtraglia** 18:50
I thought you were talking about the `heze-devnet-0` name initially.

**wemeetagain** 19:25
<@1035747431461167125> <@586161934425128960> <@314771702418505728> <@534934855113506836> ? speak now or forever get tagged

**nflaig** 20:55
people are tagging me either way


### 2026-10-08

**jtraglia** 15:35
cc <@&1557338191604748319> now that more people are in the group.

**wemeetagain** 15:41
I think 28th will be fine for Lodestar

**barnabasbusa** 16:03
28th we actually aim to merge with frames already

**barnabasbusa** 16:03
So i’d definitely want to have something sooner

**jtraglia** 16:04
I don't think that's practical / realistic.

**jtraglia** 16:04
Clients will be fairly busy with glamsterdam things the next couple weeks.

**jtraglia** 16:04
They will barely have enough time to get this stuff done by the 28th.

**jameshe5018** 16:29
talked to prysm team, Jun from our team seems interested in taking lead on focil stuff. terence's old pr needs to be rewritten as it was from a year ago and forkchoice has changed since then. Even if we do join it maybe unlikely to include all the cfied eips... perhaps like 8015 can be vibe coded in 😅

**kevaundray** 22:32
Do we know how many clients have a fairly updated FOCIL branch?

**kevaundray** 22:34
Initial plan looks reasonable, at least to me ( modulo this question)

**jtraglia** 22:48
I would say 3, as there are 3 clients in focil-devnet-1. But there is a problem with lighthouse iirc.

**.paulharris** 23:00
i think our focil was mostly fine, but mehdi is away. i can start looking at the CFI's, seems like we're probably ok assuming that our focil was ok on devnet and theres no major changes to that

