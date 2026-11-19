# #encrypted-mempools

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-01-06

**timbeiko** 17:45
<@348512261955911691> here you go 🙂

**marchhill** 17:49
Great, cheers <@552133098075193354>!

**marchhill** 17:52
Opening this channel to have a place for coredevs and researchers to discuss developing encrypted mempools for L1. I think this is a very important part of the roadmap we should be thinking about!


### 2025-02-26

**marchhill** 15:57
Hey I've shared a research post that explores using smart accounts with encrypted mempools to remove trust in the proposer. The nice thing about this approach is it only needs minimal consensus layer changes (EIP-7793 the TXINDEX precompile). You can check it out here: https://ethresear.ch/t/smart-account-encrypted-mempools/21834


### 2025-02-27

**yperbasis** 15:45
There's also a proposer based on Shutter, which is being battle tested on Gnosis Chain: https://ethresear.ch/t/the-road-towards-a-distributed-encrypted-mempool-on-ethereum/21717


### 2025-05-02

**robocopsgonemad** 17:46
https://forum.skale.network/t/bite-solving-blockchain-privacy-in-four-phases/

**robocopsgonemad** 17:47
very interesting stuff here, eager to see the client code


### 2025-05-14

**marchhill** 11:57
Hey I will be discussing EIP-7793 and it's application in building encrypted mempools on the PEEPanEIP podcast tomorrow at 18:30 UTC. If you're interested or have any questions please join! https://us02web.zoom.us/j/83037862732?pwd=53blQJiSabKVXCpHOktYLC3EgIwkaB.1


### 2025-05-15

**robocopsgonemad** 19:13
ASSERTTXINDEX seems really high leverage - what would we need to vet that the imagined use cases are really that powerful?


### 2025-05-16

**marchhill** 09:23
I've thought about it quite a bit, and think it's what we need for encrypted mempools. Generally the more eyes on it the better though!


### 2025-06-04

**robocopsgonemad** 13:49
<@348512261955911691> can you share the materials used for your peep an eip on 7793? would like to share with BEsu team

**marchhill** 14:11
Hey <@827653956955406406>  here is the recording: https://www.youtube.com/watch?v=fUiyE52KluM
And the slides https://docs.google.com/presentation/d/1GdGdXMk8gWiSs_gGbXTAdN9hh-_Fnkluq0CmgXtKKUg/edit?usp=sharing

**marchhill** 14:11
We've made a change to this EIP since this was recorded so can see the latest version here: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7793.md

**marchhill** 14:13
The change introduces a new transaction type for using TXINDEX. It works in basically the same way but this approach is much more flexible and works better with ERC-4337


### 2025-08-25

**greystroke** 16:14
Are the encrypted mempools being researched similar to the shutterized mempool implemented on Gnosis?

**gibson.ether** 16:55
Shutter has been developing and implementing encrypted mempool technology utilizing threshold encryption. This technology has already been tested and is currently live on the Gnosis Chain. Now, we are moving towards integration with Ethereum Layer 1

**greystroke** 17:28
Would be great to see it in after ePBS & FOCiL (ideally both happen in Glamsterdam). They all would seem to complement each other well. Shorter slot times & Encrypted mempools togetherwould both be a huge UX improvement for H- fork to follow.


### 2025-08-26

**caravello878962** 08:04
💯  Lots of research by the Shutter team and others on integrating an encrypted mempool on Ethereum (especially how it complements ePBS and FOCIL). Here are a few links if you want to dive in: 
- https://blog.shutter.network/the-holy-trinity-of-censorship-resistance-in-ethereum/
- https://blog.shutter.network/unveiling-the-road-towards-a-distributed-encrypted-mempool-on-ethereum/
- https://blog.shutter.network/shutters-perspective-on-glamsterdam-and-a-cryptographic-fix-for-epbss-free-option-problem/
- https://blog.shutter.network/breaking-encrypted-mempool-limitations-with-advanced-cryptography/


### 2025-09-27

**greystroke** 15:45
What are the chances that encrypted mempools will be ready for H-Fork? Have their been any learning of possible improvements from its use on. Gnosis?


### 2025-09-30

**robocopsgonemad** 16:34
I think once ePBS is delivered, encrypted mempools are very viable for H

**potuz** 16:54
hold my beer


### 2025-10-19

**greystroke** 19:18
I think we should do FOCiL before encrypted mempools. I really hope we can get FOCiL in Glamsterdam and then encrypted mempools (along with shorter block times) in H-Fork. Lots of censorship resistance threats coming up between the staking ETFs & DATs and the decrease in solo staker local Block building post-fusaka with the markedly increase upload bandwidth requirements.


### 2025-10-20

**robocopsgonemad** 12:53
💯

