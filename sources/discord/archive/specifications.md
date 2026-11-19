# #specifications

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2021-06-22

**pipermerriam** 17:08
<@543900561460822016> here you go

**lightclient** 17:08
perfect, thank you

**lightclient** 17:09
repost from telegram: 

> Where we're at now:
> 
> We've i) successfully generated the genesis state root for mainnet (mpt impl is working to some degree) and ii) we've processed a very simple transaction that adds two constants and sstores them (we cut some corners like skipping PoW check and some simpler header checks), but I think soon we can begin more rapidly develop the spec.
> 
> What we're working on now:
> 
> Polishing what we have and PRing it into the upstream eth1.0 spec repo. This will let us keep developing the rest in open. I'd like to have that opened this week, then get back to building out the spec. We're starting with the frontier fork and plan to implement each fork sequentially. We're taking two slightly different approaches from the eth2 spec. 1) we're compiling code docs to "the spec" instead "the spec" into something executable. we think this has several benefits, but it will be interesting to compare the two approaches as we go. 2) we want to avoid the concept a "fork" in the spec. The idea here is "the spec is latest implementation of the protocol". We think this will make reading the spec and modifying the spec much simpler. To test the functionality of forks, we'll have some "release" mechanism for the spec where we release a version of the fork. You can think of it like bumping major in semver. We'll have a tool and an interchange format (e.g. spit out entire state trie) that will shuttle state from one release to the next.

**lightclient** 17:10
and we just opened a PR against the upstream specs repo: https://github.com/ethereum/eth1.0-specs/pull/219

**pipermerriam** 20:27
I ran through the PR with a fine toothed comb.  There's nothing in there that stood out as "must resolve".  I left a lot of nitpicky comments and suggestions about style.  You can ignore all of them and I'm still 👍


### 2021-06-23

**samwilsn** 04:53
Thanks a ton for going through that PR!

**samwilsn** 04:53
Great feedback.

**voith** 15:04
I'm currently looking into things needed to get a functional EVM spec. 
One of the missing bits is Memory Management. 
I'm starting with this issue: https://github.com/quilt/eth1.0-specs/issues/10
Besides the memory cost calculator we need some utilities to manage memory. I'm planning to build those in subsequent PRs. 
Any objections?


### 2021-06-29

**samwilsn** 20:28
Updatelet: generated specs now exclude the docstrings 🥳 

https://quilt.github.io/eth1.0-specs/autoapi/eth1spec/trie/index.html

**pipermerriam** 21:38
So pretty


### 2021-06-30

**norswap** 12:17
I've started this: https://github.com/norswap/nanoeth/
with the goal of being a toy implementation without networking that maps to the spec
mostly scratching my own itch for now
it's just RLP right now (getting that code to look nice was harder than I expected)


### 2021-07-01

