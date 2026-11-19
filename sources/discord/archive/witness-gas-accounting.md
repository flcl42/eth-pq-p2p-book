# #witness-gas-accounting

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-03-21

**pipermerriam** 02:39
This is one of the area that is on the critical path for stateless ethereum but currently has nobody actively working on it to the best of my knowledge.

**pipermerriam** 02:43
We have a known "bad but good enough" solution of just bumping gas prices by an arbitrary amount that we determine by some inexact means. It might be a good way to start, by roughly specifying the bad solution and then iterating from there. Either way this will need some focus by a broader group because this topic could be the most contentious since it will break things.


### 2020-03-24

**0xraino** 17:28
Not promising anything but I am thinking about this problem 🙂

**pipermerriam** 19:24
Awesome,  even if it's rough and not fully thought through, posting a write-up of your thoughts at whatever point you are ready would be really helpful.

Also, I don't think there's been a good summary of what was talked about at the summit so we should also focus on getting that done just to capture what has already been discussed.

**.vbuterin** 20:20
Quick summary from memory:

**.vbuterin** 20:21
1. Do we do witness gas accounting by dumb repricing of witness-heavy operations, eg. https://ethereum-magicians.org/t/protocol-changes-to-bound-witness-size/3885 , or do we explicitly charge per byte or per hash?

**.vbuterin** 20:22
2. If the latter, do we charge at time the opcode is executed, or do we store it in a counter and charge at the end of transaction execution? In practice, this generally means, how much do we care about preserving the ability for contract A to call contract B without "trusting" B with the ability to cause the entire tx to fail?

**.vbuterin** 20:23
This was expressed at the summit in terms of four options, but this is roughly how it breaks down in practice


### 2020-03-25

**s1na** 10:40
I think the 4th option was simply setting a max witness size, but the conversation quickly moved on from that

**.vbuterin** 15:16
So two other ideas I had. Both involve doing (2), charging *at time of execution*, but then solving the backwards compatibility issue in a different way.

1. Replace the 63/64 constant with 3/4. This way if you have a transaction that requires a computation and then some "post-failure" work in case the inner computation fails, you can still do it with the remaining 1/4.
2. Allow the transaction sender themselves to select the above constant, or possibly even allow the transaction sender to supply a gas budget per contract as part of the transaction

The principle behind the second idea is that ultimately the party that would lose money if an internal call "betrays" them is the sender themselves, so the sender should choose which addresses to trust

**.vbuterin** 15:17
But to validate these ideas it would be nice to have a list of applications in mind to mentally test against

**.vbuterin** 15:19
The main one I remember is meta-transactions (A calls B, and afterwards within the same transaction A collects a reward from B for doing so; A can still collect the reward even if B goes OOG)

**.vbuterin** 15:19
And either of the solutions above would solve that

**.vbuterin** 15:20
My main goal here is to find ways to try to get mostly-backwards-compatibility (even if apps have to rewrite themselves), and avoid the complexity nightmare of having two gas tables that every tx has to be processed against or any other solution like that

**afdudley** 15:22
> The principle behind the second idea is that ultimately the party that would lose money if an internal call "betrays" them is the sender themselves, so the sender should choose which addresses to trust
I like this a lot, I'm generally in favor of pushing more work to the edges of the network.


### 2020-03-26

**s1na** 10:51
> avoid the complexity nightmare of having two gas tables that every tx has to be processed against
Agree with this sentiment and I like the ideas. Although I don't see how meta transaction logic changes with charging at time of execution (the callee could cause OOG with other opcodes too)? I thought that was an issue with the separate gas tables because the exception semantics had to change and an OOG (from one of the gas tables) would have had to revert the whole tx

**s1na** 10:52
I think Alexey brought the example of the 2300 stipend against charging at opcode execution

**s1na** 10:52
But I'd like to refresh my memory. Does anyone have a recording of Alexey explaining his gas table idea by any chance?

**.vbuterin** 12:52
> the callee could cause OOG with other opcodes too

The callee can only cause OOG of themselves; the callee cannot cause the parent to bleed more gas than the parent allocated to the callee

**.vbuterin** 12:53
at least today

**.vbuterin** 12:53
If we charge at time of execution, we preserve that invariant; if we charge later, than we sacrifice it

**.vbuterin** 12:54
because the callee can rack up a huge bill that the parent would have to pay for at the end of the transaction (and possibly lead to OOG of the whole tx)


### 2020-03-28

**.vbuterin** 16:00
What are people's thoughts on retiring the 2300 min call gas limit outright and instead just issuing a standardized log when eth is transferred?

**pipermerriam** 16:54
I'm inclined to look further into an ungas style approach to remove observability but to try and figure out a way to preserve meta transaction functionality. Removing the stipend feels like more of a bandaid than an actual fix. I'm in favor of it conceptually but it just feels like part of a larger problem that I wasn't to better investigate and understand

**.vbuterin** 17:11
I think removing the stipend is an actual fix (ie. goes in the direction of increasing cleanness)!

**.vbuterin** 17:12
The reason is that it removes a magic number

**pipermerriam** 17:27
👍 maybe a better way of saying whatever I was trying to say is that I see the logic in doing that, just as part of a larger fix

**.vbuterin** 18:20
Yep, I agree it's not the only thing that should be done!

**.vbuterin** 18:20
> So two other ideas I had. Both involve doing (2), charging *at time of execution*, but then solving the backwards compatibility issue in a different way.
> 
> 1. Replace the 63/64 constant with 3/4. This way if you have a transaction that requires a computation and then some "post-failure" work in case the inner computation fails, you can still do it with the remaining 1/4.
> 2. Allow the transaction sender themselves to select the above constant, or possibly even allow the transaction sender to supply a gas budget per contract as part of the transaction
> 
> The principle behind the second idea is that ultimately the party that would lose money if an internal call "betrays" them is the sender themselves, so the sender should choose which addresses to trust

**.vbuterin** 18:20
I still support ^^

**pipermerriam** 21:18
I've been trying to think about this like python context managers. For the meta transaction use case the two are very similar. To preserve meta transactions we would need the ability to guarantee the execution of the code in the exit block (but that unfortunately depends on the execution of the external call which is the equivalent of the code from the python context block). I don't have any breakthrough ideas but the mental model at least helps understand the behavior  we're trying to preserve.


### 2020-03-29

**sky.cactus** 06:35
<@273808422753796097> So many strong feelings about the gas stipend.  I strongly believe that the 2300 default should be removed entirely.

**sky.cactus** 06:35
Default should be either `0`/error or all remaining gas.

**sky.cactus** 06:37
I have been lobbying for probably a couple years now at the dapp layer for people to *never* use the stipend and at the language layer (Solidity) to not have the easy path use the stipend.  I have failed in this endeavor almost entirely.  😢

**sky.cactus** 07:04
> just issuing a standardized log when eth is transferred?
This is only useful if it captures *all* mechanisms for receiving ETH, including selfdestruct and whatnot.  Without that, then no one will be able to trust that all ETH receipt is accounted for, so they'll likely not use it (just like no one uses smart contracts that log ETH receipt now).

**sky.cactus** 07:05
And by "no one" I of course mean "it is not a recommended strategy".

**.vbuterin** 10:51
yeah, one side benefit of this approach is that we can add the log both for regular sends and for selfdestruct

**.vbuterin** 10:51
So we finally cover all the bases

**Deleted User** 10:54
I definitely support having robust logging for ETH receipts. It has been one of the weaknesses of both Bitcoin (in lesser extent) and Ethereum that it is quite hard to do proper accounting (because in order to understand how much Eth has come into an account and from where, and why - one needs re-tracing with quite a lot of intelligence built in). That goes against "ETH is money" narrative. Because good money should be easy to count 🙂

**Deleted User** 12:48
WRONG CHANNEL, SORRY: The baseline run has completed with 668 million records (one record per Ethereum tx), which is for the first 9.75 million blocks. Duration was 21 hours 40 mins

**Deleted User** 12:49
WRONG CHANNEL, SORRY: I can re-run the baseline with more realistic option where batch is committed after 100k records (as it is the case in turbo-geth now), and not after 1m (which is the case in the baseline). But now I am interested in comparing the baseline with the approach of inserting pre-sorted data

**.vbuterin** 12:49
Wait, what is "the baseline run" here?

**.vbuterin** 12:50
Does this mean ethereum has done 668m transactions in its history?

**Deleted User** 12:50
Sorry, I posted into the wrong channel 🙂

**.vbuterin** 12:50
Or something else?

**.vbuterin** 12:50
aaah ok

**Deleted User** 12:50
yes, Ethereum has done 668m transactions

**Deleted User** 12:51
I will not delete my message, but just mark it as "WRONG CHANNEL" 🙂

**Deleted User** 12:51
we are trying to speed up the construction of the index which maps tx hash -> block number

