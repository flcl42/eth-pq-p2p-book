# #evm-graveyard

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-02-20

**djrtwo** 16:19
Channel for discussing various backwards incompatible changes and/or removals from the EVM

Conversation originally sparked by <@273808422753796097>'s doc -- https://hackmd.io/@HWeNw8hNRimMm2m2GH56Cw/evm_feature_removing

**shamatar** 18:08
May be this “graveyard” is not strictly a proper place for a discussion I’d like to have, but let’s try. 

First I should mention that my option below is most likely not popular, but I should state it for completeness and emphasize that recent progress in Eth1.0 development has become something like “let’s maintain a legacy and let eth2.0 fix everything”. There are various aspects of it, both related and unrelated to the proposal in it’s current form. 

First about the proposal itself: it’s great from the “philosophical” point of view and technical beauty, like having additional invariants with removal of “selfdestruct”, but other proposals are “too breaking” and try to fix things that were related not to some malicious behavior, but to bad system design and lack of information how Ethereum would evolve at the time when contract code was written. E.g. hardcoded gas parameters in the CALLs are bad, but an inability to specify gas parameters at all basically kills a whole class of metatransaction services, partially affects things like Gnosis Safe, and affects UX in various wallets and services that try to onboard users that do not yet have Eth, so they can not follow the “pull to withdraw pattern”

**shamatar** 18:08
But the aspect that troubles me even more is that these proposals are unrelated to the current problems and do not move Eth1.0 forward technically. Many have seen a discussion in Twitter recently where miners (that technically have an ability to increase a gas limit of the blocks on their will) for some reason start to ask developers whether they “should” increase a limit, and to which they get a strict whining response (do not remember the name from who), that “no, everything will break due to IO”. Simultaneously TurboGeth team has demonstrated that technical innovations allow to overcome those claimed IO problems, and not to mention that a cost of a transaction (hundreds of dollars) is kind of comparable to buying a new SSD with high IOPs. Of course users who initiate transactions are not the final cost bearers for the historical state storage and other related things, but this should be solved with proposals like state rent and not with halting any changes with an argument “everything breaks”. Yes, it’s cool to have Eth node on raspberry Pi, but it doesn’t give any contribution to decentralization because you still can not mine because you do not have an ASIC (yes, another part where initial Eth values and promises were betrayed). 

Another reflection of such approach is a pair of eips 2929/2930. While the latter (access lists) is great for future evolution, but an amount of work put into implementation of both so existing contracts with hardcoded parameters would not break becomes comparable (subjective view here) to an amount of work clients developers could have instead spend on finishing their design and implementation of the better database structure or backporting it from the mentioned TurboGeth. Or more radically, to switching simultaneously to the binary tree. 

This post was quite long, but I hope it reflects my view on the state of the recent proposals and development cycle

**vorot93** 23:12
Another unpopular thought: we do not *need* historical state. Or, at least, it's worth much less than lower node requirements and gas fees.

**vorot93** 23:13
I'd even argue that obscurity of history is *good* for privacy

**.vbuterin** 23:14
By this do you mean that you support us adding some state expiry scheme, or something else?

**vorot93** 23:14
I strongly support regenesis and pruning

**.vbuterin** 23:14
I'm cool with those, as long as you show me a decent solution to resurrection conflicts!

**.vbuterin** 23:16
(to be clear, I think good solutions exist, but I feel like many people haven't yet quite realized that the problem is truly *central* to a good solution and is the thing that we're been agonizing over for years)

**vorot93** 23:18
hm, what if we combine your solution 2., but instead of year introduce regenesis index / epoch?

**vorot93** 23:18
a bit more concrete imo

**.vbuterin** 23:18
So lately I have been disliking solution 2 because it only works for accounts and not contract storage

**.vbuterin** 23:19
I don't think approaches that treat storage as one unit as sustainable, because at least the popular ERC20 contracts will have to survive, and those will keep getting ever-growing state rot too

**vorot93** 23:21
(although I think this discussion is better fit for <#739145593762611250> )

**.vbuterin** 23:21
Fair!

**.vbuterin** 23:22
It's a really important discussion to have though; it would be good for us all to be on the same page (and a page everyone's comfortable with) for how state expiry can work

**vorot93** 23:22
speaking of EVM itself, we at TurboGeth could simplify internals quite a bit by cutting *incarnations* which are necessary for selfdestruct support

**.vbuterin** 23:22
What's an incarnation?

**.vbuterin** 23:23
Is this like a caching layer that allows you to cache multiple storage trees, because a contract could selfdestruct and then reform within one execution?

**.vbuterin** 23:23
(my wild guess)

**vorot93** 23:23
https://github.com/ledgerwatch/turbo-geth/blob/master/docs/programmers_guide/db_walkthrough.MD
> The third bit of the field set represent the Incarnation. The Incarnation is a turbo-geth specific attribute, which is used to make removal and revival of contract accounts (now possible with CREATE2 since Constantinopole) efficient with turbo-geth's database layout. For now it will suffice to say that all non-contract accounts will have incarnation 0 (not set), and all contract accounts will start their existence with incarnation 1.

**.vbuterin** 23:24
yep yep looks like I guessed well

**.vbuterin** 23:24
I remember implementing and debugging a similar thing in python

**.vbuterin** 23:24
🤮

**.vbuterin** 23:24
A big part of why I want selfdestruct gone 🥰

**vorot93** 23:25
us too

**vorot93** 23:26
that, and also because GasTokens are additional useless work for nodes by users abusing this 'feature'

**.vbuterin** 23:28
btw I'm not trying to be insistent on 100% of my bulldozer agenda going through; if people want to keep gas visibility because that's the highest disruption to remove and has the most legitimate usage, that's fine

**.vbuterin** 23:29
The doc is there to start a discussion 🙂

**vorot93** 23:30
oh, and another point:

unless we fix eth1 today, eth2 will be dead on arrival

**vorot93** 23:31
because of abhorrent gas fees, DeFi will migrate to Polkadot and Ethereum (1 and 2) will be done for

**.vbuterin** 23:31
Yep, short term scaling is important!

**shamatar** 23:34
Well, my point was less about particular Vitalik’s proposals (although I’m up to remove self destruct, but doubt that gas visibility can be changed), but more to emphasize that may be more radical changes should be made. And also keep a rule that only a client that can keep up with a network at some speed can be considered “official” (following the recently “forbidden” move to increase a block limit)

**.vbuterin** 23:34
What are your favorite radical changes? <@!381789485777682434>

**vorot93** 23:35
well, that is awkward, given TurboGeth's performance 😅

**shamatar** 23:35
Ask turbogeth team to share their optimizations for storage, so clients can no longer be nervous about IO 🙂

**shamatar** 23:36
Binary tree is linked and most likely will improve a situation even further

**.vbuterin** 23:36
I'm a fan of skipping binary and going straight to verkle

**shamatar** 23:36
And hash function change for tree, so we can have efficient ZK  🙂

**vorot93** 23:38
I think those have been shared by <@456226577798135808> through and through, and we also have extensive documentation

it just boils down to other teams' willingness to act up on those


### 2021-02-21

**shamatar** 00:21
It needs to be forced somehow

**ajsutton** 01:04
It’s not an issue of willingness TurboGeth spent what 3 or 4 years working on those improvements? These are very major changes that need to be made and affect huge parts of the client codebase. Implementation will take time and will have to come at the expense of other priorities. Teams need to find the right balance for that to fit their own situations.

**Deleted User** 08:32
I would say that now it is probably easier to write a new implementation that to try to migrate any existing well-established implementation to the data model and other things in Turbo-Geth. These 3-4 years were mostly spent on iterating on the data model (and then also architecture). But once iterations are mostly done, and the working data model and architecture are figured out, then rewriting should not take 3-4 years again. That figuring out is our main contribution. We will see how it will go with Silkworm (which is a fresh rewrite in C++). I personally much more relaxed now about others not "adopting" these findings - they've got to do what they've got to do. I am hoping that with the "beta" release we will be done with "proving that it works", and after that I am planning to supervise the hopefully accelerated Silkworm project, and otherwise spend time on code cleanup, bug fixes and documentation for Turbo-Geth.

**ajsutton** 08:40
I think most teams are looking at adopting something like the approach turbogeth pioneered and it won’t take 3-4 years because as you said many of the concepts have been worked through now. But it still takes time and needs to be balanced with other priorities. 
Having had the experience of building both an eth1 and eth2 client from scratch I can confirm that development and prioritisation is a lot easier before you get to 1.0 and have a lot of different users and a lot more complex afterwards. 🙂

**shamatar** 11:08
That’s exactly about priorities, as stated in the first messages of the channel

**Deleted User** 12:32
Regarding the actual topic of this channel, I would say that the main deciding factor for the viability of such proposals will be something that is not clearly defined from my point of view. In the Eth1 <-> Eth2 merge plan, there are two competing desirata - 1. making things different and fixing errors of past (ergo the proposal of this channel) 2. inheriting as many things from Eth1 that are perceived to be valuable. I don't think we know very well, what are the most valuable things about Eth1 that we must not lose during migration. Is it current distribution of ETH? Is it the infrastructure/integrations with other systems? Is it deployed smart contracts? Is it some dapps (which ones are more valuable than others)?. As an old saying goes "when everything is a priority, nothing is a priority". Meaning that you cannot upgrade the system and keep everything, just in case it turned out to be valuable. So you've got to decide what to keep and what to sacrifice, and take a risk. If someone has different and very strong opinions on what is valuable, they might want to create a different version of the system. But the inherent risk is there

**Deleted User** 12:39
One extreme approach would be to completely revamp EVM and "plug" it into Eth2, and then let the Eth migrate over, and Dapps redeploy. This approach makes an assumption that the distribution of Eth is the most valuable thing, but not the currently deployed apps. It leaves time for the new infrastructure and integrations to build up around Eth2, not expecting everything to switch over overnight. Another extreme is keeping everything in Eth1, but just swapping the consensus engine. This approach assumes that deployed dapps and their user data is as valuable as the ETH distribution. Also, it assumes that EVM-level integrations are very hard to change and need to be kept. I personally think the first extreme is the right approach, but obviously there are other opinions

**Deleted User** 12:42
The reason I think the first extreme is the right approach is that fundamental premise of Ethereum is that it is easier to evolve and changes Dapps than to change the core-level infrastructure. So instead of trying to twists ourselves to help Dapps avoid rewriting their code, and make migrations/merge fiendishly complex, we should do it another way around, according to the fundamental premise

**Deleted User** 12:42
it is cheaper to change App code than ISA of the CPUs

**Deleted User** 12:43
Considering all that, I find the hope of using Eth1/Eth2 merge as the "last opportunity" to fix EVM a bit misguided

**sky.cactus** 12:45
I would not fight back against approach 1.  I would also be OK with ETH1 living on indefinitely due to such a decision.  I think the future is ETH2 (PoS, stateless, sharding) and I *think* most of the core developers think the future is ETH2, so I suspect that most of the core devs would migrate, and with them the vast majority of improvements to Ethereum.

**sky.cactus** 12:46
The biggest risk IMO would be that enough core developers stay behind on ETH1 to *maintain* it, which just means backport everything that goes into ETH2 (minus the stuff we axed).

**sky.cactus** 12:48
Has anyone thought about whether we could turn ETH1 into an ETH2 rollup or side chain of some kind?

**sky.cactus** 12:48
So ETH1 could use ETH2 consensus, but ETH2 could basically ignore it and people who didn't want to keep running ever-growing ETH1 nodes wouldn't have to?

**jgm** 14:30
I don't see ETH2 as replacing anything in ETH1 except the consensus mechanism.  Most other changes are those that could take place regardless of if ETH1 was PoW or PoS.

That said, the shards give the ability to eventually create some sort of "fresh start" where an ETH1-like chain is secured as a rollup or data root secured by ETH2.  But that would be alongside, rather than instead of, the current ETH1.  If done right then the tx costs would be such that we'd end up seeing dapps naturally migrate there.  Some sort of bridging in the beacon chain, or perhaps even direct between the old and new ETH1s,would allow for composition between them if required, allowing for a smooth/phased transition.

**sky.cactus** 14:43
It sounds like you are closer to the latter extreme that <@456226577798135808> described above?  Don't break *anything* with the move to Proof of Stake?

**jgm** 14:49
Not necessarily, just decouple the two things.  I very much think the Ethereum 1 needs a do-over, but the changes that are made for the move to PoS should be the minimum possible.

**jgm** 14:51
If it then turns out that there are some things that break as a result (blockhash as a random number source springs to mind) then that gives something to work on, but I don't think this is inherently more of an opportunity to make changes than any other hard fork (although it should give the platform to make changes _after_ the consensus change)

**sky.cactus** 15:29
I'm fine with doing a big "breaking" change *before* PoS.  I think the general argument is that we should try to do any big breaking changes *before* PoS launch so new clients that are written won't need to be able to deal with all that legacy stuff (assuming they start syncing from The Merge forward).

**Deleted User** 15:39
Since the ambition for Eth2 starting from mid-2018 has been the creation of a new system, with all things new, I think this ambition should to be carried out and Eth2 to create at least one "shard" with obviously superior capabilities over Eth1. Then, since the flow of ETH from Eth1 to Eth2 is already established, you can just watch (and encourage) the dapps flock into the new system. On the other hand, the merge might create a situation where Eth2 is neither here nor there, with most of the baggage of Eth1's design shortfalls and large state, and without superior tech being in place yet

**Deleted User** 15:44
Also, one realisation I am coming to is that more successful systems will be those that manage to get to the point where their improvement/progress can become "multi-dimensional" and not just follow a single "roadmap". By this I mean conceding that most precious innovation will most likely come from outside of the established circles of researches and devs, and to encourage such innovation, the system needs to contain enough places where experimentation can happen. For example, if Eth2 quickly got to the point of multiple "shards" but without necessarily cross-shard transactions (but still with ETH flowing between them), this might already be enough for figuring out the best execution environment and data models. Similar to what I think Cosmos wants to create with their focus on IBC instead of introducing smart-contract languages

**jgm** 18:16
I think that would be unrealistic given the broad timeframe of the merge, not least because it would put pressure not doing breaking changes _after_ PoS so would likely be a long list.  Having the merge and the changes to ETH1 each ticking along on their own clock doesn't seem like it would be particularly onerous; the post-merge ETH2 clients are most likely to lean on the existing ETH1 clients for a lot of the heavy lifting around EVM and state anyway (at least initially) so it wouldn't be additional burden on the ETH2 clients.

**jgm** 18:18
I think that this is true, but that's because the merge won't be the last step.  The merge does bring the benefits of PoS (reduced electricity usage, deterministic block times, reduced issuance _etc_.) but it won't solve a number of the other pressing issues with Ethereum.  That seems reasonable to me, and the efforts to iterate on ETH1 will no doubt continue (or, as you say, a potential reboot.)

**shamatar** 18:24
Breaking (or just large) changes should (subjectively) be viewed completely independent from the merge, but back to the setting of the original proposals I think there are various problems that are breaking and urgent and that should be implemented before the Vitalik’s proposed set of changes. But unfortunately there is no will to risk and do any breaking changes at all at the moment

**sky.cactus** 18:26
What sort of breaking changes would you like to see?

**shamatar** 18:26
Independently, if EVM is changed into register machine (ABI can be preserved by the way) it can eliminate around 70% of “steps” in the execution trace and make contract code potentially more compact

**shamatar** 18:29
I don’t know if it should be called a breaking change or just a restriction, but I would want to see those famous IO problems to be forced to be fixed in all the clients, with some sort of hard restriction that a “core” Eth client must process IO at the speed >X. Related truly breaking change is moving to binary tree or VC based schemes (not a huge fan of the latter though) for a storage

**sky.cactus** 18:31
IIUC, moving to binary or verkle trees will be problematic without first removing self destruct?

**sky.cactus** 18:31
Though, maybe I have that wrong.

**shamatar** 18:34
From technical perspective I think it can be done without removing this opcode, but a proposed guarantee that any storage related operation can not change more than 1 storage slot is good. At the very bottom self destruct can still just affect 32 bytes + some marker that storage tree of the destroyed construct can be (later and in lazy mode, in parallel, in separate thread, etc) cleared from the disk

**gcolvin** 20:31
Large breaking changes to the EVM just aren't likely to happen at this point.  Breaking changes to get the EVM partway to level of the JVM or Wasm (EIP-615) failed after years of work.  Small non-breaking changes to get it partway to the level of Forth (EIP-2315) took less time, but remain undeployed.  And I see little point in changing from a stack machine to a register machine.  Stack machine interpreters are easier to implement, stack machine code is more compact, and stack machine code is more easily compiled to register machine code than the reverse.  These are some of the reasons that Forth, JVM, Wasm and many others are stack machines.  I suspect <@!194433073394352129>'s recent non-breaking proposal to support auxiliary stack frames in memory might go a long way towards providing what you might want from a register machine.

**shamatar** 20:34
I’m not professional enough to propose such change in full, but had some time to prototype over “flavors” of possible EVM and analyze “typical” contracts (well, largely AMMs). Found it curious

**.vbuterin** 20:34
Yeah I think the best we can do is kill a few limited capabilities to add more invariants

**.vbuterin** 20:35
And there is something to be said for that! One random example is that if we move to relative jumps then code could more easily be moved around and composed

**shamatar** 20:36
May be code size would not reduce due to a bit richer opcode format, but implementation wise I didn’t find it much more complicated

**nickjohnson** 20:50
They're not "auxiliary stack frames in memory"; I'm simply proposing a way to use memory for locals/return addresses/parameters the same way more usual architectures do.

**shamatar** 20:54
Everything that fixes “stack is too deep” problem should be the most welcome. I assume that this change is “non-breaking” in a sense that it would be largely a compiler’s job now to use memory instead of stack?

**nickjohnson** 20:54
yup

**nickjohnson** 20:55
The proposal is basically to introduce four new opcodes:
 - SETFP - takes the top argument from the stack and sets an internal variable 'frame pointer' to it.
 - GETFP - pushes the current frame pointer to the stack
 - MLOADFP - takes one argument from the stack, adds the frame pointer, and loads the memory at that address.
 - MSTOREFP - takes one argument from the stack, adds the frame pointer, and stores the second stack element at that address in memory.

