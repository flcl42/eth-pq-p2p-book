# #privacy

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2025-08-29

**sma4321** 15:58
<:eth2:595693639913570305>


### 2025-08-30

**not.rithik** 07:15
second!

**greystroke** 22:05
Any thoughts on a stealth address transaction type (similar to Monero) to mask the receipient address on mainnet for some basic level privacy? Would also provide some secondary CR benefits as well.


### 2025-08-31

**sky.cactus** 04:52
It only provides CR if block builders don't censor all private transactions.  Historically, block builders have done exactly that (censored all Tornado source/destination transactions), so we should assume they will do so again if they have the ability to.

**greystroke** 05:15
Even at its height of censorship,  TC txs still had a ~15% chance of inclusion every slot. The price of using a stealth address tx type at worst would similarly be modestly delayed inclusion. FOCiL, if implemented, will also help decrease the censorship of these stealth tx types. Even moreso if encrypted mempools such as the shutterized beacon chain are eventually implemented like on gnosis chain.

**sky.cactus** 05:22
I'm just saying that base layer private transactions won't provide a CR benefit over TC.  We can expect similar/same censorship over both.

**sky.cactus** 05:23
I agree that FOCIL should be very high priority to combat builder censorship as they continue to centralize.


### 2025-09-01

**aguzmant** 02:42
Are you referring to implementations like Umbra Cash, Fluidkey and Curvy?

Or “stealth address transactions” you mean something different?

**greystroke** 02:49
A stealth address (used in Monero) is a one-time, unique address that is generated for every transaction. It is derived from the recipient’s public address but looks completely different each time. The transaction is then sent to this one-time address, not to the recipient’s actual public address. This means that if someone looks at the blockchain, they cannot tell who the real recipient is.

It is not a very high level of privacy,  but it provides a basic amount of privacy at the protocol level with a new private tx type.

**greystroke** 02:51
It is a high lindy method without the risk of hidden inflation bugs that more fully private protocol level tx types would entail.

**pepaee** 11:19
From the optics alone for a validator, imho there's a massive difference between:
1) validating "an encrypted transaction" which could contain anything and
2) validating a transaction "that goes into an officially sanctioned crypto coin mixer "run" by russian devs".

**sky.cactus** 11:22
You are assuming that the USG wouldn't just as quickly try to sanction Ethereum native private transactions.  I don't think we have any reason to believe that is true (other than perhaps because the courts struck down prior sanctions, but my guess is they think this would be different enough to try again).

**sky.cactus** 11:23
Our strategy should not be dependent on USG being racist against Russians, and having sufficiently few Russian core developers.

**pepaee** 11:31
Yeah we don't know if they will sanction, but imho it's less likely than censoring something that's as politically charged as Tornado.
We do have some evidence that they don't blanket censor all private transactions, otherwise Zcash, Monero, Aztec and all physical cash transfers would be sanctioned

**pepaee** 11:33
Arguably, if you use Bitcoin "correctly", it can also be quite private (and is presumably used like this extensively), so they could have banned that as well


### 2025-09-02

**nero_eth** 12:08
I think stealth addresses are great for use cases where going trough zk verification is just too expensive, gas-wise.
I can very much recommend the cryptonote whitepaper:
https://cryptopapers.info/cryptonote/

It defines unlinkability and untraceability.
Stealth addresses provide unlinkability, which is enough for most use cases (similar to how people are fine with their bank knowing their activity, as long as no one else can see it). That may not be the ideal attitude, but it’s the reality.

If you want full privacy (=untraceability + unlinkability), mixing is unavoidable. It’s the only way to achieve unlinkability. You can add extra layers to make mixers safer for everyday users, but you can’t eliminate the need for on-chain SNARK verification.

Anyone who has used TC or Railway knows it works well for preparing an account with private funds, but it’s not ideal when you need speed and low costs.


### 2025-09-04

**baba_yaga69420** 13:53
hey there quick question, are there any examples of projects using Homomorphic encryption projects on any evm chains? Is it even possible on any l2s now? 
i saw these two projects encipherio and Mist from solana and starknet. I was wondering if its possible to do that on evm chains