**Deleted User** 12:52
so the baseline was if you insert transactions into that database as they are encountered in the blocks, so all the sorting is done by the database

**Deleted User** 12:52
in the optimised version, we pre-sort transactions before inserting them, and trying to see how much benefits it gives 🙂

**Deleted User** 12:53
but it was not supposed to be here, sorry

**.vbuterin** 12:53
got it 👍

**Deleted User** 12:56
I am actually trying to describe EVM semantics now as well, but this will take a while 🙂


### 2020-04-03

**s1na** 10:35
Anyone thought about metering for (merklized) code during execution? seems harder than storage metering. The best i could think of is to bump every opcode cost by some amount (exceptional rule for `codecopy`, and co.) while not raising block gas limit. Otherwise gas can be charged at the end of the call frame by seeing how many chunks were touched during the frame

**axic3354** 13:51
Why during?

**s1na** 14:05
Well I was thinking, the earlier we can find out a tx is going OOG the less resources clients have to consume

**axic3354** 14:10
Maybe a better way to go is to deduct the gas according to the total code size and then give a refund at the end when the actual size is known.

**axic3354** 14:15
Can we do something similar for the storage witness?

**pipermerriam** 14:49
@sina I like the idea of charging for full size and then issuing a refund at the end. 1) it guarantees the call won't OOG in the middle of execution due to accessing a new chunk 2) it incentivises the design pattern of splitting contracts into small stand alone pieces 3) implementation complexity seems low (no need to do accounting at each opcode, only at the start and end of each call)

**pipermerriam** 14:52
Eh, maybe that mention should have been <@425279588009246720> 😋


### 2020-05-21

**.vbuterin** 13:31
I'm increasingly of the opinion that we should not implement oil/karma, not implement any of my alternative proposals, and instead just openly state that we are going to keep modifying gas costs as needed for sustainability, and publicly express the social norm that applications that use call gas limits should never hardcode those gas limits; the gas limits should instead come as inputs from the transaction

**.vbuterin** 13:31
https://ethresear.ch/t/counter-proposal-to-oil-karma-per-account-gas-limits/7433/12

**.vbuterin** 13:32
It's difficult to see how to preserve support for meta-transactions with the required guarantees any other way

**Deleted User** 13:33
Well, we have proposed how to deal with meta-transactions in the oil proposal v1.1: https://ethresear.ch/t/oil-adding-a-second-fuel-source-to-the-evm-pre-eip-v1-1/7425

**.vbuterin** 13:34
ok so this breaks meta-transactions

**.vbuterin** 13:34
Basically, here is the dilemma

**.vbuterin** 13:34
Suppose that we plan to later increase the oil cost of some operation by 5x

**.vbuterin** 13:35
if we want calls with a fixed amount of gas to still be viable post-fork (which is the entire point of these proposals in the first place)

**axic3354** 13:35
Btw, in Solidity we decided a a month ago to recommend against the current `.send`/`.transfer` which also caused calcifying of the dependance on the 2300-gas stipend.

**.vbuterin** 13:35
Then those calls would have to be able to process 5x more oil

**.vbuterin** 13:36
But if we want blocks to always contain <= 10 million oil to limit processing cost

**.vbuterin** 13:36
Then to avoid those two invariants colliding with each other, calls with > 2 million oil would have to be impossible

**.vbuterin** 13:36
But there's lots of use cases for meta transactions today that need >2 million gas

**pipermerriam** 13:36
I think the general case is that if *any* operation costs more in OIL than it goes in GAS than a child execution frame can cause a full revert.

**.vbuterin** 13:37
right, and if you make an untrusted call, then the untrusted call can cause a full revert

**.vbuterin** 13:37
Which means meta transactions do not work

**.vbuterin** 13:37
Because the relayer would have to trust the transactor to not have a buggy transaction that dosses them

**Deleted User** 13:44
we mention in the post that taking that it might be possible to calculate a tighter upper bound than the naive one

**Deleted User** 13:44
how tight it is going to be, I do not know yet, but this can be checked

**Deleted User** 13:45
with relatively simple heuristic

**Deleted User** 13:45
so I would not call it dead just yet

**.vbuterin** 13:45
Basically:

1. You can make calls with more than 2 million gas
2. Calls with a fixed amount of gas are guaratneed to keep working even if the OIL/GAS ratio increases
3. We can guarantee blocks will contain <= 10 million oil

Is an impossible triangle

**pipermerriam** 13:46
Any thoughts on exposing the actual gas schedule to the EVM?  Then rather than making gas unobservable, we provide a mechanism for people to write code that observes gas in a manner that can continue to work across changes to the schedule?

**pipermerriam** 13:46
It's sort of the inverse of UNGAS

**.vbuterin** 13:47
Yeah I was actually about to suggest a version of this 😆

**.vbuterin** 13:47
My proposal would have been more limited, basically adding a permanent norm that witnesses+calldata are charged per byte and the per-byte cost is visible

**.vbuterin** 13:48
But could do it with more operations; at least data and precompiles

**.vbuterin** 13:48
> Any thoughts on exposing the actual gas schedule to the EVM?  Then rather than making gas unobservable, we provide a mechanism for people to write code that observes gas in a manner that can continue to work across changes to the schedule?
<@!364458974906548225> But this *does* include biting the bullet and saying that it's possible a few existing applications may break

**.vbuterin** 13:48
Which I think we should be openly okay with

**pipermerriam** 13:51
Correct, but we've done this before and we can *probably* find them in advance and work with the creators to find a path forward that does the least harm.

**.vbuterin** 13:51
right, exactly

**pipermerriam** 13:52
Just to drop an unformed idea on the table as an alternative that doesn't fix the problem but might lead to something that does.

Something like a `TAILCALL` opcode that does a `CALL` but, it occurs *after* the current call frame is done, and the gas for it is reserved up front.

**.vbuterin** 13:52
😆

**.vbuterin** 13:52
We considered this in 2014

**.vbuterin** 13:53
It was called POST then

**.vbuterin** 13:53
The only reason we dropped it is because there was not enough time to implement it

**.vbuterin** 13:53
I see the connection to metatransactions

**.vbuterin** 13:54
Though it does not resolve the second-to-last poster's concern on that thread, which is that without in-EVM gas checking, there is no way to verify that the meta tx sender's contract is being called with the amount of gas that the meta tx sender expects

**pipermerriam** 13:54
It doesn't fix the observability/backwards-incompatible problem exactly, but combined with OIL + TAILCALL + GET_GAS_SCHEDULE_FOR .... might make for a sustainable ecosystem where we can change costs, measure different types of limits with different schedules, and preserve metatransactions...

**pipermerriam** 13:59
<@!273808422753796097> I'm not finding whatever post your mentioning

> Though it does not resolve the second-to-last poster's concern on that thread

**.vbuterin** 14:00
> In the metatx case, the gas limit specified as part of the inner call has actually a more important role : protecting the meta tx signer that its meta-tx is executed with the exact amount specified by its signed message. In other word, the gas limit act here as a lower bound. Else the relayer could maliciously make the inner call fails while getting paid as a result (due to 63/64 rule).
> 
> As EIP-1930 1 points out, such “strict gas semantic for call” is not possible to do it today without relying on tricks (relying on the 63/64 rules) or specific opcode pricing (by computing the amount of gas required to perform the call). See details in EIP-1930.
> 
> None of the proposals here would help.

**.vbuterin** 14:00
^ this part

**.vbuterin** 14:00
Here was my rephrasing:

**.vbuterin** 14:00
> Basically, the problem is that we are trying to protect against misreporting on both sides. The meta tx signer specifies an amount of gas G that they claim is sufficient to execute their tx. The signer needs an assurance that the tx actually will be executed with G gas, and not less. Meanwhile the relayer needs an assurance that they will actually be spending G gas on the meta tx and not more.
> 
> So the two sides need to negotiate and agree on G, and for that agreement to be enforceable. The current way to enforce G is to have the meta tx signer only approve payment to a specific contract that puts G gas on the sub-call. But all of these proposals make G flexible at origin level and unreadable at contract level, and so they break this approach.

**.vbuterin** 14:01
Basically, the meta transaction use case seems to inherently require some kind of in-EVM-code gas awareness

**pipermerriam** 14:08
Anything unobservable like OIL will muck that up on both sides.  Assuming any opcode is priced higher in OIL than GAS, then both caller and callee could cause a revert by intentionally burning OIL, so it seems that if preserving metatransactions is a requirement, we have to maintain observability.

**pipermerriam** 14:09
And breaking metatransactions would probably be really unpopular.

**sky.cactus** 14:10
Unless we gave users a better way of achieving the same goals.

**pipermerriam** 14:10
Has anyone thought about account abstraction as a replacement for metatransactions

