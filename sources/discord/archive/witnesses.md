# #witnesses

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-03-13

**pauld.9606** 19:04
For those catching up, the witness spec is being worked on here https://github.com/ethereum/stateless-ethereum-specs/pull/1 .

**mandrigin** 19:34
Yeah, I hope to return to the spec next week-ish.

**pauld.9606** 19:45
I look forward to interacting about the witness spec.

**pauld.9606** 19:45
I was thinking that perhaps we can prove some properties in multiple ways, which would strengthen it further. One of my todos is to list the important properties we need.

**mandrigin** 19:46
Yeah, I’m looking forward to the list, I will try to walk through the document to make it even more clear what is the witness format and what is the semantics and what are the algorithms of building / executing.

**mandrigin** 19:49
To make sure that is is clear that the substitution rules list is an exhaustive list of rules needed to rebuild a trie from a witness.

**pauld.9606** 19:49
I am also interested in size optimizations from building blocks to maximize overlapping merkle paths. Maybe a greedy algorithm will be fast enough and give good size savings!

**pauld.9606** 19:50
Yes, the substitution rules must be complete. There must be no ambiguity.

**mandrigin** 19:50
Yeah, the list is complete as of now, but we need to proof that.

**mandrigin** 19:51
For a binary trie it will be even shorter because branch nodes can only have 2 children essentially.

**mandrigin** 19:51
Any branch node with 1 child is an extension

**mandrigin** 19:52
Also, for that  we will save 1 byte per branch because we don’t need to store flags

**mandrigin** 19:52
So the binary witnesses will be even smaller essentially.

**mandrigin** 19:54
Code merkelizarion will hopefully move the next biggest size bottleneck. Actually, it will make the witness format even simpler because we can remove CodeNode at all

**mandrigin** 19:54
And the opcode for it

**mandrigin** 19:55
We will treat it the same way we treat storage right now, as I see it.

**pauld.9606** 19:58
Yes, the binary-ification of the witness format will have some interesting things, including the things you mentioned.


### 2020-03-16

**s1na** 16:09
> Code merkelizarion will hopefully move the next biggest size bottleneck. Actually, it will make the witness format even simpler because we can remove CodeNode at all
something else that might change the format is if we decide to do block-level deduplication of code chunks which Alexey proposed. But we'll need data to see if that really saves us anything


### 2020-03-20

**pipermerriam** 22:59
re-posting from the `#sync` channel.
Something I am curious about is whether the spec for witnesses can effectively unify the account and contract storage tries.  Objectively this would mean you could create a witness for any of the following:

- Only account data
- Only contract storage data
- Combination of account and contract storage data

Is this something we can support in the witness specification?

**pipermerriam** 23:00
Basically a *single* witness that can span across a trie of tries.


### 2020-03-21

**.vbuterin** 01:13
SSZ multiproofs already do this

**.vbuterin** 01:14
Though flattening the tree to 1 layer (this includes both storage *and* merkleized code; the two should ideally be treated identically) would make it easier

**pipermerriam** 02:23
Agreed that merging the tries (account, storage, merklized code) is the ideal state for us to be in, but if our witness spec is capable of transparently doing  this for us we do get some latitude with being able to start treating them the same before they actually are the same. I'm still onboard with merging them but the timeline for that almost definitely further down the road than the timeline for when we start using witnesses for state sync and block witnesses

**Deleted User** 06:51
Yes, for the purpose of witnesses, tries are unified.


### 2020-03-23

**mandrigin** 11:35
Re: merkelizarion. The spec already mentions CodeNode that can be replaced with normal branch/hash/valueNodes for merkelized code, so we can treat it the same way everywhere.

**mandrigin** 19:12
<@!364458974906548225> I'm finally traveling home after being quarantined after EthCC, so I'll return to the witness spec in a couple of days hopefully.

**pipermerriam** 19:16
👍 glad you're well (assuming that is the case).  Thanks for all your work on it thus far

**mandrigin** 19:17
yep, my covid test came negative, but I still needed (and wanted) to stay quarantined in St. Petersburg for 14 days just in case any symptoms appear

**mandrigin** 19:18
the last thing I wanted is to bring the virus to my family

**mandrigin** 19:19
so everything is fine, and I hopefully will be at my temp office in Krasnodar on Wednesday already 😄

**mandrigin** 19:23
and I'll go with your suggestion: will merge the doc in the current state and will add a ton of issues to make the changes more visible

**protolambda** 23:59
Hey, <@!420501213327392770> has a question about sparse merkle trees suitable for eth1-like state. <@456226577798135808> or <@!520564582196969472> can you help? <a:cketh:595706272658227251>


### 2020-03-24

**karl.tech** 00:02
Howdy yall! Thank you <@!203220829473996800>  for the intro 🙂 

Was wondering if anyone has implemented an optimized SMT for Geth's state tree. (for context this is for off-chain state tree calculations in optimistic rollup)

**mandrigin** 13:34
I think <@456226577798135808> is the right person to ask 🙂

**Deleted User** 13:51
<@!420501213327392770> Oh, no, we did not implement SMT for geth's state trie. We implemented binary version of it (but with the same patricia rules). I personally think SMT is not going far enough 🙂

**karl.tech** 14:24
Oh interesting! Is the code somewhere I can take a look at?

**karl.tech** 14:25
Also, when you say SMT is not going far enough what do you mean?

**Deleted User** 14:26
of course, you can look at the code, but it is quite entangled: https://github.com/ledgerwatch/turbo-geth/blob/master/trie/trie.go#L80

**Deleted User** 14:27
I mean that I would jump straight into self-balancing trees (I know there are some difficulty with the order of modifications having impact on the structure, but these could be dealt with)

**karl.tech** 14:44
Awesome thank you! Didn't realize it was in master! 

> jump straight into self-balancing trees
Ahhh yeah that makes sense. In this case self-balancing is a little more tricky because the reason I like SMTs is for their simplicity (especially when implementing it in a smart contract). But overall we definitely need some self balancing trees

**0xraino** 14:51
> Yes, for the purpose of witnesses, tries are unified.
<@456226577798135808> I don't understand how this is the case. From reading the spec, it still looks to me like it "ends" in the AccountNode because it just has a `storage_root` field.

**Deleted User** 15:20
<@!213672586264051717> it might be a problem with the spec then

**mandrigin** 15:39
hmm, from the witness spec
```
AccountNode{nonce:Int balance:Int storage:nil|Node code:nil|CodeNode|HashNode}
```
storage is a `Node`, so it could be a `BranchNode`, `ValueNode` etc.

**0xraino** 15:41
Ah, ok, that makes sense then

**0xraino** 15:41
I thought it was just a hash

**pipermerriam** 19:33
<@!296630428754771968> on the call today <please-someone-fill-in-the-blank> was very interested in getting together with you on the block size and propogation time stuff.  Sorry but I can't remember who spoke up, anyone able to fill in the blank?

**pipermerriam** 19:33
I believe it was somewhat specifically directed at understanding what our upper bounds are likely to be for overall witness sizes

**Deleted User** 19:34
It was Jared Wassinger

**pipermerriam** 19:34
anyone know if he's on this discord? or have contact information that they could forward on to <@!296630428754771968>

**Deleted User** 19:36
he used to be jwasinger#8326 in some other channel

**__lithp__** 19:41
Now I'm even sadder that I missed the call, I'd love to talk to him

**__lithp__** 19:43
I think getting better data on this piece could have a large impact on what the final stateless design looks like


### 2020-03-25

**jwasinger** 01:04
👋

**jwasinger** 01:06
Hi <@!296630428754771968> , yeah definitely would be interested to sync up and see what you've got and what your ideas are on this front

**Deleted User** 21:45
<@!682078300234973185> Almost forgot. You mentioned the textbooks that you'd recommend using for a better notation in the witness specs. Which textbooks are these?

**pauld.9606** 21:59
I said that I want to copy textbook proof techniques -- this is to make it easy for people to check.

**pauld.9606** 22:00
For unique readability, I am familiar with Ebbinghaus, Mathematical Logic, theorem 4.4, but I may also try Enderton, A Mathematical Introduction to Logic, section 1.3.1, 1.4.2, or 2.3.

For soundness of execution, I am looking at two popular texts, Harper, Practical Foundations for Programming Languages, chapter 6, and Pierce, Types and Programming Languages, chapter 8.3.

**pauld.9606** 22:01
But you want standard notation.

