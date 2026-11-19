# #kzg-ceremony

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2022-05-17

**bridge-bot** 02:58
<glamperd> > <glamperd>  The main mitigation for this is to have contributors' attestations saved somewhere that's timestamped and immutable. Say, an on-chain notarising contract? (re @frozenfire89: Or, swap out the entire transcript mid-way through with an entirely-contrived one.)

**bridge-bot** 03:10
<frozenfire89> > <frozenfire89>  Perhaps we could use a semi-independent third party's cost-free infrastructure, such as Snapshot (re @glamperd: The main mitigation for this is to have contributors' attestations saved somewhere that's timestamped and immutable. Say, an on-chain notarising contract?)

**bridge-bot** 03:13
<frozenfire89> Posting the web3.storage-backed prior Telegram logs here, for anyone in the Discord: https://bafybeicusqb3otp6ojvjhnbn4nevosb3blj3wafefmb4zuzj565vyhrqoy.ipfs.dweb.link/messages.html

**bridge-bot** 03:21
<glamperd> > <glamperd>  The computation part is a subset of the full Groth16 PPoT. The main consideration to my mind is the output data structure. With snarkjs, we get a file format that's widely used, has the transcript baked in, and anyone can run the verification command with readily available software. The drawback is it's Groth16. We can live with that to get started. I think it'd be good if we could work with iden3 to get a KZG release of snarkjs. (re @trent_vanepps: when i spoke with @glamperd last week he said that kev's work deviated from the ppot construction, i think he said something like "snark-js bindings would be different" which would result in more work to get both approaches to parity (geoff please correct me if i'm wrong!))

**bridge-bot** 03:22
<glamperd> > <glamperd>  It has little impact on the stuff I'm working on. (re @trent_vanepps: ok, so should geoff stop the work until we have it in circom? or can they happen in parallel)

**bridge-bot** 17:49
<Barrywhitehat> > <Barrywhitehat>  Sounds good. Seems like after we schedual our audit next priority is to get jordi to implment this. He already commited to doing it just got to get him the proposal and have him prioritize that. (re @glamperd: The computation part is a subset of the full Groth16 PPoT. The main consideration to my mind is the output data structure. With snarkjs, we get a file format that's widely used, has the transcript baked in, and anyone can run the verification command with readily available software. The drawback is it's Groth16. We can live with that to get started. I think it'd be good if we could work with iden3 to get a KZG release of snarkjs.)


### 2022-05-19

**bridge-bot** 18:08
<trent_vanepps> > <trent_vanepps>  is there someone in your PSE crew that would be a good fit/ is interested in taking #3 on? (re @Barrywhitehat: My takeaways are 

1. Lets schadual the audit with gorth16 power of tau as an indication of how much work it will be , but we have not decided to use that. 
2. Lets find a way to review Kev's (https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/Bk6sERCH9) proposal and see if that is better for our needs rather than the groth16 based one 
3. Lets try and find someone to take the lead on "Anaysis of trusted setup attack vectors" as their full time focus)

**bridge-bot** 18:11
<trent_vanepps> > <trent_vanepps>  thanks for doing this! does take a minute to load for anyone looking at the chat history (re @frozenfire89: Backed up this chat for posterity: https://cloudflare-ipfs.com/ipfs/QmU2ortSxG75RUu2v9AvyuHcqoJWFnJDtDS6TWrNUh5zS9/messages.html)

**bridge-bot** 18:13
<Barrywhitehat> > <Barrywhitehat>  I don't think we have anyone. We would probably just try and hire somoene for this. You have any one on your side ? (re @trent_vanepps: is there someone in your PSE crew that would be a good fit/ is interested in taking #3 on?)

**bridge-bot** 18:14
<trent_vanepps> > <trent_vanepps>  by hire you mean put out an RFP for a report, yes? (re @Barrywhitehat: I don't think we have anyone. We would probably just try and hire somoene for this. You have any one on your side ?)

**bridge-bot** 18:16
<Barrywhitehat> I would try and get someone internally for this because there is room for them to do more trusted setup stuff and having an expectation of future work would be nice for that.

**bridge-bot** 18:20
<frozenfire89> What sort of person would we be looking for, for this? Technical writer? Research cryptographer?

**bridge-bot** 18:21
<frozenfire89> > <frozenfire89>  Yeah, the speed it'll load is going to depend on the peerings of the gateway (re @trent_vanepps: thanks for doing this! does take a minute to load for anyone looking at the chat history)

**bridge-bot** 18:46
<trent_vanepps> > <trent_vanepps>  what's the best link to point to for groth-16 powers of Tau? or do we assume any potential auditors will understand the reference (re @Barrywhitehat: My takeaways are 

1. Lets schadual the audit with gorth16 power of tau as an indication of how much work it will be , but we have not decided to use that. 
2. Lets find a way to review Kev's (https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/Bk6sERCH9) proposal and see if that is better for our needs rather than the groth16 based one 
3. Lets try and find someone to take the lead on "Anaysis of trusted setup attack vectors" as their full time focus)

**bridge-bot** 18:53
<Barrywhitehat> > <Barrywhitehat>  https://github.com/weijiekoh/perpetualpowersoftau/blob/master/snarkjs_instructions.md (re @trent_vanepps: what's the best link to point to for groth-16 powers of Tau? or do we assume any potential auditors will understand the reference)

**bridge-bot** 18:53
<Barrywhitehat> This is insturctions how to participant

**bridge-bot** 18:53
<Barrywhitehat> from that they should be able to find the code requried to be audited

**bridge-bot** 18:53
<Barrywhitehat> @glamperd do you have a better idea here ?

**bridge-bot** 22:26
<glamperd> > <glamperd>  Maybe this: https://github.com/iden3/snarkjs (re @Barrywhitehat: @glamperd do you have a better idea here ?)

**bridge-bot** 22:27
<glamperd> It's a similar set of instructions, plus it's the software we're currently implementing.


### 2022-05-20

**bridge-bot** 05:32
<Barrywhitehat> Right but its not all of snarkjs its just a few peice of it. I would want to zoom in on these peice for hte audit

**bridge-bot** 05:34
<glamperd> > <glamperd>  Yes, just `powersoftau contribute` and `verify` (re @Barrywhitehat: Right but its not all of snarkjs its just a few peice of it. I would want to zoom in on these peice for hte audit)

**bridge-bot** 05:35
<Barrywhitehat> Can you give lines to these ?

**bridge-bot** 05:35
<Barrywhitehat> That shoul d be enough for our scope :)

**bridge-bot** 05:54
<glamperd> Each command has a corresponding source: i.e. src/powersoftau_contribute.js, and src/powersoftau_verify.js

**bridge-bot** 12:38
<CarlBeek> is jordi on tg? if so, can someone drop me his handle

**bridge-bot** 12:44
<zk_th> > <zk_th>  @jordibaylina (re @CarlBeek: is jordi on tg? if so, can someone drop me his handle)

**bridge-bot** 12:44
<CarlBeek> thanks


### 2022-05-22

**mariusvanderwijden** 20:53
Hey all, do you have a spec already for the ceremony? I would like to hack on a (golang, non-browser) client during ethprague in three weeks


### 2022-05-23

**bridge-bot** 06:57
<CarlBeek> that’s awesome! i recon the ceremony is a great hackathon project. the alpha version of the specs will be out by ethprague


### 2022-05-28

**bridge-bot** 12:38
<kobigurk> Caulk needs high powers in both source groups - wonder if this setup would be used with caulk eventually and should add higher G2 powers?

**bridge-bot** 14:48
<trent_vanepps> > <trent_vanepps>  link to caulk? (re @kobigurk: Caulk needs high powers in both source groups - wonder if this setup would be used with caulk eventually and should add higher G2 powers?)

**bridge-bot** 14:51
<kobigurk> https://eprint.kobi.one/2022/621


### 2022-05-31

**frozenfire.eth** 15:13
<@360491619402776577> Regarding letting full nodes act as KZG setup ceremony contributors, that would be beneficial in the sense of having +1 setup clients.

It would be extra beneficial if the nodes could publicly commit (maybe in a block they produce?) to their contribution transcript, and later publicly verify that their transcript is part of the final setup.

**frozenfire.eth** 15:14
But, my understanding of trusted setups is that it's more important to have many different, fully independent implementations of the contribution client, than to have many contributions.

**mariusvanderwijden** 15:18
Can we aggregate contributions together before adding them to the setup?
E.g. I want to aggregate all of my friends contributions into one that I am going to use for the ceremony, so I am only taking up one slot in the public ceremony but have multiple more contributions (that trust me to some extend)

**frozenfire.eth** 15:20
I imagine that you could produce an MPC scheme for generating the contribution, where each party has a share of the contribution secret.

**frozenfire.eth** 15:21
If I recall correctly, it's just a series of finite field ECMUL operations over a list of EC points

**trent_vanepps** 15:21
wouldn't these register as a single contribution in the transcript tho?

**mariusvanderwijden** 15:21
Thats what I mean, doing so would keep the transcript short

**frozenfire.eth** 15:21
Yes, that's not necessarily bad. What matters is the complexity and cost of obtaining the entirety of the toxic waste from all contributions.

**mariusvanderwijden** 15:21
But allow more contributions to be part of the ceremony

**frozenfire.eth** 15:22
If even a single person's toxic waste is destroyed and unknown, the whole setup is secure.

**frozenfire.eth** 15:23
What we're trying to do is increase both the likelihood that such a thing will end up being true (e.g. no universal setup client which has a compromised dependency), and create a subset of contributions which are highly transparent, such that in the future anyone could verify the likelihood that the ceremony is secure without a high degree of trust.

**carlbeek** 15:24
each additional contribution only adds 144 bytes to the transcript tho

**frozenfire.eth** 15:24
Iirc, there is a bottleneck at the coordinator, which has to process contributions consecutively, and update the ceremony files for the next guy

**frozenfire.eth** 15:25
So if we can essentially shard contributions, that would increase the number of contributors and the security of contributions

**mariusvanderwijden** 15:25
I thought transcript size was not the issue but bandwith and latency?

**frozenfire.eth** 15:25
Transcript size matters in that we want each contributor to verify the transcript thusfar, ideally.

**carlbeek** 15:26
coordinator's work isn't too bad, just verification and sending it out to the next participant. the sequentian nature of waiting for participants is the issue

**frozenfire.eth** 15:26
The coordinator can pick and choose contributions, so we want some set of entities to hold the coordinator to account for how they're processing the ceremony

**frozenfire.eth** 15:27
Verification is expensive to execute

**carlbeek** 15:27
eh, verification is 2 ec-muls & 2 additions per contribution so not much work

**bridge-bot** 15:27
<kevaundray> > <kevaundray>  In terms of security, I think this is the same as you contributing yourself. Because as a verifier, I cannot check that your friends did indeed contribute to the contribution that you put forward, unless it is also included in the transcript/chain of updates (re @kzg_ceremony_bot: <MariusVanDerWijden> Can we aggregate contributions together before adding them to the setup?
E.g. I want to aggregate all of my friends contributions into one that I am going to use for the ceremony, so I am only taking up one slot in the public ceremony but have multiple more contributions (that trust me to some extend))

**frozenfire.eth** 15:29
It's not a great deal of work, but it grows. If we're wanting a large number of people to contribute, then the time it takes to verify each contribution adds latency between subsequent contributions.

**carlbeek** 15:29
yes and no, because aggregated contributions can be verified out of (the verifiers) band

**frozenfire.eth** 15:30
I believe that there are proof-of-MPC-execution protocols that could be used to verify the aggregated contribution

**mariusvanderwijden** 15:30
Yeah but my friends can check that their contribution was included if I have my own transcript and publish it to them

**frozenfire.eth** 15:31
Unless there is a proof of execution your friends cannot know if their share of the secret is included, sfaik

**bridge-bot** 15:31
<kevaundray> > <kevaundray>  But as someone in the future, I only see Marius single contribution, I don't see the proof that the friends were also a part of Marius's contribution. (re @kzg_ceremony_bot: <carlbeek> [reply]: yes and no, because aggregated contributions can be verified out of (the verifiers) band)

**carlbeek** 15:31
if, for example, we have 2000 contributors. verification of all the contributors will take ~12% of the total verification time.

**bridge-bot** 15:32
<kevaundray> Unless Marius is also publishing the chain of updates for his friends, which I believe is similar to what Plumo does

**mariusvanderwijden** 15:32
Yes sure, but that doesn't matter to my friends, as they know that their contribution was part of it

**frozenfire.eth** 15:32
I don't strongly disagree - I'm just highlighting that it's a factor to consider, if we want high contribution throughput

**frozenfire.eth** 15:33
There needs to be a way for your friends to cry foul, and be taken seriously, if either you or the coordinator exclude their contribution.

**carlbeek** 15:34
what is the trust model you are imagining here <@360491619402776577>? are you wanting to do this in MPC with your friends? or just adding on top of each others' work

**frozenfire.eth** 15:34
That fraud proof mechanism (and the incentives around it) are what's been lacking from historical setups

**bridge-bot** 15:34
<kevaundray> > <kevaundray>  It would matter to people trying to verify the integrity of the ceremony, after the fact. It could be possible that you and all of your friends are colluding and are not discarding your toxic waste (re @kzg_ceremony_bot: <MariusVanDerWijden> [reply]: Yes sure, but that doesn't matter to my friends, as they know that their contribution was part of it)

**carlbeek** 15:34
because it seems much easier for them to just become regular participants.

**frozenfire.eth** 15:35
All contributors would need to collude (even unknowingly) for the setup to not be secure

**mariusvanderwijden** 15:35
But that's the same as me not discarding my toxic waste

**frozenfire.eth** 15:35
Like, every single contributor across all contributions to the ceremony.

**bridge-bot** 15:35
<kevaundray> > <kevaundray>  yep exactly, in terms of security, it would be the same as you contributing yourself (re @kzg_ceremony_bot: <MariusVanDerWijden> [reply]: But that's the same as me not discarding my toxic waste)

**mariusvanderwijden** 15:37
The advantage of it would be that I could run my own setup for weeks beforehand with lots of people and only need to take one slot

**frozenfire.eth** 15:37
You would need to coordinate it between the time that the last contribution is published, and before the next one

**carlbeek** 15:37
yeah, you have to build on top of the previous contribution

**mariusvanderwijden** 15:38
That was my question in the beginning 😄

**mariusvanderwijden** 15:38
Ah maybe it wasn't in this thread

**mariusvanderwijden** 15:39
I am not super familiar with the ceremony yet, but if I collect group elements can I not just multiply them onto the last contribution?

**frozenfire.eth** 15:40
You need to multiply each point of the last contribution by your secret

**carlbeek** 15:41
* by incremental powers of your secret

**frozenfire.eth** 15:41
"Powers of tau" (tau being your secret)

**mariusvanderwijden** 15:41
Yeah but I could create that in my ceremony no?

**carlbeek** 15:46
ok, so you come up with a secret 'x'. the coordinator sends you what look like a random set of BLS points: {P, Q, R, ....}.

you multiply each point by the next power of your secret: {x.P, x^2.Q, x^3.R,...} and send that back to the coordinator. (along with some extra points as proof).

if you did something like MPC for your secret x with your friends, you'd have to perform the multiplication in MPC as well

**frozenfire.eth** 15:46
I think that you might be able to precompute the MPC and distribute it

**carlbeek** 15:47
i doubt there is a scheme that is more efficient that just having everyone contribute themselves as standards participants.

**frozenfire.eth** 15:47
There is some work being done on reusable garbled circuits. You might be able to garble a circuit securely beforehand, and distribute pieces of it to each participant to execute with their share of the key

**frozenfire.eth** 15:52
It's an interesting thought experiment, though. 🙂

**carlbeek** 15:53
strong agree, lots of fun ideas to play around with here

**frozenfire.eth** 15:54
What might be a better improvement is to have transcripts published in a single space, by participants with some sort of reputational stake (for anti-DoS), and every subsequent participant can provisionally generate a contribution based on pending contributions. The coordinator can then just pick some chain of pending contributions to include.

**mariusvanderwijden** 15:55
So you need the secret x as a scalar? Or can you do g^x . P

**carlbeek** 15:57
x has to be a scalar. g^x is a point as is P, so we don't have an efficient algorithm for multiplication between them (thank goodness)

**mariusvanderwijden** 15:58
I see

**mariusvanderwijden** 15:59
thanks!

**carlbeek** 15:59
np 👍

**bridge-bot** 15:59
<kevaundray> > <kevaundray>  I think in additive notation, this is (xG + P) which wouldn't work with the trusted setup (re @kzg_ceremony_bot: <MariusVanDerWijden> [reply]: So you need the secret x as a scalar? Or can you do g^x . P)

**mariusvanderwijden** 16:00
Yeah thats what I meant

**frozenfire.eth** 16:00
<@173416708277534720> has a reference implementation of the powers of tau logic here: https://github.com/barryWhiteHat/plonk_tutorial/blob/master/plonk/poly_commit.py

**carlbeek** 16:00
yeah, apologies, things got confusing between multiplicative and additive notation

**mariusvanderwijden** 17:03
QQ: (might be stupid) but can we mix in old powers of tau stuff (maybe as the common reference string) into our ceremony?

**carlbeek** 17:04
we can start with an existing ceremony provided it is over BLS12 381

**frozenfire.eth** 18:21
Trent had been collecting information on historical ceremonies. There's a Notion doc about it

**frozenfire.eth** 18:22
Looking at the ceremonies he found, they're over BLS12-377 and bn254

**bridge-bot** 18:24
<kevaundray> > <kevaundray>  The Filecoin ceremony used BLS12-381 (re @kzg_ceremony_bot: <FrozenFire> Looking at the ceremonies he found, they're over BLS12-377 and bn254)

**bridge-bot** 18:26
<Barrywhitehat> > <Barrywhitehat>  @CarlBeek you think this is feasible ? (re @kobigurk: Caulk needs high powers in both source groups - wonder if this setup would be used with caulk eventually and should add higher G2 powers?)

**bridge-bot** 18:27
<CarlBeek> how high are we talking

**bridge-bot** 18:28
<CarlBeek> currently my specs have 65 G2 points

**frozenfire.eth** 18:28
Yeah, I'm not actually sure why that didn't get listed in the doc I'm looking at. Filecoin's ceremony had 100M parameters, which I imagine should be plenty

**bridge-bot** 18:30
<dankrad> > <dankrad>  Please DO NOT overload the setup for other purposes. The design we are doing was very specifically crafted and minimized for data availability purposes (re @Barrywhitehat: @CarlBeek you think this is feasible ?)

**bridge-bot** 18:31
<dankrad> Note that the setup is tiny (2^15 G1 powers only) for a reason, in order to make the setup simple and enable a huge number of participants. Compromising this for another protocol, that is likely not going to profit from it anyway because it would need more G1 power, seems like a bad idea

**bridge-bot** 18:32
<Barrywhitehat> > <Barrywhitehat>  Makes sense :) (re @dankrad: Please DO NOT overload the setup for other purposes. The design we are doing was very specifically crafted and minimized for data availability purposes)

**bridge-bot** 18:32
<dankrad> There are plenty of general setups already for GP ZKPs, please use one of these. Some of them have full G2 powers anyway

**bridge-bot** 18:35
<Barrywhitehat> Sounds good. Thanks for fighting feature creep :)

**bridge-bot** 18:59
<kobigurk> Ugh yeah sorry for suggesting

**bridge-bot** 19:03
<Barrywhitehat> > <Barrywhitehat>  No worries, its good to explore ;) (re @kobigurk: Ugh yeah sorry for suggesting)

**bridge-bot** 19:03
<Barrywhitehat> I'm also very excited to use Caulk :D

**bridge-bot** 19:03
<kobigurk> Nah feature creep is bad, genuinely sorry for the distraction

**bridge-bot** 19:03
<kobigurk> > <kobigurk>  Same :) (re @Barrywhitehat: I'm also very excited to use Caulk :D)

**mariusvanderwijden** 19:27
This bridge chatter is really hard to read 😅 Can we not just use the lower parts of the existing ceremony if we need less powers?

**bridge-bot** 19:30
<dankrad> We could, but:

(1) We can increase security and trust by doing an Ethereum-specific setup. Likely none of the existing ones would fully meet the Ethereum community's standards. We can run our setup so that it strictly increases existing setup's security

(2) Doing our own setup allows us to explicitly cap the monomial degrees, which obviates the need for degree proofs. So the whole thing becomes more efficient and also simpler to design (degree proofs everywhere are a PITA)


### 2022-06-01

**sky.cactus** 04:10
Someone should make a bridge that doesn't suck.  For whatever reason, this particular bridge that is being used is incredibly simple and just does plain text bridging, which makes it hard to read.

**potuz** 09:15
For specs purposes, what's the actual definition of the type `G2Point` here? https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/beacon-chain.md#trusted-setup

**carlbeek** 09:18
It's a `Bytes96`

**carlbeek** 09:18
but you are correct that it is currently undefined in those specs

**carlbeek** 09:19
<@415109946682769408> is working on a PR for making 4844 executable and it is defined there https://github.com/ethereum/consensus-specs/pull/2901/files#diff-877e1e5724c308a7cf5e82e84db584165d680cbdac04a76b244fa28991b4d69eR51


### 2022-06-03

**bridge-bot** 01:06
<glamperd> I put together some notes on a proposal for contributor identification + anti-sybil here: https://pse-team.notion.site/Contributor-Identification-bd2824138a5f446785fdd70c60684176 TLDR: Use ETH address; enforce nonce >= 3; use ENS names if available.

**bridge-bot** 01:22
<trent_vanepps> > <trent_vanepps>  thanks for writing this up! (re @glamperd: I put together some notes on a proposal for contributor identification + anti-sybil here: https://pse-team.notion.site/Contributor-Identification-bd2824138a5f446785fdd70c60684176 TLDR: Use ETH address; enforce nonce >= 3; use ENS names if available.)

**bridge-bot** 03:55
<glamperd> Also: here's a proposal for queuing:  https://pse-team.notion.site/Queue-Strategy-c75120ae0c584e6f8db7738c9aaf963a

**albusdompeldorius** 06:47
Is the KZG-ceremony going to be a one-time thing, or are there plans of continuing the ceremony for future hard-forks? Just wondering in case someone missed the ceremony and still want to be 100% sure the waste is disposed by joining themselves.

**trent_vanepps** 15:34
currently, we're only planning to run one ceremony with as broad a participation as possible.


### 2022-06-07

**bridge-bot** 14:16
<trent_vanepps> we're looking to start a call this week or next week. it will run at least for the next few months, to give a synchronous space for people directly contributing to this project

to accommodate the relevant contributors, it would have to be around 11:30 UTC (21:30 AEST, 13:30 CET 7:30 EST), let's aim for Thursdays (every two weeks?)

first question - <@405860945018093609> do evenings work for you? another alternative is we focus on 2/3 timezones and then rotate

**bridge-bot** 14:20
<dannyryan> If and how to upgrade the ceremony at future hard forks is a bit of an open question — can you do so in way that facilitates applications being able to upgrade trustlessly?

Two options
1. some sort of versioning inside the EVM so past and present commitments are available
2. a proof of continunity of commitment to be given to individual applications to allow them to trustlessly migrate to new commitment (h/t @CarlBeek)

Both are worth considering a bit more in the coming months because extending the ceremony is certainly valuable

**bridge-bot** 14:21
<dankrad> can't we already support this using the versioned hashes?

**bridge-bot** 14:22
<dankrad> the updated ceremony would simply get a new version

**bridge-bot** 14:23
<trent_vanepps> i guess there's also the separate questions about the social / process infra about soliciting or accepting new contributions, running the coordinating server in perpetuity

**bridge-bot** 14:26
<CarlBeek> the idea would be to upgrade it every 5 years or so just to keep the list of contributors fresh. i think we can eat the process costs on that timescale


### 2022-06-08

**bridge-bot** 01:11
<dannyryan> > <dannyryan>  You need a way for software to trustlessly migrate

Or you need to make all historic commitments versions available simultaneously (re @dankrad: can't we already support this using the versioned hashes?)

**bridge-bot** 01:38
<glamperd> > <glamperd>  evenings are fine. 11:30UTC is good (re @trent_vanepps: we're looking to start a call this week or next week. it will run at least for the next few months, to give a synchronous space for people directly contributing to this project

to accommodate the relevant contributors, it would have to be around 11:30 UTC (21:30 AEST, 13:30 CET 7:30 EST), let's aim for Thursdays (every two weeks?)

first question - <@405860945018093609> do evenings work for you? another alternative is we focus on 2/3 timezones and then rotate)

**bridge-bot** 01:44
<trent_vanepps> > <trent_vanepps>  great! do you have availability this week at that time? or should we plan for next week (re @glamperd: evenings are fine. 11:30UTC is good)

**bridge-bot** 01:44
<glamperd> > <glamperd>  this week is ok (re @trent_vanepps: great! do you have availability this week at that time? or should we plan for next week)

**bridge-bot** 01:55
<trent_vanepps> added to the Protocol Call calendar

**bridge-bot** 01:56
<trent_vanepps> will add an agenda tomorrow

**mariusvanderwijden** 05:53
Whats the status on the coordinator? Is there a spec for that already?

**trent_vanepps** 19:34
bits and pieces, i think we will be reusing some of the architecture from previous ceremonies

**trent_vanepps** 20:04
A bit impromptu, but we're running the first KZG Ceremony call tomorrow 11:30 UTC to get everyone on the same page. Join if you are able to, this will probably be held every two weeks while as long as it's productive

Zoom: to be added here at meeting start
Agenda: https://github.com/ethereum/pm/issues/546
Ethereum Protocol Calls calendar subscription: https://calendar.google.com/calendar/u/1?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

**bridge-bot** 20:53
<kobigurk> Reading the spec for the first time, a few questions:

1. Maybe typo here and -1 should be on other side?

def witness_continuity_check(previous_ceremony: Ceremony, new_ceremony: Ceremony) -> bool:
    for previous_transcript, new_transcript in zip(previous_ceremony, new_ceremony):
        if previous_transcript.witness.running_products[:-1] != new_transcript.witness.running_products:
            return False
        if previous_transcript.witness.pot_pubkeys[:-1] != new_transcript.witness.pot_pubkeys:
            return False
    return True


2. I don’t see it mentioned participants validating the transcripts, subgroups or signing off on the hash of what they get. If that’s the case, there could be some nefarious attack where the coordinator adds a low order element, gives the transcript to the participant, gets the result and removes the low order element, getting some information about the private key on the way.

Is it supposed to be implicit?


### 2022-06-09

**sky.cactus** 01:49
~~When is "tomorrow" here?  In ~9 hours?~~ Appears so.

**bridge-bot** 03:55
<trent_vanepps> > <trent_vanepps>  I know you probably have my time zone written down somewhere 😉 (re @kzg_ceremony_bot: <Micah> [reply]: ~~When is "tomorrow" here?  In ~9 hours?~~ Appears so.)

**bridge-bot** 08:01
<CarlBeek> @kobigurk 
0. awesome that you’ve started taking a look, but note that thee specs are not complete yet. there is still a bunch of stuff that i need to add, but feedback is appreciated

1. i don’t think that’s a mistake. the new participants append to the list so we require that the lists are the same up to the last element.

2. aah, i hadn't thought about such an attack, i was hoping that we could get away without the participants verifying anything for speed reasons. (or at least have them verify it after their contribution). hmm, i'll need to rethink that strategy.

**bridge-bot** 08:27
<dankrad> can you be more precise about that aydin attack @kobigurk ? surely if coord adds an extra element that would be detected as the setup didn't have the right length

**bridge-bot** 09:08
<CarlBeek> and do we know any low order elements for bls?

**bridge-bot** 09:17
<kobigurk> *simplified version

*H = low order element

current state:
tau G, tau^2 G, tau^3 G

coordinator changes it to
tau G + H, tau^2 G, tau^3 G

contributor has secret x

contributes

x*tau G + x*H, x^2*tau^2 G, x^3*tau^3 G

since contributor doesn't verify correctness of transcript and subgroup checks (at least not yet written in the spec), they don't catch it

coordinator tries to remove x*H by iterating i=0...order i*H and checks for subgroup membership each time

gets x mod order of H as result

**bridge-bot** 10:26
<dankrad> but this would not ultimately produce a correct result

**bridge-bot** 10:28
<dankrad> hmm I guess it could work if it is done to another than the tau^1 element

**bridge-bot** 10:28
<dankrad> but yeah agree we need to add subgroup checks

**bridge-bot** 10:29
<kobigurk> > <kobigurk>  it would - you just remove the bad element by the coordinator (re @dankrad: but this would not ultimately produce a correct result)

**bridge-bot** 10:29
<CarlBeek> or we could have participants sign the hash of the input and output transcripts

**bridge-bot** 10:37
<kobigurk> > <kobigurk>  ah but yeah you could do it to any element (re @dankrad: hmm I guess it could work if it is done to another than the tau^1 element)

**bridge-bot** 10:42
<kobigurk> > <kobigurk>  but you check previous_transcript minus last element equals new_transcript

thought it would be new_transcript minus last element equals previous_transcript (re @CarlBeek: @kobigurk 
0. awesome that you’ve started taking a look, but note that thee specs are not complete yet. there is still a bunch of stuff that i need to add, but feedback is appreciated

1. i don’t think that’s a mistake. the new participants append to the list so we require that the lists are the same up to the last element.

2. aah, i hadn't thought about such an attack, i was hoping that we could get away without the participants verifying anything for speed reasons. (or at least have them verify it after their contribution). hmm, i'll need to rethink that strategy.)

**bridge-bot** 10:42
<CarlBeek> oh! yes that is a bug

**bridge-bot** 10:44
<kobigurk> >  awesome that you’ve started taking a look, but note that thee specs are not complete yet. there is still a bunch of stuff that i need to add, but feedback is appreciated

no problem :) if it's not useful to look at yet, I'll hold off! lmk

**bridge-bot** 10:46
<CarlBeek> no-no, i appreciate having eyes on it, just noting that there is still a fair amount of work still to do

**bridge-bot** 10:46
<kobigurk> yep I know

**bridge-bot** 10:48
<kobigurk> also just a general comment - you can optimize the verification of the transcript by checking correct ratios only on the last result from the transcript

but this requires some guarantee that the individual checks (subgroup, non-zero) have been done on the intermediate transcripts as well

making participants do them is a good way to do it

in retrospect I regret to not have done that in the celo ceremony

**trent_vanepps** 11:27
gm all! we'll start in a few minutes

https://ethereumfoundation.zoom.us/j/84584961070?pwd=NUhYb2NXbXlrMnNVY2w0UnJnTWIxQT09

**bridge-bot** 12:26
<dankrad> So thinking again, there is a security guarantee that comes from commitments without degree checks. They are still binding. So for example, for EIP-4844, that would still provide perfect security (it does not rely on correct encoding). So maybe there is nonzero benefit from starting with filecoin

**m.kalinin** 13:11
Have it been recorded?

**bridge-bot** 13:12
<CarlBeek> yup, it’ll be on the cathearders yt channel

**m.kalinin** 13:16
great!

**poojaranjan** 15:35
https://youtu.be/C_ez35GHPGM


### 2022-06-12

**mariusvanderwijden** 16:46
Our ceremony implementation: https://dknopik.de/
It's written in golang and does (most) of the necessary checks.
We might rewrite the client in rust and try to compile that to WASM in the future.
The big thing missing is DOS protection of the coordinator.
We thought about sign-in with ethereum/oauth.
Small things missing: the participant needs to store its PK for verifying the transcript, we didn't put together a verifier for the transcript yet, the coordinator should sign some message attesting that the participant contributed, the timeouts are very generous (~1 min 30 per round)
LMK if you have some feedback

**protolambda** 17:18
Do you think it can be compiled to WASM with TinyGo? It could be a nice alternative to a rust rewrite


### 2022-06-13

**mariusvanderwijden** 01:33
Probably not in its current form (we use BLST -> cgo) but we already thought about switching to another go-native implementation

**trent_vanepps** 16:19
based on discussion just below this comment, it seems like it could be updated periodically


### 2022-06-17

**trent_vanepps** 14:14
made this link list the other day, any additions welcome

https://github.com/tvanepps/KZG-Ceremony-Links/blob/main/Resources.md


### 2022-06-18

**mariusvanderwijden** 22:31
One issue we faced during our implementation of the ceremony was that the initial data was incorrect (all powers were just set to the generator, thus the duplicated pubkey check failed)
I've added a correct test case here: https://github.com/dknopik/towers-of-pau/tree/main/testcases
We use 1, 2, 3, 4 as secrets for the 4 different transcript, thus we can pass the duplicated pubkey check.
I will add some more interesting test cases soon ™️  cc <@550420431744794624>

**mariusvanderwijden** 22:34
(the first transcript only contains the generators as secret 1 will produce the same point in all different powers)


### 2022-06-20

**bridge-bot** 12:00
<CarlBeek> after some discussion with @dankrad, my current thinking that the uniqueness checks are unnecessary. in particular, it doesn't change the safety/honesty assumption, it is still one-of-n. from chatting with you, these checks were some of the more complicated/slowest to perform. furthermore, a malicious participant could trivially avoid them by participating twice such that their two contributions multiply to the same secret but using different factors. so as far as i can see, the only benefit of this check is that it *looks* better from a narative standpoint if we do not see any duplicate `pot_pubkeys`, but that has no effect on the security.

**bridge-bot** 12:01
<kobigurk> Totally agree

**bridge-bot** 12:03
<kobigurk> Just don’t get why they’re slow btw

**bridge-bot** 12:04
<CarlBeek> slow is maybe the wrong word. just need to do a lot of comparisons and from an implementation standpoint it is ugly as the checks cross between the sub-ceremonies

**kevaundray** 12:04
Thats fair, I think one reason I initially included these were due to really bad sources of randomness or maybe an error in the implemented software

**kevaundray** 12:05
Are the public keys stored in a sorted list? (Yeah I guess that would complicate the implementation and can be mitigated if people use different sources of randomness and different implementations)

**bridge-bot** 12:08
<CarlBeek> looks like the go impl uses a hash-map: https://github.com/dknopik/towers-of-pau/blob/main/ceremony.go#L218=


### 2022-06-21

**trent_vanepps** 20:05
it's already been two weeks, we're back with **KZG Ceremony Call #2**

<t:1655983800:R> Thursday June 23 11:30 UTC

Will add the zoom link before the call
https://github.com/ethereum/pm/issues/558

**bridge-bot** 21:07
<trent_vanepps> > <trent_vanepps>  checking in again on "3. Lets try and find someone to take the lead on "Anaysis of trusted setup attack vectors" as their full time focus"

how strongly should we be pursuing this (is it a nice to have or very important)? would it need to be done before the ceremony itself starts?

if it's very important, the lead time to surface and hire someone means we'd need to start this process now, and i don't have the experience to evaluate/ hire someone with this background. and they'd likely end up on the PSE team anyways (re @Barrywhitehat: My takeaways are 

1. Lets schadual the audit with gorth16 power of tau as an indication of how much work it will be , but we have not decided to use that. 
2. Lets find a way to review Kev's (https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/Bk6sERCH9) proposal and see if that is better for our needs rather than the groth16 based one 
3. Lets try and find someone to take the lead on "Anaysis of trusted setup attack vectors" as their full time focus)

**bridge-bot** 21:18
<CarlBeek> my gut feel on this is that it is not very important for the actual security of the setup. maybe @Barrywhitehat disagrees?

it could help enhance the narrative tho.

**bridge-bot** 21:28
<trent_vanepps> > <trent_vanepps>  right, i can imagine it similar to the Roughgarden report on 1559 (re @CarlBeek: my gut feel on this is that it is not very important for the actual security of the setup. maybe @Barrywhitehat disagrees?

it could help enhance the narrative tho.)

**bridge-bot** 21:39
<CarlBeek> yeah, and to be clear, i’m not against such a report


### 2022-06-23

**trent_vanepps** 11:13
Starting in 15 min! KZG Ceremony Call

https://ethereumfoundation.zoom.us/j/84584961070?=NUhYb2NXbXlrMnNVY2w0UnJnTWIxQT09
passcode: 426174
https://github.com/ethereum/pm/issues/558

**bridge-bot** 11:30
<trent_vanepps> call is starting now

**bridge-bot** 11:31
<trent_vanepps> @CarlBeek @glamperd

**mariusvanderwijden** 11:36
Yeah we changed it a bit, before this we marshalled the points before adding them into the hashmap which had quite an overhead

**mariusvanderwijden** 11:37
The way we do it right now should not be too time + space critical

**trent_vanepps** 12:47
added the zoom link to the calendar invite, without passcode requirement

**poojaranjan** 13:55
KZG-Ceremony Breakout Call #2
https://www.youtube.com/watch?v=h2J6c95wk9k

**trent_vanepps** 14:00
agenda for next call in two weeks
https://github.com/ethereum/pm/issues/560


### 2022-06-24

**trent_vanepps** 16:33
What’s the latest browser benchmark and what do we expect it to be in production? (If there is anything that we expect to change between now and then)

**trent_vanepps** 16:33
<@427491045308235776>

**bridge-bot** 16:50
<dankrad> would be super keen on that number @kevaundray

**bridge-bot** 17:36
<kevaundray> > <kevaundray>  I was getting around 10-15 seconds in chrome from the benchmark website I linked, it was updating a SRS of size 2^16 using multiple threads. 

Mileage may vary with Safari due to the bug I mentioned before.

I'd need to double check the specs for expected changes and get back to you (re @kzg_ceremony_bot: <Trent Van Epps> What’s the latest browser benchmark and what do we expect it to be in production? (If there is anything that we expect to change between now and then))

**bridge-bot** 17:37
<kevaundray> Link to previous message regarding benchmarks: 

https://t.me/c/1580662017/219

**bridge-bot** 17:39
<kevaundray> I didn't do anything special regarding optimsations except for use wnaf, so its most likely possible to get better numbers

**bridge-bot** 17:56
<trent_vanepps> thanks!

**bridge-bot** 18:20
<dankrad> This is much better than I expected. I didn't know you could do multi-threading in WASM?

**bridge-bot** 18:21
<dankrad> Could you benchmark with 2 cores, which hopefully most participants have?

**bridge-bot** 18:57
<kevaundray> > <kevaundray>  Yeah you can emulate multi-threading using web workers in the browsers (re @dankrad: This is much better than I expected. I didn't know you could do multi-threading in WASM?)

**bridge-bot** 18:58
<dankrad> ok

**bridge-bot** 18:58
<dankrad> can we get 2 and 1 core?

**bridge-bot** 18:58
<kevaundray> > <kevaundray>  For 1 core, I think Geoff integrated the Rust code and got roughly 1 minute (single thread)

For two cores, we don't have benchmarks, but I can get them if Geoff doesn't integrate it soon (re @dankrad: can we get 2 and 1 core?)

**bridge-bot** 18:59
<dankrad> very nice. So performance-wise we are already roughly on target then

**bridge-bot** 19:25
<trent_vanepps> echoing dankrad, this is really exciting!


### 2022-06-28

**trent_vanepps** 15:49
https://twitter.com/trent_vanepps/status/1541809681647243267


### 2022-07-06

**trent_vanepps** 15:43
reminder that the third call is tomorrow 

https://github.com/ethereum/pm/issues/560


### 2022-07-07

**bridge-bot** 09:09
<CarlBeek> As a means of speeding up contributions, what if the participant contributes optimistically?

1. Participant assumes the transcript they receive from the coordinator is honest (doesn't' have any low-order elements mixed into any of the points)
2. Participant mixes in their randomness & uploads updated transcript to coordinator
3. Participant software only now does subgroup checks
4. Participant attests to their contribution on twitter etc iff checks pass

**potuz** 11:16
what's the fallback if checks don't pass?

**bridge-bot** 11:18
<CarlBeek> a) unless the coordinator is malicious, the checks will pass
b) if they don't then you just don't claim a particular contribution as your own, it is as if it didn't happen (which is what you would do anyway, just that you added in some randomness)

**potuz** 11:28
For b) the difference will be that the contribution will not be there vs something is seen by the whole world unless they go looking for the twitter claims

**trent_vanepps** 11:28
starting soon

https://ethereumfoundation.zoom.us/j/84584961070
https://github.com/ethereum/pm/issues/560

**poojaranjan** 16:50
Recording : https://www.youtube.com/watch?v=wvFVpDm3iVs


### 2022-07-11

**bridge-bot** 06:35
<glamperd> My test site is here: https://trustedsetuptest.web.app/

**bridge-bot** 06:36
<glamperd> The requirement for nonce>=3 is commented out in this version. Use any old ETH account.

**bridge-bot** 06:39
<glamperd> The computation will use multiple web workers. Looks like it fails in some browsers (e.g. Mozilla) It works in Chrome.

**.vbuterin** 13:13
could we add more crypto-native options for "participate using"?

**.vbuterin** 13:14
Like say, sign in with ethereum if you have >=1 ETH or a PoH or a POAP

**.vbuterin** 13:14
(if we need some kind of anti-sybil)

**bridge-bot** 13:16
<CarlBeek> yeah, this is very much the plan! currently we're focusing on getting the crypto side of things up, running, and stable.

**bridge-bot** 17:30
<timbeiko> Yeah, and I'd even say that for the "real" ceremony, ETH-native login should be the default, and GH should act as a backup only. Probably want >1 backup too, with Twitter a likely easy integration? Not sure if there's a China/Russia auth-able app we should also link?

**bridge-bot** 17:34
<vbuterin> Github is the one that's easily accessible everywhere


### 2022-07-13

**bridge-bot** 01:57
<glamperd> > <glamperd>  Stats from those who have tried this: Fastest is 17s round trip, 5s compute 🔥; Slowest: 143s round trip, 76s compute. More welcome so we get a better sample size. (re @glamperd: My test site is here: https://trustedsetuptest.web.app/)

**bridge-bot** 02:24
<trent_vanepps> > <trent_vanepps>  > The ceremony is not currently accepting contributions (re @glamperd: Stats from those who have tried this: Fastest is 17s round trip, 5s compute 🔥; Slowest: 143s round trip, 76s compute. More welcome so we get a better sample size.)

**bridge-bot** 02:24
<trent_vanepps> intentional?

**bridge-bot** 02:26
<glamperd> > <glamperd>  Sorry, forgot about that. You can ignore it. I'll remove it. (re @trent_vanepps: intentional?)

**bridge-bot** 09:38
<dankrad> seems to be stuck at "Loading compute module..." for me

**bridge-bot** 09:39
<CarlBeek> which browser?

**bridge-bot** 09:39
<dankrad> Firefox

**bridge-bot** 09:39
<CarlBeek> > <CarlBeek>  ☝️ (re @glamperd: The computation will use multiple web workers. Looks like it fails in some browsers (e.g. Mozilla) It works in Chrome.)

**bridge-bot** 09:39
<dankrad> Hmm, that's annoying. Does that mean we will never be able to support Firefox?

**bridge-bot** 09:41
<CarlBeek> @glamperd and @kevaundray can give the technical answer, but imo firefox support is vital

**bridge-bot** 09:46
<glamperd> > <glamperd>  The build currently uses modules workers, which are new and not supported by all browsers. There will be a way to get it working in those browsers. (re @dankrad: Hmm, that's annoying. Does that mean we will never be able to support Firefox?)

**bridge-bot** 09:49
<CarlBeek> it looks like worker module support has been an open issue on FF for  >7 years https://bugzilla.mozilla.org/show_bug.cgi?id=1247687

**bridge-bot** 09:53
<dankrad> 😨

**bridge-bot** 10:06
<kevaundray> > <kevaundray>  Is there a link to the github repo for this, so I can see how the compute module/wasm code is interacting with the frontend? (re @glamperd: My test site is here: https://trustedsetuptest.web.app/)

**bridge-bot** 10:24
<glamperd> > <glamperd>  https://github.com/glamperd/setup-mpc-ui/tree/rust-wasm/client (re @kevaundray: Is there a link to the github repo for this, so I can see how the compute module/wasm code is interacting with the frontend?)

**bridge-bot** 10:36
<glamperd> See `public/worker.js`. It's invoked with this line in Compute.js: `    worker = new Worker('worker.js', { type: "module"});
`

**bridge-bot** 10:38
<kevaundray> > <kevaundray>  Yep, I think the API looks fine, though reportProgress seems to be a leaky abstraction (re @glamperd: https://github.com/glamperd/setup-mpc-ui/tree/rust-wasm/client)

**bridge-bot** 10:42
<kevaundray> @glamperd In terms of added complexity for the final product, do you mind if the frontend code needs to deal with the fact that there are multiple SRS's?

**bridge-bot** 10:42
<CarlBeek> why would this help?

**bridge-bot** 10:44
<kevaundray> > <kevaundray>  It would make the cryptography code slightly simpler, since it would only ever need to worry about updating one SRS. 

So you would call it multiple times, in order to contribute to multiple SRSs. The alternative is to have the cryptogrpahy code take in all of the SRS's in one call (re @CarlBeek: why would this help?)

**bridge-bot** 10:46
<glamperd> It also needs to pass in a different bit of randomness for each one, right?

**bridge-bot** 10:46
<kevaundray> > <kevaundray>  Yeah exactly (re @glamperd: It also needs to pass in a different bit of randomness for each one, right?)

**bridge-bot** 10:47
<CarlBeek> i guess this makes sense given our decision to make the randomness an external input

**bridge-bot** 10:51
<kevaundray> With this decision, it depends on where we want to put the complexity.

If the cryptography code takes in multiple SRSs, then it will need to handle running them in parallel also. It may also mean that the cryptography code _could_ return null, if the javascript code gave it the same randomness.

If we call the cryptography code multiple times, then the javascript code will update the different SRSs in parallel, by running each wasm call in parallel, the js code would also be responsible for ensuring that they used different randomness. If the same randomness is used and not checked for, it would be rejected by the co-ordinator instead

**bridge-bot** 12:29
<jaosef>
[attachment: file_0.oga.ogg]

**bridge-bot** 13:04
<trent_vanepps> > <trent_vanepps>  weird, when i click "Login" the Metamask prompt doesn't appear, have to click into the extension manually (re @glamperd: Stats from those who have tried this: Fastest is 17s round trip, 5s compute 🔥; Slowest: 143s round trip, 76s compute. More welcome so we get a better sample size.)

**chiali** 13:33
hello, my name is Chiali, i'm designer from privacy & scaling explorations team, <@405860945018093609> has share with us about this project and invited us to the server, looking forward to contribute as designer 🙂

**bridge-bot** 13:34
<CarlBeek> interesting, so my participation (#26) took 43:10!

all 10 cores of my m1 pro were at 100%. I'm wondering whether this is to do with wasm on arm

**bridge-bot** 13:36
<kevaundray> > <kevaundray>  This was using chrome? (re @CarlBeek: interesting, so my participation (#26) took 43:10!

all 10 cores of my m1 pro were at 100%. I'm wondering whether this is to do with wasm on arm)

**bridge-bot** 13:36
<CarlBeek> yes

**bridge-bot** 13:38
<kevaundray> > <kevaundray>  If possible could you run it again? (re @CarlBeek: yes)

**bridge-bot** 13:39
<CarlBeek> sure, any extra info that it would be helpful for me to track?

**bridge-bot** 13:39
<kevaundray> It could be that the v8 engine is compiling the wasm code to very inefficient instructions compared to Intel

**bridge-bot** 13:41
<CarlBeek> yeah so i'm not sure if v8 is going to x64 and rosetta is translating to arm (normally <10% overhead) or v8 is going directly to arm

**bridge-bot** 13:41
<CarlBeek> this further highlights the need to standardise testing equipment as @kevaundray was saying the other day

**bridge-bot** 13:42
<kevaundray> > <kevaundray>  I don’t think we have the machinery laying around to accurately profile yet unfortunately. We’d need to check in the future what the instructions are being compiled to (re @CarlBeek: sure, any extra info that it would be helpful for me to track?)

**bridge-bot** 13:43
<CarlBeek> ok, rerunning now. will post results hopefully in a few mins

**bridge-bot** 14:17
<vbuterin> Thinking through security issues of the in-browser approach:

**bridge-bot** 14:17
<vbuterin> * A malicious app could send your key share to the attacker

**bridge-bot** 14:18
<vbuterin> * A malicious app could _generate_ a key share that the attacker knows or can easily brute force

**bridge-bot** 14:19
<vbuterin> Possible fixes that come to mind:

* Recommend that users turn on airplane mode when running the ceremony. When they're done, auto-download a text file. They can then close the tab, reopen it, and upload the text file.
* Let users generate their own key, either by typing stuff into a textbox or by drawing a shape, which gets downloaded and the hash of which becomes the key

**bridge-bot** 14:20
<vbuterin> Or of course, have an option that's a browser extension

**bridge-bot** 14:20
<vbuterin> Or a static file on IPFS (and people could have browser extensions that check the hash?)

**bridge-bot** 14:22
<vbuterin> What has the thinking on this stuff been here?

**bridge-bot** 14:22
<CarlBeek> >let users choose their own key/seed
I agree this should be the default

**bridge-bot** 14:23
<vbuterin> This isn't a brainwallet, so it's not *that* big a deal if like 20% of people choose something guessable

**bridge-bot** 14:23
<vbuterin> Though I suppose the user can choose X, and Crypto.random() can choose Y, and the key would be hash(X + Y)

**bridge-bot** 14:23
<vbuterin> And the app would download Y for you so you can verify

**bridge-bot** 14:24
<CarlBeek> >recommend airplane mode
i'm not sure how much this helps as the key could always be transmitted once back online

**bridge-bot** 14:24
<vbuterin> The recommendation would be to close the tab before you come back online

**bridge-bot** 14:24
<vbuterin> The data from the ceremony would go into a text file

**bridge-bot** 14:24
<CarlBeek> but eg. a browser extension could store it

**bridge-bot** 14:25
<CarlBeek> in general the guarantees on browsers clearing memory is low

**bridge-bot** 14:25
<vbuterin> Do websites have raw access to memory?

**bridge-bot** 14:25
<CarlBeek> > <CarlBeek>  hmm, i'm less of a fan of keeping the salt (re @vbuterin: And the app would download Y for you so you can verify)

**bridge-bot** 14:25
<vbuterin> I'm not trying to protect the user from a bad browser, I'm trying to protect from a bad website

**bridge-bot** 14:26
<vbuterin> > <vbuterin>  But if you don't keep the salt, how do you verify that the user's input was used to generate the key share? (re @CarlBeek: hmm, i'm less of a fan of keeping the salt)

**bridge-bot** 14:26
<CarlBeek> by memory i mean common storage to wasm runners & the js that invokes them

**bridge-bot** 14:26
<CarlBeek> > <CarlBeek>  you don't. forced destroying of toxic waste (re @vbuterin: But if you don't keep the salt, how do you verify that the user's input was used to generate the key share?)

**bridge-bot** 14:26
<vbuterin> gah

**bridge-bot** 14:26
<vbuterin> But then you have no security guarantee

**bridge-bot** 14:27
<vbuterin> A hacked interface could just ignore the user's salt

**bridge-bot** 14:27
<CarlBeek> just like a hacked interface could leak/transmit your secret

**bridge-bot** 14:27
<vbuterin> right, hence my airplane mode idea

**bridge-bot** 14:27
<CarlBeek> it could store it as a cookie

**bridge-bot** 14:28
<vbuterin> Oh, here's one idea: download Y = G * y (curve points), and the user can check that G * x + Y = P, where P (G times your share) is public in the transcript anyway

**bridge-bot** 14:28
<vbuterin> > <vbuterin>  Private browser tab ☺ (re @CarlBeek: it could store it as a cookie)

**bridge-bot** 14:29
<vbuterin> > <vbuterin>  aaah actually wait this doesn't work, you can reverse-engineer y from any specific secret (re @vbuterin: Oh, here's one idea: download Y = G * y (curve points), and the user can check that G * x + Y = P, where P (G times your share) is public in the transcript anyway)

**bridge-bot** 14:29
<CarlBeek> > <CarlBeek>  i'm not following here. is y still a salt? (re @vbuterin: Oh, here's one idea: download Y = G * y (curve points), and the user can check that G * x + Y = P, where P (G times your share) is public in the transcript anyway)

**bridge-bot** 14:29
<vbuterin> yeah

**bridge-bot** 14:29
<vbuterin> ok fine you'd need a snark 😂

**bridge-bot** 14:29
<CarlBeek> > <CarlBeek>  i think we should rely on audits & multiple implementations rather than keeping toxic waste (re @vbuterin: Private browser tab ☺)

**bridge-bot** 14:30
<vbuterin> A snark doesn't require toxic waste

**bridge-bot** 14:30
<vbuterin> hmm okay I see how the complexity multiplies though

**bridge-bot** 14:31
<CarlBeek> imo the waste isn't something the user should have access to ever. i think it is a silly concept to give someone a file and tell them it needs to be destroyed. you either trust your contribution system or not. (and you're welcome to add airgaps etc to increase that trust)

**bridge-bot** 14:34
<vbuterin> yeah agree

**bridge-bot** 14:34
<vbuterin> ok, so saving your salt shouldn't be default, but it should be possible for the 10% of people who want to audit and do things the hard way

**bridge-bot** 14:35
<vbuterin> Maybe much less than 10% but still

**bridge-bot** 14:35
<CarlBeek> they can use a CLI

**bridge-bot** 14:35
<CarlBeek> (which i think is the better option anyway)

**bridge-bot** 14:35
<timbeiko> > <timbeiko>  wasn’t the idea here to have different ceremony hosts? (re @vbuterin: I'm not trying to protect the user from a bad browser, I'm trying to protect from a bad website)

**bridge-bot** 14:35
<timbeiko> e.g. EF could host it, then tornado cash, then coinbase, etc.

**bridge-bot** 14:35
<CarlBeek> changing ceremony host doesn't address this

**bridge-bot** 14:35
<timbeiko> ah, because the code they run is all the same?

**bridge-bot** 14:35
<CarlBeek> it's a problem on the client side

**bridge-bot** 14:36
<CarlBeek> more because the ceremony host doens't have access to any secret info

**bridge-bot** 14:36
<vbuterin> ok yeah I can see how that's technically easier to do

**bridge-bot** 14:37
<vbuterin> Sigh... we do need to have a crypto browser that can just check hashes already 😢

**bridge-bot** 14:40
<CarlBeek>
[attachment: file_1.jpg]

**bridge-bot** 14:40
<vbuterin> 😂😂

**bridge-bot** 14:43
<dankrad> > <dankrad>  we don't need it to stop on same randomness. discussed this with Carl already: if people want to cheat, they just publish their randomness or save it for later. same randomness is an unimportant edge case of defecting (re @kevaundray: With this decision, it depends on where we want to put the complexity.

If the cryptography code takes in multiple SRSs, then it will need to handle running them in parallel also. It may also mean that the cryptography code _could_ return null, if the javascript code gave it the same randomness.

If we call the cryptography code multiple times, then the javascript code will update the different SRSs in parallel, by running each wasm call in parallel, the js code would also be responsible for ensuring that they used different randomness. If the same randomness is used and not checked for, it would be rejected by the co-ordinator instead)

**bridge-bot** 14:45
<CarlBeek> yes, but that is not what we were discussing. that was about whether the SDK i defined for the wasm blobs takes in 1 file + multiple seeds or multiple flies + multiple seeds

**bridge-bot** 14:54
<CarlBeek> > <CarlBeek>  I ran it again (#27), this time it took 31:44 (re @CarlBeek: interesting, so my participation (#26) took 43:10!

all 10 cores of my m1 pro were at 100%. I'm wondering whether this is to do with wasm on arm)

**bridge-bot** 14:57
<dankrad> > <dankrad>  sure. but even if it takes multiple seeds, why the need to return null if they are not distinct? (re @CarlBeek: yes, but that is not what we were discussing. that was about whether the SDK i defined for the wasm blobs takes in 1 file + multiple seeds or multiple flies + multiple seeds)

**bridge-bot** 14:59
<CarlBeek> oh yeah, agree that it shouldn't bother checking

**bridge-bot** 15:28
<kevaundray> > <kevaundray>  Would the co-ordinator still treat this as a valid contribution? (re @dankrad: we don't need it to stop on same randomness. discussed this with Carl already: if people want to cheat, they just publish their randomness or save it for later. same randomness is an unimportant edge case of defecting)

**bridge-bot** 15:46
<CarlBeek> yea

**bridge-bot** 15:46
<kevaundray> > <kevaundray>  For simplicity, I think they should, then you can reason that "If a client is honest, then they would have used different randomness. And we only need one honest client" 

For the wasm/client side, I think the client should still check that they are using different randomness, ie just to ensure that they are being honest. (re @kevaundray: Would the co-ordinator still treat this as a valid contribution?)

**bridge-bot** 15:46
<CarlBeek> the pubkey uniqueness check was removed last week

**bridge-bot** 15:48
<kevaundray> > <kevaundray>  Thats for the co-ordinator when they receive a new users contribution, whereas returning null would be on the client side (re @CarlBeek: the pubkey uniqueness check was removed last week)

**bridge-bot** 15:48
<CarlBeek> i misunderstood your last message then, sorry

**bridge-bot** 15:49
<kevaundray> > <kevaundray>  Oh maybe I was not clear, we were initially talking about the wasm returning null for the client side.

I then confusingly asked about how the co-ordinator handles a contribution which uses the same randomness for all of the SRSs, my bad (re @CarlBeek: i misunderstood your last message then, sorry)

**sky.cactus** 16:29
Why is airplane mode necessary?  What is the attack vector we are protecting against here?

**sky.cactus** 16:29
Brave has experimental built-in IPFS support, which I believe actually does a hash check.

**sky.cactus** 16:31
IPFS is trying to make it so verifying CID for files is possible in the browser, but it isn't as simple as one would expect: <https://github.com/ipfs/in-web-browsers/issues/128>

**bridge-bot** 17:45
<dankrad> > <dankrad>  It doesn't make sense to implement an "honesty check" at the client side

This check literally adds no value, I suggest to just forget about it (re @kevaundray: For simplicity, I think they should, then you can reason that "If a client is honest, then they would have used different randomness. And we only need one honest client" 

For the wasm/client side, I think the client should still check that they are using different randomness, ie just to ensure that they are being honest.)

**bridge-bot** 17:57
<kevaundray> > <kevaundray>  Yeah I agree that for a malicious contributor, this check adds no value as they would simply comment it out. The usefulness of the check was for if there was a bug on the client side code (maybe in the randomess), and the user intended to contribute _honestly_ (re @dankrad: It doesn't make sense to implement an "honesty check" at the client side

This check literally adds no value, I suggest to just forget about it)

**bridge-bot** 17:58
<dankrad> Yeah I don't like these kind of checks. I think they just fool you into believing you have increased resilience but don't add anything.

E.g. if your secrets are 1*s, 2*s and 3*s it's just as bad as s, s, s, but the check doesn't know anything about it

**bridge-bot** 18:13
<kevaundray> > <kevaundray>  I'm convinced. My initial assumption of s,s,s being a special case does not hold weight (re @dankrad: Yeah I don't like these kind of checks. I think they just fool you into believing you have increased resilience but don't add anything.

E.g. if your secrets are 1*s, 2*s and 3*s it's just as bad as s, s, s, but the check doesn't know anything about it)

**rachelaux** 21:35
Hi all, <@405860945018093609> added me, I work with him and <@786217377447804988> on the PSE team. looking forward to working on the designs for this project with you 🌞

**rachelaux** 21:35
Are there other designers on this project/in this channel?

**bridge-bot** 21:39
<trent_vanepps> @glamperd are the two notion docs publicly available? (contributor identification and Queue strategy)

want to make sure they are easily available to anyone looking into the ceremony

**bridge-bot** 21:41
<glamperd> > <glamperd>  Yes (re @trent_vanepps: @glamperd are the two notion docs publicly available? (contributor identification and Queue strategy)

want to make sure they are easily available to anyone looking into the ceremony)

**bridge-bot** 21:50
<dankrad> > <dankrad>  I think the reason you sometimes get it as a file that you need to destroy is that some ceremonies are multi-round. For a single-round ceremony the secret should only ever be in memory, saving it to a disk would really be purely detrimental (you can delete that file but it is still only a copy of what you have in memory) (re @CarlBeek: imo the waste isn't something the user should have access to ever. i think it is a silly concept to give someone a file and tell them it needs to be destroyed. you either trust your contribution system or not. (and you're welcome to add airgaps etc to increase that trust))


### 2022-07-15

**bridge-bot** 01:41
<glamperd> I just realised that when running the computation with dev tools open it runs many times slower. My 60s computation reduced to 10s. Make sure dev tools is not open if you're running a speed test.

**bridge-bot** 01:43
<glamperd> @CarlBeek I doubt that this accounts for your comp being 100x slower on the Mac. Looking into build options that might affect that.

**bridge-bot** 07:53
<CarlBeek> i did one run with dev tools open and another with it closed and the time was not significantly different

**bridge-bot** 09:21
<glamperd> Draft UI client API: https://www.notion.so/pse-team/Participant-API-a9d82f45a7574da28e4e47bc2ffae1e1

**bridge-bot** 11:44
<CarlBeek> @glamperd i like the direction this is going in 👍 the decisions genrally make a lot of sense, I'll provide feedback as comments on your doc

**bridge-bot** 11:46
<CarlBeek> @glamperd is the api at https://hub.apitree.com/stonebell/KZG-MPC-participant/ yours? if so can you change the licence to cc0 please. (it's a bit easier than apache 2 as we don't have to maintain licence continuity)

**bridge-bot** 11:51
<glamperd> > <glamperd>  Ok, will do (re @CarlBeek: @glamperd is the api at https://hub.apitree.com/stonebell/KZG-MPC-participant/ yours? if so can you change the licence to cc0 please. (it's a bit easier than apache 2 as we don't have to maintain licence continuity))

**bridge-bot** 11:52
<CarlBeek> thank you

**bridge-bot** 13:22
<CarlBeek> one idea i've been bouncing around is to have an alternate, simpler queue every ~8th day. where we switch to fixed timestaps for each slot with long (eg 8 min) deadlines to make it easier for contributors with slow custom implementations, air-gapped participants, those with crap hardware/internet, etc


### 2022-07-20

**mariusvanderwijden** 10:48
I came across this today: https://www.youtube.com/watch?v=9yjZpBq1XBE (It's a bit off-topic but it explains the fast-pass queuing mechanism used in theme parks)

**mariusvanderwijden** 10:50
(interesting part starts at 1h+)

**trent_vanepps** 18:25
Ceremony Call tomorrow July 21 11:30 UTC

Join: https://ethereumfoundation.zoom.us/j/84584961070?pwd=M1ozNkIxQXlESTN3TWlVWS9kMTBEZz09

Agenda: https://github.com/ethereum/pm/issues/569


### 2022-07-21

**trent_vanepps** 11:26
starting in 5 min!

**bridge-bot** 11:45
<glamperd> https://github.com/zkparty/setup-mpc-ui ««Code

**bridge-bot** 12:28
<glamperd> A histogram of computation times, from a previous ceremony: https://pse-team.notion.site/Contribution-time-distributions-b6edd3ace32e419da466b6a3f8fe9599

**chiali** 13:56
howdy, 👋 

we have started scoping out the design task for the UI,
https://pse-team.notion.site/KZG-trusted-setup-ceremony-Design-related-dd994058147848c1a30b5b737b7ce68f

this notion page is for the purpose of communicating with other designers in EF,
designers in PSE team will do most of ground work and open for collaboration, 
we have started a conversation with Tomo, Aqeel, Jakub, Nuno

we will share any design related update here. 🙂


### 2022-07-22

**abcoathup** 06:55
<@420951281910284289> will the call video be on Cat Herders YouTube? https://www.youtube.com/channel/UCD9iiIwTRtLDYcEWONs2Q3A/videos
Is there any notes from the latest call.

**bridge-bot** 09:21
<CarlBeek> heads up: i made some big changes to the naming of objects in the specs. there was much confusion around "transcripts" "ceremonies" etc, due to there being 4 sub-ceremonies.

i recommend implementers take a look at https://github.com/ethereum/kzg-ceremony-specs/pull/13

**trent_vanepps** 12:16
hello, welcome! glad to have you all join

**trent_vanepps** 12:17
yes, should be uploaded today

**bridge-bot** 16:25
<frozenfire89> Is there a way that contributors could have their contribution to Tau be split into user-provided and device-sourced entropy, in such a way that the contributor can later verify that their user-provided entropy is present in the contribution that the coordinator has included, without disclosing (or knowing) the entirety of their contribution entropy?

**bridge-bot** 16:26
<frozenfire89> And, is there a way that the contributor can include that user-provided entropy without supplying it directly to the ceremony client? (e.g. performing an operation in another unconnected tool)

**ralexstokes** 18:11
what would this add that justifies the extra complexity to support the use case ?

**bridge-bot** 18:21
<frozenfire89> > <frozenfire89>  Having user-provided entropy in the contribution would allow the user to verify that their contribution's entropy wasn't decided by compromised ceremony client software, or a compromised RNG. But, having the device-sourced entropy would also mean that the contributor isn't saving their toxic waste entirely. (re @kzg_ceremony_bot: <ralexstokes> what would this add that justifies the extra complexity to support the use case ?)

**bridge-bot** 18:22
<frozenfire89> Contributors currently don't have a way to actually audit the security of their contribution deeply. They have to trust the ceremony client they're using, and have to trust their hardware and operating system as well.

**bridge-bot** 18:23
<frozenfire89> If the contributor can also apply their user-provided entropy externally to the client, they can also prevent the client from exfiltrating that component of their contribution.

**bridge-bot** 18:28
<Barrywhitehat> Seems there is no way to be sure a client contributed the randomness except making a ZKP of the contribution. Which i think is a good idea but definitely should be outside the scope of the basic UI as its a lot of complexity

**bridge-bot** 18:28
<Barrywhitehat> I would be very excited to see a team working on this tho


### 2022-07-25

**af77** 17:22
Hi 👋 I’m Andrew, a PO from the PSE team. Was thinking about additional vectors to secure the trusted setup through incentives and had an idea I’d like to humbly share.

Currently, if you know Tau you get the benefit of generating false proofs which you could use for your own gain. What if there was a way to tempt an attacker to reveal they know Tau?

To do this, contributors and/or coordinators bond ETH to represent their confidence that they've done their part of the trusted setup properly. And in the event they’re wrong, instead of generating fake proofs being the only reward for knowing Tau, the **actor who knows Tau can cash in Tau for a large portion (80%~) of the bond pool** so that people using that trusted setup will be alerted 🚨 and know that it’s compromised.

The more critical the trusted setup is, the higher the bond can be backing it.  **A higher bond gives the one who knows Tau a bigger incentive to reveal they know Tau.**
 `If Value of Bonded ETH pool > Value of generating false proofs and Bond is untouched` then one can have higher confidence that there are no fake proofs being made.

(PS thanks to <@213402680637259777> and <@405860945018093609> for their help on refining the idea)

**bridge-bot** 17:40
<kevaundray> > <kevaundray>  Hey Andrew,

- Can an attacker generate a false proof to extract value, then take 80% from the pool?
- `Value of Bonded ETH pool > Value of generating false proofs` Is this possible if the value of generating a false proof means extracting value from Ethereum?

If I were to obtain tau in a non-trivial way, I would probably not alert anyone as the value of generating a false proof in the future may be worth more than what is currently in the pool. Even moreso, if I can do it without detection (I don't know if this is the case) (re @kzg_ceremony_bot: <afurmanczyk> Hi 👋 I’m Andrew, a PO from the PSE team. Was thinking about additional vectors to secure the trusted setup through incentives and had an idea I’d like to humbly share.

Currently, if you know Tau you get the benefit of generating false proofs which you could use for your own gain. What if there was a way to tempt an attacker to reveal they know Tau?

To do this, contributors and/or coordinators bond ETH to represent their confidence that they've done their part of the trusted setup properly. And in the event they’re wrong, instead of generating fake proofs being the only reward for knowing Tau, the **actor who knows Tau can cash in Tau for a large portion (80%~) of the bond pool** so that people using that trusted setup will be alerted 🚨 and know that it’s compromised.

The more critical the trusted setup is, the higher the bond can be backing it.  **A higher bond gives the one who knows Tau a bigger incentive to reveal they know Tau.**
 `If Value of Bonded ETH pool > Value of generating false proofs and Bond is untouched` then one can have higher confidence that there are no fake proofs being made.

(PS thanks to <@213402680637259777> and @glamperd for their help on refining the idea))

**af77** 18:26
Hi Kevaundray 👋 

> Can an attacker generate a false proof to extract value, then take 80% from the pool?
Yes, the bond pool wouldn't stop them from being able to make false proofs, just tempt them to reveal their knowledge of Tau. 

> `Value of Bonded ETH pool > Value of generating false proofs` Is this possible if the value of generating a false proof means extracting value from Ethereum?
This is a really interesting question. Even thinking about this for a few minutes I'm not sure. Could you elaborate on this a bit more? 

> If I were to obtain tau in a non-trivial way, I would probably not alert anyone as the value of generating a false proof in the future may be worth more than what is currently in the pool. Even moreso, if I can do it without detection (I don't know if this is the case)
Yes, if the value of knowing Tau and exploiting it with fake proofs exceeds the payout they could collect from the bond pool an attacker would choose to hold their knowledge of Tau. Perhaps one way to counter this dynamic is to have the bond pool start very high value but then slowly unlock back to the stakers over time. If the attacker knows Tau they would be incentivized to cash in quickly.

Example:  Bond pool starts at $200 million, and will linearly decrease in value over 2 years to zero.

**bridge-bot** 18:34
<kevaundray> > <kevaundray>  > Yes, the bond pool wouldn't stop them from being able to make false proofs, just tempt them to reveal their knowledge of Tau. 

In this example, the attacker has extracted value by using a fake proof and they have taken 80% from the bond pool. This seems like the logical way to do it, instead of taking from the pool first and alerting everyone

> This is a really interesting question. Even thinking about this for a few minutes I'm not sure. Could you elaborate on this a bit more? 

I am not sure that this equation can be true, ie where the amount that is locked up is greater than what I would get by exploiting a fake proof.

---

This is also under the assumption that an attacker who has obtained tau's main motivation will be monetary. This could be the case, though I don't think it is obvious, atleast to me


---

Its possible to do it orthogonally to the ceremony, though I am not convinced that it would solve the problem of an attacker knowing tau. It may open us up to additional problems, like what if the contract holding the bond gets hacked or someone figures out a way to extract value without tau (making us think that we need to redo the ceremony) (re @kzg_ceremony_bot: <afurmanczyk> [reply]: Hi Kevaundray 👋 

> Can an attacker generate a false proof to extract value, then take 80% from the pool?
Yes, the bond pool wouldn't stop them from being able to make false proofs, just tempt them to reveal their knowledge of Tau. 

> `Value of Bonded ETH pool > Value of generating false proofs` Is this possible if the value of generating a false proof means extracting value from Ethereum?
This is a really interesting question. Even thinking about this for a few minutes I'm not sure. Could you elaborate on this a bit more? 

> If I were to obtain tau in a non-trivial way, I would probably not alert anyone as the value of generating a false proof in the future may be worth more than w <clipped message>

**af77** 20:10
> In this example, the attacker has extracted value by using a fake proof and they have taken 80% from the bond pool. This seems like the logical way to do it, instead of taking from the pool first and alerting everyone
Yep that'd be the highest paying way to attack, however in the event the fake proof was detected the bond pool could have a kill switch to immediately disable the attacker from withdrawing using Tau. That way if the attacker wanted to generate fake proofs, they risk losing access to the bond pool if discovered.

**af77** 20:13
> Its possible to do it orthogonally to the ceremony, though I am not convinced that it would solve the problem of an attacker knowing tau. 
Bond pool wouldn't be for stopping the attacker from knowing Tau, that's the job of the ceremony.

**af77** 20:16
> It may open us up to additional problems, like what if the contract holding the bond gets hacked or someone figures out a way to extract value without tau (making us think that we need to redo the ceremony)
Yes, this would add an additional point of failure, we'd need to consider if the potential benefits outweigh the risks. They may not.

**af77** 20:20
> This is also under the assumption that an attacker who has obtained tau's main motivation will be monetary. 
I don't think this is true. If an attacker intended to use Tau to fake a proof for a purpose that is non-monetary in nature, but then is faced with a choice that they could instead withdraw the Bond pool instead, they could weigh the value between the non-monetary and monetary rewards. If they thought the risk to being caught was high enough and they could instead walk away with the Bond pool, it may tempt them to take the money and let people know Tau is known.

**af77** 20:22
Edit *was high enough and **they valued the monetary reward more**, they could instead walk away with the Bond pool **


### 2022-07-26

**af77** 04:14
was thinking that this concept isn't too different than placing a bug bounty on a protocol
high unclaimed bug bounty = lower chance of bugs
high unclaimed bond pool = lower chance of knowledge of tau
it's not perfectly true, but enough
maybe renaming it a bounty helps increase understanding of intended function?


### 2022-07-27

**trent_vanepps** 16:51
i've updated the Resource repo: if you have new link to add or an update for existing information, please make a PR to this document. I hope it will be a collectively maintained source of truth for people working on the project and observers looking to engage more deeply with it

https://github.com/tvanepps/KZG-Ceremony-Resources

**trent_vanepps** 16:58
<@736272529433559132> just seeing this, i am volunteering myself to help with design reviews and input 🙂

**trent_vanepps** 16:59
<@786217377447804988> do i need to be added to the PSE notion in order to comment on the design doc?

**trent_vanepps** 17:02
<@405860945018093609> you have provided a ton of great answers in the design doc! thanks for jumping in there

**chiali** 17:05
I believe that i have set the notion page as public and open for everyone to leave comment

**rachelaux** 18:16
Woohoo! Excited to work with you Trent


### 2022-07-28

**timbeiko** 15:39
**4844 Breakout Room tomorrow (July 29, 14:00 UTC)**
Agenda: https://github.com/ethereum/pm/issues/581
Recording will be posted to YT afterwards, zoom link will be shared in <#595701195843174434>


### 2022-07-29

**chiali** 03:08
<@405860945018093609> I'm starting some design thinking on the experience, I'm reading the Queue Strategy doc you created, 
may I know what will be the average time to wait on the queue when its high traffic time?

**bridge-bot** 03:32
<glamperd> > <glamperd>  It's hard to know, but we're hoping it'll be under an hour. Maybe a few hours. (re @kzg_ceremony_bot: <Chiali> @glamperd I'm starting some design thinking on the experience, I'm reading the Queue Strategy doc you created, 
may I know what will be the average time to wait on the queue when its high traffic time?)


### 2022-08-01

**chiali** 17:53
start draft out some design thinking, user journey in this board, if anyone fancy to follow or add ideas:
https://www.figma.com/file/oRGtI6kDrhCBgfeuF6DyPg?node-id=13:344#238618598

**bridge-bot** 18:00
<trent_vanepps> will review 👍


### 2022-08-02

**chiali** 17:51
did a bit more research about KZG commitment today, thank you <@213402680637259777> your intro to help me understand this better 😆

**trent_vanepps** 19:42
KZG Ceremony Call #5 is thursday 11:30 UTC (7:30 EST)

please add any points you would like to discuss to the agenda <@405860945018093609> <@550420431744794624> <@427491045308235776> / others

https://github.com/ethereum/pm/issues/587


### 2022-08-04

**trent_vanepps** 11:30
starting now ^^

**poojaranjan** 14:53
Recording - https://youtu.be/BDPQBVP6XHs

**chiali** 16:34
<@420951281910284289> I sent you a dm request, I'd like to add you as editor in our figjam, the open session is not ideal for us, since it only work for 24 hrs XD
Today, me and Rachel adding more creative ideas to the board

**trent_vanepps** 18:33
agenda for call #6 on the 18th - please make sure to add progress & discussion points ahead of the call

https://github.com/ethereum/pm/issues/593


### 2022-08-06

**bridge-bot** 16:18
<kevaundray> Here is a document explaining the goals/assumptions and significant design decisions that the trusted setup is based on: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/SJ-08AoT5

**bridge-bot** 16:18
<kevaundray> From this, I don't think we can allow people with 2G connections to participate (See serialisation section), since it would take them too much time to download the json file. I computed it at around 10-20 minutes with a 8-16Kilobytes per second speed, a binary file brings it down to 3-6 minutes but this is still pretty high  imo

**bridge-bot** 16:20
<kevaundray> As mentioned before, one problem with allowing people too long to contribute, is that it could turn into a non-trivial dos vector

**bridge-bot** 16:30
<kevaundray> I have added a python reference implementation here: https://github.com/crate-crypto/ceremony-specs

It does not match with the specs in two places:

- The coordinator does not send update proofs to contributors. This was removed so that the file that contributors receive does not grow linearly with the amount of contributors.
- Added subgroup checks. Currently the specs are doing group checks but not subgroup checks


### 2022-08-08

**bridge-bot** 17:22
<timbeiko> > <timbeiko>  How much can this be compressed with another serialization method? (re @kevaundray: From this, I don't think we can allow people with 2G connections to participate (See serialisation section), since it would take them too much time to download the json file. I computed it at around 10-20 minutes with a 8-16Kilobytes per second speed, a binary file brings it down to 3-6 minutes but this is still pretty high  imo)

**bridge-bot** 17:23
<timbeiko> Could you have the coordinator encode/decode to json (and prove they did it correctly)?

**bridge-bot** 17:23
<CarlBeek> the powers themselves are pseudo random, so we can only compress the data surrounding them

**bridge-bot** 17:24
<CarlBeek> so an efficient binary representation or a well compressed version of the powers should be close to the same size

**bridge-bot** 17:25
<timbeiko> got it

**bridge-bot** 17:26
<kevaundray> > <kevaundray>  You might be able to do file compression, though this does add extra complexity to the contributor because they need to have that decompression algorithm (re @timbeiko: How much can this be compressed with another serialization method?)

**bridge-bot** 17:27
<timbeiko> I was trying to check what the most used smartphones are really quick to get specs but it seems hard to find 😅

**bridge-bot** 17:31
<kevaundray> > <kevaundray>  Ah in the rationale, I proposed in the comments to use Samsung galaxy A13. The reason was because there is another competition whom are targetting roughly the same demographic and they chose this phone as the model (re @timbeiko: I was trying to check what the most used smartphones are really quick to get specs but it seems hard to find 😅)

**bridge-bot** 17:32
<kevaundray> I checked its specs and it does seem pretty powerful, so I'm not convinced I made the right choice there

**bridge-bot** 17:32
<timbeiko> right yeah, it seems like a pretty modern phone

**bridge-bot** 17:32
<timbeiko> but I guess if we are bandwidth limited, then maybe just checking for % of the world with 3G access could be good?

**bridge-bot** 17:33
<kevaundray> > <kevaundray>  Yeah thats a good point (re @timbeiko: but I guess if we are bandwidth limited, then maybe just checking for % of the world with 3G access could be good?)

**bridge-bot** 17:37
<timbeiko> https://www.statista.com/statistics/1228787/3g-mobile-network-coverage-worldwide-by-region/

**bridge-bot** 17:37
<timbeiko> Africa is the worst continent for 3G coverage but still has 82%

**bridge-bot** 17:40
<kevaundray> > <kevaundray>  Do you think that thats enough for us to say that we can ignore 2G? (re @timbeiko: Africa is the worst continent for 3G coverage but still has 82%)

**bridge-bot** 17:40
<timbeiko> I’d want to dig a bit more into it - just found this but I don’t have the time to skim more: https://www.gsma.com/r/wp-content/uploads/2021/09/The-State-of-Mobile-Internet-Connectivity-Report-2021.pdf

**bridge-bot** 17:41
<timbeiko> a very cursory look suggests that most non-3G usage in Sub-Saharan Africa isn’t 2G but “feature phones” which couldn’t contribute anyways

**bridge-bot** 17:41
<timbeiko>
[attachment: file_2.jpg]

**bridge-bot** 17:43
<timbeiko> Page 50 seems to have some interesting nuance 🙂

**bridge-bot** 17:43
<kevaundray> > <kevaundray>  Data-only devices means 2G here? (re @timbeiko: )

**bridge-bot** 17:44
<timbeiko> > <timbeiko>  I doubt it - wouldn’t be 12% in high income countries I think? (re @kevaundray: Data-only devices means 2G here?)

**bridge-bot** 17:45
<kevaundray> > <kevaundray>  Reading that it seems that disallowing 2G connections would completely restrict particular areas like congo (re @timbeiko: Page 50 seems to have some interesting nuance 🙂)

**bridge-bot** 17:46
<timbeiko> I read that differently 😛: even in their worst case examples, 3G penetration is still 50%+ and 2G users seem to care about “voice rather than data”, so would be unlikely to participate?

**bridge-bot** 17:47
<kevaundray> > <kevaundray>  I was reading that 2G is also used for IoT, so maybe thats why its high in those countries. Though I'm not sure (re @timbeiko: I doubt it - wouldn’t be 12% in high income countries I think?)

**bridge-bot** 17:48
<timbeiko> Other interseting stat re: Congo is 4G going from 11%->42%, increasing by more than 3G over the same period, which could imply “people who want to use data are moving to more recent tech"

**bridge-bot** 17:49
<timbeiko> One thing which would make me more confident to completely drop 2G is figuring out how easy it is for someone in, say, Congo, to find someone else with a 3G phone they can use?

**bridge-bot** 17:49
<timbeiko> because you don’t need every user to have a device, you need them to have _access_ to one

**bridge-bot** 17:49
<CarlBeek> yeah i think this is a very reasonable assumption

**bridge-bot** 17:51
<timbeiko> that might also be something we can emphasize in the docs, e.g. it’s safe to have many people share the same device and each make a distinct contribution

**bridge-bot** 17:52
<CarlBeek> you could mobile-tether many devices to one phone too.

**bridge-bot** 17:52
<timbeiko> oh, like 2G devices being tethered to 3GB ones?

**bridge-bot** 17:53
<CarlBeek> well it is unlikely a 2G only device would be able to do the calculations in time anyway

**bridge-bot** 17:53
<CarlBeek> but yeah, a computer of the 2G era connected to a 3G device

**bridge-bot** 17:57
<CarlBeek> keep in mind that we open ourselves to a low-and-slow attack precisely to the degree that we allow for the slowest contributors. in the worst case, every contributor purposefully takes the longest allowable time to respond and that means the overall throughput is limited. (although functionally i don't for-see too much congestion, just temporarily so).


### 2022-08-09

**bridge-bot** 13:03
<kevaundray> Speaking with Carl: 

The Verifier takes in a list of update proofs with the prestate and post-state. However, an equality check is never done to ensure post_state[n] == pre_state[n+1]. This is not right, diverges from the github spec's and will changed. The UpdateProof struct will now hold the post-state and the public key. The prestate will be passed in as an argument.

For reference, See this line: https://github.com/crate-crypto/ceremony-specs/blob/master/srs_updates.py#L17

**bridge-bot** 13:04
<kevaundray> We would still need to do one equality check on the last post-state to ensure it equals to the final SRS

**chiali** 20:50
we started drafting out design wire today,
you can follow the progress here: https://www.figma.com/file/unkVuXE7IEUvNvveL1CvG9/KZG-trusted-setup-ceremony?node-id=98%3A3789

want to give more "magic" vibe to the dashboard, if anyone has sometime to give idea, that will be much appreciated 💕
[attachment: unknown.png]


### 2022-08-10

**trent_vanepps** 18:05
https://twitter.com/NeerajKA/status/1557421818906132480?s=20&t=k_d2NieWri3Opc7kFRgLkQ

**trent_vanepps** 18:06
bookmarking for later


### 2022-08-11

**trent_vanepps** 15:25
special contribution interest inbound to keep in mind for later

> Cryptosat.
> They launch satellites to run nodes in space.
> Barry mentioned that it might be interesting to have a satellite participate in the trusted setup for protodanksharding.


### 2022-08-12

**bridge-bot** 01:57
<Barrywhitehat> Ah not sure its intersting. Its more that i wanted to route this idea to you to see if it is intersting ;)

**bridge-bot** 02:20
<trent_vanepps> gotcha, thanks

**abcoathup** 04:39
Special contributions such as satellites are potentially newsworthy, so generate more attention and more participation to the ceremony.

**bridge-bot** 05:01
<glamperd> > <glamperd>  Their online doco is not extensive, but it says that all communications with the satellite are open to anyone. That's OK as long as we can derive some randomness locally, which doesn't seem like too much to ask. I have reached out to them to find out more. (re @kzg_ceremony_bot: <Trent Van Epps> special contribution interest inbound to keep in mind for later

> Cryptosat.
> They launch satellites to run nodes in space.
> Barry mentioned that it might be interesting to have a satellite participate in the trusted setup for protodanksharding.)

**alex.eth** 13:20
Looks like their first sat went up earlier this year on SpaceX Transporter-5 mission....

**alex.eth** 13:20
https://medium.com/cryptosatellite/cryptosat-launches-crypto1-the-first-cryptographic-root-of-trust-in-space-37dcc324fe65

**alex.eth** 13:21
Arxiv paper: https://arxiv.org/abs/1710.01430


### 2022-08-15

**bridge-bot** 14:27
<kevaundray> @glamperd discussion here on queue management and the contributor pinging the coordinator every X seconds

**bridge-bot** 14:27
<kevaundray> Forwarded from kevaundray: It might make sense to also only require the first 100 people to  ping/pong or something like this? Because if there are 1000 people and each take a minute, then thats 16 hours I'll be waiting in the queue at position 1001, to which I might get kicked if I come offline.

I'm thinking about worse case, though I think its not far fetched to imagine more than 1K people in the queue


### 2022-08-16

**trent_vanepps** 17:02
https://twitter.com/leoyanzon/status/1559572114872606723?s=20&t=IIKG5-2txTCxagqMqzGSVA

**trent_vanepps** 17:03
i don't have ability to respond in depth here, anyone want to jump in?

**potuz** 18:59
It's just the way polynomial commitments work, we all agree in a bunch of points to where we will be evaluating our polynomials. And then we can commit to the value of that polynomial on other points without revealing the polynomial.

**kevaundray** 19:02
I think his question was about why we need to use the KZG polynomial commitment scheme, because in zcash they use a different polynomial commitment scheme which does not need a trusted setup

**potuz** 19:04
> Is not possible to extend this to kzg commitments?

**potuz** 19:05
That looks pretty much like asking if a trusted setup can be avoided in KZG

**kevaundray** 19:05
KZG uses a SRS whereas the scheme that zcash uses only needs a CRS

**kevaundray** 19:06
You would need a different polynomial commitment scheme, though they have different tradeoffs. I haven't looked at DAS to see exactly why we need KZG though, maybe it can be avoided or maybe there is an additional property apart from homomorphism that is assumed

**trent_vanepps** 19:10
just a heads up, I will be OOO during the call this thursday but will add the main attendees as alternate hosts so everyone can still access the meeting. it will record by default

<@550420431744794624> <@405860945018093609> <@427491045308235776>

**albusdompeldorius** 19:15
Vitalik wrote about potentially using inner product arguments (IPAs) instead of KZG commitments here: https://ethresear.ch/t/what-would-it-take-to-do-das-with-inner-product-arguments-ipas/12088

**albusdompeldorius** 19:17
IPAs, which is what Halo in zcash uses, does not rely on a trusted setup.

**trent_vanepps** 19:23
thanks for the link, this is very helpful!


### 2022-08-17

**bridge-bot** 11:20
<glamperd> > <glamperd>  I think it makes sense to only require check-ins for those who are within a couple of hours of the head of the queue, with no requirement to be live in the meantime. (re @kevaundray: It might make sense to also only require the first 100 people to  ping/pong or something like this? Because if there are 1000 people and each take a minute, then thats 16 hours I'll be waiting in the queue at position 1001, to which I might get kicked if I come offline.

I'm thinking about worse case, though I think its not far fetched to imagine more than 1K people in the queue)

**chiali** 13:02
Would like to follow up more detail on this, as it would affected a little on the UX design. 🙂

**chiali** 13:26
thank you <@405860945018093609> for your comments in figma, it helped me a lot.
i'll try to join the sync up meeting tomorrow.

for anyone who is interested to follow UX/UI designs, here is 2 links for you:
user journey, ideation stuff: https://www.figma.com/file/oRGtI6kDrhCBgfeuF6DyPg/KZG-ceremony?node-id=0%3A1
UI mock up: https://www.figma.com/file/unkVuXE7IEUvNvveL1CvG9/KZG-trusted-setup-ceremony?node-id=98%3A3789

**agreed9581** 15:12
Hello mates


### 2022-08-18

**bridge-bot** 00:31
<glamperd> > <glamperd>  I had a brief chat with Yan, Cryptosat’s crypto guy. Trusted setups are exactly the kind of thing Cryptosat was designed for. Our computation sounds feasible. The process would be: we build the computation for their ARM processor; work with them to test on the ground; then schedule a time to upload the code and data to run on the satellite. They have 1 cubesat up, and a couple more with better capabilities launching over the next few months. If this is of interest, I guess the next step would be to explore the commercials. (re @kzg_ceremony_bot: <Trent Van Epps> special contribution interest inbound to keep in mind for later

> Cryptosat.
> They launch satellites to run nodes in space.
> Barry mentioned that it might be interesting to have a satellite participate in the trusted setup for protodanksharding.)

**trent_vanepps** 02:52
Carl should be alternate host for tomorrow's call - if it doesn't work for some reason, whoever hosts, please make sure to record / take some rough notes if possible! 🙏

**bridge-bot** 11:07
<kevaundray> Meeting says waiting for host to start, so there might be a problem.

Here is a new zoom link: 

[Redacted]: I messed up the times on my calendar

**bridge-bot** 11:07
<CarlBeek> doesn’t it start in 22 mins?

**bridge-bot** 11:08
<kevaundray> > <kevaundray>  Oh did I mix up the times? (re @CarlBeek: doesn’t it start in 22 mins?)

**bridge-bot** 11:09
<kevaundray> yep you are right

**bridge-bot** 11:09
<CarlBeek> let’s stick with the original link then

**chiali** 14:03
Hello, it was nice finally to meet you guys, i'm going to do another round of wireframe (med-fidelity) in the coming days, would you guys like to sync up for a in-depth design review with me next week? 

Originally I was planning to do first design review with other designers in EF, but I think I should start with engineer team first, since there are some information I'm not 100% certain yet.

please enter your availability here, along with your email address so you can get the automatic calendar invite.
https://lettucemeet.com/l/j0rNl

<@405860945018093609> <@550420431744794624> <@427491045308235776> <@420951281910284289> 🙏

**bridge-bot** 17:40
<kevaundray> Summary of important points from meeting:

1)  SecBit audit has started and will last for 3/4 weeks

2) Final Transcript will now include the metadata that the user used to authenticate themselves with alongside their contribution. This will be added by the coordinator.

3)  We looked over Chiali's wireframe and UI suggestions. Looks good.

Expanding a bit more:

1) SecBit have also decided to look over the Python implementation. This does not affect their original timeline.

2) An example of this metadata is: "Github: Kev" or "EthAddress: 0xdeadbeed". If a user wants to contribute privately, they will need to create a dummy account on Github or a new Eth address with nonce > 3 for example.

3) It was noted that the UI may require more information from the coordinator, such as geolocation of contributors so that you can have a global map with all of the contributors . This and other extra information required by the contributor will be discussed in the meeting above

**bridge-bot** 17:41
<kevaundray> Next Steps:

- Currently the contributor and coordinator frontend is tightly coupeld with firebase, which will make it harder to audit, work will be done to split this up.

- Start reviewing the documentation for the front-end; front-end here meaning queue management, oAUTH,  the REST API and co-ordinator handoff, amongst other things.

- Once SecBit has finished, modify the codebase/specs with their suggestions

**bridge-bot** 17:43
<kevaundray> (Let me know If I missed anything important; Carl, Chiali, Geoff or anyone else whom was present)


### 2022-08-19

**trent_vanepps** 01:40
Appreciate the notes!

**bridge-bot** 07:31
<nicoserranop> Hi everyone! I'm Nico and I am supporting Geoff with the development of the API server :)

I just caught up with the previous message and hope to be in the next call 😊.

Just one quick question: is there a discord group for this project? Which one is most used?

**kevaundray** 09:50
The telegram channel is linked to the Eth R&D server.You can see it under kzg-ceremony 

The link to the discord is here: https://discord.gg/XhnmqTBz

**chiali** 14:05
it seems we have good overlap for next Wed, 24th, 4pm UTC, <@550420431744794624> <@427491045308235776> <@736272529433559132> 
<@405860945018093609> I will send you an invite so we can meet at 1am UTC 🙂

**chiali** 15:55
<@550420431744794624> sent you a friend request for email address

**abcoathup** 23:05
KZG ceremony call #6 video: https://www.youtube.com/watch?v=6LsVjf9qARI


### 2022-08-24

**aragirtas** 12:06
Hey guys! I attended the KZG-ceremony call #6 for the first time. I'll keep attending for the next ones. I wonder whether there is a deadline for the applications in order to be a participant who contributes the computation of powers of tau.  Is there a document describes the process?

**bridge-bot** 12:09
<kevaundray> > <kevaundray>  There is no application to fill out, the event will run for some large period of time so I'm sure you won't miss out 🙂 Documentation on the process will be made available closer to the event start date (re @kzg_ceremony_bot: <RAM> Hey guys! I attended the KZG-ceremony call #6 for the first time. I'll keep attending for the next ones. I wonder whether there is a deadline for the applications in order to be a participant who contributes the computation of powers of tau.  Is there a document describes the process?)

**aragirtas** 12:11
Thanks a lot for the quick response!

**chiali** 15:02
friendly reminder that UX & Dev sync starts in 1 hour, please see the meeting link in the invite.
<@550420431744794624> <@427491045308235776> <@736272529433559132> 👆 🤓

**rachelaux** 15:35
thanks!

**chiali** 16:01
<@427491045308235776> wanna join?

**bridge-bot** 16:01
<kevaundray> > <kevaundray>  I joined via a google meetup link (re @kzg_ceremony_bot: <Chiali> <@427491045308235776> wanna join?)

**bridge-bot** 16:02
<kevaundray> can you resend the link?

**chiali** 16:02
https://meet.google.com/rud-yjxq-ayn?authuser=0

**chiali** 16:02
sorry about that

**chiali** 17:01
https://meet.google.com/bpo-ptbr-eic?authuser=0

**chiali** 17:01
wow! that's kick hard

**bridge-bot** 18:33
<kevaundray> *Summary of the important points from meeting:*

1)  Landing page should focus on the value of the ceremony and less on the cryptography behind it

2)  POAP should be given after the user has verified that they were included in the final ceremony. 

3)  Remove usage of cookies for returning users who did not contribute

4)  Start an MVP frontend for DevCon which will have the same theme as the final designs


*Expanding:*

1) As a regular user, we want to feel like the activity we are doing is important and explaining the cryptography doesn’t convey this. Instead, we can explain to the user, what impact they will have on the Ethereum ecosystem, if they contribute honestly.

2) There are two attestations for the ceremony that a contributor can make. The first is that they participated in a trusted setup and can be done once they’ve contributed (in the middle of the ceremony). The second is that their participation was included in the final output of the ceremony. This can only be done once the ceremony has completed. We want to incentivise users to come back and share the second attestation and we do this by only giving them the POAP at this stage.

3) Currently in the designs a user can sign in with github/Ethereum and they will need to sign some message in the case of Ethereum. If they do not contribute, and come back again, we use cookies to ensure that they don’t need to sign some message again. 

We can remove cookies by changing the workflow such that when a user signs in, they should be aware that they will immediately be placed into the queue to contribute. We can check if a user has contributed before by checking their ID in the “global” transcript. Noting from the last meeting about the transcript now including oAUTH IDs such as github/Ethereum.

4) With DevCon fast approaching, we want an MVP design and not the final product that we are viewing on figma which will take a consider <clipped message>

**chiali** 18:37
thank you for posting this. 🙂

Design group will now focus on the single web page MVP for dev con.


### 2022-08-25

**bridge-bot** 07:01
<glamperd> > <glamperd>  I'm not sure removing cookies is a good idea. It's fine for the happy case, but in the case where the queue is long and and a user goes offline and comes back later, they'll have to go through the login/metamask popup/sign sequence again. And for a subset of users that might involve getting their ledger out of storage. This could be avoided if the JWT is stored as a cookie. What's the downside? (re @kevaundray: Summary of the important points from meeting:

1)  Landing page should focus on the value of the ceremony and less on the cryptography behind it

2)  POAP should be given after the user has verified that they were included in the final ceremony. 

3)  Remove usage of cookies for returning users who did not contribute

4)  Start an MVP frontend for DevCon which will have the same theme as the final designs


Expanding:

1) As a regular user, we want to feel like the activity we are doing is important and explaining the cryptography doesn’t convey this. Instead, we can explain to the user, what impact they will have on the Ethereum ecosystem, if they contribute honestly.

2) There are two attestations for the ceremony that a contributor can make. The first is that they participated in a trusted setup and can be done once they’ve contributed (in the middle of the ceremony). The second is that their participation was included in the final output of the ceremony. This can only be done once the ceremony has completed. We want to incentivise users to come back and share the second attestation and we do this by only giving them the POAP at this stage.

3) Currently in the designs a user can sign in with github/Ethereum and they will need to sign some message in the case of Ethereum. If they do not contribute, and come back again, we use cookies to ensure that they don’t need to sign some message again. 

We can remove cookies by changing the workflow such that when a user signs in <clipped message>

**bridge-bot** 12:08
<kevaundray> > <kevaundray>  That's a good point about users getting their ledger out of storage if they go offline and come back. I didn't  have strong opinions on this, though that ledger edge case has convinced me that it would hurt a (small/large) subset of users. @CarlBeek can you elaborate on this edge case?

The one unknown in this, is how the queue will progress and I think taking the worse case scenario (very long queues) would make sense here (re @glamperd: I'm not sure removing cookies is a good idea. It's fine for the happy case, but in the case where the queue is long and and a user goes offline and comes back later, they'll have to go through the login/metamask popup/sign sequence again. And for a subset of users that might involve getting their ledger out of storage. This could be avoided if the JWT is stored as a cookie. What's the downside?)

**bridge-bot** 15:11
<CarlBeek> My primary argument is that the easiest and best way to convince everyone that we are not storing any secrets is just to store nothing at all. A website sans metrics and cookies is the best from a safety and auditability standpoint. It means that users can just open the browser dev tools and see that nothing funny is afoot.


That said, I have had to re-login to several services with my hw wallet at it sucks every time. I still think it is preferable to choose better security/auditibility over UX in this case.

**bridge-bot** 15:49
<trent_vanepps> > <trent_vanepps>  thanks for the summary, very useful for me catching up! (re @kevaundray: Summary of the important points from meeting:

1)  Landing page should focus on the value of the ceremony and less on the cryptography behind it

2)  POAP should be given after the user has verified that they were included in the final ceremony. 

3)  Remove usage of cookies for returning users who did not contribute

4)  Start an MVP frontend for DevCon which will have the same theme as the final designs


Expanding:

1) As a regular user, we want to feel like the activity we are doing is important and explaining the cryptography doesn’t convey this. Instead, we can explain to the user, what impact they will have on the Ethereum ecosystem, if they contribute honestly.

2) There are two attestations for the ceremony that a contributor can make. The first is that they participated in a trusted setup and can be done once they’ve contributed (in the middle of the ceremony). The second is that their participation was included in the final output of the ceremony. This can only be done once the ceremony has completed. We want to incentivise users to come back and share the second attestation and we do this by only giving them the POAP at this stage.

3) Currently in the designs a user can sign in with github/Ethereum and they will need to sign some message in the case of Ethereum. If they do not contribute, and come back again, we use cookies to ensure that they don’t need to sign some message again. 

We can remove cookies by changing the workflow such that when a user signs in, they should be aware that they will immediately be placed into the queue to contribute. We can check if a user has contributed before by checking their ID in the “global” transcript. Noting from the last meeting about the transcript now including oAUTH IDs such as github/Ethereum.

4) With DevCon fast approaching, we want an MVP  <clipped message>


### 2022-08-26

**chiali** 15:42
inviting tkmct/Takamichi here.
he will be join the force to help on front-end, one of best developer from PSE team.
I'm planning to brief him early next week before our bi-weekly.

**tkmct** 16:17
Thank you Chiali for the introduction!
Hi, I'm Takamichi👋


### 2022-08-27

**jochembrouwer** 13:21
Hi all, I'm not sure if this is related, but are you all aware of the DNSSec ceremony? Might very well be knocking on an open door 🙂 https://www.stackscale.com/blog/root-dnssec-ksk-ceremony/


### 2022-08-31

**trent_vanepps** 20:16
thanks for the link, but i don't think this is a fit for what we're trying to accomplish


### 2022-09-01

**bridge-bot** 07:00
<CarlBeek> Hey all,

Unfortunately I'm not going to be able to make tomorrow's call as it is at 04:30 am for me. I will catch up via the recording and post a text update here too.

**poojaranjan** 16:56
**KZG-Ceremony Breakout Call #7**
https://youtu.be/ga78qx7TQvc


### 2022-09-02

**chiali** 15:22
hello here, I'm a little confusing about the approaches for dev con vs public version, i think yesterday we briefly talked, but it seems didn't have final conclusion.

here is the 2 approaches in visual explanation,
I have the impression as we are building in approach #1, want to make sure everyone is on the same page.

if too small for you, here is the link: https://www.figma.com/file/oRGtI6kDrhCBgfeuF6DyPg?node-id=284:511#259096923
[attachment: unknown.png]

**trent_vanepps** 15:26
the intent is that early contributions will still be valid, so i'd say #1

**trent_vanepps** 15:27
<@427491045308235776> or <@550420431744794624> should confirm though!

**chiali** 15:27
yes, please 👆

**bridge-bot** 15:36
<kevaundray> > <kevaundray>  In #1 I interpret it as, the ceremony would be ongoing even after devcon with the mvp, so it doesn't stop until the public version is done (re @kzg_ceremony_bot: <Trent Van Epps> [reply]: the intent is that early contributions will still be valid, so i'd say #1)

**bridge-bot** 15:36
<kevaundray> Whereas I was under the impression that we wanted also to demo the ceremony ending and then contributors being able to verify that their contribution was included.

The previous contributions can then be preserved by restarting from where the MVP left off in a few months

**bridge-bot** 15:41
<kevaundray> You could still verify that your contribution was included in the most updated transcript and have the ceremony continue at dev con. 

Though we may want to advise people to not do this when the real ceremony starts or just not expose that endpoint in the public version, as we want to emphasise that you should verify that your contribution is included in the final transcript that everyone agrees to use, ie its a two step process

**chiali** 16:10
apart of the approach, we will need to figure out some logistic as well,  for ex:
how do we plan to give out the code for mvp?
if using approach #2, how do we plan to inform early contributor about the public release version and some instruction? 🤔

**chiali** 16:25
if i look at the plans, it does sounds like approach #2, <@550420431744794624> could you confirm with us?
just want to make sure everyone is on same page 😅 🤓 🙏
[attachment: unknown.png]

**bridge-bot** 17:26
<CarlBeek> no, there is no intention to demo the ceremony ending at devcon. imo it’s not worth the dev time and community confusion of ending something that we will be continuing anyway.

**bridge-bot** 17:27
<CarlBeek> i do want to extract an intermediate output transcript for client teams to have for testing, but i don’t want to give the impression that anything  is final

**bridge-bot** 17:28
<CarlBeek> i’ve already had several people reach out to me worried that they missed the contribution or some kind of sign up process. there is lots of confusion out there already

**bridge-bot** 17:52
<trent_vanepps> > <trent_vanepps>  same - other than having a mailing list, we can just tell people to keep an eye out, it will be very public for a few months (re @CarlBeek: i’ve already had several people reach out to me worried that they missed the contribution or some kind of sign up process. there is lots of confusion out there already)

**bridge-bot** 18:46
<kevaundray> > <kevaundray>  This is a fair point, re confusion. Its still beneficial to show the act of the verifying your contribution in the demo, though as mentioned above, this may also lead to confusion since in the public version, you verify once the ceremony has completed (re @CarlBeek: no, there is no intention to demo the ceremony ending at devcon. imo it’s not worth the dev time and community confusion of ending something that we will be continuing anyway.)

**bridge-bot** 19:00
<CarlBeek> i don’t want this to be a demo, i’d like to make it the start of the actual ceremony

**bridge-bot** 19:02
<trent_vanepps> > <trent_vanepps>  right, that was my assumption as well. the only "demo" characteristics is that it's gated. but the gated output should be folded into the public portion (re @CarlBeek: i don’t want this to be a demo, i’d like to make it the start of the actual ceremony)

**bridge-bot** 19:03
<trent_vanepps> we could point people towards the protocol support google group? i think there's a good reason to announce there - that way we can have people sign up in advance

**bridge-bot** 19:04
<kevaundray> > <kevaundray>  Ah okay, I was under the wrong assumption. Then the UI will not need to show verification if its just to showcase the start of the ceremony (re @trent_vanepps: right, that was my assumption as well. the only "demo" characteristics is that it's gated. but the gated output should be folded into the public portion)

**bridge-bot** 19:09
<CarlBeek> it’s mostly about drawing attention to the ceremony itself and how “easy” it is to participate

**chiali** 20:53
thank you guys~~
so the approach we are taking is #1, this is very helpful for me,
I will continue to mock up the UI🙏


### 2022-09-03

**bridge-bot** 19:43
<CarlBeek> one interesting idea @Recmo came up with is to implement an aggressively short queue (say max 4 participants) and everyone else just keeps trying to get in from a lobby. it means we don’t have to track many people and their progress through the queue and contributors don’t have to keep their pc online for hours once they enter the queue.

**bridge-bot** 20:00
<kevaundray> > <kevaundray>  This doesn't seem like great UX for the clients when a lot of people want to come online. I'm also not sure about how one would rate limit contributors in this context either as this desigm seems to encourage clients to keep pinging the API to get in.

With the new strategy we discussed this week, the coordinator only keeps track of K members in the queue instead of every member in the queue, so every K+1 member and above can go offline as they please. I can see some problems with this approach too in terms of UX, for example if the queue goes fast in some places and slow in others.

For clients going offline, Instead of kicking we _could_ push them to the back of the queue with a strike? (re @CarlBeek: one interesting idea @Recmo came up with is to implement an aggressively short queue (say max 4 participants) and everyone else just keeps trying to get in from a lobby. it means we don’t have to track many people and their progress through the queue and contributors don’t have to keep their pc online for hours once they enter the queue.)

**bridge-bot** 20:36
<CarlBeek> i think the point is the ux is not all that different between a fifo queue where you only get to participate in 8 hours time and lobby where you probabilistically get in in 8 hours. especially because most people are not going to keep their machine from going asleep for 8 hours

**bridge-bot** 20:49
<kevaundray> > <kevaundray>  Yeah I think most people will not keep their machine on for long hours too. Most likely they will turn it off while going to sleep.

Re the ux, in the first case you are guaranteed a slot to participate,  while in the second case its more of a race where you will need to take into account when other participants are likely going to come online as you want to avoid peak times. Given that the ceremony will be international, I'm not actually sure when peak time will be. For me, these are two different user experiences (re @CarlBeek: i think the point is the ux is not all that different between a fifo queue where you only get to participate in 8 hours time and lobby where you probabilistically get in in 8 hours. especially because most people are not going to keep their machine from going asleep for 8 hours)

**bridge-bot** 21:01
<kevaundray> Taking a step back, the problem we are trying to solve here is a queuing system which is not going to easilly DoS the coordinator but also gives flexibility to contributors so they can eventually contribute before _some_ deadline. The probabilistic nature of the second approach seems like its solving the first problem for the coordinator but at the expense of the second.

The biggest unknown for us, is what the traffic will be like for the queue. So I always tend to keep in mind the worse case:

- Queue is large
- Contributors are still being added very quickly
- A majority of contributors are taking up the max alloted time either intentionally or due to device constraints

No approach will do great here, as most of these factors cannot be controlled, or predicted I think

**bridge-bot** 22:04
<CarlBeek> my point is, with a long queue, you are effectively not guaranteed a slot if the average user is not capable of keeping themselves online for extended periods.

**bridge-bot** 22:06
<CarlBeek> i imagine the queue to blow up when someone prominent draws attention to it and then the majority of those users to drop from the queue when it is their time to contribute hours later which also means queue time estimates become untrustworthy

**bridge-bot** 22:08
<CarlBeek> also, the _some_ deadline for inclusion is on the scale of months, not hours

**bridge-bot** 23:48
<kevaundray> Yeah I think in the worse case, long queue times are unavoidable. 

Where this approach has its advantage is that someone in America will not need to wait for the queue being congested from the contributors in Europe, since there is only a lobby with four slots. 

If someone prominent draws attention to this, I think both strategies will have problems:

- Lobby suggestion will have users continuosly pinging the coordinator trying to join the lobby whom I assume will give up after hours also (I'm guessing that those in countries where data is not cheap or internet connections are bad, will most likely give up sooner)

- K top people suggestion; the wait times become hours and the queue becomes congested (Users will be kicked from the queue after waiting for hours if they go into the top K spot and go to sleep)


### 2022-09-04

**bridge-bot** 00:02
<kevaundray> Hmm for me its the fact that contributors are battling for a spot to contribute, I think its more reasonable for us to find parameters such that the queue is not congested by people who go offline and contributors should give themselves enough time to contribute (We can give them an upper bound/worse case estimate).

For example, If there are 10K people in the queue for example and it is 10PM, they should join the next day. Moreover, the coordinator will be be requesting that the top K people ping every X seconds, so those who have gone offline should be cleaned up well before they even reach the front of the queue.

If we say that the top 1K needs to ping every 30 seconds, and all 10K of these contributors have gone to sleep, then it will take 10*30 seconds to remove all 10K offline contributors for example.

Saying that I do think the lobby approach will have faster process times, because I assume that those who get into the lobby will have good internet connections, which (maybe falsely) I assume correlates with good hardware. (They could also just be closer to the coordinator server)

**bridge-bot** 01:59
<Recmo> My reasoning is that the only thing that matters is that at any given moment someone is participating, i.e. %time utilized. You only need a very short queue to coordinate and eliminate gaps between participants. So with a very short queue and alwys people in the lobby, reach this goal.

**bridge-bot** 02:00
<Recmo> How people coordinate outside of this small queue I would defer to the social layer. Let people self-regulate. Show a nice graph of what the busy hours are (i.e. #people in lobby) at different times in the day. Show a github-commit-history style chart over time, etc.

**bridge-bot** 02:02
<Recmo> Lobby count can be a heuristic. It doesn't really matter how accurate it is. Just need some busyness feedback to the people.

**bridge-bot** 02:03
<Recmo> I don't expect a lot of users to want to wait hours in line. I wouldn't. The ceremony is going to last months, I'll just check back in a week.

**bridge-bot** 02:06
<Recmo> If I try to participate a couple times during the three months and each time the lobby is super crowded and I give up, then the busy% must have been enormous and the ceremony a success without me.

**bridge-bot** 02:09
<Recmo> I don't think contributors are battling for a spot. There is an abundance of spots during the n weeks this thing will run. It's a matter of spreading load out over weeks. The 8h queue case is imho not very relavant for this.

**bridge-bot** 02:12
<glamperd> I like the lobby + short queue idea. We will need to defend against those attempting to game it by frequently pinging. We could have rate limits to deter that.

**bridge-bot** 02:14
<Recmo> Basic DDOS procection, but who cares if someone elbows their way in? Let them fight it out, contribute, and GTFO. They'll be done after a week, if not the first day.

**bridge-bot** 02:18
<Recmo> I guess there's some status in being one of the first contributors. We can keep that in check by launching silently and inviting people slowly before we publically ask.

**bridge-bot** 02:19
<Recmo> The assumption I'm working from is that there's plenty of time for every one to participate and we need to communicate that there's no need to rush into it. These are not devcon tickets, there's enough for everyone.

**bridge-bot** 12:11
<kevaundray> > <kevaundray>  Yeah I agree, though I don't think the wait times are mitigated with this approach. If I want to participate while other people want to participate, then I could also be waiting for long hours. In this case, its more of an active wait, where I'm trying to get in, every few hours.

If I rephrase the idea as a max queue size, I'd be okay with it, if the upper bound was something like six hours in the worse case. So given that each participant will have a maximum time of 2 minutes, the queue size would be ~200.

This would mean that if you are in a country where the internet is really bad, you are only competing for a position if the queue is long, in that case you can come back. This differs from having a max size which is more skewed towards time utilised where one could be competing for a position in the average case (re @Recmo: I don't expect a lot of users to want to wait hours in line. I wouldn't. The ceremony is going to last months, I'll just check back in a week.)

**bridge-bot** 12:12
<kevaundray> > <kevaundray>  Ah thats a good point, I was not under this assumption because we don't know how many people will be contributing, so I just took the worse case scenario (re @Recmo: The assumption I'm working from is that there's plenty of time for every one to participate and we need to communicate that there's no need to rush into it. These are not devcon tickets, there's enough for everyone.)

**bridge-bot** 12:17
<kevaundray> Under that assumption, I'd agree with the statement that we should prioritise time utilised.  I guess to first confirm or invalidate that assumption, we'd need to jot down a goal for number of participants and how long the ceremony will run for

**bridge-bot** 12:18
<kevaundray> Throwing some numbers out there; 100K in 6 months?

**bridge-bot** 14:17
<dannyryan> Min 5k, max 200k
(Just really core Ethereum, extended Ethereum and even good external marketing)

Min 3 months, max 1 year
(Ceremony is delayed and 4844 production engineering is well underway, ceremony is launched significantly before 4844 prod engineering starts in earnest)

**bridge-bot** 14:28
<kevaundray> With those numbers, that leaves plenty of time:

- 3 months is roughly 130K minutes
- Assume that each person will take 5 minutes to contribute (this is extremely conservative to account for bad actors wasting time)

Then 3 months will fit in 25K participants atleast, in one year it would be atleast 100K

**bridge-bot** 14:29
<kevaundray> I assume that there is a constant influx of contributors because if there is not, then there is no queue contention anyways and we have a different problem in that case; trying to get a minimum number of contributors

**bridge-bot** 15:04
<Recmo> my mental model is there will be peak hours and empty hours during each day. when the daily busy% starts to sag we can PR more people in. But honestly I have zero idea on how much attention this will draw.


### 2022-09-07

**trent_vanepps** 16:20
https://twitter.com/samrags_/status/1567540160908361728

**nicoserranop** 16:23
https://tenor.com/view/book-of-boba-fett-the-mandalorian-this-is-the-way-the-book-of-boba-fett-mandalorian-gif-24825263

**chiali** 18:19
<@427491045308235776> what status or info of coordinator can send? online, offline?  😅

**bridge-bot** 18:23
<kevaundray> > <kevaundray>  Do you mean what information can the coordinator send to clients? (re @kzg_ceremony_bot: <Chiali> <@427491045308235776> what status or info of coordinator can send? online, offline?  😅)

**chiali** 18:23
yep~i have this in the ui, wonder what other status i can mock up  🙂
[attachment: unknown.png]

**bridge-bot** 18:27
<kevaundray> > <kevaundray>  I can publish a document to show you what the new endpoints are, in particular what /status will return (re @kzg_ceremony_bot: <Chiali> [reply]: yep~i have this in the ui, wonder what other status i can mock up  🙂
https://cdn.discordapp.com/attachments/974028042257190933/1017138120866664468/unknown.png)

**bridge-bot** 18:30
<kevaundray> Here is the new document with the lobby idea etc that was mentioned, the /status endpoint is what you call to get status information on the ceremony

https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/rJxSMY5Js#Info

**bridge-bot** 18:36
<kevaundray> Some Notes:

-For OAuth, I assume that one is familiar with the Authorisation code flow (theres plenty of documentation out there on it and its pretty standard)

- After a participant contributes, the coordinator will give the contributor a receipt which is just an encoded JWT token. This solves the problem of the coordinator saying the contribution was good, but then later just throws it away.

- There is no lobby/leave endpoint but maybe that should be added.

- We no longer require the client to keep pinging the coordinator when they start contributing and periodically while contributing. Once they get the contribution spot, they have a deadline to contribute and send the new state back

- ^ So clients only ping to try and get into the contribution spot from the lobby

- I removed JWT usage for endpoint authorisation. Its only used for authentication and as a convenient way to transfer information in a canonical format

**bridge-bot** 18:38
<kevaundray> Things I have not specified:

- I am yet to specify the asymmetric JWT algorithm to use. It defaults to HMAC which is wrong

- I also did not specify the criteria needed for a github/Ethereum account to be valid (
I think for Github, we said a commit from April and Ethereum nonce > 3)

- We also discussed blocking anyone that goes over the deadline to contribute

- Adding the country location of the IP Address

**chiali** 18:48
thank you ser.

**chiali** 18:51
<@667218411440308235> 👆  🙂

**bridge-bot** 18:54
<kevaundray> > <kevaundray>  Np, the receipts list is based on what was discussed in the design meeting. I guess the important thing here from the UI perspective is to remove the usage of the word "queue" as there is no longer one.

Paraphrasing Carl; Its like a game lobby where you wait until its your turn to play (re @kzg_ceremony_bot: <Chiali> thank you ser.)

**chiali** 18:58
got ya~
but its still first come first serve? i was following a bit the conversation last week but not sure if i get it 100% 😅

**bridge-bot** 19:01
<kevaundray> > <kevaundray>  Ah nope, so that would imply some sort of queueing strategy. 

I can get into the lobby last and contribute before you, if I request the spot at exactly the moment it gets freed up. So once I am in the lobby its fair game as to whoever gets the spot

Ideally you do not wait for a long time, unless the lobby is always super crowded and you are super unlucky (re @kzg_ceremony_bot: <Chiali> [reply]: got ya~
but its still first come first serve? i was following a bit the conversation last week but not sure if i get it 100% 😅)

**chiali** 19:04
in this logic, we wont be able to let user know when the spot they request will be free up, right? or we actually can 🤓

**bridge-bot** 19:06
<kevaundray> > <kevaundray>  Yeah thats correct, you won't be able to tell them exactly when they will be able to reserve the spot. I think you can only say something like "Polling for contribution spot" like in games where you are in the lobby and it just says "Finding a match" (re @kzg_ceremony_bot: <Chiali> [reply]: in this logic, we wont be able to let user know when the spot they request will be free up, right? or we actually can 🤓)

**chiali** 19:07
🕹️

**bridge-bot** 19:19
<kevaundray> Another benefit of the lobby narrative, is that if the coordinator shuts down, you don't need to save the lobby because its a lobby and not some ordered queue where users might be expecting to be brought back to their original position. 

This along with the fact that theres plenty of time for users to contribute means that its reasonable to expect users to just re-enter the lobby at some later date.

RE choosing lobby size; I did not specify anything in that doc because the coordinator needs to flush inactive participants from the lobby every X seconds and this requires a linear scan of the lobby, so the bigger the lobby the longer the coordinator needs to hold the RWLock on the lobby

**chiali** 19:28
oh, another question i have, with the lobby style, do we still have the same logic if user didn't come back online for a while (many hours), they just basically lost the chance to participate?

**bridge-bot** 19:33
<kevaundray> > <kevaundray>  I think in essence yes, once you sign-in you are immediately in the lobby and you should be polling the coordinator every X seconds to get a spot. 

If you don't do this, you get kicked but as specified currently its not forever.

If you manage to get the spot to contribute, you have ~3 Minutes to contribute, if you do not contribute within the three minutes, then you get kicked forever (re @kzg_ceremony_bot: <Chiali> oh, another question i have, with the lobby style, do we still have the same logic if user didn't come back online for a while (many hours), they just basically lost the chance to participate?)

**chiali** 19:42
Thank you, very helpful info. I captured these in my figma 🙂

**chiali** 19:43
teaser for some visual updates I made in the past days
[attachment: unknown.png]

**trent_vanepps** 20:57
this is looking great!, love the aesthetic progress. sorry i haven't given feedback recently, Merge stuff taking up time

**bridge-bot** 22:35
<Recmo> > <Recmo>  A priority queue will solve turn that linear scan into something log n. But this is not going to be exact so we could even do approximations like `lobby_occupancy = polling_frequency_ema * polling_interval`. Constant time 😄 (re @kevaundray: Another benefit of the lobby narrative, is that if the coordinator shuts down, you don't need to save the lobby because its a lobby and not some ordered queue where users might be expecting to be brought back to their original position. 

This along with the fact that theres plenty of time for users to contribute means that its reasonable to expect users to just re-enter the lobby at some later date.

RE choosing lobby size; I did not specify anything in that doc because the coordinator needs to flush inactive participants from the lobby every X seconds and this requires a linear scan of the lobby, so the bigger the lobby the longer the coordinator needs to hold the RWLock on the lobby)

**bridge-bot** 22:38
<Recmo> Obviously gameable by modifying client side polling interval, but that can be mitigated with standard rate limiting techniques (which we should have anyway).

**bridge-bot** 22:42
<kevaundray> > <kevaundray>  I think we were getting rid of any sort of queue or ordering of the people in the lobby, though it could be that with a lobby size of 20K this linear scan will be okay if done every 10-30 seconds for example (re @Recmo: A priority queue will solve turn that linear scan into something log n. But this is not going to be exact so we could even do approximations like lobby_occupancy = polling_frequency_ema * polling_interval. Constant time 😄)

**bridge-bot** 22:50
<kevaundray> > <kevaundray>  Here is a short document now specifying the asymmetric JWT algorithm to use: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/S1KeSFUgi (re @kevaundray: Things I have not specified:

- I am yet to specify the asymmetric JWT algorithm to use. It defaults to HMAC which is wrong

- I also did not specify the criteria needed for a github/Ethereum account to be valid (
I think for Github, we said a commit from April and Ethereum nonce > 3)

- We also discussed blocking anyone that goes over the deadline to contribute

- Adding the country location of the IP Address)

**bridge-bot** 22:51
<kevaundray> Went with PS256 as RS256 has had an attack in the past due to wrong implementations which we cannot guarantee against, ECDSA has a known nonce reuse problem that would ideally be nice to avoid and edDSA doesn't have widespread support in many jwt libraries on jwt dot io


### 2022-09-08

**chiali** 01:44
🙂
 no problem, i'm trying to do as much as I can, then the magic wand will be on Takamichi's hand 🙂

**bridge-bot** 11:38
<glamperd> > <glamperd>  I have had feedback saying that the term 'coordinator' implies a somewhat powerful role, and a term than conveys a purely mechanical function would be better. Say, sequencer, or validator. (re @kevaundray: Here is the new document with the lobby idea etc that was mentioned, the /status endpoint is what you call to get status information on the ceremony

https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/rJxSMY5Js#Info)

**bridge-bot** 11:54
<CarlBeek> Oh interesting! I like “sequencer” as an alternative. We can save “validation” as a name for checking the transcript after the fact

**bridge-bot** 12:03
<kevaundray> > <kevaundray>  Yeah this makes sense, I think I put sequencer in the introduction (re @glamperd: I have had feedback saying that the term 'coordinator' implies a somewhat powerful role, and a term than conveys a purely mechanical function would be better. Say, sequencer, or validator.)

**bridge-bot** 12:04
<kevaundray> > <kevaundray>  Here is a link to an implementation of these API endpoints : https://github.com/crate-crypto/kzg-coordinator-rest-api (re @kevaundray: Here is the new document with the lobby idea etc that was mentioned, the /status endpoint is what you call to get status information on the ceremony

https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/rJxSMY5Js#Info)

**bridge-bot** 12:06
<kevaundray> In terms of complexity, I think the coordinator code should be around 1K lines of code. You won't be able to run it without the OAuth client secret, but you can test endpoints using this url : kzg-ceremony-poc.fly.dev

I need to add an additional endpoint to the document, so that clients can download the JWT public key in order to verify signatures from the coordinator.

Its currently here: https://kzg-ceremony-poc.fly.dev/info/jwt

**bridge-bot** 14:25
<Recmo> > <Recmo>  Can you make the repo public? I can not see it. (re @kevaundray: Here is a link to an implementation of these API endpoints : https://github.com/crate-crypto/kzg-coordinator-rest-api)

**bridge-bot** 14:26
<Recmo> Here's the sequencer we are working on: https://github.com/recmo/kzg-ceremony-coordinator

**bridge-bot** 14:27
<Recmo> And here's the client side wasm under development: https://github.com/worldcoin/kzg-ceremony-participant

**bridge-bot** 15:27
<kevaundray> > <kevaundray>  Oh sorry, my mistake. Should be public now (re @Recmo: Can you make the repo public? I can not see it.)

**bridge-bot** 15:38
<kevaundray> > <kevaundray>  Skimmed the code, nice to see you also using axum 🙂 

One suggestion I'd say is to not directly have any curve related code in the coordinator crate like arb_fr. The coordinator only needs to care about the state transition from one state to another state. That `stat`e itself can be anything, as long as the coordinator can check the transition.


So something like this could be an interface:

```

fn default_state() -> State
fn check_state_transition(current_state : State, new_state : State, witness : Witness) -> bool```



With that in mind, we can probably remove the part where the coordinator contributes first before launching the server, or maybe I'm misinterpretting that part? (re @Recmo: Here's the sequencer we are working on: https://github.com/recmo/kzg-ceremony-coordinator)

**bridge-bot** 15:45
<kevaundray> Were there any questions/concerns on the rest API document, re authorisation or endpoints, etc?

**chiali** 19:36
Hi I took closer look on the lobby style, and would like to add a small step right before let user get in the lobby.
my main concern is if the lobby reaches max. size, we should still allow user to sign in.
the thinking is in the official version, i'm planning to have "my account" page where user can view their attestation and share on social.
also it will feel softer on the flow, instead of reject them right away.

the flow i'm thinking:
- user sign in (doesn't matter if lobby reaches max. limit)
- user choose to contribute, or user choose to see my account
-- user choose to contribute, then - user see the lobby status (whether its full or not full)
-- user see lobby has free slot - input random secret - get in lobby
((the rest is the same from Kev's doc)
see flow chart here: https://www.figma.com/file/oRGtI6kDrhCBgfeuF6DyPg?node-id=302:471#262481862
[attachment: unknown.png]

**bridge-bot** 19:52
<kevaundray> > <kevaundray>  To clarify, currently when a user logs in, they are placed into the lobby immediately and will need to start periodically pinging the coordinator for a spot to contribute. This means that a user cannot login if the lobby is full.

With this change, a user can login and be in a third state where they are not in the lobby, and as such they are not under pressure to start pinging the coordinator for a spot to contribute. Also since users are not immediately placed into the lobby, any amount of users can login even if the lobby is full (re @kzg_ceremony_bot: <Chiali> Hi I took closer look on the lobby style, and would like to add a small step right before let user get in the lobby.
my main concern is if the lobby reaches max. size, we should still allow user to sign in.
the thinking is in the official version, i'm planning to have "my account" page where user can view their attestation and share on social.
also it will feel softer on the flow, instead of reject them right away.

the flow i'm thinking:
- user sign in (doesn't matter if lobby reaches max. limit)
- user choose to contribute, or user choose to see my account
-- user choose to contribute, then - user see the lobby status (whether its full or not full)
-- user see lobby has free slot - input random secret - get in lobby
((the rest is the same from Kev's doc)
see flow chart here: https://www.figma.com/file/oRGtI6kDrhCBgfeuF6DyPg?node-id=302:471#262481862
https://cdn.discordapp.com/attachments/974028042257190933/1017518833675800729/unknown.png)

**chiali** 19:55
Thank you Kev for adding up this detail 🙂

**bridge-bot** 20:05
<kevaundray> I don't have strong opinions on either approach tbh. The change would entail adding a new endpoint /lobby/join and the coordinator would need to keep a separate list of users who are not in the lobby but are signed in.

@CarlBeek and @trent_vanepps what were your thoughts?


### 2022-09-09

**bridge-bot** 00:37
<nicoserranop> Hi all :) I was working on an coordinator API server in NodeJS but I think the Rust approach is more secure. In case it is useful for you, here is the repository:

https://github.com/zkparty/trusted-setup-api

The documentation is here:

https://hub.apitree.com/NicoSerranoP/Trusted-Setup-API/


I was using artillery.io to test the API with multiple requests and user flows. It is super useful and when we have the Rust coordinator finished I could help out setting up Artillery to test it :D

**bridge-bot** 11:11
<Recmo> > <Recmo>  Ha, that’s all benchmark code. Server is not implemented, but the crypto code is pretty much done with optimizations, benches and tests. (re @kevaundray: Skimmed the code, nice to see you also using axum 🙂 

One suggestion I'd say is to not directly have any curve related code in the coordinator crate like arb_fr. The coordinator only needs to care about the state transition from one state to another state. That state itself can be anything, as long as the coordinator can check the transition.


So something like this could be an interface:


fn default_state() -> State
fn check_state_transition(current_state : State, new_state : State, witness : Witness) -> bool


With that in mind, we can probably remove the part where the coordinator contributes first before launching the server, or maybe I'm misinterpretting that part?)

**bridge-bot** 11:13
<Recmo> Crypto is also all in a separate library, so easy to integrate in a coordinator server or (wasm) client.

**bridge-bot** 11:13
<CarlBeek> > <CarlBeek>  I would prefer not to offer this and just make the lobby size massive (64 or 128k) something we'll feasibly not hit (so we don't need to implement the UX for it) (re @kevaundray: I don't have strong opinions on either approach tbh. The change would entail adding a new endpoint /lobby/join and the coordinator would need to keep a separate list of users who are not in the lobby but are signed in.

@CarlBeek and @trent_vanepps what were your thoughts?)

**bridge-bot** 11:20
<Recmo> @kevaundray @CarlBeek  are you available for a call today?

**bridge-bot** 11:25
<kevaundray> > <kevaundray>  Yep, I guess that code will be moved into the crypto crate? (re @Recmo: Ha, that’s all benchmark code. Server is not implemented, but the crypto code is pretty much done with optimizations, benches and tests.)

**bridge-bot** 11:29
<Recmo> no, it can be removed

**bridge-bot** 11:29
<kevaundray> > <kevaundray>  I think Chiali's point was not about the UX of users not being able to login with a full lobby, but about the fact that once users login, they need to start pinging the coordinator for a spot. (So there is no state where you login and then choose to join the lobby)

I don't know how beneficial this state of being logged in, I just get the impression that its a more relaxed UX, which may or may not be what we are looking for (re @CarlBeek: I would prefer not to offer this and just make the lobby size massive (64 or 128k) something we'll feasibly not hit (so we don't need to implement the UX for it))

**bridge-bot** 11:31
<kevaundray> > <kevaundray>  Does 3PM or 4PM UTC work? (re @Recmo: @kevaundray @CarlBeek  are you available for a call today?)

**bridge-bot** 11:33
<Recmo> I can do 3. Can we do earlier?

**bridge-bot** 11:35
<CarlBeek> i would also prefer earlier

**bridge-bot** 11:43
<kevaundray> > <kevaundray>  I can do 2:30PM UTC (re @Recmo: I can do 3. Can we do earlier?)

**bridge-bot** 11:47
<Recmo> @philzip Grzegorz Marcin should also join if they can, we’re all working on coordinator/participant at the moment.

**bridge-bot** 11:48
<philzip> > <philzip>  yes works! (re @Recmo: @philzip Grzegorz Marcin should also join if they can, we’re all working on coordinator/participant at the moment.)

**chiali** 13:48
yeah, 
if we can increase the size of lobby, then one issue is gone.
but still if user login, then we through them right into lobby, it feels harsh.
also there is pre-step (input secret), I believe we want them to enter before get into the lobby.
making good UX is also = making the good technology shine, so how about I make lo-fi prototype for option A (as 2 state) option B (as 3 states, like what I propose) then we can see which one feels better?
<@550420431744794624> <@427491045308235776> 😄

**bridge-bot** 14:03
<kevaundray> > <kevaundray>  For the random secret part, we'd need to tell users that before they login they need to keyboard smash for some user entropy. 

Because once they enter the lobby, they need to keep pinging the coordinator, and if they get the contribution spot immediately, they would be wasting time entering entropy (re @kzg_ceremony_bot: <Chiali> [reply]: yeah, 
if we can increase the size of lobby, then one issue is gone.
but still if user login, then we through them right into lobby, it feels harsh.
also there is pre-step (input secret), I believe we want them to enter before get into the lobby.
making good UX is also = making the good technology shine, so how about I make lo-fi prototype for option A (as 2 state) option B (as 3 states, like what I propose) then we can see which one feels better?
@Carl @Kev 😄)

**bridge-bot** 14:05
<nicoserranop> > <nicoserranop>  Can I join too just to hear? 😊 2:30pm UTC is in 30 minutes right? (re @Recmo: @philzip Grzegorz Marcin should also join if they can, we’re all working on coordinator/participant at the moment.)

**bridge-bot** 14:06
<kevaundray> > <kevaundray>  Yep in 24 minutes (re @nicoserranop: Can I join too just to hear? 😊 2:30pm UTC is in 30 minutes right?)

**bridge-bot** 14:29
<CarlBeek> @Chiali, if you feel strongly about the login -> then enter entropy -> participate flow, we can just can mask it via the website by having the user login,m then contribute entropy (just sit idle in the lobby), then start pinging

**bridge-bot** 14:29
<Recmo> Zoom link: https://worldcoin.zoom.us/j/98468874553

**bridge-bot** 14:30
<philzip> > <philzip>  asking for passcode (re @Recmo: Zoom link: https://worldcoin.zoom.us/j/98468874553)

**bridge-bot** 14:31
<kevaundray> 047475

**chiali** 14:37
that sounds good~~i know we can do something there for simulate the softer flow.
thank you for bringing up this solution!
Takamichi will need to know how to "mask it" tho

**bridge-bot** 14:46
<CarlBeek> the aforementioned sdk: https://github.com/ethereum/kzg-ceremony-specs/blob/master/sdk.md

**bridge-bot** 15:04
<CarlBeek> @kevaundray, what repos do we need under `ethereum/kzg-ceremony-` if we start off your codebase?

**bridge-bot** 15:41
<kevaundray> > <kevaundray>  Just this one, as cli code has not been pushed

https://github.com/crate-crypto/kzg-coordinator-rest-api (re @CarlBeek: @kevaundray, what repos do we need under ethereum/kzg-ceremony- if we start off your codebase?)

**bridge-bot** 15:42
<kevaundray> If anyone needs the CLIENT_ID and CLIENT_SECRET for OAuth right now, please send me a dm

**bridge-bot** 15:43
<Recmo> Can we rename it `kzg-ceremony-sequencer`?

**bridge-bot** 15:44
<CarlBeek> yeah, i think that's fair

**bridge-bot** 15:44
<kevaundray> > <kevaundray>  Yep thats a good point. Can do it after the move I think (re @Recmo: Can we rename it kzg-ceremony-sequencer?)

**chiali** 15:44
i really like "sequencer" this term ❤️

**bridge-bot** 15:44
<CarlBeek> i'll do a "coordinator" -> "sequencer" rename PR to the specs

**bridge-bot** 15:50
<kevaundray> > <kevaundray>  I'm having some technical difficulties transferring it over, will DM you to troubleshoot (re @CarlBeek: i'll do a "coordinator" -> "sequencer" rename PR to the specs)

**bridge-bot** 15:59
<CarlBeek> ack ack

**bridge-bot** 19:47
<Marcin> > <Marcin>  yeah I'll need it for testing the user validation flows, sending a dm (re @kevaundray: If anyone needs the CLIENT_ID and CLIENT_SECRET for OAuth right now, please send me a dm)

**bridge-bot** 23:33
<CarlBeek> @philzip , Marcin, Grzegorz please can you send me your github handles so I can add you to the `kzg-ceremony-sequencer` repo

**bridge-bot** 23:36
<Marcin> > <Marcin>  Mine is kustosz (re @CarlBeek: @philzip , Marcin, Grzegorz please can you send me your github handles so I can add you to the kzg-ceremony-sequencer repo)

**bridge-bot** 23:36
<jaosef> Lm p


### 2022-09-10

**bridge-bot** 07:45
<Grzegorz> > <Grzegorz>  gswirski (re @CarlBeek: @philzip , Marcin, Grzegorz please can you send me your github handles so I can add you to the kzg-ceremony-sequencer repo)

**bridge-bot** 10:59
<philzip> > <philzip>  https://github.com/philsippl (re @CarlBeek: @philzip , Marcin, Grzegorz please can you send me your github handles so I can add you to the kzg-ceremony-sequencer repo)


### 2022-09-11

**bridge-bot** 08:30
<recklessengineer> anyone in berlin this week?

**bridge-bot** 08:30
<vbuterin> I am!

**bridge-bot** 08:31
<kevaundray> > <kevaundray>  Yep (re @recklessengineer: anyone in berlin this week?)

**bridge-bot** 08:36
<recklessengineer> we booked a coworking space on thursday in case anyone wants to co-work! http://www.eventbrite.com/e/413088798717/?discount=OPFREN

**bridge-bot** 10:22
<Grzegorz> Hey all, I've started documenting Kev's work & differences compared to the spec and have a few questions/observations:
 1. Do we expect to have some sort of CDN/proxy with rate limiting on top of this Rust server? Looks like /info endpoints are public (can be queried without signing in), return quite a lot of data and hold a read lock on AppState. We can starve the /contribute endpoint easily
 2. When we do persistence, we should be more careful with locking. Right now there is a single global RWLock (GH issue: https://github.com/ethereum/kzg-ceremony-sequencer/issues/1)
 3. @kevaundray Is there any reason why /queue/checkin was renamed to /slot/join? Do we have any naming preferences here?
 4. What about queue vs lobby naming preference? Have we agreed if participants should be able to sign in when the lobby is full?

**bridge-bot** 10:32
<kevaundray> > <kevaundray>  For 1. Yeah there will be a rate limiter, we could use a reverse proxy or we could use the rate limit layer. I think here we probably want to apply different rates to different routes.

2. Yeah I agree, we can have a finer read write lock on top of the app state, so that each endpoint can quickly release l locks when they no longer need them. This is done for the AppState and Transcript currently but can be made even finer.

3. This was to differentiate between a queue and a lobby. So there is no longer a queue, there is only a lobby(no ordering) where each member is trying to get the slot to contribute.

4. Re agreeing what to do when lobby is full.  I’d need to read the conversation above later, currently on mobile.

But overall, I was aiming to remove all queue terminology since a queue implies an ordering (re @Grzegorz: Hey all, I've started documenting Kev's work & differences compared to the spec and have a few questions/observations:
 1. Do we expect to have some sort of CDN/proxy with rate limiting on top of this Rust server? Looks like /info endpoints are public (can be queried without signing in), return quite a lot of data and hold a read lock on AppState. We can starve the /contribute endpoint easily
 2. When we do persistence, we should be more careful with locking. Right now there is a single global RWLock (GH issue: https://github.com/ethereum/kzg-ceremony-sequencer/issues/1)
 3. @kevaundray Is there any reason why /queue/checkin was renamed to /slot/join? Do we have any naming preferences here?
 4. What about queue vs lobby naming preference? Have we agreed if participants should be able to sign in when the lobby is full?)

**bridge-bot** 10:56
<kevaundray> > <kevaundray>  Re lock starvation, I think this might not be as big an issue once persistent storage is implemented, as the /contribute endpoint can read from disk. We’d mainly need fine grained access on the participant slot field (re @Grzegorz: Hey all, I've started documenting Kev's work & differences compared to the spec and have a few questions/observations:
 1. Do we expect to have some sort of CDN/proxy with rate limiting on top of this Rust server? Looks like /info endpoints are public (can be queried without signing in), return quite a lot of data and hold a read lock on AppState. We can starve the /contribute endpoint easily
 2. When we do persistence, we should be more careful with locking. Right now there is a single global RWLock (GH issue: https://github.com/ethereum/kzg-ceremony-sequencer/issues/1)
 3. @kevaundray Is there any reason why /queue/checkin was renamed to /slot/join? Do we have any naming preferences here?
 4. What about queue vs lobby naming preference? Have we agreed if participants should be able to sign in when the lobby is full?)

**bridge-bot** 11:01
<kevaundray> Though I think we should then change the /slot/enter endpoint to return the transcript.

Because currently as implemented and spec’d , the participant gets it from a separate endpoint

**bridge-bot** 11:02
<Grzegorz> yeah, entering a slot should give you the most recent transcript. otherwise we risk working on a stale state

**bridge-bot** 11:02
<Grzegorz> 1-3. Ack. I think avoiding the word "queue" makes sense.

4. One thing I'm still slightly worried about is choosing contributors based on who calls `/slot/join` first. It leaves some potential to deny access to others. By having an upper bound on the lobby size we can remember when was everyone's last ping without blowing up the memory. When `/slot/join` comes, we can ensure that that person didn't poll the endpoint too often.

**bridge-bot** 11:02
<kevaundray> We _could_ also get rid of the endpoint to get the transcript in that case, though it’s probably best to confirm with the ui team that they don’t need it

**bridge-bot** 11:04
<kevaundray> > <kevaundray>  For 4, can you elaborate on the part about denying others? (re @Grzegorz: 1-3. Ack. I think avoiding the word "queue" makes sense.

4. One thing I'm still slightly worried about is choosing contributors based on who calls /slot/join first. It leaves some potential to deny access to others. By having an upper bound on the lobby size we can remember when was everyone's last ping without blowing up the memory. When /slot/join comes, we can ensure that that person didn't poll the endpoint too often.)

**bridge-bot** 11:04
<kevaundray> I think I shared some of the same concerns when the lobby approach was brought up, but would like to confirm we are on the same page

**bridge-bot** 11:05
<Grzegorz> i understand that we don't need the full transcript for contributors? just a trimmed contribution file?

**bridge-bot** 11:06
<Grzegorz> imagine a client that calls /slot/join in a tight loop. he has a much higher probability of being chosen to contribute. once his contribution is completed (or timed out), they might be kicked out from the lobby but that gives them time to sign in under a different account. if we don't remember who was rejected already, two valid accounts are enough to block progress

**bridge-bot** 11:06
<kevaundray> > <kevaundray>  Yeah because the full transcript has the witnesses too.

I like the terminology “contribution file” and “transcript”

Though the specs for sequencer are more general and use “state” and witness (re @Grzegorz: i understand that we don't need the full transcript for contributors? just a trimmed contribution file?)

**bridge-bot** 11:09
<kevaundray> > <kevaundray>  Once I call /slot/join in the lobby, I would not need to call it again and I guess I would call ping to tell the sequencer that I’m still alive? (re @Grzegorz: imagine a client that calls /slot/join in a tight loop. he has a much higher probability of being chosen to contribute. once his contribution is completed (or timed out), they might be kicked out from the lobby but that gives them time to sign in under a different account. if we don't remember who was rejected already, two valid accounts are enough to block progress)

**bridge-bot** 11:10
<Grzegorz> currently there is no /slot/ping. i thought /slot/join either registers you for the first time or acts as a ping.

**bridge-bot** 11:11
<kevaundray> Yep you’re right, I was suggesting that we may need to add it if we start logging when participants called /slot/join because we’d want to know that they are still alive

**bridge-bot** 11:11
<Grzegorz> (created GH issue for returning contribution files when elected to contribute: https://github.com/ethereum/kzg-ceremony-sequencer/issues/2)

**bridge-bot** 11:12
<kevaundray> > <kevaundray>  Thanks, I’ll push the hackmd to the specs so that we can upstream all changes to the specs and then modify implementation in the future (re @Grzegorz: (created GH issue for returning contribution files when elected to contribute: https://github.com/ethereum/kzg-ceremony-sequencer/issues/2))

**bridge-bot** 11:13
<kevaundray> > <kevaundray>  Oh so calling /slot/join a second time would act as a ping. Hmm I think we would be going back to the queuing mechanism in this case? (re @kevaundray: Yep you’re right, I was suggesting that we may need to add it if we start logging when participants called /slot/join because we’d want to know that they are still alive)

**bridge-bot** 11:14
<kevaundray> I guess a queue with a max size

**bridge-bot** 11:14
<Grzegorz> > <Grzegorz>  awesome. i'll start creating PRs against specs today to match what we've discussed here (and then others can comment on them in a more structured way) (re @kevaundray: Thanks, I’ll push the hackmd to the specs so that we can upstream all changes to the specs and then modify implementation in the future)

**bridge-bot** 11:17
<kevaundray> > <kevaundray>  Feel free to change the structuring if you found it was hard to parse certain content :D (re @Grzegorz: awesome. i'll start creating PRs against specs today to match what we've discussed here (and then others can comment on them in a more structured way))

**bridge-bot** 11:18
<Grzegorz> > <Grzegorz>  No, not queuing as there would be no ordering. We simply have a lobby of size X. Those X clients call /slot/join periodically, let's say every 10 seconds. Once the sequencer finishes with a single contribution, it "opens up a slot". Now, the first person to call /slot/join will receive info that they've been elected. Doesn't matter if they called /slot/join for the 1st or 100th time.

The only safety feature that I'd like to see here is that for each participant in the lobby, we keep their last /slot/join timestamp. If the new one comes too fast (e.g. faster than in 9 seconds), we ignore that contribution request (but might still choose to bump the timestamp to punish for not behaving up to the spec). (re @kevaundray: Oh so calling /slot/join a second time would act as a ping. Hmm I think we would be going back to the queuing mechanism in this case?)

**bridge-bot** 11:21
<kevaundray> > <kevaundray>  Oh I see, so the problem here is when a person just keeps calling /slot/join every second? (re @Grzegorz: No, not queuing as there would be no ordering. We simply have a lobby of size X. Those X clients call /slot/join periodically, let's say every 10 seconds. Once the sequencer finishes with a single contribution, it "opens up a slot". Now, the first person to call /slot/join will receive info that they've been elected. Doesn't matter if they called /slot/join for the 1st or 100th time.

The only safety feature that I'd like to see here is that for each participant in the lobby, we keep their last /slot/join timestamp. If the new one comes too fast (e.g. faster than in 9 seconds), we ignore that contribution request (but might still choose to bump the timestamp to punish for not behaving up to the spec).)

**bridge-bot** 11:23
<kevaundray> I guess with ip rate limiting running /slot/join in a tight loop is not possible? 

Hmm I guess they can wait for the sequencer to finish and then only ping then, so they would not be obligated to ping while the sequencer has the slot filled

**bridge-bot** 11:25
<Grzegorz> right. my solution doesn't help mitigate your last point and pretty much reduces to a regular rate limiting

**bridge-bot** 11:26
<kevaundray> Would these two clauses mitigate it? 

- You cannot ping more than five times a minute 

- Every Y seconds the sequencer checks to see if you’ve pinged in the last X seconds

**bridge-bot** 11:27
<kevaundray> So if you ping in a tight loop, you get rate limited, then sequencer kicks you out for not pinging in the last X seconds

So the rationale thing to do would be to evenly distribute your pings in this case, so that you don’t get kicked and or rate limited and also so that you get a spot

**bridge-bot** 11:34
<Grzegorz> it makes the attack much harder. you still need some tolerance for ping times (e.g. between 8-12 seconds to account for network issues, locking etc). with enough accounts in the lobby you could still target times when sequencer finishes processing previous contributions. not sure how much we worry about extreme scenarios like that

**bridge-bot** 11:57
<kevaundray> > <kevaundray>  Opened up a PR for this: https://github.com/ethereum/kzg-ceremony-sequencer/pull/3

Should also be an issue open about not indenting the group elements in a PowrsOfTau struct (re @Grzegorz: (created GH issue for returning contribution files when elected to contribute: https://github.com/ethereum/kzg-ceremony-sequencer/issues/2))

**bridge-bot** 19:09
<Marcin> Account verification is now ready for review: https://github.com/ethereum/kzg-ceremony-sequencer/pull/10/files

**bridge-bot** 19:43
<kevaundray> > <kevaundray>  Left some initial comments, will test locally before revisiting (re @Marcin: Account verification is now ready for review: https://github.com/ethereum/kzg-ceremony-sequencer/pull/10/files)

**bridge-bot** 20:00
<Marcin> > <Marcin>  addressed the first batch of comments :) (re @kevaundray: Left some initial comments, will test locally before revisiting)


### 2022-09-12

**bridge-bot** 09:45
<Grzegorz> @CarlBeek @kevaundray restructured docs a bit to hopefully make it clearer where different concepts should be documented: https://github.com/ethereum/kzg-ceremony-specs/pull/21 (also renamed coordinator to sequencer)

**bridge-bot** 10:03
<kevaundray> > <kevaundray>  Yeah I like the new structure. 

There is a corresponding PR to rename coordinator to sequencer in the code and also some issues open re specs (currently in the implementation codebase) (re @Grzegorz: @CarlBeek @kevaundray restructured docs a bit to hopefully make it clearer where different concepts should be documented: https://github.com/ethereum/kzg-ceremony-specs/pull/21 (also renamed coordinator to sequencer))

**bridge-bot** 10:13
<Grzegorz> I'm OK with open issues re specs staying where they are now. I can reference them in specs PRs

**bridge-bot** 12:02
<Grzegorz> updated lobby specs: https://github.com/gswirski/kzg-ceremony-specs/pull/1 @kevaundray & I feel pretty good about this flow but given how much and how often queuing ideas changed, plus how central they are, I would appreciate everyone's input

(currently in my personal repo as it depends on the specs restructuring PR)

**bridge-bot** 13:53
<Marcin> Hey @kevaundray I've just implemented the redirect params in `request_link`, looks like that was the last of your concerns. Anything else you'd like to raise before we merge?

**bridge-bot** 14:17
<kevaundray> > <kevaundray>  Nope, will approve now (re @Marcin: Hey @kevaundray I've just implemented the redirect params in request_link, looks like that was the last of your concerns. Anything else you'd like to raise before we merge?)


### 2022-09-13

**bridge-bot** 16:32
<Grzegorz> @CarlBeek have you had a chance to look at the updated specs structure? https://github.com/ethereum/kzg-ceremony-specs/pull/21

**bridge-bot** 18:06
<Grzegorz> sequencer's persistent state PR: https://github.com/ethereum/kzg-ceremony-sequencer/pull/13

**bridge-bot** 18:13
<kevaundray> > <kevaundray>  RE your comments on blacklisting; so instead of permanently banning those who timeout of the lobby X times, we allow them to enter and exit freely, and only those who get to the contribution spot and are messing about get permananently banned.

I think this also means less code and yeah would be a better UX for those who have bad connections, so sounds good to me (re @Grzegorz: sequencer's persistent state PR: https://github.com/ethereum/kzg-ceremony-sequencer/pull/13)

**bridge-bot** 18:14
<Grzegorz> exactly. we only care about timeouts if they were chosen to contribute

**bridge-bot** 18:15
<Grzegorz> the risk here is when we have a big number of users who login and immediately leave the page (time out) to make the lobby full

**bridge-bot** 18:15
<Grzegorz> but I think we wanted to have quite large lobby limits anyway, and this risk is partially mitigated by sybil checks anyway

**bridge-bot** 18:18
<trent_vanepps> Reminder that there is a fortnightly call Thursday 1130 UTC (730 Et) 

There are plenty of new faces and a ton of activity over the last two weeks, it’s going to be a pretty full call. 

please DM me if you would like to be added to the calendar invite

**bridge-bot** 19:28
<kevaundray> Marcin For OAuth, Is localhost a part of the whitelist for redirect URIs?

**bridge-bot** 20:33
<Marcin> > <Marcin>  It is with the keys I'm using, but I haven't given them to you? Can send them later when I get home. (re @kevaundray: Marcin For OAuth, Is localhost a part of the whitelist for redirect URIs?)

**bridge-bot** 22:40
<philzip> @CarlBeek I think it's better if `potPubkey` in the initial contribution is G2, and not `""`, created a PR here (https://github.com/ethereum/kzg-ceremony-specs/pull/24). wdyt?


### 2022-09-14

**trent_vanepps** 18:10
apologies for the late agenda - please add comments / discussion topics ahead of the call if you intend to participate

https://github.com/ethereum/pm/issues/623


### 2022-09-15

**bridge-bot** 10:43
<Recmo> I merged in all the things worth keeping from the recmo/kzg-ceremony-coordinator repo.

**bridge-bot** 10:56
<Recmo> Where are the Berlin folks physically meeting?

**bridge-bot** 10:57
<Recmo> Entrance area is to noisy rn

**bridge-bot** 10:58
<CarlBeek> https://g.page/TheGreensBerlin ?

**bridge-bot** 11:01
<Recmo> i’m there on the terrace

**bridge-bot** 11:02
<CarlBeek> i'll only make it in time for the call

**bridge-bot** 11:35
<CarlBeek> @kevaundray, you joining?

**bridge-bot** 11:36
<kevaundray> > <kevaundray>  Just looking for a quiet space (re @CarlBeek: @kevaundray, you joining?)


### 2022-09-17

**glamperd** 00:19
Yan from Cryptosat reached out to me to see if we’re interested. I had a brief chat with him. He floated a couple of ways that a satellite could be involved: a single contribution, or run as sequencer for a period. Cost would depend on the complexity. It will be “under 6 figures”. They’re very open to negotiation and mutual PR opportunities. If there is interest, we can set up a call with them to discuss further.


### 2022-09-18

**bridge-bot** 08:27
<Recmo> @CarlBeek The repo is public, but the containers currently are not: https://github.com/ethereum/kzg-ceremony-sequencer/pkgs/container/kzg-ceremony-sequencer

**bridge-bot** 08:27
<Recmo> Can you make them public too?


### 2022-09-19

**bridge-bot** 15:37
<Recmo> I"m thinking of renaming `Contribution`, `SubContribution` to `BatchContribution`, `Contribution` (and eq. for transcript). WDYT?

**bridge-bot** 15:46
<kevaundray> > <kevaundray>  This sounds okay for me; so a single contribution to one of the ceremonies is done via a Contribution file, and all of the Contributions is in one file is called BatchContribution (re @Recmo: I"m thinking of renaming Contribution, SubContribution to BatchContribution, Contribution (and eq. for transcript). WDYT?)

**bridge-bot** 15:47
<CarlBeek> or is the idea to still call the file a contribution, just the objects within a BatchContribution & Contribution

**bridge-bot** 15:51
<CarlBeek> > <CarlBeek>  I've put in a request with devops: `Setting is disabled by organization administrators.` (re @Recmo: @CarlBeek The repo is public, but the containers currently are not: https://github.com/ethereum/kzg-ceremony-sequencer/pkgs/container/kzg-ceremony-sequencer)

**trent_vanepps** 18:41
<@550420431744794624> are devops people working on spinning up resources so we can get a test instance up? just want to close the loop from you mentioning it last week on the call. or just share their name, i can reach out

**parithosh** 20:10
We were supposed to set it up today but I forgot. I've made a note to have it ready tomorrow 😄

**trent_vanepps** 20:22
awesome, thanks! really appreciate your team's help here

**bridge-bot** 20:53
<CarlBeek> yeah pari, becca and i have been discussing this deployment. (thanks guys!) i will sit down with them tomorrow to get it done.


### 2022-09-20

**bridge-bot** 13:58
<CarlBeek> we have a machine
[attachment: file_3.jpg]

**bridge-bot** 13:58
<CarlBeek> connection not too shabby either
[attachment: file_4.jpg]

**bridge-bot** 14:06
<CarlBeek> > <CarlBeek>  On the topic of making the containers public, I've had less success unfortunately. Apparently, the `ethereum` org is under an other gh billing model which prevents us from having public packages, so we're going to have to take another route here. (re @Recmo: @CarlBeek The repo is public, but the containers currently are not: https://github.com/ethereum/kzg-ceremony-sequencer/pkgs/container/kzg-ceremony-sequencer)

**bridge-bot** 14:15
<timbeiko> 👋 - if we organized a 4844 community call next week, would some people working on the ceremony be able to participate to give an update and chat with people working on the client implementations? 14:00 UTC tends to be the least-worse for many timezones, and Wednesday usually works for most folks. @CarlBeek @Recmo @kevaundray either of you can make it 😊 ?

**bridge-bot** 14:16
<CarlBeek> I'd be happy to join

**bridge-bot** 14:18
<timbeiko> Ok let me ask on the implementing side if next Wed 14:00 UTC works too and if so I'll put up a agenda 👍

**bridge-bot** 14:46
<timbeiko> Coinbase folks, who are helping significantly with the implementation, are out next Wed - would next Friday 14;00 UTC work for you?

**bridge-bot** 14:49
<kevaundray> > <kevaundray>  I can join Friday 2PM UTC (re @timbeiko: Coinbase folks, who are helping significantly with the implementation, are out next Wed - would next Friday 14;00 UTC work for you?)

**timbeiko** 15:24
Next 4844 breakout call has been scheduled for Friday Sept 30, 14:00 UTC - info here: https://github.com/ethereum/pm/issues/628

**bridge-bot** 18:21
<CarlBeek> so what does the deployment pipeline look like here? how can i get the sequencer deploying to the new machine?

**bridge-bot** 19:28
<kevaundray> > <kevaundray>  I'm not sure how the permissions are setup, so I imagine we tell the devops team that after each PR, a dockerfile is produced and they say what is the best way to integrate.

It might just be easier to docker pull the latest image from : https://github.com/ethereum/kzg-ceremony-sequencer/pkgs/container/kzg-ceremony-sequencer . Optimal route I think, would be to push to container registry and then auto deploy like what aws does with aws ECR to aws ECS/EC2 (re @CarlBeek: so what does the deployment pipeline look like here? how can i get the sequencer deploying to the new machine?)

**bridge-bot** 19:28
<kevaundray> The containers are private, so only those with the appropriate permissions can see:

```

docker pull ghcr.io/ethereum/kzg-ceremony-sequencer:38954191395e39463bb1e353bc16f07df6be489f```

**parithosh** 19:53
If the aim is to have a "final"-ish version ready before deployment, i'd suggest avoiding any complexity and just manually setup the docker container. 

If the aim is to have an ongoing release process, I'd suggest to setup a github release pipeline. It'll look like this:
- Create release tag on github repo
- Release gets built and pushes docker container 
- Pushed docker container gets updated on the sequencer machine via a CD step

**bridge-bot** 19:54
<CarlBeek> @kevaundray so i have full permissions on that server so i can do the setup, just need to decide what it is

**bridge-bot** 19:55
<CarlBeek> > <CarlBeek>  i think this sounds like a very reasonable proposal (re @kzg_ceremony_bot: <parithosh> If the aim is to have a "final"-ish version ready before deployment, i'd suggest avoiding any complexity and just manually setup the docker container. 

If the aim is to have an ongoing release process, I'd suggest to setup a github release pipeline. It'll look like this:
- Create release tag on github repo
- Release gets built and pushes docker container 
- Pushed docker container gets updated on the sequencer machine via a CD step)

**bridge-bot** 20:34
<kevaundray> > <kevaundray>  Yeah this makes sense. We are in the latter camp, so manually setting up the docker container seems reasonable (re @kzg_ceremony_bot: <parithosh> If the aim is to have a "final"-ish version ready before deployment, i'd suggest avoiding any complexity and just manually setup the docker container. 

If the aim is to have an ongoing release process, I'd suggest to setup a github release pipeline. It'll look like this:
- Create release tag on github repo
- Release gets built and pushes docker container 
- Pushed docker container gets updated on the sequencer machine via a CD step)


### 2022-09-21

**chiali** 13:28
Sharing some progress here:
last night, in PSE team we were talking about incorporate the mouse movement to capture the secret.
<@667218411440308235> made a quick prototype here.

the progress bar here is used to inform user that enough secret has been capture, right now i think we set for a 1000 events, will replace the standard progress bar to different UI element to match the theme here. 🕯️
[attachment: entropy.mp4]

**bridge-bot** 17:10
<Recmo> > <Recmo>  Not sure if we want an ongoing release process during the ceremony. My thinking was building a golden release after audits and using that exact container image during the entire ceremony. (re @kzg_ceremony_bot: <parithosh> If the aim is to have a "final"-ish version ready before deployment, i'd suggest avoiding any complexity and just manually setup the docker container. 

If the aim is to have an ongoing release process, I'd suggest to setup a github release pipeline. It'll look like this:
- Create release tag on github repo
- Release gets built and pushes docker container 
- Pushed docker container gets updated on the sequencer machine via a CD step)

**bridge-bot** 17:12
<Recmo> But right now it does have an ongoing release process, each commit gets build (tagged by commit hash), and pushes to master update the `latest` tag. There is no automatic deployment yet because the github container repo can not be accessed by fly.io.

**bridge-bot** 17:13
<Recmo> > <Recmo>  I'd love to see the output of:
```

cargo bench --package kzg-ceremony-crypto --bench=criterion --features=arkworks,bench
```

from that machine! (re @CarlBeek: we have a machine)

**bridge-bot** 17:14
<Recmo> (You can also copy over the bench exe instead of building on that machine)

**bridge-bot** 17:17
<Recmo> I pushed a big refactor of the shared lib (`/crypto`) today. It has a full arkworks backend and @philzip will add a BLST backend soon. I think it's ready for a first pass by auditors.

**bridge-bot** 17:18
<Recmo> @CarlBeek @kevaundray  Are either of you in touch with the Scroll team about auditing?

**bridge-bot** 17:19
<Recmo> @CarlBeek Any updates on the signature schemes?

**bridge-bot** 17:21
<kevaundray> > <kevaundray>  Its also possible to manually deploy with fly.io CLI , thats what I was doing for debugging etc. Only problem is that it won't be deployed on that machine that devops supplied, so I think the best way is to manually copy and paste the latest build whenever it makes sense to, ie after a significant change (re @Recmo: But right now it does have an ongoing release process, each commit gets build (tagged by commit hash), and pushes to master update the latest tag. There is no automatic deployment yet because the github container repo can not be accessed by fly.io.)

**bridge-bot** 17:22
<Recmo> > <Recmo>  I tried that, but locally I also get an error that it can not see the container image. (I need it to use the CI constructed image and not try to build it by itself) (re @kevaundray: Its also possible to manually deploy with fly.io CLI , thats what I was doing for debugging etc. Only problem is that it won't be deployed on that machine that devops supplied, so I think the best way is to manually copy and paste the latest build whenever it makes sense to, ie after a significant change)

**bridge-bot** 17:22
<kevaundray> > <kevaundray>  I haven't been in touch since Berlin, @toghrulmaharramov can we get the ball rolling on this? (re @Recmo: @CarlBeek @kevaundray  Are either of you in touch with the Scroll team about auditing?)

**bridge-bot** 17:23
<kevaundray> > <kevaundray>  Why do you need it to use the CI image? (re @Recmo: I tried that, but locally I also get an error that it can not see the container image. (I need it to use the CI constructed image and not try to build it by itself))

**bridge-bot** 17:24
<Recmo> Besides reproducability, it has a complicated build setup that produces statically compiled binaries and dual-architecture arm64/amd64 containers.

**bridge-bot** 17:24
<Recmo> Reproducing that locally is kinda annoying. Plus local I would need the arm64 image, but the server is likely amd64.

**bridge-bot** 17:24
<kevaundray> > <kevaundray>  Are we still planning on moving this into a separate repo instead of a separate crate in the same workspace? (re @Recmo: I pushed a big refactor of the shared lib (`/crypto`) today. It has a full arkworks backend and @philzip will add a BLST backend soon. I think it's ready for a first pass by auditors.)

**bridge-bot** 17:26
<Recmo> > <Recmo>  That would make sense to me. Let's see how todays changes land, but if all looks well I think we can stabilize the API a bit and move it to a separate repo. (re @kevaundray: Are we still planning on moving this into a separate repo instead of a separate crate in the same workspace?)

**bridge-bot** 17:31
<kevaundray> > <kevaundray>  Okay, I'll give it a pass over 

(I'm not quite sure about the complicated build setup with docker, I was using a simpler pipeline, but maybe that doesn't work here. My experience with complicated docker builds is extremely limited) (re @Recmo: That would make sense to me. Let's see how todays changes land, but if all looks well I think we can stabilize the API a bit and move it to a separate repo.)

**bridge-bot** 17:34
<Recmo> Most of the build complexity is in the cross-compiling between amd64/arm64 depending on host/target.

**bridge-bot** 17:34
<Recmo> If you use a plain rust build image without cross-compiling it ends up emulating the target hardware *during build* and the build will take several hours.

**bridge-bot** 17:35
<Recmo> With the current CI both images are build in less than 6min.

**bridge-bot** 17:38
<toghrulmaharramov> > <toghrulmaharramov>  Yes, of course, can I add the relevant people here? (re @kevaundray: I haven't been in touch since Berlin, @toghrulmaharramov can we get the ball rolling on this?)

**bridge-bot** 17:39
<kevaundray> > <kevaundray>  Hmm maybe I'm misunderstanding as I was seeing times on the order of magnitude of minutes (re @Recmo: If you use a plain rust build image without cross-compiling it ends up emulating the target hardware *during build* and the build will take several hours.)

**bridge-bot** 17:39
<kevaundray> > <kevaundray>  Yep that would be great (re @toghrulmaharramov: Yes, of course, can I add the relevant people here?)

**bridge-bot** 17:40
<CarlBeek> > <CarlBeek>  grabbing dinner, will run benches in 2 hrs or so (re @Recmo: I'd love to see the output of:

cargo bench --package kzg-ceremony-crypto --bench=criterion --features=arkworks,bench

from that machine!)

**bridge-bot** 17:41
<toghrulmaharramov> @kevaundray added @icemelon and @yezhang1998, they can coordinate the audit process with you guys

**bridge-bot** 17:42
<kevaundray> > <kevaundray>  Thank you ser (re @toghrulmaharramov: @kevaundray added @icemelon and @yezhang1998, they can coordinate the audit process with you guys)

**bridge-bot** 17:45
<yezhang1998> Hi, we have an in house security team that might be able to help. What level of audit do you want, just take a look or something more formal? Any more context here?

**bridge-bot** 18:02
<kevaundray> > <kevaundray>  Hi Ye, 

Ideally take a look at first to sanity check the code, and if possible an ongoing audit/communication channel for the cases where the cryptography changes leading upto the start of the ceremony. 

A formal audit of the cryptography would be great, but there is one already planned with sigma prime, so its not a high priority imo. Our main concerns are with the server code with respects to things like DoS vectors, rather than the cryptography itself (I assumed that you were not able to assist here, but maybe I am wrong?) 

SECBIT did a formal audit of the rust cryptography code, we can send you a copy of the report if you want more context on what they were on the lookout for. I think @trent_vanepps was in the process of putting it in a publicly accessible place.

@trent_vanepps , @CarlBeek and @Recmo what do you think? (re @yezhang1998: Hi, we have an in house security team that might be able to help. What level of audit do you want, just take a look or something more formal? Any more context here?)

**bridge-bot** 19:56
<Recmo> Agree, the main concern is getting everything ready by devcon. We'd like some skilled eyes to go over the code and see if they spot any issues. Both in crypto parts and in server parts. More sanity check than formal audit.

Main goal is to build enough confidence in the codebase that we are okay with launching it by devcon, even if we are still waiting for the formal audit to complete. So remaining issues that can be fixed post-launch and don't cause huge embarishment should be ok, but we'd rather not have the ceremony corrupted or the website defaced.

**kevaundray** 21:33
<@667218411440308235> or <@786217377447804988> Is there a corresponding repo that can be added to the kzg resources website for this? Also might be possible to start setting up CI/CD and deploying it to Github pages (if something like that is not being done already)

**bridge-bot** 21:35
<kevaundray> @philzip Also wondering if there is a link to a repo for the frontend that can be added to the kzg resources website?

**bridge-bot** 21:36
<icemelon> is this repo the codebase that we should help and take a look? 
https://github.com/ethereum/kzg-ceremony-sequencer/

**bridge-bot** 21:36
<kevaundray> > <kevaundray>  Yep exactly (re @icemelon: is this repo the codebase that we should help and take a look? 
https://github.com/ethereum/kzg-ceremony-sequencer/)

**bridge-bot** 21:37
<kevaundray> > <kevaundray>  For reference, will you be looking at just the crypto or also the server code too? (re @icemelon: is this repo the codebase that we should help and take a look? 
https://github.com/ethereum/kzg-ceremony-sequencer/)

**bridge-bot** 21:38
<kevaundray> (Server code uses axum which is a _thin_ layer around the tokio stack)

**bridge-bot** 21:40
<icemelon> > <icemelon>  I think we can start with crypto code first, which should be a more critical part imo (re @kevaundray: For reference, will you be looking at just the crypto or also the server code too?)

**chiali** 21:43
yeah, i think we briefly talk about this yesterday, will loop <@992497067878518875> in here 🙂

**nicoserranop** 21:47
Yes! The frontend repo is: https://github.com/zkparty/trusted-setup-frontend . I have access to AWS and I am trying to set up the CI/CD there using Amplify

**bridge-bot** 21:57
<kevaundray> > <kevaundray>  Thank you, will add it to the issue on Trent's resource repo. 

I saw the integrate wasm PR and will also link Phil's participant repo (wasm bindings). 

I think there should be another repo with @philzip 's frontend code(UI/UX) that uses the wasm bindings (re @kzg_ceremony_bot: <nicoserranop> [reply]: Yes! The frontend repo is: https://github.com/zkparty/trusted-setup-frontend . I have access to AWS and I am trying to set up the CI/CD there using Amplify)

**nicoserranop** 21:59
Geoff told me to integrate the audited code (your code https://github.com/crate-crypto/small-powers-of-tau). Would that be okay or is there an updated version?

**bridge-bot** 22:01
<kevaundray> > <kevaundray>  Yeah that sounds good, do you have updated wasm bindings for it? (re @kzg_ceremony_bot: <nicoserranop> [reply]: Geoff told me to integrate the audited code (your code https://github.com/crate-crypto/small-powers-of-tau). Would that be okay or is there an updated version?)

**bridge-bot** 22:01
<system> file criterion-970d397afd3eba0a1d2c8fe8c05329c5abb1188d.tar.gz too big to download (1904273 > allowed size: 1000000)

**bridge-bot** 22:01
<CarlBeek> > <CarlBeek>   (re @Recmo: I'd love to see the output of:

cargo bench --package kzg-ceremony-crypto --bench=criterion --features=arkworks,bench

from that machine!)

**bridge-bot** 22:04
<nicoserranop> > <nicoserranop>  Not yet but I was building kind of a wrapper that uses small-pot as a library. I think that would work 😊 (re @kevaundray: Yeah that sounds good, do you have updated wasm bindings for it?)

**bridge-bot** 22:05
<system> file criterion-970d397afd3eba0a1d2c8fe8c05329c5abb1188d.tar.gz too big to download (1904273 > allowed size: 1000000)

**bridge-bot** 22:06
<kevaundray> > <kevaundray>  Yeah this is the way I would recommend; so you create a rust wrapper library which depends on small-pot and it is that wrapper library which needs to deal with the intricacies of wasm and not the original small-pot cryptography library (re @nicoserranop: Not yet but I was building kind of a wrapper that uses small-pot as a library. I think that would work 😊)

**bridge-bot** 22:09
<kevaundray> > <kevaundray>  I'm not sure how far you have gone along with integrating Phil's code, if it's quite far along, t might be easier if you integrate Phil's code and then create the wrapper to have the same interface, so once the wrapper works, you can swap out Phil's code with it

(Thinking of the quickest route to the end goal) (re @nicoserranop: Not yet but I was building kind of a wrapper that uses small-pot as a library. I think that would work 😊)

**bridge-bot** 22:10
<nicoserranop> > <nicoserranop>  So far I have this in the wrapper (I expect to finish tonight or tomorrow): https://github.com/NicoSerranoP/wrapper-small-pot (re @kevaundray: Yeah this is the way I would recommend; so you create a rust wrapper library which depends on small-pot and it is that wrapper library which needs to deal with the intricacies of wasm and not the original small-pot cryptography library)

**bridge-bot** 22:11
<nicoserranop> > <nicoserranop>  Phil's code already had the wasm binding tools so it was a bit easier but I am using it to create the wrapper and use your code as a library (re @kevaundray: I'm not sure how far you have gone along with integrating Phil's code, if it's quite far along, t might be easier if you integrate Phil's code and then create the wrapper to have the same interface, so once the wrapper works, you can swap out Phil's code with it

(Thinking of the quickest route to the end goal))

**bridge-bot** 22:15
<kevaundray> > <kevaundray>  That looks good to me, you might want an extra method exposed which performs subgroup checks on the old contribution file, this would get called after the user has contributed

(It might make your life easier, if you take in the whole transcript. There is a sdk.rs file in the library which helps with this) (re @nicoserranop: So far I have this in the wrapper (I expect to finish tonight or tomorrow): https://github.com/NicoSerranoP/wrapper-small-pot)

**bridge-bot** 22:36
<nicoserranop> > <nicoserranop>  Thank you! I will keep you guys updated with how it goes ☺️ (re @kevaundray: That looks good to me, you might want an extra method exposed which performs subgroup checks on the old contribution file, this would get called after the user has contributed

(It might make your life easier, if you take in the whole transcript. There is a sdk.rs file in the library which helps with this))


### 2022-09-22

**bridge-bot** 08:09
<Recmo> > <Recmo>  Awesome! You can find that under ‘/crypto’. There is an arkworks backend with some optimizations. We’ll add a BLST backend soon too. What does your timeline/availability look like? (re @icemelon: I think we can start with crypto code first, which should be a more critical part imo)

**bridge-bot** 08:12
<yezhang1998> > <yezhang1998>  Oh, wow, we had some internal discussion before, we can also add BLST backend if needed. We are flexible on timing, do you have any expectation for when the review should be done? (re @Recmo: Awesome! You can find that under ‘/crypto’. There is an arkworks backend with some optimizations. We’ll add a BLST backend soon too. What does your timeline/availability look like?)

**bridge-bot** 10:42
<philzip> > <philzip>  <@992497067878518875> Just don't take the crypto stuff from there, since we're moving everything polished into `/crypto` crate in the sequencer, the crypto code was very PoC, just for benching :) (re @nicoserranop: Phil's code already had the wasm binding tools so it was a bit easier but I am using it to create the wrapper and use your code as a library)

**bridge-bot** 10:43
<philzip> > <philzip>  I'm pushing a WIP on the blst backend today, would be great if you guys want to have a look or contribute on it! (re @yezhang1998: Oh, wow, we had some internal discussion before, we can also add BLST backend if needed. We are flexible on timing, do you have any expectation for when the review should be done?)

**bridge-bot** 13:31
<kevaundray> > <kevaundray>  RE the UI/UX can you comment on that component? (re @philzip: <@992497067878518875> Just don't take the crypto stuff from there, since we're moving everything polished into /crypto crate in the sequencer, the crypto code was very PoC, just for benching :))

**bridge-bot** 13:35
<philzip> > <philzip>  i've only taken care of the wasm part before, we haven't started with UI or even APIs for it due to heavy refactoring in the lib (also I think some parts are still tbd around the double sig and how to change the api for that). Happy for suggestions here! (re @kevaundray: RE the UI/UX can you comment on that component?)

**bridge-bot** 13:53
<kevaundray> > <kevaundray>  Ah thanks for the update, so for devcon, there will most likely only be one frontend UI? (re @philzip: i've only taken care of the wasm part before, we haven't started with UI or even APIs for it due to heavy refactoring in the lib (also I think some parts are still tbd around the double sig and how to change the api for that). Happy for suggestions here!)

**bridge-bot** 16:06
<trent_vanepps> > <trent_vanepps>  i think having a gated interface with one UI is fine (re @kevaundray: Ah thanks for the update, so for devcon, there will most likely only be one frontend UI?)

**bridge-bot** 16:06
<trent_vanepps> still need to think about how multiple interfaces would even work

**chiali** 17:23
I vote for one UI only for Dev con, gated or not all works for me.
there is magic in the UI PSE team is building, would like to showcase to tease the easiness 🤓

**bridge-bot** 22:23
<CarlBeek> I have no objections to having 1 UI at launch, the only reason I was pushing for both was I thought both were going to be good to go. Putting all our efforts into 1 good implementation is my preferred way to go here.

I'd love to take a look at the magic y'all have when you get a moment Chiali 🙏

**chiali** 22:41
I think Takamichi has most of UI set up and now working with Nico to integrate the features, maybe next Thursday we can demo it? 🪄

**bridge-bot** 22:41
<trent_vanepps> > <trent_vanepps>  Great! (re @kzg_ceremony_bot: <Chiali> [reply]: I think Takamichi has most of UI set up and now working with Nico to integrate the features, maybe next Thursday we can demo it? 🪄)

**bridge-bot** 22:42
<nicoserranop> > <nicoserranop>  😊🥳 (re @kzg_ceremony_bot: <Chiali> [reply]: I think Takamichi has most of UI set up and now working with Nico to integrate the features, maybe next Thursday we can demo it? 🪄)

**bridge-bot** 22:58
<CarlBeek> awesome stuff! i’m very keen to do that!


### 2022-09-23

**trent_vanepps** 13:48
Are these the latest links on these topics? Want to make sure we have the updated context for people digging into the ceremony, i know a lot has been in flux over the last month

<@405860945018093609> <@427491045308235776> <@550420431744794624> 

- Contributor Identification https://pse-team.notion.site/Contributor-Identification-bd2824138a5f446785fdd70c60684176
- Queue Strategy https://pse-team.notion.site/Queue-Strategy-c75120ae0c584e6f8db7738c9aaf963a
- Draft Participant API https://www.notion.so/pse-team/Participant-API-a9d82f45a7574da28e4e47bc2ffae1e1

**trent_vanepps** 13:58
recently transferred the resources page to the KZG Ceremony EF repo, we should make sure this is up to date with the latest content

https://github.com/ethereum/kzg-ceremony/blob/main/README.md

**bridge-bot** 14:04
<Grzegorz> There is also this repo which was updated recently: https://github.com/ethereum/kzg-ceremony-specs

**trent_vanepps** 14:05
yep, that's included in the general doc above

**trent_vanepps** 15:06
does anyone have latest benchmarks? or what we anticipate the optimized version to be?

**bridge-bot** 15:27
<trent_vanepps> cc. @Recmo / @philzip

**bridge-bot** 15:29
<CarlBeek> specifically for the arkworks wasm blob.

**bridge-bot** 15:32
<philzip> > <philzip>  the numbers might be a bit outdated at this point, the benchmark with a PoC was around 1.3s (10 threads,  ~12s single thread) for arkworks (with optimizations from @Recmo already). I'll try to get more up to date numbers today or tmrw. (re @trent_vanepps: cc. @Recmo / @philzip)

**bridge-bot** 15:34
<trent_vanepps> > <trent_vanepps>  ok, that's all i needed really - thanks! (re @philzip: the numbers might be a bit outdated at this point, the benchmark with a PoC was around 1.3s (10 threads,  ~12s single thread) for arkworks (with optimizations from @Recmo already). I'll try to get more up to date numbers today or tmrw.)

**bridge-bot** 15:34
<trent_vanepps> what's the status on getting an interface up / starting to stich the various components together?

**bridge-bot** 16:22
<Recmo> We now have a working CD for an image build. Latest master is on docker hub as `remcob/kzg-ceremony-sequencer`.

**bridge-bot** 16:22
<Recmo> You can test by e.g. `docker run --pull always remcob/kzg-ceremony-sequencer --version`

**bridge-bot** 16:28
<CarlBeek> Grzegorz, how up to date is ur `lobby` branch of the specs? would it be wrong to merge that into the `ethereum/kzg-specs:master`?

**bridge-bot** 16:48
<Grzegorz> it should be good to merge. it's definitely closer to reality than current master

**bridge-bot** 16:49
<Grzegorz> I can take another pass at specs tomorrow to make sure it matches the implementation exactly

**bridge-bot** 16:50
<CarlBeek> that would be fantastic!

**bridge-bot** 16:50
<CarlBeek> if that is the case would you prefer me to copy over and merge ur current PR or do you want to wait to include the further changes

**bridge-bot** 16:55
<Grzegorz> let's start by merging what we have in the `lobby` branch. it's already a decent approximation of what's going on in the sequencer. the main difference is that now we are less aggressive in blacklisting people. do you want me to create a new PR against the main repo or are you good to copy from my `gswirski` repo?

**bridge-bot** 16:56
<nicoserranop> Guys! I am deploying the UI and pointing to the API https://kzg-ceremony-poc.fly.dev but I am getting CORS errors. 

Should we add every UI implementation to the CORS headers in the API backend or should every UI team try to put a Nginx proxy to add the necessary CORS?

**bridge-bot** 16:58
<CarlBeek> > <CarlBeek>  i'll merge in your branch then. i'll just copy over your PR (with attribution) and point to ur branch, you did a nice write up there too. (re @Grzegorz: let's start by merging what we have in the lobby branch. it's already a decent approximation of what's going on in the sequencer. the main difference is that now we are less aggressive in blacklisting people. do you want me to create a new PR against the main repo or are you good to copy from my gswirski repo?)

**bridge-bot** 17:01
<kevaundray> > <kevaundray>  I don't think this has been updated with the latest changes, I was manually deploying it before via cli, but now we are moving to an EF server, so it needs to be deployed from there (re @nicoserranop: Guys! I am deploying the UI and pointing to the API https://kzg-ceremony-poc.fly.dev but I am getting CORS errors. 

Should we add every UI implementation to the CORS headers in the API backend or should every UI team try to put a Nginx proxy to add the necessary CORS?)

**bridge-bot** 17:03
<CarlBeek> i see. i'm not familiar enough with fly to get this up on the EF server today. could u bump ur deployment @kevaundray for now while i get the other side working

**bridge-bot** 17:10
<kevaundray> > <kevaundray>  I'll need to modify the Dockerfile a bit (can do but want to check to see how close we are to running the code on the EF machine instead) @CarlBeek  can you comment? (re @CarlBeek: i see. i'm not familiar enough with fly to get this up on the EF server today. could u bump ur deployment @kevaundray for now while i get the other side working)

**bridge-bot** 17:11
<CarlBeek> the bottle neck is just me getting up to speed with how exactly we are going to deply this

**bridge-bot** 17:16
<CarlBeek> i have the docker container on the machine, just need to figure how to expose everything etc

**bridge-bot** 17:16
<philzip> > <philzip>  @CarlBeek @trent_vanepps sorry I accidentally quoted the native performance earlier, i guess you want wasm, the last benchmark I did (with blst actually, had issues running the latest modified ark version back then) was around 12s (10 threads). Take these numbers with a grain of salt, but this should be the order of magnitude we expect. (re @kzg_ceremony_bot: <Trent Van Epps> does anyone have latest benchmarks? or what we anticipate the optimized version to be?)

**bridge-bot** 17:17
<CarlBeek> aah this makes more sense. yeah the wasm numbers are more what we were after

**bridge-bot** 17:18
<CarlBeek> just trying to figure out order of magnitude things for communicating what we are doing here

**bridge-bot** 17:18
<kevaundray> > <kevaundray>  Ah I thought devops was going to do this, I can find something (re @CarlBeek: i have the docker container on the machine, just need to figure how to expose everything etc)

**bridge-bot** 17:19
<CarlBeek> @trent_vanepps just posted a twitter thread doing a high level explainer: https://twitter.com/trent_vanepps/status/1573342059129229312

**bridge-bot** 17:19
<kevaundray> > <kevaundray>  How are the secrets stored with this, like the oAUTH client secret? (re @Recmo: You can test by e.g. docker run --pull always remcob/kzg-ceremony-sequencer --version)

**bridge-bot** 17:19
<CarlBeek> in general, i'd like to start ramping up the public comms on this over the next two weeks too. it's important to get people on board

**bridge-bot** 17:37
<CarlBeek> > <CarlBeek>  no, devops set up the machine for me and i have ssh access. the idea being that i do the setup & config (otherwise we'd need to keep pinging them while we get everything running) (re @kevaundray: Ah I thought devops was going to do this, I can find something)

**bridge-bot** 18:54
<afewcoinsgoinderifyurlookin> Would love to be able to just clone some repo and deploy to one of the idiot proof hosting services like vercel etc

**bridge-bot** 18:59
<CarlBeek> what specific use-case do u have in mind here?

**bridge-bot** 18:59
<CarlBeek> you shouldn't need to deploy your own coordinator

**bridge-bot** 19:00
<afewcoinsgoinderifyurlookin> I think I have misunderstood

**bridge-bot** 19:00
<afewcoinsgoinderifyurlookin> I want to contribute to the ceremony

**bridge-bot** 19:00
<afewcoinsgoinderifyurlookin> So I guess I am waiting for a website to be deploy by the team and that's it

**bridge-bot** 19:00
<afewcoinsgoinderifyurlookin> ?

**bridge-bot** 19:02
<CarlBeek> that shouldn’t require hosting anything, yup just visit the site we’ll setup or run one of the cli’s

**bridge-bot** 19:06
<afewcoinsgoinderifyurlookin> Ok great, I understand now


### 2022-09-24

**sky.cactus** 03:46
Will the site be a static site deployed to IPFS?

**sky.cactus** 03:46
And will the build for that site be deterministic (so one can reproduce it from source and verify the IPFS hash?

**sky.cactus** 03:47
And will that site make the minimum number of requests to the coordinator to complete the transaction and no more?

**bridge-bot** 12:59
<Grzegorz> @CarlBeek updated specs PR: https://github.com/ethereum/kzg-ceremony-specs/pull/27

**bridge-bot** 13:13
<Recmo> Current master is running at: https://kzg-ceremony-sequencer-dev.fly.dev/info/status

**bridge-bot** 13:38
<Recmo> And we also have working CD deploy

**trent_vanepps** 15:23
https://twitter.com/harrycanuck/status/1573543174471315456?s=20&t=qzLe4j-ute8jJpJ26KIglQ

**trent_vanepps** 15:24
i linked <@427491045308235776>'s document here, https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/SJ-08AoT5

but it only touches on ceremony >> SRS briefly. are there better resources that outline why 4844 requires a ceremony / how 4844 uses the SRSs?

**bridge-bot** 15:34
<kevaundray> > <kevaundray>  Maybe the EIP itself would be more helpful as to how its being used?

My understanding is that:

- 4844 requires you to commit to data; this requires _some_ commitment scheme
- The data is being viewed as a polynomial. This therefore allows one to use a polynomial commitment scheme (PCS)
- The PCS that has been chosen is called KZG
- This particular PCS requires a object with a particular structure, that everyone can refer to when proving/verifying; this object is known as the structured reference string (SRS)
- This SRS needs to be generated by multiple people who do not collude for it to be deemed "safe/secure" to use.
- The generation of the srs by multiple people is what we call the ceremony/trusted setup (re @kzg_ceremony_bot: <Trent Van Epps> i linked @Kev's document here, https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/SJ-08AoT5

but it only touches on ceremony >> SRS briefly. are there better resources that outline why 4844 requires a ceremony / how 4844 uses the SRSs?)

**kevaundray** 16:49
> Will the site be a static site deployed to IPFS?

This was not originally planned, though I looked up how to do it and its relatively straightforward once the frontend has been finalised

One alternative which _is_ included, is for users to build the site locally and contribute using a local build, though this is solving a slightly different problem than the one you are referring to.

> And will the build for that site be deterministic (so one can reproduce it from source and verify the IPFS hash?

I've not looked into deterministic builds, but I'm assuming that fixing the frontend dependencies and using a .wasm file that was generated using a specific gcc/clang version should be all that is needed. (AFAIK no thought has gone into deterministic frontend builds)

> And will that site make the minimum number of requests to the coordinator to complete the transaction and no more?

Yep, though because there is a polling mechanism, not every contributor will make the same amount of requests. (I could poll the sequencer once, get the spot to contribute, contribute, then I am done. Or I could poll and only get the contribution spot after 10 minutes)

**sky.cactus** 17:25
As long as the web app is static (no server component except wallet or ethereum client or whatever) then it can be hosted on IPFS.

**sky.cactus** 17:25
If you can access the site as just a static HTML file off your hard drive then it can be hosted on IPFS.


### 2022-09-25

**bridge-bot** 05:14
<CarlBeek> yup, fully expect it to be IPFS-able. the caveat being, we’ll probably be rolling several ux updates over time so there’ll be a few versions/hashes

**trent_vanepps** 12:23
https://twitter.com/bbuddha_xyz/status/1573877277213229058?s=21

**bridge-bot** 12:42
<kevaundray> > <kevaundray>  That’s a good question.

The sequencer is not  forced to include your contribution.

There are a few places where they can be malicious and not include it:

- your contribution is valid and for some malicious reason they says it’s invalid.

Here you can try to use tor and an Ethereum address, in the case that the sequencer was unfairly targeting you by demographic or by GitHub username.

- your contribution is valid, the sequencer says it’s valid, but then does not include it.

As a part of the protocol the sequencer gives you a signed receipt for your contribution, so if they do not include it, then you can brandish the receipt as proof. The consequence of this is left to social consensus. Here it’s more of a case by case basis and we’d need to figure out why it was not included.

The first scenario seems kind of dire, but if the sequencer is indiscriminately rejecting contributions, then most likely there is something wrong with the implementation itself (re @kzg_ceremony_bot: <Trent Van Epps> https://twitter.com/bbuddha_xyz/status/1573877277213229058?s=21)

**bridge-bot** 12:44
<kevaundray> The backstop is that the sequencers are only ran by reputable entities (though this does not exclude them being hacked)

**trent_vanepps** 12:45
Thanks, this is good for the faq

**bridge-bot** 12:45
<kevaundray> I think I included this  rationale in the hackmd, but maybe a FAQ would be good

**bridge-bot** 12:46
<kevaundray> > <kevaundray>  Ah there is an faq, sorry must have missed it (re @kzg_ceremony_bot: <Trent Van Epps> Thanks, this is good for the faq)

**bridge-bot** 12:46
<trent_vanepps> * there will be on the interface, and probably good to include it in the resource page

**chiali** 17:14
yeah~on the interface there is FAQ section, and i think it will be good to have that in resource page (github?) as well  🌈


### 2022-09-26

**sky.cactus** 10:06
This isn't a reasonable backstop when you are trying to create a credibly neutral trusted setup ceremony.

**sky.cactus** 10:06
"Don't worry, we trusted the trusted party at the time the trusted setup was run" isn't a compelling story to future users of the platform.

**sky.cactus** 10:07
In fact, I would argue that if pretty much anyone claims the sequencer refused to accept their commitment , we should assume the trusted setup is compromised.

**sky.cactus** 10:08
Of course, this is extremely susceptible to trolling, so really there should be a mechanism for proving that the sequencer is rejecting your commitments such as by sharing your commitment with others so *they* can submit it and witness the censorship themselves.

**sky.cactus** 10:09
Ideally, this would be fully automated with a gossip network, so if the sequencer says your commitment was invalid, you would then gossip it out to the network and everyone who received it would check it for validity and then attempt to submit themselves.  If they also witnessed censorship, they would propagate the commitment to their peers and flag the sequencer as corrupt from their point of view.

**sky.cactus** 10:10
This would allow us to have pretty high confidence that if the sequencer is censoring someone's commitment, then everyone running a client would be personally witness the censorship, rather than a single person who may be crying wolf.

**sky.cactus** 10:11
**TL;DR**: "Don't worry, the sequencer can be trusted to not lie." is **not** an acceptable component to a trusted setup ceremony.

**bridge-bot** 11:34
<kevaundray> > <kevaundray>  What if I submit an invalid contribution to the sequencer, then submit a valid contribution to the rest of the network?

Since contributions are linked, if the sequencer says Alice's contribution is invalid, they will immediately start looking for the next contributor, whose contribution would invalidate Alice's, so in that case, the sequencer would need to wait a while after each failed contribution for dispute resolution.

A sequencer censoring Alice's contribution and not Bob's does not make Bob's contribution invalid, so its possible to have a post ceremony where everyone who has been blacklisted is given a chance to contirbute via gated access to the ceremony (re @kzg_ceremony_bot: <Micah> Ideally, this would be fully automated with a gossip network, so if the sequencer says your commitment was invalid, you would then gossip it out to the network and everyone who received it would check it for validity and then attempt to submit themselves.  If they also witnessed censorship, they would propagate the commitment to their peers and flag the sequencer as corrupt from their point of view.)

**bridge-bot** 11:36
<Marcin> I think there's one good point here: the sequencer could commit to rejecting a contribution, i.e. a "receipt of rejection" could also be produced and signed, with the interpretation of "at transcript length X, contribution Y was deemed invalid" – the transcript is already public, the contribution may be made public by the submitter, then everyone interested can verify. I don't think we can afford any "resubmition through gossip networks" scheme, because that would require stopping the world (it's called a sequencer because it sequences...) and would be a surefire way for malicious actors to ensure the process does not progress.

**bridge-bot** 11:36
<kevaundray> I think people trolling and saying they have been censored when they have not is a valid concern. We _could_ mitigate this by having them sign each message they send to the sequencer, so that the sequencer can say that "this is what you sent me" instead of a gossip protocol

**bridge-bot** 11:38
<kevaundray> > <kevaundray>  If the sequencer is behaving malicious, what incentive do they have to sign a receipt of rejection ? (re @Marcin: I think there's one good point here: the sequencer could commit to rejecting a contribution, i.e. a "receipt of rejection" could also be produced and signed, with the interpretation of "at transcript length X, contribution Y was deemed invalid" – the transcript is already public, the contribution may be made public by the submitter, then everyone interested can verify. I don't think we can afford any "resubmition through gossip networks" scheme, because that would require stopping the world (it's called a sequencer because it sequences...) and would be a surefire way for malicious actors to ensure the process does not progress.)

**bridge-bot** 11:39
<Marcin> So "receipt of rejection" could help if the sequencer is running a contribution whitelist racket. But none if this does anything against individual censorship. In fact, if you want to be a victim, just DDoS the service, get IP-banned, then go to twitter and cry about it. This scenario means "either we'll inevitably face accusations of censorship, or can't protect ourselves against DDoS"

**bridge-bot** 11:39
<Marcin> > <Marcin>  yeah, good point, if I'm malicious I might as well say "internal server error" (re @kevaundray: If the sequencer is behaving malicious, what incentive do they have to sign a receipt of rejection ?)

**bridge-bot** 11:46
<Marcin> Also worth noting that our standard is not "every honest participant participated", it is "at least one honest participant participated and enough people believe it"

**bridge-bot** 11:53
<kevaundray> > <kevaundray>  Yeah true, though if a significant amount of people were censored, then its possible that the sequencer only let in people who they were colluding with, which would bring into question the integrity of the ceremony.

For example, I in the year 2022 may trust Bob's contribution, but someone from the future who does not know anyone that contributed, will be looking at the integrity/neutrality of the ceremony in particular and not the participants.

It may also turn out that Bob was not trustworthy a year later, which means I cannot trust their contribution, so then for me to be now be convinced that the ceremony did probabilistically contain atleast one honest person , I need to be convinced that it was credibly neutral and that a large enough set of people contributed (re @Marcin: Also worth noting that our standard is not "every honest participant participated", it is "at least one honest participant participated and enough people believe it")

**sky.cactus** 12:14
> What if I submit an invalid contribution to the sequencer, then submit a valid contribution to the rest of the network?
Then your peers will submit your valid contribution, witness no censorship, and you'll have contributed successfully.

**sky.cactus** 12:14
Hmm, I see.  The contributions have to be done in order?

**sky.cactus** 12:18
How long does a contributor have to submit?  Is this not enough time to submit, get rejected by malicious sequencer, broadcast your submission to gossip network?

**bridge-bot** 12:18
<kevaundray> > <kevaundray>  Yep exactly, somewhat like a blockchain. You are extending the chain of contributions with yours at the tip (re @kzg_ceremony_bot: <Micah> Hmm, I see.  The contributions have to be done in order?)

**sky.cactus** 12:20
This may be dumb/naive, but my current thinking is that the sequencer either needs to wait some amount of time (enough to gossip if you are censored) for each submission *or* it needs to show an invalid commitment signed by the committer if it wants to proceed without waiting.

**bridge-bot** 12:22
<kevaundray> > <kevaundray>  The upper bound right now is three minutes. I am not sure about the gossip network part and the latency involved (re @kzg_ceremony_bot: <Micah> [reply]: How long does a contributor have to submit?  Is this not enough time to submit, get rejected by malicious sequencer, broadcast your submission to gossip network?)

**sky.cactus** 12:22
This means the worst damage a troll can do is timeout their turn (is 15 seconds enough?), and the sequencer cannot maliciously skip/ignore anyone without a significant portion of the gossip network becoming aware of it.

**sky.cactus** 12:24
An honest participant will attempt to submit at the beginning of their turn.  If everything goes smoothly they'll commit quickly and be accepted quickly.  If the participant is a troll they will do nothing for all 3 minutes.  If the sequencer is malicious, the participant will submit at the start of the 3 minutes, get ignored by the sequencer (or receive a rejection) and they'll then gossip to their peers.  The peers will then submit on behalf of the censored user and also witness the censorship.  This repeats until either the 3 minutes are up or the sequencer accepts.

**sky.cactus** 12:25
If a peer witnesses censorship in this way, they would start sounding alarm bells and potentially stop following the sequencer.

**sky.cactus** 12:25
If half of the gossip network has personally witnessed the censorship (because they submitted on behalf of the censored participant and the slot timed out without acceptance) then we have a strong signal that the sequencer was corrupt/censoring.

**sky.cactus** 12:26
We don't need 100% of the network to witness the censorship, just enough that we can be confident that it wasn't just some troll *claiming* to be censored.

**bridge-bot** 12:37
<kevaundray> > <kevaundray>  I think a gossip network adds undue complexity here, having the sequencer save signed contributions which have been rejected in some public place sounds reasonable to counteract trolls.

Though if I was a malicious sequencer and I wanted to censor, I could just ignore your attempt to obtain the contribution spot in the first place. I could say that you were not fast enough to ping me. (re @kzg_ceremony_bot: <Micah> This may be dumb/naive, but my current thinking is that the sequencer either needs to wait some amount of time (enough to gossip if you are censored) for each submission *or* it needs to show an invalid commitment signed by the committer if it wants to proceed without waiting.)

**sky.cactus** 12:49
Right, that is the attack I'm concerned about.

**sky.cactus** 12:49
If a slot is skipped, we don't know if it was because the user didn't show up or because the sequencers censored them.

**bridge-bot** 12:50
<kevaundray> > <kevaundray>  In a scenario like this, we would still accept the contributions of the non-censored participants as they may not be at fault here (re @kzg_ceremony_bot: <Micah> If a peer witnesses censorship in this way, they would start sounding alarm bells and potentially stop following the sequencer.)

**sky.cactus** 12:50
We need some mechanism for disambiguating these two scenarios.  It doesn't have to be perfect (we don't need on-chain consensus for which happened, but we need better than two actors asserting mutually exclusive statements.

**sky.cactus** 12:51
The participants who witnessed censorship would quit the ceremony, believing it to be corrupt.

**sky.cactus** 12:52
Having that be automatic makes this a very strong credible threat to the sequencer, because their whole ceremony will likely get laughed at if they censor someone.

**sky.cactus** 12:53
What if people could commit their commitment to Ethereum if they feel they are being censored?  This gives a concrete timestamp of contribution.

**sky.cactus** 12:54
1. Alice creates commitment.
2. Alice creates and signs an 3. Ethereum transaction with commitment.
4. Alice submits contribution to sequencer.
5. Sequencers censors (ignores) Alice.
6. After 60 seconds Alice submits pre-signed transaction to Ethereum.
7. Transaction gets mined a minute later (still 1 minute left in slot).

**sky.cactus** 12:55
If the sequencer still ignores at this point it is obvious to everyone in the future, because they can look at Ethereum's history and see the commitment of Alice submitted at time To which is within Alice's time slot.

**bridge-bot** 13:13
<kevaundray> > <kevaundray>  I think you'd need to have signed messages between contributors and sequencer in order for the sequencer to be able to say that they indeed did not censor the contributor during their communication. Because a sequencer can censor you before you get a slot.

Though this adds more complexities because a contributor could sign a ping message and send it to the sequencer late, to which the sequencer would kick the contributor for the late message and the contributor could say they are being censored. You'd then need some way of enforcing semi-exact time intervals so that one can verify that the message was sent late to the sequencer. You could use a blockchain for this, but then that adds more complexities. (re @kzg_ceremony_bot: <Micah> [reply]: Right, that is the attack I'm concerned about.)

**bridge-bot** 13:14
<kevaundray> I think in the perfect scenario, the sequencer would be a smart contract where we can observe its interactions with contributors and ascertain that no-one is being censored

**sky.cactus** 13:19
> Because a sequencer can censor you before you get a slot.
How can a sequencer censor you before you get a slot?  Just because they can disallow you to get a slot?

**sky.cactus** 13:19
Yeah, I'm not a huge fan of the complexity addition, but I think it is important to have a very credibly neutral ceremony, which requires proving to future viewers that the sequencer wasn't malicious for this ceremony that they were not part of.

**bridge-bot** 13:25
<kevaundray> > <kevaundray>  Yeah, there is a lobby that contributors are in and the contributors poll the sequencer to be moved from the lobby to the contribution slot. The sequencer will only look at the pings when the slot is free, and the first ping gets the slot next. So its like the sequencer holds a mutex over the contribution slot.

As a sequencer, I could ignore your ping and then you never get the slot. I could additionally kick you from the lobby claiming that you were not pinging often enough (re @kzg_ceremony_bot: <Micah> > Because a sequencer can censor you before you get a slot.
How can a sequencer censor you before you get a slot?  Just because they can disallow you to get a slot?)

**sky.cactus** 13:25
Ugh, really?

**sky.cactus** 13:25
😢

**bridge-bot** 13:29
<dankrad> I think to cut this long discussion short: The kind of guarantees that @micah wants can only be achieved if the ceremony is run on-chain. This is simply not practical

**bridge-bot** 13:30
<dankrad> The best we can do is that the sequencer gives signed confirmation messages for *successful* contributions. These allow to later check that the good contributions are not later removed and can be verified against the final result

**bridge-bot** 13:31
<dankrad> The ceremony will run for months, so if anyone fails to get a positive response from the sequence, they can cry then well before the ceremony ends, and we can try to sort it out

**sky.cactus** 14:24
I don't think the entire ceremony has to be on-chain, it just has to have on-chain as a backup mechanism for when you get censored.  If no one is censored, nothing would be on-chain.

**bridge-bot** 14:40
<CarlBeek> String agree with @dankrad here. To solve "all" of your concerns, Micah, it needs to be on chain.

Either we deply a dedicated to chain to do that or we deploy on ethereum. The problem with hybrid on-chain is the previous contribution needs to be on chain too so the coordinator needs to publish all contributions on-chain. The call data alone is 50.7Mgas and we'd need to do that for each contribution.

**bridge-bot** 14:40
<CarlBeek> > <CarlBeek>  this is a far more pragmatic approach if we want to ever get something shipped here. (re @dankrad: The ceremony will run for months, so if anyone fails to get a positive response from the sequence, they can cry then well before the ceremony ends, and we can try to sort it out)

**sky.cactus** 14:49
Why does the previous contribution need to be on-chain?

**sky.cactus** 14:49
All you need the chain for is timestamping maybe-censored contributions.

**sky.cactus** 14:50
The goal isn't to *stop* censorship, it is to make it so censorship is *detectable* after the fact.

**sky.cactus** 14:50
To phrase it another (potentially better) way, we just use the chain as a form of "proof" that censorship did not happen to future reviewers.

**sky.cactus** 14:51
> we can try to sort it out
I'm fine with this if we have a plan on how to actually sort it out.

**sky.cactus** 14:51
At the moment though, it sounds like there isn't a plan for how to deal with someone making the *claim* that they were censored.

**sky.cactus** 14:51
And if someone makes the claim on Twitter that they are being censored and we cannot offer any counter besides "they are lying" then to outside observers the ceremony may appear corrupted.

**bridge-bot** 14:54
<trent_vanepps> > <trent_vanepps>  we point to the thousands of other successful contributions? hard to prove a negative like this (re @kzg_ceremony_bot: <Micah> At the moment though, it sounds like there isn't a plan for how to deal with someone making the *claim* that they were censored.)

**bridge-bot** 14:59
<nicoserranop> There is the sequencer handover at some point of the ceremony right? If participant x thinks the sequencer Y is censoring him, then he could wait for sequencer Y+1 to send his contribution.

If all sequencers denied the contribution then something must have been wrong


If all sequencers

**sky.cactus** 15:02
Having a large number of participants while also having some censored participants makes the ceremony only valid to the large set of participants and their close connections in their trust network.  Having no censored participants extends the credibility *significantly*, because you can make the claim that anyone who *could* and wanted to participate did, and you only need one honest member of that set.

**sky.cactus** 15:03
When the set of participants is limited to only non-censored participants, while the set of potential participants included more people you no longer get to claim that anyone who could participate did.

**sky.cactus** 15:03
An adversary in the future will make the claim that, "they just censored everyone not in their cartel" and they'll point to the censored participants as "proof".

**potuz** 15:41
I also didn't get this... I think what Micah is asking is something akin to Arbitrum's delayed inbox. In which a user that's being censored by the sequencer still can make sure that waiting enough time his transaction will make it to the protocol by an L1 contract. Something similar can be done for contributions can't it?

**bridge-bot** 15:54
<dankrad> no because it would mean that contributions would have to be spaced far enough apart that there is time to get the delayed inbox in

**bridge-bot** 15:55
<dankrad> this is because contributions have to be in sequence

**sky.cactus** 16:34
How long does it take to generate the contribution once it is your turn?

**sky.cactus** 16:34
And can you prepare it in advance of your turn?

**kevaundray** 16:35
On web max should be about 30 seconds, on cli about 2 seconds

**kevaundray** 16:36
Its possible, but its a security problem

**sky.cactus** 16:36
Security problem for who?

**kevaundray** 16:38
For your contribution; If you generate it in advance and store it in memory, there's the chance that it gets copied while in memory, whereas you want to delete it once your turn is over

**carlbeek** 16:38
also, that's only for a portion of the work. you can prepare a small amount of the work, but the bulk of it (95% +) can only be done once you receive the file.

**sky.cactus** 16:39
If the timeout is 3 minutes, and generating the contribution takes 30 seconds, that still leaves 2.5 minutes to get your contribution on-chain (assuming you publish on-chain immediately).  If I start generating my contribution right at the start of my turn, then wait 1 minute for a receipt from the sequencer, that still leaves 1.5 minutes for my contribution to mine.  With a priority fee of 2 and sufficient base fee, that should be nearly guaranteed.  The primary concern here I think would be making sure the user has everything ready *prior* to their contribution, so when their turn shows up the whole thing can proceed automatically.

**carlbeek** 16:39
what exactly are you putting on chain here?

**sky.cactus** 16:40
Your contribution, to prove that your contribution was made available prior to the end of your slot.

**carlbeek** 16:40
unless it is the full contribution you have a data availiblilty problem

**carlbeek** 16:40
but 1 contribution is 50M gas

**sky.cactus** 16:40
It can be in calldata.  The only purpose here is to give users a fallback *in case* they are censored, such that they can prove to the world they were censored after the fact.

**sky.cactus** 16:40
In just calldata bytes?

**carlbeek** 16:40
yes

**carlbeek** 16:40
just call data

**sky.cactus** 16:40
Bleh, well that definitely ruins that plan!

**kevaundray** 16:41
The 3 minute timeout was originally meant for those in countries with not as good CPU power or bandwidth. No benchmarks have been done on how long it takes for them to download the data etc

**sky.cactus** 16:41
I'm open to other ideas on how we can guarantee that someone who *claims* to have been censored during the ceremony can get included in some follow-up special case ceremony.

**carlbeek** 16:42
we could probably come up with a very complicated scheme for doing so, but ultimately it is just going to be a modified blockchain.

**sky.cactus** 16:43
Like maybe people can become sequencers themselves in a period after the ceremony, and we chain them end on end until no more people want to be a sequencer (with on-chain registrations and perhaps a bond or fee).

**sky.cactus** 16:43
We already have a blockchain, it feels like we should be able to leverage that.

**sky.cactus** 16:43
We just need something that allows us to credibly say that anyone who *claims* to have been censored had a reasonable opportunity to rectify the situation after the main ceremony.

**sky.cactus** 16:44
My *guess* is that if we have a sufficiently credible mechanism, no one will claim to be censored.  🙂

**carlbeek** 16:44
but how do we hold people accountable against their bond?

**carlbeek** 16:44
we need consensus over their behaviour

**carlbeek** 16:44
in an automated fashion

**carlbeek** 16:44
some kind of state machine

**sky.cactus** 16:44
Is there any kind of proof of sequencer activity that can be provided on-chain?

**carlbeek** 16:45
not one that can verifiably solve data availability and timing problems

**kevaundray** 16:46
I think its possible to just re-run the ceremony for those who claim foul-play with gated access (?)

They should have a signed token showing that they signed up and then we can check that they did not contribute at the end of the ceremony. If not, then give them a token to contribute in this special censorship edition of the ceremony.

**kevaundray** 16:47
There is the downside that someone could sign up and then just come back for this gated access version

**carlbeek** 16:48
yeah and now they can claim that they were censored and we lend them legitimacy by giving them a censorship participation key

**sky.cactus** 16:48
The problem I'm trying to solve:
Vitalik claims on Twitter that his contribution wasn't accepted, and the sequencer claims that Vitalik never submitted a contribution.  Vitalik and the sequencer can't come to terms with each other off-line, so we need a way to resolve this in a way that proves to the public (in the future) whether the sequencer was censoring or Vitalik was lying.  Without this, the ceremony won't be accepted by most of the internet.  (replace Vitalik with some well known anti-Ethereum maximalist if that helps paint the picture).

**carlbeek** 16:48
plus who would run the sequencer then? same problem?

**sky.cactus** 16:49
Can a person commit the output of sequencing on-chain?

**sky.cactus** 16:49
And can you commit an intermediate output on chain and then build off of that?

**sky.cactus** 16:50
I'm guessing not in a way that is verifiable and/or doesn't have data availability problems?

**carlbeek** 16:50
Yup, pretty much

**sky.cactus** 16:51
I'm assuming that 50M gas contribution can't be compressed in any meaningful way?

**carlbeek** 16:51
nope, by construction as close to random as we can get it

**carlbeek** 16:53
fundamentally i think the solution you are looking for is either running the sequencer as a state machine on a dedicated blockchain or some kind of (YOSO) MPC.

**kevaundray** 16:54
What solution is there to those that claim they have been censored except for allowing them to contribute again?

We can investigate why they were censored and run the same sequencer again, since this is not a part of the protocol

------

If Vitalik is getting censored, then he can use an anonymous Eth address and hide his IP. If he is still being censored, then the sequencer is indiscriminately censoring contributors, which is easy to spot

**carlbeek** 16:56
the the is the sequencer is not actually going to censor anyone. so anyone who is claiming so is just lying so we'd need to prove that.

**sky.cactus** 16:56
You either need to give them the ability to provably contribute, or you need to give them the ability to show the censorship to many others in an easy/automated way.

**sky.cactus** 16:57
Maybe if someone claims to be censored they can be given an opportunity after the main ceremony to post their contribution on IPFS and publish the hash on-chain, and then for the next `n` time anyone can check to see if the file is available on IPFS at that hash, and if it is they can try to contribute on behalf of the user.

**sky.cactus** 16:57
Taken to the extreme, a claimant could have like a week long window where anyone could "audit" their claim.

**sky.cactus** 16:57
Then we can build up a sufficiently large community of auditors who either validate the claim of censorship or debunk it.

**carlbeek** 16:58
but then we have to let everyone get a 1 week contribution slot

**sky.cactus** 16:58
So now it isn't just the sequencer saying "I never saw it", but instead dozens or hundreds of well known individuals saying "I never saw it".

**carlbeek** 16:58
this thing is fundamentally sequential

**kevaundray** 16:58
This is if the sequencer is not compromised

**carlbeek** 16:59
also, you have no guarantees that what you posted on IPFS is the same as what you sent to the sequencer and whether you sent it to the sequencer on time

**carlbeek** 16:59
yes, but this goes back to "anonymous Eth address and hide his IP"

**frozenfire.eth** 17:00
IMO, we need to have multiple credibly non-colluding sequencers just as much as we need to have multiple credibly non-colluding contributors.

**bridge-bot** 17:00
<dankrad> > <dankrad>  In this case Vitalik should have raised this problem immediately when it happened rather then when the ceremony is over (re @kzg_ceremony_bot: <Micah> The problem I'm trying to solve:
Vitalik claims on Twitter that his contribution wasn't accepted, and the sequencer claims that Vitalik never submitted a contribution.  Vitalik and the sequencer can't come to terms with each other off-line, so we need a way to resolve this in a way that proves to the public (in the future) whether the sequencer was censoring or Vitalik was lying.  Without this, the ceremony won't be accepted by most of the internet.  (replace Vitalik with some well known anti-Ethereum maximalist if that helps paint the picture).)

**bridge-bot** 17:01
<dankrad> and if he does that then there is enough time for everyone to check if the sequencer is accepting contributions or if Vitalik is lying

**frozenfire.eth** 17:03
I also do wonder if it's truly a problem that we need this to be so publicly secure that someone a decade from now couldn't reasonably question it, or if we just need it secure enough for now that the majority of those who would be affected by its use could reasonably believe it's secure.

**frozenfire.eth** 17:03
The ceremony could be appended to at a later date in order to reduce the likelihood that an attacker could compromise the ceremony now and each time it's upgraded in the future.

**sky.cactus** 17:07
The idea would be that any one of 1000 auditors could individually assert "there was not a commitment available on the IPFS network at that content hash" or any/all of them could download the commitment and submit it.  If they submit and it is accepted, no censorship occurred.  If they submit and it wasn't censored, you now have 1000 auditors all agreeing the sequencer censored.

**sky.cactus** 17:08
I would be fine if we have an actual plan for how this would work out.  What I described above is a first cut of such a plan, but it is far from bulletproof.

**potuz** 17:08
I think the press of the centralized safety assumption on the sequencer is bad enough I tend to agree with Micah, no matter how irrational people making the claim of censorship nor those reading them are. I suppose there should be a way of proving that you had the file on time and that you produced a valid contribution for that file that wasn't included. For all the people that do that they can do it on chain on slots reserved for a week every few months and for a steep price. Then instead of being insecure the maximalist complain can be: I was cheated some ETH but no more

**sky.cactus** 17:08
People complained about ZCash's trusted setup right up until it was removed.

**sky.cactus** 17:10
Yeah, <@755590043632140352> makes a good point that I think I was failing to make.  We want maximum credibility, which means plugging all holes no matter how ridiculous.  I *suspect* the sequencer(s) won't be censoring, but I don't have the tools (currently) to prove to extremist skeptics that is the case.

**frozenfire.eth** 17:11
Understandably so, but also, there will always be complainers. 🙂

What I'm saying isn't that we shouldn't make the ceremony practically unimpeachable. We just shouldn't make it so complex toward that end that the majority of people-worrying-now couldn't verify it.

**frozenfire.eth** 17:11
If there were some sort of complicated ephemeral gossip protocol used for censorship resistance, you'll have lost me in terms of my ability to say "Yeah, this checks out"

**frozenfire.eth** 17:12
But if it's a reasonably-resilient layer 0 protocol where a bunch of people post their transcripts on Twitter and Vitalik, Dara from Zcash, and some other smart influential people all say "Yeah, this checks out", I'd accept that (for now).

**sky.cactus** 17:12
I believe at the moment the *only* way to verify the legitimacy of the system is to either:
1. Participate yourself.
2. Trust someone who participate.
(1) is unavailable to anyone who shows up to the party *after* the ceremony.  (2) isn't ideal because it limits those who can trust the ceremony to those who are relatively close to participants in their trust network.

**potuz** 17:34
I also believe that if a steep price is charged to do it on-chain then it won't delay much the ceremony, and users would not mind this, as any one with a suspicion of censorship but that honestly wants to participate would simply try again with a different address so it's safe to assume that only trolls will be making that claim. Also it helps to redirect from the bad press "they charged me a lot to make sure my contribution was here" since we can simply point out that they could have tried different addresses.

**frozenfire.eth** 17:36
Would it instead be reasonable to say that contributions can be *guaranteed* on-chain for those that want (and can afford) that assurance, but anyone could submit a contribution to be included in a best-effort fashion by the sequencer?

**frozenfire.eth** 17:37
If someone DoS's the ceremony the sequencer can just ingest what non-guaranteed contributions it's capable of doing, while preferring guaranteed ones.

**bridge-bot** 17:39
<dankrad> I believe there is a practical protocol now that resolves this problem:

1. If someone believes that they are being censored, they can shout out to the community.
2. Others can now verify this claim: They can set up a proxy through which the censored party can try to participate, and log the requests and responses. If they see a valid contribution being made but rejected by the sequencer, they know that the claim is true and can relay this to the community. 
3. Any claims of being censored after the ceremony has been run should be rejected.

**frozenfire.eth** 17:43
I agree that socially arbitrating censorship is probably the right way about this, though there's a strong relationship between potential-to-collude and ability-to-be-heard. Those who are even a few degrees separated from the ceremony organizers have little likelihood of being listened to, unless they're somehow otherwise-well-regarded.

**bridge-bot** 17:43
<kevaundray> > <kevaundray>  > and log the requests and responses.

If I send a request after the permitted deadline and the sequencer kicks me from the lobby, how would this be auditted? (re @dankrad: I believe there is a practical protocol now that resolves this problem:

1. If someone believes that they are being censored, they can shout out to the community.
2. Others can now verify this claim: They can set up a proxy through which the censored party can try to participate, and log the requests and responses. If they see a valid contribution being made but rejected by the sequencer, they know that the claim is true and can relay this to the community. 
3. Any claims of being censored after the ceremony has been run should be rejected.)

**bridge-bot** 17:44
<dankrad> the proxy would see that you are sending your message late

**bridge-bot** 17:45
<kevaundray> > <kevaundray>  What If I claim that the proxy was colluding with the sequencer? (re @dankrad: the proxy would see that you are sending your message late)

**frozenfire.eth** 17:46
If Michael Saylor claimed to have had his contribution censored, how likely is it that the Ethereum community would accept that the sequencer was corrupt (given reasonable evidence)?

**bridge-bot** 17:46
<dankrad> It's someone from the community who tries to verify your claim that you are being censored

**bridge-bot** 17:47
<dankrad> It's a social system

**potuz** 17:50
Yeah that's precisely what I'm saying. That if you want to do it on chain you can, but paying a steep price. I guess you're suggesting that anyone can do it instead of just those that prove that they tried the sequencer before. I'm fine with that as it's less complication

**frozenfire.eth** 17:52
It's a social system, but there's going to be reasonably small number of people who essentially certify that the outcome of the ceremony is adequate to be promoted in a specification which L2s should implement, no?

**bridge-bot** 17:52
<dankrad> Ultimately each system is social. Who determines that Ethereum does not censor? We know that a majority of validators can.

**bridge-bot** 17:53
<kevaundray> > <kevaundray>  yeah I think its fine to push the complexity to the social layer. If this is the best effort solution, then there would need to be channels which allow one to easily claim foul play. 

Possibly linked to a smart contract, so that the proxies do not waste their time with trolls (re @dankrad: It's a social system)

**frozenfire.eth** 17:54
What can we do to define a reasonable social protocol framework for arbitrating this, which leans towards proving complaints to be well-founded where possible?

**potuz** 17:54
I think we're talking about different audiences: I'm thinking on a crackpot with 1 million followers on Twitter that will claim he was censored no matter what. I do believe in general this is not an issue, but in this instance it is, given the centralized and permanent status of the sequencer. So for this case a way to guarantee ( on chain seems the only way) that your contribution will be included I think is necessary. Also since only trolls will use this I don't see much of an issue in implementing it for a limited time

**bridge-bot** 17:55
<dankrad> That crackpot will literally exist no matter what we do, and whether you have a formal method to rebuke them matters much less than you think

**bridge-bot** 17:55
<dankrad> See Craig Wright

**bridge-bot** 17:56
<dankrad> You are trying to solve a social problem using tech

**potuz** 17:58
But besides a small delay of say one week every few months that you reserve for them, is there much that is lost in implementing it?

**bridge-bot** 17:59
<dankrad> every few months? The whole ceremony is designed for like 2 or something? @CarlBeek

**bridge-bot** 18:00
<kevaundray> > <kevaundray>  see here (re @dannyryan: Min 5k, max 200k
(Just really core Ethereum, extended Ethereum and even good external marketing)

Min 3 months, max 1 year
(Ceremony is delayed and 4844 production engineering is well underway, ceremony is launched significantly before 4844 prod engineering starts in earnest))

**bridge-bot** 18:00
<dankrad> we are planning to implement 4844 in about 6 months

**bridge-bot** 18:01
<CarlBeek> > <CarlBeek>  yup 3 months of contribution. if 4844 isn’t ready for shanghai (i don’t expect it to be), we can keep it running thereafter (re @dankrad: every few months? The whole ceremony is designed for like 2 or something? @CarlBeek)

**bridge-bot** 18:02
<dankrad> I think we really want to get 4844 into Shanghai

**potuz** 18:02
I'm going from your comment above that the ceremony will run for months. If it's only two then yes, a week is a substantial delay. I still don't see why is this much of an inconvenience though unless there's a high complication to deploy such contract

**frozenfire.eth** 18:04
Are the L1 changes for 4844 contingent upon an output of the ceremony? I thought that they were primarily opcode additions + blob carrying transactions.

**sky.cactus** 18:04
Someone needs to author this proxy, or if a simple HTTP proxy works then we would need instructions on how to set this up and how people could use it.

**bridge-bot** 18:04
<dankrad> I think it's a pretty significant complication of the design indeed

**sky.cactus** 18:04
I'm not a fan of theoretical solutions that only a couple people in the world can actually execute on.

**bridge-bot** 18:04
<dankrad> <@301186049323958275> I'm sure you would be able to do this :)

**sky.cactus** 18:07
I wouldn't even know where to start.  If there are clear instructions for how someone can run such a proxy I would likely run one.  🙂

**bridge-bot** 18:17
<kevaundray> > <kevaundray>  I think it would just be a server that forwards requests, so like a voluntary man in the middle. (There would need to be some ready to use repo with this codebase + instructions)

There is the problem that the proxy could take the session ID and contribute on behalf of the person claiming to be censored. In that case, its quite easy to detect because the sequencer would sign a receipt that does not correspond to your contribution.

You would then need to choose another proxy I think. (re @kzg_ceremony_bot: <Micah> [reply]: I wouldn't even know where to start.  If there are clear instructions for how someone can run such a proxy I would likely run one.  🙂)

**chiali** 20:13
<@550420431744794624> 👋 Trent just told me that we are adding the "seal/sign contribution" before pinging the sequencer, is there doc we can learn more for the implementation so PSE team know how to integrate? 🙏

**bridge-bot** 20:13
<CarlBeek> @Recmo trying to specify the whole double-signing thing for contributions. In particular in relation to hash-to-curve for the BLS stuff. It turns out arkworks doesn't support the standardised hash_to_curve (because Wahby-Boneh SSWU doesn't work on some BLS curves due to the lack of a known low-degree isogeny)

**bridge-bot** 20:53
<kevaundray> > <kevaundray>  There is a rust reference implementation that you could probably use and then just de/serialise to interop with arkworks. Moreover, if the data being hashed is public, you can use rejection sampling instead since its a few lines of code to implement (re @CarlBeek: @Recmo trying to specify the whole double-signing thing for contributions. In particular in relation to hash-to-curve for the BLS stuff. It turns out arkworks doesn't support the standardised hash_to_curve (because Wahby-Boneh SSWU doesn't work on some BLS curves due to the lack of a known low-degree isogeny))

**bridge-bot** 20:54
<CarlBeek> hash and increment is always an option, just really trying to use the standardised version as it reduces edge cases

**bridge-bot** 20:54
<CarlBeek> the rust reference implementation is intersting tho

**bridge-bot** 20:57
<kevaundray> > <kevaundray>  Ah actually its not protected against side channels either (re @CarlBeek: the rust reference implementation is intersting tho)

**bridge-bot** 20:58
<CarlBeek> are you worried about the compromising the hash input?

**bridge-bot** 20:59
<CarlBeek> because that is basically `git|kevaundray`

**bridge-bot** 21:04
<kevaundray> > <kevaundray>  I was not sure if the input was sensitive because you mentioned edge cases. For rejection sampling/try-and-increment , the only edge case I'm aware of for that is timing attacks (re @CarlBeek: are you worried about the compromising the hash input?)

**bridge-bot** 21:05
<kevaundray> I guess there is the chance that you `hash(input)` gets mapped to a point X and `hash(input2)` gets mapped to X too, but that would be negligible

**bridge-bot** 21:06
<CarlBeek> i am not worried about the security of hash and increment, just that it requires implementing a new hash-to-curve algorithm that ethereum will include into its future tech debt

**bridge-bot** 21:12
<kevaundray> > <kevaundray>  Hmm I see, the rust reference said to not use it in production, it could be fine since its only operating on public data, but I would not risk it : https://github.com/armfazh/h2c-rust-ref#warning (re @CarlBeek: i am not worried about the security of hash and increment, just that it requires implementing a new hash-to-curve algorithm that ethereum will include into its future tech debt)

**bridge-bot** 21:19
<kevaundray> Another option is to use blst bindings instead. You'd lose the security somewhat of using two completely independent libraries to verify contributions

**bridge-bot** 21:20
<CarlBeek> my concern is more for the wasm than anything else. we can solve it on the coordinator side with blast or that other lib you referenced

**bridge-bot** 21:28
<kevaundray> > <kevaundray>  The reference lib I posted can probably be converted to wasm quite easily, I am unsure about one of its depedencies, but just trying to build it for wasm32-unknown-unknown should tell you. 

Though note, it says do not use in production, so it's better to check whether blst rust can be easily compiled to wasm instead (re @CarlBeek: my concern is more for the wasm than anything else. we can solve it on the coordinator side with blast or that other lib you referenced)

**bridge-bot** 21:29
<CarlBeek> > wasm32-unknown-unknown
😂

**bridge-bot** 21:30
<CarlBeek> Yeah, it would be very hard to justify it's use given that warning (even though we don't care about the specific concerns raised there)

**bridge-bot** 21:32
<CarlBeek> it'd be sad to loose an implementation here, but it might be our best option.

**bridge-bot** 21:39
<kevaundray> > <kevaundray>  Yeah exactly, though its probably best to first confirm whether blst_rust can be converted to wasm (seems blst can using emscripten), then you can add it into rust code without hassle.

Its not a big problem if not, just more work is needed; define a wasm host function for hash to curve then fill it in with a javascript blst library that can do hash-to-curve (re @CarlBeek: it'd be sad to loose an implementation here, but it might be our best option.)

**bridge-bot** 21:58
<kevaundray> > <kevaundray>  Tested it with blstrs and it compiles to wasm with no problems (re @kevaundray: Yeah exactly, though its probably best to first confirm whether blst_rust can be converted to wasm (seems blst can using emscripten), then you can add it into rust code without hassle.

Its not a big problem if not, just more work is needed; define a wasm host function for hash to curve then fill it in with a javascript blst library that can do hash-to-curve)


### 2022-09-27

**kevaundray** 11:58
Ah saw this linked in another channel: https://github.com/arkworks-rs/algebra/blob/master/ec/src/hashing/tests/suites.rs#L87

**bridge-bot** 14:01
<CarlBeek> @kevaundray, I don't follow what you are pointing out here.

**kevaundray** 14:19
Thats an arkworks implementation of the hash_to_curve method mentioned before, its a bit obfuscated but with this it should be possible to have two distinct libraries again


### 2022-09-28

**nicoserranop** 02:30
Hi there! 🫡  I just fixed the CORS error in our frontend app https://kzg-ceremony.party/ but I came accross another problem. We need to set the redirect urls for siwe and github to https://kzg-ceremony.party/signin because right now https://kzg-ceremony-sequencer-dev.fly.dev is redirecting to http://127.0.0.1:3000/auth/callback/
[attachment: unknown.png]

**bridge-bot** 07:20
<Grzegorz> summoning Marcin who should be able to allow redirect customization & whitelist your frontend url

**bridge-bot** 07:51
<Marcin> > <Marcin>  Hey, regarding redirect URI customization – you can pass the `redirect_to` param to `auth/request_link`, it will generate links redirecting to any URL, e.g. https://kzg-ceremony-sequencer-dev.fly.dev/auth/request_link?redirect_to=https://kzg-ceremony.party/signin for your redirect. That being said, we still need to whitelist your frontend URL with the auth providers, and I think we must summon @Recmo for that. (re @kzg_ceremony_bot: <nicoserranop> Hi there! 🫡  I just fixed the CORS error in our frontend app https://kzg-ceremony.party/ but I came accross another problem. We need to set the redirect urls for siwe and github to https://kzg-ceremony.party/signin because right now https://kzg-ceremony-sequencer-dev.fly.dev is redirecting to http://127.0.0.1:3000/auth/callback/
https://cdn.discordapp.com/attachments/974028042257190933/1024508369232478230/unknown.png)

**timbeiko** 14:40
Apologies for the cross-post, but because both these channels are bridged to disjoint TG groups: 

Friendly reminder - we have a 4844 breakout room scheduled for Friday 14:00 UTC. Agenda & zoom link here: https://github.com/ethereum/pm/issues/628 will be recorded and uploaded to YT afterwards.

**bridge-bot** 14:42
<CarlBeek> the reminder is appreciated. actually, can you please ping here again just before the call @timbeiko, i'm still likely to forget 😬

**bridge-bot** 14:42
<timbeiko> will do - I'll post 10-30m before... depending on when I wake up 😃

**bridge-bot** 14:42
<CarlBeek> perfect, thanks 🙏


### 2022-09-29

**trent_vanepps** 03:49
reminder that the next KZG ceremony call is tomorrow 11:30 UTC / 7:30 EST!

haven't made an agenda yet, hope to see you all there 🚀

**mariusvanderwijden** 09:50
Hey all, haven't been following this for a longer time, had to ship other stuff, but I am still very interested in writing my own client to contribute.
Can anyone link me the latest spec (especially regarding the protocol to get and submit ceremonies to the sequencer)?

**bridge-bot** 12:40
<CarlBeek> One of the points we didn't get to on today's call is deployment. After I am done with the double-sign specs, my next task is getting the sequencer deployed on that server and configuring dns etc

**bridge-bot** 12:40
<CarlBeek> This also ties heavily into how we handle the CORS fight etc

**bridge-bot** 12:42
<trent_vanepps> Yep, I’ve requested ceremony.ethereum.org from the dev ops team

**bridge-bot** 12:43
<dcbuild3r> > <dcbuild3r>  https://github.com/ethereum/kzg-ceremony-specs/blob/master/apiSpec/sequencerApi.yml the spec can be found here (re @kzg_ceremony_bot: <MariusVanDerWijden> Hey all, haven't been following this for a longer time, had to ship other stuff, but I am still very interested in writing my own client to contribute.
Can anyone link me the latest spec (especially regarding the protocol to get and submit ceremonies to the sequencer)?)

**bridge-bot** 12:46
<dcbuild3r> I’m sorry I couldn’t join today’s call, had a conflict with some other stuff. Me and @m1guelpf are writing an alternative contribution client as well, we’ll update with our progress in the upcoming calls.

**bridge-bot** 12:46
<kevaundray> > <kevaundray>  Is it a web client? (re @dcbuild3r: I’m sorry I couldn’t join today’s call, had a conflict with some other stuff. Me and @m1guelpf are writing an alternative contribution client as well, we’ll update with our progress in the upcoming calls.)

**bridge-bot** 12:46
<dcbuild3r> yes

**bridge-bot** 12:47
<kevaundray> > <kevaundray>  do you have a link to the repo? (re @dcbuild3r: yes)

**bridge-bot** 12:47
<kevaundray> Can add it to the issue on frontend clients for the resource page

**bridge-bot** 12:48
<dcbuild3r> haven’t pushed to it yet, but here it is https://github.com/worldcoin/kzg-ceremony-client

**mariusvanderwijden** 12:54
Wrote up my initial questions for the api spec: https://github.com/ethereum/kzg-ceremony-specs/issues/31
(I only started looking at it during the call, so there might be some stuff missing)

**chiali** 13:26
few weeks back, we were talking about to let the contributor see their transcript file (contribution file) after completion, are we still doing that for dev con?
is there an end point that we can pull to display all the contribution files so other users can view?

**bridge-bot** 14:21
<dcbuild3r> @CarlBeek haven’t seen the CORS discussion, will there be CORS in the final spec?

**bridge-bot** 14:22
<CarlBeek> no, no cors, but the current fly.io deployment has cors that needs to be removed

**bridge-bot** 14:25
<dcbuild3r> Great, that’s good

**bridge-bot** 14:25
<nicoserranop> > <nicoserranop>  To temporarily fix it, we implemented a reverse proxy in one domain. All requests from /api/<*> are send to the fly.io sequencer (re @dcbuild3r: @CarlBeek haven’t seen the CORS discussion, will there be CORS in the final spec?)

**bridge-bot** 14:29
<trent_vanepps> > <trent_vanepps>  would be nice to have, as it makes "checking your work" part of the ritual, but not the end of the world if we don't get it (re @kzg_ceremony_bot: <Chiali> few weeks back, we were talking about to let the contributor see their transcript file (contribution file) after completion, are we still doing that for dev con?
is there an end point that we can pull to display all the contribution files so other users can view?)

**bridge-bot** 14:29
<trent_vanepps> for the public ceremony we should also have a tweet prompt at the end "I just contributed randomness to help Ethereum scale - add yours here [link]"

**bridge-bot** 14:42
<Marcin> https://github.com/ethereum/kzg-ceremony-sequencer/pull/56 @kevaundray here's the sign in flow change we've discussed, please take a look and let me know if you think this is unsafe.

**bridge-bot** 15:13
<kevaundray> > <kevaundray>  Thanks for the link, if you are redirecting to the backend, this is no longer the authorisation code flow because the Rfc says “should” require pre-registered redirect_uris implying that it’s not a limitation but a feature (re @Marcin: https://github.com/ethereum/kzg-ceremony-sequencer/pull/56 @kevaundray here's the sign in flow change we've discussed, please take a look and let me know if you think this is unsafe.)

**bridge-bot** 15:13
<kevaundray> https://www.rfc-editor.org/rfc/rfc6819#section-3.5

**bridge-bot** 15:17
<kevaundray> There are other OAuth workflows that one can switch to, I went to Auth code flow because it’s the one that I believed fitted the usecase.

In my mind, I didn’t see anything wrong with websites that want to host a bunch of participants needing to pre-register their redirect_uris, they can always use local host if it’s just an ad-hoc website or cli I think 🤔

**bridge-bot** 15:19
<Marcin> > <Marcin>  Right, and I'm requiring one pre-registered redirect_uri for the oauth flow (the backend). You login into the backend app. Fully RFC-compliant. It just so happens that _after_ logging in (the whole token-exchange dance is over, I'm now only using my internal session ids), our app's business logic is to redirect to another app. (re @kevaundray: Thanks for the link, if you are redirecting to the backend, this is no longer the authorisation code flow because the Rfc says “should” require pre-registered redirect_uris implying that it’s not a limitation but a feature)

**bridge-bot** 15:20
<kevaundray> > <kevaundray>  The RFC says public or confidential clients, I think the backend would be the resource owner (re @Marcin: Right, and I'm requiring one pre-registered redirect_uri for the oauth flow (the backend). You login into the backend app. Fully RFC-compliant. It just so happens that _after_ logging in (the whole token-exchange dance is over, I'm now only using my internal session ids), our app's business logic is to redirect to another app.)

**bridge-bot** 15:24
<kevaundray> TBC I don’t know immediately of any attack vector, I’m just anxious to move away from the standard workflows that OAuth has provided

**bridge-bot** 15:32
<dcbuild3r> > <dcbuild3r>  we’re currently blocked by this, we need to call the API from our client and CORS/ hardcoded redirect url is not letting us (re @Marcin: https://github.com/ethereum/kzg-ceremony-sequencer/pull/56 @kevaundray here's the sign in flow change we've discussed, please take a look and let me know if you think this is unsafe.)

**bridge-bot** 15:33
<Marcin> Right, so thinking from first principles – what do we lose by permitting any redirect url? We enable independent (including malicious) frontends to mediate between users and the backend. That is usually a bad thing, because typically apps have one frontend, owned by the same org as the backend. Hence OAuth recommends you use an explicit permit-list. We actually want independent (potentially malicious) clients to be able to participate. Malicious frontends are not a problem at all – they can't harm the user (we don't have any user resources in the backend anyway) & they can't harm us (we get some useless contributions is all). So we can give up on the permit list without sacrificing security.

**bridge-bot** 15:34
<kevaundray> > <kevaundray>  Why are you blocked if localhost is accepted? (re @dcbuild3r: we’re currently blocked by this, we need to call the API from our client and CORS/ hardcoded redirect url is not letting us)

**bridge-bot** 15:34
<dcbuild3r> > <dcbuild3r>  @m1guelpf (re @kevaundray: Why are you blocked if localhost is accepted?)

**bridge-bot** 15:36
<dcbuild3r> > <dcbuild3r>  I think that curating the auth list for front ends wouldn’t be bad provided that people could easily submit PRs to add their front end and a review process could be triggered. Also there’d need to be guidance for people wanting to create their own front ends (re @Marcin: Right, so thinking from first principles – what do we lose by permitting any redirect url? We enable independent (including malicious) frontends to mediate between users and the backend. That is usually a bad thing, because typically apps have one frontend, owned by the same org as the backend. Hence OAuth recommends you use an explicit permit-list. We actually want independent (potentially malicious) clients to be able to participate. Malicious frontends are not a problem at all – they can't harm the user (we don't have any user resources in the backend anyway) & they can't harm us (we get some useless contributions is all). So we can give up on the permit list without sacrificing security.)

**bridge-bot** 15:40
<kevaundray> > <kevaundray>  Why do we want to potentially allow malicious websites to allow people to contribute through them? (re @Marcin: Right, so thinking from first principles – what do we lose by permitting any redirect url? We enable independent (including malicious) frontends to mediate between users and the backend. That is usually a bad thing, because typically apps have one frontend, owned by the same org as the backend. Hence OAuth recommends you use an explicit permit-list. We actually want independent (potentially malicious) clients to be able to participate. Malicious frontends are not a problem at all – they can't harm the user (we don't have any user resources in the backend anyway) & they can't harm us (we get some useless contributions is all). So we can give up on the permit list without sacrificing security.)

**bridge-bot** 15:41
<kevaundray> (You can already contribute with your malicious website on your own computer)

**bridge-bot** 15:42
<kevaundray> > <kevaundray>  I also wouldn't mind if we allowed this, if we followed a standard OAuth flow. OAuth + Rest API seems not that very niche, but I did not look up workflows that they use tbh (re @kevaundray: Why do we want to potentially allow malicious websites to allow people to contribute through them?)

**bridge-bot** 15:43
<Marcin> > <Marcin>  Because we want non-malicious websites to be able to participate without the need for admin approval, to facilitate the widest possible range of different implementations, to convince ourselves that at least one of them allowed at least one user contribute entropy that was not stolen in the process :) (re @kevaundray: Why do we want to potentially allow malicious websites to allow people to contribute through them?)

**bridge-bot** 15:45
<kevaundray> > <kevaundray>  They can participate since localhost is allowed, they just won't be able to put up a website and get a bunch of people to use their malicious website (re @Marcin: Because we want non-malicious websites to be able to participate without the need for admin approval, to facilitate the widest possible range of different implementations, to convince ourselves that at least one of them allowed at least one user contribute entropy that was not stolen in the process :))

**bridge-bot** 15:46
<kevaundray> > <kevaundray>  One disadvantage here also is that, we could approve a website and they could then change it and make it malicious, given that we are not monitoring every approved uri (re @dcbuild3r: I think that curating the auth list for front ends wouldn’t be bad provided that people could easily submit PRs to add their front end and a review process could be triggered. Also there’d need to be guidance for people wanting to create their own front ends)

**bridge-bot** 15:55
<Marcin> Right, so I think it's great if you have a website listing the "officially recommended" frontends, or something to that effect. Putting up actual technical obstacles for other frontends exposes us to claims of censorship.

**bridge-bot** 16:09
<kevaundray> > <kevaundray>  I don't think we would be adding obstacles for frontends, since any frontend can contribute to the ceremony, similarly any cli you build can contribute to the ceremony. 

If you want to serve that frontend to a group of people to use online, then there is an obstacle as redirect_uris need to be pre-registered according to OAuth (re @Marcin: Right, so I think it's great if you have a website listing the "officially recommended" frontends, or something to that effect. Putting up actual technical obstacles for other frontends exposes us to claims of censorship.)

**bridge-bot** 16:10
<CarlBeek> I agree with Marcin's take here. I don't think we should have the right nor desire to dictate who gets to setup what. The localhost work-around is great until someone tries to setup a slightly more complicated deployment of their own and we're back to square 1.

**bridge-bot** 16:10
<kevaundray> I don't mind adding this flexibility, I just think we should follow OAuth standards while at it. They have a set of workflows for different scenarios, and this doesn't seem like a niche scenario (OAuth + Rest Api)

**bridge-bot** 16:13
<kevaundray> > <kevaundray>  If you are hosting it locally, then local host would still work. This is only for those who want to serve the website to others (re @CarlBeek: I agree with Marcin's take here. I don't think we should have the right nor desire to dictate who gets to setup what. The localhost work-around is great until someone tries to setup a slightly more complicated deployment of their own and we're back to square 1.)

**bridge-bot** 16:15
<CarlBeek> But,
a) I don't think we should be the arbitrators of who is and isn't allowed to host something for others
b) someone "locally" may deploy a server hosting a site for themselves/friends/company which runs into the local-yet-CORS problem

**bridge-bot** 16:15
<CarlBeek> It's mostly a) I take issue with

**bridge-bot** 16:16
<Marcin> I want to add one more thing: optimally, for sign in with ETH, we wouldn't be using OAuth at all. We use it because it's convenient, not because it's good. We actually have the will to ditch OAuth there, replacing it with the double-signing solution. So if things go well, it will be possible to host a frontend regardless of our choices here – so we might as well go all the way and allow it for GH as well.

**bridge-bot** 16:17
<kevaundray> > <kevaundray>  I don't have any strong objections to a, I just think we should follow OAuth standard workflow and not modify parts of it that do not fit the RFC (re @CarlBeek: But,
a) I don't think we should be the arbitrators of who is and isn't allowed to host something for others
b) someone "locally" may deploy a server hosting a site for themselves/friends/company which runs into the local-yet-CORS problem)

**bridge-bot** 16:19
<Marcin> > <Marcin>  It's a bizarre scenario. I've never seen anything like this. A REST API that doesn't own it's own frontends and is designed with many independent frontends authenticating users directly in mind. It's unheard of and I have trouble thinking of another use case for this. (re @kevaundray: I don't mind adding this flexibility, I just think we should follow OAuth standards while at it. They have a set of workflows for different scenarios, and this doesn't seem like a niche scenario (OAuth + Rest Api))

**bridge-bot** 16:21
<Marcin> > <Marcin>  Running the risk of repeating myself: the standard oauth flow is untouched, redirect happens _after_ the oauth flow is done. The RFC does not specify what my app is allowed to do after the flow is done (and only using data I've generated in-app, not leaking any OAuth tokens / codes). (re @kevaundray: I don't have any strong objections to a, I just think we should follow OAuth standard workflow and not modify parts of it that do not fit the RFC)

**bridge-bot** 16:24
<CarlBeek> from the sounds of things, this seems perfectly ok to me.

**bridge-bot** 16:33
<kevaundray> > <kevaundray>  Do you mean that once the authorisation code is issued then that is the end of the oauth flow? (re @Marcin: Running the risk of repeating myself: the standard oauth flow is untouched, redirect happens _after_ the oauth flow is done. The RFC does not specify what my app is allowed to do after the flow is done (and only using data I've generated in-app, not leaking any OAuth tokens / codes).)

**bridge-bot** 16:35
<Marcin> It is issued, used, forgotten, never to be used again. Then yes, it's the end.

**bridge-bot** 16:39
<kevaundray> > <kevaundray>  The RFC states:

```
`Before directing the resource owner back to the client with the
authorization code, the authorization server authenticates the
resource owner and obtains authorization.  Because the resource owner
only authenticates with the authorization server, the resource
owner's credentials are never shared with the client.`
```

So from my understanding of this, it also states _where_ the authorisation code is to be sent (re @Marcin: It is issued, used, forgotten, never to be used again. Then yes, it's the end.)

**bridge-bot** 16:41
<Grzegorz> @kevaundray from this RFC's standpoint, the sequencer server is an oauth client. nothing is broken.

**bridge-bot** 16:44
<kevaundray> > <kevaundray>  You mean there are multiple clients in the workflow? (re @Grzegorz: @kevaundray from this RFC's standpoint, the sequencer server is an oauth client. nothing is broken.)

**bridge-bot** 16:44
<Grzegorz> to simplify the problem

**bridge-bot** 16:44
<Grzegorz> redirect url remains where it is right now, which is already oauth2 compliant. we use that to create a session token for the frontend

**bridge-bot** 16:44
<Grzegorz> nothing changes. literally nothing 🙂

**bridge-bot** 16:47
<Marcin> > <Marcin>  The backend is the only client. Frontends never interact with the oauth flow at all. (re @kevaundray: You mean there are multiple clients in the workflow?)

**bridge-bot** 16:48
<Grzegorz> the workflow goes as follows:
1. frontendA asks sequencer for the signin url (let's say github url, customized for that particular frontend)
2. frontendA redirects to github and initiates the oauth2 flow
3. after successful authentication, github redirects back to sequencer, oauth2 flow finalizes
4. sequencer realizes this was handled on behalf of frontendA, redirects back to frontendA with a session token created entriely within the sequencer world. no breach of oauth2 here

**bridge-bot** 16:49
<kevaundray> > <kevaundray>  This does not sound compliant with the authorisation codeflow imo, since the client is the one that grants some entity limited access to their github account. The client in this workflow can't be the backend server (re @Marcin: The backend is the only client. Frontends never interact with the oauth flow at all.)

**bridge-bot** 16:50
<Grzegorz> @kevaundray you are confusing terms I think

**bridge-bot** 16:50
<Grzegorz> the oauth client != end user

**bridge-bot** 16:51
<kevaundray> > <kevaundray>  Right, if we use the terminology from the rfc, there is the authorisation server and the resource server and the client (re @Grzegorz: the oauth client != end user)

**bridge-bot** 16:52
<Grzegorz> authorization server - github
resource owner - end user
client - sequencer

**bridge-bot** 16:54
<Grzegorz> > <Grzegorz>  pieces 1-3 are already implemented and are oauth2 compliant. the only thing that remains is handling the fact that sequencer needs to redirect to a frontend domain after the whole thing is completed which is completely outside of oauth2 scope (re @Grzegorz: the workflow goes as follows:
1. frontendA asks sequencer for the signin url (let's say github url, customized for that particular frontend)
2. frontendA redirects to github and initiates the oauth2 flow
3. after successful authentication, github redirects back to sequencer, oauth2 flow finalizes
4. sequencer realizes this was handled on behalf of frontendA, redirects back to frontendA with a session token created entriely within the sequencer world. no breach of oauth2 here)

**bridge-bot** 16:54
<Marcin> Also, an additional point of confusion – both the authorization sever and the resource server are implemented by github – maybe that throws you off?

**bridge-bot** 16:55
<Grzegorz> the quoted fragment doesn't even contain a thing called "resource server" 🙂

**bridge-bot** 16:56
<Marcin> the RFC defines it, Kev mentions it just above :)

**bridge-bot** 16:56
<Grzegorz> but yeah, resource is user's data. resource owner (end user) cooperates with resource server/authorization server (github) to share some of this data with a client (sequencer)

**bridge-bot** 17:06
<kevaundray> > <kevaundray>  Confirming I've read, just looking at the RFC to check (re @Grzegorz: but yeah, resource is user's data. resource owner (end user) cooperates with resource server/authorization server (github) to share some of this data with a client (sequencer))

**bridge-bot** 17:16
<Recmo> I updated the redirect urls to the sequencer endpoints. Github only supports a single redirect URL so it's no longer `127.0.0.1` but `kzg-ceremony-sequencer-dev.fly.dev`

**bridge-bot** 17:37
<kevaundray> > <kevaundray>  To argue against myself, I think this is correct. I implemented it assuming the client was the frontend application which unnecessarily applied this restriction (re @Grzegorz: but yeah, resource is user's data. resource owner (end user) cooperates with resource server/authorization server (github) to share some of this data with a client (sequencer))

**bridge-bot** 20:51
<CarlBeek> The long-awaited double signing proposal is here: https://github.com/ethereum/kzg-ceremony-specs/pull/33

It looks like far more LOC changes than it really is due to lots of string manipulation for EIP712.

**bridge-bot** 20:51
<CarlBeek> feedback appreciated

**chiali** 21:06
thank you Carl~

**bridge-bot** 21:09
<CarlBeek> thank you for your patience


### 2022-09-30

**bridge-bot** 04:31
<icemelon> we reviewed the kzg-ceremony crptco code. in general it looks great. we made two comments/updates that could improve its security and performance:
- Zeroize entropy after a contribution is made (https://github.com/ethereum/kzg-ceremony-sequencer/pull/60)
- deferred pairing-checks and used pairing products when possible (https://github.com/ethereum/kzg-ceremony-sequencer/pull/61)

**bridge-bot** 04:32
<icemelon> @kevaundray @Recmo let us know if these changes make sense

**bridge-bot** 11:37
<CarlBeek> > <CarlBeek>  I'd appreciate any feedback y'all have on this when anyone has a moment. I'd like to merge it soon so we can get hacking. Points that are worth thinking about:

1) are the correct things being signed
2) does everyone have support for the `BLS_SIG_BLS12381G1_XMD:SHA-256_SSWU_RO_POP_` chiphersuite in their favourite BLS lib. (This is not the same one as ethereum is using as Pubkeys are in G2)
3) @Recmo am I doing eip712 correctly
4) Are there any safety issues anyone sees with what is being signed? (re @CarlBeek: The long-awaited double signing proposal is here: https://github.com/ethereum/kzg-ceremony-specs/pull/33

It looks like far more LOC changes than it really is due to lots of string manipulation for EIP712.)

**bridge-bot** 13:20
<timbeiko> 4844 Breakout in ~40m! https://github.com/ethereum/pm/issues/628

**bridge-bot** 13:59
<trent_vanepps> > <trent_vanepps>  Thank you for reviewing! We really appreciate it (re @icemelon: we reviewed the kzg-ceremony crptco code. in general it looks great. we made two comments/updates that could improve its security and performance:
- Zeroize entropy after a contribution is made (https://github.com/ethereum/kzg-ceremony-sequencer/pull/60)
- deferred pairing-checks and used pairing products when possible (https://github.com/ethereum/kzg-ceremony-sequencer/pull/61))

**bridge-bot** 16:25
<Recmo> > <Recmo>  Thank you for doing this! This is realy valuable. (re @icemelon: we reviewed the kzg-ceremony crptco code. in general it looks great. we made two comments/updates that could improve its security and performance:
- Zeroize entropy after a contribution is made (https://github.com/ethereum/kzg-ceremony-sequencer/pull/60)
- deferred pairing-checks and used pairing products when possible (https://github.com/ethereum/kzg-ceremony-sequencer/pull/61))

**bridge-bot** 16:35
<Recmo> > deffered pairing checks.
I considered this, and even had an implementation, but removed it in the end because it adds quite a bit of complexity (now need to store, mutate and handle an accumulator). The performance gains are reducing 4×3 paring checks to one. A paring check takes 3ms (arkworks) 1ms (blst). Compared to the ~1000 ms of the rest of the validation this is only a ~1% perf improvement.

**abcoathup** 23:05
<@420951281910284289> did the call get recorded?  It isn't showing on ECH https://www.youtube.com/channel/UCD9iiIwTRtLDYcEWONs2Q3A/videos

**bridge-bot** 23:28
<icemelon> > <icemelon>  makes sense. we weren’t aware of the high-level performance. feel free to ignore the deferred pairing checks pr then. (re @Recmo: > deffered pairing checks.
I considered this, and even had an implementation, but removed it in the end because it adds quite a bit of complexity (now need to store, mutate and handle an accumulator). The performance gains are reducing 4×3 paring checks to one. A paring check takes 3ms (arkworks) 1ms (blst). Compared to the ~1000 ms of the rest of the validation this is only a ~1% perf improvement.)

**bridge-bot** 23:29
<icemelon> @Recmo also thanks for the comments on the zeroize pr, will update based on the comments soon


### 2022-10-01

**trent_vanepps** 03:26
it did, not uploaded yet


### 2022-10-03

**poojaranjan** 14:04
https://youtu.be/a8XoKo2-Q7c

**kevaundray** 16:21
<@550420431744794624> I left some comments on https://github.com/ethereum/kzg-ceremony-specs/pull/33

**bridge-bot** 16:53
<nicoserranop> Sequencer devs: I am getting the error `called Option::unwrap() on a None value` when trying to get the id_token for the receipt in the `/contribute` route. 

If anyone is free, could we have a video call to check it? I'm a bit stuck :(

**kevaundray** 17:23
I am guessing you are running a sequencer locally?

**bridge-bot** 17:25
<nicoserranop> > <nicoserranop>  Yes! 😊 (re @kzg_ceremony_bot: <Kev> [reply]: I am guessing you are running a sequencer locally?)

**kevaundray** 17:38
Can you open an issue on the sequencer repo with the changes you made locally (if any) and what commit you are branching from?

If you are working locally, I'm also guessing that you created your own oAuth credentials that redirect to your localhost

**bridge-bot** 17:41
<nicoserranop> > <nicoserranop>  Yes, I created the siwe and github credentials. I will open the issue right away (re @kzg_ceremony_bot: <Kev> [reply]: Can you open an issue on the sequencer repo with the changes you made locally (if any) and what commit you are branching from?

If you are working locally, I'm also guessing that you created your own oAuth credentials that redirect to your localhost)

**bridge-bot** 20:01
<Marcin> Ooof, I think I see how this would happen. I'll fix it tomorrow, but for now I think I can offer you a hack: try running with `--lobby-checkin-tolerance=200`, this should let you progress

**bridge-bot** 22:49
<nicoserranop>
[attachment: file_6.jpg]

**bridge-bot** 23:01
<nicoserranop> > <nicoserranop>  Thank you Marcin! It worked with lobby-checkin-tolerance=20 but with 200 it gives me the screenshot error. I will keep it in 20 for the moment :)

I submitted an issue here: https://github.com/ethereum/kzg-ceremony-sequencer/issues/75 (re @Marcin: Ooof, I think I see how this would happen. I'll fix it tomorrow, but for now I think I can offer you a hack: try running with --lobby-checkin-tolerance=200, this should let you progress)

**bridge-bot** 23:05
<Marcin> > <Marcin>  Yeah, sorry, my bad. I'll give you an algorithm instead of a value pulled out of nowhere. Set `--lobby-checkin-tolerance` and `--lobby-checkin-frequency` such that their sum is greater than the time it takes to actually compute a contribution and that frequency >= tolerance :) Anyway, I'll have a PR fixing this tomorrow morning (CEST). (re @nicoserranop: Thank you Marcin! It worked with lobby-checkin-tolerance=20 but with 200 it gives me the screenshot error. I will keep it in 20 for the moment :)

I submitted an issue here: https://github.com/ethereum/kzg-ceremony-sequencer/issues/75)


### 2022-10-04

**bridge-bot** 12:59
<Marcin> <@992497067878518875> the fix is now on master, should work with you with default lobby checkin settings (or any other settings, as long as tolerance <= frequency)

**bridge-bot** 12:59
<Marcin> <@992497067878518875> the fix is now on master, should work for you with default lobby checkin settings (or any other settings, as long as tolerance <= frequency)

**bridge-bot** 17:01
<nicoserranop> Thank you Marcin! :)

**bridge-bot** 18:04
<Marcin> > <Marcin>  Np please let me know if it works when you have a chance to test :) (re @nicoserranop: Thank you Marcin! :))

**bridge-bot** 18:13
<nicoserranop> It works! 🥳


### 2022-10-05

**trent_vanepps** 00:25
reminder that there will be an off schedule interface demo this thursday same time as usual. 11:30 UTC

**bridge-bot** 00:26
<CarlBeek> Unfortunately I won't be available then as I will be enroute to devcon

**bridge-bot** 00:28
<kevaundray> Yeah same unfortunately, I don't think I'll be able to make it

**trent_vanepps** 15:08
some new information - the final audit for the sequencer is slated to start a bit later than expected bc of people traveling around devcon: Nov. 7 

talking with <@550420431744794624> we agree it's probably best for the Ceremony to only open to the public only after this is complete. we don't want to have to deal with some unexpected downtime or issues with contributions which might effect the public perception

this does push the schedule a few weeks. therefore, the interface needs to be gated to prevent contributions before the audit concludes

from chiali:

> who are suppose to validate the gate?
> last time Kev said the sequencer will build api to validate that

checking in with <@427491045308235776> or anyone else who might have perspective here

**kevaundray** 16:01
I think the easiest solution with the current architecture for the sequencer, would be for the sequencer to pre-generate X amount of access codes, then in the frontend have some way of sending an access code when you request to sign in.

Once sign in is successful, the sequencer removes the access code from a Set, so it can no longer be used

**kevaundray** 16:13
The downside of this is that you have to decide upfront how many people will participate.

A different approach which allows for participants to be added on the go is to:

1. Have the sequencer generate a secret.
2. Whenever someone needs to be added the sequencer hashes their secret plus none : y = hash(secret || nonce) 
3. A contributor sends none and y when they want to authorise
4. Sequencer checks if they have seen ‘nonce’ and checks that the preimage is correct

Method like this allow you to generate access codes on the go, though I’m not 100% sure this is a needed requirement, if we just generate 10K access codes upfront

**bridge-bot** 16:19
<CarlBeek> an alternate proposal (which I am in favour of) is we launch it fully open to the public as a testnet

**trent_vanepps** 16:26
IMO very hard to thread the needle on "this is a testnet and there may be issues" and when there are possibly issues having to explain "here's why the issues with the testnet contributions dont affect the soundness of the final ceremony" in addition to people thinking they have already contributed

**kevaundray** 16:27
This gets users accustomed to what they need to do, making it easier to see what needs to be put in an FAQ and it also allows us to see where the problem areas are, if any, in the sequencer.

I imagine that announcing at devcon will be the best place to put stress on the system.

Since contributions done on the testnet will likely stay valid once Mainnet launches, we could keep those contributions.

If that’s the case, it’s more of an pre-release than a testnet I guess

**bridge-bot** 16:29
<CarlBeek> > <CarlBeek>  this is why I am calling it a testnet, not a mainet-beta. the expectation is that it could be insecure and not carried forward. (re @kzg_ceremony_bot: <Trent Van Epps> IMO very hard to thread the needle on "this is a testnet and there may be issues" and when there are possibly issues having to explain "here's why the issues with the testnet contributions dont affect the soundness of the final ceremony" in addition to people thinking they have already contributed)

**bridge-bot** 16:30
<CarlBeek> we can always use the output of the testnet as the initialTranscript.json if we want

**kevaundray** 16:31
What happens if I want to contribute on testnet and then Mainnet with the same GitHub handle?

**bridge-bot** 16:31
<CarlBeek> and by output here, i just mean the powers, not the full transcript.

**bridge-bot** 16:31
<CarlBeek> we reset everything

**trent_vanepps** 16:33
it's also possible that we don't have the entire site built out by devcon (eg. transcript viewing) gating it gives a few weeks to tighten the interface, improve the copy and present a really solid experience to the community

**bridge-bot** 16:33
<CarlBeek> the default is the the testnet is unrelated to mainnet

**bridge-bot** 16:33
<CarlBeek> the default is the testnet is unrelated to mainnet

**bridge-bot** 16:37
<CarlBeek> @trent_vanepps, are you arguing for gating the transcript so users only experience the complete experience (tm)?

**trent_vanepps** 17:58
separately, i've started working on a comprehensive FAQ here https://github.com/ethereum/kzg-ceremony/blob/main/FAQ.md

PRs welcome, let me know if there are existing FAQs we can combine here

**bridge-bot** 18:02
<Marcin> Assuming we do a permit list: rather than doing some custom solution, I'd much rather have the seqeuncer pull a fresh permit-list of user IDs (wallets / gh names) from a Google Spreadsheet. Can be done in ~20 lines of dumb code on the sequencer side, and we get what amounts to an awesome admin panel: anyone you want to have the ability to add people just gets write rights to that spreadsheet. Bonus points: can also integrate with google forms for even more free automation. The whole "how to do a permit list" problem is trivial technically, the pain lies in maintaining the list contents, making sure we don't send the same secret twice etc. This solution makes it all quite easy and mindless – fewer ways to screw it all up.

**bridge-bot** 19:08
<kevaundray> > <kevaundray>  We would not modify the sequencer for this, so its just a deterent on the frontend. If someone manages to figure out how to get around it, then thats fine also (re @Marcin: Assuming we do a permit list: rather than doing some custom solution, I'd much rather have the seqeuncer pull a fresh permit-list of user IDs (wallets / gh names) from a Google Spreadsheet. Can be done in ~20 lines of dumb code on the sequencer side, and we get what amounts to an awesome admin panel: anyone you want to have the ability to add people just gets write rights to that spreadsheet. Bonus points: can also integrate with google forms for even more free automation. The whole "how to do a permit list" problem is trivial technically, the pain lies in maintaining the list contents, making sure we don't send the same secret twice etc. This solution makes it all quite easy and mindless – fewer ways to screw it all up.)

**bridge-bot** 19:09
<kevaundray> I've implemented a rough POC and launched it, just so we have the code laying around.

I think it's upto the frontend team as to whether we move forward with it. 


Generate Access Code:

- put in url: ceremony-access-codes.fly.dev/generate
- You will see something like this: {"code":"EKKBPSVM"}

Check Access Code:

- ceremony-access-codes.fly.dev/?code=EKKBPSVM

Delete Access Code:

- ceremony-access-codes.fly.dev/delete?code=EKKBPSVM

**bridge-bot** 19:10
<kevaundray> In reality, there will not be a generate access code as we would load from some file

**bridge-bot** 19:15
<kevaundray> Re using spreadsheets, it looks like a good idea. I don't mind how it is implemented/managed internally, the external API would probably stay the same so frontend people can use it without worrying.

Though would like to just confirm with Chiali, Trent, Takamichi etc, if this gate is needed and or whether they think the capacity is there to get it over the line

**bridge-bot** 19:18
<Marcin> I wonder why not make it part of the sequencer? We need a separate backend service and a whole different flow in the frontend, so we're trying to expend more effort to get a solution that's way easier to bypass?

**bridge-bot** 19:22
<kevaundray> > <kevaundray>  Mostly because its not mandatory and we don't want to really add any censorship code into the sequencer, we could just hide the url and only give it to trusted parties for example. Its all upto the frontend as to how we move forward with this

In terms of effort, the separate server is pretty low effort for what its worth. Once we are finished we can just throw it away and the sequencer is never affected (re @Marcin: I wonder why not make it part of the sequencer? We need a separate backend service and a whole different flow in the frontend, so we're trying to expend more effort to get a solution that's way easier to bypass?)

**bridge-bot** 19:29
<nicoserranop> > <nicoserranop>  After the user gets the access code would go with the session id in every request to the API? (re @kevaundray: I've implemented a rough POC and launched it, just so we have the code laying around.

I think it's upto the frontend team as to whether we move forward with it. 


Generate Access Code:

- put in url: ceremony-access-codes.fly.dev/generate
- You will see something like this: {"code":"EKKBPSVM"}

Check Access Code:

- ceremony-access-codes.fly.dev/?code=EKKBPSVM

Delete Access Code:

- ceremony-access-codes.fly.dev/delete?code=EKKBPSVM)

**bridge-bot** 19:31
<kevaundray> > <kevaundray>  Nope, because the sequencer knows nothing about access codes in this situation (re @nicoserranop: After the user gets the access code would go with the session id in every request to the API?)

**bridge-bot** 19:31
<Marcin> ACK. Suggestion to avoid changing the frontends then: put this service in the middle of the redirect chain (i.e. set the post-oauth redirect uri to the permit list manager, permit list managers verifies the identity and redirects to the actual frontend)

**bridge-bot** 19:33
<kevaundray> > <kevaundray>  With this you would store a list of valid github Ids and wallets? (re @Marcin: ACK. Suggestion to avoid changing the frontends then: put this service in the middle of the redirect chain (i.e. set the post-oauth redirect uri to the permit list manager, permit list managers verifies the identity and redirects to the actual frontend))

**bridge-bot** 19:33
<Marcin> yes

**bridge-bot** 19:34
<Marcin> but this is still totally bypassable if you use a frontend that skips the permit manager

**bridge-bot** 19:35
<Marcin> (but also can easily be made watertight by restricting the allowed redirect urls)

**bridge-bot** 19:36
<kevaundray> > <kevaundray>  That makes sense, so I agree that this solution would be more watertight. Though from my understanding of what we are trying to achieve, we don't actually want to censor people in any meaningful way, just make it difficult enough that there is no influx during devcon. If you create your own website or modify the cli, then I think that would be fine. cc @CarlBeek @trent_vanepps (re @Marcin: yes)

**bridge-bot** 19:38
<kevaundray> > <kevaundray>  Does that put things in a better perspective and do you think that we should probably still add it to the sequencer based on that? Or maybe we should actually deter users? (re @Marcin: but this is still totally bypassable if you use a frontend that skips the permit manager)

**bridge-bot** 19:41
<trent_vanepps> > <trent_vanepps>  yeah, ideally we wouldn't have to troubleshoot interface stuff during devcon. and there are also a few pieces that need to be completed beforehand (eg. reviewing transcript) (re @kevaundray: That makes sense, so I agree that this solution would be more watertight. Though from my understanding of what we are trying to achieve, we don't actually want to censor people in any meaningful way, just make it difficult enough that there is no influx during devcon. If you create your own website or modify the cli, then I think that would be fine. cc @CarlBeek @trent_vanepps)

**bridge-bot** 19:47
<kevaundray> So I guess the default solution is to not say what the URL is, then second to that we apply access codes to the frontend. Where these are just deterents to contributing during devcon and not any sort of censorship

I'm a bit hazy on whether we will give any sort of support to those with access codes, I guess if it's a closed set of close people, then we could ask them to contribute at an alloted time, so that troubleshooting is only done at that time and we can simulate an influx

**bridge-bot** 19:53
<Marcin> > <Marcin>  It seems strange to me that this would be purely "decorative" and it skews incentives for who gets in. Normally when you do a launch with a permit-list, the idea is to only let trusted participants in, then smaller cohorts from the general public. With this, your first cohorts is trusted people + the people who really like to mess with systems and will try all sorts of ways to break them. "Security by obscurity" is not really something you want to do when launching at devcon? I have a feeling that even a fully-open-on-day-one launch may be safer than limited-but-bypassable, at least you're not teasing people :P (re @kevaundray: Does that put things in a better perspective and do you think that we should probably still add it to the sequencer based on that? Or maybe we should actually deter users?)

**bridge-bot** 19:56
<CarlBeek> this is partly why i’m advocating for this to be a “testnet” to reduce demand for being able to get in

**bridge-bot** 19:57
<CarlBeek> i don’t expect serious community members to contribute during devcon even if we had the best audits and perfect ux

**bridge-bot** 19:57
<CarlBeek> you’d want to be in a controlled/relaxed environment on your normal pc etc

**bridge-bot** 20:11
<trent_vanepps> > <trent_vanepps>  so in an ideal world, we can include the onstage contribution in the actual Ceremony assuming it's a valid contribution. is this possible?

this also means we need to update a lot of language/ banners on the site to very clearly say TEST CEREMONY NOT FOR PRODUCTION etc (re @CarlBeek: this is partly why i’m advocating for this to be a “testnet” to reduce demand for being able to get in)

**bridge-bot** 20:43
<CarlBeek> it is possible, but there is a question of how valuable it is to include. what are we really adding by including that contribution? (particularly without double signing)

**bridge-bot** 20:45
<trent_vanepps> > <trent_vanepps>  it represents the broader Ethereum community's collective contribution from devcon. not the end of the world if it can't be included

double signing is close, i think 🤞 (re @CarlBeek: it is possible, but there is a question of how valuable it is to include. what are we really adding by including that contribution? (particularly without double signing))

**bridge-bot** 21:39
<CarlBeek> I didn't realise y'all were so close on the double signing, that's great!


### 2022-10-06

**trent_vanepps** 03:35
Reminder that the interface demo is scheduled for 1130 UTC / 730 est! See you there

**bridge-bot** 05:36
<kobigurk> > <kobigurk>  How to join to watch? (re @kzg_ceremony_bot: <Trent Van Epps> Reminder that the interface demo is scheduled for 1130 UTC / 730 est! See you there)

**bridge-bot** 11:29
<trent_vanepps> will be hosted here https://ethereumfoundation.zoom.us/j/84584961070?pwd=M1ozNkIxQXlESTN3TWlVWS9kMTBEZz09


### 2022-10-07

**bridge-bot** 15:51
<nicoserranop> We have the frontend deployed to https://ceremony.ethereum.org/ but we need to setup the sequencer URL, which one would we use for production? 😊

**bridge-bot** 16:11
<nicoserranop> Is this the production one or test one: https://kzg-ceremony-sequencer-dev.fly.dev/hello_world ?

**bridge-bot** 16:28
<CarlBeek> The test one afik


### 2022-10-09

**bridge-bot** 13:43
<Recmo> I’m in bogota hilton floor 4 executive lounge (behind front desk) hacking on sequencer if anyone wants to join me.

**bridge-bot** 13:43
<CarlBeek> i’ll be around after 14:30 or so to hack/discuss

**bridge-bot** 14:55
<nicoserranop> I could join you at 14:30 😊. I am in the PSE Product Owner Training in the morning

**bridge-bot** 16:08
<Recmo> TIL: BLST `blst_p1s_mult_pippenger` and `blst_p2s_mult_pippenger` will just segfault if provided with fewer than two inputs. I hate this lib.

**trent_vanepps** 18:51
reminder that we will be presenting in a 10 min slot at the kickoff - we're still figuring out the slides and whether we will be able to do a contribution live onstage / who will be presenting

https://twitter.com/trent_vanepps/status/1579155017625636864

**bridge-bot** 19:28
<trent_vanepps> anyone know offhand the total amount of data that needs to be downloaded?

**bridge-bot** 19:29
<glamperd> 7mb

**bridge-bot** 19:29
<trent_vanepps> thanks!

**bridge-bot** 19:34
<nicoserranop> Are you still in the Hilton 4th floor? I am here but I can't find you :(

**bridge-bot** 19:34
<trent_vanepps> 2nd floor

**bridge-bot** 19:36
<nicoserranop> Coming to 2nd floor then :)

**bridge-bot** 19:38
<Recmo> Headin there in 5

**bridge-bot** 23:42
<CarlBeek> ceremony hype quote-tweet train: https://twitter.com/CarlBeek/status/1579256678503317504


### 2022-10-10

**bridge-bot** 01:24
<Recmo> I made the dev deployment accept multiple contributions and bumped up toe compute deadline to 10m.
[attachment: file_7.jpg]

**bridge-bot** 01:25
<Recmo> Next steps (these don't seem to work yet):
* Test GitHub contributions, make sure they work.
* Test the lobby with multiple concurrent participants.

**bridge-bot** 01:26
<Recmo> @glamperd <@992497067878518875> Would be great if you could test those two things. If it doesn't work we should get together asap and debug.

**bridge-bot** 02:10
<glamperd> > <glamperd>  Will test as soon as I can. Meanwhile, I think ceremony.Ethereum. Org is still active (re @Recmo: @glamperd <@992497067878518875> Would be great if you could test those two things. If it doesn't work we should get together asap and debug.)

**mariusvanderwijden** 02:18
<@427491045308235776> I just reimplement towers of Pau with the kilic library uncompressing takes 5 sec (for the whole ceremony)

**mariusvanderwijden** 02:19
On one thread

**mariusvanderwijden** 02:20
So 4x faster than you, 27 times slower than bist

**bridge-bot** 03:27
<glamperd> > <glamperd>  I still get `invalid auth code` for github. (re @Recmo: Next steps (these don't seem to work yet):
* Test GitHub contributions, make sure they work.
* Test the lobby with multiple concurrent participants.)

**kevaundray** 04:33
Yeah I think the arkworks library is doing something very non optimal when decompressing points

**bridge-bot** 09:48
<Marcin> `invalid auth code` could be the result of wrong GH credentials – just tested current master locally and it works. @Recmo most probably a mistyped secret, maybe a trailing space or something?

**bridge-bot** 13:48
<Recmo> > <Recmo>  Is there any thing showing up in the logs that would diagnose wrong GH credentials? (re @Marcin: invalid auth code could be the result of wrong GH credentials – just tested current master locally and it works. @Recmo most probably a mistyped secret, maybe a trailing space or something?)

**bridge-bot** 13:59
<Marcin> Don't think so, but I can add a probe

**bridge-bot** 14:09
<Recmo> Ok, generated a new secret and now it seems to work

**trent_vanepps** 14:13
I believe most people will be at the L1 R&d event, we can meet somewhere on the 2nd floor again to continue working?

**bridge-bot** 14:21
<Marcin> > <Marcin>  Confirming it works. Just opened a PR with additional logging for that path, but a general "add more logs" task should be on our agenda. (re @Recmo: Ok, generated a new secret and now it seems to work)

**bridge-bot** 14:27
<Recmo> Looks like my multi-conribution patch did not work: https://github.com/ethereum/kzg-ceremony-sequencer/pull/85/files

**bridge-bot** 14:28
<Recmo> Marcin Debuging it know, but you may now offhand what is missing there. Goal is to have a dev-flag that only warns in log on double contribution but allows participant to proceed.

**bridge-bot** 14:32
<Marcin> what response are you getting on second contribute?

**bridge-bot** 14:32
<Marcin> btw. take a look at `integration_test.rs`, with the harness I've built it should be quite easy to automatically test such scenarios

**bridge-bot** 14:35
<Recmo> I think the config flag might not be picked up correctly. I'm deploying a patch now that debug-logs the entire Options struct on startup.

**bridge-bot** 14:35
<Recmo> Love the `Secret` struct. Sensitive data is already redacted in that log 🙂

**bridge-bot** 14:45
<Recmo> yeah, flag doesn't get picked up from env somehow. I'll fix it.

**mariusvanderwijden** 14:52
My go -> wasm version single threaded looks very bad. Probably because of golang
[attachment: camphoto_959030623.jpg]

**bridge-bot** 15:05
<Grzegorz> https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/src/api/v1/lobby.rs - error messages from try_contirbute endpoint

**kevaundray** 15:05
You might be able to squeeze out a bit more performance by running wasm-opt over the wasm binary. Though I think it’s just a problem with wasm in general due to its goal of portability, at least until the cryptographic proposals for wasm are implemented

**bridge-bot** 15:15
<Recmo> Next steps on sequencer:
* Fix multi-contribution config flag not being picked up from CLI
* Make the /try_contribute responses machine distinguishable (should probably be included in spec too)
* Add more logging.
* Discuss the desired behaviour on compute timeout (also for spec).
* Implement double-signing on the sequencer side (post launch)
* Make Arkworks and BLST run in parallel (currently sequential)

**bridge-bot** 15:16
<Recmo> Re desired behaviour on timeout: Current design is to give people one chance to contribute. If they time out they are considered "done" and prevented from contributing again. This is important for DoS prevention, but I also feel it is too harsh for users that loose their wifi connection midway or similar. Can we allow people to try N times, or have an exponential backoff between attempts?

**bridge-bot** 15:23
<Recmo> > <Recmo>  Discussed this with @CarlBeek : Thinking N tries with a required minimun T delay between tries. Reference values 5 tries with an hour between. (re @Recmo: Re desired behaviour on timeout: Current design is to give people one chance to contribute. If they time out they are considered "done" and prevented from contributing again. This is important for DoS prevention, but I also feel it is too harsh for users that loose their wifi connection midway or similar. Can we allow people to try N times, or have an exponential backoff between attempts?)

**bridge-bot** 15:30
<kevaundray> > <kevaundray>  I think this would be the simplest approach, T could probably be fixed given N is reasonably small (re @Recmo: Discussed this with @CarlBeek : Thinking N tries with a required minimun T delay between tries. Reference values 5 tries with an hour between.)

**bridge-bot** 15:34
<CarlBeek> The primary point for T is to encourage users on shitty wifi etc to come back later

**bridge-bot** 15:34
<Recmo> Checking server logs looks like verifying a contribution is taken ~20s total. Assuming fly.io server is a potato.

**bridge-bot** 15:35
<Recmo> (This is btw using both Arkworks and BLST to verify)

**bridge-bot** 15:35
<CarlBeek> speaking of, i'd like to migrate to the monster machine today

**bridge-bot** 15:37
<kevaundray> > <kevaundray>  I’m assuming arkworks is taking up the bulk of this, is it possible to get the ratio? (re @Recmo: (This is btw using both Arkworks and BLST to verify))

**bridge-bot** 17:09
<CarlBeek> Just merged [PR 35](https://github.com/ethereum/kzg-ceremony-specs/pull/35) into the specs.

Basically the sequencer now returns `204` if someone else is contributing and `200` if it is your turn to contribute.

**bridge-bot** 18:04
<Recmo> Marcin I think there may still be an issue in the multi-contribution mode. I got an error on a uniqueness constraint violation. Can you look into it?

**bridge-bot** 18:10
<Marcin> > <Marcin>  on it (re @Recmo: Marcin I think there may still be an issue in the multi-contribution mode. I got an error on a uniqueness constraint violation. Can you look into it?)

**bridge-bot** 18:31
<trent_vanepps> we're back working again post-lunch if anyone is around!

**bridge-bot** 18:35
<CarlBeek> i’ll join again after the kzg workshop session

**bridge-bot** 19:05
<Marcin> @Recmo https://github.com/ethereum/kzg-ceremony-sequencer/pull/88 going to merge as soon as tests pass, also added a spec for this path and it passes with the new DB structure (failed before)

**bridge-bot** 19:27
<Marcin> btw. not sure if known, but the keyboard-mashing input in the frontend triggers the "remember password" prompt in the browser, which is bad for UX _and_ looks bad in a super-secret-remove-the-seed-ceremony. cc <@992497067878518875>

**bridge-bot** 19:29
<nicoserranop> Noted! I will remove that asap. Are you doing a contribution? I am getting the "another contribution in progress" in the /try_contribute route api
[attachment: file_8.jpg]

**bridge-bot** 19:29
<Marcin> I was!

**bridge-bot** 19:29
<Marcin> just finished

**bridge-bot** 19:30
<Marcin> also, took 500 seconds on my M1 MBP, at least that's what the console logs say

**bridge-bot** 19:31
<nicoserranop> Nice! me too :D looks like the lobby with multiple concurrent participants is fixed! @Recmo 

So:

* [DONE] Test GitHub contributions, make sure they work. 
* [DONE] Test the lobby with multiple concurrent participants.

**bridge-bot** 19:31
<nicoserranop> > <nicoserranop>  Yes! I am implementing Phil's code. It would be a lot faster (re @Marcin: also, took 500 seconds on my M1 MBP, at least that's what the console logs say)

**bridge-bot** 21:29
<Recmo> Arkworks and BLST both take about 1s to verify a contribution on my M1. Interestingly Arkworks is slightly faster!
[attachment: file_9.jpg]

**bridge-bot** 21:30
<Recmo> Arkworks and BLST both take about 1s to verify a ceremony-sized batch contribution on my M1. Interestingly Arkworks is slightly faster!
[attachment: file_9.jpg]

**bridge-bot** 22:00
<Recmo> The linear combination in our BLST wrappers is slow. Should improve that and then BLST will be faster.

**bridge-bot** 22:01
<Recmo> Benchmark for contributor.
[attachment: file_10.jpg]

**bridge-bot** 22:13
<Recmo> https://github.com/supranational/blst/blob/6382d67c72119d563975892ed49ba32e92d3d0da/src/multi_scalar.c#L11


### 2022-10-11

**bridge-bot** 00:32
<Recmo> https://twitter.com/recmo/status/1579629179737608192?s=46&t=8iC042aHNa4ftBIv203a4A

**bridge-bot** 01:34
<nicoserranop> Ladies and gentleman we have a fully functioning TESTNET ceremony! 🥳 you can try it in https://ceremony.ethereum.org/

PS: I need to fix the circular thing to make it fit in the screen

Only in Chrome

**bridge-bot** 01:34
<kobigurk> woooow

**bridge-bot** 01:34
<kobigurk> congrats

**bridge-bot** 01:34
<kobigurk> authorize remco

**bridge-bot** 01:34
<kobigurk> how ominous

**bridge-bot** 01:36
<kobigurk>
[attachment: image_2022-10-11_04-36-47.png]

**bridge-bot** 01:36
<kobigurk> :D

**bridge-bot** 01:36
<kobigurk> btw "view your contribution" does nothing - is that expected?

**bridge-bot** 01:42
<Recmo> > <Recmo>  🧛‍♂️ (re @kobigurk: how ominous)

**bridge-bot** 01:44
<CarlBeek> fantastic work!!!

**chiali** 01:45
i believe we wanted to make a modal to view text but didnt have enough time for that.... XD

**chiali** 01:46
so excited about this, I also completed a contribution.
Great work guys! 💯

**bridge-bot** 01:53
<Recmo> @CarlBeek can we move it to the beast with an ethereum github oauth on time?

**bridge-bot** 01:54
<Recmo> dev server is not ideal

**bridge-bot** 01:59
<CarlBeek> i’m currently at the merge celebration dinner. i’ll reply when i get back

**bridge-bot** 01:59
<CarlBeek> what exactly is needed for the github oauth?

**bridge-bot** 02:00
<nicoserranop> > <nicoserranop>  Create a Auth App with the Ethereum Github account. In the Settings / developers / authorization section (re @CarlBeek: what exactly is needed for the github oauth?)

**bridge-bot** 02:05
<CarlBeek> unsure if this is possible the devops people who can grant this are already asleep

**bridge-bot** 02:13
<trent_vanepps> > <trent_vanepps>  Yes we know (re @kobigurk: btw "view your contribution" does nothing - is that expected?)

**bridge-bot** 03:07
<CarlBeek> and what is the auth callback URL here?

**bridge-bot** 03:08
<CarlBeek> > <CarlBeek>  and what is the auth callback URL here? (re @nicoserranop: Create a Auth App with the Ethereum Github account. In the Settings / developers / authorization section)

**bridge-bot** 03:09
<Recmo> <sequencer-uri>/callback/github

**bridge-bot** 03:11
<CarlBeek> so `ipaddr/callback/github` ?

**bridge-bot** 03:12
<Recmo> Sorry, no

**bridge-bot** 03:12
<Recmo> /auth/callback/github

**bridge-bot** 03:13
<Recmo> but yes, ipaddr should work

**bridge-bot** 03:13
<CarlBeek> ok, great.

**bridge-bot** 03:13
<Recmo> do we have a https proxy in front?

**bridge-bot** 03:13
<CarlBeek> nope

**bridge-bot** 03:13
<Recmo> that’s probably a blocker. Bet a lot of this stuff requires it.

**bridge-bot** 03:15
<CarlBeek> starting to think deployment on the big machine is not going to be ready ahead of tomorrow

**bridge-bot** 03:20
<Recmo> fly.io is 3-5 sec to verify on their largest vps, so reasonably fast. Maybe we can spin up a second ‘production’ instance?

**bridge-bot** 03:20
<kevaundray> > <kevaundray>  Its possible but would be a stretch. Easiest course of action would be to upgrade fly.io (re @CarlBeek: starting to think deployment on the big machine is not going to be ready ahead of tomorrow)

**bridge-bot** 03:21
<CarlBeek> 3-5s doesn't sound unreasonable

**bridge-bot** 03:21
<Recmo> That’s using both Ark and Blst

**bridge-bot** 03:24
<CarlBeek> ok, great! how do we go about doing that?

**bridge-bot** 03:33
<kevaundray> Upgrading the existing fly.io should take a few seconds from the dashboard I think, though if we want to move everything under the EF umbrella, then we would need to:

- Sign up for fly.io
- Sign up for OAuth (Github + SIWE)
- Clone the github repo and do `fly deploy`
- Add the redirect uris

**bridge-bot** 03:35
<kevaundray> Hmm though, we do want a dev branch which doesn't have the nonce=3 requirement for those testing, so maybe a separate instance would be best

**bridge-bot** 03:35
<Recmo> Also, review the config in fly.toml. There’s a couple of debug flags enabled like multi-contribution mode.

**bridge-bot** 03:36
<Recmo> definitely separate instance. we also don’t want to auto deploy master and we want to make sure we preserve the transcript and database

**bridge-bot** 03:37
<CarlBeek> Ok, it sounds like a separate deployment is the call here.

**bridge-bot** 03:37
<CarlBeek> What do you mean by sign up for OAuth (Github + SIWE)?

**bridge-bot** 03:38
<CarlBeek> also how does it work with multiple fly-api tokens in the GH secrets?

**bridge-bot** 03:45
<Recmo> > <Recmo>  Request clientid and secret for them. instructions are in the readme (re @CarlBeek: What do you mean by sign up for OAuth (Github + SIWE)?)

**bridge-bot** 03:46
<Recmo> those secrets need to be supplied to the process, on fly that is done using the ‘fly secrets’ subcommand

**bridge-bot** 03:47
<CarlBeek> i think we should can the idea of launching this fully as a testnet tomorrow and instead jut go with the demo. I'd need to sit down with one of you and have you walk me though deploying this as i'm out of my depth here

**bridge-bot** 03:47
<Recmo> > <Recmo>  I would deploy locally using CLI tool. No need to set up a Github actions pipeline. (re @CarlBeek: also how does it work with multiple fly-api tokens in the GH secrets?)

**bridge-bot** 03:49
<trent_vanepps> > <trent_vanepps>  so not invite everyone to contribute until a few more things are in place

would we still do the onstage contribution against a local instance just to show how easy it is? (re @CarlBeek: i think we should can the idea of launching this fully as a testnet tomorrow and instead jut go with the demo. I'd need to sit down with one of you and have you walk me though deploying this as i'm out of my depth here)

**bridge-bot** 03:50
<kevaundray> @Recmo Something for tomorrow, I can't reproduce the numbers we got in the benchmarks on your M1, re ratios between arkworks and blsts; arkworks is significantly slower than blst (on CLI) when adding entropy

**bridge-bot** 03:50
<CarlBeek> > <CarlBeek>  yeah that's what i'm proposing here. basically I don't think i'm capable of pulling this off and if i do, i wouldn't trust we have done so correctly.

we can do the onstage against the current deployment (re @trent_vanepps: so not invite everyone to contribute until a few more things are in place

would we still do the onstage contribution against a local instance just to show how easy it is?)

**bridge-bot** 03:56
<nicoserranop> > <nicoserranop>  What if we invited to use the deployed one and announce it is a testnet? We could do the first contribution on stage and later on give them the url so attendees can participate (re @CarlBeek: yeah that's what i'm proposing here. basically I don't think i'm capable of pulling this off and if i do, i wouldn't trust we have done so correctly.

we can do the onstage against the current deployment)

**bridge-bot** 03:59
<Recmo> > <Recmo>  the dev instance has a ton of test contributions in the transcript with lots of duplicate contributors. Bit messy imho. I’d prefer a clean slate testnet with rules (single contribution) that match the final ceremony. (re @nicoserranop: What if we invited to use the deployed one and announce it is a testnet? We could do the first contribution on stage and later on give them the url so attendees can participate)

**bridge-bot** 04:02
<nicoserranop> > <nicoserranop>  Yes! That is true but would it be too hard to change it tomorrow morning? I don't want to put pressure. Let's do it the best way possible (re @Recmo: the dev instance has a ton of test contributions in the transcript with lots of duplicate contributors. Bit messy imho. I’d prefer a clean slate testnet with rules (single contribution) that match the final ceremony.)

**bridge-bot** 04:04
<kevaundray> It wouldn't be hard, though I'd prefer to not make last minute changes to something that is working as it increases the chance of something going wrong

**bridge-bot** 04:58
<trent_vanepps> Planning to be at the venue tomorrow around 8ish to test and do run throughs if anyone wants to join

**jc6763** 09:13
Congrats! I completed too. When is the full dankshard summoning?

**kyrers** 12:13
I'm on the "Waiting to be submitted" screen for about 30 minutes now. However, I used Brave and just now saw the "Chrome only" message... Should I close Brave, install Chrome and do it from there?

**kyrers** 12:17
trycontribute is returning 401: "Unknown session Id" so I assume it has something to do with using Brave

**kyrers** 12:21
Nope, forget all that. Refreshed and tried again and it worked on Brave

**kyrers** 12:21
Sorry for spam

**bridge-bot** 12:24
<kevaundray> > <kevaundray>  I’m on the first floor around the tables (re @trent_vanepps: Planning to be at the venue tomorrow around 8ish to test and do run throughs if anyone wants to join)

**bridge-bot** 12:33
<nicoserranop> > <nicoserranop>  I feel it happens when as a participant you run out of time to report to the sequencer (re @kzg_ceremony_bot: <kyrers> Nope, forget all that. Refreshed and tried again and it worked on Brave)

**bridge-bot** 12:35
<kevaundray> > <kevaundray>  This was also my thought, though the front end should automate this 🤔, I am testing on brave to see if there’s a problem with brave (re @nicoserranop: I feel it happens when as a participant you run out of time to report to the sequencer)

**bridge-bot** 12:39
<CarlBeek> i get the same 401 issue in chrome now

**bridge-bot** 12:40
<CarlBeek> @kevaundray are you still on the 1st floor? i don't see you

**bridge-bot** 12:40
<kevaundray> > <kevaundray>  I’m near the food (re @CarlBeek: @kevaundray are you still on the 1st floor? i don't see you)

**bridge-bot** 12:40
<CarlBeek> ack

**bridge-bot** 12:43
<kevaundray> > <kevaundray>  You might be on a different floor, first floor is pretty small (re @CarlBeek: ack)

**bridge-bot** 12:45
<CarlBeek> to be clear, of the hilton?

**bridge-bot** 12:46
<kevaundray> > <kevaundray>  Oh no, I meant at devcon (re @CarlBeek: to be clear, of the hilton?)

**bridge-bot** 12:46
<CarlBeek> that explains a bunch, lol

**bridge-bot** 12:56
<trent_vanepps> We’ll head over there in a few

**trent_vanepps** 13:03
🚨  ATTENTION CONTRIBUTORS 🚨 

please **do not push anything to master**, or generally make any changes to the frontend or sequencer

we have a live demo that will start in a few hours, and need to make sure everything is in a stable form. excited to share this with the rest of the community!

cc <@992497067878518875> <@405860945018093609> <@334704997122179072>

**bridge-bot** 13:20
<kevaundray> > <kevaundray>  Moved to fifth floor with Geoff (re @trent_vanepps: We’ll head over there in a few)

**bridge-bot** 14:10
<nicoserranop> Where in the fifth floor? I am at the eléctric stairs

**bridge-bot** 14:11
<kevaundray> > <kevaundray>  DMd (re @nicoserranop: Where in the fifth floor? I am at the eléctric stairs)

**bridge-bot** 14:32
<Recmo> The spirit of Dankshard is ascending mount Olympus to bargain with the Demo gods.

**bridge-bot** 14:45
<nicoserranop> ATTENTION : Do not contribute until the openning ceremony ends (around 4 hours from now)

**trent_vanepps** 16:20
We should have run Ethernet to the podium

**gakonst** 16:32
RE: KZG Ceremony, how many powers do you need?
Are you thinking of doing this Aztec Ignition-style in the browser?

**bridge-bot** 16:33
<Recmo> gg

**gakonst** 16:33
oh running it now, smooth

**bridge-bot** 16:34
<Marcin> Great talk, sorry to hear you couldn't get the demo running :(

**bridge-bot** 16:35
<Recmo> > <Recmo>  4 independent powers of tau with (4k,65),(8k,65),(16k,65) and (32k,65) g1 and g2 points. So very small by zkp standards (re @kzg_ceremony_bot: <gakonst> RE: KZG Ceremony, how many powers do you need?
Are you thinking of doing this Aztec Ignition-style in the browser?)

**bridge-bot** 16:45
<trent_vanepps> > <trent_vanepps>  Nice! There’s still a lot of work to get everything ready for a public launch, please send issues here (re @kzg_ceremony_bot: <gakonst> oh running it now, smooth)

**gakonst** 16:51
Oh yeah that's not a lot. I forget, why are 65 G2 points generated (vs many more G1)?

**gakonst** 16:53
It didn't let me see my contribution after I made it

**bridge-bot** 16:53
<CarlBeek> because kzg doesn’t need them and g1 is much cheaper than g2

**bridge-bot** 16:53
<CarlBeek> > <CarlBeek>  yeah, the button isn’t connected (re @kzg_ceremony_bot: <gakonst> [reply]: It didn't let me see my contribution after I made it)

**bridge-bot** 17:01
<kevaundray> > <kevaundray>  kzg doesn’t need 65 G2 points, for proto danksharding you only need 2 G2 points. I’m guessing the 65 is for full danksharding, I haven’t looked at the specs for that (re @CarlBeek: because kzg doesn’t need them and g1 is much cheaper than g2)

**axic3354** 17:27
is it just me or the "View your contribution" button is not working?

**bridge-bot** 17:28
<CarlBeek> > <CarlBeek>  👆 (re @CarlBeek: yeah, the button isn’t connected)

**axic3354** 17:28
and `TODO: implement post subgroups checks` in the console

**axic3354** 17:28
😢

**bridge-bot** 18:20
<CarlBeek> yeah, so without those checks the sequencer could leak a few bits of your entropy. it’s on the todo short list

**bridge-bot** 19:53
<nicoserranop> Carl You mentioned a talk about the ceremony math, when/where is it?

**supernovahs** 20:04
I am working on 4844 simulator.
Can u point me in how to calculate the fees change after 4844?

**bridge-bot** 20:08
<CarlBeek> > <CarlBeek>  Thursday at 15:00 https://app.devcon.org/schedule/FSAHLR (re @nicoserranop: Carl You mentioned a talk about the ceremony math, when/where is it?)

**bridge-bot** 20:21
<Recmo> > <Recmo>  the checks are currently done before adding the entropy. The todo is about moving them after so the contribution process can go even faster. (re @CarlBeek: yeah, so without those checks the sequencer could leak a few bits of your entropy. it’s on the todo short list)

**bridge-bot** 20:35
<CarlBeek> oooh, that’s pretty cool. i thought we omitted them. that’s much better!

**bridge-bot** 21:19
<Recmo> Adding Alex who did ultrasound.money. We where talking about doing s dashboard for the ceremony, showing everyone who tweeted their contribution etc.

**bridge-bot** 21:19
<smilingalex> 👋👋💛

**bridge-bot** 21:29
<trent_vanepps> > <trent_vanepps>  Welcome Alex! (re @smilingalex: 👋👋💛)

**bridge-bot** 21:29
<trent_vanepps> > <trent_vanepps>  It would be cool to have the dashboard integrated in the same website, is that what you’re thinking or separate? (re @Recmo: Adding Alex who did ultrasound.money. We where talking about doing s dashboard for the ceremony, showing everyone who tweeted their contribution etc.)

**bridge-bot** 21:36
<nicoserranop> A static perpetual IPFS html page with a search function for contributions that would work forever 👌


(In 50 years, I could show my grandkids that their everyday dapps are secure because of my contribution 😂)

**bridge-bot** 21:37
<CarlBeek> > <CarlBeek>  this would be 🔥 (re @Recmo: Adding Alex who did ultrasound.money. We where talking about doing s dashboard for the ceremony, showing everyone who tweeted their contribution etc.)

**bridge-bot** 22:44
<trent_vanepps> > <trent_vanepps>  Yes 💯 I think an ipfs site for the entire thing is on the todo list (re @nicoserranop: A static perpetual IPFS html page with a search function for contributions that would work forever 👌


(In 50 years, I could show my grandkids that their everyday dapps are secure because of my contribution 😂))


### 2022-10-13

**chiali** 13:23
hi guys, what do you guys think we do a team sync up and ideation meeting?
I think the next bi-weekly is 10/27, we can move it earlier? or you guys can arrange in person one if you all are in bogota.
I was thinking to use figjam for whiteboarding, can talk about:
- improvement and remaining features from current build
- dashboard
- records

lastly, if time allows we can chat about the ending ceremony & poap.

it will be good to do a short post mortem as well.

**bridge-bot** 13:49
<Marcin> Hey, so the double-signing spec assumes we hold contributor identities in the transcript. That means our existing transcript can't be made valid – we could just make it slightly less invalid by padding it with some placeholder identity. Question is: do we want to, or do we just drop it and start anew, assuming we're still very early? @CarlBeek

**bridge-bot** 14:38
<CarlBeek> i think we should start anew. there was some modulo bias in the entropy generation we just removed so i’m not super satisfied with the contributions thus far.

i think we should migrate the sequencer to the monster machine, get a more secure deployment of the website and start afresh

**bridge-bot** 14:53
<Marcin> > <Marcin>  ACK. I expect to have double-signing done early next week. (re @CarlBeek: i think we should start anew. there was some modulo bias in the entropy generation we just removed so i’m not super satisfied with the contributions thus far.

i think we should migrate the sequencer to the monster machine, get a more secure deployment of the website and start afresh)

**bridge-bot** 14:56
<Recmo> > <Recmo>  Which bias? AFAIK the frontend used /crypto since monday which shouldn’t have bias. (re @CarlBeek: i think we should start anew. there was some modulo bias in the entropy generation we just removed so i’m not super satisfied with the contributions thus far.

i think we should migrate the sequencer to the monster machine, get a more secure deployment of the website and start afresh)

**bridge-bot** 14:57
<Recmo> But agree on restarting, this one is pure chaos with many duplicate contribution.

**bridge-bot** 14:57
<Recmo> We want entropy, not chaos.

**bridge-bot** 14:59
<nicoserranop> > <nicoserranop>  I think Carl is referring to the entropy generation in the frontend. We recently implemented a HKDF expansion instead of using the ethers js random wallet generator with entropy as seed (re @Recmo: Which bias? AFAIK the frontend used /crypto since monday which shouldn’t have bias.)

**bridge-bot** 15:01
<Recmo> aah, ok. I was thinking of adding argon2 HKDF to /crypto. Is that still useful?

**bridge-bot** 15:09
<Marcin> /crypto

**trent_vanepps** 15:12
good thought, i will add another call next week to make up for missing this week, and to catch everyone up from devcon


### 2022-10-14

**bridge-bot** 16:07
<smilingalex> I’ll mute this group for now but had a good chat with Trent yesterday I’d like to sum for future reference.
Keywords: ultra sound money collaboration broadcast support 

* Alex takes one or two weeks off from 🦇🔊 to support building a separate KZG dashboard page. (Unlikely)
* Alex commits to building extra insights on page on ultrasound.money for things KZG group knows it won’t build. We have Twitter scraper infra, maybe an overview of all who participated. (Worth exploring)
* ultrasound.money puts a banner when the time is right to direct our ~10k daily visitors to the ceremony (totally doable!)

Did I miss anything @trent_vanepps ?

**bridge-bot** 16:08
<trent_vanepps> > <trent_vanepps>  looks right! thanks for the summary, even a banner would be massive 

"help summon a more ultra-sound money infra" or something lol (re @smilingalex: I’ll mute this group for now but had a good chat with Trent yesterday I’d like to sum for future reference.
Keywords: ultra sound money collaboration broadcast support 

* Alex takes one or two weeks off from 🦇🔊 to support building a separate KZG dashboard page. (Unlikely)
* Alex commits to building extra insights on page on ultrasound.money for things KZG group knows it won’t build. We have Twitter scraper infra, maybe an overview of all who participated. (Worth exploring)
* ultrasound.money puts a banner when the time is right to direct our ~10k daily visitors to the ceremony (totally doable!)

Did I miss anything @trent_vanepps ?)


### 2022-10-19

**trent_vanepps** 17:16
https://twitter.com/SalomonCrypto/status/1582538525517369344


### 2022-10-20

**bridge-bot** 11:33
<dcbuild3r> I have an event in my calendar for the kzg ceremony call rn, is that happening @trent_vanepps?

**bridge-bot** 11:35
<dcbuild3r> my zoom is frozen on "waiting for the host to start this meeting”

**aragirtas** 11:35
same here

**chiali** 11:35
Same here…😅

**bridge-bot** 11:37
<kevaundray> We can do it here instead:

Join Zoom Meeting
https://us05web.zoom.us/j/89555372271?pwd=QU01bDNFSUYyN21nUFRyakROYzd4QT09

Meeting ID: 895 5537 2271
Passcode: zC992s

**bridge-bot** 11:38
<kevaundray> > <kevaundray>  This seems to be the agenda, though since a lot of people are recovering, it might just be a simple catch-up re devcon and moving forward (re @kzg_ceremony_bot: <Chiali> hi guys, what do you guys think we do a team sync up and ideation meeting?
I think the next bi-weekly is 10/27, we can move it earlier? or you guys can arrange in person one if you all are in bogota.
I was thinking to use figjam for whiteboarding, can talk about:
- improvement and remaining features from current build
- dashboard
- records

lastly, if time allows we can chat about the ending ceremony & poap.

it will be good to do a short post mortem as well.)

**bridge-bot** 12:13
<kevaundray> Meeting ended early. Since quite a few people were missing, I'll summarise. 

(Call was recorded, let me know who I should send it to)

From the progress update: 

- Marcin: Double signing has been added using blst. Arkworks is not there as there is no hash_to_curve. Kev to send the link to the hash_to_curve impl for arkworks as its hidden in a test crate.

- Greg: Ensured OpenAPI matches the specs now, also looking to add error codes so that clients can have a more fine-grained context on what happened.

- Geoff, Chiali, Takamichi, Nicolas : Added double signing, but its using the javascript impl, so looking to switch to the one being used in the rust sequencer crypto code.

- Kev: Pushed impl of CLI at devcon. Need to improve developer UX of it. Slow contribution times were because we were building in debug mode.

- Nicolas: Noteed that Trent and himself were being stuck in the lobby. Marcin tested in live and it worked fine. Would be good to have better debugging tools to figure out what is happening. Kev noted that remco was looking into this


---------

Main question asked in the call that I think we should consolidate is "What is the current timeline?"

I made a comment re one month, which seemed tenable from the current progress of those on the call, but noted that I needed to speak with Trent/Carl/Remco to see if I'm missing anything.

**bridge-bot** 12:19
<kevaundray> Marcin here is the link to the arkworks hashing code, its quite obscure unfortunately: https://github.com/arkworks-rs/algebra/blob/master/ec/src/hashing/tests/suites.rs#L87

**bridge-bot** 12:20
<Marcin> > <Marcin>  thanks! (re @kevaundray: Marcin here is the link to the arkworks hashing code, its quite obscure unfortunately: https://github.com/arkworks-rs/algebra/blob/master/ec/src/hashing/tests/suites.rs#L87)

**bridge-bot** 12:23
<trent_vanepps> > <trent_vanepps>  Appreciate the notes - sorry everyone for missing the call, got my days mixed up. (re @kevaundray: Meeting ended early. Since quite a few people were missing, I'll summarise. 

(Call was recorded, let me know who I should send it to)

From the progress update: 

- Marcin: Double signing has been added using blst. Arkworks is not there as there is no hash_to_curve. Kev to send the link to the hash_to_curve impl for arkworks as its hidden in a test crate.

- Greg: Ensured OpenAPI matches the specs now, also looking to add error codes so that clients can have a more fine-grained context on what happened.

- Geoff, Chiali, Takamichi, Nicolas : Added double signing, but its using the javascript impl, so looking to switch to the one being used in the rust sequencer crypto code.

- Kev: Pushed impl of CLI at devcon. Need to improve developer UX of it. Slow contribution times were because we were building in debug mode.

- Nicolas: Noteed that Trent and himself were being stuck in the lobby. Marcin tested in live and it worked fine. Would be good to have better debugging tools to figure out what is happening. Kev noted that remco was looking into this


---------

Main question asked in the call that I think we should consolidate is "What is the current timeline?"

I made a comment re one month, which seemed tenable from the current progress of those on the call, but noted that I needed to speak with Trent/Carl/Remco to see if I'm missing anything.)

**bridge-bot** 12:46
<trent_vanepps> 1 month timeline seems accurate:

- prep for audit starting nov 7, tighten/finalize sequencer code before then.
- finalize flow (we removed some steps last week)
- fix interface issues (i will leave issues for the ones i see today)
- make interface responsive for as many device X browser combinations as possible, try to get i18n (or close to it)
- start doing twitter spaces to boost awareness

**bridge-bot** 12:52
<kevaundray> > <kevaundray>  @nicoserranop or @glamperd re flow, was an issue opened to allow the user to enter their custom entropy before they enter the lobby, so they do not get timed out? (re @trent_vanepps: 1 month timeline seems accurate:

- prep for audit starting nov 7, tighten/finalize sequencer code before then.
- finalize flow (we removed some steps last week)
- fix interface issues (i will leave issues for the ones i see today)
- make interface responsive for as many device X browser combinations as possible, try to get i18n (or close to it)
- start doing twitter spaces to boost awareness)

**bridge-bot** 14:43
<nicoserranop> > <nicoserranop>  Yes! User has to enter entropy and do the Metamask signature before joining the lobby 😊 (re @kevaundray: @nicoserranop or @glamperd re flow, was an issue opened to allow the user to enter their custom entropy before they enter the lobby, so they do not get timed out?)


### 2022-10-21

**bridge-bot** 03:39
<nicoserranop> > <nicoserranop>  Greg is adding the error codes in the API response body or should we still use the http status code to detect the error cause? (re @kevaundray: Meeting ended early. Since quite a few people were missing, I'll summarise. 

(Call was recorded, let me know who I should send it to)

From the progress update: 

- Marcin: Double signing has been added using blst. Arkworks is not there as there is no hash_to_curve. Kev to send the link to the hash_to_curve impl for arkworks as its hidden in a test crate.

- Greg: Ensured OpenAPI matches the specs now, also looking to add error codes so that clients can have a more fine-grained context on what happened.

- Geoff, Chiali, Takamichi, Nicolas : Added double signing, but its using the javascript impl, so looking to switch to the one being used in the rust sequencer crypto code.

- Kev: Pushed impl of CLI at devcon. Need to improve developer UX of it. Slow contribution times were because we were building in debug mode.

- Nicolas: Noteed that Trent and himself were being stuck in the lobby. Marcin tested in live and it worked fine. Would be good to have better debugging tools to figure out what is happening. Kev noted that remco was looking into this


---------

Main question asked in the call that I think we should consolidate is "What is the current timeline?"

I made a comment re one month, which seemed tenable from the current progress of those on the call, but noted that I needed to speak with Trent/Carl/Remco to see if I'm missing anything.)

**bridge-bot** 03:50
<kevaundray> > <kevaundray>  Until error codes have landed, I think you’ll need to parse status code and message (re @nicoserranop: Greg is adding the error codes in the API response body or should we still use the http status code to detect the error cause?)

**bridge-bot** 08:37
<Grzegorz> will be done today! sorry for delays

**bridge-bot** 13:16
<Marcin> > <Marcin>  It also seems like all of this is unreleased yet, so we'll either need to bump arkworks to 0.4.0-alpha-1, or copy-paste the relevant bits into our repo (re @kevaundray: Marcin here is the link to the arkworks hashing code, its quite obscure unfortunately: https://github.com/arkworks-rs/algebra/blob/master/ec/src/hashing/tests/suites.rs#L87)

**bridge-bot** 13:19
<kevaundray> > <kevaundray>  Ah right, bumping would be the conventional way, but I've found that copy-paste has been the most painless way atleast until arkworks cut a proper release (re @Marcin: It also seems like all of this is unreleased yet, so we'll either need to bump arkworks to 0.4.0-alpha-1, or copy-paste the relevant bits into our repo)

**bridge-bot** 16:03
<Grzegorz> @nicoserranop added error codes in these PRs. can you check if it looks reasonable to you?

specs: https://github.com/ethereum/kzg-ceremony-specs/pull/38/files

sequencer: https://github.com/ethereum/kzg-ceremony-sequencer/pull/101

**bridge-bot** 16:35
<kevaundray> > <kevaundray>  When I think of an error code, I think of something like:

"code" : 123
"error" : "password not correct"

Was there a rationale to making code a string type? (re @Grzegorz: @nicoserranop added error codes in these PRs. can you check if it looks reasonable to you?

specs: https://github.com/ethereum/kzg-ceremony-specs/pull/38/files

sequencer: https://github.com/ethereum/kzg-ceremony-sequencer/pull/101)

**bridge-bot** 16:37
<Grzegorz> with numeric codes you usually end up maintaining a lookup table from num codes to types. might as well provide a self-describing type

**bridge-bot** 16:38
<CarlBeek> > <CarlBeek>  reviewing now (re @Grzegorz: @nicoserranop added error codes in these PRs. can you check if it looks reasonable to you?

specs: https://github.com/ethereum/kzg-ceremony-specs/pull/38/files

sequencer: https://github.com/ethereum/kzg-ceremony-sequencer/pull/101)

**bridge-bot** 16:39
<CarlBeek> @nicoserranop @glamperd I opened PR #31 on the front end to tighten up the entropy collection. please can you review (I am very much not a JS dev) when you get a chance.

**bridge-bot** 16:40
<kevaundray> > <kevaundray>  Would frontends need to parse the string type and have a lookup for the code, to decide what to do in some cases? (re @Grzegorz: with numeric codes you usually end up maintaining a lookup table from num codes to types. might as well provide a self-describing type)

**bridge-bot** 16:41
<kevaundray> I'm not sure what is best here tbh, trying to figure out the pros and cons

**bridge-bot** 16:42
<Grzegorz>
[attachment: file_12.jpg]

**bridge-bot** 16:42
<Grzegorz> imagine you are the frontend. which option do you prefer? 🙂

**bridge-bot** 16:43
<nicoserranop> > <nicoserranop>  I will check it out in a moment 😊 (re @CarlBeek: @nicoserranop @glamperd I opened PR #31 on the front end to tighten up the entropy collection. please can you review (I am very much not a JS dev) when you get a chance.)

**bridge-bot** 16:43
<nicoserranop> > <nicoserranop>  The last one looks good! (re @Grzegorz: imagine you are the frontend. which option do you prefer? 🙂)

**bridge-bot** 16:44
<Grzegorz> to flip the argument around, what's the benefit of numeric codes? it always felt like C archaism to me but maybe I'm missing something

**bridge-bot** 16:44
<Grzegorz> > <Grzegorz>  that's what's currently implemented 🙂 (re @nicoserranop: The last one looks good!)

**bridge-bot** 16:44
<kevaundray> > <kevaundray>  Yeah good point, I'm not actually sure how js implementations deal with numeric error codes, ie whether they pull in some json lookup table (re @Grzegorz: imagine you are the frontend. which option do you prefer? 🙂)

**bridge-bot** 16:45
<kevaundray> > <kevaundray>  The only advantage I can think of, is the fact that you can do a range on them (re @Grzegorz: to flip the argument around, what's the benefit of numeric codes? it always felt like C archaism to me but maybe I'm missing something)

**bridge-bot** 16:45
<Grzegorz> > <Grzegorz>  you can... do a prefix on a namespaced string? 🙂 (re @kevaundray: The only advantage I can think of, is the fact that you can do a range on them)

**bridge-bot** 16:45
<nicoserranop> > <nicoserranop>  We would need to implement a small dictionary. I agree with Greg on the string error codes :) (re @kevaundray: Yeah good point, I'm not actually sure how js implementations deal with numeric error codes, ie whether they pull in some json lookup table)

**bridge-bot** 16:45
<kevaundray> > <kevaundray>  I'm not convinced by that advantage though, just because of the added complexity of the lookup (re @kevaundray: The only advantage I can think of, is the fact that you can do a range on them)

**bridge-bot** 16:46
<kevaundray> > <kevaundray>  Yep true, I think the string method leads to less complexity (re @Grzegorz: you can... do a prefix on a namespaced string? 🙂)

**bridge-bot** 16:52
<CarlBeek> Ok, let's go with the string method then. I'm going to merge specs #38

**bridge-bot** 21:37
<CarlBeek> I'm working on spec-ing out the sequencer deployment strat and I have some questions I'd appreciate some feedback on:

- Does everyone agree that deploying this via Docker is the play (as opposed to native)
- @remco, you mentioned setting up an "HTTPS proxy" previously. What exactly did you mean? What is being proxied & for whom?
- Suggestions for the sequencer URI: `sequencer.ceremony.ethereum.org`? or `sequencer.ethereum.org` etc?
- Should we be running an external (different docker container or w/e) sqlite database and connect via `--database-url`
- Should we lock all the configs/params via explicitly defining constants (not rely on defaults)?
- What is the recommended logging verbosity?
- What `--log-format` should we be using and why `json` or `otlp` etc?
- What does the `--prometheus` param do? it seems to be a stub.

Any & all feedback/answers appreciated

**sky.cactus** 21:50
Definitely 👍 on docker.  Mitigates a lot of potential risks/surprises.

**sky.cactus** 21:51
I think having an SQLite embedded DB which is written to a docker volume is probably the right choice unless you have need for something bigger/more complicated for some reason (in which case separate container is appropriate).

**bridge-bot** 21:57
<kevaundray> > <kevaundray>  - Yeah docker is the most painless way, as all the configs can also be put into a docker file
- I don't remember this conversation, but he probably meant to put something like nginx between the sequencer and the outside world
- The first one looks better as it allows everything to be under the ceremony.ethereum.org subdomain, but I'm up for anything here
- Sqlite imo
- I think we can just define them in the dockerfile
- Probably warn, but can probably put this in dockerfile too along with following settings?
- For prometheus, its for metrics and monitoring, you can check out prometheus dot io, I've not used it so maybe Marcin/Greg can provide better information (re @CarlBeek: I'm working on spec-ing out the sequencer deployment strat and I have some questions I'd appreciate some feedback on:

- Does everyone agree that deploying this via Docker is the play (as opposed to native)
- @remco, you mentioned setting up an "HTTPS proxy" previously. What exactly did you mean? What is being proxied & for whom?
- Suggestions for the sequencer URI: sequencer.ceremony.ethereum.org? or sequencer.ethereum.org etc?
- Should we be running an external (different docker container or w/e) sqlite database and connect via --database-url
- Should we lock all the configs/params via explicitly defining constants (not rely on defaults)?
- What is the recommended logging verbosity?
- What --log-format should we be using and why json or otlp etc?
- What does the --prometheus param do? it seems to be a stub.

Any & all feedback/answers appreciated)


### 2022-10-22

**bridge-bot** 16:14
<CarlBeek> - 👍 docker it is
- what would the purpose of an nginx middleware be?
- I’ll deploy sqlite as a container for extra portability then
- ill overwrite the defaults (with default values) in the dockerfile 
- warn would be ok, but log level options are v, vv, vvv, etc
- i’m aware of what prometheus does, just not what it is doing in this particular case. i can’t seem to find any collection of metrics in the code, so i get the feeling the prometheus option is just a stub.


### 2022-10-23

**kevaundray** 12:30
For Nginx, I’m not sure what remco had in mind, one usecase that comes to mind is the fact that it allows you to handle multiple concurrent connections so it may make it easier to serve the static transcript file to slot of clients. I don’t use nginx that often, but it’s usually a way to harden your server, I’ll get a link to an article on it

- I’d say vvv ; though this should be setup in the dockerfile too 

- hmm I’m on mobile, I’ll have to check when it was added when I come off of my flight. Marcin or Greg might be able to provide better information here about Prometheus. It might be a stub, in that case you can ignore it and when an impl is added the docker file should take care of setting it up on localhost

**kevaundray** 12:30
Link: https://www.digitalocean.com/community/tutorials/understanding-nginx-http-proxying-load-balancing-buffering-and-caching

**parithosh** 16:24
You'd also use Nginx for SSL termination, so you'd need it to provide HTTPS connections to the sequencer. Additionally you can set a 301 redirect if someone tries to use HTTP, you can then redirect them to use HTTPS.

**bridge-bot** 19:18
<CarlBeek> Thanks Pari & Kev for the explanations and theory. I'm now on the SSL theory side of things. (Altho caching would also be helpful)


### 2022-10-24

**bridge-bot** 10:26
<Marcin> - We didn't do anything with prometheus, it's probably just a wishful placeholder :) 
- Ren: nginx, one more thing it would make sense to use it for is statically serving the `transcript.json` file, rather than have an endpoint for it in the app.

**stefanbratanov** 18:46
Hey, I am writing a client implementation for the ceremony, are there some contribution json examples I can use as part of my testing?

**bridge-bot** 18:48
<nicoserranop> > <nicoserranop>  Hi! 😊 there is a initial transcript json file in the specifications https://github.com/ethereum/kzg-ceremony-specs (re @kzg_ceremony_bot: <Stefan Bratanov> Hey, I am writing a client implementation for the ceremony, are there some contribution json examples I can use as part of my testing?)

**bridge-bot** 19:09
<CarlBeek> > <CarlBeek>  i was thinking of using nginx cache to help out with this. it is an unauthenticated endpoint so we can just cache with a 16 second time-out (re @Marcin: - We didn't do anything with prometheus, it's probably just a wishful placeholder :) 
- Ren: nginx, one more thing it would make sense to use it for is statically serving the transcript.json file, rather than have an endpoint for it in the app.)

**bridge-bot** 20:17
<trent_vanepps> what's a reasonable timeframe to transition to the "beefy server"?

**bridge-bot** 20:18
<trent_vanepps> @CarlBeek / anyone at EF devops

**bridge-bot** 20:19
<CarlBeek> i should have a doc for review by EOD and we can start a deployment after feedback on that

**bridge-bot** 20:19
<CarlBeek> Part of having this whole thing being trusted not to censor is people being assured that the deployment is safe

**bridge-bot** 20:20
<trent_vanepps> separately, are there any remaining tasks for finalizing the sequencer code? want to make sure we are tying up loose ends well in advance of the audit


### 2022-10-25

**bridge-bot** 12:18
<Marcin> > <Marcin>  The double-signing impl still hasn't landed (needs a review) and still working on arkworks engine for it. Other than that, I don't think there are any outstanding features or issues, probably just bugfixes if any bugs are found (re @trent_vanepps: separately, are there any remaining tasks for finalizing the sequencer code? want to make sure we are tying up loose ends well in advance of the audit)

**stefanbratanov** 12:22
Have a question for the BLS method `bls.G1.is_in_prime_subgroup(P)` in the specs. I am using the blst library (https://github.com/supranational/blst) and there is a `blst.P1._in_group`. Is that the same method?

**bridge-bot** 13:03
<trent_vanepps> > <trent_vanepps>  thanks! who can i bother to give you a review for the double-signing work? (re @Marcin: The double-signing impl still hasn't landed (needs a review) and still working on arkworks engine for it. Other than that, I don't think there are any outstanding features or issues, probably just bugfixes if any bugs are found)

**bridge-bot** 16:29
<CarlBeek> > <CarlBeek>  yes, that should be the same function. the BLST docs are crap so the only way to really know these things is to dig into their code yourself. 👍

As a side note Stefan, I'd love to get any feedback you have on the specs in terms of readability etc (re @kzg_ceremony_bot: <Stefan Bratanov> Have a question for the BLS method `bls.G1.is_in_prime_subgroup(P)` in the specs. I am using the blst library (https://github.com/supranational/blst) and there is a `blst.P1._in_group`. Is that the same method?)

**stefanbratanov** 20:58
Agree the BLST docs are crap. 😄 As for the specs I find them good, they are very similar to the consensus-specs, so easy to follow. Hopefully I can release my implementation soon. 🙂 The signing and the API lifecycle is left.

**bridge-bot** 21:06
<CarlBeek> awesome!


### 2022-10-26

**bridge-bot** 03:49
<nicoserranop> Hey guys! 😊 Do you know when would the BLS sign PR be merged? https://github.com/ethereum/kzg-ceremony-sequencer/pull/100

**trent_vanepps** 15:35
eth.org team: <@485238712415027221>

meet the PSE peeps that have working on the site so far:

<@992497067878518875> <@405860945018093609> <@667218411440308235> <@786217377447804988> 

might be best to use this as a common space instead of another chat, given most people are already here

**nicoserranop** 17:02
Hey Sam! <@485238712415027221> 🙂 We built the frontend using React and we already have a i18n.js with a spanish translation done by the ETH Latam team. You can check it out here: https://github.com/zkparty/trusted-setup-frontend/blob/main/src/i18n.js

**bridge-bot** 17:55
<nicoserranop> Guys! I'm having an issue trying to contribute in the deployed site https://ceremony.ethereum.org

I keep getting "another contribution in progress" after 10 min. Do you know if I am just waiting for the deadline time or is it blocked in some way with a contribution?

I started pinging /try_contribute at 17:45:34 GMT and the last /try_contribute is  17:55:25 GMT

Could there be more people contributing and I am stuck in the lobby? 🤔

UPDATE: at 18:15:11 GMT I got the "unknown session id" error

**samajammin** 19:14
cc <@397809066115727383> <@293496799854067712> <@643099918998831144>

**samajammin** 19:15
Hey Nico! Great meeting you at Devcon 😄

**bridge-bot** 19:15
<Grzegorz> <@992497067878518875> were you selected for contribution in your last call to /try_contribute? are you using the same bearer token?

**samajammin** 19:18
Great, appreciate you working on that! We'll take a look at that. We may have implementation recommendations based off other internationalization projects we've done (e.g. on launchpad.ethereum.org) but I'll let <@397809066115727383> and/or <@293496799854067712> follow up once they have some time to review.

**bridge-bot** 19:21
<Grzegorz> when you stop pinging /try_contribute, you will be logged out pretty soon and essentially your only possible action is to call /contribute with a valid file

**bridge-bot** 19:21
<Grzegorz> it's already very late here but I can help with debugging tomorrow morning

**nicoserranop** 20:21
Let's do it tomorrow morning 🙂 let me know when you are free


### 2022-10-27

**trent_vanepps** 11:50
short call, i'm guessing people thought we had switched to a new schedule but last week was the off-week call i pulled out of devcon

**chiali** 13:31
is there some takeaway notes?

**bridge-bot** 17:18
<trent_vanepps> > <trent_vanepps>  any update on the server transition? would be great to have that by the end of the week! (re @CarlBeek: i should have a doc for review by EOD and we can start a deployment after feedback on that)

**bridge-bot** 17:21
<trent_vanepps> > <trent_vanepps>  let me know when you have an implementation ready to share, we'll add it to the main repo

https://github.com/ethereum/kzg-ceremony#client-implementations (re @kzg_ceremony_bot: <Stefan Bratanov> [reply]: Agree the BLST docs are crap. 😄 As for the specs I find them good, they are very similar to the consensus-specs, so easy to follow. Hopefully I can release my implementation soon. 🙂 The signing and the API lifecycle is left.)

**trent_vanepps** 19:26
- eth-org team will be shifting focus to the frontend next week to make sure we're ready for a lot of visitors, i18n, cleaning up copy, deployment strategy
- doublesigning still needs to be finalized for the sequencer
- Sigma Prime audit for sequencer and frontend starts Nov 7, **very important** to wrap as much as we can ahead of this so we don't send them half-finished repos


### 2022-10-28

**sky.cactus** 03:58
Can someone remind me if the frontend will be audited and IPFS hosted?

**sky.cactus** 03:58
And by audited I mean including all of its dependencies.

**sky.cactus** 03:59
And the build pipeline (if the build output isn't what is audited).

**sky.cactus** 04:00
I think it is very important that the UI people uses be IPFS hosted, not centrally hosted, because without that I don't think we will have credibility to future people if they cannot look at the code that most people *actually* ran.

**sky.cactus** 04:01
At the extreme, one can imagine the web host just sending the toxic waste to a central server and saving it instead of deleting it.  If the UI isn't content addressed and fully audited, we cannot verify that didn't happen.

**bridge-bot** 04:07
<nicoserranop> I can try to deploy the react UI in IPFS but I'm not sure if the wasm code for computation is going to have issues in any way :S

**bridge-bot** 04:14
<trent_vanepps> > <trent_vanepps>  Front end will be audited, not sure how far the dependency review will go tho (re @kzg_ceremony_bot: <Micah> Can someone remind me if the frontend will be audited and IPFS hosted?)

**sky.cactus** 04:38
Just auditing the frontend is pointless if it isn't content addressable **and** (this is important) most people don't use the content addressed version.

**sky.cactus** 04:39
If everyone just goes to `https://central-website.ru` and executes "whatever the browser returns", then those people are *effectively* just delegating their participation to whoever controls the `central-website.ru` domain when they went to it.

**sky.cactus** 04:39
If we have 10,000 people participate in the ceremony but 9900 of them just used `https:/central-website.ru`, then your ceremony only *actually* has 101 participants.

**sky.cactus** 04:41
Just because the code executes on a user's machine doesn't mean the user is the participant.  If I convince my friend to double click an executable on their machine, I can't then claim that my friend participated because they may have been running some malicious code that I sent them.  They didn't take any steps to verify/validate that they were running the correct code (like using an existing content addressing system built on a P2P network).

**sky.cactus** 04:43
In fact, I would even go so far as to argue that it is almost pointless to have a centrally hosted version of the page, because those people aren't actually increasing the chances that some toxic waste is burned, nor are they helping prove to future people that some toxic waste was burned.  At best, it is a PR move appealing to those who don't fully understand the point of the process.

**sky.cactus** 04:43
Is there some reason you think you won't be able to execute WASM from a statically served site?

**bridge-bot** 04:49
<nicoserranop> > <nicoserranop>  So far I have had some problems with http headers and our wasm code. But I'm looking how to set this headers in IPFS (re @kzg_ceremony_bot: <Micah> [reply]: Is there some reason you think you won't be able to execute WASM from a statically served site?)

**sky.cactus** 04:50
Hmm, why does the WASM care about HTTP headers?

**sky.cactus** 04:50
I would assume you have some WASM, you fetch it, and you execute it locally.

**sky.cactus** 04:51
Re: IPFS: If you can statically host/run the page then you can IPFS host it.  A good test of this is to drop all of the content into a folder on your computer and then double-click index.html without any server.  If the page works like that, it'll almost certainly work via IPFS.

**bridge-bot** 04:55
<nicoserranop> > <nicoserranop>  The problem is that web browsers check that the content is coming from a cross origin isolated source to execute wasm (the files should come with a specific http headers to allow browsers execute the wasm code). 

In terms of a react app, I think it would work in IPFS seamlessly. I will keep you updated on how this goes 😊 (re @kzg_ceremony_bot: <Micah> Hmm, why does the WASM care about HTTP headers?)

**sky.cactus** 05:37
Where is the WASM coming from if not from the same origin as the rest of the site?

**sky.cactus** 05:38
Is it not just a file that is served the same as everything else?

**bridge-bot** 17:42
<CarlBeek> The implied context is that the "main" contribution site is hosted at `ceremony.etherem.org`

**bridge-bot** 18:03
<CarlBeek> Micah, the expectation is that there should be a static IPFS deployment. The reason people are not fully committing to this now is we've been having fun getting the WASM (cryptography) blobs to run well in all browsers. People are nervous to commit to this for now as things are regularly breaking & unbreaking and we are not on top of that _yet_...

All that said, the goal is absolutely to have a 100% static (IPFS) deployment with all working browsers.


### 2022-10-29

**stefanbratanov** 09:31
hi, got a question about the `contributionSchema.json` (https://github.com/ethereum/kzg-ceremony-specs/blob/master/apiSpec/contributionSchema.json) in GitHub, shouldn't `bls_signature` be accepting `G2Point` instead of `G1Point`?

**bridge-bot** 09:52
<Marcin> > <Marcin>  we have signatures in G1, pubkeys in G2, using BLS_SIG_BLS12381G1_XMD:SHA-256_SSWU_RO_POP_ (re @kzg_ceremony_bot: <Stefan Bratanov> hi, got a question about the `contributionSchema.json` (https://github.com/ethereum/kzg-ceremony-specs/blob/master/apiSpec/contributionSchema.json) in GitHub, shouldn't `bls_signature` be accepting `G2Point` instead of `G1Point`?)

**stefanbratanov** 09:55
thank, I got confused from https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/cryptography/BLS.md#sign It states `Returns a signature which is of type bls.G2Point`

**bridge-bot** 10:18
<Marcin> > <Marcin>  Yeah, looks like a typo, mind opening a PR to fix it? (re @kzg_ceremony_bot: <Stefan Bratanov> [reply]: thank, I got confused from https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/cryptography/BLS.md#sign It states `Returns a signature which is of type bls.G2Point`)

**stefanbratanov** 10:26
Yup 🙂 done: https://github.com/ethereum/kzg-ceremony-specs/pull/41
By the way, I have one more PR by the way which i raised few days ago: https://github.com/ethereum/kzg-ceremony-specs/pull/40

**bridge-bot** 10:30
<Marcin> ^ cc @CarlBeek

**bridge-bot** 10:44
<CarlBeek> Merged 40 & 41, thanks Stefan!

**samajammin** 19:11
Nice intro to KZG https://scroll.io/blog/kzg


### 2022-10-30

**stefanbratanov** 12:23
Hi, I wrote a client CLI implementation of the spec in Java https://github.com/StefanBratanov/chotto I tested it against https://kzg-ceremony-sequencer-dev.fly.dev and it seems to work well. I would be very happy if people here can have a look, try it out and give a review/feedback of the UX/implementation. I am using the java wrapper of the blst library for the crypto stuff. Also ECDSA signatures are not implemented at that point.

**bridge-bot** 16:45
<Marcin> <@992497067878518875> double signing landed :)


### 2022-10-31

**bridge-bot** 04:01
<nicoserranop> > <nicoserranop>  Thank you! :D I will start integrating (re @Marcin: <@992497067878518875> double signing landed :))


### 2022-11-01

**bridge-bot** 07:39
<nicoserranop> I got the double signing working in the frontend :D we just need to past the review and it would be merged and available at https://ceremony.ethereum.org/

I opened a PR in the sequencer code with a couple of functions I used to:

1. get potPubkeys
2. subgroup checks after contribution

Could you take a look https://github.com/ethereum/kzg-ceremony-sequencer/pull/116 ? :)

**stefanbratanov** 13:01
Hi, got a question about the sequencer. I am calling `try_contribute` and get `TryContributeError::AnotherContributionInProgress`  Then, I am waiting 5 seconds to try again, but keep getting `TryContributeError::RateLimited` How many seconds is the minimum between `try_contribute` calls without getting rate limit errors? Couldn't see this in the spec

**bridge-bot** 18:29
<trent_vanepps> i like this NFT claim lobby
[attachment: file_13.jpg]

**bridge-bot** 18:29
<trent_vanepps> > <trent_vanepps>  awesome work! (re @nicoserranop: I got the double signing working in the frontend :D we just need to past the review and it would be merged and available at https://ceremony.ethereum.org/

I opened a PR in the sequencer code with a couple of functions I used to:

1. get potPubkeys
2. subgroup checks after contribution

Could you take a look https://github.com/ethereum/kzg-ceremony-sequencer/pull/116 ? :))

**joey_02** 19:27
When can we start contributing to the ceremony?

**bridge-bot** 19:46
<trent_vanepps> > <trent_vanepps>  we have a second audit starting next week, and then fixes after that. hope to launch before the end of the year (re @kzg_ceremony_bot: <KrabbyPatty> When can we start contributing to the ceremony?)

**joey_02** 19:47
Thank you!


### 2022-11-02

**wackerow** 00:27
Hey <@420951281910284289> and others <@992497067878518875> <@405860945018093609> <@667218411440308235> <@786217377447804988>!
<@293496799854067712> and I synced up today to scope out our plans for the KZG front end.

Wanted to reach out to make sure we're aligned between what we had in mind and what/how you wanted to see us contribute. Had a few questions: 

- What is the canonical repo going to be, and how should we go about changes? -- Should we be placing PRs against the `zkparty/trusted-setup-frontend` repo, `main` branch? Who has permissions to merge on that repo?

- Should we sync up with the other devs on the repo? (cc: <@992497067878518875>?) What are the remaining plans on this side, and how do we prevent stepping on each others toes?

- Do we need the intl setup to be first focus, or are you okay with us addressing some of the other issues before tackling expansion of the intl setup? -- ie, copy updates to provide easy-to-understand instructions for users, mobile responsiveness?

- Was there mention of an audit? If so, when is that and is there anything we should be aware of that needs addressing first related to this?

We put together a Notion board to try and organize the work Pablo and I foresee here <https://www.notion.so/efdn/Launch-KZG-Ceremony-site-1ea0ebfc142e4cb4977443781eeeb057> (can DM with access issues) Please feel free to provide feedback on this and we can get going on things 🔥

**chiali** 00:49
Thank you for the notion page, its well made.
I will rely on <@992497067878518875> and <@405860945018093609> <@667218411440308235> to respond 🙂

**nicoserranop** 04:44
Hey <@397809066115727383> ! 

1. Canonical repo: the `zkparty/trusted-setup-frontend` is the official frontend implementation. PRs to it would do. Geoff and I have permissions to merge

2. We are publishing pending TODOs here: https://github.com/zkparty/trusted-setup-frontend/issues. We could use the assignation feature so we don't step on each other work. It would be great to publish some of the notion page comments in the Issues section depending on priority.

3. Audit should start on Nov 7 (next week). In the frontend we have all the main logic and crypto code ready. Most of the issues are design related. And the IPFS deploy issue that we are currently working on.


Nice Notion page 😱😃 . I put some comments but it would be great to have a quick video call to organize. <@420951281910284289> <@405860945018093609> <@786217377447804988> should definitely be there 😊

**wackerow** 04:47
Awesome, I will check out that issue board. I'm down for a quick sync call to make sure we have a solid game plan.

**wackerow** 21:13
<@550420431744794624> cc'ing you here too... I'm wondering if we could set up a quick sync meeting. Anyone free tomorrow to touch base on a call (re: KZG front end)?

**bridge-bot** 21:34
<nicoserranop> > <nicoserranop>  Yes! I'm in 😊. What time is it best for you? I'm in GMT-5 (re @kzg_ceremony_bot: <wackerow> [reply]: @Carl cc'ing you here too... I'm wondering if we could set up a quick sync meeting. Anyone free tomorrow to touch base on a call (re: KZG front end)?)

**glamperd** 23:32
Would <t:1667516415> suit?

**wackerow** 23:59
4pm what timezone?


### 2022-11-03

**.paulharris** 00:00
guessing you mean 9am what timezone...

**glamperd** 00:02
It shows the time in your local time zone, at least in Discord.

**.paulharris** 00:02
oh nice

**.paulharris** 00:02
that explains why we saw dift times 😄

**carlbeek** 00:51
definitely keen to sync on such a call. i’ll probably be on a train at the proposed time, so a little distracted. an hour later and i’ll be in a fixed location.

**bridge-bot** 14:19
<Marcin> <@992497067878518875> just deployed double-signing sequencer and tested with the frontend. Seems to work, but there's one thing to note: you can include BLS signatures for GH contributions as well (it seems it only works with ETH now). Unless you do that already and we have a bug?

**wackerow** 15:12
Ah, didn't realize this was localized time... Yeah, that time works for me, but also one hour later would work if that is better for <@550420431744794624>

**bridge-bot** 15:21
<nicoserranop> > <nicoserranop>  We are not sending the BLS signatures inside the contribution JSON file? (re @Marcin: <@992497067878518875> just deployed double-signing sequencer and tested with the frontend. Seems to work, but there's one thing to note: you can include BLS signatures for GH contributions as well (it seems it only works with ETH now). Unless you do that already and we have a bug?)

**carlbeek** 15:28
wait, i had my timezones confused, let’s not move it back.

**bridge-bot** 15:39
<Marcin> > <Marcin>  looking at the bottom of this https://kzg-ceremony-sequencer-dev.fly.dev/info/current_state , they're only present for ETH contributions. So either the frontend doesn't send them, or the sequencer rejects them. Can you double check they are included? (re @nicoserranop: We are not sending the BLS signatures inside the contribution JSON file?)

**bridge-bot** 15:56
<nicoserranop> Sorry my bad in the frontend x_x I found the bug and I fixed it. I'm pushing the changes now

**bridge-bot** 16:12
<nicoserranop> I want to update the initialContribution.json in the specs to include the blsSignature attribute but I dont know what to put in the value:

1. Should it be random?

2. Could I leave it blank?

3. Do I need to calculate it from the entropy? If so, how I get the entropy from the initial contribution?
[attachment: file_14.jpg]

**bridge-bot** 16:13
<nicoserranop> I want to update the initialContribution.json in the specs to include the blsSignature attribute but I dont know what to put in the value:

1. Should it be random?

2. Could I leave it blank?

3. Do I need to calculate it from the entropy? If so, how I get the entropy from the initial contribution? The initialTranscript.json leaves the blsSignatures as [ " " ]
[attachment: file_14.jpg]

**bridge-bot** 16:14
<nicoserranop> I want to update the initialContribution.json in the specs to include the blsSignature attribute but I dont know what to put in the value:

1. Should it be random?

2. Could I leave it blank?

3. Do I need to calculate it from the entropy? If so, how I get the entropy from the initial contribution? 

The initialTranscript.json leaves the blsSignatures as [ " " ]
[attachment: file_14.jpg]

**pepesza.eth** 16:15
getting "Contribution is not available" when running latest version

**bridge-bot** 16:17
<nicoserranop> > <nicoserranop>  Is it a red error text or a console log error? Could you send me a screenshot? 😊 (re @kzg_ceremony_bot: <pepesza> [reply]: getting "Contribution is not available" when running latest version)

**pepesza.eth** 16:18
[attachment: unknown.png]

**pepesza.eth** 16:19
Oh, nicoserrranop - this is about chotto client. Not sure if this is obvious via the bridge

**bridge-bot** 16:20
<CarlBeek> > <CarlBeek>  the idea here was to leave out the signature fields in a contribution.json and leave them for the participant software to populate (re @nicoserranop: I want to update the initialContribution.json in the specs to include the blsSignature attribute but I dont know what to put in the value:

1. Should it be random?

2. Could I leave it blank?

3. Do I need to calculate it from the entropy? If so, how I get the entropy from the initial contribution? 

The initialTranscript.json leaves the blsSignatures as [ " " ])

**bridge-bot** 16:22
<nicoserranop> > <nicoserranop>  I'm not familiar with it but it maybe related on how long you are taking between gathering entropy and calling the try_contribute the first time. 


To test it, try to increase the lobby frequency interval do you have more time between the 2 stages.


That is my two cents 😊 (re @kzg_ceremony_bot: <pepesza> Oh, nicoserrranop - this is about chotto client. Not sure if this is obvious via the bridge)

**bridge-bot** 16:25
<nicoserranop> > <nicoserranop>  Okay! So we don't include it in the initialContribution.json? 


In the contirbutionSchema.json we have bls_signature but we are using blsSignature and camel case in all other attributes. That change would be fine right? (re @CarlBeek: the idea here was to leave out the signature fields in a contribution.json and leave them for the participant software to populate)

**stefanbratanov** 16:28
hmm, which sequencer are you using?

**wackerow** 16:31
<@550420431744794624> <@992497067878518875> <@405860945018093609> <@293496799854067712> <@667218411440308235> <@786217377447804988>, Confirming we're down to meet at the time shown above (2300 UTC, 1600 PDT, midnight Berlin time) Not sure best way to set up the meeting here... perhaps if people DM me their calendar emails I can send out an invite

**bridge-bot** 16:33
<CarlBeek> > <CarlBeek>  that’s a bug, it should be camelCase (re @nicoserranop: Okay! So we don't include it in the initialContribution.json? 


In the contirbutionSchema.json we have bls_signature but we are using blsSignature and camel case in all other attributes. That change would be fine right?)

**bridge-bot** 16:33
<CarlBeek> > <CarlBeek>  ack ack (re @kzg_ceremony_bot: <wackerow> [reply]: @Carl @nicoserranop @glamperd @pablop @tkmct @Chiali, Confirming we're down to meet at the time shown above (2300 UTC, 1600 PDT, midnight Berlin time) Not sure best way to set up the meeting here... perhaps if people DM me their calendar emails I can send out an invite)

**pepesza.eth** 16:38
one from README - https://kzg-ceremony-sequencer-dev.fly.dev/

**stefanbratanov** 16:40
hmm try restart to reauthenticate with a new session id, but good point. I will make the process fail if this error occurs.

**bridge-bot** 18:16
<Recmo> > <Recmo>  Just to confirm: Yes we need a HTTPS proxy because the sequencer does not support TLS, and we do want to use HTTPS. Adding TLS support to the API server is generally not a good practice because it moves the TLS certificate private key in-process. Plus you usually want a proxy for other reasons like DDOS protection. (re @kzg_ceremony_bot: <parithosh> [reply]: You'd also use Nginx for SSL termination, so you'd need it to provide HTTPS connections to the sequencer. Additionally you can set a 301 redirect if someone tries to use HTTP, you can then redirect them to use HTTPS.)

**bridge-bot** 18:23
<Recmo> I've gone through the open PRs and updated the fly.io dpeloyment. We now have the latest master with all PRs merged deployed.

**bridge-bot** 18:31
<Recmo> I'm now going through the open issues. @kevaundray are #68 and #92 still open issues?

**bridge-bot** 18:35
<kevaundray> > <kevaundray>  I'll close 68 as I have not been able to reproduce. 92 is still an issue, though the line number has changed and TODO has been added. (re @Recmo: I'm now going through the open issues. @kevaundray are #68 and #92 still open issues?)

**bridge-bot** 18:51
<Recmo> Ah, ok. Now I understand #92, I'll open a PR.

**nicoserranop** 23:01
https://meet.google.com/arf-amas-kpn


### 2022-11-04

**stefanbratanov** 18:30
Hi, next time there is a meeting and if there is interest, I can also demo the CLI client implementation I have been working on.

**bridge-bot** 21:47
<Recmo> We are currently not verifying the transcript file on load. In fact, we don't have functionality to verify transcripts (as opposed to contributions). Is this desirable? (I started something here: https://github.com/ethereum/kzg-ceremony-sequencer/pull/120)

**bridge-bot** 21:48
<Recmo> Other than that I don't see any open issues, what are the next steps for the ceremony?

**bridge-bot** 21:50
<kevaundray> > <kevaundray>  If you can guarantee that the state of the transcript on each load, even after crashing is  correct, then I think its okay, though not desirable (re @Recmo: We are currently not verifying the transcript file on load. In fact, we don't have functionality to verify transcripts (as opposed to contributions). Is this desirable? (I started something here: https://github.com/ethereum/kzg-ceremony-sequencer/pull/120))

**bridge-bot** 21:53
<Recmo> The process should not corrupt the transcript file, even on crash. So in that sense this would be a no-op.

**bridge-bot** 21:54
<Recmo> This is more in the category of defense-in-depth, adding extra checks to detect any potential problems early.

**bridge-bot** 21:55
<Recmo> But my earlier PR along those lines was reverted, so now I'm checking beforehand.

**bridge-bot** 21:58
<kevaundray> > <kevaundray>  I like the PR, the downside is that if the sequencer goes down, then they may take a bit of time to get back up since they'll be checking the entire transcript (re @Recmo: But my earlier PR along those lines was reverted, so now I'm checking beforehand.)

**bridge-bot** 21:59
<kevaundray> I think you can probably skip signature checks and then just prune invalid signatures when the ceremony ends

**bridge-bot** 22:00
<Recmo> Good point, this can take quite a bit longer than verifying a contribution.

**bridge-bot** 22:02
<Recmo> Right now the thing that bothers me is that `participant_ids` and `participant_ecdsa_signatures` and all the contribution `witness`es can have differnt lengths after a corrupt file is loaded. I have no idea how the sequencer will handle that.

**bridge-bot** 22:02
<Recmo> I can focus on just fixing that, and leave the cryptographic verification for later

**bridge-bot** 22:07
<kevaundray> > <kevaundray>  I don't think there is a way to heal this automatically, because removing participants could be seen as censoring (re @Recmo: Right now the thing that bothers me is that participant_ids and participant_ecdsa_signatures and all the contribution `witness`es can have differnt lengths after a corrupt file is loaded. I have no idea how the sequencer will handle that.)

**bridge-bot** 22:08
<Recmo> There's no way to fix that kind of corruption automatically. The idea would be that it refuses to start untill someone manually fixes it.

**bridge-bot** 22:09
<kevaundray> > <kevaundray>  I wonder if the sequencer should back-up the file periodically somewhere on IPFS, or have clients do this for their own transcript 🤷‍♂️ (re @Recmo: Right now the thing that bothers me is that participant_ids and participant_ecdsa_signatures and all the contribution `witness`es can have differnt lengths after a corrupt file is loaded. I have no idea how the sequencer will handle that.)

**bridge-bot** 22:09
<Recmo> The alternative/current behaviour is to proceed with a corrupt transcript and do something undefined with it (like, crash at some point later or worse, accept contributions as if everything is fine but not produce a valid transcript)

**bridge-bot** 22:10
<Recmo> I would suggest regular backups of the transcript file. Daily at a minimum. We can even have the sequencer create `transcript-2022-11-04.bak.json`  backup files.

**bridge-bot** 22:12
<kevaundray> > <kevaundray>  Yeah, the lower the interval, the less contributions that get thrown away in the worse case, where you need to just start from a backup (re @Recmo: I would suggest regular backups of the transcript file. Daily at a minimum. We can even have the sequencer create transcript-2022-11-04.bak.json  backup files.)


### 2022-11-07

**trent_vanepps** 16:41
hey all! the Sigma Prime audit of the Sequencer and front end is starting this week

<@427491045308235776> / <@456226577798135808> / others - what's a good commit to reference for the Sequencer?

similarly to <@992497067878518875> for the front end

🙏  thanks in advance!

**kevaundray** 16:46
Depends on whether PR 120 should be a part of it, so CC <@456226577798135808>

**kevaundray** 16:47
I can put away a few hours in the afternoon, if you need reviewers for it on hand

**bridge-bot** 18:57
<nicoserranop> > <nicoserranop>  In the frontend I feel the main branch until now (https://github.com/zkparty/trusted-setup-frontend/tree/8e5d655138fa94bb101aba0551d3717e57dae689) is a good reference.

The biggest changed pending is moving the entropy collection before the signing page. I will finish it today, should we wait until it is finish? (re @kzg_ceremony_bot: <Trent> hey all! the Sigma Prime audit of the Sequencer and front end is starting this week

<@427491045308235776> / @Remco / others - what's a good commit to reference for the Sequencer?

similarly to @nicoserranop for the front end

🙏  thanks in advance!)

**wackerow** 20:14
<@550420431744794624> Were you able to look over the FAQ markdown?

**bridge-bot** 21:55
<nicoserranop> > <nicoserranop>  Entropy input before signing completed! 🥳 This is the best reference for the audit: 

https://github.com/zkparty/trusted-setup-frontend/commit/3c63445160dff6c73bfafe83cc95bc5f5356aced

@trent_vanepps (re @nicoserranop: In the frontend I feel the main branch until now (https://github.com/zkparty/trusted-setup-frontend/tree/8e5d655138fa94bb101aba0551d3717e57dae689) is a good reference.

The biggest changed pending is moving the entropy collection before the signing page. I will finish it today, should we wait until it is finish?)

**bridge-bot** 21:55
<trent_vanepps> > <trent_vanepps>  thanks! forwarding to the audit team now (re @nicoserranop: Entropy input before signing completed! 🥳 This is the best reference for the audit: 

https://github.com/zkparty/trusted-setup-frontend/commit/3c63445160dff6c73bfafe83cc95bc5f5356aced

@trent_vanepps)


### 2022-11-08

**_pablop** 13:50
Hey guys, is there any reason why we are using the OIDC provider in the siwe flow? why can’t we just use the direct auth flow in our case?

- The UX problem I see when using the OIDC approach is that we will need to force the user to connect his wallet again to do the contribution. And we will need to verify that he is using the same wallet. Is this flow something that we have already decided to follow?
- If we use a direct auth flow with our backend (https://kzg-ceremony-sequencer-dev.fly.dev) we could have more control and we could request the user to connect just once

**bridge-bot** 13:54
<CarlBeek> combining them would definitely smooth out the flow & makes a lot of sense from a UX perspective. the major down side is forcing participant implementations to keep the entropy around longer (although the primary website already does that) & of course needing to implement that in the sequencer now that it is already in audit.

**_pablop** 14:13
Got it, thanks.

So, given that we need to connect the user again to do the contribution, I think we should implement the same web3modal that the OIDC provider is using (which is https://github.com/spruceid/siwe-web3modal) in order to give the user the possibility to connect to the same wallet he used before. Right now we are just allowing them to connect to MM in this step

**_pablop** 14:15
if that is correct then I could try to tackle that

**_pablop** 14:25
left a comment on <https://github.com/zkparty/trusted-setup-frontend/issues/54> about this

**wackerow** 19:43
<https://github.com/zkparty/trusted-setup-frontend/pull/64> FAQ Page... cc: <@550420431744794624> let me know if you want/need a hand with reviewing and updating the copy here... the PR is in draft mode until we finalize the copy.


### 2022-11-09

**wackerow** 00:07
<@992497067878518875> <@550420431744794624> Is the existing `pages/record.tsx`  page the one we plan to use for the "View your contribution" page discussed? Perhaps you could point me to the Figma if you have one available

**nicoserranop** 00:45
Yes! The Figma design is here https://www.figma.com/file/PxzmldIzJ6hLkNZxWnXtnH?node-id=1474:399212#296725392

It is linked in one of the repo issues 😊

**wackerow** 01:17
Ok, I can't assign myself on GitHub, but I can work on this <https://github.com/zkparty/trusted-setup-frontend/issues/56>

**stefanbratanov** 15:01
hi, I am testing an ecdsa signing in my implementation versus the latest version of the sequencer and getting 
```
Failed to deserialize the JSON body into the target type: unknown field `ecdsaSignature`, expected `contributions` or `ecdsa_signature` at line 1 column 6258317
```
I suppose the sequencer should be changed to expect camelCase to align with the contribution schema?

**carlbeek** 15:46
<@397809066115727383>, here is the extracted text for translation. https://gist.github.com/CarlBeek/c8fe005dc59621f25130dc747f260651 I'd appreciate you running your eyes over it if you have the time

**wackerow** 15:46
Great, thanks! Will take a look today

**bridge-bot** 15:47
<CarlBeek> Great, thanks!

**mariusvanderwijden** 15:53
> Your the Sequencer has chosen you to contribute next.

**kevaundray** 16:43
Did a quick skim of the document, some nits you might want to consider:

> "p1": "Success! Your contribution has been permanently fused with the others in this Summoning Ceremony.",
> "p1": "The Ceremony requires three random inputs from each Contributor.",

Should "summoning ceremony" and "Contributor" be lower case?

>  "p1": "Your the Sequencer has chosen you to contribute next.",

Suggestion: The Sequencer has chosen you to contribute next."

> "p1": "This signature binds  your entropy contribution to your Ethereum address, this allows you and others to verify it was indeed you that made this contribution."

Suggestion: This signature binds your entropy contribution to your Ethereum address. This allows others to verify it was you that made this contribution.

(Super nit 😅 : there is two spaces between the words "binds" and "your")

I removed the "you and others" part as it flowed a bit better.

>  "p2": "<Bold>Secret:</Bold> Enter a secret in text form, with random characters added. A hope for the future, or the name of someone dear.",

Suggestion: Type a secret with random characters added. A hope for the future, or the name of someone dear.
Suggestion : Type a random secret.

> "i1": "Search Eth address, GitHub handle..."

Suggestion: Search Ethereum address, Github handle...

(Seems we use Ethereum everywhere else 🤷‍♂️ )

> "p2": "It does not send any funds or permit any contracts. This method also allows us to deliver a POAP after the Ceremony.",

The first part reads a bit awkwardly for me. Can we use the proper noun instead of It here?

>  "p1": "This Trusted Setup is a multi-party ceremony designed to generate a secure SRS (structured reference string) to be used in the proto-danksharding protocol. OK, let’s slow down and talk about those terms in more detail.",

Suggestion: "to be used" -> that will be used

**kevaundray** 16:43
>  "p2": "Proto-danksharding (aka EIP-4844) is a planned change to the Ethereum protocol which allows transaction data from rollups (Layer 2s) to be succinctly represented on the Layer 1 (mainnet). The benefits are lower transaction fees on the L2, greater scalability and more accessibility to more people!",

Suggestion: "the Layer 1" -> Layer 1
Suggestion: "the L2" -> L2

>  "p3": "The Trusted Setup is a preparatory step required for certain cryptographic schemes such as the KZG polynomial commitment scheme to be used in proto-danksharding. In our case, the trust assumption is that one contributor needs to successfully conceal their secret for the result to be secure.",

In my head, when I read conceal, it just implies that they should not share it with anyone else. This does imply security, it might be informative to also add that they should discard it too.

>  "p4": "It’s a multi-party ceremony: Contributors each create a secret and run a computation to mix it with previous contributions and generate a result that can be made public and passed to the next contributor. We need to guard against attempts to control the ceremony, so you’ll need an Ethereum or GitHub account with an established history."

Suggestion: It's a multi-party computation: Each contributor creates a secret. They then run a computation to mix their secret with previous contributions, to generate a result that can be made public and passed to the next contributor. To guard against attempts to control the ceremony, you will need to provide an Ethereum or GitHub account with an established history.

>  "copyRight": "Build by Privacy & Scaling Explorations (PSE). 2022",

Suggestion: Build -> Built

(copyRight should be "copyright", no?)

> "p1": "Kindly stay online while you wait for your turn to contribute."

Suggestion: Kindly stay online and wait for your turn to contribute.

**kevaundray** 16:45
Suggestions are based on what flowed better in my head, so might be wrong 😅

**bridge-bot** 16:52
<CarlBeek> Thanks for the feedback, Kev will review and merge 🙏

**bridge-bot** 17:03
<CarlBeek> Ended up adopting almost all of your suggestions. 👍

**samajammin** 19:01
Curios to hear people's thoughts on mobile support & how important folks think that is for the initial release of the frontend.

**samajammin** 19:01
I put my thoughts here: https://github.com/zkparty/trusted-setup-frontend/issues/58#issuecomment-1309222976

**samajammin** 19:05
============

**samajammin** 19:06
Heya folks! Catching up on this project (was OOO last week)... 🙂

**samajammin** 19:06
So <@397809066115727383> is the source of truth for tracking work on GH? https://github.com/zkparty/trusted-setup-frontend/issues

**samajammin** 19:07
I'd like to understand what our team is planning to execute on. I don't see you or <@293496799854067712> assigned to any issues...? 🧐

**samajammin** 19:08
Appears that <@992497067878518875> already implemented i18n? So perhaps our team isn't needed for as much work as <@420951281910284289> initially indicated to us?

**wackerow** 19:12
I'm unable to assign myself on this repo, but I've been working on issues #58, #56, #55 (<@992497067878518875> if you wouldn't mind assigning me to these 🙏 )

**wackerow** 19:16
If we decide to not support mobile, then the existing PRs may be enough

**_pablop** 20:42
Besides the minimal improvements on the i18n setup (<https://github.com/zkparty/trusted-setup-frontend/pull/65>) that I did recently I don't see anything else where I can help out right now. Ofc I'm open to help out on anything that Nico or the guys might need

**nicoserranop** 22:04
Sorry! Yes I will assign you now 🙂

**bridge-bot** 23:10
<nicoserranop> > <nicoserranop>  Paul and Pablo have help us a lot these days! 🥳 they built the record / view my contribution page, adapted the web app mobile for mobile (landing, record, etc), maintain the OIDC modal in double signing, built the FAQ page and fix some frontend issues.

The record page and FAQ page are currently pending (if I am not wrong). I believe that the translation phase should start right after we have the FAQs (re @kzg_ceremony_bot: <Sam Richards (samajammin)> Appears that <@992497067878518875> already implemented i18n? So perhaps our team isn't needed for as much work as <@420951281910284289> initially indicated to us?)

**wackerow** 23:22
Does this gist file represent the latest? It doesn't appear to match with the `main` branch in the front end repo

**bridge-bot** 23:24
<nicoserranop> > <nicoserranop>  Yes I think the gist should be the latest. There is a pending PR that after content review would be merge to main https://github.com/zkparty/trusted-setup-frontend/pull/64 (re @kzg_ceremony_bot: <wackerow> [reply]: Does this gist file represent the latest? It doesn't appear to match with the `main` branch in the front end repo)


### 2022-11-10

**bridge-bot** 17:29
<nicoserranop> Guys! I have a problem with double signing:

1. User logs in to the sequencer using SIWE (it lets him use WalletConnect (with different wallets including Metamask if installed as an extension), Portis, Torus, Fortmatic and Coinbase Wallet).

2. User has to EIP-712 sign his potPubkeys with the same wallet as the one used to sign in. The problem here is that so far the only wallet that supports EIP-712 (eth_signTypedData_v4) is Metamask and Portis. Fortmatic and Exodus in WalletConnect are discarded. I am trying to make it work with Torus and Coinbase.



Solutions:

1. I was thinking that there might be a way to build the EIP-712 message and sign it using eth_sign which is a bit more generic and would have broader support from non-Metamask wallets. Do you think it is a good idea?

2. <@293496799854067712> suggested to put a message stating: "The following wallets are supported because they have the EIP-712 signature feature" right before the SIWE to the sequencer. That way users would know what to use.

3. Could we allow participants to upload their contribution without EIP-712? Just like we are doing with the Github contributions?


*MEGA UPDATE: I got it working except with some WalletConnect desktop wallets. Fortmatic, Portis, Torus, Coinbase, Metamask and WalletConnect QR scanned*

**wackerow** 18:30
<@550420431744794624> Just wanted to circle back on the front end copy... Can you confirm the link you posted above is the latest correct copy? (it doesn't seem to match the latest in the codebase)

And also there is a PR up <https://github.com/zkparty/trusted-setup-frontend/pull/64> for the FAQ but at least one answer is missing, and there are a couple placeholders that would still need to be filled in. 

Want to try and move this along for the sake of getting the translations going, so let me know about the first and let me know if I can help for the second. 🙂

**bridge-bot** 19:31
<Marcin> > <Marcin>  The signatures are specified as optional, so it's totally fine for a frontend to not include when it has such need. Given the goal of this is to be as democratic as possible, I'd allow contributing without signature. (re @nicoserranop: Guys! I have a problem with double signing:

1. User logs in to the sequencer using SIWE (it lets him use WalletConnect (with different wallets including Metamask if installed as an extension), Portis, Torus, Fortmatic and Coinbase Wallet).

2. User has to EIP-712 sign his potPubkeys with the same wallet as the one used to sign in. The problem here is that so far the only wallet that supports EIP-712 (eth_signTypedData_v4) is Metamask and Portis. Fortmatic and Exodus in WalletConnect are discarded. I am trying to make it work with Torus and Coinbase.



Solutions:

1. I was thinking that there might be a way to build the EIP-712 message and sign it using eth_sign which is a bit more generic and would have broader support from non-Metamask wallets. Do you think it is a good idea?

2. <@293496799854067712> suggested to put a message stating: "The following wallets are supported because they have the EIP-712 signature feature" right before the SIWE to the sequencer. That way users would know what to use.

3. Could we allow participants to upload their contribution without EIP-712? Just like we are doing with the Github contributions?


What are your thoughts?)


### 2022-11-15

**pepesza.eth** 14:39
Question about lobby and "TryContributeError::AnotherContributionInProgress". The idea is to retry until sequencer allows you to participate? Or is lobby a form of managed queue?

**bridge-bot** 17:18
<CarlBeek> the lobby is not a queue, you are correct that you need to keep trying & pinging

**pepesza.eth** 18:23
Trying to use chotto (java client) and erlang client I'm writing. Both get AnotherContributionInProgress answer from https://kzg-ceremony-sequencer-dev.fly.dev/. All while lobby size is 0 or 1. Is sequencer stuck by any chance?

**kevaundray** 18:45
I'm testing it now via the website and it is currently saying that there is another contribution in progress

**bridge-bot** 18:45
<trent_vanepps> > <trent_vanepps>  i have this too (re @kzg_ceremony_bot: <Kev> [reply]: I'm testing it now via the website and it is currently saying that there is another contribution in progress)

**kevaundray** 18:46
<@334704997122179072> or <@456226577798135808> do you have access to the logs?

**wackerow** 21:01
<@550420431744794624> <https://github.com/zkparty/trusted-setup-frontend/pull/64> Just updated the FAQ PR using the tags that will enable it to work with translations. If you'd like to update this PR directly with any copy changes you're looking to make, just follow the format in the `pages/faq.tsx` file. Otherwise you can just send me the raw and I can update it.

**wackerow** 21:03
<@992497067878518875> In the meantime, <@293496799854067712> is going to put up a PR that adds a simple `yarn extract` script that can be used again once the FAQ content and everything else is finalized. From there we'll have an English JSON file we can send off for translations.

**_pablop** 21:12
Here is the PR <https://github.com/zkparty/trusted-setup-frontend/pull/74>

**wackerow** 21:17
Also <@992497067878518875>, getting errors related to `node-polyfill-webpack-plugin` when loading up the `main` branch, looks like this may be related to some recent changes?

**nicoserranop** 21:23
Yes! <@293496799854067712> told me about it. It is related to a new webpack configuration I setup for the wallet providers. Could you try deleting the `node_modules` and running `npm install` again?

**_pablop** 21:23
Just tested that but it didn't work 🤔

**nicoserranop** 21:33
Fix it 😊 ! (sorry I am working with Windows/WSL and didn't catch that bug). Could you pull a new change from main and try again? <@293496799854067712> <@397809066115727383>

**wackerow** 21:43
That worked! Thanks

**bridge-bot** 22:33
<nicoserranop> Hey! quick question: the `oidc.signinwithethereum.org` server is out of our control right? We need to add an error message when user tries to login in without being in the Ethereum Mainnet. I know where is it but we might need to contact the repo owners (spruceid).

Meanwhile, I could add a "check you are in the Ethereum Mainnet network" in our frontend.

**bridge-bot** 22:47
<trent_vanepps> > <trent_vanepps>  i can connect you with them - is there a specific reason it needs to be Ethereum mainnet? as in, it's just a keypair, doesn't matter the network (re @nicoserranop: Hey! quick question: the oidc.signinwithethereum.org server is out of our control right? We need to add an error message when user tries to login in without being in the Ethereum Mainnet. I know where is it but we might need to contact the repo owners (spruceid).

Meanwhile, I could add a "check you are in the Ethereum Mainnet network" in our frontend.)

**bridge-bot** 22:51
<nicoserranop> > <nicoserranop>  If a participant tries to signing using a no-Ethereum network, there is a console log error regarding ENS support. It is just a silly error handler thing.

I would create an issue in their repository specifying everything. Could you contact them and send the issue link? 😊

Thanks a lot! (re @trent_vanepps: i can connect you with them - is there a specific reason it needs to be Ethereum mainnet? as in, it's just a keypair, doesn't matter the network)

**bridge-bot** 22:51
<trent_vanepps> > <trent_vanepps>  gotcha, the issue is on their end you mean - yep, i can forward once you have the issue created (re @nicoserranop: If a participant tries to signing using a no-Ethereum network, there is a console log error regarding ENS support. It is just a silly error handler thing.

I would create an issue in their repository specifying everything. Could you contact them and send the issue link? 😊

Thanks a lot!)


### 2022-11-16

**nicoserranop** 06:05
Good news!  🥳  Thanks to <@405860945018093609> we have a functioning web version of the frontend in IPFS: https://ceremony-ipfs.efprivacyscaling.org/ . It shows people the IPFS content hash but it is only accesible via a custom headers IPFS gateway. We would have a tutorial in the repo of how to set up the gateway (just edit the conf file using `ipfs config edit`).

The actual IPFS version is a bit outdated. We will need to rebuild it using the current state of the main branch

**bridge-bot** 09:51
<CarlBeek> > <CarlBeek>  fantastic! (re @kzg_ceremony_bot: <wackerow> <@550420431744794624> <https://github.com/zkparty/trusted-setup-frontend/pull/64> Just updated the FAQ PR using the tags that will enable it to work with translations. If you'd like to update this PR directly with any copy changes you're looking to make, just follow the format in the `pages/faq.tsx` file. Otherwise you can just send me the raw and I can update it.)

**bridge-bot** 09:52
<CarlBeek> @nicoserranop, do we have custom text for the sequencer errors yet? because that is something that should be translated.

**bridge-bot** 09:53
<CarlBeek> > <CarlBeek>  That's awesome! this is a very imporntant component of this whole thing. Well done @glamperd! (re @kzg_ceremony_bot: <nicoserranop> Good news!  🥳  Thanks to @glamperd we have a functioning web version of the frontend in IPFS: https://ceremony-ipfs.efprivacyscaling.org/ . It shows people the IPFS content hash but it is only accesible via a custom headers IPFS gateway. We would have a tutorial in the repo of how to set up the gateway (just edit the conf file using `ipfs config edit`).

The actual IPFS version is a bit outdated. We will need to rebuild it using the current state of the main branch)

**bridge-bot** 17:08
<trent_vanepps> > <trent_vanepps>  great work geoff!! (re @kzg_ceremony_bot: <nicoserranop> Good news!  🥳  Thanks to @glamperd we have a functioning web version of the frontend in IPFS: https://ceremony-ipfs.efprivacyscaling.org/ . It shows people the IPFS content hash but it is only accesible via a custom headers IPFS gateway. We would have a tutorial in the repo of how to set up the gateway (just edit the conf file using `ipfs config edit`).

The actual IPFS version is a bit outdated. We will need to rebuild it using the current state of the main branch)

**bridge-bot** 18:09
<nicoserranop> > <nicoserranop>  Yes! it is done and published in the main branch :) (re @CarlBeek: @nicoserranop, do we have custom text for the sequencer errors yet? because that is something that should be translated.)

**bridge-bot** 18:12
<CarlBeek> fantastic!


### 2022-11-17

**stefanbratanov** 09:52
Hi, I raised a small PR on the sequencer to make the `ecdsa_signature` camelCase in order to align with the schema. Let me know if it makes sense. https://github.com/ethereum/kzg-ceremony-sequencer/pull/127

**bridge-bot** 11:10
<kevaundray> > <kevaundray>  Looks good to me 👍 (re @kzg_ceremony_bot: <Stefan Bratanov> Hi, I raised a small PR on the sequencer to make the `ecdsa_signature` camelCase in order to align with the schema. Let me know if it makes sense. https://github.com/ethereum/kzg-ceremony-sequencer/pull/127)

**bridge-bot** 19:00
<dcbuild3r> @trent_vanepps @CarlBeek what is the current status of the ceremony? Anything we can help with? I have some free time on my hands

**bridge-bot** 19:02
<trent_vanepps> > <trent_vanepps>  finishing the audit this week then incorporating suggestions, finalizing copy, working on translations, front end bugs/tweaks

not sure what is left that isn't being covered? (re @dcbuild3r: @trent_vanepps @CarlBeek what is the current status of the ceremony? Anything we can help with? I have some free time on my hands)

**bridge-bot** 19:06
<dcbuild3r> > <dcbuild3r>  ok, sounds like not much I can help with. work with our front end for the ceremony has been halted for now because front end engineers got swamped and was low priority. Happy to contribute to other alternative front ends if there are though (re @trent_vanepps: finishing the audit this week then incorporating suggestions, finalizing copy, working on translations, front end bugs/tweaks

not sure what is left that isn't being covered?)


### 2022-11-18

**trent_vanepps** 15:05
track another trusted setups marketing/ awareness building process / parameters

https://twitter.com/namadanetwork/status/1593292880378052609?s=20&t=ZxbGKydOL06Ox2dJj0TmIg

**trent_vanepps** 19:09
what is this error on the site? i feel like this isn't something that should be presented to users as there is nothing actionable. during the "waiting for sequencer step

> Your call to the sequencer came too early. Remember that there is a specific time interval between calls

futher - during this step the `view contributions` button is presented, but would take participants out of the contribution flow when they click on it

**trent_vanepps** 20:44
<@992497067878518875> <@405860945018093609> should we get ceremony.ethereum.eth now that we've got the IPFS working?

**bridge-bot** 20:48
<nicoserranop> > <nicoserranop>  1. You are right, the call to the sequencer is done automatically. When/how you got this error? I will try to replicate it

2. The view contributions button is not done yet. I am finishing up the modals to show the details today. The view contributions button takes you out of the flow but it should only appear on the home page and on the completed contribution page (re @kzg_ceremony_bot: <Trent> what is this error on the site? i feel like this isn't something that should be presented to users as there is nothing actionable. during the "waiting for sequencer step

> Your call to the sequencer came too early. Remember that there is a specific time interval between calls

futher - during this step the `view contributions` button is presented, but would take participants out of the contribution flow when they click on it)

**bridge-bot** 20:49
<trent_vanepps> > <trent_vanepps>  1. the error appears when just going through regularly, i didn't do anything special
2. ok, great! didn't realize that part was still being modified (re @nicoserranop: 1. You are right, the call to the sequencer is done automatically. When/how you got this error? I will try to replicate it

2. The view contributions button is not done yet. I am finishing up the modals to show the details today. The view contributions button takes you out of the flow but it should only appear on the home page and on the completed contribution page)

**bridge-bot** 20:53
<nicoserranop> > <nicoserranop>  @glamperd suggested to have the IPFS frontend in a "public" known infrastructure (Pinata) instead of  in our domain because any private config or server in the loop could be seen as an opportunity to distort the content.

The IPFS hash would allow any user to pin the content and use the frontend without any custom configuration. The HTTP headers issue was completely removed (re @kzg_ceremony_bot: <Trent> <@992497067878518875> @glamperd should we get ceremony.ethereum.eth now that we've got the IPFS working?)

**bridge-bot** 20:53
<nicoserranop> > <nicoserranop>  1. I will check it out
2. give me a couple of hours and I will merge the view contribution with the real data (re @trent_vanepps: 1. the error appears when just going through regularly, i didn't do anything special
2. ok, great! didn't realize that part was still being modified)

**bridge-bot** 20:56
<trent_vanepps> > <trent_vanepps>  i have a lot of small UI tweaks - i'll wait until you merge this next one, and then submit them as separate issues for each step in the flow (re @nicoserranop: 1. I will check it out
2. give me a couple of hours and I will merge the view contribution with the real data)


### 2022-11-20

**glamperd** 23:24
`ceremony.ethereum.eth` could also point to a server, whether it's an IPFS gateway or not. The IPFS build will be available via `https://ipfs.io/ipfs/Qm....` and other public gateways.


### 2022-11-21

**wackerow** 21:38
Any update on the FAQ copy? Right now the PR that adds the FAQ (<https://github.com/zkparty/trusted-setup-frontend/pull/64>) has at least one question without an answer filled in yet.

**wackerow** 21:38
^ <@550420431744794624>

**bridge-bot** 21:48
<nicoserranop> Hello! there is a silly error when trying to contribute. Sometimes I get the "another contribution in progress" error but I check the `/info/status` data and it says the lobby size is 1 (just me). 

I get stuck there forever :( 

This only happens with the fly.dev sequencer. When I use localhost, it works correctly (on the latest master branch)

**bridge-bot** 21:49
<trent_vanepps> oh we still haven't moved over to the production server? i wonder if that would fix things


### 2022-11-22

**bridge-bot** 00:51
<glamperd> > <glamperd>  What's the URL? (re @trent_vanepps: oh we still haven't moved over to the production server? i wonder if that would fix things)

**trent_vanepps** 17:29
i'm going to cancel the recurring biweekly meeting given the majority of work is complete. will consider some one-off calls in the future if needed

**wackerow** 20:17
<@992497067878518875> <@420951281910284289> <@550420431744794624> <https://gist.github.com/wackerow/205b801eab413ea0fa638bc56e1d59ce> Extracted the latest copy from the `main` branch and dropped it into this gist if you wanna take a look. From where I stand we don't really have much before sending these for translations

**wackerow** 20:20
The copy looked good to me, except for the from/to date in the first FAQ question... realizing that we have placeholder text.
I would suggest these get extracted as variables, so the translations can work around them.
If we want to be able to update this without committing git changes, we could consider using `.env` vars such as `REACT_APP_START_DATE` and `REACT_APP_END_DATE`, then rendering these using `(new Date(start-or-end-date)).toLocaleDateString()` so it renders the date using the users locale.

**wackerow** 21:28
<https://github.com/zkparty/trusted-setup-frontend/pull/83> PR to fix the from/to date

**bridge-bot** 21:48
<CarlBeek> <@397809066115727383> here is the FAQ content: https://notes.ethereum.org/@CarlBeek/B1SecLZIj


### 2022-11-25

**stefanbratanov** 13:16
hi, just an update I finished with my CLI implementation of a participant (well unless bugs are found) and pushed a downloadable release.
https://github.com/StefanBratanov/chotto


### 2022-11-28

**wackerow** 17:09
Hey <@992497067878518875> <https://github.com/zkparty/trusted-setup-frontend/pull/89> Put up a small patch fixing some of the i18n keys that we're using

**wackerow** 19:02
<@992497067878518875> <https://github.com/zkparty/trusted-setup-frontend/pull/91> uno mas 🙂 cc: <@293496799854067712>

**trent_vanepps** 19:37
heyo finally had a contribution go through! thanks to whoever rebooted the server/ fixed the issue

**mariusvanderwijden** 20:27
I always get `unknown session id` when trying with my own implementation. I use the sessionid returned by the siwe server
Any ideas on how to debug this would be great, I'm kinda at my wits end

**mariusvanderwijden** 20:34
Oh and I'm getting both error codes 405 and 415 as responses which are not documented anywhere

**bridge-bot** 20:36
<trent_vanepps> really appreciate you sharing these from the perspective of another implementation 🙏 might be best to note as issues on the sequencer repo?

**mariusvanderwijden** 20:39
405 was POST/GET
415 was not setting the Content-Type to application/json
Now I'm getting 422

**bridge-bot** 20:45
<nicoserranop> > <nicoserranop>  The current auth workflow is:

1. Get the url for the external OIDC using `/auth/request_link`. You can specify a redirect URL of your implementation using `/auth/request_link?redirect_to=REDIRECT_URL`

2. Signing with the external OIDC. After a successful login it should redirect back to the sequencer.

3. The sequencer would take the external OIDC data and generate a sessionId. If a redirect URL was provided in step 1, it would redirect there. Remember that the sessionId should go in a Authorization Header: Bearer SESSION_ID


You may be using the data from step 2 and not the one from step 3 😊 (re @kzg_ceremony_bot: <MariusVanDerWijden> I always get `unknown session id` when trying with my own implementation. I use the sessionid returned by the siwe server
Any ideas on how to debug this would be great, I'm kinda at my wits end)

**mariusvanderwijden** 20:46
No I'm using the `session_id`field that is set in the query to the redirect url (afaict)
This one: `http://127.0.0.1:3000/auth/callback/eth?session_id=147312e0-a03e-4469-9ce5-fc0b56bf1f81&sub=eth%7C0xb02a2eda1b317fbd16760128836b0ac59b560e9d&nickname=0xb02a2eda1b317fbd16760128836b0ac59b560e9d&provider=Ethereum&exp=18446744073709551615`

**bridge-bot** 20:47
<nicoserranop> > <nicoserranop>  That should work 🫣🫠. Let me check something (re @kzg_ceremony_bot: <MariusVanDerWijden> No I'm using the `session_id`field that is set in the query to the redirect url (afaict)
This one: `http://127.0.0.1:3000/auth/callback/eth?session_id=147312e0-a03e-4469-9ce5-fc0b56bf1f81&sub=eth%7C0xb02a2eda1b317fbd16760128836b0ac59b560e9d&nickname=0xb02a2eda1b317fbd16760128836b0ac59b560e9d&provider=Ethereum&exp=18446744073709551615`)

**mariusvanderwijden** 20:49
```go
func (c *Client) TryContribute() error {
    url := fmt.Sprintf("%v/%v/%v", c.url, "lobby", "try_contribute")

    fmt.Printf("Trying to contribute at %v with ssid %v\n", url, c.sessionID)

    request, err := http.NewRequest("POST", url, nil)
    if err != nil {
        return err
    }
    request.Header.Set("Authorization", "Bearer "+c.sessionID)
    resp, err := http.DefaultClient.Do(request)
    if err != nil {
        return err
    }
...
```

**mariusvanderwijden** 20:50
(the account I'm signing with has no eth on mainnet if thats a problem?)

**nicoserranop** 20:50
Not at all, it should work. I dm you 😄


### 2022-12-02

**trent_vanepps** 02:48
https://twitter.com/christine_dkim/status/1598080566293069825?s=21

**bridge-bot** 04:41
<nicoserranop> Hello guys! In the frontend record page we should all contributions with their respective identifier (eth address or github handler).

But we have the initial contribution 0. Should we show that one as well? Should we use an identifier for it like "Origin" or 0x000?
[attachment: file_15.jpg]

**bridge-bot** 04:46
<nicoserranop> Hello guys! In the frontend record page we show all contributions with their respective identifier (eth address or github handler).

But we have the initial contribution 0. Should we show that one as well? Should we use an identifier for it like "Origin" or 0x000?
[attachment: file_15.jpg]

**bridge-bot** 11:02
<CarlBeek> Yeah, I think displaying the initial conrtibution is a good idea. Maybe `Genesis` is a good name?

**potuz** 19:15
When you go to sign this on metamask it prompts you with
```
You are signing-in to kzg-ceremony-sequencer-dev.fly.dev.
```
Which has a different domain than the `ethereum.org` domain where the ceremony frontend is running

**bridge-bot** 19:16
<trent_vanepps> > <trent_vanepps>  ah, thanks! (re @kzg_ceremony_bot: <potuz> When you go to sign this on metamask it prompts you with
```
You are signing-in to kzg-ceremony-sequencer-dev.fly.dev.
```
Which has a different domain than the `ethereum.org` domain where the ceremony frontend is running)

**bridge-bot** 19:17
<trent_vanepps> can you make an issue on the frontend?

**potuz** 19:17
sure

**potuz** 19:19
<@420951281910284289> do you want this on the `kzg-ceremony-sequencer` repo or the `kzg-ceremony` repo?

**bridge-bot** 19:20
<trent_vanepps> > <trent_vanepps>  https://github.com/zkparty/trusted-setup-frontend (re @kzg_ceremony_bot: <potuz> [reply]: <@420951281910284289> do you want this on the `kzg-ceremony-sequencer` repo or the `kzg-ceremony` repo?)

**potuz** 19:20
The url of the sequencer is the one that's being pointed by the wallet

**potuz** 19:20
ahhh nothing to do with it

**bridge-bot** 19:20
<trent_vanepps> i'd guess the frontend, but i might be wrong

**bridge-bot** 19:21
<nicoserranop> > <nicoserranop>  We are in the process of moving the sequencer to a ethereum.org subdomain 😊. It is not going to be the same as the frontend (ceremony.ethereum.org) but I guess something like sequencer-ceremony.ethereum.org (re @kzg_ceremony_bot: <potuz> When you go to sign this on metamask it prompts you with
```
You are signing-in to kzg-ceremony-sequencer-dev.fly.dev.
```
Which has a different domain than the `ethereum.org` domain where the ceremony frontend is running)

**potuz** 19:22
https://github.com/zkparty/trusted-setup-frontend/issues/94

**potuz** 19:23
ahh nice, that is precisely the issue. Thanks.


### 2022-12-03

**sky.cactus** 03:23
Can everything be run from IPFS yet?

**bridge-bot** 05:18
<glamperd> > <glamperd>  Yes, that works (re @kzg_ceremony_bot: <Micah> Can everything be run from IPFS yet?)

**plasmapower** 21:54
I have a few questions about the ceremony.
- The test ceremony seems to have quite a long queue right now. Is that due to the sequencer URL being moved / some other sequencer issue, or are there actually a bunch of people in line? E.g. https://github.com/zkparty/trusted-setup-frontend/issues/96
- Is there still concern about griefing attacks in the current protocol? I have some ideas for how to prevent them if so.
- Why is this a "test ceremony" in the first place? Couldn't the output of this ceremony be used as the start of the real ceremony / is there any downside for that?

**kevaundray** 22:03
- Not sure about this, it shouldn't be because the url was moved though.

- What griefing attacks are you referring to?

- Yes it's possible to use the output of this "test" ceremony to start the "real" ceremony, however while there was no audit, it would also be possible that we throw it away due to a serious bug. 

There are no downsides except storing the information for the test ceremony so it doesn't look suspicious I guess

**plasmapower** 22:11
For the last point, there should be a guarantee though that any one contribution being honest is good enough right? So even if the test ceremony was completely compromised it should be fine to start with it for the real ceremony.

**plasmapower** 22:11
Griefing attacks meaning just waiting in line but not contributing when the time comes

**kevaundray** 22:17
Yes, though there are some bugs which could "zero" out contributions and for those it's probably better to just start again imo. Also having it as a test would make it so that there is no expectation that it would be included and there are no expectations for uptime or bug-free code. 

For that you get put on a blacklist, and if you had bad connection and still want to contribute while the ceremony is being carried out, you will need to use a different valid github or eth address and re-join the lobby

**plasmapower** 22:18
Makes sense

**plasmapower** 22:45
I read through the sequencer code, and the only way I could find for it to get stuck was for this block of code to fail: https://github.com/ethereum/kzg-ceremony-sequencer/blob/6da76be4cbf2444bcd7e6acd3344c3f6c2eabf46/src/api/v1/contribute.rs#L88-L98
I.e. either signing the receipt failed or writing the json file failed (maybe out of disk space?)


### 2022-12-04

**t0biiiiii** 13:43
Not sure if this is of any relevance, but I'm stuck at the *waiting to be submitted* page for nearly 24 hours now.

**potuz** 14:08
Everyone is, it seems the sequencer is stuck


### 2022-12-05

**plasmapower** 03:42
<@427491045308235776> I believe I've identified the issue causing the sequencer to get stuck: https://github.com/ethereum/kzg-ceremony-sequencer/issues/133

**plasmapower** 04:17
I've created a PR to fix it 🙂 https://github.com/ethereum/kzg-ceremony-sequencer/pull/134

**bridge-bot** 12:55
<Marcin> > <Marcin>  This is amazing, thank you so much! Did not have time to look into these issues myself but it was constantly bothering me. A total footgun in Axum I didn't know about, thanks for investigating and fixing this! (re @kzg_ceremony_bot: <PlasmaPower> <@427491045308235776> I believe I've identified the issue causing the sequencer to get stuck: https://github.com/ethereum/kzg-ceremony-sequencer/issues/133)

**kevaundray** 13:02
Thanks for opening up a detailed issue about this!

**kevaundray** 13:04
Solution LGTM... <@334704997122179072> I haven't been paying attention to the deployment pipeline. When this PR is merged, what would need to be done to deploy this solution for use with the frontend at ceremony dot ethereum dot org?

**bridge-bot** 13:17
<Marcin> > <Marcin>  should happen automatically (re @kzg_ceremony_bot: <Kev> [reply]: Solution LGTM... @Marcin I haven't been paying attention to the deployment pipeline. When this PR is merged, what would need to be done to deploy this solution for use with the frontend at ceremony dot ethereum dot org?)

**kevaundray** 13:20
does this deploy to the beefy EF server automatically or is it still the fly.io server?

**bridge-bot** 13:57
<Marcin> Still fly.io, unfortunately

**bridge-bot** 15:15
<trent_vanepps> it's in the process of being transferred over, should be done today or tomorrow

**trent_vanepps** 21:45
namada setup interface for reference

https://ceremony.namada.net/

**trent_vanepps** 21:46
i like the `verify contribution` button and a countdown until the public ceremony ends
[attachment: image.png]

**trent_vanepps** 21:46
clicking verify takes you here: https://github.com/anoma/namada-trusted-setup#verify-a-contribution

**trent_vanepps** 21:47
the info page is on a different URL tho

https://namada.net/trusted-setup.html

**trent_vanepps** 21:48
i like this quote 

> Do not trust, verify. But if you have to trust, trust only yourself.


### 2022-12-06

**trent_vanepps** 19:49
just registered kzgceremony.eth

**trent_vanepps** 19:52
we might be able to do some interesting subdomains to recognize certain contributors


### 2022-12-07

**barnabasbusa** 14:26
hey guys, I'm not sure at what state the current implementation of the test ceremony supposed to be, but I have submitted a message this morning about 6h ago, and it still just rotating around. Is it supposed to be like that ?

**bridge-bot** 15:13
<Marcin> That's a bug, fixed recently by PlasmaPower and merged into main just minutes ago :) the sequencer will restart shortly and you should be able to use it

**barnabasbusa** 15:24
Maybe worthwhile to make a note here, to not leave the page. Also probably worthwhile to try to make some kind of time countdown, even if its just a bad estimate, its better to have something to look at ticking down than nothing.
[attachment: Screenshot_2022-12-07_at_16.23.54.png]

**plasmapower** 16:00
Should there be an option on the frontend to download the signed contribution receipt? I think that'd make sense.

**bridge-bot** 16:00
<trent_vanepps> > <trent_vanepps>  good suggestion! we're looking to add little things like this to make the experience smoother (re @kzg_ceremony_bot: <Barnabas> Maybe worthwhile to make a note here, to not leave the page. Also probably worthwhile to try to make some kind of time countdown, even if its just a bad estimate, its better to have something to look at ticking down than nothing.
https://cdn.discordapp.com/attachments/974028042257190933/1050070332578484304/Screenshot_2022-12-07_at_16.23.54.png)

**bridge-bot** 16:01
<trent_vanepps> > <trent_vanepps>  yes, we're considering this as well. it would likely be on the contribution page (re @kzg_ceremony_bot: <PlasmaPower> Should there be an option on the frontend to download the signed contribution receipt? I think that'd make sense.)

**plasmapower** 16:08
I was thinking of the "Sequencer Acknowledgement" page, since if the sequencer is providing a signature back to users that their contribution is included it'd make sense for them to save it in case of future dispute

**bridge-bot** 16:09
<trent_vanepps> > <trent_vanepps>  as a new page? (re @kzg_ceremony_bot: <PlasmaPower> [reply]: I was thinking of the "Sequencer Acknowledgement" page, since if the sequencer is providing a signature back to users that their contribution is included it'd make sense for them to save it in case of future dispute)

**plasmapower** 16:09
No, next to the "Share on Twitter" button or something

**plasmapower** 16:09
Just a "Download Receipt" button
[attachment: image.png]

**plasmapower** 16:09
the frontend could locally generate a data url with the receipt and its sequencer signature, and then download that, avoiding any new APIs or anything

**bridge-bot** 18:45
<nicoserranop> > <nicoserranop>  That sounds good! :) downloading it as json would be okay?

I just posted an issue https://github.com/zkparty/trusted-setup-frontend/issues/99 (re @kzg_ceremony_bot: <PlasmaPower> the frontend could locally generate a data url with the receipt and its sequencer signature, and then download that, avoiding any new APIs or anything)

**arnaucube** 19:25
Hi ^^
I'm interested into contributing to the kzg-ceremony with another implementation (I hope that I'm not too late).
Currently I have some code in Go to generate the powers of tau, verify the contributions, etc. I was trying to find info about the api of the sequencer, in order to get on the queue and contribute, but I'm not able to find it. There is any resource that shows the endpoints & msgs/jsons to use and the authentication methods to get on the queue?
Thanks a lot in advance

**bridge-bot** 19:26
<trent_vanepps> > <trent_vanepps>  nice to see you again! you're not too late, we're still testing and ironing out bugs! i'll let one of the dev contributors point you in the right direction (re @kzg_ceremony_bot: <arnaucube> Hi ^^
I'm interested into contributing to the kzg-ceremony with another implementation (I hope that I'm not too late).
Currently I have some code in Go to generate the powers of tau, verify the contributions, etc. I was trying to find info about the api of the sequencer, in order to get on the queue and contribute, but I'm not able to find it. There is any resource that shows the endpoints & msgs/jsons to use and the authentication methods to get on the queue?
Thanks a lot in advance)

**mariusvanderwijden** 19:26
https://github.com/ethereum/kzg-ceremony-specs/tree/master/apiSpec but there are some problems with it

**arnaucube** 19:28
thank you! (reacted to the msg with an emoji-reaction, but not sure if that is bridged by the telegram-bot)

**mariusvanderwijden** 19:30
<@709429996468305980> We also started a go implementation here: https://github.com/dknopik/towers-of-pau/tree/proper-client It's able to fetch the ceremony but authentication is still borked (didn't have time to fix it)

**arnaucube** 19:32
oh nice! Thanks!
The one that I'm doing is this one: https://github.com/arnaucube/eth-kzg-ceremony-alt
(good thing is that we use differnt bls12-381 libraries, so we keep a bit of diversity ☺️ )

**mariusvanderwijden** 19:34
I also have a branch with the kilic library (so I could cross compile to wasm and run in the browser). But then I'm not going to move to kilic :) Don't want to run in the browser anyway^^

**stefanbratanov** 20:30
I have created this implementation: https://github.com/StefanBratanov/chotto

**plasmapower** 22:25
I might have a go at a rust cli impl with frame support for signing your contribution sometime over the weekend 🙂

**mariusvanderwijden** 22:28
It would be really nice if we could have a different authentication mechanism than oidc, just sign something with your sk. Open id connect seems such horrible enterprise crap to me

**plasmapower** 22:36
I could have a look at implementing signing in by just passing in a signature of something with a nonce over the weekend instead

**bridge-bot** 23:07
<CarlBeek> Replacing oidc with a signature has been a hot topic of debate recently. ideally the signature of your entropy as this would allow for only needing a single signature to be generated client side.

While implementing this technically is fairly easy, I am reticent to go down that path as the sequencer and zkparty frontend are post-audit and this would require breaking changes to the api plus big PRs against the codebases.


### 2022-12-08

**plasmapower** 04:02
One other question, was it intended for the sequencer to move people out of the lobby if they're inactive? That doesn't seem to be implemented, but I'm not really sure what it means to be in the lobby otherwise.

**plasmapower** 04:03
As-is I think the lobby_size metric from `/info/status` is pretty useless since most of those people probably aren't still polling `try_contribute`

**plasmapower** 04:07
Hmm, nevermind, I think I just missed it in `clear_lobby_on_interval`

**plasmapower** 04:19
I'm not sure why the lobby size is so large then. I hope the sequencer isn't stuck again 😦

**plasmapower** 04:32
Ah nope, I got through! I think there's just a bunch of people trying out the test ceremony right now 😄

**plasmapower** 05:52
I got it all the way to contributing but it seems it serialized the contribution incorrectly. Here's what I've got so far: https://github.com/dknopik/towers-of-pau/pull/4

**plasmapower** 06:00
Seems like it's sending a BatchTranscript to `/contribute` when it should be sending a BatchContribution. I think a larger issue is that it's querying `/info/current_state` and validating the whole history of contributions when it doesn't need to. It only needs to deserialize the response from `/try_contribute` and apply the contribution to that.

**kevaundray** 10:41
If you are in the lobby, it means you are polling the sequencer to try and get the contribution spot. Though if you stop pinging the sequencer, they notice and every X seconds they will clear the lobby for those who have not pinged in Y seconds

**kevaundray** 10:43
Lobby size was chosen quite arbitrarily, if you cannot get into the lobby then it means that the sequencer is very busy

**kevaundray** 10:46
That might be a remnant of an older spec, I had initially made it two pings to contribute, but you only need one ping from /try_contribute

The latter is more secure because you could get the contribution spot and may not be able to get the contribution file due to everyone pinging that endpoint or you may get an outdated one


### 2022-12-09

**bridge-bot** 15:19
<CarlBeek> So I'm running up against the following error with SIWE on the `sequencer.ceremony.ethereum.org` deployment: `AuthErrorPayload - CouldNotExtractUserData could not extract user data from auth server`.

the logs are clean on the server. any ideas what could be the culprit?

**kevaundray** 15:21
Are you using a brand new Ethereum account?

**bridge-bot** 15:21
<CarlBeek> yes, but i have minimum nonce set to 0

**kevaundray** 15:23
I think I opened an issue for this a while back, you might need to disable the rpc call that tries to query what the nonce is

**bridge-bot** 15:24
<CarlBeek> hmm, ok will re-try with account with higher nonce

**bridge-bot** 15:29
<CarlBeek> hmm so i increased the `eth_min_nonce` and tried with an account with a high nonce and still the same error

**bridge-bot** 15:30
<CarlBeek> would this error occur if the eth rpc endpoint was poorly configured?

**arnaucube** 15:45
question, where can be found the Sequencer server code? (to check the current API methods, and to run it locally for testing)

**bridge-bot** 15:46
<CarlBeek> https://github.com/ethereum/kzg-ceremony-sequencer

**arnaucube** 15:47
thanks! 🙏

**bridge-bot** 15:47
<CarlBeek> np

**arnaucube** 21:14
managed to add a contribution to the deployed sequencer (kzg-ceremony-sequencer-dev.fly.dev) authenticating with the github auth method, contributing to the ceremony from the custom go impl (https://github.com/arnaucube/eth-kzg-ceremony-alt)


### 2022-12-10

**mariusvanderwijden** 15:00
Is someone hammering the sequencer or did it break again? I'm only getting another contribution in progress errors

**mariusvanderwijden** 15:19
Okay worked after a few tries. I'm always getting unknown session and have to wait ~5 minutes to try again

**mariusvanderwijden** 15:20
Now I'm getting a 422 when trying to submit my contribution

**plasmapower** 15:21
Ah yeah I didn't fix that part. I think it's because it's sending a BatchTranscript instead of a BatchContribution to the contribute endpoint. Kev said that might have been an API change.

**mariusvanderwijden** 15:21
Yeah I know

**mariusvanderwijden** 15:22
I fixed it (in the last 5 hours)

**plasmapower** 15:22
Unknown session isn't good. Either there's a client bug, or the sequencer is crashing, which I haven't seen before. If we see that on the standard web client, we should get whoever is running the sequencer to check in on it and get its logs.

**mariusvanderwijden** 15:22
But still doesn't work

**plasmapower** 15:22
Hmm, is it still using the current_state endpoint to get the previous state?

**mariusvanderwijden** 15:23
No

**mariusvanderwijden** 15:23
I'm using try_contribute to get the Batchcontribution now

**plasmapower** 15:23
Oh ok cool. If you've pushed the code up somewhere I can take a look.

**plasmapower** 15:23
Is it giving you "invalid contribution"? Or still a 422?

**mariusvanderwijden** 15:24
422

**mariusvanderwijden** 15:24
I pushed it on my branch

**mariusvanderwijden** 15:25
https://github.com/dknopik/towers-of-pau/tree/proper-client

**plasmapower** 15:40
Ah <@360491619402776577> the response body contains the solution:
> Failed to deserialize the JSON body into the target type: unknown field `Contributions`, expected `contributions` or `ecdsaSignature` at line 1 column 16

**mariusvanderwijden** 15:44
Ah thanks, fixed waiting for the next slot to contribute

**mariusvanderwijden** 15:49
unknown session id again :(

**mariusvanderwijden** 15:50
I am so annoyed by this

**plasmapower** 15:50
Hmm

**plasmapower** 15:50
either the sequencer is dying or something's wrong with the client

**plasmapower** 15:51
I have no idea who runs it but do you know who'd be able to check the sequencer logs?

**mariusvanderwijden** 15:52
cc <@550420431744794624>

**plasmapower** 15:53
Frankly I'm not sure how the sequencer would crash though. Everything should be running in a background task which would have a panic handler. But maybe OOM or something?

**mariusvanderwijden** 15:54
Maybe some issue between siwe and the sequencer?

**plasmapower** 15:54
no once you've done siwe the sequencer manages your session id

**mariusvanderwijden** 15:55
I mean that theres an issue passing the session id from siwe to the sequencer

**mariusvanderwijden** 15:55
Also the sessionid is always the same

**plasmapower** 15:56
Oh if the sessionid is always the same then the sequencer isn't crashing here

**plasmapower** 15:56
it's deduplicated by the sequencer with an in-memory mapping based on your eth address:
```rs
        if let Some(session_id) = state.unique_id_session.get(&user_data.unique_id()) {
            session_id.clone()
        } else {
            let id = SessionId::new();
            state
                .unique_id_session
                .insert(user_data.unique_id(), id.clone());
            id
        }
```

**plasmapower** 15:57
Which step do you get invalid session on?

**mariusvanderwijden** 15:57
try contribute

**plasmapower** 15:57
the first call to try contribute, right?

**mariusvanderwijden** 15:57
all

**plasmapower** 15:57
ah I see

**mariusvanderwijden** 16:00
It always work after 5 minutes

**mariusvanderwijden** 16:00
Is there some timeout in the code?

**plasmapower** 16:01
Ah I bet that's it, it doesn't expect back to back contributions because normally they're not allowed

**plasmapower** 16:04
Hmm, did you finish the previous contribution correctly before the "unknown session id"?

**mariusvanderwijden** 16:04
no

**plasmapower** 16:04
I wonder if for the test ceremony, there's a 5 minute timeout on contributions

**plasmapower** 16:04
there's code which prevents you from logging in if the sequencer is currently waiting for a contribution from you, which makes sense

**plasmapower** 16:06
so if the sequencer was still awaiting your contribution from the last ceremony, and the timeout was 5 minutes, then it'd give you "unknown session id" if you tried again with a new client

**mariusvanderwijden** 16:06
Makes sense, but maybe a different error code would be better here

**plasmapower** 16:06
Probably

**bridge-bot** 16:11
<CarlBeek> > <CarlBeek>  unfortunately i don’t have access, i believe only @kevaundray does (re @kzg_ceremony_bot: <PlasmaPower> I have no idea who runs it but do you know who'd be able to check the sequencer logs?)

**bridge-bot** 16:11
<CarlBeek> > <CarlBeek>  this sounds very plausible (re @kzg_ceremony_bot: <PlasmaPower> so if the sequencer was still awaiting your contribution from the last ceremony, and the timeout was 5 minutes, then it'd give you "unknown session id" if you tried again with a new client)

**plasmapower** 16:12
I'm going to make a PR to give it a new error message 🙂

**mariusvanderwijden** 16:12
It would be great for a client to be able to get the batchcontribution again if they f' up

**bridge-bot** 16:12
<CarlBeek> that’d be useful, thanks

**plasmapower** 16:13
In fact, we could probably just yeah send the batchcontribution back as <@360491619402776577> mentioned

**mariusvanderwijden** 16:24
This 5 min delay makes debugging pretty horrible

**mariusvanderwijden** 16:24
Feels like coding in rust 🧌

**bridge-bot** 16:28
<kevaundray> > <kevaundray>  I don't have access to the logs anymore, @Recmo switched to a different fly.io server a while back (re @CarlBeek: unfortunately i don’t have access, i believe only @kevaundray does)

**bridge-bot** 16:32
<kevaundray> > <kevaundray>  Yeah, a development server that follows the production server that is essentially spammable would be good. If you ignore the OAuth stuff, you can get most of the way by running the sequencer locally (re @kzg_ceremony_bot: <MariusVanDerWijden> This 5 min delay makes debugging pretty horrible)

**plasmapower** 16:32
We should still consider lowering the timeout for contributions in the test server imo

**bridge-bot** 16:37
<kevaundray> > <kevaundray>  I think you want to have a test server that mimics what the real contribution will look like. Though I can see the rationale for lowering the timeout, moreso since there is no development server that has a lower timeout.

Maybe you can open up an issue? I can't look into it right now, but would be good to track this (re @kzg_ceremony_bot: <PlasmaPower> We should still consider lowering the timeout for contributions in the test server imo)

**plasmapower** 16:39
Sure thing 🙂

**mariusvanderwijden** 16:39
```
Response: {"code":"CeremonyError::PubKeyPairingFailed","error":"contribution invalid: Error in contribution 0: Pubkey pairing check failed"}
```
Yay one step further

**mariusvanderwijden** 16:42
For updating the potPubKey I just need to scalar mult the previous potPubKey with the secret, right?

**mariusvanderwijden** 16:44
Or only do g2^secret without using the previous potPubKey?

**plasmapower** 16:45
hmm yeah I think the potPubKey should just be your pubkey, but I don't think this really matters, as the sequencer seems to always give you an initial potPubKey of one

**plasmapower** 16:45
```rs
    /// Creates the start of a new contribution.
    #[must_use]
    pub fn contribution(&self) -> Contribution {
        Contribution {
            powers:        self.powers.clone(),
            pot_pubkey:    G2::one(),
            bls_signature: BlsSignature::empty(),
        }
    }
```

**plasmapower** 16:49
I think the check that's failing is that `e(new_powers.g1[1], g2) != e(old_powers.g1[1], pot_pubkey)`

**plasmapower** 16:49
in other words you should generate the new powers by multiplying the old ones by your secret

**mariusvanderwijden** 16:51
I thought I did that, I might have an issue with copying the scalar

**plasmapower** 16:52
Ah I think the issue is that scalar starts at your secret whereas perhaps it should start at one

**plasmapower** 16:52
```
    scalar := &(*sec)
    scalars := make([]*blst.Scalar, transcript.NumG1Powers)
    for i := 0; i < transcript.NumG1Powers; i++ {
        scalars[i] = &(*scalar)
        var ok bool
        scalar, ok = scalar.Mul(sec)
        if !ok {
            panic("Scalar mult returned false")
        }
    }
```

**plasmapower** 16:52
my reading of the sequencer code is that it really starts at index one, in other words `x^1`

**mariusvanderwijden** 16:52
The &(*) doesn't copy, so we overwrite the same scalar

**plasmapower** 16:52
ah that might do it too

**mariusvanderwijden** 16:53
I'll check in five minutes ;)

**plasmapower** 16:53
hah gl

**plasmapower** 16:53
If someone's around to review it I did make a PR to fix it https://github.com/ethereum/kzg-ceremony-sequencer/pull/151

**plasmapower** 16:57
yep sure enough btw my go staticcheck is catching this:
> &*x will be simplified to x. It will not copy x. (SA4001)go-staticcheck

**plasmapower** 16:57
ah right I forgot go did this

**plasmapower** 16:57
so silly

**mariusvanderwijden** 16:59
nope still

**plasmapower** 16:59
Here's what I'm trying:
```
    one := make([]byte, 32)
    one[31] = 1
    scalar := new(blst.Scalar).Deserialize(one)
    if scalar == nil {
        return errors.New("failed to generate one scalar")
    }
    scalars := make([]*blst.Scalar, transcript.NumG1Powers)
    for i := 0; i < transcript.NumG1Powers; i++ {
        copy := *scalar
        scalars[i] = &copy
        var ok bool
        scalar, ok = scalar.Mul(sec)
        if !ok {
            panic("Scalar mult returned false")
        }
    }
```

**plasmapower** 16:59
I think it worked!

**plasmapower** 16:59
```
Contribution calculated in 2.996714097s
Submitting our contribution
```
and it exited

**mariusvanderwijden** 16:59
Oh wow

**mariusvanderwijden** 16:59
Very nice!

**plasmapower** 16:59
thanks!

**plasmapower** 17:00
feel free to steal that code of course, it'll be easier than creating a PR 🙂

**bridge-bot** 17:00
<kevaundray> > <kevaundray>  Could I just keep asking the sequencer to serve me the contribution file while its my turn? (re @kzg_ceremony_bot: <PlasmaPower> If someone's around to review it I did make a PR to fix it https://github.com/ethereum/kzg-ceremony-sequencer/pull/151)

**mariusvanderwijden** 17:01
Oh but that code just sets your secret to 0 and wouldn't add any randomness^^

**plasmapower** 17:02
I don't think so. scalars[0] should be 1 and scalars[1] should be your secret

**bridge-bot** 17:02
<kevaundray> > <kevaundray>  A secret of 0 should be rejected by the sequencer (re @kzg_ceremony_bot: <MariusVanDerWijden> Oh but that code just sets your secret to 0 and wouldn't add any randomness^^)

**plasmapower** 17:02
Is it that expensive compared to other endpoints?

**plasmapower** 17:02
I could add a separate timeout of one per 5 seconds or something

**plasmapower** 17:03
I guess it is a bit large

**bridge-bot** 17:05
<kevaundray> > <kevaundray>  Just a suggestion since try_contribute is quite "simple" at the moment and is the one that should get hammered the most (re @kzg_ceremony_bot: <PlasmaPower> [reply]: Is it that expensive compared to other endpoints?)

**plasmapower** 17:05
Well it'll only give back the current contribution to whoever's turn it is

**plasmapower** 17:05
but I'll add a timeout

**plasmapower** 17:06
*rate limiting

**mariusvanderwijden** 17:15
Okay cool our implementation also seems to work, thanks <@165550481156866048>!

**plasmapower** 17:16
nice!

**bridge-bot** 17:22
<Marcin> Btw. <@165550481156866048> can you please close and reopen that PR against newest master? Trying to get CI to run on it and I had to change some configs

**plasmapower** 17:23
I'm just going to just push up a new commit to add rate limiting

**bridge-bot** 17:23
<Marcin> OK, let's see if that does it

**plasmapower** 17:27
It might take me a bit longer than expected, so I tried closing and reopening. Seems to have fixed it 🙂

**bridge-bot** 17:32
<Marcin> yeah it worked, thanks! :)

**plasmapower** 17:55
Added rate limiting 🙂

**plasmapower** 18:05
Seems like CI is failing because it can't push the docker image (as it shouldn't be able to, you should skip this step for PRs): https://github.com/ethereum/kzg-ceremony-sequencer/actions/runs/3665302002/jobs/6196281613

**bridge-bot** 19:39
<Marcin> That's OK, I'll merge through the failures for now, but I've added a review reqeusting some cosmetic changes :)


### 2022-12-12

**pepesza.eth** 08:58
I've seen some people on Twitter marketing ceremony as live. Is it?

**bridge-bot** 08:58
<CarlBeek> There is a test-site live. The actual deployment is not yet

**kevaundray** 08:58
It's not live yet, can you link?

**yielddaddy** 09:20
Probably this one is meant, right <@734697969080598589>  https://ceremony.ethereum.org/

**pepesza.eth** 12:32
https://twitter.com/SalomonCrypto/status/1602138397358772224

**wackerow** 18:34
<@420951281910284289> <@550420431744794624> <@992497067878518875> FYI, <@746070565521195129> has informed me the translations are ready. I just downloaded these and I will aim to get a PR up before tomorrow.

**abcoathup** 22:56
Is there an update on timing that can be shared?
https://twitter.com/bantg/status/1602190102779891718


### 2022-12-13

**trent_vanepps** 00:00
oh awesome! thanks for taking that on

**trent_vanepps** 00:01
the doc was out of date, i updated the graphic. we're hoping for Jan launch

**wackerow** 00:05
<https://github.com/zkparty/trusted-setup-frontend/pull/103> PR to add translations


### 2022-12-15

**trent_vanepps** 18:53
please RT, send to cryptographers, anyone really 😄 

we're looking to fund additional implementations and special entropy collection

https://twitter.com/trent_vanepps/status/1603462088504053772?s=20&t=5E0WCrYTJ3gwC6nbfY0jFg

**samajammin** 21:38
https://www.youtube.com/watch?v=Z2jR75njZKc&t=160s


### 2022-12-17

**dbdr** 13:11
Hi, new here! 🙂
Is there a rust CLI yet? I've seen rust libs, and go and java CLIs, but not a rust CLI.
I'd be interested to work on one to increase diversity. And maybe walk through the code at a technical eth meetup and run it there, and contribute to the awareness and trust in the ceremony and the final setup.

**kevaundray** 13:23
I had created one a while back here: https://github.com/crate-crypto/kzg-ceremony-cli

**kevaundray** 13:23
It doesn’t include double signing though

**dbdr** 13:26
Thanks! I'll look at it.

**outsideranalytics** 18:04
Gm! Just applied to the grants round. We're trying to understand the best way to air gap the computer but still make the commitment. Does anyone have direction or resources for us?

**bridge-bot** 18:29
<CarlBeek> no resources yet, but i’ll type something up soon. (tm) but for unique contributions, you’ll be allocated a time
slot to participate proportional to how much time you should need. as an example: if the idea is to generate it inside an abandoned cave and you’ll need 3 hrs to get down and up, we’ll arrange a 4 hour slot for you to do everything.


### 2022-12-19

**bridge-bot** 15:41
<Marcin> Hey, if anyone here is looking for low- or reachably- hanging fruit contributions to the Sequencer, there are 2 items that need help: https://github.com/ethereum/kzg-ceremony-sequencer/issues/165 (more open-ended) and https://github.com/ethereum/kzg-ceremony-sequencer/issues/163 (quite straightforward).

**trent_vanepps** 17:37
https://twitter.com/trent_vanepps/status/1604893425790291990

**kwitro** 21:48
Yo, I complete the ceremony, what else can I do?


### 2022-12-20

**kwitro** 17:14
@here

**kevaundray** 17:21
Hey Thanks for comepleting the test ceremony 🙏 

 The real one will start in Q1 though the workflow will be the same.

If this were the real one, you would tweet out that you contributed to the ceremony. Then when the ceremony is completed, you'd make another tweet. 

All of this information will be communicated to you 🙂

**trent_vanepps** 17:28
echoing kev's comment, this is just the test ceremony - if you're interested in participating at a deeper level, check out the grants round we are running - funding available for new implementations and unique entropy generation/collection!

https://blog.ethereum.org/2022/12/15/kzg-ceremony-grants-round

**bridge-bot** 22:50
<kevaundray> Now that we are getting closer to the start of the ceremony, we should probably do a few stress tests to ensure that in the worse case, the sequencer does not cough.

I could do it locally, but its best to do it in an environment as close to the live environment as possible. (We cannot get parity because we will need to disable the OAuth checks)

We should be able to use the same machine for the sequencer which would consequently allow us to double check the logging infrastructure, and things like how do we diagnose if something goes terribly wrong.

If there are no objections, there are a few action steps:

- Modify the sequencer to remove the spam checks and allow a user to repeatedly contribute
- Launch sequencer with modified rust code
- Spam the sequencer (using a CLI) in an attempt to take it down with different combinations of attacks (continuously request the transcript while continuously getting the contribution spot and not contributing for example)

Marcin any thoughts on this or are there vectors that you are interested in exploring?


### 2022-12-21

**plasmapower** 01:04
I believe the existing testnet already allows repeated contributions 🙂

**kevaundray** 01:08
Oh I thought this was changed back, my apologies. So only removing the login check… though it’s probably good to see if the sequencer can be indirectly stopped by ddosing the oauth endpoints

**plasmapower** 01:09
On the devops side I think it'd make sense to have cloudflare (or one of their competitors) in front of the sequencer

**plasmapower** 01:09
I'd be more worried about generic ddos attacks than ones targeted at the sequencer's software

**kevaundray** 01:12
This has been planned, I’m not sure how far along this is with the EF server

**cperezz.eth** 09:21
Hey I wouldn't mind to help on the Zeroize stuff. But looks really stale in `rand` the inclusion of `rand-chacha`.

It might be easier to implement drop-in-place directly for the structs that require it. Or make a wrapper and impl zeroize for it directly.
WDYT?

**kevaundray** 09:37
Hey 👋, I’d say whichever one leads to better readability, a wrapper is usually needed if a struct is used multiple times and you need to zeroize in multiple locations; having it automatically called when the struct is dropped will ensure you don’t forget.

Note Zeroize is not guaranteed to work since the compiler doesn’t need to listen to whatever you say (as long as the program is correct), and could copy your secret in memory before you clean it up, so it’s more of a best effort

**cperezz.eth** 10:23
Makes complete sense Kev! Will try to take a look to it and contribute if I get some free time from the zkevm circuits!!

In regards the wrapper, this could make it: https://docs.rs/zeroize/latest/zeroize/#zeroizingz-wrapper-for-zeroizing-arbitrary-values-on-drop

Edit: 
> Note Zeroize is not guaranteed to work since the compiler doesn’t need to listen to whatever you say (as long as the program is correct), and could copy your secret in memory before you clean it up, so it’s more of a best effort
I think the point of the explicit call to `core::ptr::write_volatile and core::sync::atomic` was that indeed the compiler is forced to zeroize the data without being able to optimize the op.
Maybe I miss something!

**kevaundray** 10:36
Yep that makes sense 🙂

I meant for example, since a move in rust is essentially a memcpy, the compiler could zeroize the data after it had been copied and you’d then have secrets not zeroized on the stack/heap

Thanks for the link, I didn’t know that they can now ensure subsequent memory reads are also zeroed out, very cool!

**cperezz.eth** 10:37
> I meant for example, since a move in rust is essentially a memcpy, the compiler could zeroize the data after it had been copied and you’d then have secrets not zeroized on the stack/heap
Ahhhh! I see! Will try to dissasemble then JIC. And confirm that it get's zeroed out on time!

Thanks a lot Kev!!!

**kevaundray** 10:42
I think it will always be a best effort as the chacha algorithm may do copies internally or even passing the secret as a function argument may impose a copy😅

Let me know when you make a PR as anything here is better than nothing! Gracias 🙏

**bridge-bot** 12:01
<CarlBeek> > <CarlBeek>  yeah so we have generic dos protection infront of the server. (re @kzg_ceremony_bot: <PlasmaPower> On the devops side I think it'd make sense to have cloudflare (or one of their competitors) in front of the sequencer)

**bridge-bot** 12:05
<CarlBeek> > <CarlBeek>  this sounds like fun and important experiments to run. how easy would it be to modify your CLI to perform these attacks? (re @kevaundray: Now that we are getting closer to the start of the ceremony, we should probably do a few stress tests to ensure that in the worse case, the sequencer does not cough.

I could do it locally, but its best to do it in an environment as close to the live environment as possible. (We cannot get parity because we will need to disable the OAuth checks)

We should be able to use the same machine for the sequencer which would consequently allow us to double check the logging infrastructure, and things like how do we diagnose if something goes terribly wrong.

If there are no objections, there are a few action steps:

- Modify the sequencer to remove the spam checks and allow a user to repeatedly contribute
- Launch sequencer with modified rust code
- Spam the sequencer (using a CLI) in an attempt to take it down with different combinations of attacks (continuously request the transcript while continuously getting the contribution spot and not contributing for example)

Marcin any thoughts on this or are there vectors that you are interested in exploring?)

**bridge-bot** 13:15
<Marcin> Hey @kevaundray @CarlBeek  ,
Regarding load-testing, I won't have time to do that directly. However, please take a look at our integration tests. I have written a mock authentication server, so you can test with it: https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/tests/common/mock_auth_service.rs – with very little work (just write the main function) you can run it in a separate process. Moreover, I have a rather rich library of "bots" to interact with a running instance, here https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/tests/common/participants.rs. In general, I believe you should be able to turn the integration testing framework I have created into a load testing framework with minimal effort code-wise. The tricky bit will be getting a predictable run env for these.

**bridge-bot** 13:20
<Marcin> Here's an example of such a test: https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/tests/integration_test.rs#L639 – spawns the app, runs 10 bots against it, restarts the app, runs another 10 bots, verifies that the state is consistent. It's only shortcoming is that all servers (app, mock auth) and the bots are in the same process. If you split it into separate processes (should be easy, I was careful to _only_ use the public app options in tests, so there's no wonky overrides, it's all stuff you can do to a separate instance) and bump the numbers to reflect real ceremony sizes and 100x the number of participants, you have a load test ready.

**bridge-bot** 13:24
<Marcin> > <Marcin>  Regarding Zeroize, I think it is clear that it is not a 100% solution, just minimizing attack surface. Also, I have spoken privately with Kaz, who is the original author of `rand_chacha` and he suggests an implementation would probably be accepted into `rand`, but it should not introduce new dependencies (i.e. probably not a `Zeroize` impl upstream, but a method that does the same thing). They are really cautious about dependency count. (re @kzg_ceremony_bot: <CPerezz.eth> [reply]: Hey I wouldn't mind to help on the Zeroize stuff. But looks really stale in `rand` the inclusion of `rand-chacha`.

It might be easier to implement drop-in-place directly for the structs that require it. Or make a wrapper and impl zeroize for it directly.
WDYT?)

**bridge-bot** 14:10
<kevaundray> @CarlBeek there doesn’t seem to be a definition of “full implementation” for people looking to implement their own client as a grant

**bridge-bot** 14:11
<kevaundray> I was just asked about it and it’s at least not clear, if the double signing stuff is considered needed for the full implementation since it’s optional for GitHub

**bridge-bot** 14:15
<CarlBeek> That's a good point. I'd really like to have SIWE and double signing be the default option here, but if that is a blocker for people implementing then happy to ignore it.

**bridge-bot** 14:16
<kevaundray> > <kevaundray>  Thanks for this, if you only use public methods then it should be easy to simulate attacks. 

I was additionally thinking to run it in a closer to production environment where the sequencer is up and you are spawning bots on a separate network, ie the environment is not necessarily predictable. Just causing havoc essentially (re @Marcin: Here's an example of such a test: https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/tests/integration_test.rs#L639 – spawns the app, runs 10 bots against it, restarts the app, runs another 10 bots, verifies that the state is consistent. It's only shortcoming is that all servers (app, mock auth) and the bots are in the same process. If you split it into separate processes (should be easy, I was careful to _only_ use the public app options in tests, so there's no wonky overrides, it's all stuff you can do to a separate instance) and bump the numbers to reflect real ceremony sizes and 100x the number of participants, you have a load test ready.)

**bridge-bot** 14:18
<kevaundray> > <kevaundray>  Alright will pass it along to them (re @CarlBeek: That's a good point. I'd really like to have SIWE and double signing be the default option here, but if that is a blocker for people implementing then happy to ignore it.)

**pepesza.eth** 14:40
For client I'm writing, I'm implementing crypto from ground-up. Found out that irreducible polynomials for finite fields are not unique and there is no canonical way of choosing one. May anyone point me into direction of spec / implementation where I can find out what was chosen? (if what I say makes no sense - I'm just learning, sorry)

**bridge-bot** 14:44
<CarlBeek> Awesome that you are writing a crypto implementation from scratch! You should be able to find all of the parameters you need here: https://datatracker.ietf.org/doc/html/draft-irtf-cfrg-pairing-friendly-curves-11#section-4.2.1

**pepesza.eth** 14:44
> GF(p^2) = GF(p)[u] / (u^2 + 1)

This is what I've been looking for. THX!

**trent_vanepps** 14:46
if you're interested, there is an open grants round for projects like this, would be great to have you apply!

**pepesza.eth** 14:47
Will definitely apply if I succeed in producing working product

**bridge-bot** 14:57
<CarlBeek> great! don’t hesitate to reach out if you have further questions on specs etc.

**bridge-bot** 15:50
<Marcin> > <Marcin>  Right so what I'm saying is this setup actually spawns the server and talks to it over http. So some DevOps magic and you'll have a dream setup (re @kevaundray: Thanks for this, if you only use public methods then it should be easy to simulate attacks. 

I was additionally thinking to run it in a closer to production environment where the sequencer is up and you are spawning bots on a separate network, ie the environment is not necessarily predictable. Just causing havoc essentially)

**bridge-bot** 15:51
<Marcin> By "public api" I mean I spawn the server using only CLI options

**jannik031153** 20:36
what are the hardware requirements for participating in the ceremony? In particular, is it realistic to use a raspberry pi, and what's the size of the data exchanged between sequencer and participant?

**trent_vanepps** 20:37
very minimal, light enough to be browser based for those that want to use a hosted interface. 

~7MB of data

**jannik031153** 20:42
cool, just the 7MB could be problematic for us. The spec says "Due to the simplicity of this PoT setup, the full contribution is sent as a json file between the sequencer & participants". Does this mean we could in theory reduce this significantly?

**bridge-bot** 20:44
<CarlBeek> unfortunately there is not too much that can be done to reduce the 7mB file. the file is json so you could zip it and save 2x is you set up a proxy infront of your pi. but for what device is 7mB too big?

**jannik031153** 20:46
I see, thank you. Don't want to reveal too much yet, still working on our grant application 🙃

**bridge-bot** 20:47
<CarlBeek> sounds fun! dms are open if you need extra info/guidance

**trent_vanepps** 22:06
💰 KZG Grants Round **LIVE NOW** https://blog.ethereum.org/2022/12/15/kzg-ceremony-grants-round
🖼️ Hosted Test Interface https://ceremony.ethereum.org/
📚 Resources https://github.com/ethereum/kzg-ceremony
⌛ Timeline https://notes.ethereum.org/@CarlBeek/kzg_ceremony_timelines
❔ FAQ https://github.com/ethereum/kzg-ceremony/blob/main/FAQ.md


### 2022-12-22

**cperezz.eth** 11:46
Tried the Hosted Test interface [here](https://ceremony.ethereum.org/) and I've been re-directed 4 times when trying to LogIn with Ethereum by signing the required messages.
Not sure if that is the expected behaviour, but the app finally seems to be stucked at https://ceremony.ethereum.org/#/double_sign

**cperezz.eth** 11:47
Here I leave the console error of Firefox:
```
Uncaught (in promise) TypeError: can't access property 0, s is null
    <anonymous> doubleSign.tsx:71
    l doubleSign.tsx:148
```

**bridge-bot** 11:47
<CarlBeek> which wallets are you using and are you using the same account for the sign-in phase and binding phase?

**cperezz.eth** 11:48
Same one for both. Maybe I missed reading something and need to be different??

**cperezz.eth** 11:48
I signed through SIWE and used Metamask to sign the messages as Web3Provider

**bridge-bot** 16:09
<nicoserranop> > <nicoserranop>  I will check it out right away 😊 (re @kzg_ceremony_bot: <CPerezz.eth> Here I leave the console error of Firefox:
```
Uncaught (in promise) TypeError: can't access property 0, s is null
    <anonymous> doubleSign.tsx:71
    l doubleSign.tsx:148
```)

**bridge-bot** 18:25
<nicoserranop> > <nicoserranop>  I think I found the error, the patch has been pushed to the main branch and I feel that the deployment pipline might take aroound 10 minutes. Could you try again in 10 minutes and confirm if is it fixed? 😊 (re @kzg_ceremony_bot: <CPerezz.eth> Here I leave the console error of Firefox:
```
Uncaught (in promise) TypeError: can't access property 0, s is null
    <anonymous> doubleSign.tsx:71
    l doubleSign.tsx:148
```)


### 2022-12-23

**cperezz.eth** 09:48
I got the same exact error.
It's weird. I add the randomness with the mouse and the secret. This brings me to `Bind Your Contribution`. I then go to SIWE portal and use the same wallet to sign again.
This brings me back to the `Bind your contribution` and I get stuck with the same exact error.

I think something weird happens when SIWE is selected TBH

**bridge-bot** 12:51
<nicoserranop> Could you check if after pressing "Submit" in the entropy page, the console logs are showing "PoTpubkeys generated"?


The error I identified was that we were not waiting for the async potPubKey generation function to execute before navigating to the bind your contribution page.

**trent_vanepps** 19:33
https://twitter.com/kiliconu/status/1606358657985282065?s=20&t=Qd6SYprD1kuiGOGMmG2wSQ

for any teams looking for support on this front, Onur is offering to help!

**mariusvanderwijden** 22:12
BTW I have a branch for towers-of-pau using  kilic if anyone wants to take a peek


### 2022-12-25

**jsign** 14:41
hey. i'm planning on working on a client on starting next weekend. applied for a Go implementation using gnark-crypto library for BLS (no blst!). i've some other ideas to supercharge a the randomness source apart from a CSPRNG (still baking the idea!, opt in for users)


### 2022-12-27

**cperezz.eth** 08:56
They aren't.

This time, the geenrated message is a bit bigger: 
```
Uncaught (in promise) TypeError: can't access property 0, s is null
    <anonymous> doubleSign.tsx:71
    l doubleSign.tsx:148
    onClick doubleSign.tsx:179
    React 16
    <anonymous> index.tsx:12
    <anonymous> index.tsx:18
    <anonymous> index.tsx:18
doubleSign.tsx:71:8
    onClick doubleSign.tsx:180
    AsyncFunctionThrow self-hosted:699
    React 11
    bind_applyFunctionN self-hosted:1376
    Vt self-hosted:1339
    React 3
    forEach self-hosted:4353
    React 2
    <anonymous> index.tsx:12
    <anonymous> index.tsx:18
    <anonymous> index.tsx:18
```

**cperezz.eth** 08:57
I also got `not x-origin isolated` as log but did not seem an error and is not marked as it.

**bridge-bot** 15:51
<nicoserranop> > <nicoserranop>  I will dm you to fix it :) (re @kzg_ceremony_bot: <CPerezz.eth> I also got `not x-origin isolated` as log but did not seem an error and is not marked as it.)


### 2022-12-30

**trent_vanepps** 18:31
awesome, we'll be in touch re the grant app


### 2023-01-02

**trent_vanepps** 15:41
https://twitter.com/odin_free/status/1609885316961247233?s=20&t=6FMD7gNSHwY8qSLD79Kccg

**jsign** 16:46
hey everyone. while doing the "core" of the spot client, i noticed it would be useful to have a quick signal that i can include in a unit test that things are looking good compared to a the reference implementation.
So, I created this separate repo: https://github.com/jsign/kzg-ceremony-test-vectors ... I included a readme that might be helpful for other clients.

**jsign** 16:47
with this i was able to realize that in my implementation, i had a field value in montgomery form instead of normal.. and i haven't yet tested with the sequencer so that was good early feedback/fixing

**trent_vanepps** 16:48
awesome, sounds like a useful tool then! we'll figure out how to get this to other people working on their implementations

**jsign** 16:49
yes. whenever i open up the repo of the client i'm working on, I'll include a link in the README there to the Go test that using this... prob will help to show as an example.

**jsign** 17:03
I think there's a small bug in the reference implementation.
If you see the test vector (https://raw.githubusercontent.com/jsign/kzg-ceremony-test-vectors/9b2f500df32fb68e40e4586e0c1c3a9d91bb8aeb/updatedContribution.json), all `potPubKey` for each ceremony have the same value `0x93e02b6052719f607dacd3a088274f65596bd0d09920b61ab5da61bbdc7f5049334cf11213945d57e5ac7d055d042b7e024aa2b2f08f0a91260805272dc51051c6e47ad4fa403b02b4510b647ae3d1770bac0326a805bbefd48056c8c121bdb8`.

That shouldn't happen since `potPubKey` for each sub-ceremony depends on different secrets.

Looking at the code, I think the problem is here: https://github.com/crate-crypto/small-powers-of-tau/blob/a958dbf0dd73f47e03aad6da50e033dddb83230c/src/serialisation.rs#L170
So that explains why `potPubKey` is always the same value, since `g2[0]` is always constant for all sub-ceremonies (the g2 generator).
I think what was intended in that line was doing `pot_pubkey: SRS::g2s_to_json_array(g2s).get(1).unwrap().to_string(),` 

So `get(1)` instead of `get(0)`. That would give `[x]G2` which works since the `initialContribution` is "pristine". (Maybe fine for the reference implementation?.. but the solution sounds more like an independent calculation)

Maybe some repo owner can double check if this fix is correct? If that's the case, I'm happy making a PR :) (and I'd later update the test vector in my repo).

**bridge-bot** 18:15
<Marcin> I'd be careful calling that repo a reference implementation, I think it's some early and abandoned effort. Here's the one the sequencer actually uses.

**bridge-bot** 18:15
<Marcin> https://github.com/ethereum/kzg-ceremony-sequencer/tree/master/crypto

**bridge-bot** 18:45
<kevaundray> > <kevaundray>  I’m currently travelling will double check once I land or tomorrow.

As Marcin noted, the sequencer uses a different implementation now and that one is used in clients (re @kzg_ceremony_bot: <ignacio (jsign)> I think there's a small bug in the reference implementation.
If you see the test vector (https://raw.githubusercontent.com/jsign/kzg-ceremony-test-vectors/main/updatedContribution.json), all `potPubKey` for each ceremony have the same value `0x93e02b6052719f607dacd3a088274f65596bd0d09920b61ab5da61bbdc7f5049334cf11213945d57e5ac7d055d042b7e024aa2b2f08f0a91260805272dc51051c6e47ad4fa403b02b4510b647ae3d1770bac0326a805bbefd48056c8c121bdb8`.

That shouldn't happen since `potPubKey` for each sub-ceremony depends on different secrets.

Looking at the code, I think the problem is here: https://github.com/crate-crypto/small-powers-of-tau/blob/a958dbf0dd73f47e03aad6da50e033dddb83230c/src/serialisation.rs#L170
So that explains why `potPubKey` is always the same value, since `g2[0]` is always constant for all sub-ceremonies (the g2 generator).
I think what was intended in that line was doing `pot_pubkey: SRS::g2s_to_json_array(g2s).get(1).unwrap().to_string(),` 

So `get(1)` instead of `get(0)`. That would give `[x]G2` which works since the `initialContribution` is "pristine". (Maybe fine for the reference implementation?.. but the solution sounds more like an independent calculation)

Maybe some repo owner can double check if this fix is correct? If that's the case, I'm happy making a PR :) (and I'd later update the test vector in my repo).)

**jsign** 18:48
<@334704997122179072> , <@427491045308235776> , sounds good. it might worth to remove it from here https://github.com/ethereum/kzg-ceremony#client-implementations since it's how I got there. probably it can help avoiding confusions.
i'll check later if can generate the test vectors with the sequencer repo.

**bridge-bot** 18:50
<kevaundray> > <kevaundray>  That header is for client implantations; the repo should still be compatible with the sequencer, at least last time I checked (re @kzg_ceremony_bot: <ignacio (jsign)> @Marcin , <@427491045308235776> , sounds good. it might worth to remove it from here https://github.com/ethereum/kzg-ceremony#client-implementations since it's how I got there. probably it can help avoiding confusions.
i'll check later if can generate the test vectors with the sequencer repo.)

**jsign** 18:53
<@427491045308235776>, cool, just suggested removing it if that might be "abandoned" as mentioned. but if the intention is to still generate correct output, i'll be interested in your opinion about that `potPubKey` value generation whenever you check it tomorrow since sounds like that shouldn't be working with the sequencer. (no rush)

**bridge-bot** 18:55
<kevaundray> > <kevaundray>  Yep no problem, there was a nasty bug in the sequencer’s cryptography back when I did run the tests against it, so it could be that that was why it was passing.

Will let you know (re @kzg_ceremony_bot: <ignacio (jsign)> @Kev, cool, just suggested removing it if that might be "abandoned" as mentioned. but if the intention is to still generate correct output, i'll be interested in your opinion about that `potPubKey` value generation whenever you check it tomorrow since sounds like that shouldn't be working with the sequencer. (no rush))

**jsign** 22:07
I've changed the test-vector generating code to use `ethereum/kzg-ceremony-sequencer`, https://github.com/jsign/kzg-ceremony-test-vectors/commit/7e8df17f4b12ce8e9b04c8d1240287f5b45bb0ea
Got the same taus as calculated by `crate-crypto/small-powers-of-tau` . Now `potPubKeys` are looking good. 👍


### 2023-01-03

**trent_vanepps** 00:35
lol from 2019!

https://twitter.com/trent_vanepps/status/1080205812675563521

**hyunggi_dsrv** 04:07
I want to participate in KZG ceremony. What should I check? 
https://blog.ethereum.org/2022/12/15/kzg-ceremony-grants-round
Will I check the above page and apply it?

**kevaundray** 15:02
Checked this and yep I think it should be returning the degree-1 element and not the degree-0 in general

**jsign** 17:21
thanks <@427491045308235776>  for verifying it. created a pr to fix it https://github.com/crate-crypto/small-powers-of-tau/pull/4. left a note there recommending the other repo if there's any other external reader.

**bridge-bot** 17:22
<kevaundray> Merged, thank you ser

**jsign** 21:42
question to double check: is https://ceremony.ethereum.org/#/record working as expected?
I've searched for some ethereum addresses from the transcript (https://kzg-ceremony-sequencer-dev.fly.dev/info/current_state) but they don't seem to appear in the website.
maybe there're two test environments?

**bridge-bot** 22:02
<nicoserranop> Hi Ignacio! :) The frontend sequencer we are using right now is: https://sequencer.ceremony.ethereum.org/info/current_state

This is the server that would be used in production and in the next couple of days we would reset the transcript.

The fly.dev server was our initial testnet. We are expecting to have loads of requests so we migrate it to a more powerful machine

**bridge-bot** 22:03
<trent_vanepps> > <trent_vanepps>  if you see the fly.dev URL anywhere in documentation, please forward so we can update it! (re @kzg_ceremony_bot: <ignacio (jsign)> question to double check: is https://ceremony.ethereum.org/#/record working as expected?
I've searched for some ethereum addresses from the transcript (https://kzg-ceremony-sequencer-dev.fly.dev/info/current_state) but they don't seem to appear in the website.
maybe there're two test environments?)

**jsign** 22:31
<@992497067878518875>, great, thanks for the clarif!

**jsign** 22:33
<@420951281910284289> , yes, I got it from the apiSpec yaml file: https://github.com/ethereum/kzg-ceremony-specs/blob/af0f7f39dc4096c8446dab1f6e7d2d5657663997/apiSpec/sequencerApi.yml#L13
So both URLs listed there should probably be deleted and we should add https://sequencer.ceremony.ethereum.org
If you want I can create a PR to change it (if that's the correct change).

**jsign** 22:34
Pretty useful that we're using the same URL today for devnet as the future mainnet one... I can remove a `--devnet` flag I added to my client to distinguish envs.


### 2023-01-04

**stefanbratanov** 08:28
out of interest, will the test ceremony output be used for any of the public testnets like sepolia or goerli?

**bridge-bot** 08:45
<CarlBeek> > <CarlBeek>  Thanks for bringing this up @jsign, I fixed these URLs in https://github.com/ethereum/kzg-ceremony-specs/pull/44 (re @kzg_ceremony_bot: <ignacio (jsign)> [reply]: <@420951281910284289> , yes, I got it from the apiSpec yaml file: https://github.com/ethereum/kzg-ceremony-specs/blob/af0f7f39dc4096c8446dab1f6e7d2d5657663997/apiSpec/sequencerApi.yml#L13
So both URLs listed there should probably be deleted and we should add https://sequencer.ceremony.ethereum.org
If you want I can create a PR to change it (if that's the correct change).)

**bridge-bot** 10:10
<CarlBeek> Heads up: I just reset the sequencer & its transcript & re-enabled the min-nonce check and disabled multi-contributions again. This is so we can test all the checking infrastructure as well as the reset process. I wil re-enable multi-contribution later this week

**arnaucube** 11:33
I was able to contribute using the same tau (and by consequence the same potPubKey) in all of the 4 sub-ceremony contributions. Is this the expected behavior from the Sequencer? (I ask this because some days ago there was a conversation in this chat mentioning that potPubKeys should be different for each one of the four sub-ceremony contributions)

**trent_vanepps** 13:44
> I am having troubles to contribute using Ethereum address. I tried Metamask and Frame with multiple addresses with history but after signing in Sign-In with Ethereum I am always redirected back on the home page and URL contains an error ?code=AuthErrorPayload%3A%3AUserCreatedAfterDeadline&error=user+created+after+deadline. No issues using Github

another error sent to me after the reset, assuming this is related? maybe we need better error messages

**bridge-bot** 13:46
<CarlBeek> yeah, error handling seems to be poorly handled right now. my understanding <@992497067878518875> <@405860945018093609> is that we have custom error handling & messages, but they don't come up for me in either FF/chrome/safari

**bridge-bot** 14:00
<nicoserranop> I will check out the error handling right away 😊. @CarlBeek what is the min-nonce check date and how many txs do a wallet need?

**bridge-bot** 14:09
<Marcin> > <Marcin>  There's nothing technically stopping you from using the same tau for all sub-ceremonies (re @kzg_ceremony_bot: <arnaucube> [reply]: I was able to contribute using the same tau (and by consequence the same potPubKey) in all of the 4 sub-ceremony contributions. Is this the expected behavior from the Sequencer? (I ask this because some days ago there was a conversation in this chat mentioning that potPubKeys should be different for each one of the four sub-ceremony contributions))

**bridge-bot** 14:09
<Marcin> the discussion above concerned an issue where you'd get the same pot pubkeys despite using different taus

**arnaucube** 14:10
oh cool! thanks for the clarification ^^

**bridge-bot** 14:11
<CarlBeek> but please do use different taus for your own implementation, it is important for the security assumptions of the ceremony

**arnaucube** 14:15
perfect, yes, I updated the implementation this morning when I became aware that the taus were not different (as a sidenote, I saw it thanks to the ceremony website which displays the latest contributors with generated images for each potPubKey, really cool!, which in my case all the 4 images were the same due the tau being repeated). Thanks for the answers ^^

**bridge-bot** 14:20
<Marcin> > <Marcin>  Assuming we're running at the default params, you need an address with a nonce of at least 4 at block 15565180 (unless @CarlBeek has set it to something else?) (re @kzg_ceremony_bot: <Trent> > I am having troubles to contribute using Ethereum address. I tried Metamask and Frame with multiple addresses with history but after signing in Sign-In with Ethereum I am always redirected back on the home page and URL contains an error ?code=AuthErrorPayload%3A%3AUserCreatedAfterDeadline&error=user+created+after+deadline. No issues using Github

another error sent to me after the reset, assuming this is related? maybe we need better error messages)

**bridge-bot** 14:21
<CarlBeek> currently it is >=3 at block 15537393 (merge block)

**jsign** 15:52
<@550420431744794624> , the specs currently says:
> To pass the assessment, the account will require a nonce ≥ 3 on mainnet at block height 14500000 (Around 1 Apr 2022).
https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/sequencer/contributorQualification.md#authentication-by-ethereum-account
Surfacing just in case (not sure if 15537393 is temporary, or maybe the spec should change)

**jsign** 16:52
Hey, while going the extra mile in my client to verify the transcript (not mandatory, but I was tempted), I got into a rabit hole reg ECDSA EIP-712.
The worst case conclusion from this situation is that the sequencer might be generating wrong ECDSA signatures (!), the best case conclusion is that there might be a bug in `go-ethereum` logic.

I did a more detailed explanation of this situation which ended up being too long to share in Discord.
Please see here: https://hackmd.io/@jsign/kzg-ceremony-eip712-problem

**bridge-bot** 18:45
<nicoserranop> > <nicoserranop>  This looks interesting, I feel that `Type[ ]` in EIP-712 is representing a type itself (which in code I think the standard is to use the first letter in uppercase). But it is not saying that the JSON attribute should be first letter uppercase. I think the standard in JSON attributes is to have the first letter in lowercase.

Therefore I am inclined that a change in `go-ethereum` to accept first letter lowercase might be the solution. But as you said, it might spark a discussion hahaha (re @kzg_ceremony_bot: <ignacio (jsign)> Hey, while going the extra mile in my client to verify the transcript (not mandatory, but I was tempted), I got into a rabit hole reg ECDSA EIP-712.
The worst case conclusion from this situation is that the sequencer might be generating wrong ECDSA signatures (!), the best case conclusion is that there might be a bug in `go-ethereum` logic.

I did a more detailed explanation of this situation which ended up being too long to share in Discord.
Please see here: https://hackmd.io/@jsign/kzg-ceremony-eip712-problem)

**bridge-bot** 21:16
<CarlBeek> > <CarlBeek>  yup definitely should be cleaned up, thanks (re @kzg_ceremony_bot: <ignacio (jsign)> <@550420431744794624> , the specs currently says:
> To pass the assessment, the account will require a nonce ≥ 3 on mainnet at block height 14500000 (Around 1 Apr 2022).
https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/sequencer/contributorQualification.md#authentication-by-ethereum-account
Surfacing just in case (not sure if 15537393 is temporary, or maybe the spec should change))

**bridge-bot** 21:23
<CarlBeek> Thanks for the detailed write-up @jsign! Definitely something worth looking into, the check in geth seems strange to me given the lack of the requirement in the EIP, but I also think it should be capitalised in the file to better match typing patterns. I need to do a bit of thinking as to whether to change the type name as doing so would break signatures on the post-audited (but not further updated) version of the front-end.


### 2023-01-05

**jsign** 15:28
I've finished the first version of my KZG ceremony client... I've contributed to the current sequencer, and things are looking fine.

To highlight here some feats apart from the obvious client contribution:
- Allows verifying the powers of tau calculation from the currently provided transcript from the verifier. People could also use this client as a verification angle for the current transcript. I think it's a good offer to the community.
- Apart from using CSRNG for secrets entropy, it supports two opt-in external sources of entropy: the drand network, and an arbitrary URL provided by the user. The latter was inspired by a talk with <@686695036733227017>  which is planning to contribute to the ceremony with cats entropy :). The idea is to provide a separate client to use your creative entropy source if you can at least offer it in a simple HTTP server endpoint. [I explain how this works in the README too]

I put some reasonable effort into explaining this client and how to use it in the README targeted for users, so I'd appreciate it if anyone wants to give it a read and provide any feedback 😄 
https://github.com/jsign/go-kzg-ceremony-client
(I haven't shared in twitter yet; for now sharing here if something can be improved)

**trent_vanepps** 16:29
how they sealed the recent Namada Ceremony

https://twitter.com/namadanetwork/status/1605538847378395137

**trent_vanepps** 18:42
this is really cool!! appreciate your consideration for extra features

will you be giving it a special name? i've added it to the Resource Repo here: https://github.com/ethereum/kzg-ceremony/blob/main/README.md#client-implementations

**bridge-bot** 18:43
<CarlBeek> Yeah a really awesome implementation 👍

**jsign** 18:43
giving it a name is probably the hardest part  :P so no ideas!

**bridge-bot** 18:47
<CarlBeek> > <CarlBeek>  fortunately we don't need to seal the ceremony, just stop it at a certain point. (re @kzg_ceremony_bot: <Trent> how they sealed the recent Namada Ceremony

https://twitter.com/namadanetwork/status/1605538847378395137)

**trent_vanepps** 18:48
yah, i know it's not completely necessary.

**bridge-bot** 18:59
<CarlBeek> 🚨 The sequencer URL is now `seq.ceremony.ethereum.org` 🚨

This change was implemented so as to have a CDN infront of the `/info/` API endpoint as despite the machine being very beefy, <@131476523050860545> realised that we could saturate the 10gig line requesting the `current_state`.


### 2023-01-06

**stefanbratanov** 10:10
Hi Carl regarding this change I am getting `Failed to deserialize query string: missing field code` when authenticating with github now. Probably the callback url needs updating on the GitHub auth side.

**bridge-bot** 10:13
<CarlBeek> Yup, very possible. Looking into it now

**bridge-bot** 10:14
<CarlBeek> Yup, still using the old GH OAuth keys, will update shortly

**stefanbratanov** 10:22
great thx

**bridge-bot** 10:44
<CarlBeek> Sign in with GH should be fixed now

**bridge-bot** 11:31
<CarlBeek> We're doing some heavy maintenance on the sequencer for the rest of the day today, expect interruptions in service

**bridge-bot** 13:38
<CarlBeek> Ok, maintenance over, everything should just remain up now

**abdel2285** 16:28
Hello everyone, please i have a question   regarding subgroup_check   i did some research but i couldndt figure out since i am in the learning phase in the cryptography field how can i do subgroup check for g1 & g2 points  i am trying to write a client implementation using javascript any help will be much appreciated, thanks in advance

**bridge-bot** 16:30
<CarlBeek> welcome, your efforts are appreciated! are you writing your own crypto or are you using an existing BLS library?

**abdel2285** 16:32
i am trying to use BLS library by NPM , but i don't see that it provide a method for this check

**bridge-bot** 16:33
<CarlBeek> is there anything about point or group checks? which library?

**abdel2285** 16:35
the library is bls-signatures / NPM but nothing mentioned about point or group checks

**jsign** 16:57
Looks like you'd be getting that for free whenever you deserialize a point in G1/G2.
That JS library is using these bindings from a C++ codebase https://github.com/Chia-Network/bls-signatures/tree/main/js-bindings
And in the deserialization logic, it does a if the point is a valid point in the subgroup: https://github.com/Chia-Network/bls-signatures/blob/main/src/elements.cpp#L23-L27
Probably if you avoid any API reg deserialization that is suffixed with `XXXUnchecked(...)`, you'll be fine.
(Warn: I don't have a clue about this library, just did a skim now)

**jsign** 17:00
Under that logic, seems like:
```
 var g1 = BLS.G1Element.from_bytes(g1Bytes);
 var g2 = BLS.G2Element.from_bytes(g2Bytes);
```
would do the check automatically, and fail otherwise.
(I don't know much about JS... maybe error handling is done with exceptions? (sad!))

**bridge-bot** 17:01
<CarlBeek> i haven't looked into their particular code base, but as @jsign says, many libs to this check when points are deserialised.

**trent_vanepps** 17:44
might be cool to get a contribution guide on here: https://ethglobal.com/guides

**abdel2285** 17:50
thank you all for your time , i will try my best to figure it out


### 2023-01-09

**harpocryptes** 15:07
Who knows if https://github.com/ethereum/kzg-ceremony-specs/blob/master/apiSpec/sequencerApi.yml is up to date?
It looks to me like some of that spec does not match what I get from seq.ceremony.ethereum.org

**trent_vanepps** 16:04
which parts are you noticing to be different?

**harpocryptes** 16:07
For instance the receipt in ContributionReceipt:

description: "serialized JSON (to avoid unordered keys) with properties: id_token: { sub: string, nickname: string, provider: string, exp: u64 }, g2: [string] "

What I actually get: "identity" and "witness"

**harpocryptes** 16:12
There's also an "ecdsaSignature" in BatchContribution which is not specified (received an empty string as the value)

**trent_vanepps** 22:23
https://twitter.com/aliatiia_/status/1612570208484433920?s=20


### 2023-01-10

**_exponent_** 11:46
Hey <@420951281910284289> , Cryptosat team submitted two grant applications to contribute using our satelites. Both for unique source of randomness and powers of tau implementation using <@774033563732541451>'s code.

We've submitted office hours request too and would super appreciate if you could be available for short feedback session 🙏🏻

**carlbeek** 12:13
<@774033563732541451> There is a PR to geth to resolve the unnecessary capitalisation check. Thank you so much for finding it and pointing it out.

**carlbeek** 12:16
<@394031843667607563> (and other grant applicants to whom we haven't gotten back to yet), sorry for not getting back to you regarding the grant stuff yet. We have been extremely busy trying to get the ceremony ready to launch (maybe even this week 🤫 ). Definitely keen to workshop something with you guys we should be doing the first round of responses next week.

**_exponent_** 21:30
Thanks <@550420431744794624>


### 2023-01-11

**aragirtas** 09:16
Hello everyone! I have questions about the special contribution phase. I wonder what it will be look like. I mean, let say there will be 10 different implementations, how will they be sequenced and who will decide the order of the special contributions? How will be the hand over - take over process of the contribution data between different sequencers? <@427491045308235776><@420951281910284289>

**aragirtas** 09:20
Another silly question is what do you mean by "custom / bespoke BLS implementations" in the KZG Ceremony Grant Round announcement. Do you mean BLS curve or the BLS signature?

**paulmillr** 15:03
What do I need to do to receive BLS grant for noble-curves?

The spec is unclear. Is there a repo that has exact inputs - outputs - test vectors that must pass?

**trent_vanepps** 15:14
this will be after the **General Contribution Period** which starts on friday and is planned to run until March 13. 

the **Special Contribution Period** is intended to acommodate two cases: contributions from unique implementations, and unique entropy generation

it will likely use the token/slot assignment approach used by other ceremonies in the past. meaning: you sign up ahead of time, and have a specific slot length (eg. 6 hours) to generate entropy and submit. assigning slots and passing data between participants will be the same as the general period, the Sequencer will handle it

ℹ️  more details and expected timelines here https://notes.ethereum.org/x8QpRx1iSXKR2gNknqezZQ?view#Special-Contribution

**aragirtas** 15:21
I thought that in the special contribution phase each contributor might run its sequencer. Ok, there will be only one sequencer, and it is the same sequencer in both public and special contribution phases. Thanks a lot <@420951281910284289>!

**trent_vanepps** 15:22
of course - feel free to ask any other questions as they arise!

**aragirtas** 15:23
How about my second question about BLS? Do you mean the curve or the signature scheme?

**trent_vanepps** 15:31
leaving that one for <@550420431744794624> 🙂

**mariusvanderwijden** 15:33
BLS12-381 curve I guess

**bridge-bot** 15:53
<CarlBeek> yes, i mean the curve.

**aragirtas** 17:23
BTW, let me make it clear. I thought that there might be multiple sequencers because of this: https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/sequencer/contributorQualification.md#sequencer-handover

**trent_vanepps** 19:39
thanks, it's a leftover from early iterations of the Ceremony


### 2023-01-12

**carlbeek** 11:17
Thanks, <@909182140481142825> I updated that in the specs here: https://github.com/ethereum/kzg-ceremony-specs/pull/47


### 2023-01-13

**carlbeek** 15:00
The KZG Ceremony just went live and everything seems to be going fantastically! This has been a massive amount of work over a time period much longer than I think any of us expected, but thank you so much to everyone here for the effort they put into this project, I am extremely proud of what we have achieved!

A huge shout out to Nico Serrano, Geoff Lamperd and Chiali Takamichi Tsutsumi from Privacy & Scaling Explorations, Remco Bloemen, Marcin Kostrzewa, Grzegorz Świrski and Philipp Sippl from Worldcoin, Rafael Matias, and Parithosh Jayanthi from EF DevOps, in addition to Kevaundray Wedderburn, Marius Van Der Wijden, Daniel Knopik, Ignacio Hagopian, Antonio Sanso and Paul Wackerow amoung many others for doing an incredible amount of work to enable this Ceremony.

**logarithmicrex** 15:14
Congrats <@550420431744794624> ! I've been folllwing the ceremony for a while now and I am so excited we've reached this day! The interface is incredible and the experience is awesome. I have never been so excited to wait in 600 minute queue before!! Congrats to the entire team for such a special way to do this!

**protolambda** 15:16
Awesome work on launching the KZG ceremony! The lobby is getting larger and larger, maybe someone from the project can communicate what happens if you quit the lobby, how the sequencer is performing, etc.?

**logarithmicrex** 15:32
Interesting... I just switched browser tabs for a moment and came back and the kzg ceremony had logged me out. Made me resign back in (both times) and dropped me back in the lobby. I assume I lost my place in line?

**bridge-bot** 15:51
<protolambda> I wonder if there's even a line. I joined the lobby about 45 min ago. Worth it though, can stick around for days to contribute my entropy. Hope others don't get turned away by the wait time

**bridge-bot** 15:51
<CarlBeek> there isn't, the next person is chosen at random from the Lobby

**trent_vanepps** 15:54
lobby is random

sequencer is pretty beefy, i think it can handle many 10ks of lobby participants

**parithosh** 15:59
sequencer awaits your challenge
[attachment: Screenshot_2023-01-13_at_16.59.27.png]

**mariusvanderwijden** 16:00
Can we make the participants in the lobby mine monero?

**bridge-bot** 16:01
<nicoserranop> > <nicoserranop>  😂 (re @kzg_ceremony_bot: <MariusVanDerWijden> Can we make the participants in the lobby mine monero?)

**bridge-bot** 16:04
<trent_vanepps> do you have a link to the talk you and geoff did?

**bridge-bot** 16:06
<CarlBeek> this one? https://www.youtube.com/watch?v=Z2jR75njZKc

**bridge-bot** 16:06
<trent_vanepps> oops haha wrong chat, correct response

**bridge-bot** 16:06
<trent_vanepps> thanks

**jessepollak** 16:19
congrats on the launch y'all - incredible work.

**trent_vanepps** 18:06
thank you! excited to broadcast even more in the coming weeks, 470 contributions is rookie numbers, we gotta pump them up 🙂

**trent_vanepps** 18:07
credit goes to everyone involved in making this happen

**jessepollak** 18:27
is the 1215 minute wait time estimate right? there were 390 people in the lobby when i did it and it only took like 15m until it said success?

**bridge-bot** 18:32
<nicoserranop> > <nicoserranop>  Inside the lobby participants are taken at random. In the worst case you would need to wait 1215 minutes until the whole lobby is chosen (re @kzg_ceremony_bot: <jessepollak> is the 1215 minute wait time estimate right? there were 390 people in the lobby when i did it and it only took like 15m until it said success?)

**protolambda** 18:36
Times can vary wildly, 15 min is relatively low. Not everyone is lucky with the random selection. I was in the lobby for about 2.5 hours total. With a lobby that went from 100 to 300+ participants. And we're at 400+ now, so it may take a while. Worth it though 🙂

**chaserxy** 18:37
hey, three questions:
1. what is the exact cut-off time for public contributions?
2. which client has the lowest hardware requirements?
3. is there a client that allows adding manual input to the randomness? asking for a friend who likes dices

**bridge-bot** 18:39
<CarlBeek> 1) 192 seconds (but entropy is collected before you start contributing, so it doesn’t count towards that time)
2) no idea, it will depend on the hardware and how optimised the crypto library is for that architecture 
3) i believe all of them do

**trent_vanepps** 18:40
we're also giving a pessimistic, naive measure: 3 minutes per lobby member

in practice it takes ~30 seconds per contrib, and ranges between 20s -1min

**bridge-bot** 18:42
<CarlBeek> contributions are taking 45s on average

**trent_vanepps** 18:43
we're also troubleshooting some sequencer timing issues which some participants are experiencing

> The call to sequencer came too early. Submit an issue in Github

**chaserxy** 18:44
carlbeek, thanks. for my 1st question, I meant the global deadline, but I think I managed to decipher the numerology there and it's 2023-03-13t13:13:13z

**trent_vanepps** 19:00
more context on timelines:

Open contribution period: (2 months jan 13 - march 13) anyone shows up, pings the server with their randomness, selection from the lobby is random

"Special" contribution period (1 month): we will work with participants to schedule a slot for their implementation or unique randomness contribution where a special accomodation is needed (eg. blowing up an airgapped computer post contribution)

post special, reverts back to open contribution until Cancun / 4844 goes live

https://notes.ethereum.org/@CarlBeek/kzg_ceremony_timelines

**jsign** 20:33
Two UX improvements in https://github.com/jsign/go-kzg-ceremony-client done some minutes ago: 1. honor the sequencer rate limiting waiting 30s and not 15s to ask for our turn, 2. nicier message if your session-id got expired and have to log-in again (might happen with people got bored waiting and would retry later when it has expired; so just explain them that you should login again).
pull again the repo, or download the new release binaries if you're planning to use the client.

**angelbattles** 20:42
It would be nice to let people in the lobby know that the next person will be chosen randomly. It would also be nice to know that one person is chosen every minute. 

Overall, congrats to everyone who made this happen. It's such a cool feeling for individuals to be able to contribute to making this secret number

**bridge-bot** 20:42
<kobigurk> finally waiting in the lobby :)

**bridge-bot** 20:42
<kobigurk> curious about the messaging in the site btw - it sounds to me as if the contribution is already done and I'm just waiting to submit

**bridge-bot** 20:42
<kobigurk> intentional?

**bridge-bot** 20:56
<glamperd> > <glamperd>  Yeah, that word 'submit' is doing a lot of work. (re @kobigurk: curious about the messaging in the site btw - it sounds to me as if the contribution is already done and I'm just waiting to submit)

**bridge-bot** 20:57
<kobigurk> heh

**bridge-bot** 20:57
<kobigurk> how could you? don't you need the latest state to do most of it?

**bridge-bot** 21:04
<kobigurk> deleted the previous message to rephrase - where can I read what it does before the turn arrives?

**bridge-bot** 21:11
<glamperd> you mean this?
[attachment: file_16.jpg]

**bridge-bot** 21:11
<kobigurk> yeah

**bridge-bot** 21:50
<iejx0> > <iejx0>  Interested in this 👀 (re @kobigurk: deleted the previous message to rephrase - where can I read what it does before the turn arrives?)

**trent_vanepps** 22:06
noted, we're working on some copy improvements like this!

**jsign** 22:36
did my contribution (using my client)! 😁 
my waiting time was 2hs

**bridge-bot** 23:08
<CarlBeek> Awesome stuff @jsign!

**bridge-bot** 23:08
<CarlBeek> We just had the 1000th contribution: https://twitter.com/CarlBeek/status/1614036430912917505

**bridge-bot** 23:17
<trent_vanepps> lol jinx
[attachment: file_17.jpg]

**bridge-bot** 23:18
<trent_vanepps> > <trent_vanepps>  jinx

https://twitter.com/trent_vanepps/status/1614038815294849026?s=20 (re @CarlBeek: We just had the 1000th contribution: https://twitter.com/CarlBeek/status/1614036430912917505)

**bridge-bot** 23:18
<CarlBeek> loll

**robocopsgonemad** 23:24
is the signing via github working? my contributing tab is open in the background, and periodically errors out, prompting me to sign again w/github.

**robocopsgonemad** 23:26
it's waaaaaaay over the 3 minutes described above

**robocopsgonemad** 23:28
error is: `{"code":"TryContributeError::AnotherContributionInProgress","error":"another contribution in progress"}`

**trent_vanepps** 23:29
lol yes, that's the happy case for just computation

**trent_vanepps** 23:29
it's hard to predict how large the lobby will be, participants are selected randomly from it

**trent_vanepps** 23:29
we're looking into these signouts, thanks for reporting


### 2023-01-14

**plasmapower** 01:32
Not a huge issue but I think the Infura key used by the web ui isn't valid

**plasmapower** 01:32
the only thing I've found that this affects is ENS lookups

**quiark** 02:15
I probably got the same problem? Except that I signed in with ethereum, with my primany ENS addr and now it's asking me to sign in again with a different one? That's a problem for collecting POAP

**_exponent_** 02:16
Thanks for the update! 

Exciting the ceremony has started 🦾

**trent_vanepps** 04:00
scroll getting in on the action

https://twitter.com/Scroll_ZKP/status/1614107337865981957?s=20

**trent_vanepps** 04:04
https://twitter.com/songadaymann/status/1614040503892250626?s=20

**bridge-bot** 06:32
<frozenfire89> https://twitter.com/thefrozenfire/status/1614145957574369282

**bridge-bot** 07:51
<frozenfire89> FYI, the IPFS interface linked to from ceremony.ethereum.org, /ipfs/bafybeihzogihryvljuwim2vh2n3rqderrkbiaguzu3fq4m4zhjtcm6xb3u, has a tweet sharing widget which uses the text "test KZG Ceremony". I see my contribution indexed by the sequencer, so that version is otherwise seemingly "production".

**bridge-bot** 08:12
<frozenfire89> Also, random tidbit:

`watch -n 30 'export KZG_STATE_CID=$(ipfs urlstore add https://seq.ceremony.ethereum.org/info/current_state) && ipfs pin add $KZG_STATE_CID && ipfs files cp -p /ipfs/$KZG_STATE_CID /kzg-ceremony/'`

`watch -n 60 'export KZG_INDEX_CID=$(ipfs files stat /kzg-ceremony --hash); ipfs name publish --key kzg-ceremony /ipfs/${KZG_INDEX_CID}'`

`/ipns/k51qzi5uqu5dk256wdrekuojymv5qto9ve07ntkellqhoqe9dvkdbitpzgogpx`

**bridge-bot** 08:13
<frozenfire89> I'm indexing the distinct versions of the sequencer state on IPFS, every 30 seconds, and publishing them over IPNS. If anyone wants to analyze the state changes that I've managed to capture over time.

**bridge-bot** 08:13
<glamperd> > <glamperd>  The IPFS build was from a pre-launch commit that still had that test text. We should rebuild with updated version soon. (re @frozenfire89: FYI, the IPFS interface linked to from ceremony.ethereum.org, /ipfs/bafybeihzogihryvljuwim2vh2n3rqderrkbiaguzu3fq4m4zhjtcm6xb3u, has a tweet sharing widget which uses the text "test KZG Ceremony". I see my contribution indexed by the sequencer, so that version is otherwise seemingly "production".)

**bridge-bot** 08:51
<glamperd> We're seeing a jump in activity the past few hours. Currently 2300 in the lobby!
[attachment: file_18.jpg]

**vintageavocado** 09:03
Hope it's real and not someone griefing with airdrop farm addresses to slow down the queue 😅

**stefanbratanov** 10:16
I also managed to contribute using my own implementation https://github.com/StefanBratanov/chotto The UX of the official UI is great though, good job!

**stefanbratanov** 10:26
I got very lucky, took me 10 minutes 😀

**ryg9705** 12:22
Are contributions included at a constant rate? Like one per 10 minutes, which would put an upper bound on the number of contributions that can be included within 2 months? Of course assuming that the queue stays constantly full.

**douya6414** 12:25
yes

**bridge-bot** 12:35
<CarlBeek> yeah, it seems to be taking 35.6 seconds per contribution on average, so there is a max we can achieve in two months. we will extend the ceremony contribution period beyond 2 months if not everyone has had an opportunity to contribute. to me that means having the queue be empty (or very short) several times

**bridge-bot** 12:36
<CarlBeek> i want everyone in our community to feel like they had a fair opportunity to contribute

**jessepollak** 13:37
I got signed out the first time I tried with signing in with wherein m Ethereum so likely applies to both. hope we can get that fixed!

**jessepollak** 13:38
so awesome how much excitement there is to participate

**trent_vanepps** 15:06
Yeah there’s a blacklist for anti-dos measures. Will keep investigating, appreciate the patience

**trent_vanepps** 15:06
Oo yeah that’s basically instant!

**randomishwalk** 15:19
Hey all! How do we get notified when it is our turn to contribute for the KZG ceremony? the estimated wait time for the lobby right now is ~7 days and growing

**randomishwalk** 15:19
I’m doing it on the IPFS client on windows desktop so idk if that might have anything to do with it. That poor sequencer has much work to do 🤭

**aragirtas** 16:00
Hi all! Congrats for the great work! 
I understand that you guys are quite busy, but I have questions on writing our own client. 
<@420951281910284289>  Is there a way to test our client? Can we use existing sequencer? Or, will you determine a time interval for client tests? Is there any documentation specifying client test?

**trent_vanepps** 16:27
There’s no queue, participants are chosen randomly from the lobby. We’re working to troubleshoot the issues some are experiencing getting dropped from the lobby, appreciate the patience

**wackerow** 18:48
Congrats everyone! Super exciting to see all the people who want to participate

**randomishwalk** 19:15
Ohh i see! So assuming I should leave my computer on and browser up and running until I get selected? (I will do so and just see what happens)

**ryg9705** 19:20
Yes

**cbvalidator** 19:21
mine running for almost 18 hrs. still `waiting to be submitted`

**ryg9705** 19:25
I was in the lobby with around 400 yesterday night and got selected while I was sleeping.

**cbvalidator** 20:00
i guess same thing happened with me. there were 350ish yesterday when I joined

**trent_vanepps** 20:07
yes, exactly correct!

**mikesnewname** 21:19
Hi im doing the KZG Ceremony, and it failed earlier and asked me to use a different address. I've begun again on the same address, any idea what happened?

**randomishwalk** 21:25
This is so cool. Must've required a ton of thoughtful planning and work.

And I see the issue I was having now. It didn't even submit and ask for either wallet connection or Github -- IPFS wasn't loading properly! Good reminder to self that IPFS doesn't play nice with a lot of anti-virus / network firewall software out there. It took me so long to figure out that was the issue 😆

**mikesnewname** 22:10
I got this again after waiting. What can i do?
[attachment: Screenshot_2023-01-14_at_23.09.26.png]

**mikesnewname** 22:16
Is doing it through github that much different to doing it through mainnet

**mikesnewname** 23:10
I used scroll testnet now after requesting funds and bridging and doing swaps, to have transactions on the network, hopefully this will help it work this time


### 2023-01-15

**paulmillr** 00:39
What’s the worst thing that can happen if someone gains access to ef ceremony servers that receive contributions?

Would it basically mean kzg is broken?

**paulmillr** 00:40
For example, can they replace all ceremony contributions with their own, and keep secrets to themselves?

**trent_vanepps** 01:57
we're working through an issue that might be the cause, hope to have it live soon

**trent_vanepps** 01:58
i dont believe the Sequencer ever actually sees the secrets, they are generated and computed over locally

but someone else should confirm

**paulmillr** 01:59
They don’t see secrets but I am not talking about seeing secrets.
I’m talking about rogue sysadmin taking over Sequencer, then replacing all contributions with his

**paulmillr** 02:00
For which they will keep secrets.

**trent_vanepps** 04:36
that would require all of the 3k people who are already participants to not check the final output before it goes into cancun

**bridge-bot** 04:40
<kobigurk> Trusting a ceremony output requires social proof - so watch out for tweets and other attestations of contributions

The ceremony output should (and I imagine already does) include a way to verify a specific attestation is indeed a part of the ceremony, as the ceremony commits to a chain of public keys

**bridge-bot** 05:39
<kobigurk> To be used whenever someone thinks the ceremony is a queue
[attachment: file_19.jpg]

**bridge-bot** 07:30
<CarlBeek> > <CarlBeek>  one of the benefits of contributing using an ethereum address is that we can prove who participated as you sign your contribution. this way when we see the final output we can see that eg. paulm.eth participated and a rogue sysadmin couldn’t fake that (re @kzg_ceremony_bot: <paulm> [reply]: They don’t see secrets but I am not talking about seeing secrets.
I’m talking about rogue sysadmin taking over Sequencer, then replacing all contributions with his)

**bridge-bot** 07:40
<frozenfire89> Where are the ceremony transcripts saved? Can that data be pushed to IPFS, so that it can be replicated for safety?

**bridge-bot** 07:40
<frozenfire89> Reading the sequencer code, it looks like they're stored on disk somewhere?

**bridge-bot** 07:40
<CarlBeek> sure you can pull it from https://seq.ceremony.ethereum.org/info/current_state

**bridge-bot** 07:44
<frozenfire89> > <frozenfire89>  That's the shared transcript, yeah? I'm interested to know if each individual contribution is persisted (re @CarlBeek: sure you can pull it from https://seq.ceremony.ethereum.org/info/current_state)

**bridge-bot** 07:46
<CarlBeek> but they're not helpful as they have to build on each other. keeping the intermediate transcripts around only helps you fork the ceremony from an arbitrary point

**bridge-bot** 07:47
<CarlBeek> > <CarlBeek>  you'd always want to build on the latest transcript. this information is all you need to run your own sequencer & ceremony (re @CarlBeek: sure you can pull it from https://seq.ceremony.ethereum.org/info/current_state)

**bridge-bot** 07:47
<CarlBeek> this is sufficient and necessary

**bridge-bot** 07:48
<frozenfire89> I'm interested in auditing the execution of the ceremony.

**bridge-bot** 07:48
<frozenfire89> I'm persisting the state changes of the shared transcript, to watch that contributions aren't getting backed out, for instance.

**bridge-bot** 07:48
<CarlBeek> sure, then just keep pulling from `info/current_state`

**bridge-bot** 07:49
<frozenfire89> Is there truly no value in the incremental transcript data, for auditing? I'm not saying that I think there is, but it's not obvious why there's no such value.

**bridge-bot** 07:51
<frozenfire89> For instance, knowing the state of the ceremony at each point in time, and whether anyone managed to include bias in that step of the output.

**bridge-bot** 07:52
<frozenfire89> I've thought about generating a contribution that tries to bias the powers to specific weird values (e.g. selecting tau to result in a power being 0 in the finite field).

**bridge-bot** 07:52
<CarlBeek> but we can't know that from just the information they send the sequencer. also then they basically didn't improve the ceremony, they didn't make it worse. the trust assumption is still only that one person honestly participated

**bridge-bot** 07:54
<frozenfire89> The discussion of why it might not be useful is interesting, but my question is more - does that data get persisted, and if so, where might I find it?

**bridge-bot** 07:54
<frozenfire89> Consider me a glutton for useless data.

**bridge-bot** 07:54
<CarlBeek> so, if someone manages to set it to zero, that means that they knew the secrets of all the people who have contributed to the ceremony before them. (which means they are in cahoots with the person who sets it to zero)

**bridge-bot** 07:55
<CarlBeek> > <CarlBeek>  no i don't think it is persisted. but that information is contained within the `running_products` in the `info/current_state` (re @frozenfire89: The discussion of why it might not be useful is interesting, but my question is more - does that data get persisted, and if so, where might I find it?)

**bridge-bot** 07:56
<CarlBeek> but you're welcome to dm me your questions.

**bridge-bot** 07:56
<frozenfire89> Appreciated. I'll dig into the witness data. Thank you. :)

**bridge-bot** 08:00
<kevaundray> > <kevaundray>  Should probably keep questions like this in the open — there were also documents written at the beginning referencing and rationalising the approach taken, so if something was missed it would be good to update them (re @CarlBeek: but you're welcome to dm me your questions.)

**mikesnewname** 08:04
Ok thank you cause i've tried like 5 times and done 1000's of transactions on mainnet and even started doing transactions on scroll after it didnt work the first couple of time

**bridge-bot** 08:09
<frozenfire89> > <frozenfire89>  Maybe I'm misunderstanding something, but I didn't think that there was some MPC involved that prevents you from knowing your output. My understanding was just that you take the state of the powers in the shared transcript, you rotate them by tau, and provide an MPC transcript that you performed the operation correctly. (re @CarlBeek: so, if someone manages to set it to zero, that means that they knew the secrets of all the people who have contributed to the ceremony before them. (which means they are in cahoots with the person who sets it to zero))

**bridge-bot** 08:09
<frozenfire89> So you can select a tau that results in an output of a specific value for one of the parameters.

**bridge-bot** 08:15
<kobigurk> Let’s say you have input point A and desired output B and you can generate t such that A+tG=B

That means you can solve dlog of B-A

If you also know s such that B=s*G, then you can solve dlog of A, etc etc

**bridge-bot** 08:19
<frozenfire89> > <frozenfire89>  Is that in support of being able to select an output (in a reasonable amount of time), or against it? (re @kobigurk: Let’s say you have input point A and desired output B and you can generate t such that A+tG=B

That means you can solve dlog of B-A

If you also know s such that B=s*G, then you can solve dlog of A, etc etc)

**bridge-bot** 08:20
<kobigurk> Against

**bridge-bot** 08:20
<kobigurk> I don’t think you can select a desired output

**pietro395** 11:21
Guys, this Is the best way to follow updates on the ceremony?

**bridge-bot** 11:44
<CarlBeek> you may get flooded with messages, but you will get all the updates 😅

**potuz** 16:35
Hi, is there tooling to check that my contribution was included and is compatible with the current status of the ceremony?

**ryg9705** 17:28
<@755590043632140352> Shouldn't it be enough to search your github handle or ETH address here? https://ceremony.ethereum.org/#/record

**potuz** 17:33
That means I trust the sequencer to have included those contributions in the final state. I want to grab the poststate of my contribution, presumably the public part of  every single ulterior contribution and the final state and check that I can locally obtain that final poststate

**jsign** 17:54
In the client I created for the ceremony, I created a separate `verify-transcript` command that pulls the transcript from the sequencer and do some checks to know if things are looking ok.
It validates that all the `potPubkeys` in the transcript (there's one per contribution), form a valid tau first power. This is done taking the `runningProducts` present in the transcript, and doing the pairing checks with all encrypted secrets from contribution.

That validation proves that the "tau first power" is indeed the multiplication of each contribution secret. With that, at least you're sure the first power is correctly calculated.

After that, I double check that the rest of the powers are coherent with that taus first power, so t^2, t^3, ... etc are the correct powers of tau.

If you want to run the client `verify-transcript` yourself, it's quite easy, see -> https://github.com/jsign/go-kzg-ceremony-client#verify-the-current-sequencer-transcript-ourselves

**potuz** 17:55
Thanks, this is precisely what I wanted. This and the appearance of my contribution in the transcript is enough to make this trustless

**kevaundray** 18:18
Attesting is a two step process, the first step while the ceremony is ongoing is attesting to contributing and the second step once the ceremony has completed is attesting that your contribution has been included in the final state.

The sequencer _could_ accept your contribution while the ceremony is ongoing and then once it is completed, produce a state which does not include your contribution

**potuz** 18:18
That's why I'm asking for the above tool

**trent_vanepps** 18:20
nico also wrote a script to help with this

**plasmapower** 18:22
One great thing about this is that the sequence signs your contribution, so if you download the receipt, that's practically good enough
Because if you could provide a signature for a contribution that didn't make it into the final result, the ceremony would probably be restarted or something

**kevaundray** 18:22
Oh I misread, I thought you wanted it during the ceremony. 

There _should_ be a link post ceremony which will index all contributions and allow you to verify after the fact and probably various tools like Ignacio's since verification after the fact is quite easy

**trent_vanepps** 18:25
<@992497067878518875> can you share the link here?

**kevaundray** 18:26
I don't know if the ceremony would be restarted, I say this because even if the sequencer has their signing keys compromised, you can still have an honest contribution and verify it. It's possible that that is what is decided though

**plasmapower** 18:27
True, it might not be restarted, it might just be continued on an honest sequencer giving people another chance to get in

**potuz** 18:27
Perhaps these can be pinned here or added to the website <@420951281910284289> ? Parties may want to track that the ceremony is advancing correctly

**nicoserranop** 18:32
https://github.com/zkparty/trusted-setup-frontend/tree/main/validate_receipt


The link is in one of FAQs for the public: "how can I verify the output of the ceremony"?

**trent_vanepps** 18:48
Two scripts to help Ceremony participants verify they are included 🔥 

<@992497067878518875> -  https://github.com/zkparty/trusted-setup-frontend/tree/main/validate_receipt
<@774033563732541451> -  https://github.com/jsign/go-kzg-ceremony-client#verify-the-current-sequencer-transcript-ourselves

**plasmapower** 20:31
I think the first one verifies that the sequencer said they were included and signed for it, but not that it's actually in the transcript

**0xyicheng** 20:45
I wrote a thread about KZG Ceremony. 
Congratulations! We're on our way to something amazing

https://twitter.com/ChrisYicheng/status/1614717999726092289?s=20&t=52U7JFBiTLjGW3lLf-OOYw

**trent_vanepps** 21:49
great thread, just RTd


### 2023-01-16

**mikesnewname** 09:35
Is it working yet. I had been trying for days and continuously getting this. I have 100's of transactions on mainnet. Someone mentioned it may have been a bug. just checking if i should try again now
[attachment: Screenshot_2023-01-15_at_09.01.09.png]

**skylenet** 10:09
It’s a known bug. There’s currently a problem which makes your login session invalid if your browser fails to query the sequencer once. This is not intended and should hopefully be fixed soon. 

Right now you need to make sure that your internet connection is very stable and that your computer never goes to sleep. I’ve also noticed that some browsers reduce activity if your screen is locked, so might be also worth it to keep the screen unlocked.

But IMO, the best would be to wait for the fix.

**mikesnewname** 12:33
Thanks alot man, i'm gonna wait it out then. good to know its a known issue

**mikesnewname** 12:33
Good name btw ha.

**trent_vanepps** 17:32
https://twitter.com/trent_vanepps/status/1615038925382221856?s=20&t=2dNxq06mj2nX_oe80GZwtA

**bridge-bot** 17:33
<kobigurk> currently stuck on a "double sign" page :(

**bridge-bot** 18:43
<kobigurk> we found a workaround thanks to <@992497067878518875> :)

**ulerdogan** 18:54
I've contributed to the KZG ceremony in the first day, but now I can't see in the contributors list. I remember I see in the list just after my contribution is completed, and I could tweet about my contributions. 
Can be any problem in the list?

**bridge-bot** 18:55
<CarlBeek> what happens when you search for your ethereum address/github handle here: https://ceremony.ethereum.org/#/record

**bridge-bot** 18:58
<nicoserranop> > <nicoserranop>  What is your address / github handle ? (re @kzg_ceremony_bot: <tux> I've contributed to the KZG ceremony in the first day, but now I can't see in the contributors list. I remember I see in the list just after my contribution is completed, and I could tweet about my contributions. 
Can be any problem in the list?)

**ulerdogan** 19:00
I searched with my Ethereum address and it can't find any record: `0x55aed0ce035883626e536254dda2f23a5b5d977f`

**bridge-bot** 19:02
<CarlBeek> are you sure you participated with that address? did you download a contribution receipt (`data.json`) at the end of the process?

**bridge-bot** 19:04
<CarlBeek> also when on "the first day" because the ceremony only started at 13:13 UTC and many contributed before then (and got deleted because of it).

**ulerdogan** 19:09
Yes, I checked my address from the template tweet and it's at 1.08 pm UTC. It might be before than the main start. I don't have the json file. Thanks.

Why did it has restarted at 13.13? Was the first one a test?

**mariusvanderwijden** 19:13
My contribution also got lost by the restart :(

**bridge-bot** 19:13
<CarlBeek> Ok, glad we got to the bottom of that. I hope you'll contribute again when you have some free time. 👍 also good on you for checking that your contribution is included in the ceremony, these kinds of checks are important to verify the ceremony ran correctly.

the launch time was always set to 13:13 UTC on the 13th. I liked the meme of all the 13's. unfortunately this got lost in communication to a few people along the way and they excited started announcing "ceremony start" before that was actually the case

**trent_vanepps** 19:54
yes, there was a big "Test Ceremony" text at the landing page we had hoped communicated that 😅 

but you have +2 months to be included now

**ulerdogan** 19:55
Now, I can't stay synced to the website while waiting my turn. It log outs me after a few mins. Nice to hear I have lots of time 🤣

**trent_vanepps** 19:55
yep, we hope to have a fix for the logout issue tomorrow!

**ulerdogan** 19:57
Thanks!

**jsign** 22:20
related to the logout problem, someone reported a similar problem in my client: https://github.com/jsign/go-kzg-ceremony-client/issues/6
Looks like the same thing, so I'll ping him tomorrow whenever gets fixed. 
<@420951281910284289> , from your last message sounds like the solution might be clear, but if helps looks like the sequencer returns a 504 status code before the logout.

**trent_vanepps** 22:45
this is the fix if you'd like to reference: https://github.com/ethereum/kzg-ceremony-sequencer/pull/176


### 2023-01-17

**hyunggi_dsrv** 07:09
Hello guys,
I have a question about user authentication.
When implementing it, can I get user authentication on Twitter ID instead of wallet or github?

**grgwgrgw** 13:00
just fyi - just tried again now (on Brave desktop + MM) and still getting "Unknown user" error

**superlouis.eth** 13:42
Hello everyone! I successfully managed to contribute to the KZG after multiple failed attempts on browser and only a few minutes with the go client. I have the impression that the lobby is not really a queue, but an open room where everyone sends contributions at regular intervals and if you're lucky enough you'll be included, is that right? 
That would mean that if you leave and come back, with your browser, you don't actually "lose" your spot, you'll have the same odds of being included
(I would like to onboard more people into the ceremony)

**bridge-bot** 13:43
<CarlBeek> Hey Louis, great that you got your contribution in. Your understanding of the lobby is correct, that is why we named it a lobby, not a queue.

**mikesnewname** 14:10
thanks, im hoping it will be fixed this week. I'll try again. Thanks for update

**mikesnewname** 16:42
still failing damnit
[attachment: Screenshot_2023-01-17_at_17.41.56.png]

**arnaucube** 19:20
hi, until this morning things were working fine, but now I'm getting the following error when trying to authenticate with github:
```
{"code":"AuthErrorPayload::UserAlreadyContributed","error":"user already contributed"}
```
but I didn't contributed, and looking for my github handle in https://ceremony.ethereum.org/#/record doesn't seem to be included neither there.
Did this happened to somebody else or has there been some change in the sequencer lately?

**trent_vanepps** 21:59
yeah, i'd wait until the fix is live - or you can come back in a week!

**grgwgrgw** 23:30
after seeing <@404953591254614016> comment above I've been trying the Go client (Ethereum path) today and that's also not working. does the pending fix cover that also? 
only want to know when I should check back again, thanks!


### 2023-01-18

**superlouis.eth** 07:52
Do you get an error ?

**mikesnewname** 09:29
Thanks man, will try in a week

**grgwgrgw** 13:01
yeah,  times-out: "*Waiting for our turn failed (err: wrong or expired session-id, login again with the sequencer), retrying in 30s*". Tried a few times

**grgwgrgw** 13:02
Get this error after a few hours of trying.
Just kicked it off again now (13:00). Still running (16:15). Still running (19:15).

**superlouis.eth** 19:51
Looks like this issue: https://github.com/jsign/go-kzg-ceremony-client/issues/6
If so it should also be fixed next week. 
I guess I got lucky when I tried the go client!

**jsign** 21:29
Yep, we're waiting for the sequencer fix. Looks like that bug gets triggered on long waiting times. I also used this client (for obv reasons? ha) for my contribution and didn't get the problem. But it it was quite early and only had 2hs of waiting time.
(thx for the support btw)


### 2023-01-19

**dv8s** 02:08
`Summoners show their integrity by unlocking with an address that has at least three sent transactions.` is it three or is it four? https://github.com/ethereum/kzg-ceremony-sequencer/blob/c45389dc06e6b84d3f6a7171a8e6d5c51da9ad68/src/oauth/ethereum.rs#L14 nonce would reach 4 once the EOA has sent 4 transactions (counting from 0)? or is that source code not pertinent or maybe the default is overridden somewhere? Just asking. ty

**irtvkljcl63** 10:26
Hi,

My browser crashed few days ago during the submission and now I keep getting

"This wallet has already contributed to the ceremony"
while the address is not in the contributions transcript.

How can I reuse the same wallet?

**arnaucube** 10:36
↑ similar thing happened to me (with a go client), here the full msg

**jsign** 11:44
which client are you using?

**jsign** 12:11
Well, probably doesn't matter since it was reported above that this also happened in the browser.
Looking at the code of the sequencer (not an expert, just skimming), this can happen if when was your turn of contributing you didn't make a successful submission (being the contribution invalid, or I think also not submitting by the deadline (e.g: browser crashed, disconnected from network, or similar).
In that case, you're registered by the sequencer, but you will not be in the transcript (since you didn't make a contribution).

That error is returned if `has_contributed(...)` returns `true` (In https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/src/storage.rs#L152-L194), which is an local SQL database in the sequencer. 
So probably both (irtvkjcl63 & arnacube) are in the SQL table, but clearly not in the transcript (since you don't see your user/addr in the ceremony transcript which is a separate thing). That `expire_contribution(...)` is called in these "error situations" where you won't be in the transcript.

Maybe it can be useful if the ceremony webpage, when looking at contributions, can also lookup in the SQL table; so this situation of "Is in the `contributors` table, but not in the transcript" can show some message "You got your turn, but no contribution was successful" instead of not showing anything which could be confusing.

**carlbeek** 12:17
Yup, I agree with <@774033563732541451>'s analysis here, in order to prevent the ceremony from being DOS attacked, the sequencer stops people from contributions again if they tried to do so in the past and failed when they were handed the Powers of Tau.

We will flush this "Blacklist" at some point (to account for honest participants), but for now you should either wait for use annother account

**arnaucube** 12:30
this one: https://github.com/arnaucube/eth-kzg-ceremony-alt

**arnaucube** 12:33
Cool, thanks for the explanation <@774033563732541451>  ^^
And thanks <@550420431744794624> for the context on the reason (and the hope on flushing the blocklist to allow contributors like me hehe)

**jsign** 12:33
Oh, nice. Didn't know that one existed. Very cool.

**irtvkljcl63** 13:26
Thank you for your answers. I will wait for the blacklist flush.

**zemse** 18:25
Really wish to contribute, what are the average wait times for successful contributors these days?
Also if i just keep this tab open in my mac and focus on work entire day, if I am not paying attention to this, would it fail? Is there any manual interaction required from me when I get selected for contribution?
[attachment: Screenshot_2023-01-19_at_6.17.05_PM.png]

**bridge-bot** 18:28
<dankrad> there is no manual interaction required, if you leave the tab open it should succeed!

**trent_vanepps** 19:01
this is related to anti-DOS mechanisms, we are looking into how to address this issue!

**trent_vanepps** 19:03
lol why is the screen black? are you using something to make everything dark mode?

**robocopsgonemad** 19:25
i'm putting together a propsal for a unique entropy source
should I try to commit to 256bits of entropy or 1024 or what?  more is better I assume, but whats the minimum to be useful?
or is it all lost in the noise of the bajillion contributors anyway?

**zemse** 20:56
yea just using a plugin called dark reader

**carlbeek** 22:03
The subgrop size (`r=52435875175126190479447740508185965837690552500527637822603658699938581184513`) for BLS12-381 is ~255 bits so adding more entropy than that is superfluous assuming it has no modulo bias with respect to `r`.  How the bias plays into this depends on the interface you are using (for example, the hosted interface at `ceremony.ethereum.org` stretches then entropy to 384 bytes to ensure cryptographically small modulo bias). So depending on the interface you use, ideally at least ~255 bits, but more (may) help reduce bias.

**robocopsgonemad** 22:12
awesome, thank you!


### 2023-01-20

**tmiychao** 17:35
Are there any other conditions for contributing address other than nonce height? I am trying to use an address, few years old, nonce 80+ but it gets `"error":"user created after deadline"`

**trent_vanepps** 17:51
hm weird. it's possible your SIWE/ MM login is still using an address you meant to replace

**tmiychao** 18:07
Switched from MM to Frame and now it works, thanks!

**mikesnewname** 20:45
Is it working yet you think? Gonna try doing it again


### 2023-01-21

**bridge-bot** 09:57
<CarlBeek> We just updated the sequencer to include a fix which should stop some users being logged out so frequently. This required flushing the lobby, so everyone is going to have to log in again

**bridge-bot** 09:57
<CarlBeek> The PR that was just merged for the curious: https://github.com/ethereum/kzg-ceremony-sequencer/pull/176

**trent_vanepps** 10:16
https://twitter.com/trent_vanepps/status/1616741191957073922?s=20&t=M3XtciUFAekyG861xiIU6A

**grgwgrgw** 17:14
*It's our turn! Contributing...
Contribution ready, took 4.59s
Sending contribution...
Success!*
👍

**trent_vanepps** 17:47
glad you made it through, nice!


### 2023-01-23

**sky.cactus** 10:49
Was there an external audit of the ceremony by an independent third party?  If so, what components did the audit cover?

**sky.cactus** 10:49
Are there any plans for audits of the ceremony or any of the components in the future?

**trent_vanepps** 13:21
https://twitter.com/trent_vanepps/status/1617478777721831424

**trent_vanepps** 13:22
general resources: https://github.com/ethereum/kzg-ceremony

Audits specifically: https://github.com/ethereum/kzg-ceremony#audits

one from SECBIT on just the crypto portion of things in Aug '22, Sigma Prime audited the interface and Sequencer in Nov '22

**sky.cactus** 13:23
Any plans on getting an external party to audit the UI?  Feels critically important given that is the piece of code that is actually in charge of disposing of toxic waste I believe.

**carlbeek** 13:25
That was covered by the SigP one

**beyond_yan** 23:21
<@420951281910284289> <@774033563732541451> 
* Regarding the special contributions phase - will it be supported through the sequencer API as well?
* What is the timeout for providing the updated contribution.json once you get the current state from the sequencer?

**jsign** 23:41
- I think so (but Trent might confirm)
- Looks like its 480s (https://github.com/ethereum/kzg-ceremony-sequencer/blob/master/fly.toml#L21).


### 2023-01-24

**beyond_yan** 00:41
Thanks <@774033563732541451> .
Would it be possible to increase it significantly for special contributions?

**beyond_yan** 00:43
At Cryptosat, we'd like to generate the contribution aboard one of our satellites, which might require more time depending on some operational logistics.

**mariusvanderwijden** 12:40
Sry for being stupid, whats the url for the live sequencer?

**bridge-bot** 12:40
<CarlBeek> > <CarlBeek>  ☝️ (re @CarlBeek: 🚨 The sequencer URL is now seq.ceremony.ethereum.org 🚨

This change was implemented so as to have a CDN infront of the /info/ API endpoint as despite the machine being very beefy, <@131476523050860545> realised that we could saturate the 10gig line requesting the current_state.)

**trent_vanepps** 14:28
yes, definitely we can increase the slot time!

**beyond_yan** 14:59
That'd be great.

**beyond_yan** 15:00
<@774033563732541451> Is it normal that the go-kzg-client is waiting for more than 12 hours now to contribute?

**jsign** 15:05
Yes, waiting time is independent of the client since depends on the lobby size which is still quite big. https://ceremony.ethereum.org/ at the top has some max estimated waiting time: that should be the same for all clients.

**beyond_yan** 16:35
Got it. Thanks <@774033563732541451>


### 2023-01-26

**harchy33** 00:47
https://twitter.com/xofee3/status/1618406659659038720?s=46&t=ypDFg2W7ukirid5D7tpEEg

**harchy33** 00:48
I have build a marble machine to generate random numbers 😉🕯️

**trent_vanepps** 06:51
So cool! I asked on the tweet as well, but how do you keep the generated randomness secret?

**harchy33** 09:04
Thanks !  I transfer from my serial port to the ceremony.  When I close the communication the secret is gone.


### 2023-01-27

**liladvaita** 21:06
howdy! am trying to run a version of the sequencer container (https://hub.docker.com/repository/docker/ethereum/kzg-ceremony-sequencer/general) using a testnet RPC locally first (and eventually an endpoint on fly.io) for testing an alternative client implementation im helping write and was wondering if anyone had run into this permission denied error
[attachment: Screenshot_2023-01-27_at_2.59.31_PM.png]

**bridge-bot** 21:08
<nicoserranop> > <nicoserranop>  Hey! 😊 could you try downloading the initialTranscript.json in the sequencer directory and rename it "transcript.json"? (re @kzg_ceremony_bot: <liladvaita> howdy! am trying to run a version of the sequencer container (https://hub.docker.com/repository/docker/ethereum/kzg-ceremony-sequencer/general) using a testnet RPC locally first (and eventually an endpoint on fly.io) for testing an alternative client implementation im helping write and was wondering if anyone had run into this permission denied error
https://cdn.discordapp.com/attachments/974028042257190933/1068638117453627422/Screenshot_2023-01-27_at_2.59.31_PM.png)

**liladvaita** 21:59
i think this may be a docker issue. is this the file you are referring to? https://github.com/ethereum/kzg-ceremony-specs/blob/master/initialContribution.json

**bridge-bot** 22:00
<nicoserranop> Sorry I thought I send you the link, it is this one https://github.com/NicoSerranoP/kzg-ceremony-specs/blob/master/initialTranscript.json

**bridge-bot** 22:01
<nicoserranop> Transcript is the one used in the sequencer, contribution is the one send to the client. They are basically the same but contribution is missing some attributes that the transcript has

**liladvaita** 22:05
oh of course my mistake thanks for sending this. is the expectation to use `docker run -v /localpath/initialTranscript.json:/transcript.json` to inject this file into the container?

**bridge-bot** 22:09
<nicoserranop> > <nicoserranop>  Yes! I think so, is there a way to set the env variables?


If not, I created this tutorial on how to run the sequencer locally. It could help you out understanding what env vars you need: (re @kzg_ceremony_bot: <liladvaita> oh of course my mistake thanks for sending this. is the expectation to use `docker run -v /localpath/initialTranscript.json:/transcript.json` to inject this file into the container?)

**bridge-bot** 22:12
<nicoserranop> 0. Run it in Ubuntu (if you use Windows try WSL) 
1. Install Rust (https://www.digitalocean.com/community/tutorials/install-rust-on-ubuntu-linux) 
2. Install SQLite (https://www.digitalocean.com/community/tutorials/how-to-install-and-use-sqlite-on-ubuntu-20-04) 
3. Clone the repo (https://github.com/ethereum/kzg-ceremony-sequencer) 
4. Create the local db running `sqlite3 sequencer.db` and `sqlx database create`
5. Create SIWE credentials by sending a POST request to https://oidc.signinwithethereum.org/register with body 
{ 
    "redirect_uris": [ 
        "http://localhost:3000/auth/callback/eth"
        ] 
} 
 . Copy id and secret 
6. Create a Github OAuth app here https://github.com/settings/developers and get id and secret 
7. Set the following env variables 
export GH_CLIENT_SECRET=XXXXXXXXXXXXXXXXXXXXXXXXXXX 
export GH_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXXX 
export ETH_RPC_URL=YOU_CAN_USE_YOUR_INFURA_URL_HERE 
export ETH_CLIENT_SECRET=XXXXXXXXXXXXXXXXXXXXXXXXXXX 
export ETH_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXXX 
export DATABASE_URL=sqlite:sequencer.db 
export ETH_REDIRECT_URL=http://localhost:3000/auth/callback/eth 
export GH_REDIRECT_URL=http://localhost:3000/auth/callback/github 
 
# This is for testing/development only 
export ETH_MIN_NONCE=0 
export MULTI_CONTRIBUTION=true 
 
8. Run the sequencer with cargo run -- -vvv

**liladvaita** 22:33
awesome thanks for putting this together -- super helpful! in step 5 are we sure we should be also including     "http://localhost:3000/auth/callback/github"  as an arg to siwe?

**bridge-bot** 22:34
<nicoserranop> > <nicoserranop>  No, you don't need it x_x. I will edit the message (re @kzg_ceremony_bot: <liladvaita> awesome thanks for putting this together -- super helpful! in step 5 are we sure we should be also including     "http://localhost:3000/auth/callback/github"  as an arg to siwe?)


### 2023-01-28

**irtvkljcl63** 13:14
Thank you! It finally did work (<@709429996468305980> you may try again as well)

**arnaucube** 14:57
awesome thanks!

**beyond_yan** 19:27
<@420951281910284289> and team, any updates on reviewing grant proposals for special contributions?

**trent_vanepps** 22:47
we recently reset the blacklist, may have been related! glad you were included

**trent_vanepps** 22:47
we reviewed the ones we had last week and will be replying next week!


### 2023-01-31

**beyond_yan** 18:17
Thanks for the update <@420951281910284289> !


### 2023-02-01

**vishady** 19:44
hi! i was curious--when you hit the `/lobby/try_contribute` endpoint and the sequencer is ready for the user to contribute, what is stopping the user from sending the previous transcript back with the request body of `/contribute`?

**vishady** 21:03
to clarify, could a potential bad actor update the transcript by claiming that their entropy is the identity?

**bridge-bot** 21:04
<dankrad> A bad actor can just contribute any entropy (including the identity) and publish it. This is not an attack vector

**bridge-bot** 21:11
<dankrad> such a contribution does not increase the security of the setup but it also doesn't decrease it. The security is based on there being at least one contribution which destroyed the entropy irrevocably, and having some people contribute with trivial entropy (which you cannot prevent) does nothing to reduce security other than crowding out honest contributors

**vishady** 21:12
this makes sense, thanks!!!

**bridge-bot** 21:12
<CarlBeek> yup, only the point at infinity is not allowed


### 2023-02-02

**darkstaff88** 10:34
Hey guys! i participated in KZG ceremony, it says that my address has already contributed but i can't see it in contributions list. Has anyone faced such a problem?
[attachment: image.png]

**potuz** 11:24
The search box in ethereum.org does not find anything for "kzg" and not a single relevant link for "ceremony"

**bridge-bot** 12:51
<nicoserranop> > <nicoserranop>  It might be caused by the blacklist. If the sequencer gave you a spot to contribute and you took more time than expected (3 min) then it would include your address in the blacklist to prevent spam attacks.


We are flushing out the list every down and then, I could tell how when it is done so you can safely contribute again 😊 (re @kzg_ceremony_bot: <Darkstaff88> Hey guys! i participated in KZG ceremony, it says that my address has already contributed but i can't see it in contributions list. Has anyone faced such a problem?
https://cdn.discordapp.com/attachments/974028042257190933/1070653336069607514/image.png)


### 2023-02-03

**pavignol** 08:55
Hey everyone! I made a C++ client for the ceremony: https://github.com/PatriceVignola/cpp-kzg-ceremony-client
It supports most features, including BLS/ECDSA signing. How can I add it to the list of clients on https://github.com/ethereum/kzg-ceremony ? Should I just make a PR?
Thanks!

**bridge-bot** 08:56
<CarlBeek> Great work @pavignol! Yes please, a PR would be great!

**pavignol** 09:21
Great, thanks! I made a PR https://github.com/ethereum/kzg-ceremony/pull/28

**bridge-bot** 09:23
<CarlBeek> Merged, thanks Patrice


### 2023-02-04

**trent_vanepps** 18:08
https://twitter.com/_corn_potage/status/1621933101084708864?s=20

**trent_vanepps** 18:08
might be worth adding to the FAQ, gotten this a few times


### 2023-02-05

**victorfr** 19:51
I'm getting forwarded to this link, is it legit? https://oidc.signinwithethereum.org/

**bridge-bot** 23:09
<nicoserranop> > <nicoserranop>  Yes! It is the Sign In With Ethereum web application that allows you to login in the sequencer lobby (re @kzg_ceremony_bot: <thermic> I'm getting forwarded to this link, is it legit? https://oidc.signinwithethereum.org/)


### 2023-02-06

**victorfr** 08:03
Ah, thanks. Seeing it for the first time, it looks a bit shady, and there isn't so much info when you search about it :D


### 2023-02-09

**dinomuuk** 15:42
hi sorry for silly question. the "secret" we submit must be in numbers? or anything will do?

**mariusvanderwijden** 15:47
depends on the client, you can submit anything on the website (it will turn your input into a number anyway)

**trent_vanepps** 16:19
can be letters or numbers, most important is that it should have some random characters that you can't remember. the secret should be discarded!

**dinomuuk** 16:20
thanks. will continue wait to be chosen now

**mikesnewname** 17:13
Hey guys how do we see our KZG badge i completed it, how do we see the receipt online

**bridge-bot** 18:32
<CarlBeek> you should see your ethereum address/github in the transcript, you can search for it here: https://ceremony.ethereum.org/#/record


### 2023-02-10

**cheechyuan.eth** 02:02
Hi, in https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/participant/participant.md#signing-the-contributions

```
eth_address_to_identity(identity).encode()
github_handle_to_identity(identity).encode()
```

maybe im missing something but i cant seem to find out how the eth address and github handle is converted to identity. could someone help me out on this?

**bridge-bot** 06:47
<CarlBeek> here’s that function definition: https://github.com/ethereum/kzg-ceremony-specs/blob/master/docs/cryptography/contributionSigning.md#identity

**trent_vanepps** 13:49
cool dappnode support! 

https://twitter.com/eduadiez/status/1623963202500304896?s=20

**mikesnewname** 14:44
Hi guys i completed the KZG ceremony about 2 weeks ago or more, but cant find my contribution on the page now.

**mikesnewname** 14:46
Yeah its not showing there

**mikesnewname** 14:47
Heres the record. But when i put in my ethereum address its not there
[attachment: 0e5baabc-aa4d-4a40-a1d2-f3cc6a5329fe.jpg]

**pietjepuk** 14:54
[attachment: image.png]

**pietjepuk** 14:56
I think you pressed the "unlock with Github" button, not the "Unlock with Ethereum" button. Otherwise you Participant ID would've shown an address no?

**mikesnewname** 15:09
damnit.. damn!!!!

**mikesnewname** 15:10
would it work in the same way, would it be seen as attached to my eth address to?

**pietjepuk** 15:11
If you go through the process again, but this time used an Ethereum address, there's nothing linking your two contributions

**pietjepuk** 15:12
unless you use something like `mikew2479.eth` of course

**mikesnewname** 15:12
as in alot of protocols are using it to register multipliers for airdrops

**mikesnewname** 15:12
nope 😦

**mikesnewname** 15:24
Are you sure if you mint on github its not traceable to your mainnet pass?

**bridge-bot** 15:25
<CarlBeek> nope, nothing linking your github and ethereum addresses. if you really want a POAP at the end, you'll need to contribute with an eth addy

**mikesnewname** 15:26
Damn ok. Wish they didnt have the github option

**bridge-bot** 15:29
<CarlBeek> this is why we deemphasized the GitHub option on ceremony.ethereum.org
[attachment: file_20.jpg]

**trent_vanepps** 15:37
interesting. which ones have you heard of using it for airdrops?

**mikesnewname** 15:37
Have i still got time.

**mikesnewname** 15:37
Lens potentially using it as a multiplyer

**mikesnewname** 15:38
Theres speculation alot of them are

**trent_vanepps** 15:38
the first open contribution period is open until March 13, then Special period (for grants), then again for Open contribution until 4844 is ready to go live

**mikesnewname** 17:46
Thank you! i've left my computer running it hopefully it works

**mikesnewname** 20:32
Should i just leave it running continuously or should stop and try every couple of hours, what is the best method?

**pietjepuk** 21:36
Run it when you would've been online anyway

**pietjepuk** 21:36
Don't leave your PC running just to stay in the lobby. Just wake up the next day and log in again.


### 2023-02-11

**dinomuuk** 03:39
Tried 2 days 6 hours each at lobby.no luck selected. There is at least 2k people waiting all time.

**mikesnewname** 08:10
Yeah I have no idea what to do either

**mikesnewname** 08:10
friend of mine was logging in and out and one day it worked in 3 hours

**mikesnewname** 08:10
they got lucky

**.funkyenough** 11:51
I tried contributing a few times before with SIWE and had no luck. Now requesting new session returns "Session has already logged in" and just freezes there.

**hyunggi_dsrv** 13:30
Hey guys!
Can I participate in kzg ceremony several times with the same github ID?

**carlbeek** 13:46
nope, only once. also what would be the point, you’ve already added entropy?

**hyunggi_dsrv** 13:48
Actually, I'm implementing the KZG ceremony client.
I wanted to test if the client actually worked.

**hyunggi_dsrv** 13:49
The dev sequencer endpoint is the same, right?

**carlbeek** 13:49
ooh cool! the best is probably to run a copy of the sequencer locally

**carlbeek** 13:50
yes it is and that allows multiple contributions

**hyunggi_dsrv** 13:51
You're saying I can try many times to the dev sequencer, right?

**carlbeek** 13:52
yes

**hyunggi_dsrv** 13:53
Thank you!  It sounds great!

**plasmapower** 21:20
<@360491619402776577> I've made some more improvements to your client, particularly, it was saving the previous state of the ceremony to disk instead of the new contribution https://github.com/dknopik/towers-of-pau/pull/7

**mariusvanderwijden** 21:20
Thanks, will take a look tomorrow!


### 2023-02-12

**hyunggi_dsrv** 08:50
We are testing at `https://kzg-ceremony-sequencer-dev.fly.dev`.
I sent a request for `/contribute` and a 422 error responded.

**hyunggi_dsrv** 08:51
What does 422 error mean?

**gaohongxiang** 14:36
I've been running it for two or three days straight and today I get an error saying my address has already been contributed. But I don't get to the success page and can't find my contribution. This error stops me when I try to re-enter, what should I do?

**pietjepuk** 14:38
If past questions on this are any indication, you are entering the wrong info when searching for your contribution. E.g. you're entering your address when you used Github to sign in.

If you have the receipt of your contribution, others can check as well.

**gaohongxiang** 16:02
I used my wallet to participate in this ceremony, and I also know that I did not complete the contribution ceremony. Now what I want to do is to re-enter the ceremony, but when I sign, it keeps saying that this wallet has completed the contribution, preventing me from re-entering. I don't know how to solve this problem.


### 2023-02-13

**jsign** 00:11
I think the answer to this question https://notes.ethereum.org/@vbuterin/proto_danksharding_faq#What-does-the-KZG-trusted-setup-look-like needs to be updated to reflect that now `n_2 = 65`.
(not exactly sure who can edit this document; sending here if someone might know)

**cheechyuan.eth** 12:49
Hi another question. I see that the contributions in json is given in hex (G1 and G2). may i know how is it represented? is it similar to eip2537 where the hex is a concatenation of x and y affine coordinates?

**bridge-bot** 12:56
<CarlBeek> no, it’s just the affine x coordinate, but with an extra few bits representing which y coordinate: https://github.com/zkcrypto/pairing/blob/34aa52b0f7bef705917252ea63e5a13fa01af551/src/bls12_381/README.md#serialization

**cheechyuan.eth** 14:47
ah thanks for clearing it up for me

**cheechyuan.eth** 14:58
~~btw could you point me to the specs which describes this? cant seem to find it~~

**nightcrawler9100** 17:54
I didn't see any acceptance..but now when I try to sign in it shows I have already contributed...how to verify??? Bcoz in the contributors list, I don't see my github I'd .


### 2023-02-14

**jsign** 12:39
Do we know how participants in _phase 2_ will contribute regarding the _flow_ of contribution?
As in, _phase 1_ (now) we have this login+polling+send through some APIs provided by the sequencer.

How is this going to work for _phase 2_?  Maybe only Github/EthAddrs are whitelisted for login and the flow is the same? 
Or maybe each _phase 2 contributor_ will have an upfront reserved slot or specially assigned token?

[Context for my question: I'm helping a phase2 participant on using my client with some extra changes for his use-case. Maybe it will be useful for others too]

**robocopsgonemad** 15:30
i'd like to present this for review, am looking for comments and suggestions for improvements to a special contribution process. https://hackmd.io/@RoboCopsGoneMad/Bk3zqWDij


### 2023-02-18

**pavignol** 10:59
When using try_contribute right now, some people receive a 403 cloudfront error or a 503 error. Does that mean that the user is getting rate limited or is the server getting overloaded? The official "rate limited" code for this endpoint is 400 but maybe the firewall is acting as a second layer?


### 2023-02-19

**hoorash2113** 15:09
Hello when I try to contribute it says that you have contributed already but when I was waiting for the submission i got an error and i didn't got any acceptance.
Now what's the solution my address is not in the record

**benjieming** 16:55
I'm in the same situation as you, someone answer us, what is this all about? Is that considered a success or not? If it is considered successful? Why can't I check the records? Thanks!

**benjieming** 16:57
[attachment: image.png]


### 2023-02-20

**catwith1hat** 10:43
Is the web interface using HTML5 LocalStorage, and if so is the material in there toxic? My Chrome profile dir gets automatically backed up and put into long-term storage, so toxic material is potentially unscrubbable for my contribution.

**bridge-bot** 20:31
<CarlBeek> yup, it means roughly the same number of people joining the lobby as are contributing ~1 per minute

**skylenet** 21:33
Yes, both are due to rate limiting

**bridge-bot** 22:12
<nicoserranop> > <nicoserranop>  Hi there! We are using sessionStorage to store data momentarily in the browser. After you complete your contribution, all this get deleted. It is also deleted when you close the tab :) (re @kzg_ceremony_bot: <catwith1hat> Is the web interface using HTML5 LocalStorage, and if so is the material in there toxic? My Chrome profile dir gets automatically backed up and put into long-term storage, so toxic material is potentially unscrubbable for my contribution.)


### 2023-02-21

**catwith1hat** 08:32
nicroserranop: Thank you for the answer! I presume that sessionStorage is persisted on disk, right? And I also presume that sessionStorage contains toxic data while waiting in the lobby before the contribution?

**catwith1hat** 08:32
_should just grab a CLI client and redo the process._

**trent_vanepps** 21:35
some people have had better luck with CLIs!

https://github.com/ethereum/kzg-ceremony#client-implementations

**c_jacksparo** 22:09
Will a POAP be given out?


### 2023-02-22

**bridge-bot** 04:05
<nicoserranop> > <nicoserranop>  Yes! Toxic waste is stored until you get your chance in the lobby (only then you can use it to compute your contribution). Using a CLI would be better in your particular case 😊 (re @kzg_ceremony_bot: <catwith1hat> nicroserranop: Thank you for the answer! I presume that sessionStorage is persisted on disk, right? And I also presume that sessionStorage contains toxic data while waiting in the lobby before the contribution?)

**spacetractor** 09:21
15 days without luck 😬 hoping to get in before this ends

**bridge-bot** 11:49
<CarlBeek> but the probability of that happening is reasonably low. with a queue if you dropped offline you'd be sent to the back of the queue. (and your browser automatically puts tabs to sleep)

**bridge-bot** 12:25
<CarlBeek> so after 72 hours, your probability of being included is only 41% (with 5k people in the lobby)

**bridge-bot** 12:29
<CarlBeek> with the current lobby size, after a week, your probability of being included is ~75%

**bridge-bot** 13:13
<CarlBeek> All browsers put tabs to sleep

**bridge-bot** 13:18
<CarlBeek> not really, i’m afraid

**bridge-bot** 15:13
<CarlBeek> just that neither will help you with the tab-sleeping issue. running one of the CLI options on a destop/server/rpi etc is your best bet if you're worried

**plasmapower** 16:51
When we reach the end of the ceremony, could we just disable new logins but let anyone with a session continue?

**plasmapower** 19:54
It should be easy enough to do that via a cloudflare rule I think

**huweiwei** 20:42
I check My wallet. But nothing is show.what is the problem?

**huweiwei** 20:43
[attachment: 7b1e19e9-7d69-42f6-af4a-eaa03333fbba]

**huweiwei** 20:47
[attachment: rn_image_picker_lib_temp_c5217613-eb54-4274-a135-d524c901f6a8.jpg]

**huweiwei** 20:52
[attachment: rn_image_picker_lib_temp_b474fe57-b13f-4926-81d5-d94b6ce853cb.jpg]

**bridge-bot** 20:54
<nicoserranop> > <nicoserranop>  Could you try with with a hard reload (shift + f5)? (re @kzg_ceremony_bot: <Huweiwei> 
https://cdn.discordapp.com/attachments/974028042257190933/1078056667696070658/rn_image_picker_lib_temp_b474fe57-b13f-4926-81d5-d94b6ce853cb.jpg)

**huweiwei** 22:38
[attachment: aa56c658-7724-482a-8621-a6bb52d96a94]


### 2023-02-23

**pietjepuk** 09:24
Did you save/export your contribution?

**bridge-bot** 14:56
<CarlBeek> are you using multiple tabs?


### 2023-02-24

**s_gio_s** 05:12
gm 🌅

**s_gio_s** 05:13
Didn't plug in the Charger and all gone. Last Time it looks like 1.5% and less than 5k in the Lobby

**s_gio_s** 05:14
How to get back 😅

**osele.** 05:14
Gm

**osele.** 05:15
Is this okay ?
I cobtributed using GitHub
[attachment: 20230224_053519.jpg]

**s_gio_s** 05:26
If you go through the process again, but this time used an Ethereum address, there's nothing linking your two contributions

**s_gio_s** 05:27
Back on Track 🙌

**osele.** 05:32
Idg

**osele.** 05:32
All my other eth addresses that made tnx before Jan 13 got compromised

**osele.** 05:33
Hence why I used GitHub

**osele.** 05:35
Did my contribution count ?

**trent_vanepps** 15:37
this is not the final step, just one at the beginning

**s_gio_s** 18:48
Can someone tell me if 1.4% since 24h is fine or did i made some mistakes? I had to do it with GitHub

**s_gio_s** 18:48
Are 1.4% today realistic to reach the Holy Grail

**trent_vanepps** 18:55
the % doesn't have anything to do with you, it's simply a rough probability estimation for being selected

**osele.** 18:59
I know 
But when i try to contribute using GitHub it says i have contributed using my GitHub account

**s_gio_s** 19:07
Nice thank you  Ser 🫡 quiting was never an Option

**trent_vanepps** 19:22
have you tried searching both your github and 0x address in the transcript?

**osele.** 21:11
I do not have an 0x address and my GitHub isn't on the list

**osele.** 21:13
And I can't contribute using my GitHub because I keep on getting told

"this address has already contributed to the ceremony"

**osele.** 21:13
Even tho I only tried to contribute using GitHub

**osele.** 23:43
3 days

**osele.** 23:44
But i don't know if the prompt means anything


### 2023-02-25

**osele.** 20:57
?


### 2023-02-26

**captainwiki** 08:15
There is an error in the contribution process, login again shows that the contribution has been made, can this address contribute again in the future
[attachment: image.png]

**osele.** 21:10
team doesnt want to respond

**osele.** 21:10
and time is wasting


### 2023-02-27

**bridge-bot** 01:56
<nicoserranop> > <nicoserranop>  Your address might have been blacklist due to issues when you tried to contributed. Remember that we added some security mechanisms to avoid spams and bots, these features might prevent some legitimate users from participating (those with slow network connection, different browsers, intermittent networks, etc)

Right now your best bet is to try with another address or create a Github account to login in :) (re @kzg_ceremony_bot: <captain-wiki> There is an error in the contribution process, login again shows that the contribution has been made, can this address contribute again in the future
https://cdn.discordapp.com/attachments/974028042257190933/1079315634934005830/image.png)

**bridge-bot** 01:58
<nicoserranop> > <nicoserranop>  The General contribution period will end in March 13th. Right now the lobby is full (and part of it is due to bots and spam). 

After the general period, the special contributions period will open for a couple of months (I'm not super sure about the timeline here). But after it, the contributions might be opened until October (the next fork) (re @kzg_ceremony_bot: <osele> and time is wasting)


### 2023-03-01

**robocopsgonemad** 01:49
my special contribution project is going into testing later this week. Should I run my own sequencer to test on, or can one use the dev sequencer an unlimited number of times without waiting?

**bridge-bot** 09:31
<CarlBeek> use the dev sequencer, the wait time should be zero (or close to it)

**bridge-bot** 13:49
<nicoserranop> > <nicoserranop>  https://kzg-ceremony-sequencer-dev.fly.dev :) (re @kzg_ceremony_bot: <Justin Florentine> my special contribution project is going into testing later this week. Should I run my own sequencer to test on, or can one use the dev sequencer an unlimited number of times without waiting?)


### 2023-03-02

**s_gio_s** 10:31
gm

**s_gio_s** 10:31
I participate over my GitHub
And i got this message in the Morning

**s_gio_s** 10:32
[attachment: rn_image_picker_lib_temp_a59c6136-2b66-457b-9003-da8a5cb11700.jpg]

**s_gio_s** 10:33
After refreshing it telling me that "This Adress has already contributed to the Ceremony"

**s_gio_s** 10:33
So my Question is DID I ? REALLY ?

**s_gio_s** 10:35
😅 a lot

**bridge-bot** 16:12
<CarlBeek> probably not, I'm afraid. it's likely that your browser put the tab to sleep/low resource and so your computer didn't complete the computation in time. as such, you probably got blacklisted.

**bridge-bot** 16:12
<CarlBeek> what's your github ID? I can check and remove you from the blacklist if needed

**s_gio_s** 19:33
Send me a dm so I can answer with my GitHub ID

**s_gio_s** 19:34
11 days 😅

**carlbeek** 19:54
unable due to your privacy settings, you try dm me

**s_gio_s** 21:10
I Dm you over Twitter Sir

**s_gio_s** 21:11
Thank you


### 2023-03-03

**hyunggi_dsrv** 04:36
Hey Guys! 👋  We made a JavaScript client for the KZG Ceremony called czg-keremony (https://github.com/dsrvlabs/czg-keremony) here!
I made a PR and sent it! Can you check it out? (https://github.com/ethereum/kzg-ceremony/pull/59)
Thank you! 🙂

**dinomuuk** 05:25
2 weeks from 2k to 19k participants. not giving up yet
[attachment: image.png]

**beyond_yan** 20:52
If anyone is at EthDenver and interested in learning more about Cryptosat's KZG contribution from space, hit me up on TG (sophisticated_username).


### 2023-03-04

**hyunggi_dsrv** 07:39
Hello <@550420431744794624> !
If you don't mind, can you check my PR?

**tunadichoi** 12:50
I got the same issue

**s_gio_s** 13:19
Got Blacklisted but i am fine now.

**s_gio_s** 13:20
Put the same question in the Bot is helping out until Adims are Coming

**tunadichoi** 14:13
I just plugged on my PC for 7 days and finally got accepted. But the Adobe plugin in chrome is shitting me, it broke the page and forced me to reload. Then I lost the screen

**ashurcapital.eth** 16:53
I got an error for kzg ceremony, says I've contributed but I couldn't find my address on the list. What should I do admins?

**tunadichoi** 17:42
Same


### 2023-03-10

**0xflamingo** 10:32
[attachment: image.png]

**0xflamingo** 10:33
Hello everyone, is this page always open? Until feedback is contributed.

**jsign** 14:04
If anyone is planning to participate ~~ in the second phase~~  with "special contributions" in the KZG ceremony, you might want to take a look at a tentative PR that supports offline contributions in the Go client I’m maintaining.
https://github.com/jsign/go-kzg-ceremony-client/pull/10

You can read the PR description but quick TL;DR:
- Allows to separate the contribution into three sub-commands: `download-state`, `contribute`, and `send-contribution`. This allows you to make the contribution step offline and save it to a file to send later.
- New `--hex-entropy` flag to provide randomness directly via CLI. (The flag to pull randomness from a URL could still be useful but can be inconvenient in air-gapped devices).
- New `--sequencer-url` flag if you want to target a testing environment.

Thanks to many ~~phase2~~ "special contributions" projects that are testing this version and recommending features. Feel free to send me a DM if you're testing this or have comments.

**bridge-bot** 14:06
<kevaundray> > <kevaundray>  what does phase2 mean here? (re @kzg_ceremony_bot: <ignacio (jsign)> If anyone is planning to participate in the second phase of the KZG ceremony, you might want to take a look at a tentative PR that supports offline contributions in the Go client I’m maintaining.
https://github.com/jsign/go-kzg-ceremony-client/pull/10

You can read the PR description but quick TL;DR:
- Allows to separate the contribution into three sub-commands: `download-state`, `contribute`, and `send-contribution`. This allows you to make the contribution step offline and save it to a file to send later.
- New `--hex-entropy` flag to provide randomness directly via CLI. (The flag to pull randomness from a URL could still be useful but can be inconvenient in air-gapped devices).
- New `--sequencer-url` flag if you want to target a testing environment.

Thanks to many phase2 projects that are testing this version and recommending features. Feel free to send me a DM if you're testing this or have comments.)

**jsign** 14:07
Good call, I refer to "special contributions". I'll edit to avoid confusion!

**piersog** 15:46
Hi! I've been stuck here for a week now, the wheel is still rolling but i don't know if I should wait still. I've been trying to participate since mid february but never made it. Am I doing something wrong? I authorize with my wallet and sign, but I end up there for days. Thanks for the help!
[attachment: Screen_Shot_2023-03-10_at_13.48.06.png]

**bridge-bot** 18:03
<CarlBeek> So the browser is waiting for a response from your wallet. Hard refreshing this page should solve it. Otherwise, take a look to see if your mobile/hw wallet etc is connected and waiting for a you to sign. Finally if all the above doesn't work, try a different browser.


### 2023-03-11

**piersog** 06:23
Thanks! I switched from chrome to firefox, but I don't think that's the problem, since there are 20k participants lobbying and a slow ratio of completion.

**dinomuuk** 09:38
what should i do now?
[attachment: Screenshot_from_2023-03-11_17-36-53.png]

**dinomuuk** 10:03
may i know if the above mean i completed or there is still steps ahead?

**bridge-bot** 14:39
<CarlBeek> you should have seen that page for ~1 min while you contributed and then a success page

**dinomuuk** 14:41
i am still at this same page

**potuz** 16:02
Is there a cli that would let me sign the message on one computer and submit it on another one? I don't want to leave a browser open in the foreground forever, but don't mind keeping something running in the background in a server

**pietjepuk** 16:03
> message on one computer and submit it on another one
I guess not unless you automate it? You have less than a minute to process and submit

**pietjepuk** 16:04
Or do you mean the signing when you enter the lobby? I assume one of the other clients supports something like that

**potuz** 16:04
yeah I mean signing at the beginning and leaving the thing running

**potuz** 16:06
Ahh Patrice's does have this

**potuz** 16:06
thanks will probably try the C++ client

**pietjepuk** 16:06
It seems all of them do? To get the session-id you need to use the website?

**potuz** 16:07
There's a "dual computer setup" here https://github.com/PatriceVignola/cpp-kzg-ceremony-client

**potuz** 16:07
Will try that to see if it works

**pietjepuk** 16:08
https://github.com/jsign/go-kzg-ceremony-client#step-1---get-the-kzgcli-cli-command  uses the website to get a session id

**potuz** 16:15
<@593082293804072990> testing your client, I freaked out when the build.sh script hung and I had a bunch of logs of dropped packets on my firewall, from a git client trying to reach the outside world from my computer. Then I looked at your `dependencies.cmake`. Perhaps you want to make this explicit that you will download and build all those projects.

**potuz** 16:15
Also that you need to punch holes in restrictive firewalls

**potuz** 16:33
hmmm, doesn't work out of the box, in the C++ version you need a browser to open a the sign with ethereum feature, which I want to avoid in the computer that is connected to the internet

**pietjepuk** 16:39
OK. I sign with a HW wallet, so don't particularly care about that.

**potuz** 16:49
I don't mind signing with a hw wallet or a hot wallet, what I don't have is a browser in the computer that will be running the program

**pietjepuk** 16:51
I don't quite understand what your setup is then. The go client I linked doesn't need a browser to "run the program" right? Just to log in, which you can do on a different PC

**potuz** 16:52
Ah I tried only the C++ version, will try the go one

**dinomuuk** 16:56
is this mean i am done? but how come cant see my address at transcript?
[attachment: Screenshot_from_2023-03-12_00-54-59.png]

**pietjepuk** 16:57
If you can't find your contribution (with address or github), then you probably got blacklisted for untimely response

**dinomuuk** 16:59
gosh. thanks. is there anyway to know if i got blacklisted?

**bridge-bot** 17:00
<CarlBeek> jsigns implementation allows this

**potuz** 17:00
Thanks <@397389662085185547> the go client seems to be running at least.

**bridge-bot** 17:00
<CarlBeek> but you only have 96 seconds to contribute so it’s unlikely you could do it in the normal contribution period

**potuz** 17:02
Oh that thing will prompt me to contribute ? and won't send the contribution automatically?

**bridge-bot** 17:03
<CarlBeek> no you need the head of the ceremony which you can only get when it’s your turn

**potuz** 17:04
The logs on the README.md kinda show it checking for your turn and doesn't take any input

**potuz** 17:04
it keeps checking every 30 seconds

**potuz** 17:04
but anyway, supposing you are right, what is the solution then for someone that doesn't want to be in front of a computer forever on call?

**potuz** 17:05
These are the logs in the README
```
$ kzgcli contribute --session-id <session-id> --drand --urlrand https://ihagopian.com
Pulling entropy from drand... Got it! (length: 32, round: 2578668)
Pulling entropy from https://ihagopian.com... Got it! (length: 52919)
Waiting for our turn to contribute...
It's our turn! Contributing...
Contribution ready, took 3.01s
Sending contribution...
Success!
```

**potuz** 17:06
I understand from that that it will send it automatically

**potuz** 17:09
But also reading from the go client it won't do BLS signing on the transcript

**jsign** 17:48
<@755590043632140352> ,
> The logs on the README.md kinda show it checking for your turn and doesn't take any input
It takes as an input the `--session-id` as you quoted.

> it keeps checking every 30 seconds
Yep, since the sequencer lobby selects the next contributor randomly, not in a specific order so you can't get around "polling"/"actively waiting".

> I understand from that that it will send it automatically
> But also reading from the go client it won't do BLS signing on the transcript
Yes, yes.

**potuz** 17:50
Thanks so this is almost exactly what I want.

**potuz** 18:08
I think I'll add the session-id bit to Patrice's tool and will hardcode my private key on it to sign in time

**pavignol** 19:10
Ah, that's one thing I don't like about CMake. It doesn't say anything when downloading dependencies. I'll add a message to warn the user beforehand, that should make it more obvious that the script didn't just hang.

**potuz** 19:11
More than the hanging I wasn't expecting git to run. In my case it hung because I set the firewall to drop packets

**pavignol** 19:16
Does your firewall drop packets when downloading packages from other package managers as well? or just when downloading a lot of stuff from git?

**potuz** 19:23
The problem is the outbound chain, not the inbound: I don't let unauthorized applications send anything outside, not even to localhost

**pavignol** 20:16
if your firewall is allowed to curl/wget dependencies (e.g. `wget https://github.com/jarro2783/cxxopts/archive/refs/tags/v3.0.0.zip`), I'll just change dependencies.cmake to download from the .zip file and call it a day. It wouldn't use git in that case.

I'll also add a `session-id` option

**potuz** 20:24
Already built it, ah nice about the session-id option. How will you deal with the signing though?

**pavignol** 20:32
Signing is done by opening the browser and allowing you to connect to your wallet. It doesn't work in environments without a browser, but it doesn't require an internet connection.

**potuz** 20:42
Alright so if the computer with the internet connection can work with only the session id and you can sign with the other computer that's perfect at least on my case

**pavignol** 20:53
This already works with the "airgapped" mode, without having to manually enter a session-id:

1. On a computer connected to the internet, run the following command:

`./cpp-kzg-ceremony-client --mode=internet --contribution-file-path=path/to/contribution.json`

2. When the program tells you to move this file over to an airgapped machine, copy the file to an USB drive.
3. Connect the USB drive to an airgapped machine and run the following command:

`./cpp-kzg-ceremony-client --mode=airgapped --contribution-file-path=path/to/contribution.json`

4. When instructed, enter your entropy and, if using the Ethereum authentication, sign your contribution.
5. Finally, copy the file back to the internet-connected computer at the same location that it was initially written to and press enter. The program will now submit your contribution.


The setup is best suited for the special contribution period though since the manual steps of moving the file between the 2 PCs could take longer than the alloted time. The manual step also means that you can't just leave your computer until the end since you need to manually transfer the contribution file to the other computer.

**potuz** 20:54
This requires the first computer to have a browser

**potuz** 20:55
The session-id you can get from a computer with a browser which is not the computer that you will be running the server


### 2023-03-12

**pavignol** 00:34
You can now use the `--sessionid` option. You'll also need to pass `--nickname=<ethereum_address>`

**dinomuuk** 10:11
may i know it is possible to seek help to release me from blacklist here?

**carlbeek** 17:53
sure what’s your eth address? (you’re welcome to dm)

**dinomuuk** 18:53
thanks

**dinomuuk** 18:53
address send. really appreciate it

**bridge-bot** 19:03
<CarlBeek> cool, i’ll do it in a few hours


### 2023-03-13

**dinomuuk** 05:54
hi. is it ok if i try now?

**ashurcapital.eth** 07:02
Hey carl, 2 of my alts got blacklisted too, is it possible to DM you as well?

**ashurcapital.eth** 07:02
tried dm-ing u but ur privacy settings doesnt allow me to dm

**dnunez** 15:00
what's the size of the vector of G1 and G2 powers that the ceremony will produce? I'm trying to find info on that but no luck

**ralexstokes** 15:01
2**{12,13,14} iirc

**bridge-bot** 15:02
<dankrad> 2**{12, 13, 14, 15} for G1 and 65 for G2

**dnunez** 15:07
In both groups? where's a reference for that?

**dnunez** 15:08
I've been looking in the specs repo

**trent_vanepps** 15:09
🕯️ **Announcement** 🕯️  the initial open contribution period for the KZG Ceremony has run for 2 months (jan 13-March 13) and is **now closed**.

at this point, there are over **75k contributions**: the largest setup of this kind by an order of magnitude! 📈 

From here, the lobby will be allowed to run down for existing entrants, but not add additional ones. 

Next, we will move into the Special Contribution Period (April 1-16): more complex contributions have been allocated slots. Some have large groups collectively generating entropy or particular setup restrictions which may need more time for computation. These contributions are were proposed by the community and funded through the KZG Grants Round.

Following this period, we are considering reopening for one short additional open period, with additional sybil checks. Thanks everyone for being part of this project! 🙏

**ralexstokes** 15:13
<@412679128316379137> https://github.com/ethereum/kzg-ceremony-specs#10000-ft-overview

**dnunez** 15:16
oh right, it was there all the time.

**dinomuuk** 15:20
Are those blacklisted will be able to contribute in future?

**dnunez** 15:21
<@555483069038198827> why 65 in G2?

**bridge-bot** 15:46
<CarlBeek> Because G2 ops are much slower than G1 ops. So if we did the same number of G1 and G2 points, the ceremony would take much longer.

But more because we did an optimisation:

If you do a KZG commitment for a polynomial of degree n less than the m powers of tau you have, then you need to do a low degree proof to prove that the commitment is of degree n. We avoid the need for this by doing multiple setups of different sizes and we choose our polynomials to have n=m and if we need a larger m, we just choose the next largest m. To make this all doable, we only do the number of G1 points that we need for each m

**bridge-bot** 15:58
<dankrad> > <dankrad>  65 allows to create KZG multiproofs up to size 64 elements. (re @kzg_ceremony_bot: <dnunez> @dankrad why 65 in G2?)


### 2023-03-14

**dnunez** 12:42
> If you do a KZG commitment for a polynomial of degree n less than the m powers of tau you have, then you need to do a low degree proof to prove that the commitment is of degree n
Why is this? Do you have any reference material for this? From reading the original KZG paper it seems that you can directly create commitments for any polynomial of degree m or less

**dnunez** 12:43
As context, we're working in a DKG protocol and ideally I'd like to reuse Ethereum KZG ceremony.

**bridge-bot** 15:02
<dankrad> > <dankrad>  yeah of course you can commit to the polynomial, but how does the verifier know it's of the claimed degree and not higher? (re @kzg_ceremony_bot: <dnunez> [reply]: > If you do a KZG commitment for a polynomial of degree n less than the m powers of tau you have, then you need to do a low degree proof to prove that the commitment is of degree n
Why is this? Do you have any reference material for this? From reading the original KZG paper it seems that you can directly create commitments for any polynomial of degree m or less)

**plasmapower** 15:51
If you commit to N coefficients, then the polynomial is of degree N-1 right? Because the commitments map to a polynomial with `c1 + c2*x + c3*x^2 ...`, so the number of commitments dictates the degree it's being interpreted as a commitment to.

**bridge-bot** 15:53
<dankrad> but how do you prove that you committed to a polynomial of degree N-1 and not higher?

**kevaundray** 21:38
This is not how KZG commitments work fwiw -- If you commit to a polynomial using KZG, you get back one commitment, not a commitment per coefficient in the polynomial. This is advantageous because then the commitment to a polynomial does not grow linearly with the degree of the polynomial

**plasmapower** 21:58
Ah cool, I was assuming it worked like other polynomial commitments I'd seen 🙂


### 2023-03-15

**captainwiki** 14:20
Has the special contribution period begun? Or will it start on April 1st?

**trent_vanepps** 14:32
right now the lobby will clear out of existing participants. 

April 1-16th will be the slot allocations for special contributions only

**dnunez** 16:05
> We avoid the need for this by doing multiple setups of different sizes and we choose our polynomials to have n=m and if we need a larger m, we just choose the next largest m
<@550420431744794624> But with the same logic you and <@555483069038198827> were describing before, how do you ensure that you haven't actually chosen a polynomial of degree n > m?

**dnunez** 16:06
Also,  how do these low-degree proofs look like? I h aven't found a reference for it

**jsign** 16:10
Calculating the commitment requires you to have the ("encrypted") powers of tau. If the trusted setup goes up to degree `m`, then you can't do the commitment calculation for polynomials with bigger powers. "can't" means literally not having the information to do the polynomial evaluation.

**bridge-bot** 16:29
<dankrad> Yes, correct. The powers of tau limit the polynomials you can commit to


### 2023-03-17

**aragirtas** 14:56
Hi <@420951281910284289> and <@550420431744794624>! 
We are also building a participant client for the special contribution phase. There is a few implementations listed here: https://github.com/ethereum/kzg-ceremony#client-implementations. I wonder what's the procedure for being assigned a slot, and for our implementation to be added in the list (in the above link). Will you let the community know about the new implementations?

**bridge-bot** 16:21
<CarlBeek> That's very cool, more clients are always appreciated! 🔥

Why specifically do you need a special contribution slot to do this though? (Not saying we can't find you one, just that special contributions and client implementations are largely orthogonal)

**aragirtas** 20:48
I thought that each client would be assigned to a slot. 🙂 If not, that's also fine. Actually i wanted to learn wether all clients will be the listed in https://github.com/ethereum/kzg-ceremony#client-implementations. Should we do anything when we are ready? Any procedure that we should follow to announce our implementation?

**bridge-bot** 21:31
<CarlBeek> if you have a client that can submit a contribution to the dev sequencer (fly.io), then open a PR to add your client. i'll take a brief look and if it looks like it does what it says on the tin, merge it in. clients in general haven't been receiving slots, but if yours is super slow or has some other weird characteristic, then we can allocate you a slot


### 2023-03-19

**aragirtas** 05:16
Thanks a lot for detailed explanation ❤️

**kassandra.eth** 12:23
Is this interpretation of the first trusted setup (2^12-1 degree one) accurate?

1. We’ll start with 4095 G1 points from the setup, so we can create a 4095 degree polynomial per blob, which means we can chunk data into 4096 evaluations (points on the polynomial) and get a maximum of 4096x31 bytes of actual data per blob. 

2. With “full” danksharding each individual validator stores just 64 points on the polynomial and a _single_ multiproof (thanks to the 64 G2 points) that proves their points lie on the polynomial committed to? Thus you end up with 64 shards, since we need a group of 64 validators to come together to get 64x64=4096 distinct points on the polynomial to reconstruct?


### 2023-03-24

**cheechyuan.eth** 06:15
Hi <@550420431744794624> we have submitted our Pr for our client implementation here https://github.com/ethereum/kzg-ceremony/pull/86 . lmk if it looks ok


### 2023-03-27

**frozenfire.eth** 21:59
Is there any guidance on how one might consume KZG commitments for non-L2 purposes, such as committing to data in a GROTH16 Circom circuit and unpacking that data in a smart contract?


### 2023-03-28

**hyunggi_dsrv** 07:50
Hey guys, What is the SPECIAL CONTRIBUTION PERIOD?

**mariusvanderwijden** 07:53
Special contributions, by trusted entities or on special hardware (that takes longer than 1 minute to contribute) etc. Just a way to make it even more secure

**hyunggi_dsrv** 07:56
https://github.com/ethereum/kzg-ceremony#cli-interfaces
https://github.com/dsrvlabs/czg-keremony

I've implemented it and my PR is merged, can I contribute during the special cotribution period?

**mariusvanderwijden** 07:57
cc <@550420431744794624>

**bridge-bot** 20:01
<CarlBeek> There will be another public contribution period after the special contribution period ends on Apr 16. You should be able to contibute then. That said, if you really want a special contribution slot and are prepared to do the calcs in an airgapped manner then we can probably alocate you a slot.


### 2023-03-29

**bridge-bot** 13:45
<kim201212> We haven't developed the calculation in an air-gapped manner yet, but it looks like it could be done. I'll try to develop it as soon as possible. If you can, please alocate me a slot.

**bridge-bot** 13:45
<kim201212> > <kim201212>  We haven't developed the calculation in an air-gapped manner yet, but it looks like it could be done. I'll try to develop it as soon as possible. If you can, please alocate me a slot. (re @CarlBeek: There will be another public contribution period after the special contribution period ends on Apr 16. You should be able to contibute then. That said, if you really want a special contribution slot and are prepared to do the calcs in an airgapped manner then we can probably alocate you a slot.)


### 2023-04-02

**beyond_yan** 04:00
Cryptosat will perform a contribution to the Ethereum KZG scheme using our Crypto2 satellite!

The operation will take place over 48 hrs and you can track it

⟠📡🪐🛰️⟠

👉 https://kzg.cryptosat.io 👈

**asfgsfdghjkl** 09:21
？？？


### 2023-04-03

**trent_vanepps** 17:57
awesome! looking forward to it


### 2023-04-04

**hyunggi_dsrv** 02:30
Hey guys
https://kzg-ceremony-sequencer-dev.fly.dev/
Is dev sequncer stopped? It is not working now

**stefanbratanov** 13:44
Hi, got a bit of a basic question. What happens at the end of the ceremony? How will the final output of the sequencer be verified? I suppose all it takes is one diligent participant to verify his contribution has been added to verify the integrity of the output. However if no participant verifies, what is stopping the sequencer from resetting the transcript and do few manual contribution with secrets it knows?  In reality this will never happen with this ceremony because of the vast amount of participants, but wondering how it works in general.

**jsign** 14:38
The sequencer keeps track of a _transcript_ of the ceremony, which contains all the "encrypted" secrets of each contribution. At the end of the ceremony, this transcript will stop changing and declared final.

> However if no participant verifies, what is stopping the sequencer from resetting the transcript and do few manual contribution with secrets it knows?
It takes at least 1 participant out of the ~80k ones to verify that the transcript is correct, and thus the final result contains its secret contribution.  The "transcript is correct" part means that all the calculations where made correctly, and that at least its own encrypted secret is part of the transcript (you know your encrypted secret, and also there're BLS signature support to verify third-parties encrypted secrets too). If no participant verifies (not even 1 out of 80k), then having a correct or incorrect result sounds indistinguishable.

If you're interested in checking the current live transcript, you can see an implementation in the client I created: https://github.com/jsign/go-kzg-ceremony-client#verify-the-current-sequencer-transcript 
Ran it now with the ~80k contributions and takes less than a minute to validate all calculations in the transcript (common desktop machine)... it could be faster by doing some tricks for pairing verifications, but not sure makes that much sense if already takes less than a minute. I'm pretty sure there should be other "transcript verification" codes, so we should try to use as many of them as possible.

**stefanbratanov** 16:08
Great, thanks a lot 🙂 that answers my question.  I had similar thoughts, good to get them confirmed. I will make sure I verify my contribution at the end. By the way nice client implementation!


### 2023-04-05

**trent_vanepps** 20:40
https://twitter.com/socrates1024/status/1643653870176837632?s=20


### 2023-04-06

**trent_vanepps** 19:01
ongoing thread with all special contributions https://twitter.com/trent_vanepps/status/1644051402874933257


### 2023-04-10

**beyond_yan** 17:51
I wanted to share with the community here our Medium post about the KZG contribution ceremony:
https://medium.com/cryptosatellite/contributing-to-the-ethereum-kzg-ceremony-using-entropy-from-space-aa051101a7d4
posted as well as part of our technical docs:
https://docs.cryptosat.io/cryptosat/cryptosat/contribution-to-the-ethereum-kzg-ceremony


### 2023-04-11

**trent_vanepps** 12:54
awesome!

**trent_vanepps** 12:54
https://twitter.com/trent_vanepps/status/1645532615137693703


### 2023-04-16

**captainwiki** 23:53
Isn't the new round of KZG contribution starting on April 16th? Why is the web countdown display negative
[attachment: 1.png]

**bridge-bot** 23:56
<CarlBeek> I think that's a timezone issue. It should open up again in 5 mins


### 2023-04-17

**trent_vanepps** 00:43
https://twitter.com/carlbeek/status/1647752476328878080?s=46


### 2023-04-22

**treyzania** 02:29
If I make transactions with my account to increase the nonce does it still count or is it based on the earlier snapshot?

**treyzania** 02:30
Oops semi-cold ping

**bridge-bot** 02:30
<CarlBeek> this won’t help, we’re specifically doing it this way to prevent this kind of thing. otherwise bots would farm nonces


### 2023-04-24

**untouchable2k** 04:37
I did my ceremony!!! LFG

**bridge-bot** 04:37
<CarlBeek> congrats! thanks for doing your duty 🫡


### 2023-04-25

**captainwiki** 01:44
The conditions for participation are too high. The number of addresses is too small at present. It is suggested to lower the number of tx
[attachment: 2.png]

**captainwiki** 01:48
maybe have sent at least 90 transactions is ok

**bridge-bot** 03:10
<CarlBeek> yup, we’re planning on doing something soon (tm)

**bridge-bot** 08:42
<CarlBeek> Transaction threshold is now 65 transactions:

https://twitter.com/carlbeek/status/1650781770814750726


### 2023-04-27

**0xshimmer** 14:45
Hi, I have got an error when contributing, I tried again but it reminded me that I had successfully contributed, but it was not found in the record

**carlbeek** 17:01
This means you got blacklisted. The sequencer is basically telling you you you've already had your turn. what's your address (you're welcome to dm) and i'll clear you

**ckl** 20:24
i think i'm having a similar issue where my contribution error'd out, but won't let me sign in with ethereum anymore


### 2023-04-28

**0xshimmer** 08:07
thanks, sent you a friend request


### 2023-05-10

**0xblacktemplar** 06:06
Anyone here participated recently in the KCG ceremony? I just did and it is taking quite long to finish. I am currently seeing the "YOU HAVE BEEN CALLED UPON NOW" page already over 15 minutes and it is using 400% CPU (4 out of my 8 cores). I think I have a fairly good machine so I am wondering why it is taking so long for me despite the FAQ saying it should take no more than 3 minutes?

**0xblacktemplar** 06:11
still running lol, still using consistenly 400% CPU, is there a timeout when the sequencer aborts the contribution?

**pietjepuk** 07:27
You have 1 minute iirc, maybe 2. Then the sequencer moves on to the next

**0xblacktemplar** 07:34
hmmm... ok interesting, it didn't report an error or anything and is still using 400% CPU (after almost 2 hours haha)

**0xblacktemplar** 07:35
is there a known issue with the Brave browser?

**0xblacktemplar** 07:43
interesting, I just retried with Firefox and it worked flawless there `Contribution took 16416.26 milliseconds` I didn't get to this log line with Brave ...

**satyajitsato** 14:50
It took me a while today but it was done within an hour. On Chrome.

**trent_vanepps** 17:15
we're seeing this from another participant - did you happen to inspect logs while this was happening? or if you try it again, can you send the logs?

**0xblacktemplar** 20:13
Yes I inspected the logs, but I closed the window now, so it basically there were two log lines, one said that 8 cores were detected or something like this and the second log line said that the contribution started or something like this. But then nothing more. When I redid it in Firefox I got as next log line `Contribution took 16416.26 milliseconds` which I never got in Brave.

**bridge-bot** 20:16
<nicoserranop> > <nicoserranop>  What is your OS? (re @kzg_ceremony_bot: <blacktemplar> Yes I inspected the logs, but I closed the window now, so it basically there were two log lines, one said that 8 cores were detected or something like this and the second log line said that the contribution started or something like this. But then nothing more. When I redid it in Firefox I got as next log line `Contribution took 16416.26 milliseconds` which I never got in Brave.)

**0xblacktemplar** 20:17
archlinux


### 2023-05-19

**abcoathup** 11:41
Tried contributing to ceremony with Chrome and Sign in with Ethereum button doesn't do anything and have a warning in the console.
[attachment: image.png]


### 2023-05-22

**bridge-bot** 21:16
<trent_vanepps> > <trent_vanepps>  oof sorry you're having such a difficult time getting included! maybe @nicoserranop can help you troubleshoot? (re @kzg_ceremony_bot: <abcoathup> Tried contributing to ceremony with Chrome and Sign in with Ethereum button doesn't do anything and have a warning in the console.
https://cdn.discordapp.com/attachments/974028042257190933/1109083444488699944/image.png)


### 2023-05-23

**bridge-bot** 18:12
<nicoserranop> Sorry taking so long to answer :(

I tried to replicate the problem in Chrome (Windows) but I couldnt get the error. It looks like your browser is telling you that signinwithethereum.org is fake.

We are using the Sign In With Ethereum (SIWE) service to login to the sequencer easily and with most web3 EVM-compatible wallets. The service is trustworthy and you can check out their repo here: https://github.com/spruceid/siwe

The only idea I have is that you go directly to https://oidc.signinwithethereum.org/ , click sign message and accept that signature in your wallet. Nothing more will happen because it does not know where to redirect you back. This might help your browser trust the website and allow you to go again to the ceremony.

If it does not work and you cannot use any other browser, then I can suggest you to use any of the other client implementations here: https://github.com/ethereum/kzg-ceremony#client-implementations


PS: you could try with this browser implementation (it is a game): https://www.dogekzg.com/


### 2023-05-29

**dariolina** 10:44
Are there ballpark dates where the final KZG setup srs is expected to be available? In July? I see the open submission lasts for another 48 days on the website. How much time is needed after the ceremony end for srs preparation?


### 2023-05-30

**bridge-bot** 20:45
<CarlBeek> What exactly are you looking to do with the final SRS. In this case there isn't really a preparation phase asside for giving the community enough time for everyone to verify that their contribution was included. The KZG libraries used by the EL&CL clients ingest the SRS in Lagrange form, but this is a simple transformation that can be done by the client teams and verified by anyone.


### 2023-06-14

**mariusvanderwijden** 10:50
yo <@550420431744794624> the ceremony doesn't work for me anymore

**mariusvanderwijden** 10:51
Stuck on entropy input

**satyajitsato** 11:43
Where in the codebase is the ceremony's output is actually used? Or is it still under construction?

**carlbeek** 12:21
do you have any more info? browser, os, console logs etc?

**carlbeek** 12:24
it’ll be primarily used in the c-kzg-4844 repo (among other places) https://github.com/ethereum/c-kzg-4844/blob/main/src/trusted_setup.txt

**mariusvanderwijden** 12:26
chromium, linux

**mariusvanderwijden** 12:26
> available threads: 24
> wasm-worker.js:62 start get potPubkeys

**mariusvanderwijden** 12:34
It's just stuck it seems like

**satyajitsato** 13:48
c-kzg-4844/src/trusted_setup.txt at main...

**bridge-bot** 15:37
<nicoserranop> > <nicoserranop>  I will check it out. We got a similar report a month ago but I was not able to replicate it 



Could you try again following these steps:


1. Go to ceremony.ethereum.org
2. Click on begin
3. Check that the entropy page reloads (we need to hard reload it to get the required headers for WASM to be permitted)
4. Try to send entropy (re @kzg_ceremony_bot: <mariusvanderwijden> > available threads: 24
> wasm-worker.js:62 start get potPubkeys)


### 2023-07-07

**bridge-bot** 04:04
<nicoserranop> Hi there! I made some changes for walletconnect compatibility in the frontend. I am trying to test it with https://kzg-ceremony-sequencer-dev.fly.dev but it looks like the server is down.


Do anyone knows if we could turn it on for a moment? 😊

**bridge-bot** 12:13
<trent_vanepps> I don’t know who was maintaining this - remco or Kev?


### 2023-07-11

**bridge-bot** 20:07
<trent_vanepps> walletconnect support should be back up now


### 2023-07-14

**fico1985** 10:02
Is there going to be POAP after the kzg ceremony?

**linxi_0722** 15:01
what is the use for this POAP?why not NFT?

**fico1985** 16:27
i saw old carl video for the kzg where it was stated that POAP will be given to participants. I personally dont know what kind of POAP.

**fico1985** 16:27
I think eth did POAP before. In 2019 and was migrated in xdai if i am not mistaken.

**bridge-bot** 18:00
<trent_vanepps> > <trent_vanepps>  yes we are planning to but still figuring out the logistics (re @kzg_ceremony_bot: <fico1985> Is there going to be POAP after the kzg ceremony?)

**linxi_0722** 19:05
gitcoin passport already abanden POAP

**bridge-bot** 19:07
<trent_vanepps> > <trent_vanepps>  not sure how this is relevant (re @kzg_ceremony_bot: <refined> [reply]: gitcoin passport already abanden POAP)


### 2023-07-15

**treyzania** 20:25
Not sure if this is the right place to ask, but what's the current minimum nonce for the kzg ceremony contribution now?

**bridge-bot** 21:11
<CarlBeek> 8

**potuz** 22:11
Oh I can probably contribute then 🙂


### 2023-07-16

**treyzania** 21:53
What's the current suggested contribution method on an RPi 3?  I'm trying all the different CLI-supporting tools and they all are having issues of one sort or another, some don't even build properly.  Surely someone else has gone down this route before.  I tried during the first open contribution phase and I got up until waiting in the lobby with the cpp-kzg-ceremony-client, but my contribution was never included in time, but now it fails to verify the transcript because it seems to encounter some json format checking error.  Using the firstparty browser client is not really an option due to the limited memory.

**treyzania** 21:54
I know this isn't supposed to be a support channel, would like to be pointed in the right direction.

**treyzania** 22:50
Ah I think I got my github user `delbonis` counted as contributed but now it doesn't show up in the public contributions transcript and the count didn't increase 🤔


### 2023-07-17

**bridge-bot** 21:03
<CarlBeek> sorry to hear you're struggling with getting this up and running on a pi <@129305432891195393>


i don't have one on hand to test, but i could immagine running out of time doing this on a pi. maybe one of the other clients would run better?

eg (in no particular order).
- https://github.com/jsign/go-kzg-ceremony-client
- https://github.com/arnaucube/eth-kzg-ceremony-alt
- https://github.com/StefanBratanov/chotto/

**bridge-bot** 21:11
<CarlBeek> and I cleared you from the blacklist, so please try again. the timeout is 128 seconds for a contribution


### 2023-07-18

**treyzania** 02:44
Oh thanks for the feedback, so I had tried go-kzg-ceremony-client after dropping the cpp- client, but it didn't build on the Raspbian distribution of Go *or* the latest release, but I had to try a version from the *next* to latest major release to get it to build.  What I ended up doing since the lobby was empty for ~15 minutes while I was working on it was trying the same contribution file but contributing through my old GitHub account, so I did end up successfully making a contribution using what I had generated on the Pi.  I had also looked at that -alt repo, but I wanted to do an "offline" setup without the Pi connected to the internet, which it seems to not support.  I also tried building Chotto on the Pi, but I encountered a mysterious Gradle error that I had no idea how to resolve, possibly because OpenJDK 10 is the newest one supported on Raspbian?  Although in retrospect I suppose I could have tried running the released build.

**treyzania** 02:47
What tripped me up was that I got the `Can't enter the lobby, are you sure we're on your reserved slot? Waiting %v for retrying...` message printed to the console using the Go client using a fresh session ID, so I thought something was broken.  I'm not sure what happened with the GitHub account I was trying to submit from, but when I tried registering using my old one and passing the session ID with that instead (somehow nobody had made a contribution for ~20 minutes at this point).  That *still* printed that error, but I just left it for ~2 minutes and it ended up submitting successfully.

**treyzania** 02:47
I don't know if this is valuable to anyone, I haven't looked at the code and with only a week left it might not be useful to improve the coordination.

**treyzania** 02:47
¯\_(ツ)_/¯

**treyzania** 02:48
either way, happy I finally got that out of the way

**jsign** 12:24
<@129305432891195393>, just to clarify about that message of `reserved slot`. So.. the offline contribution feature of go-kzg-ceremony-client was originally thought for the _special contributions_ phase where participants had a reserved slot; that means, their contribution was expected in a defined datetime timespan. That meant that when they do the offline contribution, the sequencer _must_ accept the contribution immediately (i.e: on the first try). If that wasn't the case, they were doing the contribution at the wrong time or there was some misconfiguration in the sequencer. So.. that's the reason why you saw that message. That feature wasn't thought fo "normal" contributions (for which there's the usual worfklow of "online" contributions).

But considering you were (IIUC) trying to do some mix of a kind of _special contribution_, but without being in that "phase"... that was pretty creative on your side :) glad it worked.

**stefanbratanov** 13:30
Hi, regarding Chotto, you can use the release artifacts, but you need to update OpenJDK to at least 11, you can just do `sudo apt install -y openjdk-11-jdk` . Raspberry Pi should support updating the java version.


### 2023-08-04

**trent_vanepps** 19:08
https://twitter.com/trent_vanepps/status/1687539720144748558

**trent_vanepps** 19:09
https://blog.ethereum.org/2023/08/02/kzg-special-contributions


### 2023-08-24

**fico1985** 09:14
congratulations to all the devs that were working on kzg.


### 2023-08-25

**abcoathup** 00:22
141,416 total contributions 👏 👏 👏 👏 
https://twitter.com/CarlBeek/status/1694566774375698789

**jsign** 14:25
If people want to check if you have `go` installed:
```
$ go run github.com/jsign/go-kzg-ceremony-client/cmd/kzgcli@latest verify-transcript                                                                                       
Pulling current transcript from sequencer... OK
Verifying transcript... Valid! (took 83.20s)
```


### 2023-09-18

**dnunez** 09:46
is there a canonical URL to get the last transcript data?

**dnunez** 09:52
Is this one?
<https://seq.ceremony.ethereum.org/info/current_state>

**glamperd** 10:39
Yes, that's it.


### 2023-09-19

**fico1985** 17:13
sorry for asking but is there any info for the POAP of the KZG ceremony?

**trent_vanepps** 17:54
we're working on the final interface for verifying the output of the ceremony! hopefully within the next 2 weeks


### 2023-10-16

**robocopsgonemad** 17:35
are there plans to update https://github.com/ethereum/c-kzg-4844/ to include the final trusted setup as a preset?

**bridge-bot** 19:11
<CarlBeek> I believe they're waiting for https://github.com/ethereum/consensus-specs/pull/3521 to be merged first

**robocopsgonemad** 19:18
cool, thats 4 prs upstream from me. will sit tight.


### 2023-10-20

**linxi_0722** 05:34
https://ceremony.ethereum.org/#/record

**linxi_0722** 05:34
hello

**linxi_0722** 05:34
can we claim POAP now?

**bridge-bot** 05:36
<glamperd> > <glamperd>  Yes. It's available to those who contributed using an ETH address and complete the transcript verification process. (re @kzg_ceremony_bot: <refined> can we claim POAP now?)

**linxi_0722** 05:39
ecosystem.poap.eth so this is official address,right?

**trent_vanepps** 13:13
official address for what?

**techweb_** 16:34
how people who contributed using github could claim ceremony poap <@291925846556540928>

**techweb_** 16:35
do you have any info about it <@420951281910284289>

**bridge-bot** 16:35
<CarlBeek> Only those who contributed using Sign-in with Ethereum can claim a POAP. (This was explained on the page)

**techweb_** 16:37
So, won't poap be given to those who attend the ceremony via github?

**bridge-bot** 16:37
<CarlBeek> That is correct

**techweb_** 16:38
hey please be quiet

**techweb_** 16:38
could you answer pls

**bridge-bot** 16:40
<CarlBeek> Ok, you can wait for someone more qualified to answer then.

**trent_vanepps** 16:50
Why are you being rude?

**trent_vanepps** 16:51
Carl is correct, this was mentioned throughout the contribution process

**techweb_** 17:17
You're right, I apologize to the bot, please forgive me

**bridge-bot** 17:24
<CarlBeek> bleep bloop, you are forgiven.

**bridge-bot** 17:25
<dankrad> <@1034791121450184744> Carl is not a bot, you are just seeing his messages through the Telegram<->Discord bridge!

**roadia.eth** 18:00
Hello there ser, I actually did the ceremony task but it says not eligible for claiming the POAP, what can I do now ser? <@420951281910284289>

**bridge-bot** 18:17
<CarlBeek> What was the address you used to contribute?

**roadia.eth** 18:24
well id prefer not to share in public ser, i know you're not a bot, admins messages deliver using this bot, how can i DM you my address ser?

**carlbeek** 18:25
you can dm my account on here discord

**roadia.eth** 18:27
Just sent you a DM ser. <@550420431744794624>

**abcoathup** 18:58
Regarding POAPs for GitHub contributions, is it a technical barrier (not enough info to prove contribution) or an implementation barrier (POAP don't support GitHub allow list)?

If it is the second, I wonder if this is something GitPOAP could do.

What percentage of the 141k contributions were via GitHub?

**roadia.eth** 19:38
<@550420431744794624> Ser thanks for helping me, i actually responded to you in your DM and found the issue. i'd be grateful if you could help me resolve.

**kotharikirti86** 20:08
Hello  ser, I actually did the ceremony task with GitHub login but it says not eligible for claiming the POAP..  <@420951281910284289>

**kotharikirti86** 20:10
Solve problem or not???

**trent_vanepps** 20:35
correct, you can only claim with ETH address

**ahamed_** 21:00
Sir.. i hav  done ceremony task using github.. plz can u guide me how to claim poap

**robocopsgonemad** 21:14
for those inquiring about POAPs for those who logged in with GitHub for their contributions, please see the ceremony faq here: https://ceremony.ethereum.org/#/

**robocopsgonemad** 21:15
the section `Why do I need to sign in with Ethereum or GitHub?` explains why POAPs require login with ETH Address

**ahamed_** 21:25
@jus to my understading.. if u have done through github . U cant claim poap . Itz only for ppl done through etherum  wallet adress  as per the link you hav shown.. correct me sir if i m wrong

**carlbeek** 21:35
Yes <@827653956955406406> is correct, the POAPs are tied to the Ethereum address that did the contribution. It is not possible to issue a POAP to the GitHub contributors

**ahamed_** 21:36
Ty sir for clarification....

**trent_vanepps** 21:57
it may be possible? 

we did not consider it for the sake of simplicity, but even if we had the POAP checkout product only supports address whitelists at this time

**abcoathup** 22:22
I assume you will see a lot of requests for a POAP for GitHub contributors.

The transcript has a GitHub username, shame that POAP checkout doesn't support GitHub allow listing.  Maybe GitPOAP might be able could do it.

**ahamed_** 22:24
We request plz consider our opnion and pass it to team for taking necessary action for github ceremony people.. ty in advance


### 2023-10-21

**roadia.eth** 07:08
Ser the wallet i used for this POAP has been compromised, on the claim page also there is a section where we can choose what address our poap go to but we cant enter a new wallet address. could you please talk to POAP team or your own core team members to provide us a way to be able to claim our poaps in a new safe wallet? when we connect our eligible wallet it means we are the true owners so no need to worry about anything <@420951281910284289>

**kotharikirti86** 07:09
Verify done but still not eligible

**kotharikirti86** 07:10
[attachment: IMG_6991.png]

**kotharikirti86** 07:10
My GitHub contribution

**kotharikirti86** 09:22
<@420951281910284289> any solution sir for GitHub contributors????

**kotharikirti86** 09:23
Sir how just tell me steps??

**roadia.eth** 13:54
well not yet <@485849969568514048>

**trent_vanepps** 13:59
no, there is no POAP if you contributed with github

**ahamed_** 14:52
Plz ask the team to consider for people who have done theough github.. it would make us happy..

**trent_vanepps** 16:03
i am on the team. unfortunately i don't think it's likely that we try to add this feature at this point for this project. it would be on the POAP team to decide whether they want to support this, but i don't know whether they will one way or the other

**ahamed_** 16:15
Ok.. plz consider us ..  it ll b vry glad if u take this matter into conisderation... becoz it would b helpful for us in future benefits .ty in advance.. wish u and ur team gud luck

**roadia.eth** 17:09
Ser I need a help please <@420951281910284289>

**roadia.eth** 17:16
[attachment: image.png]

**bridge-bot** 17:42
<nicoserranop> It is worth pointing out that the GitHub and eth addresses are embedded in the ceremony transcript for all eternity. This POAP is only a commemorative item but your GitHub contribution will stay on the transcript and you can show people you participated in it by showing your username in the transcript

**trent_vanepps** 18:14
for anyone with questions related to claiming the KZG Ceremony POAP with a GitHub credential:

the Ceremony contribution interface was clear that the only way POAPs could be claimed was if contributors signed in with an Ethereum address. 

The POAP Checkout feature only supports Ethereum address whitelists. We have passed along all of this feedback to the POAP team, but ultimately it's up to them whether they would like to support a Github claim process. I have no expectations whether they will or not.

**trent_vanepps** 18:14
please see the channel's pinned message

**roadia.eth** 18:17
ser i dont need that github thing, i am eligible with my compromised address and now i need to claim with the new metamask wallet i created and we have this feature in the claim page but it does not allow to enter our desired address. this is the problem <@420951281910284289>

**ahamed_** 18:19
Ty for taking effort and passing to poap team..

**trent_vanepps** 18:22
I believe the POAP Checkout product you have to be able to sign a tx with the Private Key associated with the eligible address.

if you're saying you want to sign with the compromised address but send the POAP to a different address - i don't think they support this

**roadia.eth** 18:23
what about claiming and transfering it to a new wallet, how about that? any tool? <@420951281910284289> please

**trent_vanepps** 18:31
there's no guarantee whoever has access to the account won't transfer it out first. have other NFTs in the account been transferred/sold?

**roadia.eth** 18:32
well no ser.

**roadia.eth** 18:33
can team do me a favour and remove my compromised wallet from the list and replace it with my fresh wallet?

**trent_vanepps** 18:35
the transcript is final, we can't change it

**roadia.eth** 18:36
so what solution team offers for such cases? i mean teams usually consider supporting when people face such unexpected issues.

**bridge-bot** 18:37
<nicoserranop> > <nicoserranop>  Be careful with your wallet in the future 😊 (re @kzg_ceremony_bot: <road.bnb> [reply]: so what solution team offers for such cases? i mean teams usually consider supporting when people face such unexpected issues.)

**roadia.eth** 18:41
well hacks happens exactly when you DONT see it right? so you're sure you are in a right place but after months it turns out to be a scam link. isn't it?

**roadia.eth** 18:42
and why you dont reply with your own accounts here ser? people think its a bot or an AI talking to them, last night a dude was cursing this bot in a reply. this is so confusing to us.

**trent_vanepps** 18:46
i would help if i could, unfortunately the only extent in this case is to offer my time to understand your problem and think through solutions. 

the Ceremony produced a final output. any change to it breaks the collective social consensus that this is the legitimate output, so it cannot be changed

the list of addresses which contributed to the Ceremony output was passed to the POAP team. even if it were possible for the POAP team to swap in your new address in place of the old one for the whitelist, it would be strange in the future to see an address which did not contribute to the Ceremony claim the POAP. for this reason, i don't think it makes sense to pursue

i'm sorry your wallet was compromised, that's a tough thing to deal with

**trent_vanepps** 18:47
if there is still ETH in the account, you may be able to claim to the address and move to a fresh address

if someone is running a sweeper bot that claims any ETH you send there, i'm afraid it will be much harder to do. possibly through a private relay but i don't know if the things held at your wallet warrant that much effort


### 2023-10-22

**.jacktai** 09:01
<@420951281910284289>I'm sorry to bother you, I had a successful credit at kzg event but not eligible for POAP. can you help me?

**trent_vanepps** 18:35
If the contribution was successful it would have been included in the final output

On the final/success page of the process we prompted a tweet from contributors. Do you remember seeing this page tweeting from around that time? 

This would help verify your claim somewhat, though there’s also a chance you tweeted without fully completed the process


### 2023-10-23

**0xycl** 01:57
Hi, I have sent ETH to claim the KZG POAP on Friday, but not yet receiving it. How long does it usually take to the minting process?

**.jacktai** 11:42
Ser, I must have completed all the steps and posted the tweet.

**.jacktai** 11:42
🫡

**.jacktai** 11:44
I was able to look up my wallet address in all of the earliest contributed data.

**.jacktai** 11:45
But this time, I wonder why I'm not eligible for poap?

**trent_vanepps** 13:37
so you're saying it was included in the transcript many months ago, but now it's not appearing in the transcript?

can you share the original tweet from when you contributed?

**bridge-bot** 13:43
<CarlBeek> or ideally the `recipt.json`

**.jacktai** 14:10
It seems like almost half a year has passed and I need to take the time to find the tweets!

**trent_vanepps** 15:16
it should be pretty easy, just search your history for "KZG Ceremony"

(though to be clear, this doesn't prove that you were actually included in the transcript. just makes it more likely you're sharing something that actually happened)


### 2023-10-24

**.jacktai** 14:28
It seems I didn't find my tweets sent, but in fact, I was one of the first accounts to qualify for credit.

**.jacktai** 14:28
Because I have 500+tx on my main network interactions

**.jacktai** 14:28
🥲


### 2023-10-29

**volvolz** 11:56
I couldn't buy the POAP timely. Do you plan to extend the deadline?


### 2023-10-31

**trent_vanepps** 14:02
should be open again


### 2024-01-06

**ahamed_** 13:31
Sir kgz ceremony poap  for only peopleconnectedwith wallet why not for people with github.. how to get that poap..

**johnsmith9647** 16:46
Hello all, trying this channel as a last resort, then giving up. I am fairly certain I did the KZG ceremony through MetaMask in July. However, my address is not showing up in the transcript. I have waited for the transcript to load completely. Can anyone help? Thank you.


### 2024-01-07

**diskord1847** 04:56
Hello how do i verify if i recieved kzg poap? i had deposited eth on ecosystem.poap.eth in october


### 2024-01-08

**metrogalactus** 08:57
Hello Sir. How can i claim KZG Poap if i used Github acc to contribute ?

**sourab** 10:45
hey contributed into KZG after contributed into it it's show me share the link and i share it on twitter now when i m checking my address for climing poap it's shows i m not eligible

**sourab** 10:46
[attachment: Screenshot_2024-01-08_at_4.16.10_PM.png]

**sourab** 14:15
can u check mine too sourab.eth i did contribution from sourab.eth

**yuvaeth** 18:40
I’m not able to connect MetaMask

**yuvaeth** 18:40
Anyone facing same issue??

**mogan.eth** 20:46
Which error are you having?


### 2024-01-10

**yuvaeth** 17:23
I disabled other wallets in my chrome. . Now working good


### 2024-01-16

**sourab** 08:23
any update ont this whom to contact regarding this?


### 2024-01-21

**mikesnewname** 14:32
Hey man it may be you did it on the wrong network, there were two options ethereum and zksync I think.. had to do it on ethereum

**sourab** 17:08
how to check i have did it on zksync


### 2024-01-26

**trent_vanepps** 18:46
Started nearly 2 yrs ago, big thanks to anyone who contributed:

🕯️designs🕯️audits🕯️
🕯️support🕯️entropy🕯️
🕯️stories🕯️

When the Dencun upgrade goes live, our collective effort becomes embedded within the chain ❤️

https://blog.ethereum.org/2024/01/23/kzg-wrap

**trent_vanepps** 18:46
only mainnet addresses were eligible

**trent_vanepps** 18:48
the POAP claiming is only eligible for ethereum addresses unfortunately. we are limited by what the POAP checkout product offers at this time


### 2024-01-29

**trent_vanepps** 21:21
https://x.com/colludingnode/status/1752077465139237264?s=20


### 2024-01-31

**0xrion** 01:08
I think there should be a way to get this fixed working alongside POAP if contributions via github really wanna get recognized. 🙌


### 2024-02-15

**maxibillion_** 03:27
github's user cannot claim it 😢
[attachment: image.png]


### 2024-02-24

**potuz** 15:13
Should this be archived?


### 2024-03-13

**pizzzaaa** 03:53
fingers crossed for KZG poap holders to be rewarded  <:eth2:595693639913570305>

**abcoathup** 06:45
In a few hours we get blobs with the Dencun upgrade, which gives us low cost L2 transactions.  
Plus KZG contributors via Ethereum could claim a POAP.

This discord is for Ethereum R&D discussion.  For anything else, this isn't the place.


### 2024-03-20

**trent_vanepps** 21:24
as andrew mentioned, EIP-4844 went live last week as part of Dencun  - thanks everyone who contributed entropy to the 🕯️ KZG Ceremony! 🕯️  

we'll probably archive this channel soon given the project is well and truly done. the POAP claim for ethereum contributions should be up again, it was down recently but they fixed the claim.


### 2024-04-12

**trent_vanepps** 17:19
this channel is now archived


### 2026-08-03