**.vbuterin** 14:10
Account abstraction as is proposed right now only solves one problem

**.vbuterin** 14:11
Which is smart contract wallets / mixers / similar constructions

**sky.cactus** 14:11
I like Nick's solution to that problem, personally.

**.vbuterin** 14:11
It does NOT solve the (1) "I want to pay txfees in DAI" and (2) "I want to pay someone else's txfees" usecase

**sky.cactus** 14:11
Much simpler.

**.vbuterin** 14:11
And both (1) and (2) seem sufficiently popular to be worth continuing to support

**sky.cactus** 14:11
A new transaction type where the signer != Gas payer would do that I believe.

**axic3354** 14:12
<@!301186049323958275> we have used his idea for eth1x64, but I'd extend it.

**.vbuterin** 14:12
yeah, I suppose we could protocol-level-enshrine meta-transactions somehow

**pipermerriam** 14:12
I'll have to look into the current AA proposal

**sky.cactus** 14:12
I have weakly advocated in the past for new transaction type that separates gas payer and signer.  I think they shouldn't *have* to be the same person.

**axic3354** 14:13
The new tx type was also proposed a bunch of times and we always failed to anything due to lack of motivation :)

It would be nice to add add a "version" to transaction types so that they can be incrementally extended (and there were proposals for this too).

**sky.cactus** 14:13
I believe <@456226577798135808> had a stance on that one a while back.

**Deleted User** 14:14
I am not sure what Nick's proposal is. And for account abstraction, I am still not convinced it is theoretically solved problem. So for now I would not like to include AA as a dependency

**axic3354** 14:14
<@!301186049323958275> the way we extended Nick's is making it into a separate transaction type so it is not messing with precompiles.

**sky.cactus** 14:14
<@456226577798135808> Nick's proposal is to make it so EOAs can send code to execute as a transaction, with `this` being the EOA account.

**Deleted User** 14:15
ok, thank you, I thought so

**sky.cactus** 14:15
Or to put it another way, allow EOAs to delegate call.

**pipermerriam** 14:15
^ I really like that

**.vbuterin** 14:16
> Nick's proposal is to make it so EOAs can send code to execute as a transaction, with this being the EOA account.

This might break network-level DoS safety

**sky.cactus** 14:16
How so?

**.vbuterin** 14:16
It breaks the invariant that transaction from account A can only be invalidated by another transaction from account A being included onchain

**sky.cactus** 14:17
I believe that would still be true?

**pipermerriam** 14:17
I'm missing something, link to "Nick's proposal?"

**.vbuterin** 14:17
hmm maybe it's not that bad, need to think about it

**sky.cactus** 14:18
https://ethereum-magicians.org/t/rich-transactions-via-evm-bytecode-execution-from-externally-owned-accounts/4025/

**sky.cactus** 14:19
It never got merged, sadly.  Nick has been mostly away lately, so it has no champion at the moment.

**axic3354** 14:19
He never pushed a PR to merge in the first place 🙂

**.vbuterin** 14:19
Hmm ok so if there was a 21000 gas overhead to doing the "tx inside a tx" it could be fine

**.vbuterin** 14:19
If there isn't that overhead, then you could imagine a tx that generates thousands of inner txs

**.vbuterin** 14:19
And that single tx could invalidate a whole bunch of txs from other accounts

**sky.cactus** 14:20
I think I would be fine if it just allowed an eoa to delegate call and nothing else.

**.vbuterin** 14:20
So this delegate call *would* have to contain a fixed gaslimit

**sky.cactus** 14:20
You can think of normal contract calls as `CALL` from the EOA, and these would be DELEGATE CALL from the EOA.

**sky.cactus** 14:21
Yeah, it would be just like any other contract call.

**.vbuterin** 14:21
It's not exactly parallel, because there would have to be two signatures *somewhere*

**sky.cactus** 14:21
Only real difference is what `this` is for the top of the stack.

**.vbuterin** 14:21
And a tx has space for one sig

**.vbuterin** 14:21
right now

**.vbuterin** 14:21
I'm also trying to think through what it would look like in an account abstraction context

**sky.cactus** 14:21
I think we may be talking about two different things.

**.vbuterin** 14:22
We are talking about A pays for gas for B's transaction, right?

**sky.cactus** 14:22
1. Delegate call from eoa would be cool.
2. Transactions that have different signer and gas payer would be cool.

**sky.cactus** 14:22
Nick's proposal is (1), it is unrelated to (2).

**.vbuterin** 14:22
Aaah yeah (1) is cool independent of (2), though I think account abstraction is already a superset of that

**.vbuterin** 14:23
Because abstracted accounts could just have delegate calls as a feature

**sky.cactus** 14:23
Yeah, account abstraction is "better" but a much bigger change.

**sky.cactus** 14:23
Nick's thing is a much simpler change that gets 90% of what people want from account abstraction.

**sky.cactus** 14:23
90% of the bang for 10% of the buck.

**axic3354** 14:23
Isn't (2) what people actually want?

**sky.cactus** 14:24
(2) is a competing solution with metatransactions.

**.vbuterin** 14:24
correct

**sky.cactus** 14:24
They both provide a way for people to "pay for gas" in not-eth.

**.vbuterin** 14:24
> Nick's thing is a much simpler change that gets 90% of what people want from account abstraction.

**.vbuterin** 14:24
Does it?

**axic3354** 14:24
Competing? Making this metatransaction mess obsolete 🙂

**.vbuterin** 14:25
How does nick's thing handle smart contract wallets, tornado cash, etc etc?

**.vbuterin** 14:25
Nick's thing still requires people to have ETH in their own accounts and use that ETH to pay for a top-level fee before doing other things

**sky.cactus** 14:26
I'm not a core dev, so I can't assert with great confidence that his solution doesn't have some sharp edges that make it more expensive to implement than it seems, but from the dapp/user side it gives me basically everything I have wanted from account abstraction.

**.vbuterin** 14:26
For me what I want is primarily (1) first-class smart contract wallets and (2) mixers without relayers

**sky.cactus** 14:26
> Nick's thing still requires people to have ETH in their own accounts and use that ETH to pay for a top-level fee before doing other things
Yeah Nick's thing doesn't solve meta transactions.  Separate problem, probably my fault for bringing it up when someone mentioned AA.

**sky.cactus** 14:27
Would transactions with separate gas payer and signer solve the tornado relayer problem?

**.vbuterin** 14:27
nope!

**.vbuterin** 14:27
they would still require relayers

**.vbuterin** 14:27
whereas AA gets rid of relayers

**sky.cactus** 14:27
Because you are paying to a clean account...

**.vbuterin** 14:28
right, you're withdrawing to an account that has no ETH because it can't have any on-chain connection to your existing assets

**sky.cactus** 14:28
How does AA solve that problem?

**.vbuterin** 14:29
It basically allows you to put the withdrawal verification (a ZK-SNARK check) inside the verification code

**sky.cactus** 14:29
Ah, you are talking about making it so miners have more complex logic for figuring out "will I get paid if I execute this transaction?"

**sky.cactus** 14:29
I think I remember some discussion on that a long time back.

**sky.cactus** 14:33
While s,living the tornado problem is interesting, I think we can solve a lot of other problems with less work if we ignore that one.

**.vbuterin** 14:33
oh I don't think it's "interesting", I think privacy and smart contract wallets on ethereum are crucial primary use cases

**.vbuterin** 14:33
And currently they are 3x more complex to build than necessary

**sky.cactus** 14:33
Like being able to approve and call in one transaction (delegate call from eoa) and being able to pay gas in DAI (tx gas payer != tx.signer).

**sky.cactus** 14:34
> And currently they are 3x more complex to build than necessary
Having built one, I fully agree!

**.vbuterin** 14:34
ok, so stepping back a bit.......

**.vbuterin** 14:34
I think we agree:

**.vbuterin** 14:34
1. AA is nice

**sky.cactus** 14:34
What don't you like about the relayer solution to tornado?

**.vbuterin** 14:34
2. Meta txs are nice

**sky.cactus** 14:35
s/Meta txs are nice/different gas payer from signer is nice

**sky.cactus** 14:35
I am not actually a fan of the metatransaction solution to that problem.

**.vbuterin** 14:35
> What don't you like about the relayer solution to tornado?

It adds a layer of (i) complexity of building the thing, (ii) gas inefficiency, (iii) market inefficiency (the relayer fee is always significantly higher than the gas fee)

**.vbuterin** 14:35
Yeah, by metatransaction I mean the more general category

**.vbuterin** 14:36
Meta txs in general definitely have flaws, mainly that they long-run require two sets of infrastructure for singing "real txs" and "meta txs"

**sky.cactus** 14:36
I have contemplated setting up a relayer that charges a flat fee instead of percentage fee.  I have never liked that tornado default relayer charges percentage...