**pauld.9606** 22:02
For syntax, I think that we should use the most popular notation, [Backus–Naur form](https://en.wikipedia.org/wiki/Backus%E2%80%93Naur_form), or an extension of it.

**pauld.9606** 22:05
For execution semantics, we are using small-step rewrite rules, this falls under [operational semantics](https://en.wikipedia.org/wiki/Operational_semantics).

**pauld.9606** 22:07
I think that the syntax is the most important. The semantics may only be needed for the proof in an appendix, since most people won't actually use these semantics.

**pauld.9606** 22:13
Upon request, I can try to rewrite the spec in my own notation, based on Igor's current spec draft, trying to honor your format. Maybe this can help us iterate and move your draft to completion faster.


### 2020-03-26

**mandrigin** 13:53
I will add that to issues in the repo

**mandrigin** 14:02
<@!364458974906548225> I've merged the spec draft and created a label in the GH repo: https://github.com/ethereum/stateless-ethereum-specs/labels/witness
currently adding issues to it

**mandrigin** 14:05
> Upon request, I can try to rewrite the spec in my own notation, based on Igor's current spec draft, trying to honor your format. Maybe this can help us iterate and move your draft to completion faster.
<@!682078300234973185> I've merged the draft, so feel free to change the notation and submit a PR. I personally all up to standardize it. There are even 2 issues in this repo now.

**mandrigin** 14:19
okay, I've added a couple of issues, feel free to create more issues if you feel some more discussions are necessary

**pauld.9606** 14:31
Thank you <@!520564582196969472> .


### 2020-03-27

**pauld.9606** 13:36
This weekend, I will turn my focus to syntax notation, and I will give an update early next week.

**mandrigin** 15:24
Thanks!


### 2020-03-28

**pauld.9606** 01:34
I mentioned a witness generator tool on the last call. Such a tool is briefly mentioned in the [Stateless Ethereum roadmap, tools section, item 3](https://github.com/ethereum/stateless-ethereum-specs/blob/master/roadmaps.md#3-emulators-of-large-state-reorgs-and-various-contract-activity). I think that we should put a priority on such a tool since it is useful to the stateless Ethereum roadmap, research section, items 5, 7, 8, 11, 12, 13, 14, and 15.

**pauld.9606** 01:34
I drafted some motivations and goals for such a tool here https://notes.ethereum.org/6UCmx82tQ0yoJV5KR7A6OQ.

**mandrigin** 05:18
Thanks! I’ll read it and see what we already have


### 2020-03-29

**pipermerriam** 20:13
<@!296630428754771968> might be worth running your block propogation experiment again once https://twitter.com/peter_szilagyi/status/1243496759294337026 has taken hold on the network more broadly

**__lithp__** 20:14
Cool that it had so large of an impact 😍

**__lithp__** 20:14
And yeah, I think it'd be worth taking another stab at!

**pipermerriam** 20:14
Yeah, freeing up that much bandwidth could have a measurable effect.


### 2020-03-30

**pauld.9606** 13:45
An update.

Thanks to <@!520564582196969472> I for making major improvements to the spec document.

A proposal: Our witness spec should define a semantics rule alongside each syntax rule. This is called syntax-directed translation over an attribute grammar.

The reference is Aho et. al., Compilers: Principles, Techniques, and Tools, 2nd, chapters 2, 4, and 5. Note that this is considered the standard textbook and is used in many courses, which is great because using methods from this textbook will be less controversial.

I am particularly interested in how this textbook has methods to show that a syntax is unambiguous, which is exactly what we need!

Today I will start writing the syntax and semantics rules, while iterating with the textbook. I will give another update mid-week.

**.vbuterin** 17:49
Is there anyone here who has spare time (or knows someone with spare time) to work with myself and dankrad on building an eth1 client that uses polynomial commitments to store state?

**.vbuterin** 17:53
Turns out it's actually not all that hard.... potentially even less complexity than a binary tree because polynomial commitments don't have any "unevenness" that needs to be worked around

**Deleted User** 18:59
what programming language?

**fatimaflash** 19:05
I may be available

**.vbuterin** 19:13
I think we would be happy with any language

**.vbuterin** 19:14
Building off of geth is fine

**.vbuterin** 19:14
Or nethermind or besu or "openethereum"

**.vbuterin** 19:14
Or turbogeth 😋

**Deleted User** 19:15
I will be asking around

**.vbuterin** 19:15
I'm talking out of my league of expertise here but turbogeth may even be an easier base because as I understand turbogeth has more separation between state storage format and the state root construction

**Deleted User** 19:15
could be. There was a lot of effort to separate those yes.

**funnygiulio** 19:45
@vbuterin Hello, @Alexey told me that you are looking for someone that could help with building an eth1 client that uses Polynomial commitment. I would like to help, right now I have a task on Turbo-Geth but i can contribute afterwards.

**.vbuterin** 19:46
Yep! Are you on telegram btw? I could set up a chat with you and dankrad

**fatimaflash** 19:47
I would like to give a helping hand also

**funnygiulio** 19:48
<@!687974325072035882>

**funnygiulio** 19:48
this is my telegram

**Deleted User** 19:58
<@!399256149406515200> which languages/platforms do you like to work with?

**fatimaflash** 20:01
I lead a team of 5, so a few languages, but the main ones are Python, Go and Javascript

**fatimaflash** 20:01
We have a few things running in the Ethereum mainnet

**Deleted User** 20:02
wow, great

**Deleted User** 20:02
tell us more

**Deleted User** 20:02
are you using existing client implementations, or developing your own?

**fatimaflash** 20:03
Up until now we have developed a mobile wallet

**fatimaflash** 20:03
But now that we are following a bit on Eth2 development, we would like to do more things

**.vbuterin** 20:03
<@!399256149406515200> do you have a telegram?

**fatimaflash** 20:04
Yes <@399256149406515200>_CM

**_drinkcoffee** 23:09
<@!273808422753796097>, re: eth1 client & polynomial commitments: <@!574864862338088960>  and people from TeamX ( <@!689635476826619924> , <@!688889240125308981> , <@!692550965856829481> and others not on discord) from PegaSys could look at this in the context of Hyperledger Besu.


### 2020-03-31

**.vbuterin** 10:20
Oh cool!

**.vbuterin** 10:20
Are yall on telegram? Can add to the chat

**m.kalinin** 10:23
Could you please add me to the chat as well? if it's open for those who'd like to follow the progress as I am very excited about this topic -- @n0ble, in case of yes

**.vbuterin** 10:25
just added

**.vbuterin** 10:25
please check, want to make sure I did not add the wrong michael kalinin

**.vbuterin** 10:25
😋

**m.kalinin** 10:26
hm, I don't see any new chat in TG

**.vbuterin** 10:27
huh

**.vbuterin** 10:27
what is your TG then?

**m.kalinin** 10:27
n0ble

**.vbuterin** 10:27
ah see you

**m.kalinin** 10:28
thx!

**lightclient** 13:17
> Could you please add me to the chat as well? if it's open for those who'd like to follow the progress as I am very excited about this topic -- @n0ble, in case of 
<@!273808422753796097> I'd also like follow the progress, if you could add me to the chat that would be great 🙂 my tg is <@!543900561460822016>

**.vbuterin** 13:19
Added!

**trent_vanepps** 13:21
why not just make a new channel here?

**trent_vanepps** 13:21
seems significant enough

**.vbuterin** 13:21
ah I guess can do that too 😋

**trent_vanepps** 13:22
~~centralise~~ streamline all the things!

**.vbuterin** 13:22
hmmm.... /me has actually never created a channel on discord before

**.vbuterin** 13:23
how does one do this?

**djrtwo** 13:23
gotta have that admin privilege <@!273808422753796097> 😂

**.vbuterin** 13:25
yay thanks for the privilege!

**.vbuterin** 13:26
we have a new channel now 😋

**.vbuterin** 13:26
😋

**trent_vanepps** 13:27
💯

**trent_vanepps** 13:27
now I can lurk there too!


### 2020-04-01

**daoboymatt** 00:36
let me in too  <@557545210574536704>

**cryptolution** 00:36
And I?

**jc6763** 00:51
https://twitter.com/drakefjustin/status/1245111605282701313

**__lithp__** 03:13
PLONKs/polynomial-commitments look really nice. The bigest drawback I can find is the trusted setup, but I don't think this would be such a big problem. What's stopping us from trying to adopt them? I guess it's unproven cryptography, does it take too long to generate witnesses?

**pauld.9606** 18:12
An update for 0⇂\0߈\\ᘔ0ᘔ0 ;).

Aho's textbook chapter 4 explains how to define a syntax which is both unambiguous and efficient to parse. My goal is for the witness format to have both of these properties.

I started rewriting <@!520564582196969472>'s witness spec, deviating slightly, nothing major. The focus is no ambiguity and efficient parsing.

The most awkward part so far is enforcing that trees don't over-shoot the depth limit. I write these restrictions in plain English for now, because I don't want to introduce new notation.

For those who are both impatient and don't mind reading a work-in-progress, [here is a sneak preview of the witness spec rewrite](https://notes.ethereum.org/dfeV_C-pSI2h378AadR9DQ?view). I am happy with it so far, it is concise but dense. Not ready for pull request yet, and hackmd is easier for me to iterate on.

I need a break from reading Aho's textbook, so I will focus on the parser/generator implementation, and on the random witness generation tool.

I will give an update at the end of the week.

**.vbuterin** 21:43
<@456226577798135808> or anyone else, do you have stats on how long it takes to compute a poseidon hash?

**Deleted User** 21:44
I do not have such stats

**.vbuterin** 21:44
I guess doing it naively is basically the same as an elliptic curve multiplication

**.vbuterin** 21:44
And doing it with a ~100 MB lookup table would take 32 memory reads and 32 point additions (1/8 of a multiplication)

**.vbuterin** 21:44
So stats on how long it takes to do an ECMUL would be a good first approximation

**.vbuterin** 21:46
Basically, want to explore a third route toward eth1.x witness compression, which is using Poseidon hashes and then computing a SNARK or STARK over them


### 2020-04-02

**__lithp__** 16:50
I'm about to do a scan of recent blocks to collect some stats re code merkelization, while I'm here is there additional data that people want me to collect? My plans so far:
- For each block record the total size of all the contract bytecodes which are executed (except initcode, since that'll already be paid for)
- For each block record the total number of contract bytecode bytes which are actually executed
- The same, but instead of drilling down by block, drill down by contract bytecode, to see if there are any contracts which routinely execute a lot of bytes (require a large witness)

**axic3354** 17:07
Commonly used contracts in blocks (both contracts called by multiple transactions, and indirect contracts which are called by the transaction targets, such as libraries or tokens).

**__lithp__** 17:09
Currently I'm logging, for each block, the list of contracts which were used, so that'll be easy to report!

**axic3354** 17:10
Do you plan to record the actually used number of bytes (instructions) for those as well? Not just the tx targets?

**axic3354** 17:11
I assume you plan to record all these for "the list of contracts which were used". That should be a good dataset.

**__lithp__** 17:12
[attachment: Selection_124.png]

**axic3354** 17:13
`0xdc41...`, etc are EOAs?

**__lithp__** 17:13
So far I've got this ^ 

I'm recursing into all the subcalls, so "reads" and "total_code_size" for the transactions and for the block summary include every contract bytecode which is executed (except for initcode)

**__lithp__** 17:13
I assume so

**axic3354** 17:13
I mean those with 0 reads

**__lithp__** 17:13
Yeah, it looks like it: https://etherscan.io/address/0xdc41bfacfaaf8b0f0949ab5a3f18f47063ae62fb

**axic3354** 17:17
Interesting side note: targets of `coinbase` and `selfdestruct` are not executed. Those should not be needed to be provided in the witness. Did anyone think about these edge cases?

**axic3354** 17:18
Their code is not needed, but their account may be if it had a balance.

**axic3354** 17:19
<@!296630428754771968> maybe also record accounts which are targets of those two in a block and are never executed

**__lithp__** 17:20
IIInteresting, I didn't realize coinbase txns don't execute any code, though it makes sense

**__lithp__** 17:20
I *think* those will show up as addresses with code but zero reads, but it's worth checking before I start this thing running

**__lithp__** 17:21
Although, `selfdestruct` will have some reads, won't it? We need to read the `selfdestruct`!

**axic3354** 17:23
In the caller yes, but the callee of the selfdestruct is not executed.

**axic3354** 17:24
Maybe what you want to record is the kind of "touch" each account receives: tx target, coinbase, selfdestruct, call, callcode, delegatecall, staticcall, extbalance, extcodehash, extcodesize.

**__lithp__** 17:25
I'm still a little confused about the `selfdestruct`. You're talking about the case where I do a callcode and then the other contract's code calls `selfdestruct`?

**axic3354** 17:27
The destination of `selfdestruct`, who receives the balance, is not executed. The contract in which `selfdestruct` is running *is* executed.

**__lithp__** 17:27
Ahhh

**__lithp__** 17:30
I like the idea of recording why an account was included in this list. You also just made me realize that I'm not recording `extcodesize` calls

**__lithp__** 17:37
Oops, I also wasn't recording reads caused by `extcodecopy`, thanks for the help!

**axic3354** 17:39
Well and also create/create2 :)

Because those definitely don't need to be submitted


### 2020-04-03

**s1na** 09:58
That's great <@!296630428754771968> ! You're probably counting `codecopy`, but worth a mention (I forgot it initally, luckily tests caught it)!
If the data also showed which bytecode indices were touched, we could try various chunking/merklization algos locally without needing to scan the blocks. But that'll probably grow the dataset size and complexity so not sure if its worth it

**s1na** 10:04
Oh and re `extcodesize` , probably better to count it, but my guess is we'll have to encode code size at the account level anyway, so it won't be necessary to send the whole contract code only to measure its size

**axic3354** 10:52
`extcodesize` is used by solidity contracts since a year or two prior to calls to check if destination exists or not.

**axic3354** 10:53
Also some contracts manually do the same with `extcodehash`. Likely, just how clients store this, the witness should encode both size and hash outside of the code, otherwise merklization is useless.


### 2020-04-04

**holiman** 10:47
Skimming the convo here... If I were to record state access, I would not record at op level, but shim the state-access interface, and record every load. That would mean that two loads (extbalance followed by extcodehash) would only show up once. Any reason to not do it in that approach?

**pauld.9606** 20:53
This is an update on my rewrite of the witness spec.

I made major progress. Most notably, my rewrite is now much closer to <@!520564582196969472> 's spec, in hopes that it will be less controversial to merge.

There is some awkwardness. The Ethereum state tree includes restrictions like (i) leaf nodes are at a specific nibble-depth, (ii) extension nodes are not parents of extension or leaf nodes, (iii) the maximum nibble-depth is never exceeded, (iv) account nodes are not descendants of account nodes, and (v) nibbles must be handled somehow.

To capture all of these things, I had to add new syntax rules and new notation.

If there is negative feedback about too much syntax and notation, a solution may be to keep fewer syntax rules while dumping these extra restrictions into validation rules. So each syntax rule would have an associated semantics rule AND optional validation rules. I am sympathetic to "economy of thought", so I am willing to try this.

Judge for yourself whether the current draft has too much syntax and notation. It is at the same link as posted above, https://notes.ethereum.org/dfeV_C-pSI2h378AadR9DQ?view .

<@456226577798135808> <@!520564582196969472> <@!364458974906548225> and all interested parties, I will "hop-on" the witness voice channel on Monday, say at 6 PM Berlin time, noon New York time. I wish to briefly explain my witness spec rewrite, and ask for advice on whether and how to merge such a monster rewrite into the current witness spec doc.

**Deleted User** 21:07
Hi <@!682078300234973185> Thank you for this work. I only read the first part of it so far (Design Goals), but I will read the rest too, of course. hopping onto the voice channel is a great idea

**.vbuterin** 21:30
Is the goal to write a witness spec that works for both the new binary tree and the existing hexary tree?

**.vbuterin** 21:30
If so, are we sure that's a goal we want to have?

**.vbuterin** 21:30
given that stateless won't really be viable before we have binary

**Deleted User** 21:36
the modification to go from hex to binary isn't going to be large. Spec for hexary allows us to compute witneses on the existing data. And we can do a lot of work on the witnesses regardless of whether they are hexary or binary. For example, we can spin up a new optional network for gossiping hex witnesses and play with partitioning to better relay


### 2020-04-05

**mandrigin** 06:53
yeah, let's go and discuss that in the voice channel
one thing I've noticed is that you have a prefix notation there for nodes
(like `branch_node child1 ... childN`) and we use suffix one `child1 ... childN branch_node`. That was done to simplify witness parsing with a pre-allocated stack of fixed amount (not taking into account the trie itself). You basically push `child` values to a stack (that can't be more than 16 elements in hex trie), and then replaces them with a single  `branch_node`. 
As I see, in your implementation, I'll have a stack of variable size (or recursion) that will put more pressure on the garbage collector/other memory management system.

**mandrigin** 06:57
One more thing is I'm not sure we need to send number of tries in a forest. If there aren't enough of them, we will most probably know that when we will verify a witness (and we will need that to mitigate some attacks). I think there we can just read until EOF or rely on underlying network protocols to provide us the size.
That's a more open question and it will save us just 32 bits per witness, so maybe it isn't crucial

**mandrigin** 07:00
<@!682078300234973185> <@!364458974906548225> <@456226577798135808>  and other interested people. I've created a calendar event so we don't mix up the timezones and DST stuff: https://calendar.google.com/event?action=TEMPLATE&tmeid=Xzhnc2plY3BqOGtwM2liOXA2NTMzaWI5azY0cWo4YjlvNnNzM2NiYTQ2c3M0NmQ5ZzY1MmphY2k1OGcgaUBtYW5kcmlnaW4ucnU&tmsrc=i%40mandrigin.ru

**80raghavendra** 07:06
Slide 22 of the slides in http://web.cse.ohio-state.edu/~rountev.1/756/pdf/SyntaxAnalysis.pdf provide an explicit stack algorithm for analysing LL(1) grammar. Paul claims that it is a LL(1) grammar. I have not verified it. Proving it should be simple. If it is, then we get the proof of unambiguity for free, as it is well known that LL(1) grammars are unambiguous

**mandrigin** 16:44
Is it a fixed-size (or capped from the top) stack of a reasonable size? Because that is one thing that allows efficient processing if we talk about allocation.

**pauld.9606** 20:24
I think that both prefix and postfix formats are ok. I currently favor a prefix format because it simplifies formalization and has some nice properties. But maybe postfix has advantages too.

Yes, the prefix format also has a stack-based parsing algorithm, using a table generated from the syntax. I don't know the max stack depth, but for a naive implementation it may be worst-case 128 kb, average case 16kb, and much less if you are clever about how you store merkle hashes. I am open to implementing such a table and stack-based parser. I think that YACC or Bison could generate such a parser for us too.

**pauld.9606** 20:26
<@!520564582196969472> I removed numtrees, which I agree is non-critical, and we can decide later if we want back.

**pauld.9606** 20:28
<@!689635476826619924> For theoretical purposes, it is LL(1). For practical purposes, many syntax rules are parameterized, since if all parameters were expanded, there may be thousands of syntax rules. I hope to show unambiguity by using methods in Aho's textbook chapter 4, which is what your slides are also based on.


### 2020-04-06

**mandrigin** 16:39
https://github.com/ethereum/wiki/wiki/Design-Rationale

**mandrigin** 16:39
> Using sha3(k) as the key in the "secure tree" (used in the state and account storage tries): this makes it much more difficult to DoS the trie by setting up maximally unfavorable chains of diverge nodes 64 levels deep and repeatedly calling SLOAD and SSTORE on them. Note that this makes it more difficult to enumerate the tree; if you want to have enumeration capability in your client, the simplest approach is to maintain a database mapping sha3(k) -> k.

**sky.cactus** 19:19
Is ETH 2.0 actually switching to sha3, or are we still calling keccak256 sha3?

**axic3354** 19:21
Wrong channel?

**Deleted User** 19:27
no, I think it is related to what Igor posted above, which is in turn related to what we discussed on the voice channel earlier

**Deleted User** 19:27
the question was

**Deleted User** 19:28
if the addresses in Ethereum are just results of keccak256, chopped to 20 bytes, why did we need to hash them again before inserting into the trie?

**Deleted User** 19:29
the only answer I had was that grinding through public key computation and 2 keccaks is harder than grinding through public key computation and 1 keccak

**Deleted User** 19:30
In other words, we understand the justification behind hashing storage locations. But is hashing the addresses of accounts really justified?

**axic3354** 19:31
> no, I think it is related to what Igor posted above

Something happened to my discord because the last I see is what I wrote on the 3rd

**axic3354** 19:32
A restart fixed it.

**sky.cactus** 19:34
<@456226577798135808> Yes, it makes it expensive to do targeted account proof attacks.

**sky.cactus** 19:34
If you just use the address as the merkle-patritia trie path, then someone can send 1 attoeth to each of 64 addresses to ensure that the target account has the largest proofs possible.

**Deleted User** 19:35
I get that. But addresses themselves are kind of product of hashing too

**sky.cactus** 19:35
By hashing the address, the attacker needs to grind 2^256 addresses to achieve that.

**Deleted User** 19:36
the question was - why single hashing is enough for storage items but not enough for accounts

**sky.cactus** 19:36
The issue is that you can send to an address without knowing the secret that generates that address.

**sky.cactus** 19:36
Because you can't attack someone else's storage.

**Deleted User** 19:36
Ah, I got you

**sky.cactus** 19:36
If some contract wants to blow up their own trie, then whatever.

**Deleted User** 19:36
now it is all clear to me

**Deleted User** 19:37
thank you very much

**sky.cactus** 19:39
Though, I suppose in terms of blowing up storage state (not attacking a specific account), you do get the most bang for your buck by doing 64 sstore operations with targeted paths in a single contract.

**sky.cactus** 19:40
Ah, maybe not since it is a hash of the slot.

**axic3354** 19:41
>  Is ETH 2.0 actually switching to sha3, or are we still calling keccak256 sha3?

Back to this though. Did anyone consider switching the hashing algorithm as part of the binary switch? (It would also , among others, mean addition of a new opcode to the EVM.)

As far as I know everything stays keccak256 so it would be advisable to not call it "sha3".

**Deleted User** 19:41
we did consider that, yes

**Deleted User** 19:42
and it is totally possible, of course

**sky.cactus** 19:42
I'm fine with either, but if we are staying with keccak256 I think we should take care to not call it sha3.  That naming issue has caused a ton of headache for me and others over the years.

**axic3354** 19:43
> we did consider that, yes

Is there any short writeup of pros/cons?

**axic3354** 19:44
The only realistic change I could see is hashing change in the trie itself, but it would be harder to change storage and perhaps very impractical to change addresses. The main downside is that now a mixture of hashing algorithms are used and all have to be well supported in the EVM.

**Deleted User** 19:45
there is no writeup, because we don't know what hash function we would change to 🙂

**sky.cactus** 19:45
I think it is important that the EVM can validate proofs, which means we would need a new EVM instruction in that case.

**Deleted User** 19:46
there is BLAKE2 🙂

**axic3354** 19:46
One reasonable change could be considering sha2 as eth2.0 relies on that heavily and in a merged future that would mean a single algorithm for a lot of things.

**Deleted User** 19:47
this is going to be good for bitcoin, of course 😁

**axic3354** 19:48
Need to merge bitcoin into eth2, as well.

**pauld.9606** 20:28
A scan through the yellow paper shows that Keccak256 is used for many things: computing addresses, computing tree paths, merkle hashing, computing codeHash, transactions, blocks, and mining. Pretty much everywhere. And devp2p too.

**axic3354** 20:30
And in ethash too 😉


### 2020-04-07

**80raghavendra** 05:00
<@!682078300234973185>  Comment / Input 1: May a few sentences clarifying the notion of parameterised non-terminals will help? Something along the following lines. 

A <NonTerminal(d<64)> means that there exist different non terminals of the form NonTerminal(0), NonTerminal(1), up to NonTerminal(63). However all the productions for these non-terminals take the same form. Hence they are described in a single production with parameterised non-terminals.

Am happy to add if I have the rights.

Q1. Should the non-terminal <Tree> also be parameterised? 

Comment 2: One advantage over <@!520564582196969472>  approach here is that there is no need for a separate set of substitution rules.

Q2. Is a merge with Block Witness specification GitHub repo planned?

**pauld.9606** 12:57
<@!689635476826619924>  thank you for your review!

Comment 1 response. Makes sense. Updated the 11th notation bullet point like you suggested.

Q1 response. I thought about it. I think that <Tree> should remain as a high-level entry-point to start the witness, no parameterization is needed for this. Parameterization can start within <Tree> or later. Of course, this is a subjective decision and I am willing to change it.

Comment 2 response. Yes, the prefix notation allows stating semantics rules alongside syntax rules. Syntax-directed translation is nice. Not sure whether <@!520564582196969472> 's postfix notation allows this.

Q2 response. I chatted with <@!520564582196969472>  and <@456226577798135808>  yesterday. We agreed that the formats are almost identical, except mine is in prefix notation and <@!520564582196969472> 's is in postfix notation. We don't know which is better. I didn't make a PR yet because I don't want to put any pressure on <@!520564582196969472> . So mine will remain in a notes doc for another week to give <@!520564582196969472>  and <@456226577798135808> a chance to evaluate prefix notation, and give me a chance to evaluate getting guarantees from postfix notation.

**Deleted User** 20:20
<@!682078300234973185> I am just reviewing the doc. I think the production `Branch_Node(d<64)` should have `Tree_Node(d+1)` in its children

**pauld.9606** 20:22
Yes, typo, good catch.

**Deleted User** 20:22
Now I have seen what you've done. I think you have described formal syntax

**Deleted User** 20:23
but not formal semantics. So your document is complementary to Igor's

**Deleted User** 20:23
and there needs to be the 3rd document too, of course

**pauld.9606** 20:23
Hah, yes.

**pauld.9606** 20:24
We need to define "block witness". Then we can formalize semantics.

**Deleted User** 20:25
the 3rd document would describe how to construct root hash of the structure. Currently it is in the Yellow Paper, but in a non-compatible notation to ours

**Deleted User** 20:25
but let me think about it a bit more

**Deleted User** 20:25
perhaps you have already packed most of our semantics in your syntax

**Deleted User** 20:28
Syntax describes the language of admissible binary strings that could be parsed. It is expressed as a grammar currently. What we were trying to do with the our "semantics" I guess, is to describe how to transform that binary string into the root hash (or a structure which can be accessed and modified during block execution)

**Deleted User** 20:29
so proper definition of semantics would also need to specify how, given the structure of the witness, to do things like GetAccountByAddrHash, InsertAccount, DeleteAccount, etc. for the storage items too

**pauld.9606** 21:14
After some thought, what you said is ineresting. Functions like `GetAccountByAddrHash()` can map witnesses to parts of witnesses. And functions `Insert/DeleteAccount()` can rewrite witnesses. And `Merkleize()` can map a witness to 32-bytes. So much of ethereum is defined recursively as operations on byte arrays.

I was thinking that we would instead extend the yellowpaper's definitions in section 4.1 and appendix D to define "block witness". And the witness syntax would translate byte arrays to abstract "block witnesses" which each client can handle their own way.

Not sure which is better. Maybe we can eventually have both of these definitions and show that they are characterizations of each other.


### 2020-04-08

**80raghavendra** 01:20
<@!682078300234973185>  Regarding parameterisation of <Tree>
Suppose we have:
<Block_Witness> := v : <Version> t1:<Tree> t2:<Tree>,
<Tree> := 0xbb c1: <Custom> n1:<Tree_Node(0)>
<Tree> := 0xbb c2: <Custom> n2:<Tree_Node(0)>
<Tree_Node(0)> := 0x03 h1:<Bytes32> // First Tree
<Tree_Node(0)> := 0x03 h2:<Bytes32> // Second Tree
with the plan to encode two separate trees, then this would give two choices to expand <Tree> for t1 and t2, which makes it not correct. Hence I think parameterisation of <Tree> is necessary. This would also mean that the production for <Tree> should be in the form <Tree(d)> := 0xbb c:<Custom> n:<Tree_Node(d)> ... note the updated parameter of Tree_Node.

May be I am wrong. Let me know.

**80raghavendra** 01:34
<@!682078300234973185> On the similar lines, I see that <Tree_Node> on the same level of the parse tree has the same parameter number. Should it not be different? In that case we need an encoding scheme for these parameters.

**pauld.9606** 02:07
<@!689635476826619924> I would encode the Block_Witness you describe as `0x01 0xbb 0x00 0x03 h1:<Bytes32> 0xbb 0x00 0x03 h2:<Bytes32>`, which is two trees with root nodes as hash nodes h1 and h2, respectively. I don't understand how you define non-terminals `<Tree>` and `<Tree_Node(0)>` multiple times. t1 and t2 are bound to two invocations of the same `<Tree>` rule, not separate rules. I agree that it may be confusing because `<Tree>^*` notation is another parameterization, so maybe there should be a syntax rule `<Block_Witness(n)>` for each `n>=0` corresponding to how many times we repeat `<Tree>`, and a separate rule to parse `n` and call the specific `<Block_Witness(n)>`.

**pauld.9606** 02:09
But then there would be billions of syntax rules.

**80raghavendra** 03:05
<@!682078300234973185> For the binary example: 0x01 bb 00 03 h1 bb 00 03 h2, from your witness spec, we will have the instructions:
BW := <Version> <Tree> <Tree>
<Version> := 0x01
<Tree> := <Custom> <TreeNode(0)>
<Custom> := 0x00
<TreeNode(0)> := 0x03 <Bytes32>
<Bytes32> := <Byte>^32
<Byte> := h1 | h2
Right? 

I believe for a similar but different example: 0x01 bb 00 03 h2 bb 00 03 h1, we will have the same set of instructions. 

It does not look like a problem for this small example where a trie is just a single node. But when tries contain different nodes, it is possible for a node belonging to a second trie, to be put in the first trie, while reconstructing from the witness instructions. 

Am I missing anything?

**80raghavendra** 03:10
> But then there would be billions of syntax rules.
<@!682078300234973185> But can be templated with parameters

**80raghavendra** 04:48
One solution for determining the parameters is to append the branch-label (nibble value in Hexary trie, and bit value in a binary trie) to the parameter. I think we  need to update only the rule for <Branch_Node(d)>:

<Branch_Node(d)> := …. c[i]<Tree_Node(di)> … 

Where di is just plain concatenation of d and i. An example parse tree for binary tries:
TreeNode(1)
       |
BranchNode(1)
   /                     \ 
TreeNode(10)   TreeNode(11)
 |
BranchNode(10)
  /                        \
TreeNode(100)   TreeNode(101)

**pauld.9606** 04:51
Looks correct except I'm not sure what `<Byte> := h1 | h2` means. I think that `h1` and `h2` are variables bound to whatever is parsed by different invocations of `<Bytes>^32`.

**pauld.9606** 04:52
There is no syntactic restriction on data (leaves, hashes, etc) is put in each tree. The syntax just restricts the structure.

**80raghavendra** 04:52
But finally we would need to bind it to one specific value. I read h1 and h2 to be concrete root hashes of tries

**pauld.9606** 04:54
I don't think that `<Tree_Node(d)>` needs any more parameters. It is a recursive definition. <Tree_Node(5)> represents all possible tree nodes at nibble-depth 5.

**pauld.9606** 04:56
Supporting multiple trees is for breaking a witness into chunks. But that is not specified yet, the syntax will change to accommodate it.

**80raghavendra** 04:58
Okay. I didn't realize that. Then why does the rule for BlockWitness contain a list of trees?

**pauld.9606** 05:03
Each witness chunk will be a `Tree` in the list. Maybe `Tree` is not a good name for a witness chunk.

**80raghavendra** 05:07
I don't quite get it. You say witness chunks are not supported, but they are in the rule for Block_Witness. For this concrete example, can you describe what your encoding looks like?
Root1          Root2
  /    \              /       \
h1    h2         h3     h4
If you think I am wasting this channel's thought space, I am happy for a zoom call. Let me know

**pauld.9606** 05:16
The encoding for your concrete example is: `0x01 0xbb 0x00 0x00 bitmask1:0x0003 0x03 h1:<Bytes32> 0x03 h2:<Bytes32> 0xbb 0x00 0x00 bitmask2:0x0003 0x03 h3:<Bytes32> 0x03 h4:<Bytes32>` where I chose the bitmasks to say that the last two children are present.

**80raghavendra** 05:16
The set of instructions?

**pauld.9606** 05:19
Each witness chunk will be a `<Tree>`. Also, `<Tree>` may correspond to things for syncing and other p2p stuff. Maybe the name `Tree` is not a good one.

**80raghavendra** 05:21
I agree. My bad.

**pauld.9606** 05:23
I'm not sure what instructions are. I will annotate the encoding the best I can. `version:0x01 tree1:0xbb custom1:0x00 branchnode1:0x00 bitmask1:0x0003 hashnode1:0x03 h1:<Bytes32> hashnode2:0x03 h2:<Bytes32> tree2:0xbb custom2:0x00 branchnode2:0x00 bitmask2:0x0003 hashnode3:0x03 h3:<Bytes32> hashnode4:0x03 h4:<Bytes32>`.

**80raghavendra** 05:25
Sorry, i understood. We convert the tries to instructions and parse it back to tries. I got confused between parse trees and the tries.

**80raghavendra** 05:26
Anyways, how exactly would you extend for accomodating witness chunks?

**pauld.9606** 05:32
We have not yet defined what "witness chunk" means. Maybe each witness chunk will be a subtree, so we would specify a prefix path with each subtree. This subtree prefix path may go in the <Custom> data section, or we may change the syntax.

**pauld.9606** 05:34
But <@!520564582196969472> and <@456226577798135808> have no obligation to use my spec, and they are evaluating options now.

**80raghavendra** 05:35
Now, I don't get the rationale for parameters in non-terminals at all. What is the problem in using Tree_Node(d) in place of Tree_Node(d+1)? Can you give me an example?

**mandrigin** 05:40
In our vision it has to be a subtree

**mandrigin** 05:40
Because then you get root hash checks for free

**mandrigin** 05:40
If you build the trie from the chunks from top to bottom

**mandrigin** 05:41
The first chunk will be matched against the block root hash

**mandrigin** 05:41
The next sub tries will be attached to hash nodes in this trie

**mandrigin** 05:41
So you know their root hashes

**mandrigin** 05:41
Etc

**mandrigin** 05:42
It’s not that it is impossible to validate in some other way, but we already have this mechanism

**pauld.9606** 05:43
Parameter `d` represents nibble-depth. `<Branch_Node(5)>` has children `<Tree_Node(6)>`. The reason for parameterizing depth is to limit tree depth in the syntax. For example, we can't have `<Tree_Node(100)>`   because this would exceed the maximum nibble-depth.

**pauld.9606** 05:44
<@!520564582196969472> I agree that your way of chunking is a good way to do it.

**80raghavendra** 05:44
<@!520564582196969472> Subtree chunking sounds good

**mandrigin** 05:47
One side effect of that is that then the same witness can be used for semi stateless sync that I did. When you need to just update the existing trie paths often multiples times per block

**mandrigin** 05:47
(semi-stateless is when you are keeping the trie between block executions instead of rebuilding from scratch)

**80raghavendra** 05:51
<@!682078300234973185> Proving your grammar is LL(1) is very easy. From the rules, it is clear that the parsing table will have at most 1 rule. Hence it is unambiguous as well.

**pauld.9606** 05:58
Thank you <@!689635476826619924>. It was designed to be unambiguous. I still think that it needs a written proof of unambiguity, especially if we add optimizations.


### 2020-04-11

**mandrigin** 16:43
<@!682078300234973185> I made a naive PoC of generating and parsing a prefix witness https://github.com/ledgerwatch/turbo-geth/pull/440

**mandrigin** 16:43
it is currently running on the mainnet (tested 2333000 blocks so far)

**mandrigin** 16:45
one gotcha: I just reversed the list of ops in our (turbo-geth) witness format. 
That made it almost like what you have described. One gotcha: branch children are stored in the reverse order.
But I adjusted the parsing code to account to that.

**Deleted User** 17:17
We also discussing the performance implications. From the first sight, it looks like the performance of trie construction would be very similar. However, the performance of simply computing the hash without building a trie could be worse for the prefix notation. This is because we need 2 additional stacks to remember branchNode mask, and the remaining number of children (when remaining number of children is 0, we pop branchNode mask from the `maskStack`, then pop required number of children from the `hashStack`, then compute the hash of would-be branch node and push it back to the `hashStack`). In the suffix notation, we only needed `hashStack`, because branchNode with its mask always appears when all the children are already on the stack, so the mask appears exactly where it is needed, and does not need to be kept around.

**Deleted User** 17:23
the overhead of these two stack is likely to be quite small though, so I suspect we can optimise it to the point where prefix and suffix notations have almost the same performance


### 2020-04-12

**mandrigin** 10:44
It looks like we can parse the prefix witness by the existing code with minimal changes, if we just traverse it backwards. I implemented the code here:  https://github.com/ledgerwatch/turbo-geth/compare/prefix-witness-parse-backwards

It will lose streamability of course.
But I don't think it is a big problem because we want to split it to chunks and propagate chunks around.
That way it doesn't matter if we can stream a single chunk or not.

**mandrigin** 10:51
This code is PoC, it creates prefix witnesses for the mainnet, and runs blocks using them. It is the same way we tested all our algorithms.
I tested it successfully on first 900.000 first blocks, it works (the test is still running in background).

**mandrigin** 12:52
<@!682078300234973185> <@!689635476826619924> <@!364458974906548225> and <@456226577798135808> 
I tried to come up with the goals of the specification document itself, so we can be on the same page about it. 

I keep the PR open to get your feedback and align these goals. If you feel like they are okay, please leave `+` as a comment to this PR.
Otherwise, I'm open to any feedback.

https://github.com/ethereum/stateless-ethereum-specs/pull/19

**80raghavendra** 14:01
<@!520564582196969472> I have added a comment to your PR on goals with 2 additional goals of formal analysis and reference tests.

**80raghavendra** 15:23
<@!520564582196969472> I always thought that the Merkle proofs do not contain the Trie root. A candidate Merkle root is computed using the data provided and its Merkle proof, which is then matched against an expected root. But I see in the high-level algorithm that len(witness) is checked with 1, and also correspondingly defined in the section on “Success criteria: a single trie". If my understanding is correct, even when there is one trie to be constructed, the proofs can end up with multiple nodes in the top. In fact, there should be 15 nodes.

**mandrigin** 15:26
our block witness always builds a trie with a single root, the root branch node (or an extension if there is only one child) is always included

**mandrigin** 15:27
it is basically a subset of  the state/account trie that is used for normal block execution

**mandrigin** 15:27
with some paths replaced by hashes

**mandrigin** 15:35
at least we need to know which children are non-nil in subtrie roots if we want to be able to do subtrie-based witness chunking

**80raghavendra** 15:36
I see that the API eth_getProof does return the root along with other data.

**mandrigin** 15:39
> <@!520564582196969472> I have added a comment to your PR on goals with 2 additional goals of formal analysis and reference tests.

<@!689635476826619924> hmm, I don't see that comment 😦 can you double-check? maybe it is github being annoying...

**80raghavendra** 15:39
> at least we need to know which children are non-nil in subtrie roots if we want to be able to do subtrie-based witness chunking
<@!520564582196969472> Yes, that merits a BranchNode with a bitmask at the top, that too with a special way to treat that the data is sitting in a special place. For example, BRANCH {0b 0000000000000001, 4} shows that there is one subtrie as the last child, and the data being checked should be placed at 4.

**80raghavendra** 15:41
I have now updated my comment to your PR by tagging you. Hopefully you should see it now.

**80raghavendra** 15:41
I can see for sure

**mandrigin** 15:43
😦
[attachment: unknown.png]

**80raghavendra** 15:43
I have left a comment inside the files. Please click on "files changed"

**mandrigin** 15:45
nope, empty
[attachment: unknown.png]

**mandrigin** 15:46
maybe github is having some sharding issues...

**mandrigin** 15:47
ah, now I see it

**mandrigin** 15:47
yeah, those are good ones, I'll add them

**80raghavendra** 15:49
Can GUARD be anything other than NBITSET(mask) == k OR has_code == bool has_storage == bool?

**80raghavendra** 15:56
Q2. Is it possible to get a dump of eth_getProof of a specific address, and some storage locations? This will help us see real Merkle proofs and crosscheck the witness spec.

**mandrigin** 15:58
Nope. Keep in mind that these GUARD statements are not part of the witness format, they are parts of the witness parsing algorithm.

**80raghavendra** 15:59
Yes, I get it. It is part of the fixed substitution rules, that help interpret the witness instructions.

**mandrigin** 16:00
A2: Probably. I didn’t use that api that much.

**mandrigin** 16:00
you need a block number and storage/account addresses

**80raghavendra** 16:02
Yes, any block number / storage / account address should do, as long as we can verify that proof. I don't see any api for verifying a proof!

**Deleted User** 16:04
<@!689635476826619924> you would need to write quite a lot of code to try to verify the correspondence between multiple eth_getProof calls and one witness. Not sure it is worth the effort

**80raghavendra** 16:06
But, how has <@!520564582196969472> tested them on Eth1 blocks?

**80raghavendra** 16:09
I thought it involved querying using eth_getProof API.

**Deleted User** 16:10
no, the witness are not related to eth_getProof API

**Deleted User** 16:10
we have re-executed all historical transactions based on the generated witnesses

**Deleted User** 16:10
to make sure that the root hash matches the header state root, and that all operations succeed and produce expected result

**Deleted User** 16:11
that's why performance is important, otherwise it would be impractical to do such backtesting

**80raghavendra** 16:14
What exactly is the definition of witness? I was assuming that witnesses correspond to Merkle proofs

**80raghavendra** 16:15
From this post: https://ethresear.ch/t/the-stateless-client-concept/172

**80raghavendra** 16:19
> we have re-executed all historical transactions based on the generated witnesses
<@456226577798135808> How was witnesses generated?

**Deleted User** 16:20
we have code in turbo-geth that can generates witnesses as we process the blocks

**Deleted User** 16:21
this was first implemented, and then specified 🙂

**80raghavendra** 16:21
You mean for the part of the data that the block accessed. Do you have separate read-witness and write-witness?

**Deleted User** 16:22
yes. no.

**80raghavendra** 16:23
Please point me to the specific function inside turbo-geth that generates witnesses. Is it not a multi-Merkle proof for the data that the block accesses?

**80raghavendra** 16:24
From this definition from Vitalik https://ethereum-magicians.org/t/protocol-changes-to-bound-witness-size/3885, it should be.

**Deleted User** 16:25
https://github.com/ledgerwatch/turbo-geth/blob/master/trie/witness_builder.go#L38

**Deleted User** 16:25
yes, it is a multi-merkle proof for the data that the block accessed


### 2020-04-13

**will7466** 14:01
> I'm about to do a scan of recent blocks to collect some stats re code merkelization, while I'm here is there additional data that people want me to collect? My plans so far:
> - For each block record the total size of all the contract bytecodes which are executed (except initcode, since that'll already be paid for)
> - For each block record the total number of contract bytecode bytes which are actually executed
> - The same, but instead of drilling down by block, drill down by contract bytecode, to see if there are any contracts which routinely execute a lot of bytes (require a large witness)
<@!296630428754771968> 

Some of this data we can already query historically - I used alethio's data pipeline and these queries can cover historical data and run in 30 seconds to a minute and half. 

To measure the "actual executed", we can just sync a node once and log this data and upload it so we can write map reduce jobs/hive/spark against it historically and then can graph pretty quickly/join/structure new data. Also can run matplotlib against this using something like databricks etc.

Anyways, here's a doc with some query wishlists and discussions of what we'd need to do to get some of the expanded data (particularly at the opcode level). The cool thing is once we upload this/sync a node once with additional logging, this data is forever available via map reduce queries and historical partioning can be done in a minute.

https://github.com/villanuevawill/query_wishlist

**sandra_johnson** 21:40
Hey <@!386690701343326219>, not sure if this information is already collected, but if not, could you please capture gas details to help with analysing witness gas accounting?

**__lithp__** 21:49
Hi <@!386690701343326219>, I wrote up some results here: https://ethresear.ch/t/some-quick-numbers-on-code-merkelization/7260

**__lithp__** 21:50
All the blocks I sampled touched less than 250KB of contract code, which is a much smaller number than I was expecting! Most blocks touch just 15% of of the contract code of the executed contracts.


### 2020-04-14

**axic3354** 14:04
Nice work <@!386690701343326219> getting these out!

For context, here is the list queries originally collected by <@!259648573401071617>, <@!682078300234973185> and myself: https://notes.ethereum.org/yXRGmZAyTGW_rfuV1MC5ZA

It is currently a random mix of things people were interested in. Would be useful to set a few goals and brainstorm what queries need to be conducted to answer those goals.

**mandrigin** 14:28
and that's me again, I moved some info out of the witness spec and added some introductory info to README.md
https://github.com/ethereum/stateless-ethereum-specs/pull/20

will continue to simplify/edit the witness spec

<@!682078300234973185> I think I will use your notation for our witness spec, because it is definitely more standard


### 2020-04-15

**mandrigin** 10:24
<@!682078300234973185> I merged your PR

**mandrigin** 10:24
also, I merged some improvements to the README file: https://github.com/ethereum/stateless-ethereum-specs

**mandrigin** 10:24
I'll re-read the spec and will continue working on that after the overhaul


### 2020-04-17

**80raghavendra** 14:15
<@520564582196969472> <@682078300234973185> Suppose the state of only one  contract is changed in a block. Then the witness should have the multi MP for its updated elements of its storage trie, as well as the MP of the updated contract account in the state trie, unless the entire contract data is passed. Am I right?

**Deleted User** 14:35
There is actually an example of such witness, from the mainnet, for block https://etherscan.io/block/5790929

**Deleted User** 14:36
here is how the witness looks like

**Deleted User** 14:36
https://github.com/ledgerwatch/ledgerwatch.github.io/blob/master/state_hex_5790928.dot.png

**Deleted User** 14:37
there is also a binary tree version of it: https://github.com/ledgerwatch/ledgerwatch.github.io/blob/master/state_bin_5790928.dot.png

**80raghavendra** 15:03
Thanks. This example block has 2 ether transfer transactions. No contract state updates. So there is no MP for storage tries here. Can you point me to an example with contract updates?

**Deleted User** 15:04
there are MP for storage tries. The second transaction modifies state in a contract: https://etherscan.io/tx/0xa309ebd90b42c0503930be8e000125cf7fa8b0b2b70731ea43d3a1faffb15b13#statechange

**Deleted User** 15:05
in the picture, MP for storage tries are below the large rectangle, which is the contract code

**80raghavendra** 15:24
Thanks. What exactly is that large rectangle?

**Deleted User** 15:43
the bytecode of the contract that has been invoked

**Deleted User** 15:44
it needs to be part of the witness too

**80raghavendra** 16:18
Did you get this from eth_getProof API?

**Deleted User** 16:18
no, I generated it in turbo-geth + some visualisation code that I wrote

**Deleted User** 16:19
there are some subtleties that eth_getProof would not handle

**Deleted User** 16:20
like merging multiple accounts, and unrolling sibling nodes when necessary

**80raghavendra** 16:20
Got it

**80raghavendra** 16:21
Thanks


### 2020-04-20

**axic3354** 10:45
> Added a question regarding the spec: https://github.com/ethereum/stateless-ethereum-specs/issues/23

**axic3354** 10:50
```
<Tree> := 0xbb m:<Metadata> n:<Tree_Node(0)>
          {a tuple (m, n)}
```

Is the `0xbb` a canary or does it have any other use?

**80raghavendra** 11:16
In my understanding, no other use

**axic3354** 13:51
It would be nice to mention this in the spec as a note. I am sure others will ask about it.

**axic3354** 14:55
I've pushed a short discussion starter on the BLOCKHASH opcode's effect on Stateless Ethereum: https://ethresear.ch/t/the-curious-case-of-blockhash-and-stateless-ethereum/7304

Appreciate any feedback, even if it just means this is not a problem 😉

(Also copying this here as it discusses the witness.)

**mandrigin** 16:44
Yeah, I noticed that when I was running witnesses (access to the previous block headers is needed as early as in the block 78000 on Mainnet). But so far, as Alexey say, we don’t want expand the scope too much.

**Deleted User** 18:19
BTW, do you think it would more correct to call a radix tree with the radix 16 hexadecary rather than hexary? 🙂


### 2020-04-21

**mandrigin** 11:07
I added numbering to the chapters and merged 2 chapters together: https://github.com/ethereum/stateless-ethereum-specs/pull/28

**mandrigin** 11:10
btw, re: big endian vs little endian, I don't have a strong opinion there (we do use big-endian encoded as CBOR does it), I can merge the outstanding PR

**mandrigin** 11:10
```
  Major type 0:  an unsigned integer.  The 5-bit additional information
      is either the integer itself (for additional information values 0
      through 23) or the length of additional data.  Additional
      information 24 means the value is represented in an additional
      uint8_t, 25 means a uint16_t, 26 means a uint32_t, and 27 means a
      uint64_t.  For example, the integer 10 is denoted as the one byte
      0b000_01010 (major type 0, additional information 10).  The
      integer 500 would be 0b000_11001 (major type 0, additional
      information 25) followed by the two bytes 0x01f4, which is 500 in
      decimal.
```

**mandrigin** 11:10
cbor encoding of uints

**axic3354** 11:10
My 2 cents: I wouldn't mix in parts of CBOR if CBOR is not used in general for fields. Some variable lenght encoding scheme seems more appropriate.

**mandrigin** 11:17
We use it for all variable-length fields in our turbo-geth implementation at the moment (everything fixed length is just big-endian bytes).

**mandrigin** 11:18
namely, opcodes, masks and hashes are fixed-length fields and keys, nonces, balances and values are usually variable lengths

**mandrigin** 11:20
so in turbo-geth we just CBOR all the variable-length numbers and byte arrays. it provides quite compact representation and there are multiple implementations of encoder/decoder for many languages

**axic3354** 11:42
I like CBOR for encoding complex structures, but it seems overly complex (compared to LEB128 or its ilk) for just number encoding.

**axic3354** 11:43
(Obviously personal opinion ^^)

**mandrigin** 11:57
Yeah, I think it is an overkill, I just want something that also have good implementations in multiple languages. what would you suggest here?

**axic3354** 11:57
Probably LEB128 because it is used widely.

**mandrigin** 12:01
I will read up and probably replace little endian with it (cc <@682078300234973185>)

**mandrigin** 12:01
Thanks!

**axic3354** 12:01
I have some other suggestions and created changes locally, planning to push a PR. Is that a good approach or would you guys prefer an issue instead?

**mandrigin** 12:05
I would prefer PRs (more illustrative) but I don’t have a strong opinion.

**mandrigin** 12:05
Also, if you or anyone else knows a good spec that we should borrow ideas from, I would love to read it 🙂

**mandrigin** 12:05
Ideas as in doc structure, etc

**axic3354** 12:12
The closest in aim I would say is the webassembly spec: https://webassembly.github.io/spec/core/_download/WebAssembly.pdf

**pauld.9606** 12:19
<@!520564582196969472> Good point about also using variable-length integers for balances and nonces. This is a non-negligible size optimization.

**axic3354** 12:20
> namely, opcodes, masks and hashes are fixed-length fields and keys, nonces, balances and values are usually variable lengths

Oh, actually that was one of my PRs. Won't submit it then.

**axic3354** 12:20
Thought I would argue it is not as useful for balances as those are usually in the ether range, which is too many bytes for LEB128 to be efficient.

For nonces it makes sense.

**pauld.9606** 12:23
A problem with LEB128 is that there are multiple ways to encode numbers, and it would be better for us to have a unique encoding for each number. Another variable-length integer encoding, VLQ, has ways to avoid this problem. I will look into this.

**axic3354** 12:23
What do you mean by multiple ways? That one can pad it with zeroes? Or that signed numbers requires special consideration? I think we don't need signed numbers though.

**pauld.9606** 12:24
The padding in particular. I don't know if there is anything else.

**axic3354** 12:25
VLQ as used in ASN.1 has the same problem as well. That's why there is a strict version of ASN.1 saying padding is disallowed.

Cannot we just do the same with LEB128?

**pauld.9606** 12:26
Yes, I hope that we can do the same with LEB128.

**pauld.9606** 12:28
For balances, I agree that there may be something better than LEB128. Maybe we should start with LEB128, then we can measure improvements with alternatives, relative to test data.

**axic3354** 12:28
"Doing it" in my mind is as much as stating "LEB128 encoding must use the shortest encoding possible. Padding is strictly disallowed."

But probably you guys want to come up with some strict formal description of LEB128 without padding.

**pauld.9606** 12:30
Yes. And making it strict may be simpler with VLQ than with LEB128. I don't know yet.

**axic3354** 12:32
IIRC VLQ starts with most-significant bits of the input, while LEB128 with the least-significant.

If that is the case, why do you think it is simpler to "restrict"?

**axic3354** 12:34
(At least the VLQ used in ASN.1 PER/BER)

**pauld.9606** 12:35
I was thinking that it is simpler to restrict the most significant bits when they are at the beginning. But I don't know yet.

**axic3354** 12:38
Fair point

**mandrigin** 12:58
so, I'm looking at the wasm spec, and my "substitution rules" that I used to have is basically the same as "reduction rules" in "4.1.2 Formal Notation"

**mandrigin** 13:00
I wonder if we can add an "Execution" section to our spec as well

**pauld.9606** 13:09
The Wasm reduction rules are over an "abstract syntax", which we don't have.

**pauld.9606** 13:12
Wasm doesn't use reduction rules for parsing.

**pauld.9606** 13:12
I think that reduction rules could be useful.

**mandrigin** 13:26
I drafted how the intro section might look like if we take wasm spec as a goal: https://github.com/ethereum/stateless-ethereum-specs/blob/change-goals-structure/witness.md

**pauld.9606** 13:35
<@!520564582196969472> This overhauled introduction section is much better.

**mandrigin** 13:49
Cool! I’ll spend some time on it tomorrow and submit a PR

**axic3354** 14:50
Crazy idea for balance: encode `balance - 0.1eth` as a signed value. This is based on the hunch that most balances are close to the 0.1eth value. Whether most values are close 0.1eth can be verified via checking the blockchain state. The main problem with this attempt at compression is that average balance can shift over time as ether/fiat price increase/decreases significantly.

**pauld.9606** 15:31
If `balance<0.1eth`, then `balance - 0.1eth` has many leading 1's in two's complement, which cost many bytes.

If `balance>=0.1eth`, then `balance - 0.1eth` may save some bits.

Not sure whether the savings outweigh the cost for the average block (which, as you say, may change with time). Still an interesting idea.

**axic3354** 15:44
I didn't mean two's complement specifically, but that there is a single sign bit and the rest is encoded as a positive number, e.g. not many leading ones.

**pauld.9606** 15:46
Aha, yes, then you are right, this is a good idea to try.

**axic3354** 15:47
This is a random idea, probably premature optimisation and likely it is much easier to verify any of these ideas if we have some (standardised) test data to play with.

**pauld.9606** 15:49
I am working on standardized test data. Yes, one of the motivations is to measure optimizations like this.

**Deleted User** 15:59
well, as we saw in the charts, the keys and values at the leaves currently represent not very significant proportion of the witness size. So optimisations like that would indeed seem premature

**axic3354** 16:00
https://eips.ethereum.org/EIPS/eip-1985 could also help with setting new, lower limits

**pipermerriam** 18:05
<@!425279588009246720> I really like that EIP.  It would allow us to do some C-level optimizations in our python code that currently aren't trivial to do since things *can* be bigger that 64 bit.

**sky.cactus** 18:46
God job. You tricked me into necroing that discussion.  :P

**axic3354** 19:00
<@!520564582196969472> <@!682078300234973185> what is the metadata used for?

**mandrigin** 19:02
`<Tree> := 0xbb m:<Metadata> n:<Tree_Node(0)>` this one?

**axic3354** 19:02
Yes

**axic3354** 19:03
I see it is a key-value storage, but not sure what it is used for

**mandrigin** 19:03
I don't remember having it in my version of the spec...

**mandrigin** 19:03
<@!682078300234973185> did you have something specific in mind or was it here just in case?

**mandrigin** 19:08
(I'm also half asleep already so I might just not remembering something)

**axic3354** 19:08
<@!520564582196969472> shouldn't feel compelled to respond late (it is like 10pm over there?)

**pauld.9606** 19:10
Yes. Metadata makes it easier to specify and implement new features and versions. For example, (i) witness chunking could use Metadata to give the prefix or nibble-depth of each chunk, (ii) sync protocols may use Metadata to give details, and (iii) the Metadata section can be used to encode the tree if we abandon the Tree_Node encoding.

**pauld.9606** 19:11
Metadata can be dropped. But it adds only one byte of overhead per tree, so I propose we leave it for now.

**axic3354** 19:11
One more nitpick: while a lot of the notation is explained in 3.1, two symbols are not: //, %.

**mandrigin** 19:12
Maybe we can add a short note about metadata so it isn't confusing.

**mandrigin** 19:12
Yeah, it's 2212 at my time, but I just was nearby my computer with Discord open 😄

**axic3354** 19:14
And I am a bit confused about what is the meaning of parenthesis here: `<Account_Storage_Tree_Node(d<65)>`

Parenthesis are explained for tuples in 3.1.

Let me know if these questions have been covered before, this is not the place to ask them, or I am becoming annoying 😉

**pauld.9606** 19:14
Yes, floor division `//` and modulo `%` are not defined, I will add it to my todo list, but maybe someone will get to this before me. But `^` is defined in the context of `^n`, `^+`, and `^*`.

**axic3354** 19:15
Yes, found `^` afterwards. Also found `(d<65)` now.

**axic3354** 19:16
Maybe one comment, 3.1. consistently uses `n` while the spec consistently uses `d`. Using the same symbol could be useful.

**pauld.9606** 19:18
Yes, parentheses are used for two things -- abuse of notation. But we already use the various brackets, `<>(){}[]`. I will add it to my todo list, but maybe someone will get to it before me.

**pauld.9606** 19:20
Yes, we use arbitrary variable names `n` and `d` . I am actually considering merging the account tree and storage trees, which will add new notation but reduce the number of syntax rules. So this problem may go away. But I made a note of this.

**axic3354** 19:21
Another nitpick: `<Byte_Nonzero>`, `<Byte_More_Than_One_Bit_Set>`, `<Byte_Lower_Nibble_Zero>` are listed under "non-terminal types", but they seem to be terminal to me.

**pauld.9606** 19:22
The only terminals are `0x00`, `0x01`, ..., `0xff`.

**axic3354** 19:26
Right, I think I was confused by the headings under 3.2, where you start with `<Byte>`. Btw, should "represented in hexary notation" not say hexadecimal?

These questions may be dumb I apologise.

**pauld.9606** 19:31
Yes, I suppose that hexadecimal is more standard. Added to my todo list, but I hope that you will get to this before me.

**axic3354** 19:38
Fun fact: it takes ~90194 ether to exhaust a 32-bit nonce counter, if nonces start at 0.

(The morden (?) testnet used 10000 (?) as a starting point to distinguish between mainnet accounts, before replay protection was introduced much later.)

Assuming the cheapest transaction is 21000 gas and 1 gwei gas price: `(((2^32 - 1) * 21000) * 1000000000 [gwei]) / 1000000000000000000 [eth]`


### 2020-04-22

**sky.cactus** 12:18
Is a Beam Sync Witness (what I assume this channel is about) just a Merkle Patritia Proof for a give state entry?

**mandrigin** 12:58
I know very little about beam sync, but it is a binary format that you can transfer over a wire and from which you can recover a multiproof that has everything needed to execute a block.

**mandrigin** 12:59
I think witnesses can be used regardless if a client uses beam sync or not.

**kiwi.eth** 16:00
^ Witnesses in general describe a merkle proof to provide the information needed verify and execute a given structure

**kiwi.eth** 16:00
Beam Sync is the only example of it currently but it works because nearly every other node is stateful, if all nodes were Beam Sync it wouldn't be as effective

**sky.cactus** 18:17
Beam Sync nodes *eventually* end up with the full state though, right?

**sky.cactus** 18:17
The idea is just that they are Beam Sync to bootstrap, and they work their way to full node I believe?

**kiwi.eth** 18:52
Yup thats correct


### 2020-04-29

**mandrigin** 08:38
I revamped the intro section of the spec to be more ~~like wasm~~ structured: https://github.com/ethereum/stateless-ethereum-specs/pull/33

**mandrigin** 08:39
I'll keep working on it today

**mandrigin** 08:39
but I think this part is mergeable already (with a couple of TBD inside)

**mandrigin** 09:22
due to us being distributed across timezones, I'll wait for feedback until tomorrow 14:00 CEST and if no one complains I'll merge it 🙂

**0xraino** 16:38
> Beam Sync nodes *eventually* end up with the full state though, right?
<@!301186049323958275> Not necessarily, a minimal implementation would only request nodes that are required for block execution. Long forgotten parts of the state trie would never be downloaded in that case. In practice client teams seem motivated to only ship it if it can also "backfill" the state. This is a separate thread that is attempting to get the full state like the state download step in fast sync.


### 2020-04-30

**_drinkcoffee** 07:04
<@!520564582196969472>  looks good to me.

**mandrigin** 12:09
thanks everyone! the new intro is merged

**gichiba** 12:42
Hi all, I wrote a primer for enthusiasts who want to understand what the witness specification is all about; if you have any feedback let me know!

**gichiba** 12:42
https://notes.ethereum.org/bjRBM5IxQQOgqp7bez15xQ

**gichiba** 12:43
^ will publish as the next installment of "the 1x files" soon

**gichiba** 12:46
🐃🐃🐃🐃🐃🐃🐃🐃

**pauld.9606** 14:39
Brilliant. Nice analogy to human language.

**mandrigin** 17:55
I think it’s great! When you have it finalized, please post a link to it to the repo’s readme


### 2020-05-07

**80raghavendra** 00:27
Adapting pointproofs for witness compression: I posted an approach extending the contributions of "Pointproofs" paper: https://eprint.iacr.org/2020/419 with trees of vector commitments for the world state and contract storages on https://ethresear.ch/t/adapting-pointproofs-for-witness-compression/7363 (short version) and https://hackmd.io/jYZoAiK2THq50EvI6lGhMw?view (long version). Feedback invited.

**sky.cactus** 02:54
Asking here since this room probably has the set of people who actually know the answer:
Is the `storageRoot` in a state trie leaf node encoded as a number or as a 32-byte array?

**sky.cactus** 02:54
Specifically, if the leading byte of the storageRoot is `0`, will the `storageRoot` be a 32 byte array (with a leading 0) or a 31 byte array (without a leading 0) when it is encoded/decoded?

**Deleted User** 05:55
as a 32-byte array. And it is pre-prepended by 1-byte RLP prefix, of course, which is 0x80+32


### 2020-05-14

**wemeetagain** 16:25
has anyone thought about exposing tx inclusion proofs via rpc? asking for a friend


### 2020-06-03

**hmijail** 05:57
how would that work, <@!534934855113506836> ?

**hmijail** 05:59
I mean... what exactly do you have in mind?

**wemeetagain** 14:59
cc <@!165816651210555392>

**boolet5192** 15:14
Hey! So it's my understanding that atm intermediary tries like the txtrie or the reciepttrie are only temporary (since we are able to reconstruct them from data available in the block), but has there been any thought about maybe having an option to cache them for x blocks and exposing that for proof retrieval? It would make certain applications easier (like relaying between eth chains!) without having to redo work that is already being done (by having to batch query for everything and just remake the whole trie to retrieve a single proof)

**boolet5192** 15:14
just curious about it 🙂


### 2020-06-20

**phabc** 04:09
How much data would stateless client witnesses add to the chain? How much faster would the chain grow? Does it increase computational requirements for nodes as well, increasing uncle rate? Would it lead to lower gas limits to compensate?

**phabc** 04:09
Sorry for the wall of questions 😄


### 2020-06-22

**.vbuterin** 01:33
As I remember:

* Average witness size (assuming binary trees and code merklization): ~500-700 kB
* Theoretical max witness size (assuming targeted "attack blocks" and my proposed gas repricings): ~3-4 MB

**.vbuterin** 01:38
We have had 500 kB blocks on mainnet before as part of starkware's tests, and it did disrupt some bootstrap nodes as I remember, though mining was completely un-disrupted; no noticeable change in uncle rate

**.vbuterin** 01:39
Technically, clients would not need to *store* witnesses

**.vbuterin** 01:39
As witnesses can be recomputed

**.vbuterin** 01:39
> Would it lead to lower gas limits to compensate?

I actually hope that stateless can open the door to *higher* gas limits!

**.vbuterin** 01:40
Another thing to keep in mind is that in the longer run (2+ years?) the witness size drops to ~100-200 kB because we'll have witness compression with fancy SNARK/STARKs

**phabc** 21:07
> Technically, clients would not need to store witnesses
> As witnesses can be recomputed
> I actually hope that stateless can open the door to higher gas limits!
Right, since state size will be lower, but I would imagine it would take much longer to sync a full node if we raise the gas limit, especially if dealing with witnessess slows down validation (which I assume it does, but may not).

> he witness size drops to ~100-200 kB because we'll have witness compression with fancy SNARK/STARKs
Yeah using these would def make witnesses a lot more interesting, though this does seem indeed like a 3-5 years vision and imo might be dangeroud to rely on for short/medium term decisions.

**.vbuterin** 22:10
> especially if dealing with witnessess slows down validation (which I assume it does, but may not).

**.vbuterin** 22:10
It may actually speed it up

**.vbuterin** 22:10
no more disk accesses needed

**pipermerriam** 22:12
Readily available witnesses from the network potentially do away with the *need* for an SSD as you can do all of your reads from the witness, and only use the disk for batched writes.  (Implicitely this also should speed up block processing/validation)

**phabc** 22:33
Interesting, that makes sense! Glad to hear that, thanks for clearing this up for me 😄


### 2020-06-24

**pauld.9606** 20:25
Requesting block witness test format discussion: https://github.com/ethereum/stateless-ethereum-specs/issues/42


### 2020-06-25

**_drinkcoffee** 05:08
Code Merklization and Witnesses: One thing that I touched on in the meet-up talk yesterday, but that people might miss is:
The current witness spec treats each deployed contract as an individual contract. If two contracts had the same source code and were compiled with the same compiler (solc), the same version, and the same options, then you end up with the same bytecode. For example, there are thousands of identical ERC20 contracts (269,583 ERC 20 contracts in total, but thousand with identical bytecode). If there are two transactions (calls to ERC 20 transfer function for instance), for two contracts that have identical byte code, it would be good if the code was only sent once. Under the current witness spec, the same code will be sent twice, once for each contract.

**_drinkcoffee** 05:10
A possible way to handle this is to have a special "deduplication" node in the witness, that points to the other node in the witness that has the appropriate data.


### 2020-06-29

**pauld.9606** 13:23
<@!636680106630316033>, good point, there may be code deduplication opportunities, even for code chunks.

**pauld.9606** 13:26
Feel free to modify the current witness spec,  maybe by overhauling the contract account field `<Bytecode>` or by adding a new top-level section for code deduplication.

**pauld.9606** 13:28
Some concerns. Code deduplication
 - complicates canonicalness checks (what is canonical code deduplication?),
 - increases witness building cost, which grows as you have more code to check for deduplication,
 - is not free (there is overhead to encode that there is duplication),
 - may not have significant savings, especially if there is regenesis.


### 2020-06-30

**_drinkcoffee** 00:47
<@!682078300234973185> , like most of these things, it will need analysis of past blocks of transactions to work out how relevant / what effect such an additional complexity will have. I have put this into the big long list of things to look at to determine if it is worth putting in a pull request on the current witness spec.


### 2020-07-01

**s1na** 10:32
<@!636680106630316033> <@!682078300234973185>  This is the saving you get if you de-duplicate by codeHash. Some blocks have up to ~19% smaller code proof size. I suppose another source of saving comes from the fact that you'd be proving the union of the touched chunks for all contracts with the same codeHash (therefore more leaves and more efficient proof)
[attachment: De-duplicated_code_witness_by_codeHash_vs__normal__code_witness.png]


### 2020-07-04

**pipermerriam** 20:59
<@!259648573401071617> do you have any numbers on average savings or XXth percentile savings?  I think those help better understand how much savings we can expect.


### 2020-07-05

**pipermerriam** 14:46
With the current witness spec, would it be possible to extract access list (list of accounts, and storage slots) from the current witness format?


### 2020-07-06

**pauld.9606** 03:04
<@!364458974906548225> Yes, in a single pass ("traversal") through a witness, you can accumulate account addresses and storage keys for each address.

**_drinkcoffee** 06:38
>do you have any numbers on average savings or XXth percentile savings
<@!364458974906548225> and <@!259648573401071617> , I am finally getting my transactions from 9M to 10M blocks framework working. I hope to have my initial take on the answer to the question above tomorrow.

**_drinkcoffee** 06:38
In other news, <@!692265480924299315> is implementing a PoC of the witness spec in Hylerledger Besu.

**s1na** 09:37
<@!364458974906548225> agreed, I'll share those too in future. They're specially helpful for a large number of blocks


### 2020-07-07

**_drinkcoffee** 05:12
My initial analysis: Percentage reduction due code deduplication: 0.76%

Now for the many caveats:
* Duplicate code is defined as two or more contracts whose code hash is the same. Code deduplication for witnesses is to determine that two code chunks were sent for different contract addresses that were the same code.
* The method of determining which code a transaction uses is by statically analysing the contract code to determine which code is reachable for a given function selector.
* Function Selector rather than strict fixed size chunking was used. Using strict fixed size will yield better deduplication results as there could be overlap at the code chunk level, even if there isn't at the function selector level.
* Only code size has been taken into account, and no account for hashes or trie keys.
* For all transactions in blocks 9M to 10M.
* However, secondary calls from the contract called by the transactions to other contract are not counted.
* Only contracts that were originally deployed by EOAs were counted. 3.8% of calls were to contracts that were deployed by other contracts. We will be adding these contracts in the next week or two.
* Percentage of transactions to contracts that the static code analysis failed to analyse: 11.8%. I will be slowly but surely improving the static analysis approach so that it can successfully analyse more contracts.

In summary, 0.76% would be a small saving. However, there are so many caveats that this result doesn't have good reliability. We at TeamX  will aim to reduce the number of caveats over the next week or two.

**mandrigin** 05:39
Btw, this weekend or early next week I hope to publish my research on the Key Value witnesses that Alexey proposed on the previous call. Waiting for the results on the actual mainnet to be completed now. Around blocks 5.000.000 it looks promising.


### 2020-07-14

**mandrigin** 16:13
Okay, so here is my research on key-value witness format: https://medium.com/@mandrigin/kv-witness-8985168537f9?sk=5c832a497fd38f48cff9236126b53d24

**pauld.9606** 23:48
<@!520564582196969472>  great job. We are impressed that you can run such big experiments so quickly.

**pauld.9606** 23:48
Some feedback.

**pauld.9606** 23:52
1) I suspect that the proposed kv witness encoding is less size efficient than the current witness spec. This is because the proposed kv witness (as well as the article's "opcode witness", which is different from the current witness spec) requires 34 (or more?) bytes per hash node. On the other hand, the current spec requires 33 bytes per hash node (this can be improved by adding some complexity). And hash nodes are the biggest bottleneck. The situation is similar for the rest of the encoding, where there is also more overhead.

<@!520564582196969472> are you convinced by this ^ hand-wavy overhead analysis? Do you think that we should compare witnesses side-by-side, say for specific ethereum block numbers? Or is this just an iteration that doesn't need comparison yet?


### 2020-07-15

**pauld.9606** 00:01
2) I was excited that in the medium article, the uncompressed kv witness had multiple "tapes". I would compress it differently than the article: I would have three tapes: leafs, hashes, and structure, with the structure compressed with entropy coding. I suspect that this is the theoretical best that we can do.

This is what I call "segwit" (needs a better name). 

But having separate tapes is controversial because <@456226577798135808> had concerns that, based on his early prototypes, having separate tapes increases complexity too much. So he prefers having all tapes interleaved to a single tape. I hope that if we show <@456226577798135808> a spec with multiple tapes that is economic for thought and economic in size, then these concerns may disappear.

I started writing such a spec. I will put a higher priority on this.

**pauld.9606** 00:03
3) A reason why witness spec design is difficult is because the design is affected by whether we have a witness cache, such as in regenesis. A cache changes the "shape" of witnesses -- with a cache, we have many isolated single-path witnesses, and without a cache, we have more emphasis on multi-proof deduplication. Following the old saying from computer architecture design, "make the common case fast", but replace "fast" with "small".

**pauld.9606** 00:03
(Done.)

**_drinkcoffee** 03:17
Thanks for writing this up <@!520564582196969472> and thanks for your thoughtful comments <@!682078300234973185> .   A _long_ time ago my masters thesis was about how to compress indices for image compression for tree structured vector quantization. The idea of was that similar colours are nearby in an image, so encoding the delta of a colour indices would be better than just sending colour indices. That is, the encoder would encode the indices assuming that the decoder understood the current "position" in the tree, where the current position was the last index sent.
In our case, it would be like encoding the trie shown in <@!520564582196969472>  's post from left to right. You would have a value prefixed to each index to indicate how it should be interpreted: absolute and relative: up a certain number of bits in the tree followed by the relative index.

**_drinkcoffee** 03:21
For the indices: contract storage starts at 0, where the key is 256 bits long. I imagine a lot of the keys for a contract storage are going to be to 0x00, 0x20, etc. That is, the first 31 bytes would be 0. Maybe this fact can be used for compression; for instance having a special prefix for encoding these keys.

**Deleted User** 06:13
> For the indices: contract storage starts at 0, where the key is 256 bits long. I imagine a lot of the keys for a contract storage are going to be to 0x00, 0x20, etc. That is, the first 31 bytes would be 0. Maybe this fact can be used for compression; for instance having a special prefix for encoding these keys.
<@!636680106630316033> that would be nice. However, these keys are passed through keccak256 before they are added to the trie, so usually it is quite pseudo-random

**_drinkcoffee** 07:45
Ahh, I thought that was too easy - and yes, I do remember that now that you mention it.

**mandrigin** 08:47
> 1) I suspect that the proposed kv witness encoding is less size efficient than the current witness spec. This is because the proposed kv witness (as well as the article's "opcode witness", which is different from the current witness spec) requires 34 (or more?) bytes per hash node. On the other hand, the current spec requires 33 bytes per hash node (this can be improved by adding some complexity). And hash nodes are the biggest bottleneck. The situation is similar for the rest of the encoding, where there is also more overhead.
> 
> <@!520564582196969472> are you convinced by this ^ hand-wavy overhead analysis? Do you think that we should compare witnesses side-by-side, say for specific ethereum block numbers? Or is this just an iteration that doesn't need comparison yet?
<@!682078300234973185> It might be. But why do you think it needs 34 bytes or more? Right now it serializes (apart from the key) just type byte and then the hash value itself, making it 33 bytes. But together with the key, it is of course is <type_byte> <key_length> <key> <hash>

**mandrigin** 08:47
anyway, this research was mostly to check if the size of a KV witness is in the ballpark of what we had before and it looks like it is

**mandrigin** 08:50
> 2) I was excited that in the medium article, the uncompressed kv witness had multiple "tapes". I would compress it differently than the article: I would have three tapes: leafs, hashes, and structure, with the structure compressed with entropy coding. I suspect that this is the theoretical best that we can do.

<@!682078300234973185>  yeah, splitting values and proofs semantically is a good idea in general. For the compressed witness semantics still puts them apart, it is just the serialization algorithm mixes them together to the prefix deduplication is more efficient. If we keep this "splitting into tapes" think a serialization implementation detail, it won't be that difficult I think, because after deserialization we will have something much simpler to work with.

**mandrigin** 08:52
> 3) A reason why witness spec design is difficult is because the design is affected by whether we have a witness cache, such as in regenesis. A cache changes the "shape" of witnesses -- with a cache, we have many isolated single-path witnesses, and without a cache, we have more emphasis on multi-proof deduplication. Following the old saying from computer architecture design, "make the common case fast", but replace "fast" with "small".
<@!682078300234973185> yeah, it would actually be interesting to see how the kv witnesses and our opcode witnesses, adjusted to the current spec would work with regenesis every 1M blocks for example... But that will require much more work to make this work... Of course, turbo-geth currently seems to be a good platform for such experiments, but I'm not sure I have quite enough time in July to work on it.

**mandrigin** 08:53
> <@!636680106630316033> that would be nice. However, these keys are passed through keccak256 before they are added to the trie, so usually it is quite pseudo-random
<@456226577798135808> I guess we can also experiment with plain keys for the witness data part (and keep keys for proofs hashed). Then we theoretically can use this algorithm

**pauld.9606** 15:02
> But why do you think it needs 34 bytes or more?
<@!520564582196969472> as you explained, I think that `<type_byte> <key_length> <key> <hash>` uses at least 34 or 35 bytes. If you can pack `<type_byte> <key_length> <key>` into one byte for the common case of `key_length == 1 nibble`, then your encoding will be very close to the current witness spec.

**pauld.9606** 15:07
> I'm not sure I have quite enough time in July to work on it.
<@!520564582196969472> Please don't feel any obligation to work on this. Things like minimalness and canonicalness are still open questions, and because they depend on which witness spec we use, and because witness spec design depends on whether we have a regenesis cache, it may be tricky to compare different encodings. A hand-wavy overhead analysis is good enough for me for now.

**mandrigin** 16:58
Ah, okay, I see the difference then. Yeah, I just wanted to check if the KV witness is in the ballpark and can be even considered useful taking into account sizes per block

**pauld.9606** 17:37
Yes, KV witnesses will be very competitive in size, after the suggested tweaks.

**pauld.9606** 17:39
Witness design is an iterative process with lessons learned from each proposal. We can pick the best parts of each proposal. For example, the optimizations discussed by <@!425279588009246720>  and <@!364458974906548225> , some of which are in the current spec, will likely make it to the final spec. The final spec will "stand on the shoulders of giants" as Newton would say, because many people contributed to it.

**pauld.9606** 17:43
What I hope to avoid is having a naive spec for consensus, while everyone uses a more size-efficient spec for networking.

**mandrigin** 17:56
Yeah, the spec should be viable to just be implemented in real life


### 2020-08-01

**mandrigin** 06:42
Just in case, my KV-witness experiment managed to go through the mainnet until the block 10.094.000 and successfully finished

**mandrigin** 06:42
So at least we can say that the format works

**mandrigin** 06:43
I'll download and share the raw CSV with stats

**mandrigin** 07:49
https://github.com/mandrigin/ethereum-mainnet-kv-witness-data/blob/master/stats_kv_witness_5m-compress.csv


### 2020-08-12

**roshanroshan** 08:21
Hey, I'm not up-to-date on the current status of witnesses w.r.t. development (is this tracked somewhere?). My current use case is somewhere between a full node (expensive) and a light node (extra latency for state RPC queries) which seems to fit the witness mechanisms perfectly.

Is it possible to use the witness mechanisms today in a private mainnet network (all nodes on mainnet, normal full nodes at the edge to generate witnesses and propagate to inner nodes)?

**mandrigin** 09:27
I don't think it is implemented for more than experiment, even though <@!332923501079953409> mentioned something about them using witnesses of some kind in prod

**Deleted User** 13:44
yeah, we will have to rework our witness implementation in turbo-geth now that we have changed the architecture


### 2020-08-13

**afdudley** 21:39
> Hey, I'm not up-to-date on the current status of witnesses w.r.t. development (is this tracked somewhere?). My current use case is somewhere between a full node (expensive) and a light node (extra latency for state RPC queries) which seems to fit the witness mechanisms perfectly.
> 
> Is it possible to use the witness mechanisms today in a private mainnet network (all nodes on mainnet, normal full nodes at the edge to generate witnesses and propagate to inner nodes)?
<@!283445391721234432> Our witnesses are not production ready, and they are fundamentally a different thing, the thing we are working on first is more like a state object snapshot. What are you trying to do exactly?


### 2020-08-20

**sandra_johnson** 05:29
I have a couple of questions regarding witness size reduction strategies: 1) is there general agreement now on which strategies 'must'/'strongly advised' to be used to reduce witness sizes? In the past there has been mention of point proofs and polynomial commitments, but lately I have only heard mention of binary tries and code merkleization to reduce witness sizes. 2) will all witnesses be created using both methods to reduce size, or is it possible that a witness may be created without the code merkleized?  If so, do we expect this to be a rare or reasonably common occurrence?