**robocopsgonemad** 12:54
Focil is basically ready to rock, just needs prioritization. Encrypted mempools still have multiple designs being worked through.


### 2025-10-21

**pepaee** 12:25
btw if anyone is interested in collaborating on an encrypted mempool EIP compatible with ePBS (and also regarding Marc's conditional tx proposal), feel free to join this group, many of you are already in there: https://t.me/+EDeQOK0XdgFhNzgy

**potuz** 12:55
Anyway of moving that discussion here instead of Telegram?

**potuz** 12:56
This server is precisely in place for that kind of discussion, and this channel in particular is low volume so spam/noise is not an issue

**pepaee** 17:26
fair point haha, I'll let the group there know that here's a good place to discuss encrypted mempools


### 2025-10-30

**greystroke** 22:50
Benedikt and Julian Ma published a new encrypted mempool design called Hybrid Encrypted Mempools. It prevents liveness issues from a threshold committee with user reveal and prevents MEV issues from user reveal with a threshold committee. 

The main contributions are:
- Consider the hybrid design of threshold committee and user reveal
- Explore how threshold committees could work in the context of Ethereum
- Highlight the cryptographic requirements Ethereum may have for a threshold committee

https://ethresear.ch/t/hybrid-encrypted-mempools/23360


### 2025-12-02

**greystroke** 16:27
New encrypted mempool PoC coming soon, using MEV-commit infrastructure: https://x.com/ShutterNetwork/status/1995864207410299341

**greystroke** 16:27
Ethresearch post: https://ethresear.ch/t/threshold-encrypted-mempools-with-mev-commit-preconfirmations/23588


### 2025-12-03

**pepaee** 13:33
Thank you for sharing and let us know if you have any feedback!


### 2025-12-08

**pepaee** 12:41
Hey guys, we'd like to start the discussion for a universal, enshrined encrypted mempool (EEM) EIP and would like to share an early draft with you guys, gathering feedback and input before sharing it with a wider audience next week!

There's a couple of key points about this:

- especially designed to fit into ePBS (and we think it sort of naturally aligns with ePBS very well)
- encryption technology agnostic (generalized encrypted mempool interface, open to multiple key providers, who could use e.g. TEE or t-FHE)
- adds the possibility of scheduling transactions into the future, with certain execution guarantees
- optionally, it also has the potential to fix what flashbot brought up as the "builder free option problem" in ePBS via an additional round of encryption.

Draft: https://docs.google.com/document/d/1sWUmIq--0JtG1y-jgfiUkGxtLFfgjCgpMBow0UzlHxs/edit?tab=t.0#heading=h.ov10okwbnbxr

Would be awesome to get your feedback on this, it's still in a relatively early state and we'd welcome all input!

**pepaee** 12:41
[attachment: EEM.png]


### 2025-12-17

**pepaee** 14:56
Hey guys, we just shared our universal enshrined encrypted mempool (EEM) EIP proposal publicly, which we think could really level up Ethereum's base layer neutrality and make it more attractive to everyday users and institutions alike.
It would be awesome if you could share as widely as possible, so we can get quick feedback from the wider community on this!

As a reminder, here are some of the key aspects of this:

- especially designed to fit into ePBS (and we think it sort of naturally aligns with ePBS very well)
- encryption technology agnostic (generalized encrypted mempool interface, open to multiple key providers, who could use e.g. TEE or t-FHE)
- adds the possibility of scheduling transactions into the future, with certain execution guarantees
- optionally, it also has the potential to fix what flashbot brought up as the "builder free option problem" in ePBS via an additional round of encryption

Tweet: https://x.com/ShutterNetwork/status/2001302638357573857

Farcaster: https://farcaster.xyz/shutter/0x4c35a3e7  
ETHResearch post: https://ethresear.ch/t/universal-enshrined-encrypted-mempool-eip/23685

Thank you!


### 2025-12-19

**marchhill** 16:12
Hey guys I made a short post / FAQ explaining Conditional Transactions (EIP-7793) and why I think they should be included in Glamsterdam https://ethereum-magicians.org/t/conditional-transactions-eip-7793-for-glamsterdam-faq/27228

Would be great to get any feedback ahead of this being discussed on ACD in the new year


### 2026-01-30

**caravello878962** 11:30
Hey all, there will be a Q&A on EIP-8105 "Universal Enshrined Encrypted Mempool" on Tuesday, February 3, at 2 pm (UTC)/9 am (ET). Passing along the link so you can add to your calendar if you'd like to join: https://calendar.google.com/calendar/event?&eid=NHU1ZTFwYW1ycDJ2MGJ0azdwcXJoM2FmZmcgY185ZTEzYWFmYjc4Mjk5Nzc4MDJmOWRhZGFhMzM0ZmY2NDhkN2FjOTZkNDRmYjQzZjJiZmM4NmIzOTdjMGRiZjVjQGc&tmsrc=c_9e13aafb7829977802f9dadaa334ff648d7ac96d44fb43f2bfc86b397c0dbf5c


### 2026-02-03

**caravello878962** 14:08
The Q&A for EIP 8105 is happening now on google meet, feel free to join via the link above.


### 2026-02-05

**robocopsgonemad** 08:19
https://ethereum-magicians.org/t/hegota-headliner-lucid-encrypted-mempool/27658


### 2026-02-10

**greystroke** 17:42
Interestingly, LUCID builds on top of EIP-7732 (ePBS) and EIP-7805 (FOCIL), extending both. It's also compatible with BALs (EIP-7928) since decrypted transactions are known before the builder constructs the block. So would need to either go in with FOCiL or after it. Can they go in together in Hegotá if they both headliners? They both seem more like CL changes.


### 2026-02-11

**robocopsgonemad** 18:06
They are both cross-layer. FOCIL is majority CL, and LUCID is majority EL.


### 2026-02-12

**0w3n6325** 10:21
"It's also compatible with BALs (EIP-7928) since decrypted transactions are known before the builder constructs the block."

Just curious about this point. The builder of the block the the STs are included in won't know the decrypted transactions before constructing the block. Only the builder of the following block will know that.

So this isn't any different to what would happen in EIP 8105 right?

**robocopsgonemad** 13:15
well no, the builder needs to know them so it can execute them to get a stateroot. it's the prior block that committed to them.

**robocopsgonemad** 13:16
the designs make different tradeoffs

**0w3n6325** 13:45
Which builder needs to know them? Builder of the block in slot N or N + 1?

**0w3n6325** 13:51
In 8105 the encrypted tx is included at the bottom of block N and then decrypted and executed at the start of block N + 1.

It seems to me the same thing happens in LUCID.


### 2026-02-18

**robocopsgonemad** 14:51
first working group call starts in 10 mins!

**robocopsgonemad** 14:51
https://github.com/ethereum/pm/issues/1929

**wolovim** 22:00
ETM 0


### 2026-02-24

**caravello878962** 07:48
We're throwing full support for the LUCID encrypted mempool EIP for Hegota headliner, let's make it happen!
https://ethereum-magicians.org/t/hegota-headliner-proposal-eip-8105-universal-enshrined-encrypted-mempool-eem/27448/3

**0w3n6325** 13:41
Quick question about LUCID.
Here it says the sender is charged in slot N:
```
Slot N (Payment): The ST ticket goes into the payload for Slot N and the sender is charged the full gas limit of the encrypted transaction.
```
But then further down it says the sender is unknown in Slot N
```
MEV protection: The sender is protected from MEV extraction because the commitment allows the transaction to execute ToB, and the from field can remain hidden until decryption.
```

**0w3n6325** 13:43
Surely the ST must be signed right? And the sender is recoverable from the signature?

**robocopsgonemad** 15:29
yes, but the payload can be from a different sender.

**caravello878962** 18:50
Ready for Merge podcast livestream happening tomorrow for those who want to learn more about encrypted mempools and the LUCID EIP

Wed 25 Feb, 16:00 UTC

Watch live on X: https://x.com/ready4merge
Or watch on YouTube: https://www.youtube.com/@Ready4Merge/streams
[attachment: Ready_for_Merge.png]


### 2026-02-26

**caravello878962** 04:45
Leading up to the Hegota headliner vote, we compiled some common questions and responses on enshrined encrypted mempools and LUCID:
https://ethereum-magicians.org/t/hegota-headliner-lucid-encrypted-mempool/27658/5

Let us know if anything is missing here

**0w3n6325** 15:51
Out of curiosity. Who and why would someone else sign your ST?

**0w3n6325** 15:52
They would be paying your gas fees for you?

**robocopsgonemad** 15:58
you might trust them as a key provider.

**0w3n6325** 16:02
Isn't this still a trusted off chain third party? If the FBI knocks on their door are they any less likely to censor than a builder?

**robocopsgonemad** 16:11
yes it is, and it is optional

**0w3n6325** 16:13
I suppose maybe the argument is that the key providers incentives are fully aligned with the privacy of the user as otherwise no one would trust them or use their service.

**0w3n6325** 16:29
But either way. Whether the user signs it themselves or the key provider signs it. There would still be an identifier that could be used to censor the tx?

**robocopsgonemad** 17:29
no, the encrypted transaction is fully inside the ciphertext. you don't need to correlate anything on the outside with it. one could use an unused address to encrypt it and provide the key, totally different from what is executed.

**data.always** 18:39
re: the ACD debate today on whether gas limits are metadata that we should care about, my initial reaction is that yes, they do carry valuable information. 

a proposal like lucid makes efficient backrunning almost impossible, which shifts the incentives for searchers to search onchain (see the problems with optimistic mev on L2s). having the gas limits on encrypted transactions public gives searchers more information about what types of transactions are being placed (simple dex, complicated routing, fraud proofs, etc.), as well as if other searchers are competing to extract mev from those txs. public gas limits could also lead to soft-collusion between searchers (whether this is good or bad depends on how you weigh the cost of spam v.s. whether searchers or the protocol/proposers capture the mev).

i wouldn't personally call this a blocker, but it's definitely a non-trivial detail imo.

**robocopsgonemad** 21:03
there must be efficiencies in backrunning i do not understand - the encrypted tx when revealed, is still backrunnable in the block it is revealed in - it is placed in plaintext at top of block, and 7/8ths of the block gas remains. the only thing between the backrunee and the backrunner would be more encrypted txs which paid a lower ToB fee. can you explain the efficiency loss I am missing?

**data.always** 23:27
Apologies in advance, this is long. I'm trying to explain the whole picture.
--
Backrunning today is done by OFAs: they see the plaintext transaction, then outsource it to searchers who look at how the transaction misbalances pools. Those searchers then submit backruns that rebalance the pools, capturing MEV and redistributing most of it back to the original user (90% is the standard iirc). 

They can only do this perfectly if they know the exact state, which means they can only do this perfectly for the first transaction in the block. After that there is noise that they cannot see. To get around this, searchers send many backruns in decreasing order of value. So a bundle will often look like: [`USER_TX`, `BACKRUN_1`, `BACKRUN_2`, ..., `BACKRUN_N`]. 

The block builder then tries to include [`USER_TX`, `BACKRUN_1`], but if the route is not valid then `BACKRUN_1` reverts and the builder swaps to [`USER_TX`, `BACKRUN_2`], and repeat, etc. 

With encrypted transactions, builders don't see the plaintext, which means that we can't offer revert protection on bundles. To make matters worse, instead of backruns having just a few transactions of noise, since LUCID places these at the bottom of the block, now there's going to be 150M gas of noise post-epbs (v.s. a couple million today). The end result is all encrypted transactions landing without helpful backruns that redistribute value to the users.

No backruns means uncaptured MEV.

**data.always** 23:27
Okay, so what now. we have uncaptured MEV that searchers want to compete over. They have two things they want to do: (1) land their transaction directly behind any targets and (2) pay as little as possible. With LUCID, the easiest way to do this is to search onchain before the state update is public to everyone (i.e., in the encrypted blockspace). This is also exactly what we see on L2s, with at times 70% of blockspace being eaten by blind searching onchain (a.k.a. optimistic mev). For structural reasons (longer block times, higher value trades, blockspace explicitly designed for defi, all transactions being backrunnable, etc.), with LUCID I would expect this number to be even higher than what we see on L2s. The searchers will keep all of the profits, while the blockchain suffers the externalities of the spam. See: https://writings.flashbots.net/mev-and-the-limits-of-scaling

Any MEV that isn't captured through this blind onchain searching then becomes a PGA for searchers. In this case, all that MEV gets bid away meaning that none of it goes back to the user. In essence the worse the execution quality and trading experience for users --> the more money the next proposer makes.

**data.always** 23:44
The other point worth mentioning is that revert protection today protects user intentions in private mempools. If I place a big trade and my transaction can't land then it reverts offchain and the public doesn't know. This allows me to try again without being frontrun. When you have an encrypted mempool without revert protection, any failed transactions now leak these user intents and allows them to be frontrun in subsequent blocks (particularly if there are metadata leaks to correlate!). 

So when you have 150M of gas noise leading to slippage --> this leads to an increase in reverts for LUCID users --> this leaks their transaction intents --> the user is meaningfully harmed compared to using an OFA (in additon to the execution quality also being worse).


### 2026-02-27

**daniellehrner** 13:57
I do not see how that changes to today. With encrypted mempools the wallet still sees the plaintext tx, because it is the one encrypting it on the first place. Why can't it send this plaintext information to a builder same as they do today by sending it to a private mempool? The wallets still can sell this information and whoever has a contract with the wallet will have access to the plaintext tx.

**data.always** 15:12
you can, but then you don't have an encrypted transaction and there's no reason to put it in LUCID blockspace 🤷‍♂️. if for some reason you did want to leak the info but still put it in that part of blockspace, then the builder also needs to know the plaintext of every transaction in front of it in LUCID blockspace --> and you still have this degraded execution quality from the noise from the entire block.

**data.always** 15:26
well there still is a reason, you get some force inclusion guarantees.

**daniellehrner** 17:06
Today theres is no permissionless way to include tx to Ethereum without being frontrun or sandwiched. Relying on centralised actors means being open to capture, e.g.Flashbots was one of the first to implement the OFAC sanctions of Tornado Cash. 

Nobody can stop wallets to sell user information, like tx, to a 3rd party. But what encrypted mempools allow is to not rely on middle-men and still have MEV protection. I, as user, have the option to do it permissionlessly, but I am not forced to.

The current centralised MEV protection system is starving the public mem pool, which weakens FOCIL. Without encrypted mem pools FOCIL is only useful for txs without MEV or the censored tx is a victim to have their MEV extracted once picked up by FOCIL.

The Fusaka incident showed how fragile the centralised MEV protection is. In your article about it, you showed that txs were simply sent to the public mem pool without any protection when the circuit breakers were triggered. We got lucky that day that no searcher was prepared for that and not much MEV was extracted, the next time this could be different. Encrypted mem pools could at least be fall backs when the centralised players have issues.

**data.always** 17:41
I'm not arguing that encrypted mempools are bad, just that this design is bad. If one of your goals is to end the starvation of the public mempool, this design will not meaningfully drive order flow away from private mempools. 

We have years of data from L2s, other L1s, and out-of-protocol encrypted mempools. We should learn from those experiences and design a better system than LUCID.

**daniellehrner** 17:53
Why not iterating on LUCID instead? It can't be all bad

**data.always** 17:57
Maybe that's what will end up happening, but why implement a three week old design that clearly is flawed and constrain the solution space?

**daniellehrner** 18:05
The authors started to work on it in June last year AFAIK


### 2026-03-04

**caravello878962** 17:29
First draft PR for the LUCID encrypted mempool EIP available here: https://github.com/ethereum/EIPs/pull/11376/

**wolovim** 20:56
https://forkcast.org/calls/etm/001


### 2026-03-05

**abcoathup** 10:01
EIP8184


### 2026-03-08

**potuz** 23:30
There will *always* be a better UX for frontrunning protection and information leaking using a trusted external provider **if** that provider is honest. The purpose of enshrining encrypted txs in L1 is not providing a better UX, that's just impossible, the purpose is to provide an alternative to that trust assumption and removing the **if** part for some tradeoffs


### 2026-03-09

**data.always** 16:00
Am not against encrypted mempools, it's just a question about whether this is the design that makes the right tradeoffs.


### 2026-03-10

**caravello878962** 13:37
A set of FAQs we're compiled for the LUCID EIP:
https://docs.google.com/document/d/1bfXeDQyyG5uaBYpK2eB_LrT-148ZDDjmTO3_Y1Tq0Mo

Have a read. It's a working doc, so feel free to contribute by adding questions and/or improving answers


### 2026-03-12

**greystroke** 17:53
https://x.com/_julianma/status/2032067843635007508


### 2026-03-18

**robocopsgonemad** 15:04
we're having a zoom issue, getting an error saying "The host has another meeting in progress" <@731289513942450317>  or perhaps <@642887713246150666> or any other <@&754066708418920553>  can help?

**robocopsgonemad** 15:23
nevermind, we are ok. it turns out assigning a new host to a meeting you've left is insufficient to make you available to host the next meeting. probably just a glitch.

**wolovim** 17:25
https://forkcast.org/calls/etm/002


### 2026-04-27

**robocopsgonemad** 14:56
next call:

https://github.com/ethereum/pm/issues/2034


### 2026-04-30

**caravello878962** 18:20
Hey, all thanks for joining yesterdays working group, here's the forkcast recording https://forkcast.org/calls/etm/003

Moving forward there will be 2 weekly alternating working groups. Join the ones relevant to you.

The current one ⬇️ 
🛠️ Technical working group - focused on EM development 
Next meeting - Wed, May 13 | 15:00 UTC

The new one ⬇️ 
🚀 Business/Marcoms working group - focused on EM awareness & education, stakeholder outreach, partnerships, market research
Next meeting - Wed, May 6 | 15:00 UTC 
https://github.com/shutter-network/encrypted-mempool-pm/issues/3


### 2026-05-13

**caravello878962** 03:07
The next Encrypt the Mempool! 🛠️  Technical Working Group is today! 
- Wed, May 13 | 15:00 UTC
- https://github.com/ethereum/pm/issues/2054
- April 29 meeting recap: https://forkcast.org/calls/etm/003?

The next 🚀 Business/Marcoms working group is next week
- Wed, May 20 | 15:00 UTC
- https://github.com/shutter-network/encrypted-mempool-pm/issues/4
- May 6 meeting recording: https://drive.google.com/file/d/1GdNmenX--Db70nxKP8vZk7S9hSowyD86/view?usp=sharing

Add the calendar invite in the Github links above, so you never miss a future meeting


### 2026-06-04

**robocopsgonemad** 17:54
next working group call : https://github.com/ethereum/pm/issues/2105


### 2026-06-10

**caravello878962** 15:08
hey everyone, the zoom link isn't working, use this for the call https://consensys.zoom.us/j/92447460942

**caravello878962** 15:13
okay sorry the original zoom link is working again, use this 😅
https://ethereumfoundation.zoom.us/j/84342410669?pwd=at1qhCSseo3OCWEUP2CWsSLMboO0ps.1


### 2026-06-17

**caravello878962** 03:27
The Encrypt the Mempool! Coalition (https://x.com/encryptmempool) recently posted a 3 ETH (~$5,400) bounty on POIDH for substantive feedback on the encrypted mempool proposals (EIP-8105 & EIP-8184).

Looking for technical critiques, attack vectors, implementation concerns, tradeoff analysis, and MEV/incentive analysis.

If you're a core protocol researcher, dev, and you've been following encrypted mempool research, we'd love to see you dive in and add your perspective! Or please share around with others!

Discussion thread: https://ethereum-magicians.org/t/encrypt-the-mempool-provide-feedback-on-the-draft-eips-8105-8184/28804

Poidh bounty: https://poidh.xyz/mainnet/bounty/9


### 2026-06-24

**caravello878962** 08:48
Encrypt the Mempool 🛠 Tech Working Group meeting is today!

▸ Wed, June 24, 15:00 UTC
▸ See the agenda & add to your calendar to join

https://github.com/ethereum/pm/issues/2118


### 2026-06-30

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-07-07

**greystroke** 23:50
Document on post-inclusion ordering, a rough idea to do ordering in-protocol after inclusion and decryption, to improve execution quality: https://hackmd.io/TNSOTKl9Qu--NtpADCueYw
Devs would love to hear your feedback if you have any!


### 2026-07-20

**robocopsgonemad** 14:26
next tech meeting agenda:  https://github.com/ethereum/pm/issues/2165


### 2026-07-23

**nikigammer22** 10:16
Subject: [Feedback & Intro] Sub-500ms Non-Custodial POS/E-Com Settlement Layer (EIP-7702 + Hardware Enclaves)

Hey,

I wanted to share a project we’ve been engineering and get some honest feedback from the devs and builders in this group.

We are building a white-label, 100% Non-Custodial B2B settlement infrastructure designed to bring an "Apple Pay-like" payment experience to crypto wallets at physical POS terminals and online checkouts. Tech Stack & Key Architectural Highlights:

Sub-500ms Approval: In-memory execution layer combined with EIP-7702 session delegation and dynamic RAM-locking.

Hardware-Grade Security: Keys are secured via smartphone Secure Enclaves / WebAuthn (Face ID / Passkeys).

Automated Safeguards: 24/7 gateway monitoring, automated revert/failover protocols via WAL (Write-Ahead-Logging), and native real-time tax/receipt export.

Merchant-Ready: Native compliance alignment (GDPR & MiCA) + ZK-proofs for privacy-preserving AML screening. Zero gas/FX fees for end-users. 

Current Stage & Next Steps:

Dev Status: Core MVP, API Gateways, In-Memory Engine, and Developer Sandbox are functional. Smart contract audits (CertiK/OpenZeppelin) are scheduled for the next phase.

Go-To-Market: Preparing for our closed pilot phase (50,000 initial users across major EVM/Solana wallets).

 Why I’m Posting Here:

Dev Feedback: We’d love your technical critique on session key management and latency optimization for POS gateways.

Technical Partners: If you are working on Web3 payment infrastructure, or if you have direct connections to wallet BD teams (Rabby, Rainbow, Phantom), let’s talk!

Talent / Contributors: We are looking to expand our core team (Senior Go / Rust / Smart Contract Engineers) for the upcoming steps.

Check out our 1-Page Executive Summary (happy to share via DM). Feel free to roast the architecture or drop your thoughts below!

DMs are open!
Lg Niki


### 2026-08-05

**robocopsgonemad** 14:39
Attn: Todays meeting has been rescheduled to next week due to unavailability. See you next week.


### 2026-08-11

**caravello878962** 19:46
▸ Wed, Aug 12, 15:00 UTC
▸ See the agenda & add to your calendar to join 

https://github.com/ethereum/pm/issues/2182


### 2026-08-12

**robocopsgonemad** 13:58
^^^^ its true! see you in an hour!

**wolovim** 18:21
EtM 8


### 2026-08-18

**caravello878962** 14:20
We created the Github issue for Encrypt The Mempool #9 and scheduled it for Wednesday, August 19 at 15:00 UTC.
(Justin F is on holiday this week.)

We'll continue the discussion from last week, including:

- Enshrinement: Are we OK with a non-PQ temporary solution?
- Validator Whitelist: How do we prove 1) withholding, 2) key selling? Can these proofs be automated?
- Achieving CR for the original EIP-8105 trusted set: https://notes.ethereum.org/@anderselowsson/CR-in-EM-with-trusted-set