**axic3354** 14:38
If we take a step back, the conversation started because apparently OIL aims to solve the repricing problem, but it may cause "metatransactions"/"gasrelayers" to fail.

AA/Nick's change in my opinion tries to solve a different problem, than having a separate payer for gas. AA/Nick's change *could* perhaps solve both problems.

The separate payer as a problem is what metatransactions/gasrelayers attempt to solve.

If we look at priorities, is it correct to say that keeping our options at gas pricing open **and** solving the gasrelay problem is more important in the short-term than additional functionality provided by AA?

**.vbuterin** 14:38
More recently I think there are flat fee relayers, but even those have high overhead

**.vbuterin** 14:38
> If we look at priorities, is it correct to say that keeping our options at gas pricing open and solving the gasrelay problem is more important than additional functionality provided by AA?

Why is it an either or?

**.vbuterin** 14:38
Well ok there's an entire graph of connected problems

**.vbuterin** 14:38
1. How we're going to change the gas schedule

**.vbuterin** 14:38
2. How to retain metatransaction support or provide an equivalent

**.vbuterin** 14:39
3. How to allow AA-like things

**pipermerriam** 14:41
(I'm stepping away, great conversation, I'm going to try and generate a forum post to capture the "landscape" of this problem since I think there were a number of good insights here that would be beneficial to document)

**.vbuterin** 14:41
👍

**sky.cactus** 14:41
New transaction type that allows different gas payer and signer would address (2) which would free us up to address (1) and not prevent us from later doing (3).

**.vbuterin** 14:45
btw another parting thought is that we also need to figure out what to do with these 2300 gas sends; my preference is to somehow retire the mechanism entirely and push people into either using calls that fully trust the callee or selfdestruct-style sends that don't allow *any* callee-side operations (except for a protocol-provided LOG)

**axic3354** 14:46
Mentioned this earlier: on Solidity we've started advocating against the builtin `.send`/`.transfer`, which manually enforce the stipend limit. We had it discussed on the Solidity Summit, but yet to make those deprecated.

This obviously will not fix existing contracts, but could make new contracts more resilient.

**pipermerriam** 14:47
EIP for protocol level LOG could be done independent of the 2300 stipend

**pipermerriam** 14:48
And it might be worth doing independent to give lead time for any application that depends on the 2300 stipend to migrate away from it (while being able to depend on the new protocol level log)

**axic3354** 14:48
I'm not entirely sure what you mean by "protocol level LOG" ?

**pipermerriam** 14:48
Any ETH transfer emits a log

**pipermerriam** 14:48
(including self destruct)

**pipermerriam** 14:49
Probably some complexity hiding in there around coinbase payments and refunds

**axic3354** 14:49
Hm, I'm not sure that is a good idea. Then contracts have to make sure they don't clash with the same log signature?

**sky.cactus** 14:51
Eoa delegate calls would allow for self destruct sends.  :)

**sky.cactus** 14:53
I would be fine with and even advocate for auto-log and no receiver callback.

**sky.cactus** 14:53
Would break a lot of contracts though.

**.vbuterin** 14:53
But it would only break contracts' logs, not their state transitions

**.vbuterin** 14:54
So dapps can adjust to account for it

**sky.cactus** 14:54
Any contract that has an actual receive function (not gas constrained).

**sky.cactus** 14:54
Like "send ETH to WETH contract to mint yourself some WETH."

**axic3354** 14:54
There was another relevant discussion after eip-1283/2200: change the "stipend call" so that it would allow LOG but would not allow any state changes, aka. it would become a "STATICCALL-with-LOG".

**sky.cactus** 14:55
Account balance changes are state changes too, but I suppose you can hand wave over that and say the balance change happened first 😬

**axic3354** 14:55
But the extra problem the protocol-level-LOG could solve is emitting an event after coinbase/selfdestruct transactions.

**axic3354** 14:56
Because those two don't result in code execution.

**sky.cactus** 14:57
<@273808422753796097> perhaps you are suggesting that the no callback would only happen when you give exactly 2300 gas stipend or leave it out (and thus get the default)?

**.vbuterin** 14:57
Yeah that would be one way to do it

**sky.cactus** 14:58
I'm not a fan of special case logic like that if we can avoid it, though I don't see a great path away from this problem in general.

**.vbuterin** 15:01
aah the other option is to just get rid of the stipend (ie. drop it from 2300 to 0)

**axic3354** 15:02
That means a lot of contracts would just fail outright.

**.vbuterin** 15:08
what are some examples?

**.vbuterin** 15:11
keeping in mind that 2300 gas itself is not enough to make any state changes

**.vbuterin** 15:12
and I can't imagine there's anyone who actually did the math and said "for this specific call, that will always accept ETH, it needs exactly 8000 gas, so I'll set the call gas to a hardcoded 8000 - 2300 = 5700"

**.vbuterin** 15:12
Or at least very few examples of that kind of thinking

**sky.cactus** 15:12
I would bet money that exists in the wild.  :)

**sky.cactus** 15:12
People are horrible.

**.vbuterin** 15:13
right, but the monkeying we're going to do with gas costs is likely going to break that anyway

**sky.cactus** 15:14
There was a big name contract that prevented some gas changes landing in the last hard fork I thought...

**sky.cactus** 15:15
IIRC, it was because it did 2300 gas worth of stuff in receive function and gas changes would have pushed it over 2300.

**sky.cactus** 15:16
Maybe it was Aragon?

**.vbuterin** 15:16
yeah aragon are the ones that yelled about the last increase


### 2020-05-26

**pipermerriam** 18:40
Does anyone know if there is a document anywhere out there on the interwebs about the Aragon issue?

**pipermerriam** 18:40
wanting to link to it in a forum post I'm working on

**kiwi.eth** 18:54
Closest thing I could find is https://aragon.org/blog/istanbul-hard-fork-impact

**pipermerriam** 19:14
(thanks for being my search engine)

**pipermerriam** 19:27
Somewhat hastily written but I think it captures at least some of the conversation from last week: https://ethresear.ch/t/meta-transactions-oil-and-karma-megathread/7472


### 2020-06-05

**pipermerriam** 19:29
I've been thinking about this more and some of the recent posts in that thread and other conversations around meta-transactions have me thinking about something like the following (I can't the first to propose something like this so please let me know if you know of other eips that propose something similar):

We would institute a new pre-compile which allowed for making a special type of call with the following semantics:

1. the `data` part of the call would include encoded transaction parameters `signature (v/r/s), to, value, data, gas nonce`
2. when the pre-compile is invoked
    - the signature is checked for validity against the encoded transaction data.
    - the `sender` address is extracted from the signature and the `nonce` is validated to be the correct *next* nonce
    - the `sender` account balance is validated to be sufficient for the `value`
    - the `gas` value is validated to be `>=` the current remaining `gas` for the current call frame.
    - the payment is calculated using the current transaction `gas_price`, and that amount is charged to the calling account (not the `sender`)
    - a `CALL` is made using the extracted parameters with the `sender` set to the extracted sender from encoded transaction data.

In short, a precompile that allows sending a transaction on someone else's behalf and paying for the gas, while still executing the transaction as if it came from the `sender`.

**pipermerriam** 19:30
Assuming I'm not missing something major/obvious/something I'll translate this into a forum post that is more concretely specified, but I wanted get a quick sanity check first.

**pipermerriam** 19:31
(Oh, and maybe we'd want to set `tx.origin` to `sender` so that for all intents and purposes within the EVM, it looks like a legit transaction sent by `sender`)

**Deleted User** 19:36
Yes, I have seen such proposal very recently, let me find it again

**pipermerriam** 19:38
(It felt similar to Nick Johnsons proposal to allow EOA accounts to execute what is effectively a DELEGATECALL)

**Deleted User** 19:38
https://github.com/anydotcrypto/metatransactions/pull/23

**Deleted User** 19:38
though he proposes it as a new opcode rather than a precompile

**Deleted User** 19:39
but the general idea is quite similar I think

**pipermerriam** 19:39
Yeah, the distinction is ... thin.  I'm un-opinionated on opcode vs precompile

**Deleted User** 19:40
and here is what he said about "if we could change tx format": https://twitter.com/paddypisa/status/1265997616871084032

**Deleted User** 19:42
I think the main insight I got from that was that ECSDA signature in the transaction actually authorizes multiple things at once: 1) spending ETH for gas 2) incrementing the nonce 3) being msg.sender & tx.origin for the call

**Deleted User** 19:42
and meta-transaction is a way of decoupling that a bit

**Deleted User** 19:43
it seems to be a recurring theme 🙂 we try to decouple things that are coupled

**pipermerriam** 20:24
If the new signatures were appended to the end, and allowed to be omitted...  then we could probably update the transaction format in a backwards compatible way (and maybe toss a version number in there as well)

