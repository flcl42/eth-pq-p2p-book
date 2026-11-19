# #address-space-extension

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-07-08

**djrtwo** 19:14
<@!301186049323958275> <@!425279588009246720> <@!415548822983278593> Here you go! Think it makes sense. If there is a working group and a call organized around this effort, that's much stronger signal for a channel than others got...

**ansgar.eth** 19:15
Awesome, thanks <@!291925846556540928>! Let's extend that address space! 😉


### 2021-07-12

**sky.cactus** 13:32
Am I in the right place/time?
> The host has another meeting in progress

**sky.cactus** 13:34
<@415548822983278593>

**axic3354** 13:35
Probably no, we are on the call and you are not

**sky.cactus** 13:35
Have a link?

**sky.cactus** 13:36
Got it.

**sky.cactus** 14:43
<@415548822983278593> What time on Wednesday for the 1 hour call?

**axic3354** 14:45
The usual time (-30 from today)?

**sky.cactus** 14:46
1 hour and 45 minutes ago (+2 days)?

**axic3354** 14:46
Yep

**axic3354** 14:47
We should really move on to schedule meetings based on block time, it is more fun predicting it

**sky.cactus** 15:00
https://notes.ethereum.org/@ipsilon/address-space-extension-exploration
https://notes.ethereum.org/@ipsilon/address-space-extension-issues
https://notes.ethereum.org/@vbuterin/state_expiry_eip


### 2021-07-13

**sky.cactus** 14:30
<@642887713246150666> Where can I find the call recording after this call?  My internet is making it so I cannot even follow along reasonably.  😢

**poojaranjan** 14:33
Will be added to the Stateless playlist (https://www.youtube.com/playlist?list=PL4cwHXAawZxpUwQhkP_Np8eDY6jFCfxs6)

**poojaranjan** 14:34
I will also share the recording right here in this channel for people to refere to.

**sky.cactus** 14:47
Sorry everyone, I was getting about half of all words through and while I could piece some things together, I wasn't able to reasonably follow along.  I'll try to watch the recording before tomorrow's meeting so I'm caught up.

**axic3354** 15:12
I was trying to also document some of these points 1.f), 1.g), and 1.h) but it is not complete yet.

**axic3354** 15:14
<@!243183686562873344> btw also added your point under 1.e) regarding HD derivation paths

**poojaranjan** 15:58
Recording from today's meeting 
https://youtu.be/XTJ7fJ6J7-Y


### 2021-07-14

**sky.cactus** 03:16
<@415548822983278593> The ABI encoder encodes addresses with 32 bytes of space (it does this for everyhting).

**sky.cactus** 03:16
This means `transfer(address,uint256)` actually has two 32 byte parameters.

**sky.cactus** 03:16
However, depending on compiler optimizations (IIUC), it may or may not mask the first parameter down to 20 bytes.