Feel free to add other items to the agenda.
https://github.com/ethereum/pm/issues/2193

See you all then!


### 2026-08-19

**wolovim** 22:12
EtM 9


### 2026-09-14

**dhanush0512** 05:59
Thank you all for the work. it's been great to follow the Encrypt the Mempool calls.

To help make the case easier to follow, We (Team EIPsInsight) have put together a live page that pairs the spec with data and the working-group history: **https://eipsinsight.com/lucid**

It covers:
- **Working-group tracker** : summaries, decisions, and action items from the calls, with recordings.
- **Context** : the mempool→PBS→FOCIL→Lucid genealogy and how 8184 sits alongside EIP-7805, 7732, and 7886.
- **The MEV harm 8184 targets** : a mainnet sandwich index (attacks, unique victims, extracted value, share of blocks sandwiched, per-DEX breakdown), selectable from Dencun to today. It's a conservative on-chain floor across major DEXes, so I'd genuinely welcome scrutiny on the methodology, and I'm happy to adjust it to match how the group would prefer this measured.

**dhanush0512** 05:59
The sandwich data is intended as a conservative on-chain floor across major DEXes. I’d genuinely welcome scrutiny of the methodology and would be happy to adjust it to whatever measurement approach the group finds most useful.

I’ve also added the relevant resources and references. Feedback on anything inaccurate or missing is very welcome, and I’m happy to link out to whatever canonical sources the group would prefer.