**phabc** 20:57
I'm a bit weary of having meta-tx at L0 primarly because of how projects choose their gas reimbursement method. Some projects cover 100% of the fees, some calculate the gas cost of a given tx they execute on-chain, some just charge a fixed fee, etc. The method to reimburse can also different (ERC-20, ERC-1155, ETH, etc.). THis means we pretty much need to do a second call to reimburse gas in the tx

**phabc** 21:01
Imo meta-tx at L0 would work better if we had rich transactions or something like Native transaction Batches : https://ethereum-magicians.org/t/eip-native-batched-transactions/4337

**phabc** 21:03
With the latter, we could have Alice execute these transactoins atomically: 
tx1: sell ETH for DAI on uniswap
tx2: send X DAI to Bob

And then Bob executes this in one batch, paying in ETH for the gas but receiving DAI from Alice as per her second tx

**Deleted User** 21:08
From my point of view, we do not want to make L0 meta-tx as a dependency of the Stateless project, unless it is really necessary. I am still convinced that we can offer "good enough" mitigation for meta-tx potential breakage within the Oil proposal. I realised yesterday that perhaps the reason Vitalik and some others concluded that "Oil won't work with meta-tx" is because they keep thinking about the worst cases. But if you look at meta-tx relayers as the businesses, who can apply discretion to which transaction to relay, the problem becomes much more tractable, because you don't have to solve it for the worst case. It will take us a while to work through it, but my current working assumption is that solving meta-tx at L0 level is a separate project and not in the scope of Stateless Ethereum.

**phabc** 21:10
Perhaps this should be in another channel indeed, but I agree with you. We use meta-tx for all our users and our philosophy is that if a tx fail and we don't get reimburse, it's on us to build better tools to prevent this from happening and to charge users according to that x% loss we incure with these failed tx. I think having users* worry about whether tx will pass or not is a bad service anyway. Relayer should be incentivized to ensure tx passes and optimize to make sure it happens 99% of the time

**lightclient** 21:33
> Imo meta-tx at L0 would work better if we had rich transactions or something like Native transaction Batches
agreed, but i see that as just an *improvement* for meta-tx systems whereas `CallWithSigner` or a new tx format would allow for something previously impossible - EOA txs to be paid for by a sponsor and therefore contracts can rely only on `CALLER` instead of also implementing an analogous authentication scheme via eip-1271

**lightclient** 21:38
I posted  about my concern with doing this upgrade as an opcode here: https://ethereum-magicians.org/t/eip-callwithsigner-as-a-potential-fix-for-the-msg-sender-problem/4340/2
curious how others feel about it

**phabc** 21:46
> EOA txs to be paid for by a sponsor and therefore contracts can rely only on CALLER
I understand, but i'm not convinced any service would opt for using this method in practice since they don't get reimbursed explicitly, so might as well use an L1 meta-tx to have the ability to do so if needed. Might have a handful of projects that use it in some contexts, but that's about it.

**lightclient** 21:48
They would be able to be paid explicitly if native batches transactions were possible, correct?

**phabc** 21:49
Yes indeed

**phabc** 21:49
or rich transactions

**lightclient** 21:51
I guess my point is that meta-txs via rich transactions would still not be able to rely solely on `CALLER` for authentication

**lightclient** 21:52
Only `CallWithSigner` or a sponsored transaction would resolve that

**lightclient** 21:53
Imo both parts are important

**phabc** 22:26
Yes they are both important for meta-txs, but rich transactions and batched tx are useful on their own and i'm arguing that `CallWithSigner` isn't worth it without rich transactions or batch transactions or something along these lines, imo. Perhaps we should discuss this in another channel however,  don't think meta-tx is the main topic of this one

**pipermerriam** 22:45
I've just created <#718596092828057631> as I agree that I think it deserves it's own place for discussion, allowing us to get back to the core issue with gas accounting here in this channel


### 2020-06-10

**.vbuterin** 16:52
> I realised yesterday that perhaps the reason Vitalik and some others concluded that "Oil won't work with meta-tx" is because they keep thinking about the worst cases

**.vbuterin** 16:52
I would say my argument is a bit different

**.vbuterin** 16:52
It's the whole "oil" thing that's only relevant if we keep thinking about the worst cases

**.vbuterin** 16:53
Rather, we should openly say "we're going to keep fiddling around with gas costs and you should not use hardcoded gas values anywhere, and if you do then the repricing fork may break your contract and too bad"

**.vbuterin** 16:54
meta-transactions already can take in gas values for the sub-call from the outside so nothing to worry about there

**Deleted User** 17:01
I see, yes, that is a worst case of a different kind, the contracts that are relying on the gas costs

**Deleted User** 17:05
if there is a quantitative way of finding out how much of a worst case it is, or "how common the reliance on the gas costs is", this could be a good direction to go

**.vbuterin** 17:06
I'm expecting "not common at all" for two reasons:

1. Application developers have had years of warning that gas costs are going to go up, including eg.  Aragon breaking
2. We can't seem to come up with legitimate reasons to use finite call gas limits other than meta-transactions

**Deleted User** 17:40
ok, thank you, it gave me some ideas to think about


### 2020-06-12

**phabc** 18:20
<@456226577798135808> Is there some research on "state caching" to address the state problem? As an alternative to state rent and stateless approaches.

I.e. storage slots touched in the last N blocks are cheaper to write/read than those outside, such that clients know there is something like 2-4GB that should be kept in memory and the rest can be in storage and will be priced accordingly. 

E.g. (random values) if storage slot is considered in "state RAM", then SLOAD is 100 and SSTORE is  1000 - 5000 but those outside of this have SLOAD: 2000 and SSTORE 30k - 50k

**Deleted User** 18:33
<@!278762485497069569> I think there is something like this implemented in RSK. But my thinking lately that doing something like this now would be premature. We still have not sufficiently explored the tradeoffs to find an optimal pricing model for the mid-term. By trade-offs I mean RAM, storage technology, network bandwidth and latency. These tradeoffs shift significantly when we make changes in the client's architecture. Therefore I would like that "dust" to settle before we introduce re-pricing, otherwise we might make things worse than they are now

**Deleted User** 18:43
My thinking on the State Rent has also evolved in the meantime

**Deleted User** 18:46
I think a realistic way of implementing it is to create a new architecture for state space usage and then nudge smart contract into using them instead of the existing way, then deprecate the old way. And I now also believe that we would have time to do it if we wanted to

**Deleted User** 18:47
because my experience with turbo-geth makes me convinced that we can give Eth1.0 quite a lot of extra runway by utilising hardware more efficiently, but perhaps giving up some esoteric functionality

**Deleted User** 18:48
if anyone is interested, I can describe what this new architecture of the state space would look like, I've been saving it for my eth3 tweets 🙂