**nickjohnson** 20:56
In addition it would be much more useful if we switched to billing for memory in a paged manner instead of linearly from 0.

**gcolvin** 21:55
Not wanting to put words to your proposal, but I think "stack frames in memory" are where many systems keep locals, return addresses, and parameters.  The EVM already has a stack which is currently used  for all of those, and (come Berlin) will have a separate stack for return addresses.  So "auxiliary" to those stacks, and quite useful for getting stuff off of the main stack.

**nickjohnson** 21:55
"Auxiliary" supposes that it's connected in some way to the evaluation stack.

**nickjohnson** 21:55
But it's just a way of managing those variables that happens to be in LIFO order.

**nickjohnson** 21:56
Just because two different parts of the program use stacks doesn't mean they have to be the same, or connected.

**gcolvin** 21:58
The connection is via SETFP and GETFP?  I'm not trying to be very precise in a Sunday afternoon chat.

**nickjohnson** 21:58
I don't think that makes it "auxiliary"

**nickjohnson** 21:59
And although it facilitates keeping a stack, there's nothing about those instructions that means they have to be used for that, either.

**nickjohnson** 22:00
My point is that it's an entirely independent mechanism of the EVM evaluation stack. If the EVM was register-based, these same operations would be equally useful.

**nickjohnson** 22:00
There's no real connection here other than that they both happen to use the same data structure.

**gcolvin** 22:08
Gotcha, I think.  I'm not sure we really disagree on the substance here, I'm running on fumes after 10 days on the run from the Great North American Storms of 2021, and there is a 6-year-old girl here who'd rather I be playing hide-and-seek with her than dealing with Ethereum stuff.  I like this proposal.


### 2021-02-23

**ansgar.eth** 09:42
I personally think that it would be important to have a clearly worked out vision here soon. I think we are too far down the merge path for "keep eth1 separate, have a shiny new execution framework on eth2" to be realistic. And no such framework will be ready to be introduced as an additional execution shard any time soon after the merge. But still, the question is: Do we expect the base layer execution to become multi-threaded (most likely with only the one legacy EVM shard) medium-term? if so, are we sure that embedding eth1 into the beacon chain itself is the correct way to go for the merge?

**ansgar.eth** 09:44
Isn't this the hope with rollups though? It seems to me we are relying on rollups for execution scaling anyway, so these seem like the natural places for concurrent innovation. Do we think the "rollup management" base layer is still in need of so many changes as to meaningfully profit from concurrent experimentation as well?