**peter.davies** 16:10
Is there any pull request chasing etiquette I should know? I responded to the feedback on my eth2.0-specs pull request (https://github.com/ethereum/eth2.0-specs/pull/2496). Do I need to poke people about it and if so, how?

**pipermerriam** 17:31
cc <@!291925846556540928> ^ (not sure who else to tag that would be considered a maintainer of that repo)

**djrtwo** 17:47
I need to take a look. and I'm sure hsiao-wei will do a followup

items that aren't on the immediate altair and merge spec and testing front just will take more time to hammer out

**djrtwo** 17:47
very mmuch appreciate the contribution!

**djrtwo** 17:51
I'm fine with different approach to (1) with a note that I hope we can conform on something by end of year

As for (2), I'm pretty unsure of the best approach. I think both have significant up and downside! 
We actually discussed why no client has even tried maintaining separate binaries for different fork logic and just having a router/manager wrapped around it to be a full production client

I think on eth2 side, even if we continue to build as we do today, I *think* we should be able to import multiple versions of a library without too much issue to be able to execute across fork boundaries for certain testing

**ajsutton** 21:34
I will say as a client implementer, that getting a spec which clearly shows the difference between forks is absolutely invaluable. If the Altair spec had been completely stand alone it would have been nearly impossible to find all the differences. We the changes prior to launch we had to diff the different versions of the spec and work through every little change which then makes it very difficult to ever rearrange the spec because that just makes everything appear changed in the diffs.

**lightclient** 21:44
interesting, i would’ve thought an “altair diff” would be much easier?

**ralexstokes** 21:44
the spec as given is essentially just the diff

**ralexstokes** 21:45
if something is "missing" it should be understood to be in the phase 0 spec

**ajsutton** 21:47
☝️ Yep, that.  If you never do any reformatting or rearranging, then having to complete specs that you do a `git diff` type thing on is ok, but you can't ever reformat or rearrange things without doing the exact same thing to all versions so the diffs still work.  Essentially you're now maintaining a full spec for each fork (which is a lot of duplication) *and* have to carefully track the meta-version generated by diffing them.

**ajsutton** 21:51
And for the record, I was part of the team that helped build Besu and it actually worked quite well to just start by implementing Frontier, then layer the next fork on top of that, then the next etc.  So a spec like the eth2 specs still works really well for that.

I can definitely see that for people who just want to consult the spec for a specific topic that having the latest version as a complete spec makes life a lot easier.  So in my ideal world I'd have a diff based spec for each fork but also maintain a collapsed version for the latest fork - which funnily enough is pretty much what we have for eth1 with EIPs and the yellow paper, I'd just like the EIPs to be easier to find and the yellow paper more readable and up to date.

**ajsutton** 21:52
Just providing this as one piece of feedback btw, not a demand or with any kind of confidence that I'm normal. 🙂

**djrtwo** 21:55
yeah, just beacuse you *write* it as a diff, doesn't mean it needs to be displayed as a diff in the docs

**djrtwo** 21:56
and I suppose that being able to toggle "full london" vs "diff london" would be incredibly useful

**djrtwo** 21:57
another thing that came up in an irl convo with <@!543900561460822016> would be if you could toggle "annotated" on/off

**djrtwo** 21:57
That type of rich feature makes me *much* more interested in the eth1.0-specs style than I was previously

**ralexstokes** 22:26
like rendering code + doc-strings + prose vs just the code?

**djrtwo** 22:27
yes and something more rich than markdown rendering


### 2021-07-02

**samwilsn** 20:38
I'm trying to think through how we could implement such functionality sanely.

So far my only idea for tooling would be to enforce that functions/classes/constants are consistently ordered between forks, so that the diffs make sense.

**pipermerriam** 20:54
That approach sounds untenable.

**samwilsn** 20:55
As long as each fork is maintained independently (maybe as different packages?) it should be doable.

**samwilsn** 20:55
Unless I'm missing something 😛

**pipermerriam** 21:00
What about a two stage approach. For each fork pair A > B... Write the updated and new functionality alongside the previous fork rules. This iteration is focused on the simplest demonstration of the changes and is either released under the fork-A stable release line or as the fork-B beta/unstable release line. Then the changes get merged before entering into the  fork-B stable release line.

**pipermerriam** 21:01
This allows you to either view it as the minimal diff or standalone and the release versioning dictates how we keep such things organized.

**pipermerriam** 21:02
I like the idea of the minimal diff that shows the new rules being part of the Fork-A rules, and keeping the fork-B line clean of anything from the previous fork

**pipermerriam** 21:06
The part that sounds untenable is preserving the structure and function ordering. I'm not convinced this can be reliably enforced, or that diff tools will reliably give us something usable

**pipermerriam** 21:07
(I recognize I may be misinterpreting your plan/idea)

**samwilsn** 21:08
I don't think I follow. So you could either view the diff between `A -> B` but frozen at the first point where the `B` fork was initially written; or the latest version of `B`?

**pipermerriam** 21:08
Correct

**pipermerriam** 21:09
Not perfect. Sort of awkward because the two views could go out of sync

**samwilsn** 21:09
I think I could whip something up using the `ast` module and some kind of `@since('berlin')` annotation to enforce ordering in a couple hours

**pipermerriam** 21:11
I think experimentation is going to be how this actually gets resolved. Good to maybe document the goals and measures different approaches that way

**samwilsn** 21:11
I think this would be extremely difficult if we have to patch specification errors in old forks, no?

**samwilsn** 21:12
Agreed

**pipermerriam** 21:12
Yes, this would be annoying

**samwilsn** 21:13
Ideally I'd like to be able to run a command, and get two rendered documents: a plain version of `B`, and an annotated diff between `A -> B` that looks like the track changes option in word processors.


### 2021-07-03

**sky.cactus** 09:08
I may not be following fully, but I don't think there is a strong need for being able to diff any two arbitrary forks.  There is only a need to be able to diff two adjascent forks.

**sky.cactus** 09:09
One can imagine authoring and maintaining a spec document using traditional GitHub pull requests/branching/etc. for things like formatting changes, clarification, refactoring, etc.

Separately you can have a system for managing forks such that the entire fork is merged at once, and immediately prior to merging the fork you ensure that the formatting/refactoring is in sync between the two.

**sky.cactus** 09:10
So you have some `London` branch and a `Berlin` branch.  You iterate on Berlin and are constantly rebasing `London` onto `Berlin`, so you are pulling in any formatting/refactoring changes.  Once `London` launches, `Berlin` becomes frozen and `London` becomes the new `main`.

**sky.cactus** 09:11
You now will forever have a very clean diff between `Berlin` and `London`, and you can continue iterating on the formatting/style/refactoring of `main/London` branch until it becomes frozen with `Shanghai`.

**sky.cactus** 09:11
As long as you only apply refactoring/formatting/etc. to the current `main` branch, you don't have to worry about adjascent fork diffs becoming hard to read.

**sky.cactus** 09:12
I don't *think* anyone is arguing that we need to be able to create a clean diff between `Homestead` and `London` (though if someone is, I am curious about the use case).

**samwilsn** 17:00
> `Berlin` becomes frozen

The problem is that `Berlin` never actually becomes frozen, since the specification is a living document. Even if we manage to perfectly specify a hardfork without bugs or inaccuracies, there's always the chance that a retroactive-but-compatible rule change gets implemented, and we need to update the specs.

> I don't think there is a strong need for being able to diff any two arbitrary forks

I don't think anyone was asking for that, but if I gave that impression, it's my bad. `A` and `B` in my above examples are always adjacent forks.

**sky.cactus** 17:02
I'm a little dubious about the need to be able to retroactively update fork specifications.

**samwilsn** 17:02
It's happened already, IIRC?

**sky.cactus** 17:02
Or more specifically, the value being able to do so adds compared to the cost of being able to do so (*way* more complexity in specification maintenance).

**sky.cactus** 17:03
I can certainly come up with contrived reasons one may want to do that, and even some not so contrived ones.  However, none of them outweigh the maintenance complexity cost of being able to actually make such changes to the spec.

**samwilsn** 17:05
I really don't think it's going to be that much of an issue. I honestly think it'll be pretty easy, even without tooling.

I just want `diff -U1 src/ethereum/frontier src/ethereum/homestead` to produce some mostly readable output.

**samwilsn** 17:06
(or `git diff .....` if we end up using branches to organize forks)

**samwilsn** 17:41
This might be a pipe dream, but the tools _seem_ to exist to make a pretty-printed diff:

 - https://github.com/sphinx-contrib/restbuilder - renders documentation back into reStructuredText
 - https://github.com/live-clones/docutils/tree/master/sandbox/rstdiff - diffs two reStructuredText documents, into multiple formats

I doubt it'd work out of the box, but could be worth a try?

**ssh4098** 19:06
I've been dreaming of having a nice, interactive ui for displaying specifications and integrating their evolution (and ideally other metadata/discussions)

**potuz** 23:11
There's benefit in being able to diff separate forks. Often times different set of features are being worked separately. Currently there are implementations of Altair, the merge and now/soon sharding, all on top of phase 0. Even after Altair goes live, it's not inconceivable that client developers would want to have diffs to phase0 any way since their structures may not be delivered classes from Altair. In any case, maintaining diffs among arbitrary forks seems impossible, I just wanted to point out that the way currently the eth2 spec works, showing diffs of three different forks, all based on phase0, is useful

**potuz** 23:16
My dream UI is not fork based but rather class/structure based. I'd like to click on the `BeaconBlock` struct and choose a view for each fork, and also a unified view like in  <cppreference.com> that has a structure and members signaled (until C++11/since C++14) and the such. It'd be nice to see a `since HF2` quote next to `ExecutionPayload`


### 2021-07-06

**samwilsn** 17:19
It ain't much yet, but it does look possible to generate diffs.
[attachment: unknown.png]

**timbeiko** 17:40
Merged the first PR in the eth1.0-specs repo: https://github.com/ethereum/eth1.0-specs/pull/219

It's official now 😛 🎉

**lightclient** 17:41
woot woot!

**lightclient** 17:41
nice job <@!689161464829050960>, <@!497280885645639691>, <@!564718359304863744> and thanks <@!364458974906548225> for reviews!!

**samwilsn** 17:42
Hm. Any chance we could register ethereum.fyi and point it at the github pages for this repo?

**samwilsn** 17:42
I really like fyi domains 😛

**lightclient** 17:42
do you happen to own that domain?

**timbeiko** 17:43
I don't think anyone can stop you from doing it lol?

**samwilsn** 17:43
Nope, it's reserved

**timbeiko** 17:43
ah

**lightclient** 17:43
rip

**samwilsn** 17:43
How do we handle PRs into `ethereum/eth1.0-specs` now? Just make 'em and let you guys merge?

**timbeiko** 17:44
<@!689161464829050960> I'm checking to see if you and/or <@!543900561460822016> can perhaps have merge access

**samwilsn** 17:44
😄

**samwilsn** 17:44
Maybe only 25% merge access though.

**samwilsn** 18:01
Think it's worth setting up a redirect from `https://quilt.github.io/eth1.0-specs/` to wherever the canonical repository will live?

**trent_vanepps** 19:02
i asked Jamie about adding you guys to merge access yesterday as well


### 2021-07-07

**timbeiko** 01:05
FYI <@!689161464829050960> <@!543900561460822016> you now have write access, in case you didn't get a notification


### 2021-07-08

**voith** 15:21
<@!689161464829050960> <@!543900561460822016>  <@!497280885645639691> for occurrences `⌊...⌋`(floor) we are currently using python's `//` operator. What do you think of using `math.floor` for better readability?

**samwilsn** 15:25
`math.floor !== //`

**samwilsn** 15:25
I don't think

**samwilsn** 15:25
Actually, lemme check.

**voith** 15:25
Yeah you're right. There's a slight difference

**voith** 15:27
I found this helpful: https://stackoverflow.com/a/37618712/3526700

**samwilsn** 15:27
Personally, I'm fine with `//` since it's extremely explicit already (if it was only `/` like in C, I'd lean towards `math.floor`.)

**samwilsn** 15:29
If it's ever more readable to use floor, by all means, go for it!

I don't remember if I implemented `__floor__` on the `Uint` types so you might need to do that too.

**djrtwo** 17:16
we use `//` all over the place in the eth2 spec and are happy with it and never ran into it being too "pythonic" for readability

**djrtwo** 17:17
e.g. here -- https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#integer_squareroot

**djrtwo** 17:20
it also clearly defines it as "integer" division in a single operation, imo, which is cleaner than float division that is then floored to an integer. It makes it clearer that an implementation does not need float division

**djrtwo** 17:24
to me (naively):

1. `floor(some_integer / some_other_integer)` looks like I should do float division an then do the floor
2. `some_integer // some_other_integer` looks like I should do *integer division*

Version 1 implies somewhat that I need float division. obviously you can read between the lines and bypass float division with a replacement with pure integer division, but we avoided *all* float operations in eth2 spec so there was not any shred of doubt that all you need is ints

**jgm** 21:03
Wondering if I have found a problem with sync committee aggregators.  My maths goes like this:

- there is a 3.125% chance of a validator being selected as an aggregator (1 in `SYNC_COMMITTEE_SIZE` // `SYNC_COMMITTEE_SUBNET_COUNT` // `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE`)
- there are 128 validators per sync committee subnet
- 128 validators means that there is roughly a 1.7% `(1-0.03125)^128` chance that there are 0 aggregators for a given subnet for a slot
- there are 4 subnets, so there is roughly a 93% `(1-(1-0.03125^128))^4` chance that there are aggregators for all subnets in a slot
- over an epoch there is roughly a 10.8% `((1-(1-0.03125^128))^4)^32` chance that there are aggregators for all subnets in an epoch

If my maths checks out this is going to lead to a pretty poor set of results for sync committees and the rewards that should be gained, as there will be a significant number of sync committee messages that are dropped due to lack of an aggregator.

This should also be pretty obvious from running testnets.  I have seen this with my local altair testnet but would be interested to hear if others are seeing the same issue, because my codebase is still in the "experimental" phase.  Should be pretty easy to check: look at the number of bits set in each block of an epoch and see if they are all present and correct.


### 2021-07-09

**samwilsn** 12:55
Would <@!552133098075193354> or <@!642887713246150666> mind giving <@!497280885645639691> access to assign issues/PRs on the eth1.0-specs repo?

**voith** 12:56
Can I get access too?

**timbeiko** 13:33
<@!689161464829050960> unfortunately, the access is kind of crude: it's basically read/write/admin

**poojaranjan** 13:33
It's strange but I do not have *Owner* permissions to  https://github.com/ethereum/eth1.0-specs repo any more. So. I may not be able to grant permission. But I think Triage permission would be good to assign issues/PRs on the eth1.0-specs repo. <@!552133098075193354> could you look into it?

**timbeiko** 13:33
so to assign issues/PRs, I believe you need the same rights as to merge them

**poojaranjan** 13:34
I suppose *Triage* permission will help

**poojaranjan** 13:34
[attachment: unknown.png]

**timbeiko** 13:36
We need Github enterprise for that 😦

**timbeiko** 13:36
We don't have it for /ethereum, but I can enquire about it

**timbeiko** 13:37
Given that, I'm a bit reluctant of giving contributors merge rights until they've been involved for a while (e.g. Pooja, Sam, Lightclient)

**samwilsn** 13:55
Jeez, that's a paid feature?

**jgm** 14:17
Following up with some more maths: if `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` were increased to 8 this would result in around a 96% chance that there are aggregator for all subnets in an epoch, however over the period of a day it is still pretty much guaranteed that there will be at least one subcommittee without aggregators.  If `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` were increased to 16 that would pretty much solve the problem, but obviously then we're at a 1 in 8 chance of a sync committee member being an aggregator so a fair bit more overhead.

I would have preferred it if aggregators weren't rotated quite as quickly as every slot, but still think that the overhead of increasing `TARGET_AGGREGATORS_PER_SUNC_SUBCOMMITTEE` to 16 is going to be worthwhile in terms of the level of surety that sync committee messages will be included on the chain (or at least have a fighting chance of doing so).

<@!291925846556540928> thoughts on this?

**djrtwo** 14:19
I'll review this after acd 🙏


### 2021-07-11

**sproul** 00:18
<@144468805697929216> We’ve seen this locally too and have been meaning to raise it. I agree with your numbers.

<@340345049063882753> and Teku are also across it


### 2021-07-12

**hsiaowei** 06:16
Nice catch again <@144468805697929216>!

I’m checking/verifying the numbers: https://docs.google.com/spreadsheets/d/1C7pBqEWJgzk3_jesLkqJoDTnjZOODnGTOJUrxUMdxMA/edit?usp=sharing ("Sync subcommittee" spreadsheet). Your numbers look correct to me. Agreed that we should at least increase `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` to `8`, or even more. /cc <@291925846556540928>

**jgm** 07:45
Thanks.  You may want to add one more column, which is the chance of having aggregators for all subcommittees in a day (so L=K^225).  Because the difference between 8 and 16 target aggregators per sync subcommittee seems small on a per-epoch basis it makes 8 look reasonable, but when you expand it up to a day you can see the difference much more clearly (8 gives basically no chance, 16 gives a very high chance).

**djrtwo** 14:42
[side note, I think we are abusing <#856943705209569291>. This is a channel to discuss structure of specifications in general and the abstract writing of them (especially as the 1.0 specs get written and formats are debated). We should move to <#595701319793377299> which is at least marginally better or maybe just <#598292067260825641> ]


### 2021-07-13

**samwilsn** 22:03
<@!564718359304863744> <@!497280885645639691> I've reviewed both of your memory PRs. Talk it over, and let me know which one you want merged.


### 2021-07-14

**voith** 04:15
Oops, DM'd him.

**voith** 14:11
<@!689161464829050960> Here's what we decided. We will merge my PR. However, Somu has provided me some valuable feedback, so I'm going to add him as a co-author in  my commit.


### 2021-07-15

**samwilsn** 01:51
Sounds good!

**samwilsn** 15:48
Just set up a twice weekly sync (frequency will probably adjust down) for the eth1.0 specs work. If anyone wants an invitation, give me a ping!


### 2021-07-18

**samwilsn** 17:35
Little off topic, but I love the cute animal pictures in the specs repo. 😄


### 2021-07-19

**samwilsn** 14:31
Hey! State sync today. DM for invite.

**samwilsn** 15:43
Sync summary:

 - Introductions & Current Tasks
      - <@!497280885645639691> is working on implementing a whole lot of opcodes
      - <@!689161464829050960> is working on diffing hardforks
      - <@!543900561460822016> is at EthCC
      - <@!564718359304863744> is going to be working on the call opcodes
      - <@!243183686562873344> is investigating https://github.com/ethereum/eth1.0-specs/issues/272

 - Mutating objects in the trie breaks optimized implementations ( <@!243183686562873344>  )
      - Going to look into whether making all objects read-only (aka frozen) is feasible


### 2021-07-21

**samwilsn** 14:30
State sync #2 starting now!

**samwilsn** 14:50
Sync #2 Summary:

 - Current Tasks
    - <@!497280885645639691> is working on the bloom filter for log instructions.
    - <@!689161464829050960> is mostly reviewing code and writing tests for rst -> rst writer.
    - <@!564718359304863744> is working on `create`, `selfdestruct` and related opcodes.
    - <@!243183686562873344> put up a PR for immutable dataclasses, and has a couple solutions for account storage

 - `Account` objects currently contain a tree/mapping for their storage, which is mutable and needs to be immutable. Peter suggested either only storing the storage
   root, or completely splitting account storage out of `Account` and only combining them immediately before encoding to RLP.


### 2021-07-25

**samwilsn** 23:51
I will not be around for the state sync in ~14.5 hours, so I'd very much appreciate if someone else could write up the summary for me!


### 2021-07-26

**voith** 12:05
<@!689161464829050960> No worries. I will write up everyone's summary here.

**voith** 14:48
Sync #3 Summary:
- Current Tasks
  - <@!243183686562873344> is working on making objects immutable. He has a  WIP PR for it.
  -  <@!497280885645639691> is working on `return` and `suicide` opcodes.
  -  <@!564718359304863744> is working on contract creation when the receiver address is empty.

**samwilsn** 16:22
I think the generally accepted name now for the `suicide` opcode is `selfdestruct`, and we should probably reflect that in our spec.


### 2021-07-27

**voith** 07:03
<@!689161464829050960> It seems like the `Frontier` version of the YP has it named as `SUICIDE`. It was aliased as `SELFDESTRUCT` in `EIP-6` and that can be seen in all versions of the YP starting from `Homestead`. 
Question: Do we want to rename it to `SELFDESTRUCT` in the `Frontier` version itself `OR` do we want to preserve the history by naming it `SUICIDE` in the `Frontier` version and then rename in the later forks?

**voith** 07:04
My personal preference is to preserve history and see the changes through the diff that will be generated between forks.

**samwilsn** 14:51
I've kinda imagined two classes of EIPs:
 - Ones that apply from a hardfork forward (like changing the gas price of an opcode); and
 - Ones that apply to all hardforks retroactively (like putting a cap on the size of RLP-encoded integers)

**samwilsn** 14:52
Since there are no consensus changes for renaming `SUICIDE` (it's all documentation), I think we should rename it in all forks.

**samwilsn** 14:53
That said, if we want to be _truly_ pedantic, we should go with `SUICIDE` until we officially implement EIP-6 and only then rename it in all forks.

**voith** 14:58
> Ones that apply to all hardforks retroactively (like putting a cap on the size of RLP-encoded integers)
Might be slightly OT, but any idea why `SUICIDE` has not been renamed in the frontier version of the YP?

**samwilsn** 14:59
Does the yellowpaper maintain active branches for different hard forks?

**samwilsn** 14:59
I've never looked ^^;;

**voith** 15:00
Yes it does. I compiled different fork branches earlier today before commenting.

**samwilsn** 15:02
That's a great question then.

**peter.davies** 21:50
I think only master is maintained.


### 2021-07-28

**samwilsn** 14:37
Spec Sync #4 
 - <@!689161464829050960> rewriting the RST writer
 - <@!497280885645639691> is diving back into the yellowpaper to pick his next task
 - <@!564718359304863744> put up a PR for contract creation and will be polishing it
 - <@!243183686562873344> is getting the immutable state PR into great shape

**samwilsn** 14:38
Would anyone mind if we try and get the immutable state PR in next? I feel like it's probably one of the bad ones for rebasing.

**voith** 14:45
go ahead. I encountered the mutation bug myself in the contract creation PR. So I think I can handle a rebase related to mutation.

**voith** 14:47
<@!497280885645639691> Something I forgot to mention on the call. I ended up implementing the `RETURN` opcode in my PR in order to get the tests to pass.


### 2021-08-02

**samwilsn** 14:37
Spec Sync #5 
 - <@!497280885645639691> working on ethash and and block sync
 - <@!243183686562873344> looking to start work on the optimized trie soon
 - <@!564718359304863744> checking that the execution frame code in the create PR will work with the call opcode family down the road
 - <@!689161464829050960> pretty much nothing state related (and is on holiday today.)


### 2021-08-04

**peter.davies** 14:42
Spec Sync #6 Updates:

**peter.davies** 14:43
- <@!243183686562873344> is working a new interface for interacting with the state.

**voith** 14:44
- <@!564718359304863744>  continuing work on getting more tests passing for the call family Opcodes.

**bhargavasomu** 14:50
<@!497280885645639691> working on `eth hash` and `chain sync`

**trent_vanepps** 16:05
Love to see the consistent updates on this project! 🙏


### 2021-08-05

**samwilsn** 00:35
<@!689161464829050960> painted his parking lot 😐

Also, still working on https://github.com/SamWilsn/docutils-rst-writer

**suburbandad_** 21:22
is there a canonical genesis json spec somewhere?  or is it a looser client-by-client thing where there happens to be some overlap in genesis json format?

**timbeiko** 21:22
I believe there isn't <@!524738020033691659> - I know Parity had a very different format to other clients "by design"

**timbeiko** 21:22
Not sure what the rationale/difference was, though

**suburbandad_** 21:26
I am looking at the baseFeePerGas in genesis json config. I presume that means the baseFeePerGas for the genesis block, but I am wondering if it is just the first baseFee for the first fee market block generally.  Where can I find the history on this field?

**timbeiko** 21:33
Good question 😶

**lightclient** 22:11
<@!524738020033691659> there is no genesis spec unfortunately, it's client specific.

> I am looking at the baseFeePerGas in genesis json config. I presume that means the baseFeePerGas for the genesis block, but I am wondering if it is just the first baseFee for the first fee market block generally.  Where can I find the history on this field?
I would expect that it is defining the `baseFeePerGas` for the genesis block

**suburbandad_** 22:17
this is pretty telling: 
https://github.com/ethereum/go-ethereum/blob/master/core/genesis.go#L60-L65

**suburbandad_** 22:18
"do not use!"  

<@!543900561460822016> do you know offhand if geth provides cli args to modify the default basefee for the first london block?

**suburbandad_** 22:22
doing some besu code cleanup and it has experimental parameters to override initialBaseFee, slack coefficient, and max change denominator.  

I am debating whether we should even continue to offer them or leave them at the eip1559 spec.  I am leaning towards just removing them, and any new networks that have london enabled will defer to the 1559 mainnet spec values

**lightclient** 22:22
as far as i know, there isn't a cli arg like that in geth

**timbeiko** 23:08
<@!524738020033691659> one note about Besu isn’t that 1559 isn’t _great_ in networks where the blocks are mostly empty. It’s not the end of the world to have it, but it’s worth considering that for private network or other networks where raising the gas limit is easy (like Palm, for instance), 1559 may add complexity and little to no value

**timbeiko** 23:09
Oh wait I perhaps misunderstood: if you are saying that given a network which *wants* 1559, does it make sense to make the stating base fee / slack coefficient customizable? In that case I’d say no


### 2021-08-07

**samwilsn** 23:27
Monday is a "Productivity Zero Day" for us @\Quilt folk, so we won't be around for the state sync. Feel free to catch up without us if you like!


### 2021-08-08

**voith** 18:16
<@!689161464829050960> IMO, The meeting is pointless without the quilt team. Can we change the meeting days instead to match  your productive days.

**samwilsn** 19:34
We could maybe do Tuesday at 10am ET? Not sure if that works for everyone though.


### 2021-08-09

**voith** 00:31
10 am ET Tuesday works for me. However, I can't speak for others

**samwilsn** 15:07
Sent an invite!

**samwilsn** 15:49
Should we continue merging around https://github.com/ethereum/eth1.0-specs/pull/280 or would you like a chance to rebase <@!564718359304863744>?

**voith** 15:53
<@!689161464829050960> I'm working on rebasing 280 right now. 
Can you instead take a look at https://github.com/ethereum/eth1.0-specs/pull/303
and https://github.com/ethereum/eth1.0-specs/pull/304

**samwilsn** 15:54
Yep! Is there an order for the outstanding PRs that reduces merge conflicts?

**samwilsn** 15:54
(cc. <@!243183686562873344> <@!497280885645639691>)

**voith** 15:55
For my PRs I'd like 303 to be merged first followed by 304.

**peter.davies** 17:36
I've completely redesigned the State interface in 302. Given that other pull requests contain utility functions to work around the limitations of the old interface, I think we should give 302 priority.


### 2021-08-10

**samwilsn** 14:27
Spec Sync #7 
 - <@!497280885645639691> ethhash & block sync (on vacation this week)
 - <@!243183686562873344> put up the PR for state refactor 
 - <@!564718359304863744> contract creation and call opcode work

Decisions:
 - Optimised state implementation as monkey patched functions and not as a class.
 - Cancelling second spec sync this week (so the next one will be August 16, 10:30 AM ET [2:30 PM UTC])

**voith** 14:28
<@!689161464829050960> I propose merging pending PRs in the following order:
1. https://github.com/ethereum/eth1.0-specs/pull/305
2. https://github.com/ethereum/eth1.0-specs/pull/304
3. https://github.com/ethereum/eth1.0-specs/pull/303
4. https://github.com/ethereum/eth1.0-specs/pull/302

**voith** 14:28
<@!243183686562873344> feel free to intervene

**peter.davies** 14:32
Also close https://github.com/ethereum/eth1.0-specs/pull/299

**samwilsn** 16:27
GitHub is having issues so, uh, no reviews today 😦

**voith** 16:43
working fine for me.

**samwilsn** 16:44
https://www.githubstatus.com/

**samwilsn** 16:44
Seems like it's coming back up now though

**samwilsn** 21:26
Can I close all the JSON RPC related PRs in eth1.0-specs?


### 2021-08-11

**lightclient** 00:06
Fine by me


### 2021-08-16

**samwilsn** 14:32
State sync #8 starting now

**samwilsn** 14:37
- <@!497280885645639691> was on vacation, and looking into ethhash
 - <@!243183686562873344> some CI issues with the state interface PR


### 2021-08-18

**samwilsn** 14:50
State sync #9:
 - <@!243183686562873344> updating the optimized trie implementation to use the new API
 - <@!497280885645639691> looking at a discrepancy in the yellow paper.


### 2021-08-23

**samwilsn** 14:44
State sync #10:
 - <@!243183686562873344> working on the optimized trie (benchmarks look like tens of ms vs a minute per update.)
 - <@!689161464829050960> got tables to mostly render in RST (with some minor caveats.)


### 2021-08-25

**peter.davies** 14:39
<@!243183686562873344> has been working on the optimized merkle trie implementation and now has a pull request open.

**bhargavasomu** 14:40
<@497280885645639691> has been working on the Dataset generation part and fuzz testing with Geth DAG

**samwilsn** 14:40
Sorry! I missed my alarm this morning 😐

**voith** 14:41
<@!564718359304863744> is working on wrapping up PRs related to the call family.

**samwilsn** 14:46
<@!689161464829050960> is working on the fork diffing infrastructure.

**samwilsn** 14:59
<@!243183686562873344> would subclassing `frontier.Trie` appease the type checker?


### 2021-08-30

**peter.davies** 13:51
I won't be at the meeting today because it is a bank holiday in the UK (most countries call them "public holidays").

**samwilsn** 14:35
State Sync #12:
 - <@!564718359304863744> waiting on PR reviews and working on precompiles.
 - <@!497280885645639691> dataset/cache is in PR, working on PoW


### 2021-09-01

**samwilsn** 14:40
State Sync #13:
 - <@!497280885645639691> continuing the ethhash/PoW work.
 - <@!564718359304863744> continuing work on precompiles, but is hitting a problem with our state.
 - <@!689161464829050960> took a few days off.
 - <@!243183686562873344> has been optimizing the base integer types.


### 2021-09-03

**samwilsn** 14:43
In the interest of preserving my sanity, can we rebase feature branches instead of merging in master? x.x

**voith** 14:44
<@!689161464829050960> I'll rebase my branches in some time.

**samwilsn** 14:44
No rush! I'm just going through the commits.

**samwilsn** 14:45
Just as a process thing, would you mind doing `git rebase master` instead of `git merge master` on PR branches?

**voith** 14:46
sure will do

**sky.cactus** 15:23
Hello fellow rebaser.  👋

**voith** 15:39
<@!689161464829050960> rebased https://github.com/ethereum/execution-specs/pull/316
I will rebase PR-317 once this gets merged.

**samwilsn** 15:56
Thanks!

**samwilsn** 18:48
Your PRs are looking great Voith!

I feel like we're in the home stretch for frontier now 😄


### 2021-09-04

**potuz** 21:06
This is something that drives me crazy in some projects, notably prysm. I tried to convince them that it was much cleaner and easier to review and pin point problems if the PRs are rebased instead of merging into them... Didn't work


### 2021-09-06

**samwilsn** 14:39
State Sync #14:
 - <@!243183686562873344> tracking down some bugs and fixing them
 - <@!564718359304863744> tracking down state root issues, handling OoG and such properly
 - <@!497280885645639691> put up pull request for PoW, working on chain sync
 - <@!689161464829050960> pull requests as usual 🙂


### 2021-09-08

**samwilsn** 14:06
<@!564718359304863744> I was wondering what happens with self-destruct if you were to have two contracts:

```
contract Bar { function thing() { log("foo"); selfdestruct(0); } }
contract Foo { function test(Bar bar) { bar.thing(); bar.thing(); } }
```

**samwilsn** 14:07
I noticed they get added to the to-be-removed list. Does the self-destruct not kick in until after the tx is done?

**voith** 14:08
Nope thats a set. so it only gets added once

**samwilsn** 14:09
(sneaky edit)

**samwilsn** 14:09
How many `log("foo")` get produced/emitted?

**voith** 14:13
I had thought about that case and I think I've handled it correctly.
But before I answer your question I want to double check my idea.

**samwilsn** 14:13
I literally have no idea what the correct behavior is, just wanted to check with you 😛

**samwilsn** 14:38
State Sync #15 
 - <@!564718359304863744> precompiles and double checking self-destruct
 - <@!243183686562873344> looking into databases
 - <@!497280885645639691> continuing sync

(if I missed your update, speak up 😅 )

**samwilsn** 14:42
Just checked on remix. There should be two logs.

**samwilsn** 14:42
That's... unexpected.

**samwilsn** 14:42
At least for me.

**voith** 14:45
Yeah, thats what's happening in my implementation. 
Handling balances is the tricky part(to make sure that the beneficiary's  balance  doesn't get updated twice):
The code I have for this is:
```
    originator_balance = get_account(evm.env.state, originator).balance
    # First Transfer to beneficiary
    set_account_balance(
        evm.env.state, beneficiary, beneficiary_balance + originator_balance
    )
    # Next, Zero the balance of the address being deleted (must come after
    # sending to beneficiary in case the contract named itself as the
    # beneficiary).
    set_account_balance(evm.env.state, originator, U256(0))
```

**samwilsn** 14:45
Perfect


### 2021-09-11

**pipermerriam** 18:16
Ah, the famous SELFDESTRUCT disappearing Ether trick which actually reduces the supply


### 2021-09-12

**samwilsn** 03:03
Even better. It's the calling back into a contract after it self-destructs trick.


### 2021-09-13

**voith** 12:21
The conversation above helped me identify a bug in the refund logic in my implementation. I have fixed it here:
https://github.com/ethereum/execution-specs/pull/338

**samwilsn** 14:37
Specs Sync #16
 - <@!689161464829050960> The usual: reviewing all your code.
 - <@!564718359304863744> Been working on testing and fixing bugs. Hopefully will be getting the legacy tests passing soon!
 - <@!243183686562873344> Database backed state storage (and learning Rust for unrelated reasons.)


### 2021-09-15

**samwilsn** 14:34
Spec Sync #17
- <@!243183686562873344> persistent state db nearly ready for tests
- <@!564718359304863744> handling edge cases and enabling all legacy testst


### 2021-09-20

**samwilsn** 14:34
Anyone else having zoom trouble?

**samwilsn** 14:41
Spec Sync #18
 - <@!564718359304863744> done with the state tests for frontier, going to move on to the rest of the tests.

**samwilsn** 15:05
Would you guys like to do a planning session for homestead? Breaking it up and assigning bits and stuff.

**voith** 15:05
I would love that.

**samwilsn** 15:06
Do we have some time after the call in two days?

**voith** 15:07
I am available on all days during our regular meeting time. I'll let others confirm their availability.

**bhargavasomu** 15:11
I'm available in the spec sync call as well.


### 2021-09-22

**samwilsn** 15:03
Spec Sync #19: Planning Homestead

Mostly covered new tickets and EIPs in homestead.

Open questions:

 - How to handle re-orgs if we follow mainnet?

**samwilsn** 15:21
I have issues for EIPs up to and including spurious dragon now

**samwilsn** 15:22
Something I meant to ask during the call but totally spaced on:

Should we do the type audits before making the copy for homestead?

**samwilsn** 15:23
(cc. <@!497280885645639691> <@!564718359304863744> <@!243183686562873344> <@!543900561460822016>)

**lightclient** 15:27
i think yes

**lightclient** 15:28
minimizes future work

**samwilsn** 15:37
Okay, I'll do the bytes types today.

**voith** 15:57
Yeah we have to do those sooner than later. 
But I'll continue to work in parallel on the Homestead hard fork.

**samwilsn** 18:16
The state root in a block is a variable length byte array, or a `Hash32`?

**samwilsn** 18:16
Pretty sure it's the latter

**sky.cactus** 19:08
https://eth.wiki/fundamentals/specs/consensus-datastructures

**sky.cactus** 19:08
TL;DR: 32-bytes (hash).

**sky.cactus** 19:09
All hashes are full width, leading zeros are not stripped.

**sky.cactus** 19:09
Only QUANTITY values have their leading zeros stripped.

**samwilsn** 19:17
Alright, next question. In the storage tries (global and per-account) what is the key type? Variable length byte array, or fixed length byte array?

**samwilsn** 19:21
Probably a good question for <@!243183686562873344> >.>

**sky.cactus** 19:22
32-bytes.  Necessary for the MPT trie to work.

**sky.cactus** 19:22
From the afformentioned doc:
```
StateRoot = patriciaTrie(keccak256(Address) => rlp(Account)).rootHash
StorageRoot = patriciaTrie(keccak256(StorageSlot: UInt256) => Bytes32).rootHash
```

**sky.cactus** 19:23
They are hashed to ensure good distribution across the space, and all 32 bytes are used, even if the first byte is 0 that is still used.

**peter.davies** 19:30
This gets kind of subtle. The State consists of a mapping `Address => Account` and a mapping `(Address, Bytes32) => U256`.
But to calculate the root of a state you have to do the following process:
1. Hash all the the addresses and storage keys.
2. For each address calculate the storage root by putting all of storage slot into a MPT.
3. Put all the accounts (with their storage roots) into a MPT.
4. The root of that MPT is the state root.

**peter.davies** 19:32
The conceptual point is that when Verkle tries are implemented the process for calculating a state root will change, but the state will still be a pair of mappings.

**samwilsn** 19:32
So for the API for `Trie` needs to support `Address => Account` and `Bytes32 => U256`?

**peter.davies** 19:37
It has to support `Uint`, `Address` and `Bytes32` as keys and `Account`, `Transaction`, `Receipt` and `U256` as values.

**sky.cactus** 19:38
It is `address => account_tuple` and `uint256_slot => bytes32_data`

**peter.davies** 19:39
Is there a distinction between `Bytes32` and `U256`? The EVM doesn't draw one.

**sky.cactus** 19:39
For the sake of Ethereum wire encoding yes.

**sky.cactus** 19:40
Not sure if it applies here, but I think it is good to be explicit that all 32 bytes are returned, even if some are 0.

**sky.cactus** 19:40
The data type of each piece of data stored in a slot is opaque, it is just 32-bytes of *something*.

**peter.davies** 19:52
We also have to support `Bytes32` as trie values for the `TrieTests` in the test suite.

**samwilsn** 21:51
I think I'm definitely missing the point of `get_storage_root` 😐


### 2021-09-23

**sky.cactus** 03:50
What `get_storage_root` are you referring to?

**samwilsn** 03:50
Oh, I think I figured it out

**samwilsn** 03:50
But in the executions-specs trie implementation.

**sky.cactus** 03:50
Link?

**samwilsn** 03:51
https://github.com/ethereum/execution-specs/blob/b0da91e9d53d816d32500be0cca758fcef8b3d79/src/ethereum/frontier/trie.py#L353

**samwilsn** 03:51
Just working on tightening the bounds of the `Bytes` types so they line up with the specs.

**samwilsn** 03:52
I _believe_ it should be a `Callable[[Address], Root]`

**sky.cactus** 03:54
Excuse my Python, but why is it `[Address]` instead of `Address`?

**sky.cactus** 03:54
Oh, is the first parameter to callable an array of input parameters to the function, and the second is the return type for the function?

**samwilsn** 04:35
Exactly!

**peter.davies** 10:58
This is a side effect of the fact that having `storage_root` be part of the account object in the accounts trie is really unwieldy. The problem is that it makes `Account` objects arbitrarily large (e.g. the `WETH` account on mainnet is huge).
We decided to make `Account` and other objects immutable, which means we can't feasibly put storage tries in the account object. This means it isn't possible to RLP encode an account without providing the storage root. So to calculate the state root of the accounts trie, you have to provide a function `get_storage_root` which takes an `Address` and returns the relevant storage root.

**samwilsn** 14:53
Yep, I eventually figured that out 🤣

**samwilsn** 15:42
Hm, does `get_storage_root` always take an address?

**sky.cactus** 15:44
It doesn't make sense to take anything else.

**samwilsn** 15:56
Hm, alright. It's getting called with a `Bytes4` sometimes 😉

**sky.cactus** 15:57
Wat?

**sky.cactus** 15:57
If you find the answer to why that is please @mention me!

**samwilsn** 15:57
I _suspect_ it's because we reuse the same code for both trie types

**samwilsn** 15:57
I'll let you know what I find lol

**sky.cactus** 16:02
Oh, is this just a bug in your code, not an expected behavior from a consensus compatible client?

**samwilsn** 16:02
no bug in a real client

**samwilsn** 16:02
Just our stuff

**sky.cactus** 16:03
Ah, nevermind on mentioning me then.  I don't care about your thing.  😆

**samwilsn** 16:03
💔

**samwilsn** 16:05
Would it make sense to replace `Callable[[Address], Root]` with `Optional[Callable[[Address], Root]]` instead of using the `no_storage` hack?

**peter.davies** 16:05
The current code calls it for every node in every Trie, regardless of whether that node is an account or not, but the result is ignored if the node isn't an account.

**peter.davies** 16:07
Yeah, just need to add a check to not call if the node isn't an `Account`.

**samwilsn** 16:07
Instead of, or in addition to making it optional?

**peter.davies** 16:08
If you just make it optional, the current code will crash on a `None is not callable` error.

**samwilsn** 16:09
lol, yes. I'd check for that too.

**samwilsn** 16:09
But I don't think that solves the problem of getting called on intermediary nodes

**samwilsn** 16:09
So check if the node `isinstance` account, and only call then?

**samwilsn** 16:10
kk

**samwilsn** 16:10
Thanks!

**samwilsn** 16:10
Eventually I'll learn how the whole trie works.

**samwilsn** 16:10
Eventually.

**peter.davies** 16:10
Honestly the trie code would just benefit from a bit of refactoring. It has a bunch of artifacts from the history of how it evolved.

**samwilsn** 16:10
Yeah :\

**samwilsn** 16:11
Probably should do a bit of cleanup before (or as part of) the homestead fork

**peter.davies** 16:11
My new state code spends ~100% of its time in `rlp.encode` and `rlp.decode`, btw. So that will need optimizing as well.

**samwilsn** 21:20
cpython, pypy, or both?

**peter.davies** 21:21
cpython

**samwilsn** 21:22
Gotta test with the JIT 😛


### 2021-09-24

**eugeen001** 03:59
a bit of offtopic, but https://github.com/RustPython/RustPython

**samwilsn** 04:41
Not off topic at all!

**samwilsn** 05:53
Interestingly nuitka seems to be able to compile the specs to C

**samwilsn** 05:54
https://nuitka.net/


### 2021-09-27

**samwilsn** 14:45
Spec Sync #20
 - <@!689161464829050960> has been working on auditing the byte types
 - <@!243183686562873344> optimised state PR!
 - <@!564718359304863744> switching back to the execution specs today.


### 2021-09-29

**samwilsn** 14:38
Spec Sync #21
 - Nothing to report

Do we want to drop down to once a week?


### 2021-10-02

**samwilsn** 05:48
Which meeting do we want to keep?

1️⃣  Monday
2️⃣  Wednesday
3️⃣  I liek memecoins (no preference)

**pipermerriam** 15:57
No option for adding a 3rd meeting 😕?

**samwilsn** 15:57
Heh 😛


### 2021-10-04

**samwilsn** 14:29
Looks like Wednesday is the clear winner. I'll cancel the other meeting. Thanks everyone!

**samwilsn** 19:25
With enough budget, I think we could totally sync mainnet without lmdb 😉
[attachment: unknown.png]


### 2021-10-05

**pipermerriam** 14:22
Has anyone synced a client with a ram-disk?  Is disk still a bottleneck?

**sky.cactus** 14:39
What type of sync, and which client (execution vs consensus)?

**sky.cactus** 14:39
I'm guessing you mean execution client, and given the requirement of ramdisk I suspect that you are talking about some kind of fast/warp/quick/zippy/snappy/hyper sync (since the others would require a ridiculous amount of RAM)?

**pipermerriam** 15:00
Execution client.  ramdisk would be for state access/storage and thus would need to be reasonably large.

**sky.cactus** 15:01
A pruned client I assume?

**samwilsn** 15:15
I mean, with the instances amazon has available, I think an archive node is possible too.

**samwilsn** 15:15
24 TB of storage is enough, right?

**pipermerriam** 15:16
That should last for at least the next few months of state growth 🤣

**epheph** 15:45
What i found from running a node with ramdisk was that it didn't keep in sync better, or process blocks that much faster. The vast majority of state being executed is likely very warm in a variety of caches (both geth and Linux's fscache). However, what we DID find was that when simulating all transactions found on the wire, the distribution of time it took to simulate those transactions became MUCH more consistent than nodes that are backed by disk

**epheph** 15:47
I had histogram of simulation time, the non-ramdisk nodes would have these massive outliers at like 100ms and beyond. the ramdisk node's histogram kept everything neatly packed in much, much smaller timeframe

**epheph** 15:47
i can't remember exactly the times, but i remember the shape of that chart.

**pipermerriam** 15:48
Thanks, cool findings

**bhargavasomu** 17:01
[Execution Specs] I am a bit occupied right now to work on the `chain runner`. Hence please feel free to pick it up if anyone is interested in the same. Thanks.

**vorot93** 17:51
Erigon archive takes a grand total of 1.5 TB

**vorot93** 17:52
Erigon's MDBX is memory mapped, so if you have 64 gigs of RAM, the plain state table is fully mapped

**vorot93** 17:52
Not sure if it's the same as ramdisk, but should be really close

**pipermerriam** 18:48
<@!301186049323958275> this should make you happy: https://github.com/ethereum/consensus-specs/commit/d71c50f6564c1f7a73f09a20557084df9195679c

**sky.cactus** 18:58
Yes, very happy!


### 2021-10-06

**samwilsn** 14:37
State Sync #22
 - <@!243183686562873344> put up the lmdb pull request.
 - <@!564718359304863744> is down to two outstanding test cases.
 - <@!689161464829050960> is doing some housekeeping before homestead.

**peter.davies** 14:41
<@!689161464829050960> py-lmdb has a statically linked version of lmdb included in the pip. I don't see any reason while having py-lmdb as a hard dependency would be an issue. It should just work, even on Windows.

**samwilsn** 14:43
Perfect!

**samwilsn** 14:43
That's super simple.


### 2021-10-08

**samwilsn** 15:33
<@!243183686562873344> <@!564718359304863744> you guys still okay with being tagged in PRs for the time being, or would you rather I not?

**peter.davies** 15:36
I appreciate being tagged in relevant PRs 😀


### 2021-10-09

**samwilsn** 23:48
<@!243183686562873344> besides calling `monkey_patch_optimized_state_db` is there anything I need to do to turn on the optimized code?


### 2021-10-10

**peter.davies** 00:01
No, but you must call it before importing ethereum or its submodules.

**samwilsn** 00:02
Hm, I confirmed the optimized `set_account` is being called, but I don't see any improvement in performance in the early blocks.

**samwilsn** 00:02
Not entirely sure I should even _see_ an improvement until later on

**samwilsn** 01:26
Looks like half the time is spent in the ethash code, at least in cpython.

**samwilsn** 07:53
There seems to be a bug somewhere in the gas calculation 😦

Block 50111 doesn't validate.

**samwilsn** 07:54
https://github.com/SamWilsn/eth1.0-specs/blob/chain-sync/src/ethereum_spec_tools/sync.py

If anyone wants to take a peak 😛

**lightclient** 14:29
could be something to do with jump dest analysis? i printed out the ops it's a `JUMPI` that causes the fault

**lightclient** 15:12
seems like something is up with the optimized db - an `SLOAD(3)` is returning `0` in the spec and `6` in erigon

**peter.davies** 16:21
My local node is Erigon, which doesn't seem to support `debug_getBlockRlp`. Is there a way to test this without syncing a Geth node first?

**samwilsn** 16:21
Oof.

**samwilsn** 16:21
Was hoping that one wasn't geth specific 😐

**samwilsn** 16:23
I'll port <@!497280885645639691>'s code that uses `eth_getBlockByNumber` over, but that'll have to wait until Tuesday.

**samwilsn** 16:24
Syncing frontier is pretty quick though ._.

**peter.davies** 16:30
I couldn't get Geth to allow `debug_getBlockRlp` during sync. Didn't try very hard though.

**lightclient** 16:46
completely anecdotal, but scrolling the logs i haven't see an SSTORE that has persisted across txs

**peter.davies** 16:51
SSTOREs not persisting across txs is something that is very plausibly broken and untested in the optimized state.

**peter.davies** 20:33
Fixed https://github.com/ethereum/execution-specs/pull/368

**lightclient** 21:04
awesome thanks!

**lightclient** 21:15
that has advanced us to block 54319!

**samwilsn** 22:23
What're we hitting now?

**samwilsn** 22:37
Ah, something in the receipts I guess:

```
ensure(receipt_root == block.header.receipt_root)
```

**peter.davies** 23:36
This is a bookkeeping error about destroyed accounts in the optimized state. Will fix tomorrow.

**peter.davies** 23:37
This line almost always means the state root is wrong.


### 2021-10-11

**lightclient** 09:15
how difficult would it be to also run the consensus tests with the optimized db?

**peter.davies** 09:43
The entire test suite passes with the optimized db. The problem is that optimized state changes only get written to disk when `state_root()` is called, so all the bugs we are catching require sequences of multiple transactions that aren't in the test suite.

**lightclient** 09:45
oh i see

**lightclient** 09:46
hmm, wouldn't this catch an issue? https://github.com/ethereum/tests/blob/develop/BlockchainTests/ValidBlocks/bcStateTests/SuicidesMixingCoinbase.json

**peter.davies** 10:44
This was a resurrection bug. A call is made to `kill()` on `0x506f4b138e30f4ed0b9511d4d676eaaeca466983` in 54316 and 54319. The first call made it SELFDESTRUCT, the second one resurrected it (setting it to `EMPTY_ACCOUNT`). But the storage keys were never deleted, so the new account had storage and that caused the state root to be wrong.

**lightclient** 11:05
If there are no tests in `ethereum/tests` that catch this issue we should be sure to log it so we can create the test at some point

**peter.davies** 11:58
No client existed prior to 2018 that could have this bug (it needs Erigon style state storage). Perusing the tests repository, there really don't seem to be many tests for the interaction between CREATE2 and SELFDESTRUCT (which is really messy for clients internally).

**lightclient** 12:28
Why is create2+selfdestruct more messy than create+selfdestruct?

**lightclient** 12:33
oh i see, because you recreate at the same address and the storage may still be around

**djrtwo** 12:34
https://medium.com/@jason.carver/defend-against-wild-magic-in-the-next-ethereum-upgrade-b008247839d2

**djrtwo** 12:34
and you can redeploy *different* bytecode there..

**lightclient** 12:35
feature not a bug

**lightclient** 12:35
😄

**lightclient** 12:35
but the tx in question is pre-create2 anyways and we still have the issue of not deleting storage

**peter.davies** 14:32
In a real client you can't actually delete all storage for an account during the block processing for performance reasons. Instead each account stores a reincarnation number and increments it each SELFDESTRUCT. You store one storage trie for each incarnation (old tries get pruned as appropriate).

**vorot93** 18:02
*s/trie/set of storage slots

Erigon has no trie 😅


### 2021-10-12

**samwilsn** 02:29
We make it all the way up to (and including) 62101 with the latest fixes!

**samwilsn** 02:31
Only 1.1 million more blocks to go 🤣

**samwilsn** 21:15
<@!243183686562873344> is this a valid way to write out the optimized state db?

```python
commit_db_transaction(state)
sys.exit(0)
```

**samwilsn** 21:16
Or do I explicitly need to close the state object?

**peter.davies** 21:19
Should be fine. I think the guarantee is once the final `commit_db_transaction()` returns changes are definitely made.

**samwilsn** 21:19
Hm, alright.

**samwilsn** 21:19
Might be a bug in my persist code then.

**samwilsn** 21:20
I can persist/resume with the unoptimized implementation but I get state mismatches with the lmdb version.

**samwilsn** 21:22
Is anything written out without a `commit_db_transaction`?

**peter.davies** 21:30
No

**samwilsn** 21:30
Back to the debugger then!

**peter.davies** 21:31
I'll check it tomorrow.

**peter.davies** 22:34
Have you remembered that calling `State()` implicitly starts a db transaction, so you have to call `commit_db_transaction()` one more time than `begin_db_transaction()`?


### 2021-10-13

**samwilsn** 03:48
I think I figured it out. I applied the genesis block, then replaced the state object with the persisted one.

Since the unoptimized state isn't persistent, that had no effect. With the optimized state, however, the genesis accounts had double the intended balances...

**samwilsn** 14:35
State Sync #23
 - <@!689161464829050960> state sync tool
 - <@!564718359304863744> frontier state tests done, homestead nearly all tests passing (about 200 left)
 - <@!243183686562873344> fixing issues is the optimized state implementation

**samwilsn** 15:22
<@!243183686562873344> <@!564718359304863744> here's the PR for the state sync tool: https://github.com/ethereum/execution-specs/pull/372

**samwilsn** 15:25
https://etherscan.io/block/62102 is the block that isn't syncing currently.

**samwilsn** 18:50
So comparing the sstores to etherscan, this seems correct...

**voith** 18:51
I'll try to take a look at this tomorrow. I'm currently focussed on the homestead tests.

**samwilsn** 18:51
No rush whatsoever

**voith** 18:53
FWIW, Here's how I debug consensus issues:
 I implement my own trace. I store info that I'm interested in a global variable before and after executing a opcode and then I compare with the trace of another implementation.

**samwilsn** 18:54
Yeah, that's basically what I've been doing. I have a patch that dumps out the opcode trace from the sync tool and I compare it against etherscan.

**samwilsn** 18:54
As far as I can tell, the opcodes and gas line up, and the sstores seem to write the same data.

**samwilsn** 18:55
Now I'm looking at the account diff

**samwilsn** 18:55
Having suspend/resume makes it _way_ faster.

**voith** 18:56
how do you suspend and resume? I use python's debugger(pdb)

**samwilsn** 18:56
```bash
ethereum-spec-sync --optimized --persist ~/debug
```

**samwilsn** 18:57
Saves every 1000 blocks, and rolls back when it crashes

**voith** 18:57
wow nice. I didn't know that existed

**samwilsn** 18:57
Just finished it today 😄

**samwilsn** 19:30
Are we double-checking the `sender_balance` in the call instruction?

**samwilsn** 19:30
Should probably avoid that if we can.


### 2021-10-14

**peter.davies** 12:15
The bug seems to be that `BLOCKHASH 61201` returns `0x42f99a65a1d74086f4e8b25e5bc2bc07d43404c5c2c28c4b4f349d1d2fb75a49` in the specs , but it should be `0xe1caa300f4c6e63efe53e76265ba74bf1b4ccf2bd27d253593920b2576912319`.

**peter.davies** 12:39
Found it, `most_recent_block_hash = crypto.keccak256(rlp.encode(chain.blocks[-1]))`. It should be `chain.blocks[-1].header`.

**peter.davies** 12:43
With that fixed we get an error on 62509.

**voith** 12:48
I have fixed a bug in blockhash in the homestead hardfork

**voith** 12:49
not sure if it's related.

**voith** 12:50
I can open an ugly looking PR WIP PR that has the fix. You can apply it your local branch and check if it works

**peter.davies** 12:51
Just link your git branch on github, I'll look.

**peter.davies** 12:51
I've fixed it locally already.

**voith** 12:52
https://github.com/ethereum/execution-specs/commit/2a2e085c0f5980e32bf7126d479bb13b32fdf586

**voith** 12:54
There are several more fixes in other opcodes. I've applied these fixes only to Homestead  for now. I'll apply them to frontier as well.
This is the branch, if you want to look at other bug fixes: https://github.com/voith/eth1.0-specs/tree/homestead

**peter.davies** 13:48
We now get to block 146675, where https://etherscan.io/tx/0x0fac4168103638e3a7e74362db2bbb0dd3095c6d26259a61debf164a9f616d05 calls the `ECRECOVER` precompile directly. We fail to notice that address 1 is a precompile and don't charge the 3000 gas for ECRECOVER.

**voith** 13:59
This is fixed on my branch.
<@!243183686562873344> This commit should fix it.
https://github.com/ethereum/execution-specs/commit/6a790f859f1fd1ce906cbd8f1659ed28db7265a8
Can you try?

**peter.davies** 14:10
Fixed it, thanks.

**pipermerriam** 14:47
you guys are killing it

**pipermerriam** 14:50
Can I suggest that you (any or all) consider writing up a blog post on this project?  There's plenty of interesting angles to choose from, but I'll suggest something along the lines of laying out a little bit of yellow paper history, maybe some of the other efforts that have tried to replace the YP, and then digging into the py-spec effort and including some of your best examples to show off what's been done (actual code, render'd docs, showing it run the fixture tests, etc)

**peter.davies** 15:26
Just backported the difficulty bomb code from voith's homestead work. This gets us past 200000.

**voith** 15:28
sweet! did you encounter another consensus bug?

**peter.davies** 15:30
Yeah, the difficulty bomb exists in Frontier, but isn't mentioned in the yellow paper so it got missed. It think it may have been added in a stealth retroactive hardfork between Frontier and Homestead, but I am confused about the history.

**voith** 15:31
great find! I can investigate.

**lightclient** 15:39
not much info on it, but was introduced starting at block 200,000 in the "Frontier Thawing" https://blog.ethereum.org/2015/08/04/ethereum-protocol-update-1/

**samwilsn** 15:39
Ugh, so is that technically a hardfork?

**lightclient** 15:39
yes appears so

**samwilsn** 15:40
aight. guess we'll need a `frontier_thawing` directory?

**peter.davies** 15:40
We have got to https://etherscan.io/block/283008

**peter.davies** 15:41
It's retroactive, so we can pretend it was implemented from the Genesis. Like https://eips.ethereum.org/EIPS/eip-3541.

**samwilsn** 15:41
Oh, so it doesn't have a "start block"?

**samwilsn** 15:41
That's perfect then.

**peter.davies** 15:42
The bomb is every block add `x` to the difficulty, but `x = 0` prior to block 200000.

**norswap** 15:44
my implementation of the difficulty logic has some annotation that might be useful: https://github.com/norswap/nanoeth/blob/master/src/com/norswap/nanoeth/blocks/Difficulty.java

**samwilsn** 15:44
I guess I'm okay with that. Seems small enough to avoid a whole fork directory.

**samwilsn** 15:45
But "has no effect before block X" is very much how every hardfork works 😛

**lightclient** 15:46
yep - makes sense in this case to do it retroactively

**lightclient** 15:49
<@!218397452309495809> are you interested in porting some of your annotations over to the pyspec at some point? Looks like you've got a lot of good info in your repo

**norswap** 15:50
yes, definitely, though I'll need to find the time 😅 
but also feel free to pilfer whatever 🙂

**lightclient** 15:50
what are you up to these days?

**norswap** 15:51
trying to implement Verkle trees — trudging through the cryptographic side of things

**lightclient** 15:51
oh nice! good luck with that 🙂

**peter.davies** 15:55
<@!564718359304863744> I'm going to plough on with these bug fixes and make a PR (probably tomorrow). Everything so far has been either trivial or you already fixed it in homestead.

**voith** 15:56
sure go ahead!


### 2021-10-16

**peter.davies** 10:37
Couple more bug fixes and I got to `INFO:ethereum_spec_tools.sync:block 1149999 applied (took 0.007109574999958568s)`.


### 2021-10-19

**lightclient** 19:34
Thoughts on moving `Address`, `Root`, and `Bloom` from `eth_types` to `base_types`?

**samwilsn** 20:46
My only objection is because of the ASE research going on.

**lightclient** 21:42
Meh yeah, that is kinda annoying

**lightclient** 21:42
What about the `rlp` logic?


### 2021-10-20

**samwilsn** 14:26
Depends on the types the way it's written currently

**samwilsn** 14:27
So the frontier RLP implementation can only encode the frontier types

**samwilsn** 14:27
I'd love it if we could pull that all out.

**samwilsn** 14:54
State Sync #24
 - <@!564718359304863744> mostly finished homestead 🥳 
 - <@!243183686562873344> only remember 256 blocks, and spec syncs frontier now 🎉 
 - <@!543900561460822016> is using the specs for test generation!
 - <@!689161464829050960> sync tweaks and docs

We discussed whether or not it is proper to cap the historical blocks at 256 elements. The yellow paper doesn't do it, but adding the cap significantly reduces sync tool memory requirements.


### 2021-10-21

**samwilsn** 15:31
<@!243183686562873344> how long did it take you to sync frontier?

**peter.davies** 15:34
I never timed it, but I guess like 4 hours.

**samwilsn** 15:34
cpython or pypy?

**peter.davies** 15:35
pypy

**samwilsn** 15:35
Hm. HMMMM...

**samwilsn** 15:35
I had block 389315 take 25 seconds

**samwilsn** 15:35
And the whole thing is taking way more hours than it should.

Time to debug.

**pipermerriam** 15:51
Are there docs on how to do what you guys are doing, syncing the chain with the pyspec?

**samwilsn** 15:51
No, just the tool itself:

```
ethereum-spec-sync --help
```

**samwilsn** 15:51
After installing

**samwilsn** 15:52
I should add a note to the README

**pipermerriam** 16:09
can anyone give me an example of how to use `--rpc-url`  HTTP only?  IPC supported?

**peter.davies** 16:09
`INFO:ethereum_spec_tools.sync:block 389315 applied (took 0.16856276299995443s)` on pypy on my machine. Took about half an hour to sync there from genesis.

**pipermerriam** 16:09
(forgive me for not just digging into the code...., I know...)

**peter.davies** 16:10
`ethereum-spec-sync --rpc-url=http://127.0.0.1:8545/ --optimized --persist ~/.block-db` for example.

**peter.davies** 16:12
In principle you should be able to use an Infura endpoint, but you will probably get rate limited/billed a lot.

**samwilsn** 17:23
I suspect it's the RLP decoding. Haven't confirmed though.

**pipermerriam** 21:00
Something that you guys *might* look at is doing "beam sync" style block execution with an archive node backing the state data.  This would allow you to do concurrent block execution as well as just dropping into the chain at arbitrary points.  It would add complexity to the state management aspect of things but if you really want to be able to validate all the way to the front of the chain in a reasonable amount of time....  I think you guys are gonna end up needing to be able to execute blocks in parallel, otherwise your sync times as the gas limits get higher and the total state size gets larger are going to grow and grow and grow....


### 2021-10-22

**peter.davies** 10:15
RLP encode/decode is probably the only remaining low hanging optimization fruit.

**peter.davies** 10:18
The only hard part of this is exporting the data out of the clients (we probably need a custom RPC endpoint?). Importing it is really easy.

**pipermerriam** 13:39
I would look into whether `eth_getProof` gets you what you need: https://eips.ethereum.org/EIPS/eip-1186

**pipermerriam** 13:40
I can get you access to an archive node, but you can validate the idea by trying to execute blocks near the tip of the chain on a regular client that is fully synced.

**peter.davies** 14:19
Actually `debug_accountRange` and `debug_storageRangeAt` exist, so we can use those.

**peter.davies** 14:21
I have an Erigon archive node. I have no access at all to a geth node, so I have to rely on other people to catch geth specific bugs like the hex number format one you fixed.

**pipermerriam** 15:10
I assume that you guys would like me to open these as bugs in the `executions-specs` repository?

```
INFO:ethereum_spec_tools.sync:block 1149999 applied (took 0.00902197090908885s)
Traceback (most recent call last):
  File "/home/pipermerriam/.virtualenvs/pyspec/bin/ethereum-spec-sync", line 33, in <module>
    sys.exit(load_entry_point('ethereum', 'console_scripts', 'ethereum-spec-sync')())
  File "/home/pipermerriam/projects/execution-specs/src/ethereum_spec_tools/sync.py", line 572, in main
    sync.process_blocks()
  File "/home/pipermerriam/projects/execution-specs/src/ethereum_spec_tools/sync.py", line 548, in process_blocks
    self.module("spec").state_transition(self.chain, block)
  File "/home/pipermerriam/projects/execution-specs/src/ethereum/frontier/spec.py", line 174, in state_transition
    validate_header(block.header, parent_header)
  File "/home/pipermerriam/projects/execution-specs/src/ethereum/frontier/spec.py", line 221, in validate_header
    ensure(header.difficulty == block_difficulty)
  File "/home/pipermerriam/projects/execution-specs/src/ethereum/utils/ensure.py", line 42, in ensure
    raise exception_class()
ethereum.utils.ensure.EnsureError
```

**samwilsn** 15:10
Is that the fork block? I remember it's somewhere around 1.1 million blocks.

**pipermerriam** 15:10
looks a lot like a fork block to me

**samwilsn** 15:11
I don't think we've put up the homestead fork yet

**pipermerriam** 15:11
well, looks like I successfully synced all of Frontier!?

**samwilsn** 15:11
Rather I know we haven't put it in `ethereum/execution-specs` but if you're running voith's branch then it's a bug.

**samwilsn** 15:11
Looks like!

**peter.davies** 16:37
Here is pypy profile of a sync of all of frontier: https://pastebin.com/tSVdjv8J.

**peter.davies** 16:45
Rough breakdown is:
33% calculating state roots
28% processing transactions
19% checking POWs
11% persisting stuff to disk (this is on HDD)

**samwilsn** 16:45
I _still_ haven't been able to sync frontier after a couple days

**samwilsn** 16:45
I have persist disabled

**samwilsn** 16:46
But you and Piper have done it.

**samwilsn** 16:46
Bloody weird.

**samwilsn** 16:46
My laptop isn't _that_ bad.

**samwilsn** 16:47
Under 10% memory used, the rest of my machine is totally usable.

**samwilsn** 16:48
I don't think it's trashing or anything 🤪

**pipermerriam** 17:36
how does the project maintain parity between the optimized and non-optimized implementations?

**voith** 17:37
I don't think we are running the test suite with both the optimized and non-optimized implementations. 
I think we should create separate jobs on CI for this.

**pipermerriam** 17:39
Assuming the APIs are the same, this may also be a good place for hypothesis/fuzz-testing/property-based-testing


### 2021-10-26

**lightclient** 16:57
I'm trying to use the spec in another project - any ideas on this mypy error?
```
src/ethereum_test/common.py:5: error: Skipping analyzing 'ethereum.base_types': found module but no type hints or library stubs
```

**pipermerriam** 17:04
The package is probably not configured to export type hints.

**pipermerriam** 17:05
Can't remember the PEP number but some quick searching should find it relatively easily.

**lightclient** 17:06
it's weird because i use pyright in my editor and that has been able to give me type info on the `ethereum` module

**lightclient** 17:07
PEP 561 seems to imply we need a `py.typed` file to denote the package is typed

**lightclient** 18:27
okay that appears to fix it, ty


### 2021-10-27

**samwilsn** 14:37
State Sync #25
 - <@!243183686562873344> working on resuming from an arbitrary block using state provided over RPC (and running into SIGBUS in erigon.)
 - <@!564718359304863744> Cleaning up the homestead PRs

**lightclient** 17:25
I think it would be great to pull the `rlp` impl out of the fork-specific modules

**lightclient** 17:25
anyone opposed?

**pipermerriam** 17:45
Have you guys planned/prioritized the non-code parts of this effort?  Filling in all the docstrings and other "documentation" and spec-writing type work (the part that actually makes this a viable yellow paper alternative)

**samwilsn** 18:21
We spoke with <@!466048602326695938> (hopefully the right account) briefly about when to start the narrative parts of the documentation.

**samwilsn** 18:21
At the time the consensus was "not yet" but it's probably time to re-evaluate.

**samwilsn** 18:22
I think frontier is done enough to start writing

**samwilsn** 18:22
Unfortunately we can't copy from the yellow paper directly, because of the license difference 😦

**voith** 18:23
Personally, I don't like the doc strings being the documentation for the spec. I always wanted that part to be manually written by someone like the eth2.0-specs

**samwilsn** 18:24
Yeah, that's the goal

**samwilsn** 18:24
Have a nice narrative blob before/after the parameters documentation.

**djrtwo** 18:24
If/when we port consensus-specs to a more rich format, being able to toggle annotations  on/off and being able to toggle full fork spec vs fork diff is high priority

**djrtwo** 18:25
(thus we could more closely integrate things like this -- https://github.com/ethereum/annotated-spec. while still being able to be in "code mode" for people highly adept to the specs)

**samwilsn** 18:30
I think we can set up a block of some kind in reStructuredText to have a CSS class, then in the template have a JavaScript toggle to show/hide that block.

So you'd have something like:

```
def count_floops_per_florp(florp: Florp):
    """
    This helper function is only for initializing the state for pure Altair testnets and tests.

    .. annotation::
       Go into more detail about the function and maybe add some pretty pictures.
    """

    y = 0
    for x in range(100):
        y += 1

    return y
```

**samwilsn** 18:32
As markdown the unannotated version would roughly render into:

```
## `count_floops_per_florp`

This helper function is only for initializing the state for pure Altair testnets and tests.

` ``
def count_floops_per_florp(florp: Florp):
    y = 0
    for x in range(100):
        y += 1

    return y
` ``
```

**samwilsn** 18:32
And you'd have a toggle to show/hide all the annotations.

**samwilsn** 18:32
That kinda what you're thinking?

**djrtwo** 18:33
yeah, something like that

**djrtwo** 18:34
there are two primary users of specs in our case

people  extremely familiar and just looking at code snippets to check logic or refamiliarize yourself
and then people that are attempting to grok for the first time

our specs are optimized for the former, while these "annotated" versions are optimized for the latter but often are tough to maintain and keep in sync
annotation toggle in a richr build than markdown would allow both to be supported

**djrtwo** 18:35
as for the full code for a fork vs the diff, I see  a lot of value in that too

our specs just show the diff of a particular fork, but build the entire fork as a unified code release

**samwilsn** 18:35
Yeah, exactly. If they're in the same source location, it's way easier to keep in sync.

**samwilsn** 18:35
Yeah, I've been working on that

**djrtwo** 18:35
very nice

**djrtwo** 18:35
I'm thinking we'll sync up some more in Q1 to make a plan on doing a consensus-specs port to the more rich format

**djrtwo** 18:36
hard to prioritize... but definitely worth it

**samwilsn** 18:37
I think there's still some uncertainty around whether the python-first or the markdown-first format is ideal. I still lean towards the python-first approach because of the search and navigation features, but it's hard to tell.

**djrtwo** 18:39
python-first *might* be harder to contribute to for outsiders as you have to figure out how things are structured a bit more?
maybe.

I've been slowly converted to think the python-first might be the best because (1) you avoid nightmare build script and (2) with rich formatting, you can display however you please ultimately

saner to go from `well structured code -> well rendered spec`, than to go from `well rendered spec -> well structured code`

that said, what we have *works* but it can' really be modified to have richer rendering capability as is

**samwilsn** 18:40
We have our own nightmare bits (like `undocinclude`) but hopefully they're more manageable than the build script

**samwilsn** 18:41
Having an HTML templating engine will probably make the annotated spec a lot easier than if you had to add that to markdown.

**djrtwo** 18:41
I mean -- have you seen this beauty?
https://github.com/ethereum/consensus-specs/blob/dev/setup.py

**samwilsn** 18:41
I opened it once when I started the execution-specs project then noped out of there

**pipermerriam** 19:26
The reason I brought this up is that I think it is actually the more difficult work and now that you guys have a full fork implemented, it may be tempting to keep focus on the rest of the forks, but the code for the rest of the forks is probably going to be easy compared to the narrative spec work that is still to be done.  Just my 2 cents.  IMHO the ability to show just the Frontier spec in both rich narrative, code, and whatever lives in-between is more impactful than having all forks fully implemented.


### 2021-10-31

**ralexstokes** 14:28
i am wondering how your `frontier` spec works wrt `parent_hash` validation

**ralexstokes** 14:28
what happens if i feed you a chain of blocks where each `parent_hash` is a random 32 bytes?

**ralexstokes** 14:33
as far as i can tell, the `state_transition` would work just fine, but then why does this field exist in the block header?

**djrtwo** 14:33
it must!

**djrtwo** 14:34
becuase clients maintain a block tree and apply child blocks to parent blocks in that tree

**djrtwo** 14:34
in CL, we store the parent_header in state and do an explicit check

**djrtwo** 14:34
but in EL, even if you are using the blockchain data structure to define where to apply a child block and what pre-state to use, you are implicitly checking chainedness

**ralexstokes** 14:41
yeah i looked a bit further and it seems that to the extent the spec is written so far, it just gets canonical blocks from another (RPC) source that has already run the fork choice

**ralexstokes** 14:43
the execution fork choice may be out-of-scope for this project, but if not it would be good to see the validation *somewhere*, even if implicit

**djrtwo** 14:44
yeah, interesting. if fork-choice ensures you have a blockchain on your hands (which it would have to to maintain a tree rather than a single chain), then you are good! but as a consumer of a pre-validated chain, I agree that it might be nice to see the validation explicitly


### 2021-11-01

**samwilsn** 15:35
Hm, that's probably a missing check. We do explicitly exclude the consensus rules from the spec, but I think that one should be included. I'll open an issue.

**samwilsn** 15:46
The Peep an EIP for the specifications project is tomorrow at 2:30pm ET


### 2021-11-02

**timbeiko** 14:49
FYI the `pyspec` link in the `execution-spec` readme is broken, see: https://github.com/ethereum/execution-specs#description

**samwilsn** 15:12
Put up a PR to fix it, thanks!


### 2021-11-03

**samwilsn** 14:42
State Sync #26
 - <@!689161464829050960> Peep-an-EIP and rich diff
 - <@!543900561460822016> testing tools and some geth stuff
 - <@!243183686562873344> RLP optimization


### 2021-11-10

**voith** 13:47
Hi guys, I won't be able to make it to todays meeting. 
I just got back from a long Diwali break. I feel terrible for not raising the PRs that I promised(I'm working on them right now).

**lightclient** 15:20
<@!564718359304863744> no worries!

**lightclient** 15:21
<@!689161464829050960> <@!243183686562873344> thoughts on moving spec sync to discord voice?

**peter.davies** 15:24
I'm happy with discord voice, but can't do spec sync this week though unfortunately.

**samwilsn** 15:25
I'm fine with doing the sync on discord

**samwilsn** 15:26
But it seems like we're doing a text only update today 😛

**samwilsn** 15:26
State Sync #27
 - <@!689161464829050960> working on the build changes for the hardfork diffs.

**lightclient** 15:29
- <@!543900561460822016> not much on the spec this week


### 2021-11-15

**samwilsn** 20:35
Early preview on the diffs: https://samwilsn.github.io/eth1.0-specs/diffs/frontier_banana/rlp/index.html

**timbeiko** 22:36
<@!689161464829050960> are all these green boxes supposed to be part of the diff, or is it just the background color for functions? If the former, great! If the latter, it's a bit confusing. 

Hard to tell in this example because they are all green, so no "old" white ones.
[attachment: Screen_Shot_2021-11-15_at_2.35.26_PM.png]


### 2021-11-16

**samwilsn** 01:18
The signature background is green by default, but yeah, that's a great point.


### 2021-11-17

**lightclient** 15:32
i have a conflict at this time /::

**samwilsn** 15:41
Spec Sync @28 
 - <@!564718359304863744> homestead <a:party_parrot:405166343109738496> Also had some concerns about build times
 - <@!243183686562873344> Pulling RLP out of frontier, using dataclasses then starting on the english docs!
 - <@!689161464829050960> Spec diffs, better table of contents is next.

**pipermerriam** 15:42
🥳  "starting on the english docs!" 🚀

**samwilsn** 15:42
<@!466048602326695938> were you still interested in contributing to the English annotations? I can shoot you an invite to our weekly syncs.

**samwilsn** 15:47
<@!564718359304863744> Can I squash the first six commits?

**samwilsn** 15:48
Or does that break things

**voith** 15:50
<@!689161464829050960> Yeah, I tried to squash those. But that doesn't preserve the frontier to homestead commit history. 
This is what I tried: https://stackoverflow.com/a/44036771
Let me know if you know of any better workaround.

**pintail_xyz** 16:21
Hi, thanks for following up and apologies for the silence. I think I've concluded that I don't have capacity for this at the moment. I'm still finishing a project on the fee market and the flashbots folks have suggested some further work which seems like a natural continuation. I think spec work will take me a while to get up to speed. Things also a bit hectic in personal life right now so I don't want to commit to anything I can't deliver. Sorry, should have said before and hope that I can contribute at some point in future!

**samwilsn** 16:27
Hm, so I think I'm okay with a simplified approach:

```bash
cp -a src/ethereum/frontier src/ethereum/homestead
git add src/ethereum/homestead
git commit -m "Copy frontier to homestead"
```

As long as there is one commit where `homestead` is exactly equal to `frontier`, `git log --follow` seems to be able to show the full history.

**samwilsn** 16:27
Zero problem whatsoever. If you want an invite to the meeting (optional of course), DM me your email. If not, we'll see you when things calm down 😄

**samwilsn** 16:37
First real hard fork diff is looking promising.

It loses syntax highlighting in the code block though 😐
[attachment: unknown.png]

**voith** 16:43
Let me try this.

**voith** 16:43
awesome!!!


### 2021-11-18

**samwilsn** 04:59
Some rendered examples:

https://ethereum.github.io/execution-specs/diffs/frontier_homestead/vm/instructions/system/index.html

https://ethereum.github.io/execution-specs/diffs/frontier_homestead/spec/index.html#calculate-intrinsic-cost

**sky.cactus** 05:43
FYI: mobile rendering isn't great.  Functional, but broken in a number of places.

**sky.cactus** 05:43
Likely not a high priority at this point I suspect.

**samwilsn** 15:41
Anything in particular?

I can try to upstream any fixes.

**sky.cactus** 15:44
[attachment: Screenshot_20211118-234357__01.jpg]

**samwilsn** 15:44
lol, yep, that's pretty different than my phone.

**sky.cactus** 15:44
That is zoomed all the way out, you start out zoomed in with a horizontal scrollbar.

**samwilsn** 15:45
Ah, okay. So it's mostly text wrapping issues?

**samwilsn** 15:45
And the bullets?

**sky.cactus** 15:45
At the top, yes.  That top line is triggering a very wide window rendering but the rest of the page has a fixed width it appears.

**sky.cactus** 15:45
This is Android Firefox.

**holiman** 15:46
Oh incidentally: very handwavy and easily misinterpreted description of delegatecall

**samwilsn** 15:46
>.>

**samwilsn** 15:46
Yeah, all the english documentation is pretty sparse

**sky.cactus** 15:46
[attachment: Screenshot_20211118-234639__01.jpg]

**sky.cactus** 15:47
That is on the second link, text isn't properly contained within its bounding box (expected overflow truncation and scrollbar on the bounding box).

**sky.cactus** 15:49
[attachment: Screenshot_20211118-234847__01.jpg]

**sky.cactus** 15:49
I'm not sure what that is supposed to be rendered like, but it looks bad as is.  😄

**samwilsn** 15:49
That part is still in progress

**samwilsn** 15:49
the diffs are brand new

**sky.cactus** 15:50
The most acceptable answer IMO.  🙂


### 2021-11-23

**samwilsn** 15:26
I'm going to be off for a couple days this week, including tomorrow. I should be around for next week's sync though.


### 2021-11-24

**lightclient** 14:37
I have another call conflicting with the time this morning, so I'll also miss.

**peter.davies** 15:00
I can't make it either, let's skip.

**voith** 15:03
I can't make it either.
My update: I'm planning to work on the next hard work. 
The next hard fork after homestead is the DAO hard fork. But it doesn't seem like there were any changes made to the EVM in that fork. So I'll work on Tangerine whistle.


### 2021-11-29

**samwilsn** 14:20
<@!243183686562873344> are you happy with #398? I'll merge it if so

**samwilsn** 14:24
Rebasing #400 now 🙂

**peter.davies** 14:30
This won't work. Your rebase will pass with no conflicts but the code will be garbage in one spot.

**samwilsn** 14:32
line 91 of `homestead/rlp.py`? or in the trie?

**samwilsn** 14:42
Hm, yeah, the trie implementation seems suspect.

**samwilsn** 14:43
~~Probably should replace all instances of frontier types with homestead types in the `apply_fork`~~

**samwilsn** 14:43
On second thought I don't think that makes sense

**peter.davies** 14:59
I've pushed a rebase.

**peter.davies** 15:00
The issue was line 61 of `ethereum/rlp.py`

**peter.davies** 15:05
Since types in the trie can persist across hardforks we may have to move them out of Frontier.

**peter.davies** 15:05
But that is an issue for a different PR.


### 2021-12-01

**samwilsn** 15:59
State Sync #29

 - <@!243183686562873344> working on the "pick a block, download the state, and sync from there" 
 - <@!689161464829050960> working on improving the navigation for the rendered specs (and added an index for hardforks)
 - <@!564718359304863744> looking at tangerine whistle


### 2021-12-08

**samwilsn** 15:36
State Sync #30 
 - <@!564718359304863744> EIP-150 is complete, lots of tests to fix.
 - <@!689161464829050960> made a dropdown for navigating between forks (please try it out in your weird devices.)
 - <@!243183686562873344> added a CLI option to start following the chain at a specific block.


### 2021-12-15

**voith** 16:00
State Sync #31
- <@564718359304863744> - raised a PR for tangerine Whistle.

**peter.davies** 16:01
<@!243183686562873344> Implemented the "--start" option and the Dao Fork. Now working on optimizing the "--start" option and general execution.

**peter.davies** 16:02
For the avoidance of doubt the next spec sync is on Jan 5.


### 2022-01-04

**samwilsn** 19:27
Is the official name of the dao fork: "dao fork"?

**sky.cactus** 20:39
"DAO Fork" it appears?  https://github.com/ethereum/execution-specs#ethereum-protocol-releases

**sky.cactus** 20:39
https://eips.ethereum.org/EIPS/eip-779


### 2022-01-05

**samwilsn** 00:22
Blegh... that is so inconsistent, we'll have `frontier`, `homestead`, then `dao_fork` modules 😠

**sky.cactus** 05:21
We were in a hurry and didn't have time to figure out a name.  😆

**sky.cactus** 05:21
(weeks)

**samwilsn** 14:37
yeah, I guess that's okay 😐

**samwilsn** 15:03
State sync in ~27 minutes

**samwilsn** 16:33
State Sync #32
 - <@!564718359304863744> will be polishing up the Tangerine Whistle PR
 - <@!243183686562873344> has a tool to snapshot the state DB using akula, which is much faster than using the debug RPC endpoints.


### 2022-01-06

**vorot93** 22:06
👀


### 2022-01-07

**peter.davies** 13:07
Snapshot tool is now on github: https://github.com/ultratwo/rust-pyspec-snapshot


### 2022-01-08

**vorot93** 09:11
<@!689161464829050960> <@!243183686562873344> why did you guys settle on LMDB instead of its fork that we use, MDBX?

**peter.davies** 11:16
Lack of Python support


### 2022-01-09

**vorot93** 23:30
there are WIP bindings as far as I'm aware
https://t.me/libmdbx

**vorot93** 23:32
I've also noticed you've forked Akula just to make `state` module public - but `akula` crate does public re-export of that module's contents anyway


### 2022-01-10

**peter.davies** 11:43
<@!564718359304863744> I'm starting work on Spurious Dragon

**voith** 12:03
Thanks for the heads up! Please go ahead!


### 2022-01-11

**monkeyontheloose.eth** 12:37
hey, where can i find the spec for an eth block format?, like which bits mean what

**lightclient** 13:54
https://github.com/ethereum/execution-specs/blob/e7cd437f0e239fdad88822ba50dc8d3162b151b0/src/ethereum/frontier/eth_types.py#L98-L117

**monkeyontheloose.eth** 14:25
thanks, how is this serialized tho?

**monkeyontheloose.eth** 14:26
in the same order as it apears?

**lightclient** 14:28
it's rlp serialized in that order

**peter.davies** 20:25
<@840908912294363147> A final element `base_fee_per_gas: UInt` was added to the end for blocks after the London Hardfork.


### 2022-01-12

**peter.davies** 14:10
There are tests that cover the behaviour of the chain in the presence of accounts that have no nonce, no balance, no code, but do have non-zero storage keys.

**peter.davies** 14:10
e.g. https://github.com/ethereum/tests/blob/develop/BlockchainTests/GeneralStateTests/stZeroCallsTest/ZeroValue_TransactionCALLwithData_ToOneStorageKey.json

**peter.davies** 14:11
These edge cases are a nuisance and such accounts cannot be created on chain that follows any version of the Ethereum protocol except at genesis. I propose we declare the behaviour of the chain undefined in their presence.

**samwilsn** 15:49
State Sync #33:
 - <@!243183686562873344> spurious dragon, fix optimized implementation for TW, diff cleaning
 - <@!689161464829050960> lots of diff cleaning.

Tangerine Whistle and Dao Fork are now merged 🎉

**samwilsn** 15:50
Is there any reason why, in EIP-161, the touched accounts are only deleted at the end of the transaction (as opposed to immediately?)

**sky.cactus** 15:54
I'm *guessing* the thing mentioned in the rationale, but I'm not sure.

**samwilsn** 16:07
For anyone not on the call today (which is most of you), we think it's important to test because before spurious dragon, you could return nothing from initcode but still set storage keys.


### 2022-01-13

**mattwills3781** 11:04
Hey everyone .. I'm not 100% sure this is the right channel for this, so feel free to lmk if not...

I think interoperability is critical for trustlessness to be able to exist in the metaverse - If a functional NFT *isnt* interoperable, then surely you have to trust the platform issuing the NFT to actually give it life and therefore value?

For that reason, I'd love to be able to generalise NFT avatar and 3D model support, and for other metaverse platforms to follow. 

Are there any erc721 metadata standards for avatars, or 3D models of any kind?

If not, would anyone be interested in looking into it with me and trying to set one up? Does anyone else have any experience in this area?

**samwilsn** 17:22
Hey! I think that's a great avenue to explore, and would actually bring a lot of value to the space.

Unfortunately, this channel is specifically for specifying the Ethereum protocol itself, and not for contracts or tokens (like NFTs) built on top of it.

You should absolutely continue this research path and hopefully end up with an EIP! That said, I, personally, don't know the best place to start such a discussion... Maybe ask in <#595721451651465227> ?

**mattwills3781** 18:10
Thanks Sam, I appreciate the reply, I'll move it to there 😄


### 2022-01-18

**gurukamath** 21:08
<@689161464829050960> Would love to join the weekly sync calls. Not sure what time it happens though. I’m in the EU time zone. Where can I find the invite?

**samwilsn** 21:09
We normally meet on Wednesdays at 10:30 a.m. ET, which I think is 3:30 pm UTC

**gurukamath** 21:10
That’s perfect


### 2022-01-19

**samwilsn** 15:37
State Sync #34:
 - <@!243183686562873344> has been working on spurious dragon
 - <@!830368514225340436> has been picking up some issues to learn Ethereum 🎉
 - <@!564718359304863744> adding a bit to peter's PR, then next fork
 - <@!689161464829050960> doing a bit of housekeeping and issues


### 2022-01-20

**voith** 18:15
<@!689161464829050960> <@!243183686562873344> 
I have reimplemented EIP 161 and submitted a PR to Peters repo: https://github.com/ultratwo/execution-specs/pull/1

**samwilsn** 19:20
Should I review that one, or let <@!243183686562873344> do that one, then review the whole thing?

**peter.davies** 19:41
I'll merge it in and then we can discuss it in the main thread.


### 2022-01-22

**samwilsn** 19:48
<@!243183686562873344> if you do a CREATE inside of initcode, and an SLOAD, then STOP, does that persist?

**peter.davies** 20:45
I'm confused what you mean

**lightclient** 21:54
can you leave storage in an account with no code by calling CREATE in init code so the nonce gets bumped?

**axic3354** 21:55
`SSTORE` not `SLOAD`

**axic3354** 21:56
I think the account persists as long as there was no execution error and at least one property (value, code, nonce, storage) is not empty.

**peter.davies** 22:12
If you create a contract, set some storage keys in initcode, then return empty code (such as `STOP`) the result depends on protocol version.

**peter.davies** 22:15
Prior to Spurious Dragon you get an empty contract (no nonce, no balance, no code) that has storage. They can be deleted by EIP 161 if touched.

**peter.davies** 22:16
After Spurious Dragon, you get an account with nonce of 1 (because nonce incremented before initcode starts by EIP 161), so not empty and storage persist regardless.

**samwilsn** 22:19
Ah, okay, thanks for clearing that up

**samwilsn** 22:20
I always forget that pesky nonce+1 before initcode

**peter.davies** 22:21
Storage is not a property that prevents deletion by EIP 161. So empty accounts with storage could be created prior to Spurious Dragon and then get deleted when touched (this creates mindbending edge cases).

**samwilsn** 22:28
Could you deploy a contract to an account with storage but was otherwise empty, and keep that storage?

**samwilsn** 22:28
Because that sounds fun

**peter.davies** 22:30
Because `CREATE2` didn't exist prior to Spurious Dragon you who need a Keccak hash collision.

**samwilsn** 22:30
Ah, right.

**peter.davies** 22:30
Different clients would behave differently in that (fortunately impossible) situation.

**axic3354** 22:36
Yeah I see EIP-161 doesn't mention storage. Could this be simplified? I'd vote for getting any changes in which reduce edge cases.

**samwilsn** 22:37
Peter killed the last empty accounts on Friday

**axic3354** 22:37
I know, I was on the call 🙂

**samwilsn** 22:37
Deserves a POAP or something.

**peter.davies** 22:39
I plan to write an EIP to reduce the complexity of EIP 161 by undefining a bunch impossible behaviour that has never happened and can never happen (which is why I killed the remaining empty accounts).

**peter.davies** 22:42
As a heads up, if someone finds a consensus issue involving empty accounts it is probably still expoitable on Ethereum Classic, so be discreet.

**peter.davies** 22:42
I've looked into all the edgecases I could think of and haven't found anything

**samwilsn** 22:43
Good to know, thanks

**samwilsn** 22:43
What clients do they run? Besu?

**peter.davies** 22:43
Besu and a port of Geth called CoreGeth are the two I know


### 2022-01-24

**voith** 11:09
Curious to know what Peter has been upto.


### 2022-01-26

**samwilsn** 03:41
I might miss the next spec sync; will be giving an update on the specs in the <#746566142700814426> meeting.

**peter.davies** 16:20
Decisions made on the call (subject to <@!689161464829050960> approving):
1. After the Spurious Dragon Hardfork is added we will create a `byzantium-dev` branch so EIPs can be individual PRs rather than one massive PR.
2. I will implement Byzantium EIPS 196, 197, 198 and <@!564718359304863744> will do the rest.
3. We will not implement EIP 1283 (which was removed last minute from Constantinople), because it was never implemented on Mainnet.

**samwilsn** 16:22
Sounds great to me!

**samwilsn** 16:22
I'd also be happy with a series of PRs straight into `master`

**peter.davies** 16:24
The main issue is that until Byzantium is finished lots of tests will fail.

**samwilsn** 16:24
From the EIPIP meeting earlier today, hopefully we'll be getting some feedback from devs on how useful this is, and some ideas for structuring EIPs going forward

**samwilsn** 16:25
Ah, okay

**timbeiko** 16:30
It would be nice to present this on ACD sometime soon now that there is a fork beyond genesis 😄

**samwilsn** 16:31
Sure! We can throw something together for the next meeting

**samwilsn** 16:34
If anyone wants to make a more formal presentation, go for it, otherwise I'll just blather on for a minute or two

**timbeiko** 16:36
Friendly heads up that the merge/Shanghai will be first, but we can keep 2-5 mins at the end for a quick shout, or a longer discussion if time permits

**timbeiko** 16:36
That said, I’d *love* if we could use this for Shanghai 😄

**samwilsn** 16:37
I expect it'll just be a "this project exists, take a peek, if you find it useful or useless, let us know"

**timbeiko** 16:37
We might need to also use EIPs and have a weird Frankenstein-process for that one, but it’d be good to be able to start moving over 😄

**samwilsn** 16:37
I want to run a shadow fork through this process before we officially switch over

**samwilsn** 16:37
So shanghai would be done with both ( <:CatVomit:920339102954586133> ) processes

**timbeiko** 16:37
Good idea! I think Shanghai is a good candidate for that, as most of the EIPs are “old”/already ready

**samwilsn** 16:38
How far out is shanghai?

**samwilsn** 16:38
I suspect we'll be ready, but maybe not

**timbeiko** 16:38
Hard to say, but I’d like to hit mainnet in early Q4

**timbeiko** 16:38
So that means testnets Q3, and probably EIPs decided mid-summer or so?

**timbeiko** 16:39
Obviously, the size/scope of the fork will affect this

**samwilsn** 16:39
Seems doable if we keep up this pace

**samwilsn** 16:39
_whips @/voith and @/ultratwo_

**samwilsn** 16:39
I kid, obviously 🙂

**samwilsn** 16:40
You guys have been great, but there's absolutely ~~an~~ no expectation that you continue indefinitely

**samwilsn** 16:48
Oh, something I meant to ask on the call today, is the Spurious Dragon PR good to go? I'll give it one last look and merge if so

**voith** 16:50
The PR looks good to me. But you'll probably have to re-run the tests. The ethash tests are failing again.

**peter.davies** 16:56
Other than the Ethash tests, LGTM.

**samwilsn** 16:56
I've run them locally

**gurukamath** 17:16
Hey Guys. Couldn't make it to the sync up call today due to the parallel ECH meeting.
On point 2, if you guys see fit, feel free to delegate an EIP or so to me. I'd be happy to take a look


### 2022-01-30

**voith** 18:23
I have implemented the following EIPs: 658, 649, 100, 214, 211 and 140. The remaining ones will be implemented by Peter. 
Currently, 3309 state tests are passing  and 1434 are failing. I think that the majority of test failures are because of the missing implementations. 
<@!830368514225340436> If you're interested then you could help me fix some of these tests. I'll be happy to add you as a co-author to any commit that you fix the tests for. If you're interested then  please ping me with the test file names on the PR thread that you decide to fix the tests for. I'll be fixing these when I get the time, so I want to make sure that the work is not duplicated. 
https://github.com/ethereum/execution-specs/pull/443
cc <@!243183686562873344> I have opened the PR early so that you can start working on the rest of the EIPs.


### 2022-01-31

**peter.davies** 13:00
I have changed my github username to `petertdavies`. Github should put redirects in place for repository urls, so this shouldn't break anything.


### 2022-02-02

**samwilsn** 17:32
State Sync #36
 - <@!243183686562873344> brushing up on ECC, thinking about empty accounts, 
 - <@!564718359304863744> Getting all the tests from Byzantinum to pass
 - <@!830368514225340436> Got `ProcessMessageCallOutput` done and is helping on Byzantium

**samwilsn** 17:32
(sorry, forgot to send that earlier)

**samwilsn** 20:00
<@!830368514225340436> what would you think of adding an `error()` static function to `MessageCallOutput` that returns `MessageCallOutput(U256(0), U256(0), tuple(), set(), True)`?


### 2022-02-03

**gurukamath** 06:39
Right now, this collision error instance is initiated only once in the `process_message_call`. But you are right. would be better to handle it using an alternative constructor within the dataclass. Would make it easier to call it multiple times if needed in the future.
I'll implement a `from_error` alternative constructor in `MessageCallOutput`

**samwilsn** 14:43
Naw, if that's the only place, I think it's fine to leave it as is

**samwilsn** 18:15
Are there test fixtures for `ecrecover` with a truncated calldata?

**samwilsn** 18:17
I see `CallEcrecoverCheckLengthWrongV` in Constantinople

**samwilsn** 18:20
In any case, I believe we have a bug, and I've raised https://github.com/ethereum/execution-specs/issues/445 to track it.

**samwilsn** 18:21
On a side note, it's pretty sweet to be able to just `import ethereum`, pick a hard fork, and run some bytecode.


### 2022-02-04

**djrtwo** 15:31
Did y'all ever make a call on whether forks live together in a repo or if you "lock in" a fork in prior releases and then just build from there?
Looks like the former here -- https://github.com/ethereum/execution-specs/tree/master/src/ethereum

right?

**samwilsn** 15:31
Yep, they all live side by side

**djrtwo** 15:31
and if you do that -- do you copy pasta the who lespec and then mod it in the new directory? or do you just specify the diff

**samwilsn** 15:31
It's a copy-then-modify

**samwilsn** 15:32
And for each PR, we review the diff to the previous fork

**djrtwo** 15:32
interesting

have you run into issues where you end up wanting to change something in a previous fork (maybe modularize a function or optimize something) that then has to be rippled forward manually to many forks in the future?

**samwilsn** 15:32
Yep

**djrtwo** 15:33
painful? not so bad?

**samwilsn** 15:33
You can write it once, make a patch, then apply it to the other forks

**djrtwo** 15:33
copy *entire* spec, then modify?

or copy sub-set, then modify

**samwilsn** 15:33
Pretty painful to review

**samwilsn** 15:33
The entire spec

**djrtwo** 15:33
got it

**samwilsn** 15:33
Well, not _exactly_

**samwilsn** 15:34
There are some common bits (like `U256`)

**samwilsn** 15:35
Here's a good example of a backport PR: https://github.com/ethereum/execution-specs/pull/441

**djrtwo** 15:39
right

we only bring forward functions/types/etc that we need to mod/extend and then dynamically build the full for each spec

I like that this allows us to be very clear to contributors what changes, but it has it's own complexities spurring from the fact that mutating things is evil.

**djrtwo** 15:40
unfortunately each of the approaches has drawbacks if different settings

**samwilsn** 15:41
We do some mutating of types to implement the "optimized" module (to sync mainnet), and it's arguably worse

**samwilsn** 15:41
Just because of how careful you have to be monkey patching in python


### 2022-02-07

**mrabino1** 13:33
if there are 7200 blocks/day in PoS... we can do the binomial distribution tk determine probability for being selected to propose a block. what are the stats on being part of a sync committee? thx

**pietjepuk** 13:37
Hypergeometric distribution. Afaik ethdo gives you some probabilities for all (proposal, sync committee) as a function of nr of validators you have.

**mrabino1** 15:12
but for arguments sake, assume just 1. is a sync committee a once in a year event? or thx

**pietjepuk** 15:44
That order of magnitude yes


### 2022-02-09

**samwilsn** 15:50
<@!830368514225340436> This is the test I _suspect_ would catch that bug: https://github.com/ethereum/tests/blob/005931a700d4e4c4fd9e0d158771484403e7cb19/GeneralStateTests/stPreCompiledContracts2/CallEcrecoverCheckLength.json

**samwilsn** 15:50
Haven't verified it though.

**samwilsn** 16:07
Spec Sync #37 
 - <@!689161464829050960> lint tool refactor
 - <@!830368514225340436> Waiting for constantinople mostly (EIP-145), and the import lint
 - <@!243183686562873344> byzantium EC precompiles


### 2022-02-10

**gurukamath** 10:28
This file only has the expected outcome for Berlin, Istanbul and London, as do some of the other tests I found.


### 2022-02-14

**gurukamath** 10:20
The version of the tests relevant to spurious-dragon is under
https://github.com/ethereum/legacytests/blob/d7abc42a7b352a7b44b1f66b58aca54e4af6a9d7/Constantinople/BlockchainTests/GeneralStateTests/stPreCompiledContracts2

I did the check and `CallEcrecoverCheckLength_d0g0v0` as well as `CallEcrecoverCheckLengthWrongV_d0g0v0` already pass with the current specs.


### 2022-02-16

**samwilsn** 16:03
Spec Sync #38
 - <@!564718359304863744> / <@!689161464829050960> - "useless" this week 😉
 - <@!243183686562873344> - precompiles! Only pairing left for the ECC precompiles.


### 2022-02-17

**samwilsn** 23:09
Put up a PR to refactor some of the test code

**samwilsn** 23:09
Can't assign anyone as a reviewer, but feel free to take a peek 🤣


### 2022-02-22

**voith** 16:01
I reviewed it.

**samwilsn** 16:27
I'm just going through the Byzantium PR

**samwilsn** 18:58
Looks good!

**samwilsn** 18:59
Couple trivial changes I can apply if you'd like <@!564718359304863744>

**voith** 20:14
Please do! I don't think I'll be able to get to back to addressing your comments anytime soon.

**samwilsn** 20:14
No worries! I'll take care of my comments

**samwilsn** 20:14
Other than that, good to merge?

**voith** 20:15
Yup good to go from my side.

**samwilsn** 20:15
Great

**samwilsn** 20:15
Thanks again for all the help!


### 2022-02-23

**samwilsn** 15:36
Spec Sync #39 
 - <@!689161464829050960> Been reading the Byzantium PR
 - <@!243183686562873344> Byzantium pre-compiles
 - <@!830368514225340436> was on vacation! and deduplicated the VM tests loader

**chfast** 21:35
I have crazy idea to compile this Python EVM to a shared library with EVMC interface and use in fuzz-testing.

**samwilsn** 23:27
Oh please do 😈

**samwilsn** 23:28
Nuitka might be a good avenue to explore for that?

**samwilsn** 23:30
If you do, and run into any compatibility problems, raise issues. I'd like to keep the spec running on as many platforms as possible.


### 2022-03-02

**samwilsn** 15:45
Spec Sync #40
 - <@!243183686562873344> has 19 test failures left in the ECC precompiles, added support for bool in RLP.
 - <@!830368514225340436> put back tests that were accidentally removed, fixed ecrecover bug.
 - <@!689161464829050960> touched up Voith's byzantium PR


### 2022-03-03

**voith** 20:32
Hey guys, EIP 155 has been on mainnet for a while now. But it seems like Chain ID is not a hard requirement. 
I just executed a TX without Chain ID on goerli and then replayed it on kovan. 
The spec says so too: https://github.com/ethereum/execution-specs/blob/1ed7b5d9bc43223637e4f4796180d67b44d82c48/src/ethereum/spurious_dragon/spec.py#L631-L639
Any idea why Chain ID hasn't been made a hard requirement?

**samwilsn** 20:46
I don't think there's a strong reason to _require_ chain id

**samwilsn** 20:47
Some things (like universal deployers) can't work if the transaction has a chain-id

**voith** 20:51
Thanks for the answer. I didn't know of such applications


### 2022-03-04

**sky.cactus** 04:21
Any old signing tools would break and anyone who happens to have a prepared signature not yet deployed would break.


### 2022-03-09

**samwilsn** 15:40
Spec Sync #41
 - <@!689161464829050960> besides review, not much on the specs.
 - <@!243183686562873344> put up the ECC pre-compiles (docs broken, sam to fix); now working on exception reform. Made a patch to port changes between hard forks.
 - <@!564718359304863744> found an interesting test case for the ECC pre-compiles
 - <@!830368514225340436> implementing Constantinople EIPs. Looking at an EVM trace implementation.
 - <@!497280885645639691> `CREATE2` implementation


### 2022-03-10

**peter.davies** 11:08
How should I refer to the specs in `github.com/ethereum/execution-specs` in written documents? I want to call them the "Executable Execution Specifications", but that's just awful.

**timbeiko** 13:59
Execution Layer Executable Specification?

**timbeiko** 13:59
Ethereum Execution Layer Executable Specifications 😂 ?

**timbeiko** 13:59
EELES

**3xmd1559sporebraytondingo** 14:01
I really hope I'm not the only person who'd love to call it EELS (Otters eat eels, so I'm not sure how to feel about Erigon). https://github.com/ethereum/execution-specs/issues/440

**3xmd1559sporebraytondingo** 14:03
(in the scheme of things I am just making silly noises here however)


### 2022-03-11

**samwilsn** 17:41
Ethereum Executable Reference Implementation: Execution?

**samwilsn** 17:41
Or eerie for short

**samwilsn** 17:43
eeric is also decent, should we want a consistent naming scheme


### 2022-03-12

**voith** 16:43
RERI: Readable Executable Reference Implementation

**djrtwo** 20:05
spec executable trivial implementation (SETI)


### 2022-03-13

**peter.davies** 13:47
I would be up for going with Ethereum Execution Layer Specifications and having a graphic of some eels as our logo.


### 2022-03-14

**samwilsn** 18:08
And some elk antlers for ECLS?

**samwilsn** 18:09
Was joking, but having branching antlers actually wouldn't be bad imagery for consensus <:thinking_happy:748711959213506601>

**odyxes** 20:42
Hello I have a somewhat question about the pseudo-randomness described in the spec, should I ask it here or is there a more suitable channel ?

**samwilsn** 20:43
Ask away!

**odyxes** 20:51
In the specs we can see that the randao mix of an epoch is computed with the randao reveal of each received block. But I wonder, what if a validator sees a block which turns out to not belong to the canonical chain ? 
I don’t see the part where the randao reveal is subtracted from the randao mix. I understand that being added with a xor we can remove it easily but I don't see in the specs where this process is explained...

**ajsutton** 21:17
You never need to remove blocks that aren't part of the chain - you always start from the state of the parent of the block you're importing.  So blocks that aren't part of that chain never have any effect on that state (they affect the state from their fork).

**odyxes** 21:35
I don't speak about removing blocks, I am wondering what is the right behaviour to have in order to compute the seed. And particularly, I am asking whether the randao mix of each epoch is computed with every block of this epoch or only the ones in the canonical chain (which is the chain given by the fork choice)

**odyxes** 21:35
Is my question clearer ?

**ajsutton** 21:44
Same answer. 🙂 The randao mix is in the state. Stop thinking canonical or not and start thinking about forked chains updating a state that is specific to their fork.

**odyxes** 21:49
Ok I see, thank you !
So just to be sure, each fork has its own randao mix ?

**ajsutton** 22:04
Yes


### 2022-03-16

**voith** 13:00
Won't be able to make it to the meeting today. I have been working on getting the transaction tests to pass.

**samwilsn** 14:53
Spec Sync #42
 - <@!689161464829050960> been a bit slow on reviewing, sorry!
 - <@!243183686562873344> put up the PR for byzantium ECC pre-compiles, checking byzantium sync.
 - <@!830368514225340436> EVM trace PR is up, also checking sync


### 2022-03-17

**samwilsn** 14:54
Ugh, what I wouldn't give for rustdoc right now.


### 2022-03-18

**samwilsn** 20:37
https://github.com/ethereum/execution-specs/pull/476 is up, should anyone want to review!


### 2022-03-21

**peter.davies** 12:32
My observation is that build system integration tends to get locked in early in a language's history. So the newer the language the better the build system (due to overall improvements in build system design).

Rust > Haskell > Python > C in terms of build systems just because of the age of those languages.

I think something similar applies to doc tools.

**peter.davies** 15:22
<@689161464829050960> Can we move Spec Sync this week to avoid the clash with the Protocol Guild call?

**peter.davies** 18:58
Also, I think my entire update on the sync call this week will be "have been off sick with COVID".


### 2022-03-22

**samwilsn** 19:25
There's also an attitude problem with Python and JavaScript developers, in particular 😉

**samwilsn** 19:25
I haven't looked recently, but Go's documentation tools seem a bit dated for how new the language is.

**samwilsn** 19:27
Does noon ET (16:00 UTC) work for everyone?

( <@!497280885645639691> <@!564718359304863744> <@!830368514225340436> <@!543900561460822016> )

**voith** 19:43
works for me.

**gurukamath** 20:07
Yeah. It works for me


### 2022-03-23

**sky.cactus** 05:09
Everything from Google feels dated to me.  😬

**samwilsn** 16:08
Spec Sync #43
 - <@!564718359304863744> working on getting all tests to pass, specifically frontier transaction tests; and bug fixes
 - <@!689161464829050960> got the docs build working again, have to write a doc describing the next-gen EIP process
 - <@!243183686562873344> been out of commission
 - <@!830368514225340436> evm trace PR feedback, put up a PR for a tool to create new hard forks

There's still a bug in byzantium that's preventing chain sync, so we're holding off on merging constantinople until that's sorted out.

**samwilsn** 19:43
Some discussion on how the specifications might be used in the future: https://ethereum-magicians.org/t/core-eips-in-an-executable-spec-world/8640


### 2022-03-25

**samwilsn** 16:27
<@!243183686562873344> is 473 good to go?

**peter.davies** 16:47
Yes, see my comment.

**samwilsn** 16:48
That's why I was asking 😉

**samwilsn** 16:48
I like the approach that's there, and we can always add the `child_evm.logs.clear` calls later.

**samwilsn** 16:48
The numbering or push/pop-on-revert approaches seem too complex to me

**samwilsn** 16:49
There's still another issue with Byzantium IIRC?

**peter.davies** 17:16
Yeah, hopefully you'll get another PR soon.


### 2022-03-29

**peter.davies** 13:58
<@!689161464829050960> We have a broken build due to upstream issues. Please can you pull one of upgrading black (https://github.com/ethereum/execution-specs/pull/486) or pinning click (https://github.com/ethereum/execution-specs/pull/485) .

**samwilsn** 15:45
I agree with Voith: upgrading to the newest black is the way to go.

**samwilsn** 15:45
Just going over those changes now

**samwilsn** 15:45
Wonder how feasible a diff-of-diffs tool would be...

**samwilsn** 15:50
Plus `a**2` is much closer to math notation than `a ** 2` 😛


### 2022-03-30

**samwilsn** 14:43
Spec Sync #44
 - <@!689161464829050960> looking into funding and PRs
 - <@!830368514225340436> bug fixes, CI fixes, and porting changes into constantinople
 - <@!243183686562873344> refactoring and syncing byzantium


### 2022-03-31

**odyxes** 17:55
Hi, I have a question regarding the specs :). The function  `compute_proposer_index`  seems to only need the seed of the epoch as source of pseudo randomness to determine the new proposer. So I was wondering how this function could be used to choose several proposers during a whole epoch ? Isn't there a need to incorporate the slot in the pseudo randomness?


### 2022-04-01

**potuz** 00:39
the state has the mixin, the seed is used to compute a shuffle, and after that the proposers are ordered.

**odyxes** 15:38
And when is that done ?

**odyxes** 15:39
When does a validator knows he has got to propose a slot at a specific slot for sure ?

**pietjepuk** 17:52
Start of an epoch (and in some cases, earlier)

**odyxes** 20:06
Ok thank you very much !

**odyxes** 20:06
I reread the specs and indeed the seed used to determine the proposer uses the slot !

**odyxes** 20:06
[attachment: unknown.png]

**odyxes** 20:07
I must have missed the last part !

**odyxes** 20:07
thanks again


### 2022-04-02

**potuz** 00:34
earlier than 2 slots in advance I think it's completely impossible (as a slashing can happen this slot and be included in the next one). One slot in advance is probably theoretically possible (assuming you trust that if there was any previous slashing you would have seen it) but it's tough to say for sure.

**ajsutton** 05:37
The proposers are fixed for the entire current epoch. So you can calculate them all once you have the last block of the prior epoch. 
If a scheduled proposer is slashed they are still scheduled to propose but the block will be rejected resulting in an empty slot.

**potuz** 08:43
Yeah I think this all clients do. But with the merge we're thinking on guessing the shuffle for the next epoch even before having the last block. You can accurately guess for next epoch, but a slashing in the last slot for example can change the shuffling

**ajsutton** 08:51
Yep or a change in effective balance can change it though less likely. 
That said you have just as long to prepare a block at the start of an epoch as any other slot since you need to now the parent block to be able to select transactions etc anyway.


### 2022-04-03

**shresth** 19:58
Hey guys I am trying to understand the sync protocol and light client specs in the Altair specs. I don't understand the use-case / motivation of 
 `finality_header` and `finality_branch` in the `LightClientUpdate(Container)` 
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/sync-protocol.md#lightclientupdate

**shresth** 20:00
In my understanding sync committee is always signing the tip of the chain and the signature is included in next slot. I don't understand the relation with the finalised block


### 2022-04-04

**potuz** 00:03
The state of the light client is maintained in the `LightClientStore` structure that keeps track of the last finalized header, this structure gets updated with the appropriate header from the `LightClientUpdate`

**shresth** 06:39
If we don't want to know about the last finalised header then both the structures are not required?

**shresth** 06:40
Like if we are only interested to know about the tip of the chain which is `header`

**shresth** 07:22
Also on the Altair update there is no mention about the changes made to the block proposer logic to handle sync committee? I am interested to know what checks does the block proposer makes before adding the Sync Committee signatures

**potuz** 09:03
The p2p aspects of light clients has not been finalized. I suggest you take a look at this proposal <https://github.com/ethereum/consensus-specs/pull/2802> that handles an optimistic sync for them.

**potuz** 09:04
Also <#595701319793377299> is a more appropriate channel as this one is mainly used by people writing an executable version of the execution specs

**odyxes** 10:32
Now I'm checking the specs of *bellatrix* and I see that in the ExecutionPayload the 'beneficiary' of the `free_recipient` is an **ExecutionAddress**. Maybe it is a dumb question but I don't see the coinbase transaction, does it disappear with the merge ?

**pietjepuk** 10:37
https://github.com/ethereum/execution-apis/pull/130

**odyxes** 11:58
Thx !

**dapplion** 15:24
Is there any standard to differentiate between addresses of different chains? For example a naive
```
kovan:0x596e8221a30bfe6e7eff67fee664a01c73ba3c56
polygon:0x596e8221a30bfe6e7eff67fee664a01c73ba3c56
```
?

**sky.cactus** 18:43
Gnosis does something akin to that technique.  I'm not sure if it is standardized anywhere though.

**sky.cactus** 18:43
It may be worth reaching out to them to see if they are following a standard, and if so what is it.

**dapplion** 20:31
Got a link to https://eips.ethereum.org/EIPS/eip-3770 looks like it! Cool initiative 👍

**samwilsn** 21:50
I'm surprised the multicodoc people don't have something


### 2022-04-05

**sky.cactus** 04:57
You should encourage the authors to push that EIP through to final.

**samwilsn** 05:00
Probably should move the list of short names into the EIP itself

**samwilsn** 05:00
But it looks solid

**samwilsn** 05:01
Kinda wish they did `eth:0DA0C3e52C977Ed3cBc641fF02DD271c3ED55aFe` and dropped the 0x though.

**sky.cactus** 05:02
It is still a draft, so now is the time to change it!

**samwilsn** 05:04
Just reading the discussions thread


### 2022-04-06

**samwilsn** 04:18
I may or may not make the upcoming sync call so go ahead without me if I'm not there.

**samwilsn** 14:50
State Sync #45
 - <@!243183686562873344> has been doing some refactoring, and raising some pre-compile+gas bugs. Almost exactly one third done syncing byzantium 🎉 
 - <@!830368514225340436> incorporating the feedback for the constantinople PR, fixing some tests running twice
 - <@!689161464829050960> porting some stuff into constantinople, some more funding calls

**samwilsn** 16:03
Just noting this down here as a self-reminder, but <@!683653554631868440> and I are thinking of walking through porting https://eips.ethereum.org/EIPS/eip-615 to the execution-specs, just to see how it would look.

**gcolvin** 21:28
I wouldn't go so far as porting, just looking at it and considering what it would take.


### 2022-04-07

**samwilsn** 20:46
Is that something you'd be interested in doing on a call some time?

**samwilsn** 20:46
---

Issues are up for Istanbul (sorry for the wait 😅 ):

https://github.com/ethereum/execution-specs/milestone/7


### 2022-04-08

**odyxes** 08:53
I found this EIP which states that block will stop with the merge https://eips.ethereum.org/EIPS/eip-3675#removing-block-rewards, I thought I'd let you know since the pull request does not indicate this

**timbeiko** 16:46
<@357182713440239623> we keep the `COINBASE`/`feeReceipient` value to receive txn fees, but it isn't credited 2 ETH/blocks post-merge


### 2022-04-13

**samwilsn** 14:40
State Sync #46
 - <@830368514225340436> refactored tests
 - <@689161464829050960> holding everything up with slow PRs ^^;;


### 2022-04-20

**samwilsn** 14:22
I'm going to be a bit late for the meeting today

**samwilsn** 14:22
Feel free to start without me, or skip if you're all at devconnect

**samwilsn** 14:36
My update:

Literally nothing on the specs project this week. I'll be catching up on reviews over the next week.


### 2022-04-22

**samwilsn** 16:15
I've been pretty distracted with another (hopefully short) project, so I might not have a chance to review quickly :\


### 2022-04-25

**samwilsn** 17:51
<@243183686562873344> would you be willing to give a walkthrough of your opcode refactoring PR on wednesday?

**peter.davies** 17:51
Sure, during the normal meeting?

**samwilsn** 17:51
Looks like it has the gas calculation change, and the memory expansion change?

**samwilsn** 17:51
Yep

**samwilsn** 17:52
It's just hard to see where the meaty changes are among all the repetitive ones 😛

**samwilsn** 17:55
I think istanbul is good, minus the missing eip(s)

**peter.davies** 17:58
If you like the opcode changes, I'll get the PR ready so I can do one big change immediately after Istanbul lands.


### 2022-04-27

**gurukamath** 12:19
Won’t be able to make it to the sync call today. No updates from me either.

**samwilsn** 15:04
State Sync #47
 - <@689161464829050960> Reviewed Istanbul
 - <@243183686562873344> Put up a draft PR refactoring opcodes in the EVM


### 2022-05-02

**samwilsn** 15:17
Where are we at with `CHAINID`?

**samwilsn** 15:17
Or was it already added to the PR and I'm just behind the times? 😛

**voith** 15:20
is this what you're looking for:
https://github.com/ethereum/execution-specs/commit/e87859b06987d92111c5a11151f1298037dbab63

**samwilsn** 15:21
https://github.com/ethereum/execution-specs/issues/497 this one

**voith** 15:23
Ah I see, 
<@497280885645639691> seems like the right person who can answer this question.

**samwilsn** 15:23
Probably a question for <@497280885645639691>


### 2022-05-04

**samwilsn** 14:31
I popped in to the call but I'm not sure if my audio isn't working

**peter.davies** 14:32
I and Guru are here. Do you want us to wait a few minutes while you sort out your technical problems?

**samwilsn** 14:33
Go ahead without me. I just got pulled into the EIPIP meeting.

**samwilsn** 14:33
My only discussion topic for this week is that we can make a stub implementation for CHAINID

**samwilsn** 14:34
I think <@497280885645639691> has a more correct implementation that pulls the value from the genesis file.

**sky.cactus** 15:10
Should we reschedule either the EIP meeting or your specs meeting?

**sky.cactus** 15:10
If they conflict every time that feels bad.

**qizhou** 19:43
Hi guys.  I am proposing EIP-5027: Remove the limit on contract code size.  I understand that this is rather controversial topic in history (see https://ethereum-magicians.org/t/removing-or-increasing-the-contract-size-limit/3045) but I feel the demand is much stronger than 3 years ago, and the technical side is ready (as we have implemented one and run on our Ethereum-sidechain testnet).  Happy to receive comments and suggestions!  https://github.com/ethereum/EIPs/pull/5027/files

**samwilsn** 20:31
Probably 🤣 

I didn't expect to be needed in the EIPIP meetings this often.

**samwilsn** 20:33
Oh hey! I'm glad you brought this up here 😄

That said, I'm not sure what channel is the best place for this discussion. <@552133098075193354> might know?

**samwilsn** 20:33
<@830368514225340436> <@243183686562873344> Can we move the sync to the same time on Tuesdays?

**timbeiko** 20:34
So, we've paused adding new EIPs for the next fork for now. If you do want to get some feedback from devs on the ACD calls, you are welcome to join and if we have time, we will cover it. If you don't see this as an urgent change, I'd recommend waiting a few more weeks until coming on as we'll hopefully be a bit less busy with merge work 😅

**samwilsn** 20:35
So basically stick it on an ACD agenda to get some feedback?

**timbeiko** 20:46
yep, but expect that the next call or two may not have the time to cover it

**qizhou** 21:08
Sure!  I would like to join the ACD calls.  BTW: what is the full name of ACD and where to find the time/link?  Thank!

**qizhou** 21:09
And many thanks for Sam's introduction!

**timbeiko** 21:40
AllCoreDevs, and the agendas are available here: https://github.com/ethereum/pm/issues/518 

Next one is next Friday 14:00 UTC, and we post the zoom link right before the calls in <#745077610685661265>


### 2022-05-05

**gurukamath** 04:07
Sure. I’m ok with that


### 2022-05-10

**samwilsn** 14:55
State Sync #48
 - <@689161464829050960> governance update, and review of istanbul
 - <@243183686562873344> porting the optimized state to Rust
 - <@830368514225340436> applying PR review feedback

We've decided to go with loading the chain id from the genesis file.


### 2022-05-17

**samwilsn** 14:45
State Sync #49
 - <@830368514225340436> has been working on improving the diff generation (specifically not generating diffs for unchanged files.)
 - <@689161464829050960> has been working on polishing the Istanbul PR (removing `CHAIN_ID` and loading it from the genesis file.)
 - <@243183686562873344> Porting the optimized state to Rust and adding a flag to use it for pytest.

**samwilsn** 15:34
Huh, <@243183686562873344> <@830368514225340436>, are there no tests for Muir Glacier?

**peter.davies** 15:41
There are difficulty tests https://github.com/ethereum/tests/tree/develop/DifficultyTests/dfEIP2384, can't see why any other type of test could be worth it since Muir Glacier is a one line change to the difficulty formula.

**samwilsn** 15:42
I saw those, but they're under `Berlin`?

**peter.davies** 15:45
`tests/DifficultyTests/dfEIP2384/` doesn't seem to be "under Berlin" to me.

**samwilsn** 15:46
[attachment: unknown.png]

**samwilsn** 15:46
I don't understand the structure of the test JSON, so I might be worried about nothing ^^;;

**peter.davies** 15:49
Berlin has the same difficulty rules as Muir Glacier and it's a bit of a pseudofork (doesn't even exist on POA).

**samwilsn** 15:50
Ah, so I'll just not make a tests dir for Muir.

**peter.davies** 15:51
I think `muir_glacier` should not have a test directory in the same way as `dao_fork`.

**samwilsn** 15:51
Ideally I'd like to get the code coverage up to 100%, but that's a long term goal.

**peter.davies** 15:52
Does the coverage tool have an exclude option?

**samwilsn** 15:52
🙃


### 2022-05-21

**samwilsn** 00:51
<@243183686562873344> I updated your `destroy_storage` pr, lemme know if it looks good!


### 2022-05-24

**samwilsn** 02:08
I'll be on a train during our sync tomorrow. If I have internet, I'll be on 🙂

**peter.davies** 14:21
I won't be able to make sync today.

**gurukamath** 14:32
Ah. Ok
I’ll leave the call then

**samwilsn** 23:40
So I missed the sync, and my bike broke on the ride back 🙃

**samwilsn** 23:41
But my update:

 - went though and merged a few PRs, and updated some of the open ones to include muir glacier.

**samwilsn** 23:42
I'm pretty behind on the reviews. If either of you approve, I'll merge


### 2022-05-25

**sky.cactus** 06:46
Can I get another editor to review https://github.com/ethereum/EIPs/pull/5105 please?  <@689161464829050960> <@543900561460822016> <@683653554631868440> <@425279588009246720>

**sky.cactus** 06:46
It is blocking *all* merging in the repository right now, so somewhat urgent to get fixed.


### 2022-05-27

**gcolvin** 13:51
Looks like you fixed this somehow as a I slept?

**sky.cactus** 13:52
😆 I hope your >24 hour long sleep was good!

**sky.cactus** 13:52
But yes, Sam approved.

**sky.cactus** 13:54
Also, I just realized I asked this in the wrong channel.  Sorry spec people!

**samwilsn** 15:40
No worries 😛

**samwilsn** 15:41
<@243183686562873344> two questions:

 - How's the rust implementation of the optimized db going?
 - I want to start running the specs on Quilt's server. What's the latest on the sync tool?


### 2022-05-30

**peter.davies** 15:30
It's basically done, just hunting some final bugs. Should get a PR to you tomorrow.


### 2022-05-31

**samwilsn** 14:45
Spec sync #50
 - <@689161464829050960> more PR reviews! Still not caught up though.
 - <@243183686562873344> put up the PR for the new Rust optimized state!


### 2022-06-01

**samwilsn** 19:10
Any other refactoring we want to include before I start berlin? I'll base it off <@243183686562873344> 's rust state PR if we're go to go.


### 2022-06-05

**samwilsn** 14:59
<@&595685821026271242>


### 2022-06-07

**samwilsn** 14:39
Spec Sync #51
 - <@689161464829050960> starting setting up a continuous sync (but paused waiting on the new Rust optimized state)
 - <@243183686562873344> tracking down some some bugs in the optimized state (and found a bug our homestead `DELEGATECALL`)
 - <@830368514225340436> worked on changing the theme for the generated documentation


### 2022-06-08

**samwilsn** 18:18
The (incomplete) berlin PR is up and ready for more PRs.

**samwilsn** 19:05
<@243183686562873344> some _extremely_ picky feedback on `rust-pyspec-db`:

 - `DB` should be `Db`
 - `open` -> `with_path` or just `file`
 - `open_in_memory` -> `new` or just `memory`
 - `begin_mutable` -> `begin_mut`
 - `delete_db` -> `delete` I think?

 - `get_metadata` -> `metadata`
 - why `store_code` and not `set_code`?
 - Should `store_code` return the new code hash when trying to overwrite an existing key, or an error, or the old code hash?
 - `get_code` -> `code`
 - `get_account_optional` -> `try_account`

 - I'd recommend adding `#[derive(Debug)]` to everything you can.
 - Readme is out of date regarding `get_storage`

**samwilsn** 19:47
The incomplete berlin PR is up and ready


### 2022-06-09

**peter.davies** 14:10
`store_code` does two things: calculates the code hash and stores the code in the DB so that `get_code` can turn a code hash back into code later.

**peter.davies** 14:13
I'm going to call them `hash_and_store_code` and `code_from_hash` so that it is clearer.

**samwilsn** 14:32
Ah, I see. So if you store two different code buffers, they'll be at different locations. Dunno how I missed that 😛

**samwilsn** 14:32
I strongly prefer `store_code` over `hash_and_store_code`, at least in Rust.


### 2022-06-10

**peter.davies** 10:46
Also if two accounts have the same code (this happens with `DELEGATECALL` proxies) the code is only stored once.

**samwilsn** 14:05
Yep, that makes sense


### 2022-06-13

**samwilsn** 17:07
I'm happy to introduce <@886437394675548190>, who'll be helping us with the specs for the next couple months 🎉


### 2022-06-14

**samwilsn** 14:34
Spec Sync #52:
 - <@689161464829050960> merging PRs (way late as usual.)
 - <@830368514225340436> been diving into the documentation generation stuff, specifically the integer constants that are generating correctly.
 - <@243183686562873344> sync tool updates.
 - <@886437394675548190> setting up the build, learning about ethereum, and issue #533

**samwilsn** 14:37
Seriously though, if I'm holding up a PR, please ping me on here. I get _way_ too many github notifications 🤣

**gurukamath** 14:49
Just one thing that I forgot to mention on the call. If you want me to help out with any of the Berlin EIPs, do let me know. I can pick some stuff up if needed

**samwilsn** 14:57
For sure. I'll redo the branch today with the latest changes.

**samwilsn** 17:06
Do either of you ( <@830368514225340436> or <@243183686562873344> ) use OSX for the specs?

**peter.davies** 18:14
No, Linux (Mint) here

**gurukamath** 20:44
Use macOS for dev

**samwilsn** 22:27
How do you have pypy set up? I was trying to get it working with <@886437394675548190> but it complains about a missing pip when we run it from the same virtualenv as cpython.


### 2022-06-15

**gurukamath** 07:04
Good question. I am currently on Apple M1 which does not play very well with PyPy at all.
Tbh, since I do most of my development on CPython anyway, I decided not to pursue the PyPy setup beyond the most trivial attempts.

For now, I just rely on CI to show me if there are any issues with pypy3 (which has never been the case thus far). Will probably get back to setting up pypy at a later point

**samwilsn** 17:11
Alright, berlin is back up: https://github.com/ethereum/execution-specs/pull/543


### 2022-06-21

**tharda** 10:08
hey there 🙂
I am working to understand the rewards of staking in ETH2 
I have found this formula but I dont if I am applying it correctly:
Is the sum of active balances supposed to be the real balance, or the effective balance of each active validator?
Thanks!
[attachment: unknown.png]

**jgm** 10:13
Effective balances.

**jgm** 10:14
(That information is also out of date since the Altair hard fork regarding the inclusion delay, you should check out the specs for the current way this works.)

**samwilsn** 12:42
I won't be able to make today's sync. My update is that I've made the berlin branch, and am working on the modexp implementation.

**gurukamath** 15:00
Spec Sync #53:
<@830368514225340436> Raised a PR for `MAX_VALUE` rendered doc with some additional improvements. The PR is ready for review/merge
<@243183686562873344> Worked on optimised state sync, primarily the self-destruct part

**naomi.nay** 15:22
Sorry I missed the sync today! My update is that I've been spending the week reading and learning more about Ethereum. I've read Ethereum.org, the Ethereum Yellow Paper, and I started looking at the code


### 2022-06-22

**tharda** 10:57
hi 🙂 Thanks for this, yup I am working since Genesis and I guess this is valid for Phase0 right? I am having some trouble because the max reward at the very first epochs is sometimes less than the balance increase of a certain validator, therefore I guess there is something I am doing wrong
Is it possible I get some help? Thanks!


### 2022-06-28

**gurukamath** 13:21
I won’t be able to make it to today’s sync call

**samwilsn** 14:46
Spec Sync #54
 - <@689161464829050960> tried a bunch of things to speed up the doc generation process, so far the only noticeable effect has been from parallelizing `rstdiff`. Also has the new `modexp` implemented, but is working on tests.
 - <@243183686562873344> started working on the berlin changes, applied to talk at devcon, fixing performance in the optimized state. Targeting one second block processing time.
 - <@886437394675548190> cleaned up some diffs between forks,  still looking at those, and wrote an introduction for the specs.

**samwilsn** 14:47
```
pip install -e '.[test,lint,optimized,doc]'
```


### 2022-07-05

**samwilsn** 14:38
[attachment: Screenshot_2022-07-05_at_10-40-06_Ethereum_Specification_Ethereum_Specification_documentation.png]

**samwilsn** 14:39
[attachment: Screenshot_2022-07-05_at_10-41-06_Ethereum_Specification_Ethereum_Specification_documentation.png]

**samwilsn** 14:40
Spec Sync #55 
 - <@689161464829050960> put up modexp
 - <@830368514225340436> getting started on EIP-1559 🎉 
 - <@243183686562873344> fixed a bug in the return data buffer; implemented the rest of berlin

**samwilsn** 15:32
Hm, does our `modexp` implementation suffer from the same issue as https://github.com/ethereum/execution-specs/issues/445 ?


### 2022-07-06

**naomi.nay** 17:40
Sorry I didn't make the sync yesterday, my update is that I've been working on the code docs for the spec.py file in each of the forks


### 2022-07-11

**gurukamath** 16:11
Will not be able to join the call tomorrow. Updates from me include review of the current Berlin PR and further understanding of 1559 for London implementation.

**samwilsn** 16:11
I'm still stuck on modexp ^^;;

**samwilsn** 16:12
In the EIP, it uses `((exponent & (2**256 - 1)).bit_length() - 1)` but geth uses the 32 most significant bytes?

**samwilsn** 16:13
See https://github.com/ethereum/go-ethereum/blob/714fb302a5f1c19dc2fc3973d01210f4e2624a91/core/vm/contracts.go#L317

**peter.davies** 16:22
I think the EIP is supposed to mean 32 most significant bytes

**samwilsn** 16:22
Yeah, that's what I've gathered.

**samwilsn** 16:23
Nethermind has a great comment:

```
// Geth takes head here, why?
```

**peter.davies** 16:23
Presumably the test harness they used passed the 32 most significant bytes of the exponent in the `exponent` variable.

**peter.davies** 16:24
The modexp EIPs are really bad at failing to explain *why* they the formula is what it is.

**samwilsn** 16:24
Then why do the `& (2**256 - 1)`?

**samwilsn** 16:25
But yeah, I think you're right. The variable should at least be named `exponent_head` 😛

**peter.davies** 16:25
My guess is a bug in the test harness concealed a bug in the specification.

**samwilsn** 16:26
I'm also not exactly sure what to do when `.bit_length() - 1` is a negative number.

**samwilsn** 16:26
Say, for example, you set an `exponent_length` of 100, with a value of zero.

**samwilsn** 16:26
(so 100 zero bytes)

**samwilsn** 16:27
Pretty sure geth just clamps that fragment to zero.

**peter.davies** 16:34
`(8 * (exponent_length - 32)) + ((exponent & (2**256 - 1)).bit_length() - 1)`  basically just means `exponent.bit_length() - 1`, but with an exception that you are only required to look at the highest word (32 byte words here). If the highest word is zero, you assume the highest bit of remaining words is set.

**samwilsn** 16:35
Yeah, that's what I figured

**peter.davies** 16:35
Of course, if the entire highest word is zero the caller should have specified a shorter word length.

**samwilsn** 16:35
Agreed 😛

**samwilsn** 16:35
But still, the right hand side of that expression can go negative

**peter.davies** 16:37
It kinda proves the point of this entire project, that EIPs contain code that is blatantly broken in ways that suggests it has never suffered the rigors of execution.

**samwilsn** 16:37
Yep

**samwilsn** 16:38
I think I'm going to have to make a PR to update this EIP once I get it working.

**samwilsn** 16:38
Oh, interesting. I guess we don't need to make an estimate any more, since the `adjusted_exp_length` doesn't change.

**peter.davies** 16:41
The definition of `adjusted_exp_length` is exactly the same between both versions. It just gets renamed to `iteration_count`.

**samwilsn** 16:42
Interesting... so why did we have the estimate before, if it only depends on the first 32 bytes of the exponent?

**peter.davies** 16:51
The way I implemented it, we do an initial gas estimate after reading only the lengths. This avoids lots of edgecases involving excessively long lengths (due to failing out of gas). Reading the first 32 bytes of `exponent` is not trivial because they come after all the bytes of `base`.

**samwilsn** 16:59
True, though in our implementation, it's already in memory, no? 😛

**peter.davies** 18:51
Those calls to `right_pad_zero_bytes` could easily fill all available memory, so we have to protect them with a gas check.

**peter.davies** 18:58
I am on holiday from Wednesday for the rest of this week and then am at EthCC the following week, so I won't be around as much. I will be at spec sync tomorrow, but not the following week.


### 2022-07-12

**samwilsn** 14:36
Spec Sync #56
 - <@689161464829050960> got a few more modexp tests passing. Still plugging away at it.
 - <@886437394675548190> working on the next hard fork docs
 - <@243183686562873344> better extraction of historical states (faster!)

**samwilsn** 16:46
<@243183686562873344> did you handle precompiles in access lists?

**samwilsn** 16:46
i.e. the note in `precompsEIP2929Filler.yml`

**peter.davies** 16:53
Yes, we pass those tests.

**peter.davies** 16:53
https://github.com/ethereum/execution-specs/pull/554/commits/a6a9c5acd53900c9b61a5255f55b8a811c526576#diff-4b2e1a485bc28fa10430183dfc23fb0975a24c5ff1361b384bcea680be32172fR97 <- Implementation is here

**samwilsn** 17:23
Perfect. Just wanted to make sure

**samwilsn** 22:03
```python
def subtract_gas(gas_left: U256, amount: Union[U256, Uint]) -> U256:
    if gas_left < amount:
        raise OutOfGasError

    return gas_left - U256(amount)
```

**samwilsn** 22:03
How would we feel about this for `subtract_gas`?

**samwilsn** 22:04
It would treat all `amount > U256.MAX_VALUE` as `OutOfGasError` instead of the parent frame throwing a `ValueError`.


### 2022-07-13

**peter.davies** 10:21
I think the best thing to do is to do all gas computation as `Uint`. I will make a "gas and memory refactoring v2" that does this and other things in the meantime.

**samwilsn** 13:55
That could work. Is it possible for a block to go over `U256.MAX_VALUE` cumulative gas used?

**samwilsn** 13:55
Not that it ever would in practice, just curious theoretically.

**peter.davies** 14:07
There are a number of such impossible situations. It's not clear to me whether there is well defined behaviour in them. Some of them have tests written and various clients (including us) have refused to implement them.

**peter.davies** 14:09
We will need to formally address rules around impossible situations in due course.


### 2022-07-18

**samwilsn** 18:29
Should we generate a pretty table in the root of the documentation with the fork blocks and links to the `spec` file?

Something like https://github.com/ethereum/execution-specs/#ethereum-protocol-releases


### 2022-07-19

**samwilsn** 14:37
Spec Sync #57
 - <@689161464829050960> got modexp passing
 - <@830368514225340436> reviewing berlin, looking at toggling on/off the diffs
 - <@886437394675548190> writing documentation, might take a look at autogenerating the hardfork table


### 2022-07-21

**samwilsn** 16:42
Next core devs is sure to be a rodeo: https://github.com/ethereum/pm/issues/583#issuecomment-1191711033

**gcolvin** 19:03
Unfortunately, true.  EIPs were meant to be just that -- proposals.  We have a process for reviewing them and getting them to a good Final form, but the core devs can (and do) pull them into upgrades before that, at which point the are Final, like it or not.  There should be Errata when they are found not to describe the real mainnet, but that part of the process has never much happened.    The canonical written specification remains the Yellow Paper, but it runs way behind due to inadequate resources.  Anything that behaves differently than the mainnet is wrong regardless.

**gcolvin** 19:09
I think that the Yellow Paper should remain and be adequately resourced, but I'm not volunteering.  And I agree that your reference implementation is a very good way of shaking out discrepancies between the EIPs, Yellow Paper, other implementations, and tests.


### 2022-07-26

**samwilsn** 14:48
Spec Sync #58
 - <@830368514225340436> improving the rendering of the diffs, and raised a PR to add a toggle button to show/hide unchanged code.
 - <@886437394675548190> continuing documenting `spec.py`
 - <@243183686562873344> mostly on holiday / EthCC, but fixing up the sync tool to work with berlin's transaction types.


### 2022-08-01

**samwilsn** 19:53
<@&595685821026271242> 😞

**samwilsn** 19:55
We should just ban the word nitro in this server 🙃


### 2022-08-02

**samwilsn** 15:03
Spec Sync #59
 - <@886437394675548190> - Put up a PR for documenting frontier, to be ported to the other forks. Working on SBC talk.
 - <@243183686562873344> devcon talk was accepted! Sync tool fixes for Berlin.
 - <@830368514225340436> improving the rendered documentation (toggle button, filtering diffs, etc); looking at london

**peter.davies** 20:16
<@689161464829050960> <@830368514225340436> The refactoring I was planning to get in before we implement London is https://github.com/ethereum/execution-specs/pull/581. Currently only done for Frontier.


### 2022-08-03

**gurukamath** 09:15
Thanks Peter. I’ll take a look


### 2022-08-09

**samwilsn** 14:45
Spec Sync #60
 - <@689161464829050960> working on setting up the server for CI.
 - <@830368514225340436> EIP-3607, some refactoring.
 - <@243183686562873344> EVM refactor (everything is done except berlin.)
 - <@886437394675548190> almost finished porting documentation to the rest of the forks, and working on talk for SBC


### 2022-08-15

**samwilsn** 23:42
It's unreasonable how big the the execution-specs are getting 😛


### 2022-08-16

**siladu** 06:19
Hi, I've been reading the berlin execution specs in conjunction with the berlin yellow paper and noticed a discrepancy. The execution-specs only invalidate the block if the sender balance can cover the up-front gas_fee:
https://github.com/ethereum/execution-specs/blob/cc697f256d281476b9c9f810542e84fb78be2505/src/ethereum/berlin/spec.py#L599-L601 
However, in the YP (and client implementations), the tx.value is also added to the gas_fee for this check: https://github.com/ethereum/yellowpaper/blob/7251f10f25fc2a340c51c57e4a71970b525c0691/Paper.tex#L708-L711

A check is done later as part of the EVM https://github.com/ethereum/execution-specs/blob/cc697f256d281476b9c9f810542e84fb78be2505/src/ethereum/berlin/vm/interpreter.py#L239-L243 which can raise an InsufficientFunds exception.
However I believe this results in an exception which sets the gas to 0, which seems like a significant difference compared to the transaction being recognised as invalid earlier.

Have I missed something here?

**gurukamath** 10:34
Will need to take a closer look at this

**samwilsn** 14:04
It'd be a pretty glaring hole if this case wasn't covered by `ethereum-tests`, but certainly possible.

**gurukamath** 14:26
The current tests that we run pass either way. So it appears not to have been covered 🤔

**samwilsn** 14:28
I'll be a minute or two late

**samwilsn** 14:54
Spec Sync #61
 - <@830368514225340436> finished the london fork, just waiting on the EVM refactoring PR.
 - <@886437394675548190> working on the talk for SBC about the specs project.
 - <@243183686562873344> put up the monster EVM refactoring PR, investigating supporting other networks.

**samwilsn** 15:15
Hi I ve been reading the berlin


### 2022-08-18

**samwilsn** 20:29
So we have our beefy machine for CI! I have akula set up on it.

I'm looking into options for what CI/build server to use.

I've personally used [Jenkins] and [Buildbot] before, and they're both fine.

I'm also looking into [Woodpecker].

So far I'm leaning towards Woodpecker, but since it uses Docker, I'm concerned about build processes having root permissions.

[Jenkins]: https://www.jenkins.io/
[Buildbot]: https://buildbot.net/
[Woodpecker]: https://woodpecker-ci.org/

**parithosh** 21:18
Github also allows you to add your own runners to a repository or organization. So you could use github actions with your build server and stay within the github ecosystem (if that's preferred of course).

**samwilsn** 21:20
Oh that's an interesting idea.

**samwilsn** 21:20
Do you know if builds can access state on the runner?

**parithosh** 21:21
Yup, they can 😄
So you can pin a version of a package on a machine and all the CI runs would automatically use that version.

**samwilsn** 21:22
Or perhaps give access to a sync'd archive node on the same machine?

**parithosh** 21:22
Yea, you can do API calls to the archive node if that's the aim here

**samwilsn** 21:22
Direct disk access actually :\

**samwilsn** 21:23
We open akula's state db directly

**parithosh** 21:23
ooo, I'm not sure about that one tbh. I know that github uses some concept of workspaces, I guess if the data is in the workspace you can read it?

Can't say i've tried this in the past...

**samwilsn** 21:24
It's a bit weird for sure.


### 2022-08-23

**samwilsn** 14:45
Spec Update #62
 - <@689161464829050960> new server is _mostly_ set up, just need to fix the raid configuration. Testing the case that was raised, and 
 - <@243183686562873344> playing with the akula server, changing how we do genesis
 - <@830368514225340436> investigating removing `ensure` to make the codecov report more useful, looking into full support for `ValidBlock` tests.
 - <@886437394675548190> finalizing talk for SBC 🎉


### 2022-08-25

**samwilsn** 18:57
https://twitter.com/_SamWilsn_/status/1562876320597438466


### 2022-08-30

**gurukamath** 14:01
I might not be able to make it to the sync today. Updates mainly on the rendered documentation side. Solving a couple of issues raised last week

**samwilsn** 15:23
Spec Update #63
 - <@689161464829050960> still figuring out how to write a test with a block with an invalid transaction.

List of things to do before EELS is "complete": https://hackmd.io/@SamWilsn/ByYJvijJs


### 2022-08-31

**samwilsn** 15:02
Where'd we leave off on the CI server discussion?


### 2022-09-04

**peter.davies** 17:03
Currently we are waiting for me to find time to learn how Woodpecker CI works.


### 2022-09-06

**samwilsn** 14:45
Spec Sync #64
 - <@243183686562873344> More opcode refactoring, inconsistency in minimum difficulty.
 - <@689161464829050960> Has a test that covers sufficient balance for gas but not for value, starting refactoring exceptions.
 - <@830368514225340436> getting support for the valid state tests, and improving spec rendering.

**samwilsn** 20:34
<@243183686562873344> <@830368514225340436> I think we need to move to a development model with smaller pull requests.

**samwilsn** 20:35
I'll get through the opcode refactoring one.

**samwilsn** 20:35
In the future, and as an example, maybe we should've broken down this one into one PR to add the scaffolding, and one PR per opcode.

**samwilsn** 20:36
I'm terrible at actually sitting down to do code reviews, and seeing 210 changed files is... discouraging. That's my failing though.

**gurukamath** 22:22
I think that is partly due to the number of forks. The number of files is immediately 10xd

**gurukamath** 22:24
Having said that, I agree with the idea of keeping the PRs small. Think the EVM refactor PR is an exception. Don’t see us implementing any PRs that massive going forward


### 2022-09-07

**samwilsn** 05:13
I actually think the evm refactor would be a great candidate for splitting up.

**samwilsn** 05:14
Setup PR, each opcode as a PR, then a cleanup after.

**samwilsn** 05:14
But what's done is done 🤣

**peter.davies** 19:32
I think the approach that Sam is modelling in https://github.com/ethereum/execution-specs/pull/600 is the approach we should take going forward. Refactor the most recent fork, get approval, do the backports, get approval on the backports.

**peter.davies** 19:33
I think opcode refactoring should have been a feature branch.

**samwilsn** 19:34
I don't understand why the whole refactoring had to be done at once, or why it would benefit from a long term branch.

**samwilsn** 19:35
Again, not saying there's anything wrong with the PR as is. It's just a convenient example.

**peter.davies** 19:35
I had a strong aversion to the having the format be inconsistent between files. Given we are still in development that probably wasn't rational.

**samwilsn** 19:36
Ah, that makes sense.

**samwilsn** 19:36
I'd never cut a release part way through something like that

**samwilsn** 19:37
Speaking of, we can probably cut a 1.0.0 release soon!

**samwilsn** 19:37
Publish on PyPI and all that


### 2022-09-12

**peter.davies** 13:39
On the subject of Woodpecker CI. I think we need a "terminate this job is a newer version of it is started" feature for our tests. I can't find a way to do that with Woodpecker CI.

**samwilsn** 20:19
I swear I came across that when going through the docs, but can't find it now.


### 2022-09-14

**samwilsn** 13:48
Spec Sync #65
 - <@830368514225340436> London 🎉  and small refactoring
 - <@689161464829050960> looking into upgrading Sphinx for Python 3.10
 - <@243183686562873344> speeding up reading from Akula's db, thinking about refactoring stack trees


### 2022-09-20

**samwilsn** 14:11
I will be unable to make the sync today, sorry!

**samwilsn** 14:11
Ported recently merged changes to london, and did a review pass.

**gurukamath** 15:12
Spec Sync #66
<@243183686562873344> Reviewing London. Looking into merge Fork
<@830368514225340436> Updates to London. `rstdiff` update


### 2022-09-21

**xinbenlv** 16:00
Friends, I happen to notice a lot of issues and PRs in github.com/ethereum/yellowpaper has been stale without response for several months. Who / what group are actively maintaining the yellowpaper repository?


### 2022-09-27

**gurukamath** 13:51
Won’t be able to make it to the sync today. My updates include closing the remaining London review comments + Arrow Glacier & Gray Glacier PR

**samwilsn** 14:13
I also can't make it 😦

**peter.davies** 14:13
Well I guess it is not happening then


### 2022-09-29

**chfast** 12:24
Why is coinbase touched? Why?

**samwilsn** 17:50
~~https://eips.ethereum.org/EIPS/eip-158~~
https://eips.ethereum.org/EIPS/eip-161

**samwilsn** 18:13
Using classes in EELS would certainly make implementing overrides easier...


### 2022-09-30

**chfast** 13:28
I know the EIP, but who though this is good idea? Coinbase address is never empty (except for JSON tests of course).

**peter.davies** 13:49
In theory, post merge, you could clear an empty account by proposing an empty block and naming the empty account as fee recipient. According to EIP 161, that should result in the account being cleared. This would have been a messy edgecase with security implications, if there were any empty accounts left on Mainnet.

**chfast** 13:51
You can just call it.

**peter.davies** 13:51
That's the wrong EIP, should be EIP 161.

**peter.davies** 13:56
My point was that it is likely that clients have implemented "send zero transactions fees to coinbase" inconsistently, given that is was an untested edgecase that couldn't happen prior to the merge.

**chfast** 13:58
This EIP is so old nobody thought about the PoS world for sure.

**samwilsn** 13:58
Back then wasn't PoS only a year or two away?

**samwilsn** 13:58
😛

**samwilsn** 13:59
Couldn't happen?

**peter.davies** 14:00
Because coinbase would recieve the block reward and not get deleted.

**peter.davies** 14:04
Actually there is a complicated situation when the empty account has storage. If the first transaction in a block (with the empty account as coinbase) pays no gas fee, the account is deleted and resurrected by the block reward later (without storage). Otherwise the account becomes non-empty and keeps its storage.

**peter.davies** 14:10
I have not met anyone who thinks that EIP 161 is well written or that the authors thought though all the edgecases carefully. Given that it was designed, implemented and deployed in about a month as a crisis response to the Shanghai DOS attacks, I don't feel the need to be too critical of them.

**axic3354** 14:16
IIRC it was actually discussed/deployed in January, which was about 3-4 months post-Shanghai

**axic3354** 14:16
and there were 2-3 different alternatives discussed

**peter.davies** 14:21
The Shanghai DOS attacks started on the first day of Devcon on 19th Sept 2016, Tangerine Whistle hardforked on 18th Oct, Spurious Dragon (with EIP 161) hardforked on 22nd Nov.

**axic3354** 14:22
Must have been the November calls I remember, it was cold/dark already.

**m0_ox** 15:01
I couldn't help but be drawn to some key words in this conversation after I had just implemented this yesterday for `py-evm`. Strange coincidence 😅. There were about 15 tests failing there after the Paris implementation where the state root mismatched but somehow the `postState` in the blockchain tests matched the post-state in the db. Turned out to be related to the EIP-161 implementation but it was pretty tricky to find.


### 2022-10-03

**peter.davies** 16:26
Turns out that the whole "Payment of zero transaction fees clears an empty account thing is actually tested". https://github.com/ethereum/tests/blob/develop/src/GeneralStateTestsFiller/stZeroKnowledge2/ecadd_0-0_0-0_21000_80Filler.json and some related tests have an empty account as coinbase. I don't know if any intentional tests have been written, though.

**m0_ox** 17:14
yep, these were the tests that failed in `py-evm`

**m0_ox** 17:15
There's about 15 of them, all ECADD or ECMUL tests


### 2022-10-04

**samwilsn** 14:42
Spec Sync #66
 - <@243183686562873344> preparing for devcon talk, merge PR coming along.
 - <@689161464829050960> debugging the new sphinx version.
 - <@830368514225340436> updates to the diff tool, working on eliminating unnecessary diffs


### 2022-10-11

**samwilsn** 14:11
Spec Sync #67
 - I have made zero progress getting the latest sphinx to work.


### 2022-10-18

**samwilsn** 14:37
Spec Sync #68
 - <@830368514225340436> looking into crashing tests, another gas refactoring for EVM trace support.
 - <@689161464829050960> reviewing PRs, debugging sphinx still.

**samwilsn** 14:38
<@243183686562873344> when would you be available for a longer architecture meeting?

**peter.davies** 14:46
Yeah, sure. l should be back to work from tomorrow. I meant to come to today's meeting, but forgot due to jetlag.

**samwilsn** 16:14
No worries!

**samwilsn** 16:15
Can we maybe do friday?

**samwilsn** 17:31
Sent an invite (don't be alarmed by new email address.)


### 2022-10-21

**samwilsn** 14:32
Apparently I'm supposed to use jitsi now. Link in invite <@243183686562873344> <@830368514225340436>

**samwilsn** 15:49
Notes from today's architecture call:

 - Added a bunch of stuff to https://hackmd.io/@SamWilsn/ByYJvijJs
 - Want to treat TTD as a fake "Retroactive Fork" where we pretend to remove all TTD code and instead hard code the merge block. I think <@425279588009246720> and <@552133098075193354> might have some thoughts on this.

**timbeiko** 16:03
I think, if possible, using TTD over the block is better, but very very weak opinion

**samwilsn** 17:04
Could you elaborate?

**timbeiko** 17:07
Just because the TTD is the actual trigger and the EL block is more of an "artifact" of the TTD

**timbeiko** 17:08
So it's mostly an aesthetic preference/nitpick: if EELS is much easier to build around a block then I wouldn't spend a ton of effort trying to make TTD work

**sky.cactus** 19:25
I suspect it adds a lot of complexity to consensus code to retain all of the transition logic that will never execute again.

**sky.cactus** 19:26
There are other instances where the execution spec has removed code that used to be part of consensus but was never actually called, this feels like another one of those things that allows us to clean up the specification notably.

**sky.cactus** 19:26
Any new client being written can just have a hard fork block number and they will be able to sync just fine.

**samwilsn** 20:19
Yep, exactly our thoughts. It isn't trivial to add to the specs.

That's why I'm calling it a retroactive fork, like limiting account nonces.

**samwilsn** 20:19
Sure, you needed it at one point in time, but it's unnecessary now.


### 2022-10-22

**potuz** 00:19
I'm not aware of any safe way of doing that without breaking sync. I'm looking forward for the time that we can just ditch completely old blocks and have a way of checking proofs. But in the current status quo I'm afraid there's very little we can actually remove. We got rid of the optimistic sync logic around forkchoice poisoning, and that was it essentially. We still need to check every single block if it's execution enabled or not. Which is ridiculous

**sky.cactus** 06:44
Why would it break syncing?  EL syncs up to fork block, then CL takes over.

**sky.cactus** 06:44
Why does it matter *how* the fork block is determined by the EL?

**sky.cactus** 06:44
Oh, to be clear, this change would be for the EL only.  The CL can still use TTD if that makes more sense to them (though it seems odd to me that it is necessary at this point).

**sky.cactus** 06:45
> We still need to check every single block if it's execution enabled or not.
Why?

**potuz** 08:00
because we may be synging from genesis

**sky.cactus** 08:01
Right, but I don't see why that matters.

**sky.cactus** 08:01
Sync with EL up to block `n`, then sync with CL after block `n`.

**sky.cactus** 08:01
Rather than sync with EL up to block with difficulty `m`, then sync with CL after block with difficulty `m`.

**potuz** 08:05
it's mostly that the execution payload is a black box to us that we want to parse the absolute minimum of it. The same thing with the engine API is minimal so as to have a sucessful merge. What you are suggesting is not getting rid of the merge code but rather change it for something else equivalent so that the EL can keep a block number logic for the fork.

**potuz** 08:06
I'd like to get rid of the merge code at all since it doesn't make sense to keep it, just don't accept any blocks that are not merged

**ajsutton** 08:06
This change wouldn’t affect the CL at all. You still don’t need to parse the payload in a new way etc. it’s a small change to the fork scheduling logic in the EL which is mostly only easier if you haven’t already implemented TTD based forks.

**ajsutton** 08:07
There isn’t much we can ditch on the CL side because we used the usual epoch based fork scheduling. We could remove the code that polls the EL to see if ttd has been reached now but that’s about it.


### 2022-10-25

**samwilsn** 14:48
Spec Sync #69 
 - <@830368514225340436> fixing crashing tests and other test issues, updated the memory refactor PR, working 
 - <@689161464829050960> still debugging sphinx in 3.10
 - <@243183686562873344> working on the paris PR.


### 2022-10-28

**samwilsn** 15:50
<@243183686562873344> you mentioned you had a working doc build with Python >= 3.10? Could I get you to try and build https://github.com/SamWilsn/autoapi-mre to confirm you're getting the same error as me?

**samwilsn** 15:51
I have half a mind to just write our own documentation renderer...

**peter.davies** 16:01
I don't get any error with `autoapi-mre` repo. 
```  
  py3: commands succeeded
  congratulations :)
```
I don't have a working doc build on Python 3.10 though. https://github.com/ethereum/execution-specs/issues/634

**samwilsn** 16:08
That's with `tox -e doc`?

**peter.davies** 16:10
Just straight `tox`

**samwilsn** 16:10
Do the `doc` one. I probably should've mentioned that ^^;;

**peter.davies** 16:11
```Warning, treated as error:
/home/ptd/Projects/autoapi-mre/doc/autoapi/file3/index.rst:33:more than one target found for cross-reference 'Transaction': file1.Transaction, file2.Transaction
ERROR: InvocationError for command /home/ptd/Projects/autoapi-mre/.tox/doc/bin/sphinx-build -d /home/ptd/Projects/autoapi-mre/.tox/docs/doctree doc /home/ptd/Projects/autoapi-mre/.tox/docs/out --color -W -bhtml (exited with code 2)```

**samwilsn** 16:11
Excellent. It isn't just me!


### 2022-11-01

**samwilsn** 16:03
Spec Sync #70
 - <@689161464829050960> still investigating the documentation generation problem with sphinx. Reviewed PRs.
 - <@243183686562873344> backported the account clearing change onto the Paris PR.


### 2022-11-02

**samwilsn** 20:07
So I'm really diving into making an alternate documentation generator... Is there anything I should do for the specs before going completely off the deep end on it?

**samwilsn** 20:07
I can certainly look into doing the t8n and b11r tools if no one else has time.


### 2022-11-04

**lightclient** 21:59
Hey <@689161464829050960>, <@243183686562873344>, <@830368514225340436> -- here is a PR I made to geth adding more information about the actual specification of `t8n` and `b11r`. Unfortunately, there are probably quite a few implementation-defined characteristics and I think it would take a while to document them all and then we'd need to always keep them in sync with the code. So I tried to do something in the middle ground. It would be great if as you implement it you could keep a list of things you run into that we can either i) change about the tools or ii) should be better specified.
https://github.com/ethereum/go-ethereum/pull/26111

**samwilsn** 21:59
You didn't write an EIP? 💔

**lightclient** 22:01
the problem is that t8n kinda keeps changing 😬

**lightclient** 22:05
also note that withdrawals are not defined here - there are defined in my withdrawals PR

**lightclient** 22:05
i'll update the docs there once this is merged and i rebase

**lightclient** 22:06
pls ping me here if you have any trouble or questions while implementing


### 2022-11-05

**sky.cactus** 05:00
You are greatly hurting readability by using t8n, t9n, and b11r instead of whatever the actual words are.  And you are only saving typing 7-9 characters, which is almost never going to be worth it.

**samwilsn** 05:58
Plus `t8n` is already a defined term in the internationalization (`i18n`) space 😛

**sky.cactus** 09:14
> Who knew that replacing all of the letters in a word with a number would cause collisions!
W1o k2w t2t r5eing a1l o0f t1e l4rs i0n a-1 w2d w2h aNaN n4r w3d c3e c7ns!

**sky.cactus** 09:17
I would further contend that it actually slows down typing in many cases because typing numbers is significantly harder for an experienced typist than typing letters/words.

**lightclient** 13:35
Pls don’t shoot the messenger 🤣

**potuz** 15:34
Ok I was reading all this with amusement, but now when I checkout <@543900561460822016>'s branch to start testing I'm faced with the following log message from the tip of the branch
```
    cmd/evm: support withdrawals in t8n and b11r
```
what the hell is this?

**lightclient** 16:11
heh - it's the "transition (t8n) tool" and the "block builder (b11r) tool"

**lightclient** 16:12
they're used to fill the cross client tests run in hive

**samwilsn** 16:57
If we're standardizing things, might I suggest:

```
build-tx
build-blk
transition
```

**samwilsn** 16:58
or hell, maybe even:

```
mktx
mkblk
```

if we want to be even shorter.

**peter.davies** 17:52
I don't think the issue is lack of brevity

**samwilsn** 21:18
No, but `mktx` remains brief while being _way_ more obvious (though still opaque...)


### 2022-11-06

**sky.cactus** 05:24
How about just using words?

**sky.cactus** 05:25
Engineers spend for more time reading code then typing it, and everyone has autocomplete editors now.

**sky.cactus** 05:25
And a long but complete word is easier to read than an abbreviated word (because he an brains are amazing pattern matchers).

**sky.cactus** 05:25
So in the end, all this abbreviation is sacrificing overall productivity.

**sky.cactus** 05:26
It is born from people optimizing the task in front of them (typing a word for the first time) over optimizing the overall effort over time.


### 2022-11-08

**samwilsn** 15:51
Spec sync #71
 - <@689161464829050960> working on documentation generation
 - <@830368514225340436> reimplemented glacier fork tests as a lint (in PR)
 - <@243183686562873344> refactored stack frames

Discussed encouraging a couple beta testers to try implementing EIPs on top of the specs.


### 2022-11-09

**samwilsn** 18:26
I've opened a milestone for tracking issues to be completed before code freeze. Feel free to assign issues/PRs as appropriate:

https://github.com/ethereum/execution-specs/milestone/14


### 2022-11-15

**samwilsn** 15:33
Time zone change moved a meeting, I won't be making it today <@243183686562873344> <@830368514225340436> ...

**samwilsn** 17:11
Can we move the sync 45 minutes earlier or 30 minutes later?

**gurukamath** 18:50
45 mins earlier works for me


### 2022-11-22

**samwilsn** 15:11
Spec Sync #73
 - <@830368514225340436> removed sub-modules in diffs, porting the memory refactor to london
 - <@689161464829050960> working on a new documentation renderer
 - <@243183686562873344> working on t8n and related tools


### 2022-11-23

**samwilsn** 15:48
Just as a heads up, I'm resyncing akula on our node. Hopefully it links up properly with lighthouse this time around.


### 2022-11-24

**samwilsn** 21:12
I dislike Python. What are you supposed to document this as:

```python
if x:
    SOME_CONSTANT = 1
else:
    SOME_CONSTANT = 2
```


### 2022-11-25

**treyzania** 21:01
you could also write that as `SOME_CONSTANT = 1 if x else 2`

**treyzania** 21:02
I don't love the way their ternaries work either

**samwilsn** 21:02
Yeah, if it's written that way it's much easier to generate sane documentation.

**samwilsn** 21:03
I think for now I'm going to not document constants unless they're an `AssignmentStmt` immediately under the module


### 2022-11-28

**chfast** 09:34
Does execution-specs have an enum with all EVM opcodes?

**samwilsn** 15:08
https://ethereum.github.io/execution-specs/autoapi/ethereum/paris/vm/instructions/index.html#ethereum.paris.vm.instructions.Ops

**chfast** 15:30
Great. Is this available via pip?

**samwilsn** 15:38
It isn't on PyPI, but you should be able to do:

```bash
pip install git+https://github.com/ethereum/execution-specs.git
```


### 2022-12-11

**alexmillereth** 17:15
Hello, I am implementing some utils, starting with `Deposit Data` generation. I'm currently looking at constructing the deposit `Domain`.

It looks like the  the official staking deposit CLI has hardcoded `genesis_validators_root` here: https://github.com/ethereum/staking-deposit-cli/blob/e2a7c942408f7fc446b889097f176238e4a10a76/staking_deposit/utils/ssz.py#L49

and it also uses the genesis fork version by default: https://github.com/ethereum/staking-deposit-cli/blob/76ed78224fdfe3daca788d12442b3d1a37978296/staking_deposit/settings.py#L21

I'm wondering... are these values expected to change after future forks? Or will generating deposit data based on genesis always be valid?


### 2022-12-12

**parithosh** 10:19
the `genesis_validators_root` won't change based on future forks. Generating deposit data based on genesis fork version and validator_root will always be valid.


### 2022-12-14

**alexmillereth** 16:13
Looking at `BLSToExecutionChange` and wondering the following:

1. I am assuming the fork info used to build the `Domain`  must now contain `version=0x03000000`, but what about `validators_root`? Will that need to be changed to the actual root at the fork epoch, at which point the spec document will be updated?
2. I'm assuming the output of this operation is the `hash_tree_root` of `SignedBLSToExecutionChange`  -- is that correct? Is there a good resource to figure out what data actually needs to get broadcast to the CL node in order for this operation to be processed by the network?

**ralexstokes** 16:21
the `genesis_validators_root`  does not change

**ralexstokes** 16:22
you have to broadcast the full signed message: https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md#signedblstoexecutionchange

**alexmillereth** 16:30
Thanks! Just to confirm, you are saying one would simply broadcast the serialized ssz object to a CL node? I'm actually not familiar with the structure/metadata of a CL message

**ralexstokes** 16:32
you'd most like use this endpoint (or some tool helping you would call it) : https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/submitPoolBLSToExecutionChange

**alexmillereth** 16:36
Perfect, thank you!


### 2022-12-19

**samwilsn** 15:13
On tomorrow's sync we should try and set a date for "done"


### 2022-12-20

**samwilsn** 14:56
Spec sync #74
 - <@830368514225340436> porting memory refactor to the old forks
 - <@689161464829050960> hasn't been working much on EELS

Loosely setting end of January as deadline for code freeze.

**potuz** 21:40
just to be clear, the endpoint takes a JSON array, of the JSON serialization of those messages.


### 2023-01-09

**donschoe** 11:44
do we always convert compressed secp256k1 public keys to uncompressed public keys before generating the address? or can we also generate addresses from compressed keys? the specification really does not tell that.


### 2023-01-12

**closer__** 13:05
hi there 👋 . is anybody working on London and Merge updates to the yellow paper? what is the broad view on supporting the yellow paper moving forward?

**timbeiko** 18:19
<@519796549279023105>, <@583892532644151312> had done some recent YP updates, but I don't know if he or anyone had planned to do a full overhaul for The Merge. 

Folks here have been working on a python spec for Ethereum, see: https://ethereum.github.io/execution-specs/

**timbeiko** 18:21
> what is the broad view on supporting the yellow paper moving forward?
re: this, it's not clear to me what the consensus is 😅  the YP has been hard to find maintainers for, but some people really like it, so it might get maintained. That said, it's always a "late" view of the protocol, as EIPs don't get specified using it.

**closer__** 20:59
<@552133098075193354> thanks for the response! i saw that <@583892532644151312> mentioned that he currently doesn’t have capacity for it in one of the recent issues. was just curious if anything changed or smb aware of any progress on it. 

i will confess to feeling a tiny bit sentimental here as it was my entry point to Ethereum. i also learnt about a couple of cases where devs were referencing YP as the current source of truth. that’s why i would suggest raising the question of YP support on some kind of a public forum (twitter, reddit, maybe even in this discord) with two possible paths forward:
1. the community has _enough_ demand for the YP’s format and we find some bandwidth to contribute. the only problem i envision here is defining the _enough_ threshold
2. EF issues an “official” deprecation notice for the YP on public channels and adds a similar notice to the current repos/hosted documents and points to `execution-specs` instead. 

wdyt?

**timbeiko** 21:05
Thanks for the context! 

Re: (1), I'd _like_ to see it (and could perhaps see the EF providing a small grant if someone was really keen to do this but lacked funding?), but historically it's been hard to find people who want to do this work 😅  Spec work is pretty thankless, and so we sort of end up going with whoever shows up. 

Re: (2), it's not really "the EF" who'd make this call, but I suspect more "AllCoreDevs" (i.e. the set of all client teams + folks involved with protocol work). That would be my preferred option (see: https://ethereum-magicians.org/t/core-eips-in-an-executable-spec-world/8640) but I don't think we quite have the consensus to move forward here (and EELS still needs a bit of polish AIUI). That said, I'm happy to bring this up on calls once the python spec is finalized and we feel like it's the right time to move forward.

**closer__** 21:24
that makes sense, appreciate the clarification and your intent to bring up this issue on ACD call <:PepeLove:877013138065747968> 

i’ve launched a twitter poll with whatever tiny audience i’ve got. hope to get some additional context whether people have interest in YP being supported. i think there are some people interested to support YP if there’s demand for it
https://twitter.com/r_krasiuk/status/1613645358814605312


### 2023-01-14

**bird___.** 17:49
Are yaml schemas for the execution engine api available anywhere or generatable somehow? I know it says here (https://github.com/ethereum/execution-apis/tree/main/src/engine)
> This API is in active development and currently specified in markdown documents specified by fork scopes (Paris, Shanghai). A schema will follow once the specification stabilizes.
But is there some fork somewhere or a client that is using some spec in some data format that I could use?


### 2023-01-16

**lightclient** 17:40
it hasn't been converted to the openrpc schema yet


### 2023-01-17

**lightclient** 15:19
Hey guys do you have any thoughts on this? tldr: takes a long time to install the specs bc of ethereum/tests submodule https://github.com/ethereum/execution-spec-tests/issues/22


### 2023-01-18

**samwilsn** 15:16
We could try making a separate python package for the test data?

**samwilsn** 15:17
Make it an optional dependency

**samwilsn** 17:51
That might actually be easier to do if `ethereum/tests` itself published a PyPI package.

**samwilsn** 17:51
Should just be a `setup.cfg` with a tiny bit of boilerplate.


### 2023-01-19

**lightclient** 14:17
whatever you think would be good, not picky about any specific solution!


### 2023-01-22

**chfast** 11:50
So spec-tests require t8n tool?

**lightclient** 17:01
execution-spec-tests?

**chfast** 17:35
Yes

**lightclient** 18:59
yeah to generate the tests there, you need to implement t8n - there is also a python class the wraps individual client implementations


### 2023-01-31

**chfast** 15:07
<@543900561460822016> I plan to do some more experimenting with EOF in Python. We have an outdated EOF validation implemented. Do you think it is worth to share any of this code with other Python projects?

**lightclient** 15:08
I think the execution specs folks would be interested in it!

**chfast** 15:10
Interested in our impl or rather we pull from them?

**lightclient** 15:17
They were looking for someone to help implement EOF in the specs a while ago, so I think they would be interested in your impl, at least as a starting place


### 2023-02-03

**chfast** 12:49
Do you use Python coding style other than PEP8?

**chfast** 12:49
For EOF validation do you prefer using exceptions or returning error code?

**samwilsn** 14:42
Mostly PEP8, with some minor tweaks. We use exceptions


### 2023-02-07

**sambacha** 06:34
https://twitter.com/ori_pomerantz/status/1621287951303954434

**sambacha** 06:35
https://execution-spec-tests.readthedocs.io/en/latest/tutorials/01_state_transition/


### 2023-02-09

**chfast** 14:00
<@543900561460822016> What is the spec of `b11r`(cc <@450651770243252225>). So far I'm really trying to avoid RLP.

**lightclient** 14:01
yeah is this essentially the whole thing b11r does -> take json of block pieces and create 1) block rlp and 2) block hash

**chfast** 14:02
No execution?

**lightclient** 14:02
no execution

**lightclient** 14:02
https://github.com/ethereum/go-ethereum/tree/master/cmd/evm#block-builder-tool-b11r

**lightclient** 14:02
spec ^

**lightclient** 14:03
_someone_ has to do it and the python testing framework posits that clients should do this work (today retesteth does it)

**chfast** 14:04
Doing JSON → RLP should be fine. But can we agree to pass transactions as JSON too?

**lightclient** 14:07
well t8n already outputs tx rlp

**lightclient** 14:08
`--output.body`

**chfast** 14:08
In `evmone-t8n` we take `txs.json` not `txs.rlp`.

**lightclient** 14:09
yes, t8n takes in txs.json, but can output rlp txs with `--output.body`

**chfast** 14:12
Wait, do you use ethash?

**lightclient** 14:15
ah yeah, it has sealing functionality

**chfast** 20:43
Does it still relies on ethash? How do you do it post-Merge?

**lightclient** 21:41
right now it uses clique

**lightclient** 21:42
that is, the execution spec tests use clique

**chfast** 21:47
Can't we mock CL?

**lightclient** 21:52
this all goes into the hive consensus tests pipeline where each EL client just imports and rlp list of blocks

**lightclient** 21:52
so CL is completely circumvented

**chfast** 21:56
BTW is block reward applied before or after transactions execution?

**lightclient** 21:59
it's after!


### 2023-02-10

**chfast** 10:43
But I still need to implement clique?


### 2023-02-14

**__kasey__** 22:23
At what point are  `pre-release` spec test tarball releases [1] promoted to `latest`? 

[1] https://github.com/ethereum/consensus-spec-tests/releases


### 2023-02-16

**hsiaowei** 08:49
CL spec tests versioning is as same is the CL specs. The next `latest` (non pre-release) will be `v1.3.0`, the Capella mainnet version with decided `CAPELLA_FORK_EPOCH` value.

**maxzenith** 10:14
Hey Folks,

A few of my friends are working on a project (eventual DAO) that is planning to share their revenue for many causes including Ethereum Core Devs, Gitcoin & Giveth. Whom should I contact specifically for this?

**__kasey__** 13:53
Are you saying that we'll bump to `1.3.x` (and drop the `rc` qualifier) when we set the fork epoch?

**hsiaowei** 14:03
yes

**__kasey__** 14:06
Got it, thank you.

**__kasey__** 14:07
(So forks lowkey have version numbers)

**timbeiko** 23:39
Hey Folks


### 2023-02-24

**rodiazet** 11:03
Hi. Is it possible for execution-spec-tests to produce transaction input (--input.txs value for b11r) for tool (geth i.e. or evmone) in json rather than rlp?


### 2023-02-27

**chfast** 08:46
cc <@689161464829050960> <@543900561460822016> <@892053833121923094> 

More background: so far we were able to get away from taking RLP as an input so we don't need any RLP decoding. Not a big achievement, but still it feels nice to use only JSON for tool communication. Also, it plays nicer with possible future transition to SSZ.

**chfast** 08:47
E.g. retesteth/t8n has an option to deliver transactions as an JSON array.


### 2023-02-28

**samwilsn** 14:04
Nice!


### 2023-03-07

**chfast** 19:58
ping?


### 2023-03-08

**samwilsn** 17:36
Hi!

**samwilsn** 17:37
<@830368514225340436> mind giving an update on the testing tools here?

**gurukamath** 19:31
On the execution-specs side, we are currently implementing the t8n_tool

**gurukamath** 19:37
<@892053833121923094> would you know anything about this?

**marioevz** 20:13
Not configurable at the moment but yes it could be done, which tool needs this?

**marioevz** 20:16
Do you need json for this? We can implement the change to json in the txs if needed 👍

**gurukamath** 20:22
<@450651770243252225>

**rodiazet** 22:24
I need this to avoid implementing rlp transaction decoding for b11r block builder interface in evmone. Here is more details https://discord.com/channels/595666850260713488/856943705209569291/1079686075385126932


### 2023-03-11

**chfast** 09:18
Where do you plan to publish the test generated by `execution-spec-tests`? I realized I can generate tests from evmone using similar API.


### 2023-03-13

**philogy** 12:25
Is there a place I can see the latest, up-to-date bellatrix consensus specs? The `specs` folder of the `ethereum/consensus-specs` repo only seems to show the changes of the individual changes but not the current state of the spec as a whole?

**ralexstokes** 14:19
you'll need to backfill with "unchanged" stuff

**ralexstokes** 14:20
you  could also run this: https://github.com/ethereum/consensus-specs/blob/dev/Makefile#L99

and it will write the "compiled" specs to your local machine

**marioevz** 14:51
These are normally released here: https://github.com/ethereum/execution-spec-tests/releases
The fixtures.tar.gz file contains the generated json tests

**chfast** 15:00
Thanks.

I can see you are putting some interesting values to storage. Have you considered logs? For logs we only have non-standard "logs hash", right?

**marioevz** 15:19
Thanks

**philogy** 17:13
thx

**marioevz** 17:17
This is the current flow of the interactions between spec tests filler and the t8n/b11r, we are basically forwarding the rlp we get from the t8n tool, but we can simply pass again the same json we originally sent to the t8n
[attachment: spec-tests-diagram.png]

**rodiazet** 17:22
It would be great to make it possible

**marioevz** 17:25
ok I will make this change today, I'd like to know a bit more about your setup, are you currently modifying the exec-spec-tests code to call a different b11r binary ?

**rodiazet** 17:28
No, I implemented RLP decoding in evmone but after team suggestion I just decided to ask if it's possible to do it with json only.

**rodiazet** 17:29
I haven't started using exec-spec-tests with evmone yet. We have t8n implemented and tested with ethereum/tests

**marioevz** 17:33
ok great, I think we can make the evm implementation selectable for exec-spec-tests when the user wants to fill the tests, so it should be very easy to swap between geth's evm, evmone or any other implementation

**spencer_tb** 19:51
~~How do you best use input/output arguments for both `t8n`  using `evmone`?  In geth `evm t8n`  for example we use --input.txs (json) and --output.txs (rlp) directly within exec-spec-tests.?~~
Found the cli args in `t8n.cpp`


### 2023-04-14

**dimitry8570** 19:02
You already have a flag for this.

**dimitry8570** 19:02
Are there ssz tests for encoding/decoding?


### 2023-04-15

**marioevz** 18:17
Do you mean for blob type 5 transactions?

**dimitry8570** 19:16
What was the 4th?

**dimitry8570** 19:17
I mean the ssz implementation tests. But yes for transactions


### 2023-04-17

**dimitry8570** 21:03
oh, found it here 
https://simpleserialize.com/

**dimitry8570** 23:21
and here https://www.ssz.dev/visualizer

**dimitry8570** 23:21
who is working on ssz.dev ?


### 2023-04-18

**potuz** 00:24
One of those I think is chainsafe, try contacting <@688748669268132001>

**dapplion** 03:13
Yes this is mantained by us


### 2023-04-19

**robocopsgonemad** 17:43
I see an SSZ convo going on, perhaps someone here can clarify something for me.  vectors are 0xN01 terminated, but i'm not sure I understand why.  According to the serialization section here: https://www.ssz.dev/overview it allows for "the length of the vector becomes part of the object itself" but i don't see how.

**robocopsgonemad** 17:48
wait... is it just that "01...00" is treated as a flag, and you'd never have that in data since you can't actually land on the 32bit boundary.

**robocopsgonemad** 17:49
🦆 ok i think i get it


### 2023-04-23

**ralexstokes** 16:59
do you mean bit{lists,vectors} ?

**ralexstokes** 16:59
they are length-delimited by the top bit, otherwise you'd read the last byte and not know where the data ends


### 2023-04-24

**robocopsgonemad** 21:11
thx <@539495253418180618> i'm sorted on that point, but now have a few others. Is this the correct place to discuss SSZ. and the upcoming EIPs regarding its adoption on the execution layer?

**lightclient** 21:21
probably <#779922457631916064> for ssz stuff and <#688075293562503241> for eips on the EL


### 2023-05-25

**gua00va** 08:14
How can a "surround vote" actually occur?? Cant seem to understand

**peter.davies** 09:36
A surround vote occurs if you decide an epoch is finalized and then change your mind.

The two situations where this  is plausible that I am aware of are:
1. You are a malicious attacker attempting to undermine the consistency of finalization.
2. An invalid chain is finalized  because a client bug affects two thirds of validators.


### 2023-06-15

**robocopsgonemad** 13:41
hello EIP editooooors. I have a very simple question. when a spec calls a constant `2**17` does that mean "two to the power of seventeen" or "two shifted left seventeen times"?

**robocopsgonemad** 13:42
asking for a friend named EIP-4844, DATA_GAS_PER_BLOB

**robocopsgonemad** 13:50
assuming this is python-ey, I believe the answer is the former?

**peter.davies** 13:51
`**` is the python operator for power. Left shift would be `<<`.

**robocopsgonemad** 13:51
yes, and the EIPs share that convention?

**peter.davies** 13:52
`2 << 17 == 262144`, `2 ** 17 == 131072`

**peter.davies** 13:52
EIP code is always Python or pseudo-Python

**robocopsgonemad** 13:52
perfect, thx


### 2023-06-19

**samwilsn** 03:44
\* unless it's Go or whatever weird language uses `||` as the byte contatenation operator


### 2023-06-25

**hroussille** 17:24
Hello ! 

I'm currently writing an eth 2.0 "simulator" for my Ph.D for incentives analysis and there is something I'm not understanding from the specs.

1. In the event of a fork, does each branch apply penalties to validators voting for any other branch ?

Since a block must contain only valid attestations to be valid, it means that on a branch `A` we only have the attestations for that branch hence all validators who voted for branch `B` are considered to have missed their attestation right ? 

But we must also ensure that we don't receive conflicting attestations, so we should track other branches too to detect any slashable offence which implies that the attestations are more on a per epoch / per slot basis ( potentially covering mustiple branches ) no ?

2. Could you explain me how you handle conflicting checkpoints ? 

Let's assume that there is a fork and that we are at slot 32 for simplicity.

One branch could create a new block at slot 32 , extending the last known block at slot 31. This block at slot 32 is a checkpoint for this branch.

The other branch could be created at slot 33, creating a new block also linked to the block at slot 31, hence the checkpoint of the epoch for this branch is the last block of the previous epoch ? 

In this situation, for the same epoch and different branches we have different checkpoints that are not in sync, is that an issue ?

Thank you very much in advance for any answer / information that could help me ! and sorry for the long message :p


### 2023-06-26

**samwilsn** 23:23
You may have better luck in <#595701173944713277>?

**samwilsn** 23:24
This channel is pretty quiet most of the time ^^;;


### 2023-06-27

**sproul** 00:06
Validators that aren't attesting on two sides of a fork do get penalized on the opposing side, but their attestations can also still be included on both sides. They can be included because they match the _source_, which is the current justified checkpoint. Once one side updates its justified checkpoint (with 2/3 of votes), then the attestations won't be able to be included.

That's what the `assert is_matching_source` in `get_attestation_participation_flag_indices` accomplishes. Until justification, the validators on both sides will still be receiving the `source` reward for matching `source`, but will be missing rewards for `target` and `head`.

There aren't really any other problems with validating the attestations, the beacon node can track multiple chains and will verify attestations against the chain that they claim to come from. In your single-slot fork example, one chain will probably receive more votes and the `target` checkpoint referring to _either_ slot 31's block or slot 32's block will become canonical, then justified, then finalized


### 2023-06-28

**hroussille** 10:23
Okay that makes sense ,  thanks a lot for your answer !

**hroussille** 10:24
I will try that channel next time then, thanks 🙂

**potuz** 16:15
The first sentence is a little tricky 😂, can be completed with "... Validators that are attesting on both sides of the fork are penalized on both :)"


### 2023-07-07

**samwilsn** 13:45
Doing a little walk-through of adding an opcode to EELS in ~15 minutes over here: https://meet.ethereum.org/ExecutionSpecsWorkshop


### 2023-07-09

**samwilsn** 16:16
<@&595685821026271242>


### 2023-07-10

**holgerd77** 07:52
Hi <@539495253418180618> we are soon doing releases for EthereumJS and have a ready EIP-4788 ("Beacon block root in EVM") implementation https://github.com/ethereumjs/ethereumjs-monorepo/pull/2810 ?

Can you give an estimate if the EIP is likely to be stable now and if we can merge this in and release this under normal conditions? Or should we rather label as "DRAFT" or "EXPERIMENTAL" or something? 🤔

Thanks! 🙏

**ralexstokes** 14:17
i think it is ready to go -- we would need a very good reason (like a security consideration) to change anything from the current EIP

**ralexstokes** 14:18
the plan is to include in future cancun testnets just after the current one AFAIK

**samwilsn** 18:23
Quick video tutorial on setting up EELS and writing an opcode:

https://www.youtube.com/watch?v=QIcw_DGSy3s


### 2023-07-11

**holgerd77** 07:15
Thanks, that helps a lot, really appreciated! 👍🙂


### 2023-07-19

**chfast** 19:33
Do we discuss execution-spec-tests here or in <#910910348922589184> ?


### 2023-08-14

**chfast** 19:48
In Ethereum Merkle Patricia Trie (MPT): does an extension node always leads to a branch node?


### 2023-08-30

**outsideranalytics** 01:30
Really cool stuff here 💪

**outsideranalytics** 01:35
It's tough for us data scientists to understand what the evm is actually doing behind the scenes. I have seen the op code list, but EELS really hits home for what is happening. Thanks for making these 🍻


### 2023-10-12

**joeysantoro** 18:53
Hoping to get more feedback on EIP-7528: ETH (Native Asset) Address Convention  in the Eth Magicians forum https://ethereum-magicians.org/t/eip-7528-eth-native-asset-address-convention/15989

It proposes a convention for using the address 0x000000000000000000000000000000000000000E (0xe) in all contexts where an address is used to represent ETH in the same capacity as an ERC-20 token, including events and function methods.

0xeeee is currently used more frequently but 0xe has cheaper calldata.

Critically the proposal stipulates the address be reserved for a future precompile of an enshrined ERC-20 implementation, if this is ever desired. The benefit of reserving is primarily to give the address more importance and prevent collisions with other precompiles, rather than pushing for an enshrined ERC-20.

**joeysantoro** 18:57
<@552133098075193354> referencing your message in <#745077610685661265> the goal is not to enshrine anything in protocol for this EIP, purely reserve the address and establish a convention for how it should be used now and in the future. Do you think the EIP accomplishes this well? I may want to update the abstract to be super clear about reserving the precompile

**timbeiko** 19:02
The challenge is I'm not sure "where" we should reserve that address. I know we have a list of transaction types somewhere, so perhaps there? I think if we go that route, then it makes sense for the EL python spec to potentially have a note too?

**joeysantoro** 19:04
where are the precompiles canonically referenced? in the EL spec?

**timbeiko** 19:05
yeah, see: https://ethereum.github.io/execution-specs/autoapi/ethereum/shanghai/vm/precompiled_contracts/index.html

**timbeiko** 19:05
but this is a bit weird because it would not "be a precompile" as much as "be reserved as a precompile"

**joeysantoro** 19:06
its not so weird to me, seems like the perfect place

**timbeiko** 19:07
For example, the BLS precompile EIP would probably conflict with your proposal, as it introduces 9 precompiles and and they are in increasing address order: https://eips.ethereum.org/EIPS/eip-2537

**timbeiko** 19:08
the reason it's weird is that the spec describes the canonical behavior. If we just "reserve" the address, and don't have a consensus rule about it, then it shouldn't be in the spec, as clients make no assumptions about what is at that address. A valid contract "could" be deployed there and follow all consensus rules

**joeysantoro** 19:08
those types of proposals could be updated to increase from 0xf if they needed to be contiguous

**timbeiko** 19:09
oh yeah, they can be updated, all I'm saying is that now there is no great way for them to even know this is an issue except you raising it 😛

**timbeiko** 19:09
whereas, for EOF, we actually have an in-protocol rule about address validity, see: https://eips.ethereum.org/EIPS/eip-3541

**joeysantoro** 19:19
Ah I see what you mean now. So either updating the current eip to core track and following that same format could be the optimal outcome?

**joeysantoro** 19:28
Is 3541 about address validity or code validity

**joeysantoro** 19:30
My read of it is that its the actual contract code. Something more like https://eips.ethereum.org/EIPS/eip-1352 is what has been proposed to reserve those addresses for precompiles. In that EIP it even says no explicit in protocol rules are required. Updating the EL spec should be good enough to allow others to know about this issue without needing any protocol changes imo

**timbeiko** 19:47
ah, you're right, yes! Yeah, I'm not familiar enough with how the spec works to know if there's a way to have a sort of "notice" that's not interpreted as a "spec code". cc: <@243183686562873344> ?

**timbeiko** 19:48
and yeah, then maybe also having an EIP for it that's purely informational could be valuable.

**timbeiko** 19:49
Also, a _very_ easy fix to your problem, but that will cost users extra gas forever, is to just use 0xEEEEE..EEE and this way you know for sure a precompile won't ever be deployed there because we go incrementally 😛

**joeysantoro** 20:14
This is a real possibility! I want to fully explore the other path first to save that sweet sweet gas

**peter.davies** 21:38
I don't think we have a clear process or understanding of how to deal with negative claims (situation X is impossible) about Ethereum. I'm planning to bring https://eips.ethereum.org/EIPS/eip-7523 to ACDE soon. It makes a big negative claim (no empty accounts on merged networks) and which should provide an opportunity to discuss the issue.


### 2023-10-13

**joeysantoro** 18:06
I updated to 0xeeee btw https://ethereum-magicians.org/t/eip-7528-eth-native-asset-address-convention/15989/5?u=joeysantoro

**joeysantoro** 18:06
so the precompile conversation is no longer an issue


### 2023-10-17

**joeysantoro** 19:44
<@365300888354422794> question for you, are there any naming conventions for extensions of existing eips

**joeysantoro** 19:45
for example EIP-7535 is an extension of EIP-4626

**joeysantoro** 19:45
could be called EIP-4626a or b or some other pre/suffix

**lightclient** 20:15
no naming convention currently, usually just a completely different number

**joeysantoro** 20:20
do you see any value in allowing for canonical derivative naming or more informal like: EIP-7535: Native ETH EIP-4626 Vaults


### 2023-10-18

**joeysantoro** 21:05
wrote a meta eip on the above discussion https://github.com/ethereum/EIPs/pull/7875/files

I think we should stick with the number convention we have but establish norms and backlinking for "Extensions"


### 2023-11-22

**xrchz** 10:53
hey just sharing this here too - https://discord.com/channels/595666850260713488/706868829900505180/1176833769328615425


### 2023-11-30

**yuuuuuu1571** 12:46
i have a quick question, Ethereum will have Dencun upgrade soon, So just curious about the next hardfork which is Prague & Electra, what is this upgrade all about ??

and How many hardfork do we need to get to Full Danksharding ??


### 2023-12-11

**xrchz** 12:19
Why aren't the consensus specs available in a format all in one place?

**xrchz** 12:20
The diffs are hard to deal with when trying to understand something


### 2023-12-12

**sproul** 00:31
I agree it's annoying. If you build the pyspec you get the whole spec in a single file, but it lacks any prose (e.g. <https://github.com/sigp/verified-consensus/blob/main/pyspec/spec.py>)

**sproul** 00:32
as time goes on it's going to get worse with more forks layered on top of each other

**sky.cactus** 10:58
<@&595685821026271242> https://discord.com/channels/595666850260713488/856943705209569291/1184086186642378853

**chfast** 15:01
<@243183686562873344> Was it you who cleaned all empty accounts on Mainnet?

**peter.davies** 15:02
Yes

**peter.davies** 15:02
Yes

**peter.davies** 15:02
Yes

**chfast** 15:05
When did this happen? I think it would be nice to have an EIP for this.


### 2023-12-13

**peter.davies** 11:56
https://eips.ethereum.org/EIPS/eip-7523

**peter.davies** 11:57
This is the final clearing transaction. https://etherscan.io/tx/0xf955834bfa097458a9cf6b719705a443d32e7f43f20b9b0294098c205b4bcc3d

**chfast** 12:22
Great. For testing purposes, can we assume this is activated in the Merge?


### 2023-12-20

**chfast** 07:27
In the Merkle-Patricia Trie can the keys have different lengths?

**jochembrouwer** 15:11
Yes, for instance in TxTrie of blocks the keys are RLP encoded by their index (so 0, 1, 2...). For "secure tries" (anything related with the state trie) the keys are always hashed before they are put in the trie, so those keys are always 32 bytes

**jochembrouwer** 15:12
(So, inside EVM MPT only has 32 length keys)

**wjmelements** 21:22
Is there an ERC for the ABI standard? It's referenced in several ERCs but I don't think it has its own.

**chfast** 23:28
I know this is how MPT is used in practice. But in theory this also seems impossible. E.g. How would you create a trie of keys `0` and `00`?


### 2023-12-21

**milos88** 06:31
The branch node stores a value as well. And in EVM case that's always an empty byte array, because keys are always 32 bytes

**chfast** 10:16
Thanks for the explanation. However, the Yellow Paper doesn't allow to store values in a branch node.
[attachment: image.png]

**milos88** 10:26
I believe that the 17th item is the value. If the key terminates (ends) at the branch node, that's where your value is.
That's my understanding, but I could be wrong of course

**_shemnon** 15:55
I don't think it exists as an ERC.  Here's solidity's spec - https://docs.soliditylang.org/en/latest/abi-spec.html

**_shemnon** 15:57
Feels like it's in solidity's court to make it an ERC.  If other langs adopt the ABI it would make sense as an ERC, but then solidity cedes control and then the risk is the ABI may have features then solidity cannot support. 🤷‍♂️

**wjmelements** 18:46
Vyper also supports the 4byte ABI. But I am concerned that many ERCs implicitly depend on the 4byte spec.

**_shemnon** 19:05
Yes, an argument for standardization of at least the selector.


### 2023-12-22

**chfast** 12:37
Claim: non-empty account cannot become empty during a transaction execution.


### 2023-12-23

**_shemnon** 20:39
Post cancun I think that's safe, may be pre-cancun in the absence of self-destruct
* Contracts either have code or a nonce of 1.  Most have both (are there any pre-spurious dragon conracts with non-1 nonces?). Since code cannot be deleted post EIP-6780 it cannot become empty.
* EOAs may have a balance and zero nonce.  To zero that balance they would need to send a transaction.  EIP-3074 may break this, as an EOA can sign a message authorizing a transfer.  3074 can fix this by having AUTHs increment the nonce.


### 2023-12-25

**sky.cactus** 12:46
How does one "read" the current Ethereum specification in the execution-specs repository?

**sky.cactus** 12:46
Like if I wanted to read about how the gas limit can be adjusted by block producers, where would I go to look that up?

**sky.cactus** 12:46
The execution specs repository seems to be divided into forks, but I don't want a diff, I want "current ruleset".

**sky.cactus** 12:51
cc <@243183686562873344> or <@689161464829050960>, since surely you aren't doing anything better today than answering questions about Ethereum Execution Specs.  🎅

**sky.cactus** 12:53
Actually, I think I found it.  I guess each folder is a full copy of the spec for that version.


### 2023-12-26

**dandan3385** 14:45
Hi. I am trying to fully understand the modified merkle patricia tree used in ethereum. I have been reading the yellow paper and tried to consult google, but there are still some things I don’t understand.

1. In the yellow paper it says that for branch nodes “The 17th item is used in the case of this being a terminator node and thus a key being ended at this point in its traversal.” - If all keys have the same length, how would this ever be the case? Is this tree structure used anywhere where the keys are not guaranteed to have the same length?
2. I don’t understand how to structure an extension node. The formal definition seems circular to me, as c(J, i) depends on n(J, i) in the case of an extension node, but n(J, i) depends on c(J, i) for all cases where J is not empty. What am I missing here?
3. I don’t understand how the root hash is actually calculated, but I think this might be related to my question above. The way I understand (213) in the yellow paper, the root hash is calculated as the keccak256 hash of the RLP-serialisation of the structural composition of the root node. But how does the structural composition of the root node depend on the tree in such a way that any change below invalidates is?


### 2023-12-27

**lightclient** 03:57
this might help
[attachment: worldstatetrie.png]

**sky.cactus** 04:01
The `ETH` and `WEI` and decimal value bits are wrong.  `value` in the state tree can be any 256-bit value.

**sky.cactus** 04:01
But overall a helpful image!

**lightclient** 04:08
>  If all keys have the same length, how would this ever be the case? Is this tree structure used anywhere where the keys are not guaranteed to have the same length?
afaik in ethereum mainnet this is never used, but it is defined for completeness

> I don’t understand how to structure an extension node.
c(J,i) is the actual node value, which can be either a branch node, extension node, or a leaf node, whereas n(J, i) is the "normalized" or more correctly "merkleized" root of a subtree. In the definition of c(J,i), n(J,j) -- note *j* -- is root of the subtree with values starting with the prefix defined by j. You can see this is in the image where the "next node" value in the extension node will be the MPT of the tree of keys `37` and `97`.

> But how does the structural composition of the root node depend on the tree in such a way that any change below invalidates is?
it's the same as any merkle tree, just with more hoops to jump through - you need to compute the root of each subtree before you can compute the final root. It's just that there are 3 different node types and 16 possible branching slots in the branch node

**potuz** 10:41
<@&595685821026271242>

**dandan3385** 13:48
Thanks a lot for the answers. I think the hashing might have clicked for me. So the “next node” value will be the hash of the node it references or the encoded node itself in case it is less than 32 bytes?

And as this propagates all the way to the root, it will be fully deterministic. This makes sense to me, but is it correct? 

As of my understanding, in the state tree, the value would be an RLP-serialized ethereum account, like this: `RLP([nonce, balance, storageRoot, codeHash])` (from https://ethereum.org/en/developers/docs/data-structures-and-encoding/patricia-merkle-trie/) (bonus question: Shouldn’t this be lexicographic with respect to the keys, so [balance, codeHash, nonce, storageRoot]?)

So an encoded leaf node would look like this: `node = [HP(path, 1), RLP([nonce, balance, storageRoot, codeHash])]` where HP is the hex-prefix encoding.

And if this is more than 32 bytes I use `KEC(RLP(node))` as the reference. Is this correct?

In the case of less than 32 bytes, do I not use `RLP(node)`? What would `node` look like without serializing - do I just concatenate `HP(path, 1)` and `RLP([nonce, balance, storageRoot, codeHash])`?

Sorry for spamming this channel - is there a better place to ask these sort of questions?


### 2023-12-28

**samwilsn** 03:03
Yep, exactly. You can see all the forks, and the changes between them, here: https://ethereum.github.io/execution-specs/py-hardforks.html

**chfast** 13:00
Lists (e.g. transaction list) are merkalized with variadic length keys. Keys are `RLP(index)`.  MTP falls apart if one key is a prefix of another. In this case RLP gives protection.

**lightclient** 16:15
ah good point

**chfast** 17:56
Also the extension node is unnecessary complication. Extension node always leads to a branch node so you can implement it as a branch node with extension path (single node).


### 2024-01-05

**zerosnacks** 14:59
At the latest ACD call there was a brief discussion on a proposal to increase the contract size limit to `2**16`.

My preliminary research into the topic is turning into quite a rabbit hole with specifically two discussions that haven't been active for a long time.

https://ethereum-magicians.org/t/removing-or-increasing-the-contract-size-limit/3045 and https://ethereum-magicians.org/t/eip-5027-unlimit-contract-code-size/9010

Considering the appetite for complexity in single contracts has increased (both for gas optimisation and architectural simplicity) since this was last discussed, evident in Uniswap V4 and Balancer V2, I think it makes sense to renew the discussion.

Is there currently an active proposal or thread where this is being discussed?

**lightclient** 15:01
we need to see benchmarks that worst-case jumpdest analysis is not a concern for larger contract sizes - not much to discuss until then

**zerosnacks** 15:13
https://twitter.com/lightclients/status/1737835026803568980

Probably most practical to tackle this post EOF.

On my end I'll have to go read more on EOF and its implications.

Thanks!


### 2024-01-06

**chfast** 10:41
EOF doesn't need/have jumpdest analysis so it can be bigger if the analysis is the only problem.

**zerosnacks** 11:31
Considering there still is an upper bound based on the bit size constraints in the header the maximum contract size would be 64KB (0xFFFF), (outside of any other considerations) correct?

**chfast** 11:47
No. Only a single section is limited to 0xffff. But you can have single data section + multiple functions (separate sections) + multiple subcontainers.

**zerosnacks** 12:14
I see, thanks!


### 2024-01-23

**nc1234** 14:31
<@755590043632140352> <@363800010518822915> is there a consensus spec draft that I can read for the IL EIP (7547)?

**potuz** 14:47
<@415109946682769408> is preparing one, but it's essentially what's included in my ePBS PR, you need to extract those functions and port them to the system without ePBS

**potuz** 14:48
There's also <@363800010518822915>'s ethresear.ch post with this

**terencechain** 15:04
https://ethresear.ch/t/specing-out-forward-inclusion-list-w-dedicated-gas-limits/17115

This version is for the dedicated gas limit. It's still not clear to me which inclusion list version EIP7547 is guiding towards

**hsiaowei** 17:08
<@750824368438771842> is working on showing the spec diff of EIP-7547: https://github.com/michaelneuder/consensus-specs/pull/17

A more comprehensive write-up is in progress

**mikeneuder** 17:20
ya turns out the cl spec changes just arent that big. most of the logic would be in the p2p spec and the block validation in the EL. working on a doc outlining some of the design considerations around ILs!

**samwilsn** 19:05
Do the CL specs include a [`py.typed`](https://peps.python.org/pep-0561/#packaging-type-information) file?

**terencechain** 19:27
<@415109946682769408> <@750824368438771842> For inclusion list, I've done a bit of the writing on validator and p2p spec here: https://github.com/terencechain/consensus-specs/pull/1/files#diff-2200acbac5090bf758b5b92d0c89a97a3ee198347ef97c08304ad03e3ece4f50

**terencechain** 19:28
Feel free to take a look and grab whatever


### 2024-02-01

**chfast** 08:02
Nice thing about Yellow Paper is that it changes number of equations/definitions when you update it.


### 2024-02-05

**chfast** 10:27
As YP removes some specification overtime I need to access previous revisions. But seem they are not available in readable form.


### 2024-02-06

**gurukamath** 14:27
I have raised a PR https://github.com/ethereum/consensus-specs/pull/3588


### 2024-03-02

**nero_eth** 14:41
I tried implementing EIP-7623: Increase calldata cost.
Happy to receive help/feedback:
https://github.com/ethereum/execution-specs/pull/897


### 2024-03-08

**samwilsn** 16:16
<@360491619402776577> What do <@830368514225340436> <@243183686562873344> and myself need to do to get EELS fuzzed? We have the [trace options](https://github.com/ethereum/execution-specs/blob/de0977363e7e491faffc6f1fd166bc924c9ae5d8/src/ethereum_spec_tools/evm_tools/t8n/__init__.py#L67-L72) implemented in our t8n tool.

Should we \*shudders\* schedule a call?

**mariusvanderwijden** 17:07
You need to add code to call your evm tool here: https://github.com/holiman/goevmlab/tree/master/evms

**mariusvanderwijden** 17:17
You need to add code to call your evm tool here: https://github.com/holiman/goevmlab/tree/master/evms

**samwilsn** 17:48
Would `geth.go` be the one to copy?

**mariusvanderwijden** 17:53
yes, well ideally you would implement a batch mode, like gethbatch, but for starters making something like geth.go would be great


### 2024-03-09

**hack3r_0m** 15:24
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#initiate_validator_exit

I was looking at `initiate_validator_exit` but it ends after setting exit epoch and withdrawal epoch, what function should i follow to continue from here? I am interested how withdrawal gets into state transition on consensus layer


### 2024-03-11

**m.kalinin** 09:37
You can start from this function: https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md#new-process_withdrawals


### 2024-03-14

**0xyukino** 17:03
Hello, how can I find the latest updates on rip-7560?

**lightclient** 18:02
https://github.com/ethereum/rips

**samwilsn** 20:40
I haven't looked too deeply at the go code yet (go scares me), but how does this look so far for the output from `ethereum-spec-evm statetest`:

```json
[{
  "stateRoot": "0x540c916c6cf7d66d126f17a0ae6629dfd73444f394f12d0cff98ab11450cfbcb",
  "fork": "Shanghai",
  "name": "basefeeExample",
  "pass": false,
  "transactions": [
    {
      "tx": "0x6143c89384b58f92fceda500e24e3ffe89a30c5441620fd1f3234a98ebc8a8d4",
      "traces": [
        {"pc": 0,"op": 96,"gas": "0x3c9ebc","gasCost": "0x3","memSize": 0,"stack": [],"depth": 1,"refund": 0,"opName": "PUSH1"},
        {"pc": 2,"op": 96,"gas": "0x3c9eb9","gasCost": "0x3","memSize": 0,"stack": ["0x1"],"depth": 1,"refund": 0,"opName": "PUSH1"},
        {"pc": 4,"op": 1,"gas": "0x3c9eb6","gasCost": "0x3","memSize": 0,"stack": ["0x1","0x1"],"depth": 1,"refund": 0,"opName": "ADD"},
        {"pc": 5,"op": 96,"gas": "0x3c9eb3","gasCost": "0x3","memSize": 0,"stack": ["0x2"],"depth": 1,"refund": 0,"opName": "PUSH1"},
        {"pc": 7,"op": 85,"gas": "0x3c9eb0","gasCost": "0x4e20","memSize": 0,"stack": ["0x2","0x0"],"depth": 1,"refund": 0,"opName": "SSTORE"},
        {"pc": 8,"op": 0,"gas": "0x3c5090","gasCost": "0x0","memSize": 0,"stack": [],"depth": 1,"refund": 0,"opName": "STOP"},
        {"output": "","gasUsed": "0x4e2c"}
      ]
    }
  ],
  "error": "post state root mismatch: got 540c916c6cf7d66d126f17a0ae6629dfd73444f394f12d0cff98ab11450cfbcb, want 824d2219f7aeda8c6055bfb967db764cc4297a6656216ef4abc85f5685685217"
}]
```


### 2024-03-15

**0xyukino** 02:32
Thank you, but this hasn't been updated in a while.

**mariusvanderwijden** 06:49
This looks great, except that you're outputting a json object and the tool is expecting jsonl lines. We're reading the input line by line, otherwise the verification would require too much ram

**samwilsn** 14:24
Wasn't sure that was intentional or a side-effect of how geth logged traces. I'll change that, thanks.


### 2024-03-18

**samwilsn** 20:01
<@360491619402776577> it lives!
[attachment: image.png]

**mariusvanderwijden** 20:09
Oh nice! Great to have you fuzzing with us ;)

**samwilsn** 20:10
I noticed there's some stuff for threading in there? Do I need to do anything special to get it to spawn multiple copies of `ethereum-spec-evm statetest ...`?

**samwilsn** 20:11
Found a [minor integer overflow bug](https://github.com/ethereum/execution-specs/commit/631d8bed27170ad80a3e76ae3f05d11752131e6a) already.

**mariusvanderwijden** 20:13
Nice, ah yeah the modexp precompile

**samwilsn** 20:14
Lot of our bugs seem to be in our precompiles 😐

**mariusvanderwijden** 20:25
Yeah, thats kinda expected, we found a bunch of them with the fuzzers in other impls


### 2024-07-21

**loooooooooole** 18:42
Which EIP/ERC someone would like to see implemented ? (in rust) 

If anyone have a link for something, just send it to me 🙂


### 2024-07-26

**harmonicalpha** 17:58
Does anyone has access to Vitalik's Privacy Pools doc please?


### 2024-07-29

**amit0617** 13:23
I was looking at some encoded calldata, I have a doubt and hope this is where I would find right folks. when a function `sam(string[3])` with arguments `["one","two","three"]` is encoded it gives following
```
0x7f979357
0000000000000000000000000000000000000000000000000000000000000020 <-- what is this?
0000000000000000000000000000000000000000000000000000000000000060
00000000000000000000000000000000000000000000000000000000000000a0
00000000000000000000000000000000000000000000000000000000000000e0
0000000000000000000000000000000000000000000000000000000000000003
6f6e650000000000000000000000000000000000000000000000000000000000
0000000000000000000000000000000000000000000000000000000000000003
74776f0000000000000000000000000000000000000000000000000000000000
0000000000000000000000000000000000000000000000000000000000000005
7468726565000000000000000000000000000000000000000000000000000000
```

**amit0617** 13:25
It remains same for any length of `string[k]`. is it offset of offset or what?

**amit0617** 13:27
this same behaviour is in `bytes[k]` also. similarity in both of them is - both are fixed sized array of dynamic types

**jgm** 13:43
It's the offset for the start of the array within the calldata.

**amit0617** 13:49
oh... offset of "array" then followed by offset of elements... makes sense


### 2024-07-30

**kboom_ro** 14:32
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4563364

**kboom_ro** 14:33
if you mean  the one with Ameen


### 2024-08-15

**sky.cactus** 08:17
<@689161464829050960> Any chance of renaming these folders with a date or number prefix so they are sorted correctly? <https://github.com/ethereum/execution-specs/tree/master/src/ethereum>

**danceratopz** 08:24
I realize you're asking about the folders in the EELS implementation, but just ICYMI, there was an attempt to do this in `ethereum/execution-specs/tree/master/network-upgrades/mainnet-upgrades`. But it broke too many incoming links, so got reverted 😢 
https://github.com/ethereum/execution-specs/pull/826

**sky.cactus** 08:41
Couldn't you just leave the old links as aliases/symlinks?

**samwilsn** 16:18
This is a _huge_ pet peeve of mine.

**sky.cactus** 16:20
Ugh.  This tells me that changing it is, for some reason, very difficult or impossible.  😢

**samwilsn** 16:20
Unfortunately, Python modules have to be valid identifiers, and so cannot start with a number.

**sky.cactus** 16:20
a.
b.
c.

**sky.cactus** 16:20
That at least gets us up to fork 26.  😬

**samwilsn** 16:21
`aa_frontier`
`ab_homestead`
`ac_dao_fork`
`ad_tangerine_whistle`
.
.
.

**samwilsn** 16:22
Having unsorted forks hurts me less than that naming convention though

**sky.cactus** 16:23
Your pain sensors need calibrating then.

**samwilsn** 16:23
<@830368514225340436> <@243183686562873344> thoughts?

**abcoathup** 23:07
<@689161464829050960> how about `upgrade` or `fork` as a prefix?
```
upgrade_001_frontier
upgrade_002_homestead
upgrade_003_dao_fork
```

**samwilsn** 23:10
Or maybe `f01_` or whatever


### 2024-08-21

**0xpatches** 14:11
can i get someone to review/merge https://github.com/ethereum/EIPs/pull/8722 ?

it's a straightforward error fix


### 2024-08-26

**0xpatches** 19:25
<@689161464829050960> sorry for the ping. this PR has been open since early july <:harold:1019414542075297892>

**samwilsn** 22:16
I've opened a call for input to modify 712 (which is final, so needs extra governance work): https://github.com/ethcatherders/EIPIP/issues/357

**0xpatches** 22:19
thank you!


### 2024-08-30

**chfast** 13:11
Has anyone considered and/or tested the EIP-7610 in the context of a selfdestructed account? I.e. in a single transaction an account selfdestructs and later a `CREATE` targets its address.

**jochembrouwer** 14:38
CREATE tries to create contract with storage and then selfdestruct?

**chfast** 15:02
No. The main code calls an account X. Account X has some storage. Account X selfdestructs. main code `CREATE`s an account and its address collides with X.

**_shemnon** 16:03
Pre-6780 the storage and nonce would be deleted.  Post 6780 just the value is moved out, nonce and storage remain.  Unless we can get storage with nonce=0 I think the collision on nonce checks will prevent all mainnet collisions.  And the few code w/ nonce zero accounts were pre create2 IIRC.

**chfast** 20:24
Accounts with storage but without a nonce and code are from before Homestead: then if case of code deployment failure the account remained created.

**chfast** 20:25
But a selfdestructed account still has code until after the transaction execution.


### 2024-09-17

**chfast** 12:47
Can you selfdestruct an account and then re-create it in the same transaction?

**_shemnon** 12:59
There's a test for that.  Yes.  That would be create destroy create post 6780

**chfast** 13:42
But the create should fail because an account has code?

**peter.davies** 13:43
You have never been able to SELFDESTRUCT and recreate in the same transaction because the actual destruction of the account happens after the transaction has executed.

**peter.davies** 13:44
You can however create and SELFDESTRUCT in one transaction and recreate in a later transaction.

**chfast** 13:45
But you can selfdestruct, then re-create an account with code, in the end account will be deleted although the code has changed.

**_shemnon** 14:37
This test indicates you can CREATE/SELFDESTRUCT/CREATE in the same TX and the new account (0x51bbeb887a2638ae37ce69027395957c396ee327) survives - https://github.com/ethereum/execution-spec-tests/blob/a3743c807eacce14fe9d147a3414578d082171f9/tests/cancun/eip6780_selfdestruct/test_dynamic_create2_selfdestruct_collision.py#L486


### 2024-09-27

**chfast** 09:19
Quiz: After Spurious Dragon and before Merge if a transaction targets an empty but existing account is the account removed as the result?


### 2024-09-28

**jochembrouwer** 00:17
Yes. What has the pre-Merge to do with this though?

**chfast** 08:05
Officially, there are no empty accounts after the Merge.

**jochembrouwer** 08:30
Ah ok yes I think I recall this, there is some EIP where this is formally written and verified that we don't have any empty accounts left right? Or maybe this was somewhere on magicians 🤔

**chfast** 09:01
https://eips.ethereum.org/EIPS/eip-7523


### 2024-11-14

**clemlaflemme** 09:56
hey all, just submitted my first issue https://github.com/ethereum/execution-specs/issues/1035 not sure if I followed properly all the guideline, please feel free to comment/edit/amend

**clemlaflemme** 09:56
I've started to do heavy fuzzing with hypothesis on the eels, and found this case


### 2024-12-03

**clemlaflemme** 13:46
hey <@689161464829050960> just created this issue regarding a potentially missing Nibble type https://github.com/ethereum/execution-specs/issues/1043, let me know what you think

**clemlaflemme** 14:08
I also have a question regarding `encode_node` in `ethereum.XXX.trie` : what's the purpose of this default call to parent implementation, up to frontier, while the implementation are actually the same ?

**samwilsn** 14:35
Because they might not be the same

**samwilsn** 14:36
Any time we do fork dependant stuff, we chain to the parent block.

**clemlaflemme** 16:06
and practically speaking, if I want to start at cancun, the only diff I've been able to find id `Transaction` becoming at some point `LegacyTransaction` otherwise is the same right?


### 2024-12-14

**hiroyukinaito** 12:49
Hi, what is the difference between MUST and SHOULD in the specs?

**hiroyukinaito** 12:51
I would like to know the exact definition of both.

**inspector.butters** 13:33
it's based on these:
https://www.ietf.org/rfc/rfc2119.html
https://www.ietf.org/rfc/rfc8174.html

**hiroyukinaito** 13:36
Amazing! Thanks!


### 2025-02-11

**chfast** 13:47
Quiz question: an account has no balance, 0 nonce, no code but storage. Is it considered "empty"? If considered empty, does it mean when touched it will be deleted?

**chfast** 18:19
Can the EIP-2930+ transaction have chain_id 0? Does it have special meaning?

**sky.cactus** 21:00
No, not per spec at least.  There was discussion around making 0 mean any chain, but people didn't like it.

**sky.cactus** 21:04
If you want to find out why, first place to check would be 2930 or 1559 EIP rationale sections.  Not sure if it is there, but it is where I would start.

**chfast** 21:07
Thanks, but I'm only asking from the implementation perspective

**sky.cactus** 21:09
We need an LLM fine tuned on all EIPs so questions like this can be answered quickly.  🤔

**samwilsn** 21:09
There is one actually

**sky.cactus** 21:10
Link?  Would it have answered this question correctly?

**samwilsn** 21:10
Let me see if I can find it.

**samwilsn** 21:11
https://chatgpt.com/g/g-ql5AZHYWX-eip-expert

**samwilsn** 21:12
[attachment: image.png]

**sky.cactus** 21:14
This is a Peter Davies question, but I don't know their Discord handle.  Do you <@689161464829050960>?

**samwilsn** 21:15
<@243183686562873344>

**samwilsn** 21:15
(He changed his last name)

**peter.davies** 21:23
Empty accounts with storage can be cleared by touching. There were over 100 of them because they were quite easy to accidently create before Homestead. They have all been deleted.


### 2025-02-12

**chfast** 13:01
Do you have a list of accounts (nonce=0, code='', non-empty storage)?

**peter.davies** 13:09
A Geth dev produced a list here: https://github.com/ethereum/go-ethereum/pull/28666#issuecomment-1853397840

**peter.davies** 14:49
I threw a script together that scanned my Reth node for them and finds the creation block. Output: https://pastebin.com/iKDEuxZC.

Seems like the newest one was created here https://etherscan.io/tx/0x1fae8c76e8e75c8919bb89b9cfb3dd973982f7c682f65a896a151160113d2e27 in block 982402.

**samwilsn** 14:59
<@425274498732916736> Hey! We're attempting to make our first official relase of EELS, but we need a new release of the ethash library on PyPI.

**chfast** 15:02
chfast/ethash library?

**chfast** 15:05
If just a release of what's in `master` I will try to handle this today (if I still have keys to pypi 🤞)

**samwilsn** 15:11
That's the one!

**samwilsn** 15:12
And yep. Specifically `e08bd0fadb8785f7ccf1e2fb07b75f54fe47f92e`

**samwilsn** 15:12
Thanks a ton

**chfast** 15:12
Do you need wheels?

**peter.davies** 15:13
Wheels would be nice since downstream people won't need to worry about C dependencies

**samwilsn** 15:13
Ah, right. Not a requirement, but would be nice.

**chfast** 16:49
<@689161464829050960> ethash has an old `setup.py` and I have trouble make it work with recent Python. Do you have time to take a look on this? https://github.com/chfast/ethash/pull/239

**samwilsn** 17:57
I can take a look in a few minutes :3

**chfast** 18:03
I guess I should read this: https://packaging.python.org/en/latest/discussions/setup-py-deprecated/

**samwilsn** 19:01
Yeah, python packaging has changed a ton. The old way still works though

**chfast** 19:14
The `python setup.py test` doesn't. But I think I can make it work with new commands...

**samwilsn** 21:13
Your pull request looks good as far as I can tell. I made a few tweaks in https://github.com/chfast/ethash/pull/241 but I don't think they're necessary.


### 2025-02-13

**chfast** 16:45
<@689161464829050960> I released ethash 1.1.0: https://pypi.org/project/ethash/

**samwilsn** 16:46
Thanks so much for your help!

**chfast** 16:46
I'm waiting for CI to build wheels, but for macos I only have Python 3.12 / arm64...

**samwilsn** 16:47
_is a bit selfish and just wants to remove the git dependency 😉_

**samwilsn** 16:47
I have a few x86 macOS machines if you need something to build on.

**chfast** 16:51
CI for x86 is hard to setup. But if you build a specific wheel I can upload it. Or I can add you or EELS as the maintainer of ethash on pypi and you can upload them yourself.

**samwilsn** 16:52
Lemme see if I can do that. What python versions do you want?

**chfast** 16:53
I don't need it, its up to your devs and users

**chfast** 16:58
You can also wait for complains dependencies don't build

**chfast** 17:08
I uploaded all binaries I have

**samwilsn** 17:18
How's this?
[attachment: ethash-1.1.0-macosx.tar.xz]

**samwilsn** 17:19
3.10 - 3.12 for cpython, and 7.3.17 for pypy

**chfast** 19:19
uploaded


### 2025-03-05

**Deleted User** 09:22
Not sure if this is the right channel, but here's a question

Why is EIP-712 not an ERC? It's not an improvement to Ethereum itself but a standard on top of it, similar to ERCs

**sky.cactus** 09:24
It is an ERC.  Historically, all ERCs were EIPs.  At some point people started calling contract standards ERCs, but they were still part of the EIP process and given an EIP number.  People just called them "ERC-712" instead of "EIP-712" even those meant the same thing.  More recently, the EIP and ERC repositories were split I believe, so now there are actually two separate processes, but 712 came before that.

**Deleted User** 09:26
when searchingly for "erc 712" this pops up

https://eips.ethereum.org/EIPS/eip-712

can't find it in ERCs either:

https://github.com/ethereum/ERCs/tree/master/ERCS

**sky.cactus** 09:30
That is the correct link (first one).  I don't think older ERCs were migrated to the new ERC repository.

**frangio_** 13:36
they were. EIP-712 is not in ERC category. it's under Standards Track > Interfaces (as opposed to Standards Track > ERC)

i believe EIP editors consider it a mistake that it wasn't published in ERC category


### 2025-03-27

**catwith1hat** 15:56
Did EIP-7251 unintentionally lower slashing penalties for 32 ETH validators from 1 ETH to 0.0078125 ETH?

[The Electra update](https://github.com/ethereum/consensus-specs/blob/dev/specs/electra/beacon-chain.md#rewards-and-penalties) defines `MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA = 4,096`  which was `MIN_SLASHING_PENALTY_QUOTIENT_BELLATRIX = 32` before. I can't see the redefinition of [`slash_validator`](https://github.com/ethereum/consensus-specs/blob/dev/specs/electra/beacon-chain.md#modified-slash_validator) make a distinction between big/small validator. It's all just two lines:
```
    slashing_penalty = validator.effective_balance // MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA
    decrease_balance(state, slashed_index, slashing_penalty)
```
And this math changes from 32/32 (=1) to 32/4096 (=0.0078125). 

While EIP-7251 argues lowering the min slash penalty quotient is an incentive to switch to a large validator, I can't see at all how this translates to the actual Python in the consensus-spec. I would argue that it is actually a disincentive to consolidate.

Am I missing something?


### 2025-03-28

**daniellehrner** 10:05
Yes, it did lower it, but it was not unintentionally

**catwith1hat** 10:40
<@905058765022310460> The EIP seems to motivate the slashing parameter adjustment by the [following](https://eips.ethereum.org/EIPS/eip-7251#making-the-initial-slashing-penalty-negligible): "To encourage consolidation, we could modify the slashing penalties". Given that everything is still linear, I don't see how the EIP achieves its goal. Just my .02$. I just discovered that there is a lengthy discussion on ethresear.ch. I'll look there.

**daniellehrner** 10:43
Also consider that this is just the initial slashing penalty, there are 2 more potential penalties. In a mass slashing event, like it happend on Holesky a few weeks ago, a validator still loses all there ETH.

https://eth2book.info/capella/part2/incentives/slashing/

**catwith1hat** 10:46
<@905058765022310460> Thanks, I was just trying to get to a worst case scenario for the math inside `process_slashings`. My worst case calculation for mainnet is that 24.5 ETH out of 32 ETH are lost. Not all of the stake.

**daniellehrner** 10:49
Not my expertise, but for example on Holesky the exit queue is more than 1 year long. While validators are in the queue the still get attestation penalties. So I think it depends how long the queue is

**catwith1hat** 10:54
<@905058765022310460> You are right. Thanks, I misread a few functions in the spec.

**catwith1hat** 13:50
<@905058765022310460> On your Holesky exit queue remark: Why is there the additional penalty for slashed validators to suffer on their way out? [`get_attestation_component_deltas`](https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#helpers) has:
```
    for index in get_eligible_validator_indices(state):
        if index in unslashed_attesting_indices:
            # ....
        else:
            penalties[index] += get_base_reward(state, index)
```
So slashed validators just get a penalty no matter what they do, right? Even if they vote correctly, they get the penalty applied. How much that is cummulatively depends on how full the exit queue is. Isn't that a bit random? We already have correlation penalties implemented in `process_slashings`.

**catwith1hat** 13:53
Let's assume that you end up on the minority chain, and that you attested correctly. Your goal is to burn as much ETH on the majority side as possible. One strategy would be to do a voluntary exit with your validators, such that you clog up the exit queue and amplify the pain when majority validator switch over to the minority chain.

**parithosh** 14:11
Once you're slashed you don't get any duties assigned to you though, so there's no penalties for missing duties you haven't been assigned (Afaik)

**jgm** 14:14
You are still assigned duties (you're still active until you exit, and all active validators are assigned duties), but your attestations don't count so yes you are punished for it.

And yes it's a bit of an odd system.

**parithosh** 14:14
ahh you're right, you get the duties but it doesnt count!


### 2025-04-05

**catwith1hat** 08:19
Does the Beacon API spec include any hanging HTTP requests? I haven't been able to spot anything, but e.g. a `GET eth/v1/validator/attestation_data?slot=${WANTED_SLOT}` could be made to wait until attestation_data is available for the wanted slot. I would think that this would make some sense, but I don't think that's how any part of the spec works, right?

**0xunclebill** 08:51
no that type of functionality doesn’t exist in the beacon API

**0xunclebill** 08:52
seems like you’re looking for a web hook like interaction. Maybe some script that polls the endpoint on an interval could provide similar results?

**catwith1hat** 09:16
Thanks for the confirmation. I do already poll the endpoint. Just feels a bit ugly.


### 2025-06-19

**.naddison** 05:01
Is there an easy way to get the container specs for the latest release?
I currently go back through the releases to see if the container I'm interested in is new or modified. For a container like `Validator`, I need to go through all releases back to phase 0.
https://ethereum.github.io/consensus-specs/specs/electra/beacon-chain/


### 2025-06-22

**catwith1hat** 10:24
You can use `make` to build the spec after git checkout. Then check `build/lib/eth2spec/electra/mainnet.py`. It should have all the changes reconciled.

**catwith1hat** 10:25
Given that this question came up also here
https://discord.com/channels/694822223575384095/768890674493390909/1384917921318310040 maybe it would be nice if with a git action the latest build output is push somewhere public for easy reference.

**catwith1hat** 10:26
For the REST API specs, I believe that we do that already from some source of truth.


### 2025-06-23

**.naddison** 04:57
that useful. Thanks


### 2025-08-23

**_.x.senpai.x._** 19:58
Where's the consensus spec test data for checking if process_slot works correctly? 
To my knowledge these are the ones for process_epoch https://github.com/ethereum/consensus-spec-tests/tree/master/tests/minimal/electra/epoch_processing , I am looking for process_slot.


### 2025-08-24

**_.x.senpai.x._** 19:18
Could anyone please explain how to  ourself generate Beacon State snappy files (pre and post) and STF operations for the same?

**potuz** 21:58
CL clients typically have tools for this except the snappy part perhaps. You can get SSZ files from the beacon API and then use their tools for the stf. In Prysm it's prysmctl. In Teku (or perhaps nimbus I may have them changed) it's pcli.

**potuz** 21:58
All CLs have such tools I think


### 2025-11-14

**pcaversaccio** 12:54
I haven't found a specific PeerDAS channel, so I'm asking here. Please take this an example from someone who is not a core dev but is trying to follow and understand all the proposed technical changes. So I was reading PeerDAS (https://eips.ethereum.org/EIPS/eip-7594) a few times and also started testing on Sepolia. It was _not_ clear to me that presigned "OG" EIP-4844 transactions will not propagate on the network layer after Osaka. After talking to a few people and also reading (https://blog.ethereum.org/2025/10/15/fusaka-blob-update) things became more clear. But the EIP is missing this important fact. Sure, you can do a conversion, but please point this out in the EIP. The original reason why I found out about this is that I have a simple script that raw-signs an EIP-4844 tx and broadcasts it on Sepolia. From the "unexpected eip-4844 sidecar after osaka" error I was very confused first.


### 2025-11-17

**greystroke** 06:10
Isn't this the PeerDAS channel https://discord.com/channels/595666850260713488/988798065894907934


### 2025-11-26

**barnabasbusa** 15:16
I haven't found a specific PeerDAS


### 2025-12-03

**milos88** 18:53
In the context of [BPO](https://eips.ethereum.org/EIPS/eip-7892#execution-layer-configuration), how is EL config going to look like for future forks?
For example, will there be "amsterdam" under "blobSchedule"? Or would there be just another "bpoX"?


### 2025-12-04

**barnabasbusa** 09:40
I proposed a change to remove named forks from blob schedule array.

**barnabasbusa** 09:40
and only have bpos there

**milos88** 11:12
What is the outcome of that proposal? Is there a link to the discussion?

**barnabasbusa** 11:26
tagged you in the thread


### 2026-01-19

**__flcl** 09:42
Might be so cool if EIP pages would allow to create links that would point to specific paragraphs or even text ranges


### 2026-01-20

**lightclient** 04:25
anyone know why timestamp is `U256` in execution specs but gas limit is number is `Uint` in the specs? both are "scalar" values in yellow paper, trying to figure out if there is a reason for the distinction

**sky.cactus** 04:29
There were some EIPs a while back that tried to change some of those to uint64.  I don't remember if they were ever finalized.

**lightclient** 14:21
right, i think that was just limiting account nonces though


### 2026-01-21

**sky.cactus** 04:35
I believe there was an EIP for each of a few things.  Nonce, gas limit, and something else.

**gurukamath** 07:47
Yeah. This one just looks like its it needs a fix. `timestamp` to `Uint`. Was looking into the history of this. `timestamp` and `gas_limit` both started out having the same type. `timestamp` was changed to `U256` to for type compatibility in a commit like 4 years ago. I'll create an issue

**_shemnon** 15:49
I think you are remembering the push to make chainIds 64 bit, but there was pushback because it shut down using cryptographic hashes as chainIDs.

**sky.cactus** 18:50
Yes, ChainID was one of them (thanks for the reminder!) and I was convinced by your arguments that 256-bit was useful.  I think there were 2 others as well around the same time though, and I thought it was nonce and gas limit, but maybe timestamp?

**_shemnon** 19:03
Given that most sub-second chains have resolved to duplicate timestamps 64 bit would be fine.  It's only if we go to nanos (or micro or milli) that it would matter,


### 2026-02-10

**chfast** 11:57
What are the valid values for ⁨`y_parity`⁩ in 7702 signatures? <@543900561460822016>

**lightclient** 13:56
i think it's just 0 or1 1? i don't think anything is accepted by ecrecover

**chfast** 14:24
ecrecover accepts only 27/28.

**lightclient** 14:32
i mean the actual crypto operation ecrecover, not the evm variant

**lightclient** 14:32
i'm pretty sure they only accept 0 and 1 for the recovery id

**chfast** 14:35
Ok, but nothing says what it is.

**lightclient** 14:39
yeah it's not well specified

**_shemnon** 17:52
For the whole protocol y_parity is a mixed bag. From my experience working with it if the spec was deployed pre-access lists (EIP-2930) then it is 27/28, otherwise it is 0/1.  So all the newer typed transactions and 7702 auth is 0/1 but the precompile is still 0x1b / 0x1c


### 2026-02-16

**catwith1hat** 08:35
I was discussion some beacon-API spec semantics with <@654267572107083777> yesterday, and we were both surprised about how Prysm/Lodestar handled an empty "allowlist style" array. This lead me to task Claude with a full review of the beacon-API spec for inconsistency and underspecifications. I am a bit surprised by how comprehensive the result is (and that it burned north of 200k tokens for this work).

Here is the full report: [Ethereum Beacon API: Ambiguities and Underspecified Behavior](https://github.com/catwith1hat/beacon-APIs/blob/spec-check/IMPROVEMENTS.md#ethereum-beacon-api-ambiguities-and-underspecified-behavior). <@654267572107083777> saw a preliminary version of it yesterday and rightfully remarked that this is a low signal to noise document, so I added a [top-20 risks for interop section](https://github.com/catwith1hat/beacon-APIs/blob/spec-check/IMPROVEMENTS.md#top-20-interoperability-risks) at the bottom of the document. Each top-20 has an argument why this is an interop risk, and reading through a couple, I have the impression that this is a useful list overall.

**nflaig** 18:40
just a quick pass on your top 20 list

1. not true, the version header is only needed if it's a versioned payload (ie. one that changes across forks)
2. don't unterstand this, there is a schema per fork or if not the previos fork schema is used
3. implementation detail not sure they spec should define that but sure
4. wip, so expected
5. attesting to syncing head = slashing? strange claim
6. up to client what default to use
7. unit64 should be clear enough
8. yeah that is probably underspecified on some apis
9. yeah, that one is bad, but changing it would be breaking and requires a v2 endpoint
10. yes because schema didn't change, expected
11. don't get that one, ssz encdoing is always on `data`, other fields are metadata
12. sure errors could be more defined 503 is likely missing in a few places (validator apis mostly)
13. I believe unit8 is correct here
14. tjat endpoint is very old (from phase0), I would expect client are pretty aligned on the behavior
15. I defined that for some endpoints a while ago but likely underspecified for others
16. yeah seems like a bug
17. worth fixing, seems like copy paste mistake
18. I am pretty sure we defined that response can't have mixed attestation types (see return type of api)
19. that well defined in CL spec, but a reference to that would be good
20. 503 for syncing is not relevant for all endpoints

Note: I haven't even read the details of each issue, just went through the table for most, could probably open separate PRs to clean a few up

**catwith1hat** 22:04
Thanks for taking the effort going through the list. I might copy&paste your comments back to an agent orchestrator, so that for each line you agreed, I get some type of proposal. At the same time, I want to be careful to create meaningful improvements to clarity and not just create a distraction factory.


### 2026-09-21

**nflaig** 21:34
forgot about this, but I opened few prs now to address some of your findings
- https://github.com/ethereum/beacon-APIs/pull/648
- https://github.com/ethereum/beacon-APIs/pull/649
- https://github.com/ethereum/beacon-APIs/pull/650
nothing major but worth addressing, thanks for your initial audit 🙂


### 2026-09-22

**jameshe5018** 18:20
just approved those

**catwith1hat** 21:24
Oh cool! I am happy that it was useful to some degree. Maybe it's worthwhile to recheck the spec with a state of the art model without producing so many false positive 🤔

**nflaig** 21:26
yeah  that would be useful, we are doing some finishing touches for gloas right now, but once there is a beta release, would be great to do before we cut a final release


### 2026-10-08

**nflaig** 09:59
https://github.com/ethereum/beacon-APIs/releases/tag/v5.0.0-beta.0 there is a pre-release now in case you wanna audit it, I audited the spec quite heavily already using AI, but any more audits are still useful of course if you feel like doing one 🙂