**phabc** 19:37
I like the idea of nudging smart contract developpers to use the new state space architecture, seems like the only reasonable way forward (I don't think deprecating old way would work however). That being said, if the goal is to keep the state trie small (because it needs to be access often), it seems to me like charging a lot more contracts that are rarely used could lead to similar outcome, where clients can optimize to only keep a small amount of state in memory and get paid approprietly for when a rarely accessed state must be accessed.

**phabc** 19:37
It seems like in practice it achieves the same goal of keeping the "accessible" state small, like how stateless clients only need witnesses and no state at all in memory.


### 2020-06-16

**.vbuterin** 13:39
One big problem of these "small privileged state vs big non-privileged state" architectures is that they're not sharding friendly

**.vbuterin** 13:39
*unless* the privileged state is read-only

**.vbuterin** 13:39
Which is something that actually makes a lot of sense for contract code

**.vbuterin** 13:40
As we expect contract code to be duplicated and used everywhere, so we absolutely should have a buffer where commonly used code (libraries, account abstracted verification code, base ERC20 class....) lives

**.vbuterin** 13:42
Also we don't want to design an architecture around the idea that witnesses cost 1 kB bytes per item, because we know that they're going down to 64-200 bytes per item in half a decade, whether it's a verkle tree or SNARKs/STARKs or something totally new


### 2020-06-19

**phabc** 14:23
Makes sense for contracts when looking at shards, but why couldn't each shard have its own priviledge state list? E.g. state space A is the most often accessed on shard 1, but state space X is the most accessed on shard 2 (but not shard 1).


### 2020-06-22

**.vbuterin** 01:32
Because then clients would have to store all the privileged state of all shards

**.vbuterin** 01:32
Remember that validators nodes are bouncing around between shards very quickly

**phabc** 21:24
Right. And what if the number of priviledge storage slots is bounded, say 50k priviledged storage slots per shard? That gives an upper bound for all validators, based on the number of shards of course. I guess you still have the witness size issue.

**.vbuterin** 22:10
well I'd totally be ok with 50k * 32 * 64 ~= 100 MB of global privileged read-only state

**phabc** 22:36
And what makes the write side more problematic? Because you still need to write to storage these priviledge states?


### 2020-06-24

**.vbuterin** 00:40
I would clarify and say it's *synchronous* write that you can't do

**.vbuterin** 00:40
Basically because that would just imply a very tightly linked form of communication between all shards that would break efficiency

**.vbuterin** 00:41
You could have shards generate receipts that can later be included by the beacon chain that modify the global shared state


### 2020-07-07

**.vbuterin** 13:55
BTW <@!420501213327392770> recently made me realize another argument against gas (or oil) being unobservable

**.vbuterin** 13:56
Basically, resource consumption needs to be observable in the context of optimistic rollup fraud proofs

**lightclient** 13:58
I believe something like https://eips.ethereum.org/EIPS/eip-2733 would give back observability of gas at a tx level

**.vbuterin** 13:59
yeah, OR relying on metatransactions could work

**karl.tech** 14:19
As long as there is access to the total gas consumed then whatever works. And for context we’ll need total gas used to rate limit the OR chain


### 2020-08-06

**richguy81** 12:59
Kindly put threshold in Gwei also.


### 2020-12-18

**__lithp__** 23:38
I've been trying to figure out how we should charge for witnesses and think I have something reasonable, wonder if anyone has feedback:

**__lithp__** 23:38
**Some background**: In a world where transaction senders attach their own witnesses things are easy. We require transaction senders to include the witness in the signed data. Before we start executing the transaction we know how big the witness is and we can start processing the transaction with a `gasUsed` high enough to pay for the witness. We then continue as normal: if the transaction runs out of gas it reverts. If the `gasLimit` for a transaction is too small to pay for the witness it can't even be mined and network participants drop the transaction instead of gossiping it.

If you ignore how often these transactions would be invalidated this almost works, but asking transaction senders to attach witnesses is a massive burden, even in a ReGenesis world where transactions are less likely to be invalidated. We would prefer if transactions could remain the way they are, and witnesses were attached later (probably by miners)

In a world where transactions do not come with signed witnesses we cannot start the transaction with a higher `gasUsed` because we do not yet know what the correct witness size is (if you are a stateless client and you were given a witness, you do not yet know you were given a correct witness). What we want is something which has the same behavior as the transaction-attached-witness world but where we do not need to invent the ability to see into the future.

**__lithp__** 23:39
**I propose**: Currently we track `gasUsed` during transaction execution, I propose we also track `gasUsedWitness`, which increments whenever an operation is performed which requires adding data to (or reading data from) the witness.  If the sum of `gasUsed` and `gasUsedWitness` ever exceeds `gasLimit` the transaction reverts. Miners only need to provide enough witness to prove that the transaction runs out of gas.

This seems like it has a problem: if you make some kind of CALL with a limited gas stipend it's possible for the callee to inflate the witness and revert your entire transaction instead of failing the call. However, this problem also exists in the original model of transaction-attachd-witnesses! And it's not much of a problem, Transaction senders who have access to enough state to attach their own witnesses also have enough state to notice that the transaction would revert due to an internal CALL and bump the `gasLimit` before sending the transaction or choose not to send it.


### 2020-12-19

**sky.cactus** 03:57
Isn't this basically the oil solution?


### 2020-12-22

**__lithp__** 01:21
They're very similar! And now that I've read though Oil again I think you're right, this is Oil with a few changes. I think there are two contributions here:
- Realizing that a problem we had with Oil isn't a real problems: We thought that increasing prices would break contracts but it will only break transactions which set too low of a gas limit. Contract devs might want to do some rewrites so that they require smaller witnesses but any transaction which does not require >10M gas worth of witness data will continue to work without any rewrites, though it may be more expensive than users would prefer.
- Since we're not breaking smart contracts we can drop some of the complication in Oil which was meant to mitigate that problem. Oil proposed separate gas / oil schedules where we would keep gas prices fixed and going forward only ever decrease oil prices, this adds a lot of complexity both for smart contract developers and ourselves as we try to make changes to eth. This proposal introduces a separate schedule but doesn't add constraints on how it can be changed and sets prices which directly correspond to how large of a witness each operation requires. This is much easier to explain and maintain.
  - Another way in which this version is simpler: this version of Oil doesn't need to worry about changing how refunds work, I'm pretty sure.

**sky.cactus** 01:40
Why do you consider it a massive burden to attach witness data?

**sky.cactus** 01:41
Oh, because witness data invalidates with each block as the merkle root changes?

**sky.cactus** 01:44
Would it be reasonable for clients to retain the last 256 blocks of "state", so as long as your transaction is mined within 256 blocks your witness proof will be valid?

**sky.cactus** 01:44
Would also allow transactions to include smaller witness data if the state they are touching was touched very recently.

**__lithp__** 01:55
- If you're a stateless client you presumably don't want most of the state: to attach it to your txns you'll need to first fetch it somehow and random access into the state data will be slow no matter which protocol we use: you do a round trip and then continue executing until you hit the next piece of state to be fetched, then you round trip and repeat.
  - This is made easier in a ReGenesis world which does what you're talking about, some state is kept around so we can patch up witnesses and require less witness data, but you'll still need a mechanism for fetching stale data.
- If you'll pay for witness data then some kind of commitment to the witness needs to be part of the signed transaction data, I'm not sure what that requires, it likely means someone will need to update the firmware for every hardware wallet? Every part of the ecosystem which generates transactions needs to be upgraded and anyone who doesn't upgrade will no longer be able to send transactions
- It's impossible (in the general case) to predict exactly what witness data will be required. Clients / smart contracts could build out some mechanism for predicting which state might be touched and intentionally including too large of a witness just in case some state changes before the transaction is mined. ReGenesis also alleviates this. But at the end of the day some number of transactions will fail and require the user to eat the gas cost and resubmit. Submitting a transaction now becomes a multi-step flow where you submit and monitor the blockchain and resubmit until the transaction finally makes it in.

**__lithp__** 01:57
I think we'll always be able to patch up witnesses against older state roots. Under ReGenesis the state root you'd be proving against changes very infrequently. In some non-ReGenesis world I don't think it's unreasonable to think miners will patch up witnesses whenever a new block is mined, as long as we give them a mechanism for doing that, though you're right there's some complication there.

**sky.cactus** 02:05
Hardware wallets generally just know how to secp256k1.  It is the app layer that interprets that (so hardware wallet app update, not firmware update).

**sky.cactus** 02:07
Would state touches *reduce* witness size, not increase, if there is a concensus requirement to retain last 256 blocks of state changes?

**sky.cactus** 02:09
I think the piece I missed at the beginning of this conversation is that you are talking about miner provided witnesses, while I am talking about signer provided witnesses.

**sky.cactus** 02:11
Miner provided witnesses have some very nice properties, but I don't think the incentives are as aligned as well as they are with signer provided witness.

**sky.cactus** 02:12
Usability is a bit more awkward with signer provided, but it pushes storage costs out to the people who care about the data rather than requiring data storage costs be socialized at the miner level.

**__lithp__** 02:14
Ah, that would be nice. I'll look into it more. I have a KeepKey which shows the transaction amount on the screen for confirmation before it signs anything. Hard to imagine it would sign a transaction it couldn't parse, but maybe other hardware wallets are more forgiving

**__lithp__** 02:14
Huh, why do you think the incentives are wrong?

**__lithp__** 02:15
Currently we pay miners to process transactions, which requires holding onto the state. With miner attached witnesses nothing changes in that respect, we keep the existing incentive structure which is working pretty well

**sky.cactus** 02:15
Ledger has both applications and firmware.  Firmware is more secure and holds keys and signs secp256k1.  Apps are slightly less secure (easier to update) and do presentation.

**sky.cactus** 02:16
Yeah, and incentives are currently wrong.  :)

**__lithp__** 02:16
I agree signed provided witnesses are prettier and I would love a world where they were possible, but I think it's enough of a burden that it's a net-negative. In particular that last point about how it's impossible in the general case to build a correct witness is pretty serious.

**__lithp__** 02:17
I'm pretty surprised to hear that ledger blindly signs whichever bytes are passed to it, I'll look more into that

**sky.cactus** 02:17
I don't think it is impossible if we require 256 blocks of state changes as part of concensus.

**sky.cactus** 02:17
It doesn't, you need an app.  It is just that apps are easier to update than firmware.

**__lithp__** 02:18
That ruins the point of a hardware wallet! The app runs on your computer, if you trusted your computer you wouldn't be using a hardware wallet

**sky.cactus** 02:18
Like a phone OS upgrade vs app update.  One is a much bigger issue.