**sky.cactus** 03:17
(listening to the call now, heard you mention that you believed the ABI only took in a 20 byte value which isn't accurate)

**sky.cactus** 03:34
Alice: "I want to send you TOK, what is your address?"
Bob: "0x<64 characters>"
Alice: "That is too long, I'm getting an error."
Bob: "Oh, um... use this one then: 0x<40 characters> (compressed address)."
Alice: "OK, sent you some tokens."
<some time passes>
Alice: "It is Bob's birthday, I want to send him some tokens.  I have his address in my contacts, I'll send tokens to that address."
<Alice sends new token, deployed in long address space, to Bob's compressed address>

**sky.cactus** 03:34
Note: Bob has a contract wallet, not an EOA.

**sky.cactus** 03:34
How does Bob get his new tokens out?

**sky.cactus** 03:35
In the call it sounds like you all were thinking that tooling can just avoid using compressed address, but I don't think tooling can really help with this situation.  If you *ever* need to give your compressed address out to someone for any reason, then it is now in the wild and might be used in the future.

**sky.cactus** 03:39
Man, my connection was like 5 minutes lagged in that call.  😖

**sky.cactus** 03:50
Scenarios we need to make sure we solve:
```
ETH from EOA20 to EOA20
ETH from EOA20 to EOA32
ETH from EOA32 to EOA20
ETH from EOA32 to EOA32
Token20 from EOA20 to EOA20
Token20 from EOA20 to EOA32
Token20 from EOA32 to EOA20
Token20 from EOA32 to EOA32
Token32 from EOA20 to EOA20
Token32 from EOA20 to EOA32
Token32 from EOA32 to EOA20
Token32 from EOA32 to EOA32
ETH from EOA20 to Contract20
ETH from EOA20 to Contract32
ETH from EOA32 to Contract20
ETH from EOA32 to Contract32
Token20 from EOA20 to Contract20
Token20 from EOA20 to Contract32
Token20 from EOA32 to Contract20
Token20 from EOA32 to Contract32
Token32 from EOA20 to Contract20
Token32 from EOA20 to Contract32
Token32 from EOA32 to Contract20
Token32 from EOA32 to Contract32
ETH from Contract20 to EOA20
ETH from Contract20 to EOA32
ETH from Contract32 to EOA20
ETH from Contract32 to EOA32
Token20 from Contract20 to EOA20
Token20 from Contract20 to EOA32
Token20 from Contract32 to EOA20
Token20 from Contract32 to EOA32
Token32 from Contract20 to EOA20
Token32 from Contract20 to EOA32
Token32 from Contract32 to EOA20
Token32 from Contract32 to EOA32
ETH from Contract20 to Contract20
ETH from Contract20 to Contract32
ETH from Contract32 to Contract20
ETH from Contract32 to Contract32
Token20 from Contract20 to Contract20
Token20 from Contract20 to Contract32
Token20 from Contract32 to Contract20
Token20 from Contract32 to Contract32
Token32 from Contract20 to Contract20
Token32 from Contract20 to Contract32
Token32 from Contract32 to Contract20
Token32 from Contract32 to Contract32
```

**sky.cactus** 03:51
I think part of the reason I keep getting stuck/confused is because there are so many permutations and my mind gets stuck solving one and forgets about the others, then by the time I am thinking about the others I have forgotten again about the first one.

**sky.cactus** 03:52
Maybe as a first step we can narrow this list down by things that will "just work no matter what we do" like `Token20 from *20 to *20`.

**sky.cactus** 03:53
Basically try to narrow the list down to only things that don't have immediately obvious solutions that we get for free.  I think ETH and Token32 from *32 to *32 also works, but only if we do contract versioning and disallow old Solidity code deployed to new addresses?  This would be worthy of a note indicating the solution.

**sky.cactus** 03:54
Note: Token32 is a placeholder effectively for "some contract", but I think it is easier to think about tokens because they are so widely used and understood, and it represents probably one of the hardest cases which is one function call interacting with both 20 byte and 32 byte addresses in one call.

**peter.davies** 11:38
<@!301186049323958275> Continuing our conversation from <#700028534114222171>: Having the persona thing to make current ECRECOVER using contracts keep working seems sensible. In the long term having the meaning of ECRECOVER be partly at the whim of `msg.sender` (who has control over whether or not the persona data is included) seems like a recipe for trouble.

**peter.davies** 11:54
I think the solution is we should add a `ECDSAPUBKEY` precompile. Contracts can then implement any version of `ECRECOVER` they want using that and the `SHA3` opcode.

**axic3354** 11:54
I suggested that on one of the meetings, but that is just one version of "ecrecover2".

**axic3354** 11:56
I think what <@!301186049323958275> is concerned about is backwards compatibility with ecrecover in existing contracts (since we can't change it), and for that we discussed some cases which are recoverable, some which could be using some new features (the eth recovery option), but we are unsure whether all cases are addressed.

**sky.cactus** 12:11
I think we have to do the persona thing for backward compatibility.  Since we are doing that anyway, it then brings up the question of whether we *also* need a new ecrecover.

**sky.cactus** 12:12
I think a new ecrecover may be valuable as it would reduce cost I think, but I don't know that it is critical that it launches along with ASE.

**sky.cactus** 12:58
(I'll be a minute late, sorry)

**sky.cactus** 13:58
<@425279588009246720> Can you add notes to 3c what the cons are after this discussion?
Assuming any more were found besides the one that is already tehre.
In fact, I feel like with the realization that storage reads/writes are the most expensive thing, the con in the list may actually not even be a con anymore.

**sky.cactus** 14:20
My assertions currently:
* All solutions for distinguishing between compressed and legacy addresses either breaks counterfactual security (lose too many bits of entropy) or it will be too easy for honest users to accidentally collide (and end up with an unusable address.
* If we cannot distinguish between compressed and legacy addresses, then we run into problems with interoperability between legacy and long addresses.

**axic3354** 14:21
I'll update the doc in ~3hrs, as being blocked into calls right now.

**poojaranjan** 16:26
ASE meeting 5 recording
https://youtu.be/TWsI_XxWRek

**axic3354** 16:54
<@!301186049323958275> my alternate proposal to ASE, which I mentioned on-and-off, is to offer a migration path: a) a contract storage can be copied to a new address with a new code; b) existing code can be replaced.

In both cases the code would be replaced with something which understands long addresses, and is initiated by the contract owner, not by the protocol.

Unfortunately probably this can't be done without protocol support, even though many major projects have a proxy, the proxy itself can't be updated.

**sky.cactus** 16:57
This wouldn't work for any immutable projects would it (projects with no owner/admin)?

**sky.cactus** 16:57
e.g., Uniswap, MakerDAO, Augur, etc.

**axic3354** 16:57
The idea goes back to this (but the specific one there is not feasible): https://discord.com/channels/595666850260713488/739145593762611250/817196650237788170

**axic3354** 16:58
Well those are DAOs so the holders can decide via social consensus, right?

**axic3354** 16:59
But they can certainly just deploy a new contract and manually migrate. The main problem is that nobody is really incentivized to go through this hassle, unless the new space provides substantial benefits, or the legacy space is too much penalized.

**sky.cactus** 16:59
No.  Governance is *extremely* limited in its ability to change things for those protocols.

**sky.cactus** 16:59
Augur has no governance at all.  Uniswap governance can *only* change the fee rate.  Maker governance can tune a bunch of knobs, but cannot replace the core code.

**axic3354** 16:59
I mean they can vote in a governance item stating "deploy contract xyz", but then it is still social consensus for people and tools to use that new address.

**sky.cactus** 17:00
Governance can vote but it has no meaning.  🙂

**axic3354** 17:00
A lot of governance tools just do this exact thing. Vote on something and pray that the keyholders actually execute it 🙂

**sky.cactus** 17:00
The migration strategy is the same as Augur v1 to Augur v2 or Uniswap v1 to Uniswap v2.  Developers deploy a *new project* and then convince people the new project is better than the old one and they should switch to it.

**sky.cactus** 17:01
There is nothing that can be executed in the case of *actually* censorship resistant protocols.

**sky.cactus** 17:01
Augur v1 and Uniswap v1 can still be used today and you cannot stop anyone from doing so.

**axic3354** 17:02
Sure, and in this "migration world", they would just not be able to interact with the new address space (but would be subject to the compressed-address-in-calldata issues).

**sky.cactus** 17:02
Augur v2 and Uniswap v2 are completely new projects that people have *chosen* to use instead of the older project with a similar name.

**sky.cactus** 17:02
Right, so this would be a hard break where we have two different address spaces that cannot interop with each other.

**sky.cactus** 17:02
It is unclear if this is significantly better than just spinning up a new chain though?

**axic3354** 17:03
It is better if there is some form of migration possibility, or if there is some form of built in bridge possibility.

**sky.cactus** 17:03
We wouldn't get all of the benefits of a new chain (clean slate, fix all of the problems, etc.) but we would suffer the downside of lack of interoperability.

**sky.cactus** 17:03
We could build a bridge between chains as well.

**axic3354** 17:03
Though one can argue a bridge likely is subject to the same problems we see with ASE -- maybe not?

**sky.cactus** 17:03
Probably a similar class of problems?  Would need to think it through much more deeply.

**axic3354** 17:04
In any case my plan was to explore the migration path if we hit a roadblock on this current one.

**sky.cactus** 17:04
To be clear to casual readers, I'm not lobbying for a new blockchain here.  Just asserting that it isn't clear that option is *worse* than the currently proposed/viable alternatives.  🙂

**axic3354** 17:07
And by bridge I mean in practice a contract, which is deployed under a legacy address, but is capable (opcode wise) of interacting with new addresses. Likely the capability is determined based on the bytecode (such as an EOF prefix) or a field in the account (i.e. it is created via a special opcode/tx which sets that field),  as opposed to its address.

**axic3354** 17:08
I can sketch this idea out for discussion

**axic3354** 17:53
Is it really this simple?

https://notes.ethereum.org/@axic/B1BUs526u

**axic3354** 21:23
Added transaction validity to it. Can't think about any other pro/con right now?

**axic3354** 21:31
Also tried to clean up some of the other new points and added a few more `Update:` lines explaining what some conclusions.


### 2021-07-15

**sky.cactus** 05:30
Nothing immediately jumps out at me as a major problem.  Though, I'm not sure it is better than a new chain still since there would be essentially no interoperability between old and new, just the ability to bridge.

**sky.cactus** 05:30
And we could construct a new chain that similarly supported that kind of bridging I think.

**sky.cactus** 05:31
Or perhaps a second execution shard (post sharding) that supported similar bridging mechanics (and allows us to have an entirely new EVM instructionset).

**axic3354** 08:45
I think it is not comparable to sharding or a new chain. Bridging those is likely async, but at least way more complex. The "bridge" in the above document is much more lightweight, and more importantly it is sync, which is the model all dapp devs understand.

**axic3354** 08:59
Also I think execution shards is not on the agenda anymore, but rather rollup-ization where the data shards are cheap to use.

**sky.cactus** 08:59
Hmm, you are right that the sync vs async difference is important.

**axic3354** 09:11
The translation map (aka seemless interaction between the two sides) would be preferable, if it were really seemless without problems.

Next the migration would be the nicest from UX perspective as no bridging/proxying is needed, but this seems to be a hard if not infeasible option.

The "bridge" while could be annoying, it seems to be the least complex and risky on a technical level.

**pipermerriam** 15:25
Because I'm sure you need more voices and opinions in this conversation....  🤣 

I'm still catching up on all the material so my fluency with what has been proposed is only maybe 50-70%.  Being able to largely or completely move on from the legacy address at some point seems like a really nice future for us to end up in.  Not clear if this is viable, but if it is.... that would be a big win.  Some version of support for the legacy address space will need to be maintained, some of which can probably be accomplished via pre-compiles.  Maybe this looks like making the legacy address space economically penalized (such as higher gas costs) so that there's a real motivation to migrate the things that *can* be migrated.

**sky.cactus** 15:40
We have debated a bit on actively penalizing people for staying in the legacy space, but it would be a move that presents a potentially slippery slope.

**sky.cactus** 15:41
Historically, we price everything based on economic cost to the network (e.g., gas prices).  It is a pretty big jump to get into pricing things based on "stuff the dev teams want you to stop doing because it adds fuzzy complexity to codebases".

**axic3354** 16:40
There is an implicit penalty in all the proposals (more with state expiry, but some even without it).

With the translation map there is additional gas cost accessing it, plus additional witnessess to provide.

With bridge contracts it is the same, just that those contracts are regular, so no special rules in terms of gas/witnesses for them.

**axic3354** 16:44
With state expiry there would be incentive for users to stay in newer epochs, and that should eventually reduce the number of interactions with the legacy space.

Without state expiry however the incentive may not be there for expanding the new address space, should it remain possible deploying new accounts in the legacy one.


### 2021-07-17

**perama** 05:34
A side question in one of the calls this week was around access list utilisation. 

I pulled out all the mainnet transactions of signature type 1, and had a look. Seems to be ~270k transactions total, accounting for ~5% of all potential gas space. This gist has all the transactions as .csv, a notebook with some simple charts (output stripped for size), and some charts as a comment on the gist

https://gist.github.com/perama-v/b9b8c5595f4ce9e3651b816da32d6841

**perama** 05:34
https://user-images.githubusercontent.com/83961755/126026723-a86c88d1-8fe2-4bec-a3d9-75cdcdfb5d73.png

**perama** 05:39
I also took that sample in the top right of the chart above. It corresponds to a set of transactions with zero gas fee and >100 access list keys.


### 2021-07-20

**axic3354** 17:51
Nice! Hm, they are more used than I thought.

**axic3354** 17:55
This was also published on ethereum magicians (can also leave comments there): https://ethereum-magicians.org/t/address-space-extension-with-bridge-contracts/6660


### 2021-07-21

**axic3354** 13:33
One more benefit of the bridge contract path occurred to me based on the conversation on https://ethereum-magicians.org/t/types-of-resurrection-metadata-in-state-expiry/6607:

With the bridge contracts, ASE is actually fully decoupled from state expiry, as there is no need to consider how state expiry rules affect such contracts, unlike the translation map, which may need/warrant its own state expiry rules.

**axic3354** 13:35
So it can be really introduced in order to provide the benefit of larger collision resistance, and is forward compatible with state expiry.

**sky.cactus** 13:45
When we bring ASE to the core devs, it is probably worth having a very pithy document that explains both options (bridge and translation map) and include the major pros and cons of each (along with perhaps an appendix with minor pros/cons).

**sky.cactus** 13:46
I have found that the more you can distill the tradeoffs to the core devs, the easier it is to get their attention and get them focused on discussing the pieces that matter and not getting distracted by things we have already been over.

**sky.cactus** 13:46
Even if we *don't* go with the bridge, I think it gives a good idea of what a viable alternative might look like so the core devs can appropriately decide which of the two options is "better" overall.

**axic3354** 13:47
Bringing the translation map up seems to be only good for using it as a "what not do" option 🙊

**sky.cactus** 13:47
"Interop between new and old" vs "design simplicity and fewer edge cases".

**sky.cactus** 13:47
That is where you are at with the translation map now?  I'm *close* to that, but not quite.

**sky.cactus** 13:47
Well, I *am* there if we can't fix the problems, but I'm still holding out hope that <@415548822983278593> can fix the problems.  😬

**axic3354** 13:48
To be fair I have not spent time on this topic after pushing out the bridge contract writeup, and up until that point we were not able to solve the many questions raised by the translation map.

**sky.cactus** 13:49
I really dislike the lack of new/old interop, but:
1. We **NEED** longer addresses.
2. The options are translation map, bridge contract, new blockchain/execution shard.

**sky.cactus** 13:49
Given those two assertions, bridge seems better than a new execution environment entirely, and translation map may not be pragmatically possible.

**axic3354** 13:50
The "easy" solutions to the translation hinge on having distinguishable compressed addresses. We were able to find plenty (thousands) of unused 3-byte prefixes, so some kind of a prefix + checksum could work, but that seems to be eating quite a bit into the collision resistance.

**sky.cactus** 13:50
Yeah, I personally don't think that is viable from a security standpoint.  Too much entropy loss in a space where we are already short on entropy (one of the driving forces for pushing this change forward).

**sky.cactus** 13:51
And 3 bytes is still (I think) within the realm of users being able to accidentally land on it, so I'm not convinced that 3 bytes is enough (without redoing a _lot_ of ecosystem tooling to deal with it when creating accounts).

**axic3354** 13:52
Well 3-byte prefix + 2-byte checksum, that is 5-bytes already.

**axic3354** 13:54
Interestingly there is a parallel we can draw with other past changes, where we changed the system in a backwards compatible way in order to save old/existing contracts, only for them to be replaced anyway with never versions, more suiting the needs of the time.

**sky.cactus** 13:54
I'm not in the camp of 100% backward compatibility for all time, and I do think we need a way to ditch some technical debt (like this) eventually.

**sky.cactus** 13:55
But I don't think all core devs agree on how much backward compatibility we actually should have.

**axic3354** 13:55
So perhaps something similar could happen, where we go all the way of providing this complex translation map system to make it "easy" for everyone, only to learn that due to (maybe currently unforeseen benefits/reasons) people will migrate to the new system anyway.

**axic3354** 13:57
Of course I am a bit biased with the bridge contract idea, so looking for more feedback in the coming weeks 🙂

**peter.davies** 14:03
5 bytes of entropy loss is 2^60 hashes required to find a collision. The bitcoin network does that many hashes every 11.5 milliseconds. Chopping 5 bytes off the address length turns collisions from a theoretical attack vector to one that actual one.

**sky.cactus** 14:04
What would be the cost to do 2^60 hashes on a cloud provider?

**sky.cactus** 14:04
Like what is the rough estimate cost I wonder if compromising that "right now" without any complex hardware aquisition/setup.

**sky.cactus** 14:05
Just spinning up some commodity cloud hardware and crunching numbers for a day.

**axic3354** 14:39
[attachment: Screenshot_2021-07-21_at_15.39.45.png]

**axic3354** 14:40
For a quick comparison table, do you have better metrics? Does it makes sense separating complexity vs risk? i.e. complexity = how hard is it to implement, risk = how likely it is we missed something and it can be broken

**axic3354** 14:41
(Also missing the prefix option)

**axic3354** 14:41
So perhaps collision risk is another good metric for the table.

**axic3354** 14:45
[attachment: Screenshot_2021-07-21_at_15.45.17.png]

**sky.cactus** 15:39
What is Contract Migration?

**axic3354** 15:44
> The idea here is that the code of existing contracts could be upgraded with a new one, which is capable of understanding long addresses. The means of upgrade is yet to be determined.

Or some kind of storage cloning facility.

**sky.cactus** 15:45
Oh, is that actually viable?

**sky.cactus** 15:45
I feel like for any plan in the list we should have an *idea* of how to implement it.

**sky.cactus** 15:46
I thought that one isn't realistic to do generally?

**axic3354** 15:52
Don't think it is viable but good for comparison completeness?

**axic3354** 16:58
I do have an idea, i.e. allow the creator to replace code. It is not a good idea though 😅

**sky.cactus** 18:10
If we do include it and things like it, maybe include a column for "has unsolved problems" or something?

**sky.cactus** 18:11
To make it clear that we don't actually know how to solve this problem, but it is something we thought about and couldn't figure out.

**timbeiko** 20:39
Huge +1 for this. I've been trying to follow the ASE stuff and with London + The Merge going on, it's been hard (and I don't even write code!!), so the simpler the better 🙂

**timbeiko** 20:39
This was super good in a similar vein: https://ethereum-magicians.org/t/types-of-resurrection-metadata-in-state-expiry/6607

**axic3354** 21:27
We planned such a document when we started the calls, but it was more fuzzy back then what the content will be, wether new ideas come up, etc. You can see the comparison chart a few messages above, that is from the  WIP document.

**timbeiko** 22:13
Ok yeah, I think that's very useful 🙂


### 2021-08-03

**norswap** 00:24
Hey everyone! I've caught up on the ASE writings. Have still to dive into the meetings.
One thing I'm curious about is that I see a lot of bearishness on  the PWA-ASE scheme.
What are the big issues that would justify completely giving up on the scheme?

The only thing that strikes me as truly problematic is ECRECOVER, since its uses in legacy contract would need some kind of context to know the epoch of the address to recover. This is not tractable in general - for instance consider a legacy contract that stores token balances per address and also stores signatures from these addresses. It's impossible to have a context that causes ECRECOVER to return the right compressed address (or even the right long address) for signatures made with long adresses in different epochs. Does that seem like a correct characterization?

**peter.davies** 10:25
I've written a sketch of how I think the PWA-ASE could work focusing on the loss of funds issue. I think I've shown that we can prevent loss of funds by rules that tooling can follow in practice and that mitigations can make recovery possible in many cases where funds are lost.

**peter.davies** 10:25
https://hackmd.io/@yokPKswWQlu93Y10pQBj2Q/By5FXqLkt

**peter.davies** 10:27
I realize that placing such a "do this or potentially lose funds" requirement on users isn't great (even if tooling can enforce it). But I don't see a better alternative that makes legacy and long address contracts capable of interaction.

**norswap** 12:57
This is great!
One question: I'm not sure why "If the recipient is a legacy address or the thing being sent is a legacy ERC20, loss is impossible."
If the recipient is a legacy address I understand, but if a legacy ERC20 is being sent, that I do not.
Would the legacy ERC20 contract not just associated token ownership to the `chuck_contract_compressed` which Chuck can steal because he has an EOA of that address too?

**peter.davies** 13:11
There are two types of problems and I don't think I was very clear at distinguishing them:
a) You violate The Edict sending and send something to the contract that has a collision and Chuck steals your funds.
b) You violate The Edict and you funds end up in long address land at `encode(compress(long_address))` and you can't get them back.

**peter.davies** 13:11
I (and most other people) aren't very worried about a), because Chuck has to spend billions of dollars to generate the collision and then cross his fingers and hope you screw up. The attack isn't even viable unless Chuck targets the richest whales anyway.

**peter.davies** 13:15
By contrast b) is an extreme headache (It's why everyone is bearish on PWA-ASE). The statement "If the recipient is a legacy address or the thing being sent is a legacy ERC20, loss is impossible." only applies to b). Its not a problem for legacy ERC20s because they only know about `compress(long_address)` and not about the difference between `encode(compress(long_address))` and `long_address`.

**norswap** 13:15
I understand! Scenario (b) wasn't really clear to me indeed.

**norswap** 13:18
Isn't that fixable by treating `encode(compress(long_address)) == long_adress` in long address land?
it doesn't jeopardize security on the condition that we reject signatures for address `compress(long_address)` when it is a key in the translation map

**peter.davies** 13:24
Works for ETH not for ERC20s. Say the following happens:
1. I send 2 WDOGE to `encode(compress(long_address))` before adding it to the translation map.
2. I add `long_address` the translation map.
3. I send 2 WDOGE to `long_address`.
Now I have WDOGE at two different locations. Unless you want the ERC20 to do a extra `SLOAD` (which are expensive) and use custom logic everytime someone sends tokens, there is no way for it to know about the other tokens.

**peter.davies** 13:25
There is a `recover_edict_violation()` function in the document that allows manual recovery of such situations.

**peter.davies** 13:27
The problem being that we can't force ERC20s to include `recover_edict_violation()` and some current tokens don't even implement ERC20 correctly today.

**norswap** 13:34
Makes sense also. Would be nice to be able to require address normalization when addresses enter the system. But the format for arguments is not specified (it's just calldata as far as I understand) so it's not generalizable.

**norswap** 13:38
Have you also thought about the similar issue for the legacy address associated with a long address (i.e. its last 20 bytes)?
Looks like there is a much better UX fix there, which is to never ever show that address (which is pointless, unlike the compressed address which shows up in transaction etc).

**potuz** 18:06
<@243183686562873344> I just skimmed the documents and didn't see anything about this. Are there numbers to how much storage will be required to even have something like a translation table?

**chfast** 19:17
In the "main" doc: https://notes.ethereum.org/@ipsilon/address-space-extension-exploration#Size-of-translation-map-concern

**potuz** 19:19
thanks a lot, that's a fairly optimistic assumption there

**potuz** 19:20
and a very large hot dbase to do lookups.

**potuz** 19:21
Can I ask why is there a general consensus that existing contracts should support large addresses?

**chfast** 19:25
I can't tell. It is baseline estimate to have magnitude of the size. We don't send a lot of time tuning the estimate.  Only new (long) addresses are going to be translated, so this goes with the address usage grow rate, now how much is currently being used (legacy addresses are not being translated).

**potuz** 19:27
I understand, but the chain has been growing exponentially in terms of active addresses so a fair guess would be larger than current growth for the next 2 years. Either way, already a 1GB table is somewhat prohibitive I suppose

**chfast** 19:31
If you can propose better estimate what would be useful. 

Besides, 1GB does not sound bad if priced the same or higher than contract storage.

**chfast** 19:33
But this issue (and other issues with translation map) has been noticed. That's why <@!425279588009246720> and others are exploring alternatives like Bridge Contracts: https://ethereum-magicians.org/t/address-space-extension-with-bridge-contracts/6660.

**chfast** 19:39
Address Space Extension specification draft
https://notes.ethereum.org/@ipsilon/address-space-extension-exploration

**chfast** 19:40
<@!301186049323958275> can we update pinned messages to maybe have single message with short description per published document? Possibly linked with the main author?

**sky.cactus** 19:45
If you want to draft something up I don't mind.  Alternatively, if you write up a nice message just ask one of the Discord admins to pin yours and delete mine (which I'm 100% on board with).

**potuz** 20:17
So I just did an exponential fitting on the data from july 2018 from here: 
https://etherscan.io/chart/address
And got `1.4312220437556 * 10^-8` for the exponent (unix time  as the x axis) and R^2 of 0.9974 which should be fitting (although already is wrong by 30M today). In any case what matters is the exponent and not the actual equation, but believing  equation, we should have  by 2023/08/01 this many accounts
```
>>> import math
>>> 0.014785589084287*math.exp(0.000000014312220437556*1691091020)
479936890.50813836
```
Which is an increase (assuming the same fitting instead of taking real number today) of  285 816 002 accounts. It's a stupid estimation without any real basis. But is a bit larger of an increase than the expected 150M in that file.

**potuz** 20:18
ohhh actually this was my first gut feeling when I read the issue, I'll take a look at the pinned messages here when I get some time tonight.

**norswap** 22:28
unless I'm mistaken, the estimation in the document is a 9GB translation map size in two years, not 1GB

**norswap** 22:30
*2 if we assume the exponential curve fitting you did ends up closer to the real number of accounts

**norswap** 22:32
I think the real question is how much space does the scheme save and how much of a multiple that is relative to the space required for the translation table

**norswap** 22:33
might be interesting to see what the numbers would have been if address extension had been introduced two years ago
although that might be unrepresentative given both high growth + the big push in DeFi only happening a year ago

**potuz** 22:55
Yep I misread that number, that exponential fitting points to 18GB

**potuz** 23:04
What I would like to know is how much of an incentive do we really have to have old contracts interacting with long addresses. Given that simple transactions from short addresses to long addresses require much less of machinery with the advantage that you lose less entropy on the large addresses, I would have expected that during the transition period old contracts would continue behaving as they do and people will just transfer from short accounts to long accounts until the contracts are upgraded.


### 2021-08-04

**norswap** 00:12
The potential issue is the incentive to migrate to long addresses. People don't want to make long addresses because contracts are not compatible. Because people don't have long addresses, project are in no hurry to upgrade.

Only the extra cost of state resurrection could convince people to migrate. But in the proposed scheme this only kicks in after two years IIRC. At which point creating new state becomes costly because a proof of absence needs to be provided. But anyway my best guess is that by then most project will have upgraded - but the point is that it may take a while until long addresses see pervasive adoption.

Consider also for instance that Uniswap v2 & v3 can't be upgraded (you'd need uniswap v4).