Most importantly, if there are specific graphs, metrics, or other components that would make Lucid easier to explain or evaluate, we’d be happy to build them on our side. Just let us know what would be useful.

<@917367578966523934> <@700322308614520932> <@827653956955406406>

**dhanush0512** 05:59
Thanks again to everyone involved in the calls and the broader work here. We’re happy to help wherever we can. 🙏


### 2026-09-15

**caravello878962** 05:06
Next Encrypt the Mempool 🛠 Tech Working Group meeting is tomorrow
▸ Wed, Sept 16, 15:00 UTC
▸ See the agenda & add to your calendar to join
https://github.com/ethereum/pm/issues/2219


### 2026-09-16

**dhanush0512** 18:59
https://eipsinsight.com/calls/etm/010

**wolovim** 19:35
EtM 10


### 2026-09-23

**robocopsgonemad** 16:56
sorry, just seeing this now. SUPER COOL! can you share the methodology for the sandwich index so we can get peer review?

**dhanush0512** 19:22
EIPsInsight : Lucid


## Thread: EIPsInsight _ Lucid


### 2026-09-23

**dhanush0512** 19:22
Thanks Justin 🙏 Really appreciate it! Happy to share the methodology and get this in front of the group for peer review.

**dhanush0512** 19:22
**Detection.** We identify a sandwich as a same-pool, same-block triple: bot frontrun → victim → bot backrun. The frontrun and backrun must come from the same sender, the victim from a different sender, and the transaction indices must be strictly ordered (`frontrun < victim < backrun`). Each matched triple is deduplicated.