**__lithp__** 02:20
Requiring miners to hold onto older state helps with the problem you mentioned: witnesses prove state against older state roots. There's a bigger problem though: if the state changes between when you signed the transaction and when the transaction is mined you might need a different witness than was proven. Say you have an order book and you submit a transaction which matched against some order: your witness includes that order. If, when the transaction is mined, it now matches against a different order, your witness doesn't prove that other order, so your transaction fails.

**sky.cactus** 02:22
Ah, I see what you are saying now.  🤔

**__lithp__** 02:33
It's a surprisingly hard problem 😦

**pipermerriam** 04:21
<@296630428754771968> have you published your write up on pre-committed transaction buffers (decoupling transaction ordering with proof of work sealing) ?

**__lithp__** 04:23
I have not, but I should before everybody goes on vacation. I'm still trying to iron out some details, I had a call with Jason where he found a problem and introduced a new way of thinking about things


### 2021-01-09

**.vbuterin** 02:03
> I don't think it is impossible if we require 256 blocks of state changes as part of concensus.

This is unfortunately probably nonviable because it would negate the key benefit of statelessness in the context of eth2: the ability for nodes to only verify eth1 blocks if they're part of a committee

**sky.cactus** 02:50
This is in the context of sharding I assume?  And committees are not long lived things, so someone may be part of committee for shard A one block then committee for shard B next block?

**.vbuterin** 02:50
right


### 2021-02-13

**phabc** 22:00
Why not let the miners build the witnesses as they build the block? Cost is non-deterministic for users, but that's already the case with gas and hence why we use a `gasLimit` instead of an exact gas amount.

**phabc** 22:02
Miners would need to stay stateful, but I really don't think that's important because miners/validators are already assumed to be well capitalized.

**ajsutton** 22:10
Hmm I’m not sure that’s true. A lot of stakers are finding it very hard to run a full eth1 node because of the disk requirements. And if they have to stay fully Stateful state growth rates remain a massive problem limiting scalability.

**phabc** 22:15
I mean, stakers need to have ~$60k of capital locked at their disposition, possibly at lot more in the future. I don't think a $1-2k setup is much to ask / expect

**phabc** 22:17
Imo scaling nodes is a lot more important than scaling miners/stakers and seems like asking users to come-up with the witnesses is a recipe for ux disaster and end up with a lot more gas wasted on failed txs, which everyone will pay for.

**ajsutton** 22:24
One of the aims is that stakers can run on fairly modest hardware so that staking is accessible.

It might be a reasonable stepping stone but stakers have to be across all shards so it’s exceptionally limiting for scalability if they have to hold all state. 

Might be solutions and different trade offs - I didn’t mean to reject the option but wanted to push back on the assumption that it wouldn’t be a burden for them. It would definitely have a major impact on the current set of stakers we have.

**phabc** 22:27
No worries, I understand the concern. My main concern is user experience and predictability and I can guarantee that devs and users will be very vocal if witnesses need to be generated by the client. It would make interacting with protocols like Uniswap pretty much impossible since everyone interacts with the same storage slots.

**phabc** 22:28
This is imo a much bigger problem than requiring stakers and miners to have slightly better hardware than regular nodes.

**keepersway** 22:30
1 TB SSD is 60$... and can carry on staking for at least 1 year if you can afford to pay these gas fees you can afford this hardware..

**ajsutton** 22:30
If it was slightly better I think it would be fine. I suspect that it will wind up needing to be way better if not now in the relatively near future. And enough that it would remain a key bottleneck for scalability. 

I agree with the major challenges to having users generate the witnesses though.

**ajsutton** 22:31
If it only took $60 to solve I don’t think we’d worry about it for normal nodes either. 🙂

**keepersway** 22:32
Just hardware is being given too much priority when clearly hardware is definitely not the main concern.

**phabc** 22:34
Doesn't requiring clients to generate the witnesses also pushes a burden for people to store all the state? Seems like this approach will require the need of an additional layer of state provider service for clients to consume, otherwise the clients need to store a bunch of state.

**phabc** 22:35
And if such services are expected / needed for clients to generate witnesses, why couldn't miners/validators with lower tier hardware rely on these services instead if miners were to generate the witnesses?


### 2021-02-14

**ajsutton** 00:45
They’d only need to store the state they actually use. 
Stakers would have to store the entire world state because anyone could use any part of it.

**phabc** 01:52
Most users don't know which state they need or not, so either they have a node and store everything ahead or use a data provider service that gives them the data they need on the fly (e.g. a dapp).

**sky.cactus** 02:07
I'm a fan of the latter model.  We can still have services like Infura for data availability, but we no longer need to explicitly trust them.

**phabc** 02:38
And how do they guarantee the data they receive is correct?

**phabc** 02:39
Nevertheless, data service for clients is not relevant if having clients generating witnesses is not viable in practice.

**sky.cactus** 02:43
They cannot right now.  With stateless clients, they will be able to.

**phabc** 02:51
How so?

**phabc** 02:52
They would compare it to the state-trie root the provider is also giving them?

**ajsutton** 02:53
Wouldn't they be able to process blocks statelessly then compare the proof to the state trie root they already have?

**sky.cactus** 03:07
A stateless client can follow/validate the chain without storing any state.  This means they trustlessly know what the latest block is, and thus the latest state root.  This allows theme to send a request over to Infura (or similar) to execute a transaction and Infura can send them back state proofs necessary so the client can execute that transaction locally against head state without having to trust Infura.

**phabc** 03:46
Yes agree, makes sense. A nice property!

**phabc** 03:48
It's useful regardless if miners or clients are generating the transaction witnesses, but my original complaint was around the fact that asking clients to provide witnesses is not feasible without breaking a massive number of dapps

**sky.cactus** 04:14
In the intermediate world that I envision, clients will get witness information from someone running a stateful node (like Infura).  <@364458974906548225> has a long term goal where they can fetch witness information from a global distributed state network, where each "stateless" client stores a little bit of the state (e.g., 100MB each or something).

**phabc** 04:16
> clients will get witness information from someone running a stateful node (like Infura).
How would that work for users using Uniswap though? You can have 10s / 100s of transactions interacting with that same storage slot in a single block

**phabc** 04:16
Means only 1 will be successful since all other witnesses will be invalid after the first tx mutates the state

**phabc** 04:17
Which clients can't predict unless contract forces people to use a third party that act as a tx sequencer and construct the witnesses for the clients

**sky.cactus** 04:24
It is an open question exactly how user included witnesses for highly dynamic state will work.  I'm personally a fan of the idea that the proof just needs to be "recent enough", and miners will retain the last `n` blocks of state changes so they can "upgrade" the witness information.

**sky.cactus** 04:25
The core of what you are getting at is certainly a big part of the problem with stateless and why it isn't trivial though.

**sky.cactus** 04:26
A stateless miner would have a cache of recent state proofs and changes essentially, and blocks would come with a block witness that doesn't necessarily match exactly the set of witnesses provided by transactions.

**phabc** 04:27
Isn't this problem trivially solved if miners are the one generating the witnesses though?

**sky.cactus** 04:27
In such a scenario, transaction witnesses are *not* part of consensus, they are part of gossip.  This means that you could (in theory) submit a transaction without a witness directly to a miner with a high gas fee and maybe they will accept it without witness.

**sky.cactus** 04:27
Yes, but that doesn't allow for stateless block producers, which is a desirable goal especially with sharding.

**sky.cactus** 04:28
Stateless block producers allows block producers to bounce between shards easily.  Requiring fully stateful block producers means that a block producer needs full state for the shard they are producing blocks for, or they produce empty blocks (which is arguably worse).

**sky.cactus** 04:29
I think there was some other downside to block producer provided witnesses.... but it is slipping my mind at the moment.

**phabc** 04:29
What are the main benefits of having stateless block producers? They would have to be pretty massive to justify the added implementation complexity and UX costs

**phabc** 04:30
Ok that's fair, but can't block producers just get their data from a data provider like clients would?

**phabc** 04:30
And thanks for answering my questions before I ask them haha

**sky.cactus** 04:31
The idea of having semi-centralized stateful nodes as data providers is considered by many/most to be an intermediate solution.  I don't think most people like it long term.

**sky.cactus** 04:32
That is, we want to design for the long term, and then build short term solutions that provide value that are on the path to that long term goal.

**sky.cactus** 04:33
For me, the compelling argument is that the people who *care* about state are the people submitting transactions, and by pushing the burden of generating witnesses to them we correctly incentivize the people who care about the problem to be the ones who have to solve the problem.  Miners don't *actually* care about state so much, other then as much as it is needed to do their job, and they are not in a good position to decide what pieces of state are valuable and what aren't.

**sky.cactus** 04:34
I'm a big fan of incentive alignment, and I feel like stateful block producers isn't quite incentive aligned.  It isn't terrible, and we can probably make it work, but it isn't ideal.