**ansgar.eth** 09:57
Also, to get back to the main topic of this channel: I am generally in favor of the "use the willingness for change of the upcoming eth2 merge for eth1 breaking changes" approach, but very much agree those should still be done separately (i.e. ideally before the merge).
On the topic of removing gas observability: I have recently started to think there are basically 2 different primitives here: sub-calls and sub-transactions. So far, the protocol only supports sub-calls (i.e. the tx origin stays the same, payer stays the same etc.), and for those I think it was a mistake to have gas observability. If the damage caused by removing that now is reasonably small, I would be in favor of that. However, at the same time I think there are multiple proposed new features that really do need gas observability and I think are better thought of as sub-transactions. Those are mainly EIP-3074 (sponsored (sub-)tx precompile, see <#745077610685661265> and <#779922457631916064> for recent discussion) and account abstraction, but it might be interesting to also think about other use cases (I think there might be a case for a `PAYGAS`-like opcode even without account abstraction). Basically, where a whole separate sub-transaction is being initiated, with its own tx origin, payer, ..., the initiating contract should be able to have all the same abilities a human creating a top-level tx has. That should include setting the gas limit. Without that, we basically close the door for anything resembling native in-protocol meta-transactions.

**sky.cactus** 10:03
I don't think 3074 needs gas observability?

**pietjepuk** 10:03
I remember a bunch of "Phase 1(.5) and done"/"roll-up centric roadmap" posts, but was there any post on making eth1 itself be more like an optimistic rollup, and having eth2's sole execution environment initially be the minimum possible set of (abstracted away) executions to verify optimistic and zk-rollups? I'm not sure if this is at all possible or makes sense though, but that may avoid "cluttering" eth2 with the legacy EVM.

Otherwise, I feel that whatever path is chosen, there is something to be said for _not_ choosing a path where the current EVM has to indefinitely to exist as part of eth2. Either have it be integrated loosely at the start/merge, or choose a path where it can be made a "loose" coupling later on.

**sky.cactus** 10:04
Hmm, perhaps you are calling "ability to limit gas to `call`" `gas observability`?

**sky.cactus** 10:05
I think most people use the term gas observability to refer to opcodes like the gas remaining one (I forget its name).

**ansgar.eth** 10:07
Yes, just realized I was imprecise in my wording here. Indeed, my main point was about ability to set/limit gas, not to observe it.

**ansgar.eth** 10:11
To me it seems like an open question whether we can get to a "good enough" rollup management base layer by iterating on eth1, or if at some point we might want to introduce an additional, optimized execution framework for that.  Either way, most of the existing eth1 dapps will sooner or later have to migrate, if only into a rollup.

**ansgar.eth** 10:13
I think there are versions of statelessness that will minimize the cost of keeping eth1 around forever though.

**ansgar.eth** 10:18
Side note there: I am a bit surprised that we haven't seen more effort by rollup teams to start pushing eth1 towards rollup management optimizations yet (things like native sandboxed "EVM spawning EVM")...

**agusx1211** 10:20
EVM spawning EVMs would be awesome for rollup management, but some sort of versioning has to be implemented to make it work correctly (otherwise challenges could become non-deterministic after hard-forks). At the same time, implementing an EVM using an smart contract is not hard, but for some reasons not all teams are doing that (Optimism is using the bare-metal EVM to execute the rollup contracts)

**ansgar.eth** 10:33
Ah interesting. Makes sense that sandboxed EVM execution would be tricky to get right, and I assume might only be realistic once we have some standardized form of statelessness. But I think aside from this specific example we should start to consider "does this help with rollup management" as one of the guiding questions for future eth1 upgrades (or downgrades, as we are talking about feature removal here). To me the medium-term vision for eth1 would be to basically get it to some form of "execution environments light" where instead of execution environments we have rollups, but with much of the same general design principles. E.g. encourage per-dapp/per-rollup statelessness with expensive base layer state reads/writes, primarily to be used for dapp state root management, but increase / optimize for pure execution throughput for things like zk proofs and verkle tree proofs against shard data...

**agusx1211** 10:36
Yes I totally agree, and the way I see it the current roadmap is heading in that direction, state is of very little need on rollups, computation is also important but is not as critical for optimistic (imho if the incentives are right, an optimistic rollup should never see a dispute), I think the most important thing for rollups is data availability

**agusx1211** 10:38
also all research for the evm is important, because rollups are still instances of the same evm, thus are vulnerable to the same problems of state bloat, not at the same extent because we can somewhat rely on having at least 1  honest watchtower (also we can have multiple parallel rollups), but the current evm limitations are still there

**.vbuterin** 18:58
The "original vision" was actually to try to reduce the distinction between calls and transactions

**.vbuterin** 18:58
Which eg. account abstraction is aiming to do; basically try to get down to the point where ideally a transaction is just a top-level call

**.vbuterin** 19:00
So there is a bit of a fork in the road here; to go down that path or to make these two different types of call


### 2021-02-25

**sky.cactus** 04:41
Thoughts on removing `tx.origin` as part of the graveyard cleanup?  Are there any legitimate uses of it, or is it just used by people who have poorly designed mechanisms that want to limit the set of people who can attack their system to "miners"?

**sky.cactus** 04:42
Maybe <@619357961923330051> has something, since you seem to have a knack for coming up with semi-legitimate uses for all of the worst EVM features.  😬

**prestwich** 16:11
it's the only way to reliably restrict contract calls to EOAs.

**prestwich** 16:11
`require(msg.sender == tx.origin)` is widely deployed

**sky.cactus** 16:11
What is a *legitimate* reason for wanting to do that?

**agusx1211** 16:12
Is there a real case for restricting calls to only EOAs beyond security theatre?

**sky.cactus** 16:12
I believe the other is "saves a bit of gas on event emission" for rollup type stuff.

**sky.cactus** 16:13
FWIW, that gas *can* get a bit expensive for calls with a lot of attached data.

**sky.cactus** 16:13
I'm not convinced it is worth retaining "EOA only" mechanics for on its own though.

**agusx1211** 16:13
why is it useful for rollups?

**prestwich** 16:15
what are "legitimate" and "real" use cases?

**prestwich** 16:16
we can objectively say that it's widely deployed. clearly many devs want to deploy these use cases

**sky.cactus** 16:16
A rollup client needs to look for all calls to the rollup contract so it can collect transactions to roll up.  This means that either all rollup transactions submitted to mainnet need to be fired as an event (which can be watched for), or all rollup transactions need to be submitted *directly* to the contract by an EOA, or the rollup chain needs to trace every transaction looking for subcalls.

**sky.cactus** 16:16
There are *many* things that are deployed to mainnet that are good for dapp developers and bad for their users.

**sky.cactus** 16:17
As core devs, IMO we should generally prefer protecting users over protecting dapp interests.

**agusx1211** 16:17
Yep I follow that on rollups, but why tx.origin? can't smart contracts also post transactions on the rollup contract?

**sky.cactus** 16:17
So when an opcode is *only* used in a way that is dangerous to users (because they are not security experts), it doesn't bother me if a change to it breaks some apps that ignored all of the security advise saying "don't do this!"

**pipermerriam** 16:18
I've never heard a compelling case for `require(msg.sender == tx.origin)` but I'm very open to listening if anyone has one. (and saying devs are using it isn't compelling for me)

**agusx1211** 16:18
sure but this particular case is a little of a "fake feature", because anything that you can do with contracts you can also do it with EOAs (if you are a miner)

**sky.cactus** 16:19
This is precisely the problem.  If you allow calls to a rollup from contracts, then the rollup client can no longer just look at top level calls (which are easily inspectible as they are part of the block body).  To find that call they need to search the call tree (via a transaction trace) for the call (assuming events aren't emitted with the entire calldata contents).

**prestwich** 16:20
many pooling contracts are using it to e.g., flag things for human review. this is good for both devs and users

**agusx1211** 16:20
ohh that's interesting, it would meant the rollups is practically running an eth light client instead of using the information on the rollup contract, a little hacky but fair enough

**pipermerriam** 16:20
There was a "puzzle" contract a while ago that had a nice `require(msg.sender != tx.origin)` so that you had to proxy your interaction to solve it.  that was fun...

**agusx1211** 16:21
humans can use smart contracts and bots can use eoas

**sky.cactus** 16:21
I think most rollups don't store the transaction on-chain, it is too expensive.

**sky.cactus** 16:21
Can you explain how this works?  I'm not familiar with it.

**prestwich** 16:22
Log an event with the contract caller's address so that a human can choose whether to add it to an administrative blocklist, but bypass both the log and the blocklist check if it's an EOA. This represents a commitment from devs to users that they cannot block EOAs

**agusx1211** 16:22
what about storing or emitting a hash of the transaction?

**prestwich** 16:29
This is a bit of a reductive position. Smart contracts exist to resolve n-party coordination problems by committing to specific behaviors by all parties. A miner can definitely _not_ do that

**prestwich** 16:29
another in-the-wild usecase:
- prevent a YFI-style vault from farming your yield farm. A miner certainly can't achieve the same result as a YFI vault, and it is legitimate to want to slow roll your rewards to EOAs

**lightclient** 16:30
rollups must store txs onchain, otherwise it isn't a rollup (they usually do as calldata though and merklize the calldata to put in storage)

**agusx1211** 16:32
That's true

**sky.cactus** 16:32
Sorry, I should have been more clear.  Most rollups don't store transactions in state.

**sky.cactus** 16:34
This contributes to the "contract wallets are not widely supported" problem we have that is hurting contract wallet acceptance.

**agusx1211** 16:34
I wonder how account abstraction plays with that kind of assumptions, because even today assuming 1 EOA = 1 party is not really safe

**sky.cactus** 16:34
And contract wallets not being supported drive users to use EOAs, which cannot be as secure as contract wallets.

**prestwich** 16:35
yeah, it's not safe as a map for 1 human. but it is the only reliable indicator of "not a contract"

**prestwich** 16:35
all other indicators can be trivially evaded

**sky.cactus** 16:35
We actively *don't* want to support "not a contract" behaviors.

**sky.cactus** 16:35
Because we actively *want* people to be able to use contract wallets everywhere.

**sky.cactus** 16:36
Account Abstraction being the canonical example of that desire fulfilled.

**prestwich** 16:36
but dapp devs do want not-a-contract behaviors. we can see that they are widely deployed in systems that handle 9-10 figures

**prestwich** 16:37
I'm not arguing against contract wallets or abstraction. I'm arguing that delegitimizing dev decisions is maybe not the right way to approach this change

**sky.cactus** 16:38
I can definitely appreciate the argument that this is a somewhat opinionated change.

**prestwich** 16:40
https://github.com/harvest-finance/harvest/blob/93128a550de5c9326319098d6e7ffddc9acfc0eb/contracts/AutoStake.sol#L49-L59

**sky.cactus** 16:40
I believe we can safely assert that contract wallets *can* be more secure than EOAs.  If we see dapps routinely making choices that hurt user security or prevent users from behaving securely, and we can make a change to the protocol that takes away that power of choice from dapps, I don't think it is unreasonable to make such a choice.

**prestwich** 16:41
I think the implicit assumption there is that EOA-gating is a significant factor in smart contract wallet adoption. Doesn't seem like an accurate assumption

**prestwich** 16:42
If you're interested in convincing users to use smart contract wallets, you should probably focus on making them cheaper to deploy and cheaper + easier to interact with.

**prestwich** 16:42
I've been using smart contract wallets since Mist. The main reason I choose to avoid them is that they add operational overhead and expense, not compatibility with apps

**prestwich** 16:44
Have we done any market research about why people don't use smart contract wallets?

**sky.cactus** 16:47
If we assume those are the first barriers to contract adoption (likely true!), we'll still run into the barrier of dapps not supporting contracts once be bust through those.

**prestwich** 16:51
this seems like a problem that gets solved when users ask devs why they can't use the application

**prestwich** 16:53
as a side note, the harvest use case does not break smart contract wallets

**agusx1211** 16:55
The hardvest use case can be bypased by spawning child contracts, right?

**prestwich** 16:56
the harvest use case is "flag potentially problematic behavior for dev response"

**agusx1211** 16:56
I get what's your point, but I still think this is a big anti-pattern

**agusx1211** 16:56
you don't need on-chain tools to raise flags to a dev team, you just need a node an a script

**sky.cactus** 17:01
It is essentially a gas optimization of a node script.  🙂

**prestwich** 17:02
the commitment to users that they can't be blocked is also important

**agusx1211** 17:03
yes but they only have to do that because they are adding a bunch of "fake protections", that's why imho is an anti-pattern

**sky.cactus** 17:04
Contract wallet users get no such guarantees.  😢

**agusx1211** 17:04
if a contract wants to farm on harvest, it can do it, it's a little harder but nothing else, and it causes a bunch of problems along the way

**prestwich** 18:36
that's not quite right. they bear the expense of deploying a new contract at each interaction

**agusx1211** 18:42
Ephemeral proxy contracts can be very cheap, 100k gas or less

**prestwich** 18:56
that's $30

**sky.cactus** 18:57
Im a bit surprised it is 100k.

**agusx1211** 19:02
I am not saying it's free, I am just saying it can be done and well, if you need to create 100 proxies in the process it's only 3000... if that's what it takes to break the app then it's an anti-pattern.

**agusx1211** 19:04
Yep, depending on the context you can use very tiny proxies, I am basing the 100k figure off the pine finance proxies, but it depends https://github.com/pine-finance/contracts-v2/blob/optional-fee/contracts/libs/Fabric.sol

**prestwich** 19:06
well, my point is that one of the main barriers to user adoption of smart contract wallets is "spending $30." and that "spending $30 100 times without guarantee of return" is a useful barrier to abuse. you're arguing to remove the barrier to abuse, without removing the barrier to user adoption

**sky.cactus** 19:07
The barrier to adoption is solved by different people, and can be solved in parallel, before, or after breaking tx.origin.

**prestwich** 19:08
also, I think you're misreading the harvest blocklist functionality when you say that it can be evaded by making proxies 🤔

**agusx1211** 19:08
to be clear, I am not arguing for removing the opcode, IMHO we should always keep retro-compatibility as long as it's possible. My argument is that I've never seen tx.origin being used outside an anti-pattern.

**prestwich** 19:11
then we agree that contract wallet adoption issues are generally unrelated to `tx.origin`?

**prestwich** 19:13
then we're actually arguing about what is an anti-pattern. and we will likely not agree on that

**sky.cactus** 19:48
I believe that contracts blocking contract callers is another barrier to adoption that we'll run into after the current barriers, but I do agree that the current barriers dwarf that by quite a bit.


### 2021-02-26

**.vbuterin** 14:05
Killing refunds is an EIP: https://github.com/ethereum/EIPs/pull/3298

**.vbuterin** 14:06
Yeah I think the biggest barriers to SC wallet adoption are (i) abstraction issues (can't put validation in the pre-gas-payment-commitment logic), and (ii) higher gas costs

**.vbuterin** 14:06
Of course, a solution to (i) would also greatly mitigate (ii)

**timbeiko** 14:08
Do you want it discussed for London inclusion? If so, can you open a quick issue here: https://github.com/ethereum/pm/issues/

**.vbuterin** 14:09
Done!

**timbeiko** 14:09
Thanks!

**.vbuterin** 14:11
What fork would a SELFDESTRUCT behavior change be conceivably good for (I'm thinking replace the opcode's behavior with "send entire remaining balance to target as a call and do nothing else")? Shanghai? I also remember this channel had the idea of fixing the block number very early but making it reasonably far in the future

**vorot93** 14:12
why not disable selfdestruct outright?

**.vbuterin** 14:12
Because neutering it breaks less functionality, and I would also add that in the future a "send all" operation is a legitimate behavior

**.vbuterin** 14:13
For example, smart contract wallets post-EIP-1559

**.vbuterin** 14:13
post-EIP-1559 you can't predict exactly what fee you'll pay, so the "neutered self-destruct as send-all" would help accounts full-clear their balance

**.vbuterin** 14:14
I'd argue it is a prerequisite for a verkle tree change, because any tree structure change becomes considerably simpler if we don't have to worry about the possibility of an arbitrary number of storage slots being zeroed out

**sky.cactus** 16:26
This argument puts me strongly in `SELFDESTRUCT => SENDALLETH` camp.

**vorot93** 19:18
we should *not* reuse the opcode imo

**pipermerriam** 20:46
What happens when execution hits the current opcode as it exists in contracts right now?  Can you elaborate on what you mean by this?


### 2021-02-27

**sky.cactus** 04:54
I believe <@!329594653097721856> is arguing that it should become an invalid opcode and revert/assert essentially.

**sky.cactus** 04:55
My counter to that is that `SENDALLETH` does a subset of what `SELFDESTRUCT` does, and there is value in adding a `SENDALLETH` opcode, so it is strictly better (IMO) to have `SELFDESTRUCT` become `SEND_ALLETH` than to make `SELFDESTRUCT` assert and then add a new opcode for `SENDALLETH`.

**sky.cactus** 04:56
It will make it so people who are using `SELFDESTRUCT` today to sweep an account will still be able to do so (at higher gas cost), so we will break fewer people.

**_shemnon** 16:21
I would support a layered approach.  For one fork or so both SELFDESTRUCT and SENDALLETH work, and solidity exposes their sendalleth mapping and marks selfdestruct as a lint error.  After a transition period either selfdestruct becomes an invalid call, a no-op, or a SENDALLETH.  For the last option we would want to add contract scanning code that would make _new_ deployments with SELFDESTRUCT fail.

**_shemnon** 16:21
But what's tricky is that eth has never removed an opcode or precompiled contract, so it's unexplored territory.

**_shemnon** 16:23
Maybe the cost of a SELFDESTRUCT could be increased to a higher cost.  Combine this with the option of SENDALLETH, eliminating refunds, and Solidity lint errors we will get _mostly_ there.  But the state delete still poses a verkle trie risk.

**timbeiko** 17:32
Sharing for visibility: https://ethereum-magicians.org/t/eip-3300-phase-out-refunds/5434

Alternative to straight up removing refunds, which reduces their amount over ~1 year

**vorot93** 18:49
Basically GasToken holders upset that they won't abuse the network anymore

Boo hoo

**_shemnon** 18:55
I think a gradual incentive to clear out the inventory is better than a deadline and the preceding fire sale. I expect we would see more state cleanup in the gradual scenario.

**vorot93** 18:59
I do think we should get it, and then reGenesis done as soon as possible

**evanvanness** 19:00
why do you think so?   my intuition is we get more cleanup if it's not phased out

**vorot93** 19:03
State size is a red herring here anyway. We should optimize it through other means anyway, for which selfdestruct phase out may be a prerequisite

**vorot93** 19:04
So the sooner certain EVM vestiges are gone, the sooner we can do reGenesis and cut a lot of complexity from the clients

**timbeiko** 19:07
Generally agree, although 1m blocks (~1y) seems _very_ long, especially given the "advance warning" w.r.t. this actually hitting mainnet. IMO if we're planning to, say, have another upgrade around Q4/Q1, we should aim to have the refund at 0 by then, and then we can maybe simplify a lot of code on the next fork.

**timbeiko** 19:08
So, in other words, ~1 year from today seems fine, but not ~1 year from London hitting mainnet 😅

**vorot93** 19:08
Need reGenesis to simplify, mind you

**vorot93** 19:08
We have block history to execute

**.vbuterin** 19:08
I feel like "regenesis" is combining together multiple concepts that are best separated...

**.vbuterin** 19:09
If we just want clients to be able to sync from block 11m and forget about history, that's one thing

**.vbuterin** 19:09
Zeroing out the state is another thing

**.vbuterin** 19:09
Strictly speaking we need the first, not the second

**.vbuterin** 19:09
(though I see value in both eventually)

**vorot93** 19:09
You mean shadowing and reconstructing from witnesses?

**.vbuterin** 19:09
yeah

**vorot93** 19:10
Yes, this thought occurred to me too

**.vbuterin** 19:11
Actually, the merge is already a natural regenesis in the first sense of the word (forgetting all previous history, at least on the eth1 side)

**vorot93** 19:11
Technically, first may be very quick to implement, just need to have standardized snapshot format

**.vbuterin** 19:11
right, just need to put the state on bittorrent in some standard format

**vorot93** 19:11
(I suspect it may be that turbogeth will propose one as pioneer, who knows)

**vorot93** 19:13
We have it on bittorrent already, but it's just libmdbx database, so cannot be deterministically reconstructed

**vorot93** 19:13
used in our bittorrent sync

**vorot93** 19:15
We do have a prototype of rlp+raw deterministic format which is geared towards batch packing and quick random access


### 2021-02-28

**.vbuterin** 01:45
https://twitter.com/n2ckchong/status/1365828206889082883

Do you think this is causal? 🤣

**jgm** 09:59
[attachment: correlation.png]

**vorot93** 16:00
We may never know, but does it matter?

Consider this an omen that selfdestruct needs to go 😅


### 2021-03-01

**gcolvin** 23:10
The only suggestion I would make at this point is to treat the arguments to MLOADFP  and MSTOREFP as two-complement signed integers, so that memory can be addressed both above and below the FP.


### 2021-03-15

**vorot93** 20:08
small question: why do we have 256-bit types everywhere? I think just about everything can *easily* fit into 128-bit numbers, and Rust has native `u128`

**chfast** 21:34
Do you ask if there are real values that require 256 bits?


### 2021-03-16

**sky.cactus** 03:39
You aren't alone in wishing there were more types, particularly hardware native types like 64-bit.

**vorot93** 03:40
Well, yeah 🙂 and if there are none, we should scale the types back

**sky.cactus** 03:40
There are some EIPs out there that want to constrain some types to 64-bit or 52-bit like gas limit, nonce, etc. (things that will never possibly exceed 52-bits).

**vorot93** 03:41
why 52-bit tho?

**sky.cactus** 03:42
The largest safe integer that can be exactly stored in a 64-bit floating point.

**sky.cactus** 03:42
Meaning, you can count from 0 to 2^52 with a double and not miss any numbers.

**sky.cactus** 03:42
After that you start having holes.

**sky.cactus** 03:43
This matters because some languages (JS) only have doubles.

**sky.cactus** 03:43
(technically they now also have unbounded size bigints, but the characteristics of them are very different)

**sky.cactus** 03:44
And you can only send "numbers" over JSON and JS interprets all JSON numbers as doubles.

**sky.cactus** 03:44
So... thu more places you can fit things into 52 bits the easier it is for JS integration.

**vorot93** 03:53
JSON strikes again

**vorot93** 03:53
all the more reason to drop jsonrpc lol

**sky.cactus** 04:00
GRPC wouldn't solve this particular issue.

**sky.cactus** 04:01
JS still doesn't have integers except for the new `bigint` which is an unbounded size integer and thus different to work with and significantly slower than a 52-bit integer.

**chfast** 15:40
The `2^52` is mostly a smile towards JavaScript, but you can safely use `i64` for implementation. But it may have some other limiting properties. E.g. for the current `2^63` gas limit the max call depth is ~1500 (because of the 63/64 rule and the call cost). But maybe with `5^52` the max call depth is < 1024 therefore we don't need strictly enforce the 1024 hard limit.

**chfast** 15:41
The 256-bit `ADDMOD` and `MULMOD` is pretty handy for EC crypto stuff.

**chfast** 15:43
<@!329594653097721856> if your concern is implementing `u256` then I have C++ library which can be later ported to Rust. I mostly tune it for LLVM or fix LLVM from the other side, so it should play nice in Rust too.

**vorot93** 15:44
we do have U256 and U512 by Parity, but I figured we could move to use native instead


### 2021-03-20

**vorot93** 14:19
stupid question: why did we create RLP, and not pick, say, XDR (Stellar uses it)?

**mariusvanderwijden** 15:22
XDR does not support uint256 afaik

**.vbuterin** 20:23
the practical answer is that RLP was designed as a more sane replacement for DER encoding which Bitcoin used, which is horrible and has special cases and unneeded features all over the place


### 2021-03-28

**tinaslt** 12:27
Hey guys, In the EVM definition doesn’t specify where is it launch ??


### 2021-03-29

**_shemnon** 14:56
pc=0?


### 2021-04-01

**pipermerriam** 00:10
Idea for a step towards removing GAS: https://ethresear.ch/t/new-opcode-gasmeter-as-a-step-towards-removing-gas-and-gas-observability/9067

**gcolvin** 15:58
I've re-opened the EVM working group for longer-form discussion of EVM work.

https://ethereum-magicians.org/t/evm-evolution-working-group-formation/3218/3


### 2021-04-14

**wjmelements** 22:37
Since CALLCODE has been largely supplanted by DELEGATECALL it might be relatively harmless to deprecate it


### 2021-05-02

**pipermerriam** 23:38
This would be a good research project for someone to do who's interested in getting into protocol development.  It would be cool to know what transactions if any have used CALLCODE anytime recently.

**pipermerriam** 23:38
as well as what contracts still have it in their code...


### 2021-05-03

**s1na** 12:03
A while ago I was tracing the tip of the chain for a week or two and found a handful of contracts still using CALLCODE (e.g. `0x3885b0c18E3C4aB0CA2B8DC99771944404687628`). I'll start the script again to see if there are more of them

**.vbuterin** 18:56
Is that just a callcode forwarder?

**.vbuterin** 18:56
hmm, it's got 250 ETH stuck inside it

**.vbuterin** 18:59
What happens to the code execution of these contracts if you just make CALLCODE have the same functionality as DELEGATECALL?


### 2021-05-04

**vorot93** 08:45
that one was deployed from shapeshift address
https://etherscan.io/tx/0x133b64018ed1a443d6a2b85ebe98992935ed288ed4c5931a56bd17df8c1aef3c

**vorot93** 08:45
maybe just write them a letter and ask nicely to move ETH somewhere else?

**vorot93** 08:46
no need to scar the protocol if we can solve it offline 🙂


### 2021-06-10

**albusdompeldorius** 10:18
I've been thinking about how to get rid of SELFDESTRUCT lately. Would it be a good idea to at least ban deployment of new contracts that contain the opcode? Or, if EIP-2937 (SET_INDESTRUCTIBLE opcode) is implemented, making it mandatory for new contracts to have SET_INDESTRUCTIBLE as its first byte. That way, we won't break existing contracts. A complete removal or neutering could be implemented later.


### 2021-06-11

**sky.cactus** 02:33
Contracts arent currently validated at deploy time, it is just data.

**sky.cactus** 02:34
Having a mandatory first byte is possible, but there are some contracts that are literally just data storage contracts that would stop working.  Also, any contracts that aren't deployed but whose address is already calculated may run into problems.


### 2021-06-16

**pipermerriam** 17:43
Probably not viable to ban new deployments without something like EthereumObjectFormat (see <#706868829900505180> channel) being live which isn't happening anytime soon.  Also probably worth watching the recording of this morning's "State Expiry" call.  SELFDESTRUCT is briefly covered towards the end of the call.  Not a lot of new information but relevant.

**pipermerriam** 17:45
Current path that seems most valuable to explore is what happens if we redefine the opcode to be UNCONDITIONAL_SEND (it transfers full ETH balance and does nothing else).  What breaks?  What possible security holes does this leave us with if the assumption that contract code/nonce/state are cleared is broken.


### 2021-07-03

**albusdompeldorius** 12:53
Here is the first update on the impact analysis of neutering `SELFDESTRUCT`: https://hackmd.io/@albus/HJ6EBiTn_
Feedback is very much appreciated. Also, please let me know if I should add anything to the TODO list at the bottom.


### 2021-07-04

**.vbuterin** 13:25
Thanks!

**.vbuterin** 13:25
I think the key thing to figure out is, for those contracts that have `SELFDESTRUCT`, what do they use it for?

**.vbuterin** 13:25
So here's one quick-pass thing that you can do: identify how many contracts that are destructible, that were created with `CREATE2` (and so can conceivably be recreated at the same address)

**albusdompeldorius** 13:41
Thanks for the feedback! Checking for redeployable contracts are already on my TODO list, and is definitely one potential use case that will no longer work after neutering selfdestruct. I will search for such contracts once I have extracted data about how the contracts were deployed.


### 2021-07-06

**norswap** 12:11
one possible mitigation to losing redeployable contracts would be to leave some time for contract owners to redeploy a forwarding contract before implementing the neutering, right?

**albusdompeldorius** 12:29
Yeah, I guess so. Someone could even make a tool to do the job automatically in cases when the contract can be redeployed with arbitrary new code.


### 2021-07-08

**albusdompeldorius** 10:54
Quick update: There are a lot of destructible contracts created with `CREATE2`, and so could be conceivably be recreated at the same address, but most of them are false positives (such as Chi Gastoken). See here for details: https://github.com/adompeldorius/selfdestruct-analysis under "Redeployable contracts". One way forward is to manually discard most of the false positives and see whats left. Another thing I will do is to analyze the cases where redeployments have happened in the past, which is a much simpler task, but then we will miss the contracts that are able to redeploy but hasn't done it yet.


### 2021-07-10

**.vbuterin** 01:44
Chi Gastoken is being broken by London anyway

**.vbuterin** 01:44
So no need to worry about them

**.vbuterin** 01:44
> One way forward is to manually discard most of the false positives and see whats left.

**.vbuterin** 01:44
This would be interesting to see!


### 2021-07-15

**albusdompeldorius** 16:04
Update: It turns out that neutering SELFDESTRUCT creates a security risk in at least one contract. Check out the analysis here, under PineCore: 

https://nbviewer.jupyter.org/github/adompeldorius/selfdestruct-analysis/blob/4647fef99e2aa0a2031b997f3166f07dfa68d7cb/analysis.ipynb

**elyx0** 16:10
```
 the possibility of a SELFDESTRUCT deleting many storage slots and then a contract being created at the same address and reading those same storage slots in a subsequent transaction
``` wait it's possible to redeploy a new contract and get a new address that's the same as the previously destructed one?

**vorot93** 16:27
```
Allow selfdestructing a contract if it was created in the same transaction, and neuter SELFDESTRUCT in all other cases.
```

No more corner cases in EVM please

**sky.cactus** 17:09
Yes, if you make arrangements for it.

**pipermerriam** 17:10
I still think it's a good idea for us to explicitely list out the bad solutions as options even if they are known to be problematic, so that we can write down why they are problematic and not do them.


### 2021-07-19

**wjmelements** 23:28
I want selfdestruct because via create2 I can use it to upgrade a contract without using SLOAD+DELEGATECALL. This is the superior upgrade pattern since Instanbul, and it got better in Berlin.

**wjmelements** 23:29
This is desirable behavior. I don't want to have to reset storage if I recreate it in the same transaction. See https://eips.ethereum.org/EIPS/eip-2936


### 2021-07-21

**.vbuterin** 06:44
what's wrong with SLOAD + DELEGATECALL?

(btw the Verkle tree EIP actually makes it significantly more gas-efficient, because the SLOAD would only have to pay 200 gas if it's in location 0...63)

**vorot93** 07:06
Superior for you maybe, but vastly inferior from Ethereum implementation perspective

The sooner we get rid of selfdestruct the better

**.vbuterin** 13:10
I think it's reasonable to try to create a better alternate workflow for people who want some form of upgradeability

**.vbuterin** 13:12
eg. one option would just be a `SET_CODE_ADDRESS` opcode, allowing contracts to store their code at a different address 🤣

**.vbuterin** 13:12
And then SELFDESTRUCT could be mapped to `self.code_address += 1`

**.vbuterin** 13:13
hmm, though actually that would be confusing because then code read in codecopy and code executed in a call would be different

**albusdompeldorius** 15:10
How so? I'd presume you would have to look up the code at `contract.code_address` when using CODECOPY.

**wjmelements** 20:01
SLOAD+DELEGATECALL is a lot of gas since Berlin

Most proxies don't use storage location in the range 0-64.

**wjmelements** 20:05
> Superior for you maybe, but vastly inferior from Ethereum implementation perspective

Gas costs say otherwise. Indirection is much more burdensome according to the measurements supporting 2929.  Much better to replace the code directly to save the SLOAD+DELEGATECALL overhead for all users.


### 2021-07-22

**vorot93** 05:25
Gas costs are a virtual entity that does not currently reflect implementation complexity

**wjmelements** 17:37
Right, they reflect estimated computation, which is more important.

**pietjepuk** 17:41
Don't forget about storage costs (which all this is really about)

**vorot93** 17:52
Selfdestruct with negative gas cost does not

**wjmelements** 17:52
I started a SET_CODE EIP in 2019 but never finished it

**wjmelements** 17:53
That's tiny and addressed in London. Much larger is the aforementioned savings on every contract access by skipping SLOAD+DELEGATECALL.

**vorot93** 17:54
And selfdestruct is still far heavier on the node than sload and delegatecall

**vorot93** 17:54
In fact, it's the single worst opcode that EVM has

**wjmelements** 18:02
You're going to have trouble convincing me the 5 billion+ gas saved by using self destruct to upgrade https://etherscan.io/address/0x0000000000007f150bd6f54c40a34d7c3d5e9f56 in https://etherscan.io/tx/0x1626c89c81407dafa32589074cc99d17179f3c8209f44f4ad90f23f879e60fcf is less impactful than the added difficulty from code mutability when you don't even reference the advantages of immutability in your argument. Your case is focused on how hard it is for you to write that code, but I don't care about you; I care about the thousands of nodes that need to validate the millions of transactions I am going to do.

**vorot93** 18:07
I don't have to convince you of anything. You are the epitome of special interests and lobbying on AllCoreDevs and in this Discord. If you had your way, we would have had gas tokens in Ethereum platform just because you hoarded millions of those.

The fact that you are even allowed to attend is the largest sign of governance failure in this community I've seen to date.

**wjmelements** 18:18
If I had my way, I would have obsoleted all of my gas tokens to save your headache and reduce the burden on the network, but that was your least favorite of my proposals iirc.

**vorot93** 18:28
May I refresh your memory?

https://github.com/ethereum/EIPs/pull/3322

2 options:
- you seriously wanted to have gas tokens right in Ethereum protocol, because you wanted a "compensation plan"

https://ethereum-magicians.org/t/eip-3298-removal-of-refunds/5430/3

- you made an intentionally bogus EIP, with the goal of stalling removal of refunds

Either of these mean that you should not be allowed anywhere close to ACD, especially since you are not a client developer anyway.

**wjmelements** 18:34
Of course I remember. 3322 would have obsoleted my gas tokens. You're only trying to censor me because your arguments are bad and you hate me for showing you so. Ultimately I failed to preserve elasticity only because elasticity was deemed too risky to remain in London, and for no other reason. The issues I raised regarding gas incentives resulted in a better solution, which was adopted without my opposition. You don't need to be toxic; we're all in this together.

**vorot93** 18:36
So you made an intentionally bogus EIP then to stall consensus.

Worse for you.

**wjmelements** 18:39
Not true. I still think it's great, and would support it again with changes to block gas limit. A lot of the opposition to 3322 in the call was centered around attaching the refund to the account, but that's not strictly necessary, and not advisable since most accounts would store zero gas.

**wjmelements** 18:41
Block elasticity is the best part of 1559. I hope some day in the future people will realize we can go much higher than 2x.


### 2021-07-23

**sky.cactus** 06:18
Please keep conversations respectful/civil.


### 2021-08-26

**albusdompeldorius** 12:47
Hi guys! I'm wondering how I should proceed from the analysis I did here: https://nbviewer.jupyter.org/github/adompeldorius/selfdestruct-analysis/blob/4647fef99e2aa0a2031b997f3166f07dfa68d7cb/analysis.ipynb

As I wrote in the analysis, there is an issue with the current proposal to neuter the `SELFDESTRUCT` opcode, in that it opens a security risk to uninformed users of the Pine Finance contract. In short, users of this contract send tokens to an predetermined address called a *vault*. Relayers then trigger a function in the PineCore contract to create a new contract at this predetermined address using `CREATE2`, which executes a trade and then self destructs. Under the current behaviour, it is possible for a user to use the same vault several times. If `SELFDESTRUCT` is neutered, however, this would no longer be possible. In fact, if a user then tried to send tokens to a used vault, anyone could steal the tokens in the vault.

**albusdompeldorius** 12:48
The possible options I see are:
1) Continue with the current proposal of neutering `SELFDESTRUCT`, but inform Pine Finance so they have time to deploy a new contract that doesn't suffer from the same risks, in addition to informing their users about the risks of the existing contract. There could perhaps be other contracts that will be exposed to the same risk.

2) Come up with a proposal that does not create the security risk above. This can be done by either
  a) Implement the full functionality of `SELFDESTRUCT`, but in a way that does not require changing an arbitrary large part of the state. <@!273808422753796097> has suggested a couple of ways to do this, essentially changing which address in the state tree stores the contract state each time the contract is self destructed.
b) Allowing `SELFDESTRUCT` if the contract was created in the same transaction. This solves the issue in Pine Finance, and also gives us the invariant that deployed contracts are immutable. This may also be less complex to implement than 2a). The disadvantage is that it may be more complicated to reason about this behaviour, where `SELFDESTRUCT` is sometimes allowed, compared to allowing `SELFDESTRUCT` in all cases. Also, while this solution solves the Pine Finance case, there may be other cases that break, so further analysis should be done to find out what else might break.

What would be the best way for me to proceed from here? Do we need more chain analysis to help us make a decision? Should I perhaps talk to the developers of Pine Finance?

**sky.cactus** 13:06
Best place is to comment on the relevant ethresear.ch/ethereum-magicians thread on the topic.

**albusdompeldorius** 13:49
Posted here: https://ethereum-magicians.org/t/eip-for-disabling-selfdestruct-opcode/4382/20

**lightclient** 17:07
Does anyone have history on the 2300 gas stipend for `CALL`?

**lightclient** 17:08
Where did that number come from, why include it all, etc.

**sky.cactus** 17:23
In a world where gas costs never change, it was at one time enough for a CALL + LOG plus some data pushed around, but not enough to write anything to state.

**sky.cactus** 17:23
It was before my time, but I think it was a mistake.  I'm not sure if any of the original designers would defend it at this point either.

**lightclient** 17:23
👍


### 2021-09-03

**wjmelements** 23:50
Instead of validating JUMPDEST at contract creation time, why don't we make it a nop and remove the destination checks from JUMP and JUMPI?


### 2021-09-04

**mariusvanderwijden** 07:08
That would allow to jump into data segments

**gcolvin** 21:40
The resulting execution would still be deterministic, but the jumpdests would be pretty useless.


### 2021-09-06

**_shemnon** 02:26
Jumpdests are very useful for static contract analysis. Each "run" can only start at a jumpdest rather than literally any code location. That can allow for pre-execution optimizations such as only incrementing gas at the exit of a run (or branch point with jumpi).  It can be done without jumpdests, but the analysis is much easier and bug resistant if they are there.

**gcolvin** 07:34
<@!403707149043105803>  This EIP would do away with JUMPDEST, sort of.
https://eips.ethereum.org/EIPS/eip-3690

**_shemnon** 13:29
Jump tables are just as useful for run analysis.  Is geth and solidity on board?


### 2021-09-08

**gcolvin** 23:04
Personally, I oppose this.  It speeds up jumpdest analysis, but I want to get rid of it.
 
 Why not just encode the pushdata with the high bit always set, so the bytes can't be jumpdests?

**_shemnon** 23:06
Would we then have to do 7/8ths decompressions?  Or am I not understanding what you are proposing?  Having to bit shift every byte of a push operation would be a loadstone around performance.  IIRC the Push series is the #1 operation by volume.

**pipermerriam** 23:09
Not my expertise (machine code semantics and whatnot), but with EOF and a scheme that does validation of jumps at the time of creation, removing the need for runtime validation, doesn't that get us the "win" we've been looking for?  What does this still leave us wanting?  My understanding was that greg's recent proposal got us this far.

**gcolvin** 23:12
Pretty close, depending on how far we go.... (delete detail...) This is a suggestion that is much simpler and can get in much sooner to fix a know DoS problem.

**gcolvin** 23:15
I couldn't find the histogram, but I think most PUSHn are for very small n, and I'd guess that the work of encoding the immediate data into the 256-bit stack slot would be a bigger performance hit than a looping over a few bytes masking and shifting.

**gcolvin** 23:19
Attached are counts for I forget how many thousand blocks at the tail of the chain some months ago.
[attachment: opcode_counts_sorted.txt]


### 2021-09-09

**_shemnon** 01:35
Interesting how even when grouped as separate operations push 1 and 2 alone are 1 and 2.

**gcolvin** 14:26
If you look at the top operations it's pretty clear that it's a stack machine 😉


### 2021-09-15

**pipermerriam** 17:42
<@!273808422753796097> I would like to connect you and <@!848181786763984926> on the topic of SELFDESTRUCT.  He's done a good bit of digging and research into the current use of the opcode in the context of modifying the behavior to be suitable for the pending changes to state management (verkle tries and state-expiry).  Albus can speak for himself, but I believe he has dug up most if not all of the information we need to make a decision on how to proceed.  "We" just need to consult with him on any additional questions we'd like answers to and probably make the call on what approach looks best given the data he's dug up.

Albus, if you'd like to drop links to your work on this for reference that might be helpful.

**albusdompeldorius** 17:48
Sure!

Here is the report describing the most critical backward-incompability of removing `SELFDESTRUCT` that I could find, which could potentially lead to funds being lost to uninformed users of an existing DeFi contract:

https://nbviewer.jupyter.org/github/adompeldorius/selfdestruct-analysis/blob/main/analysis.ipynb

**albusdompeldorius** 17:49
And here is a minimal modification of the current Verkle Trie proposal supporting `SELFDESTRUCT`: https://github.com/adompeldorius/selfdestruct-analysis/blob/main/verkle_trie_with_selfdestruct_eip.md


### 2021-09-18

**agusx1211** 11:57
Hey guys! I'm one of the guys who founded Pine finance. I'm afk right now but happy to help is pine is being a roadblock here

**agusx1211** 11:59
If our frontend works correctly we should user the same vault for two different orders, even if the orders are identical we also use a salt, so the vaults are different

**agusx1211** 12:00
I can do a deeper analysis later this week tho, btw kudos to Evan for calling this to my attention

**agusx1211** 12:04
Maybe is better to think of selfdestruct as a kill switch for a contract that can only be used once? So instead of not doing nothing it marks the contract as disabled/removed, and no other contracts can be deployed on that address?

**albusdompeldorius** 12:27
Hi, are you saying that the vaults have different addresses when using the front-end? I discovered quite a few redeployed vaults deployed by pinecore; at the time of the analysis ~10% of the deployed vaults were redeployments. Were these vaults created manually without using the front-end?

**albusdompeldorius** 12:33
I'm not certain that this would solve this specific problem. If we neuter selfdestruct, funds sent to a used vault can be stolen by anyone, but if we make selfdestruct mark the contract as disabled, funds sent to a used vault would be locked instead.

**agusx1211** 12:39
Are those redeployments real or just a failed deploy (reverted) followed by a real one?


### 2021-09-21

**.vbuterin** 07:01
Thanks a lot for this <@!848181786763984926> !

**.vbuterin** 07:02
And thanks a lot for coming in here <@!469936733073702915>

**.vbuterin** 07:03
I think there's two proposals for neutering selfdestruct:

1. Make it turn the contract into a stub that cannot be accessed anymore (if we want to do this while preserving the code immutability property, we could accomplish this by eg. overloading the nonce)
2. Make it into just a "send all ETH" opcode

**.vbuterin** 07:05
I personally have no strong feelings to one of these options over the other!

**albusdompeldorius** 08:00
What is your opinion on the proposal where we make selfdestruct just send all ETH, but still allow selfdestructing a contract if it happens in the same transaction as it was created? That solves the issue with pine finance, and you don't need to write anything to the state at all for such contracts.

**albusdompeldorius** 08:10
I believe there is still an issue with pine finance in both your proposals. Funds can be frozen with proposal 1, or be stolen with proposal 2, but I can do more analysis on the extent of the problem, I.e. how much funds could be at risk. It's possible that you are still safe if you use the front-end, instead of interacting directly with the contract though.

**sky.cactus** 08:26
I believe this still leaves us with most of the technical debt that we would like to get rid of.

**sky.cactus** 08:26
Though, one could argue that in such cases the contract would never be written to storage at all, so maybe it is acceptable?

**albusdompeldorius** 08:41
Yeah, that's what I was thinking. You don't have to deal with deleting unbounded state, or having different versions of a contract in the state, since nothing is ever written to state. You get the property that contract code is immutable once it is written to the state. What other technical debt is there that we would like to get rid of? There is of course more implementation complexities with this proposal compared to just neutering selfdestruct, since it creates a corner case, but my suspicion is that this complexity is relatively small compared to the situation today.

**sky.cactus** 08:47
In general, the preference is to come up with solutions that delete technical debt without adding any additional debt.  If this is the *only* option then I can be convinced that it is better than the status quo, though I'm skeptical of that because in general existing technical debt has lower cost in this space than new technical debt (since it is a sunk cost).

**albusdompeldorius** 08:55
Couldn't you argue that this proposal is a strict removing of technical debt since it removes a part of SELFDESTRUCT, namely the part where you are allowed to destroy a contract that existed before the current transaction? The same way that turning selfdestruct into a SEND ALL ETH   opcode is a strict removing of technical debt since it removes most (but not all) of the existing functionality.

**.vbuterin** 09:55
Interesting! Though it does add complexity compared to removing it outright

**.vbuterin** 09:55
I could be okay with doing something like that as a temporary feature with a 180-day limit if it helps pine people move to a new version

**.vbuterin** 09:58
The other reason why it's not perfect is that it still injects a hole into the code immutability invariant, and there's the possibility that there's some attack using that exception against applications that depend on code immutability (not yet sure how this would happen, but exploits are always really surprising so it's good to be careful)