**gichiba** 07:24
Someone jump in to correct me if I'm wrong, but I believe there is no 'must' for any of this stuff. We know that witnesses without code merkleization for a hexary trie are probably far too large to be workable, and after the last call it seems like binary trie + code merklezation are two things that are at least in principle possible to start on as an EIP. One of the things that's often glossed over is that any proposed changes will have to be enacted through the EIP process, and moving quickly through that process is the motivation for keeping things simple and straightforward; the further through that process a change gets the more scrutiny it will receive, so it's a balancing act of making changes that are ambitious enough to have a meaningful impact but simple enough to be widely understood, tested, and accepted by all core devs and the wider community


### 2020-08-21

**.vbuterin** 13:39
Kate commitments could actually work really well for code merklization; the main problem is just that (i) it's better to have one type of commitment than two, and (ii) Kate would add trusted setup assumptions into ethereum, which needs a whole other conversation

**s1na** 15:16
I should read up on Kate commitments. Curious what are the characteristics that fit code merkleization well? is it more of a vector commitment as opposed to a key-value based?


### 2020-08-22

**.vbuterin** 02:59
The characteristics are basically that you can make an O(1) size witness for any arbitrary number of chunks

**.vbuterin** 02:59
And the main benefit of Merkle trees, the ability to quickly update witnesses when you quickly update the underlying data, does not really exist for contract code