**sky.cactus** 04:35
Also, the further we push the witness problem toward the edges (users), the more likely we are to see independent third party innovation in state access mechanisms.  It is much easier to build a profitable business that target all of the Ethereum users than it is to build a business that targets miners.

**sky.cactus** 04:36
None of these arguments are nailing any coffins shut though, just a lot of little things that aggregate make transaction provided witnesses desirable.

**sky.cactus** 04:36
Block producer provided witnesses is still definitely a hot topic of debate and comes up pretty much every time we discuss this.

**sky.cactus** 04:36
It is just sooo much easier than transaction provided witnesses.

**phabc** 04:37
Sure, agreed with that. Along these lines i would go with the following:

**V1 (easy to implement)**- Full stateless for clients and have miners  provide witnesses (they stay statefull).

 This allows us to increase gas limit where most nodes can stay synced (only miners have bigger burden, which they already have). It's also simple to implement, no need for any additional service provider.

Stateless block producers is important for sharding, but fortunately sharding is far away still, so plenty of time to move from V1 to a V2 where either block producers are stateless or block producers can securely get data from other shards and validate it.

**sky.cactus** 04:37
Oh!  I remember the other reason (and it is a big one)!

Without transaction provided witnesses no one can propagate transactions because you cannot verify transaction validity without state.

**sky.cactus** 04:38
So block provided witnesses still require all gossiping nodes in the network to be fully stateful.

**phabc** 04:38
To me, starting a v1 with client side witness means we are year(s) away from statelessness, but could be months away if miners are the one making witnesseses. Then iterate

**phabc** 04:38
Stateless clients and statefull miners is a net improvement to current status imo

**sky.cactus** 04:39
> Stateless clients and statefull miners is a net improvement to current status imo
Not if it leads to people having to submit their transactions directly to miners (rather than through gossip) as it leads to centralization of mining power.

**sky.cactus** 04:39
Small miners will not be able to acquire transactions from end-users because they don't individually have enough hashing power to be worth directly sending your transaction to, and if everyone other than miners is stateless then no one can gossipy our transactions to those miners.

**sky.cactus** 04:39
(and miners won't gossip among themselves because that hurts their bottom line)

**phabc** 04:40
People thought this would be the case for data availability and communication, but these took *years* to be somewhat ready and are still quite poor. I would expect it to be the same when we move to statelessness

**sky.cactus** 04:41
We would essentially end up with TaiChi (and similar) as the only way for a stateless client to get a transaction mined, which means the biggest pools will get the most transactions and lead to people centralizing hashing power toward the biggest pools as you can't get transactions otherwise.

**phabc** 04:42
Ah, that's a good one. Opens up the room for ddos, i get it. Will think over that one


### 2021-02-15

**.vbuterin** 21:49
<@!555483069038198827> and I are coming to the same conclusion. Basically, in the short term, it's much easier to just go stateless block verification but stateful block production, and we have quite a long time before that gets too centralized and over the next 5 years we can finalize a state minimization scheme

**.vbuterin** 21:51
There's also the strange fact that Verkle trees, by far the most viable strategy to get short term stateless verification, are not friendly to stubs or partial state storage or other things needed to have stateless block producers or even rent, but in the long term we'll have to move to a STARKed binary tree for quantum-safety reasons, and those *are* friendly to all of those things

**.vbuterin** 21:51
So it feels like everything just lines up for that kind of roadmap

**ajsutton** 22:16
Is there a risk that block producers will actually only hold the most profitable part of the state?  Whether that's possible or not I'm sure depends on the particular scheme used and your comment on Verkle trees suggest maybe it won't be possible with what we're going with. I could see a strong incentive to store the current state for things like uniswap and SOCKS which have a large number of high paying transactions but not bother storing state that is rarely used.
Though as long as that state is available from somewhere it may just naturally lead to having to offer higher gas prices/miner tip for transactions that access less used state which isn't necessarily bad.

**phabc** 23:52
How do we deal with the fact that stateless clients don't have witnesses to validate txs, so the gossiping could be filled with invalid txs


### 2021-02-16

**pipermerriam** 16:45
The *rough* model that I have for stateless block production is:

- transaction level access lists
- gossip protocol includes proofs for transaction validity (but proofs are not necessarily part of the transaction, just gossiped alongside).  At present these proofs would just be against the account `nonce/balance`.  Account abstraction makes this more complex....
- multiple avenues for actual transaction witnesses to reach miners:
    - sender can provide witness
    - direct payment to a stateful miner to provide a witness (maybe as a new tx type)
- miners primarily act as aggregators of transaction level witnesses, maybe optionally providing additional witness data themselves if they *want* to.  They take the tx level witnesses and aggregate them into a single de-duplicated block level witness (and block level access list).  These witnesses are gossiped and maybe committed to in some way at the consensus protocol level

There's lots of problems hiding inside of this that will need to be figured out, primarily how we update the transaction sending and gossiping protocols to support the various different ways that a transaction might make its way into a block and ensuring that there is a viable route for each transaction to acquire a witness prior to being included in a block.


### 2021-02-17

**.vbuterin** 23:38
This is block *production*, right?

**.vbuterin** 23:39
To be clear I'm not advocating for stateless block production on anything less than a 5 year timescale

**.vbuterin** 23:39
> How do we deal with the fact that stateless clients don't have witnesses to validate txs, so the gossiping could be filled with invalid txs

**.vbuterin** 23:40
The idea I had for this is that every client would always make sure they have at least one peer who is state-carrying, and they would broadcast any transaction to a state-carrying peer first. The state-carrying peer would attach the witness, and then the transaction could be broadcasted and verified by state-carrying and non-state-carrying peers like from there

**.vbuterin** 23:40
> Is there a risk that block producers will actually only hold the most profitable part of the state?

**.vbuterin** 23:41
Doesn't that risk already exist today?

**.vbuterin** 23:41
ah I guess the one thing that changes is that you would be able to verify blocks without state

**.vbuterin** 23:41
But if you don't hold full state you would be vulnerable to dao-soft-fork-style DoS


### 2021-02-18

**phabc** 00:35
100% agree. Stateless block production comes with too much complexity that aren't worth waiting for to have stateless nodes imo\.

**phabc** 00:37
That's an interesting solution, though in practice the only nodes that are incentivized to be stateful will be block producers (they are forced to be) and perhaps indexers / archive nodes (though indexers don't need to be stateful per say). This seems like quite a quite small number of stateful nodes in a PoW world, does it not? This solution seems completely sufficient in a PoS world, but would be nice to have stateless node before the full PoS transition.

**pipermerriam** 01:28
<@!273808422753796097> did you see my proposal here for adjusting how transaction gossip works?: https://notes.ethereum.org/YtI7e-R5RSK13cklq8j3Ug?view

**.vbuterin** 20:46
hmm I'm not sure how this solves the stated problem (broadcasting reliably to miners)

**.vbuterin** 20:46
Can you explain more?

**pipermerriam** 21:11
There's an "assumption" that a client can attain a "proof" against the sending account.  Based on that assumption, they can then construct the transaction, and broadcast it in the network described in my document along with the proof against a recent state root.  That new gossip network then acts in much the same way as the current gossip network.  Assuming either miners are part of the new gossip network, or there are nodes bridging between the new gossip network and the legacy one (`ETH` on DevP2P), then the transaction will eventually be gossiped to a miner.

**.vbuterin** 21:11
What do you mean by "a proof against the sending account"

**.vbuterin** 21:11
A witness that covers just the tx sender account?

**.vbuterin** 21:11
And that's sufficient to prove to the network that the tx can pay fees?

**pipermerriam** 21:11
validation of transaction means checking `nonce` and `balance`, so a merkle proof against tx.sender account

**.vbuterin** 21:11
right, that certainly is clever!

**pipermerriam** 21:12
(unless we're talking about account abstraction... which makes things complex)

**.vbuterin** 21:12
Where would these proofs come from?

**pipermerriam** 21:13
well, if the client is stateful, they can make it themselves.  Infura could provide them.  Or if we're successful in building the <#796057759858425866> network then they could easily be constructed from fetching data from there.

**.vbuterin** 21:13
right I see

**.vbuterin** 21:13
Or if the client happens to be directly connected to a stateful peer

**pipermerriam** 21:14
right, there could be a level of altruism where a peer might signal that they are willing to accept witness-less transactions and that they'll fill in the witness before forwarding.

**pipermerriam** 21:15
but in general, I like treating them as separate problems.  From the perspective of the gossip network, it doesn't care where the proofs come from.  And from the state network side, it doesn't care why people are looking up state data.

**.vbuterin** 21:19
got it

**.vbuterin** 21:19
yeah, the idea that you only need a witness for the tx sender is clever


### 2021-02-19

**phabc** 14:09
Would it be too strange if clients were only stateful when it comes to ETH balance and nonce? I can't imagine it being that much data compared to the rest of the state trie.