**albusdompeldorius** 10:38
If we are eventually going to remove the feature anyway, perhaps it isn't worth doing the intermediate step. There is no need for pine users to migrate to a new version, they just need to make sure to use different vault addresses each time after selfdestruct is neutered. This should be (and perhaps already is, <@469936733073702915> ?) enforced by the front-end.

**albusdompeldorius** 10:43
Also, IIUC, funds lying in vaults at the time of the hard fork are NOT at risk, since it would still be possible to create a contract at the same address  as a contract that selfdestructed before the hard fork.

**0age** 10:50
Fantastic analysis <@848181786763984926>

**0age** 10:50
Surprising how few accounts have redeployed contracts

**0age** 10:52
I really like the proposed solution of “Allow selfdestructing a contract if it was created in the same transaction, and neuter SELFDESTRUCT in all other cases” — enables one-time-use deployments with dynamic execution

**0age** 10:54
Smart wallets with no code at rest (nothing to hack!) that can perform very flexible logic

**0age** 10:56
Though if it’s just a temporary measure then I’m not sure even that makes much sense… the uncertainty around the fate of the opcode already deters innovation there, obviously that will be amplified if there’s a ticking clock on it’s lifespan

**albusdompeldorius** 11:18
I suppose you could probably get the same effect using a combination of CREATE2 and DELEGATECALL.

**0age** 11:26
You could get something pretty close, but at a much higher gas cost and with _some_ code at rest

**agusx1211** 11:26
I will double check later today, but unless we have a big bug it's already enforced on the front end

**agusx1211** 11:28
for Pine not to break is only important that the contract can be recreated if the initial create was reverted, but afaik this behavior is not going to change because it's not related to selfdestruct at all

**albusdompeldorius** 11:52
I believe these are real contract creations. For instance, here is an address that have had 9 redeployments: https://gist.github.com/adompeldorius/2acf402c384cbcf96d53f1d401968f3e

**albusdompeldorius** 12:02
Why much higher? Because of the delegatecall? I'd suspect that would be minimal compared to the cost of creating the contract.

**0age** 12:03
You still have to deploy the contract you’re delegatecalling into, though!

**albusdompeldorius** 12:06
Yeah, I meant a minimal increase in cost.

**agusx1211** 21:42
oh makes sense, this seems to be an edge case. If the transaction is sent with just enough gas the contract creation succeeds but then the token transfer fails, leaving the contract to self-destruct anyway (but without moving the funds)

**agusx1211** 21:43
so it would become risky too do a transaction on that edge case, I could tell the current team maintaining the project to add some big safety margin on the gas limit estimations, but I wonder if this wouldn't be possible with the existing orders using the execute method

**agusx1211** 21:43
good find btw


### 2021-09-22

**vorot93** 05:18
Proposal 1 = add _yet another_ piece of logic into consensus-sensitive code

**albusdompeldorius** 06:15
If selfdestruct were neutered (turned into a SEND ALL ETH opcode), would it then be possible to do the attack were a relayer uses just enough gas to create the vault contract, but not execute the order, and then in the next transaction call the vault contract directly with a custom calldata that just sends the funds to themselves? Would this affect ALL funds lying in vaults?

**albusdompeldorius** 06:28
One fix would be to add a check in each vault contract that ensures the caller is pinecore, but that would probably mean a new version of pinecore.

**agusx1211** 09:12
I think it wouldn't, because if the trade doesn't happen the whole transaction reverts, including the initial create

**agusx1211** 09:12
the issue with cancel is that doesn't happen, I mean the revert

**albusdompeldorius** 09:59
Ahh, I see. So IIUC, only users who try to cancel an order with too little gas would have their funds exposed, but this could be prevented by increasing the gas limit in the front-end.


### 2021-09-25

**pipermerriam** 02:29
If you are going to participate in a discussion on this server I will ask that you make an effort to do so in a constructive way.

**vorot93** 05:08
what is not true or constructive in what I said?

**sky.cactus** 05:53
In American English, the phrasing comes off as passive aggressive.  A more neutral wording might be something like:
> I personally prefer proposal proposal 2 because it has lower complexity than proposal 1, and I think it is important for us (Ethereum Core Developers) to minimize the complexity in consensus critical code because it simplifies new clients, reduces the chance of consensus failure, and minimizes technical debt build up.
This phrasing uses positive tone instead of negative by indicating a preference rather than distaste, and it makes it clear that these are your opinions on the matter, and it provides constructive details on why specifically you think the goal you are targeting is an important one.


### 2021-09-26