**.vbuterin** 03:00
it would actually be interesting for code merklization to do dual-commitment: include both a Merkle root *and* a Kate commitment to the code in the account object

**.vbuterin** 03:01
that plus my gas cost change EIP ( https://notes.ethereum.org/@vbuterin/BkrNbeAfD ) would quickly get us to having acceptable stateless witness sizes


### 2020-08-23

**pipermerriam** 15:04
This is what I found with a lazy duckduckgo search: https://dankradfeist.de/ethereum/2020/06/16/kate-polynomial-commitments.html  is there any other reading material you would recommend


### 2020-08-24

**.vbuterin** 02:48
that's the best intro imo

**s1na** 13:12
> when you quickly update the underlying data, does not really exist for contract code
This is a nice property of code which also helps with the transition process. My intuition is we won't need <@!353136597522448385> 's overlay method. Nodes can start pre-computing `codeRoot` for all contracts in parallel while the chain is running and at a particular block update all account records and replace the `codeHash` field


### 2020-08-31

**sandra_johnson** 02:44
As far as I know (please correct me if I'm wrong), currently block validation & processing differ between mining and non-mining nodes with respect to the sequence of processing, i.e. miners will validate the PoW in the header, then the transactions in the block and then propagate to its peers; whereas non-mining nodes do the transaction validation last, i.e. they check the PoW in the header, propagate to its peers & then validate the transactions. I am trying to get a better understanding of changes to this sequence when Stateless Ethereum is implemented. 
1. Will non-mining nodes only validate the PoW in the block header before sending the block & its witness to its peers? Thereafter validate the state changes, assuming that the witness contains all the information required to execute the transactions in the block? 
2. Is it still the case that the Merkle proof of the sender's account is being included for each transaction, and therefore a non-mining node will forward the witness even if it is out of date, but known to have been valid at some previous stage, assuming they have the chain header?
3. Will mining nodes validate the PoW in the header, validate the witness & the block and then propagate to other nodes? 
4. I recall hearing that mining nodes will also not be required to have full state, so who will keep historic state? 
Apologies for the many questions! Decided to number them to make it easier for anyone to respond to any one or more of my questions. Thanks 🙂

**Deleted User** 11:15
The behaviour of propagating the blocks is the same for mining and non-mining nodes - they check PoW (and couple of other things), and propagate. Then they replay transactions, compute state root. etc. After that, the behaviour starts being different. Non-mining nodes wait for the next block, mining nodes start making a new block on top of the one received (if it has higher total work than the one they had before)

**Deleted User** 11:16
Depending on which version of proposals we go for, mining nodes may or may not need to keep the entire state

**Deleted User** 11:16
also, depending on which version we go for, the witness might be created by transaction senders or by the miners

**sandra_johnson** 21:54
Thanks <@456226577798135808>


### 2020-09-01

**jared.flatow** 19:52
IIUC for stateless, the idea is to have the clients provide the missing state (and proofs thereof) - is there any discussion anywhere of how this might actually work for clients (and how they will obtain this data)?

**pauld.9606** 20:09
<@!542045934360461313> , yes, there are discussions on stateless ethereum calls, stateless ethereum blog posts, the ethresear.ch forum, and in this discord server. For example, the neighboring channel <#688086042959806497> discusses a network for obtaining data.

**pauld.9606** 20:10
This channel seems focused on the witness structure, experiments, and the specification.


### 2020-09-22

**wcgcyx** 03:59
Hi, all. Recently I did a experimental implementation of the witness spec in hyperledger besu so it generates a witness upon processing a block. It seems straightforward for a full-state miner to generate the witness. I'm just wondering how would it look like for a transaction sender to attach the witness? What does the state trie look like on the transaction sender side and on the miner side? Thanks. 🙂

**.vbuterin** 10:58
I think in the first versions of any of these proposals, it would be the miner that adds the witness

**.vbuterin** 10:58
In order for the tx sender to be able to generate a witness, the tx sender would need to know ahead of time what accounts the transaction can access

**.vbuterin** 10:58
Which requires access lists

**mandrigin** 17:11
Yeah, I wrote about those different witnesses in the regenesis explainer: https://medium.com/@mandrigin/regenesis-explained-97540f457807

**mandrigin** 17:12
but that is not step 1 for sure (at least with the current thinking)


### 2020-10-16

**tkstanczak** 15:37
hi <@!364458974906548225> , moving the convo here

**pipermerriam** 16:40
Spec for new witness protocol should probably be codified into a pull request in https://github.com/ethereum/devp2p/

**jason.carver** 17:38
<@!364458974906548225> here is a draft: https://github.com/ethereum/devp2p/pull/167

**jason.carver** 17:42
from sideband message:
> we will be able to create a witness serving node on Goerli (is Goerli fine for [Trinity]?)
<@!489256758989029405> yes, Goerli works 👍


### 2020-10-19

**guilhermesalgado9479** 09:29
And a (wip) implementation for Trinity is at https://github.com/ethereum/trinity/issues/2081

**tkstanczak** 16:43
hi <@!482518216019542016>

**tkstanczak** 16:43
> from sideband message:
> <@!489256758989029405> yes, Goerli works 👍
<@!425615769280315392> I actually wanted to write Clique 🙂

**tkstanczak** 16:43
we do not differentiate between chain id and network id in Nethermind

**tkstanczak** 16:44
we used 0x44 for both

**tkstanczak** 16:44
EIP-1085 <- we do not support it, we use Parity style chainspec

**tkstanczak** 16:44
you will need to convert it to 1085 (should be super simple)

**tkstanczak** 16:45
> And a (wip) implementation for Trinity is at https://github.com/ethereum/trinity/issues/2052
<@!482518216019542016> is it a wrong link?

**guilhermesalgado9479** 16:48
oops, this is the correct one: https://github.com/ethereum/trinity/pull/2081

**tkstanczak** 16:51
what is the witness handshake?

**tkstanczak** 16:51
I configured it to have nohandshakes at all

**pipermerriam** 17:42
<@!489256758989029405> we have a generic handshake framework for sub-protocols.  It'll just be a no-op for the witness protocol.

**tkstanczak** 19:13
i see, ok, it looked strange in the pull request because of all the fork id checks code and so on


### 2020-10-20

**guilhermesalgado9479** 07:58
<@!489256758989029405> I've generated http://sprunge.us/BLabrj based on that genesis file Mateusz sent by email, but it's giving me a different genesis hash (0x665da6bac91a9e41049097b0749367ead5fc74a64e22f84b331e6a949198fa4f) than what your node is reporting (0x14a2603062751658538211f50bc7bac02572f16fd3d7e4f29257dac34165a61a), so the eth handshake fails. Any idea what I could be missing?

**guilhermesalgado9479** 12:09
I guess that's because of the contract accounts in your genesis... I'm not sure how to represent those in eip-1085 format. Can you remove them from your genesis?

**tkstanczak** 13:59
<@!482518216019542016> I am pretty user you can define the initial accounts (for example for mainnet which had all the premine accounts)

**tkstanczak** 14:00
as for gossiping -> we already have the newblockhashes message so there is no need to duplicate it

**tkstanczak** 14:00
we can use it for gossipping

**tkstanczak** 14:01
any node supporting wit, whenever publishing newblockhashes, announces the witness availability for these

**tkstanczak** 14:02
So, in this way, I feel that publishing NewBlockWitness is just a duplicate. Can you see a scenario where these messages are not identical? Let me know.

**guilhermesalgado9479** 14:09
> <@!482518216019542016> I am pretty user you can define the initial accounts (for example for mainnet which had all the premine accounts)
<@!489256758989029405> right, but it'd take some figuring out so if those accounts are not necessary for our initial tests I'd appreciate if we could drop them

**tkstanczak** 15:33
they are necessary - otherwise we will not be able to create any transactions on the chain

**tkstanczak** 15:33
there would be no ether in existence except for the miner reward (which is set to zero I believe)

**pipermerriam** 15:35
We should be able to support them just fine in our EIP-1085 genesis file.  If you can generate one account for us in there too we'd appreciate it (or you can just xfer some play-money to an account we control once the chain is up and running)

**guilhermesalgado9479** 15:45
<@!489256758989029405> I can connect to your node now, but it doesn't seem to advertise the wit protocol in the base-proto handshake

**tkstanczak** 16:03
all these accounts are with simple private keys (from 0 to 10)

**tkstanczak** 16:03
you can use them freely

**tkstanczak** 16:04
<@!482518216019542016> I will check the wit config for this node tomorrow morning, maybe wrong version was established (but for now I just wanted to check if we can connect)

**tkstanczak** 16:04
<@!199273991058227200> would you send me the details for the node - is it configured from source code or Docker?

**tkstanczak** 16:05
(source code would be preferred so we can keep updating)

**tkstanczak** 16:14
actually the node is running from the wit branch so strange it did not advertise

**tkstanczak** 16:14
but I advertise wit0 and you?

**tkstanczak** 16:14
you wrote wit1 in spec

**tkstanczak** 16:15
ok, I will check tomorrow

**tkstanczak** 16:15
I will connect to that node from my local machine and will be ble to start testing wit

**tkstanczak** 16:15
I will call it a day since I have to prepare for the EIP presentation in 2 hours


### 2020-10-21

**guilhermesalgado9479** 06:39
<@!489256758989029405> this is what I get when handshaking: `Capabilities anounced by <Node(0xcedb23@94.237.80.80)>: (('eth', 62), ('eth', 63), ('eth', 64), ('eth', 65))`

**guilhermesalgado9479** 06:41
`Local capabilities: (('eth', 63), ('eth', 65), ('wit', 0))`

**tkstanczak** 17:38
hi <@!482518216019542016> I was not able to look at this before, will look at it now

**tkstanczak** 19:33
ok, managed to get two nodes connected that agreed on wit0

**tkstanczak** 19:34
the wit0 implementation is empty for now

**tkstanczak** 19:34
but the node correctly announces capabilities and handshakes with other nodes with wit0

**tkstanczak** 19:34
you can test and confirm that you can sync 13k empty blocks

**tkstanczak** 19:34
probably over the weekend I will implement the whole witness behaviour


### 2020-10-22

**guilhermesalgado9479** 07:21
<@!489256758989029405> awesome, I now see wit0 advertised

**tkstanczak** 17:02
cool, will push over the weekend, very excited about seing that soon


### 2020-10-24

**tkstanczak** 20:39
[attachment: unknown.png]

**tkstanczak** 20:39
witnesses generated -> you can try to ask about them with the same node - I have restarted with the latest code)

**tkstanczak** 20:40
if you want any non trivial witness then you will need to send a transaction

**pipermerriam** 22:16
Let's see about scraping together a bot to send txns so we get interesting blocks. We have some contacts in our tests designed to do a bunch of different state churn patterns that would probably be good starting points


### 2020-10-26

**guilhermesalgado9479** 08:14
<@!489256758989029405> your node seems to periodically try to connect to my local one even though we're already connected

**tkstanczak** 10:04
let me add it as a github issue - we need to fix it - thanks for reporting - very valuable

**tkstanczak** 10:06
https://github.com/NethermindEth/nethermind/issues/2413

**tkstanczak** 10:07
<@!482518216019542016> - does it cause your node to disconnect? (thinking of how high priority this is)

**guilhermesalgado9479** 10:10
<@!489256758989029405> nope, just noticed it in my logs and thought I'd mention


### 2020-10-27

**guilhermesalgado9479** 15:41
<@!489256758989029405> are you ok with what <@!364458974906548225> suggested in https://github.com/ethereum/devp2p/pull/167#issuecomment-712899715?


### 2020-10-29

**guilhermesalgado9479** 11:24
<@!489256758989029405> your node is not yet handling GetBlockWitnessHashes requests, is it?

**tkstanczak** 11:25
it should

**tkstanczak** 11:25
did you try?

**tkstanczak** 11:25
I will see today if that works

**tkstanczak** 11:25
have you pushed transactions?

**guilhermesalgado9479** 11:31
didn't push transactions, but I was expecting to get an empty reply at least

**tkstanczak** 11:33
yes, it should send an empty response, let me check what is wrong

**tkstanczak** 12:22
<@!482518216019542016> do you send it with 0 MessageId?

**tkstanczak** 12:23
(adaptive 16 or so)

**guilhermesalgado9479** 13:08
<@!489256758989029405> nope, this is one of them: `GetBlockWitnessHashesPayload(request_id=3233061740745749297, block_hash=b'\x
da\xf1\nzw\xd8\xf7\x19\x97\xe5\x91\\\x1c\xe0\x1e0\x1cb\x81f\xd5r\xfad\xe0\x1f\x1c6Tm\xa6\x0f')`

**guilhermesalgado9479** 13:13
or do you mean the protocol's command ID? if so, yes, that will be 0, as per the spec (GetBlockWitnessHashes (0x00))

**tkstanczak** 13:38
check now

**tkstanczak** 13:38
I am getting responses from my machine

**tkstanczak** 13:39
I made a mistake and I was sending BlockWitnessHashes with 0 msgId insted of 1 (copy paste error)

**tkstanczak** 13:43
what is this: \nzw

**tkstanczak** 13:43
and this: \x1c6Tm

**guilhermesalgado9479** 13:55
<@!489256758989029405> I'm still not seeing any BlockWitnessHashes replies

**tkstanczak** 13:59
I can debug with you now if you want, I am getting responses to my requests when sending from my machine to the server

**tkstanczak** 14:00
do you have the msg data (hexadecimal ideally, without \x notation)

**tkstanczak** 14:00
the one that you sent?

**tkstanczak** 14:02
(I just checked again, I receive responses to requests)

**tkstanczak** 14:02
if you send the message then I can test if we serialize it the same way

**tkstanczak** 14:03
public void Serialize(IByteBuffer byteBuffer, GetBlockWitnessHashesMessage message)
        {
            NettyRlpStream nettyRlpStream = new NettyRlpStream(byteBuffer);
            int contentLength =
                Rlp.LengthOf(message.RequestId)
                + Rlp.LengthOfKeccakRlp;
            nettyRlpStream.StartSequence(contentLength);
            nettyRlpStream.Encode(message.RequestId);
            nettyRlpStream.Encode(message.BlockHash);
        }

        public GetBlockWitnessHashesMessage Deserialize(IByteBuffer byteBuffer)
        {
            NettyRlpStream rlpStream = new NettyRlpStream(byteBuffer);
            rlpStream.ReadSequenceLength();
            long requestId = rlpStream.DecodeLong();
            var hash = rlpStream.DecodeKeccak();
            return new GetBlockWitnessHashesMessage(requestId, hash);
        }

**guilhermesalgado9479** 14:03
I should be able to get that, just a sec

**tkstanczak** 14:04
do you want me to rest DB? (so there are less blocks to download?)

**tkstanczak** 14:06
[attachment: unknown.png]

**tkstanczak** 14:06
this will come as 192

**guilhermesalgado9479** 14:09
'0x242ba8ea88f10d66431c58aeeda00007908f0262ff9828077d7dfe9a47954208925109f29bc28c4067524789e97865390000'

**guilhermesalgado9479** 14:09
that's the body of the GetBlockWitnessHashes

**tkstanczak** 14:12
thanks, I was sending 195,1,192 instead of 194,1,192 (fixing the sequence length)

**guilhermesalgado9479** 14:17
cool, just let me know when it's ready and I'll give it another try

**tkstanczak** 14:50
sorry, was on a call

**tkstanczak** 14:50
ready

**tkstanczak** 15:18
🙂

**guilhermesalgado9479** 15:23
<@!489256758989029405> still nothing

**jason.carver** 15:26
I have a couple state-churning contracts that trigger a couple interesting beam sync conditions in local conditions, so I will work on connecting to our test network today, and making a daemon that pushes those state changes

**tkstanczak** 15:39
0x242ba8ea88f10d66431c58aeeda00007908f0262ff9828077d7dfe9a47954208925109f29bc28c4067524789e97865390000 <- will try it but just by looking at it, it seems wrong

**tkstanczak** 15:43
this does not look like a valid RLP to me?

**tkstanczak** 15:44
a00007908f0262ff9828077d7dfe9a47954208925109f29bc28c4067524789e97865390000 <- this looks like Keccak (starting with a0)

**tkstanczak** 15:44
but whatever is before does not look to me like vlid RLP

**tkstanczak** 15:44
24 is not a valid sequence start

**tkstanczak** 15:47
Nethermind.Serialization.Rlp.RlpException : Expected a sequence prefix to be in the range of <192, 255> and got 36 at position 1 in the message of length 50 starting with |NettyRlpStream|description missing|

**tkstanczak** 15:53
> I have a couple state-churning contracts that trigger a couple interesting beam sync conditions in local conditions, so I will work on connecting to our test network today, and making a daemon that pushes those state changes
<@!425615769280315392> we need: code read, branch rebuild in storage and state conditions, extension split in storage and state conditions

**tkstanczak** 15:54
[attachment: NethWitnessCollector.pdf]

**guilhermesalgado9479** 16:00
<@!489256758989029405> sorry, that was snappy-compressed. this is the raw version, without the command id: b'\xea\x88\x0e\xa2\x9c\xa8\x02\x8d~\xde\xa0K\xf6\x04\x01$\x10}\xe0\x18\xc7S\xff*\x9eFL\xa1>\x9d\t\x9cE\xdfjH\xdd\xbfCl\xe3\x0c\x83'

**guilhermesalgado9479** 16:00
'0xea880ea29ca8028d7edea04bf6040124107de018c753ff2a9e464ca13e9d099c45df6a48ddbf436ce30c83'

**tkstanczak** 16:24
deserializes fine

**guilhermesalgado9479** 16:25
<@!489256758989029405> do you see a received msg and the reply sent, in your logs?

**tkstanczak** 16:26
let me launch it with trce log level

**guilhermesalgado9479** 16:27
I'm logging all messages received, and I see all the messages your node sends, but there has never been a BlockWitnessHashes msg

**tkstanczak** 16:27
ok, launched

**tkstanczak** 16:28
wait

**tkstanczak** 16:28
need to disable discovery

**tkstanczak** 16:28
otherwise it is super messy

**tkstanczak** 16:29
ok

**tkstanczak** 16:29
can you try now?

**tkstanczak** 16:30
ok, could see the connection, let me analyze the logs

**tkstanczak** 16:32
I cannot see any incoming message on wit from your node

**tkstanczak** 16:33
I can see the headers sync:

**tkstanczak** 16:33
|Received headers request from [Node|94.63.192.187:30303|Trinity/v0.1.0a36/linux/cpython3.8.5|eth65]:
2020-10-29 16:30:13.2302|TRACE|22|  MaxHeaders: 192
2020-10-29 16:30:13.2302|TRACE|22|  Reverse: 0
2020-10-29 16:30:13.2302|TRACE|22|  Skip: 0
2020-10-29 16:30:13.2302|TRACE|22|  StartingBlockhash:
2020-10-29 16:30:13.2302|TRACE|22|  StartingBlockNumber: 4655

**tkstanczak** 16:33
but no witness requests

**guilhermesalgado9479** 16:35
I think you shut it down before any NewBlock msg was sent, and I'm currently only sending GetBlockWitnessHashes upon receiving that

**tkstanczak** 16:36
[attachment: message.txt]

**tkstanczak** 16:36
aaaah

**tkstanczak** 16:36
hmmmm, no you got disconnected before that

**tkstanczak** 16:37
let me tell you who disconnected

**tkstanczak** 16:38
ah, we disconnected you because of the 0 head (wrong of us)

**guilhermesalgado9479** 16:38
have you started it again?

**tkstanczak** 16:38
it is started again but let me reenable block production

**tkstanczak** 16:39
ok, started as a miner

**guilhermesalgado9479** 16:39
connecting

**guilhermesalgado9479** 16:39
ok, already sent a GetBlockWitnessHashes

**guilhermesalgado9479** 16:41
then lost connection, apparently without receiving a disconnect msg

**tkstanczak** 16:41
2020-10-29 16:39:44.8716|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 8 (19 => eth.3)
2020-10-29 16:39:45.1133|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 8 (19 => eth.3)
2020-10-29 16:39:45.2287|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 8 (19 => eth.3)
2020-10-29 16:39:45.4719|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 8 (19 => eth.3)
2020-10-29 16:39:45.7837|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 8 (19 => eth.3)
2020-10-29 16:39:45.9866|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 43 (36 => .0)

**tkstanczak** 16:41
2020-10-29 16:39:45.9866|TRACE|22|[Session|In|Initialized|94.63.192.187:58558->31505] received a message of length 43 (36 => .0)

**tkstanczak** 16:42
seems that we did not recognize the protocol properly

**tkstanczak** 16:45
2020-10-29 16:39:45.9866|WARN|22|Received a message from node: 0x61d5b02c6dd0268c31aec5ee4cbafb171b8083ebe65fae587200f1621de1f606045de8e00ac22f3aadf8e580fe956124ad9932ce936b28612455d47c5a5be671, (36 => 0), known protocols (3): p2p 16, eth65 17, wit0 2

**guilhermesalgado9479** 16:45
I have 16 as the # of commands for the base P2P proto, plus 20 for eth65

**tkstanczak** 16:45
maybe this is wrong

**tkstanczak** 16:45
we have 17 for eth65

**guilhermesalgado9479** 16:45
don't know if the correct for eth65 is 17 or 20

**guilhermesalgado9479** 16:46
I have 17 for eth64

**tkstanczak** 16:46
fixed, deployinh

**guilhermesalgado9479** 16:47
geth uses 17, I think we're in the wrong then

**tkstanczak** 16:47
no should be 20

**guilhermesalgado9479** 16:47
> var protocolLengths = map[uint]uint64{eth65: 17, eth64: 17, eth63: 17}

**tkstanczak** 16:47
interesting

**guilhermesalgado9479** 16:47
maybe I'm looking at an old version of geth, one sec

**tkstanczak** 16:47
public const int NewPooledTransactionHashes  = 0x08;
        public const int GetPooledTransactions = 0x09;
        public const int PooledTransactions  = 0x0a;

**tkstanczak** 16:47
yeah

**tkstanczak** 16:47
17 was prereserved

**tkstanczak** 16:48
eth 65 simply uses some of the recycled messages

**tkstanczak** 16:49
> maybe I'm looking at an old version of geth, one sec
<@!482518216019542016> it should be 17

**tkstanczak** 16:49
you need to fix on eth65

**guilhermesalgado9479** 16:49
> Transport  Received BlockWitnessHashes msg from <Node(0xcedb23@94.237.80.80)>

**tkstanczak** 16:49
eth65 does not add new messages to the space, it simply reuses the existing messag id space

**tkstanczak** 16:50
cool, if Jason sends transactions the node should be able to process them and then the witness will be generated

**jason.carver** 16:52
cool, <@!482518216019542016> let me know when the latest changes are pushed to your PR branch so I can connect properly

**tkstanczak** 16:52
do you know the private keys?

**tkstanczak** 16:52
the simple ones

**jason.carver** 16:52
you said it was just 1-10 right?

**tkstanczak** 16:52
_keySeed[31] = 1;
            for (int i = 0; i < walletConfig?.DevAccounts; i++)
            {
                PrivateKey key = new PrivateKey(_keySeed);
                _keys.Add(key.Address, key);
                _passwords.Add(key.Address, AnyPassword);
                _isUnlocked.Add(key.Address, true);
                _keySeed[31]++;
            }

**tkstanczak** 16:52
_keySeed is all zeros at the beginning

**tkstanczak** 16:53
10 accounts

**jason.carver** 16:53
cool, 0-9

**jason.carver** 16:54
I seem to remember 0 being an invalid private key. I'm curious to go retry that. Anyway, there are plenty to choose from, thx

**tkstanczak** 16:54
1 to 10

**tkstanczak** 16:55
that is why _keySeed is set to 1 before the loop

**jason.carver** 16:55
oh, hah missed that line 👍

**guilhermesalgado9479** 16:59
<@!425615769280315392> https://github.com/gsalgado/trinity/tree/firehose-proto has been updated

**tkstanczak** 17:06
if that works well we will be able to enable it on mainnet pretty fast I think

**tkstanczak** 17:07
can default enable it for all nodes and just clear the witnesses to prevent the db from growing

**tkstanczak** 17:07
in recent days more nethermind nodes appeared on the network

**guilhermesalgado9479** 17:37
> ah, we disconnected you because of the 0 head (wrong of us)
<@!489256758989029405> we seem to be getting disconnected all the time now. is that the reason?

**guilhermesalgado9479** 17:37
<@!425615769280315392> ^

**tkstanczak** 17:56
let me remove it

**tkstanczak** 17:59
changed


### 2020-10-30

**guilhermesalgado9479** 08:37
<@!425615769280315392> did you setup that daemon to submit transactions?

**jacobgadikian** 08:37
Yes

**jacobgadikian** 08:37
Yes

**guilhermesalgado9479** 16:20
<@!489256758989029405> / <@!425615769280315392> I was wondering if we want to add a Status(0) command to the wit/0 protocol just to be future proof? Otherwise whenever there's a need for an actual handshake we'd have to change the command ID existing commands so that we could use 0 for Status and be consistent with other protocols. Another option would be to just reserve the 0 command ID now, without introducing the unused Status command

**tkstanczak** 16:25
good idea

**tkstanczak** 16:25
just reserving it would be best

**jason.carver** 16:25
No, I had some trouble getting sync to work, even on the empty blocks, so I was investigating that

**tkstanczak** 16:26
<@!425615769280315392> I was able to sync it from my local machine all the way, what kind of issues do you have?

**tkstanczak** 16:26
do we still disconnect you?

**jason.carver** 16:27
Nope, connected, then headers catch up, then it says beam block import is starting, then silence

**jason.carver** 16:27
I am guessing it's on my side somehow, just combing through the logs

**tkstanczak** 16:28
ah, yeah, there are no rewards so the beams should be immediate

**tkstanczak** 16:28
I think the state root is the same at block 100k as at block 0

**jason.carver** 16:29
We do try to download the block signer's account info, whether or not there's a reward. But I don't see why that should be a problem

**tkstanczak** 16:33
it is

**tkstanczak** 16:33
I even wanted to mention this specifically

**tkstanczak** 16:33
It is in the document I shared

**tkstanczak** 16:34
Miner account (to update the miner balance with the tx fee payments and block reward)
o It is not necessary in case of some consensus mechanisms where block reward is
zero and block has no transactions

**tkstanczak** 16:34
for the wit protocol to work fine we should generally agree on what we touch and what we do not touch

**tkstanczak** 16:34
and there are some non-obvious cases

**tkstanczak** 16:35
1) do we touch a miner account when no reward and zero gas price are paid