**sky.cactus** 16:53
Last I checked, FHE is too slow to realistically use in most blockchain contexts.  I may be out of date though.

**_shemnon** 20:36
I always thought it was the kilobyte to megabyte encrypted values not the operaional speed that was more of a blocker.


### 2025-09-08

**aguzmant** 00:56
You should check out https://x.com/zama_fhe/status/1963988867230416911?s=46

i think this is changing

**aguzmant** 00:58
Stealth addresses, mixers, confidential tokens, wormholes, l2s, coprocessor based. etc… i think the design space is still big!

Wouldn’t rule out just stealth vs mixers yet

**grant089118_76405** 22:20
Hello. I am a passionate blockchain dev. my strengths are that I am not afraid of challenges, always enterprising and new-oriented. I find joy in finding more perfect solutions. I want to contribute my talent and passion to the community and blockchain development. Feel free to contact me anytime. You are always welcome. I will always be by your side. With a passion for coding...


### 2025-09-10

**greystroke** 14:48
https://x.com/megabyte0x/status/1964951930775454155?t=CcwkfgPGJl8GnXeb8iPTbw&s=19

**greystroke** 15:22
Something like this combined with stealth addresses to give validators plausible deniability not to censor these tx types (same logic could apply to any ofac address) seems like a good privacy and CR solution


### 2025-09-12

**samajammin** 21:47
Fresh off the press! https://ethereum-magicians.org/t/pse-roadmap-2025-and-beyond/25423


### 2025-09-13

**aguzmant** 01:24
Input welcomed!

**chanderprakash20** 06:21
Could anyone from PSE TEAM  memenber  connect with me , We are a dedicated research group working on FHE-based ZK-EVMs for both Layer 1 and Layer 2, and we seek grant support and collaboration with the PSE team. We have already spoken with Kev and Rahul from the ZK-EVM team, who recommended we connect with you. Please reach out so I can send our research proposal and discuss next step

**stavros.nonis** 07:55
genuinely happy to see something like this - privacy on ethereum is inevitable