**norswap** 00:14
It's possible to interact with old projects by roundtripping funds to a legacy address, but it's inconvenient & expensive.

**norswap** 00:15
(To be clear, I'm not particularly for/against the translation map. Avoiding it might be the better long term solution.)

**potuz** 10:01
Assuming that
transfers short --> long  are possible and 
Long address contracts can interact with short addresses. It does seem like the main issue would be the incentive to migrate, but for contract writers is already there since their contracts can only save gas and interact with long addresses if they do. Short addresses can be deprecated after some period. I don't think round tripping would be an issue since there shouldn't be transfers long --> short. There may be convoluted ways of keeping earnings associated to short addresses by using a long contract interacting with those addresses, but to effectively withdrawing to an EOA would only be possible to a long address

**norswap** 13:18
> for contract writers is already there since their contracts can only save gas and interact with long addresses if they do
- they save gas in two years
- you start from a point where nobody has a long address, and nobody wants to have one because they can't interact with any contract
Also, deploying a contract costs money and you need to make user migrates.
It's clearly something projects want to avoid because you fragment your userbase for a least some amount of time.

> there shouldn't be transfers long --> short
If you don't add those (talking about simple transfers, not contract calls), it becomes even more unattractive for users to migrate to long addresses. You're essentially creating a new separate blockchain that legacy users have to migrate to. Imho that's unrealistic.

**potuz** 14:42
> If you don't add those (talking about simple transfers, not contract calls), it becomes even more unattractive for users to migrate to long addresses. You're essentially creating a new separate blockchain that legacy users have to migrate to. Imho that's unrealistic.
With this I agree, but adding the long addresses without the benefit of the added security and with all the hassles and extra bloat of either a translation table or complicated logic and bug-prone traps like the Edict that coders will surely fail to obey from time to time, and without any reasonable timeframe to deprecate short addresses, seems like it's more harmful to the network that just staying the way we are or simply forking and hoping most validators move to the new system.

**norswap** 14:45
Why would you miss on added security if you do this?

Correct me if I'm wrong but the tradeoff is either:
- translation map, then users can start using long addresses immediately, but storage requirements + some gotchas
- bridge contracts, which doesn't have as many problems, but it will take a long time for everyone to migrate

**norswap** 14:45
(in both case you'd preserve the security benefits of using a long address)

**potuz** 14:50
I thought all methods of allowing mappings from long to short addresses would require bits to encode the image of the short address space in the large address space. Depending on how much collision are you willing to accept the more bits you need. Those are lost bits compared to a "pure 32 bytes" address space

**norswap** 14:53
No that's not how it works.
Current proposal does put bytes in the address (version, epoch for state expiry, potentially shard ID), but these do not "encode the image" (which is simply computed via some hashing scheme).
You could have a long -> short scheme without the extra stuffed data that would be a pure 32 bytes.
But anyway, these are only like 5 bytes, so 27 bytes are much better than 20 bytes already.

**peter.davies** 14:57
If we had the ability to partition the current 20 byte address and carve out a silo for pointers to long addresses we could do away with The Edict. The problem is that there is no unoccupied space because addresses are just random hashes and if we try something clever to fix that the entropy reduces enough that the collision attack goes from "thing that people who would probably be better off 51% attacking Bitcoin can do" to "thing guy with large GPU farm can do".

**potuz** 15:07
The fact that compress exists as a projection is putting some bits away to encode the image.  Or at least any way I can imagine does this. I think I should see an explicit implementation of a protection

**peter.davies** 15:08
We currently have 3 choices:
1. Do nothing and suffer the technical debt of 160 bit addresses for ever (this is considered unacceptable).
2. Have a translation map compatibility layer between long and short addresses and suffer The Edict and related compatibility unpleasantness.
3. Go with Bridge Contracts and basically partition Ethereum into two spaces that can't talk to each other as effectively as we would like.
All of these options are terrible, but it isn't clear that there are any better ones.

**norswap** 15:10
I might be misunderstanding what you mean by "putting some bits away to encode the image".
Anyhow, check here https://notes.ethereum.org/@ipsilon/address-space-extension-exploration
```python
# This helper compresses a LongAddress
def compress(address: LongAddress) -> ShortAddress:
    return keccak256(keccak256(DOMAIN + address))[12:]
```

**potuz** 15:12
Ok that's just hashing and allowing any collision.

**potuz** 15:13
That's an extreme of the above

**norswap** 15:14
say you don't stuff data, this gives you the full 128 bit collision resistance

**norswap** 15:16
because if you find a collision such that  `compress(long_address) == found_legacy_address`  (80 bit collision resistance), that will be useless — the client will check if `found_legacy_address`  is a compressed address by looking in the translation map, and when it finds it is, will reject the signature

**potuz** 15:22
So, correct me if this is not an abstraction of the problem you want to solve. We have a small set of addresses, say s, and a large set of addresses, say S.
1. We can find an injection s --> S.
The next step is a little stronger, but let's assume we can find a section of that injection (the "compress")
2. S --> s (so that the composition s --> S --> s is the identity). 
3. We have contracts that take elements of s as imputs and do stuff. Their consequences alter the status of some elements in the set s (say account balances).  We do not need to do anything to allow these contracts to continue taking inputs from s and alter the elements of S that are in the image of the injection s-->S since indeed we can treat s as a proper subset of S. 
4. Now we will have new contracts that take elements from S as inputs and alter the status of elements from S. These contracts can alter the status of elements from s without trouble, since s \subset S. 

The only problem is when we want to have 
5. The old contracts that could only take as inputs elements from s, we would want them to somehow take as inputs arbitrary elements from S. 
This is the only place were the projection S --> s actually plays any role. 

Is this correct?

**potuz** 15:23
if that's the case, I don't understand why not just simply get rid of the requirement of having 5. Users with new addresses from S can simply transfer in S address space to an address in the image of s, and continue interacting with the contract. And developers do not need to do absolutely anything to upgrade their contracts since the EVM should treat all addresses as in S, and do transparent translation s--->S

**potuz** 15:24
So I see why contracts that already exist will continue living in s address space, but every new contract will be in S, and I don't see any problem with this. The network will eventually upgrade entirely. Or people still play with cats?

**potuz** 15:25
So I'd say to get rid of the section 2 and entirely of the requirement 5. But it seems that consensus is not to do this

**norswap** 15:29
This might be a bit too abstract for me. And I think it might miss some important practical details.
But anyway, I'm already struggling here:
> 1. We can find an injection s --> S.
> The next step is a little stronger, but let's assume we can find a section of that injection (the "compress")
> 2. S --> s (so that the composition s --> S --> s is the identity). 
Since `S 🡢 s`  (compress) is a hash function, aren't you essentially asserting in (1) that you can invert the hash function?

**norswap** 15:34
> Users with new addresses from S can simply transfer in S address space to an address in the image of s, and continue interacting with the contract. And developers do not need to do absolutely anything to upgrade their contracts since the EVM should treat all addresses as in S, and do transparent translation s--->S
So `s`  are 20-byte addresses
and `S`  are 32-byte addresses
If developers don't update the contracts, it means we're stuck with 20 byte addresses forever? (or sure you can map them to 32 bytes, but you can still find a 20-bytes collision which is what we're trying to avoid)

**potuz** 15:44
> Since S 🡢 s  (compress) is a hash function, aren't you essentially asserting in (1) that you can invert the hash function?
No, this is just the statement `compress(encode(legacy_address)) == legacy_address` in <@!243183686562873344>' s file
> If developers don't update the contracts, it means we're stuck with 20 byte addresses forever? 
Developers do not need to update anything: all new contracts are on address space S, and contracts are being created all the time. Eventually old contracts will die naturally since newer contracts will be better performing. Just as everything else in technology.

**norswap** 15:50
ok! but note that in that case `S 🡢 s`  is defined to explicitly work differently on elements of `s`  that were mapped to `S`  via `s 🡢 S` 
(`encode` will 0-extend, and `compress`  will 0-strip if the address starting with 12 leading 0 bytes)
(the `compress` in Peter's document is not the same as the one I copied above!)

> Developers do not need to update anything: all new contracts are on address space S, and contracts are being created all the time. Eventually old contracts will die naturally since newer contracts will be better performing. Just as everything else in technology.

sure, that's the thinking behind the bridge idea, that we can just afford to wait
(you do need the bridge contracts though, otherwise you'd have no way to migrate your ERC20 tokens to new contracts/long addresses for instance)

**norswap** 15:51
and re-reading your message, yes I think you get things right
it's all about preserving backwards compatibility with existing contracts or not
which is to say it's all about how fast we want people to adopt these new long addresses

**potuz** 15:55
For me it's easier to try to think a problem if I understand the abstract essence of it. And if the above is correct then what worries me is that having a section, although not the same, is close to expressing S as a product s x e for another set e (12 byte addresses) so we may as well simply expressing addresses as pairs of addresses one in s, one in e, and the translation table that Peter is talking about is simply a function s-->e if I'm getting this right

**norswap** 15:58
you mean "section" as "subset", right?

**peter.davies** 15:59
It's a technical math term https://en.wikipedia.org/wiki/Section_(category_theory)

**peter.davies** 16:00
`g` is a section of `f` if `f(g(x)) = x`

**norswap** 16:03
Does it says anything about `f`  and `g` being total?

**norswap** 16:05
because if not you don't have a section here (since if `f` == `encode` and `g` == `compress`, either the property does not hold, or it holds only if you restrict the domain of `compress` to the subset of `S` that is the image of `encode`  (addresses with 12 0 bytes in front)

**peter.davies** 16:05
Suppose you have a set `A` and a set `B` and a function `f: A -> B`, `g` is a section of `f` if for every element of `B` it picks a member `a` of `A` such that `f(a) = b`.

**peter.davies** 16:06
In our context `DECOMPRESS` is a section of `COMPRESS` because it picks a long address (out of a lot of long addresses) for the short address to correspond to.

**norswap** 16:09
okay, that makes sense

**norswap** 16:11
this is still very obscure
like, so what - what's the bad thing that we can do here?

**peter.davies** 16:12
The problem is that `DECOMPRESS` is not well defined. Until you use a legacy address or add a translation, you don't know what `DECOMPRESS` should return. The Edict basically says you promise not to use `COMPRESS(long_address)` until you have added `long_address` to the translation table, causing `DECOMPRESS` to become well defined at `long_address`.

**potuz** 16:16
I'm not saying anything is bad, just trying to understand the problem. For starters it would make things transparent and I suspect simpler from the implementation perspective to have pairs of addresses and a (partially defined) function.

**potuz** 16:17
Indeed, I agree with this. But since you want to support all addresses this statement is just an implementation detail more than a feature

**norswap** 16:20
Hhm, it's hard to understand why if you don't share the explicit reasoning. Clearly we have very different ways of thinking 🙂 (which is cool)
For me, intuitively I have a hard time sharing your intuition because
1. The currently proposed map implementaiton is simplistic already
2. We want to have hashing in there to avoid collision, and splitting in the way you propose seem to make finding some kind of collision more likely? (Sorry if I'm off, but I don't understand the implications fully)

**norswap** 16:20
btw just posted https://ethereum-magicians.org/t/thoughts-on-address-space-extension-ase/6779 with some thoughts on this stuff

**potuz** 16:39
I think by collision you mean having two long addresses that "compress" to the same short address.  The way I'm thinking about this is that a long address is a pair of a short address and a shorter address (of 12 bytes). If you have a short address and want to use it in long address space then just generate a 12 byte key and publish it signed with your 20 byte key. Now that is the only long address that corresponds to that short address. If you generate a long address then automatically you have a short one (the first factor). Everything works just as in your proposal it seems. The edict corresponds to sending the signed 12 byte address before using the pair. Is that right <@243183686562873344> ?

**potuz** 16:42
Implementing it like this anyone with a short address will want to add a long address associated to it so as to protect preemptively from collision and there's no hashing needed in translations

**norswap** 17:04
Are there other benefits to this scheme besides avoiding the hashes?

**norswap** 17:07
Also the edict is the opposite, if you generate a new long address, it's sending the 20 bytes short address before initializing the full 32 byte address.

**potuz** 17:08
That's equivalent

**norswap** 17:08
And also, you can't "generate a 12 byte key" to add to you 20 bytes key. These 12 bytes must absolutely be the 12 bytes that precede the last 20 in your public key.

**potuz** 17:08
Why?

**potuz** 17:08
This I didn't understand

**potuz** 17:09
I'm not talking implementation again, I want to understand the underlying problem. And when you say 32 bytes y read 20 x 12

**potuz** 17:09
And don't see any difference

**norswap** 17:12
No, one of the two issues that the edict solves is sending funds to the encoded version  of the compressed address before the long/compressed pair has been added to the translation map.

So if your compressed addressed is 0x.....123, accidentally sending funds to 0x000000....123.
If you only have 12 bytes, that's not a valid short address, you can't do anything useful with that.
(whereas the 20 bytes compressed address, you could use as a parameter for an legacy ERC20 transfer for instance... but if that ERC20 contract is extended-mode and not legacy, suddenly you've lost your funds)

**potuz** 17:14
And how is that different than sending the 12 bytes corresponding to the 20 bytes short address? I'm not understanding anything it seems

**potuz** 17:16
You are assuming a scheme where 20 bytes are zero extended

**potuz** 17:16
I'm not

**potuz** 17:17
I'm saying: a long address by definition is a pair, of an address of 12 and another of 20

**norswap** 17:17
Because of the collision issue. The base assumption is "it's possible to find two private keys that control the same 20-byte address"

If you just add 12 arbitrary bytes, and you don't change the private key you use to sign your transactions somehow (you still use the private key that generated the 20-byte key), then these 12 bytes don't help you at all. The chain does not know your public key, so it can only verify that last 20 bytes of the recovered public key matches the 20 bytes address.

If the 12 bytes are those that precede the 20 last bytes of the (hash of) the public key however, now, without changing your private key, the chain will verify that the signature matches the full 32 bytes address.

**potuz** 17:17
Perhaps that definition is already wrong but I don't see how

**norswap** 17:18
How would you recover the 20 bytes from the 12 bytes?
Unless you send a signature with it, then it is possible indeed.

**potuz** 17:18
Yes they do: to sign a transaction as a long address you need to sign with the pair 20 + 12

**norswap** 17:18
I have no idea how you came to that conclusion, but that is not what I am assuming.

**potuz** 17:18
To sign in legacy space you need only the 20

**norswap** 17:18
Ok!

**potuz** 17:18
And there's no collision

**potuz** 17:19
Since you posted the 12

**norswap** 17:19
Then I agree, but that counts as "changing your private key" (or equivalently, adding a second private key on top).

**potuz** 17:19
Yes and that's extending to 32

**norswap** 17:20
That's potentially dangerous if you allow NEW long address to sign in legacy space using their short version.

**potuz** 17:20
And you don't recover the 20 from the 12

**norswap** 17:20
The proposed scheme does not have that issue.

**potuz** 17:22
What issue? If you want to have old users of 20 bytes addresses continue to work signing with only 20 bytes signatures, then  that's unavoidable: someone that does revert 20 bytes hash has access to that

**potuz** 17:22
New long addresses will have to crack the 20 bytes still

**potuz** 17:23
I don't see any difference between this approach and the hash approach.

**potuz** 17:24
If there is a difference it means that I conceptually didn't understand the problem which is quite likely

**norswap** 17:26
So when you use the short version of a newly generated long address in legacy space, you can just use the private key of the 20 short version?

**potuz** 17:27
Yes

**norswap** 17:27
There's actually no reason to impose that constraint I think (except perhaps to simplify verifying transactions of legacy addresses)

**potuz** 17:28
This is no constraint if legacy space is supposed to work as it worked before. You cannot have more than those 20 bytes security in that legacy space

**potuz** 17:29
I'm not defending that legacy space should be able to interact with long space, but it seems to me that the hash extension is (almost) equivalent to this

**norswap** 17:29
No, you can. This is because signatures are checked by the client, not by smart contracts.
And the client when it verifies the signature, recovers a public key, from which it derives an address.
That's the key difference.

**potuz** 17:30
I don't understand

**norswap** 17:30
In the proposed scheme, you have `long_address`  and `compressed(long_address)` 
You cannot sign your transactions with `comrpessed(long_address)` , only with `long_address` .

**norswap** 17:30
No matter if the target contract is legacy or extended.

**potuz** 17:31
Suppose you are a legacy address

**potuz** 17:31
Transferring to a legacy contract

**potuz** 17:31
How do you sign

**norswap** 17:32
I'm only talking about NEW long addresses.

**axic3354** 17:32
Left a comment on this regarding bridge contracts and the general problem with the ABI: https://ethereum-magicians.org/t/thoughts-on-address-space-extension-ase/6779/2

**potuz** 17:33
My point is that you cannot distinguish between new addresses interacting with legacy contracts and compress(new address) interacting with legacy contract

**potuz** 17:36
Oh wait I think I understood your comment above

**norswap** 17:36
The client can, when it receives the transaction, it recovers the public key from the transaction.
Possible scenarios (assuming the transaction is cryptographically valid):
- hash(pubkey) ends with known long address 🡢 ok
- hash(pubkey) ends with known legacy address 🡢 ok
- hash(pubkey) ends with compressed(known long address) 🡢 reject

**potuz** 17:36
You meant that the execution client will check the signature of 32

**potuz** 17:37
Yeah ok, that's fair, but it's equally enforceable with the scheme of a pair of keys

**potuz** 17:38
If you sign with pair of known keys, ok
Sign with one legacy, ok
Sign with a legacy that published the 12 pair, reject

**potuz** 17:38
But I agree that this is enforceable at the client level

**norswap** 17:38
Yes, I agree

**potuz** 17:40
Still, although mathematically is not strictly the same as expressing the address space as a product, having compress is just about it, and having as a pair of keys seems easier at least to me to both implement and understand

**potuz** 17:43
Also having a pair makes it transparent when a legacy address wants to claim a long address (or viceversa) in that you need to publish 12 bytes instead of the whole address. I think the translation table just becomes much smaller all of the sudden

**norswap** 17:48
The size reduction is nice, but the impact on tooling for doing two signatures is really annoying imho.

**potuz** 17:49
I don't see how that should be harder or any different that one larger signature

**potuz** 17:49
But yeah, I've already spent weeks with SHA Assembly, won't waste more on that 😂

**potuz** 17:50
As for size it seems that it's half

**potuz** 17:50
You need to add 12 bytes for any address that wants to claim a long version

**axic3354** 17:53
Can anyone summarise this scheme?

**norswap** 17:53
<@!755590043632140352> you should write it up
maybe post it to the thread I made before (or make your own)

**potuz** 17:55
A new long address is a pair of a 20 byte address and a 12 byte address. If you hold a legacy address and want to protect it from collision in long address space, you generate a 12 byte address and sign it with the 20 byte one and publish that

**potuz** 17:55
We only thought about this for like 5 minutes

**jacknelson** 17:55
huh

**norswap** 17:55
it was way longer

**potuz** 17:56
Let's give it some time before writing

**norswap** 17:56
but is is probably full of holes

**jacknelson** 17:56
wait so why does it need to be extended?

**jacknelson** 17:56
im new here btw

**norswap** 17:56
already a signature matching a 12 bytes address does not seem very useful

**axic3354** 17:56
In case we are talking about a fresh long address account, do you just split the 32-bytes into the first 12-bytes and the second 20-bytes?

**potuz** 17:56
A new address is just a pair of addresses

**norswap** 17:57
> if you hold a legacy address and want to protect it from collision in long address space
and this is not really a goal at all (just make a new address!)
it does avoid you some transfer costs I guess

**axic3354** 17:57
A pair where?

**norswap** 17:57
like the security of a 20-bytes address + a 12 bytes address is much less than a single 32-bytes address because you can so easily find collisions on the 12 bytes address

**potuz** 17:58
It is, in the current approach if you generate a 32 long address you compress it to 20, and publish it before using this compressed form.
The analog of this is the following: you generate a pair 20+12, you publish the pair before using it

**norswap** 17:59
noooooo, it's not like that

**jacknelson** 17:59
that sounds insecure

**norswap** 17:59
but don't have the time to chat anymore, have to run 😅

**axic3354** 17:59
I think one of the goals is that long addresses is what we want to make native for the next decade.  Support for legacy addresses is driven by a  migration perspective.

**axic3354** 18:02
Especially looking at the projections, such as 150M, 300M, etc. new addresses, it suggests that if the incentives are done correctly, soon there would be more long addresses than legacy ones.

**norswap** 18:02
yeah, I'm not entirely sure what the point of it all is
but if I had to give a strongman of why it might be worth thinking about this is that **a scheme where we can compress the translation map could be useful**
in the scheme proposed by potuz, if you generate a new long address, you can get a compressed address just by truncating
hence to check if a short address is a compressed address, you read into the map and there you can only store the remaining 12 bytes

I think you can change all the other details, I'm not too convinced by the two keys idea for instance

**axic3354** 18:03
Ah so most of the argument is about how to derive compressed addresses, and how to store them in the map 🙂

**norswap** 18:04
well the argument did not start there, but that's the interesting thing that came out of it (according to me at least!)

**potuz** 18:06
My point was that the existence of the compress map is essentially equivalent to writing the 32 address space as a product of a 20 bytes times a 12 bytes address space. And as such then a few things become more transparent

**potuz** 18:08
Not arguing that a translation table is a good thing, actually not arguing anything since I haven't thought about ASE at all. But just noticing that the approach with a compress map, then the translation table is equivalent (mathematically) to a function from a 20 bytes address space to a 12 bytes address space

**axic3354** 18:13
There were some discussions about making the "compressed address" just the lower 20-bytes of a long address.  Can't remember where that discussion ended up at. There was no clarity about best approach of deriving the compressed address.

If I understand correctly that's what you are suggesting, and if so, the map can be made into `address20 -> bytes12`, where `address32 = bytes12 || address20`. 

It helps with data requirements, but likely doesn't make any difference for the other questions previously discussed?

**potuz** 18:15
That's essentially correct.

**axic3354** 18:17
Left some more arguments on this thread, may be relevant to the discussion here.

**potuz** 18:23
Ok so I'm being convinced that there's no effective way of extending a given legacy address

**potuz** 18:23
To live in 32 bytes address space, in a cheap way

**potuz** 18:24
(meaning just adding 12 bytes of data)

**axic3354** 18:24
Spinning this a bit further, if the we truncate the public key the same direction (last 20-bytes), then the "compressed address" and the "short address" of the same EOA public key is identical.  That means it won't be possible to distinguish whether the transaction goes to the short version of the same EOA or the compressed/long version of it.

**potuz** 20:42
Alright thanks for all the help <@218397452309495809>  I think I had misunderstood the problem all along. We need to encode a partial map 20-->32 which is a left inverse to any chosen form of compress, and this is independent of implementation. Thanks, read at least the forum an ipsilon's articles today.


### 2021-08-19

**sky.cactus** 14:00
Is there a call right now <@415548822983278593>?  My calendar says yes.  The number of participants in this Zoom call says no.

**sky.cactus** 14:01
cc <@543900561460822016> <@425279588009246720> who may also know the answer.

**sky.cactus** 14:08
I'm guessing I got date/time wrong.  Mention me if you need my attention.

**lightclient** 15:11
I don't think there is a call


### 2021-08-28

**ghosts_in_the_code** 09:31
can addresses be displayed using more than 16 characters (0-9 a-f)? will be better UX for 32 byte strings

**sky.cactus** 10:26
They could be base 62 encoded or something.

**sky.cactus** 10:27
That would make them look more like Bitcoin addresses though.

**sky.cactus** 10:27
And this is unrelated to address space extension.  🙂

**ghosts_in_the_code** 12:04
Seems more important with longer string hence thought of mentioning

**sky.cactus** 12:05
Ah, good point.  I wouldn't be opposed to base64 encoding.

**pipermerriam** 14:02
There are a few versions of this type of encoding that remove certain characters that are visually similar to try and strike an optimal balance between information density and human readability. Probably worth at least looking into them of we go that direction

**sky.cactus** 14:03
Good point on not using base64.


### 2021-09-01

**timbeiko** 00:36
+1, I think preserving "length compatibility" will probably prevent tooling from breaking in weird ways

**sky.cactus** 03:56
What do you mean by length compatibility?

**.vbuterin** 03:56
Like making new-style addresses also 42 chars, so tools that expect that length don't have to update

**sky.cactus** 04:55
I *suspect* that any tool that checks length also probably checks characters (e.g., `0x[a-zA-Z0-9]{40}` regexp).

**peter.davies** 12:32
I also suggest a human readable prefix that identifies the chain (e.g. "eth"), so that people can't accidentally send things to Ethereum addresses on other chains like BSC.

**pipermerriam** 13:39
I'm confused, I thought that we were shooting for 32-byte addresses.  Is this suggesting an encoding that targets 42 characters to stay inline with how long 20-byte addresses are in the `0x` hex format?  This seems like the opposite of what I would expect since we would want a clear way to differentiate between new/old.  Keeping them the same length seems to suggest some level of ambiguity in parsing.

**peter.davies** 14:03
Most of the major security risks from Address Space Extension come from various permutations of attempting to use a long address as a legacy one. We should probably try to actively break anything that processes addresses as anything more than an opaque string.

**peter.davies** 14:04
I suspect anyone who is storing an address in a fixed length buffer is parsing it to binary format first and will just have to update.

**timbeiko** 14:46
Fair enough, that makes sense! Not a very strong opinion on my end

**treyzania** 23:36
I suggested bech32 addrs on ethresear.ch a while back but there wasn't a lot of interest

**treyzania** 23:36
would make the chain prefixes very natural and eliminate concerns around capitalization changing


### 2021-09-02

**pipermerriam** 03:26
lack of interest is likely just that historically there hasn't been a compelling enough reason to change formats because the cost on tooling will be high.  Climate is different in this context because ASE may force us to change address formats, and if we're gonna change them, we can incorperate something like bech32 alongside the size extension to improve UX at the tooling layer (if there is sufficient will to do so)

**sky.cactus** 03:32
I think in general, the address size extension gives us an opportunity to address a number of problems at the same time because tooling will all be forced to support a new type of address.

**sky.cactus** 03:33
We can use a better encoding scheme (not base 16), we can add an Ethereum-specific prefix, we can potentially add chain ID specificity, we can add a CRC check into the address itself, etc.

**treyzania** 23:55
I'm not sure what the expected wallet design around it should look like but it might be worth considering if addresses should contain more than just a chain id but also a tag specifying like "which rollup am I expecting the funds to be delivered on?"


### 2021-09-03

**sky.cactus** 05:40
Rollups should have a unique chain identify as well, and I would assume they would use `chainId` for that.

**treyzania** 05:41
but as part of the address format?

**sky.cactus** 05:45
If chain_id is part of the shareable address, then rollups who have long addresses would also be included.


### 2021-09-04

**.vbuterin** 03:55
The addresses would be 42 chars, but they would "look different".

 eg. something like `e[chainid]-[epoch and other metadata]-[26 bytes in base64 format]`

**pietjepuk** 09:16
With that format, aren't there possible new-style addresses interpretable as old-style (and vice versa)? E.g. `e000...`, or anything matching `e[0-9a-f]{41}`

**treyzania** 14:46
old style would always have 0x prefix, no?

**pietjepuk** 15:19
Ah right, I was thinking the part _after_ the 0x was 42 characters, but it's 42 including that 0x.
Is there a risk of applications/naive implementations taking `input[2:]` (if input length = 42), and that being valid in both old/new style in some cases?


### 2021-11-25

**.vbuterin** 19:41
I forget, what is people's thinking here on address space *compression* instead of expansion?

**.vbuterin** 19:42
This is the "choose a 4 byte prefix, ban it today, later make it required for nonzero-period addresses" route

**.vbuterin** 19:43
So addresses stay within the 20 byte range, but the tradeoff is that you lose collision resistance

**.vbuterin** 19:43
Though it turns out that collision resistance is only required for some very narrow use cases

**.vbuterin** 19:44
<@!420501213327392770> you had thoughts here too I think?


### 2021-11-26

**sky.cactus** 03:51
This option came up a lot in various forms during the ASE discussions and it was always shot down due to it decreasing collision resistance.

**sky.cactus** 03:52
It was assumed (with good reason IMO) that collision resistance was already too weak at 80-bits and decreasing it would just make the situation worse.

**sky.cactus** 03:52
If you want to pursue that, I think the number one hurdle is putting forward a strong convincing argument that we don't need address collision resistance.

**.vbuterin** 13:51
I could make a more detailed post on "what exactly would not having collision resistance break"

**sky.cactus** 13:58
I think it may also help to include specifics on how much collision resistance we think we'll need in ~5 years for the various things.

**void.xyz** 21:53
It would be very interesting to read in more detail what type of corner cases would require collision resistance 🙂

**pipermerriam** 23:59
I'm having trouble remembering what the problems were with extending to 32 bytes. My memory was that they weren't hard blockers.


### 2021-11-27

**potuz** 00:11
The problem is how to make the new addresses interact with old address contracts. And as far as I kept reading this required one way or another keeping a map on-chain liking the two address spaces

**pipermerriam** 00:14
This opinion isn't currently firmly based on a deep understanding of the problem space ... but I lean towards us finding a path that allows us to fully upgrade to 32 byte addresses, even if that path looks difficult or might require some level of concerted effort to tackle the hard parts.

**pipermerriam** 00:15
The options that keep us in 20 byte addresses seem to also be problematic in the various collision issues.

**pipermerriam** 00:49
Might be interesting to explore using V proposal of setting a 4-5 byte reserved prefix to instead act as a differentiator between legacy 20 byte addresses and "compressed" addresses. From reading the documents from the ipsilon team, some issues seem to be based on the inability to differentiate between the two.

**pipermerriam** 00:55
A quick read through the pinned documents seems to suggest that all of the problems with their ASE proposal are indeed more about unfortunate edge cases or tooling failures that could cause loss of funds.  For me, that signals that the path is viable but will require work to identify and mitigate these issues at the tooling layer.

**sky.cactus** 03:29
Every path we evaluated had potential catastrophic failures (loss of funds) or complete/total UX failures/breakdowns (like an inability to transact between legacy and new addresses).

**sky.cactus** 03:30
We spent a *lot* of time trying to mitigate those edge cases, but every solution just created more/worse problems.  We were never able to figure out a complete set of mitigations/solutions that got us to a place we were comfortable saying "this could work".

**sky.cactus** 05:41
https://ethresear.ch/t/what-would-break-if-we-lose-address-collision-resistance/11356/1

**sky.cactus** 05:41
A little more clarity on this.  Some members of the working group were "sufficiently satisfied" with some of the solutions, but none of them resulted in everyone being "sufficiently satisfied".


### 2021-11-28

**pietjepuk** 14:33
Is there a write-up of these problems with ASE and their possible remedies (and the shades of gray in what some find acceptable, and other might not)?

**sky.cactus** 14:37
The pinned message maybe?  I don't know if those are the latest or not.

**pipermerriam** 16:33
I think this is the thing I want to dig into but I recognize that to do so I need to catch up more with really understanding the problem space more fluently.

**sky.cactus** 16:35
I would be happy to be involved in another round of meetings with new participants (such as you) to review and try to solve this.

**potuz** 18:24
In addition to the pinned messages, this one is nice
<https://hackmd.io/@yokPKswWQlu93Y10pQBj2Q/By5FXqLkt>


### 2021-12-12

**norswap** 01:04
Sorry, it's two weeks later, but here's a write-up I wrote a couple months ago on what has been written on ASE: https://ethereum-magicians.org/t/thoughts-on-address-space-extension-ase/6779

**norswap** 01:08
from the top of my head, and skimming my post: 
- using bridge contracts to let 32bytes addresses interact with 20bytes contract is very clean, but forces users/dev to deploy bridge contracts for every 20bytes contract they want to interact with
- translation maps + edict works well enough but the translation map is possibly voluminous, and there might be issues around state expiry of the map and/or the account state


### 2021-12-23

**karl.tech** 23:11
Sorry I missed this message!!! Address space extension is one of my favorite things & I come loaded with some strong opinions weakly held! 😄 These are some super interesting discussions but I haven't read everything so forgive me if I bring up old topics

Update: After having read a bunch of these documents I have abandoned all of my strongly held opinions in favor of a strong sense of uncertainty but also security that we are exploring really promising solutions


### 2021-12-24

**sky.cactus** 08:22
My current stance is that I don't see a path to ASE that doesn't come with some very serious caveats/gotchas/foot ugns.  I really want ASE, I think it is important for the longterm health of Ethereum, I just don't see a way to get there.

**.vbuterin** 20:51
And I guess if PBS makes state expiry low-priority then that's fine, ASE is also low-urgency and we can just keep figuring it out slowly

**potuz** 22:49
Is PBS proposer builder separation? If so, why does it make state expiry low priority?

**.vbuterin** 22:49
yeah, PBS is proposer builder separation

**.vbuterin** 22:49
> why does it make state expiry low priority?

**.vbuterin** 22:49
Because once we have PBS and Verkle trees, validators don't need to store the state

**.vbuterin** 22:49
Only builders would need to store the state

**.vbuterin** 22:49
And builders are assumes to be more powerful than other nodes already

**.vbuterin** 22:49
So it's ok if the state goes up to 1 TB or whatever

**potuz** 22:55
But this requires data availability so that users can proof the state right?

**.vbuterin** 22:55
The builder generates the proof

**potuz** 22:59
Ahh I see, and you're also assuming Verkle trees.

**potuz** 23:29
In this regard I think only Verkle trees and proofs are enough: I don't feel any guilt enforcing validators to have a couple TB in disk. The problem I see is how to guarantee that users can have the current chain status without downloading the full node. If we had working light clients I agree that state growth is not that much of a problem


### 2022-02-25

**wjmelements** 20:59
The EVM specifies that CALL opcodes do modulo `2**160` , and some contracts may rely on this behavior

**wjmelements** 21:00
Solidity also masks `address` parameters even if it isn't necessary to do so


### 2023-09-01

**.vbuterin** 05:47
yeah this is all a good reason to think carefully about how we do EOF, so we can be forward compatible with ASE or ASC

**sky.cactus** 06:12
Moving conversation here from <#745077610685661265>.  I think if EOF is 32-byte addresses, then we should assume we'll have to maintain legacy address space forever.

**.vbuterin** 06:13
yeah that's fine and actually not even that big an issue

**.vbuterin** 06:13
proxies: perhaps you'd have a `REGISTER_PROXY` opcode, and a `CALL_AS_PROXY` opcode.  `REGISTER_PROXY` would give you a sequentially assigned proxy address, eg. starting with 2**32, that you could control

**.vbuterin** 06:14
The goal of these proxies being to allow 32-byte-address accounts a way to access old stuff

**sky.cactus** 06:14
Back when I was involved in the ASE discussions, splitting the address space without two way communication was considered a non-starter.  If that is now acceptable due to ethos drift then I think it is the best option.

**.vbuterin** 06:15
I do think it's improtant to think through the implications with counterfactual addrs, especially now that counterfactual addrs are going to be super important in a cross-L2 world

**sky.cactus** 06:16
I think you have to maintain the ability to continue to deploy legacy addresses.

**sky.cactus** 06:16
The problem, of course, is that there is a very real risk that the community refuses to migrate away from USDC and WETH so you end up with the EOF world being empty and unused.

**.vbuterin** 06:24
right, and I'm not advocating taking that away

**smartprogrammer** 12:36
I believe USDC would be forced to migrate in fear of being left behind. They have the incentive to improve their UX. If they dont, people might start using WUSDC which is worse for them because it relinquishes their control over what addresses to block. 
I might be missing something but that is my understanding.
As for WETH, we can always redeploy WETH with a new address and have a function that automatically migrates eth balance from the old to the new address once the contract is apporved to spend.

**smartprogrammer** 12:38
It feels like we are having a discussion about applications that only run on Windows XP but we still have to support them in Windows 11 at the cost of windows 11 being super slow and dated. Might not be a good analogy but thats what i came up with :p

**sky.cactus** 13:33
It is unclear if USDC follows the community, or if the community follows USDC.

**sky.cactus** 13:34
I tend to agree that if the community moves first, USDC will follow, though I don't think for the reason you described.  I am not sure the community will be first mover though.

**sky.cactus** 13:34
Also "USDC" here really means a hand wavy set of highly used tokens/contracts.

**smartprogrammer** 16:26
True, but we can't keep pushing the can down the road and wait for it explode in our faces.
if the community understands the risk of sticking around with an obsolete addressing scheme, they will definitely move.

**sky.cactus** 17:44
I'm not convinced that they will definitely move in that context.

**_shemnon** 19:04
How many big-name contracts are on upgradable proxies?  And how many are unupgradeable?

**_shemnon** 19:04
Also UniswapV3 and Avee V3 show that contracts will migrate to entirely new addresses. But those were for internally motivated reasons, it remains to be seen what appetites are for externally imposed changes like address expansion.  Could go either way.

**_shemnon** 19:06
Wherever this lands, it does seem reasonable to have EOF no longer perform address-stripping for the relevant opcodes, but it would be wasted effort if address space expansion never occurs.

**sky.cactus** 23:38
20 bytes proxies won't be able to upgrade to point to a 32 byte implementation, so I think upgradable contracts doesn't help here.

**_shemnon** 23:43
The upgrade isn't for the address.  It's for the storage, removing the 20 byte stripping on transfer and such, for contracts that have that.

**_shemnon** 23:44
But upgrade proxies are a separate and equally problematic issue


### 2023-09-02

**sky.cactus** 09:04
It has been a while, but back when I was involved in the discussions there was some reason we couldn't just have legacy addresses have zero fill.  🤔


### 2023-09-13

**wjmelements** 22:50
I don't like that EOA is purposefully incompatible with EVM. No reason for it to share address space if it is not compatible.


### 2023-09-14

**_shemnon** 17:07
EOA?  You mean EOF?

**_shemnon** 17:09
If the change were made it is compatible, just not identical.  Currently the high 12 bytes of all operations that pop an address off the stack are trimmed off and only 20 bytes are used to identify account addresses.  The change would be to require the top 12 bytes be zero to access accounts as they were accessed before.  This is the most common case as PUSH20 will leave the top 12 bytes zero.

**_shemnon** 17:11
What changes would be ~~lazy~~ gas efficient packed ABI decoding.  Under current rules the entire 32 bytes around an address could be used without anding it against an appropriate 20 byte mask. Also unvalidated ABI calls that don't verify the high 12 bytes of an unpacked ABI are, in fact, zero.

**_shemnon** 17:12
My expectation is that anyone who has not read the ABI spec and is not enfranchised in gas hacks would expect that an address with a high bit set is distinct from an address without the high bit set.  Because they look like different numbers.

**wjmelements** 17:24
I make heavy usage of contracts that use the modulo to reduce calldatasize. Ambushing those contracts with this change breaks them in a terrible way.

**wjmelements** 17:26
Instead of modifying the behavior of CALL, support the ASE only in new CALL opcodes that never do the modulo

**wjmelements** 17:35
But the main incompatibility between EVM and EOF I was referring to was how one was not allowed to create/call into the other.

**wjmelements** 17:39
eg 7069

**wjmelements** 17:43
I think sload and calldataload are more common than push20, which would only be used for a “constant” address target in newer versions of solidity.

**_shemnon** 17:45
You can call from legacy into EOF just fine.  The only restriction is that EOF cannot delegatecall into legacy.  This is to prevent an end run around disabled features like SELFDESTRUCT

**_shemnon** 17:46
EOF can call and staticcall into legacy.

**_shemnon** 17:47
Unless you are packing your slots, SLOADs should be fairly easy to keep clean.  and the calldataload is what I was referring to with ABI unpacking.  If your calldata is packed you would need to do masking, or use CALLDATACOPY.

**wjmelements** 17:48
ok but the code is immutable

**wjmelements** 17:48
and hard forks shouldn’t break contracts

**_shemnon** 17:48
If it's legacy code it won't execute in an EOF context.

**_shemnon** 17:49
All legacy contracts will be executed per legacy rules.

**wjmelements** 17:50
Ok so I think I understand now: the modulo remains unless we’re in an EOF context

**_shemnon** 17:50
This is why it's interesting for EOF, there are a set of planned breaks (SELFDESTRUCT, code observability, gas observability) and ASE fits in that theme.

**_shemnon** 17:51
And CALL2/DELEGATECALL2/STATICCALL2 are planned to be exposed to legacy.  The idea of making them fullwidth in either context is worth considering.

**wjmelements** 17:57
Another consideration could be that it is possible that for a 32byte address the first twelve bytes are zeros by intent or by chance

**_shemnon** 17:58
Until there is a spec to add meaning to the top 12 bytes we should presume they are always zero and any nozero set does not correspond to an account.

**wjmelements** 17:59
ok so they are not going to be more hash bytes but instead they would indicate configuration/version

**_shemnon** 18:34
All address schemes (including CREATE3 and CREATE4) currently specify only 160 bits, so we would keep that.  The proposals I've seen would encode some sort of time signature of first creation in the high bits.


### 2024-04-04

**_shemnon** 00:43
An EIP to have EOF prepare for address space extension - EOF - prepare for address space exteision EIP - https://github.com/ethereum/EIPs/pull/8385


### 2025-03-11

**chfast** 05:51
<@543900561460822016> <@427491045308235776> I dug up our old documents about ASE:
- https://notes.ethereum.org/@ipsilon/address-space-extension-exploration
- https://notes.ethereum.org/@ipsilon/address-space-extension-issues