**tkstanczak** 16:35
2) do we touch SELFDESTRUCT recipient accounts if the transfer value is zero

**tkstanczak** 16:36
3) do we touch precompile account if the value is zero

**guilhermesalgado9479** 16:50
<@!489256758989029405> I've just updated the IDs of the [Get]BlockWitnessHashes in our implementation. let me know when you've updated yours

**tkstanczak** 16:55
updated

**tkstanczak** 16:56
node is running with the new version

**guilhermesalgado9479** 17:01
<@!489256758989029405> I'm now being disconnected all the time

**guilhermesalgado9479** 17:04
hmm, seems to be immediately after I send a GetBlockWitnessHashes msg

**guilhermesalgado9479** 17:06
yep, it's definitely that msg that is causing your node to disconnect for some reason

**guilhermesalgado9479** 17:58
using id 0 for GetBlockWitnessHashes I don't get disconnected, but never get a reply either

**tkstanczak** 19:45
checking

**tkstanczak** 19:58
I wiped the database to decrease the number of blocks to sync

**tkstanczak** 20:03
I am receiving responses when sending requests now

**tkstanczak** 20:03
I made a minor change (which I believe should have no impact) but it seems it may have

**tkstanczak** 20:05
ok, I can explain it now -> I did not update the MessageSpaceLength and the response messages were dropped

**tkstanczak** 20:05
sorry for that

**tkstanczak** 20:16
added regression test for this so it does not cause trouble when we introduce more messages to the protocol in the future

**jason.carver** 23:19
> It is in the document I shared
Sorry, which doc?
> for the wit protocol to work fine we should generally agree on what we touch and what we do not touch
> and there are some non-obvious cases
> 1) do we touch a miner account when no reward and zero gas price are paid
> 2) do we touch SELFDESTRUCT recipient accounts if the transfer value is zero
> 3) do we touch precompile account if the value is zero
Yeah, I agree, I suspect we are okay to not consider any of those as touched, for the sake of the witness. Though even if we disagree on that, Trinity considers the witness information as auxiliary, and runs the basic beam sync anyway. So even if the witness is smaller than Trinity expects, beam sync should work anyway, just slower.


### 2020-10-31

**tkstanczak** 18:19
Same in Nethermind - we will be able to request the missing data and it is good to assume that no nodes are include unless absolutely necessary.

**tkstanczak** 18:20
[attachment: NethWitnessCollector.pdf]


### 2020-11-02

**guilhermesalgado9479** 13:09
<@!425615769280315392> did you manage to setup that daemon to generate transactions?


### 2020-11-04

**jason.carver** 00:31
I was sidetracked trying to get sync working. I'll set it aside and work on generating transactions.

**guilhermesalgado9479** 07:28
<@!489256758989029405> I'm curious as to why Nethermind seems to always send a NewBlock msg every time it mines a block, given that https://github.com/ethereum/devp2p/blob/master/caps/eth.md#block-propagation says a NewBlock should be sent only when a node receives it from other peers, or upon request

**guilhermesalgado9479** 08:45
That seems to be how geth does it as well, though: https://github.com/ethereum/go-ethereum/blob/43c278cdf93d5469702fd1c2f570dbf3c1718ff0/eth/handler.go#L894-L902

**tkstanczak** 21:53
<@!482518216019542016> Block Propagation
Newly-mined blocks must be relayed to all nodes

**tkstanczak** 21:53
in the spec

**tkstanczak** 21:53
Miner will send the NewBlock message to all connected nodes to propagate the block as fast as possible.


### 2020-11-05

**guilhermesalgado9479** 14:06
hmm, right


### 2020-11-07

**tkstanczak** 15:02
Guilherme, have you tried requesting witness from Nethermind?


### 2020-11-09

**guilhermesalgado9479** 07:38
<@!489256758989029405> we do that for every NewBlock we receive, but so far only with empty blocks. I've tested non-empty blocks between two trinity instances, though

**guilhermesalgado9479** 08:59
<@!489256758989029405> is your node accepting http/ws connections?

**guilhermesalgado9479** 16:06
also, I'm sending transactions (signed with key 1) to your node but they're never included in any blocks

**tkstanczak** 16:49
over rpc?

**tkstanczak** 16:50
do you receive confirmations?

**tkstanczak** 16:50
(success responses?)

**tkstanczak** 16:50
not sure if the ports are open

**tkstanczak** 16:50
but I assume you see the node connected

**tkstanczak** 16:50
<@!199273991058227200> would you check?