**Deleted User** 16:00
I had to look up what "passive aggressive" really means. And I am not sure it means what Artem is saying. I found this article (https://www.mayoclinic.org/healthy-lifestyle/adult-health/expert-answers/passive-aggressive-behavior/faq-20057901) I do not want to split hairs here, but I suspect the sentence "Proposal 1 = add yet another piece of logic into consensus-sensitive code" wrote by another person perhaps would not cause such reaction. Maybe Artem needs to change his identity on Discord to try to see if his criticism would be taken differently 🙂

**sky.cactus** 16:13
It is certainly possible that there is pre-existing bias in interpretation.  When I read it, my mental model of Artem says the words in my head projecting my memory of his mannerisms/tone from previous conversations.

**Deleted User** 16:14
I think if we don't get the balance right, it simply means that the real issues and criticism have to be discussed elsewhere - like in that joke - for every official telegram channel there are 10 un-official telegram channels discussing things not allowed in the official channel

**sky.cactus** 16:15
FWIW, I don't fully agree with Piper on this particular instance, but I can see where he is coming from I think (which is why I responded).

**sky.cactus** 16:16
And more on-topic, I agree with the argument I believe was being expressed and also am not a fan of option 1 for the same reasons.

**Deleted User** 16:16
Ok, I suggest that we move on 🙂

**Deleted User** 16:19
I personally think there should be a binary choice - either leave SELFDESTRUCT as it is, or remove it completely. Anything in between does add complexity and should not be any high priority

**sky.cactus** 16:20
Would you still hold that position if we had regenesis of some form (and could drop code from before the selfdestruct neutering?

**sky.cactus** 16:20
Where "regenesis" here means any of the proposals where clients are no longer expected/required to have state or be able to execute blocks prior to some regenesis block.

**Deleted User** 16:23
Main reason to remove SELFDESTRUCT at this point is because it is a very unusual intstruction - it is only efficient if you assume non-flat state layout

**Deleted User** 16:23
in the flat state layout, SELFDESTRUCT can be arbitrarily expensive

**Deleted User** 16:24
unless you use some state shadowing tricks, which increase complexity of the state layout a lot

**sky.cactus** 16:24
SELFDESTRUCT just changing to an opcode that "sends all ETH" would not have that effect, right?

**Deleted User** 16:26
If SELFDESTRUCT does not destruct anything, then it solves the problem of being arbitrarily expensive, yes. Was this proposal 1?

**Deleted User** 16:27
Oh, I see, it is proposal 2

**vorot93** 16:29
by the way, if any particular implementation goes ahead with removal of full validation sync, that would be effectively regenesis right there

**Deleted User** 16:30
another big issue with SELFDESTRUCT which is related to the previous one is that the inverse of it is even more expensive. And the inverse is required when you do reorg on the flat state layout

**sky.cactus** 16:31
Yeah, the most simple form of "regenesis" is to just have all clients have some kind of fast-sync mechanism and agree on a block other than 0 from which it is *expected* people can sync from normally.

**Deleted User** 16:31
I was thinking about making SELFDESTRUCT more like `rmdir` in Unix - it only works if the directory is empty 🙂

**sky.cactus** 16:32
Would that address your concerns?  If you could only SELFDESTRUCT after all of the storage slots were written to 0?

**sky.cactus** 16:32
Wouldn't it be difficult to count all of the set storage slots?

**Deleted User** 16:32
Yes, in that case, the gas cost of SELFDESTRUCT is commensurate with its effect on the flat state

**Deleted User** 16:33
there is an issue of counting storage slots, but I think it is solveable

**sky.cactus** 16:34
Tracking set state feels like unnecessary complexity.  I would rather neuter SELFDESTRUCT personally.

**Deleted User** 16:36
Regarding re-genesis - I have not thought about it for a long time, but hopefully will start again at some point, currently trying to design (yet another) state sync in Erigon 🙂

**pipermerriam** 17:16
Yup, I'll both move on and own that my interpretation involves me attributing "tone" based on my own biases.

**pipermerriam** 17:17
Is there something problematic about the flat state model that makes the approach of using "incarnation counters" to just leave the state behind but start fresh in a new empty state in the next deployment of code to that address.

**Deleted User** 17:31
incarnation counters do work, but they do add quite a fair bit of complexity. Now, for example, as we are introducing state sync, we need to first make sure that all incarnation counters are canonical across the nodes (we did not have that requirement before). Also, incarnations make it trickier to work with the history. So if SELFDESTRUCT is gone, we would be able to not use incarnation counters at least for the current state.

**Deleted User** 17:35
If I were to re-design SELFDESTRUCT, I would make it like `rmdir`, and of course, I would have tracked the storage slot count. But as we stand now, the status quo is probably going to survive for quite a while

**pipermerriam** 17:42
I'm having trouble understanding a route for the `rmdir` to be effective.  If it is "incentive" based then it seems like we end up dealing with gas tokens.  If it has no incentives then I don't see people actually going through the effort to cleanup the state.  And similarly, there's an issue where in many cases it may not be feasible to clean state because it exceeds the size that could be cleaned in a single sweep and thus, leaves the contract in some "inbetween" state that would likely expose security issues, along with making smart contract dev more complex.

Maybe this is only targeted at a small set of use cases?  If there's any material I could read on what this mechanic would look like let me know.  I know everything I just wrote is just my own extrapolation from the concept of `rmdir`.


### 2021-09-27

**sky.cactus** 01:57
I think the idea with rmdir is that if a contract is selfdestructed, you have a guarantee that someone has already done the work (and paid the price) to clean up all storage for the contract first.

**sky.cactus** 01:58
So either the contract doesn't get destructed (acceptable) or it is destructed along with all of its state (acceptable).  You never have a situation where the contract is deleted but the state for that contract is not (unacceptable).

**sky.cactus** 01:58
I don't think this strategy makes any claims at being effective at cleaning up old state in most cases, only that if a contract is deleted it comes with some useful guarantees.

**sky.cactus** 01:58
Not worth the complexity IMO.


### 2021-09-28

**trent_vanepps** 03:37
can you expand on what you mean here?

**vorot93** 04:21
if you just sync state without validating history, then you can remove a lot of code necessary for executing those old blocks

**vorot93** 04:22
if all implementations do it, then we have officially dropped past history, with the earliest available block being regenesis date

**pipermerriam** 05:47
I like this... Need to think on it a bit but my intuition says that if clients had a flag for "--sync-till-height" then you could still execute a full sync by working your way through old versions of the client, using whatever old version last supported that range of blocks.

**pipermerriam** 05:48
In theory that allows client simplification without actually fully removing the ability to do a full sync of you really really care...

**pipermerriam** 05:48
This would effect some of the json-rpc apis that allow execution against old blocks (in archive mode)

**sky.cactus** 14:58
I think this only works if clients at least keep around their legacy networking code.  Geth has been trying hard to do the opposite and drop it.

**pipermerriam** 14:58
right, this might need to exist in some sort of "offline" mode where you feed it the blocks.

**sky.cactus** 14:58
I would rather see block history made available via torrent or something (not part of core protocol, but generally supported/agreed on).  Then each client would let you import from the pre-downloaded history.

**sky.cactus** 14:59
Each client would need a final version that supports the torrent downloaded format of history.

**pipermerriam** 14:59
If clients choose to freeze history in some manner, we'll very likely make it available in a "torrent-like" fashion via portal

**sky.cactus** 15:00
Though, I have never really understood why people feel the need to validate all history personally.

**pipermerriam** 15:00
agreed, but it's one of those things that I still think you should be able to do if you want to

**sky.cactus** 15:00
What ultimately matters is whether or not you are on the same chain as the people you want to interact with.

**sky.cactus** 15:00
And that can be fetched with just a single blockhash and a data provider.

**gcolvin** 16:27
If you can create a node with all of the history, fully validated, you can do lots of useful things more quickly.  Like like scanning or querying all of the transactions.  Or testing code changes by making sure you can still run previous contracts. (I just dropped in here, so ignore me if this is irrelevant.)

**pipermerriam** 16:48
We're pretty far off-topic, lets move this to <#731173407064064011> if there any more discussion people want to have about this idea


### 2021-09-30

**.vbuterin** 09:29
In order for it to work statelessly, filled storage slot counters would have to be committed as part of the state

**pipermerriam** 16:01
I infer that "filled storage slot counters" may mean: a counter that is stored somewhere in the state that says how many storage slots a contract has filled in...

But it isn't clear to me how this is related to the incarnation counter approach.

My understanding of the incarnation counter approach is that we would keep a counter that was incremented each time a contract calls SELFDESTRUCT.  This counter would be used in the function that determines where state is stored in the trie.  The effect is that when a contract calls SELFDESTRUCT all of the old state remains in the trie, but since the incarnation counter gets incremented, that state will no longer end up being accessed since all of the slots will now map to new parts of the trie.  (this all treats hash collisions as things that just don't ever happen)


### 2021-10-01

**.vbuterin** 00:57
Ah sorry I think I was thinking of a different proposal: keep a filled slot counter to enforce the rule that only empty-storage contracts can SELFDESTRUCT

**.vbuterin** 00:58
My problem with incarnation counters is just that they add complexity and we lose the really nice property that a storage key's location in the tree is fixed

**.vbuterin** 00:58
And it's not clear that it has any long-term advantages (as opposed to the mere short-term advantage of avoiding the need to rip off the bandaid)

**vorot93** 06:14
This was a hypothetical discussion, mind you. The priority solution should still be disabling SELFDESTRUCT completely.

**pipermerriam** 13:12
Am I correct in assuming this is motivated by wanting to get rid of both 1: unbounded state clearing and 2: make contact for immutable. Incarnation counters only give us a fix for the first but still allow code to change.?

**sky.cactus** 15:11
Incarnation counters trade one complexity for another, it may be net reduction in overall complexity in some cases (I'm not totally convinced of this), but it is a complexity increase compared to just neutering SELFDESTRUCT entirely.

**pipermerriam** 15:29
I think I've just been looking at it as our best worst option because it isn't clear to me yet that full removal/neutering of SELFDESTRUCT is viable (I'm not saying it isn't, I just haven't seen a path that clearly states that it is).

**sky.cactus** 15:30
Am I correct in assuming your concern with neutering SELFDESTRUCT is that it may break some contracts?

**pipermerriam** 15:38
When we say neuter I am assuming we mean SELFDESTRUCT -> UNCONDITIONALSEND?

**pipermerriam** 15:40
I think the goal is:

- remove the mutability thing around contract code that CREATE2+SELFDESTRUCT introduced
- remove the unbounded state access (from having to clear the state)

**pipermerriam** 15:41
So in the new world, SELFDESTRUCT would just send all ether to the destination address and then stop execution?

**sky.cactus** 15:42
I don't know about stop execution, does SELFDESTRUCT stop execution currently?

**sky.cactus** 15:42
```
SELFDESTRUCT(destination)
token.transfer(destination, token.balanceOf(this))
```
Today, does that transfer the token balance or not?

**pipermerriam** 15:43
looking at py-evm's implementation, yes, it halts execution

**vorot93** 16:48
I'd actually prefer simply undefining selfdestruct as opcode

**vorot93** 16:48
Why is unconditional send a good thing to preserve?

**pipermerriam** 18:08
Loss of funds for existing contracts that implement self destruct is the main thing that comes to mind.  It might be the only mechanism built into a contract to get the money out.  Maybe worth actually exploring to see if we can find such a contract.

**_shemnon** 18:17
Might be cleaner to add opcode validation to the EOF containers (EIP-3670) and make SELFDESTRUCT an opcode that won't validate, then ratchet it up by requiring EOF deployment.  That way old contrats still function.

**pipermerriam** 18:18
This approach is appealing for dropping old functionality, however, forbidding legacy contract deployment might not be viable because some contracts deploy other new contracts... and so forbidding new creation would also have the potential to break existing legacy contracts.

**_shemnon** 18:19
Right, the prohibition would be for "create" transactions (no to address). so existing systems would work as well but no new contracts could come online with it.  (would need to extend to creates from EOF contracts too)

**_shemnon** 18:20
one of the eof EIPS had a compatability table... now I see why it's such a rabbit hole.

**pipermerriam** 18:21
Yeah, now that I've thought on it for more than a few seconds, I see there is still benefit from putting that restriction in place since it helps discourage new contracts that depend on features we want to remove which allows us to chip away at the ones that would/will/do break upon removal of the feature.

**vorot93** 18:38
Yeah, need to check if there's actually many contracts that will get their Ether stuck w/o SELFDESTRUCT

Also ample grace period for migration would mitigate this concern, I think

**vorot93** 18:39
In any case, simply undefining is much better because it doesn't introduce new behaviour, but rather removes previous ones

**vorot93** 18:40
And from the perspective of use, I think it's a good idea to revisit EIP-2929 with access lists

**vorot93** 18:41
Last I looked at tx usage, type 1 transactions were a tiny drop in the ocean of legacy and 1559 transactions

**vorot93** 18:42
For context, my dream would be eradicating SELFDESTRUCT, access lists and state cache from 2200, because that would _greatly_ simplify the layer between EVM and client

**vorot93** 18:47
It's less of a concern for me now because <@583892532644151312> made an amazing job of making a reference Apache-2.0 implementation of execution module in C++, which I ported for Akula

Still, if anyone wants to write client from scratch, dealing with those three is an absolute nightmare of debugging invalid gas metering

**_shemnon** 18:50
Rather than banning what about using the gas schedule to encourage the move?  10% increase at a fork, then 50% increase at each next fork.  Contracts don't entirely break because you can (in theory) throw more gas at the call (unless they gas limit sub-calls).  You could require the sender to pay the penalty, but that quickly devolves into a gas/oil debate again.

**pipermerriam** 19:17
I like the idea of using economic incentives to move people away from features we want to deprecate/remove, but I would like to point out that this is only effective towards things that are being actively used and developed.  Consider something like a time lock contract written four years ago that is sitting "cold" for years waiting to be unlocked in 2025 which relies on SELFDESTRUCT to send the funds back.  We still have to do our due diligence to find these things because economic incentives can't and won't work for this type of case.

**_shemnon** 19:19
So the incentive should not be on SELFDESTRUCT, but on old container formats deploying from a TX or a CREATE call (or an old CREATE from a EOF container)

**_shemnon** 19:21
hence mix and match EOF (an EOF contract CREATEing non EOF code) can get expensive, but if the ratchet is declared when the EOF containers deploy people can't be surprised.

**vorot93** 19:23
Honestly, if someone gets broken by this, it's easier to do DAO-style fork to move the funds than design the whole system around it

**pipermerriam** 19:25
Oh the FUD that would ensue... 😸

**pipermerriam** 19:26
But yes, in the right situation, I could be convinced to get onboard with that approach.

**_shemnon** 19:29
Even without the timelock scenario I feel putting the incentive on the deployment directly from the TX and then from CREATEs within EOF contracts solves a lot of problems we won't be able to predict.

**_shemnon** 19:31
Charge an extra 5k gas or so and double it every 1-2 million blocks.  Perhaps step every 100k or 10k blocks (every day to two weeks)

**gcolvin** 21:52
> ... now I see why it's such a rabbit hole
We dug way, way down this hole years ago and never found the bottom.


### 2021-10-11

**potuz** 11:36
Didn't <@848181786763984926> do a thorough check of this on mainnet?


### 2021-10-14

**jlokier** 11:19
It's said that `SELFDESRUCT` is problematic in a "flat" db representation. I'm working on a "flat" implementation (Nimbus) and it's not obvious to me why `SELFDESTRUCT` is seen as a big problem for the storage layer.

At the lowest db level it's a key-range deletion as opposed to single-key deletion, and both operations are similarly cheap with a db that supports a key-range delete operation.

In particular the cost of a key-range delete is _much_ lower than the cost of individually setting many storage slots to zero.  (Akin to O(1) as opposed to O(n), though that's technically incorrect), so the `rmdir` approach would charge too much gas, not reflecting the true cost of storage updates.

At the level of keeping previous states around until (and if) they are pruned, it's a bit like deleting contract bytecode nothing references any more: Older states refer to it, so it has to be kept around until and unless those states are pruned. I guess keeping track of when to key-range delete is imagined to be the "incarnation counters" implementation approach?

There has to be some implementation complexity, but it seems like a small thing compared with all the other implementation complexity required of a flat-style db with history 🙂

**jlokier** 11:25
I'm wondering if I've missed something important, or is the above about right?

**vorot93** 17:59
the problem was that you have to move all that deleted storage into changesets, and then back if reorg occurs

**vorot93** 18:00
pretty expensive, so we have incarnation counters which "mask" previous versions instead

**vorot93** 18:01
and what "other implementation complexity" for flat-style db are you talking about? the only tricky part is computing state root - which we do in a separate stage - other than that the whole thing is really straightforward

**.vbuterin** 18:40
Also, the DB stuff is not the only reason to ban selfdestruct; there's also the fact that it constricts the verkle tree storage layouts we can use and makes the best ones nonviable without ugly workarounds


### 2021-10-15

**jlokier** 12:05
Ah.  When I think of "flat" db representations, it doesn't imply changesets, so flat db doesn't imply a high cost to selfdestruct. The Geth snapshot+diffs representation seems more like an implementation choice, and sure, I can see how with that implementation choice there's an incarnation counter or equivalent required to avoid the O(n) storage<->diff transfer.

**jlokier** 12:11
In the representation I'm working on, it's a flat db in the sense that account/slot reads are a single lookup, but there are no explicit diffs.  Multiple full states are stored merged together, so there's no storage<->diff transfer cost on selfdestruct. That's why I wondered why it was said that the cost isinherent to flat dbs.

**vorot93** 12:14
merged how? how do you differentiate between current and historical state?

**jlokier** 12:16
I agree it's not complicated. My point was that some objections people made to incarnation counters / other tracking on grounds of complexity seem weak because that's surely at least as uncomplicated as anything else in the snapshot+diffs handling.

**jlokier** 12:25
Of course the chain processing differentiates current from history, but the account/storage db does not consider any state to be current. Given (state, account) or (state, account, slot) key tuple, the db will return value from the appropriate point in history without doing a linear in-memory search of diffs as Geth does. Fast pruning of any range of states, accounts or slots is supported, and branches can be stored. Key to compactness is keeping track of the topological relationship between states. Don't hold me to any details as it's still WIP though.

**vorot93** 12:29
I've opened nimbus-eth1 repo but the only state db-related thing I see is a shim to `SecureHexaryTrie` - where should I be looking?

**vorot93** 12:30
yeah, my question was precisely *how* the states are differentiated, on the storage engine key/value level

**jlokier** 12:30
That's the old db which is not at all space efficient, which I am replacing. The new one is not in the repo at this point, as it's _very_ raw WIP, half on large whiteboards behind me, the other half in experimental code that's not really suitable to integrate.

**vorot93** 12:30
do you have an extra part for the key in the state table, or?

**vorot93** 12:31
basically, what is your data model?

**jlokier** 13:05
Ordered data store (like most are), key is tuple (account, [slot,] abstractstate) -> value. All queries are projected through a topology ruleset which is stored in a separate, small table and is primarily for fast pruning. Abstractstate is a function of block number and branch relationship, whose ordering properties are similar to block numbers but supports more compact encoding while keeping queries fast. Compactness and speed depend on a various properties of the data store, but roughly speaking, at the db API level, keys and values appear in full as if they are replicated in each full state, but underneath in the data store representation, tuple components undergo searchable delta compression, and point queries are converted to limit-1, filtered, backward range scans on the key tuple, which is equivalent to "get max less than or equal". Pruning (past states, branches) and cloning a state for a successor state only update metadata without touching the bulk data pages, despite the key tuple order implying the logical edit is spread out. This is key to fast pruning combined with fast account/slot lookup. It's a versatile structure, though I've made it sound very specific to eth storage here.

**jlokier** 13:08
By the way, is <#812719315136675850> meant to be in the Graveyard section and not used any more?

**albusdompeldorius** 13:16
evm-graveyard is for discussing how to remove complexities in the EVM, moving them to the "evm-graveyard" 😉


### 2021-10-16

**vorot93** 03:11
Thanks for the explanation! 🍉 

For context, here is our current changeset model, as defined in Akula
```
type Location = H256;
type Value = H256;

// When an account/slot is changed, current block and its old value is written here
decl_table!(AccountChangeSet => BlockNumber => (Address, EncodedAccount);
decl_table!(StorageChangeSet => (BlockNumber, Address, Incarnation) => (Location, Value) => StorageChangeSeekKey);

// Optional history index, used to find account/storage at `earliest block when changed >= requested historical block`
decl_table!(AccountHistory => (Address, BlockNumber) => RoaringTreemap);
decl_table!(StorageHistory => (Address, H256, BlockNumber) => RoaringTreemap);
```

If I read your explanation correctly, you completely replaced current state table, and just use something like changesets directly

**jlokier** 03:16
> If I read your explanation correctly, you completely replaced current state table, and just use something like changesets directly
Assuming by changesets you mean a diff (i.e. like shown by `git diff`), no I'm doing the opposite. There are no diffs.  There is a change sequence encoding, but the changes from block N to block N+1 are not clustered together, which is what a diff would be.  The tuple key has account (+storage-slot) first, block second.  So the ordering is like the transpose of a sequence of diffs.  It's done this way so a value lookup requires no diff traversal.  Technically I think it's better big-O than Geth's method and could store the entire history rather than only the recent 128 blocks, if you wanted.  We'll see.  Archive mode is not a priority for Nimbus.

**vorot93** 03:18
changesets store values as they changed over time, not sure if it's a _diff_ in a usual sense (although we do call them reverse diffs)

**vorot93** 03:19
so if you have e.g. some slot, create to X at block 10, set to Y at 20 and then to Z at 30, its changeset would be like `[(<stub value>, 10), (X, 20), (Y, 30)]`

**vorot93** 03:20
(each change as separate value, also with address and incarnation, of course)

**jlokier** 03:20
I see. The terminology is confusing because "changeset" is also the name of a ~~"git commit"~~. A better explanation: It's the name of a set of values being changed at a single point in time as an atomic unit.

**jlokier** 03:25
Hmm. I have seen "reverse diffs" mentioned before, but I have always assumed they are the collection of changes to all accounts/slots from block N to block N-1.  Are you telling me "reverse diffs" is used to mean something more like "the sequence of changes to a single account/slot over time"?

**vorot93** 03:25
sequence of values for account/slot for each block when it changed

**vorot93** 03:26
at least, it's this way in Erigon, I'm not sure about what Geth do currently

**jlokier** 03:26
My mind parses that as having either meaning 🙂 so I don't know which is meant

**vorot93** 03:29
well, historical values for one account/slot are not dependent on each other, so you first look for the block number in the index, then look for that exact entry by the composite key in the changesets

**jlokier** 03:29
I believe Geth stores (1) a snapshot, which is the set of accounts/slots at a single point in time (block N) ordered by trie path, and (2) a linear sequence of diffs, each diff being the set of changed values from block K to block K±1.  The diffs are kept in RAM so they can be traversed quickly for lookups despite being a linear-time traversal, and this is the reason snap limits history to 128 blocks.

**vorot93** 03:29
(if that's what you were asking)

**vorot93** 03:33
yeah, in this case we have different approach to diffs, namely our diffs are a lot more granular - instead of one giant diff for block we do them per-account/slot

**vorot93** 03:36
to find an account/slot at certain block, it's two DB lookups - find block, then by block find historical value

in the worst case scenario - no memory mapping, MDBX' b+tree is scattered all over disk - it should be like 5 + 5 disk accesses

**vorot93** 03:36
best case scenario - with enough RAM the whole database (or at least relevant chunks) is memory-mapped, so it's all in RAM

**jlokier** 03:48
Don't you have to check the write-deamplification buffer as well, or is that always kept in RAM?

**vorot93** 03:51
are you specifically talking about changeset and state writes? they only happen during execution stage of sync - and for it we do have an in-memory buffer, which we dump into MDBX over time

**vorot93** 03:52
other than that, we have completely eschewed all kinds of buffering (for local mode, at least), leaning on MDBX and its automatic memory mapping at least

**vorot93** 03:54
history index (used for first lookup, to find block number) is done using Extract-Transform-Load framework, which dumps data into raw files on disk and inserts into MDBX in sorted order

**vorot93** 03:55
MDBX is extremely fast for random reads and sequential writes, especially appends to the end of the table

not so fast for doing random writes, hence ETL

**vorot93** 03:56
speaking of

which storage engine are you building on?

**jlokier** 04:27
Yes that's what I meant by the write-deamplification buffer.


### 2021-11-15

**uink45** 03:58
Hi, I have been studying the gas stipend in terms of how it functions and the impact of removing it on Solidity methods for transferring Ether such as .send(), .transfer(). and .call(). I have also explored the two possibilities of removing it, that are replacing 2300 with 0 or infinity (forward all the remaining gas), in more depth in regards to implementation. I would be happy to receive any comments or suggestions on what I have done so far. Here is the link to my development updates: https://github.com/ethereum-cdap/cohort-one/blob/master/development-updates.md#mihir


### 2021-11-22

**.vbuterin** 16:00
One deeper philosophical question with the "standardized log" route is: are logs even part of the long-term future?

**.vbuterin** 16:01
The whole "clients do bloom filter checks at block level and then at tx level to find logs corresponding to some keys" thing is arguably based on outdated technology

**.vbuterin** 16:01
There are much better (eg. ZK-SNARK-based) untrusted-server-based ways to get data about chain execution

**.vbuterin** 16:02
And lots of dapps are switching to eg. TheGraph because it's faster than "regular" log scanning already

**.vbuterin** 16:02
So in the long term, we may well end up almost removing logs from the core ethereum protocol; maybe we'll add a convenience feature where a merkle root of the logs gets saved

**.vbuterin** 16:02
And then we can safely reduce the gas cost of those opcodes to near-zero

**.vbuterin** 16:05
Infinite gas stipend definitely intuitively feels like it will break more dapps and break them in a more severe way than zero gas stipend

**.vbuterin** 16:05
2300 gas is not enough to make state changes, so a zero gas stipend really would only kill the logs, so there would have to be standardized logs

**sky.cactus** 17:19
It would trigger an OOG revert where there wasn't a revert previously.

**sky.cactus** 17:20
All gas though would allow reentry where reentry was previously not possible.

**uink45** 21:06
Thanks for the response. In that case, I will continue researching on the zero gas stipend and identify how logs can be standardised at the protocol level. Although, I will be keeping in mind that logs will be removed in the future.


### 2021-11-23

**3xmd1559sporebraytondingo** 12:48
Are there any resources on alternative visions on logs from early on: Why was logging everything seen as unfriendly to lightclients?

**3xmd1559sporebraytondingo** 12:48
https://eth.wiki/en/fundamentals/design-rationale
[attachment: IMG_3461.png]

**3xmd1559sporebraytondingo** 12:51
A whole 5 opcodes feels like a lot from the perspective of 2021: was the tradeoff that fewer would require larger bytecode and be less convenient for devs (e.g. if logs only held one topic and there were multiple of these emitted for a single event).


### 2021-11-24

**.vbuterin** 03:18
Back then I had the in-retrospect obviously foolish opinion that we would be able to quickly convince everyone to use smart contract wallets, and those could just log what they need to log

**.vbuterin** 03:19
I do think that decision just led to a lot of needless bugs in exchanges, and we should reverse it and switch to logging eth-sending calls by default


### 2021-11-26

**vorot93** 19:22
Why is BLAKE2f precompile a thing and does anyone use it?


### 2021-11-28

**.vbuterin** 14:22
Oh btw in case anyone missed it:

**.vbuterin** 14:22
https://ethresear.ch/t/what-would-break-if-we-lose-address-collision-resistance/11356

**.vbuterin** 14:23
I think this does solidify my impression that this 14 byte hash middle ground is a bad idea though

**.vbuterin** 14:23
Does anyone have any experience with blockchains that assign account numbers sequentially?

**.vbuterin** 14:23
Particularly, how do they deal with sending money to users that do not have accounts yet

**.vbuterin** 14:25
Oh btw totally random but I think onion websites are one example of a place where you have a hash that's long enough for brute force resistance but not collision resistance

**.vbuterin** 14:27
https://bitcoin.stackexchange.com/questions/30494/how-is-a-nxt-account-address-generated-why-do-we-need-to-send-out-a-transaction

**.vbuterin** 14:27
[attachment: Screenshot_2021-11-28_at_08-27-16_How_is_a_NXT_account_address_generated_Why_do_we_need_to_send_out_a_transaction_in_NXT_to....png]

**.vbuterin** 14:27
Oh I see

**.vbuterin** 14:30
This does open a path for a different kind of backwards compatibility layer, basically have a way to create addresses that *are* sequentially assigned, with an on-chain mapping pre-committing to the initcode hash of those addresses


### 2021-11-29

**_shemnon** 15:14
Hedera works with sequential numbers.  The biggest issue is needing to know the address a-priori or to coordinate the number.  For example if an exchange sends to a new account how do you communicate it?  This is a proposal in-process to allow for an alias for a few key operations (account creation and account query) - https://hips.hedera.com/hip/hip-32

**_shemnon** 15:15
So there is still a mapping, but it is limited to the address and the alias only.


### 2022-07-08

**gcolvin** 18:20
An idea: instead of a fixed-size stack, make stack growth like memory, "practically unlimited" but quadratically expensive.  So stack overflow becomes "just" another way to OOG, and recursive (or just deep) calls become less dangerous.

This a simplification of the spec in that it removes one exceptional halting state.  The PUSH gas cost does get more complex, but all stack overflow checking goes away.


### 2022-07-14

**.vbuterin** 08:45
Oh interesting

**.vbuterin** 08:46
Though I've also considered going in the other direction, limiting memory to 1 MB but not charging for it

**.vbuterin** 08:46
So the fastest the stack can grow is 32 bytes for 3 gas, so at 30M gas it could grow to ~300 MB if there is no limit and no other changes

**.vbuterin** 08:46
That's.... honestly not that bad

**.vbuterin** 08:47
What if we don't need a stack limit


### 2022-07-16

**gcolvin** 20:19
<@403707149043105803> Once explained that we need the quadratic cost increase to avoid an exploit involving recursive message calls that I no longer understand.


### 2022-07-18

**.vbuterin** 06:35
The callstack definitely increases the max memory required

**.vbuterin** 06:36
The current de facto callstack depth is around 400 or so

**.vbuterin** 06:36
(used to be 1024, and that rule is still in there, but the 63/64 rule supersedes it)

**.vbuterin** 06:37
Another weird alternative is to set `max_memory = call gas`, and `max_child_call_gas = parent_call_gas - parent_memory`

**.vbuterin** 06:37
So you get a nice hard "total memory <= gas limit" invariant

**.vbuterin** 06:37
But things like this would break existing apps that rely on gas limits

**.vbuterin** 06:38
Which of course does not mean that they should not be done

**.vbuterin** 06:38
Just that they should be done as part of a careful general effort to reform everything dumb about the gas mechanism

**.vbuterin** 06:39
ok, the more I think about this the more I like it

**gcolvin** 15:58
The whole gas model needs review and empirical research.

I generally like the idea, except for the apparent hard limits.  Generally, I think hard limits may (or may not) make things slightly easier for implementors, but impose unnecessary constraints on programmers.  That is, it would be good if you could write contracts that use arbitrary amounts of  stack and memory, to arbitrary depths of message calls - just give them enough gas.

Then the only constraints are economic, and the gas prices need to reflect that.  And I think that both the crypto-economics and the formal specification are easier that way -- e.g. mathematical stacks have a push operation that cannot fail, and differentiable functions are easier to work with.

For modern CPUs the important thing is to keep data in the CPU cache, where the ALU can get at it fast.  Data that spills to memory costs many more cycles to access, and programs that spill too much data will thrash.  So we want our gas cost functions to go near-vertical well before a contract would cause thrashing -- that it would cost so much gas to make a client thrash that it would not be a viable DoS surface.

It will take some work to decide just where that line should be and what functions are best, but modern CPUs have megabytes of cache.  So the limits we have now work, but are likely much more restrictive that necessary.


### 2022-07-19

**.vbuterin** 07:08
> That is, it would be good if you could write contracts that use arbitrary amounts of  stack and memory, to arbitrary depths of message calls - just give them enough gas.

Right, this is why I like that approach

**.vbuterin** 07:09
(that approach = the `max_memory = call gas` and `max_child_call_gas = parent_call_gas - parent_memory` thing)

**.vbuterin** 07:09
Because it creates a nice invariant where theoretical max memory requirement = tx gas

**.vbuterin** 07:11
hmm I guess you could charge more for gas expansion of a particular callframe as well

**.vbuterin** 07:11
On a more meta level, there is a different tradeoff that we have to deal with

**.vbuterin** 07:11
Which is, just how hard do we try to map the gas schedule to actual hardware

**.vbuterin** 07:12
The benefit of doing that is clear, the risk is (i) code complexity, and (ii) risk that if hardware changes, you'll have a gas schedule that's even more misaligned than something much more basic

**.vbuterin** 07:12
Like, I think we already need to start thinking *today* about how to adjust the gas schedule to make it map better to costs inside of SNARKs

**jlokier** 07:13
I'll throw in that zk-EVMs may have different "hardware" constraints.  I'm not sure what the impact of that ~300MB stack memory would be.

**.vbuterin** 07:15
right

**.vbuterin** 07:15
That's a case for not trying to aim for right fit, and instead trying to aim for hard invariants

**.vbuterin** 07:17
Like, a hard requirement that the total memory of all callframes that ever get initialized in a block cannot exceed the gas limit would make things clean for a lot of zk-EVM designs

**jlokier** 07:23
That "total memory" of all callframes isn't accounted for explicitly. In regular, non-zk EVMs, there are host data structures etc. at each call frame. At the moment the depth of calls is limited by the cost of calls, and it's important that stay reasonably limited.  Conversely some zk-EVMs don't have to prove execution with deep call stack memory, because they switch to recursive proofs.

**.vbuterin** 10:34
Yeah, adding a fixed cost per callframe is fair

**.vbuterin** 10:35
Or keeping the 63/64 rule

**gcolvin** 13:09
Yes, call frames themselves should have a fixed cost, <@807285075736789062>.  And total memory used by calls should be accounted for via <@273808422753796097>'s formula or something like it.  If I understand.

> how hard do we try to map the gas schedule to actual hardware

As hard as needed to avoid DoS.

Whether to limit memory (and also stack?) with hard or soft limits is a mostly separate question.  I'm still leaning to soft limits with a sharp enough knee in the cost function that it's close to (or even is) asymptotic.   Regardless, if we don't increase limits for resource use I don't see any harm beyond failure to make full use of available hardware.  I'm not sure how to deal with zk-EVM.

**jlokier** 13:12
Old-school zk-EVMs need to set a limited number of cycles or other resource, but I think there is a trend to using recursive proofs (that is, proof of knowledge of running a verification program on another proof of knowledge) to expand the size of computations as needed in a more flexible way now.  It still takes more time to prove a longer execution, naturally.

**jlokier** 13:13
(Correction to self: more time except when parallelism is an option.)

**gcolvin** 13:15
On code complexity -- this might even be a chance to simplify the cost functions.

On zk-EVMs it seems they may need different gas schedules?  (And it's cool that zk-voodoo is moving so fast that there is already an "old school.")

**jlokier** 13:18
Different gas schedules make sense for incompatible chains. But just as there's some value in "full" EVM cross-compatibility to link chains more closely despite different underlying mechanisms, sometimes there's value in gas cross-compatibility too.

**gcolvin** 13:19
Gas is already evil.

**jlokier** 13:20
Do you have a different idea than gas to achieve a similar governing mechanism?

**gcolvin** 13:22
Only vauge ones, sadly.  Architectures that push computation off-chain?  Charging for maximum use, given inputs?

**gcolvin** 13:24
But as it is VMs get turned into gas-counting machines that do useful computation as a side effect. 😉

**gcolvin** 13:28
>  there's value in gas cross-compatibility too
If we are in a "give it enough gas and it won't throw an exception" regime that compatibility seems less important?

**.vbuterin** 15:55
https://notes.ethereum.org/@vbuterin/proposals_to_adjust_memory_gas_costs

**.vbuterin** 15:56
Would love feedback from anyone

**.vbuterin** 15:56
One particular question is: how much does having a low call stack limit (~500 or 1024 instead of 30000) actually matter?

**jlokier** 16:04
In principle, implementations can share a single memory and single stack across all the call frames, similar to the way most programming languages use a single stack for different function calls.  When implemented like that, there isn't as much need to worry about the difference between many call frames with small memory/stack use, and few call frame with large memory/stack use, and the cost model could reflect that.

**.vbuterin** 16:14
yep, that's the direction I'm going

**atoulme** 16:20
I like proposal 4 and then proposal 1.

**atoulme** 16:22
I agree proposal 4 is complex to envision for a dev. Proposal 1 is easier to understand, and I think it makes sense.
If I may, maybe I'd venture to say that you could assign gas to memory explicitly rather than deriving it from the gas available in the call frame. This way, folks can commit resources to memory explicitly?

**gcolvin** 19:14
I'm happiest with 1.  Empirically, I don't think most contracts use nearly as much memory as (1) provides.  However, I'm not sure what you mean by "Attempts to fill greater than that amount of memory exit with an error."  Is filling the same as extending?  Or is it the first MSTORE on a byte?


### 2022-07-20

**.vbuterin** 05:43
I edited the proposals to take into account stack use

**.vbuterin** 05:43
32 * 1024 * a lot of call frames can still be a big deal

**atoulme** 10:04
Would EIP-1153 also intersect with your interest here? Seems cheap with a linear cost right now

**.vbuterin** 13:37
The current gas cost in EIP-1153 is higher than the minimum I advocate (which would be 64 gas for a key/value pair which is 64 bytes total)

**.vbuterin** 13:37
So it seems fine unchanged

**.vbuterin** 13:38
Ah, I guess realistically we have to keep around the concept of extending, because lots of contracts use `MSIZE` as a "next thing here" pointer


### 2022-07-21

**chfast** 09:43
Why do we have "evm" and "evm-graveyard" channels?

**.vbuterin** 11:35
I think evm-graveyard was created specifically to talk about potentially backwards compatibility breaking simplifications to the ethereum environment

**sky.cactus** 12:46
See the pinned message.

**chfast** 12:51
I remember the intend, but nowadays seems content is the same on both.

**sky.cactus** 12:53
We should probably do better at redirecting people to the right channel, or merge them if there is too little content to warrant two channels.

**gcolvin** 15:30
My problem with charging for extending memory (<@194433073394352129> 's  concern too https://eips.ethereum.org/EIPS/eip-3336) is that RAM is addressed in pages, and CPU cache in lines, and writing to an address touches only that line and page, not the intervening ones.  How expensive that is depends on lots of things that we probably should consider more than we have -- see [What Every Programmer Should Know About Memory](https://people.freebsd.org/~lstewart/articles/cpumemory.pdf)

(A cost model that charges for extension encourages programs to use  to use MSIZE to mark the next free address, but they can do that no matter the cost model.)


### 2022-07-22

**.vbuterin** 05:11
https://ethereum-magicians.org/t/proposals-to-adjust-memory-gas-costs/10036

**.vbuterin** 05:11
ok I put the doc up on ethmag


### 2022-07-25

**.vbuterin** 09:12
https://twitter.com/SDLerner/status/1550894634515238914

**.vbuterin** 09:12
Sergio Lerner likes the change


### 2022-07-27

**_shemnon** 18:53
If I understand this proposal the child memory is limited by untouched parent memory, so if my 30m gas call places a byte at memory location 30_000_000 then the child will get zero memory?  And setting that byte to 1 and then to zero still leaves the "high water mark" for that frame?

**gcolvin** 18:58
I think the concept is just that in order use memory you have to access it, and there no real expansion cost, so just charge a flat rate for access adequate to discourage quadratic attacks.

**_shemnon** 19:10
I'm digging to see if each child TX gets a fresh new frame of memory, because if so then the potential memory size is quadratic. If the model is that memory that hasn't been accessed is available to children then an impl could allocate 30GB and then move the "zero" position per child.  But we may need to zero out used memory on return.  If it's not reused then peak memory is 30m * 30m-114... etc to stack depth.  (this implies standard assumptions like memory isolation across frames)

**gcolvin** 19:11
Aha, I see what you mean.  <@273808422753796097> ?

**gcolvin** 19:12
My take is that each child gets a "fresh" frame with as much space left as it can afford.

**_shemnon** 19:12
I think what I want is  point 3 of proposal 1 - `In a call, the child call frame gets at most gas - get_callframe_byte_size(parent_callframe) * GAS_PER_MEMORY_BYTE gas` but in all proposals.

**gcolvin** 19:13
Where get_callframe_byte_size(parent_callframe) is "high-water mark" of parent?

**_shemnon** 19:13
It's in 2 but not 3

**_shemnon** 19:13
yes

**gcolvin** 19:15
> ... move the "zero" position per child.  But we may need to zero out used memory on return...
Conceptually, each child gets its own memory space.  How that maps to physical RAM is an implementation detail.

**gcolvin** 19:16
So yeah -- it the implementation uses one big buffer it might need to zero out as it returns.


### 2022-07-30

**.vbuterin** 07:27
> so if my 30m gas call places a byte at memory location 30_000_000 then the child will get zero memory

**.vbuterin** 07:27
yes

**.vbuterin** 07:27
> And setting that byte to 1 and then to zero still leaves the "high water mark" for that frame?

**.vbuterin** 07:27
yes

**.vbuterin** 07:28
In proposal 3, a similar rule exists but it's quadratic instead of linear

**.vbuterin** 07:28
So instead of `max_child_gas = parent_gas - len(parent_memory) * k`, it's `sqrt(max_child_gas) = sqrt(parent_gas) - len(parent_memory) * k`

**.vbuterin** 07:28
So you still have a max total memory length invariant

**.vbuterin** 07:29
ok wow I did not realize that there were still ethereum impls that use the cache model

**.vbuterin** 07:29
(instead of a journal)

**.vbuterin** 07:29
wow

**.vbuterin** 07:29
why?


### 2022-08-06

**vorot93** 08:24
What would Ethereum lose if we no longer included logsbloom, receiptsroot and gasused in block header?

**sky.cactus** 09:38
Logs Bloom: In theory, increased network traffic for stateless clients as they can't make an educated guess whether or not a block contains a log of interest when they only have the header.
Receipts Root: Stateless: wouldn't be able to prove receipts, you would have to execute the block locally (with witnesses, this may be fine).
Gas Used: Stateless: Can't calculate the next base fee without executing the block.

**sky.cactus** 09:39
`s/stateless/light client` maybe.

**_shemnon** 16:46
Nuke logsbloom from orbit.

**_shemnon** 16:47
witnesses are a better solution for the light client needs.


### 2022-08-07

**vorot93** 06:57
Logsbloom and receipts root verification takes non-negligible amount of time during execution and consistently shows up on perf for Akula

**vorot93** 06:58
As usual, I don't believe it's reasonable to make full nodes mandatorily pay for light client needs

**sky.cactus** 12:57
I am of the belief that light clients should be a top priority, and if we want to remove things that they need then we *first* need to find a way around that need (e.g., replace with another mechanism or figure out how to build useful light/stateless clients without those things).

**sky.cactus** 12:59
At the moment (and much to my chagrin), consensus clients right now need receipt history back to beacon chain genesis.

**sky.cactus** 12:59
Unfortunately, many dapps follow this same pattern as well.

**_shemnon** 23:54
receipts root verification IMHO is needed as there is no other place that emitted logs contribute to the block hash.  logsblooom hash mostly contributes to receipt size bloat and all of the information is already present in the receipt and logs, so it is duplicate informatnon, which it why I support removing it.  It can still be calculated but I don't believe it adds value to the block hash calculations as it is just a restatement of other information already present.


### 2022-08-08

**_shemnon** 00:01
uncompressed, logblooms account for over 384GiB of block data over 1.5billion txes, 256 bytes per bloom.  It's mostly zeros, so it compresses well.

**vorot93** 00:02
light clients and stateless are pure vaporware and laughing stock for core dev process observers

maybe focus on full nodes for once?

**jlokier** 00:03
Are full nodes struggling any more?

**vorot93** 00:04
given the 'L2 will rescue us' mantra - yeah they do

**jlokier** 00:04
(This convo reminds me, I was intending to measure logbloom space when compressed with bitwise arithmetic coding.)

**vorot93** 00:07
logs are poor man's tracing IMO, and since we do not commit traces, don't see usefulness for committing logs either

**sky.cactus** 00:14
I don't think tracing/debugging is the primary use case for logs.

**sky.cactus** 00:16
If you don't think light clients/stateless is useful, then all of the things you mentioned above are not useful.

**jlokier** 00:16
Seems to me that tweaking performance of full nodes a little bit wouldn't change the perception of light / stateless clients or 'L2 will rescue us' problem, if those are what you want to address.  It's going to take something more radical.  I can relate to the desire to optimise EVM performance on full nodes though 🙂

**sky.cactus** 00:16
You will need to convince the other core developers that light clients/stateless is not useful.

**sky.cactus** 00:17
Or that there is another/better way to achieve light clients/stateless.

**.vbuterin** 05:56
Yeah, I'm a fan of dumping logsbloom

**.vbuterin** 05:57
Even turning the LOG opcode into a no-op is fine for me honestly

**.vbuterin** 05:57
Well maybe turn it into a pseudo-precompile that sets `accounts[9999].storage[0] = keccak(accounts[9999].storage[0] , log_contents)`

**.vbuterin** 05:58
So then anyone who wants a quick view of logs can look through the hash onion

**.vbuterin** 05:58
But generally, serious dapps use thegraph already

**.vbuterin** 05:58
May as well embrace that

**killari.** 05:58
hmm how does the lightclients are able to prove the logs without it?

**killari.** 05:58
but this is quite bad direction as people are not really hosting it themseles

**.vbuterin** 05:59
Push the graph to continue its full-decentralization roadmap and at the same time support alternatives (portal?) ?

**.vbuterin** 05:59
Light clients already mean you're not hosting things yourself

**.vbuterin** 06:00
Even in the status quo today, searching a long time through history is not viable, it takes too long

**killari.** 06:00
I find it bad idea to trust that some other thirdparty really decentralizes at some point. I think this is worth discussion only after they are fully decentralized and then the situation can be considered

**.vbuterin** 06:00
This is why the augur UI was so unusable

**killari.** 06:01
thats true, we should seek other better censorship resistant options

**jlokier** 06:01
Decentralised light-client "thegraph"-style generally-indexed queries is not exactly an easy problem, but maybe a good problem.

**killari.** 06:02
I find the current situation quite sad, most dapps are using graph, and if those websites go down or graph goes down, people cannot access their funds (except by really understanding how the contract works and doing things manually)

**jlokier** 06:02
Given the difficulties implementing light-client already, though, I wouldn't recommend making it harder yet.

**killari.** 06:04
I think this is the same situation with the current L2's. I don't think the core protocol should do a lot to support them in expense of other applications when they are not censorship resistant currently

**jlokier** 06:20
I don't think <@329594653097721856> is saying light clients aren't useful, but rather that they look like they still have a long way to go before they might be usable.  So why optimise the live protocol for a feature nobody can use at the moment.

**killari.** 06:22
hmm, Isn't this about that keeping things as they are now? And not optimize them away

**killari.** 06:22
ofcourse there's always maintenance cost to them

**jlokier** 06:22
The proposal was to optimise them away so that full nodes can run a bit faster.

**sky.cactus** 07:12
We shouldn't embrace this as any app that uses The Graph isn't (currently) censorship resistant.

**sky.cactus** 07:12
Just because people are building centralized stuff on Ethereum doesn't mean we should make it so decentralized stuff can't be built on Ethereum.

**.vbuterin** 07:13
ok so I guess put in other ways my point is:

Present-day tools for decentralized history reading have failed. So we already know that either (i) we're going to build better tools for decentralized history reading in the future, or (ii) we're going to have mostly centralized history reading.

**.vbuterin** 07:14
Both paths imply moving away from present-day tools for decentralized history reading on some time-frame

**.vbuterin** 07:14
I guess the questions are (i) what's the time frame, and (ii) whether or not the chain should intentionally add features to make it easier to do decentralized history reading in the future

**.vbuterin** 07:15
An example of (ii) might be putting logs into polynomial commitments, so you could use simply use easy-to-construct proofs instead of bloom filters to access history more easily

**sky.cactus** 07:16
I have no problem with ditching logs really.  I just argue that we should *not* depend on The Graph.

**sky.cactus** 07:16
As <@137094067015122944> mentioned above, The Graph isn't censorship resistant today, and they have had *plenty* of time to become censorship resistant yet they continue to not (as is the case for most projects, sadly).

**sky.cactus** 07:18
I suspect it will always be an "in the future" part of their roadmap, similar to censorship resistance for a lot of L2s will always be a "later" feature.

**sky.cactus** 07:18
As I always tell people, building actually censorship resistant dapps is quite challenging.

**sky.cactus** 07:19
Actually, I *do* think that logs are still useful, just not as "cheap long term storage".

**sky.cactus** 07:19
They are useful for people who are processing blocks to notice events.


### 2022-08-10

**ryanleeschneider** 19:28
Are most (all?) Graph subgraphs built off of indexing log events?  I can understand removing the bloom filter (and removing historical `eth_getLogs` lookups) but how would off-chain indexers like The Graph work if the logs opcodes were no-op'ed?  Would each tx need to be fully traced instead?  Even then how would an indexer convert "storage slot 0xabcd was changed from 0x1234 to 0x5678" to a semantic event like "account 0x5050's balance changed from 0x1234 to 0x5678"?  It seems like token standards would need to go more into the specifics of how balances are stored in storage to make meaningful cross-contract indexing possible.  Arguably this is already the case, since barring a full code audit it's entirely possible for a token contract to make arbitrary/"incorrect" balance changes in a tx w/o announcing the actual balances changes via log events (see for example the Salmonella contract).

**ryanleeschneider** 19:34
Aside: thinking about this exact problem (the fact that token storage slots aren't easily reversible to token holder addresses) is exactly why I started looking at why most token contracts use Solidity mappings instead of `offset + address` lookups, which is what prompted this question in the EVM channel: https://discord.com/channels/595666850260713488/706868829900505180/999415863079882832


### 2022-08-11

**sky.cactus** 04:44
One could imagine us removing receipts and log bloom from consensus (if we ignore the stateless/light client problem) but retaining the `LOG` opcodes.  Individual clients could surface `LOG` opcode calls however they wanted, or even no-op them internally.  We could have a separate optional (not consensus) standard for the JSON-RPC and subscribing to LOG calls and/or storing them/making them available.

**sky.cactus** 04:44
TL;DR: Keep the opcode, make it a no-op for consensus but an op practically for most clients.

**sky.cactus** 04:45
One can imagine running a version/configuration of a client that completely no-ops them if you don't need to ever notice events.

**sky.cactus** 04:45
This doesn't solve the stateless/light client problem though.

**ryanleeschneider** 10:43
IMO dapps shouldn’t be building on top of unverifiable constructs (isn’t that one of the main knocks against most of the JSONRPC API?) so I’d be strongly in favor of keeping the logs in the receipts just removing the bloom from the header.  Or moving the logs elsewhere but making them provable/part of consensus.


### 2022-08-12

**sky.cactus** 10:27
Hmm, I never thought about having the dapp itself verify the contents from the RPC.

**sky.cactus** 10:28
You would need to get an anchor from somewhere trusted (e.g., recent blockhash) but then verify everythnig else.


### 2022-08-26

**wjmelements** 18:27
how would you verify logs without the bloom filter in the block header?

**wjmelements** 18:31
State proofs should be part of future decentralized RPC. I know Metamask wants the feature. It should be added as optional to the ethjsonrpc standard by the first deRPC protocol to support it, and then hopefully everyone will adopt the same pattern.

**lightclient** 18:45
hmm something different than `eth_getProof`?

**wjmelements** 19:14
Yes, I envision the proofs returned within the jsonrpc `result` for most methods

**wjmelements** 19:14
It won't necessarily be implemented that way but it would be great for making verification the default in standard web3 libraries.

**ryanleeschneider** 20:03
the bloom filter already isn't a perfect verification, since it's possible that two similar logs overlap.  But if you have the receipts root and access to all the receipts you can reconstruct the receipts trie yourself and verify you get the same root.

**ryanleeschneider** 20:05
I have an example of doing that manually here: https://replit.com/@ryanleeschneider/TrieTest

**ryanleeschneider** 20:08
and WIP code for converting the JSONRPC receipts response back into it's RLP here: https://github.com/INFURA/go-ethlibs/pull/63


### 2022-08-27

**sky.cactus** 03:11
You don't need all of the receipts.  One receipt and a proof is sufficient.

**sky.cactus** 03:11
I think you want witnesses.  It is on the roadmap.


### 2022-08-29

**wjmelements** 17:17
Wow I actually didn't know there was a receiptRoot because I have only been using the receiptBloom. TIL thx


### 2022-09-08

**chfast** 15:41
Assuming there are no empty accounts on Mainnet, can we ditch the account "touching" introduced in Spurious Dragon?

**sky.cactus** 16:02
You should *definitely* talk to <@243183686562873344> in <#856943705209569291>.

**jlokier** 16:06
Assuming that ELs still need to be able to execute historical blocks from genesis, so the code for touching has to be present, what's the benefit of removing it in a more recent spec?

**peter.davies** 16:06
Empty accounts existed on Mainnet up until https://etherscan.io/tx/0xf955834bfa097458a9cf6b719705a443d32e7f43f20b9b0294098c205b4bcc3d, which is fairly recent.

**peter.davies** 16:07
If you write a post-merge only client, you don't have to implement empty account handling at all.

**peter.davies** 16:09
The more interesting thing to note is that clearing empty accounts has quite a lot of complex edgecases, most of which never occured (e.g. no one ever cleared an account with `STATICCALL`).

**jlokier** 16:10
As it happens, I am writing a post-merge only client 🙂 but it still feels like being able to verify state from genesis has some value.  Is there an intention to move away from that being a thing people can easily do?

**peter.davies** 16:11
We could potentially delete all the empty account testcases and say the only requirement is that you can sync historical blocks. If we do nothing we will end up with pointless Shanghai empty account tests, for example.

**peter.davies** 16:12
No, but it is an option that is likely to be taken increasingly seriously. If you choose not to implement state verification from genesis you will save yourself a reasonable amount of implementation work.

**peter.davies** 16:14
Syncing from genesis is likely to get increasingly hard especially if statelessness allows us to increase state size significantly.

**jlokier** 16:15
It would be a big change from how the testsuite currently works, for it to stop being sufficient to validate EVM corner cases for all known blocks. That would mean any EL with a sync-from-genesis feature could only test its code in, e.g. CI-style nightly tests, by actually syncing from mainnet history every time, which will also become more difficult with time.  Or the code will go untested.  I would advocate for keeping the tests but moved to a "historical" section of the testsuite in that case.

**sky.cactus** 16:17
Do the tests not have blocks associated with them?

**sky.cactus** 16:17
There is behavior changes depending on the block, so it seems like tests *must* have blocks they apply to?

**peter.davies** 16:18
I would remove any testcase that had empty accounts and was Byzantium onwards. I would then explicitly add the two transactions that involved empty accounts since Byzantium as test cases.

**peter.davies** 16:18
Each test is duplicated for each fork

**sky.cactus** 16:18
Ah, I see.

**sky.cactus** 16:18
So we should remove the empty account handling test cases for forks after this block?

**peter.davies** 16:20
I think that should be straightforward. Just add `<=London` requirement to those tests.


### 2022-09-14

**tjayrush** 11:21
I'm just seeing the above conversation about indexing / log blooms / theGraph / etc. from August. I wonder if any of you'all have seen our work at TrueBlocks: https://trueblocks.io/papers/2022/file-format-spec-v0.40.0-beta.pdf.

We've literally figured out a very interesting way to fully index every address on any EVM chain deep down into any trace. We call it `every appearance of every address anywhere on the chain`. It works remarkably well. It also has a very important aspect to it where we "chunk" the index and in front of each chunk (which consists of thousands of blocks) only then do we generate a bloom filter. This allows our users to download just the bloom filters (from IPFS where they are immutably stored -- about 3 GB) and use the bloom filters to download only the index chunks they need. (A regular user needs another 5-10 GB). Because the system "pins by default on IPFS" the index not only gets naturally distributed it also gets naturally pinned. We've only recently gotten to the point were we're confident it works. I'd love to have feedback.

Our work could be incorporated into the node software relatively easy since we purposefully built it against the RPC (so we know it works without being aware of any internals of a particular client).


### 2022-11-27

**sky.cactus** 07:14
Once you have identified that an address of interest interacted within a particular block range, how do you then acquire the specific interactions?  Do you need to communicate with an archive node?

**sky.cactus** 07:14
Is this a trusted system, where you assume that the data written to IPFS is correct, or is there some mechanism for proving that it is correct?

**sky.cactus** 07:15
(one could, for example, imagine a ZK proof that the bloom filter represents the blockchain with head 0xabcd...)

**sky.cactus** 07:15
And in fact, since you really only need to deal with block headers and bodies (not execution), I think this could even be done with today's ZK proof tech.

**sky.cactus** 07:16
Alternatively, you could have a fraud proof system that requires people stake to commit a new hash and then someone can submit a fraud proof to slash them if their bloom filter doesn't match realaity.


### 2022-11-28

**.vbuterin** 20:29
What's the best precise description for the "create 2 then selfdestruct" workflow that EIP-4758 would break?

**.vbuterin** 20:29
Like, what's the sequence of calls that gets made in a tx


### 2022-11-29

**.vbuterin** 22:55
<@301186049323958275> <@552133098075193354> or anyone else, happen to know?

**timbeiko** 23:04
<@273808422753796097> some of them are documented here: https://ethereum-magicians.org/t/eip-4758-deactivate-selfdestruct/8710/21?u=timbeiko

**.vbuterin** 23:12
Hmm I don't feel like I understand that example well

**.vbuterin** 23:13
So in one transaction, you create a smart wallet and then withdraw from it and then delete the code

**.vbuterin** 23:13
Why not just.... not delete the contract?

**.vbuterin** 23:14
Oooh is the idea that the assets are owned by the smart wallet address, and you're letting different people have ownership of the smart of the smart wallet address temporarily by changing the code of the address?

**.vbuterin** 23:15
But still, why not just put that multi sub owner logic into a persistent smart wallet?


### 2022-11-30

**sky.cactus** 05:05
The problem isn't that something is being done that can't otherwise be done.  It is that contracts already exist that do this.

**sky.cactus** 05:31
As to why they did it originally, it was for gas saving I believe: https://github.com/Revest-Finance/RevestContracts/blob/master/hardhat/contracts/RevestSmartWallet.sol#L29-L37


### 2022-12-04

**sambacha** 05:49
Nice


### 2022-12-07

**tjayrush** 15:24
Yes. You have to ask the node for the actual transactional data. In effect, we use the node as a database. By providing an index it actually becomes a usable database for histories. Not excellent, but small compared to a full extraction.

**tjayrush** 15:26
It's the responsibility of the end user to convince themselves that the data is correct. They can do that by running the index scraper themselves. It's important to note that there's no need to have a "chain" (In the sense that the hash of the previous index chunk is not stored in the current chunk.) The reproducibility comes from the chain, there's no need to store the chain in the index. This allows the indexing to proceed in parallel.

**jlokier** 15:26
A zk proof of bloom filter.  What an intriguing idea!

**tjayrush** 15:27
That's above my pay grade. Plus, I'm not sure the extra complication actually brings anything -- since the end user can perfectly reproduce the data themselves. But I guess speed would be the benefit.

**tjayrush** 15:28
I'm not 100% sure I understand what this means, but if it helps you explain it to me, we do have to resort to reading Parity style traces (which I think means we have to execute) so that the index is as complete as it needs to be for 18-decimal-place accurate accounting (which is our goal).

**sky.cactus** 15:28
An end user can only reproduce the data if they have access to all of chain history and quite a bit of time.

**sky.cactus** 15:28
With a ZK Proof, they can validate the data with a second of CPU time.

**sky.cactus** 15:29
Oh, you aren't indexing only transaction to/from and looking for addresses in events?

**tjayrush** 15:29
I think this gets too complicated. That's why I want it to be the responsibility of the end user to worry about "provability." We provide "reproducibility." They can worry about proving the data if they wish. They have all the tools.

**sky.cactus** 15:29
To ZK Prove it I think you would need to rely only on data in transactions and receipts (logs).

**tjayrush** 15:31
Every "appearance" of every address anywhere on the chain. About 130% of what any API we've looked at finds.

https://trueblocks.io/papers/2022/file-format-spec-v0.40.0-beta.pdf

https://medium.com/coinmonks/trueblocks-covalent-comparison-7b42f3d1e6f7

https://tjayrush.medium.com/how-accurate-is-etherscan-83dab12eeedd

Sorry for the spam, but these are very informative.

**tjayrush** 15:32
Right. It's their choice, though. Time: about a day...faster than a node sync, but we do have to replay every `block_trace`.  (I always actually thought it could be a "stage" in Erigon, but I've not gotten anywhere near that far...)

**tjayrush** 15:33
That's quite a bit faster 🙂

**tjayrush** 15:35
I think this would produce an index. That's true. But it wouldn't be enough of an index to do 18-decimal-place accurate accounting for any token (including ETH). This requires "every appearance of every address" which requires traces because assets are moved down at the bottom of the call tree of 100 smart contracts.

**sky.cactus** 15:39
For my use case (and I suspect many others), just knowing the transaction history for an account and ERC20/NFTs owned would be super useful, which you can get from transactions and receipts alone.

**sky.cactus** 15:39
You are correct, this would not work for ETH balances, sadly.

**sky.cactus** 15:40
So perhaps what I'm looking for is a bit different from what you are building.

**sky.cactus** 15:40
(trying to build a privacy preserving "wallet", which is hard when you can't use a third party RPC for querying transaction history and figuring out what tokens the user owns)

**sky.cactus** 15:41
But your design would solve this problem.  We are assuming user has access to own node (or maybe rented, or at least semi-trusted third party), but no indexes.

**tjayrush** 15:41
It runs in that mode - if traces are not available, it does the best it can. We're going to release a docker version in Two Wooks. Maybe you'll check it out.

**tjayrush** 15:42
Yes. We assumed from the first day that there was no third-party anything. But that does require the user to have a node -- Erigon preferred because of disc size and `trace_` namespace.

**tjayrush** 15:42
After the docker version, dAppNode version follows.

**tjayrush** 15:44
Our thought is that if you want to use a node for "account histories," you need an index. But the index has to be local (so it can't be captured or spied on). And it wants to be at least reproducible, provable if possible.


### 2022-12-11

**.vbuterin** 21:39
Blah, I see

**.vbuterin** 21:41
One option:

Give SELFDESTRUCT a same-transaction exemption, but increase its gasprice to the point where it is now more expensive than other workflows. Then, we get optionality in a few years to get rid of even that exemption, if it turns out that no one is using it


### 2022-12-12

**_shemnon** 17:42
Has any thought been given to charging per storage slot deleted for a SELFDESTRUCT?  That scales the impact of the operation with the gas.

**_shemnon** 17:42
But care would need to be taken for calculating costs when not enough gas is offered.


### 2022-12-13

**.vbuterin** 12:56
that's hard because that would require an operation to track the number of slots

**_shemnon** 15:04
Or count it as it deletes and appropriately abort when we hit the limit, but that may be hard on some DBs and could be a vector.  Could we build child counting into verkle?


### 2022-12-14

**.vbuterin** 22:20
I'm intentionally trying really hard to make the "interface" for the verkle tree a blind key/value map

**.vbuterin** 22:20
Or at least as close to one as practically possible

**.vbuterin** 22:21
child counting would make that really hard

**.vbuterin** 22:21
And it's also incompatible with the current design where storage is scattered throughout the tree


### 2023-01-05

**wjmelements** 23:18
Outdated EIP, but it's not urgent to clear storage, and users of the reincarnation pattern don't use storage generally, so rather than clearing eagerly, can make a gas bounty. https://eips.ethereum.org/EIPS/eip-2936
Given refund removal, an alternative mechanism would be for a block producer to be able to identify ghost storage to unlock extra gas limit for their block (limited or diminishing), or they could receive some portion of the otherwise-burned base fee. The identifications could be a special "transaction" in the payload, or a section of the header.


### 2023-01-06

**_shemnon** 01:14
Has there been thought put into deprecating _precompiles_, such as the blake precompile?

**_shemnon** 01:14
(Would need to do some chain analysis to see if it's called)

**pandapip1** 01:43
There's been a lot of talk about changing the behavior of SELFDESTRUCT, but I have one question. As I see it, either the opcode should be fully removed, or the opcode's behavior should be changed without making any backward incompatible changes. Wouldn't proposals like https://eips.ethereum.org/EIPS/eip-6046 simply be the worst of both worlds?


### 2023-01-27

**.vbuterin** 08:53
yeah this is definitely my concern

**.vbuterin** 08:53
I also don't think it's good to set a medium-term precedent that we're _that_ allergic to breaking backwards compatibility

**sky.cactus** 09:12
As the resident ossification and immutability maximalist, I strongly disagree with this.  😆

**sky.cactus** 09:13
I would be 100% on board with _Ethereum Spiritual Successor_ not having self destruct as I agree that it is generally a bad idea.

**sky.cactus** 09:14
If I take my ossification & immutability maximalist hat off, then I think changing it to SENDALL is the most reasonable course of action, with special care given to implement one-off hack solutions to existing contracts that use it for actual self destruction (like within transaction self destructs are allowed).


### 2023-01-28

**pandapip1** 19:00
I agree with Micah here. I don't think it's good to set a medium-term precedent that we *aren't* allergic to breaking backwards compatibility.

**pandapip1** 19:01
Especially since https://eips.ethereum.org/EIPS/eip-6190 (disclaimer: I made this EIP) is an option


### 2023-05-31

**gcolvin** 16:07
<@273808422753796097> Do you still want to move  this proposal forward?
https://notes.ethereum.org/@vbuterin/proposals_to_adjust_memory_gas_costs

**gcolvin** 16:07
https://ethereum-magicians.org/t/proposals-to-adjust-memory-gas-costs/10036


### 2023-06-01

**.vbuterin** 16:52
Oooh

**.vbuterin** 16:52
I would love to

**.vbuterin** 16:52
I guess one reason I was being quiet on that is that I don't want to throw even more extra work on the devs when 4844 is ballooning into a megaproject that includes a halfway-transition to SSZ

**.vbuterin** 16:53
But obviously since I was acting on behalf of devs, I am absolutely happy to be overruled by devs 😊

**.vbuterin** 16:53
btw this should be EVM-global, right? Not EOF-specific

**.vbuterin** 16:54
As if it's EOF-specific, then the gains in protocol simplification and adding invariants don't really come to pass


### 2023-06-04

**_shemnon** 22:32
Making it global is easier than making it eof specific


### 2023-06-06

**gcolvin** 01:08
Yeah, I can't see any reason not to make it global.

**gcolvin** 01:38
Another memory-accounting change I'd love to see is to remove the fixed stack size.  There are two reasons for this theoretical and practical . 

First, Rick Dudley points out that it isn't gas that prevents the EVM from being Turing-complete -- it's the fixed stack size.  In theory you can always buy more gas, which will buy you as much runtime and memory as you like.  No amount of gas will get you more stack, but Turing machines have infinitely long tapes.

Practically speaking , an unbounded stack simplifies clients by eliminating stack checks - PUSH is just another way to burn gas, which has to be counted anyway. (I'm assuming all client languages have a growable array type)  And it simplifies EOF because stack heights need not be specified.

Finally, life is lot easier for developers and users if stack size can grow at runtime to fit the input.

**gcolvin** 01:41
I would also like to see this through -- I've put off bringing it up until Shanghai was in the rear-view mirror.

**_shemnon** 15:30
We would need to determine if an unlimited stack would impact limited memory execution environments, such as in-browser javascript and whatever the current minimum spec for EL clients is (4/6/8GiB?)  Right now it could be on the order of a 15 million item stack (all PUSH0s in an unrolled loop)

**_shemnon** 15:31
Seems like it would be fine but I would want someone to exercise it first.

**_shemnon** 15:33
More devious ones would include call stack in that growth plan, on the order of 25000-30000 calls, and something like a 1000 call stack with max operand stack is another case to consicer.

**gcolvin** 15:35
To be clear, I mean the data stack, not the call stack, not sure if we are confused or not.

**_shemnon** 15:36
I got that, but if we are unlimiting the operand stack why not the call stack too?  Even if we don't, we would want to consider the call stack at max with max unbound operand stack.

**_shemnon** 15:40
I think whatever limits we have we need a reasonable standard for where we expecting it to work.  Such as saying that that an "encapsulated transaction" (a transaction with all needed external data) should be able to be evaluated in a fairly low-resourced environment, such as a web browser on a $100 chromebook or low end mobile phone, both in under a second.

**gcolvin** 15:50
On quick re-read I think the proposal handles these issues -- whether you are making EVM calls, writing to EVM memory, or pushing EVM stack you are using  and paying for real memory.  It's not clear to me that it matters in which way you run out of gas.

**_shemnon** 20:33
I'm a tad bit concerned that the call stack may be more than 100 bytes of overhead per level.  Also, each push can be 32 bytes per push, or 16 gas per byte. Whereas mstore would be charged at 1 byte per gas.  however I think a better grounding is a device definition such as the $100 chromebook definition.  It may not matter here but when we get into discussion about things like vector operations it may matter.

**gcolvin** 23:32
OK.  I think we can tweak the relevant constants and gas prices to allay some of your concerns.   Are you wanting to be sure that no client on any supported platform will run out of real memory before it runs out of gas?  I don't think we can guarantee that anyway, but yeah, we want it to be rare.

Regardless, I don't yet see that putting a bound on the operand stack helps -- if programmers can't get enough stack they can get around that by (awkwardly) burning gas on memory instead. 

But I suspect I am still not understanding all of your concerns.


### 2023-06-07

**_shemnon** 14:18
> no client on any supported platform will run out of real memory before it runs out of gas

No client hardware we expect to support.  A commodore 64 is not one we expect to support but validating a single transaction in a web browser on laptop in a developing country is one I expect we would want to do.  Maybe not validate and propagate a block, but validate their TX they saw on an L2.

**gcolvin** 21:09
Gotcha.  Do you have a notion of what we can do on those platforms now?


### 2023-06-17

**gcolvin** 04:09
> Right now it could be on the order of a 15 million item stack (all PUSH0s in an unrolled loop)
Actually, I think that would be 480M bytes, which would push get_callframe_byte_size() way over the 30M limit.  And you can get to that limit with a single MSTORE, so PUSH0 would be a much more expensive way to extend memory.  If so, the question is just whether 30M is too much -- but if it is we are already in trouble.


### 2023-06-22

**whileydave** 22:28
Hmmm, isn't the issue with an unlimited operand stack that you would need to cost it somehow?  For example, a gas-per-byte scheme.  Or, perhaps by preventing true random access to the stack (e.g. via limited depth SWAP), such that accessing deep items requires more instructions which burns more gas.  Otherwise, operand stack just becomes a replacement for memory ??


### 2023-06-23

**gcolvin** 01:01
Yes, stack is a kind of memory. Pushing to it costs, and you can't swap or dup what hasn't already been pushed.  The overall size of stack+mem is limited by get_callframe_byte_size() to 30M.


### 2023-06-25

**whileydave** 22:51
Right, and if those costs are cheaper ... then people will use the stack instead of memory.  Ideally, you'd want the costs of accessing both to be essentially the same, no?  So, either dropping cost for memory expansion, or adding new cost for stack expansion.


### 2023-06-26

**gcolvin** 00:34
Yes, we expect them to be about the same, so that programmers can choose where best to keep their data.  Stack is generally useful only for arguments, locals, and returns, as items outside of the current subroutine are inaccessible.

**whileydave** 03:19
subroutines ... as in EOF functions?

**gcolvin** 03:19
Right.


### 2023-07-11

**.vbuterin** 11:54
I'd say "max memory usage in bytes = gas allocated to tx" is a reasonable target to shoot for for an optimized implementation, and ideally try to get pretty close to that even for suboptimal implementations

**.vbuterin** 11:55
If javascript is inefficient when handling recursive calls, then we can always add a gas penalty to the child of a call?

(meaning, not a gas cost, but a reduction to the max gas that the child can have)


### 2023-07-12

**lightclient** 17:25
<@&595685821026271242>


### 2024-03-28

**.vbuterin** 23:50
https://notes.ethereum.org/@vbuterin/evmify_identity


### 2024-03-29

**_shemnon** 00:40
Can we attach "Gas schedule abstraction" to this as well?  A piece of EVM code that when given the input parameters will return a single 256-bit word that is the gas cost for that call?

**_shemnon** 00:41
Thus all future precompile proposals can be defined as EVM code that has the canonical execution and EVM code that has the canonical costing.  Clients can substitute in faster logic, cross-compile the code, or just leave it as interpreted.

**.vbuterin** 00:47
that's an interesting idea!

**.vbuterin** 00:50
I guess that would be doable in EOF? A contract code section, banned for regular creates, that just computes and outputs the gas cost

**.vbuterin** 02:28
https://notes.ethereum.org/@vbuterin/remove_blooms


### 2024-03-30

**jochembrouwer** 06:28
In general, once we start making fields 0s, can we also make those "zero zero bytes" instead of "x zero bytes" like here (256 zero bytes) to reduce network strain a little? 🙂

**jochembrouwer** 06:29
I think we also have mixHash and nonce being zeros now, we can remove those too? (to be "zero zero bytes" instead of "X zero bytes")

**jochembrouwer** 06:29
I do recall that there was a motivation to keep those the right byte length but I do not recall this

**.vbuterin** 22:34
isn't everything wrapped in snappy at this point?

**.vbuterin** 22:35
I'm happy to make them empty-strings, whatever clients devs say reduces their workload the most works for me


### 2024-03-31

**.vbuterin** 05:59
https://github.com/ethereum/EIPs/pull/8368

**.vbuterin** 06:00
https://github.com/ethereum/EIPs/pull/8366


### 2024-06-16

**l_guy** 22:50
<@1042496904874971147>


### 2025-04-30

**gcolvin** 04:20
https://eips.ethereum.org/EIPS/eip-7692


### 2025-05-30

**acolytec3** 23:04
This can live again.  https://github.com/ethereum/EIPs/pull/9538