**DEX coverage.** Currently covers Uniswap v3, Uniswap v2 and forks, SushiSwap, Curve CryptoSwap, and DODO, identified through their swap-event signatures. Pool/token mappings are built from on-chain factory events and currently cover ~250k pools, or ~74.7% of the sandwiched pools we identify.

**Value.** We keep two metrics separate:
* **Sandwiched victim volume:** the victim swap's USD value. This is a volume measure, not a measure of the victim's actual loss/slippage.
* **Extracted value:** the attacker's realized profit, with net value subtracting attacker gas.

For pricing, stablecoins and WETH are handled directly, while unknown tokens are left at zero rather than estimated.

**dhanush0512** 19:23
We're very open to feedback here and would genuinely appreciate the group's input on the methodology, definitions, or any metrics you think would make the index more useful for the discussion.

**dhanush0512** 19:24
Thanks again for taking the time to look at this, and thanks to everyone working on Encrypt the Mempool and Lucid. We're really happy to contribute and help make the data as useful and rigorous as possible. 🙏


### 2026-09-29

**dhanush0512** 05:28
<@827653956955406406> 
Hey Justin.
No rush, just checking in, did you get a chance to look over the sandwich index methodology? Would love the group's feedback whenever works, and happy to walk through any of it. Thanks again!