**tkstanczak** 16:50
(trinity node on supernode)

**tkstanczak** 16:53
Mateusz says that the port was closed

**tkstanczak** 16:53
try on 8550 soon

**guilhermesalgado9479** 17:09
<@!489256758989029405> before I'd sent the tx to my node, and it relayed it to yours. now I've sent it directly to yours (over rpc), got a success response but still it never made it into a block

**guilhermesalgado9479** 17:10
http://sprunge.us/gPo1Fo

**tkstanczak** 17:11
maybe the eip1559 miner is not working as it should

**tkstanczak** 17:11
it may be that our txpool is not yet handling the eip1559 transactions properly

**tkstanczak** 17:11
is trinity able to mine blocks?

**tkstanczak** 17:12
wait

**tkstanczak** 17:12
this is not eip1559 😄

**tkstanczak** 17:12
it should work without problems, hmm

**tkstanczak** 17:12
let me rebase on master

**guilhermesalgado9479** 17:55
ok, just let me know when I should retry

**tkstanczak** 18:41
restarted

**guilhermesalgado9479** 19:31
<@!489256758989029405> same thing, the tx is accepted but I see no increase in the transactionCount for the sending account

**tkstanczak** 19:36
let me connect to it via metamask and see if I can send txs

**guilhermesalgado9479** 19:45
> is trinity able to mine blocks?
Has to be done manually, calling internal APIs via our shell

**tkstanczak** 19:49
worked for me

**tkstanczak** 19:49
I sent two transactions via web3 from one of the accounts

**tkstanczak** 19:50
[attachment: unknown.png]

**tkstanczak** 19:52
[attachment: unknown.png]

**tkstanczak** 19:54
[attachment: unknown.png]

**tkstanczak** 19:54
[attachment: unknown.png]

**tkstanczak** 19:55
all works fine

**tkstanczak** 19:55
are you setting gas price, gas limit and nonce right?

**tkstanczak** 19:55
your tx must be rejected for some reasons

**tkstanczak** 19:55
anyway - you have a few non-empty blocks now

**guilhermesalgado9479** 19:57
<@!489256758989029405> well, I thought they were right as trinity accepts them.  what did you use for gas price and limit?

**tkstanczak** 19:58
not sure, 20GWei, 21000 most likely

**tkstanczak** 19:58
public UInt256 MinGasPrice { get; set; } = 1.GWei();

**tkstanczak** 19:58
maybe you sent a 0 gas price?

**guilhermesalgado9479** 19:59
nope

**tkstanczak** 20:01
if you could send me the transaction RLP (but not Snappy compressed) then I can look at it and help you

**guilhermesalgado9479** 20:15
ok, looks like gasPrice was the issue. used 20GWei and it worked


### 2020-11-10

**tkstanczak** 14:37
glad it worked

**guilhermesalgado9479** 17:13
<@!425615769280315392> I ran a sync against the nethermind node, creating a bunch of random transactions periodically, logging warnings anytime we paused the evm execution because data was missing, and never saw any such warnings when the witness downloader was enabled, so it looks like it's working as expected. I also confirmed that it was downloading the trie nodes after fetching the witness hashes

**guilhermesalgado9479** 17:15
I've submitted a couple PRs with the witness hashes DB and the protocol; once those are in I'll submit the one that actually downloads witnesses when we receive a NewBlock


### 2020-11-11

**jason.carver** 18:22
That's awesome! 🎉

**tkstanczak** 19:49
absolutely awesome, love Trinity team!


### 2020-11-12

**tkstanczak** 21:19
ready to try mainnet?

**jason.carver** 21:19
Yeah, let's do it!


### 2020-11-13

**guilhermesalgado9479** 07:43
<@!489256758989029405> just let me know when you've switched!

**tkstanczak** 12:25
ok, probably after AllCoreDevs


### 2020-11-16

**tkstanczak** 12:54
2020-11-16 12:50:01.4799|Persisting 0x7150619152ea24aa72f5045ffdb68737a0e584680d617c3d5b020745f2958ee5 witness (5178)
2020-11-16 12:50:01.5184|Broadcasting block 11268977 (0x715061...958ee5) to 11 peers.
2020-11-16 12:50:01.5208|Processed   11268977 |    1,213ms, mgasps   20.55 total    6.16, tps  245.58 total   78.95, bps    0.82 total    0.22, recv queue 0, proc queue 0

**tkstanczak** 12:55
<@!482518216019542016>

**tkstanczak** 12:55
node is ready for serving the mainnet syncs

**guilhermesalgado9479** 16:14
<@!489256758989029405> I'm getting a timeout when attempting to connect. did you change the node ID, port or something else?

**tkstanczak** 16:21
ah maybe, let me check

**tkstanczak** 16:21
"Network": {
    "ActivePeersMaxCount": 200,
    "DiscoveryPort": 31305,
    "P2PPort": 31505,
    "DiagTracerEnabled": false
  },
  "JsonRpc": {
    "Enabled": true,
    "TracerTimeout": 20000,
    "Host": "0.0.0.0",
    "Port": 8550
  },

**tkstanczak** 16:22
nethermind> node.switch("94.237.80.80:8550")
"http://94.237.80.80:8550"
nethermind> eth.blockNumber
Request complete in 142982.1µs
11269940.0
nethermind>

**tkstanczak** 16:22
works for me

**guilhermesalgado9479** 16:23
<@!489256758989029405> and node ID is still the same?

**tkstanczak** 16:27
let me check

**tkstanczak** 16:28
nethermind> node.enode
Request complete in 42721.0µs
"enode://424c920fb33c5322a7a2e40a3449dd53a822b096e8e65f7c7758a3a4fc880db0e68a945c58d9c14ae1775014fee877c98b14c47c173ed923b2c1c53b9bf57df5@94.237.80.80:31505"

**guilhermesalgado9479** 16:30
yeah, that's different

**guilhermesalgado9479** 16:33
<@!489256758989029405> with the correct node ID we connect but your node disconnects before sending the auth ack. do you see any errors in your logs?

**tkstanczak** 16:34
witnesses are regularly ~5000 nodes

**tkstanczak** 16:34
> <@!489256758989029405> with the correct node ID we connect but your node disconnects before sending the auth ack. do you see any errors in your logs?
<@!482518216019542016> did you switch to mainnet settings?

**tkstanczak** 16:34
I have lots and lots of logs so would not see it

**guilhermesalgado9479** 16:35
<@!489256758989029405> yep, on mainnet

**guilhermesalgado9479** 16:35
well, now it's connected

**tkstanczak** 16:35
oh, we are full

**tkstanczak** 16:35
ok

**tkstanczak** 16:35
we probably were sending you TooManyPeers

**tkstanczak** 16:35
200 filled

**guilhermesalgado9479** 16:40
<@!489256758989029405> I just realized we are unlikely to get any NewBlock msgs from your node as you're not mining and when you're jost forwarding NewBlock msgs from other nodes you only send it to a subset of your peers, right?

**tkstanczak** 16:40
yeah, likely

**guilhermesalgado9479** 16:41
currently we only fetch witnesses when we receive a NewBlock msg

**tkstanczak** 16:57
but only from the very node that sent you the NewBlock message?

**guilhermesalgado9479** 16:58
yes

**jason.carver** 16:58
<@!482518216019542016> One option is that we could decouple from `NewBlock` entirely. We could check in `BeamBlockImporter.preview_transactions` if we have a witness yet for the given header. If not, trigger a coro that asks any peers that support `wit` for the hashes. As long as we only receive empty responses, keep trying every few seconds.

**guilhermesalgado9479** 17:00
<@!489256758989029405> any way you can reserve a few peer slots on your node for us? I'm having a hard time connecting as your node is maxed out

**tkstanczak** 17:00
I can change the peers to 1000 or set you as a static node

**tkstanczak** 17:00
would you please send me the details for the static node (enode)

**guilhermesalgado9479** 17:03
enode://9f9f8b2bd6b6de873411358e949efb68b6983cb4e3046083e182a221ac8ef74d06730e27050023a86b5dc4b6969b68da9b5b338fc60624f10642b4db40d57d98@94.63.192.187:30303

**tkstanczak** 17:04
try now

**guilhermesalgado9479** 17:04
<@!425615769280315392> another option is to fetch witnesses when we receive NewBlockHashes, as those are supposed to be sent to every peer

**jason.carver** 17:05
Is `NewBlockHashes` sent before or after importing the block locally?

**guilhermesalgado9479** 17:06
after

**tkstanczak** 17:11
we do not send NewBlockHashes to each peer

**tkstanczak** 17:11
I would need to change that

**tkstanczak** 17:12
ah wait

**tkstanczak** 17:12
we do

**tkstanczak** 17:12
are you connected now?

**tkstanczak** 17:13
with static peer list?

**guilhermesalgado9479** 17:16
yep

**guilhermesalgado9479** 17:16
and I'm getting NewBlockHashes from you 🙂

**tkstanczak** 17:20
great

**tkstanczak** 17:20
so close 🙂

**tkstanczak** 17:21
6000 nodes is 12 messages to Nethermind or 24 to Geth

**pipermerriam** 17:21
you guys wanna jump in the #witness voice channel?

**tkstanczak** 17:21
should take miliseconds to get the block ready

**tkstanczak** 17:22
<@!364458974906548225> I cannot now - I am on a Starkware workshop in parallel and it is all voice and video there

**tkstanczak** 17:22
I can for the next 8 minutes only before the next session starts

**tkstanczak** 17:22
but I think I have disabled microphone in discord

**tkstanczak** 17:22
you wanted to celebrate? 😄

**tkstanczak** 17:23
10... 9... 8...

**pipermerriam** 17:23
(I'm probably just making things more complicated.  you two seemed to be figuring out things fine, you can ignore me)

**tkstanczak** 17:24
hhaha, yeah, it is all fine

**tkstanczak** 17:24
I mean, we took our time

**tkstanczak** 17:24
but it will soon be working, I think

**tkstanczak** 17:24
just wonder how much time it will take us to implement the fetcher on our side

**tkstanczak** 17:25
but should be possible to have it ready by the end of this week too

**tkstanczak** 17:25
the cool thing is that witness support seems to be super light on the server

**tkstanczak** 17:25
5000 * 32 bytes is 150k

**tkstanczak** 17:26
it is a small message, negligible

**guilhermesalgado9479** 18:15
<@!489256758989029405> still can't connect reliably, though 😦

**guilhermesalgado9479** 18:16
sometimes it just disconnects from me during the handshake

**tkstanczak** 18:18
let me change the number of peers

**tkstanczak** 18:18
try now

**tkstanczak** 18:19
take it while it is free 🙂 105/1024

**guilhermesalgado9479** 20:06
```
   DEBUG  2020-11-16 19:55:03,903     BeamBlockImporter  Beam importing <BlockHeader #11270874 0cdc0d24> (239 txns, 12,451,758 gas) ...
   DEBUG  2020-11-16 19:55:04,193     BeamBlockImporter  Missing 0 witnesses out of 5729 for block b'\x0c\xdc\r$\xed"\xcd\xd03\xc2T#\x1a \xc460i-\xa9\xa8\xa6\xfd\x135\xc1;\xa3\xff\x7f(\xd4'
    INFO  2020-11-16 19:55:17,778         MuirGlacierVM  Block #11270874-0x0cdc..28d4 reads 5872 unique node hashes, 430 addresses, 184 bytecodes, and 931 storage slots
```

**guilhermesalgado9479** 20:09
We seem to be fetching all the trie nodes included in the witness hashes for a block, but when importing the block the VM is still pausing because of missing data. And from the reported reads at the end of the block import, it looks like the witness hashes collected by nethermind are incomplete?

**jason.carver** 23:34
Hm, interesting, let's see if we can find any more about which pieces are missing. Bytecode? Accounts that are senders/recipients of transactions? Contract storage? Trie refactoring at state root calculation time? Intermediate nodes or leaf nodes?

**tkstanczak** 23:46
Generally whatever is touched on the trie should be added:

**tkstanczak** 23:46
[attachment: unknown.png]

**tkstanczak** 23:48
ok, I know what may be missing

**tkstanczak** 23:48
I bet it would be bytecodes

**tkstanczak** 23:49
I think we have an additional bytecode cache inside the EVM


### 2020-11-17

**jason.carver** 00:06
For what it's worth, if there's only a handful of pauses, then it's probably not top priority. But if there are hundreds of missing hashes, then we probably need to figure it out soon.

**tkstanczak** 00:31
changed it

**tkstanczak** 00:31
now all bytecode hashes will be included

**tkstanczak** 00:32
I hope it was it

**tkstanczak** 00:33
but because of the way we collect witness it would be really miss anything unless it is cached outside

**tkstanczak** 00:33
(and bytecode was a special case because we cache the jump destinations analysis)

**jason.carver** 00:33
what about at state root calculation time?

**jason.carver** 00:34
that's the other one that's easy to miss, I think

**tkstanczak** 00:34
it is included

**tkstanczak** 00:34
we simply wrapped the database calls into witnessed calls

**tkstanczak** 00:35
no logic required

**tkstanczak** 00:36
[attachment: unknown.png]

**jason.carver** 00:36
yup, similar for us. I guess the collector wasn't the tough part for us. The thing that caught us during the naive implementation was needing to "pause" execution at state root calculation when data is missing, compared to the more obvious need to pause during the generic EVM execution.

**tkstanczak** 00:36
oh, do you pause?

**tkstanczak** 00:36
interesting - we have a different approach

**tkstanczak** 00:37
we do not pause the EVM

**tkstanczak** 00:37
but it would be probably better

**jason.carver** 00:37
yeah, our evm pauses, partly out of necessity, because our Mgas/sec is pretty low

**tkstanczak** 00:38
so you shelve the execution environment and switch to beam sync and then go back to evm?

**tkstanczak** 00:38
we have a similar solution to the witness collector -> we have a wrapper around the DB

**tkstanczak** 00:38
BeamDb simply is slow to request some data

**tkstanczak** 00:38
but from the EVM perspective it behaves exactly the same

**tkstanczak** 00:39
just like a very slow database

**tkstanczak** 00:39
so evm does not have any code changes for beam sync

**jason.carver** 00:39
we patch in at the state accessors underneath the EVM, and catch the exception about missing data. then we don't return until the data is available. So from the EVMs point of view, the data access is just reaaally slow

**jason.carver** 00:39
yup, sounds basically the same

**tkstanczak** 00:39
cool

**tkstanczak** 00:39
I think the strangest thing in the entire Nethermind beam sync implementation are the async local states

**tkstanczak** 00:41
it is like a global directory of information available for the pariticular Task (and not thread as the task can be assigned to a different thread on IO continuation)

**guilhermesalgado9479** 07:45
block-import-logs
[attachment: message.txt]

**guilhermesalgado9479** 07:48
now seeing much less missing data, but still enough to prevent my node from keeping up with the tip

**guilhermesalgado9479** 08:09
<@!489256758989029405> looks like your node is full again

**tkstanczak** 23:05
no way

**tkstanczak** 23:05
let me check

**tkstanczak** 23:06
it seems to be t around 750:

**tkstanczak** 23:06
nethermind> admin.peers().length
Request complete in 199241.9µs
768.0
nethermind> admin.peers().length
Request complete in 159559.7µs
751.0
nethermind> admin.peers().length
Request complete in 173103.0µs
754.0
nethermind> admin.peers().length
Request complete in 156177.5µs
750.0
nethermind>

**tkstanczak** 23:08
<@!482518216019542016> would you be able to tell which nodes are missing?

**tkstanczak** 23:10
do you reshape the nodes while working with the block?

**tkstanczak** 23:19
ooooooo

**tkstanczak** 23:19
we did not think of it

**tkstanczak** 23:19
[attachment: unknown.png]

**tkstanczak** 23:19
it seems that we keep caching the accounts, hmmm


### 2020-11-18

**guilhermesalgado9479** 08:08
> <@!482518216019542016> would you be able to tell which nodes are missing?
<@!489256758989029405> not easily, but I guess you already found out what is causing that?

**guilhermesalgado9479** 09:38
Not seeing many VM pauses because of missing data now. Was able to keep up with the tip for a little while but then got a `Import starved for 199.6s, waiting for <BlockHeader #11281110 203b71d6> body` and started lagging behind 😦

**guilhermesalgado9479** 09:38
<@!425615769280315392> ^

**guilhermesalgado9479** 09:39
on my machine, block imports are taking 10-15s without VM pauses so once I start lagging behind it's hard to catch up

**tkstanczak** 12:54
oh

**tkstanczak** 12:57
> Not seeing many VM pauses because of missing data now. Was able to keep up with the tip for a little while but then got a `Import starved for 199.6s, waiting for <BlockHeader #11281110 203b71d6> body` and started lagging behind 😦
<@!482518216019542016> did it only get better after you synced much state in the background?

**tkstanczak** 12:57
was the 'import starved' due to missing state or something else?

**tkstanczak** 12:58
in Nethermind we skip blocks in beam sync if they fail to sync in 15 seconds

**tkstanczak** 12:58
we simply discard them and move to head

**guilhermesalgado9479** 13:19
the log says it was waiting for a block body. I suppose that was because we use a very long timeout when waiting for a block body

**guilhermesalgado9479** 13:20
if we'd given up earlier and asked another peer it probably would have taken a lot less than 199s

**tkstanczak** 13:20
ah, I see, yes we use 3 seconds

**guilhermesalgado9479** 13:22
> did it only get better after you synced much state in the background?
this was actually with a fresh state DB. all witnesses seemed to have all the necessary nodes

**jason.carver** 15:18
That "Import starved" message isn't about state, it's either headers or block bodies.

**guilhermesalgado9479** 16:02
<@!425615769280315392> is 10-15s to import a mainnet block normal?

**jason.carver** 16:03
No, that sounds high

**guilhermesalgado9479** 16:05
that's what I was seeing when there were no vm pauses, and I believe my NVMe SSD has decent performance

**jason.carver** 16:27
Looking over my logs, more like 7s (Using the `BeamImport` log, "total time" * "exec %"). If you're not pausing, then exec% should be 100%.

**guilhermesalgado9479** 16:38
yeah, I have exec% at 100% on all. some were under 10s, but most are above 10s

**guilhermesalgado9479** 16:38
small sample, though. only 50 or so blocks

**jason.carver** 16:45
I've got a monster machine running it, with 128GB RAM, so it's plausible that I'm getting 30% faster speeds on having most of the relevant disk files in the OS buffer.

**jason.carver** 16:46
You have the `rlp[rust-backend]` installed, right?

**jason.carver** 16:48
At those processing times, it seems worthwhile to do another round of performance improvements

**guilhermesalgado9479** 17:00
yeah, with rusty-rlp

**guilhermesalgado9479** 17:00
maybe my AMD Ryzen processor is to blame

**pipermerriam** 20:11
Jason's laptop is hilariously beefy


### 2020-11-19

**jason.carver** 00:31
Oh the other thing is: you're less likely to fall behind the tip with that "Import starved" message if you have some more peers. I'm guessing you're capping it to only connect to the one peer <@!482518216019542016> ? Maybe open it up to 5.

**guilhermesalgado9479** 07:37
<@!425615769280315392> that was with 5 peers already

**guilhermesalgado9479** 08:18
<@!489256758989029405> your node is no longer reachable. is it still running?

**guilhermesalgado9479** 15:27
also, can you point me to which branch (if any) I should use to run a nethermind/wit node?


### 2020-11-20

**tkstanczak** 12:39
it died - it is on a crowded box

**tkstanczak** 12:39
restarting

**tkstanczak** 12:39
branch is called wit

**tkstanczak** 12:39
sorry I missed the notifications :/

**guilhermesalgado9479** 13:10
<@!489256758989029405> no worries, I've already started a node running from the wit branch. there's no need for any extra CLI args to enable witness generation/broadcasting, right?

**guilhermesalgado9479** 18:20
<@!489256758989029405> your node doesn't seem to support the wit protocol anymore


### 2020-11-21

**tkstanczak** 14:01
let me check

**tkstanczak** 14:01
sorry for the mess


### 2020-11-23

**jason.carver** 17:56
Trinity is making a lot of progress on the client-side. It's looking super promising for getting and keeping up with the head of the chain. There's more to do to make it work better in adverse conditions, but it's already a huge win over a non-witness Beam Sync. What are your thoughts on adding client-side witness collection to Beam Sync in Nethermind <@!489256758989029405> ?

**tkstanczak** 19:27
I want to do that a lot

**tkstanczak** 19:27
just temporarily cannot pick it up

**tkstanczak** 19:27
but I think we can add it relatively quickly

**tkstanczak** 19:28
just want to harden some bits ahead of eth2

**jason.carver** 19:30
gotcha, yeah, so many important things to work on at the same time 👍


### 2020-11-27

**guilhermesalgado9479** 11:20
<@!489256758989029405> what's the easiest way to run multiple nethermind instances on a single box?  I see the CLI options to specify db/config dirs but ISTM that's not enough as it'd still share the same node key, or no?

**tkstanczak** 12:01
we have the infra.sh script in the scripts folder

**tkstanczak** 12:01
that is what we use


### 2020-12-07

**phabc** 00:01
Curious, but any further progress on this?

**tkstanczak** 01:20
I should know more early this week - I will have a call with Piper.

**tkstanczak** 01:20
We will be adding witness client on our side too.

**guilhermesalgado9479** 08:50
<@!278762485497069569> it's been merged into trinity/master. there aren't many nodes that support the wit/0 protocol, but if you run trinity with a `--preferred-node` pointing to one that does, it can keep up with the head of the chain quite reliably. we should have a post/screencast showing that soon

**tkstanczak** 09:06
That is cool. We can start enabling that in the production nodes.


### 2020-12-11

**onqtam** 16:58
I wrote a proposal to split witnesses into 2 parts to reduce network traffic: https://ethresear.ch/t/a-proposal-to-split-witnesses-into-2-parts/8357


### 2020-12-14

**_shemnon** 19:23
Is there any formal work on merging witnesses, say merging 100 witnesses to get a witness that a fully synced node can use to skip 100 blocks and update their state?


### 2020-12-15

**sky.cactus** 04:14
Is this the channel for stateless Ethereum now?

**sky.cactus** 04:15
Has the concern of block size growth been brought up with stateless Ethereum?

**sky.cactus** 04:17
While we would be able to get state size to basically zero with stateless Ethereum, I feel like we may end up with block size growing by more than we gain, thus not really solving the problem of storage requirements.

**pipermerriam** 05:10
In general, Blocks are easier to store deal with  than the state

**sky.cactus** 05:31
Why is that?  Just because they can be thrown onto a spinning disk and forgotten about other than when people want to sync?

**sky.cactus** 05:33
I suppose with stateless Ethereum a client doesn't actually need all of history?  They can acquire latest block hash from a trusted source and then immediately start syncing/validating/mining.  You only need historic blocks if you are *trying* to build an archive node or a stateful node, which most people won't need in the stateless world.

**sky.cactus** 05:34
That same client can also throw away old blocks.

**sky.cactus** 05:35
This combined with Nethermind's data marketplace (or similar) would leave us in a health spot in terms of censorship resistance, while making it so the vast majority of people wouldn't retain anything but perhaps the last 100 blocks or so.

**sky.cactus** 05:35
OK, I have convinced myself that stateless Ethereum is a good thing.

**sky.cactus** 06:14
Do we have a roadmap to stateless Ethereum?  I know it requires at least code merklization which I think is currently in R&D, but what else is necessary?

**.vbuterin** 07:09
binary tries, code merklization, EIP 2929, another gas change EIP to cover code usage (eg. 500 gas per chunk of code that execution ever touches)

**.vbuterin** 07:10
that's what I can think of on the consensus side

**pipermerriam** 17:59
Chain history can be loosely modeled as an append only file.  Ethereum state can effectively be modeled as a growing file that has random insertions, modification, and deletions.  It's a lot easier to do the append only file.


### 2021-02-10

**holiman** 18:29
Just peered with a node reporting these protos: `"eth/62", "eth/63", "eth/64", "eth/65", "wit/0"` -- what's the `wit/0`? It's a `Nethermind/v1.10.12-0-c6362932e-20210205/X64-Linux/5.0.2`

**holiman** 18:30
cc <@!489256758989029405>

**tkstanczak** 21:12
witness sync protocol for stateless beam

**tkstanczak** 21:12
naive witness -> list of hashes of trie nodes that were read in the current block execution

**tkstanczak** 21:13
we serve up to 256 recent witnesses

**tkstanczak** 21:13
which allows beam sync to process blocks in miliseconds

**tkstanczak** 21:14
hmmm just realized that mainnet has now around 90 nodes supporting wit/0 😮

**tkstanczak** 21:14
should try to use

**tkstanczak** 21:24
https://github.com/ethereum/devp2p/blob/328fe83deee15b35b14ab4b005575370eff578f3/caps/wit.md

**tkstanczak** 21:32
if you could build servers for wit/0 <- this would help

**tkstanczak** 21:32
it took my one day of coding for the server side, depending on some client specific things it could take a bit more - maybe up to a week depending on the architecture specific challenges

**tkstanczak** 21:33
I do not think that it much overhead

**tkstanczak** 21:33
256 * maybe 0.5mb

**tkstanczak** 21:33
120mb of witnesses

**tkstanczak** 21:33
then we could add them to block headers to avoid false witnessing (not a huge problem now anyway)

**tkstanczak** 21:34
(block header with a hash of concatenated witness hashes)

**tkstanczak** 21:34
it is so super simple that it is easier than to have a single discussion on the 'advanced witness' ideas

**tkstanczak** 21:34
and can be easily upgraded later when improvements come

**tkstanczak** 21:34
very compatible with many things that we talk about and very lightweight

**tkstanczak** 21:36
we can present the beam sync internals on one of the calls


### 2021-02-11

**holiman** 09:05
Hm..  I looked at it now. It seems to be highly susceptible to griefing?

**holiman** 09:06
and yes, I realize it's not a "huge problem now", and it probably won't ever be, but seems a bit flaky to build on something which _could_ so easily be attacked, no?

**holiman** 09:07
120Mb of witnesses -- for what? I mean, how many blocks? (ah, you mean hte last 256 blocks a'la 0.5Mb each)

**tkstanczak** 12:09
yes, 256 blocks

**tkstanczak** 12:10
griefing as in building special calls that touch a lot of accounts?

**tkstanczak** 12:11
before eip2929 for sure

**tkstanczak** 12:13
cold storage load is 2100

**tkstanczak** 12:13
account is 2600

**tkstanczak** 12:13
so you can touch maybe 6000 storage items in a block

**tkstanczak** 12:14
they start to have common paths after a while

**tkstanczak** 12:14
so the growth should be sublinear

**tkstanczak** 12:14
if you start touching multiple accounts then the cost is higher

**tkstanczak** 12:14
but you can span out more on the accounts trie

**tkstanczak** 12:14
so probably the most efficient attackw ould be touching around 5000 accounts?

**tkstanczak** 12:15
5000 accounts with ~6depth (unless attack is crafted to maximize depths)

**tkstanczak** 12:15
30000 items? times 32bytes?

**tkstanczak** 12:15
1MB?

**tkstanczak** 12:15
maybe 2MB

**tkstanczak** 12:16
and that is only on servers

**tkstanczak** 12:16
I think it is far from the worst

**tkstanczak** 12:16
and the witness does not require any complex construction

**tkstanczak** 12:16
I think it is fine for a version 0 protocol that can be experimented with and then improved to provide different witness formats

**tkstanczak** 12:17
what is cool is that we can already test witness creation and witness sharing mechanisms

**holiman** 12:22
No, griefing as in serving a huge pile of useless hashes over the protocol

**jason.carver** 15:08
Right, so this protocol is not meant to support stateless clients (yet), the idea being that the worst a griefer can do is slow down a new node from syncing

**jason.carver** 15:12
Also, if a peer feeds you false hashes, you will know after a single block import. A false hash can be treated as malicious, and that peer can be ignored for future block imports.

**jason.carver** 15:14
Then if we start considering it to be critical infrastructure, we could encode a commitment to the metawitness in the header

**pipermerriam** 15:18
If there are enough people using the protocol to make it worth someone griefing that is a good problem to have (IMHO) since it means there is real demand for stateless/beam

**sky.cactus** 15:20
Who is hurt by the griefing?  The people trying to run stateless clients, or the people running stateless clients?

**pipermerriam** 15:20
Clients trying to beam sync

**jason.carver** 15:24
Right, it would be too easy to halt any stateless client that you connect to by giving them a bunch of false hashes. To use something like this for stateless clients, we would definitely want some commitment embedded in the header

**jason.carver** 15:28
Beam sync is a low-stakes way to experiment with how to specify witnesses & meta-witnesses as we work toward statelessness (eg~ list of hashes? List of accounts/a storage? List of partial paths? Something something SSZ? etc)

**tkstanczak** 17:44
this can be sorted out by including the hash in the header (as suggested above)

**tkstanczak** 17:45
not exactly this -> when you execute the block you actually can verify if someone suggested you wrong hashes and you can punish them


### 2021-02-23

**pipermerriam** 20:30
<@!353136597522448385> this looks active: https://github.com/gballet/go-verkle

If someone wanted to follow along with your work on Verkle stuff is that a good repo to pay attention to?

**gballet** 20:53
yes, although it's still in development so the main reference is still Dankrad's https://github.com/ethereum/research/blob/master/verkle_trie/verkle_trie.py


### 2021-03-23

**sandra_johnson** 05:07
Where could I find an estimate of the "compression efficacy" of the various approaches that have been proposed to reduce the size of witnesses? Even a range of say 10%-14% for one approach and 25% - 40% for another, or any vague indication of expected compression for various techniques would be awesome. If there are several approaches, e.g. binary trees, verkle trees/kate commitments, code merkelization .. any others? What is the expected reduction in witness size? Would people be using only one technique or more than one?

**sandra_johnson** 05:13
Another aspect I would appreciate some guidance on, is the expected computation effort for the various approaches. Even if it is just a ranking of which would take more time, or a % increase, or some way of getting a handle on "computation effort". The reason I am asking these questions is that I am using these two factors to supplement a Bayesian network model we have been developing for Stateless Ethereum, to include these type of qualitative factors alongside the quantitative factors.

**sandra_johnson** 21:47
<@!555483069038198827> <@!353136597522448385> Do you know if there are witness creation times available based on the current witness spec? Especially implementation of the various witness compression techniques, e.g. code merkleization, binary tree, verkle tree in terms of the reduction in witness size and witness creation times?

**.vbuterin** 22:19
We have numbers for Verkle trees "in theory":

Reading (prover time): 5000 reads = size-20000 Kate multiproof = size-20000 fast linear combination ~= 3000 ECMULs
Writing (prover time): 2500 updates -> 10000 polynomial commitment updates = 10000 EC-multiplications with a precomputed factor ~= 2000 ECMULs

**.vbuterin** 22:20
I think it was in the low seconds with a basic implementation but there's still a lot to optimize

**.vbuterin** 22:20
For a STARKed binary tree, I think the numbers are that a size-5000 witness would take ~100000 hashes which would take 10s to prove on a GPU

**.vbuterin** 22:23
Regular binary trees are not really under consideration because the witness sizes are too large compared to the other options

**.vbuterin** 22:23
As far as witness sizes go, for Verkle trees, the theoretical max is ~800 kB, and for a STARKed binary tree it's like 400 kB

**.vbuterin** 22:24
So in both cases, the theoretical max witness size is not larger than the theoretical max calldata, so either is fine

**.vbuterin** 22:24
Whereas with binary trees it goes up to like 4 MB


### 2021-03-24

**sandra_johnson** 00:02
Thanks <@!273808422753796097> that is very helpful.


### 2021-03-25

**afdudley** 19:03
Has any thought been given to "transaction trace witnesses" or "partial block witnesses"? For example, I want to provide someone
1. the state of a previous block and the proof that state did in fact come from that previous block
2. a set of transaction hashes
3. ???some sort of partial trace of those transactions???
4. a desired set of merkle leaves values for the block that includes those transactions.
Let's call that a partial-block witness, has anyone looked into constructing these? it seems like it would be fairly easy to modify eth_call to generate this information on per transaction basis, am I missing something?

**afdudley** 19:04
I want to do this using geth 1.10.x with minimal patching.

**afdudley** 19:05
this sort of partial witness should also have the property that it can be safely merged with another partial witness if they don't touch the same merkle leafs, am I right about this?

**jason.carver** 19:29
Hm, I think you'd also have to provide witnesses for all the transactions that execute before your "transaction of interest" in the block. Also, I don't think there is a single gold standard for trace format, which makes verifying harder, if you're on a different client than the one that generated it. But yeah, in general, partial witnesses are really straightforward.


### 2021-03-26

**afdudley** 00:02
> I think you'd also have to provide witnesses for all the transactions that execute before your "transaction of interest" in the block.
I'm asserting these don't matter if they don't modify the merkle leaves in question, is this correct?

> I don't think there is a single gold standard for trace format, which makes verifying harder
We'd be using an evm trace from geth, not the open ethereum format.

**afdudley** 01:37
<@!667043402415734855>  ^

**benjones_.** 01:57
We have this for getting state diffs for transactions, but not tied to tracts, but if of interest: https://github.com/ethereum-optimism/go-ethereum/pull/118  Code has been updated since but this was the main PR.

**jason.carver** 20:33
> I'm asserting these don't matter if they don't modify the merkle leaves in question, is this correct?
If the earlier transactions don't modify the state you care about, then I agree they don't matter. How would the verifier know that the earlier txns don't modify the state in question, without executing them?


### 2021-03-28

**afdudley** 04:45
Because the submitter is bonded and punished if they lie about the statediffs.


### 2021-03-31

**jason.carver** 03:46
Hm, well I suppose I'm missing a lot of background here, so I'm probably just missing something obvious. Why provide the witness at all if you are trusting a punishment mechanism to incentivize a truthful trace?

**afdudley** 20:17
oh yeah, that's tricky. https://hackmd.io/uTptoEtLQwOrt9sm2fc2cw?view the short answer is there are multiple parties and the punishment mechanism is reading the witness.


### 2021-04-01

**jason.carver** 18:56
Ah, if the punishment mechanism works *only* by using this partial witness that is provided, then I think you're back to needing the witness for all the transactions preceding the one you're proving in the block. (But you can still skip the witness related to any transactions that follow it)


### 2021-04-07

**jason.carver** 17:26
<@!508125616940515329> re:
> [Does Trinity] take about a block worth of time to get the node data? We at JS (when starting from a clean trie) take significantly more time to get this node data, ~250 seconds for block 12136251. Worth noting that we (currently) do not batch request accounts/targets/coinbase and we also do not have fast sync running in the background. Or is this gain due to the witness protocol used?
Yeah, it took quite a few tricks to get to this final result (speculative execution of each transaction, parallel execution of blocks, batching accounts, etc). But I think if you just start with the witness, you can leapfrog most of them.

**jason.carver** 17:28
All recent versions of Nethermind nodes start with `wit/0` by default. Since they make up >1% of the network, it shouldn't take too much effort to hunt one down on launch.

**mariusvanderwijden** 18:20
<@!425615769280315392> In your 80s sync, you're not syncing the header chain yet, right?

**mariusvanderwijden** 18:25
Also I don't see the block download for the full node in beam sync here: https://github.com/ethereum/stateless-ethereum-specs/blob/master/beam-sync-phase0.md
Are they downloaded concurrently to backfilling the state?

**jochembrouwer** 18:47
Ahh okay yeah you could indeed try to use speculative transactions in parallel. There are definitely some tricks to use here. Do you maybe have some docs about this witness protocol? At JS we are currently implementing beam sync and it would make sense to also implement this witness protocol at some point 🙂

**jochembrouwer** 18:48
I also wonder if access lists transactions are going to be widely used on mainnet if that would make a difference 🤔  (but I assume that wide use of those is going to take some time)

**jason.carver** 18:53
Right, that uses a recent-ish header checkpoint. Perhaps worth noting that we are heading that direction with the merge anyway.

**jason.carver** 18:55
Yeah, so the tip blocks are needed to execute transactions of course. We can backfill old blocks asynchronously; they aren't on the critical path to getting to the first stage of being synced.

**jason.carver** 18:57
For `wit/0` docs: https://github.com/ethereum/devp2p/blob/master/caps/wit.md

**jason.carver** 18:57
I'd recommend going straight to the meta-witness download. You'll be able to skip a lot of micro-optimizations that can take a while (like speculative execution).

**mariusvanderwijden** 18:58
Right, then you only need the newest 64 headers of the headerchain

**jochembrouwer** 19:01
Great, thanks 😄

**jochembrouwer** 19:19
So the `BlockWitnessHashes` only returns the `B_32` trie hashes? It does not actually contain the node values? Is the idea here then to first get these hashes and then batch-request these hashes using `GetNodeData`?

**jason.carver** 19:19
Yup

**jochembrouwer** 19:19
Ah cool

**jason.carver** 19:20
Two benefits: 1) you can parallelize the requests for bodies across peers, 2) you can skip requesting node bodies that you already have