**drewf.eth** 14:36
In the [Network Privacy](https://ethereum-magicians.org/t/pse-roadmap-2025-and-beyond/25423#p-61908-h-5-network-privacy-17) section you mention broadcast privacy. Is it something that PSE is looking at closely only for end users? I'd be interested in my validator attesting with broadcast privacy, but the latency constraints seem prohibitive today. Is having a latency bound low enough to attest (or soon provide a 7805 IL) something that PSE is considering for broadcast privacy?


### 2025-09-14

**chanderprakash20** 16:58
Please reply our whole team is waiting for it

**mariusvanderwijden** 17:29
<@485238712415027221>


### 2025-09-15

**damians9495** 08:43
Hi, Damian from Blanksquare (https://x.com/Blanksquare_io)! Is there any dedicated working group for shielded pools, private balances and wallet integrations of these? Also, regarding Kohaku wallet: how to get involved in implementing possibly alternative privacy backends there?

**blank__003** 16:48
https://www.arcium.com/

**greystroke** 20:01
Ick, Toly a seed investor.

**greystroke** 20:03
That is the cap table equivalent of Herpes.


### 2025-09-16

**paulmillr** 11:14
A huge share (30%?) of world pop is affected by it so I don’t think it’s that dangerous or a good example. Perhaps you’ve meant some other std.

**greystroke** 11:49
Let me clarify, Toly on any project's cap table is the equivalent of genital herpes (HSV Type 2). Multicoin is HIV.

**paulmillr** 11:50
Gotcha. Thanks for clarifying!


### 2025-09-17

**aguzmant** 03:57
Hi Damian, a pleasure! I think you've met folks from PSE right? For Kohaku the work it's still internal/not a public repo or roadmap (still working on legal stuff so it's well positioned to make it public)

The only thing I can say is that it's based on a fork from Ambire wallet so perhaps there's opportunity to study an integration and then have that merged into Kohaku. 

I'll let Kohaku lead know about this idea


### 2025-09-22

**0xalizk** 08:09
At the moment we are pursuing mixnet and embedded Tor for the broadcasting of tx's from wallets (specifically `eth_sendRawTransaction`)


### 2025-10-02

**aguzmant** 03:31
<@313007864488787968> here it's https://github.com/ethereum/kohaku

**aguzmant** 03:34
I don't know if we replied  before but at the moment I believe we're looking first at end users. If I were to share our current distribution it's roughly 80% app layer, 10% L1 core protocol 10% L2 so it'll take a bit until we can take a look at this deeply 🙂

I believe there are some ideas for it (i'm not deeply aware) but also involves more stakeholders like client and core protocol dev teams

**laurip** 04:56
hi all.
reading the new PSE roadmap. pretty cool stuff!
It's interesting to see "private reads" in the list. Most projects/entities ignore this aspect completely and are "ok" with their wallet leaking everything.
Unfortunately, it also seems this is quite far from being actually implemented.

**drewf.eth** 11:46
Sorry, I missed this response before. Clearly broadcasting txns is more valuable for more users, but is there a reason why attestation/IL broadcast is out of reach? There's the latency constraint and requirement of a CL client RPC exposed, but as far as privacy challenges go, these seem rather small.
As you build private broadcast for transactions, measuring e2e latency in the 1s range for p95 would make attestation broadcast a no-brainer IMO.


### 2025-10-03

**0xalizk** 11:59
> is there a reason why attestation/IL broadcast is out of reach?

I don't know tbh, we would have to integrate tor/mixnet into a CL and see. But would be a worthy endeavour I agree. 
For the immediate term we are focused on `eth_sendRawTransaction` through Tor for both local nodes and wallets.


### 2025-10-09

**joakimeq** 08:34
gm

**joakimeq** 08:37
this is Joakim from Equilibrium Labs. We've been core proponents of privacy tech since our inception and contributed to ZCash during the first era of Zcash Community Grants. Would there be a similar opportunity here for non EF entities to contribute to Ethereum-related privacy intitatives?


### 2025-10-10

**aguzmant** 17:40
Pleasure <@1047790885577949224> ! In what way are you thinking?

**aguzmant** 17:41
But in general yes! Contributing is permissionless so I'd say just pick an area and run ahead 🙂 
if what you're asking is EF-specific involvement, we will keep pushing public roadmaps of what we're seeing as priority/where we're working on and perhaps in the future both publish wishlists and RFPs (request for proposals) for grants


### 2025-10-11

**0xkingpanther.** 03:03
GM everyone,  [ quick darkpool product intro ] 

We are working on Xythum Labs, we're solving the privacy trilemma balancing offchain and onchain privacy, DeFi composability, and compliance. users get fully shielded private asset management through threshold-encrypted UTXOs, (with Notes for internal balances and Memos for programmable transfers like atomic swaps), all while connecting to public DeFi via composable adaptors that verify proofs and execute callbacks atomically. We've got a decentralized solver network planned to handle private settlements with recursive ZK proofs, keeping things liquid and MEV-resistant. For compliance, weighted threshold encryption on the ciphertexts lets users decrypt their own notes solo, but requires a t-of-n quorum for any authorized access via onchain proposals.

For offchain privacy, we are implementing a Sphinx-style mixnet of relayers to hide IP metadata and sponsor fees privately, alongside PIR-based queries with OPRF for wallets (stateless) to detect memos without exposing viewing keys or patterns.

**0xkingpanther.** 03:05
PSE roadmap post lined up perfectly with our stack, especially the private writes and reads tracks.

 Would anyone from the PSE team be up for a 10 - 30 minute intro call to dive i? I can share the full spec and demo an adaptor flow.


### 2025-10-16

**joakimeq** 11:32
well feels like past years and even the origins of privacy on-chain has mostly been disparate passion fueled projects, or purely privacy focused L1s, but now we have the opportunity to bring a lot of ambition under one umberella, with a neutral organiaztion like EF guiding / showing possible paths forward

so just excited about that


### 2025-10-24

**aguzmant** 01:59
Hey sorry the delay, would love to chat. I'm typicallyfaster on Signal (@andyguzmaneth.11) so lets chat over there to coordinate a call

**rai7301** 05:42
Hi I'm interested in Plasma Fold, it sounds promising and interesting, I have a similar idea for private L2 before,  I'd like to know more about its privacy features (which is to be implemented on the road map) and get involved in it


### 2025-10-27

**akhilnanavati** 19:34
Hey everyone, few hours left, if you have not voted, please do vote for us in Gitcoin Grants Privacy Round.

We are building BeYou, a privacy preserving anonymous social platform that enables anonymous communication, feedback, and voting within verified communities.

It would be really helpful if you could vote for us in the Gitcoin Grants Privacy round. It takes no money but only 2 minutes to vote.

Project Link - https://gitcoin.privote.live/rounds/0/0xdf4783f7f8ce1443cdddb800d130c238748baf3799a47e2e9c54d8df7e290740

BeYou Links
BeYou - https://beyouu.vercel.app/
BeYou Github - https://github.com/Akhil-2310/zksignals
BeYou Presentation - https://www.canva.com/design/DAGz_nFHX1I/3azXrsB-S72120dFjerj3g/edit
BeYou Video - https://youtu.be/l-CAGo-4Qa4

**akhilnanavati** 19:35
<@730514705809932409> <@615886828582469635>


### 2025-10-29

**badcryptobitch_97241** 17:20
👋


### 2025-10-30

**greystroke** 01:45
https://x.com/yrschrade/status/1983273836326834233?t=DrthloUzdwJJXxsEepdqHA&s=19

**greystroke** 01:46
Tldr; relying on hardware TEEs for privacy and security will never be secure.

**greystroke** 22:16
https://x.com/fede_intern/status/1983409180477165953?t=LzndP7331125BSdjCpxCEg&s=19

**greystroke** 22:16
Really bad take by Hasu here.  Fede's is right.  If buildernet & flashblocks TEE sequencers secure based on the silly theory that no one can get physical access to them in their data center,  it literally a completely trust based model now of security.


### 2025-10-31

**aguzmant** 22:34
I see TEEs good to be used as in defense in depth, currently wouldn't use them as-is for strong privacy needs (or trust in computation)

**aguzmant** 22:35
Did you check the project page? The team will be shipping something cool by end of year and publish 2-3 papers and blog posts https://pse.dev/projects/plasma-fold

**aguzmant** 22:35
Post quantum and private


### 2025-11-01

**rai7301** 04:55
Yes I did, sounds cool, I'd like to contribute, I built Raven: anonymous message broadcasting protocol for P2P networks and did security audits including ZKOpru, EY's Night Fall, Linea and ZKEmail


### 2025-11-04

**weikeng** 02:52
I was reading the privacy roadmap and have a simple question: can I say that Plasma Fold + Kohaku = Zcash on Ethereum?

(I also want to note that a significant limitation of Zcash is that it only supports one single token and there hasn't been too much progress on multi-token... but it seems to be obvious for Ethereum to go multi-token)


### 2025-11-06

**aguzmant** 02:59
Yes def multitoken, in my mind the 80/20 play here is to support private transfers of ETH + ERC20 with subcent cost and other harder-to-measure but desired properties

**aguzmant** 03:00
Lets say Plasma Fold (will be renamed to Plasma Blind) is just one bet into the expanding design space on here.

From my POV Kohaku helps two parts: i) showcase how to integrate all these protocols with (hopefully) great UX (ala Zashi) and ii) lowering the cost of integration for devs (devex)

**aguzmant** 03:01
For I've seen: mixers, shielded pools, encrypted tokens, tee-based, folding-based, mpc-based, full zk-based... so many exploding design space


### 2025-11-08

**weikeng** 05:14
I remember one thing important in the design is to have hardware wallet support. I think Zcash has been designed in a way that the hardware wallet only needs to sign something, and the rest of the proof generation could be done on the desktop, which doesn't know the signing key.

**weikeng** 05:14
I mean, nowadays, to securely hold a key, you either get an iPhone or get a hardware wallet...


### 2025-11-23

**greystroke** 17:57
One of my favorite talks from Devconnect and one everyone should listen to about the importance of privacy and censorship resistance at the base layer. 
https://youtu.be/GQML0c1_4Gs?si=rqSbzt6klEVrCDmY


### 2025-12-01

**protogit** 17:07
Hi Andy, it looks like only railgun and privacy pools have been whitelisted for inclusion in kohaku.  What needs to happen to move the issue allowing tornado cash contribution to move forward? https://github.com/ethereum/kohaku/issues/10


### 2026-01-19

**0xedwen** 17:54
hey everyone, we are building composable private accounts for EVM, and we're looking for early users to test it, break things, and share honest feedback. if this sounds something of interest, here's a short intro: https://platus.xyz/blog/introduction-to-private-accounts


### 2026-01-20

**sky.cactus** 04:28
Platus


### 2026-01-26

**aguzmant** 23:06
Ohh sorry, lond delayed response! 

Dm me please 
@andyguzmaneth.11 on Signal and @andyguzmaneth on Telegram


### 2026-02-04

**mempirate** 10:41
Hi all, wanted to share a design for private API credits based on Privacy Pass, specifically applicable to private RPC requests and chain reads. Would love to get some feedback!

https://x.com/mempirate/status/2018706466845184483


### 2026-02-24

**mateusnob** 16:39
Hello everyone, I'm a Brazilian researcher in decentralized identity. I'm looking for privacy solutions for on-chain transactions. However, the transactions must be auditable by a third party (regulatory body). Could you please give some examples (e.g. Zama's fhevm)? 

BRs.


### 2026-03-01

**darkartistry6209** 10:42
I was using VSCodium and i realize there are no circom snippet libraries. So i published one.
Here is the open source code for contributions: https://github.com/DarkArtistry/vscode-circom
[attachment: image.png]
[attachment: image.png]


### 2026-03-05

**darkartistry6209** 02:17
upgraded the circom syntax extension to have "Go To Definitions" Feature 🙂


### 2026-03-06

**darkartistry6209** 02:00
is there a open source code to generate poseidonhash2 smart contracts ?


### 2026-03-10

**greystroke** 18:34
https://www.theblock.co/post/392937/roman-storm-tornado-cash-retrial


### 2026-03-22


### 2026-03-30

**modulozero** 19:34
hey folks, quick share of what we’ve been building: https://x.com/staycloakedxyz/status/2037995920898335148

Cloaked is a self-custodial wallet built on stealth addresses. This enables untraceable sends via a privacypools.com integrations, with swaps coming next.

We run a coordinating server (balance aggregation + tx relay), so there’s some trust in Cloaked, but users always control funds and can exit anytime via recovery.clkd.xyz. 

Would love thoughts/feedback. You can sign up in seconds at: https://app.clkd.xyz


### 2026-04-02

**exploittheexploit** 06:23
I have Pisseidon384 ready to go. <:crazycry:932693133546889216> 

Do not trust any algorithm that given to you by these people, they are NOT cryptographers!


### 2026-04-16

**julienbxl** 15:48
Hello I made Groth16 BN254 CUDA prover faster than ICICLE SNARK : https://github.com/Julienbxl/Zyklop


### 2026-04-23

**jayee64** 07:10
Hello! Who can I talk to regarding pse incubation programs?

**kokomi_batako** 09:08
You might want to join the PSE Discord.

**nixo.eth** 10:28
<https://discord.com/invite/sF5CT5rzrR> (batako's message with the actual invite got flagged by the automod)


### 2026-04-24

**jayee64** 05:17
Thanks for this guys--for some reason their website directly linked to this channel and group

**jayee64** 05:18
I joined the PSE discord but can't type in any of the channels and there's no verify or validate system so I can't figure it out

**jayee64** 05:19
It's like it's on read-only

**jayee64** 05:20
None of the channels in PSE have any update since last year

**kokomi_batako** 10:42
I was wondering the same thing.
I’ll wait patiently.


### 2026-04-27

**jayee64** 06:16
Hi. You also can't chat in the pse discord?

**kokomi_batako** 06:30
Yes‼︎


### 2026-04-28

**jayee64** 00:21
And you can't type?

**kokomi_batako** 10:23
Yes

**jayee64** 10:40
Man...who do we talk to to fix that?


### 2026-05-04

**kokomi_batako** 07:24
I'm stuck on the 'Introduce yourself' step .
I can't post in the channel, so I can't complete the setup. You too?


### 2026-05-05

**kokomi_batako** 12:47
Since I’m currently unable to post in the PSE Discord, could you let me know the best place to ask PSE related questions?

I’d really appreciate any guidance, thanks!


### 2026-05-13

**zeroconsensus_08956** 06:26
hi, posting this link for the community review , here the part of Ondo Zero Protocol implementation , ZKP with quantum computation resistance 
https://github.com/oleggl88-afk/OndoZeroVideo-devDebug/tree/main/mobile/spectral-core , interesting to get experts opinion. We are thinking to integrate Ondo Zero handshake algo based on the spectral response into TLNNotary


### 2026-05-14

**mitsu0925** 06:13
OndoZeroVideo-devDebug/mobile/spectral-c...

**johnguilding** 16:13
Hey, the Private Transfers Engineering team in PSE conducted some user research amongst teams working in the private transfers space a few months back. 

We covered 3 lines of questioning:

1. What technical problems they were facing
2. What core protocol changes they would like to see
3. What non-technical problems they were facing

There was appetite for core protocol changes for privacy amongst these teams. Please take a read of the article, but to summarise here:

* Precompiles for ZK efficiency
* State-tree improvements
* Native shielded pool
* Protocol features that many privacy protocols can share
* Better primitives for storage proofs
* Native account abstraction
* Encrypted data types
* zkWormhole support
* Shorter block times and finality
* Deliberate stances of where not to change the protocol

https://x.com/PrivacyEthereum/status/2054938521366888814


### 2026-05-15

**dollar1usdprotocol** 01:23
Please I need to support team

**sky.cactus** 04:00
What does shorter block times and finality have to do with privacy?

**sky.cactus** 04:53
Looks like the blog post itself calls this out as not a privacy issue.

**johnguilding** 13:16
Exactly more of an improvement for payments and UX


### 2026-05-18

**droodotfoo** 14:49
Working on ERC-8262: ZK Compliance Oracles would appreciate any feedback! https://ethereum-magicians.org/t/erc-8262-zero-knowledge-compliance-oracle/28543
https://github.com/ethereum/ERCs/pull/1747

We intend to use this in xochi.fi, an intents dark pool that uses stealth address/aztec shielded notes for privacy. To be solarpunk-clear you don't have to KYC on the platform at all to get benefits of privacy for you and your agents, it only provides more features/better rates.


### 2026-05-22

**tekkac** 08:38
Recognize the protocols?
https://x.com/tek_kac/status/2056746217087123503
Any tricks to simplify gas costs?


### 2026-06-03

**frozenfire.eth** 17:46
Is the MACI project still alive at all, or did it die with the PSE shuffling?

**frozenfire.eth** 18:08
<@826805064836055040> are you able to speak to this? I see you as a contributor on the maci repo

**johnguilding** 18:49
Hey, yes maci is officially in maintenance! We’ll be announcing something publicly soonish


### 2026-06-05

**kevanvi** 16:22
Does anyone have a cleaner explanation to the bug seen by AI?


### 2026-06-09

**alfanew** 17:04
Hi, I believe I have identified a potentially critical security vulnerability affecting Semaphore v4, with possible downstream impact on projects integrating it.

I would like to disclose it responsibly and privately. Could a Semaphore/PSE security maintainer contact me or provide the appropriate secure disclosure channel? I will not share any technical details publicly.

**greystroke** 23:48
https://ethereum.org/bug-bounty/

**greystroke** 23:49
Discord is not the place to disclose. Submit via the official Ethereum foundation bug bounty page.

**greystroke** 23:52
If it not in scope of the ef bug bounty, try their telegram channel in support subchannel. https://t.me/semaphore_community


### 2026-06-11

**shariqnaiyer** 16:39
<@&595685821026271242>


### 2026-06-13

**snoshkar** 01:58
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-06-20

**altroz2146** 16:33
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-06-26

**bigstephxx** 05:24
Hello

**greystroke** 13:42
https://x.com/i/status/2070202781458403789


### 2026-06-27

**sky.cactus** 17:41
<@&595685821026271242> Some spam (multiple channels)


### 2026-06-28

**hamanasu_ruka** 17:02
Oh hey maybe this is the right place to talk about ethereum-privacy projects on Github like `tor-js`? I'd like to help get hidden services working in it.

**hamanasu_ruka** 17:08
I feel like criminal liability for open source developers has been obviously in the works since PGP, moreso since Bittorrent

**hamanasu_ruka** 17:08
The US relaxing export controls on cryptographic software was a practical move, not any kind of moral shift

**hamanasu_ruka** 17:09
Just like the legalization of drugs, gambling, and even the repeal of prohibition has always been solely about tax revenue and never an acknowledgement that the government had no right to regulate those things in the first place

**hamanasu_ruka** 17:12
And of course Bitcoin has done as well as it has because Wall Street decided to get into the game. Meanwhile people get prosecuted for trading outside the regulated system.

**hamanasu_ruka** 17:13
For cash at least: it's always the choke points they go after.

**greystroke** 17:18
Unfortunately DOJ is trying to weaken the liability protections in the clarity act negotiations

**hamanasu_ruka** 17:22
My dad has been saying for as long as I can remember that eventually all interesting software development would have to be anonymous, and any software that wasn't corpo-controlled would be illegal.

**hamanasu_ruka** 17:34
The US will not only weaken protections for its own developers but force those changes onto other countries through trade agreements. And that's a bipartisan practice.

**hamanasu_ruka** 17:35
The parties just use slightly different justifications because of the slight differences in their particular billionaire donors


### 2026-06-29

**badcryptobitch_97241** 20:05
We recently launched Stoffel https://x.com/StoffelMPC/status/2069457347592794576

**badcryptobitch_97241** 20:05
Here's the Github repo: https://github.com/Stoffel-Labs/stoffel

**badcryptobitch_97241** 20:05
If anyone here is looking for private computation, check it out

**badcryptobitch_97241** 20:06
We are working on a Solidity SDK as well (wasn't ready before cutting 0.1.0 so we have more time to refine it)

**hamanasu_ruka** 20:59
Do you have a doc on the cryptography design somewhere?

**hamanasu_ruka** 20:59
So far I've seen the phrase "secure multiparty computation" many times in the docs but nothing about how that's actually realized.

**badcryptobitch_97241** 21:06
It's in the MPC Backend section

**badcryptobitch_97241** 21:06
docs.stoffelmpc.com

**hamanasu_ruka** 21:19
So many Claude-isms in these docs

**badcryptobitch_97241** 21:29
Yeah, I'm passing through them because it's a mishmash of different models when we were still building

**badcryptobitch_97241** 22:23
<@1285003440220803092> I've pushed an update

**badcryptobitch_97241** 22:24
Didn't get rid of the Claude-isms and didn't update the introduction section but the rest of the docs are better than they were last weekk


### 2026-06-30

**lauramarshalll8939** 18:09
<@&1126618846711795912>
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-07-04

**paulw734** 17:07
<@&1126618846711795912>
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-07-12

**selenasainpro38** 12:30
<@&1126618846711795912>
[attachment: image.jpg]


### 2026-07-16

**mateusnob** 17:34
Hi all! Can you help to find more about this?
[attachment: image.png]


### 2026-07-17

**abcoathup** 00:16
EthSystems carries on from EF IPTF 
Website: https://ethsystems.org/
GitHub: https://github.com/ethsystems
Blog: https://ethsystems.org/blog/ (includes IPTF posts)

If you have questions, you could reach out to the team.


### 2026-07-24

**tmiychao** 16:00
https://github.com/taxmeifyoucan/filters

This is just an experiment I wanted to share, built a prototype of an idea I had for a while. It's local block filters, basically you can connect to any RPC and instead of asking for your wallet address, you download the whole block, process it locally to build a filter - a structure like 100x smaller than block itself that still lets you easily find your transactions. It has certain limitations but I believe it's an interesting concept that can be explored and maybe implemented further


### 2026-08-02

**mzf11125** 17:29
Hey everyone, I just opened a ERC for Confidential Agent Policy Verdicts.

It allows an agent to prove its action was checked against a policy without revealing what the policy says. An off-chain engine runs the check inside a zkVM and outputs a verifiable verdict to an on-chain Guard contract. It builds on ERC-7812 (commitments) and ERC-8004 (agent identity), and the reference implementation is partially working end-to-end.

I'm curious to hear your thoughts on interoperability and the trade-offs of off-chain zkVM evaluation.

Repo: https://github.com/zexoverz/confidential-agent-policy-verdicts

PR: https://github.com/ethereum/ERCs/pull/1919

Ethereum Magicians: https://ethereum-magicians.org/t/erc-8354-confidential-agent-policy-verdicts/29088/


### 2026-08-11

**dirkjaeckel** 13:41
Is this the right place to ask about problems with kohaku-extension? I can shield funds, but not withdraw with railgun. I used the current main branch of the kohaku-extension.

**sky.cactus** 14:41
No, not the right place, but I'm not sure where the right place is.  🤔


### 2026-08-25

**greystroke** 23:29
https://x.com/rstormsf/status/2092378867784974437


### 2026-09-28

**silentswap_bd** 19:17
Hi everyone! 

I'm reaching out from the SilentSwap team. Our founder, is looking to connect with researchers and engineers focused on execution privacy and zero-knowledge tooling.

We’ve been working with a hybrid ZK/TEE architecture for non-custodial privacy routing and real-time sanctions screening. 

We’d love to discuss technical design patterns, ZK proof efficiency, and potential R&D synergies with the PSE team. What is the best channel or way to connect with researchers here?

Thank you


### 2026-10-03

**j3st3r.sol** 13:47
Question for privacy folks building on Privacy Pools: we've been using the processooor field as an adapter hook. A withdrawal is spent by a small contract (bound in the proof context) that e.g. pays an ENS-resolved zk.money deposit address, or funds a zkAPI note from a fresh browser-held key, so the zkAPI vault deposit has no wallet history.

Two open questions:
1. Is there interest in a standard adapter interface (recipient / minOut / deadline / fee in the withdrawal data) so wallets like Kohaku could support "spend via adapter" generically?
2. zkAPI deposits carry a Merkle path to the next leaf, so they race. Has anyone seen a cleaner pattern than client-side rebuild + resend?

Code (MIT): https://github.com/zipcoincash/zipcoin/tree/main/contracts · https://github.com/zipcoincash/zipcoin-chat


### 2026-10-05

**stevenexus._49168** 15:52
hi — i built a semaphore-style membership proof that's hash-only
(sha-256 in a risc0 guest, no pairings) so it stays valid after
quantum computers. it's running on a small testnet, ~33 s to prove
on a laptop, <1 s to verify.

two design points i'd value a view on from people who've run
semaphore in the real world:

1. nullifier scope: mine is H(secret ‖ receiver ‖ day_bucket), so a
   member can post about once per day per receiver without being
   linkable across days. i accept ±1 bucket for clock skew, which
   means up to 3 posts around midnight. is there a known better
   shape?
2. small sets: registration is free today, so the set is only as
   honest as its sybils. i'm planning an escrow at the next genesis.
   did semaphore groups find anything cheaper that actually worked?

code: github.com/TET-Network-Foundation/TET-OS
(tet-core/src/tmail/anon.rs, methods/guest). happy to be told i've
reinvented something badly.


## Thread: OndoZeroVideo-devDebug_mobile_spectral-c...


### 2026-05-14

**mitsu0925** 06:13
FYI <@730514705809932409>