### 2026-09-30

**jannik031153** 11:37
Very cool <@624174437821972480> , the dashboard is great! Couple of questions/comments:
- How do you handle multiple transactions in one sandwich?
- How do you calculate the attacker profit if the backrun does not fully undo the frontrun?
- Do you have a feeling how conservative the estimate is, in particular are you aware of more involved strategies that are not detected, maybe e.g. combined sandwich/arbitrage trades?
- Attacker gross profit and average profit per attack might be interesting to see from the victim's perspective as well (I assume they're not quite the same numbers because of DEX and tx fee inefficiencies). Also, for the average attack, the percentage of the trade volume is probably more relevant to users than the absolute amount.
- Do you see which pools are affected the most? Smaller pools will have higher slippage, but at the same time there's fewer trades in them, maybe diagram pool size vs extracted value could be interesting. 
- Percentage of attacked trades could be interesting too (not sure if count or volume)
- Maybe a way to cross check the detection could be to look at the execution price relative to the slippage tolerance. If a transaction executes at the worst allowed price it most likely got sandwiched.

**dhanush0512** 19:03
Thanks @Jannik, this is genuinely great feedback. Going through each one:

**1. Multiple transactions in one sandwich.** Our detection matches the canonical triple: a bot frontrun, a victim, then a backrun, all in the same pool and same block, with the frontrun and backrun from the same sender, the victim from a different sender, and strictly ordered transaction indices. A multi-victim sandwich (one frontrun, several victims, one backrun) currently surfaces as one detected sandwich per victim, deduplicated on the exact frontrun/victim/backrun triple, so every victim is still captured, but we don't yet fold them into a single logical "campaign." Multi-leg frontruns or backruns (a bot splitting its entry or exit across several txs) we also don't stitch together. Both cases make us under-group rather than over-count, and campaign-level grouping is a good improvement to add.