**jochembrouwer** 19:20
I think it would be an improvement if the witness is also in order of the node data which is visited? Then you can start the VM and only request specific node data if it is not there, but since you just batch requested a lot of this node data in order it is very likely that you already have this data?

**jochembrouwer** 19:21
Like that should be a nice-to-have thing. Maybe it is already implemented like this? It would make sense if you create a witness to actually add those in order... Thinking of it, it would make less sense if it would not be ordered?

**jason.carver** 19:25
Yeah, would be nice, but probably not worth enforcing at the protocol level. You get all the data really fast, so ordering it wouldn't make too much a difference in the few tests I've done.

**jason.carver** 19:26
It seems like a natural way to collect it, but also maybe the client stores the data in a set instead of a list, so the order in the final list might be undefined.

**jochembrouwer** 19:27
Yep, true

**jochembrouwer** 19:27
Do you have some indication about how many trie nodes an average block hits? I think we got around 4k nodes

**jochembrouwer** 19:28
Ah wait never mind, we did about 18k lookups and there were about 5k nodes we needed to request (for 12136251)

**jason.carver** 19:33
Hm, 18k sounds a little high, but not implausible. That's a unique count? I'd say I was seeing more like ~6k nodes usually.

**jason.carver** 19:36
Around block 10.7M, running the heaviest 10 blocks of 120 consecutive blocks used this many trie nodes:
```
6934
6999
7025
7213
7279
7434
7445
7445
7455
7592
```

**jochembrouwer** 19:36
They are not unique FYI, there were 5k unique nodes, but 18k lookups

**jason.carver** 19:36
Ah, yeah, that fits my expectations much better

**jochembrouwer** 19:37
Cool 😄 Otherwise we might forget to cache some stuff somewhere and lookup too many trie nodes if it is not necessary

**sandra_johnson** 21:37
I have created a post to provide some context for my question around witness compression techniques https://ethresear.ch/t/bayesian-network-model-of-witness-creation-feedback-request/9115


### 2021-04-08

**holgerd77** 16:39
<@!425615769280315392> so for detection if a client can speak the `wit/0` protocol I send a respective status message and see if there is some response? Is this the way to go?

**jason.carver** 17:02
Sorry, for detecting what? `wit/0` is announced like any typical devp2p subprotocol. If a client claims to support `wit/0`, then you can go straight to calling `GetBlockWitnessHashes` to get the list of trie node hashes for a specific block. See https://github.com/ethereum/devp2p/blob/master/caps/wit.md


### 2021-04-20

**pipermerriam** 15:00
How do people feel about going ahead and getting an EIP written up to include an access list in the block header?

- Makes the `wit/XXXX` protocol able to be upgraded such that it is "provable"
- Sets us up to be able to better experiment with witnesses.
- I think clients are already tracking this information with hot/cold storage slots and account access.

If so, we'd be looking for someone to author and advocate for the EIP.  I'd be happy to work with that person on specifying and editing.  This would be a great opportunity to write your first EIP if you've been interested in getting deeper into the protocol.


### 2021-04-27

**g11tech** 15:25
Hi, I would like to get involved, I am reading through wit/0 protocol and stateless ethereum interests me a lot as a topic. kindly share some reading material so that I can be upto speed on it 🙂

**pipermerriam** 15:29
I think taking a look at the newly added JSON-RPC endpoints for generating access lists and the format that has been used there is a good place to start next since most clients are implementing these APIs.  These will be transaction level access lists, but extending them to be block level shouldn't be too much different.

For the EIP, we'll want a concept of a "canonical" access list, and then a way to reference them by a 32-byte hash of some sort (maybe using SSZ)

**pipermerriam** 15:29
I have a call happening in a moment, I'll drop some more information in here later today when I have time

**pipermerriam** 17:03
<@!792822129019584562> Going to give you some *loose* homework after which you and I can schedule a call to answer questions and talk about next steps:

- investigate the access list generation that clients are doing for https://eips.ethereum.org/EIPS/eip-2929 .
- make sure you understand the current format of the block header, general concept of what access lists are, etc.
- do some reading of other EIPs to get a sense for format and how they are written.
- ask any questions you encounter along the way here in this channel
- write down a rough draft explaining what needs to be done to the best of your understanding.  This helps me know where you're starting from and where there may be additional reading materials I can send your way.

**g11tech** 17:13
Sounds good,  let me get to some digging 👍


### 2021-04-28

**g11tech** 21:54
I have gone through the EIP 2929, our expectation with the new EIP would be to mandate clients(miner) to compute accessed_addresses_witness: Set[Address,EncodedWitnessTrieRoot] and include its merkel/verkel root in the block header. or we just want to make accessed_addresses 's trie (address=>true) 's root as the part of block header?

**.vbuterin** 23:16
Right now, the access list is just a transaction-level thing

**.vbuterin** 23:17
For Verkle trees, yeah the goal would be to compute a full access list and include some kind of hash of it in the block header


### 2021-04-29

**g11tech** 07:08
ok, for the purposes of this EIP, 1) it will make it a necessary but insufficient condition to prove that the witness data for the block (as fetched using for e.g. wit/0) is complete (that witness data has all of the accessed addresses and nothing is left out) , and for the purposes of light clients sending and receiving, batching/requests for the witness data can be done using headers. And we hope to evolve this into proof of full data completeness later.

**g11tech** 07:12
2. also help clients preload these addresses for optimal computation of the block.

**g11tech** 07:16
where can I find these JSON-RPC end points to have a look. in spec or specific client implementation code?

**g11tech** 07:27
on block level we could have: accessed_block_addresses: Set[Address,[AccessedInTransactionNumberList] ] and this can be deterministically computed as a trie while serially  building the transactions, whose root can be embedded in block header.

**pipermerriam** 14:10
For the general json-rpc spec: https://eth.wiki/json-rpc/API

**pipermerriam** 14:11
For the new access list endpoints try asking in the #json-rpc channel

**g11tech** 17:32
👍

**pipermerriam** 18:47
Something I think to look at here is:

- set's tend to be un-ordered.  We'll need something to denote canonical ordering if we want to be able to produce a consistent 32-byte hash reference to the ACL
- the concept of a "set" is probably good here, but the EIP will probably need to explicitely define the rules of "no item may appear in the list multiple times"
- the EIP will need to define how we derive a 32-byte hash from the structure.  Using an SSZ list would be my suggested starting point but I recommend exploring different options.

**g11tech** 18:53
That's why I mentioned that a Patricia Merkel or verkel trie be build for reach block starting from an empty root node, while transactions are executed one by one, the first access will in that particular transaction will leed to it being added in the addresses leaf node, leaf node being the tuple of address to the ordered list of the transaction number of this transaction in the block. I haven't really thought at cost implications here, but same strategy can be used to extend it to build a list of witnesses for stateless ethereum. Going by the compactness of size, verkel would be preferred but I am yet to put my thoughts together on all this.

**pipermerriam** 18:54
Am I understanding correctly that you're proposing using the Merkle/Verkle trie as the "32-byte" hash generation mechanism, stick the witness pieces into a trie, use the root hash as the 32-byte reference in the header?

**g11tech** 18:55
Yes on these lines

**g11tech** 18:56
I mean the verkel tree for contract code access section is also being proposed to be build in same fashion

**g11tech** 18:56
For the purposes of witness compression for stateless

**g11tech** 18:58
First time access in a transaction leads to terminal node creation/updation

**pipermerriam** 18:58
I can see the temptation here since it basically gives you a "set" object which produces a unique 32-byte root hash.  But I think this route is probably more complex than necessary and has some implications that we're likely to want to avoid.

Primary downside I see is that it ties the access list to our trie format and there's benefit from it being independent of that format.

Second is the complexity.  Using a trie is a complex data structure, and IIUC the main motivation here is that it gives us a "Set" type data structure.  It is probably much simpler to define the protocol rules around a "list" of things with a prescribed ordering and rules around not allowing duplicates.  Implementations can use "set" type data structures, but the protocol can stay agnostic to how they model it internally.

**pipermerriam** 19:00
If we use Patricia Merkle trie, then later when we migrate to Verkle, we also have to migrate `Header.access_list_root` as well, making that future migration more complex...  And so on sometime down the road when we move from verkle to ??? whatever new fancy thing smart people figure out...

**pipermerriam** 19:01
glad you're looking forward to this change, yes access lists will eventually have a 3rd item of code chunks accessed.

**pipermerriam** 19:02
cc <@!508125616940515329> ^ this conversation may be relevant to your beam sync work.  Working towards getting a field in the header that would allow you to verify the data before you download it (preventing griefing)

**g11tech** 19:03
You have a valid point w.r.t. the complexity and computation, defining an ordered set in the same way is simple and just chunk it into a hash, but I am thinking of what other purposes this could be used for and extended to

**g11tech** 19:04
Will some sort of proof regarding the witnesses bring gathered for e.g. in wit 0 protocol can be done

**jason.carver** 19:05
I'd also be hesitant to make the access order of trie node to be consensus-sensitive. It much simpler as a client to just collect all accessed nodes and sort them some other way, rather than always precisely agree on access order. It also might limit some kinds of out-of-order performance tricks that some clients might want to try (or at least make it more complex to re-construct the access order correctly)

**pipermerriam** 19:05
for ordering I see two choices (but maybe there's more):

- A: lexicographical (sorted by account -> storage slot -> code chunk index)
- B: order of access within the block

I'd lean towards the later since it would allow clients to prioritize downloading the data they will need "first" when executing a block during something like beam sync.

**g11tech** 19:06
My construction also favours B

**pipermerriam** 19:07
worth considering.  probably good to get broader buy-in/discussion on this.

**g11tech** 19:07
And if the data to be downloaded is partial then trie makes sense l, I must confess my fascination with the tries

**pipermerriam** 19:09
Oh, another reason to go with lexicographical ordering is that it can be validated without executing the block.  Otherwise there's maybe a griefing vector where the last two items are swapped and you can only know it's invalid by executing the full block.

**g11tech** 19:11
Will give due thoughts on this


### 2021-04-30

**g11tech** 05:55
my counter argument is : whether the access list is  valid or complete can only be known by fully executing the block (and its match with the root/hash in block header will become another constraint on the validity of the block, so clients can assume its valid, start block computation using any optimization based on access list, throw invalid as soon as block computation goes out of sync w.r.t. access list), with regard to the "integrity" of access list (irrespective of the order methodology) to prevent grieving, is a easy root check (with the one in block header) similar to how distributed file downloading works.

**g11tech** 05:58
this will become important if the access list will evolve into some sort of index for witness downloading

**pipermerriam** 12:52
Whichever way you choose, I would recommend mentioning the path not taken and the reasoning why.

**g11tech** 17:30
got the PR from the <#804019759934078987>  channel, regarding current access list. will go through it. just mentioning here in this conversation context for reference. https://github.com/ethereum/go-ethereum/pull/22550


### 2021-05-02

**g11tech** 12:12
after due thought and going over the implemented access lists: my proposed construction: `access_list = Set[Address, List[AccessedStorageSlots] ,Set[AccessedInBlockTransactionNumber,List[AccessedStorageSlots] ] ]`. this could easily be exxtended to include witness data/proofs: `access_list=Set[Address,List[AccessedStorageSlots],List[AccessedWitnesses],Set[AccessedInBlockTransactionNumber,List[AccessedStorageSlots],List[AccessedWitness] ] ]`. There is some data denormalization here for the purposes of enabling client optimizations. For purposes of building `canonical access document` whose commitment/hash can be included in block header: `Set<SortedByAddress>[Address, List<Sorted>[AccessedStorageSlots],Set<SortedByTransactionNumber>[AccessedInBlockTransactionNumber,List<Sorted>[AccessedStorageSlots] ] ]` this can easily be constructed  from the transaction access_list that have been already generated(on miner side) , and furthermore, those transaction access list can be easily reconstructed from the above construction (on client side). above construction can also be used to construct a partial order (full accessed by order is not needed) on the transactions (DFS) enabling (optional and client dependent) parallel transaction computation/optimizations/sharding, and an easy index on to the transactions in the block affecting the current address (for light clients) as well as witness bundling in future. a merkel/verkel trie can be build for hashes/commitments with chunkified addresses in the leaf and the root embedded in the blockheader for "integrity" checks. if trie computation is too heavy, a simple hash/commitment can be used, but for distributed downloading of the access list especially when witness data is there. also an access_list_root type be included in the header to specify the hash derivation technique (which can evolve/extended over time)

**g11tech** 12:21
another advantage of having sorted list data is, potential compression can be applied <<on a network protocol level like beam sync>> while data transmitting time on network, by transmitting diffs rather than full addresses (can be done on all the lists like transactions #s, slots) in a chunk. denormed data can be constructed on reception and integrity checked

**pipermerriam** 23:27
<@!792822129019584562> I think it would be good to provide this as a forum post in ethresearch forums.  That medium allows for an easier to read preliminary spec and for a broader audience to chime in on the design.  Doesn't have to be fully polished, but something that people can fully reason about and ask clarifying questions would be a great place to start.

**pipermerriam** 23:27
(I'll take a look at what you've written above tomorrow during my normal work day, just wanted to drop the suggestion in here)


### 2021-05-03

**g11tech** 08:36
https://ethresear.ch/t/block-access-list/9357


### 2021-05-11

**g11tech** 07:39
<@!364458974906548225>  should we modify this document as per the new verkel state access tree to bring it in par to access list as defined by <@!273808422753796097>  in this  document?: https://notes.ethereum.org/@vbuterin/witness_gas_cost_2

**pipermerriam** 13:04
I'm inclined to design against the current protocol, otherwise the change becomes blocked by waiting for the verkle change

**pipermerriam** 15:39
This change won't be viable for London as it's very soon, but it's something that we should have a shot at getting in for the subsequent fork if we can get it polished in a timely manner.

**pipermerriam** 15:40
Doesn't have to happen right away because I think it would be good to get a little bit of buy-in on one more draft spec, after which getting a draft EIP written up for this is probably the logical next step

**pipermerriam** 15:41
cc <@!425615769280315392> ^ access lists (for provable WIT protocol stuff for beam sync)

**r.alxz** 19:56
hi all, I am working on wit/0 implementation for ethereumjs-client and i was wondering if there are any tests that would help confirm our witness collection is correct. for example a blockchain of 5-10 blocks with the witnesses of each would be really helpful to ensure our implementation is consistent, or if there is any other suggestions that would be great!

**jason.carver** 20:31
Nope, I don't think there are any test cases published. It's worth noting that `wit/0` is not intended to be consensus-sensitive. ie~ it's ideal to report exactly the same hashes, but it's not critical. One straightforward way to test is by executing a block against only the state identified by the hashes in `wit/0`, and see if it completes successfully.
If you want to send me a witness (hashes and bodies) against a recent mainnet block, I'd be happy to check if it matches the py-evm implementation.

**r.alxz** 20:37
great thanks for the explanation, yeah having some results for mainnet blocks might be nice, I’ll let you know 🙂


### 2021-05-12

**g11tech** 15:56
will try to get the redraft out by end of week.


### 2021-05-14

**pipermerriam** 19:46
If you get a draft up for this, it may be worth seeing about putting it on the next ACD agenda (see tim's most recent post in <#745077610685661265> )


### 2021-05-15

**g11tech** 08:23
round 2: https://ethresear.ch/t/block-access-list-v0-1/9505


### 2021-05-18

**g11tech** 08:29
<@!364458974906548225> <@!425615769280315392>  does this looks good? <@!552133098075193354> would it be a good idea to have this as part of the next ACD meet agenda? regards.

**pipermerriam** 12:45
I'll take a look today


### 2021-05-20

**g11tech** 17:16
thanks for the review <@!364458974906548225> , this need to be in EIP form for the ACD?

**pipermerriam** 17:16
No, the current format is probably adequate, though having it in EIP form probably makes it more accessible.

**g11tech** 17:17
is there a big learning curve to transform it into EIP ?

**pipermerriam** 17:17
No, check the EIPs repo.  open a pull request with a markdown document.  There's a template there in the repository that you'll mostly be able to just copy past what you already wrote in the forum post into.

**pipermerriam** 17:18
https://github.com/ethereum/EIPs

**g11tech** 17:18
ok cool, i'll try that!


### 2021-05-23

**g11tech** 17:13
draft: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3584.md


### 2021-05-28

**peter.davies** 13:10
In the post verkle trie migration world, is it proposed that witnesses are part of the block or a separate item that allows you to validate a block statelessly? In other words will a miner be allowed to distribute a block without generating and distributing a witness for it?

**.vbuterin** 13:11
I feel like we're moving toward a more decoupled download-what-you-want system so I expect a good chance we'll see witnesses distributed on a separate subnet

**peter.davies** 13:18
I think a fully stateful node can validate a block faster if given a witness. So miners are probably incentivized to generate and distribute witnesses to reduce uncle rates (although if verkle tries ship after the merge this is moot).

**.vbuterin** 13:22
oh interesting

**.vbuterin** 13:23
not sure though! validating a witness takes a couple hundred milliseconds as well

**peter.davies** 13:43
Reads are O(1) database access or O(d) Kate commitments, so a stateful client is presumably faster to do the disk access. Writes are O(d) Kate commitments or O(d) database access. (d being the depth of the verkle trie).

**.vbuterin** 13:44
The devil is in the constant factors

**.vbuterin** 13:44
Oh actually wait nevermind

**.vbuterin** 13:44
Validating a Verkle witness is pretty easy

**.vbuterin** 13:44
It's producing the witness that takes a few hundred ms

**peter.davies** 13:47
The problem here is that because producing the witness is a massive headache (256x slower than reading or writing to a verkle trie, I think), is there a risk that we are putting lots of work on nodes to produce witnesses on demand for stateless clients that want them. Would we be better off telling the miner that they are required to do that work and then distributing the witness they produce once and for all?

**pipermerriam** 14:17
POS should largely remove the "race" that has long been a burden of POW, so a few hundred ms extra to generate and produce a witness seems like it wouldn't have a significant effect on block proposers profits in the POS world.

**pipermerriam** 14:19
That said, it isn't clear to me whether we need block proposers/producers to generate and disseminate witnesses.  I say this under the presumption that the block header has a canonical access list which would allow for the witness to be independently produced and gossiped.  This flexibility may be beneficial/nice

**pipermerriam** 14:23
I believe that you are correct though in the assertion that a node which receives a block with a bundled witness *should* in most cases be able to validate the block faster than reading from disk, but I think the benefits to the block producer are potentially only present in the POW context since that is the only context where the "race" is important (to avoid being uncled)

**sky.cactus** 15:30
<@364458974906548225> I'll moderately argue the thing you wanted to know if anyone was going to argue.  😄

**sky.cactus** 15:31
My concern is that if we add access lists now, but then later realize that we need to change it, then it will be harder to change it later.

**sky.cactus** 15:31
Because of the difficulty of changing the tires on the bus while it is driving down the highway, I prefer to not add new hubcaps until we are confident they are the hubcaps we will actually use long term.  🚌

**pipermerriam** 15:31
As in... change their format?  The idea behind access lists is that they are independent of what a proof/witness looks like

**sky.cactus** 15:32
I'm concerned that once proof/witness stuff is done we'll realize that this particular incarnation of access lists ended up being incompatible in some way or otherwise "useless".

**g11tech** 15:34
the proposal is for `AccessListRoot` is to have a `URN` like parsable structure, which is upgradable imho

**g11tech** 15:35
`AccessListRoot := "urn:sha256:json:0x${ SHA256( access_list.toJSONString('utf8') ).toHexString() }"`

**pipermerriam** 15:35
ah, I'm reasonably confident that they are demonstrably useful now.  My case would be something like:

we currently have `wit/0` which only exposes the simplest and very grief-able API of a list of node-hashes.  That's used for beam sync acceleration.

we intentionally didn't do anything more complex because node hashes was easy and anything more complex was equally griefable.

with a `header.access_list`, we could improve `wit/1` to include the access list, which would remove the griefing vector, and still provide the same level of beam sync speed up.

**g11tech** 15:35
like this is sample construction

**sky.cactus** 15:35
Adding a block header field doesn't bother me, but the problem with Ethereum client dev is that you can never *delete* code.  So even though we can create a new format later, we always will have to support the initial format.

**g11tech** 15:35
tells, serialization is json and root construction is sha256

**pipermerriam** 15:36
<@!792822129019584562> we probably want to avoid specifics about what it looks like because they will end up leading to bike-shedding over whether we should sha256/keccak, or whether json is good, or whether .....

**sky.cactus** 15:36
Heh, I can avoid that for this evening and stay on topic.  😉

**g11tech** 15:36
yea, idea is that there is an upgradable path of the root construction

**g11tech** 15:37
which can specifiy access list generation

**g11tech** 15:37
methodology

**pipermerriam** 15:37
<@!301186049323958275> do you have push back on my "this is objectively useful because..." use case?

**sky.cactus** 15:37
So I think what I would want to be convinced of (and maybe this is easy for you as I have been too busy to follow witness discussion lately so the answer may already exist) is that access lists of the kind being proposed are useful today and will enable some useful feature that will benefit end users immediately.

**sky.cactus** 15:38
Not specifically, though I would like to better understand the end-user benefit this enables.

**g11tech** 15:39
*cache warmup* seems off the boot benefit especially when the state is huge

**sky.cactus** 15:39
Is it just to close a griefing vector against beam sync, and we want beam sync to remain usable?

**g11tech** 15:39
for validating/sibling miners

**sky.cactus** 15:39
Well, currently there are no functional light clients I don't think?  Is that because we don't have access lists (at least in part) or after adding this will we still not have functional light clients?

**pipermerriam** 15:40
I won't be able to convince you in this chat, but the hill I'm currently willing to die on is having functional light clients, and this is a piece of that puzzle.

**pipermerriam** 15:40
https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md

**g11tech** 15:41
access list is a step in that direction, i think, bundling witnesses as far as my impression is, not a "light" job for a full node

**pipermerriam** 15:41
this will be necessary at the point where we have formal support for stateless block execution in the protocol, I can only predict (with reasonable confidence) that this is the actual mechanism that we need for that functionality.

**sky.cactus** 15:42
I also very much want functional light clients, and this being a prerequisite for that definitely is a strong argument.  Is it your belief that functional light clients are sufficiently solved that at this point we just need to add some specific key features to the chain along with some elbow grease and we'll have them?

**sky.cactus** 15:42
I guess what I'm really asking is: are we still in the research phase for light clients, or are we now past that and in the development phase?

**g11tech** 15:43
I think stateroot, plus access list to inspect the state changes should enable thee light client dev

**sky.cactus** 15:43
If we are still in the research phase then I think we should be careful about adding features to mainnet that may not end up necessary once research is done because adding stuff to mainnet is soooo complicated.  If we are in the development phase and this is just the first step, then I'm much more on board.

**pipermerriam** 15:44
We are building them.  My team is building https://github.com/carver/trin/ and status is building an independent implementation.

**sky.cactus** 15:45
I have been here long enough to trust your judgement and honesty on the current progress of light clients, so if you say that we are "ready to start building them" and not "still figuring them out" then I'm on board.  👍

**sky.cactus** 15:46
(I very much wish I had time to validate this personally, but sadly my time is very limited these days and I would rather spend it validating the work of people I have less confidence in)

**pipermerriam** 15:46
cool, I'm gonna go leave a few notes on the discussion thread that outline some of the things that I know we need to validate or at least fully understand before we actually put this on mainnet

**axic3354** 16:20
The goal of trin seems to be this transparent proxy which predominantly uses the "new state network" but falls back to an upstream RPC for missing data. Once the new state network is validated and established as a working solution, do you expect that a) existing clients would just implement it, b) new specific clients (like trin) would act as gateways, c) every light client still works like trin (i.e. has an upstream connection); d) something else?

**axic3354** 16:24
By a) I meant that existing clients would implement participation in the network to supply data. Light clients just want to use the new network.

**pipermerriam** 16:24
The upstream RPC fallback is just a way that we can ship something usable today and provide incremental improvements as the portal network components are built out.  Otherwise, we will have something that isn't actually functionally usable until the full network has been implemented, which poses a "chicken/egg" problem since the network needs a critical mass of users to be able to house the necessary data.  So the upstream RPC fallback is just a mechanism through which we can allow early users to help build out the network while still providing them with a fully functional JSON-RPC provider.

**axic3354** 16:26
Maybe a better question, ideally in the future, would we have two kinds of "light clients":
1) "light client gateways" like trin which connect both to portalnet and eth
2) light clients which only connect to portalnet

Or would being a light client mean option 1) ?

**pipermerriam** 16:26
option 2.  Trin will not be connecting to the `eth` network (or any DevP2P networks)

**axic3354** 16:27
If it is not connecting to `eth` neither uses an RPC, how does new state data gets into portalnet?

**pipermerriam** 16:28
We are building out a separate mode of operation (that might be bundled within `trin` but likely won't be commonly used) which would be configured to connect to a specially modified Eth1 client (currently nethermind) which pulls data from that client and pushes it into the portal networks.

**axic3354** 16:28
Ok, so we would have gateways and light clients? 🙂

**pipermerriam** 16:28
we call these "bridge nodes"

**axic3354** 16:30
What you call a "bridge node" I called a gateway, but same thing.

**pipermerriam** 16:30
Ok, maybe the point is that the portal network is oblivious to the existence of the bridge nodes.  They just look like normal portal clients, but somehow that magically materialize new state data, blocks, etc into the network.

**pipermerriam** 16:31
"gateway" = "bridge" 👍

**axic3354** 16:32
Yeah, sure. So for whoever is relying solely on portalnet, they would need a hardcoded truth (i.e. blockhash) for at least one block and then be able to traverse and verify the correctness of the network?

**pipermerriam** 16:33
No, they should be able to do what clients currently do if they really want to, and sync the header chain from genesis.  It would just be quite time consuming and I expect most clients will checkpoint **or** do something like checking that a few centralized sources all agree on a recent block header.

**axic3354** 16:34
Then the only point it serves is an alternate path for acquiring data?

**g11tech** 16:34
but POS weak subjectivity already would impose this condition post merge

**pipermerriam** 16:35
Not at all.  The networks are fundamentally designed to allow participants to contribute back to the network at any level they chose (something that cannot be done in the current DevP2P ETH or LES networks).  This includes state storage, history storage, canonical indices for block number and tx_hash storage, and tx gossip, all of which are what make eth1 clients heavy.

**pipermerriam** 16:36
Yes, post merge, they would be subject to the same POS weak subjectivity effects as full nodes and would need to learn about a recent point in the chain history via some out-of-band mechanism.

**g11tech** 16:57
this decoupling with remove the load off proposers, and enable specialised `gateways` to comein and enrich the network


### 2021-06-22

**sandra_johnson** 05:37
Hey everyone, I am interested to know what you would consider to be a low, medium or high uncle rate.  E.g. low: <= 5%; medium - up to 10% and high - above 10%, or 15%?


### 2021-07-02

**r.alxz** 21:25
does anyone by any chance have an IP for a nethermind node running eth and wit/0? doesn't matter which chain, just trying to connect and exchange some messages. i read that nethermind nodes have wit/0 enabled by default, but so far connecting to peers over dpt i haven't been able to come across one, not sure if it may be my code


### 2021-07-03

**sky.cactus** 09:27
You may have better luck asking over in the Nethermind Discord server: <https://discord.gg/WeXbF7mVYp>

**sky.cactus** 09:28
Not sure if you'll find an answer immediately due to being the weekend, but hopefully someone can help ou.t


### 2021-07-04

**r.alxz** 06:26
thanks, I'll do that! yeah no rush for this weekend 🙂


### 2021-10-09

**roshanroshan** 13:14
hey, are we at a stage where I can generate transaction witnesses and run the tx on some state?  If not, would appreciate pointers on the current status and what's needed to get to this state.

A canonical example of what I'm trying to accomplish is to implement `eth_call` on light clients. From my understanding of the witness mechanism, this should be possible to do - I have state merkle root, the tx supplies the state, I verify the witness and then simulate the call. Is this possible to do today by gluing some witness related libraries together?


### 2021-10-20

**trent_vanepps** 18:14
https://consensys.net/blog/research-development/building-a-stateless-ethereum-model


### 2021-11-20

**jolenedu** 19:47
Hi everyone, I wrote this review on current witness implementations (Merkle and meta) to help me with the stuff I’m doing for CDAP - https://hackmd.io/@jldunne/Hkl39vHOF  Any comments or feedback would be much appreciated 🙂


### 2021-12-09

**pipermerriam** 16:48
Taking a look at https://github.com/jldunne/py-witness/blob/main/src/witness.py what I'm seeing is aggregation of the individual tx level access lists into a single block level access list.  I'm curious if you have any intention of actually trying to generate access lists at the block level? or what the actually intended use case is otherwise since the access lists that `py-witness` generates are not actually going to included all of the accounts/state accessed in that block.

**jolenedu** 18:02
So I’m working off this EIP https://eips.ethereum.org/EIPS/eip-3584 which describes the block access list as a collation of the EIP-2930 transaction level access lists. I’m trying to answer some outstanding questions about whether a block access list constructed like this is sufficient to validate the different iterations of witnesses against

**jolenedu** 18:02
Note that I haven’t written the code to generate the block witnesses in there yet, which might be what you mean? If so then yes, I am planning to use the block data to get all the account and state info from storage, figure out which bits are relevant to the access list above and then compare them

**jolenedu** 18:02
If it works then it would be evidence that including these block access lists (the collated ones) in the header could be useful beyond the short term (which I understand was the concern with that EIP), and that the proposed structure is flexible enough to accommodate the different witnesses and transaction-level lists that are planned

**jolenedu** 18:03
I was also thinking that the block witness generation piece in particular may be useful to folks doing `wit/0` related testing, as there seems to be a few requests in this channel for witness generation tools to verify implementations. But as I said, that’s still to be written 🙂

**pipermerriam** 21:55
I know that for my intended use cases for witnesses, the meta-witness is "potentially" useful, but less so than something that actually exports the full set of trie/witness data needed for execution of a block.  To the best of my knowledge, all of the implementations thus far require monitoring trie access to aggregate which trie nodes were touched.  This is contrast to what I think would be more ideal which would be something that was able to only monitor what accounts/storage-slots are accessed and then to reach into the trie and pull all the relevant trie data.  I'll refer to these as "observing" vs "deriving".  The problem with the "observing" approach is that it requires a fully wired up EVM + storage engine and to do full block execution within that engine.  The "deriving" approach decouples things a bit, allowing a verkle/hexary-merkle agnostic approach to access list generation, and then a second decoupled stage that takes the access list and constructs the witness.

The complexity that arises in the "derivation" approach has to do with nuances of how the hexary patricia trie works.  cc <@!425615769280315392> who is the one who originally identified this complexity.  What happens when you naively try to convert and access list into a witness is that you end up with a few trie nodes which are actually required but aren't actually on any of the merkle paths that lead to the accessed data.  They are ?sibling extension nodes? which end up being needed for computing the post state-root because of small trie-reorganizations that can occur during inserts or deletions.  I don't think anyone has spent any real time trying to come up with a way to determine which of these pieces of trie data are needed as the problem has been solved indirectly by directly monitoring the trie itself during execution and seeing what gets accessed.


### 2022-02-02

**Deleted User** 07:56
<@&595685821026271242>

**unleashtheheesh** 08:02
Bruh

**egodigitus** 08:02
Fuck you

**alby80** 08:03
Ban <@456226577798135808>  please

**mr_anderson37** 08:03
Why do I get notifications when you tag mod

**oneof9** 08:03
Some dead beat

**mr_anderson37** 08:03
Am I mod lmao

**unleashtheheesh** 08:03
You making a lot of enemies here

**Deleted User** 08:03
Terrified

**hooftly** 08:03
Why yall busting on waltz when th discord server should be configured to only ping mods?

**franklivid** 08:03
whats ur fking problem stop doing it

**mr_anderson37** 08:03
Maybe we are all mods

**kuzikov** 08:03
what the hell is going on here?

**sazuka_31** 08:03
You f* son of a bitch <@456226577798135808>

**oneof9** 08:03
He's spamming either way

**oneof9** 08:04
Get a life

**sazuka_31** 08:04
Why can‘t i mute this shit guy

**srisht** 08:04
He has made us spam

**tenntoker** 08:04
<@456226577798135808> get a life son please we are trying to work

**hooftly** 08:04
Because the role is misconfigured

**nirbhikjangid** 08:04
What’s wrong with Waltz

**Deleted User** 08:04
Then get off DC

**0xmeek** 08:04
Looks like he’s testing mod response times

**sazuka_31** 08:04
Thx bro

**oneof9** 08:05
Haha tap his profile and block

**Deleted User** 08:05
Wtf

**tenntoker** 08:05
True <@533814132672299008>

**oneof9** 08:05
No more moron

**oneof9** 08:05
There always one lol

**Deleted User** 08:06
I was sleeping bro, fuck offf you cocksucker

**Deleted User** 08:07
Then take your happy ass back to sleep

**Deleted User** 08:07
Stuf

**subashsakthivel** 08:07
Poda punda

**Deleted User** 08:09
Hope you all take the “gifted subscription” and lose your boosts 😂

**july03881** 08:10
This is not a big thing. Be Cool and at peace♡♡♡

**subashsakthivel** 08:11
Ok dude off

**ajsutton** 21:56
For the record, the notification you got came from a spam message which tagged `@` everyone. The `@` mod message was to notify the mods about the spam - they did their job and banned the spammer including deleting all their posts.  Sadly discord doesn't reset notifications when a message is deleted so you all just wound up seeing the message to the mods and not the original one that actually caused the notifications.

You can disable mass notifications by right clicking on the server, notifications and checking the option to suppress them.
[attachment: unknown.png]

**galaxybloom.** 21:57
And then everyone gets mad at the guy doing the right thing. 😭


### 2022-02-03

**potuz** 00:23
Wait wait, is there no Discord option to limit who can tag here or everyone? If there is such a thing, I assume from this message that's not implemented? That seems crazy, given that every person that is remotely interested in R&D has a role here, it should have impact zero

**ajsutton** 00:24
I have no idea what options there are in terms of the server restricting users but taking control of your own notifications seems like a really good idea to me.

**potuz** 00:32
Oh I didn't get any notification that's why I'm only finding now that anyone can spam that way


### 2022-04-04

**sky.cactus** 14:39
Article about witnesses in Erigon (thanks <@520564582196969472>): https://medium.com/@mandrigin/kv-witness-8985168537f9

**sky.cactus** 14:42
One caveat from my comments on "we need this for stateless anyway", I realized after saying that that the plan is to switch to verkle tries before stateless, so we probably shouldn't spend too much time of the merklization technique for this since we'll be swapping it, but I think we can at least agree on the structure/enveloping and maybe versioning (to make the switch from merkle to verkle painless).

**sky.cactus** 14:43
Another consideration: For testing/debugging purposes, we don't need validated witnesses.  Just a simple mapping of tree location => data is sufficient (which will reduce the size of the witness potentially significantly).

**mandrigin** 16:40
KV-witness separated data from the commitment, so you can potentially replace it


### 2024-04-26

**rjected** 19:36
Does anyone have concrete numbers on:
* the average verkle block witness size, ie assuming blocks are similar to today's mainnet blocks, and
* benchmarks for how much faster block validation is, if you have the block access list? And another comparison with block validation time, including witness validation


### 2024-12-20

**timbeiko** 17:56
Is this channel still useful to anyone <@122421399213047814> <@301186049323958275> <@755590043632140352> <@340345049063882753> ? 

It feels like we can probably combine it with <#824798757618188339> and/or rename it to #stateless?


### 2024-12-21

**sky.cactus** 04:33
I'm fine with either option.


### 2025-01-06

**timbeiko** 16:05
Ok, will move this one to the graveyard and if <#824798757618188339> doesn't suffice, we can always bring it back or create a new one 🪦