**dhanush0512** 19:04
**2. Profit when the backrun doesn't fully undo the frontrun.** Extracted value is the attacker's realized net proceeds in the pool's tokens across the frontrun and backrun, priced in USD (stablecoins and WETH directly), minus the attacker's gas, and winsorized to drop decode outliers. When the backrun only partially unwinds, the bot is left holding inventory, so our figure reflects the closed portion and does not mark-to-market the residual position. That is an approximation, and honestly the convention here is a real open question. We'd genuinely value the group's view on whether to count realized-only or also value the leftover inventory.

**dhanush0512** 19:05
**3. How conservative the estimate is.** We treat the numbers as a lower bound. The main sources of undercount: pool coverage is ~75% (sandwiches in unmapped pools are missed entirely), unknown tokens are priced at 0 rather than estimated (so their USD isn't counted), and we currently cover five DEX families. And you're right that anything more involved is out of scope today: combined sandwich plus arbitrage, JIT liquidity, and cross-pool or cross-block strategies are not detected. So the headline figures are a floor, and the true extent is higher.

**dhanush0512** 19:06
**4. Victim perspective and % of volume.** Fully agree. We deliberately keep attacker extracted value and victim volume as separate metrics, and we're careful that the victim's actual loss is not the same as the attacker's profit (there are DEX fees and execution inefficiencies in between). Concretely we'll add extracted value as a percentage of the victim's trade volume, which as you say is more meaningful to a user than the absolute amount, plus average per attack. A proper victim-loss figure (slippage against a no-sandwich counterfactual) is a modeling step we'd add carefully rather than conflate with attacker profit.

**dhanush0512** 19:06
**5. Pools affected most, and pool size vs extracted value.** We already surface the most-attacked pools and pairs by count and by victim volume. We don't track pool liquidity/TVL yet, so the pool-size versus extraction scatter you suggest is a great addition. It should show the tradeoff nicely: small pools with high slippage but few trades on one end, deep pools with high volume on the other.

**6. Percentage of attacked trades.** Today we report the share of blocks that contain a sandwich. The share of individual swaps attacked, by both count and volume within covered pools, is more informative and we'll add it.

**dhanush0512** 19:07
**7. Slippage-tolerance cross-check.** Really like this one. Comparing execution price to the transaction's minimum-out or slippage tolerance (a fill at the worst allowed price strongly implies a sandwich) gives us an independent validation of the detection rather than just trusting the pattern match. We'll use it to estimate precision and recall, and it may also help us catch cases the strict triple misses.

**dhanush0512** 19:07
<@695963554888679485> We'll fold these in and share updates as they land. Thanks again for taking the time.


## Thread: ETM 0


### 2026-02-18

**wolovim** 22:00
https://forkcast.org/calls/etm/000


### 2026-02-19

**caravello878962** 07:20
forkcast is such an amazing platform, thanks for sharing the link wolovim


## Thread: EtM 10


### 2026-09-16

**wolovim** 19:35
https://forkcast.org/calls/etm/010/?summary=notes


## Thread: EtM 8


### 2026-08-12

**wolovim** 18:21
https://forkcast.org/calls/etm/008


## Thread: EtM 9


### 2026-08-19

**wolovim** 22:12
https://forkcast.org/calls/etm/009

